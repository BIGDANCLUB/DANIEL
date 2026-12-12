"""手に持つ道具と卓上の器。"""

from math import cos, pi, sin, tau
from random import Random

import kit as K

import landscape as L
from landscape import ball, box, cyl, grid, lathe, line, mat, ring, stroke


@L.cel
def bucket(a, s):
    c = (0.35 * s, -0.195, 0.919)
    a.reach(s, 1, (c[0], c[1] + 0.023, c[2] + 0.034), (s * 0.267, -0.065, 1.019), pose=(0.4, 0, 0))
    p = K.empty(c, a.chest)
    line(p, [(0.166 * cos(i * pi / 20), 0, 0.207 * sin(i * pi / 20) - 0.199) for i in range(21)], 0.013, "wood")
    cyl(p, (0, 0, -0.53), 0.125, 0.303, "b8743a", 0.169)
    for z, r in ((-0.525, 0.127), (-0.44, 0.139), (-0.291, 0.162), (-0.228, 0.169)):
        ring(p, (0, 0, z), r, 0.015, "wood")
    for j in range(14):
        t = tau * j / 14
        line(p, [(r * sin(t), r * cos(t), z) for r, z in ((0.125, -0.53), (0.171, -0.23))], 0.003, "wood")
    cyl(p, (0, 0, -0.23), 0.155, 0.007, "sea")
    for i in range(3):
        ring(p, (0, 0, -0.221), 0.05 + 0.03 * i, 0.002, "sky")
    return p


def eave_fire(end):
    """火先と芯を一緒に揺らし、火の粉は少しずつ風に流す。"""
    fire = K.empty((0.209, 0.173, 2.022))
    orange, yellow, white = [K.glow("flame." + c, L.rgb(c), 1.2) for c in ("ff4813", "ffac14", "ffed82")]
    for j, (x, h) in enumerate(((-0.143, 0.283), (0.132, 0.336), (0, 0.506))):
        p = K.empty((x, -0.03 * j, 0), fire)
        for size, y, m in ((1, 0, orange), (0.72, -0.105, yellow), (0.43, -0.183, white)):
            profile = [
                (z * size, r * size, r * size * 0.48, 0, dx * size, y)
                for z, r, dx in (
                    (0, 0.02, 0),
                    (0.055, 0.19, 0),
                    (0.2, 0.274, 0),
                    (0.36, 0.245, 0.02),
                    (0.54, 0.147, 0.064),
                    (0.73, 0.086, 0.014),
                    (0.86, 0.044, 0.016),
                    (1, 0.001, 0.104),
                )
            ]
            lathe(p, profile, m, 24)
        for f in range(1, end + 3, 2):
            t = 0.47 * f + 2.1 * j
            K.key_scale(p, f, (h * (1 - 0.11 * sin(t)), h, h * (1 + 0.147 * sin(t))))
            K.key_rot(p, f, (0, 0.19 * cos(t * 0.73) + 0.08 * (j - 1), 0))
    rng = Random(16)
    for start in range(-15, end - 6, 2):
        x = rng.uniform(-0.21, 0.21)
        r = rng.uniform(0.011, 0.024)
        spark = ball(fire, (0, 0, 0), 1, rng.choice((yellow, orange)), (0, 0.46, 0))
        for age in (0, 4, 10, 15, 19):
            u = age / 19
            K.key_loc(spark, start + age, (x + u * 0.27 + 0.047 * sin(age * 0.5), -0.13, 0.11 + u * 0.67))
            K.key_scale(spark, start + age, tuple(r * sin(pi * u) * k for k in (1, 1, 1.91)))
    K.key_scale(fire, 1, 0.79)
    K.key_scale(fire, 12, 1)
    K.key_scale(fire, end - 5, 1)
    K.key_scale(fire, end, 0.0001)


def twinkle(parent, pos, f, r):
    p = K.empty(pos, parent)
    for angle, size in ((0, 1), (pi / 2, 0.73)):
        lathe(
            p,
            [(-size, 0.001), (-0.21, 0.09), (-0.086, 0.174), (0, 0.291), (0.086, 0.174), (0.21, 0.09), (size, 0.001)],
            "fffdeb",
            12,
        ).rotation_euler.y = angle
    for dt, scale in ((-5, 0.001), (0, 1), (3, 0.6), (8, 0.001)):
        K.key_scale(p, f + dt, scale * r)
        K.key_rot(p, f + dt, (0, dt * 0.054, 0))


@L.cel
def water_jar(x, land, shine):
    p = K.empty((x, -1.29, 0))
    lathe(
        p,
        [
            (0.01, 0.24),
            (0.075, 0.23),
            (0.164, 0.318),
            (0.367, 0.425),
            (0.54, 0.453),
            (0.651, 0.43),
            (0.746, 0.36),
            (0.79, 0.356),
            (0.84, 0.393),
            (0.852, 0.357),
            (0.769, 0.328),
        ],
        "dish.246369",
    )
    for z, r, w, m in (
        (0.04, 0.242, 0.022, "gold"),
        (0.449, 0.44, 0.009, "gold"),
        (0.623, 0.437, 0.009, "gold"),
        (0.75, 0.362, 0.014, "gold"),
        (0.834, 0.375, 0.033, "jade"),
        (0.853, 0.388, 0.01, "light"),
    ):
        ring(p, (0, 0, z), r, w, m)
    line(
        p,
        [(0.455 * sin(t), -0.455 * cos(t), 0.536 + 0.054 * cos(12 * t)) for t in (i * tau / 144 for i in range(144))],
        0.009,
        "light",
        True,
    )
    for s in (-1, 1):
        ball(p, (s * 0.39, 0, 0.693), (0.064, 0.064, 0.059), "gold")
        ring(p, (s * 0.459, 0, 0.621), 0.078, 0.015, "gold").rotation_euler.y = pi / 2
    cyl(p, (0, 0, 0.796), 0.352, 0.027, "46d5f8")
    for i in range(3):
        ripple = line(
            p, [(0.302 * cos(t), 0.302 * sin(t), 0) for t in (j * 0.12 + i * 2.4 for j in range(34))], 0.009, "d4ffff"
        )
        ripple.location.z = 0.827
        for f in range(land, shine + 24, 3):
            K.key_scale(ripple, f, 0.31 + 0.31 * i + 0.059 * sin(0.41 * (f - land) - i))
    twinkle(p, (-0.15, -0.095, 0.883), shine, 0.14)
    twinkle(p, (0.16, 0.083, 0.86), shine + 4, 0.093)
    for dt, z, w, h in (
        (-11, 0.46, 0.0001, 0.0001),
        (-6, 0.33, 0.94, 1),
        (0, 0, 1.025, 0.94),
        (3, 0, 1, 1.035),
        (6, 0, 1, 1),
    ):
        K.key_loc(p, land + dt, (x, -1.29, z))
        K.key_scale(p, land + dt, (w, w, h))


@L.cel
def parcel(a):
    p = a.chest
    for s in (-1, 1):
        a.reach(s, 1, (s * 0.261, -0.357, 1.017), (s * 0.30, -0.09, 1.014), pose=(0.15, s * 1.47, 0))
    box(p, (0, -0.355, 1.136), (0.459, 0.357, 0.33), "ae6334", 0.012)
    for s in (-1, 1):
        for h in (1.012, 1.265):
            box(p, (0, -0.355, h), (0.477, 0.376, 0.041), "wood", 0.006)
        box(p, (0.139 * s, -0.355, 1.136), (0.024, 0.39, 0.36), "stone", 0.005)
    box(p, (0, -0.355, 1.136), (0.497, 0.029, 0.367), "stone", 0.004)


@L.cel
def bundle(a):
    p = a.chest
    ball(p, (0.214, 0.152, 1.317), (0.221, 0.235, 0.236), "884435")
    for j in (-1, 1):
        stroke(
            p,
            [(0.214, 0.156, 1.353, 0.062), (0.198, -0.08, 1.351, 0.057), (0.236 + j * 0.05, -0.245, 1.228, 0.021)],
            "984a33",
        )
    a.reach(1, 1, (0.215, -0.229, 1.254), (0.305, -0.108, 1.065))
    for i in range(4):
        ring(p, (0.214, 0.152, 1.317), 0.222, 0.004, "d4955e", 1.06).rotation_euler.x = i * pi / 4


@L.cel
def cradle(start):
    p = K.empty((0, -0.82, 0.89))
    K.show(p, start)
    for s in (-1, 1):
        box(p, (s * 0.195, 0, -0.48), (0.049, 0.49, 0.85), "wood", 0.014)
    lathe(
        p,
        [(-0.202, 0.15, 0.25), (-0.16, 0.21, 0.329), (-0.034, 0.26, 0.397), (0, 0.25, 0.387), (-0.04, 0.218, 0.35)],
        "bc6943",
    )
    for j in range(9):
        r = 0.198 + j * 0.007
        ring(p, (0, 0, -0.169 + j * 0.018), r, 0.006, "gold", 1.55)
    ball(p, (0, 0, -0.055), (0.24, 0.377, 0.096), "cream")
    ball(p, (0, -0.094, 0.036), (0.15, 0.232, 0.12), "7ebfc4")
    for s in (-1, 1):
        stroke(
            p,
            [(0.132 * s, 0.018, 0.091, 0.025), (0, -0.091, 0.153, 0.026), (-0.131 * s, -0.194, 0.071, 0.02)],
            "cream",
            0.36,
        )
    ball(p, (0, 0.142, 0.069), (0.127, 0.13, 0.118), "red")
    ball(p, (0, 0.118, 0.104), (0.106, 0.11, 0.099), "ffd1a6")
    for s in (-1, 1):
        stroke(
            p,
            [(0.025 * s, 0.102, 0.203, 0.002), (0.045 * s, 0.095, 0.199, 0.003), (0.064 * s, 0.1, 0.185, 0.001)],
            "wood",
        )
        ball(p, (0.061 * s, 0.068, 0.17), (0.02, 0.012, 0.007), "ff957a")
    ball(p, (0, 0.06, 0.185), 0.008, "rose")
    for x in (-0.226, 0.226):
        stroke(
            p,
            [
                (x, -0.045, 0.185, 0.02),
                (x + 0.042, 0.013, 0.252, 0.02),
                (x, 0.045, 0.286, 0.017),
                (x - 0.043, 0.014, 0.26, 0.013),
            ],
            "gold",
        )
        ball(p, (x, -0.075, 0.171), 0.015, "gold")


def dining():
    q = K.empty((0, -0.62, 0.907))
    for s in (-1, 1):
        for t in (-1, 1):
            box(q, (s * 0.974, t * 0.289, -0.483), (0.074, 0.076, 0.866), "wood", 0.009)
    for z, w, d, h, m in (
        (-0.105, 2.02, 0.686, 0.086, "lacquer"),
        (-0.066, 2.06, 0.69, 0.021, "gold"),
        (-0.026, 2.18, 0.749, 0.052, "wood"),
    ):
        box(q, (0, 0, z), (w, d, h), m, 0.008)
    return q


# 天板 → 膳 → 器の底。びんの口・滴・波紋・さじの先も同じ座標を使う。
BASE = 0.932
BOWL = (0, -0.48, BASE)
LIQUID = BASE + 0.081
CHINA = "dish.fff6df"


def place(x, y, radius, squash=1):
    p = K.empty((x, y, BASE))
    ball(p, (0.006, 0.003, 0.001), (radius, radius * squash, 0.002), "891825")
    return p


def plate(x, y, radius, squash, china):
    p = place(x, y, radius, squash)
    lathe(
        p,
        [
            (z, radius * r, radius * r * squash)
            for z, r in [(0, 0.52), (0.009, 0.78), (0.024, 1), (0.029, 0.99), (0.018, 0.76), (0.014, 0.001)]
        ],
        china,
    )
    ring(p, (0, 0, 0.028), radius, 0.002, "gold" if china == CHINA else china, squash)
    ring(p, (0, 0, 0.024), radius * 0.89, 0.0016, "teal" if china == CHINA else china, squash)
    return p


def steamer():
    p = place(-0.187, -0.652, 0.114)
    lathe(p, [(0, 0.106), (0.006, 0.112), (0.078, 0.112), (0.081, 0.107), (0.08, 0.102), (0.029, 0.102)], "da8940")
    cyl(p, (0, 0, 0.027), 0.103, 0.006, "965023")
    for z in (0.008, 0.06, 0.076):
        ring(p, (0, 0, z), 0.112, 0.004, "ffcb6a")
    for i in range(21):
        t = tau * i / 21
        line(p, [(0.112 * cos(t), 0.112 * sin(t), z) for z in (0.013, 0.055)], 0.0013, "a85429")
    for j in range(3):
        a = tau * j / 3 - pi / 2
        bun = K.empty((0.051 * cos(a), 0.051 * sin(a), 0.034), p)
        # 小籠包のひだを頂点の結び目へ巻き込む。
        rows = []
        for z, r, fold in [
            (0, 0.022, 0),
            (0.008, 0.035, 0),
            (0.026, 0.043, 0.001),
            (0.042, 0.041, 0.002),
            (0.056, 0.032, 0.003),
            (0.068, 0.017, 0.003),
            (0.076, 0.014, 0.003),
            (0.078, 0.011, 0.002),
            (0.071, 0.002, 0),
        ]:
            row = []
            for i in range(80):
                t = tau * i / 80
                w = r + fold * cos(10 * t)
                row.append((w * cos(t + 9 * z), w * sin(t + 9 * z), z))
            rows.append(row)
        grid(bun, rows, "dish.ffe6b9", True)
        for i in range(10):
            t = tau * i / 10 + pi / 10
            stroke(
                bun,
                [
                    (r * cos(t + 9 * z), r * sin(t + 9 * z), z, w)
                    for r, z, w in [(0.041, 0.035, 0), (0.034, 0.05, 0.0013), (0.015, 0.067, 0.0014), (0.012, 0.078, 0)]
                ],
                "c17c44",
            )
        ball(bun, (0, 0, 0.072), (0.006, 0.006, 0.003), "b56733")


def greens(china):
    p = plate(0.018, -0.681, 0.086, 1, china)
    for i in range(11):
        t = i * 2.36 + 0.45 * sin(i * 5)
        leaf = K.empty((0.008 * cos(i), 0.009 * sin(2 * i), 0.022 + i * 0.0023), p)
        leaf.rotation_euler.z = t
        stem = "beeb50" if i % 2 else "8ecd39"
        stroke(leaf, [(-0.047, 0, 0.004, 0.005), (0.009, 0, 0.011, 0.009), (0.055, 0, 0.008, 0.003)], stem)
        ball(leaf, (0.038, 0, 0.012), (0.032, 0.021, 0.011), "dish.58ac32" if i % 2 else "dish.178144", (0, -0.17, 0))
        stroke(leaf, [(0.013, 0, 0.019, 0.0025), (0.04, 0, 0.023, 0.002), (0.069, 0, 0.022, 0)], stem)
    for i in range(5):
        t = i * 2.4
        ball(p, (0.038 * cos(t), 0.035 * sin(t), 0.065), (0.014, 0.004, 0.004), "dish.f8491e", (0, 0.1, t + 0.5))


def roast(china):
    p = plate(0.205, -0.716, 0.098, 0.723, china)
    # 焼き目、脂身、身の三層。斜めに重ねて盛る。
    for i in range(5):
        q = K.empty((0.026 * (i - 2), 0.005 * sin(1.5 * i), 0.031 + 0.002 * i), p)
        q.rotation_euler = (0, -0.30, -0.38)
        for z, r, d, m in [
            (0, 0.026, 0.051, "81232a"),
            (0.004, 0.024, 0.049, "dish.d9532d"),
            (0.007, 0.02, 0.044, "ffcc88"),
            (0.009, 0.018, 0.04, "dish.eb7650"),
        ]:
            ball(q, (0, 0, z), (r, d, 0.007), m)
        stroke(q, [(-0.012, -0.013, 0.015, 0), (-0.004, 0.001, 0.017, 0.002), (-0.007, 0.03, 0.015, 0)], "fff0b3")
        ball(q, (0.006, 0.016, 0.017), (0.002, 0.005, 0.001), "cream", (0, 0, 0.75))


def rice(china):
    p = place(0.214, -0.388, 0.078)
    lathe(
        p,
        [
            (0, 0.035),
            (0.014, 0.035),
            (0.025, 0.055),
            (0.053, 0.074),
            (0.077, 0.079),
            (0.08, 0.077),
            (0.076, 0.073),
            (0.04, 0.05),
        ],
        china,
    )
    for z, r in [(0.012, 0.036), (0.058, 0.076), (0.076, 0.079)]:
        ring(p, (0, 0, z), r, 0.0027, "teal" if china == CHINA else china)
    ball(p, (0, 0, 0.073), (0.074, 0.074, 0.044), "fffef7")
    rand = Random(42)
    for i in range(90):
        t = i * 2.4
        z = i / 90
        r = 0.071 * (1 - z * z) ** 0.5
        ball(
            p,
            (r * cos(t), r * sin(t), 0.076 + 0.041 * z),
            (0.005, 0.009, 0.005),
            "fffdf6" if i % 4 else "ffe6c6",
            (0, rand.uniform(-0.6, 0.6), rand.random() * pi),
        )
    for j in range(6):
        t = j * 2.4
        ball(p, (0.015 * cos(t), 0.015 * sin(t), 0.122), (0.002, 0.005, 0.002), "wood", (0, 0, t))


def tea(china):
    p = plate(-0.23, -0.44, 0.072, 1, china)
    lathe(p, [(0.018, 0.024), (0.028, 0.027), (0.045, 0.045), (0.083, 0.054), (0.086, 0.05), (0.038, 0.03)], china)
    ring(p, (0, 0, 0.084), 0.053, 0.0025, "gold" if china == CHINA else china)
    cyl(p, (0, 0, 0.069), 0.047, 0.004, "b96b18")
    ball(p, (-0.022, 0.018, 0.074), (0.013, 0.003, 0.001), "glint", (0, 0, 0.5))


def sticks(china):
    p = K.empty((0, -0.825, BASE))
    silver = china == "silver"
    box(p, (-0.122, 0, 0.012), (0.028, 0.075, 0.024), "jade", 0.007)
    for i in (-1, 1):
        y = i * 0.013
        m = china if silver else "34182a"
        stroke(p, [(-0.203, y, 0.036, 0.0045), (-0.1, y, 0.03, 0.005), (0.2, y, 0.009, 0.008)], m)
        for x in (0.129, 0.143, 0.188):
            ring(p, (x, y, 0.009 + 0.07 * (0.2 - x)), 0.007, 0.0018, "gold").rotation_euler.y = pi / 2
        line(p, [(-0.185, y - 0.002, 0.039), (0.191, y - 0.004, 0.015)], 0.0013, "glint" if silver else "e99c60")


@L.cel
def meal(beat=None, uncover=None):
    china = "silver" if beat is not None else CHINA
    root = K.empty(name="banquet")
    old = set(K.bpy.data.objects)
    tray(china)
    soup(china, beat, uncover)
    for o in set(K.bpy.data.objects) - old:
        if not o.parent:
            o.parent = root
    return root


@L.cel
def lot_tray(table, pick):
    from motion import picking_hand

    box(table, (0, 0, 0.016), (0.489, 0.353, 0.032), "c3291b", 0.014)
    for s in (-1, 1):
        for z, w, m in ((0.037, 0.02, "941820"), (0.05, 0.018, "e94524"), (0.062, 0.006, "gold")):
            box(table, (s * 0.238, 0, z), (w, 0.352, w * 1.43), m, 0.002)
            box(table, (0, s * 0.169, z), (0.49, w, w * 1.43), m, 0.002)
        box(table, (0, s * 0.069, 0.044), (0.435, 0.013, 0.024), "gold", 0.003)
    for i in range(-2, 3):
        tag = K.empty((i * 0.085, 0, 0.064), table)
        box(tag, (0, 0, 0), (0.066, 0.24, 0.016), "176149", 0.006)
        box(tag, (0, 0, 0.007), (0.061, 0.235, 0.005), "41b87a", 0.002)
        for s in (-1, 1):
            box(tag, (s * 0.027, 0, 0.01), (0.002, 0.22, 0.001), "light")
            box(tag, (0, s * 0.11, 0.01), (0.056, 0.002, 0.001), "light")
        ring(tag, (0, 0.089, 0.011), 0.01, 0.003, "gold")
        box(tag, (0, -0.086, 0.011), (0.018, 0.018, 0.002), "gold", rot=(0, 0, pi / 4))
        # 篆書風の飾り。縦書きの二字を一枚ごとに少しずつ変える。
        for j, y in enumerate((0.034, -0.03)):
            k = (i + 2 + 2 * j) % 5
            for u in (-1, 0, 1):
                w = 0.011 if u == k % 3 - 1 else 0.018
                offset = 0.014 * u
                if k in (1, 3) and u == -1:
                    offset = 0
                line(tag, [(-w, y + offset, 0.011), (w, y + 0.014 * u + 0.003, 0.011)], 0.0024, "ink")
            d = (k - 2) * 0.004
            line(tag, [(d, y + 0.022, 0.011), (-d, y - 0.021, 0.011), (-d - 0.008, y - 0.018, 0.011)], 0.0027, "ink")
            if k in (0, 2):
                line(tag, [(0.015, y + 0.014, 0.011), (0.015, y - 0.013, 0.011)], 0.002, "ink")
        if i == 0:
            chosen = tag
    # 指先を軸に札だけを返し、裏の金の花紋を見せる。
    for s in (-1, 1):
        box(chosen, (s * 0.027, 0, -0.008), (0.003, 0.22, 0.002), "gold")
        box(chosen, (0, s * 0.11, -0.008), (0.056, 0.003, 0.002), "gold")
        box(chosen, (0, s * 0.072, -0.009), (0.018, 0.018, 0.002), "gold", rot=(0, 0, pi / 4))
    for i in range(8):
        t = i * tau / 8
        ball(chosen, (0.012 * sin(t), 0.019 * cos(t), -0.009), (0.005, 0.012, 0.002), "light", (0, 0, -t))
    ball(chosen, (0, 0, -0.012), 0.008, "gold")
    grip = K.empty(parent=table)
    pivot = K.empty((-0.015, 0, 0), grip)
    chosen.parent = pivot
    chosen.location = (0.015, 0, 0)
    K.key_rot(pivot, pick, (0, 0, 0))
    K.key_rot(pivot, pick + 12, (0, -pi, 0))
    hand = picking_hand(grip)
    for dt, pos in (
        (-30, (0.78, 0.067, 0.49)),
        (-21, (0.148, 0.031, 0.184)),
        (-13, (0, 0.018, 0.043)),
        (-9, (0, 0, 0)),
    ):
        K.key_loc(hand, pick + dt, pos)
    for dt, z, tilt in ((-9, 0.064, 0), (-4, 0.12, 0.1), (0, 0.195, 0.33), (5, 0.182, 0.29), (22, 0.194, 0.37)):
        K.key_loc(grip, pick + dt, (0.023 if dt >= 5 else 0, -0.09 * tilt, z))
        K.key_rot(grip, pick + dt, (tilt, -0.58 * tilt, 0.31 * tilt))
    twinkle(chosen, (-0.039, -0.081, 0.016), pick, 0.032)
    twinkle(chosen, (0.037, 0.031, -0.016), pick + 13, 0.026)


def tray(china):
    q = K.empty((0, -0.58, 0.907))
    box(q, (0, 0, 0.012), (0.687, 0.602, 0.025), "c3291b", 0.012)
    for s in (-1, 1):
        for z, w, m in [(0.026, 0.018, "93141b"), (0.043, 0.012, "eb4024"), (0.052, 0.004, "gold")]:
            box(q, (s * 0.335, 0, z), (w, 0.595, w * 1.6), m, 0.002)
            box(q, (0, s * 0.292, z), (0.68, w, w * 1.6), m, 0.002)
    steamer()
    rice(china)
    greens(china)
    roast(china)
    tea(china)
    sticks(china)


def tarnish(beat):
    # 銀の反射ごと黒くする。手前の縁から左右と高台へ広げ、残りの銀器と対比。
    m = mat("silver").copy()
    s = L.Shader(m)
    d = s.node(
        "VectorMath", s.node("NewGeometry").outputs["Position"], (0, BOWL[1] - 0.105, LIQUID), operation="DISTANCE"
    ).outputs[1]
    threshold = s.node("MapRange", d, 0, 0.01, 1, 0)
    for f, r in ((beat, -0.015), (beat + 11, 0.082), (beat + 27, 0.22)):
        for i, k in ((1, r), (2, r + 0.014)):
            a = threshold.inputs[i]
            a.default_value = k
            a.keyframe_insert("default_value", frame=f)
    emission = s.tree.nodes["Material Output"].inputs["Surface"].links[0].from_node
    surface = emission.inputs["Color"]
    s.link(s.mix(surface.links[0].from_socket, (*L.rgb("100e1c"), 1), threshold.outputs[0], "MIX"), surface)
    return m


def soup(china, beat, uncover):
    p = place(*BOWL[:2], 0.097)
    m = china if beat is None else tarnish(beat)
    edge = "gold" if beat is None else m
    lathe(
        p,
        [
            (0, 0.05),
            (0.013, 0.05),
            (0.021, 0.071),
            (0.036, 0.088),
            (0.06, 0.1),
            (0.088, 0.108),
            (0.094, 0.111),
            (0.096, 0.106),
            (0.089, 0.101),
            (0.046, 0.088),
            (0.023, 0.001),
        ],
        m,
        80,
    )
    for z, r in ((0.009, 0.051), (0.088, 0.108), (0.096, 0.109)):
        ring(p, (0, 0, z), r, 0.003, edge)
    if beat is None:
        ring(p, (0, 0, 0.076), 0.105, 0.004, "teal")
        for i in range(14):
            t = i * tau / 14
            for j in (-1, 1):
                ball(
                    p,
                    (0.099 * cos(t + j * 0.049), 0.099 * sin(t + j * 0.049), 0.056),
                    (0.002, 0.005, 0.012),
                    "teal",
                    (j * 0.5, 0.41, t),
                )
    # 蓋は開けて横へ。碗と揃いの二重の縁と玉のつまみ。
    lid = place(0.222, -0.561, 0.094, 0.94)
    lid.rotation_euler.x = 0.23
    lid.location.z += 0.021
    if uncover:
        K.key_loc(lid, uncover)
        K.key_rot(lid, uncover)
        K.key_loc(lid, uncover - 1, (0, BOWL[1], BASE + 0.096))
        K.key_rot(lid, uncover - 1, (0, 0, 0))
    lathe(lid, [(0, 0.105), (0.006, 0.106), (0.016, 0.099), (0.034, 0.07), (0.044, 0.028), (0.045, 0.001)], china)
    for z, r in ((0.003, 0.106), (0.011, 0.102), (0.045, 0.026)):
        ring(lid, (0, 0, z), r, 0.0025, "gold" if beat is None else china)
    ring(lid, (0, 0, 0.027), 0.083, 0.004, "teal" if beat is None else china)
    ball(lid, (0, 0, 0.061), (0.019, 0.019, 0.018), "jade" if beat is None else china)
    cyl(p, (0, 0, 0.071), 0.1, LIQUID - BASE - 0.071, "df7918")
    # 澄んだ琥珀色のスープに青ねぎ、花にんじんと油の照り。
    for i in range(14):
        t = i * tau / 14 + 0.49
        x, y = (0.057 + 0.018 * sin(i)) * cos(t), 0.071 * sin(t)
        if i % 4:
            ring(p, (x, y, 0.083), 0.006, 0.0025, "75b832" if i % 2 else "259348", 0.74)
        else:
            for j in range(5):
                a = tau * j / 5
                ball(
                    p, (x + 0.009 * cos(a), y + 0.009 * sin(a), 0.083), (0.009, 0.006, 0.003), "dish.ff551d", (0, 0, a)
                )
            ball(p, (x, y, 0.085), (0.005, 0.005, 0.002), "light")
    for a in (0.2, 1.32, 3.4, 5.1):
        stroke(
            p,
            [(0.09 * cos(a + i * 0.11), 0.09 * sin(a + i * 0.11), 0.082, 0.0021 * sin(pi * i / 5)) for i in range(6)],
            "glint",
        )
    return p


@L.cel
def spill(start, vanish=False):
    x, y, _ = BOWL
    if not vanish:
        for j in range(3):
            f = start + j * 7
            drop = K.empty((x, y, LIQUID + 0.194))
            ball(drop, (0, 0, 0), (0.012, 0.012, 0.018), "dish.9621dc")
            ball(drop, (-0.004, -0.01, 0.006), 0.0035, "glint")
            for i in range(9):
                K.key_loc(drop, f + i, (x, y, LIQUID + 0.194 * (1 - (i / 8) ** 2)))
            K.show(drop, f, f + 9)
            rip = ring(None, (x, y, LIQUID + 0.003), 0.018, 0.0008, "ffe7a0")
            K.key_scale(rip, f + 7, 0.0001)
            K.key_scale(rip, f + 8, 1)
            K.key_scale(rip, f + 15, 3.4)
            K.key_scale(rip, f + 16, 0.0001)
    # 混じる毒は細い渦だけ残し、液面の下へ消す。
    swirl = K.empty((x, y, LIQUID + 0.003))
    for s in (-1, 1):
        stroke(
            swirl,
            [
                (s * 0.0019 * i * cos(0.27 * i), s * 0.0019 * i * sin(0.27 * i), 0, 0.003 * sin(pi * i / 27))
                for i in range(28)
            ],
            "9523bf",
            0.45,
        )
    for f, k in [(start + 7, 0.001), (start + 18, 0.58), (start + 32, 1.16), (start + 41, 1.34)]:
        K.key_scale(swirl, f, k)
        K.key_rot(swirl, f, (0, 0, 0.15 * (f - start)))
    K.key_loc(swirl, start + 30)
    K.key_loc(swirl, start + 41, (x, y, LIQUID - 0.01))


@L.cel
def vial(a, beat):
    p = K.empty(name="vial")
    p.scale = (0.68,) * 3
    lathe(
        p,
        [
            (0, 0.024),
            (0.014, 0.028),
            (0.023, 0.019),
            (0.077, 0.019),
            (0.098, 0.047),
            (0.13, 0.061),
            (0.176, 0.053),
            (0.199, 0.032),
            (0.203, 0.001),
        ],
        "dish.602584",
    )
    for h, r in ((0.009, 0.028), (0.065, 0.02), (0.097, 0.046), (0.18, 0.053)):
        ring(p, (0, 0, h), r, 0.003, "gold")
    # 白い髑髏の印
    ball(p, (0, -0.06, 0.141), (0.027, 0.007, 0.025), "white")
    box(p, (0, -0.061, 0.117), (0.025, 0.01, 0.019), "white", 0.003)
    for s in (-1, 1):
        ball(p, (s * 0.011, -0.067, 0.142), 0.008, "ink")
    tip = (0, BOWL[1], LIQUID + 0.194)
    path = [
        (1, (0.135, -0.248, 1.413), 3.08),
        (beat - 16, (0.089, -0.395, 1.368), 2.34),
        (beat, tip, 0.45),
        (beat + 23, tip, 0.36),
        (beat + 38, (0.145, -0.357, 1.374), 2.55),
    ]
    for (f0, start, a0), (f1, end, a1) in zip(path, path[1:]):
        for f in range(f0, f1 + 1):
            t = K.smooth((f - f0) / (f1 - f0))
            x, y, z = K.lerp(start, end, t)
            angle = a0 + (a1 - a0) * t
            K.key_loc(p, f, (x, y, z))
            K.key_rot(p, f, (0, angle, 0))
            # 掌は瓶と同じ剛体変換で追従し、注いでいる間は口を碗の中心に固定。
            a.reach(
                1,
                f,
                (
                    (x + 0.103 * sin(angle) + 0.047 * cos(angle)) / a.scale,
                    (y + 0.017) / a.scale,
                    (z + 0.103 * cos(angle) - 0.047 * sin(angle)) / a.scale,
                ),
                (0.288, -0.23, 1.2),
                pose=(0, angle + pi / 2, 0),
            )
    spill(beat)


@L.cel
def spoon(a, beat, withdraw=False):
    q = K.empty(parent=a.chest, name="spoon")
    lathe(
        q,
        [
            (-0.012, 0.003, 0.002),
            (-0.009, 0.027, 0.017),
            (0.003, 0.039, 0.026),
            (0.008, 0.04, 0.027),
            (0.009, 0.036, 0.024),
            (0.001, 0.022, 0.015),
        ],
        CHINA,
    )
    ring(q, (0, 0, 0.006), 0.04, 0.002, "teal", 0.68)
    bite = ball(q, (0, 0, 0.007), (0.035, 0.023, 0.006), "dish.f39824")
    stroke(q, [(-0.033, 0, 0, 0.009), (-0.093, 0.013, 0.037, 0.009), (-0.203, 0.046, 0.073, 0.013)], CHINA)
    stroke(q, [(-0.057, -0.005, 0.014, 0.002), (-0.093, 0.005, 0.037, 0.002), (-0.203, 0.034, 0.073, 0.003)], "teal")
    soup_y = (BOWL[1] - a.root.location.y) / a.scale
    soup_z = LIQUID / a.scale
    path = [
        (1, 0.022, soup_y - 0.02, soup_z + 0.043),
        (7, 0.012, soup_y - 0.016, soup_z - 0.012),
        (12, -0.009, soup_y + 0.01, soup_z - 0.006),
        (19, -0.013, soup_y + 0.047, soup_z + 0.094),
        (beat - 7, 0, -0.26, 1.361),
        (beat, 0, -0.145, 1.423),
        (beat + 8, 0, -0.144, 1.422),
        (beat + 29, 0.01, -0.38, 1.232),
        (beat + 49, 0, soup_y, soup_z + 0.044),
    ]
    if withdraw:
        path = [
            (1, 0, soup_y, soup_z + 0.055),
            (beat - 12, 0, -0.353, 1.31),
            (beat, 0, -0.219, 1.38),
            (beat + 13, -0.044, -0.321, 1.33),
            (beat + 21, -0.19, -0.338, 1.174),
        ]
        K.show(q, 1, beat + 21)
    else:
        K.show(bite, 12, beat + 5)
    for f, x, y, z in path:
        K.key_loc(q, f, (x, y, z))
        a.reach(-1, f, (x - 0.155, y + 0.048, z + 0.083), (-0.235, -0.186, 1.24), pose=(0.13, 0.24, -0.26))
    a.reach(1, 1, (0.172, -0.158, 1.078), pose=(0.49, 1.22, -0.96))


@L.cel
def herbs():
    p = K.empty((0, -0.583, 0.919))
    # 舟形の薬研と軸つきの車輪
    for h, w, d, m in ((0.021, 0.416, 0.17, "wood"), (0.052, 0.34, 0.124, "blue")):
        box(p, (0, 0, h), (w, d, 0.048), m, 0.011)
    for s in (-1, 1):
        stroke(
            p,
            [
                (-0.241, 0.056 * s, 0.168, 0.021),
                (-0.151, 0.056 * s, 0.094, 0.042),
                (0, 0.056 * s, 0.072, 0.047),
                (0.159, 0.056 * s, 0.102, 0.042),
                (0.236, 0.056 * s, 0.168, 0.021),
            ],
            "jade",
            0.48,
        )
        for j in range(6):
            t = 0.43 * j + 0.42
            ball(
                p,
                (s * (0.208 + 0.101 * sin(t)), 0.1 * cos(t) - 0.108, 0.027),
                (0.068, 0.023, 0.012),
                "leaf" if j % 2 else "moss",
                (0.09, 0.17, j * 1.19),
            )
    for j in range(4):
        ball(p, (0.195 + j * 0.037, -0.186, 0.031), (0.022, 0.02, 0.018), "red")
    wheel = K.empty((0, 0, 0.169), p)
    for r, h, m in ((0.11, 0.052, "blue"), (0.088, 0.055, "gold"), (0.078, 0.064, "teal"), (0.023, 0.343, "wood")):
        cyl(wheel, (0, -h / 2, 0), r, h, m).rotation_euler.x = -pi / 2
    return wheel
