"""みなと丸. The outside edge of the car deck is the origin."""

from build import *


def paint():
    art("Stern", 1536, 224, navy, [(0.5, 0.455, 173, "み な と 丸", ivory)])
    art("Line", 2048, 264, ivory, [(0.5, 0.45, 143, "波 し ら べ フ ェ リ ー", navy)])
    art("Exit", 640, 180, "08895e", [(0.5, 0.45, 117, "← 非常口", ivory)], ivory, em="ffffff", glow=0.65)
    art("Gate", 896, 180, gold, [(0.5, 0.44, 108, "高さ制限  4.2 m", navy)])
    art("Stairs", 700, 186, teal, [(0.5, 0.45, 126, "↓  車両甲板", ivory)])
    art("Lobby", 920, 158, navy, [(0.5, 0.45, 92, "展望デッキ   3 F", ivory)])
    for i in [1, 2, 3]:
        art("Bay" + str(i), 256, 264, navy, [(0.5, 0.44, 196, str(i), ivory)], ivory)
    mat("Deck", rough=0.56)
    # Anti-slip lozenges and per-panel ageing
    a = np.random.default_rng(271)
    im = Image.new("RGB", (512, 512), "#337360")
    d = ImageDraw.Draw(im)
    for i in range(24):
        for j in range(24):
            x = (i + 0.5) * 512 / 24
            y = (j + 0.5) * 512 / 24
            s = 1 - 2 * ((i + j) % 2)
            d.line([x - 6, y + 6 * s + 1, x + 6, y - 6 * s + 1], "#215547", 4)
            d.line([x - 6, y + 6 * s - 1, x + 6, y - 6 * s - 1], "#649885", 3)
    ink(
        "Grip",
        Image.fromarray(np.clip(np.array(im) + a.normal(0, 7, (512, 512, 1)), 0, 255).astype("uint8")),
        tile=1.6,
        rough=0.55,
    )


def rail(x, y, z, w, a=0, wood=False):
    with pose((x, y, z), ry(a)):
        for u in np.linspace(-w / 2, w / 2, int(w / 1.42) + 2):
            cyl(P, u, 0.54, 0, 0.033, 1.08, 7, ivory)
            cyl(N, u, 0.046, 0, 0.059, 0.088, 7)
        for h in [0.22, 0.49, 0.76, 1.06]:
            rod((-w / 2, h, 0), (w / 2, h, 0), 0.034 if h > 1 else 0.017, ivory)
        if wood:
            box(W, 0, 1.096, 0, w, 0.065, 0.105, 0.024)


def hull():
    # Fair the bow and flare above the waterline.
    sections = V(
        [
            (0, 9.7),
            (2, 10),
            (12, 10.1),
            (72, 10.1),
            (81, 9.98),
            (86, 9.45),
            (91, 8.1),
            (96, 6.25),
            (100, 3.95),
            (103, 1.55),
            (104, 0.08),
        ]
    )

    def belt(h, k):
        z, r = sections.T
        return np.stack([r * k, h + z * 0, z - (1 - k) * np.maximum(0, z - 83)], 1)

    with node("Hull"):
        for y0, y1, k, l, c in [
            (-6, -4, 0.65, 0.87, "972935"),
            (-4, -2.28, 0.87, 0.96, "bc422e"),
            (-2.28, 1.7, 0.96, 1, navy),
            (1.7, 1.98, 1, 1, teal),
            (1.98, 2.1, 1, 1, ivory),
            (2.1, 6, 1, 1, ivory),
            (6, 6.32, 1, 1, navy),
        ]:
            a, b = belt(y0, k), belt(y1, l)
            for s in sides:
                surface("Livery", V([a, b]) * [s, 1, 1], c=c, rev=s > 0)
            if y1 <= 1.7:
                w = 9.7
                for u, v in ([(-w, w)] if y1 < 0 else [(-w, -3.65), (3.65, w)]):
                    quad(
                        "Livery",
                        (v * k, y0, 0.012),
                        (u * k, y0, 0.012),
                        (u * l, y1, 0.012),
                        (v * l, y1, 0.012),
                        c,
                    )
        for h, k, c in [(-6, 0.65, navy), (6.32, 1, ivory)]:
            p = belt(h, k)
            surface("Livery", [p, p * [-1, 1, 1]], c=c, rev=h > 0)
        box(P, 0, -1.27, 0.16, 7.4, 2.54, 0.32, c=navy)
        for s in sides:
            box(P, s * 6.675, 3.925, 0.125, 6.05, 4.25, 0.25, c=ivory)
            box(E, s * 6.675, 0.784, 0.024, 6.05, 2.2, 0.117, c=navy)
            box(E, s * 6.675, 2, -0.013, 6.05, 0.144, 0.038, c=teal)
            with pose((s * 6.6, 3.89, -0.03), ry(pi)):
                for u in [-1.53, 0, 1.53]:
                    disc(K, u, 0, 0, 0.493, 0.09, n=24)
                    disc(G, u, 0, 0.066, 0.395, 0.044)
                    ring(N, u, 0, 0.047, 0.45, 0.033)
                for u in [-1.85, 1.85]:
                    box(B, u, -3.14, 0.094, 0.38, 3.15, 0.31, 0.1)
                for i in range(9):
                    box(E, -1.2 + i * 0.3, -1.07, 0, 0.16, 0.13, 0.1, c=gold)
            for z in np.arange(5, 83, 2.5):
                with pose((s * (10 + 0.1 * min(1, (z - 2) / 10)), 3.8, z), ry(s * pi / 2)):
                    disc(K, 0, 0, 0, 0.456, 0.104, n=16)
                    disc(G, 0, 0, 0.056, 0.373, 0.025, n=16)
            for z in [5, 24, 51, 73]:
                box(B, s * 10.13, 0.18, z, 0.28, 0.42, 10, 0.096)
            for z in (32, 66):
                board("Line", s * 10.19, 5.12, z, 16, 1.74, s * pi / 2, ivory)
            board("Stern", s * 9.5, 3.75, 85.1, 6.3, 1.12, s * 1.39)
            with pose((s * 6.12, 3.73, 96.5), ry(s * 1.07)):
                disc(K, 0, 0, 0.16, 0.68, 0.36)
                ring(N, 0, 0, 0.34, 0.64, 0.07)
                rod((0, 0, 0.41), (0, -1.87, 0.41), 0.144, m=K)
                tube(
                    K,
                    [
                        (-0.94, -1, 0.41),
                        (-0.66, -1.64, 0.41),
                        (0, -2, 0.41),
                        (0.66, -1.64, 0.41),
                        (0.94, -1, 0.41),
                    ],
                    0.143,
                )
            for i in range(6, len(sections) - 1):
                z, x = sections[i]
                zz, xx = sections[i + 1]
                rail(
                    s * (x + xx) * 0.494,
                    6.32,
                    (z + zz) / 2,
                    np.hypot(zz - z, xx - x),
                    atan2(z - zz, s * (xx - x)),
                )
        box(E, 0, 6.19, 0.12, 19.4, 0.38, 0.24, c=navy)
        board("Gate", 0, 6.27, -0.06, 3.04, 0.51)
        for s in sides:
            box(K, 3.75 * s, 3, -0.09, 0.2, 6, 0.2)
            for j in range(17):
                box(E, 3.75 * s, 0.2 + j * 0.35, -0.2, 0.205, 0.19, 0.025, c=gold)
            box(K, s * 4.24, 3.09, -0.175, 0.42, 1.15, 0.35, 0.05)
            for i in range(2):
                disc(E, s * 4.24, 3.35 - 0.52 * i, -0.364, 0.154, 0.119, "25d487" if i else "5e1511")
        for x in [-3, 3]:
            cyl(P, x, 6.8, 93, 0.47, 0.96, 14, navy)
        cyl(P, 0, 10.08, 99, 0.094, 7.6)
        for x in [-4, 4]:
            rod((x, 6.32, 97), (0, 13.6, 99), 0.02, m=K)


def ramp():
    with node("Ramp"):
        box(P, 0, -0.133, -3, 7.31, 0.25, 6, 0.035, navy)
        box("Grip", 0, -0.008, -3, 7.1, 0.016, 6)
        for i in range(19):
            box(N, 0, 0.006, -0.18 - 0.31 * i, 6.42, 0.012, 0.063)
        for s in sides:
            for i in range(12):
                box(P, 3.45 * s, 0.077, -0.25 - 0.5 * i, 0.35, 0.16, 0.498, c=gold if i % 2 else "232533")
            box(E, s * 2.8, 0.008, -3, 0.136, 0.013, 5.99, c=gold)
        for x in range(-3, 4):
            box(P, x, -0.32, -3, 0.143, 0.16, 5.92, c="294b6c")
        for z in [-1.35, -4.65]:
            box(P, 0, -0.336, z, 7.28, 0.17, 0.23, c=navy)
        with pose((0, -0.44, -3), rx(-pi / 2)):
            board("Stern", 0, 0, 0, 6, 1.34)
        for x in np.arange(-3, 3.4, 0.75):
            rod((x - 0.29, -0.069, 0), (x + 0.29, -0.069, 0), 0.087, m=N)
    extras["Ramp"] = {"open": -np.arcsin(0.07), "closed": pi / 2}


def horn(x, y, z, a):
    with pose((x, y, z), ry(a) @ rx(0.36)):
        box(K, 0, 0.108, -0.22, 0.078, 0.39, 0.12)
        with pose(r=rx(pi / 2)):
            lathe(
                P,
                0,
                0,
                0,
                [
                    (0, -0.42),
                    (0.129, -0.42),
                    (0.15, -0.36),
                    (0.133, -0.158),
                    (0.116, -0.09),
                    (0.146, 0.02),
                    (0.23, 0.108),
                    (0.31, 0.157),
                    (0.31, 0.176),
                    (0.29, 0.179),
                    (0.211, 0.131),
                    (0.115, 0.04),
                    (0.077, -0.1),
                    (0, -0.115),
                ],
                36,
                "ced9d4",
            )
        ring(K, 0, 0, 0.168, 0.305, 0.012)
        disc(K, 0, 0, -0.044, 0.081, 0.074)
        disc(P, 0, 0, 0.044, 0.054, 0.153, "a5afac")
        for i in range(4):
            with pose(r=rz(i * pi / 2)):
                rod((0.06, 0, 0.059), (0.218, 0, 0.146), 0.008, m=N)


def deck():
    with node("CarDeck"):
        box("Grip", 0, -0.104, 42, 19.4, 0.208, 84)
        box(P, 0, 5.76, 42, 19.45, 0.48, 84, c="b8c3bb")
        box(P, 0, 2.7, 83, 19.72, 5.6, 0.35, c=ivory)
        box(E, 0, 1, 82.786, 19.75, 1.98, 0.092, c=teal)
        for x in [-5.1, -1.7, 1.7, 5.1]:
            box(E, x, 0.003, 42, 0.115, 0.005, 79, c=ivory)
            for z in range(4, 82, 3):
                u = x + np.sign(x) * 0.184
                cyl(K, u, 0.006, z, 0.124, 0.012, 10)
                torus(N, u, 0.02, z, 0.092, 0.016, 10, 5)
                rod((u - 0.07, 0.03, z), (u + 0.07, 0.03, z), 0.02, m=N)
        for i, x in enumerate([-3.4, 0, 3.4]):
            board("Bay" + str(i + 1), x, 3.21, 82.78, 1.65, 1.7)
        for s in sides:
            box(P, 9.61 * s, 2.7, 41.5, 0.31, 5.6, 82.9, c="d1dad4")
            box(E, 9.42 * s, 0.76, 41.5, 0.14, 1.52, 82.9, c=teal)
            box(E, 9.33 * s, 0.18, 41.5, 0.16, 0.36, 82.9, c=navy)
            for x in [6, 7.5]:
                box(E, x * s, 0.004, 41, 0.127, 0.007, 81, c=gold)
            for z in np.arange(1, 82, 1.5):
                box(P, 6.75 * s, 0.004, z, 1.4, 0.007, 0.232, c="c3b873")
            for z in [6, 31, 58, 80]:
                with pose((8.81 * s, 0, z), ry(-s * pi / 2)):
                    box(P, 0, 1.29, -0.36, 2.45, 2.58, 0.73, 0.035, navy)
                    box(P, 0, 1.17, 0.02, 1.43, 2.34, 0.084, 0.04, ivory)
                    box(G, 0, 1.69, 0.065, 0.729, 0.61, 0.032)
                    rod((-0.48, 1.06, 0.136), (0.48, 1.06, 0.136), 0.036, m=N)
                    board("Exit", 0, 2.85, 0.026, 1.45, 0.44, 0)
                    box(E, 1.62, 0.81, -0.24, 0.714, 1.42, 0.62, 0.042, red)
                    ring(E, 1.62, 0.94, 0.079, 0.218, 0.022, ivory)
            for j, (x, c) in enumerate(
                [(7.6, red), (7.02, "5087a2"), (8.27, gold), (5.84, ivory), (2.98, "889ca7")]
            ):
                rod((s * x, 4.79, 0.3), (s * x, 4.79, 82.8), 0.102 if j != 1 else 0.159, c)
                for z in range(1, 81, 5):
                    rod((x * s, 4.79, z), (x * s, 4.79, z + 0.127), 0.183 if j == 1 else 0.144, m=N)
            for z in range(2, 82, 5):
                u = 8.94 * s
                box(P, u, 2.58, z, 0.24, 5.16, 0.55, c=ivory)
                box(P, 9.16 * s, 2.58, z, 0.54, 5.16, 0.18, c=ivory)
                beam(P, (u, 3.29, z), (7.2 * s, 5.34, z), 0.43, 0.16, c=ivory)
                for j in range(7):
                    box(P, s * 8.799, 0.154 + 0.299 * j, z, 0.079, 0.301, 0.56, c=[gold, "1e2730"][j % 2])
            for x in [1.84, 5]:
                for z in range(3, 82, 5):
                    box(K, x * s, 5.029, z, 0.47, 0.152, 2.05)
                    box("Light", x * s, 4.932, z, 0.365, 0.063, 1.88)
                    box(N, x * s, 4.897, z, 0.039, 0.021, 1.91)
        for z in range(2, 82, 5):
            box(P, 0, 5.3, z, 18, 0.529, 0.151, c=ivory)
            box(P, 0, 5.036, z, 18, 0.102, 0.376, c=ivory)
            box(P, 0, 4.52, z, 17.6, 0.083, 0.157, c="879d9a")
        with node("Speaker", (-2.25, 4.17, 12)):
            rod((0, 0.28, -0.21), (0, 0.984, -0.21), 0.047, m=K)
            horn(0, 0, 0, 0.19)
        for z in [27, 52, 72]:
            horn(2.8, 4.2, z, pi)


def boat(s, z):
    with pose((s * 9.46, 11.42, z)):
        for k in sides:
            beam(P, (-1.8 * s, -2, 2.3 * k), (-1.69 * s, 1.81, 2.3 * k), 0.33)
            beam(P, (-1.69 * s, 1.81, 2.3 * k), (0.1 * s, 2.19, 2.3 * k), 0.25, 0.43)
            rod((0, 0, 2.3 * k), (0, 2.18, 2.3 * k), 0.043, m=K)
        for y, r, h, c in [
            (-0.3, 1.25, 0.82, orange),
            (0.18, 1.22, 0.82, ivory),
            (0.46, 1.07, 0.69, orange),
        ]:
            ell(E, 0, y, 0, r, h, r * 2.97, 28, 10, c)
        for v in np.arange(-2, 2.01, 0.74):
            box(G, 0.976 * s, 0.51, v, 0.11, 0.43, 0.61, 0.043)
        for k in sides:
            rod((1.2 * k, 0.023, -2), (1.2 * k, 0.023, 2), 0.07, m=B)


def hotel():
    with node("Passenger"):
        for j, (y, w, z0, z1) in enumerate(
            [(6.31, 17, 0.98, 83), (9.61, 15.45, 15, 81), (12.91, 14, 36, 79), (16.21, 16.6, 67, 79)]
        ):
            z = (z1 + z0) / 2
            if j == 0:
                # Segment the aft saloon and overhead slab around the companionway.
                for x, ww, zz, ll in [
                    (0, w, (z0 + 10.98) * 0.5, 10.98 - z0),
                    (0, w, (15 + z1) * 0.5, z1 - 15),
                    (-w / 4 - 0.6, w / 2 - 1.2, 12.99, 4.02),
                    (w / 4 + 0.6, w / 2 - 1.2, 12.99, 4.02),
                ]:
                    box(P, x, y + 1.58, zz, ww, 3.17, ll, c=ivory)
                    box(E, x, y + 1.78, zz, ww + 0.04, 1.58, ll + 0.04, c=navy)
                for x, ww, zz, ll in [
                    (0, w + 1.87, 5.5, 11),
                    (0, w + 1.87, (15 + z1 + 0.93) * 0.5, z1 + 0.93 - 15),
                    (-5.3, 8.27, 13, 4),
                    (5.3, 8.27, 13, 4),
                ]:
                    box(P, x, y + 3.19, zz, ww, 0.26, ll, c=ivory)
            else:
                box(P, 0, y + 1.58, z, w, 3.17, z1 - z0, 0.14, ivory)
                box(E, 0, y + 1.78, z, w + 0.07, 1.58, z1 - z0 + 0.065, 0.03, navy if j != 3 else teal)
                box(P, 0, y + 3.19, z, w + 1.87, 0.26, z1 - z0 + 1.86, 0.096, ivory)
            for s in sides:
                for zz in np.arange(z0 + 1.52, z1 - 1, 2.28):
                    box(G, s * (w * 0.5 + 0.048), y + 1.78, zz, 0.075, 1.296, 1.98, c="76a6b5")
                for x in np.arange(-w / 2 + 1.45, w / 2 - 0.9, 2.23):
                    box(G, x, y + 1.78, z + s * ((z1 - z0) / 2 + 0.048), 1.98, 1.296, 0.075, c="81a7b6")
                if j < 3:
                    rail(s * (w / 2 + 0.72), y + 3.315, z, z1 - z0 + 1.42, pi / 2)
                if j in [1, 2, 3]:
                    rail(0, y + 3.315, z + s * ((z1 - z0) * 0.5 + 0.71), w + 1.44)
                if j == 3:
                    box(P, s * 8.2, y + 1.22, 75, 3.75, 1.86, 8, 0.14, ivory)
                    box(G, s * 8.2, y + 2.31, 75, 3.7, 1.18, 7.87, 0.05)
                    box(E, s * 8.2, y + 2.98, 75, 3.94, 0.2, 8.07, 0.05, navy)
        for s in sides:
            rail(s * 9.67, 6.32, 43, 85, pi / 2)
            for z in [32, 41, 57, 66]:
                boat(s, z)
            for j in range(7):
                z = 19 + 1.51 * j
                rod((s * 8.67, 10, z - 0.58), (s * 8.67, 10, z + 0.58), 0.423, ivory)
                rod((s * 8.67, 10, z - 0.09), (s * 8.67, 10, z + 0.09), 0.439, orange)
        board("Stern", 0, 8.06, 0.769, 10.6, 1.844)
        for side in sides:
            for j in range(9):
                box(N, 6.84 * side, 7.33 + j * 0.165, 0.816, 2.18, 0.079, 0.22)
            cyl(P, side * 4.22, 18.48, 48, 1.756, 5.01, 28, navy)
            for h, c in [(17.71, teal), (18.32, ivory), (18.93, orange), (20.96, "19222d")]:
                cyl(P, side * 4.22, h, 48, 1.782, 0.61, 28, c)
            for z in [47.26, 48.74]:
                cyl(K, side * 4.22, 21.39, z, 0.652, 0.79)
                torus(N, side * 4.22, 21.789, z, 0.64, 0.045)
            cyl(P, side * 4, 20.24, 71, 0.63, 1.57)
            ell(E, side * 4, 21.49, 71, 1.09, 1.19, 1.09, c=ivory)
        for z, h, y in [(75, 8, 19.5), (20, 6.6, 13)]:
            cyl(P, 0, y + h * 0.5, z, 0.16, h)
            for s in sides:
                beam(P, (2 * s, y, z), (0, y + h * 0.76, z), 0.124)
                rod((4 * s, y, z - 2), (0, y + h, z), 0.022, m=K)
            for i in range(3):
                box(P, 0, y + h - 1 - i * 1.4, z, 3.2 + i * 0.47, 0.143, 0.31, c=ivory)
                for s in sides:
                    cyl(E, s * (1.49 + i * 0.231), y + h - 0.61 - i * 1.4, z, 0.032, 0.82)
            cyl("Ruby", 0, y + h, z, 0.111, 0.25)
            box(P, 0, y + h - 2, z + 0.65, 3.82, 0.376, 0.42, 0.074, ivory)


def sun():
    with node("SunDeck", (0, 9.63, 0)):
        for i in range(57):
            z = 0.436 + 0.245 * i
            for x, w in ([(0, 18.23)] if z < 11 else [(5.13, 7.97), (-5.13, 7.97)]):
                box(W, x, 0.045, z, w, 0.09, 0.241, c=0.97 + 0.12 * sin(i * 39))
        rail(0, 0.09, 0.41, 18.34, wood=True)
        for s in sides:
            buoy(s * 3.96, 0.728, 0.528, 0)
            buoy(s * 8.98, 0.728, 7.42, -s * pi / 2)
            for z in [5.3, 9.63]:
                with pose((s * 5.62, 0.09, z)):
                    for k in sides:
                        box(P, k * 1, 0.21, 0, 0.13, 0.42, 0.618, 0.038, navy)
                        beam(P, (k, 0.12, 0.11), (k, 0.97, 0.362), 0.076, c=navy)
                    for i in range(5):
                        box(W, 0, 0.43, 0.113 * i - 0.235, 2.54, 0.066, 0.101, 0.016)
                        box(W, 0, 0.555 + 0.102 * i, 0.196 + 0.032 * i, 2.54, 0.084, 0.069, 0.014)
        cyl(N, -7.89, 1.898, 1.5, 0.049, 3.64)
        t, v = np.meshgrid(np.linspace(0, 1, 24), np.linspace(0, 1, 9))
        p = np.stack(
            [
                -7.89 + 1.48 * t,
                3.539 - 0.899 * v - 0.21 * t + 0.049 * np.sin(9 * t + v),
                1.5 + t * (0.157 * np.sin(12 * t + v) - 0.45),
            ],
            2,
        )
        surface("Livery", p, c=np.where((v < 0.5)[..., None], rgb(orange), rgb(teal)))
        ell(E, -7.89, 3.76, 1.5, 0.072, 0.072, 0.072, c=gold)
        with pose((0, 0.09, 12.91)):
            for s in sides:
                box(E, s * 1.674, 1.355, 0, 0.91, 2.71, 3.75, 0.035, ivory)
                box(P, s * 1.145, -0.278, 0, 0.12, 5.48, 3.715, c="b1c5bd")
                beam(N, (s, 0.986, -1.89), (s, -2, 1.63), 0.063)
                for j in range(5):
                    rod(
                        (s, -0.61 * j, -1.89 + 0.711 * j),
                        (s, 0.99 - 0.61 * j, -1.89 + 0.711 * j),
                        0.03,
                        m=N,
                    )
            box(E, 0, 2.465, -1.811, 2.5, 0.489, 0.142, c=ivory)
            box(P, 0, 0, 1.801, 4.08, 5.31, 0.26, c=navy)
            box("Light", 0, 1.88, 0.7, 1.26, 0.15, 0.36)
            for j in range(16):
                box(P, 0, -0.124 - j * 0.187, -1.827 + 0.223 * j, 2.196, 0.233, 0.231, c="456875")
                box(P, 0, -0.019 - j * 0.187, -1.928 + 0.223 * j, 2.146, 0.044, 0.061, c=gold)
            box(E, 0, 2.71, 0, 4.55, 0.214, 4.25, 0.049, teal)

            for s in sides:
                box(P, s * 1.25, 1.16, -2.076, 0.147, 2.33, 0.5, c=teal)
                beam(N, (s, 1.1, -2.67), (s, 0.46, -1.946), 0.075)

            board("Stairs", 0, 2.401, -1.987, 1.92, 0.451)
        with node("StairSpeaker", (1.748, 2.191, 10.782)):
            horn(0, 0, 0, pi)
        board("Lobby", 4.86, 2.09, 14.81, 4.213, 0.776)


if __name__ == "__main__":
    setup()
    paint()
    hull()
    ramp()
    deck()
    hotel()
    sun()
    scene("ship")
