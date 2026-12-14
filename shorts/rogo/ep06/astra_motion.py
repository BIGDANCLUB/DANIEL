"""Render episode 6 plates with a fixed camera and no lettering.

Run without arguments for all 27 clips or pass IDs such as A01 G03.
Set ASTRA_REVIEW_DIR to save contact sheets at 0.5 s intervals plus the final frame.
"""

import json
import os
import sys
import time
from functools import lru_cache
from math import sin
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
HERE = Path(__file__).resolve().parent
ROOT = HERE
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


def glow(pic, m, color=(255, 255, 255)):
    # Paint light over the original pixels. Never displace the underlying picture.
    roi = bounds(m)
    if roi is None:
        return
    dst = pic[scale3(roi)]
    alpha = cv.resize(np.clip(m[roi], 0, 1).astype("f"), dst.shape[1::-1])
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
    # Only the noise texture moves. Clip computation to the plume's envelope.
    rows = slice(max(0, y - height - 2), min(360, y + 2))
    margin = int(width * 1.4 + abs(dx)) + 2
    box = rows, slice(max(0, x - margin), min(640, x + margin))
    v = (y - Y[box]) / height
    p = t * 1.75 - v * 4 + x * 0.2
    u = (X[box] - x - dx * v) / width - (0.18 * np.sin(p) + 0.13 * np.sin(p * 1.73)) * v
    q = 0.16 + np.clip(v, 0, 1) * 0.8
    a = ease(1 - abs(u) / q) * ease(v * 6) * ease((1 - v) * 1.7)
    n = cv.remap(
        vapour(),
        (u * 65 + x).astype("f"),
        (Y[box] * 1.2 + 39 * t).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    glow(pic[scale3(box)], a * ease((n - 0.17) * 1.65) * power * f, (249, 252, 255))


def lamp(pic, t, f, x, y, w, h, power=0.19):
    k = 0.48 + 0.22 * sin(1.72 * t + x) + 0.09 * sin(3.4 * t + y) + 0.17 * sin(0.81 * t)
    glow(pic, oval(x, y, w, h) * power * k * f, (114, 207, 255))


@lru_cache(1)
def train_layers():
    """Build the track and a ten-car consist once, at full resolution."""
    src = cv.imread(str(ROOT / "images/A01_snow_shinkansen.png"))
    strip = src[578:699]
    h, w = strip.shape[:2]
    y, x = np.indices((h, w), dtype="f")
    y += 578

    # Extend the unobstructed snow and rails to the right of the cab. Use
    # irregular snow texture so there are no repeated landmarks or moving poles.
    rng = np.random.default_rng(606)

    def grain(rows, cols):
        return cv.resize(rng.standard_normal((rows, cols), dtype="f"), (w, h), interpolation=cv.INTER_CUBIC)

    field = strip[:, 1818:1855].mean(axis=1).astype("f")
    profile = np.maximum(np.arange(h), 609 - 578)
    profile[: 609 - 578] = np.arange(609 - 578)[::-1] + 609 - 578
    field = field[profile]
    texture = grain(55, 44) * 5 + grain(100, 720) * 3 + grain(18, 14) * 6
    field = cv.remap(
        field[:, None],
        np.zeros_like(x),
        y - 578 + grain(9, 21) * ease((680 - y) / 15) * 1.65,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    field += texture[:, :, None]
    snowfield = src[761:882, ::-1].astype("f")
    # Keep the texture of the distant rice fields and the level running rail.
    blend = (0.75 * ease((681 - y) / 9) * ease((1840 - x) / 236))[:, :, None]
    field = field * (1 - blend) + snowfield * blend
    cover = ease((y - 579) / 5) * ease((699 - y) / 6) * ease((1842 - x) / 29)
    # Leave the distant village above the tapered nose intact.
    roof = np.interp(x, [0, 1590, 1640, 1710, 1770, 1820], [579, 579, 582, 610, 624, 635])
    cover *= ease((y - roof) / 4)
    cover *= 1 - ease((39 - x) / 19) * ease((y - 665) / 15)
    back = np.clip(strip + (field - strip) * cover[:, :, None], 0, 255).astype("uint8")

    # Reuse the clean car windows and remove the painted (stationary) spray
    # under the coupler. Mirror the far cab for the rear of the same train.
    cab = strip[:, 1056:1811].copy()
    cab[82:104, :165] = strip[82:104, 1250:1415]
    mask = np.zeros(cab.shape[:2], "uint8")
    outline = [
        (1056, 585),
        (1490, 585),
        (1554, 585),
        (1617, 587),
        (1640, 590),
        (1658, 596),
        (1687, 608),
        (1712, 619),
        (1769, 630),
        (1789, 635),
        (1801, 641),
        (1808, 648),
        (1810, 654),
        (1806, 663),
        (1800, 669),
        (1789, 673),
        (1778, 674),
        (1778, 680),
        (1699, 681),
        (1694, 684),
        (1607, 684),
        (1600, 680),
        (1056, 680),
    ]
    cv.fillPoly(mask, [np.int32(outline) - (1056, 578)], 255)
    car = np.dstack([cab, mask])
    half = car[:, :232]
    middle = np.hstack([half, half[:, ::-1]])
    body = np.hstack([car[:, ::-1], *([middle] * 8), car])
    # Short horizontal exposure on the moving layer only.
    body = cv.blur(body, (11, 1))
    alpha = cv.GaussianBlur(body[:, :, 3], (3, 3), 0.65).astype("f") / 255
    poles = np.ones((h, w), "f")
    for a, b in ((26, 39), (834, 848), (1859, 1873)):
        poles[:, a:b] = 0
        if a < 1000:
            # The rightmost mast has no green reflections or frozen snow spray.
            # Match its shaded and sunlit edges to the other two supports.
            clean = cv.resize(strip[:, 1859:1873], (b - a, h))
            back[:, a:b] = clean
    return back, body[:, :, :3].copy(), alpha, cv.GaussianBlur(poles, (5, 1), 0.75)


def train(pic, t):
    # Two full passes, 40 px per frame (1.60 seconds per screen width).
    # Neither cab nor the tail ever jumps or fades back to the source pose.
    back, body, alpha, poles = train_layers()
    strip = pic[578:699]
    strip[:] = back
    direction = 1 if t < 7 else -1
    distance = round(1200 * (t % 7 - 0.30))
    length = body.shape[1]
    left = distance - length if direction == 1 else 1920 - distance
    lo, hi = max(0, left), min(1920, left + length)
    if hi > lo:
        cut = np.s_[:, lo - left : hi - left]
        a = (alpha[cut] * poles[:, lo:hi])[:, :, None]
        dst = strip[:, lo:hi]
        dst[:] = np.rint(dst * (1 - a) + body[cut] * a)

    # Loose snow is carried a little way behind the rear cab.
    box = np.s_[208:236, 0:640]
    x, y = X[box], Y[box]
    depth = distance / 3 - (x if direction == 1 else 640 - x)
    trail = ease((depth - 24) / 140) * ease((length / 3 + 222 - depth) / 246)
    noise = cv.remap(
        vapour(),
        x * 1.37 - direction * t * 99,
        y * 5.1 + t * 19,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    powder = trail * ease(1 - abs(y - 226) / (8 + 10 * noise)) * ease((noise - 0.11) * 1.8)
    glow(pic[scale3(box)], powder * 0.89, (255, 250, 247))


@lru_cache(1)
def route():
    src = cv.imread(str(ROOT / "images/A04_plan_page.png"))[294:715, 1005:1250]
    b, g, r = cv.split(src.astype("f"))
    red = ((r - g > 62) & (r - b > 75)).astype("uint8")
    mask = np.zeros_like(red)
    cv.fillPoly(
        mask,
        [np.int32([(18, 405), (70, 417), (144, 190), (230, 151), (215, 8), (137, 8), (154, 124), (90, 158)])],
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
    cards = poly(
        (476, 164, 567, 139, 593, 183, 591, 191, 620, 191, 621, 255, 509, 250, 511, 218, 495, 219), 1
    )
    gleam(pic, cards * f, 615, 138, t + 1.2, 7.8, 0.24)
    steam(pic, t, f, 271, 26, 26, 42, 0.60, 9)


def animate(key, pic, t, f):
    if key == "A02":
        # The receipts and both hands stay perfectly still throughout the shock.
        snow(pic, t, f * 0.89, ease((X - 358) / 20), 415, 0.94)
        glass = oval(208, 68, 12, 9, 0.63) + oval(234, 67, 12, 9, 0.65)
        gleam(pic, glass * f, 244, 62, t + 0.74, 4.6, 0.44)
    elif key == "A03":
        closeup(pic, t, f)
    elif key == "A04":
        desk(pic, t, f)
    elif key == "A05":
        edge = 490 + 0.23 * np.maximum(Y - 130, 0)
        snow(pic, t, f * 0.9, ease((X - edge) / 14) + ease((27 - X) / 16), 460, 0.93, -0.3)
        star(pic, 332, 126, 0.62 * beat(t, 5.3, 0.48) * f, 9)
    elif key == "A06":
        snow(pic, t, f * 0.92, ease((X - 412 - 0.18 * Y) / 25), 420, 0.95, -0.4)
        star(pic, 291, 128, 0.64 * beat(t, 5, 0.45) * f, 9)
        glow(pic, oval(61, 171, 72, 93) * f * (0.08 + 0.07 * sin(t * 1.15)), (170, 224, 255))
    elif key == "B01":
        lenses = oval(219, 99, 14, 10) + oval(249, 92, 13, 10)
        gleam(pic, lenses * f, 263, 65, t + 1.4, 6.4, 0.45)
        daylight = oval(56, 47, 154, 96)
        glow(pic, daylight * f * (0.11 + 0.08 * sin(t * 1.42) + 0.02 * sin(t * 2.6)))
        gleam(pic, poly((0, 132, 101, 133, 95, 163, 0, 163), 2) * f, 100, 146, t + 1, 6.1, 0.24)
    elif key == "B04":
        steam(pic, t, f, 113, 288, 37, 87, 0.58, -9)
        steam(pic, t, f, 516, 246, 29, 67, 0.54, 8)
        glow(pic, oval(59, 64, 110, 94) * f * (0.09 + 0.08 * sin(t * 1.15)))
    elif key == "B05":
        steam(pic, t, f, 54, 253, 31, 86, 0.55, 6)
        steam(pic, t, f, 610, 282, 29, 71, 0.42, -9)
        lamp(pic, t, f, 432, 136, 57, 56, 0.31)
    elif key == "D01":
        # Station reflections follow the train, behind the queue.
        siding = poly((0, 40, 156, 90, 168, 113, 121, 117, 80, 96, 57, 116, 13, 140, 5, 229, 0, 229), 2)
        gleam(pic, siding * f, 126, 167, t + 0.37, 4.1, 0.35)
        gleam(pic, (oval(201, 96, 11, 8) + oval(225, 91, 10, 8)) * f, 244, 72, t + 1, 6.8, 0.48)
        glow(pic, oval(460, 44, 224, 83) * f * (0.09 + 0.08 * sin(1.2 * t)))
    elif key == "D02":
        panel = poly((33, 77, 100, 90, 128, 177, 66, 191), 1)
        m = sum(beat(t, s, 0.54) for s in [1.4, 3.5, 5.4, 8.7, 10.1, 11.7])
        glow(pic, panel * (0.09 + 0.30 * m) * f, (110, 137, 255))
        glow(pic, oval(106, 212, 10, 5) * m * 0.36 * f)
        gleam(pic, poly((170, 277, 192, 281, 194, 292, 174, 297), 2) * f, 265, 92, t, 5.4, 0.23)
    else:
        winter(key, pic, t, f)


@lru_cache(1)
def sweat():
    src = cv.imread(str(ROOT / "images/A03_receipt_closeup.png"))[510:642, 1092:1152]
    mask = cv.fillPoly(
        np.zeros(src.shape[:2], "uint8"),
        [np.int32([(25, 16), (33, 16), (44, 82), (44, 104), (36, 116), (24, 116), (16, 108), (13, 86)])],
        255,
    )
    skin = cv.inpaint(src, mask, 5, cv.INPAINT_NS)
    return skin, src.astype("f") - skin


def closeup(pic, t, f):
    # Transport only the painted droplet relative to the underlying skin.
    skin, delta = sweat()
    pic[510:642, 1092:1152] = skin
    s = 1 - (0.22 * ease(t / 0.9) + 0.78 * ease((t - 1) / 0.86))
    roi = pic[454:660, 1077:1152]
    drop = cv.warpAffine(delta, np.float32([[1, 0, 15 + 4 * s], [0, 1, 56 - 50 * s]]), roi.shape[1::-1])
    cv.add(roi, drop, roi, dtype=cv.CV_8U)
    gleam(
        pic, (oval(219, 141, 42, 26, 0.65) + oval(324, 132, 39, 25, 0.65)) * f, 319, 141, t + 0.13, 1.97, 0.34
    )


def winter(key, pic, t, f):
    if key in ("E01", "E02"):
        if key == "E01":
            window = poly((395, 0, 639, 0, 639, 222, 452, 207, 432, 154, 408, 139, 404, 103, 395, 61), 2)
        else:
            window = poly(
                (
                    351,
                    0,
                    639,
                    0,
                    639,
                    238,
                    441,
                    213,
                    451,
                    151,
                    444,
                    125,
                    446,
                    106,
                    430,
                    88,
                    378,
                    87,
                    366,
                    98,
                    365,
                    65,
                    351,
                    47,
                ),
                2,
            )
            star(pic, 428, 103, beat(t, 7, 0.36) * f, 12)
            star(pic, 428, 103, beat(t, 14, 0.36) * f, 12)
        # Moving shadows and reflections stay inside the train window.
        r = (X + 323 * t + Y * 0.20) % 767
        glow(
            pic,
            window
            * f
            * (
                0.025
                + 0.25 * ease(1 - abs(r - 210) / 68)
                + 0.12 * ease(1 - abs(r - 307) / 22)
                + 0.09 * ease(1 - abs(r - 590) / 113)
            ),
        )
        snow(pic, t, 0.77 * f, window, 590, 0.65, -8.4)
    elif key == "E05":
        window = poly(
            (1, 1, 263, 1, 263, 136, 229, 132, 223, 82, 177, 70, 151, 115, 105, 154, 99, 221, 0, 229), 1
        )
        panes = ease((abs(X - 72) - 9) / 3) * ease((abs(Y - 159) - 5) / 3)
        snow(pic, t, f, window * panes, 845, 0.9, 0.23)
        steam(pic, t, f, 196, 156, 19, 32, 0.50, -15)
        steam(pic, t, f, 47, 285, 25, 67, 0.52, 8)
        lamp(pic, t, f, 326, 179, 68, 72, 0.35)
        lamp(pic, t, f, 37, 135, 35, 55, 0.3)
    else:
        town(key, pic, t, f)


def town(key, pic, t, f):
    if key == "E04":
        snow(
            pic,
            t,
            0.80 * f,
            1 - 0.94 * (oval(201, 100, 52, 58, 0.76) + oval(426, 95, 38, 43, 0.7)),
            330,
            0.96,
            -0.48,
        )
        star(pic, 227, 156, beat(t, 2.2, 0.35) * f, 11)
        lamp(pic, t, f, 55, 69, 55, 74, 0.23)
    elif key == "F02":
        panel = poly((42, 0, 164, 52, 165, 113, 42, 59), 1.2)
        glow(pic, panel * f * (0.075 + 0.21 * beat(t % 2.35, 1.13, 0.78)), (130, 129, 255))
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
        for x in (19, 185, 265, 332):
            window = window * ease((abs(X - x) - 4) / 2)
        snow(pic, t, f, window, 920, 0.91, -0.31)
        for x, y in [(223, 227), (311, 273), (445, 280)]:
            steam(pic, t, f, x, y, 29, 77, 0.76, -13)
        lamp(pic, t, f, 56, 160, 74, 69, 0.33)
    elif key == "F04":
        steam(pic, t, f, 472, 268, 36, 96, 0.76, 15)
        steam(pic, t, f, 536, 305, 26, 69, 0.47, -9)
        lamp(pic, t, f, 323, 142, 60, 95, 0.34)
    elif key == "G02":
        panes = poly((42, 73, 92, 88, 92, 163, 74, 185, 42, 182), 1)
        doorway = poly((463, 106, 514, 110, 495, 140, 489, 177, 488, 248, 478, 259, 473, 195, 458, 149), 1)
        snow(pic, t, 0.94 * f, panes + doorway, 950, 0.94, -0.43)
        wood = oval(191, 275, 31, 8, 0.75)
        glow(pic, wood * f * (1 - ease(t / 4)) * 0.32 * (0.5 + 0.5 * np.sin(Y * 1.17 + 19 * t - 2.3 * t * t)))
        lamp(pic, t, f, 110, 50, 112, 110, 0.21)
    else:
        finale(key, pic, t, f)


def finale(key, pic, t, f):
    if key == "E03":
        faces = oval(209, 100, 39, 48, 0.7) + oval(396, 115, 49, 45, 0.75)
        snow(pic, t, 0.89 * f, 1 - 0.92 * faces, 402, 1.02, 0.42)
    elif key == "F01":
        snow(pic, t, f, 1, 456, 3.65, -1.03)
        snow(pic, t, f * 0.54, 1, 135, 5.15, -1.24)
        for x in (153, 265):
            lamp(pic, t, f, x, 236, 72, 72, 0.47)
        lamp(pic, t, f, 546, 82, 90, 95, 0.45)
    elif key == "G01":
        snow(pic, t, 0.82 * f, 1, 364, 0.91, -0.2)
        lamp(pic, t, f, 112, 186, 85, 102, 0.38)
        steam(pic, t, f, 426, 291, 75, 174, 0.76, 25)
        steam(pic, t, f, 433, 285, 41, 140, 0.58, -16)
        steam(pic, t, f, 299, 163, 50, 151, 0.59, -26)
    elif key == "G03":
        panes = poly((0, 0, 128, 0, 111, 88, 54, 101, 0, 146), 2)
        snow(pic, t, 0.94 * f, panes, 920, 0.97, -0.35)
        glow(pic, oval(460, 138, 126, 119) * f * (0.085 + 0.08 * sin(1.16 * t)), (186, 226, 255))
        star(pic, 394, 201, 0.46 * beat(t, 6.4, 0.56) * f, 8)
    elif key == "G04":
        star(pic, 306, 198, beat(t, 9.8, 0.48) * f * 0.51, 8)
        panes = poly((0, 0, 155, 0, 154, 126, 82, 129, 68, 151, 0, 151), 1)
        snow(pic, t, 0.94 * f, panes, 785, 0.96, -0.35)
        gleam(pic, (oval(425, 88, 13, 10) + oval(455, 102, 12, 9)) * f, 471, 75, t + 1.2, 7.3, 0.4)
    elif key == "H02":
        steam(pic, t, f, 562, 264, 70, 129, 0.68, 24)
        steam(pic, t, f, 476, 243, 50, 103, 0.54, 7)
        lamp(pic, t, f, 77, 98, 61, 77, 0.3)
        snow(pic, t, f * 0.73, 1 - oval(273, 67, 169, 90, 0.74), 262, 0.9)
    elif key == "H03":
        lamp(pic, t, f, 67, 41, 73, 92, 0.38)
        lamp(pic, t, f, 445, 280, 47, 50, 0.38)
        steam(pic, t, f, 105, 310, 22, 69, 0.6, -8)
        steam(pic, t, f, 519, 340, 95, 155, 0.64, 44)
        steam(pic, t, f, 582, 342, 76, 126, 0.56, -16)
        water = poly((464, 320, 515, 316, 616, 314, 545, 352, 482, 355), 4)
        glow(
            pic,
            water
            * f
            * 0.24
            * ease(np.sin(Y * 0.94 + np.sin(X * 0.16 + t) + 2.69 * t + 0.85 * np.sin(Y * 0.48 - 2.2 * t))),
        )
    else:
        closing(key, pic, t, f)


def closing(key, pic, t, f):
    if key != "J04":
        raise ValueError(key)
    snow(pic, t, f * 0.73, 1, 174, 0.9, -0.29)
    steam(pic, t, f, 535, 258, 76, 113, 0.7, 29)
    steam(pic, t, f, 482, 246, 56, 92, 0.63, 22)
    steam(pic, t, f, 284, 191, 35, 101, 0.75, -9)
    for x, y in [(38, 208), (208, 201), (561, 223)]:
        lamp(pic, t, f, x, y, 50, 47, 0.35)
    water = poly((308, 215, 344, 222, 417, 251, 510, 300, 342, 305, 277, 247), 3)
    a = Y * 0.57 + X * 0.048 + np.sin(X * 0.11 + t * 0.98) - t * 3.8
    glow(pic, water * f * 0.33 * ease(np.sin(a * 1.19)), (185, 235, 255))


def output(key):
    # Keep the previous clip until the complete new one has passed validation.
    # A failed encode never leaves a working movie on disk.
    with TemporaryDirectory(dir=ROOT / "clips") as tmpdir:
        encode(key, Path(tmpdir) / "plate.mp4")


def encode(key, tmp, crf=17):
    start = time.monotonic()
    name = IDS[key]
    src = cv.imread(str(ROOT / "images" / f"{name}.png"))
    length = round(min(30, CUTS[name]["longest_sec"]) * 30)
    crf = max(crf, {"F01": 20, "E03": 18, "E05": 19, "J04": 19}.get(key, 17))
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
            if key == "A01":
                train(pic, t)
            elif f > 0:
                animate(key, pic, t, f)
            frame = av.VideoFrame.from_ndarray(pic, format="bgr24").reformat(format="yuv420p")
            frame.pts = i
            out.mux(stream.encode(frame))
        out.mux(stream.encode())
    size = tmp.stat().st_size
    if size > 10000000 and crf < 24:
        tmp.unlink()
        return encode(key, tmp, crf + 2)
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
        review = os.getenv("ASTRA_REVIEW_DIR")
        samples = []
        for j, frame in enumerate(video.decode(v)):
            if j == length - 1 or (review and j % 15 == 0):
                sample = frame.to_ndarray(format="bgr24")
                if review:
                    samples.append(cv.resize(sample, (192, 108), interpolation=cv.INTER_AREA))
        assert j == length - 1
        if key == "A01":
            # After both passes the track should be clear, with no ghost train.
            src[578:699] = train_layers()[0]
        mae = cv.absdiff(sample, src).mean()
        assert mae < 5, mae
        if review:
            while len(samples) % 6:
                samples.append(np.zeros_like(samples[0]))
            sheet = np.vstack([np.hstack(samples[i : i + 6]) for i in range(0, len(samples), 6)])
            Path(review).mkdir(parents=True, exist_ok=True)
            proof = Path(review) / f"{key}.jpg"
            if not cv.imwrite(str(proof), sheet, [cv.IMWRITE_JPEG_QUALITY, 94]):
                raise OSError(f"Could not save {proof}")
    tmp.replace(target)
    print(name, length, size, crf, round(mae, 2), round(time.monotonic() - start, 1), flush=True)


if __name__ == "__main__":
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
