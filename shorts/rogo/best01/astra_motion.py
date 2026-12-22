"""旅ベスト10の本編用クリップ。PyAV、OpenCV、NumPyを使用。

全場面は python astra_motion.py、個別なら python astra_motion.py P10c_yuba S01_yukizuri。
ASTRA_REVIEW=1 を付けると、各動画から4コマを _work/best01_motion に保存する。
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
WORK = ROOT.parents[2] / "_work/best01_motion"
CUTS = json.loads((ROOT / "cut_lengths.json").read_text())
IDS = [i for i in CUTS if not i.startswith(("CHAR_", "THUMB_", "MAP"))]
Y, X = np.indices((360, 640), dtype="f")
hot = (246, 253, 255)


@lru_cache(1)
def ripples():
    rng = np.random.default_rng(501)
    return sum(
        cv.resize(
            rng.standard_normal((512 // sy, 1024 // sx), dtype="f"), (1024, 512), interpolation=cv.INTER_CUBIC
        )
        * weight
        for sx, sy, weight in [(11, 2, 0.63), (5, 1, 0.35), (26, 5, 0.22)]
    )


def rect(l, t, r, b):
    return poly(l, t, r, t, r, b, l, b)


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


# 元絵と照合する箇所。手、顔、茶器、料理、柱などの輪郭を基準にする。
CHECKS = {
    "OPEN01_night": [(299, 174), (207, 218), (157, 122), (570, 160)],
    "OPEN02_dawn": [(429, 106), (235, 174), (103, 85), (411, 274), (574, 301)],
    "INTRO_couple": [(93, 217), (143, 84), (218, 102), (271, 222)],
    "P10a_toshogu": [(202, 246)],
    "P10c_yuba": [(187, 180), (361, 322)],
    "P10d_kirifuri": [(175, 92), (300, 106), (309, 291)],
    "P09a_morning_market": [(259, 164)],
    "P09c_yunokawa": [(135, 217), (241, 212), (206, 91)],
    "P09d_tram": [(148, 211)],
    "P08a_naiku": [(141, 207), (224, 248)],
    "S08_ujibashi": [(311, 169)],
    "P08b_okage": [(388, 135), (201, 245)],
    "P08c_kashikojima": [(155, 123), (157, 304), (262, 287)],
    "S08_iseebi": [(223, 218)],
    "P08d_gekuu": [(119, 204)],
    "P07a_horikawa": [(174, 304), (243, 297), (191, 193)],
    "P07c_izumo": [(126, 269)],
    "P07d_soba": [(228, 224), (410, 294)],
    "P06a_tamatebako": [(293, 235), (209, 270), (124, 302)],
    "P06b_sunamushi": [(112, 188), (314, 178)],
    "P06c_kaimon": [(110, 72), (182, 187)],
    "P06d_kurobuta": [(256, 233), (590, 228)],
    "P05a_honkan": [(142, 254)],
    "P05b_botchan": [(121, 135), (184, 156)],
    "P05c_shopping": [(183, 213), (280, 190)],
    "P05d_tart": [(168, 195), (403, 259)],
    "P04a_tozan": [(310, 218)],
    "P04b_owakudani": [(150, 187), (370, 295), (315, 166), (155, 98)],
    "P04c_ashinoko": [(271, 218)],
    "S04_hakone_jinja": [(125, 235)],
    "P04d_museum": [(119, 99), (183, 71), (365, 214)],
    "P03a_kumoba": [(122, 218)],
    "P03b_ginza": [(182, 263), (508, 264), (226, 75), (353, 78)],
    "P03d_church": [(117, 178)],
    "P02a_kinrinko": [(149, 186)],
    "P02b_beppu_jigoku": [(203, 259)],
    "S02_jigokumushi": [(248, 213)],
    "P02c_ryokan": [(89, 82), (144, 163)],
    "P02d_toriten": [(240, 168), (414, 206)],
    "P01a_kenrokuen": [(102, 206), (295, 171)],
    "P01b_omicho": [(268, 193), (317, 182), (379, 191), (176, 265), (371, 105)],
    "P01c_higashi": [(382, 226), (382, 156), (290, 134)],
    "P01d_kaga": [(267, 294), (57, 204)],
    "OUTRO_couple": [(144, 106), (242, 126), (151, 294), (299, 284), (317, 328), (383, 318)],
}


def verify_position(key, src, frame):
    for x, y in CHECKS.get(key, []):
        patch = scaled(box(x, y, 21, 18))
        area = scaled(box(x, y, 23, 20))
        matches = cv.matchTemplate(frame[area], src[patch], cv.TM_CCOEFF_NORMED)
        assert cv.minMaxLoc(matches)[3] == (6, 6), (key, x, y, cv.minMaxLoc(matches))


def encode(key, crf=18):
    start = time.monotonic()
    name = key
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
                "maxrate": f"{int(75500 / (n / 30 + .7))}k",
                "bufsize": f"{int(38000 / (n / 30 + .7))}k",
            }
            for i in range(n):
                yuv = shot.frame(i, n)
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
            v.thread_type = "AUTO"
            review = os.environ.get("ASTRA_REVIEW") == "1"
            samples = []
            original = cv.cvtColor(src, cv.COLOR_BGR2GRAY)
            checks = 0
            for i, frame in enumerate(movie.decode(v)):
                if key in CHECKS and (i % 15 == 0 or i == n - 1):
                    verify_position(key, original, frame.to_ndarray(format="gray"))
                    checks += 1
                if i == n - 1 or (review and i in (12, round(0.36 * n), round(0.74 * n))):
                    pic = frame.to_ndarray(format="bgr24")
                    samples.append(cv.resize(pic, (352, 198), interpolation=cv.INTER_AREA))
            err = cv.absdiff(pic, src).mean()
            assert i == n - 1 and err < 6, (i, err)
            if review and not cv.imwrite(str(WORK / f"{key}.jpg"), np.hstack(samples), [1, 95]):
                raise OSError(key)
        tmp.replace(ROOT / "clips" / f"{name}.mp4")
        print(key, n, size, crf, round(err, 2), round(time.monotonic() - start, 1), checks, flush=True)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    WORK.mkdir(exist_ok=True, parents=True)
    (ROOT / "clips").mkdir(exist_ok=True)
    for k in sys.argv[1:] or IDS:
        if k not in IDS:
            raise KeyError(k)
        encode(k, 18)


class Shot:
    # Local masks use 640 x 360 coordinates. Composite onto the original 1920 x 1080 image.
    def __init__(self, key, src):
        self.key = key
        self.src = src
        self.small = cv.resize(src, (640, 360), interpolation=cv.INTER_AREA)
        self.gray = cv.cvtColor(self.small, cv.COLOR_BGR2GRAY).astype("f")
        self.detail = ease((self.gray - cv.GaussianBlur(self.gray, (0, 0), 2) - 2) / 38)
        b, g, r = cv.split(self.small.astype("f"))
        self.blue = ease((b - r - 6) / 26)
        self.teal = ease((b - r + 7) / 29) * ease((g - r + 2) / 20)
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
        s = 0.27 + 0.71 * np.maximum(0, v)
        a = ease(1 - abs(u) / s) * ease(v * 8) * ease((1 - v) * 1.9)
        ribbon = ease(1 - abs(u - 0.13 * np.sin(phase * 1.3)) / (s * 0.33))
        self.paint(a * (0.86 * ease((n - 0.23) * 2) + 0.13 * ribbon) * p, hot, b)

    def frame(self, i, n):
        self.t = i / 30
        self.remaining = (n - 1 - i) / 30
        self.progress = i / (n - 1)
        self.light = np.zeros_like(X)
        self.f = float(ease((n - 1 - i) / 17))
        self.pic = self.src.copy()
        if self.f:
            self.scene()
        yuv = cv.cvtColor(self.pic, cv.COLOR_BGR2YUV_I420)
        # 顔や手を再標本化せず、光量だけを変える。
        if self.f:
            delta = cv.resize(self.light * self.f, (1920, 1080), interpolation=cv.INTER_LINEAR)
            cv.add(yuv[:1080], delta, yuv[:1080], dtype=cv.CV_8U)
        return yuv

    def breeze(self, x, y, w, h, mask=None, n=14, kind="pink", scale=1, wind=0.52):
        # Each petal tumbles with its own orientation and descent rate.
        t = self.t
        for a, b, c, d, e, g in self.seeds[:n]:
            fall = t * (25 + 31 * c)
            phi = t * (1.85 + e) + 6 * g
            u = x + (a * w + fall * wind + 12 * sin(phi) + 5 * cos(t * 1.5)) % w
            v = y + (b * h + fall + 4 * sin(phi * 1.2)) % h
            alpha = 0.79 * self.f * ease(min(u - x, x + w - u, v - y, y + h - v) / 12)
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
            cv.polylines(overlay, [points], True, tuple(z * 0.94 for z in color), 1, cv.LINE_AA, 4)
            blur = cv.GaussianBlur(cv.subtract(overlay.astype("f"), dst.astype("f")), (5, 5), 0.8 + c)
            cv.add(dst, blur * alpha, dst, dtype=cv.CV_8U)

    def snow(self, mask, left, top, w, h, n=90):
        m = np.zeros_like(X)
        t = self.t
        for a, b, c, d, e, _ in self.seeds[:n]:
            x = left + (a * w + 12 * c * t + 5 * sin(d * 7 + t * (1 + e))) % w
            y = top + (b * h + (19 + 35 * c) * t) % h
            cv.circle(m, (int(x * 16), int(y * 16)), int(9 + 18 * c * c), 0.48 + 0.51 * c, -1, shift=4)
        self.paint(mask * cv.GaussianBlur(m, (5, 5), 0.71) * 0.81)

    def pour(self, path, color):
        # Vary highlights along the existing thin stream, never move the vessel.
        pts = np.int32(path)
        x, y, w, h = cv.boundingRect(pts)
        dst = self.pic[y - 6 : y + h + 6, x - 6 : x + w + 6]
        m = cv.fillPoly(np.zeros(dst.shape[:2], "uint8"), [pts - (x - 6, y - 6)], 255)
        m = cv.GaussianBlur(m, (5, 5), 1.2).astype("f") / 255
        v = np.arange(len(m))[:, None]
        t = self.t
        u = np.arange(m.shape[1])[None, :]
        phase = 0.15 * v - 24 * t + 1.33 * np.sin(0.076 * v - 13 * t + 0.26 * u) + 0.13 * u
        a = m * (0.04 + 0.38 * ease((np.sin(phase) - 0.1) * 1.32)) * self.f
        dst[:] = np.rint(dst + cv.subtract(color, dst) * a[:, :, None])

    def glow(self, x, y, w, h, p=18):
        t = self.t
        v = 0.56 * sin(1.58 * t + x) + 0.29 * sin(2.43 * t + y) + 0.15 * sin(0.82 * t)
        self.light += oval(x, y, w, h) * (p * (0.38 + v))

    def sun(self, x, y, w, h, p=28):
        # 風に揺れる枝葉を透った日差し。明るい箇所に少し強く当てる。
        b = box(x, y, w, h)
        t = self.t
        u = X[b] + 10 * sin(1.29 * t + y) + 5 * np.sin(Y[b] * 0.076 + t * 2.13)
        v = Y[b] + 5 * cos(t * 1.78 + x)
        grain = cv.remap(noise(), u, v, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        self.light[b] += (
            oval(x, y, w, h)[b]
            * p
            * (ease((grain - 0.34 + 0.065 * sin(t * 1.38 + x)) * 3.1) - 0.4)
            * (0.58 + self.gray[b] * 0.003)
        )

    def gleam(self, mask, x, y, span, period=5.8, phase=1.4, p=54, width=22):
        # 反射は元絵の光沢や稜線に合わせ、暗い部分は抑える。
        t = (self.t + phase) % period / period
        if abs(t - 0.5) > 0.34:
            return
        u = X - x + 0.28 * (Y - y) - (t - 0.5) * span * 2.9
        strength = 0.11 + 0.72 * self.detail + 0.28 * ease((self.gray - 110) / 100)
        self.light += mask * strength * p * (beat(u, 0, width) + 0.34 * beat(u, width * 1.48, width * 0.37))

    def waves(self, mask, p=1.0, speed=1.0, flow=0.0):
        # 奥行きの異なるさざ波を重ね、波頭で反射する光を細かく切る。
        x, y, w, h = cv.boundingRect(np.uint8(mask > 0.01))
        if not w:
            return
        b = np.s_[y : y + h, x : x + w]
        xx, yy = X[b], Y[b]
        t = self.t * speed
        depth = (yy - y) / h
        u = xx + flow * t + 4 * np.sin(yy * 0.13 + t * 1.9)
        v = (yy - y) * (1.84 - 0.53 * depth)
        a = cv.remap(ripples(), u - 9 * t, v - 5 * t, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP)
        c = cv.remap(
            ripples(), u * 0.79 + 6 * t, 172 + v * 1.5 + 4 * t, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP
        )
        wave = a + 0.63 * c
        self.light[b] += mask[b] * p * (wave * 10 + ease((wave - 0.69) * 1.18) * (39 + 29 * self.detail[b]))

    def fog(self, x, y, w, h, p=40, wind=16, lift=4):
        b = box(x, y, w, h)
        u, v = X[b], Y[b]
        t = self.t
        a = cv.remap(
            noise(),
            u * 0.7 - t * wind,
            v * 1.8 + t * lift + 4 * np.sin(0.021 * u - t),
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
        c = cv.remap(
            noise(),
            u * 1.3 - t * wind * 0.68,
            2 * v + t * lift * 1.65 + 150,
            cv.INTER_LINEAR,
            borderMode=cv.BORDER_REFLECT,
        )
        self.light[b] += oval(x, y, w, h, 0.44)[b] * p * (ease((a + 0.55 * c - 0.55) * 2.4) - 0.24)

    def city(self):
        # 個々の窓の光と港の反射を別に動かす。
        if not hasattr(self, "lights"):
            peaks = (
                (self.gray >= cv.dilate(self.gray, np.ones((5, 5), "f")))
                & (self.gray > 124)
                & (Y > 128)
                & (Y < 335)
            )
            pos = np.column_stack(np.nonzero(peaks))
            self.lights = pos[self.rng.choice(len(pos), min(670, len(pos)), replace=False)]
        y, x = self.lights.T
        a, b, c = self.seeds[: len(y), :3].T
        z = np.zeros_like(X)
        z[y, x] = (
            np.sin(self.t * (1.2 + 2.6 * a) + 6 * b) + 0.6 * np.sin(self.t * 2.64 + 20 * c) + 0.24
        ) * 175
        self.light += cv.GaussianBlur(z, (7, 7), 0.96) + cv.GaussianBlur(z, (17, 17), 2.5) * 1.7
        self.waves(
            (rect(0, 167, 205, 290) + rect(190, 175, 235, 201)) * ease((self.gray - 57) / 87), 1.36, 0.65
        )
        self.glow(265, 124, 277, 38, 9)

    def rain(self, mask):
        # 雨脚は原寸で細く描き、明るい空では見えにくくする。
        left, top, width, height = cv.boundingRect(np.uint8(mask > 0.1))
        area = scaled(np.s_[top : top + height, left : left + width])
        dst = self.pic[area]
        streaks = np.zeros(dst.shape[:2], np.uint8)
        for a, b, c, d, e, g in self.seeds[:670]:
            y = (b * 390 + self.t * (189 + 102 * c)) % 390 - 20
            x = a * 675 - y * 0.08
            if x < left or x > left + width or y > top + height:
                continue
            u, v = round((x - left) * 48), round((y - top) * 48)
            length = round((5 + 3 * c) * 48)
            cv.line(
                streaks,
                (u, v),
                (u - round(length * 0.08), v + length),
                round(37 + 64 * d),
                1,
                cv.LINE_AA,
                shift=4,
            )
        coverage = cv.resize(mask[top : top + height, left : left + width], dst.shape[1::-1])
        alpha = cv.GaussianBlur(streaks, (3, 3), 0.55) * coverage * (self.f / 255)
        cv.add(dst, cv.multiply(cv.subtract(hot, dst), cv.merge((alpha, alpha, alpha)), dtype=cv.CV_8U), dst)

    def onsen_night(self):
        water = poly(
            105, 289, 142, 277, 203, 273, 230, 274, 226, 265, 282, 251, 378, 248,
            379, 266, 401, 272, 488, 277, 639, 288, 639, 359, 117, 359, 112, 346,
            159, 345, 151, 333, 94, 339, 90, 318, 112, 311,
        )
        gold = ease((self.gray - 65) / 110)
        self.waves(water * (0.48 + gold), 1.25, 0.85, 1.2)
        for x, y, r in [(66, 101, 36), (92, 165, 25), (155, 181, 21), (241, 158, 16),
                        (268, 183, 12), (495, 201, 12), (536, 209, 19), (617, 188, 20)]:
            self.glow(x, y, r, r, 18)
        windows = (rect(0, 48, 221, 192) + rect(551, 125, 639, 219)) * (1 - self.blue) * gold
        self.light += windows * (6 * np.sin(0.07 * X + 2 * self.t) + 3 * cos(3.2 * self.t))
        self.steam(505, 268, 33, 102, 23, 0.39, 0.66)
        self.steam(454, 274, 23, 61, 10, 0.29, 0.51)
        self.steam(385, 266, 22, 39, 9, 0.28, 0.48)
        self.steam(407, 199, 28, 55, 13, 0.21, 0.58)

        # 遠近で粒の大きさと落ちる速さを変え、画素の間でも滑らかに雪を動かす。
        t = self.t
        for seeds, radius, speed, opacity in (
            (self.seeds[:385], 0.6, 16, 0.49),
            (self.seeds[385:542], 1.02, 29, 0.65),
            (self.seeds[542:578], 1.8, 43, 0.41),
        ):
            a, b, c, d, e, g = seeds.T
            u = (a * 660 + 0.26 * speed * t + 6 * np.sin(6 * d + (0.85 + e) * t)) % 660
            v = (b * 380 + speed * (0.7 + 0.52 * c) * t + 2 * np.sin(6 * g + 1.4 * t)) % 380
            x, y = u.astype(int), v.astype(int)
            m = np.zeros((381, 661), "f")
            for dx in (0, 1):
                for dy in (0, 1):
                    weight = (1 - abs(u - x - dx)) * (1 - abs(v - y - dy))
                    np.add.at(m, (y + dy, x + dx), weight * (0.55 + 0.45 * g))
            flakes = cv.GaussianBlur(m, (0, 0), radius)[10:370, 10:650]
            self.paint(flakes * (6.28 * radius**2 * opacity), (255, 252, 242))

    def fuji_dawn(self):
        # 雲だけを遠景と近景に分け、元絵の位置に向かって右へ流す。
        if not hasattr(self, "clouds"):
            border = poly(
                144, 197, 212, 188, 295, 185, 360, 170, 463, 171, 516, 190,
                639, 192, 639, 257, 598, 262, 527, 254, 518, 281, 498, 281,
                450, 265, 413, 258, 363, 264, 320, 247, 280, 239, 238, 241,
                195, 231, 158, 228, 124, 216,
            )
            cloud = cv.GaussianBlur(border, (0, 0), 3.2)
            near = ease((Y - 185) / 48)
            self.clouds = [
                (cv.resize(cloud * layer, (1920, 1080))[480:885, :, None], speed)
                for layer, speed in [(1 - near, 2.5), (near, 6.5)]
            ]
            self.cloud = cloud
        src = self.src[480:885]
        dst = self.pic[480:885]
        for layer, speed in self.clouds:
            offset = self.remaining * speed
            shifted = cv.warpAffine(
                src, np.float32([[1, 0, -offset], [0, 1, 0.12 * offset]]),
                src.shape[1::-1], borderMode=cv.BORDER_REFLECT,
            )
            cv.add(dst, (shifted.astype("f") - src) * layer, dst, dtype=cv.CV_8U)
        self.fog(393, 227, 327, 98, 13, 6, 1.8)
        self.light *= self.cloud
        # 最後が元絵の明るさ。太陽の輪郭は保ち、雲の金色の部分から明るくする。
        sun = oval(150, 158, 198, 119)
        gray = cv.resize(cv.cvtColor(dst, cv.COLOR_BGR2GRAY), (640, 135), interpolation=cv.INTER_AREA)
        highlights = ease((gray.astype("f") - 93) / 120)
        shade = 4 + 22 * sun * (1 - 0.8 * oval(150, 158, 10, 9, 0.5))
        shade[160:295] += 18 * self.cloud[160:295] * highlights
        self.light -= (1 - ease(self.progress)) * shade
        self.breeze(-16, 15, 365, 350, 1 - oval(150, 158, 34, 26), 13, "pink", 0.60, 1.05)

    def scene(self):
        k = self.key
        if k == "OPEN01_night":
            self.onsen_night()
        elif k == "OPEN02_dawn":
            self.fuji_dawn()
        elif k == "INTRO_couple":
            self.waves(poly(426, 193, 639, 191, 639, 225, 582, 220, 549, 219, 485, 216, 456, 215), 1.05)
            self.steam(310, 227, 41, 88, -13, 0.42, 0.88)
            self.steam(381, 238, 46, 87, 8, 0.29, 0.8)
            self.breeze(-15, -15, 407, 379, 1 - oval(182, 94, 111, 61, 0.87), 12, "pink", 0.64, 0.78)
            self.sun(104, 303, 186, 85)
        elif k == "P10a_toshogu":
            self.sun(379, 302, 281, 76, 34)
            self.sun(47, 175, 123, 160, 31)
            self.gleam(rect(46, 30, 458, 230), 255, 123, 524, 8.4, 1.5, 57, 62)
            self.breeze(-15, -16, 591, 376, None, 6, "green", 0.59, 0.76)
        elif k == "P10b_chuzenji":
            self.waves(rect(10, 133, 639, 312) * self.blue, 0.67, 0.68)
            self.breeze(-18, -20, 324, 379, None, 11, "maple", 0.9, 0.82)
            self.sun(93, 262, 172, 145, 33)
        elif k == "P10c_yuba":
            self.steam(190, 200, 58, 142, 13, 0.36, 1.18)
            self.steam(235, 205, 41, 106, -9, 0.27, 1.08)
            self.steam(301, 127, 31, 77, -12, 0.5, 0.87)
            self.sun(411, 309, 187, 90, 25)
        elif k == "P10d_kirifuri":
            self.steam(273, 292, 49, 117, -21, 0.35, 1.22)
            self.steam(342, 287, 51, 121, 12, 0.3, 1.14)
            self.sun(543, 104, 131, 110, 31)
            self.gleam(oval(521, 263, 106, 89), 517, 249, 190, 6.7, 1.6, 64, 29)
        elif k == "P09a_morning_market":
            self.gleam(oval(239, 183, 295, 214, 0.78), 207, 179, 590, 6.9, 1.1, 72, 55)
            self.sun(123, 273, 211, 148, 28)
            self.glow(416, 214, 135, 82, 17)
        elif k == "P09b_night_view":
            self.city()
        elif k == "P09e_goryokaku":
            self.waves(rect(0, 90, 639, 308) * self.teal, 0.62, 0.74)
            self.sun(317, 161, 220, 102, 26)
            self.sun(524, 238, 161, 131, 27)
        elif k == "P09c_yunokawa":
            self.waves(poly(356, 145, 512, 131, 639, 130, 639, 194, 435, 180), 0.9)
            self.waves(poly(298, 292, 438, 290, 556, 314, 519, 359, 230, 359, 321, 324), 1.12)
            self.steam(350, 307, 72, 118, 17, 0.45)
            self.steam(465, 328, 52, 117, -15, 0.28)
        elif k == "P09d_tram":
            self.glow(276, 257, 24, 21, 38)
            self.sun(59, 103, 134, 118, 26)
            self.glow(539, 153, 86, 38, 20)
            self.glow(343, 143, 21, 32, 17)
            self.glow(287, 333, 61, 32, 22)
            self.gleam(rect(71, 193, 296, 241), 181, 211, 238, 7.3, 1.2, 50, 39)
            self.waves(rect(477, 144, 564, 157), 1.02)
            self.breeze(-18, -18, 193, 359, None, 5, "green", 0.55, 0.77)
        elif k in ("P08a_naiku", "S08_ujibashi"):
            if k == "P08a_naiku":
                area = poly(391, 284, 549, 251, 592, 236, 639, 235, 639, 359, 501, 359, 402, 316)
                self.sun(148, 319, 186, 62, 32)
            else:
                area = poly(389, 310, 479, 289, 547, 267, 561, 242, 639, 235, 639, 359, 516, 359, 394, 325)
                self.glow(128, 50, 164, 128, 26)
                self.sun(245, 301, 221, 82, 37)
            self.waves(area, 1.13, 1.34, 29)
            self.sun(67, 117, 133, 111, 34)
        elif k == "P08b_okage":
            self.steam(177, 206, 62, 123, -16, 0.36, 1.21)
            self.steam(384, 148, 37, 88, 10, 0.31, 1.02)
            self.sun(123, 58, 164, 95, 34)
            self.sun(455, 260, 178, 101, 22)
        elif k == "P08c_kashikojima":
            self.waves(poly(261, 146, 639, 149, 639, 214, 392, 190, 264, 176) * self.blue, 1.09, 1.31, 17)
            self.waves(poly(275, 183, 638, 236, 638, 340, 343, 272) * self.blue, 1.36, 1.62, -32)
            self.gleam(poly(263, 175, 639, 216, 639, 230, 266, 183), 443, 201, 386, 6.1, 1, 54, 53)
        elif k == "S08_iseebi":
            self.steam(464, 188, 59, 134, 23, 0.39, 1.32)
            self.steam(528, 191, 42, 118, 19, 0.27, 1.25)
            self.glow(499, 296, 66, 35, 34)
            self.gleam(oval(224, 214, 150, 85), 213, 217, 318, 4.8, 1, 48, 42)
        elif k == "P08d_gekuu":
            self.sun(363, 313, 316, 84, 45)
            self.sun(311, 76, 180, 136, 34)
            self.glow(553, 51, 162, 155, 19)
            self.breeze(195, -20, 428, 357, None, 8, "green", 0.58, 0.58)
        else:
            self.west()

    @staticmethod
    def tiled_water(src, u, v, period):
        a = ease((u - 14) / 35)[:, :, None]
        left = cv.remap(src, u + period, v, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        right = cv.remap(src, u, v, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        return left * (1 - a) + right * a

    def drift(self, boat):
        # 舟 / カモと水面の像、航跡を一緒に平行移動。石垣は固定。
        x, y, w, h, travel = (460, 779, 1430, 270, 398) if boat else (1080, 680, 840, 169, 245)
        dst = self.pic[y : y + h, x : x + w]
        if not hasattr(self, "wake"):
            v, u = np.indices((h, w), dtype="f")
            if boat:
                # 右側の石垣と左側の水を利用し、岸の傾きに合わせる。
                land = ease((126 - u * 0.03 - v) / 25)
                sx = (u - 284) % 260 + 13
                offset = -12.4
                rocks = cv.remap(dst, u + 421, v + offset, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
                pool = self.tiled_water(dst, sx, v, 260)
                fill = rocks * land[:, :, None] + pool * (1 - land[:, :, None])
                hole = (
                    ease((u - 293) / 48) * ease((772 - u) / 60) * ease((v - 42) / 25) * ease((260 - v) / 58)
                )
                roof = np.zeros((h, w), "uint8")
                cv.fillPoly(
                    roof,
                    [
                        np.int32(
                            [
                                (346, 102),
                                (411, 112),
                                (410, 90),
                                (394, 90),
                                (398, 79),
                                (411, 74),
                                (438, 72),
                                (675, 70),
                                (699, 81),
                                (699, 90),
                                (687, 90),
                                (685, 110),
                                (706, 109),
                                (693, 134),
                                (374, 143),
                            ]
                        )
                    ],
                    255,
                )
                alpha = cv.GaussianBlur(roof, (5, 5), 0.8) / 255
                trail = ease((u - 307) / 48) * ease((v - 132 + 0.018 * (u - 340)) / 9) * ease((244 - v) / 55)
                alpha = np.maximum(alpha, trail)
            else:
                # 波の外側から映り込みを取り、二羽の進む先を補う。
                sx = (u - 208) % 165 + 14
                fill = self.tiled_water(dst, sx, v, 165)
                hole = (
                    ease((u - 185) / 44) * ease((605 - u) / 171) * ease((v - 31) / 20) * ease((153 - v) / 38)
                )
                alpha = (
                    ease((u - 204) / 39) * ease((v - 35) / 24) * ease((164 - v) / 44) * ease((779 - u) / 180)
                )
            self.wake = np.uint8(dst + (fill.astype("f") - dst) * hole[:, :, None]), alpha.astype("f")
        base, alpha = self.wake
        dx = travel * (1 - self.progress)
        shift = int(dx)
        length = w - shift
        src = self.src[y : y + h, x : x + w]
        moved = cv.getRectSubPix(src, (length, h), ((length - 1) * 0.5 - (dx - shift), (h - 1) * 0.5))
        a = alpha[:, :length, None]
        dst[:] = base
        dst[:, shift:] = np.rint(base[:, shift:] * (1 - a) + moved * a)
        z = float(ease(dx / 2))
        cv.addWeighted(dst, z, src, 1 - z, 0, dst)

    def west(self):
        k = self.key
        if k == "S08_ago_bay":
            self.waves(rect(0, 120, 639, 328) * self.teal, 0.72, 0.71)
            self.glow(569, 162, 183, 83, 21)
            self.sun(170, 315, 228, 84)
        elif k == "P07a_horikawa":
            self.waves(poly(392, 259, 639, 260, 639, 359, 348, 359, 380, 301), 1.05, 1.18, 25)
            self.breeze(-16, -18, 338, 188, 1 - oval(135, 190, 120, 64, 0.9), 10, "pink", 0.63)
            self.sun(476, 167, 185, 81)
        elif k == "S07_matsue_castle":
            self.drift(True)
            self.waves(
                poly(158, 304, 268, 301, 270, 312, 515, 311, 526, 294, 639, 286, 639, 359, 202, 359),
                1.0,
                1.08,
                -8,
            )
            self.breeze(-16, -16, 282, 327, None, 14, "pink", 0.67)
            self.sun(406, 181, 222, 92, 30)
        elif k == "P07b_shinjiko":
            self.waves(rect(0, 240, 639, 359) * (0.68 + 0.93 * oval(190, 302, 127, 131)), 0.95, 0.95)
            # 山の稜線の奥で太陽がわずかに沈む。水面の反射は別に描く。
            patch = self.pic[566:700, 442:676]
            yy, xx = np.indices(patch.shape[:2], dtype="f")
            sky = (
                ease((patch[:, :, 2].astype("f") - 201) / 32)
                * ease((yy - 12) / 21)
                * ease((103 - yy) / 14)
                * ease((110 - abs(xx - 117)) / 35)
            )
            moved = cv.remap(
                patch, xx, yy + 3.6 * (1 - self.progress), cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
            )
            patch[:] = np.rint(patch + (moved.astype("f") - patch) * sky[:, :, None])
            self.glow(186, 219, 117, 86, 19)
            self.fog(170, 131, 262, 75, 15, 8, 0)
        elif k in ("P07c_izumo", "S07_izumo_taisha"):
            self.sun(225, 187, 197, 103, 30)
            self.sun(396, 325, 282, 67, 26)
            self.gleam(poly(113, 135, 245, 175, 448, 172, 472, 221, 176, 221), 275, 185, 390, 7, 1.4, 38, 63)
            if k == "P07c_izumo":
                self.breeze(-15, -15, 277, 350, 1 - oval(119, 277, 65, 99, 0.89), 6, "green", 0.7)
        elif k == "P07d_soba":
            self.train()
            self.waves(rect(69, 146, 638, 202) * self.blue, 0.84, 0.94)
            self.sun(504, 282, 165, 93, 33)
        elif k == "P06a_tamatebako":
            self.waves(poly(226, 172, 639, 171, 639, 251, 298, 221) * self.blue, 1.04, 1.1, 14)
            self.steam(393, 107, 25, 58, 22, 0.41, 0.48)
            self.gleam(poly(219, 48, 574, 2, 639, 0, 639, 251, 320, 216), 427, 123, 530, 4.9, 0.47, 28, 62)
        elif k == "P06b_sunamushi":
            self.waves(rect(366, 108, 639, 153), 0.91, 1.16)
            for x, y, w, h, d in [
                (195, 256, 41, 98, 14),
                (408, 243, 51, 125, 31),
                (526, 277, 73, 118, 39),
                (65, 337, 76, 97, -36),
                (326, 341, 65, 87, 29),
            ]:
                self.steam(x, y, w, h, d, 0.34, 0.88)
        elif k == "P06c_kaimon":
            self.waves(rect(220, 159, 639, 193) * self.blue, 1.05)
            self.sun(344, 263, 154, 116, 33)
            self.sun(563, 292, 137, 124, 31)
        elif k == "P06d_kurobuta":
            self.steam(407, 152, 68, 153, 24, 0.44, 1.31)
            self.steam(509, 160, 56, 127, -17, 0.31, 1.18)
            self.glow(32, 146, 89, 117, 21)
            self.gleam(oval(563, 224, 105, 66), 562, 220, 170, 4.5, 0.68, 51, 23)
        elif k == "S06_nagasakibana":
            self.waves(
                poly(166, 194, 639, 192, 639, 352, 560, 292, 412, 281, 284, 247, 164, 220) * self.blue,
                1.04,
                1.29,
                9,
            )
            self.fog(418, 289, 215, 41, 30, 26, 6)
            self.sun(65, 314, 133, 81)
        elif k in ("P05a_honkan", "S05_honkan_night"):
            if k == "P05a_honkan":
                self.sun(78, 92, 147, 140)
                self.breeze(-14, -17, 301, 349, 1 - oval(128, 247, 72, 105, 0.88), 7, "green", 0.69)
                self.gleam(oval(193, 145, 143, 95), 166, 140, 327, 7, 1.6, 44, 54)
            else:
                for x, y, w, h in [
                    (113, 115, 87, 94),
                    (191, 197, 83, 69),
                    (332, 275, 93, 65),
                    (537, 257, 113, 63),
                    (315, 71, 33, 31),
                ]:
                    self.glow(x, y, w, h, 22)
                self.waves(rect(35, 343, 639, 359) + poly(339, 342, 637, 311, 639, 342), 0.52, 0.49)
        elif k == "P05b_botchan":
            self.gondola()
            self.sun(352, 278, 151, 91, 33)
            self.sun(245, 84, 137, 71)
        elif k == "P05c_shopping":
            self.rain(rect(482, 0, 639, 270))
            self.waves(rect(483, 245, 639, 358), 0.52, 1.28)
            self.glow(422, 89, 55, 74, 26)
            self.glow(364, 309, 93, 72)
        elif k == "P05d_tart":
            self.pour(
                [(416, 382), (451, 382), (441, 459), (436, 710), (425, 710), (427, 457)], (169, 249, 255)
            )
            self.waves(oval(145, 233, 45, 6), 1.41, 1.9)
            self.gleam(oval(125, 73, 88, 75), 125, 75, 168, 5.2, 1.21, 76, 17)
            self.sun(325, 71, 134, 104)
        else:
            self.hakone()

    def train(self):
        """車両とパンタグラフを一体で左へ。架線柱と線路は前景として残す。"""
        dst = self.pic[280:405]
        if not hasattr(self, "rail"):
            m = np.zeros(dst.shape[:2], "uint8")
            cv.fillPoly(
                m,
                [
                    np.int32(
                        [
                            (410, 105),
                            (416, 61),
                            (429, 55),
                            (451, 55),
                            (451, 41),
                            (473, 28),
                            (495, 40),
                            (495, 53),
                            (961, 53),
                            (970, 64),
                            (974, 108),
                            (956, 115),
                            (418, 116),
                        ]
                    )
                ],
                255,
            )
            base = dst.copy()
            # 同じ距離の湖面と草を移植。遠景は水平方向の色差だけなじませる。
            patch = dst[30:116, 263:405]
            back = np.hstack([patch, patch[:, ::-1]] * 3)
            edge = ease(np.minimum(np.arange(86), np.arange(86)[::-1] + 2) / 5)[:, None, None]
            edge = ease(np.minimum(np.arange(624), np.arange(624)[::-1]) / 26)[None, :, None] * edge
            base[30:116, 380:1004] = back[:, :624] * edge + dst[30:116, 380:1004] * (1 - edge)
            layer = dst.copy()
            layer[51:116, 694:704] = layer[51:116, 696:697]
            layer[52:116, 695:703] = cv.resize(dst[52:116, 690:694], (8, 64))
            m[30:54, 451:496] = np.uint8(self.gray_rail(dst[30:54, 451:496]))
            m[104:116, :][dst[104:116, :, 1].astype("f") > dst[104:116, :, 2].astype("f") + 9] = 0
            alpha = cv.GaussianBlur(m, (3, 3), 0.62).astype("f") / 255
            self.rail = base, np.dstack([layer * alpha[:, :, None], alpha])
        base, layer = self.rail
        dx = round(1160 * (1 - self.progress))
        if dx == 0:
            return
        # 水面に映るオレンジ色の車体も同じ距離を移す。水際と架線柱は固定。
        water = self.pic[434:510, 385:]
        if not hasattr(self, "reflection"):
            yy, xx = np.indices(water.shape[:2], dtype="f")
            alpha = ease((xx - 9) / 22) * ease((607 - xx) / 24) * ease((yy - 2) / 9) * ease((76 - yy) / 23)
            clean = cv.remap(water, xx + 580, yy, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
            clean[:, 312:346] = clean[:, 250:284]
            diff = (water.astype("f") - clean) * alpha[:, :, None]
            diff *= ease((abs(xx - 310) - 4) / 12)[:, :, None]
            self.reflection = diff[:, :610]
        residual = self.reflection
        water[:, :610] = np.clip(water[:, :610] - residual, 0, 255)
        target = water[:, dx : dx + 610]
        target[:] = np.clip(target.astype("f") + residual[:, : target.shape[1]], 0, 255)
        dst[:] = base
        region = dst[:, dx + 406 : min(1920, dx + 976)]
        fg = layer[:, 406 : 406 + region.shape[1]]
        region[:] = np.rint(fg[:, :, :3] + region * (1 - fg[:, :, 3:]))
        for x in [699, 1292, 1876]:
            dst[:, x - 2 : x + 2] = self.src[280:405, x - 2 : x + 2]

    @staticmethod
    def gray_rail(patch):
        return 255 * ease((164 - cv.cvtColor(patch, cv.COLOR_BGR2GRAY).astype("f")) / 70)

    def gondola(self):
        """実寸の輪郭を使い、滑車から客室まで同じ量だけロープ沿いに平行移動。"""
        if self.key == "S04_owakudani":
            x, y, w, h, travel, slope = 0, 0, 540, 570, -228, 0.404
            path = [
                (194, 74),
                (197, 58),
                (214, 51),
                (233, 53),
                (229, 33),
                (247, 32),
                (256, 19),
                (276, 17),
                (291, 23),
                (298, 37),
                (311, 32),
                (324, 36),
                (333, 52),
                (362, 62),
                (380, 61),
                (392, 87),
                (389, 100),
                (365, 97),
                (365, 118),
                (323, 123),
                (294, 116),
                (281, 151),
                (281, 174),
                (301, 202),
                (317, 204),
                (407, 242),
                (410, 265),
                (428, 275),
                (439, 307),
                (446, 359),
                (444, 397),
                (434, 443),
                (414, 479),
                (403, 486),
                (262, 486),
                (125, 474),
                (112, 461),
                (99, 430),
                (91, 391),
                (90, 348),
                (98, 305),
                (114, 264),
                (129, 246),
                (149, 241),
                (149, 218),
                (182, 211),
                (207, 190),
                (234, 143),
                (254, 105),
                (218, 92),
            ]
            holes = [[(214, 202), (224, 188), (226, 202)], [(249, 201), (255, 184), (259, 201)]]
            wires = [(-52, 0.422, 10), (8, 0.378, 7)]
        elif self.key == "P04b_owakudani":
            x, y, w, h, travel, slope = 1090, 320, 420, 220, 105, 0.36
            path = [
                (187, 71),
                (190, 64),
                (230, 80),
                (232, 86),
                (199, 75),
                (203, 94),
                (228, 102),
                (239, 113),
                (242, 133),
                (235, 150),
                (185, 150),
                (178, 136),
                (179, 117),
                (184, 104),
                (199, 98),
                (195, 75),
            ]
            holes = []
            wires = [(-14, 0.428, 2.2), (3, 0.395, 1.55)]
        else:
            x, y, w, h, travel, slope = 130, 110, 290, 240, -76, 0.635
            path = [
                (110, 56),
                (115, 47),
                (149, 67),
                (145, 74),
                (125, 65),
                (119, 99),
                (126, 111),
                (172, 127),
                (182, 149),
                (182, 179),
                (174, 202),
                (123, 215),
                (84, 205),
                (78, 178),
                (79, 150),
                (89, 130),
                (114, 116),
                (113, 86),
                (119, 62),
            ]
            holes = []
            wires = [(-23, 0.666, 2.1)]
        dst = self.pic[y : y + h, x : x + w]
        if not hasattr(self, "lift"):
            m = cv.fillPoly(np.zeros((h, w), "uint8"), [np.int32(path), *[np.int32(p) for p in holes]], 255)
            cover = cv.dilate(m, np.ones((9, 9), "uint8"))
            yy, xx = np.indices((h, w), dtype="f")
            if x == 0:
                sample = self.src[132 : 132 + h, 479 : 479 + w].copy()
                # 坂の上の青空と山の稜線を残す。
                sky = self.src[:h, 630 : 630 + w]
                mix = ease((yy - 0.38 * xx - 106) / 30)[:, :, None]
                sample = sky * (1 - mix) + sample * mix
                ramp = 27
            elif x == 1090:
                sample = self.src[y + 26 : y + h + 26, x + 100 : x + w + 100].copy()
                mix = ease((yy - 92) / 23)[:, :, None]
                sky = cv.remap(dst, xx + 84, yy - 17, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
                sky = cv.inpaint(
                    sky,
                    np.uint8(
                        (abs(yy - 17 - 0.40 * (xx + 84) + 10) < 9) | (abs(yy - 17 - 0.38 * (xx + 84) - 5) < 8)
                    )
                    * 255,
                    4,
                    cv.INPAINT_NS,
                )
                sky = cv.GaussianBlur(sky, (7, 7), 1.6)
                sample = sky * (1 - mix) + sample * mix
                ramp = 8
            else:
                sample = self.src[y + 48 : y + h + 48, x + 269 : x + w + 269].copy()
                mix = ease((yy - 94) / 12)[:, :, None]
                sample = self.src[y - 2 : y + h - 2, x + 207 : x + w + 207] * (1 - mix) + sample * mix
                ramp = 8
            a = ease(cv.distanceTransform(255 - cover, cv.DIST_L2, 3) / ramp)
            if x == 0:
                a = np.minimum(a, 1 - ease((xx - 140) / 36) * ease((434 - xx) / 34) * ease((195 - yy) / 42))
            if x == 1090:
                a = np.minimum(
                    a,
                    1
                    - ease((xx - 155) / 28)
                    * ease((266 - xx) / 32)
                    * ease((yy - 38) / 19)
                    * ease((128 - yy) / 18),
                )
            base = np.uint8(a[:, :, None] * dst + (1 - a[:, :, None]) * sample)
            for top, gradient, width in wires:
                if x == 0:
                    start, end = 143, 433
                if x == 1090:
                    start, end = 165, 252
                if x == 130:
                    start, end = 91, 165
                delta = abs(yy - (top + gradient * xx))
                strength = (
                    ease((width * 0.54 + 0.9 - delta) / 1.5) * ease((xx - start) / 7) * ease((end - xx) / 7)
                )
                if x == 0:
                    src_x = 442 + (xx % 94)
                    cord = cv.remap(dst, src_x, yy + (src_x - xx) * gradient, cv.INTER_LINEAR)
                else:
                    cord = np.float32([89, 83, 76])
                base = np.uint8(base * (1 - strength[:, :, None]) + cord * strength[:, :, None])
            alpha = cv.GaussianBlur(m, (5, 5), 0.82).astype("f") / 255
            self.lift = base, np.dstack([dst * alpha[:, :, None], alpha])
        base, layer = self.lift
        dx = travel * (1 - self.progress)
        fg = cv.warpAffine(layer, np.float32([[1, 0, dx], [0, 1, dx * slope]]), (w, h))
        # 戻り際に、車体に隠れた背景の継ぎ目だけを解消する。
        v = float(ease(abs(dx) / 2))
        back = cv.addWeighted(base, v, dst, 1 - v, 0)
        dst[:] = np.rint(fg[:, :, :3] + (1 - fg[:, :, 3:]) * back)

    def hakone(self):
        k = self.key
        if k == "P04a_tozan":
            self.sun(140, 72, 157, 122, 37)
            self.sun(145, 284, 180, 99, 36)
            self.gleam(
                poly(154, 153, 256, 135, 399, 136, 398, 190, 157, 179), 283, 159, 277, 6.4, 1.63, 63, 40
            )
            self.fog(554, 87, 142, 108, 25, -13, 4)
        elif k in ("P04b_owakudani", "S04_owakudani"):
            self.gondola()
            if k == "P04b_owakudani":
                vents = [
                    (83, 136, 44, 122, -33),
                    (457, 248, 39, 95, -34),
                    (493, 261, 49, 125, 64),
                    (576, 278, 44, 90, 48),
                ]
            else:
                vents = [
                    (231, 262, 73, 202, -43),
                    (317, 317, 57, 111, 66),
                    (458, 277, 41, 96, 43),
                    (546, 269, 66, 117, 62),
                    (503, 355, 57, 88, 57),
                ]
                self.fog(206, 161, 81, 91, 42, 9, 36)
            for x, y, w, h, dx in vents:
                self.steam(x, y, w, h, dx, 0.61, 1.23)
        elif k == "P04c_ashinoko":
            self.waves(poly(0, 277, 402, 270, 418, 238, 639, 236, 639, 359, 0, 359), 1.19, 1.23, 18)
            self.fog(104, 274, 187, 10, 45, -60, 1)
        elif k == "S04_hakone_jinja":
            water = rect(29, 202, 639, 359) * (1 - rect(102, 197, 141, 265) - rect(302, 196, 339, 265))
            water *= 1 - poly(181, 265, 253, 265, 335, 359, 149, 359)
            self.waves(water * (0.35 + 0.65 * self.blue), 1.15, 1.13)
            self.sun(119, 83, 130, 112, 36)
            self.sun(191, 311, 117, 61, 34)
        elif k == "P04d_museum":
            window = rect(242, 2, 307, 255) + rect(434, 2, 639, 312)
            self.rain(window)
            self.gleam(oval(374, 194, 81, 117, 0.66), 378, 193, 195, 7.3, 1.3, 78, 26)
            self.glow(370, 308, 97, 29, 20)
        elif k == "S04_yumoto":
            river = poly(155, 314, 333, 260, 493, 231, 541, 225, 525, 260, 639, 354, 639, 359, 285, 359)
            self.waves(river * (0.13 + 0.87 * self.teal), 1.51, 2.34, 33)
            self.steam(238, 142, 23, 58, -14, 0.65, 0.88)
            self.steam(257, 149, 17, 51, 6, 0.51, 0.86)
            self.sun(85, 62, 132, 104, 31)
        elif k == "P03a_kumoba":
            self.drift(False)
            lake = poly(216, 216, 639, 211, 639, 359, 425, 359, 321, 301, 269, 259)
            self.waves(lake * (1 - oval(465 + int(82 * (1 - self.progress)), 254, 32, 10, 0.72)), 0.6, 0.73)
            self.sun(138, 315, 105, 87, 42)
            self.sun(89, 112, 155, 136, 33)
            self.breeze(-15, -17, 323, 362, 1 - oval(126, 225, 47, 56, 0.91), 7, "green", 0.66)
        elif k == "P03b_ginza":
            self.steam(177, 246, 31, 82, 6, 0.37)
            self.steam(510, 243, 28, 86, -9, 0.32)
            self.sun(171, 320, 161, 74, 41)
            self.sun(538, 106, 115, 96, 34)
        elif k == "P03c_autumn":
            self.breeze(-18, -18, 582, 351, None, 21, "maple", 1.06, 0.81)
            self.sun(283, 285, 220, 87, 44)
            self.sun(129, 121, 132, 124, 36)
            self.glow(177, 172, 98, 135, 17)
        elif k == "P03d_church":
            self.sun(373, 198, 162, 132, 35)
            self.sun(522, 274, 154, 114, 39)
            self.gleam(oval(265, 157, 100, 69), 270, 159, 180, 7.2, 1.65, 49, 33)
            self.breeze(181, -15, 357, 356, None, 6, "green", 0.68)
        elif k == "S03_lawn_outlet":
            self.waves(poly(360, 237, 639, 236, 639, 275, 348, 249) * self.blue, 0.82, 0.82)
            self.sun(175, 307, 184, 86, 41)
            self.sun(126, 92, 147, 137, 37)
            self.breeze(-10, -15, 349, 351, None, 6, "green", 0.65)
        else:
            self.south()

    def south(self):
        k = self.key
        if k == "P02a_kinrinko":
            self.waves(poly(87, 260, 639, 237, 639, 359, 167, 359), 0.56, 0.59)
            self.fog(413, 224, 287, 54, 55, 24, 8)
            self.fog(230, 211, 211, 64, 39, 13, 15)
            self.glow(159, 78, 109, 98, 19)
        elif k == "P02b_beppu_jigoku":
            for x, y, w, h, d in [(163, 234, 64, 158, 21), (79, 246, 62, 115, 17), (242, 217, 61, 138, -8)]:
                self.steam(x, y, w, h, d, 0.46, 1.33)
            for x, y in [(302, 148), (349, 142), (377, 162), (471, 142), (535, 170), (567, 148)]:
                self.steam(x, y, 25, 55, -11, 0.61, 0.74)
        elif k == "S02_jigokumushi":
            for x, y, w, h, d in [
                (141, 183, 68, 176, 17),
                (245, 131, 81, 142, 16),
                (377, 145, 73, 164, -31),
                (455, 228, 84, 203, 44),
                (425, 317, 43, 98, 39),
            ]:
                self.steam(x, y, w, h, d, 0.47, 1.54)
            self.fog(285, 46, 199, 75, 32, -12, 34)
        elif k == "P02c_ryokan":
            self.waves(poly(181, 273, 323, 232, 579, 239, 589, 344), 0.96, 0.91)
            self.steam(414, 259, 69, 118, 25, 0.36)
            self.steam(513, 269, 67, 145, 48, 0.32)
            self.pour([(1618, 700), (1662, 701), (1626, 749), (1583, 750)], hot)
            self.breeze(226, -13, 304, 271, None, 6, "maple", 0.73)
        elif k == "P02d_toriten":
            self.steam(449, 164, 77, 171, -26, 0.39, 1.25)
            self.steam(511, 175, 63, 160, 23, 0.31, 1.28)
            self.sun(145, 216, 155, 146, 23)
        elif k == "S02_yufudake":
            self.fog(347, 189, 323, 55, 43, 14, 5)
            self.fog(451, 283, 286, 90, 44, 23, 7)
            self.glow(541, 149, 112, 96, 19)
        elif k == "P01a_kenrokuen":
            pond = poly(
                260,
                269,
                301,
                180,
                338,
                232,
                328,
                263,
                463,
                265,
                461,
                229,
                398,
                231,
                401,
                202,
                639,
                193,
                639,
                270,
                399,
                321,
                341,
                345,
            )
            self.waves(pond, 0.84, 0.79)
            self.sun(145, 81, 148, 131, 36)
            self.sun(298, 309, 119, 65, 32)
            self.glow(128, 36, 65, 58, 21)
        elif k == "P01b_omicho":
            self.steam(571, 335, 41, 105, -12, 0.32)
            self.gleam(oval(361, 289, 134, 68), 361, 281, 294, 5.9, 1.25, 55, 46)
            self.glow(229, 57, 74, 92, 21)
            self.glow(75, 282, 64, 47, 18)
        elif k == "P01c_higashi":
            foil = poly(359, 173, 360, 154, 379, 112, 395, 151, 391, 174)
            self.gleam(foil, 379, 147, 57, 3.7, 0.72, 92, 8)
            self.glow(376, 152, 28, 36, 25)
            self.sun(514, 277, 117, 99, 35)
            self.sun(446, 154, 54, 78, 31)
        elif k == "S01_tsuzumimon":
            dome = poly(185, 161, 302, 162, 334, 293, 180, 293) + poly(430, 167, 514, 202, 486, 255, 421, 266)
            self.gleam(dome, 351, 231, 425, 7.7, 1.09, 67, 61)
            self.sun(72, 231, 71, 117)
            self.sun(506, 326, 153, 65, 29)
        elif k == "S01_yamashiro":
            for x, y in [(183, 221), (340, 228), (472, 232), (284, 146), (439, 162), (326, 305)]:
                self.glow(x, y, 45, 51, 23)
            self.waves(poly(54, 334, 639, 290, 639, 359, 45, 359) * ease((self.gray - 93) / 88), 0.76, 0.58)
            self.sun(79, 65, 117, 108, 25)
        elif k == "P01d_kaga":
            self.steam(321, 215, 77, 189, 48, 0.42, 1.32)
            self.steam(213, 246, 67, 163, -13, 0.29, 1.21)
            self.glow(41, 96, 85, 114, 19)
            panes = rect(95, 0, 302, 139) * (
                1 - rect(113, 0, 123, 139) - rect(160, 0, 168, 139) - rect(265, 0, 272, 139)
            )
            self.snow(panes, 84, -14, 231, 178, 62)
        elif k == "S01_yukizuri":
            self.snow(np.ones_like(X), -18, -18, 680, 397, 302)
            lake = poly(301, 231, 639, 211, 639, 282, 423, 359, 292, 324)
            self.waves(lake, 0.57, 0.72)
            self.glow(109, 62, 88, 78, 14)
        elif k == "OUTRO_couple":
            lake = poly(355, 192, 639, 188, 639, 233, 355, 209) + poly(424, 228, 590, 246, 590, 272, 424, 253)
            self.waves(lake, 1.06, 0.9)
            self.steam(315, 319, 28, 73, 14, 0.34)
            self.steam(384, 313, 28, 79, 12, 0.32)
            self.breeze(240, -14, 418, 355, 1 - oval(239, 127, 98, 97, 0.86), 15, "pink", 0.67, 0.7)
            self.glow(572, 94, 151, 109, 14)
            self.glow(223, 29, 46, 48)
        else:
            raise KeyError(k)


if __name__ == "__main__":
    main()
