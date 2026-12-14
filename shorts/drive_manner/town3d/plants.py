"""A layered crown of small twigs on a branching frame, and individually folded leaves at the door."""

from finish import *


def branch_atlas():
    # One cutout represents a spray of ~50 leaves, not a billboard of a whole tree.
    tiles = []
    for seed in range(4):
        W = 768
        r = Random(535 + seed)
        a = np.zeros((W, W, 4), "uint8")

        def put(points, col):
            cv2.fillPoly(a, [np.int32(points)], (*col, 255), lineType=cv2.LINE_AA)

        def line(p, q, t, col):
            cv2.line(a, tuple(np.int32(p)), tuple(np.int32(q)), (*col, 255), int(t), cv2.LINE_AA)

        def leaf(base, theta, l):
            ax = V([sin(theta), -cos(theta)])
            ay = V([cos(theta), sin(theta)])

            def point(x, y):
                return base + ax * (l * x) + ay * (l * y)

            v = r.uniform(0.28, 0.55)
            cols = [
                (83, 119, 32),
                (129, 152, 57),
                (82, 128, 43),
                (124, 141, 46),
                (161, 169, 55),
                (123, 161, 67),
                (52, 104, 40),
                (151, 162, 74),
            ]
            if seed == 3:
                cols = [(47, 109, 51), (68, 128, 48), (127, 164, 72), (80, 134, 44)]
            c = V(r.choice(cols)) * r.uniform(0.87, 1.19)

            def pigment(u):
                return clip(c * u).tolist()

            bow = r.uniform(-0.12, 0.12)
            for side in [-1, 1]:
                f = r.uniform(0.44, 0.95)
                outline = [
                    point(
                        t,
                        side * v * f * (sin(pi * t) ** 0.85) * (0.7 - 0.32 * (t - 0.45))
                        + bow * t * (1 - t),
                    )
                    for t in np.linspace(0, 1, 11)
                ]
                put(outline, pigment(1 + side * 0.08))
            line(point(0.04, 0), point(0.82, 0), 2, pigment(1.21))

        def twig(start, theta, length, size, depth):
            p = start.copy()
            for k in range(5):
                theta += r.uniform(-0.22, 0.22)
                q = p + V([sin(theta), -cos(theta)]) * length / 5
                line(p, q, max(1, size * (1 - k * 0.149)), (78, 74, 38))
                if depth and k >= int(depth == 2):
                    for sign in [-1, 1]:
                        if depth == 2 or r.random() < 0.45:
                            twig(
                                q,
                                theta + r.uniform(0.41, 1.26) * sign,
                                length * r.uniform(0.37, 0.58),
                                size * 0.56,
                                depth - 1,
                            )
                if not depth:
                    for sign in [-1, 1]:
                        leaf(
                            q,
                            theta + sign * r.uniform(0.27, 1.57),
                            r.uniform(22, 49) if seed != 3 else r.uniform(33, 67),
                        )
                p = q
            leaf(q, theta, 42)

        twig(V([W * 0.50, W * 0.961]), r.uniform(-0.12, 0.12), 405, 9, 2)
        if seed in [1, 3]:
            twig(V([W * 0.49, W * 0.841]), -0.72, 276, 7, 2)
            twig(V([W * 0.51, W * 0.852]), 0.75, 265, 8, 2)
        # Pad color under the alpha edge for mipmapping.
        for i in range(5):
            d = cv2.dilate(a[:, :, :3], np.ones((3, 3), "uint8"))
            a[:, :, :3] = np.where((a[:, :, 3:] < 12), d, a[:, :, :3])
        a[:7, :, 3] = a[-7:, :, 3] = 0
        a[:, :7, 3] = a[:, -7:, 3] = 0
        tiles.append(cv2.resize(a, (512, 512), interpolation=cv2.INTER_AREA))
    tex = image("Zelkova sprays", np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])]), alpha=True)
    mat("Spray", rough=0.81, diff=tex, both=True, cut=0.31, ao=0, em="323c19", cast=False)
    # Subtle variegation, veins and waxy midrib for individual leaves.
    w, h = 192, 448
    y, x = np.mgrid[0 : 1 : complex(h), -1 : 1 : complex(w)]
    rng = np.random.default_rng(436)
    veins = np.exp(-((np.sin((y - abs(x) * 0.076) * pi * 9) * 6) ** 2))
    f = (
        (0.9 + 0.12 * y + fb(rng, w, h, 22) * 0.055 + fb(rng, w, h, 1) * 0.022)
        + 0.148 * veins
        + 0.27 * np.exp(-((x * 24) ** 2))
    )
    leaf = image("Foliage veins", clip(f[..., None] * [228, 241, 190]), 92)
    mat("Leaf", rough=0.475, diff=leaf, both=True, ao=0.42, em="0c1402")
    mat("Petal", rough=0.74, both=True, ao=0.37)
    mat("Branch", "53472c", 0.84)
    mat("Stem", "53702e", 0.81)


def spray(o, ax, length, w, theta, tile, clr):
    ax = unit(ax)
    u = unit(np.cross(ax, X if abs(ax[1]) > 0.89 else Y))
    v = np.cross(ax, u)
    u = (cos(theta) * u + sin(theta) * v) * w * 0.5
    n = unit(np.cross(u, ax))
    # Upward-biased normals mimic diffuse light passing through a crown.
    n = unit(n * 0.52 + 0.59 * Y)
    if n[1] < -0.12:
        n = -n
    p = V([o - u, o + u, o + u + ax * length, o - u + ax * length])
    a, b = tile % 2, tile // 2
    uv = V([[a, b + 1], [a + 1, b + 1], [a + 1, b], [a, b]]) * 0.5
    add("Spray", p, n, [[0, 1, 2], [0, 2, 3]], uv, clr)


def tree(x, y, z, h, seed, broad=1, far=False):
    r = Random(seed)
    with pose((x, y, z), ry(r.uniform(-pi, pi)), scale=h / 6):
        tilt = r.uniform(-0.23, 0.23)
        for j in range(4 if not far else 0):
            with pose(r=ry(j * 1.57)):
                tube(
                    "Bark",
                    [(0, 0.21, 0), (0.087, 0.047, 0), (0.381, -0.011, 0)],
                    [0.107, 0.092, 0.018],
                    7,
                    c=0.72,
                    caps=False,
                )
        trunk = V(
            [
                (0, -0.05, 0),
                (0.003, 0.116, 0.011),
                (tilt * 0.18, 0.673, 0.007),
                (tilt * 0.29, 1.26, -0.052),
                (tilt * 0.51, 2.32, 0.043),
                (tilt, 3.06, 0.112),
                (tilt * 0.72, 4.476, -0.21),
            ]
        )
        tube("Bark", trunk, [0.194, 0.131, 0.109, 0.091, 0.084, 0.069, 0.025], 7 if far else 11, caps=False)
        variety = V(r.choice([(1, 0.96, 0.82), (0.72, 0.9, 0.66), (0.73, 0.87, 0.91), (0.97, 0.93, 0.67)]))
        for j in range(9 if not far else 6):
            a = j * 2.396 + r.uniform(-0.31, 0.31)
            trunkindex = min(6, 4 + j // 4)
            p = trunk[trunkindex]
            side = V([cos(a), 0, sin(a)])
            extent = r.uniform(1.12, 1.76) * (1 - j * 0.058) * broad
            q = p + side * extent * 0.491 + Y * r.uniform(0.39, 0.749)
            q2 = q + side * extent * 0.27 + Y * r.uniform(0.26, 0.669)
            if j >= 7:
                q2[1] = 5.036
            tube("Bark", [p, q, q2], [0.062, 0.041, 0.022], 6, caps=False)
            for k in range(4 if not far else 3):
                b = a + (-1.4 + 0.943 * k) + r.uniform(-0.4, 0.4)
                v = V([cos(b), 0, sin(b)])
                base = mix(q, q2, r.random())
                tip = base + v * r.uniform(0.28, 0.717) * broad + Y * r.uniform(0.17, 0.605)
                if not far:
                    tube("Bark", [base, tip], [0.027, 0.01], 5, caps=False)
                count = 7 if not far else 5
                for i in range(count):
                    b = r.random() * tau
                    direction = V([cos(b), r.uniform(-0.4, 1.38), sin(b)])
                    origin = mix(base, tip, r.uniform(0.46, 1.08))
                    light = r.uniform(0.66, 1.12) * min(1.11, 0.49 + 0.104 * origin[1])
                    size = r.uniform(0.82, 1.294) * (1.35 if far else 1)
                    spray(
                        origin,
                        direction,
                        size,
                        size * r.uniform(0.75, 1.12),
                        r.uniform(-pi, pi),
                        r.randrange(3),
                        light * variety,
                    )
        if not far:
            for j in range(24):
                t = r.random() * tau
                spray(
                    trunk[5] + V([r.uniform(-0.38, 0.38), r.uniform(-0.11, 0.71), r.uniform(-0.38, 0.38)]),
                    [cos(t), r.uniform(0.28, 1.59), sin(t)],
                    1.16,
                    1.07,
                    r.random() * pi,
                    r.randrange(3),
                    0.69 * variety,
                )


def hedge(x, y, z, w, d, h, seed):
    r = Random(seed)
    n = int(w * d * 5.3 + 6)
    for i in range(n):
        o = V([x + r.uniform(-w / 2, w / 2), y, z + r.uniform(-d / 2, d / 2)])
        k = h * r.uniform(0.59, 1.14)
        color = r.uniform(0.39, 0.91) * V([0.81, 0.92, 0.65])
        for j in range(3):
            a = j * 2.17 + r.random() * 1.11
            spray(o, [0.42 * cos(a), 1, 0.42 * sin(a)], k, k * 0.86, r.uniform(-1.19, 1.19), 3, color)


def blade(o, t, length, width, rise, droop, c):
    v = V([cos(t), 0, sin(t)])
    w = V([-sin(t), 0, cos(t)])
    u = np.linspace(0, 1, 5)[:, None]
    h = rise * u - droop * u * u
    half = np.sin(pi * u) ** 0.86 * width + 0.00035
    mid = o + v * (u * length) + h * Y
    p = np.stack([mid - half * w, mid + half * 0.344 * Y, mid + half * w], 1)
    uv = np.stack(np.meshgrid(np.linspace(0, 1, 3), np.linspace(0, 1, 5)), 2)
    surface("Leaf", p, uv, c)


def flower(o, r, color):
    ell("Petal", *o, 0.008, 0.007, 0.008, 8, 4, "ffce46")
    with pose(o, ry(r.random() * pi) @ rx(r.uniform(-0.91, 0.99))):
        for j in range(6):
            a = j * tau / 6
            v = V([cos(a), r.uniform(0.1, 0.61), sin(a)])
            w = V([-sin(a), 0, cos(a)]) * 0.01
            p = v * 0.021
            quad("Petal", v * 0.002, p - 0.7 * w, p * 1.43, p + 0.7 * w, c=color)


def planter(x, y, z, s, seed, kind="bloom", glaze=""):
    r = Random(seed)
    with pose((x, y, z), ry(r.uniform(0, tau)), s):
        contact(0, 0, 0, 0.625)
        m, c = ("Ceramic", glaze) if glaze else ("Terra", 1)
        lathe(
            m,
            0,
            0,
            0,
            [
                (0.146, 0.0001),
                (0.16, 0.0001),
                (0.175, 0.034),
                (0.18, 0.041),
                (0.164, 0.049),
                (0.135, 0.047),
                (0.148, 0.086),
                (0.198, 0.322),
                (0.211, 0.329),
                (0.215, 0.383),
                (0.208, 0.398),
                (0.192, 0.398),
                (0.186, 0.33),
            ],
            28,
            c,
        )
        cyl("Soil", 0, 0.36, 0, 0.192, 0.019, 24)
        torus(m, 0, 0.326, 0, 0.199, 0.006, 28, 5, c)
        if kind == "bloom":
            col = r.choice(["d45049", "ff7d62", "ecf0d8", "e44c56", "fed375"])
            for i in range(29):
                a = tau * r.random()
                q = V([r.uniform(-0.115, 0.115), 0.369, r.uniform(-0.115, 0.115)])
                d = q + V([0.142 * cos(a), r.uniform(0.07, 0.254), 0.142 * sin(a)])
                tube("Stem", [q, d], 0.0029, 4, caps=False)
                for j in range(3):
                    t = a - 1.64 + j * 1.68
                    blade(
                        mix(q, d, 0.42 + 0.19 * j),
                        t,
                        r.uniform(0.067, 0.128),
                        r.uniform(0.053, 0.086),
                        0.095,
                        r.uniform(0.056, 0.119),
                        r.choice(["598133", "739532", "40602e", "809b3a"]),
                    )
                if i % 2:
                    for j in range(4):
                        flower(d + [r.uniform(-0.03, 0.03), 0.045, r.uniform(-0.03, 0.03)], r, col)
        elif kind == "olive":
            for i in range(4):
                a = 2.4 * i
                q = V([0.04 * cos(a), 0.347, 0.04 * sin(a)])
                e = V([0.193 * cos(a), r.uniform(1.23, 1.82), 0.193 * sin(a)])
                tube("Bark", [q, (q + e) / 2 + V([0.056, 0, 0]), e], [0.028, 0.019, 0.007], 7)
                for j in range(7):
                    b = 2.4 * j + a
                    p = mix(q, e, 0.412 + 0.081 * j) + V([0.028, 0, 0])
                    d = p + V([0.242 * cos(b), 0.153, 0.242 * sin(b)])
                    tube("Branch", [p, d], [0.007, 0.002], 4, caps=False)
                    for k in range(9):
                        t = b + (-1) ** k * r.uniform(0.67, 1.54)
                        blade(
                            mix(p, d, k / 8),
                            t,
                            0.107,
                            0.024,
                            0.126,
                            r.uniform(0.019, 0.149),
                            r.choice(["70935b", "94ab68", "385e27", "719747"]),
                        )
        else:
            for i in range(54):
                t = tau * r.random()
                q = V([r.uniform(-0.076, 0.076), 0.363, r.uniform(-0.076, 0.076)])
                u = r.uniform(0.31, 0.93)
                blade(
                    q,
                    t,
                    0.39 * u,
                    r.uniform(0.018, 0.036),
                    r.uniform(0.54, 0.84),
                    u * 0.792,
                    r.choice(["80ab4f", "597e36", "739746", "a0ae64"]),
                )


def garden():
    branch_atlas()
    with node("Terrace_garden"):
        for args in [
            (-4.476, 0.55, 1.08, 36, "olive", "24463c"),
            (-1.844, 1.167, 0.646, 101, "bloom", ""),
            (-3.884, 0.764, 0.926, 74, "fan", ""),
            (0.943, 0.414, 0.616, 957, "bloom", "304b3a"),
            (2.288, 0.57, 0.954, 28, "olive", ""),
            (2.323, 1.176, 0.736, 48, "bloom", "faf3ca"),
            (-5.937, 0.58, 1.069, 76, "fan", ""),
            (5.78, 0.634, 0.89, 13, "bloom", ""),
            (-5.332, 0.59, 0.68, 93, "bloom", ""),
        ]:
            x, z, s, seed, kind, glaze = args
            planter(x, 0.114, z, s, seed, kind, glaze)
        planter(-5.734, 0.145, -5.213, 0.776, 402, "olive", "b99065")
        planter(1.348, 0.145, -0.691, 0.817, 321, "fan", "")
        planter(2.415, 1.059, -4.826, 0.447, 511, "fan", "9b804f")
        planter(-1.261, 1.059, -4.809, 0.416, 316, "bloom", "244547")
    with node("Verges"):
        for i in [-1, 1]:
            x = 9.652 * i
            box("Block", x, 0.203, -2.46, 2.032, 0.446, 7.83, step=1.5)
            box("Soil", x, 0.429, -2.46, 2.051, 0.026, 7.831)
            hedge(x, 0.435, -2.46, 1.813, 7.653, 0.984, 111 + i)
            tree(x, 0.436, -0.276, 6.6 + i * 0.42, 89 + i)
            tree(x, 0.436, -4.327, 5.6 + i * 0.685, 87 + i)
        for x in [-15.15, -7.17, 7.84, 17.08, 26.14]:
            tree(x, 0.096, 15.75, 5.958 + 0.61 * sin(x), int(222 + x * 3), 0.94, abs(x) > 13)
            hedge(x, 0.136, 15.75, 1.24, 0.569, 0.71, int(28 + x * 3))
        for i in range(8):
            x = -28.07 + i * 8.229
            tree(x, 0.094, 23.67, 6.116 + 0.71 * i % 2, 224 + i, 1.04, abs(x) > 14)
            hedge(x, 0.134, 23.67, 1.6, 0.64, 0.663, 210 + i)
        for i in range(14):
            x = -34.94 + i * 5.476
            tree(x, 0, -11.79 + 1.811 * cos(i), 7.155 + 2.071 * sin(i), 126 + i, 1.21, True)
            if i % 3 != 1:
                tree(x, 0, 34.7, 9.1 + 1.25 * cos(i), 176 + i, 1.26, True)
        for j in range(2):
            for i in range(12):
                x = (-1) ** j * (13.4 + i * 2.38)
                hedge(x, 0.022, 11.871, 2.118, 0.715, 1.173, 19 + i + 9 * j)
