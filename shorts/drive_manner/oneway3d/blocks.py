"""Low-rise businesses facing the avenue, and narrow, individually gated plots behind."""

from geometry import (
    Random,
    S,
    V,
    Y,
    box,
    cv2,
    cyl,
    lathe,
    mat,
    mix,
    node,
    np,
    panel,
    pi,
    pic,
    pose,
    rx,
    ry,
    tube,
)

# isort: split
from neighborhood import ac, home
from neighborhood_set import glazing, porch
from plants import hedge, tree
from street import pole

rng = Random(1529)
plasters = ["e9dfce", "b6bcbd", "bba895", "e1d8cf", "e3d5b4", "ced1c6", "94989b"]
shop_colors = [
    "993c28",
    "18534e",
    "1b5271",
    "dd9951",
    "77263a",
    "294058",
    "e4dab6",
    "467760",
    "476781",
    "703e28",
    "515149",
    "dc7545",
]


def storefronts():
    # Layers behind real mullions. Soft reflections go over warm displays,
    # shelves and spot lamps. No fonts, imagery or existing wordmarks.
    for i in range(6):
        g = np.random.default_rng(348 + i)
        tex = np.zeros((512, 768, 3), np.float32)
        y, x = np.mgrid[0:1:512j, 0:1:768j]
        tex[:] = [40, 40, 37]
        tex *= (0.56 + 0.5 * np.cos(3.1 * x + i) ** 2)[:, :, None]
        for j in range(1, 6):
            h = 156 + 60 * j
            b = 0
            while b < 755:
                w = rng.randint(7, 27)
                if g.random() < 0.7:
                    col = g.choice(
                        [[157, 121, 85], [94, 116, 105], [174, 156, 134], [155, 67, 34], [48, 62, 66]]
                    )
                    tex[h - rng.randint(17, 44) : h, b : b + w] = col * g.uniform(0.44, 0.89)
                b += w + rng.randint(4, 12)
            tex[h : h + 6] = [62, 46, 38]
            tex[h - 4 : h] = [112, 91, 58]
        for j in range(3):
            u = (j + 0.45) / 3
            tex += (np.exp(-(((x - u) / 0.135) ** 2) - ((y - 0.46) / 0.32) ** 2) * 0.37)[:, :, None] * [
                157,
                98,
                43,
            ]
            tex[152:157, j * 256 + 64 : j * 256 + 168] = [255, 238, 209]
        if i % 3 == 1:
            # Half-drawn linen blinds, individual slats over the display.
            tex[:228] = (
                tex[:228] * 0.27
                + np.array([127, 120, 105]) * (0.84 + 0.14 * np.cos(376 * y[:228]))[:, :, None]
            )
        if i % 3 == 2:
            tex[202:413] = tex[202:413] * 0.28 + np.array([41, 60, 63])
            for k in range(3):
                u = 98 + k * 256
                tex[142:280, u : u + 42] = [189, 141, 92]
        tex *= (1 - 0.63 * (y > 0.87))[:, :, None]
        tex += g.normal(0, 2.7, tex.shape[:2])[:, :, None]
        mat(
            f"Shop{i}",
            diff=pic(f"Display{i}", cv2.GaussianBlur(tex, (9, 9), 2)),
            metal=0.42,
            rough=0.16,
            coat=0.66,
            cr=0.081,
            em="be946d",
            glow=0.42,
        )
        # Deliberately nonliteral dabs with a soft edge.
        b = np.full((128, 1024, 3), 245 if i % 3 == 1 else 26, np.uint8)
        b[:] = [[30, 66, 73], [235, 219, 183], [88, 53, 40], [35, 64, 98], [214, 212, 201], [127, 47, 39]][
            i
        ]
        c = (69, 59, 52) if i % 3 == 1 else (245, 221, 176)
        n = 5 + i % 4
        for j in range(n):
            p = 512 + (j - (n - 1) / 2) * 96
            for _ in range(8):
                a = rng.randrange(-31, 19)
                t = rng.randrange(32, 85)
                dx, dy = rng.choice([(43, 0), (2, 47), (9, -28), (-17, 21)])
                cv2.line(b, (round(p + a), t), (round(p + a + dx), max(23, min(103, t + dy))), c, 9)
        mat(f"Fascia{i}", diff=pic(f"Marks{i}", cv2.GaussianBlur(b, (25, 25), 5.3)), rough=0.41)
    mat("Lamp", "f5ede3", 0.26, em="ffcc85", glow=1.6)


def shop(w, d, levels, i, detail):
    color = shop_colors[i % len(shop_colors)]
    skin = rng.choice(plasters)
    h = 3.8 + 3.01 * levels
    n = max(3, round(w / 2.3))
    # Deep reveals, parapets, rooftop mechanical rooms and air-conditioning.
    box("Plaster", 0, h / 2, -d / 2 - 0.24, w, h, d - 0.48, c=skin, step=3.7)
    box("Cement", 0, h, -d / 2, w + 0.12, 0.21, d + 0.12, c=0.8)
    for side in [-1, 1]:
        box("Metal", 0, h + 0.23, -d / 2 + side * (d / 2 - 0.07), w, 0.32, 0.13, c=skin)
        box("Metal", side * (w / 2 - 0.061), h + 0.23, -d / 2, 0.122, 0.32, d, c=skin)
        box(
            "Brick" if i % 3 == 1 else "Plaster",
            side * (w * 0.5 - 0.232),
            1.83,
            -0.171,
            0.464,
            3.66,
            0.64,
            c=skin,
        )
        if detail:
            with pose((side * (w / 2 + 0.01), 0, -d / 2), ry(side * pi / 2)):
                for j in range(1, levels + 1):
                    for a in [-1, 1]:
                        box("Iron", 1.74 * a, 2.10 + j * 3, 0.009, 2.14, 1.48, 0.05)
                        box("Tint", 1.74 * a, 2.10 + j * 3, 0.04, 2.01, 1.36, 0.029)
                        box("Zinc", 1.74 * a, 2.10 + j * 3, 0.056, 0.037, 1.38, 0.039)
                tube("Metal", [(-2.91, 0.14, 0.099), (-2.91, h + 0.22, 0.099)], 0.046, 7, c="b5b39f")
    if i % 3:
        box("Plaster", 0.213 * w, h + 0.947, -d * 0.66, 3.47, 1.92, 3.047, c="ceccbd")
        box("Grate", 0.213 * w, h + 1.94, -d * 0.66, 3.58, 0.09, 3.11)
    if detail:
        for j in range(3):
            ac(-0.386 * w + 1.24 * j, h + 0.47, -1.73)
    for j in range(levels):
        y = 5.21 + 3.01 * j
        box("Plaster", 0, y + 0.03, -0.27, w, 3.0, 0.48, c=skin)
        box("Metal", 0, y - 1.439, 0.006, w + 0.16, 0.103, 0.341, c=shop_colors[(i + 4) % 12])
        for k in range(n):
            a = (k - (n - 1) * 0.5) * (w - 0.93) / n
            b = (w - 0.93) / n - 0.106
            box("Iron", a, y, 0.026, b, 1.754, 0.164)
            panel("Tint", a, y, 0.115, b - 0.048, 1.643, c=rng.uniform(0.48, 1.27))
            if detail:
                box("Zinc", a, y, 0.124, 0.041, 1.721, 0.041)
                box("Rail", a, y + 0.917, 0.139, b + 0.091, 0.038, 0.294)
                if (k + i + j) % 3 == 0:
                    for p in range(6):
                        box("Metal", a, y + 0.727 - 0.096 * p, 0.118, b - 0.071, 0.084, 0.011, c="747974")
        if i % 3 == 2:
            box("Plaster", 0, y - 0.382, 0.345, w, 0.87, 0.134, c=skin)
            box("Grate", 0, y + 0.104, 0.35, w, 0.079, 0.172)
            box("Cement", 0, y - 0.865, 0.15, w, 0.115, 0.57)
    box("Paint", 0, 3.236, -0.02, w - 0.35, 1.02, 0.48, c=color)
    panel(f"Fascia{i%6}", 0, 3.246, 0.224, min(w * 0.81, 6.1), 0.73)
    box("Cement", 0, 0.035, 0.041, w - 0.47, 0.134, 1.032, c=0.79)
    n = round((w - 1) / 1.2)
    for j in range(n):
        a = (j - (n - 1) * 0.5) * (w - 0.92) / n
        b = (w - 0.92) / n
        box("Grate", a, 1.42, -0.078, b, 2.65, 0.144)
        panel(
            f"Shop{(j//3+i)%6}",
            a,
            1.417,
            0.004,
            b - 0.056,
            2.44,
            uv=[(j % 3 / 3, 1), ((j % 3 + 1) / 3, 1), ((j % 3 + 1) / 3, 0), (j % 3 / 3, 0)],
        )
        box("Metal", a, 2.124, 0.028, b, 0.047, 0.056, c="b3ada1")
        if j in [n // 2, n // 2 - 1]:
            box(
                "Zinc",
                a + (1 if j == n // 2 - 1 else -1) * (b / 2 - 0.091),
                1.08,
                0.079,
                0.035,
                0.59,
                0.063,
            )
            box("Metal", a, 0.989, 0.046, b, 0.054, 0.029, c="8b9694")
        elif i % 2:
            box("OakDark", a, 0.373, 0.067, b - 0.014, 0.566, 0.131)
    if i % 3 != 2:
        with pose((0, 2.608, 0.433), rx(0.303)):
            box("Paint", 0, 0, 0.01, w - 0.69, 0.046, 1.21, c=color)
            box("Paint", 0, -0.094, 0.595, w - 0.67, 0.212, 0.046, c=color)
            if i % 3 == 1:
                for k in range(int((w - 0.69) / 0.41)):
                    a = -w / 2 + 0.54 + k * 0.41
                    box("Rail", a, 0.022, 0, 0.124, 0.008, 1.194)
                    box("Rail", a, -0.09, 0.618, 0.124, 0.193, 0.008)
    else:
        box("Grate", 0, 2.699, 0.442, w - 0.33, 0.11, 1.073)
    if detail:
        for k in range(5):
            a = (k - 2) * w * 0.16
            tube("Iron", [(a, 3.849, 0.012), (a, 3.866, 0.619), (a, 3.76, 0.619)], 0.026, 6)
            cyl("Grate", a, 3.74, 0.619, 0.111, 0.132, 10)
            cyl("Lamp", a, 3.673, 0.619, 0.083, 0.011, 10)
        # Planter troughs, wall-mounted blade sign, easel and a blank menu.
        for s in [-1, 1]:
            box("OakDark", s * w * 0.318, 0.27, 0.71, 1.81, 0.503, 0.528)
            hedge(s * w * 0.318, 0.51, 0.71, 1.7, 0.453, 0.491, 141 + i + s)
        x = -w / 2 + 0.369
        box("Metal", x, 4.221, 0.647, 0.114, 1.42, 0.968, c=color)
        for j in [-1, 1]:
            with pose((x + j * 0.061, 4.211, 0.639), ry(j * pi / 2)):
                for m in range(3):
                    box("Rail", 0, 0.27 - 0.28 * m, 0, 0.353 - 0.089 * m, 0.055, 0.018)
        with pose((0.113 * w, 0.532, 1.015), rx(0.156)):
            box("OakDark", 0, 0, 0, 0.643, 1.052, 0.069)
            box("Grate", 0, 0.014, 0.039, 0.57, 0.946, 0.013)
            for j in range(8):
                box("Rail", -0.037, 0.284 - 0.063 * j, 0.05, rng.uniform(0.19, 0.43), 0.015, 0.004)


def avenues():
    storefronts()
    for side in [-1, 1]:
        for d in [-1, 1]:
            edge = 4.68 if side == 1 else (0.0 if d == 1 else 0.053)
            for j in range(9):
                w = rng.uniform(9.1, 13.5)
                x = (edge + w / 2) * d
                k = (
                    (j * 5 + side * 4 + d + 13) % 12
                    if j
                    else (9 if d == 1 else 2) if side > 0 else (7 if d == 1 else 5)
                )
                depth = rng.uniform(7.7, 8.56)
                with node(f"Arcade_{side}_{d}_{j}", (x, 0.125, side * 11.66), ry(pi if side > 0 else 0)):
                    shop(w, depth, rng.choice([1, 2, 2, 3, 4] if j else [1, 2]), k, j <= 3)
                edge += w + rng.uniform(0.34, 1.46)
        with node("Trees" + str(side)):
            for i, x in enumerate([-88, -76, -63, -52, -42, -24, -13, -4, 7, 18, 26, 39, 49, 64, 77, 92]):
                if side > 0 and abs(x) < 10:
                    continue
                z = side * 8.46
                tree(x, 0.13, z, rng.uniform(5.39, 7.27), 560 + i + side * 23, 0.97, abs(x) > 31)
                box("Grate", x, 0.138, z, 1.975, 0.04, 1.18)
                for s in [-1, 1]:
                    box("Cement", x, 0.167, z + s * 0.628, 2.21, 0.128, 0.095)
                    box("Cement", x + 1.061 * s, 0.167, z, 0.094, 0.128, 1.218)
                    hedge(x + 0.693 * s, 0.156, z, 0.546, 0.91, 0.54, 113 + i + s)
            for x in [-64, -45, -20, 14, 43, 71]:
                with pose((x, 0.127, side * 8.1), ry(pi if side > 0 else 0)):
                    lathe(
                        "Iron",
                        0,
                        0,
                        0,
                        [(0.145, 0), (0.139, 0.22), (0.093, 0.38), (0.069, 7.06), (0.0, 7.077)],
                        10,
                    )
                    tube(
                        "Iron", [(0, 6.28, 0), (0, 6.73, 0.52), (0, 6.95, 1.59), (0, 6.92, 2.11)], 0.051, 8
                    )
                    box("Iron", 0, 6.911, 2.112, 0.467, 0.148, 1.051, 0.038)
                    box("White", 0, 6.84, 2.201, 0.391, 0.02, 0.791)
    with node("Horizon"):
        for s in [-1, 1]:
            for j in range(-12, 13):
                for z in [-46, -30, 33, 49, 64]:
                    if 0 < z and abs(j) < 2:
                        continue
                    if s > 0 and j < 0 or s < 0 and j >= 0:
                        continue
                    with pose((j * 11 + rng.uniform(-1, 1), 0, z + rng.uniform(-4, 4))):
                        h = rng.randint(2, 6)
                        box("Plaster", 0, h * 1.55, 0, 10, h * 3.1, 10, c=rng.choice(plasters))
                        box("Cement", 0, h * 3.1, 0, 10.5, 0.24, 10.5)
                        for k in range(h):
                            box("Tint", 0, 1.735 + 3.1 * k, 0, 10.12, 1.16, 10.12)
                            box("Metal", 0, 1.11 + 3.1 * k, 0, 10.315, 0.15, 10.315, c="d5d3ce")
        for j in range(7):
            home(j * 10.7 - 31.4, 101.69, pi, 589 + j)
        for s in [-1, 1]:
            for j in range(13):
                x = s * (124 + j * 8.92)
                for side in [-1, 1]:
                    h = rng.uniform(6.7, 21)
                    box("Plaster", x, h * 0.5, side * 14.9, 8.88, h, 9.49, c=rng.choice(plasters))
                    box("Cement", x, h, side * 14.9, 9, 0.4, 9.7)


def alley():
    for s, key in [(-1, "West"), (1, "East")]:
        # The opening tapers into a service court at the end of the shops.
        with node("Service" + key):
            box("Cement", s * 4.68, 0.035, 17.92, 5.8, 0.128, 4.08)
            # Fill the narrow strip between the corner and each shop.
            box("Cement", s * 7.78, 0.045, 13.65, 0.68, 0.157, 4.57)
            box("Block", s * 2.12, 0.672, 17.91, 0.18, 1.242, 5.28, step=0.63)
            box("Cement", s * 2.12, 1.312, 17.91, 0.245, 0.069, 5.36)
            box("Block", s * 3.21, 0.449, 13.96, 0.153, 0.814, 2.87)
            box("Cement", s * 3.21, 0.876, 13.96, 0.232, 0.055, 2.92)
            for j in range(17):
                box("Trim", s * 3.21, 1.253, 12.591 + j * 0.174, 0.055, 0.752, 0.129)
            for y in [1.01, 1.54]:
                box("Iron", s * 3.25, y, 13.96, 0.053, 0.053, 2.898)
            hedge(s * 4.167, 0.136, 14.56, 0.432, 3.15, 1.21, 235 + s)
            tree(s * 3.342, 0.025, 18.43, 5.206, 522 + s, 0.82)
            with pose((s * 4.41, 0.571, 16.7), ry(-s * pi / 2)):
                ac(0, 0, 0)
                ac(1.11, 0, 0)
        for i in range(7):
            seed = 113 + i * 17 + 13 * s
            z = 26.04 + 10.89 * i
            with node(key + str(i), (s * 4.318, 0.088, z), ry(-s * pi / 2)):
                box("Cement", 0, -0.083, -3.317, 10.863, 0.133, 11.93, c=0.85, step=2.3)
                home(0, 0, 0, seed, 2 if (i == 2 and s < 0) or i == 5 else 0, i <= 3)
                box("Block", 5.34, 0.483, -1.611, 0.17, 0.946, 7.71)
                box("Cement", 5.34, 0.98, -1.611, 0.214, 0.053, 7.77)
                box("Block", -4.67, 0.617, 2.188, 1.38, 1.263, 0.187)
                box("Cement", -4.67, 1.28, 2.19, 1.425, 0.057, 0.241)
                box("Block", 3.742, 0.502, 2.164, 3.114, 1.04, 0.181, step=0.65)
                box("Cement", 3.742, 1.049, 2.164, 3.165, 0.061, 0.242)
                if i < 5:
                    for k in range(19):
                        box(
                            "Trim", 2.322 + k * 0.156, 1.318, 2.155, 0.111, 0.47, 0.047, c=1 + 0.3 * (i % 3)
                        )
                    for y in [1.117, 1.505]:
                        box("Iron", 3.734, y, 2.15, 3.162, 0.044, 0.088)
                    porch(seed)
                    for a, b, w, h, tint in [
                        (1.758, 1.191, 0.328, 0.063, "b2a386"),
                        (1.579, 0.883, 0.082, 0.139, "535254"),
                        (1.579, 0.915, 0.054, 0.041, "16181b"),
                    ]:
                        box("Metal", a, b, 2.354, w, h, 0.031, c=tint)
                    hedge(3.64, 0, 0.99, 2.71, 0.377, 1.461, seed + 35)
                    if i % 2:
                        cyl("Zinc", 2.44, 6.83, -1.36, 0.023, 2.57, 7)
                        box("Iron", 2.44, 8.09, -1.36, 1.228, 0.026, 0.026)
                        for j in range(9):
                            box("Zinc", 1.893 + j * 0.14, 8.11, -1.36, 0.017, 0.021, 0.55 - 0.032 * j)
    for (node_name, mat_name), items in S.objects.items():
        if mat_name != "Spray" or not node_name.startswith(("West", "East")):
            continue
        for p, *_ in items:
            if 0.72 < p[:, 1].max() < 2 and np.any(abs(p[:, 0]) < 2.20):
                p[:, 0] += np.sign(p[:, 0]) * max(0, 2.205 - abs(p[:, 0]).min())
    glazing()


def cables():
    def sag(a, b, gauge, droop):
        t = np.linspace(0, 1, 17)[:, None]
        tube("Black", mix(V(a), V(b), t) - Y * 4 * droop * t * (1 - t), gauge, 5, caps=False)

    with node("Power"):

        # Keep the spans on one side so a top shot can see both bonnets.
        poles = [(1.82, z) for z in (16.3, 32.53, 51.12, 72.36, 93.82)]
        for i, (x, z) in enumerate(poles):
            with pose((x, 0.054, z), ry(-pi / 2)):
                pole(0, 0, i % 2 == 0)
            if i > 0:
                a, b = poles[i - 1]
                for y, dx, d in [
                    (11.46, -1.136, 0.013),
                    (11.46, 0, 0.012),
                    (11.46, 1.136, 0.013),
                    (9.66, -0.815, 0.015),
                    (9.66, 0.815, 0.015),
                    (7.54, 0, 0.022),
                    (6.743, -0.43, 0.017),
                    (6.743, 0.43, 0.022),
                    (5.61, 0.19, 0.025),
                    (5.81, 0.204, 0.013),
                ]:
                    sag((a + dx, y, b), (x + dx, y, z), d, 0.38 + y / 49)
            for s in [-1, 1]:
                for y in [0, 0.097]:
                    sag((x, 7.61 + y, z), (s * 4.77, 5.49 + y, z + 2.93), 0.009, 0.716)


def district():
    avenues()
    alley()
    cables()
