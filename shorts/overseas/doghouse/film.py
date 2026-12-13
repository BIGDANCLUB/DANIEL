"""Parametric shots for DH-001. Frame zero is the start of Orus.wav.
python film.py --width 540 --fps 15 [--from S --to S] [--compose]
"""

import argparse, os, random, time
from pathlib import Path
from functools import lru_cache
from math import pi, ceil
from copy import copy
import numpy as np
from acting import blocking, ease, between, mix
from look import HERE, WORK as LOOK, Scene, Camera, vec, rx, ry, rz
from house import House, build
from pup import dog, perform, DOG_STYLE
from yard import yard, flower
from render import weather
from edit import TIMING, DURATION, ANCHORS, LINES, cue
from effects import props

WORK = LOOK.parent
OUT = WORK / "out"
OUT.mkdir(exist_ok=True)
P = vec(0, -1.29, 0)


# Focus, azimuth, elevation, field width. Angles in degrees to simplify shot edits.
# The optical centre sits below the aim point, reserving the lower caption band.
def key(t, x, y, z, az, el, width, cy=808, relative=True):
    return [t, x, y + (P[1] if relative else 0), z, az, el, width, cy]


def porch(t, *a):
    return key(t, *a, relative=False)


SHOTS = np.array(
    [
        key(-1.6, 0, 0.32, 0.43, -18, 22, 3.87),
        key(0, 0, 0.26, 0.43, 0, 16, 3.31),
        key(1.37, 0, 0.21, 0.385, 0, 15, 2.99),
        key(2.16, 0, 0.01, 0.39, 0, 11, 1.42),
        key(3, 0, -0.04, 0.38, 0, 12, 1.26),
        key(3.86, -0.16, -0.37, 0.28, -13, 25, 1.62),
        key(4.67, 0, -0.12, 0.325, -6, 21, 1.385),
        key(5.1699, 0, 0.03, 0.36, 0, 12, 1.17),
        key(5.17, 0, 0.04, 0.372, 0, 13, 1.405),
        key(5.92, 0, 0.04, 0.377, 0, 13, 1.30),
        key(6, 0.139, 0.54, 0.32, -12, 42, 1.35),
        key(7.9, 0.17, 0.483, 0.282, -9, 35, 1.19),
        key(9.54, 0.193, 0.59, 0.28, -6, 51, 1.51),
        key(11.38, 0.19, 0.51, 0.29, -6, 39, 1.22),
        key(11.39, 0, 0.21, 0.153, -10, 31, 1.14),
        key(11.64, 0, 0.21, 0.153, -10, 31, 1.14),
        key(13.17, 0, 0.201, 0.166, -12, 31, 1.046),
        key(14.12, 0, 0.161, 0.134, -9, 24, 1.084),
        key(15.4, 0, 0.103, 0.109, -7, 18, 1.27),
        key(16.34, 0, 0.39, 0.438, -17, 15, 3.54),
        key(16.88, 0.288, 0.037, 0.125, 0, 6, 1.33, 730),
        key(19.54, 0.317, 0.015, 0.119, 1, 6, 1.29, 730),
        key(20.57, 0.066, 0.167, 0.22, -9, 24, 1.29),
        key(21.82, 0, 0.227, 0.24, -12, 31, 1.14),
        key(22.84, 0, 0.248, 0.25, -12, 31, 1.23),
        key(23.54, 0, 0.59, 0.95, -22, 45, 2.39),
        key(25.15, 0, 0.64, 0.986, -14, 36, 2.42),
        key(25.93, 0, 0.35, 0.613, -7, 10, 1.495),
        key(27.25, 0, 0.189, 0.517, -8, 9, 1.15, 723),
        key(28.02, 0, 0.61, 0.541, -56, 19, 2.49),
        key(30.79, 0, 0.63, 0.49, -70, 20, 2.55),
        key(31.63, 0, 0.077, 0.465, -32, 15, 1.938),
        key(33.98, 0, 0.12, 0.534, -19, 11, 1.90),
        key(34.96, 0, 0.863, 0.309, -7, 53, 3.225, 737),
        key(36.96, 0, 0.95, 0.31, 0, 59, 2.973, 744),
        key(38.27, 0, 0.54, 0.27, -7, 35, 1.196, 739),
        key(38.73, 0, 0.54, 0.27, -7, 35, 1.196, 739),
        key(40.33, 0, 0.95, 0.31, 0, 59, 2.973, 744),
        key(41.59, 0, 0.95, 0.31, 0, 59, 2.973, 744),
        key(43.32, 0, 0.575, 0.321, 0, 59, 1.966, 744),
        key(45.84, 0, 0.575, 0.321, 0, 59, 1.966, 744),
        key(48.76, 0, 0.568, 0.245, -10, 48, 1.865, 779),
        key(50.3, 0, 0.58, 0.28, -15, 48, 1.769, 773),
        key(53.16, 0.009, 0.563, 0.242, -4, 43, 1.702, 803),
        key(54.81, -0.056, 0.588, 0.25, 7, 52, 1.841),
        key(57.65, 0, 0.589, 0.301, 13, 54, 1.912, 751),
        key(59.6, 0, 0.609, 0.305, 0, 63, 1.89, 758),
        key(62.90, 0.022, 0.561, 0.312, -17, 44, 1.391),
        key(63.84, 0, 0.168, 0.244, -23, 38, 2.09, 708),
        key(65.32, 0, -0.313, 0.27, -18, 52, 2.08, 735),
        key(66.5, 0, -0.142, 0.19, 0, 69, 2.15, 708),
        key(67.77, 0, -0.072, 0.21, -8, 31, 1.532, 718),
        key(68.53, 0, 0.023, 0.27, -19, 25, 1.56, 723),
        key(69.81, 0, -0.278, 0.267, -23, 47, 2.03, 695),
        key(70.5, 0, 0.02, 0.365, -16, 12, 1.15, 747),
        key(71.94, 0, 0.04, 0.325, 8, 13, 0.973, 732),
        key(72.29, 0, 0.26, 0.51, 0, 16, 2.17),
        key(74.97, 0, 0.23, 0.51, 0, 16, 1.93),
        key(75.44, 0, 0.23, 0.51, 0, 16, 1.93),
        key(75.45, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(75.98, 0, 0.603, 0.28, 0, 90, 2.54, 744),
        key(77.23, 0, 0.603, 0.28, 0, 90, 2.54, 744),
        key(77.96, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(79.05, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(81.90, 0, 0.60, 0.32, -9, 53, 1.19, 754),
        key(82.56, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(84.72, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(86.37, 0, 0.454, 0.295, 6, 52, 1.305, 726),
        key(88.28, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(96.43, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(97.83, -0.16, 0.634, 0.305, -13, 57, 1.336, 752),
        key(98.73, -0.19, 0.62, 0.30, -14, 54, 1.287, 752),
        key(98.74, 0, 0.166, 0.46, -18, 17, 1.48, 747),
        key(99.64, 0, 0.125, 0.453, -18, 17, 1.32, 747),
        key(100.57, 0, 0.4, 0.404, -3, 73, 1.72, 757),
        key(102.04, 0, 0.415, 0.42, 0, 79, 1.58, 757),
        key(102.05, 0, 0.09, 0.43, 4, 16, 1.56, 710),
        key(102.62, 0, -0.03, 0.413, 29, 25, 1.726, 710),
        key(103.47, 0, -0.203, 0.411, 51, 18, 1.502, 722),
        key(104.42, 0, -0.147, 0.43, 65, 10, 1.193, 747),
        key(105.34, 0, -0.106, 0.418, 44, 15, 1.348, 748),
        key(106.67, 0, -0.021, 0.424, 8, 13, 1.174, 763),
        key(107.22, 0, -0.004, 0.438, 5, 12, 1.212),
        key(108.3, 0.271, 0.376, 0.349, 10, 56, 1.69, 775),
        key(109.74, 0, 0.556, 0.342, 8, 53, 2.22, 752),
        key(112.44, 0, 0.578, 0.325, 0, 54, 2.33, 764),
        key(113.99, 0, 0.51, 0.381, 16, 43, 2.254, 733),
        key(116.39, 0, 0.566, 0.311, 0, 54, 2.33, 764),
        key(118.56, 0, 0.566, 0.311, 0, 54, 2.33, 764),
        key(119.68, -0.211, 0.676, 0.443, -5, 27, 1.36, 772),
        key(122.57, -0.216, 0.649, 0.469, 1, 23, 1.197, 777),
        key(123.56, -0.261, 0.821, 0.493, 2, 21, 1.173, 749),
        key(124.76, -0.269, 1.087, 0.614, -8, 28, 1.065, 696),
        key(125.85, -0.239, 1.151, 0.633, -11, 84, 1.119),
        key(126.42, -0.258, 1.126, 0.65, -11, 71, 1.31),
        key(127.84, -0.221, 0.679, 0.47, -6, 28, 1.409, 773),
        key(129.41, -0.197, 0.653, 0.411, -6, 32, 1.565, 782),
        key(130.34, 0, 0.601, 0.295, 0, 90, 1.825, 727),
        key(132.42, 0, 0.601, 0.295, 0, 90, 1.825, 727),
        key(132.95, 0.028, 0.521, 0.504, 21, 31, 2.58, 737),
        key(134.41, -0.028, 0.52, 0.835, 31, 41, 2.86, 714),
        key(136.36, 0, 0.573, 0.71, 13, 55, 2.494, 718),
        key(138.63, 0, 0.533, 0.691, 21, 49, 2.61, 744),
        key(139.44, 0.137, -0.636, 0.192, 8, 31, 1.285, 727),
        key(140.71, 0.191, -0.638, 0.183, 30, 19, 1.051, 813),
        key(142.47, 0.163, -0.639, 0.222, 30, 19, 1.021, 791),
        key(143.46, 0.179, -0.59, 0.191, 6, 33, 1.327),
        key(144.74, 0.56, -0.255, 0.112, 34, 58, 2.45, 759),
        key(146.52, 0.162, -0.621, 0.188, 32, 19, 1.175, 755),
        key(148.64, 0.169, -0.619, 0.192, 32, 19, 1.155, 768),
        key(149.39, 0.114, 0.112, 0.467, -12, 18, 2.665, 761),
        key(150.64, 0.208, -0.052, 0.422, -18, 17, 2.504, 724),
        key(151.51, 0.597, 0.081, 0.51, -16, 20, 3.813, 744),
        key(152.66, 0.901, 0.186, 0.496, -16, 17, 2.829),
        key(153.91, 1.32, 0.004, 0.404, -21, 16, 1.596, 751),
        key(155.49, 1.362, 0.015, 0.377, -17, 14, 1.232, 735),
        key(156.53, 0.997, 0.219, 0.521, -21, 19, 2.78, 771),
        key(158.67, 0.983, 0.079, 0.491, -13, 16, 2.756, 736),
        porch(159.12, -0.159, 1.496, 1.132, -12, 16, 3.96, 797),
        porch(159.65, -0.442, 2.604, 1.166, -7, 20, 1.706),
        porch(161.49, -0.45, 3.712, 1.261, 3, 14, 1.486),
        porch(161.88, -0.395, 3.211, 1.319, 7, 17, 2.365),
        porch(161.91, -0.395, 3.211, 1.319, 7, 17, 2.365),
        key(162, 0, 0.15, 0.452, -14, 15, 1.132),
        key(164, 0, 0.10, 0.522, -4, 10, 0.917),
        key(165.99, 0, 0.13, 0.50, 9, 11, 0.976),
        key(166, 0, -0.02, 0.32, 24, 31, 1.72, 739),
        key(167.99, 0, 0.331, 0.302, 9, 55, 1.78, 747),
        key(168, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(172.99, 0, 0.60, 0.28, 0, 90, 1.798, 732),
        key(173, 0, 0.22, 0.51, 0, 16, 2.12),
        key(174.99, 0, 0.22, 0.51, 0, 16, 1.865),
        key(175, 0, 0.35, 0.52, -27, 19, 2.704),
        key(177, 0, 0.26, 0.51, 0, 16, 2.17),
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
    az += 180 * (1 - ease(t, 76, 77.74)) if 75.45 <= t < 77.74 else 0
    # Separate eye and nose in profile, preserving the view of the ice
    # and the length of exposed cable in the intervening cutaway.
    water_view = between(t, 139.6, 143.4, 0.74) + between(t, 145.41, 148.86, 0.66)
    az = mix(az, 45, water_view)
    el = mix(el, 16, water_view)
    cy += 39 * between(t, 106.27, 107.23, 0.24)
    az, el = np.deg2rad([az, el])
    R = rz(az) @ rx(-el)
    cam = Camera(vec(x, y, z), -R[:, 1], w)
    cam.B = np.array([R[:, 0], -R[:, 2], -R[:, 1]])
    cam.o += cam.B[1] * (960 - cy) * w / 1080
    return cam


def kennel(t):
    p = P + vec(0.986 * between(t, 151.16, 161.89, 1.10), 0, 0)
    # Reuse shot coordinates independently of the order of construction.
    box = t < 5.92
    cold = 36.4 <= t < 49
    bare = box or cold
    attic = 72.29 <= t < 109.61
    built = attic or 148.87 <= t < 161.91 or t >= 168
    twin = 88.28 <= t < 98.73 or 148.87 <= t < 161.91
    wide = float(box) + (1 - ease(t, 41.68, 43.17) if cold else 0)
    section = max(
        float(6 <= t < 11.39 or 36.4 <= t < 63.38 or 168 <= t < 173),
        between(t, 11.36, 15.99, 0.50),
        between(t, 16.5, 23.21, 0.50),
        between(t, 25.12, 28, 0.36),
        between(t, 63.37, 70.46, 0.48),
        float(75.45 <= t < 98.73),
        ease(t, 99.67, 100.15) if 98.73 <= t < 102.05 else 0,
        float(109.61 <= t < 132.93) * (1 - ease(t, 132.68, 132.93)),
        between(t, 167.04, 168.45, 0.46) if t < 168 else 0,
    )
    cut = max(section, between(t, 133.71, 138.94, 0.47))
    slide = section if t < 5.92 or 75.45 <= t < 133 else 0
    straw = (
        0.045
        * (ease(t, 56.26, 57.79) if t < 166 else float(t >= 168))
        * (1 - between(t, 65.08, 67.97, 0.82))
        * (1 - between(t, 112.76, 116.21, 0.45))
        * (1 - between(t, 134.94, 136.81, 0.67))
    )
    flap = (
        ease(t, 102.21, 102.99)
        if 102.05 <= t < 107.23
        else (
            1.0
            if 98.73 <= t < 102.05
            else 1 - between(t, 152.35, 157.45, 0.61) if 148.87 <= t < 161.91 else 0
        )
    )
    opening = 1.06 * between(t, 132.93, 139.55, 1.11)
    insulated = 1 if built else (ease(t, 113.05, 113.98) if 109.61 <= t < 138.94 else 0)
    pitched = 0 if bare else ease(t, 27.93, 28.83) if 11.39 <= t < 34.25 else 1
    c = House(
        saw=ease(t, 1.93, 3.08) if bare else None,
        width=1.42 + 1.14 * wide,
        depth=1.22 + 0.73 * wide,
        lift=(
            0 if bare else 0.079 * (ease(t, 15.54, 16.36) if 11.39 <= t < 23.21 else 1)
        ),
        height=0.805,
        pitch=0.112 * pitched,
        eave=0.018 + 0.145 * (ease(t, 28.72, 29.51) if 23.21 <= t < 34.25 else pitched),
        entry=0.403 * ease(t, 88.65, 89.6) if twin else 0,
        sill=(
            0
            if 166 <= t < 168
            else 0.045 * ease(t, 67.21, 68)
            + 0.016
            * (
                between(t, 67.51, 75.45, 0.29)
                + between(t, 91.63, 95.34, 0.41)
                + between(t, 102.05, 109.61, 0.41)
                + between(t, 148.88, 156.85, 0.39)
            )
        ),
        divider=0.564 * ease(t, 89.97, 91.37) if twin else 0,
        flap=(0.0, 0.0) if flap > 0.032 else None,
        flap_length=flap,
        lining=0.023 * insulated,
        finish=1 - between(t, 112.78, 115.54, 0.77),
        vent=built or 124.45 <= t < 138.94,
        roof=None if section > 0.999 else opening,
        straw=straw,
        cut=1 if 98.73 <= t < 102.05 else 1 - 0.877 * cut,
        ramp=not bare and not (11.39 <= t < 22.97),
        section=section > 0.05 or cut > 0.1,
        stay=(built or 132.9 <= t < 138.94) and not section,
        reveal=2.33 * (section - slide),
        slide=2.89 * slide,
        straw_age=int(129.52 < t < 135.75),
    )
    c.hood = 1 if built else ease(t, 125.07, 125.92)
    if 98.73 <= t < 102.05:
        gust = between(t, 99.05, 100.09, 0.42) + between(t, 100.18, 101.89, 0.53)
        c.flap = (0.409 * gust, 0.366 * gust)

    if c.divider < 0.084:
        c.divider = 0
    return c, p


def season(t):
    if 11.39 <= t < 34.25:
        return "rain"
    if t < 5.92:
        return "day"
    if 148.87 <= t < 156.94:
        return "summer"
    if (
        63.38 <= t < 82.51
        or 129.58 <= t < 148.87
        or 162 <= t < 166
        or 168 <= t < 170
        or t >= 173
    ):
        return "snow"
    return "winter"


@lru_cache(12)
def background(name, close, indoors, right, setback):
    sc = Scene(name)
    sc.dynamic = True
    if setback:
        sc.origin[1] = 0.968
    yard(sc, close=close, indoors=indoors, right=right)
    sc.origin[1] = 0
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
    if name == "day":
        # Continue the foreground path through the bottom of the wide opening.
        for j in range(19):
            y = -3.9 - j * 0.43
            x = -0.82 + 0.19 * j + 0.29 * np.sin(j * 0.45)
            sc.oval(
                (x, y, 0.005),
                (0.237, 0.166, 0.013),
                sc.mat("f5d3a6", "bb8970", 0.35, 63),
                rz(-0.34),
                n=14,
            )
            for i in range(14):
                q = rng.uniform(-2, 2)
                if abs(q - x) < 0.33:
                    continue
                green = sc.mat(
                    rng.choice(["95c86a", "aad36c", "c8e78a"]), width=0, cast=False
                )
                sc.oval(
                    (q, y + rng.uniform(-0.2, 0.2), 0),
                    (0.144, 0.053, 0.002),
                    green,
                    rz(0.39),
                    n=8,
                )
                if i % 5 == 0:
                    flower(
                        sc, vec(q, y, 0.122), 0.059, sc.mat("ffdb6a", "eb9458", 0.27)
                    )
    sc.verts = [np.concatenate(sc.verts)]
    sc.faces = [np.concatenate(sc.faces)]
    if setback and name == "day":
        # Low flowers in the shifted yard would otherwise peek through the box.
        v = sc.verts[0]
        under = (
            (abs(v[:, 0]) < 1.34)
            & (v[:, 1] > P[1] - 0.04)
            & (v[:, 1] < P[1] + 2.02)
            & (v[:, 2] < 0.29)
        )
        v[under, 2] = np.minimum(v[under, 2], 0)
    return sc


def garden(t, name):
    src = background(
        name,
        23.21 <= t < 34.25,
        158.95 <= t < 162,
        102.05 <= t < 107.23,
        t < 5.92 or 36.4 <= t < 49,
    )
    sc = copy(src)
    for attr in ["verts", "faces", "materials", "_paint_ids", "origin", "transform"]:
        setattr(sc, attr, getattr(src, attr).copy())
    # Turn the entire kennel about its centre. Keep collision tests in house space.
    if 75.45 <= t < 77.74:
        pivot = P + [0, 0.6, 0]
        R = rz(pi * (1 - ease(t, 76, 77.74)))
        a = sc.verts[0] = src.verts[0].copy()
        a[:, :3] = (a[:, :3] - pivot) @ R.T + pivot
        a[:, 3:6] = a[:, 3:6] @ R.T
    return sc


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
        out.append(max(angle, 1.536 * between(t, 105.21, 106.95, 0.63)))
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
                    & (q[:, 1] <= 0.0421 + c.lining + (0.008 if c.lining else 0))
                    & (abs(q[:, 0] - c.entry) < c.opening / 2)
                )
                return np.maximum(
                    original(v), np.where(sill, c.floor + c.sill - pos[2], -10.0)
                )

        k = len(sc.verts)
        acting = perform(r, yaw, t, camera(t))
        head = dog(
            sc, r, pos, yaw, h=0.004 if w > 540 else 0.0063, support=support, **acting
        )
        if inspect:
            r.mesh = np.concatenate(sc.verts[sc.headstart :])[:, :3]
        if inspect or (102.05 <= t < 109.61 or 148.87 <= t < 153.16):
            verts = np.concatenate(sc.verts[k:])[:, :3] - p
        if (102.05 <= t < 109.61 or 148.87 <= t < 153.16) and c.flap:
            if t < 140:
                c.flap = flap_angles(c, verts, t)
                if t >= 106.1:
                    # The hem folds up as it slides off his back, then unfurls
                    # after the hind paws have cleared the door.
                    c.flap_length = 1 - 0.53 * ease(t, 106.1, 106.3) * (
                        1 - ease(t, 106.71, 106.93)
                    )
                    c.flap = tuple(
                        a * (1 - ease(t, 106.28 + i * 0.04, 106.72 + i * 0.04))
                        for i, a in enumerate(c.flap)
                    )
            else:
                guide = verts.copy()
                guide[:, 1] = 0.02 - guide[:, 1]
                c.flap = tuple(
                    -max(a, 1.48 * between(t, 149.9, 151.71, 0.64))
                    for a in flap_angles(c, guide, t)
                )
    if inspect:
        return c, p, rig, verts, head
    if not 158.95 <= t < 162:
        build(sc, c, p)
    props(sc, t, c, p, head, rig)
    return sc, c, p, head


# Within a continuous clip, a change of pose across a camera cut is not a step.
CHANGES = (
    5.17,
    23.21,
    57.95,
    63.38,
    68.07,
    69.96,
    75.45,
    112.76,
    116.21,
    136.77,
    138.94,
    148.87,
    153.16,
    156.94,
    158.95,
)


def render(sec, w=540, ss=None):
    t = cue(sec)
    cam = camera(t)
    height = round(w * 8 / 9) * 2
    # Same line sampling as HM-002. Composite weather and type at delivery size.
    raster = 1440 if w == 1080 and ss is None else w
    ss = ss or (2 if 540 <= w < 1080 else 1)

    def sample(at):
        sc, c, p, head = stage(at, w)
        im = sc.render(
            cam,
            raster,
            round(raster * 16 / 9),
            ss=ss,
            shadow_span=max(3, cam.span * 2.72),
            line=max(1.05, raster * 0.00333),
        )
        if raster != w:
            from PIL import Image

            im = im.resize((w, height), Image.Resampling.LANCZOS)
        if sc.weather in ("rain", "winter", "snow") and not 159.8 < t < 161.9:
            keep = []
            if head is not None:
                pt = cam.project(head)
                r = 0.153 * 1080 / cam.span
                keep.append(("face", (*list(pt - r), *list(pt + r))))
            if c.section:
                keep.append(("inside", (114, 403, 969, 1150)))
            if 31 < t < 34.3:
                keep.append(("eave", (325, 527, 761, 1120)))
            weather(im, "rain" if sc.weather == "rain" else "snow", t * 30, keep)
        return im

    return sample(t)


def directory(w, fps):
    d = WORK / "frames_dh_v4"
    if w != 1080 or fps != 30:
        d = WORK / "doghouse_v4" / f"preview_{w}_{fps:g}"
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
    style_file = directory(args.width, args.fps) / "model.txt"
    if style_file.exists() and style_file.read_text().strip() != DOG_STYLE:
        ap.error("Archive the old frame directory before rendering another model.")
    style_file.write_text(DOG_STYLE + "\n")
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
