"""石室と通路、鉄籠の松明。"""

import random
from math import cos, pi, sin

import kit as K
from joinery import keys, size, surface, turn, wood
from stage import ball, box, cyl, light, line, loft, rgb, ring


def torch(x, y, z, seed=1, power=86):
    p = K.empty((x, y, z))
    iron = surface("iron")
    cyl(p, (0, 0, -0.26), 0.032, 0.54, wood("dark"), 0.047)
    cyl(p, (0, 0, -0.078), 0.05, 0.148, iron, 0.095)
    for i in range(8):
        a = i * pi / 4
        line(
            p,
            [(r * sin(a), r * cos(a), h) for r, h in [(0.055, -0.135), (0.112, 0.072), (0.111, 0.106)]],
            0.008,
            iron,
        )
    for h, r in [(-0.07, 0.075), (0, 0.095), (0.058, 0.105)]:
        ring(p, (0, 0, h), r, 0.009, iron)
    for i in range(5):
        f = K.empty((0.047 * sin(i * 2), 0.04 * cos(i * 2), 0.01), p)
        loft(
            f,
            [
                (0, 0, 0),
                (0.024, 0.048, 0.041),
                (0.125, 0.052, 0.05),
                (0.19, 0.022, 0.023, 0.042, 0.01),
                (0.3, 0.012, 0.007, -0.018, 0),
                (0.367, 0, 0, 0.009, 0.01),
            ],
            K.glow(
                "torch" + str(i),
                rgb(["ff7208", "ffc02c", "ff4704", "ff9908", "ffdc6c"][i]),
                [4, 8, 3, 6, 9][i],
            ),
            n=9,
        )
        size(
            f,
            *[
                (
                    j / 10,
                    (
                        1,
                        1,
                        (0.77 + 0.24 * sin(2.57 * j + seed + i) + 0.15 * sin(j + i * 4))
                        * (1 if i % 2 else 0.7),
                    ),
                )
                for j in range(70)
            ]
        )
        turn(f, *[(j / 8, (0.09 * sin(j + seed), 0.24 * sin(2 * j + seed + i), 0)) for j in range(57)])
    l = light((x, y - 0.09, z + 0.21), (0, 0, 0), power, "ff882b", kind="POINT")
    l.data.shadow_soft_size = 0.23
    keys(
        l.data,
        "energy",
        *[(j / 9, power * (1 + 0.1 * sin(j + seed) + 0.09 * cos(2.4 * j + seed))) for j in range(65)]
    )


def room(hall=False, treasure=False, casting=False):
    rng = random.Random(57)
    rock = surface("rock")
    moss = surface("moss")
    width = 1.73 if hall else 4.36
    back = 13 if hall else 2.6
    box(None, (0, 3, -0.154), (10, 18, 0.26), "20232a")
    for i in range(-8, 27 if hall else 6):
        for j in range(-3 if hall else -7, 4 if hall else 7):
            x = j * 0.73 + (i % 2) * 0.365
            y = i * 0.51
            box(
                None,
                (x, y, -0.071 + rng.uniform(-0.003, 0.001)),
                (0.725, 0.505, 0.14),
                rock,
                rng.uniform(0.009, 0.021),
            )
            if rng.random() < 0.32:
                for k in range(11):
                    ball(
                        None,
                        (x - 0.365 + rng.uniform(-0.035, 0.035), y + rng.uniform(-0.19, 0.19), 0),
                        (rng.uniform(0.012, 0.034), rng.uniform(0.023, 0.062), rng.uniform(0.003, 0.009)),
                        moss,
                        n=8,
                    )
    for side in (-1, 1, 0):
        wall = K.empty((side * width, 0, 0) if side else (0, back, 0))
        wall.rotation_euler.z = -side * pi / 2
        for i in range(11):
            for j in range(-18 if hall and side > 0 else -7, 19 if hall and side < 0 else 7):
                a = j * 0.78 + 0.39 * (i % 2)
                if side and not -4 < a * -side < back + 0.5 and not hall:
                    continue
                box(
                    wall,
                    (a, 0.1 + rng.uniform(-0.028, 0.028), 0.198 + i * 0.398),
                    (0.776, 0.24, 0.393),
                    rock,
                    rng.uniform(0.012, 0.04),
                )
    for y in ([-3.4, -1.2, 1.3, 3.8, 6.3, 8.8, 11.3] if hall else [2.15]):
        r = 1.52 if hall else 1.65
        for s in [-1, 1]:
            for i in range(6):
                box(None, (s * r, y, 0.171 + 0.344 * i), (0.405, 0.44, 0.341), rock, 0.018)
            for z in [0.1, 1.97, 2.09]:
                box(None, (s * r, y, z), (0.548, 0.555, 0.11), rock, 0.013)
            if not hall or y in (1.3, 6.3, 11.3):
                torch(s * r, y - 0.36, 1.26, s + int(y), 108)
        for i in range(17):
            a = (i + 0.5) * pi / 17
            box(
                None,
                (r * cos(a), y, 2.14 + r * sin(a)),
                (0.43, 0.486, 0.29 if hall else 0.317),
                rock,
                0.019,
                (0, -a, 0),
            )
    box(None, (0, back / 2, 4.07), (8, back + 12, 0.38), "26303d")
    if not hall:
        # 奥の格子窓
        box(None, (0, 2.397, 1.72), (1.03, 0.15, 2.06), "101521", 0.03)
        for i in range(-3, 4):
            box(None, (i * 0.13, 2.30, 1.74), (0.099, 0.011, 1.72), K.glow("blue", rgb("294568"), 0.7))
        for z in [1.12, 1.74, 2.35]:
            box(None, (0, 2.28, z), (0.94, 0.07, 0.039), "steel")
        box(None, (0, 2.28, 0.753), (1.22, 0.4, 0.17), rock, 0.024)
    for i in range(130):
        x, y = rng.uniform(-2.2, 2.2), rng.uniform(-1.7, 2)
        if abs(x) < 0.57 and abs(y) < 0.44:
            continue
        r = rng.uniform(0.004, 0.041)
        ball(None, (x, y, 0.002), (r, r * 0.67, r * 0.51), rock if i % 3 else moss, n=7)
    if treasure:
        for x, y in [(-0.81, -0.52), (0.99, -0.58), (1.54, 0.11), (-1.65, 0.56), (0.66, 0.68)]:
            for i in range(54):
                dx, dy = rng.gauss(0, 0.16), rng.gauss(0, 0.093)
                z = 0.001
                for k in range(1 if i > 8 else rng.randint(3, 14)):
                    cyl(
                        None,
                        (x + dx, y + dy, z),
                        0.032,
                        0.008,
                        surface("bronze"),
                        0.03,
                        r=(0, 0, rng.random()),
                        n=16,
                    )
                    if k % 3 == 0:
                        ring(None, (x + dx, y + dy, z + 0.008), 0.024, 0.0018, "gold")
                    z += 0.0083
            for i in range(4):
                cyl(
                    None,
                    (x + rng.uniform(-0.13, 0.15), y - 0.12, 0.013),
                    0.049,
                    0.046,
                    "teal" if i % 2 else "wine",
                    0.021,
                    (0.44, 0, i),
                    6,
                )
    light(
        (1.0, -1.84, 2.76) if casting else (-0.97, -1.55, 1.76),
        (0, 0, 0.35),
        132 if not hall else 44,
        "ffbf80",
        1.26,
    )
    light((1.48, -0.86, 1.2), (0, 0, 0.45), 59 if not hall else 25, "92c9ff", 1.1)
    light((0.58, 1.5, 2.45), (0, 0, 0.47), 192, "6ab8ff", 1.02)
    if hall:
        light((-0.37, -0.32, 3.58), (0, 0, 0.18), 1900, "ffe7bb", 0.15, "SPOT", 33)
        light((0, 8, 2.7), (0, 6, 1), 287, "539aff", 2)


def foreground():
    """引きの画角で足元まで写る場面の敷石。"""
    rock = surface("rock")
    for i in range(-13, -8):
        for j in range(-5, 6):
            x = j * 0.73 + (i % 2) * 0.365
            box(None, (x, i * 0.51, -0.071), (0.725, 0.505, 0.14), rock, 0.015)
