"""Render the unlettered, locked-camera animation plates for episode 6."""

import json
import sys
import time
from functools import lru_cache
from math import cos, sin
from pathlib import Path

import av
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
HERE = Path(__file__).resolve().parent
ROOT = HERE
WORK = ROOT.parents[2] / "_work/ep06_img"
CUTS = json.loads((ROOT / "cut_lengths.json").read_text())
IDS = {key.split("_")[0]: key for key in CUTS}
# Author effects in 640x360 coordinates, then render against the full painting.
Y, X = np.mgrid[0:360, 0:640].astype("f")


def ease(q):
    q = np.clip(q, 0, 1)
    return q * q * (3 - 2 * q)


def beat(t, center, half):
    return ease(1 - abs(t - center) / half)


@lru_cache(90)
def oval(x, y, w, h, core=0.18):
    m = ease((1 - ((X - x) ** 2 / w**2 + (Y - y) ** 2 / h**2)) / (1 - core**2))
    m.setflags(write=False)
    return m


@lru_cache(60)
def poly(vertices, blur=1):
    m = cv.fillPoly(np.zeros_like(X), [np.int32(vertices).reshape(-1, 2)], 1)
    m = cv.GaussianBlur(m, (0, 0), blur)
    m.setflags(write=False)
    return m


def bounds(mask):
    x, y, w, h = cv.boundingRect((np.abs(mask) > 0.0001).astype("uint8"))
    if not w:
        return None
    return np.s_[max(0, y - 2) : y + h + 2, max(0, x - 2) : x + w + 2]


def scale3(roi):
    return tuple(slice(d.start * 3, d.stop * 3) for d in roi)


@lru_cache(4)
def grid(w, h):
    return np.indices((h, w), dtype="f")[::-1].transpose(1, 2, 0).copy()


def move(pic, mask, dx, dy):
    # Only the local hand, fabric or other selected feature moves.
    roi = bounds(mask)
    if roi is None:
        return
    dst = pic[scale3(roi)]
    h, w = dst.shape[:2]
    shift = mask[roi] * 3
    mat = cv.merge([(shift * (a[roi] if np.ndim(a) else a)).astype("f") for a in (dx, dy)])
    field = grid(w, h) - cv.resize(mat, (w, h), interpolation=cv.INTER_CUBIC)
    dst[:] = cv.remap(dst, field, None, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def glow(pic, m, color=(255, 255, 255)):
    roi = bounds(m)
    if roi is None:
        return
    dst = pic[scale3(roi)]
    alpha = cv.resize(m[roi].astype("f"), dst.shape[1::-1])
    diff = cv.subtract(color, dst)
    cv.add(dst, cv.multiply(diff, cv.merge([alpha] * 3), dtype=cv.CV_8U), dst)


def gleam(pic, mask, x, span, t, period, power=0.32):
    pos = x + span * ((t % period) / period - 0.5) * 2
    d = np.abs(X + 0.32 * Y - pos)
    glow(pic, mask * power * (ease(1 - d / 17) + 0.46 * ease(1 - abs(d - 24) / 6)))


def star(pic, x, y, intensity, size=13):
    if intensity > 0.001:
        u, v = (X - x) / size, (Y - y) / size
        a, b = u + 0.24 * v, v - 0.24 * u
        m = (
            np.exp(-5 * (u * u + v * v)) * 0.44
            + np.exp(-4 * a * a - 220 * b * b)
            + np.exp(-4 * b * b - 220 * a * a)
        )
        glow(pic, np.minimum(m * intensity, 1))


@lru_cache(6)
def flakes(count):
    return np.random.default_rng(612).uniform(0, 1, (count, 5)).T.astype("f")


def snow(pic, t, strength, mask=1, count=230, speed=1.0, wind=0.32):
    # Distant grains fall slowly. Near flakes drift faster and blur.
    u, v, z, phase, w = flakes(count)
    depth = 0.32 + z * z
    fall = (37 + 24 * w) * depth * speed * t
    x = (
        u * 664 + wind * fall + (4 + 8 * z) * np.sin(phase * 6.28 + t * (1 + w)) + 4 * sin(t * 1.84) * wind
    ) % 664 - 12
    y = (v * 384 + fall + 2 * np.sin(u * 7 + t * 2)) % 384 - 12
    buf = np.zeros_like(X)
    for a, b, d in zip((x * 16).astype(int), (y * 16).astype(int), depth):
        dx, dy = int(wind * d * speed * 10), int(d * speed * 10)
        cv.line(
            buf,
            (int(a) - dx, int(b) - dy),
            (int(a) + dx, int(b) + dy),
            0.36 + 0.6 * float(d),
            1 + int(d * 2.4),
            shift=4,
        )
    glow(pic, cv.GaussianBlur(buf, (7, 7), 0.88) * strength * mask)


@lru_cache(1)
def vapour():
    rng = np.random.default_rng(67)
    noise = np.zeros((720, 640), "f")
    for step, weight in [(36, 0.52), (17, 0.3), (9, 0.15), (4, 0.06)]:
        noise += (
            cv.resize(
                rng.random((720 // step, 640 // step), dtype="f"), (640, 720), interpolation=cv.INTER_CUBIC
            )
            * weight
        )
    return noise


def steam(pic, t, f, x, y, width, height, power=0.42, dx=0):
    # A plume expands, cools and curls as it rises. Sample a continuous texture.
    v = (y - Y) / height
    p = t * 1.55 - v * 4 + x * 0.2
    u = (X - x - dx * v) / width - (0.18 * np.sin(p) + 0.13 * np.sin(p * 1.73)) * v
    q = 0.16 + np.clip(v, 0, 1) * 0.8
    a = ease(1 - abs(u) / q) * ease(v * 6) * ease((1 - v) * 1.7)
    n = cv.remap(
        vapour(),
        (u * 65 + x).astype("f"),
        (Y * 1.2 + 32 * t).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    glow(pic, a * ease((n - 0.17) * 1.65) * power * f, (249, 252, 255))


def lamp(pic, t, f, x, y, w, h, power=0.19):
    k = 0.52 + 0.23 * sin(2.73 * t + x) + 0.13 * sin(4.8 * t + y) + 0.12 * sin(0.93 * t)
    glow(pic, oval(x, y, w, h) * power * k * f, (114, 207, 255))


@lru_cache(1)
def train_layers():
    # Fill the strip behind the moving train with the foreground paddy.
    # Keep the houses above the sloping nose and the overhead masts fixed.
    painting = cv.imread(str(ROOT / "images/A01_snow_shinkansen.png"))
    strip = painting[510:760].copy()
    h, w = strip.shape[:2]
    yy, xx = np.indices((h, w), dtype="f")
    field = cv.resize(painting[768:839, ::-1], (w, 105))
    field = cv.addWeighted(field, 0.72, cv.GaussianBlur(field, (11, 11), 2), 0.28, 0)
    back = strip.copy()
    back[70:175] = field
    body = strip.copy()
    body[:, 24:41] = strip[:, 748:765]
    body[:, 832:850] = strip[:, 942:960]
    mask = np.zeros((h, w), "uint8")
    outline = [
        (0, 75),
        (1350, 75),
        (1570, 73),
        (1620, 76),
        (1650, 82),
        (1708, 108),
        (1760, 118),
        (1798, 127),
        (1810, 139),
        (1810, 149),
        (1798, 161),
        (1779, 165),
        (1779, 173),
        (1430, 173),
        (1250, 173),
        (1210, 178),
        (1010, 185),
        (0, 186),
    ]
    cv.fillPoly(mask, [np.int32(outline)], 255)
    alpha = cv.GaussianBlur(mask, (5, 5), 0.86).astype("f") / 255
    cover = ease((yy - 67) / 7) * ease((181 - yy) / 10) * ease((1858 - xx) / 49)
    cover *= cv.GaussianBlur(cv.dilate(alpha, np.ones((15, 15), "uint8")), (13, 13), 2)
    for x in [32, 840]:
        cover *= ease((abs(xx - x) - 5) / 3)
    back = np.uint8(np.rint(back * cover[:, :, None] + strip * (1 - cover[:, :, None])))
    return body, alpha, back, strip, xx


def train(pic, t, f):
    body, a, back, strip, x = train_layers()
    offset = ((round(CUTS[IDS["A01"]]["longest_sec"] * 30) - 1) / 30 - t) * 101 * f
    mat = np.float32([[1, 0, -offset], [0, 1, 0]])
    fg = cv.warpAffine(body, mat, (1920, 250))
    alpha = cv.warpAffine(a, mat, (1920, 250))
    # Keep masts between the viewer and the train.
    for u in (32, 840):
        alpha *= ease((abs(x - u) - 5) / 3)
    layer = np.uint8(np.rint(fg * alpha[:, :, None] + back * (1 - alpha[:, :, None])))
    pic[510:760] = cv.addWeighted(layer, min(1.0, f * 14), strip, 1 - min(1.0, f * 14), 0)
    # Backlit ice particles and a low, moving cloud of powder.
    depth = 603 - offset / 3 - X
    noise = cv.remap(
        vapour(), X * 1.55 - t * 43, Y * 4 + t * 8, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT
    )
    m = ease(depth / 100) * ease(1 - abs(Y - 225) / 15)
    glow(pic, m * noise * 0.83 * f)
    snow(pic, t, 0.78 * f, m, 2400, 1.1, 2.25)
    gleam(pic, ease(depth / 18) * ease(1 - abs(Y - 205) / 10) * f, 380, 385, t, 3.85, 0.31)


@lru_cache(1)
def route():
    src = cv.imread(str(ROOT / "images/A04_plan_page.png"))[294:715, 1005:1250]
    b, g, r = cv.split(src.astype("f"))
    red = ((r - g > 62) & (r - b > 75)).astype("uint8")
    mask = np.zeros_like(red)
    cv.fillPoly(
        mask,
        [
            np.int32(
                [(18, 405), (70, 417), (144, 190), (230, 151), (215, 8), (137, 8), (154, 124), (90, 158)]
            )
        ],
        1,
    )
    red *= mask
    red = cv.dilate(red, np.ones((7, 7), "uint8"))
    plain = cv.inpaint(src, red, 4, cv.INPAINT_NS)
    return plain, np.indices(src.shape[:2], dtype="f")[0]


def desk(pic, t, f):
    # Follow the route northward as the narrator describes the pass.
    plain, y = route()
    ink = pic[294:715, 1005:1250]
    a = ease((y + 50 * (t - 12)) / 19)[:, :, None]
    ink[:] = np.rint(ink * a + plain * (1 - a))
    hand = poly((330, 262, 363, 251, 397, 201, 478, 202, 513, 290, 555, 355, 448, 355, 387, 302), 8)
    write = sum(beat(t, i, 1.26) for i in (2, 14, 17, 21.5))
    move(
        pic,
        hand * ease((348 - Y) / 50),
        f * write * (3.5 * sin(5 * t) + 1.6 * sin(t * 14)),
        f * write * (2 * sin(t * 13) + 1.8 * cos(t * 5)),
    )
    cards = poly(
        (476, 164, 567, 139, 593, 183, 591, 191, 620, 191, 621, 255, 509, 250, 511, 218, 495, 219), 1
    )
    gleam(pic, cards * f, 606, 120, t + 0.1, 5.8)
    steam(pic, t, f, 271, 26, 26, 42, 0.60, 9)


def animate(key, pic, t, f):
    if key == "A02":
        area = ease((X - 350) / 28) + ease((102 - X) / 26)
        snow(pic, t, f * 0.92, area, 435, 0.86)
        move(
            pic,
            oval(204, 180, 108, 58, 0.45),
            f * 1.2 * sin(t * 14),
            f * (4 * beat(t, 5.4, 1.4) + 1.2 * sin(t * 4)),
        )
        glass = oval(208, 68, 12, 9, 0.63) + oval(234, 67, 12, 9, 0.65)
        gleam(pic, glass * f, 244, 62, t + 0.74, 3.8, 0.52)
        star(pic, 244, 61, f * beat(t, 5.7, 0.42))
    elif key == "A04":
        desk(pic, t, f)
    elif key == "A06":
        snow(pic, t, f * 0.9, ease((X - 404) / 50) + ease((90 - X) / 48), 360)
        lift = beat(t, 3, 2.8) + 0.75 * beat(t, 9, 3.6)
        move(
            pic,
            oval(166, 218, 65, 110, 0.51) * ease((203 - X) / 24),
            1.5 * f * sin(t * 1.68),
            -5 * lift * f,
        )
        star(pic, 291, 128, 0.76 * beat(t, 5, 0.5) * f, 10)
    else:
        scenes(key, pic, t, f)


def scenes(key, pic, t, f):
    if key == "A05":
        snow(pic, t, f, ease((X - 481) / 40) + ease((58 - X) / 32), 450)
        move(
            pic,
            oval(202, 181, 71, 70, 0.66),
            f * 1.4 * sin(t * 9),
            f * (2 * sin(3 * t) + 3 * beat(t, 1.4, 0.75)),
        )
        move(
            pic,
            oval(343, 173, 45, 82, 0.56) * ease((365 - X) / 13 + ease((Y - 140) / 34)),
            0,
            -f * 4 * beat(t, 5, 2.9),
        )
        star(pic, 330, 132, beat(t, 5.7, 0.54) * f)
    elif key == "B01":
        # He indicates the graph with his open palm.
        hand = poly((143, 217, 208, 187, 250, 225, 255, 275, 167, 277, 141, 251), 8)
        lift = sum(beat(t, s, d) for s, d in [(1.5, 1.4), (5.8, 1.7), (9.7, 2)])
        move(pic, hand, f * lift * 3, -f * lift * (6 + 0.06 * (X - 197)))
        lenses = oval(219, 99, 14, 10) + oval(249, 92, 13, 10)
        gleam(pic, lenses * f, 263, 64, t + 1.2, 5.3, 0.5)
        lamp(pic, t, f, 62, 55, 115, 85, 0.17)
    elif key == "B04":
        stamp = oval(207, 256, 75, 65, 0.58)
        move(
            pic,
            stamp,
            0,
            -f * (7 * (1 - ease((t - 1.4) / 0.28)) + 1.5 * beat(t, 1.79, 0.13) + 2 * beat(t, 7, 2.8)),
        )
        steam(pic, t, f, 111, 288, 40, 95, 0.58, -11)
        steam(pic, t, f, 518, 249, 30, 73, 0.57, 10)
    elif key == "B05":
        pen = oval(296, 256, 45, 59, 0.44)
        press = oval(157, 268, 40, 32, 0.4)
        m = f * (beat(t, 8, 2.5) + beat(t, 13.4, 2.8) + beat(t, 18, 1.7))
        move(pic, pen, m * (5 * sin(t * 2) + 1.1 * sin(t * 12)), m * 2.4 * cos(3 * t))
        move(pic, press, 0, -f * 3 * (0.5 + 0.5 * cos(9 * t)) * beat(t, 4.8, 4.8))
        steam(pic, t, f, 54, 256, 31, 86, 0.52, 6)
        lamp(pic, t, f, 432, 136, 57, 56, 0.3)
    else:
        trip(key, pic, t, f)


@lru_cache(1)
def sweat():
    src = cv.imread(str(ROOT / "images/A03_receipt_closeup.png"))[510:642, 1092:1152]
    mask = cv.fillPoly(
        np.zeros(src.shape[:2], "uint8"),
        [np.int32([(27, 17), (35, 18), (44, 83), (44, 105), (32, 116), (17, 110), (15, 93)])],
        255,
    )
    skin = cv.inpaint(src, mask, 5, cv.INPAINT_NS)
    return skin, src.astype("f") - skin


def trip(key, pic, t, f):
    if key == "A03":
        # Transport only the painted droplet relative to the underlying skin.
        skin, delta = sweat()
        pic[510:642, 1092:1152] = skin
        s = 1 - (0.22 * ease(t / 0.9) + 0.78 * ease((t - 1) / 0.86))
        roi = pic[454:660, 1077:1152]
        drop = cv.warpAffine(delta, np.float32([[1, 0, 15 + 4 * s], [0, 1, 56 - 50 * s]]), roi.shape[1::-1])
        cv.add(roi, drop, roi, dtype=cv.CV_8U)
        gleam(
            pic,
            (oval(219, 141, 42, 26, 0.65) + oval(324, 132, 39, 25, 0.65)) * f,
            319,
            141,
            t + 0.13,
            1.97,
            0.34,
        )
        move(
            pic,
            oval(153, 324, 130, 85, 0.55),
            2 * f * sin(19 * t),
            f * (6 * beat(t, 1.7, 0.8) + 1.4 * sin(9 * t)),
        )
    elif key == "D01":
        for i, (x, y, w, h) in enumerate(
            [(82, 160, 53, 78), (549, 151, 59, 80), (600, 163, 33, 71), (450, 165, 24, 60)]
        ):
            move(pic, oval(x, y, w, h, 0.72), f * 1.6 * sin(1.46 * t + i * 2), f * 1.5 * cos(2.16 * t + i))
        for i, (x, y) in enumerate([(193, 150), (322, 180)]):
            move(pic, oval(x, y + 20, 35, 44, 0.63), f * sin(t + i), f * 3.6 * sin(1.68 * t + i * 2))
        glow(pic, oval(423, 56, 235, 126) * f * (0.06 + 0.06 * cos(1.4 * t)))
    elif key == "D02":
        panel = poly((36, 74, 100, 87, 129, 181, 68, 194), 1)
        m = sum(beat(t, s, 0.58) for s in [1.4, 3.5, 5.4, 8.7, 10.1, 11.7])
        move(pic, oval(134, 212, 46, 25, 0.58), -m * f * 4, 0)
        glow(pic, panel * (0.12 + 0.21 * m) * f, (130, 163, 255))
        for i, x in enumerate([359, 524]):
            move(pic, oval(x, 134, 40, 40, 0.6), 0, -f * 5 * beat(t, 7.1 + i * 0.24, 2))
    else:
        winter(key, pic, t, f)


def winter(key, pic, t, f):
    if key in ("E01", "E02"):
        if key == "E01":
            window = poly((404, 1, 639, 1, 639, 218, 449, 207, 426, 145, 403, 110), 2)
            nib = oval(186, 273, 44, 47, 0.54)
            stroke = f * sum(beat(t, c, 1.64) for c in (2, 5.7, 10.8))
            move(pic, nib, stroke * (3.6 * sin(t * 3) + 1.6 * sin(t * 13)), stroke * 2.4 * sin(t * 9))
        else:
            window = poly(
                (359, 3, 639, 3, 639, 237, 437, 216, 445, 147, 458, 116, 436, 80, 375, 80, 356, 44), 2
            )
            move(pic, oval(124, 203, 103, 72, 0.24), 0, -f * 2.6 * sin(1.47 * t))
            star(pic, 428, 103, beat(t, 7, 0.36) * f, 12)
            star(pic, 428, 103, beat(t, 14, 0.36) * f, 12)
        # Moving shadows and reflections stay inside the train window.
        r = (X + 138 * t + Y * 0.25) % 420
        glow(
            pic,
            window * f * (0.06 + 0.24 * ease(1 - abs(r - 210) / 48) + 0.11 * ease(1 - abs(r - 275) / 12)),
        )
        snow(pic, t, 0.74 * f, window, 480, 0.53, -7.2)
    elif key == "E05":
        window = poly(
            (1, 1, 263, 1, 263, 136, 229, 132, 223, 82, 177, 70, 151, 115, 105, 154, 99, 221, 0, 229), 1
        )
        snow(pic, t, f, window, 840)
        steam(pic, t, f, 190, 158, 20, 36, 0.58, -13)
        lamp(pic, t, f, 326, 179, 68, 72, 0.35)
        lamp(pic, t, f, 37, 135, 35, 55, 0.3)
    else:
        town(key, pic, t, f)


def town(key, pic, t, f):
    if key == "E04":
        snow(
            pic,
            t,
            0.82 * f,
            1 - 0.94 * (oval(201, 100, 52, 58, 0.76) + oval(426, 95, 38, 43, 0.7)),
            340,
            0.8,
            -0.48,
        )
        star(pic, 227, 156, beat(t, 2.2, 0.35) * f, 11)
        lamp(pic, t, f, 55, 69, 55, 74, 0.23)
    elif key == "F02":
        panel = poly((42, 0, 164, 52, 165, 113, 42, 59), 1.2)
        glow(pic, panel * f * (0.12 + 0.15 * beat(t % 2, 1, 0.65)), (130, 129, 255))
        gleam(pic, (oval(232, 73, 9, 7) + oval(248, 74, 9, 7)) * f, 264, 54, t, 3.2, 0.5)
    elif key == "F03b":
        window = poly(
            (
                0,
                0,
                364,
                0,
                363,
                66,
                317,
                129,
                288,
                185,
                191,
                185,
                194,
                115,
                165,
                69,
                116,
                76,
                92,
                131,
                0,
                120,
            ),
            1,
        )
        snow(pic, t, f, window, 950)
        for x, y in [(223, 227), (313, 272), (444, 281)]:
            steam(pic, t, f, x, y, 29, 77, 0.76, -13)
        lamp(pic, t, f, 56, 160, 74, 69, 0.33)
    elif key == "F04":
        steam(pic, t, f, 472, 268, 36, 96, 0.76, 15)
        steam(pic, t, f, 536, 305, 26, 69, 0.47, -9)
        lamp(pic, t, f, 323, 142, 60, 95, 0.34)
        finger = oval(207, 267, 42, 30, 0.45)
        move(pic, finger, 0, -f * (1 + cos(9 * t)) * 1.34 * (0.53 + 0.47 * sin(t * 1.27)))
    elif key == "G02":
        # A short greeting anchored at the wrist, the last turns of the lathe.
        wave = f * beat(t, 2.35, 2.26) * sin(5 * t)
        move(pic, oval(253, 149, 38, 47, 0.58), wave * (188 - Y) * 0.092, wave * (X - 246) * 0.09)
        wood = oval(191, 275, 31, 8, 0.75)
        glow(
            pic, wood * f * (1 - ease(t / 4)) * 0.32 * (0.5 + 0.5 * np.sin(Y * 1.17 + 19 * t - 2.3 * t * t))
        )
        lamp(pic, t, f, 110, 50, 112, 110, 0.21)
    else:
        finale(key, pic, t, f)


def finale(key, pic, t, f):
    if key == "E03":
        faces = oval(209, 100, 39, 48, 0.7) + oval(396, 115, 49, 45, 0.75)
        snow(pic, t, 0.95 * f, 1 - 0.92 * faces, 440, 0.91, 0.51)
        move(
            pic,
            oval(313, 48, 57, 100) * ease((Y + 20) / 100),
            f * (2 * sin(t * 1.7) + sin(t * 3)),
            f * cos(t * 2),
        )
    elif key == "F01":
        snow(pic, t, f, 1, 475, 3.4, -1.16)
        snow(pic, t, f * 0.54, 1, 142, 5.2, -1.46)
        for x in (153, 265):
            lamp(pic, t, f, x, 236, 72, 72, 0.47)
        lamp(pic, t, f, 546, 82, 90, 95, 0.45)
    elif key == "G01":
        snow(pic, t, 0.84 * f, 1, 390)
        lamp(pic, t, f, 112, 186, 85, 102, 0.38)
        steam(pic, t, f, 426, 291, 75, 174, 0.76, 25)
        steam(pic, t, f, 433, 285, 41, 140, 0.58, -16)
        steam(pic, t, f, 299, 163, 50, 151, 0.59, -26)
    elif key == "G03":
        # Taper the brush motion to zero just beyond the painted smile.
        finger = poly((116, 186, 158, 173, 263, 189, 348, 221, 345, 248, 281, 263, 143, 340, 108, 301), 9)
        m = sum(beat(t, s, 1.8) for s in (2, 6, 11, 15, 18.5)) * f
        move(
            pic,
            finger,
            m * (4 * sin(t * 2.25) + sin(t * 5.2)),
            m * (3 * cos(t * 2.25) + (X - 296) * 0.023 * sin(t * 3.8)),
        )
        snow(pic, t, f, poly((1, 0, 157, 0, 129, 111, 0, 157), 3), 650)
    elif key == "G04":
        m = f * sum(beat(t, s, 1.75) for s in (2, 6, 9, 12.8))
        hand = oval(247, 202, 62, 41, 0.61) * ease((Y - 161) / 18)
        move(
            pic,
            hand,
            m * (2.5 * sin(t * 2.8) + 0.7 * sin(t * 6)),
            m * (1.7 * cos(t * 4) + 0.04 * (X - 253) * cos(t * 2.8)),
        )
        star(pic, 308, 199, beat(t, 10, 0.4) * f * 0.64, 10)
        snow(pic, t, f, poly((0, 0, 154, 0, 153, 133, 9, 132), 2), 700)
    elif key == "H02":
        steam(pic, t, f, 562, 264, 70, 129, 0.68, 24)
        steam(pic, t, f, 476, 243, 50, 103, 0.54, 7)
        lamp(pic, t, f, 77, 98, 61, 77, 0.3)
        snow(pic, t, f * 0.73, 1 - oval(273, 67, 169, 90, 0.74), 260, 0.7)
    elif key == "H03":
        lamp(pic, t, f, 67, 41, 73, 92, 0.38)
        lamp(pic, t, f, 444, 281, 47, 50, 0.38)
        steam(pic, t, f, 105, 310, 22, 69, 0.6, -8)
        steam(pic, t, f, 519, 340, 95, 155, 0.64, 44)
        steam(pic, t, f, 582, 342, 76, 126, 0.56, -16)
        water = poly((464, 320, 515, 316, 616, 314, 545, 352, 482, 355), 4)
        glow(pic, water * f * 0.22 * ease(np.sin(Y * 0.94 + np.sin(X * 0.16 + t) + 3.1 * t)))
    else:
        closing(key, pic, t, f)


def closing(key, pic, t, f):
    if key != "J04":
        raise ValueError(key)
    snow(pic, t, f * 0.75, 1, 186, 0.81, -0.4)
    steam(pic, t, f, 535, 258, 76, 113, 0.7, 29)
    steam(pic, t, f, 482, 246, 56, 92, 0.63, 22)
    steam(pic, t, f, 284, 191, 35, 101, 0.75, -9)
    for x, y in [(38, 208), (208, 201), (561, 223)]:
        lamp(pic, t, f, x, y, 50, 47, 0.35)
    water = poly((308, 215, 344, 222, 417, 251, 510, 300, 342, 305, 277, 247), 3)
    a = Y * 0.57 + X * 0.048 + np.sin(X * 0.11 + t * 0.98) - t * 3.8
    move(pic, water, 0.82 * f * np.sin(a), 1.25 * f * np.cos(a))
    glow(pic, water * f * 0.33 * ease(np.sin(a * 1.19)), (185, 235, 255))


def output(key, crf=17):
    start = time.monotonic()
    name = IDS[key]
    src = cv.imread(str(ROOT / "images" / f"{name}.png"))
    length = round(min(30, CUTS[name]["longest_sec"]) * 30)
    if key == "F01":
        crf = max(crf, 20)
    tmp = WORK / f"moving_{name}.mp4"
    target = ROOT / "clips" / f"{name}.mp4"
    with av.open(str(tmp), "w", options={"movflags": "+faststart"}) as out:
        stream = out.add_stream("libx264", rate=30)
        stream.width, stream.height = 1920, 1080
        stream.pix_fmt = "yuv420p"
        stream.options = {"crf": str(crf), "preset": "veryfast", "g": "600", "threads": "3"}
        for i in range(length):
            t = i / 30
            f = ease((length - 1 - i) / 17)
            pic = src.copy()
            if f > 0:
                if key == "A01":
                    train(pic, t, f)
                else:
                    animate(key, pic, t, f)
            frame = av.VideoFrame.from_ndarray(pic, format="bgr24").reformat(format="yuv420p")
            frame.pts = i
            out.mux(stream.encode(frame))
        out.mux(stream.encode())
    size = tmp.stat().st_size
    if size > 10000000 and crf < 24:
        return output(key, crf + 2)
    if size > 10000000:
        raise ValueError(f"{name} exceeds 10 MB")
    with av.open(str(tmp)) as video:
        v = video.streams.video[0]
        assert (v.frames, v.width, v.height, v.average_rate, v.codec_context.name, len(video.streams)) == (
            length,
            1920,
            1080,
            30,
            "h264",
            1,
        )
        imgs = []
        for j, frame in enumerate(video.decode(v)):
            if j in (int(length * 0.16), int(length * 0.54), int(length * 0.84), length - 1):
                sample = frame.to_ndarray(format="bgr24")
                imgs.append(cv.resize(sample, (480, 270), interpolation=cv.INTER_AREA))
        assert j == length - 1
        mae = cv.absdiff(sample, src).mean()
        assert mae < 5, mae
        cv.imwrite(str(WORK / f"proof_{key}.jpg"), np.hstack(imgs), [cv.IMWRITE_JPEG_QUALITY, 95])
    tmp.replace(target)
    print(name, length, size, crf, round(mae, 2), round(time.monotonic() - start, 1), flush=True)


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    (ROOT / "clips").mkdir(exist_ok=True)
    default = [
        "A01",
        "A02",
        "A03",
        "A04",
        "A05",
        "A06",
        "B01",
        "B04",
        "B05",
        "D01",
        "D02",
        "E01",
        "E02",
        "E03",
        "E04",
        "E05",
        "F01",
        "F02",
        "F03b",
        "F04",
        "G01",
        "G02",
        "G03",
        "G04",
        "H02",
        "H03",
        "J04",
    ]
    for key in sys.argv[1:] or default:
        output(key)
