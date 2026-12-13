"""街路・国境・建物・室内。遠景はまとめて一つのメッシュにする。"""

from math import sin, cos, pi, tau
import random
import kit as K
from stage import box, cyl, ball, light, grid, line, sky, Batch
from motion import Actor


def dust(nf, x=0, y=0, spread=6):
    rr = random.Random(73)
    for j in range(4):
        p = K.empty((x - 1, y, 0))
        b = Batch()
        for i in range(160):
            a = rr.uniform(-spread, spread)
            d = rr.uniform(-spread, spread)
            z = rr.random() ** 2 * 3
            r = rr.uniform(0.001, 0.008)
            b.box((a, d, z), (r * 1.5, r, r), rr.choice(["lime", "canvas", "oak"]))
        b.build("dust", p)
        for f in range(1, nf + 8, 8):
            K.key_loc(
                p, f, (x - 1 + f * (0.024 + j * 0.008), y + 0.14 * sin(f * 0.09 + j), 0.1 * sin(f * 0.13 + j))
            )


def desert(nf, dusk=False):
    sky(dusk, dusty=True)
    rr = random.Random(6)
    rows = []
    for j in range(156):
        y = j * 0.6 - 26
        row = []
        for i in range(135):
            x = i * 0.63 - 42
            w = K.smooth(max((abs(x) - 2) / 12, (y - 5) / 16))
            z = w * (1.7 * sin(x * 0.31 + y * 0.24) + 0.42 * cos(x * 0.1 - y * 0.54) + 2.3) + rr.uniform(
                -0.041, 0.028
            ) * (0.18 + w)
            row.append((x, y, z - 0.014))
        rows.append(row)
    grid(None, rows, "sand")
    b = Batch()
    for i in range(900):
        x, y = rr.uniform(-6, 6), rr.uniform(-7, 12)
        r = rr.uniform(0.014, 0.12) * (0.32 if abs(x) < 1.5 else 1)
        b.cone((x, y, -0.016), r, 0.41 * r, r * 0.59, rr.choice(["mud", "khaki", "lime", "sand"]), 5)
    b.build("gravel")
    for j in range(3):
        rows = [[], []]
        for i in range(280):
            t = i * tau / 280
            r = 55 + 25 * j + rr.uniform(-1, 1)
            h = 7 + 4 * j + sin(11 * t + j) * 3 + cos(26 * t) * 1.6 + rr.uniform(0, 2)
            rows[0].append((r * sin(t), r * cos(t), -6))
            rows[1].append((r * sin(t), r * cos(t), h))
        grid(None, rows, "mud", True)
    dust(nf)
    if dusk:
        ball(None, (3.1, 37, 6.8), (2.5, 2.5, 2.5), "lamp", n=64)
        light((0, 5, 4), (0, 1, 1), 650, "ffb660", 3)


def cloth(p, w, h, m, seed=0):
    rows = []
    for j in range(17):
        u = j / 16
        row = []
        for i in range(60):
            t = i / 59
            sag = sin(pi * t)
            row.append(
                (
                    (t - 0.5) * w,
                    0.1 * sag + 0.045 * sin(45 * t + u + seed) + 0.022 * sin(t * 86 - u * 2),
                    u * h - 0.073 * w * sag + 0.045 * sin(t * 12 + seed),
                )
            )
        rows.append(row)
    return grid(p, rows, m)


def house(b, x, y, w, d, h, m, rr):
    front = y - d / 2
    b.box((x, y, h / 2), (w, d, h), m)
    for s in (-1, 1):
        b.box((x + s * (w - 0.19) / 2, y, h + 0.17), (0.22, d, 0.34), m)
        b.box((x, y + s * (d - 0.19) / 2, h + 0.17), (w, 0.21, 0.34), m)
    b.box((x, front - 0.021, h - 0.31), (w + 0.12, 0.23, 0.15), "mud")
    door = x + rr.uniform(-0.19, 0.19) * w
    b.box((door, front - 0.08, 1.07), (1.12, 0.17, 2.14), "walnut")
    b.box((door, front - 0.17, 2.2), (1.36, 0.27, 0.18), "wood")
    for i in range(int(w / 0.52)):
        b.box((x - w * 0.47 + 0.52 * i, front - 0.21, h - 0.22), (0.16, 0.58, 0.15), "walnut")
    for j in range(round(h / 3)):
        for k in range(int(w / 1.65)):
            a = x - w * 0.5 + 1 + k * 1.65
            if j == 0 and abs(a - door) < 1.35:
                continue
            z = 1.7 + j * 2.65
            b.box((a, front - 0.01, z), (0.82, 0.053, 1.06), "ink")
            b.box((a, front - 0.06, z - 0.55), (1.04, 0.2, 0.12), "lime")
            for off in (-0.3, -0.1, 0.1, 0.3):
                b.box((a + off, front - 0.07, z), (0.032, 0.041, 1.05), "wood")
    if rr.random() < 0.5:
        b.box((x + 0.6, y, h + 0.5), (1.5, 1.3, 1), m)


def town(nf, aerial=False):
    desert(nf)
    rr = random.Random(87)
    b = Batch()
    for j in range(-3, 6):
        for i in range(-5, 6):
            if abs(i) < 1 and j < 2:
                continue
            x, y = i * 6.8 + rr.uniform(-0.4, 0.4), j * 6.6 + rr.uniform(-0.6, 0.6)
            house(
                b,
                x,
                y,
                rr.uniform(4.5, 6),
                rr.uniform(4.3, 6),
                rr.choice([3.1, 3.5, 5.9, 6.3]),
                rr.choice(["clay", "mud", "lime", "sand"]),
                rr,
            )
    house(b, 0, 8, 6.4, 5.4, 4.2, "mud", rr)
    for s in (-1, 1):
        c = K.empty((s * 2.47, 3.03, 0.06))
        cloth(c, 2.55, 3.22, "coal", s)
        cloth(K.empty((s * 2.47, 2.96, 2.79)), 2.59, 0.38, "wine")
        for x in (s * 1.23, s * 3.73):
            b.box((x, 3, 1.74), (0.094, 0.11, 3.48), "walnut")
        b.box((s * 1.27, 4.83, 1.58), (0.22, 3.6, 3.16), "clay")
    b.box((0, 5.11, 1.47), (2.5, 0.1, 2.94), "black")
    b.box((0, 4.35, 3.225), (3, 3, 0.13), "wood")
    cloth(K.empty((0, 3.01, 3.03)), 2.5, 0.55, "wine")
    # 市場の張り布、果物、架線
    for s in (-1, 1):
        for j in range(3):
            p = K.empty((s * 3.24, 1 - j * 3.3, 0))
            p.rotation_euler.z = s * pi / 2
            for h in (-1.42, 1.42):
                cyl(p, (h, -0.82, 0), 0.038, 2.4, "wood")
            for k in range(7):
                m = ("wine" if j != 1 else "teal") if k % 2 == 0 else "canvas"
                box(p, ((k - 3) * 0.42, 0, 2.43), (0.422, 2.33, 0.042), m, 0, (0.17, 0, 0))
                box(p, ((k - 3) * 0.42, -1.136, 2.13), (0.425, 0.05, 0.257), m)
            box(p, (0, -0.31, 0.48), (2.69, 0.89, 0.96), "wood", 0.018)
            for a in range(3):
                box(p, ((a - 1) * 0.86, -0.32, 0.996), (0.82, 0.76, 0.105), "oak", 0.011)
                if not aerial:
                    for k in range(30):
                        ball(
                            p,
                            (
                                (a - 1) * 0.86 + rr.uniform(-0.33, 0.33),
                                rr.uniform(-0.62, -0.06),
                                rr.uniform(1.04, 1.16),
                            ),
                            (0.075,) * 3,
                            ("wine", "moss", "d88119")[a],
                            n=8,
                        )
    for j in range(6):
        line(
            None,
            [(i, 2 * j - 1, 3.92 + j * 0.11 + 0.052 * i * i + 0.16 * sin(j + i * 0.44)) for i in range(-6, 7)],
            0.011,
            "ink",
        )
    b.build("bazaar")
    for x, y, yaw in ((-0.86, 3.6, 13), (0.83, 3.82, -24)):
        Actor("masked", x, y, yaw, detail=False)


def flag(p):
    cloth(p, 1.56, 1.05, "white")
    ball(p, (0, -0.024, 0.403), (0.31, 0.027, 0.31), "red", n=42)


def barracks():
    box(None, (0, 0, -0.09), (80, 80, 0.18), "concrete")
    b = Batch()
    for y in (3.5, 14):
        b.box((0, y + 2, 2.5), (20, 4, 5), "plaster")
        for x in range(-9, 10, 2):
            for z in (1.7, 3.9):
                if z < 3 and abs(x) < 2:
                    continue
                b.box((x, y - 0.07, z), (1.61, 0.16, 1.25), "glass")
                for u in (-0.78, 0, 0.78):
                    b.box((x + u, y - 0.18, z), (0.048, 0.09, 1.31), "steel")
                b.box((x, y - 0.18, z - 0.64), (1.76, 0.22, 0.12), "white")
        for z in (0.21, 2.83, 5):
            b.box((0, y - 0.2, z), (20.3, 0.61, 0.14), "concrete")
    b.build("base")
    box(None, (0, 3.26, 1.32), (2.55, 0.44, 2.64), "steel", 0.02)
    for s in (-1, 1):
        box(None, (s * 0.605, 3.032, 1.28), (1.19, 0.08, 2.54), "slate", 0.016)
        box(None, (s * 0.092, 2.935, 1.03), (0.033, 0.09, 0.38), "chrome", 0.01)
        for j in range(5):
            box(None, (s * 0.61, 2.98, 0.32 + 0.05 * j), (0.81, 0.03, 0.021), "ink")


def border(nf, opening=False):
    desert(nf)
    b = Batch()
    for s in (-1, 1):
        x = s * 2.15
        b.box((x, 0.5, 1.92), (0.53, 0.64, 3.84), "concrete")
        b.box((s * 5, 0.53, 0.58), (5.36, 0.38, 1.16), "mud")
        for i in range(18):
            b.box((s * (2.43 + i * 0.31), 0.5, 1.87), (0.034, 0.034, 1.71), "steel")
        for z in (1.19, 2.56):
            b.box((s * 4.9, 0.5, z), (5.44, 0.09, 0.06), "steel")
        for j in range(7):
            b.box((x, 0.15, 0.2 + j * 0.35), (0.5, 0.036, 0.17), "white" if j % 2 else "wine")
    b.box((0, 0.5, 3.64), (5.57, 1.12, 0.51), "ink")
    for s in (-1, 1):
        b.box((s * 1.22, 0.5, 0.012), (0.095, 55, 0.021), "canvas")
    b.build("checkpoint")
    box(None, (-2.84, -0.59, 1.36), (1.8, 1.83, 2.72), "lime")
    box(None, (-1.91, -0.59, 1.85), (0.076, 1.59, 0.78), "glass")
    box(None, (-1.64, 0.04, 0.65), (0.34, 0.42, 1.3), "steel", 0.025)
    cyl(None, (-1.64, 0.04, 1.3), 0.116, 0.16, "signal" if not opening else "ice")
    p = K.empty((-1.64, 0, 1.14))
    box(p, (1.7, 0, 0), (3.44, 0.115, 0.167), "white", 0.016)
    for k in range(7):
        box(p, (0.26 + k * 0.47, 0, 0), (0.239, 0.118, 0.17), "red")
    return p


def city(night=True):
    rr = random.Random(12)
    b = Batch()
    for j in range(3):
        for i in range(-6, 7):
            h = rr.uniform(6, 19)
            x, y = i * 3.6, 6 + j * 4
            b.box((x, y, h / 2 - 4), (3.45, 3.66, h), "ink" if night else "slate")
            for a in range(int(h / 1.15)):
                for k in range(4):
                    m = rr.choice(["lamp", "glass", "neon", "glass", "ink"]) if night else "glass"
                    b.box((x - 1.19 + 0.79 * k, y - 1.84, a * 1.15 - 3), (0.56, 0.02, 0.64), m)
    b.build("skyline")


def room(home=False):
    box(None, (0, 0, -0.055), (10, 11, 0.11), "wood" if home else "slate")
    box(None, (0, 2.5, 1.5), (8, 0.18, 3), "b99773" if home else "teal")
    for s in (-1, 1):
        box(None, (s * 3, 0, 1.5), (0.12, 6, 3), "walnut" if home else "slate")
    if home:
        for k in range(14):
            box(None, (-2.8 + k * 0.44, 2.39, 1.35), (0.023, 0.054, 2.7), "oak")
        for j in range(4):
            box(None, (-1.37, 2.14, 0.37 + j * 0.42), (1.68, 0.42, 0.043), "walnut")
            for i in range(6):
                cyl(
                    None,
                    (-2 + i * 0.23, 2.07, 0.4 + j * 0.42),
                    0.08,
                    0.19 + 0.06 * sin(i * j),
                    "pearl" if i % 2 else "teal",
                    0.042,
                )
        box(None, (1.27, 2.3, 1.52), (1.12, 0.08, 0.88), "walnut")
        box(None, (1.27, 2.245, 1.52), (1.01, 0.035, 0.76), "canvas")
        ball(None, (1.41, 2.208, 1.63), (0.19, 0.01, 0.19), "wine")
        cyl(None, (0, 0, 2.12), 0.006, 1, "black")
        cyl(None, (0, 0, 1.883), 0.3, 0.257, "wine", 0.068)
        cyl(None, (0, 0, 1.879), 0.292, 0.009, "lamp")
        light((0, -0.47, 1.87), (0, 0.1, 0.8), 62, "ffd091", 0.79)
        light((1.4, 1.5, 1.66), (0, 0, 1), 96, "ffad5c", 1)
    else:
        box(None, (0, 2.36, 1.66), (4.9, 0.037, 2.32), "screen")
        for i in range(-5, 6):
            box(None, (i * 0.46, 2.3, 1.66), (0.037, 0.062, 2.34), "steel")
        for i in range(15):
            box(None, (0, 2.19, 0.74 + 0.14 * i), (5, 0.038, 0.052), "concrete", 0, (0.38, 0, 0))
        light((-1.6, -2, 2.53), (0, 0, 1), 114, "ffe3cf", 1.3)
        light((0.81, 1.54, 2.49), (0, 0, 1), 193, "c2ecff", 1.51)


def desk(c=(0, 0, 0.72), w=1.8, d=0.88, m="wood"):
    x, y, z = c
    box(None, c, (w, d, 0.071), m, 0.011)
    for s in (-1, 1):
        box(
            None,
            (x + s * (w * 0.5 - 0.085), y, z / 2),
            (0.088, d - 0.13, z),
            "walnut" if m == "wood" else "steel",
            0.008,
        )


def chair(a):
    p = a.root
    box(p, (0, 0.155, 1.189), (0.46, 0.094, 0.71), "leather", 0.041)
    box(p, (0, -0.08, 0.751), (0.462, 0.46, 0.09), "leather", 0.04)
    for s in (-1, 1):
        for k in (-1, 1):
            cyl(p, (s * 0.2, k * 0.165 - 0.08, 0.33), 0.015, 0.4, "steel")
