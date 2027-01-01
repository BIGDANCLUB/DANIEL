"""第11話の環境の動き。python astra_motion.py [A01 ...] で再作成。
必要なものは NumPy、OpenCV、FFmpeg、ffprobe。作業は _work/ep11_img に限定。
"""

import json
from math import cos, pi, sin
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import cv2 as cv
import numpy as np

cv.setNumThreads(1)
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "_work/ep11_img"
YY, XX = np.indices((360, 640), dtype="f")

CUES = {
    "A01": "lamp 240 56 66 52; steam 460 160 47; steam 507 171 51; shine 338 180 44 19; light 305 276 302 110",
    "A02": "lamp 321 34 52 40; steam 271 279 37; steam 434 278 40; shine 182 78 8 5; light 330 130 115 78",
    "A03": "lamp 341 39 49 38; shine 220 116 34 10; steam 336 187 30; steam 451 186 30",
    "A04": "lamp 322 38 50 46; steam 206 292 58; steam 404 303 58; shine 190 144 22 10; light 401 237 63 72",
    "B01": "shine 129 81 18 6; light 305 118 146 104; dust 42 89 37 77",
    "B01b": "lamp 210 25 72 48; shine 168 137 39 15; light 309 242 97 84",
    "B02": "dap 304 298 334 100; sun 39 52 112 79; leaf 348 1 46 280",
    "B03": "sun 112 60 157 108; leaf 302 2 66 337; leaf 539 1 77 310; shine 219 127 11 7; dap 295 300 326 85",
    "B04": "petal 247 4 54 218; shine 397 62 19 7; light 250 268 100 57",
    "B05": "dap 292 174 343 222; light 221 183 124 156",
    "C01": "lamp 474 163 74 52; dust 416 205 63 59; shine 254 95 30 11; light 353 287 210 81",
    "C01b": "petal 39 7 23 209; steam 271 278 42; steam 434 275 35; light 311 126 117 79",
    "C02": "petal 41 11 21 202; steam 488 231 47; steam 514 236 54; dap 281 314 169 72; shine 184 158 24 9",
    "C03": "steam 306 178 35; steam 342 181 35; shine 295 251 52 21; light 316 311 248 58",
    "D01": "dap 123 56 148 97; shine 229 246 15 9; light 348 292 320 80",
    "D02": "leaf 355 1 86 351; dap 411 278 241 119; shine 172 52 24 8",
    "D04": "dap 98 46 155 105; lamp 260 183 9 4; shine 233 256 15 9; light 296 325 300 48",
    "D05": "sun 97 139 78 57; dap 384 218 221 87; leaf 83 12 64 295; lamp 225 179 10 15",
    "D06": "lamp 302 132 59 54; lamp 36 125 29 22; shine 145 96 20 7; window 86 87 8 37",
    "D03": "shine 194 99 43 12; shine 247 260 19 10; dap 474 310 176 65; leaf 485 1 114 145",
    "E01": "leaf 34 3 18 207; steam 271 283 41; steam 434 278 41; light 252 164 38 29",
    "E02": "light 367 310 247 82; light 368 141 87 110; shine 121 48 19 6; lamp 376 45 14 8",
    "E02b": "lamp 60 102 32 49; lamp 208 91 33 45; lamp 300 106 29 39; steam 253 177 71; lake 570 197 61 14; light 325 314 163 66",
    "E02c": "lamp 16 124 46 55; lamp 629 200 55 73; lamp 286 26 26 23; shine 538 255 45 22; steam 611 245 42",
    "E03": "leaf 86 4 23 223; sun 94 34 63 54; dap 317 263 153 105; shine 191 178 9 6",
    "E03b": "sun 366 88 224 146; dap 35 94 76 111; leaf 66 3 42 134; shine 214 40 18 6; light 409 226 217 61",
    "E03c": "steam 67 264 82; lamp 33 137 67 74; lamp 616 192 35 43; shine 229 112 31 11; light 183 316 83 34",
    "E04": "red 215 15 62 311; gold 503 119 115 209; dap 309 221 148 108; shine 108 209 9 11",
    "F01": "steam 271 278 45; steam 434 273 47; light 314 122 123 78; shine 165 111 15 7",
    "F02": "snow 323 1 317 355; lamp 137 75 20 12; lake 555 251 25 12",
    "F03": "wave 313 144 80 45; wave 444 153 32 24; lamp 68 53 17 45; shine 146 74 16 6",
    "F04": "snow 333 15 132 171; lake 389 165 78 19; steam 453 255 57; lamp 53 113 48 68",
    "F04b": "snow 263 1 53 179; snow 133 1 44 61; lamp 272 144 17 16; shine 167 134 44 14",
    "F04c": "snow 95 1 35 70; lamp 300 156 39 65; steam 605 122 65; lamp 620 45 34 42",
    "F05": "snow 320 0 317 344; light 113 327 57 24; shine 220 95 25 8",
    "G01": "steam 278 278 36; steam 438 273 40; lamp 318 34 44 37; light 500 265 63 48",
    "G02": "dap 316 270 350 121; sun 446 94 192 115; dust 426 165 105 133; dust 192 178 57 145",
    "G03": "steam 313 306 46; steam 486 306 43; lamp 358 41 58 40; shine 202 126 20 12; light 373 184 139 92",
    "G04": "steam 212 292 49; steam 351 294 51; lamp 322 35 47 46; shine 199 138 14 8; light 421 281 61 42",
    "G05": "steam 241 225 46; steam 414 224 42; lamp 292 42 55 42; light 240 306 170 53; shine 452 294 52 8",
    "G06": "sun 47 86 76 117; dust 83 161 42 119; light 303 296 174 85; shine 158 102 26 11",
    "H01": "steam 272 278 37; steam 434 278 40; lamp 318 33 47 37; light 327 117 114 81",
    "H02": "petal 42 50 39 260; petal 320 20 65 325; shine 202 124 30 11; sun 55 68 136 93",
    "H03": "train 322 135 145 76; light 316 277 155 64; steam 302 241 36; steam 344 244 37; shine 139 107 28 10",
    "H04": "petal 89 6 27 168; petal 370 2 64 315; dap 320 301 183 85; sun 289 90 139 65",
    "H05": "leaf 536 1 78 235; dap 208 270 227 97; shine 193 100 29 10; light 321 316 60 34",
    "H05b": "lake 547 227 86 40; lake 603 301 31 34; leaf 311 1 23 158; dap 193 277 158 101; shine 132 123 25 8",
    "H05c": "steam 265 310 48; steam 325 291 50; steam 449 308 51; lamp 213 36 48 39; petal 33 1 23 160; shine 131 119 24 8",
    "H06": "dap 275 95 166 99; leaf 271 186 98 151; sun 533 54 102 87; shine 117 150 31 9",
    "H07": "dap 290 327 305 47; leaf 330 4 38 221; sun 248 106 109 91; shine 154 127 30 10",
    "J01": "train 508 121 129 92; sun 465 94 168 114; shine 139 80 34 10; light 349 260 144 115",
    "J02": "lake 328 128 132 21; steam 196 271 43; steam 467 271 42; light 328 269 125 53",
    "J03": "leaf 150 2 70 286; dap 331 313 339 72; sun 220 57 111 94",
    "J03b": "lake 350 176 108 23; candle 320 243 22 31; candle 319 340 15 22; steam 163 326 43; steam 484 323 43; lamp 14 209 24 44",
    "J04": "sun 161 41 154 99; dust 362 143 81 123; dap 339 307 294 70; leaf 391 5 54 231",
    "J05": "petal 192 34 28 163; dap 143 300 163 83; light 235 223 48 23; shine 299 242 11 7",
    "J06": "red 315 1 110 344; gold 410 30 44 254; dap 275 321 241 61; shine 145 105 28 10",
    "J07": "dap 110 164 111 196; dap 353 297 140 84; gold 561 64 71 281; shine 241 97 28 9",
    "K01": "gold 34 11 21 212; steam 273 277 42; steam 435 277 40; shine 243 78 40 28; shine 399 163 42 29; light 322 112 112 79",
    "K02": "steam 115 305 57; steam 504 303 55; lamp 306 42 58 41; light 313 319 109 42; shine 231 90 43 15; dap 55 81 95 95",
    "K03": "sun 110 72 146 97; dap 285 312 339 75; gold 129 1 62 337; red 460 18 72 304; dust 164 154 38 90",
}


# 位置は確認用の縮小画（640×360）上のピクセル。
# lamp, sun, light, shine, dap は中心と半径。steam は立ち上がる位置と高さ。
# 葉・雪は上辺の中心と半幅と落下距離。水面と車窓は中心と半幅・半高。
def smooth(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


class Effect:
    """絵の形はそのままに、指定した小さな範囲にだけ動きを重ねる。"""

    def __init__(self, desc, rng, gray):
        kind, *nums = desc.split()
        self.kind = kind
        self.x, self.y, *r = map(int, nums)
        self.w, self.h = r if len(r) == 2 else (int(r[0] * 0.48), r[0])
        self.phase = rng.uniform(0, 6.28)
        self.rand = rng.random((140, 6), dtype=np.float32)
        x, y, w, h = self.x, self.y, self.w, self.h
        if kind == "steam":
            y -= h / 2
            h /= 2
        if kind in ("leaf", "petal", "red", "snow", "gold"):
            return
        self.area = np.s_[max(0, int(y - h)) : int(y + h) + 1, max(0, x - w) : x + w + 1]
        self.u = (XX[self.area] - x) / w
        self.v = (YY[self.area] - y) / h
        self.mask = smooth(1 - self.u**2 - self.v**2)
        if kind in ("dap", "sun", "light", "window"):
            # 紙の白と墨の線を保つ。中間色の反射を強める。
            g = gray[self.area] / 255.0
            self.mask *= 4 * g * (1 - g)
            if kind == "dap":
                self.field = sum(
                    cv.resize(
                        rng.random((s, s), dtype="f") - 0.5, self.u.shape[::-1], interpolation=cv.INTER_CUBIC
                    )
                    for s in (6, 13, 22)
                )
        if kind in ("wave", "lake", "window", "train", "dust"):
            self.mask = smooth((1 - np.maximum(abs(self.u), abs(self.v))) * 7)

    def add(self, buf, t, sprites):
        k, x, y, w, h = self.kind, self.x, self.y, self.w, self.h
        a = t + self.phase
        if k in ("leaf", "petal", "red", "snow", "gold"):
            snow = k == "snow"
            count = max(15, int(w * h / 680)) if snow else 4
            for p, q, r, s, d, e in self.rand[:count].tolist():
                f = (t * (0.12 + 0.16 * q) * min(2.0, 230 / h) + p) % 1
                alpha = min(f * 7, (1 - f) * 7, 1)
                px = x + w * (r * 1.48 - 0.74 + 0.21 * sin(8 * f + 6 * s))
                py = y + h * f
                if snow:
                    cv.circle(
                        buf,
                        (round(px * 4), round(py * 4)),
                        int(3 + 6 * d),
                        107 * alpha * (0.45 + 0.55 * e),
                        -1,
                        shift=2,
                    )
                else:
                    sprites.append((k, px, py, alpha, 0.65 + 0.48 * d, 11 * f + 6 * e))
            return
        u, v, m = self.u, self.v, self.mask
        area = buf[self.area]
        if k == "steam":
            z = (1 - v) * 0.5
            bend = 0.31 * z * np.sin(z * 11 - t * 2.3 + self.phase) + 0.26 * z * sin(a * 1.6)
            strength = np.sin(z * 10 - t * 2.8 + self.phase) * 0.34 + 0.66
            mist = np.exp(-(((u - bend) / (0.09 + 0.28 * z)) ** 2))
            mist += 0.45 * np.exp(-(((u + 0.21 + bend * 0.8) / (0.08 + 0.2 * z)) ** 2))
            area += 39 * mist * strength * np.sin(np.pi * z)
        elif k == "shine":
            f = ((t + self.phase * 0.5) % 4.4 - 1) * 1.9
            if abs(f) < 1.65:
                area += 71 * m * np.exp(-(((u + 0.24 * v - f) * 4) ** 2))
        elif k in ("lamp", "sun", "candle"):
            power = 0.5 + 0.27 * sin(1.7 * a) + 0.23 * sin(a * 2.8)
            if k == "candle":
                power += 0.19 * sin(14 * t) + 0.12 * sin(19 * t)
            area += (32 if k == "candle" else 21) * power * m
        elif k == "light":
            area += 23 * m * np.exp(-(((u + 0.36 * v - 0.86 * sin(a * 1.19)) * 2.55) ** 2))
        elif k == "dap":
            # 低周波の木陰と、その中を通る細かな木漏れ日
            spots = self.field + 0.24 * np.sin(u * 13 + a * 1.6) + 0.25 * np.cos(v * 9 - a * 1.5)
            area += 24 * m * np.tanh(2 * spots)
        elif k == "dust":
            for p, q, r, s, _, _ in self.rand[:18].tolist():
                f = (q + 0.08 * t) % 1
                px = x + w * (p * 1.6 - 0.8 + 0.14 * sin(a + r * 5))
                cv.circle(
                    buf,
                    (round(px * 4), round((y + h * (1 - 2 * f)) * 4)),
                    int(3 + s * 3),
                    53 * sin(pi * f) ** 2,
                    -1,
                    shift=2,
                )
        elif k in ("lake", "wave"):
            # 横長の光の粒を一つずつ明滅させる
            water = np.zeros_like(m)
            for p, q, r, s, d, e in self.rand[: min(140, int(w * h / 70) + 18)].tolist():
                amp = max(0, sin(t * (1.7 + 2.5 * r) + q * 6.28)) ** 3
                if amp < 0.025:
                    continue
                px = w * (2 * p + 0.042 * sin(a + 6 * d))
                py = h * (2 * s + 0.05 * sin(1.4 * a + 7 * e))
                cv.ellipse(
                    water,
                    (int(px * 4), int(py * 4)),
                    (int(7 + e * 24), int(2 + d * 4)),
                    0,
                    0,
                    360,
                    amp * 84,
                    -1,
                    shift=2,
                )
            if k == "wave":
                water += 12 * np.sin(v * 34 + u * 8 + 3 * t + np.sin(7 * u + 1.8 * t) * 2)
            area += m * cv.GaussianBlur(water, (5, 3), 0.7)
        elif k in ("window", "train"):
            f = ((a * 0.58) % 1) * 3.6 - 1.8
            area += m * (
                -20 * np.exp(-(((u - 0.12 * v - f) * 6) ** 2)) + 9 * np.exp(-(((u - 0.12 * v - f + 0.5) * 3) ** 2))
            )
        else:
            raise ValueError(k)


# 元画像の座標。片目ごとに目尻・目頭、閉じたときの弧の中央、上まぶたの高さを指定。
EYES = {
    "A04": (1360, 408, [(53, 55, 74, 76, 70, 11), (109, 87, 142, 110, 104, 14)]),
    "F04b": (320, 315, [(84, 59, 152, 70, 68, 25), (224, 85, 273, 97, 95, 21)]),
    "G06": (1460, 250, [(49, 120, 77, 108, 117, 17), (114, 90, 152, 82, 90, 17)]),
    "J03b": (1390, 245, [(62, 147, 88, 141, 147, 17), (131, 125, 171, 118, 124, 22)]),
    "K02": (1110, 250, [(27, 136, 76, 111, 130, 28), (129, 87, 193, 65, 81, 30)]),
}


def blink(img, key, close):
    """輪郭と眼鏡を動かさず、左右の目にだけまぶたを重ねる。"""
    ox, oy, eyes = EYES[key]
    for x1, y1, x2, y2, mid, rise in eyes:
        left, top = x1 - 9, min(y1, y2) - rise - 9
        patch = img[oy + top : oy + max(y1, y2) + 10, ox + left : ox + x2 + 10]
        xx = np.linspace(x1, x2, 55)
        f = (xx - x1) / (x2 - x1)
        curve = y1 + (y2 - y1) * f + 4 * f * (1 - f) * (mid - (y1 + y2) / 2)
        arc = curve - rise * 4 * f * (1 - f) * (1 - close)
        bounds = np.vstack(
            (np.column_stack((xx, curve - rise * (4 * f * (1 - f)) ** 0.75)), np.column_stack((xx, curve))[::-1])
        )
        mask = np.zeros(patch.shape[:2], np.uint8)
        cv.fillPoly(mask, [np.rint(bounds - (left, top)).astype(np.int32)], 255)
        mask = cv.dilate(mask, cv.getStructuringElement(cv.MORPH_ELLIPSE, (11, 11)))
        border = cv.dilate(mask, np.ones((9, 9), np.uint8)) - mask
        tint = np.percentile(patch[border > 0], 55, axis=0)
        skin = 0.9 * tint + 0.1 * cv.GaussianBlur(cv.inpaint(patch, mask, 4, cv.INPAINT_NS), (9, 9), 2.2)
        yy, grid = np.indices(mask.shape)
        above = smooth((np.interp(grid + left, xx, arc) - top - yy + 1.0) / 2.0)
        a = cv.GaussianBlur(mask, (9, 9), 1.8) / 255 * np.maximum(above, smooth((close - 0.62) / 0.34))
        layer = np.uint8(patch * (1 - a[..., None]) + skin * a[..., None])
        line = np.column_stack((xx - left, arc - top))
        cv.polylines(layer, [np.int32(line * 16)], False, (32, 43, 58), 1, cv.LINE_AA, 4)
        cv.polylines(layer, [np.int32(line[8:-8] * 16)], False, (27, 36, 55), 2, cv.LINE_AA, 4)
        cv.addWeighted(patch, 1 - min(1, close * 3), layer, min(1, close * 3), 0, patch)


def falling_leaf(frame, k, x, y, alpha, size, angle):
    # 狭い領域でだけ合成。長軸を回し、風に乗ってひるがえる。
    bgr = {"leaf": (59, 163, 126), "red": (28, 81, 220), "gold": (26, 176, 238), "petal": (209, 205, 255)}[k]
    xx, yy = round(x * 3), round(y * 3)
    if not (20 <= xx < 1900 and 20 <= yy < 1060):
        return
    scale = size * (0.64 if k == "petal" else 1.0)
    mask = np.zeros((40, 40), np.uint8)
    ax = (int(13 * scale), max(2, int(6 * scale * abs(cos(angle)))))
    cv.ellipse(mask, (20, 20), ax, angle * 34, 0, 360, int(215 * alpha), -1, cv.LINE_AA)
    mask = cv.GaussianBlur(mask, (5, 5), 0.85)
    part = frame[yy - 20 : yy + 20, xx - 20 : xx + 20]
    cv.blendLinear(part, np.full_like(part, bgr), 1 - mask.astype("f") / 255, mask.astype("f") / 255, part)


class Scenery:
    """遠くの山を残し、手前の菜の花や木立だけを車窓の中で横に流す。"""

    def __init__(self, key, src):
        flowers = key == "H03"
        x1, y1, x2, y2 = (166, 154, 487, 215) if flowers else (353, 153, 640, 233)
        self.area = np.s_[y1 * 3 : y2 * 3, x1 * 3 : x2 * 3]
        view = src[self.area]
        h, self.w = view.shape[:2]
        # 箸、袖、窓枠の輪郭の内側に限定する。
        polygon = (
            [
                (167, 156),
                (475, 156),
                (486, 172),
                (486, 192),
                (482, 204),
                (475, 211),
                (460, 214),
                (459, 207),
                (467, 208),
                (474, 203),
                (474, 197),
                (470, 192),
                (462, 193),
                (458, 199),
                (445, 204),
                (435, 205),
                (432, 214),
                (207, 214),
                (207, 209),
                (214, 208),
                (222, 210),
                (227, 205),
                (226, 198),
                (220, 194),
                (213, 196),
                (209, 201),
                (192, 202),
                (185, 197),
                (180, 197),
                (170, 195),
            ]
            if flowers
            else [(357, 154), (640, 154), (640, 232), (383, 214), (370, 184), (357, 173)]
        )
        mask = np.zeros((h, self.w), np.uint8)
        cv.fillPoly(mask, [(np.int32(polygon) - [x1, y1]).astype("i") * 3], 255)
        self.mask = smooth(cv.distanceTransform(mask, cv.DIST_L2, 5) / 4)
        if flowers:
            tile = view[:, 190:772]
            alpha = np.broadcast_to(smooth((np.arange(h)[:, None] - 18) / 46), tile.shape[:2])
            self.speed = 315
        else:
            tile = view[:, 102:448].copy()
            # 車窓下辺を写し込まないよう、葉の部分を別の枝でつなぐ。
            canopy = np.roll(tile[90:178], 136, axis=1)
            weight = smooth((np.arange(88)[:, None, None] - 8) / 18)
            tile[152:] = tile[152:] * (1 - weight) + canopy * weight
            b, g, r = cv.split(tile.astype("f"))
            alpha = smooth((g - b - 38) / 45) * smooth((np.arange(h)[:, None] - 22) / 47)
            alpha = np.maximum(alpha, smooth((np.arange(h)[:, None] - 60) / 44))
            self.speed = 490
        # 継ぎ目を重ね、進行方向の残像を少し加える。
        tile = np.dstack((tile, np.float32(alpha)))
        mix = smooth(np.linspace(0, 1, 56, dtype="f"))[None, :, None]
        # 同じ木が等間隔に通り過ぎないよう、切り出す区間を変える。
        sections = [tile, cv.flip(tile[:, 53:], 1), tile[:, 84:], cv.flip(tile[:, :-24], 1)]
        strips = []
        for i, part in enumerate(sections):
            join = sections[i - 1][:, -56:] * (1 - mix) + part[:, :56] * mix
            strips.extend([join, part[:, 56:-56]])
        track = np.hstack(strips)
        self.period = track.shape[1]
        self.strip = cv.blur(np.tile(track, (1, 2, 1)), (9, 1))

    def draw(self, img, t, fade):
        start = round(t * self.speed) % self.period
        band = self.strip[:, start : start + self.w]
        amount = self.mask * band[:, :, 3] * fade
        dst = img[self.area]
        cv.blendLinear(dst, np.uint8(band[:, :, :3]), 1 - amount, amount, dst)


def render(src, key, frames, target, crf):
    scenery = Scenery(key, src) if key in ("J01", "H03") else None
    rng = np.random.default_rng(1100 + list(CUES).index(key))
    gray = cv.resize(cv.cvtColor(src, cv.COLOR_BGR2GRAY), (640, 360)).astype("f")
    effects = [Effect(desc, rng, gray) for desc in CUES[key].split(";")]
    base = cv.cvtColor(src, cv.COLOR_BGR2YUV_I420)
    yuv = np.empty_like(base)
    buf = np.zeros((360, 640), "f")
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "yuv420p",
        "-video_size",
        "1920x1080",
        "-framerate",
        "30",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        str(crf),
        "-g",
        "900",
        "-sc_threshold",
        "0",
        "-movflags",
        "+faststart",
        str(target),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
        for i in range(frames):
            buf.fill(0)
            sprites = []
            fade = float(smooth(min(i, frames - 1 - i) / min(18, frames / 4)))
            if fade:
                for effect in effects:
                    effect.add(buf, i / 30, sprites)
            close = 0.0
            if key in EYES:
                dt = min((i / 30 - at for at in (1.85, 6.72, 10.55, 16.21, 21.37, 25.55, 29.12)), key=abs)
                close = fade * float(smooth((dt + 0.105) / 0.09) * smooth((0.16 - dt) / 0.135))
            if sprites or close or (scenery and fade):
                rgb = src.copy()
                if scenery:
                    scenery.draw(rgb, i / 30, fade)
                if close:
                    blink(rgb, key, close)
                for k, x, y, alpha, size, angle in sprites:
                    falling_leaf(rgb, k, x, y, alpha * fade, size, angle)
                cv.cvtColor(rgb, cv.COLOR_BGR2YUV_I420, dst=yuv)
            else:
                np.copyto(yuv, base)
            if fade:
                delta = cv.resize(np.rint(buf * fade).astype(np.int16), (1920, 1080))
                cv.add(yuv[:1080], delta, yuv[:1080], dtype=cv.CV_8U)
                np.clip(yuv[:1080], 16, 235, out=yuv[:1080])
            process.stdin.write(memoryview(yuv))
        process.stdin.close()
        if process.wait():
            raise RuntimeError(target)


def check(path, n, src):
    streams = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)])
    )["streams"]
    (v,) = streams
    if (v["codec_name"], v["width"], v["height"], v["avg_frame_rate"], int(v["nb_frames"])) != (
        "h264",
        1920,
        1080,
        "30/1",
        n,
    ) or abs(float(v["duration"]) - n / 30) > 0.001:
        raise ValueError(path)
    movie = cv.VideoCapture(str(path))
    samples = []
    for i in range(n):
        if not movie.grab():
            raise ValueError((path, i))
        if i in (0, n // 4, n // 2, 3 * n // 4, n - 1):
            ok, frame = movie.retrieve()
            if not ok:
                raise ValueError((path, i))
            samples.append(frame)
    movie.release()
    if cv.absdiff(src, samples[-1]).mean() > 7:
        raise ValueError("終端の絵を確認してください " + str(path))
    change = max(np.count_nonzero(cv.absdiff(samples[0], im) > 6) for im in samples[1:-1])
    if change < 500:
        raise ValueError("動きが小さすぎます " + str(path))
    return samples


def make(iid, sec):
    start = time.monotonic()
    n = round(min(30, sec) * 30)
    key = iid.split("_")[0]
    src = cv.imread(str(ROOT / "images" / (iid + ".png")))
    if src is None or src.shape != (1080, 1920, 3) or n < 5:
        raise ValueError(iid)
    with tempfile.TemporaryDirectory(dir=WORK) as folder:
        clip = Path(folder) / (iid + ".mp4")
        for crf in (17, 19, 21, 23, 25, 27):
            render(src, key, n, clip, crf)
            if clip.stat().st_size <= 10_000_000:
                break
        else:
            raise ValueError("10MBを超えました " + iid)
        samples = check(clip, n, src)
        strip = np.hstack([cv.resize(s, (384, 216), interpolation=cv.INTER_AREA) for s in samples[1:]])
        cv.imwrite(str(WORK / (key + "_frames.jpg")), strip, [cv.IMWRITE_JPEG_QUALITY, 95])
        print(iid, n, "frames", clip.stat().st_size, "bytes", round(time.monotonic() - start, 1), "s", flush=True)
        clip.replace(ROOT / "clips" / clip.name)


def main():
    ids = [
        s[1:].strip()
        for s in (ROOT / "script.txt").read_text(encoding="utf8").splitlines()
        if s.startswith("@") and not s.startswith("@MAP")
    ]
    cuts = json.loads((ROOT / "cut_lengths.json").read_text(encoding="utf8"))
    if len(ids) != 61 or {iid.split("_")[0] for iid in ids} != CUES.keys():
        raise ValueError("台本と動きの指定が一致しません")
    selected = set(sys.argv[1:])
    if selected - CUES.keys() - set(ids):
        raise ValueError(selected)
    WORK.mkdir(exist_ok=True, parents=True)
    (ROOT / "clips").mkdir(exist_ok=True)
    for iid in ids:
        if not selected or iid in selected or iid.split("_")[0] in selected:
            make(iid, float(cuts[iid]["longest_sec"]))


if __name__ == "__main__":
    main()
