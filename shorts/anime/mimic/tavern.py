"""夜の酒場の軒先。掲示の絵も紙と一緒に動く。"""

import random
from math import cos, sin

import kit as K
from joinery import HALF, move, size, turn, wood
from stage import ball, box, cyl, light, line, loft, mesh, rgb

from vault import torch


def poster(p, book, t):
    x, z = (0.31, 2.003) if book else (-0.325, 1.87)
    q = K.empty((x, -0.09, z), p)
    q.rotation_euler.y = 0.066 if book else -0.083
    if t is not None:
        move(
            q,
            (t, (x + 0.06, -0.37, z - 0.37)),
            (t + 0.34, (x - 0.025, -0.177, z + 0.032)),
            (t + 0.51, (x, -0.09, z)),
        )
        size(q, (t, 0), (t + 0.24, 1))
        turn(q, (t, (0.6, -0.44, 0)), (t + 0.51, (0, q.rotation_euler.y, 0)))
    ink = "46221a"
    gold = "d88a24"
    paper = K.noisy("vellum", rgb("ffe1a1"), 17, 0.43, 0.12)
    rng = random.Random(178)
    pts = (
        [(-0.282, 0, 0.38), (-0.282, 0, -0.36)]
        + [(-0.276 + 0.014 * i, 0, rng.uniform(-0.364, -0.397)) for i in range(40)]
        + [(0.282, 0, -0.37), (0.282, 0, 0.38)]
    )
    mesh(q, pts, [tuple(range(len(pts)))], paper, False)

    def stroke(coords, w=0.004, m=ink, d=0.008, loop=False):
        line(q, [(a, -d, b) for a, b in coords], w, m, loop)

    def patch(coords, m, d):
        mesh(q, [(a, -d, b) for a, b in coords], [tuple(range(len(coords)))], m, False)

    def dot(a, b, r, m, d):
        cyl(q, (a, -d, b), r, 0.002, m, r=(HALF, 0, 0))

    for w in [0.249, 0.233]:
        stroke([(-w, -w - 0.082), (w, -w - 0.082), (w, w + 0.082), (-w, w + 0.082)], 0.003, loop=True)
    for h in [0.233, 0.216, -0.209, -0.236, -0.261]:
        for j in range(-6, 7):
            a = 0.03 * j
            stroke([(a - 0.011, h), (a + 0.011, h + rng.uniform(-0.005, 0.005))], rng.uniform(0.002, 0.005))
    dot(0, 0.343, 0.019, "brass", 0.011)
    dot(0.165, -0.248, 0.047, "wine", 0.017)
    if book:
        for s in [-1, 1]:
            patch([(0, -0.144), (0.194 * s, -0.098), (0.194 * s, 0.141), (0, 0.092)], "6d2d1b", 0.004)
            patch(
                [
                    (0, -0.102),
                    (0.081 * s, -0.066),
                    (0.171 * s, -0.069),
                    (0.171 * s, 0.158),
                    (0.078 * s, 0.159),
                    (0, 0.121),
                ],
                "fff4bf",
                0.007,
            )
            stroke(
                [
                    (0, -0.11),
                    (0.081 * s, -0.075),
                    (0.174 * s, -0.077),
                    (0.174 * s, 0.158),
                    (0.074 * s, 0.159),
                    (0, 0.117),
                    (0, -0.11),
                ],
                0.006,
                d=0.012,
            )
            for i in range(5):
                h = 0.087 - 0.026 * i
                stroke([(0.029 * s, h), (0.077 * s, h + 0.016), (0.147 * s, h + 0.018)], 0.003, d=0.012)
        patch(
            [(-0.11, -0.051), (-0.066, -0.063), (-0.066, -0.182), (-0.088, -0.155), (-0.11, -0.176)],
            "crimson",
            0.018,
        )
        for i in [-1, 0, 1]:
            a = i * 0.081
            patch([(a, 0.281), (a + 0.027, 0.263), (a, 0.242), (a - 0.027, 0.263)], "wine", 0.012)
    else:
        patch(
            [
                (-0.169, -0.117),
                (-0.169, 0.082),
                (-0.127, 0.144),
                (0.127, 0.144),
                (0.169, 0.082),
                (0.169, -0.117),
            ],
            ink,
            0.005,
        )
        for h in [0.048, -0.103]:
            patch([(-0.154, h), (0.154, h), (0.154, h + 0.063), (-0.154, h + 0.063)], gold, 0.007)
        for x0 in [-0.115, 0.115]:
            stroke([(x0, -0.113), (x0, 0.133)], 0.018, d=0.011)
        for i in range(24):
            a, b = rng.uniform(-0.18, 0.18), rng.uniform(-0.144, -0.091)
            dot(a, b, 0.029, ink, 0.013 + i * 0.005)
            dot(a, b, 0.021, gold, 0.015 + i * 0.005)
        dot(0, 0.014, 0.041, gold, 0.016)
        dot(0, 0.014, 0.018, ink, 0.019)


def square(t, book=False):
    p = K.empty((20, 0, 0))
    box(p, (0, 0, -0.083), (17, 14, 0.16), "concrete")
    box(p, (0, 5, 2), (15, 0.35, 8), "15213a")
    for i in range(8):
        box(p, (0, 0, 1.174 + i * 0.158), (1.77, 0.121, 0.155), wood("bench", "x", i % 4), 0.007)
    for s in [-1, 1]:
        box(p, (s * 0.854, 0, 1.23), (0.139, 0.23, 2.46), wood("dark"), 0.009)
    box(p, (0, 0, 2.49), (2.09, 0.61, 0.107), wood("bench", "x"), 0.015)
    for i in range(4):
        box(
            p,
            (-0.55 + i * 0.363, -0.072, 1.5 + 0.1 * (i % 2)),
            (0.32, 0.006, 0.498),
            "sand" if i % 2 else "canvas",
            0.001,
            (0, 0.28 * sin(i * 4), 0),
        )
    poster(p, False, None if book else t)
    if book:
        poster(p, True, t)
    # 窓明かりを背にした小さな人影。
    for i in range(4):
        x = -2.82 + i * 2.46
        box(p, (x, 3.38, 1.95), (2.46, 0.26, 4.31), "walnut")
        box(p, (x, 3.16, 3.56), (2.44, 0.12, 1.87), "clay")
        box(p, (x - 1.19, 3.02, 2.1), (0.17, 0.41, 4.2), "leather")
        for z in [1.57, 3.21]:
            box(p, (x, 3.014, z), (1.54, 0.037, 1.33), "lamp")
            for a in range(-2, 3):
                box(p, (x + 0.35 * a, 2.97, z), (0.051, 0.1, 1.36), "walnut")
            for a in [-1, 0, 1]:
                box(p, (x, 2.96, z + 0.65 * a), (1.6, 0.11, 0.063), "walnut")
        box(p, (x, 2.827, 2.47), (2.5, 1.33, 0.168), wood("dark", "x"), 0.01, (0.31, 0, 0))
    for i in range(8):
        x = 0.84 + 0.274 * i
        q = K.empty((x, 1.79 + 0.4 * cos(i * 3), 0), p)
        loft(
            q,
            [
                (0.04, 0.212, 0.14),
                (0.93, 0.164, 0.122),
                (1.33, 0.27, 0.163),
                (1.46, 0.21, 0.123),
                (1.52, 0.084, 0.09),
            ],
            "coal",
            0.05,
            n=12,
        )
        ball(q, (0, 0, 1.595), (0.129, 0.136, 0.181), "coal")
        size(q, *[(j * 0.22, 0.928 + 0.07 * sin(2.3 * i) + 0.017 * cos(1.92 * j + i)) for j in range(32)])
        turn(q, *[(j * 0.3, (0, 0.047 * sin(i + j), 0.43 * cos(i + j))) for j in range(24)])
    for x in [1.25, 1.98]:
        cyl(p, (x, 0.27, 0.005), 0.265, 0.764, wood("bench"))
        for z in [0.068, 0.65]:
            cyl(p, (x, 0.27, z), 0.272, 0.052, "steel")
        for i in range(3):
            cyl(p, (x + 0.12 * i - 0.12, 0.26, 0.769), 0.047, 0.127, "brass")
    torch(19.18, -0.219, 1.86, power=48)
    light((20.57, -1.42, 2.55), (20, 0, 1.82), 108, "ffcd8b", 1.04)
    light((18.55, -1.24, 2.89), (19.74, -0.77, 1.4), 137, "80adff", 0.86)
    light((22, 2.45, 2.23), (21, 0, 0), 112, "ff9245", 1.45)
