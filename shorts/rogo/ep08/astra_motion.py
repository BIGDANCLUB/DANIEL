"""第8話の本編用クリップ。PyAV、OpenCV、NumPyを使用。

全場面は python astra_motion.py、個別なら python astra_motion.py B04 L01b。
ASTRA_REVIEW=1 を付けると、各動画から4コマを _work/ep08_motion に保存する。
元の絵と同じ構図に戻し、最後の1コマを本編側で延長できるようにする。
"""

import json
import os
import signal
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
WORK = ROOT.parents[2] / "_work/ep08_motion"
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
                    samples.append(cv.resize(pic, (320, 180), interpolation=cv.INTER_AREA))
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
        encode(k, 20 if k in ("E04", "B01", "C02", "L01", "L01b", "G02") else 17)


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
        self.progress = i / (n - 1)
        self.seconds = (n - 1) / 30
        self.f = float(ease((n - 1 - i) / 17))
        self.pic = self.src.copy()
        if self.f:
            self.scene()
        return self.pic

    def breeze(self, x, y, w, h, mask=None, n=14, scale=1, wind=0.52):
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
            color = (54 + 34 * d, 139 + 62 * d, 99 + 96 * d)
            area = box(int(u), int(v), int(r + 3), int(r + 3))
            dst = self.pic[scaled(area)]
            angle = phi * 0.9 + sin(phi) + a * 6
            p = (3 * (u - area[1].start), 3 * (v - area[0].start))
            turn = 0.2 + 0.48 * abs(sin(phi * 1.4))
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
            skin = cv.GaussianBlur(cv.inpaint(dst, m, 5, cv.INPAINT_NS), (9, 9), 2)
            u = np.linspace(0, 1, 36)[:, None]
            l, c, r = np.float32(curve).reshape(3, 2) - origin
            c[1] -= 2 * peak * (1 - f)
            arc = l * (1 - u) ** 2 + 2 * c * u * (1 - u) + r * u**2
            yy, xx = np.indices(m.shape)
            cover = ease((np.interp(xx, arc[:, 0], arc[:, 1]) - yy + 1) / 2)
            alpha = (cover + (1 - cover) * ease((f - 0.58) / 0.37)) * cv.GaussianBlur(m, (5, 5), 1) / 255
            lid = np.uint8(dst + (skin.astype("f") - dst) * alpha[:, :, None])
            cv.polylines(lid, [np.int32(arc * 16)], False, (22, 32, 51), 2, cv.LINE_AA, 4)
            z = float(ease(f * 2.8))
            cv.addWeighted(dst, 1 - z, lid, z, 0, dst)

    def fan(self, x, y, w, h):
        # Blade shadows pass behind the stationary wire guard.
        b = box(x, y, w + 1, h + 1)
        u, v = (X[b] - x) / w, (Y[b] - y) / h
        r = np.hypot(u, v)
        phase = 3 * np.arctan2(v, u) + 2 * r - 26 * self.t
        self.paint(ease((1 - r) * 10) * ease((r - 0.19) * 15) * (0.24 + 0.21 * np.cos(phase)), hot, b)

    def scene(self):
        k, t = self.key, self.t
        if k == "A01":
            self.sun(103, 104, 115, 108, 0.44)
            self.sun(462, 167, 158, 81, 0.31)
            self.lamp(116, 97, 55, 56, 0.47)
            self.shine(poly(144, 277, 200, 239, 281, 258, 237, 297), 212, 265, 172, 7, 2, 0.26, 21)
            self.shine(poly(282, 337, 364, 287, 370, 292, 289, 342), 326, 313, 107, 7, 1, 0.66, 10)
        elif k == "A02":
            self.sun(110, 230, 154, 175, 0.45)
            self.sun(421, 286, 222, 99, 0.33)
            self.breeze(-15, -15, 230, 390, n=7, wind=0.65)
            self.shine(poly(290, 220, 300, 171, 389, 169, 392, 217), 341, 193, 127, 6, 1, 0.26, 17)
            for x in (281, 398):
                self.paint(oval(x, 231, 15, 32) * 0.56 * beat(t, 1.6, 1.4), (55, 90, 255))
        elif k == "A03":
            window = poly(230, 14, 354, 21, 404, 45, 451, 115, 417, 122, 411, 166, 242, 162)
            self.breeze(200, -8, 266, 197, window, 10, scale=0.79)
            self.sun(308, 97, 115, 123, 0.47)
            self.sun(515, 153, 87, 130, 0.32)
            self.glasses(128, 67, 151, 57, 10, 7, 6.4, 1.23)
            self.shine(oval(318, 292, 37, 22), 318, 292, 104, 6.5, 3, 0.37, 14)
        elif k == "A04":
            self.blink(
                [2.2, 6.8, 11.6, 15.1],
                585,
                148,
                [
                    ((35, 71, 45, 55, 65, 50, 86, 53, 91, 59, 70, 65, 40, 72), (37, 69, 60, 68, 88, 57), 12),
                    (
                        (139, 47, 143, 35, 160, 29, 176, 29, 191, 36, 173, 42, 150, 47),
                        (140, 46, 161, 47, 189, 36),
                        13,
                    ),
                ],
            )
            self.sun(371, 73, 95, 84, 0.44)
            self.sun(563, 58, 96, 112, 0.42)
            self.breeze(276, -15, 177, 173, poly(281, 32, 370, 42, 415, 63, 415, 148, 288, 129), 7, scale=0.8)
        elif k == "B02":
            self.chime_office()
            self.steam(84, 255, 24, 68, 12, 0.79)
            self.lamp(153, 110, 89, 89, 0.29)
            self.glasses(276, 101, 302, 94, 10, 6)
            self.shine(oval(184, 248, 38, 13), 184, 248, 115, 5.1, 1, 0.41, 14)
        elif k == "B03":
            self.steam(69, 273, 29, 71, 8, 0.76)
            self.steam(521, 235, 23, 65, -13, 0.8)
            self.glasses(432, 101, 452, 108, 8, 6, 8.1, 3)
            self.lamp(102, 115, 32, 36, 0.49)
            self.lamp(328, 34, 95, 79, 0.23)
            for j, (x, y) in enumerate(
                [(182, 328), (190, 311), (214, 303), (269, 298), (329, 301), (368, 283), (396, 255)]
            ):
                strength = beat(t % 15, 2 + j * 0.91, 1.37)
                if strength:
                    self.paint(oval(x, y, 24, 19) * strength * 0.64, (86, 175, 255))
        elif k == "B04":
            self.fan(215, 224, 13, 14)
            self.lamp(252, 95, 85, 54, 0.39)
            self.lamp(484, 142, 40, 62, 0.46)
            self.glasses(329, 160, 342, 155, 6, 4)
            self.sun(592, 254, 92, 131, 0.38)
            self.breeze(518, 60, 139, 308, n=5, scale=0.83)
        else:
            self.journey()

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

    def chime_office(self):
        self.chime(
            13,
            10,
            50,
            87,
            [(45, 86), (51, 86), (51, 111), (68, 112), (54, 210), (18, 204), (31, 110), (45, 110)],
            (48, 86),
        )

    def journey(self):
        k, t = self.key, self.t
        if k == "C01":
            self.lamp(26, 45, 66, 73, 0.65)
            self.sun(51, 119, 79, 139, 0.45)
            self.glasses(435, 110, 453, 103, 8, 5)
            self.windshield(
                poly(0, 79, 25, 24, 78, 43, 51, 192, 0, 211)
                + poly(565, 45, 615, 25, 639, 57, 639, 204, 590, 191),
                240,
            )
        elif k == "C03":
            self.sun(222, 63, 91, 63, 0.42)
            self.lamp(566, 101, 124, 102, 0.38)
            self.shine(
                poly(441, 146, 634, 125, 634, 182, 570, 197, 468, 193), 540, 157, 275, 5.3, 1, 0.34, 25
            )
            self.shine(
                poly(190, 149, 335, 149, 335, 181, 271, 181, 184, 170), 260, 161, 210, 5.3, 2.5, 0.34, 19
            )
            self.breeze(
                147, -13, 215, 170, poly(170, 43, 273, 55, 348, 105, 189, 114, 161, 104), 8, scale=0.78
            )
        elif k == "C04":
            self.blink(
                [2.4, 2.83, 8.2, 13.9, 18.2],
                735,
                390,
                [
                    ((24, 46, 33, 32, 44, 28, 56, 31, 65, 45, 48, 47), (26, 45, 46, 48, 64, 44), 16),
                    ((109, 47, 118, 34, 128, 30, 140, 33, 152, 50, 134, 50), (111, 46, 130, 51, 150, 50), 16),
                ],
            )
            self.lamp(74, 171, 49, 46, 0.67)
            self.lamp(143, 59, 41, 50, 0.58)
            self.lamp(393, 75, 23, 29, 0.66)
            self.shine(poly(41, 105, 126, 71, 118, 166, 31, 197), 75, 133, 179, 6, 2, 0.23, 26)
            self.lamp(133, 266, 130, 99, 0.24)
        elif k == "C05":
            self.sun(109, 63, 139, 117, 0.46)
            self.sun(171, 303, 171, 67, 0.43)
            self.breeze(
                -15,
                -15,
                550,
                390,
                1 - oval(218, 122, 55, 54, 0.83) - oval(338, 130, 47, 52, 0.78),
                12,
                scale=0.9,
                wind=0.72,
            )
            self.glasses(333, 133, 346, 132, 6, 4, 8.1)
        elif k == "D01":
            self.waves(
                poly(462, 113, 639, 116, 639, 144, 595, 144, 580, 134, 552, 123, 522, 138, 463, 136), 0.87
            )
            self.sun(462, 316, 182, 80, 0.4)
            self.breeze(12, -12, 318, 136, n=7, wind=1.1)
            self.shine(oval(410, 91, 44, 44), 410, 91, 137, 6.7, 2, 0.26, 14)
        elif k == "D02":
            self.blink(
                [2.8, 9, 14.5, 18.2, 23, 27.2],
                380,
                225,
                [
                    ((37, 100, 54, 85, 79, 70, 86, 73, 71, 92, 49, 102), (39, 99, 64, 98, 82, 73), 9),
                    ((116, 53, 120, 41, 147, 25, 149, 32, 138, 48, 122, 55), (117, 52, 136, 51, 147, 28), 10),
                ],
            )
            self.waves(poly(0, 138, 99, 138, 58, 162, 27, 189, 0, 194), 0.78)
            self.sun(60, 40, 77, 78, 0.45)
            self.breeze(-14, -16, 316, 176, 1 - oval(144, 100, 79, 83, 0.88), 9, wind=1.38)
            self.shine(
                poly(315, 249, 393, 237, 448, 225, 421, 303, 319, 318, 282, 313),
                366,
                268,
                215,
                8.9,
                1,
                0.24,
                23,
            )
        elif k == "D03":
            self.sun(84, 88, 146, 121, 0.46)
            self.sun(342, 298, 88, 92, 0.49)
            self.glasses(212, 103, 230, 96, 8, 5)
            self.breeze(-10, -12, 186, 382, n=8)
            self.shine(poly(10, 167, 120, 167, 151, 175, 99, 192, 16, 192), 85, 176, 182, 6, 2, 0.32, 21)
        elif k == "D04":
            self.lamp(584, 134, 70, 87, 0.46)
            self.lamp(79, 34, 51, 71, 0.37, (255, 227, 176))
            for x, y, phase in [(228, 245, 1), (431, 252, 3)]:
                self.paint(oval(x, y, 105, 56) * (0.094 + 0.084 * sin(1.55 * t + phase)), (211, 231, 255))
            self.shine(oval(582, 171, 23, 20), 582, 171, 78, 7, 1, 0.48, 8)
        elif k == "D05":
            self.steam(487, 267, 46, 105, 22, 0.91, 0.87)
            self.steam(525, 258, 28, 69, -13, 0.68, 0.83)
            self.waves(poly(0, 293, 68, 275, 55, 323, 0, 354), 0.77)
            self.sun(51, 109, 84, 136, 0.46)
            self.breeze(-10, -14, 117, 395, n=6)
            self.lamp(454, 218, 30, 34, 0.49)
        elif k == "D06":
            self.steam(34, 120, 47, 96, 24, 0.77, 0.68)
            self.lamp(108, 70, 58, 59, 0.45)
            self.glasses(255, 130, 282, 120, 10, 6)
            self.sun(328, 53, 94, 68, 0.42)
            self.shine(oval(507, 220, 41, 26), 507, 220, 116, 5.6, 2, 0.44, 12)
            self.shine(oval(448, 175, 10, 13), 448, 175, 32, 5.6, 1.1, 0.62, 6)
        elif k == "D07":
            self.steam(122, 272, 34, 91, 15, 0.83)
            self.steam(177, 270, 19, 49, -10, 0.73)
            self.waves(poly(57, 273, 213, 271, 205, 291, 129, 302, 77, 282), 0.68)
            self.sun(79, 69, 116, 103, 0.44)
            self.shine(poly(215, 94, 264, 99, 264, 113, 215, 116), 239, 106, 77, 4.9, 1, 0.67, 9)
            self.shine(oval(490, 287, 14, 33), 490, 287, 75, 4.9, 2, 0.56, 9)
            self.paint(
                poly(180, 246, 185, 246, 176, 270, 172, 270) * (0.42 + 0.4 * np.sin(Y * 1.34 - 21 * t))
            )
        else:
            self.travel()

    def windshield(self, mask, speed):
        u = (X + Y * 0.26 + speed * self.t) % 827
        self.paint(mask * (0.21 * beat(u, 187, 54) + 0.11 * beat(u, 250, 13) + 0.13 * beat(u, 557, 98)))

    def scroll(self, mask, strips):
        # Cut strips from the source, with an overlap at the wrap point.
        if not hasattr(self, "scenery"):
            self.scenery = []
            for x, r, y, d, speed in strips:
                area = np.s_[y:d, x:r]
                layer = self.src[scaled(area)]
                if self.key == "B01":
                    # Use only the clear part of the pane, away from the wiper, glove and frame.
                    l, r0 = (74, 163) if y < 100 else (36, 73)
                    layer = self.src[3 * y : 3 * d, 3 * l : 3 * r0]
                w = layer.shape[1]
                blend_w = w // 6
                a = ease(np.arange(blend_w, dtype="f") / blend_w)[None, :, None]
                tile = layer[:, :-blend_w].copy()
                tile[:, :blend_w] = np.rint(layer[:, -blend_w:] * (1 - a) + tile[:, :blend_w] * a)
                tile = cv.blur(
                    cv.copyMakeBorder(tile, 0, 0, 12, 12, cv.BORDER_WRAP), (int(abs(speed) / 52) * 2 + 3, 1)
                )[:, 12:-12]
                alpha = mask[area] * ease((Y[area] - y) / 5) * ease((d - Y[area]) / 4)
                if self.key != "B01":
                    alpha *= ease((r - X[area]) / 21)
                    if x > 0:
                        alpha *= ease((X[area] - x) / 17)
                m = cv.resize(alpha, self.src[scaled(area)].shape[1::-1])
                self.scenery.append((scaled(area), cv.repeat(tile, 1, 8), cv.merge([m] * 3), speed * 3))
        for area, tile, alpha, speed in self.scenery:
            dst = self.pic[area]
            start = round(self.t * speed) % (tile.shape[1] // 8)
            moved = tile[:, start : start + dst.shape[1]]
            self.mix(dst, moved, alpha, self.f)

    @staticmethod
    def mix(dst, layer, alpha, f):
        if alpha.ndim == 2:
            alpha = cv.merge([alpha] * 3)
        delta = cv.subtract(layer, dst, dtype=cv.CV_32F)
        cv.add(dst, cv.multiply(delta, alpha, scale=float(f)), dst, dtype=cv.CV_8U)

    def ribbon(self, bounds, top, bottom, span, speed, strength=1, mask=None):
        """Scroll material between two receding edges in its own coordinates."""
        x0, y0, x1, y1 = bounds
        area = np.s_[y0 * 3 : y1 * 3, x0 * 3 : x1 * 3]
        dst = self.pic[area]
        if not hasattr(self, "bands"):
            self.bands = {}
        if bounds not in self.bands:
            yy, xx = np.indices(dst.shape[:2], dtype="f") / 3
            xx += x0
            yy += y0
            high = top[0] + xx * top[1]
            low = bottom[0] + xx * bottom[1]
            v = (yy - high) / np.maximum(0.1, low - high)
            a = ease(np.minimum(yy - high, low - yy) / 1.55)
            if mask is not None:
                a *= cv.resize(mask[y0:y1, x0:x1], dst.shape[1::-1])
            self.bands[bounds] = xx, v, a
        xx, v, a = self.bands[bounds]
        start, end = span
        width = end - start
        dx = width * 0.21
        xpos = (xx - start + speed * self.t) % (width - dx) + start

        def sample(x):
            high = top[0] + x * top[1]
            y = high + v * (bottom[0] + x * bottom[1] - high)
            return cv.remap(self.src, 3 * x, 3 * y, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)

        band = sample(xpos)
        self.mix(band, sample(xpos + width - dx), ease(1 - (xpos - start) / dx), 1)
        if abs(speed) > 90:
            band = cv.blur(band, (int(abs(speed) / 80) * 2 + 1, 1))
        self.mix(dst, band, a, self.f * strength)

    def road(self):
        # Inverse distance along the ground plane. Nothing above the road,
        # including the silhouette of the van and its wheels, is reprojected.
        fast = self.key == "C02"
        if fast:
            horizon, vanish, slope, spacing, rate = 177, 490, -0.313, 114, 1.39
            road = poly(399, 218, 490, 178, 639, 266, 639, 359, 372, 359, 399, 346, 427, 295, 398, 281)
            self.ribbon((0, 184, 137, 241), (188, 0), (238, -0.13), (0, 134), 174, 0.91)
            self.ribbon((0, 238, 136, 300), (265, -0.174), (296, -0.215), (0, 135), 635)
            self.ribbon(
                (526, 184, 640, 238), (35, 0.292), (-13, 0.389), (557, 637), -207, mask=ease((X - 530) / 34)
            )
            self.shine(
                poly(157, 183, 168, 143, 320, 141, 327, 193, 320, 242, 160, 237),
                237,
                189,
                235,
                2.7,
                0.84,
                0.24,
                30,
            )
        else:
            horizon, vanish, slope, spacing, rate = 133, 213, 0.34, 48, 1.16
            road = poly(126, 212, 213, 135, 302, 191, 254, 204, 186, 204)
            field = poly(0, 141, 175, 141, 111, 214, 0, 223) + poly(252, 143, 400, 142, 381, 182, 312, 177)
            self.scroll(
                field,
                [
                    (0, 127, 139, 160, 67),
                    (0, 115, 155, 186, 166),
                    (0, 98, 181, 223, 387),
                    (283, 381, 144, 179, -132),
                ],
            )
            self.windshield(poly(15, 86, 40, 39, 410, 95, 391, 149, 38, 134), -282)
        if not hasattr(self, "asphalt"):
            x, y, w, h = cv.boundingRect(np.uint8(road > 0.01))
            b = np.s_[y : y + h, x : x + w]
            d = np.maximum(Y[b] - horizon, 2)
            u = X[b] - vanish - slope * d
            # Match the hand-drawn stripe centres and gaps at the last frame.
            if fast:
                edges = [181, 184, 188, 190, 192, 194, 198, 203, 211, 223, 245, 291, 347, 427]
                rows = [177, 189, 211, 245, 291, 347, 360]
                centers = [490, 483, 474, 462.6, 451, 442, 439]
            else:
                edges = [
                    141,
                    143,
                    146,
                    148,
                    150,
                    152,
                    155,
                    157,
                    160,
                    162,
                    165,
                    169,
                    173,
                    180,
                    188,
                    202,
                    213,
                    234,
                ]
                rows = [133, 155, 165, 175, 188, 202, 215]
                centers = [213, 215.7, 218.7, 222.8, 229, 236, 243]
            along = np.interp(Y[b], edges, np.arange(len(edges)) * 0.5).astype("f")
            lane = X[b] - np.interp(Y[b], rows, centers).astype("f")
            orig = self.src[scaled(b)]
            size = orig.shape[1::-1]
            clean = cv.GaussianBlur(orig, (9, 13), 3)
            # Replace existing broken line with asphalt from the adjacent lane.
            surface = clean.copy()
            # Fill from a short span on the right; the sampling distance
            # also shrinks towards the horizon.
            for row in range(len(surface)):
                delta = max(1, y + row / 3 - horizon)
                center = round((np.interp(y + row / 3, rows, centers) - x) * 3)
                radius = round(3 * (delta * (0.145 if fast else 0.113) + 3))
                a, bx = max(0, center - radius), min(size[0], center + radius)
                left = min(size[0] - 4, bx + 1)
                if a < bx:
                    if left + bx - a <= size[0] and delta > 26:
                        surface[row, a:bx] = clean[row, left : left + bx - a]
                    else:
                        surface[row, a:bx] = np.mean(clean[row, left : left + 4], axis=0)
            mask = ease((d * (0.145 if fast else 0.113) + 3 - abs(lane)) / 2)
            self.mix(clean, surface, cv.resize(mask, size), 1)
            self.asphalt = b, clean, cv.resize(road[b] * ease((d - 4) / 11), size), d, u, along, lane
        b, base, alpha, d, u, along, lane = self.asphalt
        depth = spacing / d + rate * (self.t - self.seconds)
        grain = cv.remap(noise(), u * 97 / d + 310, depth * 143, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP)
        asphalt = base.copy()
        shade = cv.resize((grain - 0.5) * 34, base.shape[1::-1])
        cv.add(base, cv.merge([shade] * 3), asphalt, dtype=cv.CV_8U)
        phase = (along - rate * (self.t - self.seconds)) % 1
        radius = np.minimum(8, d * 0.055) if fast else d * 0.04
        dash = ease((0.292 - abs(phase - 0.25)) * 12) * ease((radius + 0.85 - abs(lane)) / 1.45)
        # Keep the markings in motion through the penultimate frames.
        self.f = float(ease((self.seconds - self.t) * 12))
        self.mix(self.pic[scaled(b)], asphalt, alpha, self.f)
        self.paint(road[b] * ease((d - 4) / 11) * dash * 0.96, (233, 245, 255), b)
        self.f = float(ease((self.seconds - self.t) * 30 / 17))
        if fast:
            rail = poly(0, 242, 136, 222, 136, 239, 0, 264) + poly(505, 182, 639, 210, 639, 221, 521, 191)
            self.paint(rail * beat((X + self.t * 640) % 242, 66, 44) * 0.43)
            self.windshield(poly(348, 149, 371, 162, 382, 198, 349, 198), -420)

    def travel(self):
        k = self.key
        if k in ("C02", "G02"):
            self.road()
        elif k == "B01":
            glass = poly(
                72,
                0,
                118,
                0,
                170,
                20,
                164,
                188,
                130,
                196,
                110,
                191,
                92,
                198,
                74,
                220,
                75,
                239,
                30,
                246,
                42,
                146,
            )
            glass *= ease((X - 71 + Y * 0.17) / 4)
            self.scroll(glass, [(0, 169, 0, 193, 159), (0, 159, 187, 248, 212)])
            self.windshield(glass + poly(186, 26, 258, 42, 258, 143, 180, 182), 218)
            self.sun(559, 213, 98, 147, 0.28)
        elif k == "G01":
            sea = poly(552, 181, 639, 180, 639, 219, 607, 221, 580, 211, 568, 194)
            self.waves(sea, 0.95)
            self.foam(sea, 555, 188, 0.28, 27, 13, 1)
            self.breeze(-14, -14, 270, 147, 1 - oval(147, 132, 47, 52, 0.84), 8, wind=1.3)
            self.sun(38, 55, 94, 98, 0.44)
            self.glasses(142, 147, 158, 152, 7, 4)
            self.shine(poly(317, 103, 393, 109, 385, 148, 314, 142), 351, 124, 111, 7.4, 1, 0.34, 17)
        else:
            self.rainy_days()

    def foam(self, mask, x, y, slope, width, speed, direction):
        # Whitecaps travel aft along the wake. A second scale breaks up the crests.
        left, top, w, h = cv.boundingRect(np.uint8(mask > 0.01))
        b = np.s_[top : top + h, left : left + w]
        u = X[b] - x
        v = Y[b] - y - u * slope
        z = u + direction * self.t * speed
        n = cv.remap(noise(), z * 0.86, v * 3.7 + self.t * 7, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP)
        streak = ease((n + 0.085 * np.sin(z * 0.19 + v * 1.2) - 0.41) * 3.8) * beat(v, 0, width)
        self.paint(streak * mask[b] * (0.44 if self.key == "L01" else 0.91), hot, b)

    def rain(self, mask, driving=False):
        # Two depths: streaks beyond the glass, slower beads collecting on it.
        t = self.t
        if not hasattr(self, "rain_layers"):
            layers = []
            for j in range(3):
                m = np.zeros((450, 720), "f")
                for a, b, c, d, e, q in self.seeds[: (680 if j < 2 else 178)]:
                    x, y = int(a * 720), int(b * 450)
                    length = (5 + 7 * j + int(e * 9)) if j < 2 else int(e * e * 23)
                    cv.line(
                        m,
                        (x, y),
                        (x - int(length * (0.32 if driving else 0.12)), y + length),
                        0.23 + 0.6 * c,
                        1,
                    )
                    if j == 2:
                        cv.circle(m, (x - int(length * (0.32 if driving else 0.12)), y + length), 1, 0.99, -1)
                layers.append(cv.GaussianBlur(m, (5, 5), 0.67))
            self.rain_layers = layers
        x, y, w, h = cv.boundingRect(np.uint8(mask > 0.01))
        b = np.s_[y : y + h, x : x + w]
        a = np.zeros_like(X[b])
        for j, layer in enumerate(self.rain_layers):
            dy = t * [253, 402, 37][j] + (6 * sin(3.5 * t) if j == 2 else 0)
            a += (
                cv.remap(
                    layer,
                    X[b] + dy * (0.32 if driving else 0.12),
                    Y[b] - dy,
                    cv.INTER_LINEAR,
                    borderMode=cv.BORDER_WRAP,
                )
                * [0.43, 0.55, 0.8][j]
            )
        self.paint(mask[b] * a, (255, 249, 230), b)

    def dryer(self, x, y, w, h, loops, tilt):
        # Project the rotating contents of the drum into the oval glass.
        b = box(x, y, w + 6, h + 3)
        u, v = (X[b] - x - (Y[b] - y) * tilt) / w, (Y[b] - y) / h
        a = ease((1 - u * u - v * v) * 5)
        dst = self.pic[scaled(b)]
        angle = loops * 2 * pi * self.progress
        c, s = cos(angle), sin(angle)
        xx = (u * c + v * s) * w + (v * c - u * s) * h * tilt + x - b[1].start
        yy = (v * c - u * s) * h + y - b[0].start
        size = dst.shape[1::-1]
        moved = cv.remap(
            dst,
            cv.resize(xx * 3 + 1, size),
            cv.resize(yy * 3 + 1, size),
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
        self.mix(dst, moved, cv.resize(a, size), self.f)

    def rainy_days(self):
        k, t = self.key, self.t
        if k == "E01":
            mask = poly(25, 120, 56, 32, 114, 54, 105, 167, 35, 180) + poly(
                523, 56, 585, 30, 618, 127, 608, 179, 536, 165
            )
            mask += poly(
                224,
                87,
                295,
                84,
                300,
                101,
                341,
                101,
                344,
                84,
                411,
                86,
                411,
                101,
                380,
                107,
                370,
                132,
                269,
                136,
                259,
                104,
                224,
                100,
            )
            self.rain(mask)
            self.lamp(316, 58, 57, 36, 0.26)
            self.glasses(489, 117, 501, 114, 5, 4)
        elif k == "E02":
            self.rain(
                poly(24, 132, 71, 31, 169, 62, 153, 146, 136, 190, 36, 209)
                + poly(411, 90, 560, 91, 545, 141, 460, 146)
            )
            self.glasses(282, 86, 316, 77, 13, 7)
            for x, start, y in [(193, 0, 269), (409, 0.64, 282), (293, 0.39, 292)]:
                q = (t * 0.93 + start) % 1
                self.paint(oval(x, int(y + 62 * q * q), 2, 4) * beat(q, 0.5, 0.49) * 0.86)
        elif k == "E03":
            self.dryer(50, 72, 30, 64, 9, 0.088)
            self.dryer(46, 266, 31, 65, -8, -0.025)
            self.dryer(124, 87, 18, 46, 8, 0.04)
            self.dryer(125, 223, 18, 43, -9, -0.01)
            self.rain(
                poly(327, 31, 421, 15, 421, 55, 381, 70, 381, 115, 327, 121)
                + poly(441, 11, 494, 2, 493, 104, 458, 126, 452, 69)
            )
            self.glasses(394, 88, 405, 91, 5, 4)
            self.shine(oval(61, 121, 59, 121), 61, 121, 186, 4.5, 1, 0.23, 15)
        elif k == "E04":
            glass = poly(0, 75, 44, 12, 99, 48, 70, 193, 0, 258) + poly(482, 72, 635, 11, 639, 274, 502, 213)
            self.rain(glass, True)
            self.rain(poly(28, 12, 633, 9, 636, 345, 0, 345, 0, 73) * 0.32, True)
            self.windshield(glass, 379)
            self.glasses(382, 126, 400, 126, 7, 4)
        elif k == "E05":
            lake = poly(325, 155, 639, 154, 639, 192, 560, 191, 551, 164, 470, 164, 447, 187, 343, 181)
            self.waves(lake, 0.89)
            self.sun(118, 69, 150, 130, 0.41)
            self.sun(312, 300, 164, 91, 0.36)
            self.breeze(325, -15, 330, 385, 1 - oval(312, 135, 44, 61), 9, scale=0.85)
            self.shine(poly(175, 34, 230, 56, 230, 81, 171, 63), 202, 59, 82, 6.4, 2, 0.5, 14)
        elif k == "E06":
            self.waves(poly(521, 127, 639, 127, 639, 156, 522, 155), 0.91)
            self.glasses(458, 112, 477, 103, 8, 5)
            self.sun(325, 308, 113, 51, 0.47)
            self.steam(188, 266, 21, 55, -11, 0.61)
            self.steam(364, 254, 19, 48, 8, 0.54)
            self.shine(oval(337, 169, 20, 18), 337, 169, 57, 6, 2, 0.57, 9)
        elif k == "E07":
            self.blink(
                [1.7, 2.1, 7.8, 13.9, 16.6],
                1110,
                295,
                [
                    (
                        (44, 66, 47, 59, 54, 58, 65, 64, 73, 74, 69, 87, 58, 87, 48, 81),
                        (45, 67, 55, 88, 70, 84),
                        18,
                    ),
                    (
                        (103, 63, 106, 55, 117, 53, 134, 58, 141, 65, 135, 78, 125, 85, 113, 81, 105, 73),
                        (105, 66, 119, 86, 138, 72),
                        22,
                    ),
                ],
            )
            self.waves(poly(285, 119, 362, 119, 355, 130, 336, 141, 284, 140), 0.57, gold)
            self.lamp(70, 294, 69, 83, 0.56)
            self.lamp(316, 115, 50, 14, 0.46)
            self.glasses(233, 109, 255, 112, 9, 5)
            self.shine(oval(240, 325, 33, 16), 240, 325, 105, 6.1, 2, 0.46, 14)
        else:
            self.festival()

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

    def fireworks(self):
        # Stagger launch, burst, deceleration, gravity and fading sparks.
        t = self.t
        for j, (x, y, r, col) in enumerate(
            [
                (89, 60, 57, (82, 101, 255)),
                (218, 74, 63, gold),
                (139, 42, 55, (145, 122, 255)),
                (74, 125, 37, gold),
            ]
        ):
            q = (t + 4.8 - j * 1.29) % 5.45
            if q > 2.7:
                continue
            b = box(x, y, r + 11, 176)
            a = np.zeros_like(X[b])

            def pt(u, v, b=b):
                return (round((u - b[1].start) * 16), round((v - b[0].start) * 16))

            if q < 0.72:
                for h in range(15):
                    s = max(0, (q - 0.014 * h) / 0.72)
                    cv.circle(
                        a,
                        pt(112 + (x - 112) * s, y + (211 - y) * (1 - s) ** 1.6),
                        14,
                        1 - h / 16,
                        -1,
                        shift=4,
                    )
                glow = 0.13 * q
            else:
                u = q - 0.72
                glow = float(ease(1 - u / 1.64))
                for c, d, e, g, phase, _ in self.seeds[80 * j : 80 * j + 80]:
                    angle = c * 2 * pi
                    size = r * (0.49 + 0.57 * d**0.55)

                    def spark(age, size=size, x=x, y=y, angle=angle):
                        radius = size * (1 - np.exp(-2.1 * age))
                        return pt(x + radius * cos(angle) + 3 * age, y + radius * sin(angle) + 11 * age**2)

                    cv.line(
                        a,
                        spark(u),
                        spark(max(0, u - 0.09 - 0.11 * e)),
                        (0.76 + 0.24 * sin(26 * u + 6 * phase)) * glow,
                        1,
                        shift=4,
                    )
                    cv.circle(a, spark(u), 10, glow, -1, shift=4)
            self.paint(0.81 * a + 0.68 * cv.GaussianBlur(a, (9, 9), 1.9), hot, b)
            self.paint(oval(x, y, r + 27, r + 33) * (0.49 * glow), col)
            self.paint(oval(428, 155, 155, 89) * (0.26 * glow), col)
            self.paint(oval(210, 193, 36, 52) * (0.51 * glow), col)
        self.waves(poly(4, 223, 139, 223, 139, 261, 123, 271, 65, 271, 12, 243), 0.67, gold)

    def festival(self):
        k = self.key
        if k == "F01":
            self.fan(453, 214, 31, 37)
            self.lamp(122, 71, 67, 70, 0.5)
            self.lamp(351, 20, 89, 66, 0.3)
            self.shine(oval(392, 267, 20, 34), 392, 267, 92, 4.4, 1, 0.71, 8)
            self.lamp(538, 278, 13, 15, 0.47, (41, 85, 255))
        elif k == "F02":
            self.sweat(879, 189, 91, 0.65)
            self.sweat(788, 231, 65, 2.6)
            self.fan(78, 291, 19, 29)
            self.glasses(255, 67, 287, 53, 14, 8, 5.6, 1)
            self.lamp(96, 37, 52, 71, 0.53)
            self.lamp(390, 14, 85, 77, 0.38)
        elif k == "F03":
            self.lamp(322, 18, 125, 94, 0.51)
            self.lamp(56, 52, 61, 92, 0.49)
            self.glasses(444, 94, 458, 85, 7, 4, 3.2, 0.68)
            self.shine(oval(261, 269, 35, 24), 261, 269, 86, 3.1, 1.3, 0.27, 13)
        elif k == "F04":
            self.lamp(377, 140, 77, 103, 0.34)
            self.lamp(41, 118, 48, 48, 0.36)
            self.glasses(485, 126, 502, 120, 7, 5, 8.2, 1.3)
            self.shine(
                poly(317, 144, 341, 143, 338, 184, 332, 184, 331, 164, 316, 159),
                330,
                157,
                61,
                5.2,
                1,
                0.76,
                8,
            )
            for i in range(7):
                self.lamp(94 + 12 * i, 63 + i, 12, 11, 0.63)
            self.windshield(
                poly(84, 4, 170, 4, 169, 58, 123, 99, 83, 98) + poly(256, 19, 272, 18, 272, 134, 254, 130),
                167,
            )
        elif k == "F05":
            for x, y, r in [
                (38, 38, 28),
                (89, 64, 24),
                (133, 84, 19),
                (163, 97, 16),
                (184, 104, 13),
                (203, 108, 11),
                (312, 121, 29),
            ]:
                self.lamp(x, y, r, r * 1.3, 0.64, (86, 198, 255))
            self.steam(57, 207, 28, 69, 13, 0.89, 1.34)
            self.waves(
                poly(536, 167, 639, 166, 639, 251, 602, 238, 560, 180, 521, 184)
                + poly(434, 203, 485, 197, 480, 230, 434, 224),
                0.76,
            )
            self.lamp(624, 164, 17, 32, 0.65)
        elif k == "F06":
            for x, y in [(69, 193), (143, 184), (375, 144), (412, 131), (462, 137), (493, 186), (556, 224)]:
                self.lamp(x, y, 20, 23, 0.69)
            self.breeze(-12, -13, 210, 383, 1 - oval(203, 83, 50, 67), 8)
            self.sun(90, 42, 107, 65, 0.35)
        elif k == "F07":
            self.fireworks()
        elif k == "G03":
            self.sun(104, 40, 105, 94, 0.46)
            self.sun(89, 306, 143, 61, 0.41)
            self.breeze(-15, -13, 235, 380, n=7, wind=1.26)
            self.shine(oval(550, 187, 22, 13), 550, 187, 75, 4.3, 1, 0.68, 12)
            self.shine(poly(250, 149, 381, 141, 384, 187, 248, 194), 310, 168, 172, 6.7, 2, 0.33, 24)
        else:
            self.notebook()

    def notebook(self):
        k, t = self.key, self.t
        if k == "H01":
            self.lamp(118, 321, 115, 91, 0.44)
            self.lamp(271, 196, 91, 64, 0.3)
            self.glasses(217, 76, 246, 68, 11, 7, 6.6, 2)
            self.blink(
                [2.5, 7.6],
                510,
                147,
                [
                    ((117, 79, 128, 65, 147, 59, 160, 66, 162, 75, 142, 82), (119, 77, 142, 86, 163, 69), 15),
                    (
                        (210, 59, 213, 46, 231, 40, 245, 43, 249, 48, 235, 59, 216, 62),
                        (210, 58, 230, 65, 247, 46),
                        16,
                    ),
                ],
            )
            self.shine(poly(266, 167, 328, 155, 335, 232, 272, 241), 304, 193, 126, 8.3, 1, 0.32, 23)
        elif k == "H02":
            self.lamp(95, 79, 39, 45, 0.54)
            self.glasses(258, 111, 303, 104, 17, 6, 8.2, 1)
            self.shine(poly(211, 163, 216, 159, 295, 270, 285, 263), 254, 223, 189, 7.6, 1.5, 0.5, 15)
            for i in range(5):
                for j in range(5):
                    x, y = 306 + j * (24 + i * 0.95) - 0.4 * i, 254 + 17 * i - 1.6 * j
                    blue = i + j == 4
                    start = 10.5 if blue else 7.3
                    z = max(
                        beat(t, 1.1 + i * 0.9 + j * 0.1, 0.63),
                        beat(t, start + i * 0.22, 1.09),
                        beat(t, start + 6.4 + i * 0.18, 1.16),
                    )
                    if z > 0.01:
                        # Colour the halo on the paper, leaving the central ink visible.
                        a = oval(round(x), round(y), 15, 13) - oval(round(x), round(y), 5, 5)
                        area = box(round(x), round(y), 17, 15)
                        dst = self.pic[scaled(area)]
                        f = cv.resize(a[area], dst.shape[1::-1]) * (0.46 * z * self.f)
                        color = (248, 135, 55) if blue else (43, 82, 249)
                        self.mix(dst, np.full_like(dst, color), f, 1)
        elif k == "H03":
            self.blink(
                [0.87, 1.31, 6.3, 11.9, 17.5],
                427,
                202,
                [
                    (
                        (109, 59, 121, 45, 132, 38, 141, 42, 143, 56, 134, 63, 116, 63),
                        (111, 57, 128, 67, 141, 53),
                        19,
                    ),
                    (
                        (167, 38, 170, 26, 179, 19, 188, 24, 188, 39, 179, 44, 169, 44),
                        (168, 37, 178, 46, 187, 38),
                        17,
                    ),
                ],
            )
            self.glasses(433, 85, 450, 91, 7, 5, 7.8, 1)
            self.lamp(72, 317, 123, 108, 0.46)
            self.lamp(319, 26, 76, 45, 0.34)
            self.lamp(327, 117, 27, 15, 0.44)
        elif k == "H04":
            self.blink(
                [2.6, 8.5, 14.2],
                288,
                250,
                [
                    ((60, 58, 67, 48, 82, 50, 91, 60, 72, 61), (62, 56, 72, 61, 88, 57), 9),
                    ((118, 65, 121, 54, 138, 56, 159, 70, 142, 70, 122, 69), (119, 65, 134, 72, 157, 69), 11),
                ],
                0.34,
            )
            self.waves(
                poly(0, 121, 72, 118, 70, 139, 4, 147) + poly(284, 117, 378, 117, 364, 132, 284, 138),
                0.52,
                gold,
            )
            self.lamp(343, 25, 107, 53, 0.31)
            self.lamp(53, 114, 31, 11, 0.59)
            self.glasses(447, 116, 468, 104, 9, 6, 8.6)
        elif k == "H05":
            self.lamp(295, 195, 75, 80, 0.52)
            self.lamp(369, 249, 77, 45, 0.32)
            self.glasses(397, 126, 418, 126, 9, 5)
            self.waves(poly(70, 72, 134, 72, 130, 98, 51, 116), 0.54, gold)
            for x, y, start in [(1136, 715, 5.5), (1138, 735, 9.2), (1141, 759, 12.4)]:
                if t < start + 0.31:
                    dst = self.pic[y - 8 : y + 9, x - 8 : x + 9]
                    mask = cv.circle(np.zeros((17, 17), np.uint8), (8, 8), 5, 255, -1)
                    f = float(ease((t - start) / 0.3))
                    cv.addWeighted(dst, f, cv.inpaint(dst, mask, 3, cv.INPAINT_NS), 1 - f, 0, dst)
        else:
            self.lake()

    def cranes(self):
        # Two separate glides in the same updraft. Trace the wing tips,
        # bills and trailing legs in full-resolution coordinates.
        sky = self.pic[:347, :690]
        if not hasattr(self, "flock"):
            birds = [
                [
                    (171, 231),
                    (182, 219),
                    (234, 197),
                    (230, 174),
                    (253, 167),
                    (236, 139),
                    (224, 98),
                    (210, 69),
                    (214, 63),
                    (208, 49),
                    (226, 55),
                    (215, 32),
                    (231, 37),
                    (217, 16),
                    (249, 39),
                    (227, 10),
                    (234, 4),
                    (258, 31),
                    (246, 9),
                    (255, 3),
                    (272, 36),
                    (267, 11),
                    (276, 3),
                    (290, 52),
                    (316, 91),
                    (329, 117),
                    (350, 130),
                    (380, 140),
                    (403, 138),
                    (439, 118),
                    (453, 114),
                    (468, 121),
                    (502, 126),
                    (500, 132),
                    (464, 132),
                    (448, 137),
                    (392, 156),
                    (373, 166),
                    (403, 186),
                    (429, 193),
                    (449, 181),
                    (448, 196),
                    (429, 204),
                    (409, 217),
                    (384, 221),
                    (351, 216),
                    (300, 197),
                    (252, 203),
                    (173, 238),
                ],
                [
                    (418, 294),
                    (463, 270),
                    (460, 251),
                    (482, 246),
                    (473, 219),
                    (474, 211),
                    (465, 183),
                    (479, 186),
                    (470, 173),
                    (484, 173),
                    (478, 163),
                    (497, 169),
                    (491, 152),
                    (509, 165),
                    (514, 151),
                    (524, 153),
                    (530, 184),
                    (547, 208),
                    (550, 222),
                    (567, 230),
                    (590, 226),
                    (610, 214),
                    (620, 211),
                    (629, 217),
                    (651, 220),
                    (651, 226),
                    (616, 230),
                    (580, 245),
                    (575, 255),
                    (550, 256),
                    (520, 268),
                    (491, 271),
                    (423, 299),
                ],
            ]
            self.flock = []
            erased = np.zeros(sky.shape[:2], np.uint8)
            for pts in birds:
                m = cv.fillPoly(np.zeros_like(erased), [np.int32(pts)], 255)
                blue, green, red = cv.split(sky.astype("f"))
                # Separate white primaries and dark feathers from the blue sky.
                m[(blue - red > 63) & (blue > 172) & (green - red > 24)] = 0
                m = cv.morphologyEx(m, cv.MORPH_CLOSE, np.ones((3, 3), np.uint8))
                erased |= m
                a = cv.GaussianBlur(m, (5, 5), 0.82).astype("f") / 255
                self.flock.append(np.dstack([sky * a[:, :, None], a]))
            mask = cv.dilate(erased, np.ones((7, 7), np.uint8))
            small = cv.resize(sky, (345, 174), interpolation=cv.INTER_AREA)
            clean = cv.resize(cv.inpaint(small, cv.resize(mask, (345, 174)), 5, cv.INPAINT_NS), (690, 347))
            a = cv.GaussianBlur(cv.dilate(mask, np.ones((9, 9), np.uint8)), (19, 19), 4).astype("f") / 255
            # Restore the painted grain with an unoccupied section of this sky.
            donor = self.src[:347, 1220:1910].astype("f")
            yy, xx = np.indices(a.shape)
            donor += np.array([2, -16, -31]) * (1 - yy[:, :, None] / 400)
            backdrop = clean.astype("f") * 0.21 + donor * 0.79
            feather = (
                cv.GaussianBlur(cv.dilate(mask, np.ones((49, 49), np.uint8)), (77, 77), 17).astype("f") / 255
            )
            feather *= ease((690 - xx) / 29) * ease((347 - yy) / 31) * ease((xx - 164 + yy * 0.24) / 75)
            self.empty = np.uint8(np.clip(sky + (clean.astype("f") - sky) * a[:, :, None], 0, 255))
            self.mix(self.empty, np.uint8(np.clip(backdrop, 0, 255)), feather, 1)
        sky[:] = self.empty
        for j, layer in enumerate(self.flock):
            r = 1 - self.progress
            offset = -(367 + 31 * j) * r
            lift = 22 * r + 7 * (sin(self.t * 1.5 + j) - sin(self.seconds * 1.5 + j))
            m = np.float32([[1, 0, offset], [0, 1, lift]])
            bird = cv.warpAffine(layer, m, sky.shape[1::-1])
            sky[:] = np.rint(sky * (1 - bird[:, :, 3:]) + bird[:, :, :3])
        if self.f < 1:
            cv.addWeighted(sky, self.f, self.src[:347, :690], 1 - self.f, 0, sky)

    def lake(self):
        k, t = self.key, self.t
        if k == "J01":
            self.waves(
                poly(
                    414, 215, 542, 221, 567, 186, 639, 186, 639, 318, 510, 285, 481, 252, 445, 259, 409, 239
                ),
                0.82,
            )
            self.glasses(219, 55, 245, 49, 10, 5)
            self.shine(
                poly(320, 130, 380, 136, 394, 170, 355, 195, 311, 176), 355, 164, 126, 5.1, 1, 0.42, 15
            )
            self.shine(oval(76, 241, 83, 50), 76, 241, 186, 6.7, 2, 0.43, 22)
            self.lamp(21, 78, 32, 42, 0.53)
            self.sun(360, 290, 54, 81, 0.35)
        elif k == "J02":
            self.steam(199, 125, 20, 54, 8, 0.89, 1.21)
            self.steam(277, 287, 34, 103, -16, 0.81)
            self.steam(341, 292, 31, 97, -15, 0.85)
            self.steam(414, 301, 22, 78, -22, 0.69)
            self.lamp(326, 317, 77, 21, 0.57, (48, 114, 255))
            self.sun(538, 271, 85, 64, 0.43)
            self.sun(411, 50, 128, 64, 0.45)
        elif k == "J03":
            self.cranes()
            self.waves(poly(57, 232, 230, 188, 209, 209, 151, 225, 208, 259, 89, 278), 0.66)
            self.sun(139, 296, 115, 77, 0.34)
            self.sun(527, 240, 112, 93, 0.36)
        elif k == "J04":
            for x, y in [(171, 318), (311, 307), (503, 312), (554, 329)]:
                self.steam(x, y, 32, 85, -8, 0.76, 0.88)
            self.waves(
                poly(
                    184,
                    312,
                    221,
                    308,
                    263,
                    346,
                    283,
                    337,
                    277,
                    299,
                    365,
                    299,
                    401,
                    348,
                    428,
                    344,
                    423,
                    301,
                    635,
                    332,
                    639,
                    358,
                    218,
                    358,
                ),
                0.58,
            )
            self.paint(poly(37, 111, 41, 113, 47, 145, 43, 145) * (0.48 + 0.46 * np.sin(Y * 1.2 - 23 * t)))
            self.sun(116, 85, 108, 97, 0.44)
            self.glasses(210, 75, 228, 70, 8, 4)
        elif k == "J05":
            self.waves(
                poly(242, 165, 535, 162, 536, 194, 482, 199, 475, 214, 378, 214, 337, 193, 263, 187), 0.79
            )
            self.sun(125, 57, 153, 126, 0.46)
            self.sun(286, 315, 156, 88, 0.46)
            self.breeze(-12, -13, 443, 388, n=13, wind=0.92)
            self.birds()
        elif k == "J06":
            self.waves(poly(0, 148, 194, 148, 139, 193, 171, 205, 151, 272, 0, 323), 0.67, (218, 245, 255))
            self.lamp(49, 173, 53, 82, 0.44)
            self.glasses(464, 88, 475, 86, 5, 4, 9.4)
            self.sun(585, 249, 78, 133, 0.29)
        elif k == "J07":
            self.waves(
                poly(0, 136, 310, 134, 281, 172, 224, 205, 182, 236, 94, 249, 1, 208), 0.63, (156, 220, 255)
            )
            self.lamp(140, 111, 79, 85, 0.49)
            self.lamp(141, 185, 41, 75, 0.55)
            self.glasses(380, 64, 396, 57, 7, 4)
            self.shine(oval(364, 133, 29, 22), 364, 133, 75, 7.3, 2, 0.29, 13)
        else:
            self.coast()

    def coast(self):
        k, t = self.key, self.t
        if k == "K01":
            self.waves(
                poly(515, 83, 639, 84, 639, 133, 596, 119, 568, 120, 549, 108, 524, 97)
                + poly(536, 119, 574, 133, 604, 145, 638, 143, 639, 160, 572, 161),
                0.89,
            )
            self.sun(73, 45, 113, 91, 0.48)
            self.breeze(-12, -15, 274, 377, n=9, wind=1.38)
            self.shine(poly(85, 91, 299, 91, 285, 147, 82, 144), 180, 116, 260, 6.3, 2, 0.31, 26)
        elif k == "K02":
            self.waves(
                poly(507, 70, 639, 70, 639, 137, 588, 142, 547, 123, 533, 84)
                + poly(340, 88, 386, 88, 394, 121, 377, 134, 347, 132),
                0.86,
            )
            self.sun(88, 38, 138, 86, 0.49)
            self.breeze(-15, -15, 194, 385, n=8, wind=0.93)
            self.glasses(256, 85, 268, 80, 6, 4)
            self.shine(oval(217, 140, 13, 7), 217, 140, 40, 4.6, 2, 0.77, 7)
        elif k == "K03":
            self.blink(
                [2.9, 7.7, 13.5, 16.3],
                395,
                246,
                [
                    (
                        (65, 75, 73, 62, 89, 53, 101, 56, 110, 66, 91, 72, 73, 76),
                        (67, 74, 88, 76, 108, 65),
                        17,
                    ),
                    (
                        (144, 64, 157, 51, 168, 48, 182, 53, 192, 66, 168, 65, 150, 66),
                        (147, 63, 165, 68, 190, 64),
                        16,
                    ),
                ],
            )
            pane = poly(0, 14, 99, 55, 69, 201, 0, 231)
            self.scroll(pane, [(0, 77, 114, 158, -31)])
            self.ribbon((0, 143, 81, 189), (154, -0.02), (187, -0.174), (0, 74), -132, 0.94, pane)
            self.ribbon((0, 185, 75, 229), (206, -0.238), (225, -0.297), (11, 68), -205, 1, pane)
            self.windshield(pane + poly(577, 63, 639, 69, 639, 216, 606, 206), -237)
            self.sun(583, 91, 54, 128, 0.44)
            self.glasses(161, 107, 187, 103, 10, 6, 6.7, 2)
        elif k == "K04":
            bay = poly(238, 167, 300, 167, 315, 204, 393, 202, 439, 229, 570, 231, 537, 276, 255, 248)
            self.waves(bay, 0.73, (156, 216, 255))
            self.lamp(268, 162, 74, 56, 0.57)
            self.lamp(273, 216, 39, 76, 0.65)
            self.lamp(74, 117, 11, 10, 0.79, (53, 93, 255))
            self.shine(poly(105, 214, 224, 211, 232, 237, 81, 237), 162, 221, 171, 6.7, 1.7, 0.33, 21)
        elif k == "K05":
            self.steam(412, 292, 34, 96, -28, 0.87, 1.27)
            self.steam(428, 291, 18, 61, -32, 0.7, 1.11)
            self.paint(
                oval(415, 292, 38, 18) * (0.48 + 0.19 * sin(13 * t) + 0.12 * sin(21 * t)), (43, 138, 255)
            )
            self.lamp(324, 195, 40, 48, 0.56)
            self.lamp(288, 130, 61, 63, 0.5)
            self.waves(
                poly(234, 166, 302, 164, 312, 180, 246, 184) + poly(345, 179, 405, 178, 400, 199, 346, 203),
                0.72,
                gold,
            )
            self.shine(oval(150, 105, 24, 27), 150, 105, 88, 4.3, 1, 0.53, 9)
        elif k == "K06":
            self.steam(279, 264, 42, 132, 26, 0.94, 1.18)
            self.steam(226, 296, 19, 83, 13, 0.71, 1.24)
            self.steam(187, 201, 25, 61, 12, 0.69)
            self.steam(446, 267, 22, 58, -13, 0.64)
            self.lamp(347, 214, 67, 80, 0.54)
            self.waves(poly(220, 143, 325, 143, 393, 155, 431, 155, 425, 180, 317, 175, 243, 192), 0.4, gold)
            self.glasses(473, 101, 491, 95, 8, 5)
            self.paint(
                oval(319, 306, 77, 15) * (0.35 + 0.16 * sin(t * 9) + 0.09 * sin(t * 15)), (41, 114, 254)
            )
        else:
            self.home()

    def ferry(self):
        # A tracking view. Composite moving water only, outside the entire hull.
        sea = poly(0, 134, 122, 133, 288, 117, 475, 104, 639, 95, 639, 359, 0, 359)
        hull = poly(
            228,
            178,
            267,
            168,
            303,
            184,
            308,
            165,
            342,
            163,
            346,
            193,
            395,
            199,
            433,
            172,
            473,
            208,
            479,
            222,
            516,
            237,
            492,
            278,
            415,
            267,
            338,
            248,
            294,
            235,
            228,
            211,
        )
        water = sea * (1 - hull)
        wake = (
            poly(
                0,
                141,
                91,
                152,
                226,
                188,
                229,
                210,
                312,
                242,
                417,
                267,
                500,
                278,
                491,
                292,
                309,
                272,
                151,
                232,
                0,
                180,
            )
            * water
        )
        self.ribbon(
            (0, 130, 250, 248),
            (119, 0.262),
            (184, 0.275),
            (20, 221),
            19,
            0.61,
            wake * ease((241 - X) / 36) * ease((X + 51) / 133),
        )
        self.foam(wake, 205, 204, 0.274, 32, 20, 1)
        self.foam(wake, 459, 277, 0.254, 17, 27, 1)
        self.waves(water, 0.23, (255, 226, 178))
        self.lamp(491, 280, 23, 12, 0.49, hot)

    def home(self):
        k, t = self.key, self.t
        if k == "L01":
            self.ferry()
        elif k == "L01b":
            sea = poly(264, 143, 336, 143, 318, 182, 311, 251, 262, 249, 270, 204) + poly(
                451, 141, 639, 139, 639, 285, 465, 269, 463, 241, 449, 184
            )
            self.waves(sea, 0.69)
            self.foam(sea, 476, 250, -0.47, 38, 23, 1)
            self.foam(sea, 290, 201, 0.34, 29, 16, -1)
            self.glasses(347, 124, 364, 119, 7, 4)
            self.shine(poly(238, 254, 635, 293, 639, 310, 233, 266), 438, 280, 489, 7.5, 2, 0.52, 28)
        elif k == "L02":
            self.breeze(-15, -10, 301, 385, n=11, wind=0.72)
            self.sun(87, 83, 116, 133, 0.43)
            self.sun(132, 308, 139, 76, 0.47)
            self.lamp(388, 143, 48, 48, 0.51)
            self.shine(poly(358, 189, 391, 139, 484, 135, 470, 187), 422, 161, 171, 4.5, 1, 0.47, 20)
        elif k == "L03":
            self.sun(87, 105, 97, 123, 0.43)
            self.sun(568, 210, 84, 115, 0.47)
            self.breeze(485, -14, 178, 389, n=6)
            self.glasses(229, 83, 242, 78, 6, 4, 7.9, 1.1)
            self.shine(poly(245, 118, 284, 114, 281, 154, 244, 156), 263, 134, 66, 8.4, 2, 0.4, 11)
            self.shine(oval(292, 202, 22, 16), 292, 202, 75, 6.7, 1, 0.5, 11)
        elif k == "M01":
            self.steam(134, 225, 29, 82, 12, 0.76)
            self.steam(540, 237, 26, 65, -7, 0.78)
            self.glasses(487, 108, 506, 102, 8, 5)
            self.lamp(422, 102, 36, 48, 0.46)
            self.lamp(307, 32, 91, 57, 0.35)
            self.paint(oval(388, 258, 26, 32) * beat(t, 4.1, 2.5) * 0.64, (111, 255, 198))
        elif k == "M02":
            self.shine(poly(499, 200, 603, 216, 607, 229, 491, 219), 547, 213, 148, 5.8, 1, 0.59, 15)
            self.lamp(121, 47, 99, 96, 0.36)
            self.lamp(139, 99, 23, 21, 0.52)
            self.sun(424, 91, 69, 110, 0.22)
        elif k == "M03":
            self.steam(64, 302, 35, 83, 16, 0.81)
            self.steam(579, 304, 33, 88, -17, 0.84)
            self.lamp(306, 35, 89, 92, 0.34)
            self.lamp(129, 91, 32, 31, 0.44)
            self.glasses(362, 106, 379, 97, 8, 5, 6.9, 1.25)
            self.shine(oval(378, 325, 52, 26), 378, 325, 143, 7.7, 1, 0.28, 16)
        else:
            raise KeyError(k)


if __name__ == "__main__":
    main()
