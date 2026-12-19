"""第9話の本編用クリップ。PyAV、OpenCV、NumPyを使用。

全場面は python astra_motion.py、個別なら python astra_motion.py B04 L03。
ASTRA_REVIEW=1 を付けると、各動画から4コマを _work/ep09_motion に保存する。
元の絵と同じ構図に戻し、最後の1コマを本編側で延長できるようにする。
"""

import json
import os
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
WORK = ROOT.parents[2] / "_work/ep09_motion"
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
                if i == n - 1 or (
                    review and i in (12, getattr(shot, "sample", round(0.36 * n)), round(0.74 * n))
                ):
                    pic = frame.to_ndarray(format="bgr24")
                    samples.append(cv.resize(pic, (384, 216), interpolation=cv.INTER_AREA))
            err = cv.absdiff(pic, src).mean()
            assert i == n - 1 and err < 6, (i, err)
            if review and not cv.imwrite(str(WORK / f"{key}.jpg"), np.hstack(samples), [1, 95]):
                raise OSError(key)
        tmp.replace(ROOT / "clips" / f"{name}.mp4")
        print(key, n, size, crf, round(err, 2), round(time.monotonic() - start, 1), flush=True)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    WORK.mkdir(exist_ok=True, parents=True)
    (ROOT / "clips").mkdir(exist_ok=True)
    for k in sys.argv[1:] or IDS:
        encode(k, 20 if k in ("F01", "J01", "B01", "L03") else 17)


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

    def breeze(self, x, y, w, h, mask=None, n=14, kind="pink", scale=1, wind=0.52):
        # Each petal tumbles with its own orientation and descent rate.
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
            if self.key == "M03" and a == 59:
                # Keep the hair and edge of the phone clear of the eyelid.
                yy, xx = np.indices(m.shape)
                m[xx + origin[0] < 59 + 0.27 * (yy + origin[1] - 108)] = 0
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

    def fan(self, x, y, w, h):
        # Blade shadows pass behind the stationary wire guard.
        b = box(x, y, w + 1, h + 1)
        u, v = (X[b] - x) / w, (Y[b] - y) / h
        r = np.hypot(u, v)
        phase = 3 * np.arctan2(v, u) + 2 * r - 26 * self.t
        self.paint(ease((1 - r) * 10) * ease((r - 0.19) * 15) * (0.24 + 0.21 * np.cos(phase)), hot, b)

    def snow(self, mask, left, top, w, h, n=90):
        m = np.zeros_like(X)
        t = self.t
        for a, b, c, d, e, _ in self.seeds[:n]:
            x = left + (a * w + 12 * c * t + 5 * sin(d * 7 + t * (1 + e))) % w
            y = top + (b * h + (19 + 35 * c) * t) % h
            cv.circle(m, (int(x * 16), int(y * 16)), int(9 + 18 * c * c), 0.48 + 0.51 * c, -1, shift=4)
        self.paint(mask * cv.GaussianBlur(m, (5, 5), 0.71) * 0.81)

    def sweat(self, x, y, length, start):
        q = ((self.t - start) % 5.6) / 3.1
        if q >= 1:
            return
        z = float(ease(q * 6) * ease((1 - q) * 5)) * self.f
        cx, cy = int(x + 5 * q), int(y + length * q * q)
        dst = self.pic[cy - 19 : cy + 12, cx - 10 : cx + 11]
        bead = dst.copy()
        cv.ellipse(bead, (10, 18), (4, 7), 0, 0, 360, (104, 151, 202), -1, cv.LINE_AA)
        cv.ellipse(bead, (10, 16), (3, 8), 0, 0, 360, (153, 199, 248), -1, cv.LINE_AA)
        cv.line(bead, (9, 12), (8, 16), hot, 1, cv.LINE_AA)
        cv.circle(bead, (11, 22), 1, hot, -1, cv.LINE_AA)
        cv.addWeighted(dst, 1 - z, bead, z, 0, dst)

    def kitchen(self, month, blocked=None):
        # The left pane is partly hidden by the curtain and the cook.
        pane = poly(195, 21, 257, 21, 257, 119, 178, 119, 175, 88) + poly(
            265, 22, 307, 23, 327, 96, 325, 119, 265, 119
        )
        if blocked is not None:
            pane *= 1 - blocked
        if month == 12:
            self.snow(pane, 158, 10, 185, 121, 54)
        else:
            self.breeze(159, 8, 181, 128, pane, 10, "pink" if month == 4 else "maple", 0.84)

    def scene(self):
        k = self.key
        if k == "A01":
            self.snow(poly(0, 0, 69, 0, 81, 30, 77, 67, 0, 67), -9, -9, 107, 93, 32)
            self.lamp(390, 112, 178, 123, 0.26)
            self.lamp(170, 272, 217, 96, 0.19)
            # Follow the long highlight and the calculator display.
            self.shine(
                poly(50, 309, 68, 295, 315, 230, 494, 168, 526, 168, 465, 194, 245, 263, 64, 318),
                282,
                241,
                487,
                7.6,
                1.85,
                0.44,
                38,
            )
            self.shine(poly(77, 215, 192, 199, 210, 211, 92, 231), 142, 214, 150, 7.6, 0.33, 0.55, 19)
        elif k == "A02":
            self.kitchen(12, oval(242, 120, 51, 61, 0.97))
            self.steam(387, 226, 30, 76, -5, 0.79)
            self.lamp(346, 50, 109, 79, 0.38)
            self.shine(oval(304, 265, 36, 6, 0.53), 304, 265, 82)
        elif k == "A03":
            self.blink(
                [1.5, 1.94, 6.4, 11.23, 15.9, 19.8, 25.1, 28.6],
                680,
                183,
                [
                    (
                        (71, 96, 80, 78, 91, 68, 108, 64, 120, 70, 133, 91, 112, 96, 85, 98),
                        (76, 94, 105, 99, 129, 89),
                        26,
                    ),
                    (
                        (187, 86, 195, 68, 203, 60, 216, 57, 232, 64, 245, 83, 248, 89, 225, 90, 197, 90),
                        (190, 85, 216, 93, 242, 84),
                        25,
                    ),
                ],
            )
            self.snow(
                poly(183, 20, 251, 20, 251, 25, 218, 47, 202, 86, 204, 116, 167, 116, 165, 88),
                152,
                10,
                111,
                124,
                35,
            )
            self.steam(478, 239, 41, 106, -21, 0.75)
            self.lamp(362, 45, 88, 71, 0.34)
        elif k == "A04":
            self.kitchen(12, oval(330, 136, 53, 58, 0.96))
            self.steam(191, 141, 26, 57, 17, 0.78)
            self.steam(427, 223, 29, 72, -8, 0.8)
            self.lamp(360, 55, 119, 81, 0.33)
        elif k == "B01":
            for x, y, w, h, dx in [
                (80, 167, 45, 101, -25),
                (153, 187, 65, 123, -18),
                (212, 315, 75, 175, 24),
                (434, 314, 96, 186, 42),
                (550, 305, 98, 162, 34),
            ]:
                self.steam(x, y, w, h, dx, 0.77, 1.22)
            self.sun(81, 40, 162, 85, 0.34)
        elif k == "B01b":
            self.steam(540, 282, 23, 51, -6, 0.5)
            self.sun(230, 52, 184, 99, 0.39)
            self.sun(332, 273, 161, 102, 0.28)
            self.breeze(
                180,
                0,
                238,
                170,
                poly(195, 9, 394, 54, 396, 153, 348, 153, 331, 94, 295, 76, 255, 87, 232, 138, 190, 140),
                7,
                "green",
                0.69,
            )
        elif k == "B02":
            pane = poly(0, 0, 372, 0, 273, 39, 211, 41, 160, 70, 84, 52, 23, 95, 0, 99)
            self.breeze(-12, -15, 386, 121, pane, 23, scale=0.94)
            self.steam(54, 183, 51, 97, -17, 0.68)
            self.sun(454, 130, 113, 130, 0.31)
        elif k == "B03":
            self.sun(438, 121, 148, 159, 0.41)
            self.sun(114, 194, 120, 157, 0.36)
            self.breeze(-18, -14, 176, 319, n=6, kind="green", wind=1.02)
            self.shine(
                poly(329, 260, 379, 277, 397, 274, 408, 281, 391, 310, 373, 289, 327, 268),
                370,
                279,
                116,
                5.7,
                1.8,
                0.68,
                14,
            )
        elif k == "B04":
            self.blink(
                [2.1, 7.3, 12.4, 16.9, 23.6, 28.4],
                480,
                146,
                [
                    ((77, 96, 82, 84, 90, 78, 100, 81, 110, 97, 92, 97), (79, 94, 94, 99, 106, 95), 14),
                    (
                        (139, 101, 145, 89, 154, 85, 164, 90, 178, 108, 158, 105),
                        (142, 99, 160, 105, 175, 105),
                        14,
                    ),
                ],
                0.31,
            )
            self.breeze(-10, -15, 187, 355, n=12, wind=0.43)
            self.sun(394, 281, 193, 104, 0.32)
            self.lamp(103, 111, 117, 93, 0.46)
            self.glasses(462, 108, 481, 105, 8, 5, 8.3, 2.9)
        else:
            self.spring()

    def spring(self):
        k = self.key
        if k == "C01":
            self.blink(
                [3.1, 7.7, 13.8, 19.26, 23.1],
                510,
                120,
                [
                    ((55, 110, 64, 86, 87, 76, 102, 81, 117, 101, 81, 107), (64, 108, 87, 107, 114, 99), 21),
                    (
                        (160, 91, 168, 67, 181, 58, 194, 55, 210, 64, 217, 82, 188, 88),
                        (167, 88, 191, 88, 212, 79),
                        21,
                    ),
                ],
            )
            self.breeze(-10, -10, 675, 385, 1 - oval(218, 65, 75, 78, 0.77), 30, scale=1.08, wind=0.87)
            self.sun(505, 191, 155, 176, 0.3)
            self.shine(
                poly(278, 71, 341, 77, 338, 94, 328, 99, 316, 193, 270, 184),
                304,
                131,
                129,
                8.3,
                2.2,
                0.27,
                22,
            )
        elif k == "C02":
            self.blink(
                [1.2, 5.6, 9.27],
                300,
                190,
                [
                    ((81, 60, 99, 68, 132, 70, 132, 84, 110, 89, 93, 81), (85, 63, 109, 86, 130, 79), 9),
                    (
                        (170, 88, 176, 82, 210, 91, 207, 102, 188, 103, 175, 98),
                        (174, 87, 190, 103, 207, 95),
                        8,
                    ),
                ],
                0.34,
            )
            self.sun(29, 87, 77, 108, 0.4)
            panes = poly(4, 29, 32, 37, 32, 133, 14, 155, 4, 155) + poly(45, 40, 74, 46, 75, 108, 45, 124)
            self.breeze(-9, 14, 101, 158, panes, 13, scale=0.88)
            self.sun(399, 290, 162, 77, 0.25)
            self.shine(poly(314, 213, 437, 160, 438, 164, 316, 221), 375, 193, 159, 6.4, 0.6, 0.58, 13)
            self.shine(oval(307, 214, 10, 9), 307, 214, 39, 6.4, 0.1, 0.53, 8)
        elif k == "C03":
            self.kitchen(4, oval(241, 112, 51, 57, 0.98))
            self.steam(384, 224, 29, 75, -9, 0.8)
            self.lamp(344, 47, 115, 58, 0.34)
            self.shine(poly(393, 273, 434, 268, 438, 276, 396, 281), 417, 275, 68)
        elif k == "C04":
            self.glasses(210, 133, 235, 138, 12, 6)
            self.steam(241, 308, 31, 79, -8, 0.77)
            self.steam(462, 299, 32, 74, 12, 0.72)
            self.kitchen(4, oval(211, 125, 46, 60, 0.98))
        elif k in ("D01", "D03", "N01", "N02", "N03"):
            faces = {
                "D01": [(214, 57, 48, 43), (342, 81, 43, 45)],
                "D03": [(244, 155, 60, 46), (375, 124, 53, 49)],
                "N01": [(208, 52, 33, 41), (312, 86, 42, 40)],
                "N02": [(207, 67, 41, 42), (351, 40, 37, 38)],
                "N03": [(213, 142, 70, 73), (382, 94, 68, 75)],
            }
            m = 1 - sum(oval(x, y, w, h, 0.67) for x, y, w, h in faces[k])
            self.breeze(
                -15,
                -15,
                690,
                395,
                m,
                34 if k.startswith("N") else 18,
                scale=1.15 if k == "N03" else 0.91,
                wind=1.04,
            )
            self.sun(63, 125, 133, 163, 0.37)
            if k == "N03":
                self.blink(
                    [2.87, 7.12, 11.64, 16.57, 19.3],
                    554,
                    331,
                    [
                        ((68, 80, 84, 60, 102, 53, 115, 69, 92, 73), (70, 78, 95, 75, 111, 67), 13),
                        ((143, 65, 154, 43, 171, 40, 177, 54, 163, 59), (147, 61, 163, 59, 174, 53), 13),
                    ],
                )
                self.lamp(220, 39, 184, 97, 0.45)
                self.sun(315, 333, 139, 56, 0.25)
            elif k == "D03":
                self.sun(316, 322, 105, 61, 0.38)
                self.sun(507, 276, 129, 106, 0.28)
            else:
                self.sun(136, 306, 202, 113, 0.28)
        elif k == "D02":
            self.sun(511, 117, 155, 158, 0.42)
            self.sun(377, 218, 123, 83, 0.25)
            self.shine(
                poly(268, 336, 312, 317, 328, 325, 321, 341, 273, 345), 300, 333, 96, 6.4, 1.6, 0.7, 12
            )
            self.shine(
                poly(373, 331, 399, 325, 416, 327, 404, 337, 380, 339), 397, 332, 67, 6.4, 0.64, 0.73, 11
            )
        elif k == "E01":
            self.blink(
                [2, 5.6, 11.3, 16.8, 19.9],
                650,
                180,
                [
                    ((65, 52, 95, 51, 109, 54, 119, 69, 92, 65, 72, 60), (70, 55, 95, 64, 116, 65), 8),
                    ((162, 76, 174, 66, 195, 66, 215, 81, 193, 82, 172, 78), (166, 74, 190, 80, 208, 80), 8),
                ],
            )
            self.sun(55, 185, 119, 205, 0.41)
            self.sun(426, 184, 124, 104, 0.33)
            self.shine(poly(248, 189, 279, 195, 269, 234, 239, 229), 258, 211, 63, 6.9, 1.9, 0.5, 12)
        elif k == "E02":
            self.sun(484, 254, 171, 145, 0.37)
            self.sun(172, 142, 170, 124, 0.32)
            self.shine(
                poly(338, 178, 370, 175, 366, 200, 375, 219, 373, 264, 329, 264, 332, 220, 346, 200),
                354,
                220,
                93,
                5.9,
                1.8,
                0.46,
                12,
            )
            self.shine(
                poly(51, 45, 176, 13, 197, 27, 185, 29, 177, 22, 55, 56), 117, 32, 155, 6, 0.5, 0.52, 15
            )
        elif k == "E03":
            self.breeze(-12, -15, 668, 383, 1 - oval(169, 74, 41, 38, 0.77), 15, "green", 0.85, 1.68)
            self.sun(391, 314, 212, 96, 0.39)
            self.sun(112, 48, 156, 97, 0.29)
            self.shine(poly(375, 172, 441, 172, 444, 205, 373, 205), 406, 188, 92, 6.8, 2.2, 0.36, 17)
            for x in (376, 437):
                self.lamp(x, 224, 16, 13, 0.68, hot)
        else:
            self.summer()

    def water(self, x, y, reach, drop, spread, sprinkler=False):
        """Track drops along the jets already drawn in the illustration."""
        b = box(x, y, abs(reach) + spread + 20, max(drop + 18, 55))
        layer = np.zeros_like(X[b])
        a, c, d, e, g, q = self.seeds[: (230 if sprinkler else 185)].T
        s = 2 * c - 1
        v = (a + self.t * (1.6 + 0.57 * q if sprinkler else 2.1 + 0.75 * q)) % 1
        dx = reach + spread * s
        if sprinkler:
            # Spray rises, loses speed at the top, then falls on both sides.
            arc = (35 - 15 * s * s + 7 * d) * 4
            dy = drop + 10 * g
            u = x + 3 * s + dx * v
            z = y + dy * v - arc * v * (1 - v)
            speed = dy + arc * (2 * v - 1)
        else:
            u = x + 5 * s + dx * v
            start = y - 7 * s + 6 * (d - 0.5)
            dy = y + drop + 8 * (g - 0.5) - start
            z = start + dy * v * (0.24 + 0.76 * v)
            speed = dy * (0.24 + 1.52 * v)
        p = np.stack([u - b[1].start, z - b[0].start], axis=1)
        trail = np.stack([dx, speed], axis=1) * 0.028
        strength = (0.54 + 0.46 * e) * ease(v * 16) * ease((1 - v) * 14)
        for start, end, alpha in zip(np.int32(p * 16), np.int32((p + trail) * 16), strength):
            cv.line(layer, tuple(start), tuple(end), float(alpha), 1, shift=4)
        self.paint(cv.GaussianBlur(layer, (3, 3), 0.52), hot, b)

    def puddles(self, locations):
        for j, (x, y, w) in enumerate(locations):
            phase = (self.t * (0.71 + 0.13 * j) + 0.38 * j) % 1
            r = w * phase
            b = box(x, y, w + 4, w // 3 + 5)
            m = np.zeros_like(X[b])
            center = (x - b[1].start, y - b[0].start)
            for rr in (r, r - 4):
                if rr > 0:
                    cv.ellipse(m, center, (round(rr), round(rr * 0.24)), 0, 0, 360, 0.67 * (1 - phase), 1)
            self.paint(cv.GaussianBlur(m, (3, 3), 0.63), hot, b)

    def shower(self, gale=False):
        # A last gust, thinning as the clouds open up.
        t = self.t
        weight = float(ease(1 - t / (4.3 if gale else 3.2)))
        if not weight:
            return
        if not hasattr(self, "cloud"):
            self.cloud = []
            for i in range(2):
                m = np.zeros((416, 716), "f")
                slope = 0.71 if gale else 0.14
                for a, b, c, d, e, q in self.seeds[i * 340 : (i + 1) * 340]:
                    length = 5 + 7 * i + round(9 * d)
                    x, y = int(a * 716), int(b * 416)
                    cv.line(m, (x, y), (x - round(length * slope), y + length), 0.15 + 0.73 * c, 1)
                self.cloud.append(cv.GaussianBlur(m, (5, 5), 0.63))
        mist = np.zeros_like(X)
        for j, m in enumerate(self.cloud):
            dy = t * (267 + 136 * j)
            mist += cv.remap(
                m, X + dy * (0.71 if gale else 0.14), Y - dy, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP
            )
        self.paint(mist * weight * (0.74 if gale else 0.55), (255, 251, 240))

    def butterfly(self, start, x, y, dx, dy, size=1):
        # A cabbage white crosses one bed, dipping between the blossoms.
        t = self.t - start
        if not 0 < t < 5:
            return
        u = x + dx * t / 5 + 9 * sin(t * 3.8)
        v = y + dy * t / 5 + 6 * sin(t * 5.4) + 8 * cos(t * 2.9)
        if not (0 <= u < 640 and 0 <= v < 360):
            return
        b = scaled(box(int(u), int(v), 13, 13))
        dst = self.pic[b]
        patch = dst.copy()
        center = (3 * u - b[1].start, 3 * v - b[0].start)
        phase = 0.18 + 0.82 * abs(sin(20 * t + sin(3 * t)))
        for side in (-1, 1):
            wing = np.float32(
                [
                    (0, 0),
                    (side * 4 * phase, -4),
                    (side * 6 * phase, -3),
                    (side * 5 * phase, 0),
                    (side * 4 * phase, 2),
                    (side * 2 * phase, 2),
                ]
            )
            pts = np.int32((center + 3 * size * wing) * 16)
            cv.fillPoly(patch, [pts], (209, 249, 255), cv.LINE_AA, 4)
            cv.polylines(patch, [pts], True, (94, 129, 131), 1, cv.LINE_AA, 4)
        z = float(ease(t * 2) * ease((5 - t) * 2)) * self.f
        cv.addWeighted(dst, 1 - z, patch, z, 0, dst)

    def heat(self, x, y, w, h):
        b = box(x, y, w, h)
        t = self.t
        grain = cv.remap(
            noise(), X[b] * 0.86, Y[b] * 3 + 39 * t, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT
        )
        self.paint(oval(x, y, w, h)[b] * ease((grain - 0.33) * 3.8) * 0.29, (197, 237, 255), b)

    def summer(self):
        k, t = self.key, self.t
        if k == "F01":
            self.shower()
            self.puddles([(444, 289, 23), (330, 240, 17), (273, 346, 23), (380, 260, 18)])
            self.waves(oval(438, 289, 39, 14) + oval(285, 346, 44, 12), 0.61)
            self.lamp(395, 38, 156, 116, 0.46 * ease(t / 2.8), hot)
            self.sweat(622, 341, 31, 0.5)
        elif k == "F02":
            self.water(334, 272, 13, 54, 13)
            self.puddles([(343, 330, 18), (227, 341, 22), (110, 293, 15)])
            self.sun(71, 80, 150, 142, 0.37)
            self.butterfly(0.7, 481, 215, 107, -76, 0.72)
        elif k == "F03":
            self.sun(49, 107, 100, 143, 0.42)
            self.sun(377, 129, 93, 81, 0.35)
            self.shine(oval(99, 222, 13, 35, 0.7), 99, 219, 48, 5.8, 1.2, 0.54, 9)
            self.butterfly(1.8, 375, 198, 157, 32, 0.89)
            self.breeze(335, 0, 322, 273, n=5, kind="green", scale=0.71, wind=1.28)
        elif k == "F04":
            self.sun(74, 114, 134, 151, 0.37)
            self.sun(529, 248, 138, 119, 0.31)
            self.breeze(366, -10, 288, 381, n=7, kind="green", wind=1.33)
            self.shine(
                poly(335, 271, 388, 267, 430, 266, 447, 282, 441, 289, 377, 283, 332, 294),
                389,
                278,
                151,
                7,
                1.72,
                0.41,
                19,
            )
            self.butterfly(6.4, 169, 178, -116, 73, 0.83)
        elif k == "F05":
            self.water(438, 256, 0, 6, 44, True)
            self.sun(71, 80, 142, 162, 0.37)
            self.sun(421, 309, 183, 64, 0.31)
            self.breeze(331, -11, 321, 237, n=7, kind="green", scale=0.85, wind=1.24)
        elif k == "F06":
            self.breeze(488, -12, 166, 389, n=6, kind="green", wind=1.24)
            self.sun(81, 256, 122, 135, 0.37)
            self.sun(451, 64, 142, 66, 0.31)
            self.shine(oval(106, 325, 11, 28, 0.65), 106, 325, 55, 5.2, 1.1, 0.49, 9)
        elif k == "G01":
            self.sun(111, 140, 104, 170, 0.43)
            self.sun(460, 199, 136, 113, 0.31)
            self.butterfly(0.95, 587, 172, -174, 52, 0.92)
            self.shine(poly(163, 83, 170, 80, 187, 123, 177, 123), 173, 99, 45, 5.7, 1.8, 0.62, 8)
            self.shine(poly(342, 108, 345, 69, 355, 69, 352, 107), 349, 89, 45, 5.7, 1.22, 0.61, 8)
        elif k == "G02":
            self.blink(
                [2.4, 7.3, 13.8, 19.2, 23.4],
                1131,
                321,
                [
                    ((46, 75, 53, 60, 64, 59, 79, 81), (49, 74, 62, 80, 76, 79), 14),
                    ((109, 85, 115, 69, 129, 72, 150, 89, 127, 90), (112, 84, 129, 91, 146, 88), 13),
                ],
            )
            self.steam(136, 272, 24, 56, -7, 0.65)
            self.steam(450, 265, 25, 54, 9, 0.65)
            self.steam(368, 312, 39, 57, 6, 0.47)
            self.sun(269, 60, 104, 83, 0.33)
            self.sun(565, 256, 119, 82, 0.29)
        elif k == "G03":
            self.blink(
                [1.23, 1.67, 5.9, 9.5],
                595,
                140,
                [
                    ((47, 97, 59, 78, 84, 66, 92, 79, 88, 103, 68, 106), (51, 95, 70, 106, 87, 96), 24),
                    ((130, 81, 137, 57, 153, 46, 163, 53, 161, 77, 148, 86), (134, 76, 148, 83, 158, 72), 23),
                ],
            )
            self.sun(73, 146, 92, 183, 0.42)
            self.sun(513, 212, 137, 95, 0.33)
            self.breeze(34, -14, 73, 331, poly(44, 0, 101, 0, 101, 309, 44, 309), 6, "green", 0.78)
        elif k == "G04":
            self.blink(
                [2.43, 7.3, 11.8],
                520,
                300,
                [
                    ((36, 54, 76, 58, 86, 67, 84, 76, 53, 71), (40, 57, 63, 72, 82, 71), 9),
                    ((117, 87, 133, 80, 145, 84, 159, 101, 137, 98), (121, 87, 138, 99, 154, 97), 10),
                ],
                0.31,
            )
            self.steam(302, 234, 28, 64, 8, 0.69)
            self.sun(102, 56, 106, 82, 0.36)
            self.sun(536, 307, 126, 56, 0.28)
        elif k in ("G05", "G06"):
            self.sun(66, 68, 123, 129, 0.34)
            self.sun(558, 221, 124, 147, 0.39)
            if k == "G05":
                self.butterfly(2.2, 546, 102, -211, -28, 0.9)
                self.sun(306, 272, 96, 100, 0.31)
                self.breeze(479, -10, 173, 370, n=6, kind="green", scale=0.86, wind=1.06)
            else:
                self.sun(101, 312, 122, 88, 0.42)
                self.butterfly(1.7, 55, 258, 81, -91, 0.96)
                self.butterfly(10.4, 529, 166, 88, 62, 0.86)
                self.breeze(515, -12, 138, 392, n=6, kind="green", wind=1.09)
        elif k == "H01":
            self.water(402, 227, 50, 86, 28)
            self.heat(531, 139, 129, 79)
            self.sun(57, 125, 121, 165, 0.41)
            self.lamp(226, 43, 166, 104, 0.35, hot)
        elif k == "H02":
            self.heat(555, 148, 112, 96)
            self.sweat(648, 293, 49, 0.08)
            self.lamp(298, 37, 133, 81, 0.54, hot)
            self.shine(poly(300, 144, 323, 139, 343, 189, 320, 198), 320, 167, 65, 4.6, 0.88, 0.6, 13)
        elif k in ("H03", "H04"):
            if k == "H03":
                self.fan(447, 168, 29, 36)
                self.lamp(51, 117, 78, 85, 0.47)
                self.lamp(235, 25, 58, 54, 0.38, (255, 238, 199))
            else:
                self.fan(479, 150, 28, 36)
                self.lamp(51, 95, 79, 82, 0.47)
                self.lamp(234, 16, 57, 57, 0.39, (255, 238, 199))
        else:
            self.autumn()

    def pour(self, path, color):
        # Vary highlights along the existing thin stream, never move the vessel.
        pts = np.int32(path)
        x, y, w, h = cv.boundingRect(pts)
        dst = self.pic[y - 6 : y + h + 6, x - 6 : x + w + 6]
        m = cv.fillPoly(np.zeros(dst.shape[:2], "uint8"), [pts - (x - 6, y - 6)], 255)
        m = cv.GaussianBlur(m, (5, 5), 1.2).astype("f") / 255
        v = np.arange(len(m))[:, None]
        t = self.t
        phase = 0.21 * v - 17 * t + 0.65 * np.sin(0.073 * v - 9 * t)
        a = m * (0.09 + 0.54 * ease((np.sin(phase) - 0.1) * 1.32)) * self.f
        dst[:] = np.rint(dst + cv.subtract(color, dst) * a[:, :, None])

    def autumn(self):
        k, t = self.key, self.t
        if k == "J01":
            self.shower(True)
            self.breeze(-18, -12, 680, 390, 1 - oval(248, 114, 71, 59, 0.78), 10, "green", 0.91, -2.7)
            self.puddles([(329, 311, 19), (270, 345, 26), (374, 297, 16)])
            self.waves(oval(340, 322, 61, 18) + oval(289, 353, 49, 12), 0.68)
            self.lamp(353, 51, 123, 118, 0.65 * ease(t / 3), hot)
        elif k == "J02":
            self.sun(58, 126, 113, 156, 0.39)
            self.sun(572, 190, 108, 152, 0.32)
            self.waves(oval(537, 310, 28, 10) + oval(132, 339, 28, 10), 0.67)
            self.breeze(470, -12, 186, 350, n=7, kind="green", wind=1.27)
        elif k == "J03":
            self.blink(
                [1.65, 6.4, 10.3, 13.7],
                590,
                175,
                [
                    ((26, 88, 47, 88, 75, 72, 79, 88, 59, 99, 38, 98), (31, 91, 56, 100, 75, 83), 11),
                    ((117, 69, 126, 54, 156, 45, 159, 60, 140, 72), (122, 67, 140, 71, 154, 54), 10),
                ],
                0.3,
            )
            self.sun(54, 135, 107, 191, 0.43)
            self.sun(489, 229, 193, 100, 0.34)
            self.breeze(34, -15, 76, 336, poly(44, 0, 101, 0, 101, 310, 44, 310), 7, "maple", 0.87)
            self.lamp(268, 132, 19, 16, 0.39, hot)
        elif k == "J04":
            self.blink(
                [2.03, 6.3, 11.6, 15.77, 19.6],
                1130,
                316,
                [
                    ((62, 99, 82, 89, 102, 86, 96, 98, 78, 102), (66, 98, 83, 101, 96, 92), 7),
                    ((127, 79, 132, 68, 166, 61, 155, 75, 134, 81), (131, 77, 148, 79, 161, 65), 7),
                ],
            )
            self.sun(264, 64, 98, 73, 0.4)
            self.sun(151, 255, 179, 130, 0.29)
            self.shine(poly(410, 255, 433, 224, 513, 235, 492, 264), 460, 245, 131, 7.1, 1.9, 0.39, 17)
        elif k == "K01":
            self.breeze(
                139,
                -10,
                180,
                112,
                poly(161, 0, 244, 0, 244, 86, 152, 86) + poly(251, 0, 296, 0, 306, 87, 251, 87),
                10,
                "maple",
            )
            self.steam(369, 171, 28, 64, -14, 0.72)
            self.lamp(343, 49, 123, 84, 0.37)
            self.shine(poly(476, 342, 488, 278, 496, 282, 483, 342), 485, 313, 60, 5.8, 1.5, 0.66, 9)
        elif k == "K02":
            self.kitchen(10, oval(242, 128, 57, 64, 0.93))
            self.steam(398, 221, 32, 74, -15, 0.74)
            self.lamp(345, 48, 117, 71, 0.34)
            self.shine(poly(231, 287, 289, 282, 296, 294, 241, 301), 264, 290, 72, 4.4, 1.2, 0.39, 13)
        elif k == "K03":
            self.blink(
                [2.87],
                786,
                299,
                [
                    (
                        (19, 67, 50, 60, 87, 60, 101, 69, 103, 93, 76, 97, 50, 92),
                        (27, 69, 64, 104, 98, 87),
                        23,
                    ),
                    (
                        (164, 94, 179, 80, 205, 75, 224, 80, 236, 90, 211, 111, 190, 111),
                        (167, 94, 201, 116, 229, 90),
                        21,
                    ),
                ],
                0.26,
            )
            self.breeze(
                89, -13, 123, 169, poly(121, 0, 200, 0, 189, 115, 105, 144, 102, 107), 6, "maple", 0.74
            )
            self.lamp(405, 40, 112, 87, 0.47)
            self.shine(poly(199, 208, 204, 203, 224, 233, 218, 235), 211, 221, 41, 7, 2.29, 0.72, 9)
        elif k == "K04":
            self.steam(82, 291, 35, 89, -13, 0.71)
            self.kitchen(10, oval(225, 129, 55, 64, 0.97))
            for j, x in enumerate((363, 500)):
                self.lamp(x, 216, 114, 89, 0.51)
                self.steam(x + 35, 233, 23, 51, 7, 0.56)
                self.paint(oval(x, 209, 103, 88) * beat(t, 3.4 + 1.22 * j, 1.26) * 0.47, (166, 234, 255))
            self.shine(oval(378, 297, 36, 11), 378, 297, 99, 8, 2.6, 0.5, 15)
        elif k == "K05":
            self.blink(
                [2.4, 7.7, 11.8, 17.13, 21.2, 25.6, 28.5],
                485,
                190,
                [
                    ((42, 91, 54, 72, 67, 64, 84, 80, 62, 84), (47, 88, 64, 85, 80, 79), 13),
                    ((105, 75, 111, 61, 125, 55, 139, 72, 118, 73), (110, 73, 121, 72, 135, 70), 12),
                ],
                0.29,
            )
            self.steam(374, 252, 39, 102, -14, 0.82)
            self.lamp(343, 44, 103, 89, 0.41)
            self.lamp(304, 91, 29, 26, 0.53)
            self.shine(oval(372, 264, 17, 13, 0.59), 372, 264, 52, 8.3, 1.65, 0.41, 10)
        elif k == "L01":
            self.kitchen(11, oval(242, 118, 51, 58, 0.97))
            self.sun(483, 283, 142, 128, 0.34)
            self.sun(75, 129, 83, 156, 0.28)
            self.steam(393, 236, 30, 72, -12, 0.77)
            self.steam(447, 245, 26, 66, 11, 0.75)
        elif k in ("L02", "L03"):
            if k == "L02":
                self.blink(
                    [1.7, 5.7, 10.3, 15.3],
                    374,
                    122,
                    [
                        ((43, 86, 58, 69, 73, 65, 87, 82, 65, 85), (50, 84, 65, 82, 84, 80), 12),
                        ((120, 70, 130, 52, 146, 50, 160, 66, 136, 68), (124, 68, 141, 67, 155, 62), 13),
                    ],
                )
                pane = poly(73, 0, 302, 0, 302, 118, 219, 118, 193, 32, 143, 18, 99, 40, 87, 107, 68, 121)
                self.steam(69, 138, 24, 68, -17, 0.67)
                self.shine(oval(42, 167, 29, 32, 0.67), 42, 167, 75, 7.4, 1.86, 0.41, 11)
            else:
                self.blink(
                    [2.47, 6.9, 12.3, 16.4, 22.1, 26.8],
                    992,
                    309,
                    [
                        ((42, 85, 50, 61, 64, 56, 68, 77, 58, 86), (47, 81, 56, 85, 65, 75), 17),
                        ((98, 96, 107, 68, 122, 72, 144, 106, 119, 102), (102, 93, 119, 103, 138, 102), 21),
                    ],
                )
                pane = poly(
                    95, 0, 395, 0, 395, 68, 360, 82, 323, 133, 249, 111, 207, 109, 196, 43, 148, 11, 89, 26
                )
                self.steam(78, 276, 47, 97, 19, 0.79, 1.15)
                self.steam(158, 277, 45, 68, 23, 0.58)
                self.steam(128, 198, 29, 68, -14, 0.68)
                self.pour(
                    [(438, 669), (450, 669), (446, 720), (444, 776), (441, 801), (439, 773), (441, 716)],
                    (105, 211, 255),
                )
            self.breeze(55, -12, 360, 166, pane, 21, "maple", 1.04)
            self.sun(513, 123, 120, 135, 0.33)
        elif k == "M01":
            self.kitchen(12, oval(199, 126, 51, 58, 0.99))
            self.steam(424, 243, 32, 86, 18, 0.77)
            self.pour(
                [(1232, 653), (1244, 656), (1257, 680), (1263, 731), (1256, 731), (1249, 682)],
                (172, 242, 255),
            )
            self.lamp(308, 48, 125, 85, 0.35)
        elif k == "M02":
            self.blink(
                [2.1, 7.1, 12.3, 16.5, 21.1],
                463,
                271,
                [
                    ((86, 125, 116, 96, 130, 98, 125, 115, 97, 128), (91, 123, 109, 120, 125, 108), 13),
                    ((153, 96, 164, 75, 179, 64, 184, 79, 173, 91), (158, 93, 170, 90, 181, 76), 15),
                ],
            )
            self.snow(
                poly(181, 12, 251, 12, 251, 122, 224, 123, 202, 77, 171, 55)
                + poly(262, 33, 314, 35, 328, 122, 262, 122),
                159,
                0,
                186,
                136,
                56,
            )
            self.steam(485, 247, 34, 79, -18, 0.82)
            self.lamp(285, 34, 95, 70, 0.38)
            for j in range(3):
                self.paint(
                    oval(206 + j * 3, 299 + 10 * j, 28, 9) * beat(t, 2.2 + 1.1 * j, 0.85) * 0.63,
                    (110, 223, 255),
                )
            self.shine(poly(194, 195, 265, 185, 273, 235, 201, 247), 230, 217, 116, 9, 2.1, 0.3, 17)
        elif k == "M03":
            self.blink(
                [2.83, 6.27, 11.3, 15.1],
                1260,
                318,
                [
                    ((59, 128, 67, 108, 83, 106, 103, 121, 79, 131), (66, 128, 82, 131, 97, 120), 16),
                    (
                        (132, 105, 136, 82, 157, 75, 180, 86, 164, 99, 144, 105),
                        (137, 101, 158, 103, 176, 86),
                        18,
                    ),
                ],
            )
            self.snow(
                poly(49, 0, 102, 0, 102, 111, 24, 96) + poly(114, 0, 193, 0, 195, 54, 151, 82, 114, 107),
                14,
                -12,
                198,
                141,
                55,
            )
            self.lamp(319, 55, 113, 77, 0.35)
            for x, y in [(610, 157), (626, 173), (634, 150), (616, 185), (627, 124)]:
                self.lamp(x, y, 8, 9, 0.69, hot)
        else:
            raise KeyError(k)


if __name__ == "__main__":
    main()
