"""Modular scenery. The paper surface is z=0. One unit represents 40 cm."""

from pet import *
import random

WOOD = "df9655"
EDGE = "ac5a3c"
TEALBLUE = "22c8c5"
CORAL = "ff6571"
SMALL = 0.244
BIG = 0.38


def room(s, depth=0.45, day=False):
    z = -depth - 0.06
    s.box(
        (0, 1.57, z + 1),
        (10, 0.08, 8),
        s.mat("abd5d7" if day else "798dba", width=0, lit=0.55),
    )
    s.box((0, 0, z - 0.081), (5, 2, 0.16), "ba714a")
    for i in range(10):
        s.box(
            (0, i * 0.2 - 0.9, z - 0.026),
            (5, 0.2, 0.052),
            s.mat("faa967" if day else "c58769", width=0.36, group=20),
        )
        for j in range(2):
            s.box(
                (sin(i + j), i * 0.2 - 0.94 + j * 0.077, z + 0.0005),
                (0.38, 0.004, 0.001),
                s.mat("ac6c4b", width=0),
            )
    for x in (-0.62, 0.62):
        s.box((x, -0.66, z - 0.75), (1.19, 0.48, 1.17), "b97152")
        for i in (0, 1):
            s.box((x, -0.92, z - 0.4 - i * 0.51), (1.11, 0.08, 0.43), "df9463")
            s.cylinder(
                (x, -1, z - 0.4 - i * 0.51),
                (x, -0.95, z - 0.4 - i * 0.51),
                0.064,
                "ffce76",
            )
    s.box(
        (-0.62, 1.42, 1.06),
        (1.76, 0.074, 1.99),
        s.mat("73d4fa" if day else "324683", lit=0.95),
    )
    moon = s.mat("fff5c6", width=0, lit=1)
    s.oval((-0.37, 1.347, 1.13), (0.151, 0.02, 0.151), moon, n=48)
    if not day:
        for i in range(23):
            s.oval(
                (-0.63 + 0.78 * cos(i * 2.39), 1.36, 1.07 + 0.87 * sin(i * 4.4)),
                (0.009, 0.008, 0.011),
                moon,
                n=8,
            )
    else:
        for i in range(7):
            s.oval(
                (-0.96 + 0.1 * i, 1.34, 0.84 + 0.03 * sin(i * 3)),
                (0.141, 0.012, 0.098),
                s.mat("ffffff", width=0, lit=1),
            )
    for x in (-1.52, -0.78, 0.28):
        s.box((x, 1.271, 1.06), (0.08, 0.1, 2.1), "ffdfa3")
    for h in (0.035, 0.67, 2.09):
        s.box((-0.62, 1.266, h), (1.93, 0.11, 0.078), "ffe3ac")
    s.cylinder((0.82, 0.79, z), (0.82, 0.79, z + 0.05), 0.22, "257581")
    s.cylinder((0.82, 0.79, z + 0.05), (0.82, 0.79, 1.03), 0.024, "24476b")
    s.oval((0.82, 0.79, 1.04), (0.128, 0.123, 0.125), moon)
    u = np.arange(40) * pi / 20
    s.surface(
        np.stack(
            [
                np.stack([0.82 + r * np.sin(u), 0.79 + r * np.cos(u), u * 0 + h], -1)
                for h, r in [(1, 0.302), (1.35, 0.163), (1.35, 0)]
            ]
        ),
        s.mat("ffbe56", "fe8946", 0.95, 40, lit=0.55),
    )
    s.cylinder((0.98, 0.79, 0.847), (0.98, 0.79, 1.13), 0.004, "613840")
    s.oval((0.98, 0.79, 0.846), (0.023,) * 3, "ffd780")


def chips(s, w, d, z=0, n=180, seed=54, vertical=False):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(-w / 2, w / 2)
        y = rnd.uniform(-d / 2, d / 2)
        m = s.mat(
            rnd.choice(["fff9e9", "f3d8b9", "fffbed", "fff3dc", "eecbaa"]),
            width=0.16,
            group=9,
            cast=False,
        )
        s.box(
            (x, y, z + 0.003 + rnd.uniform(0, 0.004)),
            (rnd.uniform(0.024, 0.082), rnd.uniform(0.011, 0.028), 0.004),
            m,
            rz(i * 5.65) @ ry(0.12 * sin(i)),
        )


def paper(s, w=1.24, d=0.79, depth=0.43):
    if depth <= 0:
        return
    s.box((0, 0, -depth / 2), (w, d, depth), s.mat("ffe9ce", "dbb798", 0.48, 9))
    chips(s, w - 0.05, d - 0.04, n=int(175 * w))
    with at(s, (0, -d / 2, -depth / 2), rx(pi / 2)):
        chips(s, w - 0.05, max(0.001, depth - 0.02), n=int(295 * w * depth))


def pile(s, p, r=0.16, cotton=False):
    m = s.mat(
        "fdf8ff" if cotton else "ffedcf", "d0d4fa" if cotton else "deb58f", 0.61, 9
    )
    with at(s, p):
        for i in range(12):
            a = i * 2.4
            x, y = 0.64 * r * cos(a), 0.59 * r * sin(a)
            s.oval(
                (x, y, r * 0.24),
                (r * 0.43, r * 0.45, r * (0.34 + 0.14 * sin(i * 12))),
                m,
                n=14,
            )
            if not cotton:
                for j in range(3):
                    s.box(
                        (x + 0.015 * j, y, 0.62 * r + 0.022 * cos(i * j)),
                        (0.081, 0.024, 0.004),
                        s.mat("fffbef", width=0.29, group=45),
                        rz(i * j) @ ry(sin(i + j)),
                    )
        s.oval((0, 0, r * 0.36), (r * 0.7, r * 0.65, r * 0.44), m)


def seed(s, p, a=0):
    s.oval(p, (0.013, 0.027, 0.01), s.mat("504054", "302534", 0.48, 12), rz(a), 12)
    s.oval(
        np.array(p) + [0, 0, 0.009],
        (0.003, 0.021, 0.002),
        s.mat("fff4c4", width=0),
        rz(a),
        10,
    )


def dish(s, p, r=0.129, kind="food", rim=0.059):
    with at(s, p):
        sand = kind == "sand"
        u = np.arange(48) * pi / 24
        m = s.mat(
            {"sand": "78ddcc", "food": CORAL, "water": "5cb9f8"}[kind],
            width=0.85,
            group=13,
        )
        s.surface(
            np.stack(
                [
                    np.stack([a * r * np.cos(u), a * r * np.sin(u), u * 0 + h], -1)
                    for a, h in [
                        (0, 0),
                        (0.86, 0),
                        (1, rim),
                        (0.92, rim),
                        (0.87, 0.019),
                        (0, 0.019),
                    ]
                ]
            ),
            m,
        )
        s.cylinder(
            (0, 0, 0.019),
            (0, 0, rim - 0.012),
            r * 0.93,
            {"sand": "ffd38a", "food": "cf8052", "water": "71ddff"}[kind],
            48,
        )
        if kind == "food":
            for i in range(16):
                seed(
                    s,
                    (
                        0.075 * cos(i * 2.4),
                        0.076 * sin(i * 3.7),
                        rim - 0.002 + i * 0.0009,
                    ),
                    i,
                )
        elif sand:
            for i in range(42):
                a = i * 2.4
                b = 0.84 * r * sqrt(i / 42)
                s.oval(
                    (b * cos(a), b * sin(a), rim - 0.011),
                    (0.007, 0.007, 0.002),
                    s.mat("d99958", width=0),
                    n=6,
                )
        else:
            for i in range(2):
                s.oval(
                    (0.053 * i - 0.063, 0.032 * i, rim - 0.011),
                    (0.034, 0.014, 0.002),
                    s.mat("ffffff", width=0, lit=1),
                )


def bottle(s, x, y):
    for z, end, r, c in [
        (0.23, 0.493, 0.066, "9fe3ff"),
        (0.2, 0.244, 0.067, CORAL),
        (0.478, 0.508, 0.065, CORAL),
    ]:
        s.cylinder((x, y, z), (x, y, end), r, c, 28)
    s.cylinder((x, y, 0.22), (x - 0.05, y - 0.098, 0.133), 0.013, "cfdbea")
    s.oval(
        (x - 0.03, y - 0.06, 0.389),
        (0.009, 0.005, 0.061),
        s.mat("ffffff", width=0, lit=1),
    )


def wheel(s, p, r=SMALL, wire=False, phase=0, front=True):
    with at(s, p):
        s.box((0, 0.154, -0.007), (0.28, 0.058, 0.014), "44537e")
        s.box((0, 0.167, r / 2), (0.043, 0.034, r), "526789")
        rim = s.mat(CORAL, "c63454", 0.8, 15)
        metal = s.mat("bbd5ec", "6582af", 0.68, 16)
        a = np.linspace(0, 2 * pi, 97) + phase

        def ring(y, radius, width, m):
            s.line(
                np.stack([radius * np.sin(a), a * 0 + y, r - radius * np.cos(a)], -1),
                width,
                m,
            )

        ring(0.14, r + 0.012, 0.013, rim)
        if front:
            ring(-0.141, r + 0.012, 0.012, rim)
        for j in range(6):
            u = phase + j * pi / 3
            s.cylinder((0, 0.14, r), (r * sin(u), 0.14, r - r * cos(u)), 0.009, metal)
        s.cylinder((0, 0.152, r), (0, 0.12, r), 0.04, rim, 24)
        if wire:
            for i in range(16):
                u = i * pi / 8 + phase
                x = (r + 0.008) * sin(u)
                z = r - (r + 0.008) * cos(u)
                s.cylinder((x, -0.14, z), (x, 0.14, z), 0.008, metal, 8)
        else:
            grid = np.array(
                [
                    np.stack([b * np.sin(a), a * 0 + y, r - b * np.cos(a)], -1)
                    for b, y in [
                        (r, -0.14),
                        (r, 0.14),
                        (r + 0.02, 0.14),
                        (r + 0.02, -0.14),
                    ]
                ]
            )
            s.surface(
                grid,
                s.mat(TEALBLUE, "118796", 0.74, 19, alt="8cf2e0", altshadow="48bcab"),
                False,
                np.tile(np.cos(12 * a) - 0.947, 4),
            )


def stick(s, p, a=0, length=0.29, r=0.035):
    with at(s, p, rz(a)):
        for y in (-0.009, 0.009):
            s.cylinder(
                (-length / 2, y, r),
                (length / 2, y, r),
                r,
                s.mat("bb6942", width=0.76, group=35),
            )
        for i in (-1, 1):
            s.cylinder(
                (i * length * 0.5, 0, r),
                (i * (length * 0.5 + 0.003), 0, r),
                r,
                "ffcd81",
            )
        for j in (-1, 1):
            s.cylinder(
                (length * 0.12 * j, 0, r),
                (length * 0.12 * j + 0.01, 0, r),
                r + 0.011,
                "ffd576",
            )


def tube(s, p, a=0, length=0.37):
    with at(s, p, rz(a)):
        u = np.arange(40) * pi / 20
        for rad, c in [(0.135, WOOD), (0.103, "97462d")]:
            v = rad + 0.005 * np.sin(7 * u)
            s.surface(
                np.array(
                    [
                        np.stack([v * np.cos(u), u * 0 + y, 0.137 + v * np.sin(u)], -1)
                        for y in (-length / 2, length / 2)
                    ]
                ),
                s.mat(c, width=0.65, group=33, alt=EDGE),
                mask=np.tile(np.cos(13 * u) - 0.78, 2),
            )
        for y in (-length / 2, length / 2):
            s.surface(
                np.array(
                    [
                        np.stack(
                            [
                                (r + 0.005 * np.sin(7 * u)) * np.cos(u),
                                u * 0 + y,
                                0.137 + (r + 0.005 * np.sin(7 * u)) * np.sin(u),
                            ],
                            -1,
                        )
                        for r in (0.103, 0.135)
                    ]
                ),
                s.mat("ffca84", width=0.71, group=34),
            )


def hide(s, p, lid=0):
    with at(s, p):
        m = s.mat(WOOD, "b66846", 0.7, 21)
        for x in [-0.37, 0.37]:
            s.box((x, 0, 0.156), (0.026, 0.54, 0.312), m)
        s.box((0, 0.26, 0.156), (0.74, 0.027, 0.312), m)
        s.box((0, -0.26, 0.282), (0.74, 0.027, 0.06), m)
        for x, w in [(-0.235, 0.27), (0.255, 0.23), (0, 0)]:
            if w:
                s.box((x, -0.26, 0.126), (w, 0.027, 0.252), m)
        s.box((-0.066, 0.136, 0.156), (0.024, 0.25, 0.312), m)
        s.box((0.232, 0.022, 0.156), (0.25, 0.023, 0.312), m)
        for x in [-0.3, 0.292]:
            for z in [0.062, 0.242]:
                s.oval((x, -0.275, z), (0.013, 0.004, 0.013), "89462c", n=10)
        if lid < 0.999:
            with at(s, (0, 0.276, 0.316), rx(-1.51 * lid)):
                for i in range(5):
                    s.box(
                        (0, -0.114 * i - 0.04, 0.022),
                        (0.81, 0.114, 0.044),
                        s.mat("ffcb76", "c28248", 0.6, 25),
                    )


def bars(s, y, spacing=0.116, center=0, h=0.78, count=5):
    for i in range(-count, count + 1):
        x = center + i * spacing
        s.cylinder((x, y, 0), (x, y, h), 0.007, s.mat("bed3e6", "707ca5", 0.63, 26), 10)


def cage(
    s, stage=0, depth=0.038, front=False, roof=True, front_trim=True, latch=0, lid=0
):
    wide = stage >= 8
    w, d = (2.5, 1.25) if wide else (1.24, 0.79)
    h = 0.84 if stage >= 4 else 0.62
    z = -depth - 0.029
    room(s, depth, stage == 5)
    base = s.mat(WOOD if wide else "1bbabb", "10758b" if not wide else EDGE, 0.95, 27)
    s.box((0, 0, z), (w + 0.06, d + 0.06, 0.058), base)
    if stage:
        paper(s, w, d, depth)
    else:
        s.box((0, 0, -0.018), (w, d, 0.036), "90ece2")
    for i in (-1, 1):
        for j in (-1, 1):
            s.box(
                (i * w / 2, j * d / 2, (h - depth) / 2), (0.03, 0.03, h + depth), base
            )
        s.box((0, i * d / 2, 0.0), (w + 0.045, 0.032, 0.034), base)
        if roof and (i > 0 or front_trim):
            s.box((0, i * d / 2, h), (w + 0.065, 0.054, 0.05), base)
        if not wide:
            for j in range(-3, 4):
                s.cylinder(
                    (w * i / 2, 0.103 * j, 0),
                    (w * i / 2, 0.103 * j, h),
                    0.007,
                    "bfd4ed",
                    8,
                )
        if roof:
            s.box((i * w / 2, 0, h), (0.05, d, 0.05), base)
    if not wide:
        bars(s, d / 2, h=h)
        if front:
            bars(s, -d / 2, h=h)
        if roof:
            # Lift the removable wire top clear of the hand.
            if lid < 1:
                with at(s, (0, 0, 1.62 * lid)):
                    for j in range(-5, 6):
                        s.cylinder(
                            (0.11 * j, -0.395, h),
                            (0.11 * j, 0.395, h),
                            0.007,
                            "bfcbe2",
                            8,
                        )
                    if lid:
                        for y in (-0.38, 0.38):
                            s.box((0, y, h), (1.18, 0.025, 0.025), base)
                    s.box((latch, -d / 2 - 0.014, h), (0.205, 0.056, 0.067), CORAL)
        if stage < 2:
            s.box((0, -d / 2 - 0.01, -0.036), (w + 0.042, 0.03, 0.112), base)
    if wide:
        for i in (-1, 1):
            s.box(
                (i * 1.197, -0.64, 0.32),
                (0.015, 0.009, 0.81),
                s.mat("d7f9ff", width=0, lit=1),
                ry(0.08),
            )
    if stage < 1:
        pile(s, (-0.41, -0.09, 0), 0.162, True)
    if stage >= 2:
        wheel(
            s,
            (
                0.76 if wide else 0.213 if stage >= 4 else 0.317,
                0.327 if wide else 0.199,
                0.015,
            ),
            BIG if stage >= 4 else SMALL,
            stage < 3,
        )
    bottle(s, -1.135 if wide else -0.532, 0.484 if wide else 0.299)
    dish(s, (0.95 if wide else 0.459, -0.364 if wide else -0.214, 0))
    if stage >= 5:
        with at(
            s,
            (-0.647 if wide else -0.39, 0.217 if wide else 0.099, 0),
            size=1 if wide else 0.51,
        ):
            hide(s, (0, 0, 0))
        with at(
            s,
            (-0.06 if wide else -0.489, -0.198 if wide else -0.283, 0),
            size=0.92 if wide else 0.56,
        ):
            tube(s, (0, 0, 0), 0.61)
    if stage >= 6:
        dish(
            s,
            (0.449 if wide else 0.145, -0.32 if wide else -0.211, 0),
            0.246 if wide else 0.154,
            "sand",
        )
    if stage >= 7:
        stick(
            s,
            (-0.892 if wide else -0.265, -0.464 if wide else -0.308, 0),
            0.27,
            0.31 if wide else 0.185,
            0.034 if wide else 0.023,
        )
