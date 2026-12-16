"""第7話の本編用クリップ。PyAV、OpenCV、NumPyを使用。

全場面は python astra_motion.py、個別なら python astra_motion.py B04 G02b。
ASTRA_REVIEW=1 を付けると、各動画から4コマを _work/ep07_motion に保存する。
元の絵と同じ構図に戻し、最後の1コマを本編側で延長できるようにする。
"""

import json
import os
import sys
import time
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "_work/ep07_motion"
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
    return cv.GaussianBlur(m, (7, 7), 1)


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
    with TemporaryDirectory(dir=WORK) as d:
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
            review = os.environ.get("ASTRA_REVIEW") == "1"
            samples = []
            for i, frame in enumerate(movie.decode(v)):
                if i == n - 1 or (review and i in (12, round(0.36 * n), round(0.74 * n))):
                    pic = frame.to_ndarray(format="bgr24")
                    samples.append(cv.resize(pic, (384, 216), interpolation=cv.INTER_AREA))
            err = cv.absdiff(pic, src).mean()
            assert i == n - 1 and err < 5, (i, err)
            if review and not cv.imwrite(str(WORK / f"{key}.jpg"), np.hstack(samples), [1, 95]):
                raise OSError(key)
        tmp.replace(ROOT / "clips" / f"{name}.mp4")
        print(key, n, size, crf, round(err, 2), round(time.monotonic() - start, 1), flush=True)


def main():
    WORK.mkdir(exist_ok=True, parents=True)
    (ROOT / "clips").mkdir(exist_ok=True)
    for k in sys.argv[1:] or IDS:
        encode(k, 19 if k in ("F02", "F03", "J04") else 17)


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

    def snow(self, mask, left, top, w, h, n=90):
        m = np.zeros_like(X)
        t = self.t
        for a, b, c, d, e, _ in self.seeds[:n]:
            x = left + (a * w + 12 * c * t + 5 * sin(d * 7 + t * (1 + e))) % w
            y = top + (b * h + (19 + 35 * c) * t) % h
            cv.circle(m, (int(x * 16), int(y * 16)), int(9 + 18 * c * c), 0.48 + 0.51 * c, -1, shift=4)
        self.paint(mask * cv.GaussianBlur(m, (5, 5), 0.71))

    def frame(self, i, n):
        self.t = i / 30
        self.f = float(ease((n - 1 - i) / 17))
        self.pic = self.src.copy()
        if self.f:
            self.scene()
        return self.pic

    def scene(self):
        k, t = self.key, self.t
        if k == "A01":
            self.steam(91, 211, 37, 85, 13, 0.81)
            self.steam(173, 172, 32, 78, -12, 0.71)
            self.lamp(440, 86, 55, 51, 0.42)
            self.shine(
                poly(481, 219, 530, 214, 547, 224, 586, 219, 630, 301, 560, 310, 545, 285, 510, 289),
                553,
                260,
                209,
                7.6,
                1.35,
                0.19,
                26,
            )
            self.shine(poly(235, 198, 281, 196, 292, 200, 246, 205), 262, 200, 63, 7.4, 3, 0.45, 12)
        elif k in ("A02", "A03"):
            pane = poly(0, 0, 44, 6, 44, 104, 0, 101) + poly(55, 8, 105, 18, 105, 104, 55, 104)
            self.snow(pane, -8, -6, 125, 120)
            self.lamp(366 if k == "A02" else 403, 127, 29, 31, 0.38)
            if k == "A02":
                self.steam(91, 276, 27, 72, -9, 0.83)
                self.steam(448, 236, 27, 63, 11, 0.68)
                stream = poly(440, 224, 443, 223, 446, 237, 444, 237)
                self.paint(stream * (0.22 + 0.64 * ease(np.sin(Y * 1.05 - 18 * t))))
                self.glasses(224, 120, 248, 110, 10, 6)
            else:
                self.steam(84, 288, 33, 76, -18, 0.81)
                self.glasses(290, 153, 331, 149, 17, 8, 5.9, 2.15)
                self.shine(oval(426, 107, 22, 18, 0.7), 426, 107, 60, 3.3, 1, 0.4, 9)
                self.sweat()
        elif k == "A04":
            for j, x in enumerate((145, 392)):
                self.shine(
                    poly(
                        x + 3,
                        112,
                        x + 95,
                        112,
                        x + 98,
                        183,
                        x + 71,
                        184,
                        x + 88,
                        242,
                        x + 14,
                        242,
                        x + 29,
                        186,
                        x,
                        186,
                    ),
                    x + 50,
                    174,
                    207,
                    7.75,
                    2.44 - j * 0.65,
                    0.24,
                    25,
                )
            self.lamp(560, 29, 197, 145, 0.23, hot)
            self.shine(oval(135, 18, 32, 10), 135, 18, 81, 5.4, 1, 0.62, 12)
        elif k == "A05":
            screen = poly(21, 66, 144, 75, 144, 157, 20, 161)
            for j, col in enumerate([(255, 167, 215), (153, 210, 255), (247, 208, 255)]):
                beam = beat(X, 38 + j * 39 + (155 - Y) * 0.64 * sin(t * 2.1 + j * 2), 19)
                self.paint(screen * (0.29 * beam + 0.09 * (1 + sin(t * 3 + j * 2))), col)
            self.lamp(154, 107, 71, 94, 0.24, (255, 219, 194))
            self.steam(142, 187, 19, 48, 6)
            self.steam(377, 178, 24, 53, -7)
        else:
            self.spring()

    def sweat(self):
        # Move the upper bead down its short path once, keeping the ink at rest afterwards.
        if self.t >= 2.25:
            return
        area = self.pic[338:411, 770:801]
        if not hasattr(self, "drop"):
            m = cv.fillPoly(
                np.zeros(area.shape[:2], "uint8"),
                [np.int32([(15, 22), (23, 51), (20, 65), (9, 65), (6, 54)])],
                255,
            )
            skin = cv.inpaint(area, m, 4, cv.INPAINT_NS)
            self.drop = skin, area.astype("f") - skin
        skin, delta = self.drop
        area[:] = skin
        offset = 18 * (1 - ease((self.t - 0.5) / 1.75))
        d = cv.getRectSubPix(delta, (31, 73), (15, 36 + float(offset)))
        cv.add(area, d, area, dtype=cv.CV_8U)

    def breeze(self, x, y, w, h, mask=None, n=14, kind="pink", scale=1, wind=0.52):
        # Each petal tumbles with its own orientation and descent rate.
        t = self.t
        for a, b, c, d, e, g in self.seeds[:n]:
            fall = t * (25 + 31 * c)
            phi = t * (1.85 + e) + 6 * g
            u = x + (a * w + fall * wind + 12 * sin(phi) + 5 * cos(t * 1.5)) % w
            v = y + (b * h + fall + 4 * sin(phi * 1.2)) % h
            alpha = 0.94 * self.f * ease(min(u - x, x + w - u, v - y, y + h - v) / 12)
            if mask is not None:
                alpha *= mask[int(v) % 360, int(u) % 640]
            if alpha < 0.01 or not (0 <= u < 640 and 0 <= v < 360):
                continue
            r = (2.1 + 3.2 * c) * scale
            if kind == "pink":
                color = (219 + 21 * d, 168 + 61 * d, 255)
            elif kind == "maple":
                color = (31 + 25 * d, 61 + 117 * d, 194 + 51 * d)
            else:
                color = (54 + 34 * d, 139 + 62 * d, 99 + 96 * d)
            area = box(int(u), int(v), int(r + 3), int(r + 3))
            dst = self.pic[scaled(area)]
            angle = phi * 0.9 + sin(phi) + a * 6
            p = (3 * (u - area[1].start), 3 * (v - area[0].start))
            turn = 0.2 + 0.48 * abs(sin(phi * 1.4))
            xy = np.array(
                [
                    [-1, 0],
                    [-0.48, -0.74],
                    [0.12, -1],
                    [0.8, -0.6],
                    [0.94, -0.25],
                    [0.63, 0],
                    [1, 0.32],
                    [0.6, 0.82],
                    [0, 1],
                    [-0.51, 0.67],
                ]
            )
            if kind != "pink":
                xy = np.array([[-1, 0], [-0.34, -0.77], [0.15, -1], [1, 0], [0.12, 0.8], [-0.32, 0.94]])
            mat = 3 * r * np.array([[cos(angle), sin(angle)], [-turn * sin(angle), turn * cos(angle)]])
            points = np.int32((p + xy @ mat) * 16)
            overlay = dst.copy()
            cv.fillPoly(overlay, [points], color, cv.LINE_AA, 4)
            cv.polylines(overlay, [points], True, tuple(z * 0.83 for z in color), 1, cv.LINE_AA, 4)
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

    def spray(self, x, y, end, h, spread):
        t = self.t
        b = box(x, y, abs(end - x) + spread + 14, h + 6)
        m = np.zeros_like(X[b])
        for a, c, d, e, g, q in self.seeds[:135]:
            f = (a + t * (1.8 + q)) % 1
            u = x + (c - 0.5) * 7 + (end - x + spread * (2 * c - 1)) * f
            v = y + 6 * d + f * (h - 6 * d) * (0.35 + 0.65 * f)
            px = 16 * (u - b[1].start)
            py = 16 * (v - b[0].start)
            cv.line(
                m,
                (int(px), int(py)),
                (int(px + 0.43 * (end - x + spread * (2 * c - 1))), int(py + 0.58 * h * f)),
                0.5 + 0.5 * e,
                1,
                shift=4,
            )
        self.paint(cv.GaussianBlur(m, (3, 3), 0.51), hot, b)

    def circles(self, marks):
        # Reveal only the painted red ink, leaving the pen, fingers and grid intact.
        for x, y, w, h, start in marks:
            if self.t >= start + 0.54:
                continue
            b = box(x, y, w, h)
            dst = self.pic[scaled(b)]
            if not hasattr(self, "ink"):
                self.ink = {}
            if x not in self.ink:
                blue, green, red = cv.split(dst.astype("f"))
                mask = np.uint8((red - green > 69) & (red - blue > 75)) * 255
                mask = cv.dilate(mask, np.ones((7, 7), "uint8"))
                # Estimate the paper tone from nearby clean pixels; preserve the printed grid.
                if self.key == "B04" and x == 90:
                    # Keep the tip, including its tapered edge below the ink.
                    yy, xx = np.indices(mask.shape)
                    mask[(yy >= 43) & (xx >= 25 + np.maximum(0, yy - 47))] = 0
                    mask[:, :2] = 0
                if self.key == "B04" and x == 75:
                    mask[:, 39:] = 0
                enlarged = cv.dilate(mask, np.ones((5, 5), "uint8"))
                paper = dst[(enlarged == 0) & (green > 183) & (red > 213)]
                plain = dst.copy()
                plain[mask > 0] = np.median(paper, axis=0)
                if self.key == "B04" and x == 90:
                    shade = ease((yy - 45) / 12) * ease((xx - 17) / 9) * ease((36 - xx) / 5)
                    plain[mask > 0] = np.rint((plain - shade[:, :, None] * [45, 56, 53])[mask > 0])
                    plain[:43, 35:] = dst[:1, 35:]
                # Reconstruct both vertical calendar rules where they meet the circle.
                if self.key == "J03":
                    plain[:, :5] = np.linspace(dst[8, :5].astype("f"), dst[-8, :5].astype("f"), len(dst))
                    plain[:, 45:] = np.linspace(dst[12, 45:].astype("f"), dst[-12, 45:].astype("f"), len(dst))
                    plain[29:42, 48:] = dst[29:42, 48:]
                yy, xx = np.indices(mask.shape, dtype="f")
                angle = (np.arctan2((xx - 3 * w) / w, (3 * h - yy) / h) / (2 * pi)) % 1
                self.ink[x] = plain, angle
            plain, angle = self.ink[x]
            a = ease(((self.t - start) * 2 - angle) * 18)[:, :, None]
            dst[:] = np.rint(plain + (dst.astype("f") - plain) * a)

    def spring(self):
        k = self.key
        if k == "B01":
            self.glasses(263, 80, 298, 71, 12, 8, 7.1, 1.9)
            self.shine(poly(465, 144, 539, 146, 521, 194, 446, 194), 491, 166, 125, 5.2, 0.68, 0.3, 17)
            self.shine(poly(108, 255, 145, 237, 217, 254, 186, 282), 161, 261, 141, 6.3, 2.55, 0.34, 16)
            self.sun(138, 34, 107, 81)
        elif k == "B02":
            self.breeze(-12, -15, 668, 389, 1 - oval(301, 83, 51, 57, 0.76), 29)
            self.spray(357, 220, 385, 24, 22)
            self.sun(116, 169, 77, 120, 0.38)
            self.sun(554, 194, 94, 61, 0.39)
        elif k == "B03":
            pane = poly(0, 0, 59, 0, 59, 69, 0, 59) + poly(76, 0, 145, 0, 143, 89, 129, 110, 77, 110)
            self.breeze(-10, -15, 176, 140, pane, 16, scale=0.82)
            self.glasses(213, 116, 245, 106, 10, 6, 7.1, 2)
            self.steam(119, 275, 25, 67, -15, 0.73)
            self.steam(517, 290, 26, 73, 13, 0.66)
            self.shine(
                poly(223, 210, 313, 230, 438, 204, 510, 188, 492, 243, 479, 273, 314, 286, 237, 270),
                361,
                246,
                375,
                9.6,
                0.57,
                0.21,
                36,
            )
        elif k == "B04":
            self.circles(
                [
                    (23, 97, 9, 14, 1.65),
                    (42, 99, 8, 13, 2.72),
                    (59, 102, 8, 12, 4.15),
                    (75, 105, 7, 12, 5.29),
                    (90, 108, 7, 11, 6.47),
                ]
            )
            self.lamp(347, 187, 56, 69, 0.38)
            self.glasses(232, 108, 264, 116, 12, 7, 6.8, 0.6)
            self.lamp(178, 91, 14, 12, 0.66)
        elif k == "C01":
            self.breeze(425, -12, 230, 390, n=15)
            self.steam(232, 128, 20, 41, 13)
            self.steam(398, 172, 22, 53, 10)
            self.sun(105, 139, 101, 99, 0.42)
            self.sun(530, 123, 95, 117, 0.37)
        elif k == "C02":
            self.sun(89, 94, 60, 152, 0.46)
            self.sun(160, 48, 52, 90, 0.38)
            self.shine(poly(0, 8, 41, 26, 40, 238, 0, 244), 17, 112, 194, 7.3, 2.12, 0.24, 21)
            self.glasses(365, 88, 378, 90, 6, 5)
        elif k == "C03":
            self.steam(21, 317, 32, 88, -3, 0.75)
            self.steam(542, 268, 31, 88, 12, 0.77)
            self.sun(53, 61, 91, 89)
            self.glasses(385, 87, 418, 82, 11, 7)
            self.shine(
                poly(86, 226, 218, 205, 285, 319, 258, 339, 152, 323, 95, 302),
                174,
                261,
                275,
                8.6,
                2.2,
                0.19,
                32,
            )
        elif k == "C04":
            self.breeze(
                -15, -10, 154, 174, poly(0, 0, 123, 0, 123, 69, 61, 106, 43, 156, 0, 167), 17, scale=0.8
            )
            self.steam(66, 241, 28, 69, -11, 0.78)
            self.steam(524, 210, 28, 71, 9, 0.79)
            self.glasses(379, 72, 405, 76, 10, 6, 7.8)
            self.sun(115, 32, 78, 83)
        else:
            self.travel()

    def blink(self, beats, eyes, duration=0.24):
        # Hand-drawn lid curves in full-resolution crop coordinates. No face resampling.
        dt = min((self.t - s for s in beats), key=abs)
        if abs(dt) > duration * 0.68:
            return
        f = float(ease((dt / duration + 0.45) * 3) * ease((0.64 - dt / duration) * 2.1))
        for x, y, w, h, outline, curve, thickness in eyes:
            dst = self.pic[y * 3 : (y + h) * 3, x * 3 : (x + w) * 3]
            mask = cv.fillPoly(np.zeros(dst.shape[:2], "uint8"), [np.int32(outline).reshape(-1, 2)], 255)
            if self.key in ("G05", "G06"):
                yy, xx = np.indices(mask.shape, dtype="f")
                if outline[0] == 202:
                    mask[yy > 55 + (xx - 202) * 0.21] = 0
                if outline[0] == 222:
                    mask[xx < 226] = 0
                if outline[0] == 392:
                    mask[yy < 170 - (xx - 403) * 0.184] = 0
                skin = cv.inpaint(dst, mask, 7, cv.INPAINT_NS)
                blurred = cv.GaussianBlur(skin, (19, 19), 5)
                skin[mask > 0] = blurred[mask > 0]
                tint = skin[mask > 0]
                skin[mask > 0] = cv.addWeighted(
                    tint, 0.3, np.tile(np.median(tint, axis=0).astype("uint8"), (len(tint), 1)), 0.7, 0
                )
            else:
                skin = cv.inpaint(dst, mask, 4, cv.INPAINT_NS)
            u = np.linspace(0, 1, 32)[:, None]
            a, b, c = np.float32(curve).reshape(3, 2)
            arc = a * (1 - u) ** 2 + 2 * b * u * (1 - u) + c * u**2
            if self.key in ("G05", "G06"):
                # Expose the original iris below the descending upper eyelid.
                peak = {25: 43, 202: 31, 222: 9, 392: 11}[outline[0]]
                arc[:, 1] -= 4 * u[:, 0] * (1 - u[:, 0]) * peak * (1 - f)
                yy, xx = np.indices(mask.shape, dtype="f")
                line = np.interp(xx, arc[:, 0], arc[:, 1])
                retain = ease((yy - line) / 2) * (1 - ease((f - 0.73) / 0.24))
                skin = np.rint(skin + (dst.astype("f") - skin) * retain[:, :, None]).astype("uint8")
                a = cv.GaussianBlur(mask, (9, 9), 1.9).astype("f")[:, :, None] / 255
                skin = np.rint(skin * a + dst * (1 - a)).astype("uint8")
                for j in range(31):
                    cv.line(
                        skin,
                        tuple(np.int32(arc[j] * 16)),
                        tuple(np.int32(arc[j + 1] * 16)),
                        (23, 32, 52),
                        1 + round(2 * sin(j * pi / 30)),
                        cv.LINE_AA,
                        4,
                    )
                f_blend = float(ease(f * 3.3))
            else:
                cv.polylines(skin, [np.int32(arc * 16)], False, (28, 39, 61), thickness, cv.LINE_AA, 4)
                f_blend = f
            cv.addWeighted(dst, 1 - f_blend, skin, f_blend, 0, dst)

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

    def travel(self):
        k, t = self.key, self.t
        if k == "D01":
            window = poly(185, 26, 293, 34, 291, 61, 258, 48, 213, 58, 186, 103) + poly(
                321, 45, 373, 22, 374, 83, 329, 125, 321, 167
            )
            self.breeze(159, 1, 259, 182, window, 44, scale=0.85)
            self.shine(poly(87, 51, 155, 98, 155, 206, 89, 242), 123, 142, 174, 5.9, 1.8, 0.31, 21)
            self.glasses(218, 101, 243, 99)
        elif k == "D02":
            self.shine(poly(5, 60, 127, 62, 132, 89, 3, 86), 61, 73, 185, 4.2, 1, 0.45, 19)
            self.glasses(227, 109, 258, 102, 11, 7, 5.7, 0.8)
            self.shine(poly(385, 247, 588, 255, 623, 263, 606, 271, 390, 262), 492, 260, 260, 7, 2, 0.36, 25)
            self.sun(55, 48, 115, 85)
        elif k == "D03":
            self.blink(
                [0.58, 2.91, 3.31],
                [
                    (
                        375,
                        45,
                        23,
                        16,
                        (22, 23, 34, 20, 47, 25, 54, 37, 47, 40, 30, 39, 24, 32),
                        (24, 29, 36, 38, 51, 36),
                        2,
                    )
                ],
            )
            self.breeze(
                103,
                -14,
                267,
                187,
                poly(117, 54, 189, 31, 188, 83, 139, 112, 124, 147)
                + poly(218, 42, 299, 12, 299, 114, 286, 111, 261, 65, 215, 53),
                28,
            )
            self.sun(552, 89, 100, 108, 0.39)
        elif k == "D04":
            self.steam(36, 189, 39, 97, -22, 0.89)
            self.steam(59, 142, 25, 85, -8, 0.82)
            self.breeze(
                -14,
                -14,
                465,
                389,
                1 - oval(109, 112, 74, 36, 0.85) - oval(303, 110, 68, 40, 0.86),
                39,
                scale=0.86,
            )
            self.waves(
                poly(409, 184, 454, 181, 443, 207, 406, 213) + poly(593, 145, 638, 145, 638, 175, 602, 174)
            )
        elif k == "D05":
            self.breeze(27, -11, 158, 151, poly(47, 0, 162, 0, 162, 85, 123, 85, 54, 109, 47, 122), 15)
            self.lamp(275, 155, 55, 69, 0.46)
            self.steam(223, 303, 24, 61, -6)
            self.steam(371, 291, 23, 55, 9)
            self.glasses(398, 91, 422, 84, 9, 6)
        elif k == "D06":
            self.waves(
                poly(392, 206, 639, 206, 639, 278, 392, 237)
                + poly(452, 261, 492, 267, 491, 292, 453, 287)
                + poly(507, 270, 639, 292, 639, 324, 505, 298),
                0.66,
            )
            self.steam(471, 119, 40, 74, -29, 0.58, 0.48)
            self.sun(60, 49, 123, 115, 0.36)
            self.glasses(325, 120, 346, 117, 8, 5)
        elif k == "D07":
            self.waves(
                poly(239, 121, 372, 121, 348, 164, 269, 166) + poly(485, 121, 639, 121, 639, 212, 526, 200),
                0.61,
            )
            self.steam(41, 314, 63, 176, 20, 0.74)
            self.steam(317, 336, 65, 161, -18, 0.79)
            self.steam(571, 318, 56, 133, 29, 0.68)
        elif k == "D08":
            self.lamp(60, 30, 64, 66, 0.39)
            self.lamp(314, 114, 44, 53, 0.4)
            self.steam(143, 300, 41, 91, -13, 0.79)
            self.steam(426, 294, 31, 85, 11, 0.61)
            self.steam(119, 62, 19, 42, 10, 0.6, 0.57)
            self.paint(
                poly(247, 231, 249, 231, 254, 251, 252, 251) * (0.29 + 0.57 * ease(np.sin(Y - 19 * t)))
            )
            self.glasses(513, 107, 529, 104, 7, 5, 8.7)
        else:
            self.summer()

    def summer(self):
        k, t = self.key, self.t
        if k == "E01":
            self.breeze(
                -15,
                -5,
                176,
                149,
                poly(0, 27, 85, 45, 85, 106, 0, 108) + poly(104, 41, 142, 58, 147, 108, 104, 105),
                21,
                scale=0.84,
            )
            self.shine(
                poly(256, 260, 303, 254, 338, 325, 239, 345, 228, 300, 255, 292),
                285,
                300,
                159,
                5.9,
                1.5,
                0.27,
                18,
            )
            self.glasses(222, 88, 263, 77, 14, 8)
            self.sun(64, 53, 106, 83)
        elif k == "E02":
            self.shine(poly(278, 255, 426, 263, 419, 298, 310, 291), 358, 273, 207, 5.8, 2.1, 0.4, 29)
            self.shine(poly(0, 56, 126, 72, 128, 93, 0, 89), 63, 73, 179, 4.7, 0.76, 0.44, 21)
            self.glasses(220, 95, 247, 93, 10, 6, 5.6, 0.56)
            self.sun(27, 59, 86, 97)
        elif k == "E03":
            self.shine(poly(0, 147, 107, 143, 104, 167, 0, 175), 44, 161, 155, 4.2, 0.48, 0.42, 18)
            self.lamp(69, 178, 15, 26, 0.93, (139, 255, 209))
            self.glasses(233, 124, 268, 130, 13, 7, 7.7, 2.45)
            self.shine(
                poly(246, 192, 280, 194, 302, 190, 292, 217, 246, 217), 274, 206, 99, 8.2, 0.87, 0.33, 15
            )
        elif k == "E04":
            mask = 1 - oval(192, 87, 69, 78, 0.82) - oval(412, 148, 71, 76, 0.8)
            self.breeze(-14, -13, 668, 391, mask, 13, "green", 1.05, -0.62)
            self.sun(83, 36, 154, 68, 0.45)
            self.sun(307, 76, 72, 98, 0.35)
            self.glasses(394, 150, 425, 143, 12, 7, 8.6, 2.9)
            self.blink(
                [2.45, 6.9, 7.29, 14.6, 19.2, 25.6],
                [
                    (166, 52, 75, 36, (46, 95, 64, 77, 87, 66, 101, 76, 81, 84), (52, 88, 76, 84, 96, 78), 2),
                    (
                        166,
                        52,
                        75,
                        36,
                        (141, 74, 150, 63, 166, 61, 182, 70, 186, 81, 158, 77),
                        (144, 73, 159, 77, 181, 78),
                        2,
                    ),
                ],
            )
        elif k == "E05":
            self.spray(423, 235, 396, 94, 27)
            self.sun(57, 60, 99, 109, 0.4)
            self.sun(595, 180, 71, 112, 0.42)
            self.breeze(-15, -10, 188, 289, n=7, kind="green", wind=-0.4)
            self.shine(poly(450, 205, 492, 193, 515, 242, 470, 254), 482, 225, 107, 6.3, 2.46, 0.31, 15)
        elif k == "F01":
            self.shine(
                poly(2, 172, 46, 144, 113, 129, 142, 157, 146, 207, 95, 231, 4, 243),
                77,
                177,
                227,
                2.25,
                0.61,
                0.51,
                23,
            )
            self.shine(poly(0, 137, 42, 119, 119, 132, 41, 160, 0, 210), 51, 152, 210, 2.25, 0.95, 0.39, 14)
            for x, y in [(16, 206), (83, 204)]:
                self.paint(oval(x, y, 26, 16) * (0.44 + 0.25 * sin(2.75 * t)), (179, 241, 255))
            self.glasses(235, 100, 260, 94, 10, 6, 5.2)
            self.sun(324, 76, 54, 85, 0.28)
        elif k in ("F02", "F03", "K03"):
            self.rail()
        elif k == "F04":
            self.chime(
                42,
                38,
                44,
                65,
                [
                    (72, 62),
                    (75, 62),
                    (75, 84),
                    (85, 85),
                    (77, 108),
                    (67, 130),
                    (48, 159),
                    (25, 150),
                    (46, 124),
                    (56, 104),
                    (62, 84),
                    (70, 84),
                ],
                (73, 62),
            )
            self.lamp(262, 38, 45, 54, 0.44)
            self.lamp(419, 33, 44, 53, 0.45)
            self.lamp(366, 82, 44, 40, 0.39)
            self.sun(39, 117, 59, 123, 0.39)
            self.glasses(207, 90, 232, 84, 10, 6, 8.2)
        elif k == "F05":
            self.chime(
                215,
                33,
                46,
                72,
                [
                    (78, 69),
                    (86, 69),
                    (85, 94),
                    (99, 95),
                    (94, 133),
                    (84, 172),
                    (74, 198),
                    (37, 191),
                    (53, 145),
                    (63, 94),
                    (78, 94),
                ],
                (82, 70),
            )
            self.sun(49, 59, 92, 131, 0.44)
            self.sun(226, 131, 76, 58, 0.38)
            self.lamp(487, 114, 36, 48, 0.48)
            self.glasses(360, 123, 389, 131, 11, 7, 8.7)
        else:
            self.autumn()

    def chime(self, x, y, w, h, outline, pivot):
        # Only the paper and string pivot. Use a clean patch under them.
        patch = self.pic[scaled(np.s_[y : y + h, x : x + w])]
        if not hasattr(self, "strip"):
            mask = cv.fillPoly(np.zeros(patch.shape[:2], "uint8"), [np.int32(outline)], 255)
            clean = cv.dilate(mask, np.ones((9, 9), "uint8"))
            clean[: pivot[1]] = 0
            base = cv.inpaint(patch, clean, 6, cv.INPAINT_NS)
            alpha = cv.GaussianBlur(mask, (5, 5), 0.85).astype("f") / 255
            self.strip = base, np.dstack((patch.astype("f") * alpha[:, :, None], alpha))
        base, layer = self.strip
        t = self.t
        angle = (sin(4.8 * t) + 0.29 * sin(7.15 * t)) * (6 + 3.5 * sin(t * 1.83)) * self.f
        matrix = cv.getRotationMatrix2D(pivot, angle, 1)
        moved = cv.warpAffine(layer, matrix, patch.shape[1::-1])
        blend = moved[:, :, :3] + base * (1 - moved[:, :, 3:])
        patch[:] = np.rint(patch * (1 - self.f) + blend * self.f)

    def autumn(self):
        k = self.key
        if k == "G01":
            self.shine(
                poly(14, 11, 184, 26, 186, 120, 85, 110, 75, 128, 142, 169, 182, 176, 184, 264, 13, 321),
                92,
                172,
                322,
                8.2,
                2,
                0.27,
                31,
            )
            self.glasses(258, 99, 281, 93, 10, 6, 6.9)
            self.sun(368, 74, 74, 68, 0.28)
            self.lamp(29, 105, 31, 41, 0.43)
        elif k == "G02":
            self.blink(
                [2.4, 7.88, 14.4, 20.2, 20.68],
                [
                    (
                        300,
                        35,
                        35,
                        26,
                        (23, 41, 27, 31, 47, 26, 59, 26, 50, 37, 32, 41),
                        (26, 39, 42, 40, 55, 30),
                        2,
                    )
                ],
            )
            self.glasses(203, 141, 232, 142, 10, 7, 7.4)
            self.shine(
                poly(239, 256, 279, 230, 372, 222, 367, 266, 390, 257, 379, 305, 238, 332),
                310,
                274,
                225,
                8.4,
                2,
                0.27,
                29,
            )
            self.shine(poly(0, 47, 127, 58, 128, 91, 32, 79, 0, 80), 64, 67, 179, 4.9, 0.66, 0.4, 19)
        elif k == "G02b":
            window = (
                poly(0, 0, 22, 0, 22, 195, 0, 198)
                + poly(42, 0, 86, 0, 86, 203, 42, 207)
                + poly(98, 0, 167, 27, 167, 100, 121, 137, 100, 181)
            )
            window *= ease((abs(Y - 52 - X * 0.18) - 3) / 3)
            self.breeze(-14, -13, 207, 246, window, 22, "maple", 1.1, -0.38)
            self.steam(69, 200, 25, 94, 6, 0.68)
            self.lamp(327, 42, 51, 79, 0.36)
            self.lamp(13, 287, 62, 77, 0.39)
            self.glasses(423, 97, 454, 90, 11, 7, 9.3)
        elif k == "G03":
            self.breeze(
                -14,
                -14,
                664,
                391,
                1 - oval(235, 74, 43, 42, 0.9) - oval(421, 63, 62, 56, 0.83),
                26,
                "maple",
                1.22,
                0.93,
            )
            self.sun(105, 33, 141, 75, 0.42)
            self.sun(506, 41, 93, 91, 0.39)
            self.glasses(414, 62, 432, 57, 7, 4)
        elif k in ("G04", "G05", "G06"):
            if k == "G04":
                pane = (
                    poly(0, 0, 39, 0, 39, 183, 0, 183)
                    + poly(45, 0, 122, 0, 122, 67, 92, 110, 93, 163, 45, 179)
                    + poly(136, 0, 166, 0, 166, 69, 136, 64)
                )
                self.breeze(-12, -14, 209, 224, pane, 15, "maple", 1.05, -0.57)
                self.sun(233, 44, 74, 79, 0.44)
                self.lamp(556, 210, 60, 71, 0.39)
                self.glasses(364, 85, 384, 80, 8, 5)
            elif k == "G05":
                self.breeze(
                    -14,
                    -14,
                    166,
                    162,
                    poly(0, 0, 29, 0, 29, 134, 0, 134) + poly(42, 0, 124, 0, 123, 31, 73, 136, 42, 136),
                    11,
                    "maple",
                    1,
                    -0.48,
                )
                self.sun(313, 44, 62, 88, 0.46)
                self.sun(426, 215, 92, 95, 0.25)
                self.blink(
                    [2.22, 6.83, 11.98, 15.68],
                    [
                        (
                            180,
                            75,
                            100,
                            50,
                            (
                                25,
                                141,
                                34,
                                117,
                                46,
                                98,
                                65,
                                82,
                                84,
                                74,
                                100,
                                77,
                                128,
                                90,
                                113,
                                95,
                                82,
                                103,
                                52,
                                121,
                            ),
                            (32, 130, 79, 110, 117, 93),
                            3,
                        ),
                        (
                            180,
                            75,
                            100,
                            50,
                            (202, 59, 207, 37, 220, 20, 238, 13, 255, 16, 276, 31, 280, 41, 250, 36, 222, 45),
                            (207, 52, 237, 37, 277, 38),
                            3,
                        ),
                    ],
                    0.32,
                )
            else:
                self.breeze(-8, -14, 117, 251, poly(10, 0, 83, 0, 83, 223, 10, 217), 12, "maple", 1, -0.5)
                self.lamp(541, 283, 87, 97, 0.43)
                self.sun(138, 75, 56, 121, 0.41)
                self.glasses(268, 135, 323, 126, 20, 10, 11.6, 1.5)
                self.blink(
                    [3.15, 9.1, 16.92],
                    [
                        (
                            180,
                            70,
                            160,
                            87,
                            (222, 192, 229, 185, 279, 184, 304, 181, 312, 190, 279, 210, 247, 209),
                            (225, 192, 269, 216, 307, 186),
                            3,
                        ),
                        (
                            180,
                            70,
                            160,
                            87,
                            (392, 178, 404, 165, 449, 163, 472, 153, 473, 163, 448, 184, 416, 190),
                            (395, 176, 436, 193, 469, 161),
                            3,
                        ),
                    ],
                    0.42,
                )
        elif k == "G07":
            self.breeze(
                -15,
                -12,
                672,
                389,
                1 - oval(232, 96, 66, 68, 0.8) - oval(402, 108, 61, 60, 0.83),
                17,
                "maple",
                1.15,
                -0.73,
            )
            self.sun(98, 100, 103, 154, 0.45)
            self.sun(540, 242, 81, 88, 0.31)
            self.glasses(220, 88, 243, 92, 9, 5, 7.9)
        else:
            self.winter()

    def rail(self):
        # Scroll separate strips of painted scenery past the glass. Integer numbers of
        # periods keep the landscape in register for the final hold.
        k, t = self.key, self.t
        if k == "F02":
            window = poly(
                446,
                89,
                444,
                36,
                449,
                25,
                443,
                14,
                451,
                0,
                639,
                0,
                639,
                204,
                630,
                210,
                521,
                201,
                520,
                182,
                513,
                166,
                500,
                148,
                493,
                132,
                478,
                122,
                460,
                108,
            )
            layers = [(520, 640, 118, 164, 6), (520, 640, 159, 185, 17), (520, 640, 180, 211, 43)]
            self.glasses(196, 111, 229, 99, 12, 7, 7.2)
        elif k == "F03":
            window = poly(0, 0, 117, 27, 130, 47, 128, 135, 118, 148, 102, 174, 97, 183, 0, 202)
            layers = [(0, 126, 70, 120, -4), (0, 119, 115, 153, -12), (0, 95, 148, 184, -29)]
            self.steam(459, 172, 17, 43, 11, 0.56)
            self.glasses(406, 82, 430, 77, 10, 6, 8.3)
        else:
            window = poly(0, 0, 96, 0, 113, 16, 114, 147, 101, 197, 0, 217)
            layers = [(0, 110, 114, 156, 2), (0, 103, 151, 183, 5), (0, 91, 178, 200, 13)]
            self.lamp(47, 101, 70, 78, 0.39)
            self.glasses(378, 108, 411, 96, 12, 6, 9.0)
        if not hasattr(self, "scenery"):
            self.scenery = []
            seconds = (round(min(30, CUTS[IDS[k]]["longest_sec"]) * 30) - 1) / 30
            for j, (left, right, top, bot, loops) in enumerate(layers):
                x0, x1 = (470, 640) if k == "F02" else (0, 135)
                area = scaled(np.s_[top:bot, x0:x1])
                stripe = self.src[3 * top : 3 * bot, 3 * left : 3 * right]
                # Blend the edges of the view, avoiding mirrored houses or roads.
                overlap = round(stripe.shape[1] * 0.13)
                blend = ease(np.arange(overlap, dtype="f") / overlap)[None, :, None]
                tile = stripe[:, :-overlap].copy()
                tile[:, :overlap] = np.rint(stripe[:, -overlap:] * (1 - blend) + tile[:, :overlap] * blend)
                tile = cv.blur(cv.copyMakeBorder(tile, 0, 0, 8, 8, cv.BORDER_WRAP), ([3, 7, 11][j], 1))[
                    :, 8:-8
                ]
                speed = tile.shape[1] * loops * 2 / seconds
                alpha = window[top:bot, x0:x1].copy()
                alpha *= ease((Y[top:bot, x0:x1] - top) / 7) * ease((bot - Y[top:bot, x0:x1]) / 6)
                alpha = cv.resize(alpha, self.src[area].shape[1::-1])
                self.scenery.append((area, cv.repeat(tile, 1, 4), alpha[:, :, None], speed, 3 * (x0 - left)))
        for b, tile, a, speed, shift in self.scenery:
            dst = self.pic[b]
            pos = round(speed * t + shift) % (tile.shape[1] // 4)
            moved = tile[:, pos : pos + dst.shape[1]]
            dst[:] = np.rint(dst + (moved.astype("f") - dst) * (a * self.f))
        u = (X + Y * 0.21 + (-318 if k == "F03" else 363) * t) % 791
        self.paint(window * (0.23 * beat(u, 153, 51) + 0.13 * beat(u, 213, 17) + 0.12 * beat(u, 490, 111)))

    def winter(self):
        k, t = self.key, self.t
        if k in ("H01", "H03"):
            m = poly(0, 0, 43, 7, 43, 104, 0, 102) + poly(54, 9, 104, 18, 104, 102, 54, 102)
            self.snow(m, -8, -8, 126, 129, 93)
            self.lamp(365, 128, 27, 40, 0.37)
            if k == "H01":
                self.steam(76, 284, 28, 76, -10, 0.78)
                self.steam(317, 250, 29, 75, 12, 0.81)
                self.glasses(410, 90, 433, 96, 9, 6)
            else:
                self.steam(229, 197, 20, 49, -17, 0.65)
                self.steam(566, 286, 29, 89, -11, 0.79)
                self.glasses(404, 102, 425, 101, 8, 5, 8.8)
        elif k == "H02":
            self.steam(8, 105, 45, 112, 22, 0.81)
            self.lamp(424, 44, 63, 66, 0.45)
            self.lamp(555, 241, 115, 107, 0.33)
            for x, y, r, when in [(157, 154, 8, 0), (291, 145, 6, 3.8)]:
                for j in range(r):
                    glow = beat(t % 17, when + 1 + j * 0.54, 1.47)
                    if glow > 0.01:
                        self.paint(oval(x - j, y + 22 * j, 29, 15) * glow * 0.39, (104, 171, 255))
        elif k == "J01":
            self.steam(257, 203, 41, 99, 12, 0.87)
            self.steam(423, 174, 33, 70, -28, 0.78)
            self.steam(208, 213, 19, 53, -10)
            self.lamp(331, 26, 73, 67, 0.38)
            self.snow(poly(375, 38, 413, 38, 413, 81, 375, 81), 365, 30, 58, 64, 22)
        elif k == "J02":
            self.snow(poly(14, 0, 98, 0, 98, 65, 69, 119, 14, 113), 4, -10, 114, 151)
            for x, y, drift in [(108, 236, -7), (208, 213, 6), (368, 218, -6), (549, 239, 7)]:
                self.steam(x, y, 20, 56, drift, 0.75)
            self.lamp(231, 20, 54, 44, 0.35)
            self.glasses(265, 131, 286, 126, 8, 5, 9.2)
        elif k == "J03":
            self.circles([(72, 128, 8, 12, 2.86)])
            self.sun(153, 65, 53, 118, 0.49)
            self.lamp(347, 186, 51, 69, 0.43)
            self.glasses(230, 109, 261, 115, 12, 7, 8.4, 0.45)
            self.steam(378, 323, 24, 59, -8, 0.74)
            self.steam(535, 318, 23, 63, 11, 0.73)
        elif k == "K01":
            mask = 1 - sum(oval(x, y, 45, 46, 0.8) for x, y in [(193, 95), (274, 68), (385, 85), (486, 77)])
            self.breeze(-12, -14, 668, 388, mask, 13, "green", 1, 1.05)
            self.sun(62, 67, 117, 99, 0.43)
            self.sun(580, 254, 97, 133, 0.38)
            self.glasses(199, 97, 211, 92, 6, 4, 6.2)
        elif k == "K02":
            self.sun(524, 191, 124, 96, 0.48)
            self.sun(300, 43, 78, 99, 0.44)
            self.glasses(396, 102, 430, 106, 12, 8, 7.9, 1.25)
            self.steam(106, 311, 27, 55, -9, 0.53)
            self.steam(374, 313, 29, 66, 15, 0.57)
        elif k == "J04":
            self.waves(
                poly(206, 243, 639, 242, 639, 319, 548, 301, 407, 277, 301, 260), 0.39, (183, 229, 255)
            )
            self.lamp(399, 258, 45, 51, 0.45)
            self.lamp(385, 187, 66, 38, 0.25)
            for x, y in [(68, 202), (80, 205), (501, 215), (598, 217), (449, 219)]:
                self.lamp(x, y, 14, 11, 0.55)
            self.breeze(-13, -15, 314, 384, 1 - oval(142, 233, 31, 34, 0.88), 10, "green", 0.86, 0.71)
            self.birds()
        else:
            raise KeyError(k)

    def birds(self):
        # A small flock alternates glides with short bursts of wingbeats.
        for start, dy, r in [(2, 0, 5), (2.7, 8, 4), (3.18, -4, 4.4), (18, 29, 3.8), (18.5, 37, 3)]:
            t = self.t - start
            x = 658 - t * 50
            if x < 106 or x >= 647:
                continue
            y = 90 + dy + 7 * sin(0.98 * t) + 0.084 * (x - 400)
            phase = sin(t * 15 + dy) * (0.66 + 0.34 * cos(2.8 * t))
            pts = np.float32(
                [
                    [-1, -phase],
                    [-0.52, -0.63 * phase - 0.22],
                    [0, 0.16],
                    [0.42, -0.53 * phase - 0.2],
                    [1, -phase],
                ]
            )
            line = np.int32(((x, y) + r * pts) * 48)
            b = scaled(box(int(x), int(y), 9, 10))
            dst = self.pic[b]
            overlay = dst.copy()
            cv.polylines(
                overlay,
                [line - 16 * np.int32([b[1].start, b[0].start])],
                False,
                (74, 57, 63),
                2,
                cv.LINE_AA,
                4,
            )
            f = 0.78 * float(ease((x - 120) / 92)) * self.f
            cv.addWeighted(overlay, f, dst, 1 - f, 0, dst)


if __name__ == "__main__":
    main()
