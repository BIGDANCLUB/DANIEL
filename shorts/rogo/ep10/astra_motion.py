"""第10話の本編用クリップ。PyAV、OpenCV、NumPyを使用。

全場面は python astra_motion.py、個別なら python astra_motion.py B04 L03。
出力を全コマ読み直し、途中の動きと最後の構図を調べる。
元の絵と同じ構図に戻し、最後の1コマを本編側で延長できるようにする。
"""

import json
import signal
import sys
import time
from functools import lru_cache
from math import cos, sin
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "_work/ep10_motion"
ADD_WORK = ROOT.parents[2] / "_work/ep10_add"
ADDED = {"B02b", "D02b", "D04b", "E04b", "E06", "E07", "G04b", "H02b", "K02b", "L02b"}
CUTS = json.loads((ROOT / "cut_lengths.json").read_text())
IDS = {i.split("_")[0]: i for i in CUTS}
Y, X = np.indices((360, 640), dtype="f")
hot = (246, 253, 255)
gold = (144, 220, 255)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def beat(t, center, r):
    return ease(1 - abs(t - center) / r)


@lru_cache(100)
def oval(x, y, w, h, core=0.16):
    return ease((1 - ((X - x) / w) ** 2 - ((Y - y) / h) ** 2) / (1 - core**2))


@lru_cache(60)
def poly(*pts):
    m = cv.fillPoly(np.zeros_like(X), [np.int32(pts).reshape(-1, 2)], 1)
    m = cv.GaussianBlur(m, (7, 7), 1)
    m.setflags(write=False)
    return m


@lru_cache(1)
def noise():
    rng = np.random.default_rng(707)
    return sum(
        cv.resize(rng.random((1080 // d, 640 // d), dtype="f"), (640, 1080), interpolation=cv.INTER_CUBIC) * p
        for d, p in [(38, 0.5), (16, 0.31), (8, 0.14), (4, 0.05)]
    )


def box(x, y, w, h):
    return np.s_[max(0, y - h) : y + h, max(0, x - w) : x + w]


def scaled(area):
    return tuple(slice(s.start * 3, s.stop * 3) for s in area)


def encode(key, crf=17):
    start = time.monotonic()
    name = IDS[key]
    n = round(min(30, CUTS[name]["longest_sec"]) * 30)
    src = cv.imread(str(ROOT / "images" / f"{name}.png"))
    assert src.shape == (1080, 1920, 3)
    shot = Shot(key, src)
    work = ADD_WORK if key in ADDED else WORK
    work.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=work) as d:
        tmp = Path(d) / "movie.mp4"
        with av.open(str(tmp), "w", options={"movflags": "+faststart", "movie_timescale": "15360"}) as out:
            v = out.add_stream("libx264", rate=30)
            v.width, v.height = 1920, 1080
            v.pix_fmt = "yuv420p"
            v.options = {
                "preset": "veryfast",
                "crf": str(crf),
                "threads": "3",
                "g": "900",
                "sc_threshold": "0",
            }
            for i in range(n):
                yuv = cv.cvtColor(shot.frame(i, n), cv.COLOR_BGR2YUV_I420)
                frame = av.VideoFrame.from_ndarray(yuv, format="yuv420p")
                frame.pts = i
                out.mux(v.encode(frame))
            out.mux(v.encode())
        size = tmp.stat().st_size
        if size > 10000000:
            tmp.unlink()
            if crf >= 25:
                raise ValueError(name)
            return encode(key, crf + 2)
        with av.open(str(tmp)) as movie:
            v = movie.streams.video[0]
            assert (
                v.frames,
                v.width,
                v.height,
                v.average_rate,
                v.codec_context.name,
                len(movie.streams),
            ) == (n, 1920, 1080, 30, "h264", 1)
            changes = []
            for i, frame in enumerate(movie.decode(v)):
                if i in (12, getattr(shot, "sample", round(0.36 * n)), round(0.74 * n), n - 1):
                    pic = frame.to_ndarray(format="bgr24")
                    if i == 12:
                        first = pic
                    else:
                        changes.append(cv.absdiff(first, pic).max())
            err = cv.absdiff(pic, src).mean()
            assert i == n - 1 and err < 6 and max(changes) > 8, (i, err, changes)
        tmp.replace(ROOT / "clips" / f"{name}.mp4")
        print(key, n, size, crf, round(err, 2), round(time.monotonic() - start, 1), flush=True)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    (ROOT / "clips").mkdir(exist_ok=True)
    for k in sys.argv[1:] or IDS:
        if k in ("E04", "H01b"):
            quality = 22
        elif k in ("D04b", "D05", "D06", "E02", "E03", "E06", "E07", "H03"):
            quality = 20
        elif k.startswith("A") or k in ("B01", "B01b", "C01", "C02", "C03", "C04", "C05"):
            quality = 17
        else:
            quality = 18
        encode(k, quality)


class Shot:
    # Local masks use 640 x 360 coordinates. Composite onto full-resolution ink.
    def __init__(self, key, src):
        self.key = key
        self.src = src
        self.rng = np.random.default_rng(sum(map(ord, key)))
        self.seeds = self.rng.uniform(0, 1, (800, 6))

    def paint(self, m, color=hot, area=None):
        dst = self.pic if area is None else self.pic[scaled(area)]
        x, y, w, h = cv.boundingRect((m > 0.002).astype("uint8"))
        if not w:
            return
        x0, y0 = max(0, x - 1), max(0, y - 1)
        dst = dst[3 * y0 : 3 * (y + h + 1), 3 * x0 : 3 * (x + w + 1)]
        a = cv.resize(np.minimum(1, m[y0 : y + h + 1, x0 : x + w + 1] * self.f).astype("f"), dst.shape[1::-1])
        diff = cv.subtract(color, dst)
        cv.add(dst, cv.multiply(diff, cv.merge((a, a, a)), dtype=cv.CV_8U), dst)

    def lamp(self, x, y, w, h, p=0.26, color=gold):
        t = self.t
        z = 0.51 + 0.26 * sin(1.61 * t + x) + 0.15 * sin(2.44 * t + y) + 0.08 * sin(0.73 * t)
        self.paint(oval(x, y, w, h) * (p * z), color)

    def shine(self, m, x, y, span, period=5.8, phase=1.5, p=0.35, width=12):
        q = ((self.t + phase) % period) / period
        if abs(q - 0.5) > 0.31:
            return
        u = X - x + 0.36 * (Y - y) - (q - 0.5) * span * 3.4
        self.paint(m * (beat(u, 0, width) + 0.42 * beat(u, 1.43 * width, 0.36 * width)) * p)

    def glasses(self, x, y, u, v, w=11, h=7, period=6.1, phase=1.5):
        self.shine(
            oval(x, y, w, h, 0.64) + oval(u, v, w, h, 0.64),
            (x + u) / 2,
            (y + v) / 2,
            u - x + 4 * w,
            period,
            phase,
            0.43,
            w * 0.85,
        )

    def steam(self, x, y, w, h, dx=0, p=0.62, speed=1):
        b = box(x, y, int(w * 1.6 + abs(dx) + 2), h + 3)
        t = self.t * speed
        v = (y - Y[b]) / h
        phase = 2.65 * t - 6 * v + x
        u = (X[b] - x - v * dx) / w - (0.22 * np.sin(phase) + 0.11 * np.sin(1.73 * phase)) * v
        n = cv.remap(
            noise(),
            (u * 57 + x + 6 * np.sin(phase)),
            Y[b] * 1.3 + 46 * t,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
        s = 0.16 + 0.82 * np.maximum(0, v)
        a = ease(1 - abs(u) / s) * ease(v * 8) * ease((1 - v) * 1.9)
        ribbon = ease(1 - abs(u - 0.13 * np.sin(phase * 1.3)) / (s * 0.33))
        self.paint(a * (0.86 * ease((n - 0.23) * 2) + 0.34 * ribbon) * p, hot, b)

    def frame(self, i, n):
        self.t = i / 30
        self.f = float(ease((n - 1 - i) / 17))
        self.pic = self.src.copy()
        if self.f:
            self.scene()
        return self.pic

    def breeze(self, x, y, w, h, mask=None, n=14, scale=1, wind=0.52):
        # Each leaf tumbles with its own orientation and descent rate.
        t = self.t
        for a, b, c, d, e, g in self.seeds[:n]:
            fall = t * (25 + 31 * c)
            phi = t * (1.85 + e) + 6 * g
            u = x + (a * w + fall * wind + 12 * sin(phi) + 5 * cos(t * 1.5)) % w
            v = y + (b * h + fall + 4 * sin(phi * 1.2)) % h
            alpha = 0.92 * self.f * ease(min(u - x, x + w - u, v - y, y + h - v) / 12)
            if mask is not None:
                alpha *= float(mask[int(v) % 360, int(u) % 640])
            if alpha < 0.01 or not (0 <= u < 640 and 0 <= v < 360):
                continue
            r = (2.1 + 3.2 * c) * scale
            color = (24 + 22 * d, 55 + 130 * d, 185 + 66 * d)
            area = box(int(u), int(v), int(r + 3), int(r + 3))
            dst = self.pic[scaled(area)]
            angle = phi * 0.9 + sin(phi) + a * 6
            p = (3 * (u - area[1].start), 3 * (v - area[0].start))
            turn = 0.2 + 0.48 * abs(sin(phi * 1.4))
            xy = np.array(
                [
                    [-1, 0],
                    [-0.38, -0.32],
                    [-0.55, -0.8],
                    [0.04, -0.52],
                    [0.26, -0.94],
                    [0.44, -0.32],
                    [1, 0],
                    [0.33, 0.31],
                    [0.38, 0.8],
                    [-0.1, 0.46],
                    [-0.63, 0.67],
                    [-0.41, 0.28],
                ]
            )
            mat = 3 * r * np.array([[cos(angle), sin(angle)], [-turn * sin(angle), turn * cos(angle)]])
            points = np.int32((p + xy @ mat) * 16)
            overlay = dst.copy()
            cv.fillPoly(overlay, [points], color, cv.LINE_AA, 4)
            cv.polylines(overlay, [points], True, tuple(z * 0.83 for z in color), 1, cv.LINE_AA, 4)
            cv.line(
                overlay,
                tuple(np.int32(p + xy[0] @ mat)),
                tuple(np.int32(p + 0.65 * xy[6] @ mat)),
                (49, 155 + 40 * d, 249),
                1,
                cv.LINE_AA,
            )
            cv.addWeighted(dst, 1 - alpha, overlay, alpha, 0, dst)

    def sun(self, x, y, w, h, p=0.28):
        b = box(x, y, w, h)
        t = self.t
        u = X[b] + 7 * sin(1.51 * t) + 4 * np.sin(Y[b] * 0.09 + t * 2.3)
        v = Y[b] + 3 * cos(t * 1.81)
        grain = cv.remap(noise(), u, v, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        self.paint(
            oval(x, y, w, h)[b] * p * ease((grain - 0.33 + 0.07 * sin(t * 1.38 + x)) * 3.5),
            (193, 240, 255),
            b,
        )

    def waves(self, mask, p=0.53, color=hot):
        x, y, w, h = cv.boundingRect(np.uint8(mask > 0.01))
        b = np.s_[y : y + h, x : x + w]
        xx, yy = X[b], Y[b]
        t = self.t
        a = (
            yy * 1.38
            + xx * 0.049
            + np.sin(xx * 0.14 + yy * 0.49 + t * 1.54)
            + 0.7 * np.sin(yy * 0.48 - 2.17 * t)
        )
        spark = np.sin(xx * 0.35 + yy * 2.1 - 2.5 * t) * 0.46 + np.sin(yy * 1.31 + xx * 0.082 + t * 2.71)
        self.paint(mask[b] * p * ease((np.sin(a - 3.17 * t) + spark * 0.63 - 0.62) * 1.34), color, b)

    def blink(self, times, x, y, eyes, duration=0.25):
        """Draw a moving lid over the eye only. Coordinates in original pixels."""
        self.sample = round(times[0] * 30)
        dt = min((self.t - s for s in times), key=abs) / duration
        if abs(dt) > 0.65:
            return
        f = float(ease((dt + 0.45) * 3) * ease((0.64 - dt) * 2.1)) * self.f
        if f < 0.01:
            return
        for points, curve, peak in eyes:
            pts = np.int32(points).reshape(-1, 2)
            a, b, w, h = cv.boundingRect(pts)
            dst = self.pic[y + b - 8 : y + b + h + 8, x + a - 8 : x + a + w + 8]
            origin = np.array([a - 8, b - 8])
            m = cv.fillPoly(np.zeros(dst.shape[:2], np.uint8), [np.int32(pts - origin)], 255)
            # Remove the lash tips too. Keep a soft skin gradient across the lid.
            m = cv.dilate(m, cv.getStructuringElement(cv.MORPH_ELLIPSE, (9, 9)))
            rim = cv.dilate(m, np.ones((7, 7), np.uint8)) - m
            tint = np.median(dst[rim > 0], axis=0)
            skin = cv.GaussianBlur(cv.inpaint(dst, m, 5, cv.INPAINT_NS), (13, 13), 3)
            skin = 0.38 * skin + 0.62 * tint
            u = np.linspace(0, 1, 36)[:, None]
            l, c, r = np.float32(curve).reshape(3, 2) - origin
            c[1] -= 2 * peak * (1 - f)
            arc = l * (1 - u) ** 2 + 2 * c * u * (1 - u) + r * u**2
            yy, xx = np.indices(m.shape)
            cover = ease((np.interp(xx, arc[:, 0], arc[:, 1]) - yy + 1) / 2)
            alpha = (cover + (1 - cover) * ease((f - 0.58) / 0.37)) * cv.GaussianBlur(m, (9, 9), 1.6) / 255
            lid = np.uint8(dst + (skin.astype("f") - dst) * alpha[:, :, None])
            for j in range(len(arc) - 1):
                thickness = 2 if peak > 11 and 4 <= j <= 29 else 1
                cv.line(
                    lid,
                    tuple(np.int32(arc[j] * 16)),
                    tuple(np.int32(arc[j + 1] * 16)),
                    (25, 37, 57),
                    thickness,
                    cv.LINE_AA,
                    4,
                )
            z = float(ease(f * 2.8))
            cv.addWeighted(dst, 1 - z, lid, z, 0, dst)

    def cups(self, *cups):
        for x, y, size, drift in cups:
            self.steam(x, y, size, round(size * 2.9), drift, 0.72)
            self.steam(x - size // 4, y, size // 2, 2 * size, drift - 6, 0.35, 1.23)

    def motes(self, x, y, w, h, n=38):
        # Dust illuminated inside a shaft of light.
        m = np.zeros_like(X)
        for a, b, c, d, e, g in self.seeds[:n]:
            u = x + w * (2 * a - 1) + 9 * sin(self.t + 6 * d)
            v = y - h + (2 * h * b + self.t * (7 + 14 * e)) % (2 * h)
            bright = 0.5 + 0.4 * sin(2 * self.t + 6 * g)
            cv.circle(m, (round(u * 16), round(v * 16)), round(7 + 17 * c), bright, -1, shift=4)
        self.paint(cv.GaussianBlur(m, (5, 5), 0.65) * oval(x, y, w, h, 0.54), (179, 234, 255))

    def home(self, x=320, y=56):
        self.lamp(x, y, 107, 87, 0.33)
        self.lamp(x - 15, 310, 227, 86, 0.14)

    def scene(self):
        k = self.key
        if k == "A01":
            self.home(308, 33)
            self.shine(
                poly(169, 242, 263, 134, 497, 164, 533, 266, 260, 288, 196, 241),
                351,
                210,
                430,
                8.8,
                2.4,
                0.38,
                40,
            )
            self.shine(poly(20, 270, 118, 245, 128, 264, 33, 291), 73, 268, 130, 7.6, 0.18, 0.66, 16)
            self.lamp(335, 228, 30, 16, 0.6, hot)
            self.lamp(274, 221, 21, 12, 0.58, hot)
        elif k == "A02":
            self.home()
            self.cups((223, 210, 21, -12), (389, 210, 23, 10))
            self.glasses(153, 124, 171, 124, 7, 5)
        elif k == "A03":
            self.blink(
                [1.23, 1.64, 4.86, 6.87],
                436,
                250,
                [
                    (
                        (145, 113, 166, 101, 188, 98, 200, 104, 202, 115, 190, 127, 169, 130, 155, 122),
                        (149, 114, 172, 136, 199, 113),
                        20,
                    ),
                    (
                        (251, 106, 261, 91, 281, 82, 295, 85, 286, 102, 276, 112, 258, 115),
                        (253, 106, 272, 119, 291, 87),
                        19,
                    ),
                ],
            )
            self.cups((49, 280, 32, 19), (443, 271, 34, -20))
            self.shine(poly(291, 184, 301, 171, 337, 166, 332, 178), 314, 174, 55, 5, 1.5, 0.63, 9)
            self.home(306, 60)
        elif k == "A04":
            self.home(308, 62)
            self.cups((203, 246, 23, 12), (426, 246, 21, 24))
            self.glasses(411, 166, 429, 161, 9, 4, 6.3, 0.4)
            self.glasses(142, 171, 162, 172, 7, 4, 7.6, 2.7)
        elif k.startswith("B"):
            self.memory()
        elif k.startswith("C") or k == "K04":
            self.counter()
        elif k[0] in "DE":
            self.sleeper()
        elif k[0] in "FGHJ":
            self.izumo()
        else:
            self.return_home()

    def memory(self):
        k, t = self.key, self.t
        if k == "B01":
            self.motes(257, 111, 49, 71, 69)
            self.sun(220, 68, 108, 113, 0.36)
            self.sun(94, 292, 138, 91, 0.29)
            self.breeze(-14, -15, 112, 178, poly(0, 0, 87, 0, 91, 111, 56, 144, 0, 178), 7, 0.72)
            for j, (x, y) in enumerate(
                [(371, 146), (350, 147), (324, 153), (301, 158), (280, 161), (261, 164)]
            ):
                self.paint(oval(x, y, 11, 9) * beat(t, 7.9 + 1.09 * j, 1.22) * 0.85, gold)
        elif k == "B01b":
            self.sun(174, 80, 101, 106, 0.39)
            self.motes(185, 90, 61, 71, 51)
            self.breeze(-8, -9, 102, 202, poly(0, 0, 75, 0, 82, 110, 46, 158, 0, 189), 7, 0.77)
            self.glasses(275, 64, 291, 69, 6, 5)
        elif k == "B02":
            self.lamp(241, 69, 87, 64, 0.38)
            self.glasses(122, 61, 150, 54, 10, 7, 8.5, 1.9)
            for x in (308, 345):
                self.paint(
                    oval(x, 208, 23, 21) * (0.45 + 0.15 * sin(t * 2.2) + 0.36 * beat(t, 13, 3)), (72, 78, 255)
                )
            self.motes(290, 246, 80, 88, 27)
            self.sun(542, 115, 175, 97, 0.17)
        elif k == "B02b":
            self.sun(156, 43, 118, 70, 0.33)
            self.motes(210, 82, 72, 95, 64)
            self.glasses(172, 128, 184, 133, 5, 5, 8.2, 2.9)
            # The narration traces the chalk line west, then introduces the gift.
            if 7.6 < t < 12.4:
                x = 331 - 81 * ease((t - 8.2) / 3.5)
                y = np.interp(x, [250, 275, 303, 331], [130, 133, 129, 132])
                a = ease((t - 7.6) / 0.6) * ease((12.4 - t) / 0.7)
                self.paint((oval(x, y, 17, 12) * 0.51 + oval(x, y, 5, 4)) * a, gold)
            self.sun(208, 206, 75, 59, 0.26)
            self.paint(oval(378, 288, 64, 37) * beat(t, 22, 2.1) * 0.47, gold)
        elif k == "B03":
            self.blink(
                [2.4, 6.6, 10.3, 14.4, 18.7, 22.1],
                396,
                130,
                [
                    (
                        (154, 145, 170, 127, 184, 123, 195, 125, 210, 136, 192, 141, 166, 147),
                        (157, 144, 180, 148, 208, 136),
                        17,
                    ),
                    (
                        (262, 120, 267, 104, 280, 92, 292, 92, 304, 100, 284, 113),
                        (263, 119, 283, 115, 302, 99),
                        15,
                    ),
                ],
            )
            self.sun(395, 97, 113, 135, 0.38)
            self.sun(134, 297, 122, 107, 0.29)
            self.breeze(33, 28, 111, 186, poly(41, 54, 132, 81, 129, 122, 110, 191, 41, 211), 6, 0.67)
            self.shine(poly(335, 133, 438, 130, 452, 210, 346, 219), 392, 175, 170, 9, 2.8, 0.28, 23)
        elif k in ("B04", "B05"):
            if k == "B04":
                self.cups((129, 284, 24, -12), (372, 243, 19, -9))
                self.glasses(182, 135, 200, 139, 7, 5)
                mask = poly(216, 17, 350, 17, 362, 135, 226, 135, 209, 81)
                self.sun(123, 69, 84, 91, 0.4)
            else:
                self.cups((218, 184, 17, -11), (349, 182, 18, 12))
                self.glasses(435, 66, 450, 63, 6, 5)
                mask = poly(208, 17, 330, 17, 341, 131, 194, 131)
                self.sun(306, 248, 168, 86, 0.31)
            mask = (
                mask
                * (1 - oval(308, 32, 47, 32, 0.92))
                * (abs(Y - 75) > 5)
                * (abs(X - (293 if k == "B04" else 274)) > 5)
            )
            self.breeze(184, 6, 190, 144, mask, 14, 0.88)
        else:
            raise KeyError(k)

    def counter(self):
        k = self.key
        if k in ("C01", "C03", "K04"):
            if k == "K04":
                panes = poly(0, 0, 150, 45, 148, 68, 105, 96, 75, 177, 0, 193)
                self.glasses(204, 91, 215, 90, 5, 3, 7, 1)
                self.shine(poly(275, 255, 307, 244, 361, 250, 336, 268), 319, 255, 112, 8.4, 0.1, 0.56, 17)
                self.sun(420, 57, 90, 100, 0.34)
                path = poly(248, 0, 367, 0, 346, 220, 234, 221)
            elif k == "C01":
                panes = poly(0, 0, 143, 0, 110, 43, 98, 83, 92, 54, 64, 47, 33, 119, 0, 139)
                self.glasses(256, 56, 267, 56, 4, 4)
                path = poly(289, 0, 433, 0, 428, 182, 289, 173)
                self.sun(77, 234, 153, 115, 0.29)
            else:
                panes = poly(0, 0, 136, 0, 98, 63, 92, 84, 75, 61, 43, 64, 0, 164)
                path = poly(278, 0, 414, 0, 414, 239, 278, 210)
                self.shine(poly(301, 273, 334, 251, 411, 267, 389, 295), 355, 273, 140, 8.6, 1, 0.44, 16)
                self.sun(494, 313, 170, 73, 0.3)
            self.breeze(-10, -16, 172, 227, panes, 14, 0.78)
            self.shine(path, 331, 95, 248, 7.7, 2.33, 0.22, 36)
            self.lamp(322, 228, 139, 70, 0.17)
        elif k == "C02":
            self.blink(
                [2.0, 5.1],
                666,
                200,
                [
                    (
                        (141, 148, 157, 131, 181, 120, 195, 122, 208, 131, 180, 142, 157, 148),
                        (144, 147, 175, 146, 206, 131),
                        16,
                    ),
                    (
                        (275, 109, 280, 93, 294, 84, 318, 79, 335, 83, 319, 97, 295, 105),
                        (276, 108, 307, 105, 332, 83),
                        16,
                    ),
                ],
            )
            self.sun(392, 59, 111, 135, 0.33)
            self.shine(oval(508, 155, 131, 185, 0.7), 508, 155, 340, 6.7, 1, 0.21, 28)
            self.breeze(29, -14, 167, 175, poly(44, 0, 176, 0, 176, 142, 44, 142), 10, 0.74)
        elif k == "C04":
            self.glasses(275, 80, 295, 82, 7, 5, 6.2, 1.7)
            self.shine(oval(305, 144, 9, 6, 0.6), 305, 144, 24, 6.2, 0.25, 0.85, 6)
            self.sun(155, 45, 119, 107, 0.41)
            self.shine(oval(127, 155, 130, 222, 0.61), 127, 155, 390, 8.9, 1.4, 0.2, 34)
        elif k == "C05":
            self.cups((481, 247, 26, 16))
            self.glasses(228, 132, 244, 139, 8, 6, 7, 2.3)
            self.sun(427, 311, 190, 78, 0.38)
            self.breeze(
                252,
                0,
                124,
                149,
                poly(274, 19, 352, 21, 366, 135, 263, 135, 277, 82) * (1 - oval(327, 42, 49, 33, 0.88)),
                8,
                0.84,
            )
        elif k == "C06":
            self.blink(
                [2.8, 6.7, 12.2, 16.4, 20.4, 24.1],
                266,
                275,
                [
                    (
                        (119, 109, 130, 96, 140, 92, 148, 98, 135, 105),
                        (121, 108, 136, 106, 148, 98),
                        10,
                    ),
                    (
                        (173, 86, 176, 76, 186, 69, 192, 73, 187, 79),
                        (174, 86, 185, 83, 192, 73),
                        9,
                    ),
                ],
            )
            self.home()
            self.cups((104, 266, 22, -12), (361, 243, 21, 11))
            self.glasses(450, 127, 472, 118, 8, 5, 8.3, 1.4)
        else:
            raise KeyError(k)

    def sleeper(self):
        k, t = self.key, self.t
        if k == "D01":
            self.lamp(113, 117, 102, 91, 0.34)
            for x in (255, 345):
                self.paint(
                    oval(x, 223, 39, 22) * (0.2 + 0.56 * beat(t, 2.45, 1.92) + 0.11 * sin(2 * t)),
                    (181, 233, 255),
                )
            self.shine(
                poly(245, 150, 396, 140, 562, 183, 562, 217, 246, 239), 396, 185, 393, 7, 1.1, 0.34, 37
            )
            self.shine(poly(164, 348, 488, 268, 515, 267, 337, 359), 349, 316, 406, 7, 0.42, 0.49, 41)
        elif k == "D02":
            self.glasses(191, 114, 211, 109, 8, 6, 5.1, 1.44)
            self.shine(poly(254, 139, 367, 163, 369, 190, 256, 178), 306, 165, 164, 5, 0.7, 0.41, 23)
            self.paint(oval(419, 169, 17, 13) * beat(t, 2.42, 0.31) * 0.85)
            self.lamp(191, 26, 99, 73, 0.41)
            self.lamp(334, 248, 86, 61, 0.29)
        elif k == "D02b":
            self.lamp(179, 34, 81, 55, 0.4)
            self.glasses(433, 104, 443, 101, 4, 3, 7.4, 0.6)
            self.shine(oval(135, 182, 18, 11, 0.7), 135, 182, 45, 7.9, -1.2, 0.54, 4)
            self.shine(poly(206, 119, 256, 109, 398, 126, 398, 174, 207, 169),
                       303, 148, 243, 8.1, 2.9, 0.34, 23)
            self.shine(oval(314, 276, 94, 28), 314, 276, 218, 8.1, 2.3, 0.32, 29)
            for x in (211, 281):
                self.lamp(x, 172, 21, 14, 0.62, hot)
        elif k == "D04b":
            glass = poly(0, 0, 38, 0, 45, 38, 45, 259, 38, 274, 0, 302)
            glass = glass + poly(114, 37, 140, 61, 140, 88, 108, 147, 138, 196,
                                 138, 222, 104, 241, 106, 169)
            self.lights(glass, 1, 42, 72, 238, 383 * t)
            self.mist(396, 117, 42, 91, 0.39)
            self.steam(408, 193, 40, 164, -28, 0.26, 0.77)
            self.lamp(325, 9, 85, 53, 0.38)
            self.shine(oval(426, 195, 7, 47), 426, 195, 47, 6.7, 0.5, 0.49, 6)
        elif k == "D03":
            self.lamp(49, 134, 95, 117, 0.48)
            self.lamp(192, 34, 78, 81, 0.42)
            self.shine(poly(349, 148, 632, 187, 632, 210, 349, 216), 478, 179, 361, 7.8, 1.9, 0.4, 32)
            self.shine(oval(444, 275, 158, 65, 0.55), 461, 262, 349, 7.8, 1.18, 0.32, 35)
            self.shine(poly(2, 176, 101, 174, 113, 217, 3, 218), 58, 190, 154, 6.7, 0.5, 0.43, 19)
        elif k == "E04b":
            self.uncouple()
            self.lamp(105, 44, 61, 50, 0.38)
            self.glasses(529, 212, 538, 211, 4, 3, 8.7, -2.7)
            self.paint(oval(177, 109, 125, 42) * ease(t / 13) * 0.22, (162, 190, 255))
            self.shine(poly(321, 133, 426, 102, 425, 228, 318, 222),
                       375, 170, 168, 11, -3, 0.29, 21)
        elif k == "E05":
            strength = ease((t - 0.6) / 7)
            self.paint(oval(122, 117, 144, 104) * strength * 0.48, (164, 221, 255))
            self.paint(oval(122, 116, 89, 23) * (0.51 + 0.27 * sin(t * 1.38)) * strength)
            self.lamp(70, 302, 89, 95, 0.31)
            self.mist(105, 167, 110, 49, 0.32)
            self.shine(oval(268, 110, 12, 19, 0.7), 268, 110, 39, 8.6, 1.5, 0.37, 6)
        elif k == "E06":
            river = poly(144, 187, 195, 199, 204, 204, 174, 222, 182, 229, 115, 251,
                         96, 244, 107, 236, 159, 218, 174, 205)
            self.waves(river, 0.84)
            self.mist(129, 113, 120, 42, 0.17)
            self.sun(101, 197, 109, 56, 0.19)
            self.lamp(69, 306, 62, 61, 0.24)
            self.paint(oval(153, 52, 100, 26) * beat(t, 11.3, 3.2) * 0.36)
            self.shine(oval(311, 171, 9, 13), 311, 171, 39, 9.8, -0.25, 0.49, 5)
            for center in (14.15, 14.82, 15.28, 16.35):
                self.paint(oval(341, 169, 34, 36) * beat(t, center, 0.31) * 0.18, hot)
        elif k == "E07":
            lake = poly(13, 190, 625, 190, 625, 294, 612, 322, 583, 331, 405, 331,
                        405, 288, 321, 285, 272, 277, 219, 254, 166, 261, 168, 233, 13, 237)
            self.waves(lake * (0.19 + 0.64 * oval(326, 244, 140, 112, 0.41)))
            self.mist(314, 176, 164, 18, 0.27)
            self.lamp(319, 192, 118, 45, 0.31, hot)
            self.sun(116, 300, 132, 68, 0.27)
        else:
            self.night()

    def uncouple(self):
        # The recovered still already shows the short gap between couplers.
        # Roll back from contact to that gap, keeping the platform column fixed.
        q = ease((self.t - 8.0) / 2.6)
        scale = 1 + 0.020 * (1 - q)
        if scale > 1:
            if not hasattr(self, "train"):
                train = self.src[250:920, :900].copy()
                train[:, :37] = train[:, 37:38]
                contour = [
                    (27, 290), (105, 258), (214, 210), (358, 151), (445, 117),
                    (477, 108), (515, 102), (554, 97), (589, 96), (640, 99),
                    (682, 107), (713, 118), (748, 139), (778, 165), (804, 192),
                    (834, 236), (836, 342), (849, 371), (851, 428), (846, 462),
                    (833, 505), (820, 557), (810, 599), (790, 612), (758, 624),
                    (709, 621), (648, 616), (593, 623), (544, 619), (493, 606),
                    (432, 588), (335, 548), (173, 487), (27, 429),
                ]
                alpha = cv.fillPoly(np.zeros(train.shape[:2], np.uint8),
                                    [np.int32(contour)], 255, lineType=cv.LINE_AA)
                self.train = np.dstack((train, alpha))
            matrix = cv.getRotationMatrix2D((-136, 352), 0, scale)
            layer = cv.warpAffine(self.train, matrix, (900, 670))
            dst = self.pic[250:920, 37:900]
            a = layer[:, 37:, 3].astype("f") / 255
            cv.blendLinear(dst, layer[:, 37:, :3], 1 - a, a, dst)
        for x in (201, 273):
            u = (x + 45) * scale - 45
            self.paint(oval(u, 201 + 26 * scale, 23, 12) * (0.32 + 0.29 * beat(self.t, 7.4, 1.8)),
                       (66, 75, 255))
            self.paint(oval(u + 5, 317, 15, 28) * 0.27, (70, 99, 255))

    def mist(self, x, y, w, h, p):
        b = box(x, y, w, h)
        fog = cv.remap(
            noise(),
            X[b] * 0.65 - self.t * 10 + 65,
            Y[b] * 1.6 + self.t * 14,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
        self.paint(oval(x, y, w, h)[b] * ease((fog - 0.31) * 3.1) * p, hot, b)

    def night(self):
        k, t = self.key, self.t
        # Keep the reflected faces, curtains and fittings on the cabin side of the glass.
        if k == "D05":
            m = poly(45, 21, 134, 55, 132, 108, 129, 132, 111, 244, 35, 268, 17, 163)
            m = m + poly(291, 98, 306, 107, 304, 128, 298, 139, 289, 132) * ease((abs(X - 302) - 1) / 2)
            self.glasses(178, 71, 194, 65, 6, 5, 5.2, 1)
            self.lamp(391, 30, 93, 61, 0.27)
            self.lights(m, 28, 115, 115, 212, 11 * max(0, t - 0.45) ** 2)
        elif k == "D04":
            m = poly(0, 5, 15, 16, 16, 224, 13, 244, 8, 253, 0, 261)
            m = m + poly(
                160, 26, 215, 59, 215, 83, 218, 101, 205, 104, 208, 129, 198, 141, 196, 175, 188, 211, 160, 226
            )
            self.lights(m, 162, 195, 78, 198, t * 233)
            self.lamp(140, 169, 27, 26, 0.65, hot)
            self.shine(poly(122, 83, 155, 93, 155, 152, 122, 152), 139, 115, 65, 6.1, 1, 0.52, 10)
            self.shine(
                poly(214, 114, 234, 109, 254, 116, 247, 144, 220, 133), 234, 127, 52, 8.4, 2.1, 0.44, 9
            )
        elif k == "D06":
            m = poly(
                278,
                157,
                280,
                139,
                334,
                116,
                339,
                72,
                446,
                43,
                462,
                263,
                349,
                216,
                326,
                186,
                294,
                173,
                281,
                174,
            )
            self.lights(m, 347, 453, 97, 221, 328 * t)
            self.cups((264, 287, 20, -7), (358, 248, 17, 8))
            self.lamp(62, 176, 59, 71, 0.41)
        elif k == "E01":
            m = poly(46, 0, 104, 0, 124, 13, 124, 84, 46, 151)
            self.lights(m, 51, 119, 31, 101, 342 * t)
            self.glasses(259, 111, 285, 102, 9, 7, 5.6, 1.1)
            self.shine(poly(0, 248, 99, 198, 103, 212, 0, 269), 51, 231, 151, 4.3, 0.3, 0.6, 16)
            self.lamp(293, 8, 88, 75, 0.36)
        elif k == "E02":
            m = poly(303, 120, 339, 89, 345, 44, 442, 14, 450, 101, 451, 269, 313, 210, 314, 187, 303, 157)
            self.lights(m, 349, 450, 96, 220, 316 * t)
            self.lamp(108, 149, 64, 66, 0.41)
            self.shine(oval(290, 100, 6, 9, 0.66), 290, 100, 23, 3.7, 0.8, 0.57, 4)
        elif k == "E03":
            m = poly(245, 177, 308, 154, 480, 141, 500, 153, 505, 167, 505, 314, 245, 238, 253, 212, 243, 208)
            self.lights(m, 319, 502, 175, 275, 399 * t)
            self.glasses(205, 149, 225, 152, 8, 5, 5.4, 0.5)
            self.lamp(110, 146, 60, 66, 0.36)
            self.lamp(212, 188, 32, 51, 0.22, hot)
        elif k == "E04":
            self.blink(
                [4.4, 10.3, 17.7, 21.9],
                136,
                485,
                [
                    (
                        (113, 109, 119, 99, 130, 93, 140, 95, 147, 100, 129, 104),
                        (114, 109, 129, 101, 146, 100),
                        9,
                    ),
                    (
                        (191, 88, 200, 84, 208, 87, 215, 94, 201, 91),
                        (192, 88, 203, 91, 214, 94),
                        6,
                    ),
                ],
                0.36,
            )
            m = poly(200, 98, 365, 3, 446, 0, 455, 60, 458, 280, 207, 197, 201, 184)
            self.lights(m, 205, 454, 92, 232, 351 * t)
            self.lamp(112, 148, 72, 61, 0.27)
            # A translation of the entire image, including the hand and blanket.
            jolt = sum(beat(t, t0, 0.52) * sin((t - t0) * 13) for t0 in (2.3, 6.85, 14.62, 19.29))
            dy = self.f * (1.52 * sin(t * 4.9) + 0.65 * sin(t * 8.9) + 3.6 * jolt)
            self.pic = cv.filter2D(
                self.pic,
                -1,
                np.float32([[dy % 1], [1 - dy % 1]]),
                anchor=(0, 1),
                borderType=cv.BORDER_REPLICATE,
            )
            shift = int(np.floor(dy))
            if shift:
                self.pic = np.take(self.pic, np.clip(np.arange(1080) - shift, 0, 1079), axis=0)
        else:
            raise KeyError(k)

    def lights(self, mask, left, right, top, bottom, distance):
        # Distant lit windows move behind faster trackside lamps. The two strips are
        # drawn once. Only glass pixels are blended back into the archive painting.
        if not hasattr(self, "track"):
            x, y, w, h = cv.boundingRect(np.uint8(mask > 0.01))
            b = np.s_[y : y + h, x : x + w]
            self.track = (b, mask[b])
            self.layers = []
            for near in (False, True):
                line = top + (bottom - top) * (0.49 if near else 0.25)
                canvas = np.zeros((h, 1200, 3), np.uint8)
                for a, c, d, e, g, r in self.seeds[100 * near : 100 * near + (22 if near else 63)]:
                    u = round(20 + a * 1150)
                    v = round(line - y + (c - 0.5) * (12 if near else 29))
                    col = (244, 207, 157) if d < 0.32 else (121, 200, 255)
                    if near:
                        length = int(5 + 19 * e)
                        cv.line(canvas, (u, v), (u + length, v), col, 2 + int(2 * g))
                    else:
                        for i in range(1 + int(4 * e)):
                            for j in range(1 + int(5 * g)):
                                if self.rng.random() > 0.42:
                                    cv.line(
                                        canvas, (u + i * 6, v + j * 5), (u + i * 6 + 3, v + j * 5), col, 1
                                    )
                soft = cv.GaussianBlur(canvas, (25, 13), 6, 3)
                lit = cv.addWeighted(cv.GaussianBlur(canvas, (7, 3), 1.45, 0.55), 0.88, soft, 1.43, 0)
                self.layers.append(cv.repeat(lit, 1, 2))
            strip = cv.resize(
                self.src[3 * y : 3 * (y + h), 3 * left : 3 * right],
                (right - left, h),
                interpolation=cv.INTER_AREA,
            )
            self.base = strip.mean(axis=1).astype("uint8")
            self.base = np.repeat(self.base[:, None, :], w, axis=1)
            self.far = ease((Y[b] - top + 9) / 17) * ease((bottom - Y[b]) / 19)
            if self.key == "D05":
                self.far *= ease((Y[b] - 114) / 19)
            elif self.key in ("D06", "E02", "E03"):
                self.far *= ease((X[b] - left + 9) / 18)
        b, pane = self.track
        assert pane.max() <= 1.001
        w = pane.shape[1]
        factor = self.f * (ease(distance / 27) if self.key == "D05" else 1)
        if not factor:
            return
        scene = self.base.copy()
        for strip, speed in zip(self.layers, (0.173, 1)):
            pos = int(distance * speed) % 1200
            cv.add(scene, strip[:, pos : pos + w], scene)
        if self.key == "D05":
            u = (X[b] + distance) % 105
            pole = beat(u, 42, 6) * ease((Y[b] - 116) / 17) * ease((207 - Y[b]) / 28)
            cv.add(scene, cv.merge([np.uint8(pole * c) for c in (69, 104, 135)]), scene)
        dst = self.pic[scaled(b)]
        opacity = cv.resize(pane * self.far * float(0.86 * factor), dst.shape[1::-1])
        cv.blendLinear(dst, cv.resize(scene, dst.shape[1::-1]), 1 - opacity, opacity, dst)
        u = (X[b] + distance) % 547
        self.paint(pane * (0.105 * beat(u, 143, 28) + 0.065 * beat(u, 185, 12)) * factor, (208, 237, 255), b)

    def izumo(self):
        k = self.key
        if k == "F01":
            self.breeze(-18, -10, 688, 382, 1 - oval(123, 185, 69, 71, 0.81), 24, 1.13, 1.3)
            self.shine(
                poly(171, 165, 354, 127, 488, 144, 493, 205, 174, 210), 326, 173, 385, 4.2, 0.8, 0.36, 37
            )
            self.lamp(410, 207, 43, 22, 0.63, hot)
        elif k == "F02":
            self.breeze(-18, -14, 675, 382, 1 - oval(274, 109, 155, 106, 0.77), 18, 1.26, 1.35)
            self.glasses(214, 122, 235, 111, 7, 7, 5.2, 0.77)
            self.sun(58, 214, 125, 131, 0.39)
        elif k == "F03":
            self.breeze(
                0,
                0,
                178,
                218,
                poly(25, 19, 148, 90, 145, 184, 124, 162, 133, 116, 107, 78, 68, 74, 28, 120),
                10,
                0.81,
            )
            self.breeze(229, 68, 108, 132, poly(236, 88, 330, 88, 328, 186, 236, 186), 8, 0.73)
            self.shine(poly(443, 124, 639, 81, 639, 173, 444, 176), 534, 139, 284, 7.7, 2.2, 0.28, 30)
            self.sun(440, 265, 171, 115, 0.33)
        elif k == "F04":
            self.blink(
                [1.4, 3.6],
                396,
                367,
                [
                    (
                        (148, 201, 157, 180, 176, 158, 187, 153, 207, 166, 194, 177, 176, 190),
                        (151, 198, 179, 193, 205, 166),
                        20,
                    ),
                    (
                        (252, 131, 253, 107, 262, 91, 276, 85, 281, 95, 278, 111, 263, 121),
                        (253, 129, 271, 119, 279, 95),
                        15,
                    ),
                ],
            )
            self.glasses(370, 135, 420, 128, 16, 10, 5.8, 0.31)
            self.breeze(-17, -9, 106, 237, poly(0, 0, 69, 0, 69, 231, 0, 230), 8, 0.9)
            self.lamp(300, 45, 95, 86, 0.31)
        elif k == "F05":
            pane = poly(51, 41, 341, 63, 344, 183, 263, 205, 70, 216, 30, 150) * (
                1 - oval(237, 72, 62, 23, 0.94)
            )
            self.breeze(18, 26, 348, 198, pane, 20, 1.04, 1.07)
            self.sun(155, 126, 141, 124, 0.31)
            self.shine(oval(238, 75, 49, 16, 0.71), 237, 75, 112, 7.5, 1.4, 0.34, 18)
        elif k in ("F06", "H01"):
            shield = oval(448, 109, 96, 79, 0.86) if k == "F06" else oval(321, 250, 65, 59, 0.82)
            self.breeze(-18, -18, 684, 396, 1 - shield, 20, 1.12, 0.92)
            self.sun(67, 193, 151, 183, 0.36)
            self.sun(351, 282, 150, 81, 0.31)
        elif k.startswith("G"):
            self.inn()
        else:
            self.excursion()

    def inn(self):
        k, t = self.key, self.t
        if k == "G01":
            self.breeze(-16, -12, 643, 390, n=27, scale=1.21, wind=1.28)
            water = poly(
                470,
                273,
                511,
                274,
                490,
                301,
                460,
                311,
                386,
                308,
                356,
                327,
                336,
                356,
                247,
                350,
                284,
                339,
                302,
                310,
                361,
                300,
                387,
                281,
            )
            self.waves(water, 0.78)
            self.mist(367, 276, 139, 59, 0.4)
            self.sun(195, 160, 181, 189, 0.34)
        elif k == "G02":
            self.cups((264, 298, 23, -14), (481, 276, 24, 8))
            self.breeze(
                244, -12, 201, 245, poly(268, 0, 432, 0, 432, 208, 292, 219, 282, 126, 258, 88), 16, 0.83
            )
            self.waves(poly(292, 208, 340, 196, 394, 171, 427, 170, 404, 209, 292, 222), 0.57)
            self.lamp(48, 223, 62, 81, 0.48)
            self.sun(546, 192, 87, 110, 0.32)
        elif k == "G03":
            self.mist(100, 257, 148, 115, 0.59)
            self.mist(449, 238, 181, 103, 0.44)
            self.mist(255, 328, 237, 72, 0.33)
            self.breeze(313, -14, 354, 199, poly(342, 0, 639, 0, 639, 146, 346, 142), 10, 0.93, 1.09)
            self.waves(poly(350, 169, 630, 167, 630, 192, 483, 184, 405, 201, 352, 185), 0.52)
            # Travelling highlights follow the three painted water threads.
            for j, x in enumerate((301, 316, 329)):
                q = (t * 2.1 + j * 0.39) % 1
                self.paint(oval(x, 309, 5, 19, 0.41) * beat(Y, 290 + q * 39, 7) * 0.84)
            area = np.s_[305:360, 157:493]
            r = np.hypot((X[area] - 316) * 0.19, Y[area] - 326)
            a = ease(1 - abs(r - 2 - (t * 13) % 32) / 1.5) * ease((36 - r) / 18) * ease((Y[area] - 311) / 12)
            self.paint(a * 0.67, hot, area)
        elif k == "G04b":
            self.steam(174, 187, 18, 58, 13, 0.61)
            self.steam(440, 289, 24, 72, 7, 0.57, 0.86)
            self.steam(436, 289, 14, 51, -9, 0.35, 1.14)
            garden = poly(97, 0, 402, 0, 402, 149, 356, 159, 357, 132, 358, 107,
                          331, 72, 287, 62, 264, 95, 260, 158, 194, 183, 166, 117, 138, 75, 94, 69)
            self.breeze(92, -12, 316, 206, garden, 17, 0.85, 0.61)
            self.waves(poly(354, 172, 397, 174, 393, 197, 354, 207, 347, 191), 0.71)
            self.sun(589, 151, 74, 105, 0.28)
            self.glasses(133, 110, 152, 105, 7, 5, 9.3, 1.1)
        elif k in ("G04", "G05"):
            self.lamp(48, 230, 70, 84, 0.45)
            self.sun(572, 200, 106, 109, 0.3)
            if k == "G04":
                self.cups((259, 320, 22, -8), (330, 307, 20, 10))
                mask = poly(
                    87,
                    0,
                    401,
                    0,
                    401,
                    222,
                    278,
                    233,
                    276,
                    125,
                    270,
                    77,
                    259,
                    24,
                    225,
                    22,
                    209,
                    73,
                    206,
                    244,
                    87,
                    254,
                )
                self.waves(
                    poly(268, 227, 341, 196, 391, 179, 389, 196, 343, 220, 345, 229, 268, 238)
                    + poly(94, 241, 154, 230, 209, 220, 209, 241, 97, 254),
                    0.63,
                )
            else:
                self.cups((120, 316, 26, 17), (336, 310, 21, -14))
                mask = poly(
                    82,
                    0,
                    399,
                    0,
                    399,
                    162,
                    347,
                    193,
                    322,
                    208,
                    285,
                    152,
                    272,
                    135,
                    257,
                    81,
                    213,
                    60,
                    177,
                    76,
                    156,
                    135,
                    115,
                    154,
                    85,
                    218,
                )
                self.waves(poly(303, 183, 355, 172, 381, 174, 341, 214, 314, 217), 0.61)
                self.blink(
                    [2.1, 6.8, 10.7, 15.1, 16.3, 20.4],
                    1126,
                    262,
                    [
                        (
                            (174, 96, 181, 86, 193, 86, 204, 95, 209, 113, 183, 108),
                            (176, 95, 187, 108, 207, 112),
                            15,
                        ),
                        (
                            (247, 127, 254, 114, 264, 111, 278, 116, 294, 136, 272, 136, 256, 133),
                            (249, 127, 268, 138, 292, 135),
                            16,
                        ),
                    ],
                )
                self.glasses(225, 173, 253, 161, 10, 6)
            self.breeze(76, -10, 337, 278, mask, 21, 0.99)
        else:
            raise KeyError(k)

    def excursion(self):
        k, t = self.key, self.t
        if k == "H01b":
            self.surf()
        elif k == "H02":
            self.breeze(260, -14, 180, 210, poly(280, 0, 423, 0, 423, 180, 296, 166, 295, 55), 14, 0.89, 0.9)
            self.sun(520, 230, 143, 186, 0.41)
            self.lamp(73, 37, 91, 89, 0.32)
            self.shine(poly(252, 277, 356, 274, 353, 318, 253, 324), 307, 300, 150, 7.1, 1.25, 0.37, 14)
        elif k == "H02b":
            pane = poly(175, 0, 435, 0, 435, 134, 411, 128, 400, 60, 388, 32,
                        365, 16, 321, 17, 278, 69, 300, 144, 268, 157, 265, 98, 246, 56, 184, 31)
            self.breeze(159, -9, 289, 174, pane, 14, 0.86, 0.73)
            self.sun(566, 282, 142, 110, 0.36)
            self.steam(229, 216, 19, 69, 22, 0.65)
            self.steam(238, 216, 12, 51, 3, 0.37, 1.21)
            self.steam(310, 295, 19, 54, -11, 0.49)
            self.glasses(321, 104, 352, 94, 10, 7, 8.4, -1.2)
            self.shine(oval(223, 256, 25, 12), 223, 256, 64, 9.6, 2.1, 0.35, 7)
        elif k == "H03":
            self.skiff()
            self.lamp(434, 145, 110, 84, 0.23)
            self.waves(
                poly(199, 197, 635, 192, 638, 304, 544, 288, 489, 329, 392, 317, 276, 252, 197, 231),
                0.28,
                (134, 193, 255),
            )
            self.waves(oval(431, 265, 77, 81, 0.38), 0.8, (174, 246, 255))
        elif k == "J01":
            self.shine(
                poly(308, 16, 376, 0, 376, 260, 308, 234) + poly(405, 0, 639, 0, 639, 322, 405, 263),
                484,
                156,
                490,
                9,
                1.8,
                0.23,
                45,
            )
            self.shine(
                poly(417, 172, 451, 158, 584, 158, 611, 164, 581, 178, 428, 182),
                510,
                170,
                250,
                7.1,
                2.1,
                0.69,
                23,
            )
            self.sun(297, 294, 161, 112, 0.29)
            self.lamp(632, 168, 7, 6, 0.88, hot)
        elif k == "J02":
            a = np.s_[42:233, 410:513]
            pane = poly(
                441,
                55,
                470,
                49,
                483,
                67,
                496,
                119,
                503,
                184,
                502,
                218,
                489,
                228,
                454,
                222,
                437,
                207,
                425,
                182,
                418,
                105,
                431,
                96,
                423,
                79,
            )
            density = cv.remap(
                noise(), X[a] * 0.92 + 14 * t, Y[a] * 1.87 + 37, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT
            )
            cloud = ease((density - 0.47) * 5.3) * ease((Y[a] - 92) / 33)
            self.paint(cloud * pane[a] * 0.82, hot, a)
            self.lamp(461, 99, 104, 136, 0.32, hot)
            self.shine(oval(399, 121, 5, 7, 0.7), 399, 121, 18, 8.2, 1.9, 0.44, 4)
            self.sun(211, 54, 135, 88, 0.2)
        else:
            raise KeyError(k)

    def surf(self):
        # The foam and the leading edge of the wave are the only moving pixels.
        # Leave a margin around the couple, the rock and their reflections.
        if not hasattr(self, "sea"):
            water = poly(0, 199, 87, 199, 87, 251, 0, 242) + poly(
                266,
                220,
                281,
                211,
                312,
                212,
                331,
                221,
                535,
                225,
                556,
                211,
                639,
                211,
                639,
                359,
                501,
                334,
                385,
                290,
                256,
                278,
            )
            water += poly(569, 187, 639, 187, 639, 214, 596, 216)
            b = np.s_[184:360, 0:640]
            yy, xx = Y[b], X[b]
            shore = 224 + 0.00032 * xx**2
            self.sea = (
                b,
                cv.GaussianBlur(np.minimum(water[b], 1), (21, 21), 4),
                (yy - shore) * 0.049 + 0.43 * np.sin(xx * 0.037),
                ease((yy - 210) / 61),
            )
        b, mask, phase, depth = self.sea
        t = self.t
        q = phase - 1.67 * t
        crest = np.sin(q) + 0.21 * np.sin(1.65 * q + 0.4 * t)
        dy = mask * (1.45 + 3.3 * depth) * crest * self.f
        dest = self.pic[scaled(b)]
        if not hasattr(self, "uv"):
            self.uv = np.indices(dest.shape[:2], dtype="f")
        yy, xx = self.uv
        dest[:] = cv.remap(
            self.src,
            xx,
            yy + 552 + cv.resize(dy * 3, dest.shape[1::-1]),
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
        self.paint(mask * ease((crest - 0.64) * 2.1) * (0.11 + 0.28 * depth), hot, b)
        self.waves(
            poly(272, 185, 329, 185, 315, 210, 275, 217) + poly(568, 180, 639, 180, 639, 216, 598, 213), 0.62
        )

    def skiff(self):
        # Start upstream of the painted position. Extract hull and reflection at
        # original resolution. Reconstruct the narrow gap from adjacent ripples.
        if not hasattr(self, "boat"):
            source = self.src[556:683, 1536:].copy()
            yy, xx = np.indices(source.shape[:2], dtype="f")
            patch = self.src[677:740, 1536:][np.arange(127) % 63].copy()
            patch = cv.GaussianBlur(patch, (21, 3), 3.8)
            hull = cv.fillPoly(
                np.zeros_like(xx),
                [
                    np.int32(
                        [
                            (38, 51), (116, 60), (119, 51), (128, 46),
                            (128, 34), (138, 30), (149, 43), (149, 61),
                            (157, 61), (157, 55), (174, 55), (175, 68),
                            (169, 79), (53, 79),
                        ]
                    )
                ],
                1,
            )
            alpha = cv.GaussianBlur(hull, (5, 5), 0.86)
            # Separate the warm, translucent wake from the dark silhouette.
            wake = ease((xx - 31) / 23) * ease((410 - xx) / 130) * ease((yy - 61) / 8) * ease((113 - yy) / 22)
            wake += ease(1 - ((xx - 137) / 20) ** 2 - ((yy - 87) / 23) ** 2)
            wake = np.minimum(1, wake)
            clear = cv.GaussianBlur(cv.dilate(hull, np.ones((9, 9), np.uint8)), (9, 9), 1.7)
            clean = np.maximum(clear, wake)[:, :, None]
            plate = np.uint8(source * (1 - clean) + patch * clean)
            self.boat = (
                plate,
                source,
                alpha[:, :, None],
                np.clip(source.astype("f") - patch, -70, 40) * wake[:, :, None],
            )
        plate, src, alpha, trail = self.boat
        q = self.t / ((round(CUTS[IDS["H03"]]["longest_sec"] * 30) - 1) / 30)
        offset = 181 * (1 - q)
        base = self.pic[556:683, 1536:]
        base[:] = plate
        x = int(offset)
        dst = base[:, x:]
        frac = offset - x
        moving = src * alpha + trail * (1 - alpha)
        layer = cv.filter2D(moving, -1, np.float32([[frac, 1 - frac]]), anchor=(1, 0))
        matte = cv.filter2D(alpha, -1, np.float32([[frac, 1 - frac]]), anchor=(1, 0))
        dst[:] = np.clip(dst * (1 - matte[:, :dst.shape[1], None]) + layer[:, :dst.shape[1]], 0, 255)
        if self.f < 1:
            cv.addWeighted(base, self.f, self.src[556:683, 1536:], 1 - self.f, 0, base)

    def return_home(self):
        k, t = self.key, self.t
        if k == "K01":
            self.cups((95, 47, 24, -18), (177, 47, 25, 14))
            self.shine(poly(156, 234, 226, 234, 226, 256, 156, 256), 191, 246, 98, 4.8, 1.35, 0.63, 19)
            for i, x in enumerate((107, 181, 247, 321, 389, 457, 531)):
                self.paint(
                    oval(x, 156, 64, 119, 0.35) * beat(t, 0.54 + i * 0.52, 0.77) * 0.62, (193, 244, 255)
                )
        elif k == "K02":
            self.home(326, 58)
            self.cups((116, 261, 22, -10), (424, 210, 20, 12))
            self.glasses(202, 159, 232, 151, 10, 4, 7, 1.5)
            # First ticket, lunch and memo, taxi, inn, food and gifts, flight.
            # Pauses in the recorded list fall at 8.7, 10.9, 13.6 and 16.9 s.
            for x, mid, width in [
                (181, 1.9, 1.9),
                (218, 7.9, 1.2),
                (397, 8.12, 1),
                (254, 10, 1.3),
                (291, 12.5, 1.44),
                (327, 15.6, 1.85),
                (361, 18.75, 1.55),
            ]:
                amount = beat(t, mid, width)
                if amount:
                    self.paint(oval(x, 272, 32, 41, 0.54) * amount * 0.83, (224, 251, 255))
            self.shine(oval(330, 210, 37, 12, 0.39), 330, 210, 90, 22, -10, 0.64, 8)
        elif k == "K02b":
            self.home(328, 56)
            self.cups((155, 282, 24, 13), (505, 300, 26, -11))
            self.glasses(175, 132, 198, 124, 8, 6, 8.7, 0.1)
            self.glasses(395, 190, 424, 182, 10, 4, 7.3, -0.7)
            self.shine(poly(349, 220, 356, 219, 369, 256, 360, 255),
                       358, 239, 54, 9.4, 2.7, 0.59, 7)
            # Pick out the plan, then the actual expenses in narration order.
            if not hasattr(self, "paper"):
                gray = cv.cvtColor(self.src, cv.COLOR_BGR2GRAY)
                ink = cv.resize(gray, (640, 360), interpolation=cv.INTER_AREA)
                self.paper = ease((cv.erode(ink, np.ones((3, 3), np.uint8)).astype("f") - 181) / 42)
            for x, mid in ((291, 4.2), (365, 7.2), (291, 9.8), (365, 11.8)):
                if abs(t - mid) < 1.33:
                    self.paint(self.paper * oval(x, 305, 34, 33, 0.6) * beat(t, mid, 1.33) * 0.59, hot)
        elif k == "K03":
            self.home()
            self.cups((23, 327, 34, 8), (601, 327, 34, -18))
            self.glasses(205, 144, 225, 135, 8, 6, 7.1, 1.8)
            self.blink(
                [1.76, 6.4, 11.3, 16.9],
                976,
                335,
                [
                    (
                        (187, 99, 194, 94, 205, 100, 214, 112, 218, 130, 201, 125, 191, 117),
                        (189, 102, 195, 121, 216, 127),
                        15,
                    ),
                    (
                        (260, 153, 268, 138, 279, 136, 294, 144, 310, 165, 282, 165, 267, 160),
                        (262, 153, 283, 169, 307, 164),
                        17,
                    ),
                ],
            )
        elif k == "K05":
            self.home()
            self.cups((244, 221, 19, 16), (457, 179, 20, 24))
            self.glasses(439, 147, 456, 139, 7, 4, 7.7, 1.2)
            self.paint(oval(345, 123, 69, 52) * 0.31 * beat(t, 10.65, 2.57), gold)
        elif k == "L01":
            self.cups((259, 267, 24, 11), (475, 311, 30, 16))
            self.home()
            self.blink(
                [2.2, 6.8],
                996,
                305,
                [
                    (
                        (177, 172, 180, 153, 188, 147, 201, 147, 219, 157, 200, 168),
                        (179, 171, 199, 170, 216, 157),
                        16,
                    ),
                    (
                        (264, 140, 261, 124, 266, 113, 278, 109, 292, 110, 310, 116, 292, 126),
                        (265, 138, 286, 134, 308, 116),
                        17,
                    ),
                ],
            )
            self.paint(oval(351, 207, 30, 22) * (0.38 + 0.41 * beat(t, 4.8, 2.9)), gold)
            self.shine(poly(340, 174, 373, 178, 362, 248, 326, 247), 350, 211, 90, 8.1, 0.73, 0.39, 11)
        elif k == "L02":
            self.lamp(374, 51, 89, 81, 0.35)
            self.shine(poly(299, 98, 403, 96, 382, 323, 270, 318), 332, 203, 227, 10.1, 1.24, 0.29, 31)
            self.paint(oval(343, 192, 64, 58) * (0.28 + 0.48 * beat(t, 6.7, 4.4)), (173, 241, 255))
            self.shine(poly(168, 139, 196, 120, 191, 142, 165, 172), 180, 146, 39, 7.9, 0.29, 0.62, 8)
        elif k == "L02b":
            self.home(325, 56)
            self.glasses(189, 110, 213, 116, 9, 6, 8.1, -2.2)
            self.motes(260, 90, 51, 74, 23)
            cover = poly(130, 173, 233, 149, 240, 176, 231, 187, 234, 207, 250, 210,
                         259, 270, 198, 282, 219, 262, 210, 242, 163, 262, 150, 275)
            self.shine(cover, 195, 218, 189, 11.2, -3.4, 0.41, 20)
            for x in (155, 182):
                self.paint(oval(x, 237, 13, 9) * (0.24 + 0.59 * beat(t, 9.6, 2.1)), gold)
            self.lamp(499, 309, 101, 61, 0.25)
        elif k == "L03":
            self.home(317, 56)
            self.cups((118, 302, 32, -17), (494, 302, 33, 11))
            self.glasses(218, 152, 240, 142, 9, 7, 6.8, 1.9)
            self.glasses(354, 190, 378, 182, 10, 5, 7.3, 0.4)
            self.shine(oval(348, 255, 9, 24, 0.64), 348, 255, 63, 7.4, 2.6, 0.53, 7)
        elif k == "L04":
            self.home(313, 49)
            self.cups((143, 211, 29, 9), (480, 211, 31, -14))
            self.shine(
                poly(194, 306, 228, 293, 430, 296, 439, 322, 215, 325), 318, 310, 293, 9, 0.24, 0.53, 23
            )
        else:
            raise KeyError(k)


if __name__ == "__main__":
    main()
