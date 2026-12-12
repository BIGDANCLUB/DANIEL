"""Garden layout. The porch starts at y=1.68 and its deck clears 68 cm."""

import random
from math import cos, pi, sin

import numpy as np
from look import rx, ry, rz, vec


def bowl(sc, p=(0, 0, 0), scale=1, metal=False):
    p = np.asarray(p)
    # Rolled rim, foot and inside of a glazed bowl
    blue = (
        sc.mat("edf5ff", "7a8ea6", 0.93, 65, lit=0.28)
        if metal
        else sc.mat("25bec1", "127690", 0.82, 65, warm=0.21)
    )
    t = np.arange(64) * 2 * pi / 64
    ring = np.stack([np.cos(t), np.sin(t), np.zeros_like(t)], 1)
    sections = [
        (0.119, 0),
        (0.123, 0.009),
        (0.106, 0.078),
        (0.108, 0.084),
        (0.105, 0.091),
        (0.095, 0.09),
        (0.089, 0.08),
        (0.078, 0.021),
    ]
    sc.surface(
        np.array([p + scale * (r * ring + vec(0, 0, z)) for r, z in sections]), blue
    )
    sc.surface(
        np.array(
            [
                p + scale * (r * ring + vec(0, 0, z))
                for r, z in [(0.124, 0.003), (0.123, 0.015)]
            ]
        ),
        sc.mat("313148", width=0.41),
    )
    sc.oval(
        p + [0, 0, 0.074 * scale],
        vec(0.089, 0.089, 0.003) * scale,
        sc.mat("8ef3f7", "5aa3c9", 0.36),
        n=48,
    )
    sc.oval(
        p + vec(0.032, 0.041, 0.077) * scale,
        vec(0.029, 0.004, 0.001) * scale,
        sc.mat("ffffff", width=0),
        rz(-0.48),
    )


def flower(sc, p, size, color, lean=0):
    axis = rz(lean) @ rx(0.92)
    stem = sc.mat("398760", "246654", 0.16, 52)
    bottom = p - vec(0, 0, size * 2.95)
    sc.line([bottom, p], size * 0.076, stem, n=5)
    for s in [-1, 1]:
        sc.oval(
            bottom + vec(0.5 * s, 0, 1.25) * size,
            vec(0.31, 0.12, 0.76) * size,
            stem,
            ry(0.93 * s),
            n=8,
        )
    for j in range(5):
        A = axis @ rz(j * 2 * pi / 5)
        sc.oval(
            p + A @ vec(0, 0.57 * size, 0),
            vec(0.40, 0.56, 0.205) * size,
            color,
            A,
            n=10,
        )
    sc.oval(
        p + axis[:, 2] * 0.19 * size,
        vec(0.34, 0.34, 0.235) * size,
        sc.mat("ffb934", "e4772a", 0.13, 53),
        axis,
        n=12,
    )


def tree(sc, x, y, rng, winter=False):
    wood = sc.mat("956044", "613742", 0.69, 51)

    def branch(points, r):
        sc.line(np.asarray(points) + [x, y, 0], r, wood, n=12)

    branch(
        [(0, 0, -0.1), (-0.06, 0, 0.38), (0.04, 0.04, 1.31), (-0.12, 0.01, 2.3)],
        [0.26, 0.173, 0.119, 0.067],
    )
    for i in range(6):
        a = i * pi / 3
        branch([(0, 0, 0.18), (0.39 * cos(a), 0.39 * sin(a), -0.035)], [0.12, 0.033])
        p = vec(0.72 * cos(a), 0.69 * sin(a), 1.85 + rng.random() * 0.6)
        branch([(0, 0, 1.1 + rng.random() * 0.45), p * 0.81, p], [0.091, 0.071, 0.036])
        if winter:
            continue
        for j in range(8):
            center = [
                x + p[0] + rng.uniform(-0.41, 0.41),
                y + p[1] + rng.uniform(-0.41, 0.41),
                p[2] + rng.uniform(0.02, 0.74),
            ]
            r = rng.uniform(0.35, 0.68)
            tint = rng.choice(["68af57", "97ca4b", "499d5c", "85c44b"])
            if sc.weather == "summer":
                # Small leaf clusters and broken edges with an independent seed.
                leaf = random.Random(153 * i + j)
                for k in range(9):
                    a = k * 2.4
                    offset = vec(
                        0.72 * r * cos(a),
                        0.68 * r * sin(a),
                        leaf.uniform(-0.45, 0.45) * r,
                    )
                    sc.oval(
                        center + offset,
                        (r * 0.48, r * 0.39, r * 0.38),
                        sc.mat(
                            leaf.choice([tint, "92c447", "66ac54"]), "347953", 0.22, 54
                        ),
                        n=10,
                    )
                    sc.oval(
                        center + offset * 1.31,
                        (r * 0.19, r * 0.10, r * 0.21),
                        sc.mat("9acf54", "478b50", 0.14, 54),
                        ry(a),
                        n=8,
                    )
                r *= 0.79
            sc.oval(
                center, (r, r * 0.84, r * 0.81), sc.mat(tint, "347953", 0.36, 54), n=16
            )


def porch(sc, rng, indoors=False):
    b = sc.box
    wood = sc.mat("c98554", "91504a", 0.76, 41)
    trim = sc.mat("ffecc9", "caa98f", 0.62, 42)
    deep = sc.mat("956050", "623644", 0.54, 43)
    amber = sc.mat("eda661", "9e5b49", 0.52, 44)
    grain = sc.mat("a35d46", "814546", 0, 41)
    metal = sc.mat("474255", "33293a", 0.39, 45)
    night = sc.weather in ("rain", "winter")
    siding = sc.mat("90b8bd", "648694", 0.37, 46)
    glass = sc.mat(
        "ffcd82" if night else "73abbf",
        width=0.31,
        group=47,
        lit=0.93 if night else 0.2,
    )
    for l, r in [(-4.25, -0.93), (-0.03, 1.05)] if indoors else [(-4.25, 1.05)]:
        b(((l + r) / 2, 3.55, 1.92), (r - l, 0.31, 3.88), siding)
        for i in range(23):
            b(((l + r) / 2, 3.384, 0.084 + 0.169 * i), (r - l, 0.028, 0.168), siding)
    for x in (-2.56, -0.48):
        z = 1.98 if x < -1 else 1.865
        w, h = (1.35, 1.43) if x < -1 else (1.02, 2.08)
        if x < -1 or not indoors:
            b((x, 3.321, z), (w, 0.098, h), trim)
        if x > -1 and indoors:
            # Recess and illuminated floor, in front of the back facade.
            light = sc.mat("ffd377", width=0.3, lit=1)
            for sign in [-1, 1]:
                b((x + sign * 0.478, 3.321, 1.86), (0.09, 0.16, 2.08), trim)
                b((x + sign * 0.53, 3.99, 1.86), (0.13, 1.38, 2.1), light)
            b((x, 3.55, 3.387), (0.96, 0.31, 1.07), siding)
            for i in range(6):
                b((x, 3.384, 2.957 + 0.169 * i), (0.96, 0.028, 0.168), siding)
            b((x, 4.655, 0.992), (0.94, 0.052, 0.216), sc.mat("b7593c", lit=0.75))
            b((x, 4.619, 1.115), (0.94, 0.062, 0.039), trim)
            b((x, 3.321, 2.867), (1.12, 0.16, 0.094), trim)
            b((x, 4.75, 1.86), (1.2, 0.1, 2.5), light)
            b((x, 3.98, 0.822), (1.05, 1.84, 0.086), sc.mat("f6b059", lit=0.77))
            b(
                (x, 3.596, 0.865),
                (0.837, 1.56, 0.002),
                sc.mat("db5945", "a03b38", 0.5, lit=0.72),
            )
            for j in range(5):
                b(
                    (x, 3.03 + j * 0.29, 0.866),
                    (0.826, 0.018, 0.002),
                    sc.mat("ffbc6d", lit=0.76),
                )
            b(
                (x + 0.434, 2.82, 1.856),
                (0.052, 0.89, 1.96),
                sc.mat("357677", "2a475a", 0.53, 48),
            )
            sc.oval((x + 0.352, 2.48, 1.75), (0.06, 0.06, 0.06), amber)
            for i in [-1, 1]:
                b((x + i * 0.364, 3.596, 0.866), (0.018, 1.56, 0.002), trim)
            continue
        if x > -1:
            b((x, 3.257, z), (0.875, 0.042, 1.96), sc.mat("357677", "2a475a", 0.53, 48))
            b((x + 0.305, 3.196, 1.74), (0.092, 0.045, 0.24), metal)
            sc.oval((x + 0.305, 3.142, 1.75), (0.057, 0.057, 0.057), amber)
            b((x, 3.239, 1.265), (0.662, 0.035, 0.522), deep)
            w, h, z = 0.914, 1.133, 2.247
        b((x, 3.22, z), (w - 0.156, 0.045, h - 0.17), glass)
        for d in [-1, 1]:
            b((x + d * (w - 0.15) / 6, 3.183, z), (0.036, 0.052, h - 0.15), trim)
        b((x, 3.184, z), (w - 0.155, 0.047, 0.044), trim)
        if x < -1:
            b((x, 3.209, z - h / 2), (w + 0.083, 0.269, 0.079), trim)
    # The rim beam, joists and individual deck boards are separate.
    for i in range(12):
        b((-1.525, 1.695 + i * 0.142, 0.841), (4.45, 0.139, 0.048), amber)
    b((-1.525, 1.68, 0.75), (4.45, 0.142, 0.146), wood)
    for x in np.arange(-3.62, 0.72, 0.421):
        b((x, 2.48, 0.75), (0.078, 1.51, 0.137), deep)
    for i in range(52):
        b(
            (rng.uniform(-3.63, 0.60), 1.608, rng.uniform(0.69, 0.805)),
            (rng.uniform(0.031, 0.15), 0.003, 0.003),
            grain,
        )
    for x in [-3.665, -2.87, -1.055, 0.615]:
        b((x, 1.694, 0.34), (0.155, 0.16, 0.68), wood)
        b((x, 1.694, 0.065), (0.18, 0.179, 0.13), deep)
        b((x, 1.694, 1.303), (0.126, 0.126, 0.918), wood)
        b((x, 1.694, 1.76), (0.171, 0.171, 0.051), amber)
        for k in range(3):
            b(
                (x + rng.uniform(-0.06, 0.06), 1.613, rng.uniform(0.24, 0.53)),
                (0.004, 0.002, rng.uniform(0.08, 0.23)),
                grain,
            )
        for z in (0.72, 0.79):
            sc.cylinder((x, 1.609, z), (x, 1.603, z), 0.012, metal, n=10)
    for x in np.arange(-3.53, -1.14, 0.135):
        b((x, 1.695, 1.30), (0.047, 0.047, 0.724), trim)
    for z in (0.972, 1.66):
        b((-2.36, 1.695, z), (2.63, 0.108, 0.078), amber)
    for j in range(5):
        y = 1.525 - j * 0.239
        z = 0.72 - j * 0.144
        b((-0.197, y, z / 2), (1.57, 0.241, z), wood)
        b((-0.197, y, z - 0.017), (1.63, 0.269, 0.047), amber)
    for x in (-0.925, 0.529):
        b((x, 1.00, 1.18), (0.091, 1.638, 0.088), amber, rx(0.54))
        b((x, 0.339, 0.45), (0.12, 0.12, 0.91), wood)
        b((x, 0.339, 0.927), (0.153, 0.153, 0.055), amber)
    for x in (-1.25, -2.66):
        # Flower boxes hang on the deck.
        b((x, 1.55, 1.334), (0.64, 0.227, 0.177), deep)
        b((x, 1.55, 1.418), (0.68, 0.264, 0.046), amber)
        for j in range(7):
            if not sc.weather in ("winter", "snow"):
                flower(
                    sc,
                    vec(x - 0.27 + j * 0.088, 1.51, 1.53 + rng.random() * 0.087),
                    0.065,
                    sc.mat(rng.choice(["fff2cc", "ff7573", "ffc138"]), width=0.24),
                    rng.uniform(-0.6, 0.6),
                )


def yard(sc, detail=True, close=False, indoors=False, right=False):
    rng = random.Random(584)
    winter = sc.weather in ("winter", "snow")
    rain = sc.weather == "rain"
    grass = sc.mat("b4db79", "71b383", 0, 50)
    snow = sc.mat("fffefd", "b3c8ed", 0, 50)
    soil = sc.mat("c99367", "a36d53", 0, 50)
    sc.box((0, 0, -0.043), (40, 40, 0.08), snow if winter else grass)
    if not winter:
        sc.box((-1.57, 2.476, -0.008), (4.4, 1.86, 0.016), soil)
        for j in range(44):
            x = rng.uniform(-2.95, 2.9)
            y = rng.uniform(-2.45, 2.34)
            sc.oval(
                (x, y, -0.003),
                (0.23 + rng.random() * 0.51, 0.082 + rng.random() * 0.175, 0.001),
                sc.mat(
                    rng.choice(["c0e381", "a6d573", "bcdf72"]),
                    "79b789",
                    0,
                    50,
                    cast=False,
                ),
                rz(-0.16),
                n=14,
            )
    if not detail:
        return
    porch(sc, rng, indoors)
    # Pale pickets with sawn shoulders, cross rails and capped posts.
    fence = sc.mat("ebc589", "b68062", 0.37, 55)
    for center, angle in [
        ((0, 3.976, 0), 0),
        ((3.96, 0.35, 0), -pi / 2),
        ((-3.968, 0.35, 0), pi / 2),
    ]:
        if (close and angle > 0) or (indoors and angle == 0) or (right and angle < 0):
            continue
        B = rz(angle)
        for j in range(-21, 22):
            p = center + B @ vec(j * 0.19, 0, 0)
            sc.box(p + [0, 0, 0.796], (0.183, 0.058, 1.60), fence, B)
            if j % 7 == 0:
                sc.box(p + B @ vec(0, -0.035, 0.835), (0.114, 0.144, 1.67), fence, B)
                sc.box(p + B @ vec(0, -0.035, 1.67), (0.16, 0.17, 0.054), fence, B)
        for z in (0.225, 1.365):
            sc.box(center + B @ vec(0, -0.062, z), (8.18, 0.086, 0.092), fence, B)
    tree(sc, 1.78, 0.855, rng, winter)
    if not close:
        tree(sc, -3.12, -0.32, rng, winter)
    # Planted borders run along the fence, leaving the central lawn clear.
    for xx, yy, w in [
        (2.05, 2.50, 2.57),
        (-2.36, -0.61, 0.77),
        (2.17, -0.58, 0.72),
        (-3.28, 1.1, 0.71),
    ]:
        if close and yy < 0:
            continue
        sc.box((xx, yy, 0.089), (w, 0.409, 0.18), sc.mat("b5654a", "874747", 0.54, 56))
        sc.box(
            (xx, yy, 0.171),
            (w + 0.048, 0.457, 0.058),
            sc.mat("e18f59", "a35d40", 0.53, 56),
        )
        for j in range(int(10 * w)):
            x = xx - 0.5 * w + (j + 0.55) * 0.10
            y = yy + rng.uniform(-0.13, 0.13)
            r = rng.uniform(0.119, 0.218)
            sc.oval(
                (x, y, 0.22),
                (r * 0.84, r, r),
                sc.mat(rng.choice(["548f51", "46995c", "7fbb55"]), "357457", 0.34, 57),
                n=14,
            )
            if winter:
                sc.oval(
                    (x, y, 0.22 + r * 0.71), (r * 0.81, r * 0.88, r * 0.41), snow, n=14
                )
            else:
                flower(
                    sc,
                    vec(x, y - 0.06, 0.27 + r),
                    rng.uniform(0.044, 0.075),
                    sc.mat(
                        rng.choice(["fff1cd", "ff6585", "ffd244", "fffafa", "f08242"]),
                        width=0.21,
                        group=58,
                    ),
                    rng.uniform(-0.8, 0.8),
                )
    for j in range(156):
        x, y = rng.uniform(-2.84, 2.97), rng.uniform(-2.36, 1.5)
        if winter:
            sc.oval(
                (x, y, -0.001),
                (rng.random() * 0.064, 0.018, 0.002),
                sc.mat("dde9ff", width=0, cast=False),
                n=10,
            )
        else:
            if (abs(x) < 0.94 and -1.6 < y < 1.25) or (1.05 < y and x < -0.4):
                continue
            blade = sc.mat(
                rng.choice(["62ad56", "88c453", "78b854"]), "4a9057", 0, 59, cast=False
            )
            for k in (-1, 0, 1):
                sc.oval(
                    (x + 0.018 * k, y, 0.016),
                    (0.009, 0.005, rng.uniform(0.025, 0.049)),
                    blade,
                    ry(k * 0.71),
                    n=8,
                )
            if j % 9 == 0:
                flower(sc, vec(x + 0.019, y, 0.071), 0.024, sc.mat("fff7ce", width=0))
    if not winter and not close:
        for j in range(5):
            x = -1.16 - 0.22 * j
            y = -0.02 - 0.43 * j
            sc.oval(
                (x, y, 0.004),
                (0.237, 0.143, 0.012),
                sc.mat("f8d4a4", "bc9e85", 0.34, 63),
                rz(-0.24),
                n=14,
            )
        for j in range(20):
            x = rng.choice([-1, 1]) * rng.uniform(0.76, 1.99)
            y = rng.uniform(-2.75, -1.94)
            if x > 0 and y > -2.33:
                continue
            r = rng.uniform(0.056, 0.109)
            sc.oval((x, y, 0), (r, r, r), sc.mat("65ac62", "448662", 0.24, 57), n=12)
            flower(
                sc,
                vec(x, y, r + 0.063),
                0.047,
                sc.mat(
                    rng.choice(["fff8ea", "ffca33", "ff836c"]), width=0.15, group=58
                ),
            )
        for j in range(99):
            x = rng.uniform(-2.5, 2.5)
            y = rng.uniform(-5.7, -2.48)
            if j % 6 == 0:
                sc.oval(
                    (x, y, -0.0025),
                    (0.45, 0.152, 0.001),
                    sc.mat("a1cf71", "689c73", 0, 50, cast=False),
                    rz(-0.22),
                    n=14,
                )
            for k in (-1, 0, 1):
                sc.oval(
                    (x + 0.019 * k, y, 0.018),
                    (0.008, 0.005, rng.uniform(0.017, 0.052)),
                    sc.mat("80ba58", "57975b", 0, 59, cast=False),
                    ry(k * 0.68),
                    n=8,
                )
    if rain and not getattr(sc, "dynamic", False):
        # Rainwater fans out from the lawn under the deck.
        water = sc.mat("669cca", "345683", 0.29, 60, lit=0.13)
        mud = sc.mat("925232", "653732", 0.35, 61, lit=0.44)
        for x, y, dx, dy in [
            (-1.74, 1.3, 0.17, 0.79),
            (-1.51, 0.44, 0.31, 0.62),
            (-1.48, -0.42, 0.24, 0.773),
        ]:
            sc.oval((x, y, 0.002), (dx, dy, 0.006), water, rz(0.26), n=48)
        sc.oval((-1.92, 1.78, 0.007), (0.693, 0.468, 0.008), mud, n=56)
        for j in range(22):
            t = rng.random() * 2 * pi
            x = -1.92 + 0.60 * cos(t)
            y = 1.78 + 0.366 * sin(t)
            if j % 3:
                sc.oval((x, y, 0.01), (0.142, 0.093, 0.007), mud, n=16)
            sc.oval((x, y, 0.017), (0.082, 0.006, 0.001), water, n=12)
        for j in range(12):
            x = -1.75 + rng.uniform(-0.91, 0.79)
            y = rng.uniform(0.85, 1.66)
            a = np.linspace(0, 2 * pi, 32)
            sc.line(
                np.stack(
                    [x + 0.069 * np.cos(a), y + 0.054 * np.sin(a), a * 0 + 0.019], 1
                ),
                0.003,
                sc.mat("9bceff", width=0, lit=0.64, cast=False),
            )
