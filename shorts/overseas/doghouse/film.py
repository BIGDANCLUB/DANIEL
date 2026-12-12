"""Parametric shots for DH-001. Frame zero is the start of Orus.wav.
python film.py --width 540 --fps 15 [--from S --to S] [--compose]
"""

import argparse, json, os, random, time
from pathlib import Path
from functools import lru_cache
from math import pi, sin, cos, ceil
from copy import copy
import numpy as np
from PIL import Image
from acting import blocking, ease, between, mix
from look import HERE, WORK as LOOK, Scene, Camera, vec, rx, ry, rz
from house import House, build
from dog import dog
from yard import yard, bowl, flower
from render import weather
from script import LINES

WORK = LOOK.parent
OUT = WORK / "out"
OUT.mkdir(exist_ok=True)
TIMING = json.loads((HERE / "timing.json").read_text())
DURATION = TIMING["duration"]
P = vec(0, -1.29, 0)
# Seconds on the director's track. Re-time the movement between lines on a retake.
ANCHORS = [
    0.05,
    3.62,
    8.2,
    11.86,
    16.28,
    20.78,
    28.01,
    33.14,
    38.1,
    40.14,
    44.95,
    49.99,
    56.92,
    61.78,
    66.45,
    70.7,
    75.66,
    82.68,
    87.04,
    90.33,
    94.6,
    98.67,
    104.24,
    108.67,
    113.16,
    117.17,
    123.68,
    128.39,
    132.87,
    138.93,
    145.09,
    151.25,
    158.3,
    162.8,
    166.2,
]
STARTS = [l["start"] for l in TIMING["lines"]] + [DURATION]
PICTURE = [l.get("cue", l["start"]) for l in TIMING["lines"]] + [DURATION]
assert [l["scene"] for l in LINES] == [l["scene"] for l in TIMING["lines"]]


def cue(sec):
    return float(np.interp(sec, [0] + PICTURE, [0] + ANCHORS))


# Focus, azimuth, elevation, field width. Angles in degrees to simplify shot edits.
# The optical centre sits below the aim point, reserving the lower caption band.
def key(t, x, y, z, az, el, width, cy=808, relative=True):
    return [t, x, y + (P[1] if relative else 0), z, az, el, width, cy]


def porch(t, *a):
    return key(t, *a, relative=False)


SHOTS = np.array(
    [
        porch(0, -1.6, 1.12, 0.31, -40, 14, 1.31),
        porch(2.05, -1.76, 1.88, 0.32, -23, 6, 1.43),
        porch(4.62, -2.035, 1.81, 0.298, 9, 14, 1.23),
        porch(6.86, -2.07, 1.73, 0.332, 1, 10, 0.912, 786),
        porch(9.32, -2.05, 1.65, 0.239, -12, 23, 0.99),
        porch(11.38, -2.06, 1.72, 0.263, -17, 16, 1.3),
        porch(12.26, -1.23, 0.77, 0.413, -8, 13, 3.68, 752),
        key(12.98, 0, 0.18, 0.388, -17, 20, 2.7),
        key(15.94, 0, 0.26, 0.453, 10, 15, 2.22),
        key(17.78, 0.291, 0.06, 0.144, 8, 9, 1.15),
        key(21.2, 0.267, 0, 0.11, 2, 8, 1.015),
        key(24.5, 0.3, 0, 0.098, -2, 7, 0.929, 867),
        key(26.91, 0.307, 0.012, 0.114, -5, 8, 1.06, 866),
        key(28.67, -0.02, 0.397, 0.489, -51, 19, 2.59),
        key(30.26, -0.08, 0.465, 0.512, -63, 20, 2.85),
        key(32.41, -0.08, 0.27, 0.454, -37, 15, 2.55),
        key(34.52, -0.08, 0.34, 0.536, -46, 15, 2.52),
        key(37.54, 0, 0.211, 0.471, -17, 14, 2.29),
        key(39.09, 0, 0.144, 0.34, 7, 31, 2.16),
        key(40.94, 0, 0.549, 0.263, 8, 60, 1.91),
        key(42.5, 0, 0.571, 0.23, 0, 84, 1.78),
        key(45.25, 0, 0.55, 0.274, -8, 58, 1.97),
        key(48.67, 0.015, 0.52, 0.289, -14, 48, 2.20),
        key(51.97, 0, 0.285, 0.31, -8, 58, 2.66, 753),
        key(54.52, 0, 0.117, 0.28, 4, 54, 2.43, 739),
        key(58.72, 0, 0.116, 0.316, 10, 48, 2.41, 749),
        key(61.12, 0, 0.13, 0.35, 6, 43, 2.27, 752),
        key(62.94, 0, -0.174, 0.269, -12, 27, 1.68),
        key(64.52, 0, -0.042, 0.284, -16, 15, 1.55),
        key(65.61, 0, 0.025, 0.355, -12, 13, 1.33),
        key(67.47, 0, 0.036, 0.406, -8, 11, 1.157),
        key(69.74, 0, 0, 0.39, 4, 9, 0.952, 845),
        key(72.6, 0, 0, 0.405, 9, 12, 1.13),
        key(75.31, 0, 0.08, 0.435, 3, 24, 1.79),
        key(77.65, 0, 0.41, 0.284, 0, 90, 2.08, 751),
        key(85.32, 0, 0.41, 0.284, 0, 90, 2.08, 751),
        key(87.64, 0.01, 0.035, 0.284, 0, 90, 2.36, 688),
        key(89.5, 0.032, 0.212, 0.284, 0, 90, 2.16, 710),
        key(91.37, 0.039, 0.449, 0.284, 0, 90, 1.966, 791),
        key(94.59, 0, 0.562, 0.28, 0, 90, 1.864, 829),
        key(99.83, 0, 0.498, 0.27, 0, 90, 1.97, 832),
        key(103.63, 0, 0.544, 0.28, 0, 83, 1.965, 817),
        key(105.38, 0.316, -0.131, 0.431, 31, 22, 1.68, 737),
        key(106.46, 0.373, -0.239, 0.389, 67, 11, 1.232, 785),
        key(107.72, 0.354, -0.052, 0.418, 20, 18, 1.431, 794),
        key(108.95, 0.147, 0.145, 0.418, -5, 22, 2.029),
        key(110.5, 0, 0.345, 0.314, -6, 53, 2.21, 732),
        key(112.78, 0, 0.369, 0.361, 13, 46, 2.23, 747),
        key(115.32, 0, 0.381, 0.399, 18, 49, 2.27, 741),
        key(117.22, 0, 0.326, 0.403, 5, 44, 2.21, 733),
        key(119.55, -0.191, 1.029, 0.57, 1, 33, 1.49),
        key(121.3, -0.266, 1.173, 0.644, -6, 23, 0.84, 856),
        key(123.69, -0.254, 1.1, 0.596, -14, 35, 1.375),
        key(125.64, 0, 0.417, 0.461, 17, 33, 2.55),
        key(127.11, 0.03, 0.457, 0.575, 24, 31, 2.77),
        key(128.73, -0.025, 0.54, 0.794, 29, 41, 2.86),
        key(130.1, -0.093, 0.521, 0.724, 31, 43, 2.69, 737),
        key(132.28, 0, 0.406, 0.675, 15, 55, 2.73, 742),
        key(133.9, 0.108, -0.368, 0.236, 8, 24, 1.44),
        key(136.71, 0.078, -0.401, 0.222, 18, 22, 1.358),
        key(138.95, 0.158, -0.42, 0.217, 4, 28, 1.527),
        key(141.35, 0.226, -0.321, 0.159, -3, 44, 1.638),
        key(143.86, 0.071, -0.434, 0.187, 10, 20, 1.253),
        key(145.73, 0.18, 0.123, 0.43, -9, 17, 2.51),
        key(147.58, 0.778, 0.08, 0.505, -12, 19, 2.835),
        key(150.42, 0.703, 0.118, 0.468, -16, 14, 2.939),
        key(151.02, 0.647, 0.104, 0.475, -12, 20, 3.07),
        porch(151.66, 0.126, 0.321, 0.764, -10, 18, 4.94, 741),
        porch(152.74, -0.412, 2.32, 1.224, -11, 20, 1.823),
        porch(154.48, -0.441, 2.973, 1.222, 4, 18, 1.531),
        porch(156.42, -0.474, 3.697, 1.251, 3, 12, 1.367),
        porch(157.34, -0.443, 3.651, 1.256, 1, 15, 1.68),
        porch(158.07, -0.288, 1.26, 0.856, 3, 22, 4.69, 731),
        key(158.87, 0, 0.523, 0.35, 0, 82, 1.963),
        key(161.79, 0, 0.48, 0.27, 0, 90, 1.85),
        key(162.53, 0, 0.462, 0.249, 0, 83, 2.077),
        porch(163.13, -0.863, 0.144, 0.563, -13, 21, 4.27, 778),
        porch(163.96, -1.624, 1.094, 0.299, -22, 14, 1.48),
        porch(166.2, -1.6, 1.12, 0.31, -40, 14, 1.31),
    ]
)


def camera(t):
    # Monotone cubic Hermite avoids drift in the stationary overhead shot.
    times = SHOTS[:, 0]
    i = max(0, min(len(times) - 2, np.searchsorted(times, t) - 1))
    h = times[i + 1] - times[i]
    u = (t - times[i]) / h
    v = SHOTS[:, 1:]
    delta = np.diff(v, axis=0) / np.diff(times)[:, None]
    slope = np.zeros_like(v)
    a, b = delta[:-1], delta[1:]
    slope[1:-1] = np.where(
        a * b > 0, 2 * a * b / np.where(abs(a + b) > 1e-9, a + b, 1), 0
    )
    x, y, z, az, el, w, cy = mix(v[i], v[i + 1], u * u * (3 - 2 * u)) + h * u * (
        1 - u
    ) * ((1 - u) * slope[i] - u * slope[i + 1])
    # Finish pulling out of the floor detail before the orbit reaches the eave.
    early = ease(t, 26.88, 27.99) - ease(t, 27.99, 29.27)
    w += 0.48 * early + 0.11 * between(t, 31.2, 37.74, 1.46)
    x -= 0.12 * early
    # Hold an orthographic plan. The front wall is at y=1093 and ramp toe at 1334.
    plan = max(between(t, 75.48, 105.38, 1.97), between(t, 158.07, 163.13, 0.85))
    x, y, z, az, el, w, cy = mix(
        np.array([x, y, z, az, el, w, cy]),
        np.array([0, P[1] + 0.60, 0.28, 0, 90, 1.798, 732]),
        plan,
    )
    cy -= 92 * between(t, 39.11, 48.88, 1.84)
    cy -= 61 * between(t, 66.55, 73.72, 2.2)
    y -= 0.20 * between(t, 132.34, 146.0, 1.55)
    az, el = np.deg2rad([az, el])
    R = rz(az) @ rx(-el)
    cam = Camera(vec(x, y, z), -R[:, 1], w)
    cam.B = np.array([R[:, 0], -R[:, 2], -R[:, 1]])
    cam.o += cam.B[1] * (960 - cy) * w / 1080
    return cam


def kennel(t):
    p = P + vec(0.986 * between(t, 145.95, 157.84, 1.51), 0, 0)

    def exposed(a, b):
        return between(t, a, b, 0.78)

    reveal = max(
        exposed(37.65, 62.05),
        exposed(75, 105.92),
        exposed(109.18, 125.96),
        between(t, 158.10, 163.06, 0.38),
    )
    cut = max(
        between(t, 37.91, 62.03),
        between(t, 75.41, 105.23),
        between(t, 109.33, 125.59),
        between(t, 128.42, 133.54),
    )
    entry = 0.403 * ease(t, 87.72, 88.37)
    ins = ease(t, 109.93, 111.86)
    straw = (
        0.045
        * ease(t, 57.58, 58.81)
        * (1 - between(t, 109.31, 116.78, 0.49))
        * (1 - between(t, 130.32, 132.43, 0.8))
    )
    lip = 0.045 * ease(t, 63.72, 64.54) + 0.016 * (
        between(t, 65.84, 75.65, 0.27)
        + between(t, 89.46, 94.43, 0.34)
        + between(t, 104.85, 109.34, 0.34)
    )
    flap = between(t, 105.12, 148.47, 0.56)
    opened = 1.06 * between(t, 126.94, 133.66, 1.29)
    height = 0.805 * ease(t, 13.25, 14.77)
    # Grow wall boards in order, then cap the wall with the lid.
    c = House(
        lift=0.079 * ease(t, 20.93, 21.91),
        height=max(0.006, height),
        pitch=0.112 * ease(t, 28.31, 29.48),
        eave=0.018 + 0.145 * ease(t, 32.98, 33.97),
        entry=entry,
        sill=lip,
        divider=0.564 * ease(t, 94.68, 95.96),
        flap=(0.0, 0.0) if flap > 0.035 else None,
        flap_length=flap,
        lining=0.023 * ins,
        finish=1 - between(t, 109.45, 114.87, 0.84),
        vent=t >= 120.25,
        roof=None if t < 15.18 or reveal >= 0.999 else opened,
        straw=straw,
        cut=1 - 0.876 * cut,
        ramp=t >= 27.76,
        section=reveal > 0.04 or cut > 0.1,
        stay=125.8 <= t < 158.10 or t >= 163.06,
        reveal=1.99 * (reveal + 1 - ease(t, 15.18, 16.02)),
        straw_age=1 if 125.8 < t < 131.42 else 0,
    )
    if 158.10 < t < 163.06:
        # With the camera directly overhead, a vertical lift would hide the plan.
        c.slide = 1.31 * c.reveal
        c.reveal = 0
    if c.divider < 0.083:
        c.divider = 0
    return c, p


def season(t):
    if 3.53 <= t < 12.33:
        return "rain"
    if 55.56 <= t < 70.86 or 76.32 <= t < 145.18 or 157.98 <= t < 163:
        return "snow"
    if 70.86 <= t < 76.32 or 151.52 <= t < 157.98:
        return "winter"
    if 145.18 <= t < 151.52:
        return "summer"
    return "day"


@lru_cache(12)
def background(name, close, indoors, right):
    sc = Scene(name)
    yard(sc, close=close, indoors=indoors, right=right)
    # Scattered tufts and an arc of flagstones extend below the caption.
    snowy = name in ("snow", "winter")
    rng = random.Random(953)
    for j in range(7):
        x = 1.34 - j * 0.35
        y = -2.37 - j * 0.218
        sc.oval(
            (x, y, 0.002),
            (0.213, 0.136, 0.015),
            sc.mat(
                "b7cbe2" if snowy else "f5d3a6",
                "91accd" if snowy else "bb8970",
                0.35,
                63,
            ),
            rz(-0.29),
            n=12,
        )
        if snowy:
            sc.oval(
                (x + 0.018, y, 0.01),
                (0.194, 0.112, 0.014),
                sc.mat("f9fdff", "d0e1ff", 0.22, 63),
                rz(-0.29),
                n=14,
            )
    for j in range(162):
        x, y = rng.uniform(-2.4, 2.5), rng.uniform(-4.91, -1.97)
        if snowy:
            sc.oval(
                (x, y, 0),
                (0.073, 0.018, 0.002),
                sc.mat(rng.choice(["e2ecfb", "d8e6f9"]), "a5bde5", 0, cast=False),
                rz(0.42),
                n=8,
            )
        if abs(x) < 0.61 or j % 3:
            continue
        green = sc.mat("518e80" if snowy else "549848", "3d766d", 0.20, 57)
        for k in [-1, 0, 1]:
            sc.oval(
                (x + k * 0.036, y, 0.031),
                (0.017, 0.022, 0.081),
                green,
                ry(k * 0.68),
                n=8,
            )
        if j % 2 and not snowy:
            flower(sc, vec(x, y, 0.098), 0.052, sc.mat("ffd368", "fe9640", 0.24))
    sc.verts = [np.concatenate(sc.verts)]
    sc.faces = [np.concatenate(sc.faces)]
    return sc


def garden(t, name):
    src = background(
        name,
        t < 12.67 or t > 163.26 or 27.11 < t < 37.55,
        151.5 < t < 158.24,
        105.19 < t < 108.62,
    )
    sc = copy(src)
    for attr in ["verts", "faces", "materials", "_paint_ids", "origin", "transform"]:
        setattr(sc, attr, getattr(src, attr).copy())
    return sc


BOWL = vec(0.324, -1.925, 0)
TUBE = np.array(
    [
        BOWL + [0.104, 0.04, 0.016],
        BOWL + [0.182, 0.07, 0.018],
        BOWL + [0.315, 0.104, 0.019],
        BOWL + [0.455, 0.147, 0.021],
        BOWL + [0.526, 0.201, 0.024],
        BOWL + [0.533, 0.368, 0.026],
        BOWL + [0.552, 0.985, 0.027],
    ]
)


def water(sc, t):
    if t < 133.12 or t > 151.49:
        return
    rise = ease(t, 133.12, 134.04)
    scale = 1.13 * rise
    if scale < 0.01:
        return
    bowl(sc, BOWL, scale)
    if t < 145.43:
        sc.oval(BOWL + [0, 0, 0.042], (0.009, 0.139, 0.009), sc.mat("fcbc35", lit=1))
        sc.box(
            BOWL + [0, -0.128, 0.039],
            (0.052, 0.013, 0.024),
            sc.mat("28334d", "1c2541", 0.5),
        )
        sc.oval(
            BOWL + [0, -0.137, 0.039], (0.014, 0.004, 0.007), sc.mat("ffca4f", lit=1)
        )
        sc.line(TUBE, 0.007, sc.mat("2b2533", width=0.48))
        u = ease(t, 138.89, 140.68)
        if u > 0.001:
            p = sc.mat("f39f33", "ad5a37", 0.65, group=80)
            for i, (a, b) in enumerate(zip(TUBE, TUBE[1:])):
                k = min(1, u * 6 - i)
                if k <= 0:
                    break
                sc.cylinder(a, mix(a, b, k), 0.018, p)
                sc.oval(a, (0.022, 0.022, 0.022), p)
                for j in range(1, int(np.linalg.norm(a - b) * k / 0.035)):
                    v = (b - a) / np.linalg.norm(b - a)
                    q = a + v * j * 0.035
                    sc.cylinder(q, q + v * 0.006, 0.019, sc.mat("753f3a", width=0.21))
    if 142.95 < t < 145 or t > 150:
        for j in range(2):
            a = np.arange(33) * pi / 16
            r = 0.092 * ((3 * t + j * 0.5) % 1)
            sc.line(
                BOWL + np.stack([r * np.cos(a), r * np.sin(a), a * 0 + 0.088], 1),
                0.0018,
                sc.mat("ffffff", width=0, lit=1),
            )


def props(sc, t, c, p, head):
    if 5.3 < t < 11.9 and head is not None:
        blue = sc.mat("8be2ff", "629ad5", 0.43, lit=0.57)
        hand = head + [0, -0.108, 0.065]
        for j in range(3):
            u = (t - 5.97 - j * 1.72) / 0.86
            if 0 < u < 1:
                q = hand + [0, 0, (0.681 - hand[2]) * (1 - u * u)]
                sc.oval(q, (0.017, 0.017, 0.029), blue)
            if 1 <= u < 1.45:
                k = (u - 1) * 2.22
                for sign in [-1, 1]:
                    for a in [0.13, 0.23, 0.30]:
                        sc.oval(
                            hand
                            + [
                                sign * a * k,
                                -0.071 * k,
                                0.076 * sin(pi * k) - 0.145 * k * k,
                            ],
                            (0.011, 0.009, 0.015),
                            blue,
                        )
        mud = sc.mat("995333", "623237", 0.25, lit=0.5)
        for side in (-1, 1):
            for k in range(4):
                sc.oval(
                    (-2.078 + side * (0.078 + 0.021 * k), 1.636 + 0.014 * k, 0.021),
                    (0.023, 0.017, 0.013 + 0.009 * (k % 2)),
                    mud,
                    n=10,
                )
    if 16.32 < t < 27.2:
        k = between(t, 16.32, 27.2, 0.84)
        sc.oval(
            p + [0.19, -0.035, -0.001],
            (0.388 * k, 0.128 * k, 0.004),
            sc.mat("7ac3da", "4499bf", 0.28),
            n=36,
        )
    if 29.14 < t < 37.48:
        for i in range(22):
            a = (t * 1.15 + i * 0.357) % 1
            y = -0.015 + 1.62 * a
            q = p + vec(
                -0.76 + (i * 0.317) % 1.5,
                y,
                c.top + 0.096 - y * c.pitch - 6 * max(0, y - 1.263) ** 2,
            )
            sc.oval(
                q,
                (0.018, 0.084, 0.012),
                sc.mat("90e3ff", "4294b8", 0.23, lit=0.52),
                rx(-0.13 - 1.31 * ease(y, 1.25, 1.33)),
                n=8,
            )
    if 51.28 < t < 57.86:
        k = between(t, 51.28, 57.86, 0.65)
        if k < 0.001:
            return
        ice = ease(t, 55.4, 56.26)
        tint = mix(vec(227, 100, 102), vec(119, 197, 243), ease(t, 53.18, 54.66))
        cloth = sc.mat(bytes(tint.astype("uint8")).hex(), "7b5569", 0.47, 76)
        for j in range(3):
            sc.box(
                p + [0, 0.643, c.floor + (0.025 + j * 0.044) * k],
                (1.032 * k, 0.78 * k, 0.047 * k),
                cloth,
            )
        for j in range(-2, 3):
            sc.box(
                p + [0.191 * j * k, 0.643, c.floor + 0.138 * k],
                (0.033 * k, 0.777 * k, 0.004),
                sc.mat("ffecd0", width=0),
            )
        for j in range(11):
            q = p + [
                0.36 * sin(j * 2.4) * k,
                0.643 + 0.308 * cos(j * 1.3) * k,
                c.floor + 0.144 * k,
            ]
            u = ease(t, 52.95 + 0.13 * j, 53.5 + 0.13 * j)
            if u > 0:
                sc.oval(
                    q,
                    (0.085 * u * k, 0.06 * u * k, 0.013),
                    sc.mat("ddf8ff" if ice > 0.5 else "4485b7", width=0.1),
                    n=12,
                )
    if 62 < t < 66.3:
        for j in range(35):
            k = ease(t, 62 + 0.017 * j, 62.8 + 0.021 * j)
            sc.box(
                p
                + [
                    0.142 * cos(j * 17) + k * 0.12 * cos(j),
                    -0.03 - k * (0.09 + 0.29 * (j % 8) / 7),
                    0.182 * (1 - k) + 0.104 * sin(pi * k) + 0.006,
                ],
                (0.121, 0.012, 0.005),
                sc.mat("f8d774", "b18342", 0.31),
                rz(j),
            )
    if 130.3 < t < 131.76:
        # Old straw clears vertically through the open top.
        for i in range(75):
            k = ease(t, 130.31 + i * 0.008, 131.1 + i * 0.008)
            if 0.01 < k < 0.99:
                sc.box(
                    p
                    + [
                        0.47 * cos(i) - 1.7 * k * k,
                        0.456 + 0.327 * sin(i),
                        0.194 + 2.26 * k,
                    ],
                    (0.112, 0.011, 0.005),
                    sc.mat("d4af5a", width=0.24),
                    rz(11 * k + i) @ rx(k * 5),
                )
    water(sc, t)


def flap_angles(c, v, t):
    # Each half swings independently. Points beyond the lower edge are
    # excluded from the contact envelope. Allow a damped return at the hem.
    rel = v - vec(c.entry, 0.01, c.floor + c.sill + c.doorway)
    x, y, z = rel.T
    out = []
    for side in [-1, 1]:
        mask = (
            (x * side >= -0.004)
            & (x * side < c.opening / 2)
            & (y > -0.009)
            & (z < 0)
            & (y * y + z * z < (0.62 + 0.007) ** 2)
        )
        angle = (
            np.arctan2(y[mask], -z[mask])
            + np.arcsin(0.012 / np.maximum(0.013, np.hypot(y[mask], z[mask])))
        ).max(initial=0)
        out.append(max(angle, 1.536 * between(t, 107.03, 108.97, 0.61)))
    return tuple(out)


def stage(t, w=540, name=None, inspect=False):
    name = name or season(t)
    sc = Scene(name) if inspect else garden(t, name)
    c, p = kennel(t)
    rig = blocking(t, c, p)
    head = None
    verts = None
    if rig:
        r, pos, yaw, support = rig
        # Plant the skin against the actual top of the sill, also during swing.
        if c.sill and support and c.floor + c.sill > c.bed:
            original = support

            def support(v):
                q = v @ rz(yaw).T + (pos - p)
                sill = (
                    (q[:, 1] >= -0.0001)
                    & (q[:, 1] <= 0.0421)
                    & (abs(q[:, 0] - c.entry) < c.opening / 2)
                )
                return np.maximum(
                    original(v), np.where(sill, c.floor + c.sill - pos[2], -10.0)
                )

        k = len(sc.verts)
        head = dog(sc, r, pos, yaw, h=0.004 if w > 540 else 0.0063, support=support)
        if inspect or (105.13 < t < 109.32):
            verts = np.concatenate(sc.verts[k:])[:, :3] - p
        if 105.13 < t < 109.32 and c.flap:
            c.flap = flap_angles(c, verts, t)
    if inspect:
        return c, p, rig, verts, head
    if 12.54 <= t < 163.46:
        build(sc, c, p + [0, 0, -0.085 * (1 - ease(t, 12.54, 13.23))])
    props(sc, t, c, p, head)
    return sc, c, p, head


# Time jumps cut on the continuous camera path, never dissolve moving bodies.
CHANGES = (
    3.53,
    12.33,
    16.57,
    27.86,
    37.72,
    55.56,
    61.17,
    65.36,
    70.86,
    76.32,
    104.94,
    109.32,
    117.41,
    125.25,
    132.87,
    145.18,
    151.55,
    158.12,
    163,
)


def render(sec, w=540, ss=None):
    t = cue(sec)
    cam = camera(t)
    height = round(w * 8 / 9) * 2
    ss = ss or (2 if w >= 540 else 1)

    def sample(at):
        sc, c, p, head = stage(at, w)
        im = sc.render(
            cam,
            w,
            height,
            ss=ss,
            shadow_span=max(3, cam.span * 2.72),
            line=max(1.05, w * 0.00333),
        )
        if (
            sc.weather in ("rain", "winter") and not 154.5 < t < 157.98
        ) or 29.18 < t < 32.74:
            keep = []
            if head is not None:
                a = cam.project(head)
                r = 0.152 * 1080 / cam.span
                keep = [("face", (*list(a - r), *list(a + r)))]
            weather(im, "rain" if sc.weather != "winter" else "snow", t * 30, keep)
        return im

    return sample(t)


def directory(w, fps):
    d = (
        WORK
        / ("frames_final" if w == 1080 and fps == 30 else "frames_animatic")
        / f"{w}_{fps:g}"
    )
    d.mkdir(exist_ok=True, parents=True)
    return d


def frame_numbers(args):
    return range(
        max(0, ceil(args.start * args.fps - 1e-6)),
        ceil(min(args.end, DURATION) * args.fps - 1e-6),
    )


def parser():
    p = argparse.ArgumentParser()
    p.add_argument("--width", type=int, default=540)
    p.add_argument("--fps", type=float, default=15)
    p.add_argument("--from", dest="start", type=float, default=0)
    p.add_argument("--to", dest="end", type=float, default=DURATION)
    p.add_argument("--output", type=Path)
    return p


def write_frame(job):
    i, w, fps, skip = job
    path = directory(w, fps) / f"{i:06}.png"
    if skip and path.exists():
        return False
    temp = path.with_suffix(".part")
    render(i / fps, w).save(temp, format="PNG", compress_level=1)
    temp.replace(path)
    return True


if __name__ == "__main__":
    ap = parser()
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--compose", action="store_true")
    ap.add_argument("--jobs", type=int, default=1)
    args = ap.parse_args()
    frame_ids = frame_numbers(args)
    begin = time.perf_counter()
    count = 0
    jobs = [(i, args.width, args.fps, args.resume) for i in frame_ids]
    if args.jobs > 1:
        import multiprocessing

        os.environ.update(
            OMP_THREAD_LIMIT=str(max(1, 4 // args.jobs)), OPENBLAS_NUM_THREADS="1"
        )
        pool = multiprocessing.get_context("spawn").Pool(args.jobs)
        results = pool.imap(write_frame, jobs, chunksize=3)
    else:
        results = map(write_frame, jobs)
    for j, made in enumerate(results):
        count += made
        if j % 45 == 0 or j == len(jobs) - 1:
            print(
                frame_ids[j],
                count,
                round(time.perf_counter() - begin, 2),
                "seconds",
                flush=True,
            )
    if args.jobs > 1:
        pool.close()
        pool.join()
    if args.compose:
        from compose import compose

        compose(args)
