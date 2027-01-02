"""DM-026 four-axle box truck. Metres, cab faces +Z, driver on -X."""

from build import *

B, F, K, M, H, G, E = "Body", "Seal", "Graphite", "Machine", "Chrome", "Enamel", "Piano"
HIP = [-0.625, 1.68, 4.745]
SW = [-0.625, 2.04, 5.205]
ANGLE = 1.06
AXIS = [0, -sin(ANGLE), cos(ANGLE)]
AXLES = [4.64, 2.68, -2.86, -4.22]
R = 0.486


def palette():
    start()
    for m, col, rough, metal in [
        (B, "146894", 0.31, 0.32),
        (F, "111820", 0.53, 0.05),
        (M, "bcc6ce", 0.29, 0.81),
        (H, "ecf2f9", 0.13, 1),
        (E, "101822", 0.21, 0.34),
        ("Mirror", "b6c6cd", 0.08, 1),
        ("Sidewall", "282a2d", 0.58, 0.04),
        ("Tread", "24272a", 0.81, 0),
        ("Garnet", "98031a", 0.19, 0.32),
        ("Crystal", "b0ccdc", 0.16, 0.51),
        ("Panel", "e0e6e9", 0.44, 0.29),
        ("Satin", "84909a", 0.32, 0.6),
        ("Amber", "ff8811", 0.24, 0.28),
    ]:
        mat(m, col, rough, metal)
    mat("Glass", "163139", 0.07, 0.09, alpha=0.19, both=True, ao=0)
    mat("Windshield", "122f39", 0.08, 0.08, alpha=0.16, both=True, ao=0)
    mat("Projector", "cdf1ff", 0.12, 0.33, em="d5f4ff", glow=0.43)
    mat("Folds", "ffffff", 0.93, both=True, cast=False, ao=0)
    im = Image.new("RGB", (1536, 256), "#125376")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 233, 1535, 255), "#43c5c6")
    for j in range(4):
        d.polygon(
            [(155 + j * 64, 38), (203 + j * 64, 38), (113 + j * 64, 193), (65 + j * 64, 193)],
            ["#3aacb5", "#74dacd", "#ffb82f", "white"][j],
        )
    d.text((915, 105), "ま る た 運 輸", "white", font(169, "Black"), anchor="mm")
    ink("Livery", im.resize((768, 128)) if far else im, rough=0.39)
    im = Image.new("RGB", (396, 198), "#085443")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 5, 390, 192), 12, outline="#fbefd7", width=4)
    d.text((198, 36), "貨 物   1 0 0", "white", font(43), anchor="mm")
    d.text((195, 113), "い ２６-１８", "white", font(82), anchor="mm")
    ink("Number", im)
    if not far:
        rest_card()


def rest_card():
    # Irregular broad pen strokes and a red underline on warm stock.
    im = Image.new("RGB", (1200, 730), "#fff5d7")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 16, 1184, 711), 37, outline="#173750", width=10)
    for y in range(125, 700, 84):
        d.line((48, y, 1152, y), fill="#e3d9bc", width=2)
    d.line([(83, 565), (416, 553), (966, 555), (1117, 551)], "#da4b30", 13)
    strokes = {
        "休": [
            [33, 5, 24, 23, 5, 49],
            [21, 34, 20, 94],
            [35, 34, 90, 29],
            [62, 5, 61, 96],
            [57, 34, 46, 58, 28, 78],
            [64, 33, 76, 53, 94, 75],
        ],
        "息": [
            [51, 3, 41, 14],
            [25, 16, 25, 58],
            [25, 16, 77, 14, 76, 55, 25, 57],
            [26, 30, 70, 28],
            [26, 43, 73, 41],
            [17, 68, 8, 87],
            [34, 66, 32, 83, 37, 90, 64, 91, 74, 88, 76, 79],
            [51, 64, 60, 74],
            [80, 64, 94, 80],
        ],
        "中": [[12, 26, 14, 65], [13, 28, 88, 24, 85, 60, 14, 62], [49, 4, 50, 96]],
    }
    rng = Random(326)
    for j, ch in enumerate("休息中"):
        col = "#162d46"
        yy = 176 + rng.uniform(-9, 10)
        for line in strokes[ch]:
            pts = [
                (int(57 + j * 367 + (x - v * 0.06 + 4) * 3.53), int(yy + v * 3.53))
                for x, v in zip(line[::2], line[1::2])
            ]
            w = rng.randint(24, 30)
            d.line(pts, col, w, joint="curve")
            for x, v in (pts[0], pts[-1]):
                d.ellipse((x - w // 2, v - w // 2, x + w // 2, v + w // 2), col)
    ink("Notice", im, em="fff2cf", glow=0.24, ao=0)


def wheel():
    n = 24 if far else 64
    with pose(r=rz(-pi / 2)):
        lathe(
            "Rubber",
            0,
            0,
            0,
            [
                (0.273, -0.143),
                (0.425, -0.143),
                (0.468, -0.131),
                (R, -0.104),
                (R, 0.104),
                (0.476, 0.122),
                (0.454, 0.137),
                (0.404, 0.145),
                (0.297, 0.144),
                (0.271, 0.13),
                (0.273, -0.143),
            ],
            n,
        )
        if not far:
            for k in range(5):
                y = (k - 2) * 0.042
                lathe(
                    "Tread",
                    0,
                    0,
                    0,
                    [(0.481, y - 0.021), (0.486, y - 0.017), (0.486, y + 0.017), (0.481, y + 0.021)],
                    n,
                )
            for k in range(52):
                with pose(r=ry(k * tau / 52)):
                    for side in (-1, 1):
                        with pose((0, side * 0.122, 0.477), rz(side * 0.34)):
                            box("Sidewall", 0, 0, 0, 0.046, 0.039, 0.012)
            for r in (0.32, 0.335, 0.413, 0.444):
                torus("Sidewall", 0, 0.143, 0, r, 0.003, n, 5)
        lathe(
            M,
            0,
            0,
            0,
            [
                (0, -0.12),
                (0.283, -0.12),
                (0.288, 0.145),
                (0.28, 0.15),
                (0.268, 0.147),
                (0.255, 0.11),
                (0.222, 0.072),
                (0.175, 0.075),
                (0.151, 0.12),
                (0, 0.12),
            ],
            n,
        )
        cyl(H, 0, 0.14, 0, 0.088, 0.059, n, b=0.008)
        torus(H, 0, 0.145, 0, 0.28, 0.008, n, 5)
        for i in range(10):
            with pose(r=ry(i * tau / 10)):
                cyl(F, 0, 0.084, 0.207, 0.032, 0.01, 10)
                cyl(H, 0, 0.131, 0.119, 0.014, 0.041, 6)
                if not far:
                    torus("Satin", 0, 0.088, 0.207, 0.033, 0.004, 16, 5)
                    cyl("Satin", 0, 0.121, 0.119, 0.022, 0.012, 10)
        if not far:
            cyl(K, 0, 0.171, 0, 0.052, 0.007, 28)
            cyl(M, 0, 0.177, 0, 0.035, 0.007, 24)
            for i in range(38):
                with pose(r=ry(i * 0.035 - 0.7)):
                    box("Sidewall", 0, 0.146, 0.38, 0.009, 0.003, 0.032 if i % 4 else 0.019)


def chassis():
    positions = [(s * 1.055, R, z, 0 if s == 1 else pi) for z in AXLES for s in [1, -1]]
    instances("Wheel", positions, wheel)
    extras["Car"] = dict(
        size_m=[2.5, 3.7, 12],
        wheels=dict(radius=R, centers={str(i): [x, y, z] for i, (x, y, z, a) in enumerate(positions)}),
    )
    with node("Chassis"):
        for z in AXLES:
            tube(K, [(-1, R, z), (1, R, z)], 0.097)
            ell(F, 0, R, z, 0.235, 0.19, 0.17)
            for s in (-1, 1):
                if z < 0:
                    with pose((s * 0.737, R, z), rz(pi / 2)):
                        cyl("Rubber", 0, 0, 0, R, 0.286, 24, b=0.022 if not far else 0)
                a = np.linspace(-0.27, pi + 0.27, 17 if far else 39)
                p = np.stack([a * 0, R + 0.54 * np.sin(a), z + 0.54 * np.cos(a)], 1)
                surface(F, np.stack([p + [s * 0.67, 0, 0], p + [s * 1.19, 0, 0]]), rev=s < 0)
                tube(B if z > 4 else K, p + [s * 1.186, 0, 0], 0.039, 6)
                box("Rubber", s * 0.99, 0.375, z - 0.535, 0.4, 0.46, 0.029)
        for s in [-1, 1]:
            box(K, s * 0.474, 0.802, -0.064, 0.158, 0.362, 11.52, 0.017)
            box("Satin", s * 0.857, 0.642, -0.85, 0.594, 0.656, 2.16, 0.09)
            for z in [-1.55, -0.15]:
                box(K, s * 0.857, 0.65, z, 0.605, 0.66, 0.081, 0.026)
            box(K, s * 0.84, 0.65, 1.09, 0.56, 0.614, 1.38, 0.05)
            for y in [0.469, 0.748]:
                box(M, s * 1.201, y, 0, 0.076, 0.103, 4.268, 0.016)
                for z in [-1.97, 0, 1.97]:
                    box("Amber", s * 1.242, y, z, 0.009, 0.066, 0.179)
            for z in [-1.75, 1.75]:
                box(K, s * 1.147, 0.77, z, 0.056, 0.723, 0.082)
            box(K, s * 0.87, 0.661, 3.669, 0.485, 0.749, 0.78, 0.05)
            for y in [0.317, 0.654, 0.993]:
                box(M, s * 1.048, y, 3.685, 0.32, 0.066, 0.726, 0.018)
                if not far:
                    for j in range(11):
                        box(F, s * 1.132, y + 0.031, 3.39 + j * 0.059, 0.135, 0.01, 0.024)
            box(B, s * 0.833, 0.732, 5.596, 0.632, 0.93, 0.579, 0.084)
        box(F, 0, 0.8, 5.59, 1.2, 0.784, 0.63)
        box(K, 0, 0.515, -5.727, 2.32, 0.174, 0.185, 0.026)
        for x in [-0.7, 0.7]:
            box(K, x, 0.75, -5.602, 0.12, 0.69, 0.19)
        for z in np.arange(-5.68, 3.31, 0.499 if not far else 1.25):
            box("Satin", 0, 1.043, z, 2.393, 0.11, 0.079)


def freight():
    with node("Box"):
        box("Panel", 0, 2.39, -1.267, 2.464, 2.54, 9.17, 0.036)
        for s in (-1, 1):
            for y in [1.16, 3.637]:
                box(M, 1.21 * s, y, -1.272, 0.08, 0.126, 9.242, 0.013)
                box(H, 1.248 * s, y + 0.031, -1.272, 0.003, 0.018, 9.203)
            for z in [-5.817, 3.282]:
                box("Satin", 1.207 * s, 2.403, z, 0.084, 2.5, 0.115, 0.013)
            with pose((s * 1.234, 2.492, -1.264), ry(s * pi / 2)):
                panel("Livery", 0, 0, 0, 8.988, 0.758)
            for i in range(8):
                z = -5.23 + i * 1.128
                box("Amber", s * 1.224, 1.066, z, 0.047, 0.066, 0.138, 0.01 if not far else 0)
                if not far:
                    for y in [1.133, 3.61]:
                        with pose((1.249 * s, y, z), rz(pi / 2)):
                            cyl(M, 0, 0, 0, 0.016, 0.002, 8)
                    box("Satin", s * 1.238, 1.325, z, 0.023, 0.115, 0.107, 0.008)
            if not far:
                for j in range(8):
                    box(
                        "Panel",
                        s * (0.09 + j * 0.138),
                        3.665,
                        -1.251,
                        0.082,
                        0.023,
                        8.679,
                        0.009,
                        c=0.92,
                    )
        with pose((0, 0, -5.86), ry(pi)):
            box(F, 0, 2.37, 0, 2.469, 2.554, 0.053)
            for s in (-1, 1):
                box("Panel", s * 0.608, 2.388, 0.027, 1.166, 2.399, 0.042, 0.013)
                for x in [0.222, 0.892]:
                    cyl(M, s * x, 2.38, 0.085, 0.024, 2.45, 10)
                    box(K, s * x, 1.848, 0.06, 0.101, 0.253, 0.049)
                    box(H, s * (x + 0.088), 1.828, 0.121, 0.247, 0.038, 0.038, 0.01)
                    for y in [1.27, 2.221, 3.49]:
                        box("Satin", s * x, y, 0.086, 0.094, 0.063, 0.072)
                for y in [1.418, 2.48, 3.324]:
                    box(M, s * 1.104, y, 0.064, 0.234, 0.076, 0.019)
                    cyl(H, s * 1.185, y, 0.084, 0.026, 0.134, 10)
                box("Amber", s * 0.59, 1.499, 0.053, 0.438, 0.153, 0.009)
                for j in [-1, 0, 1]:
                    with pose((s * 0.59 + j * 0.135, 1.5, 0.06), rz(0.534)):
                        box("Garnet", 0, 0, 0, 0.054, 0.155, 0.005)
                box(F, s * 0.872, 0.884, -0.051, 0.68, 0.26, 0.188, 0.034)
                for j, m in enumerate(["Crystal", "Garnet", "Amber"]):
                    box(m, s * (0.674 + 0.202 * j), 0.892, 0.051, 0.186, 0.168, 0.054, 0.02)
                box("Garnet", s * 0.85, 0.522, -0.032, 0.415, 0.081, 0.014)
            panel("Number", 0, 0.865, 0.056, 0.42, 0.211)
            box(F, 0, 0.86, 0.009, 0.46, 0.25, 0.087, 0.014)


def face(m, y, z, w, h, d, cut, c=1):
    # Chamfered shield with an inset top and a rolled lip.
    a, b = w / 2, h / 2
    p = V(
        [
            (-a + cut, -b),
            (a - cut, -b),
            (a, -b + cut),
            (a, b - 0.026),
            (a - 0.036, b),
            (-a + 0.036, b),
            (-a, b - 0.026),
            (-a, -b + cut),
        ]
    )
    p = np.c_[p, np.zeros(len(p))]
    q = p * [0.987, 0.976, 1] + Z * d
    for j in range(8):
        quad(
            m,
            p[j] + [0, y, z],
            p[(j + 1) % 8] + [0, y, z],
            q[(j + 1) % 8] + [0, y, z],
            q[j] + [0, y, z],
            c,
        )
    add(m, q + [0, y, z], Z, [[0, i, i + 1] for i in range(1, 7)], c=c)


def grille():
    box(B, 0, 0.644, 5.766, 2.323, 0.711, 0.347, 0.095)
    box(K, 0, 0.293, 5.742, 2.221, 0.084, 0.364, 0.037)
    box(F, 0, 1.004, 5.75, 2.28, 0.05, 0.342, 0.014)
    face(H, 1.172, 5.914, 1.628, 1.166, 0.036, 0.226)
    face(E, 1.176, 5.946, 1.544, 1.088, 0.014, 0.216)
    for j in range(6):
        y = 0.795 + 0.157 * j
        w = 1.291 if not j else 1.476
        if not far:
            for k in [-1, 1]:
                box(K, 0, y + 0.042 * k, 5.962, w, 0.011, 0.009)
        face(M, y, 5.961, w, 0.097, 0.023, 0.031)
        box(H, 0, y + 0.034, 5.981, w - 0.074, 0.019, 0.026, 0.007)
    face(F, 0.474, 5.932, 1.243, 0.255, 0.022, 0.079)
    box(K, 0, 0.716, 5.968, 0.488, 0.258, 0.036, 0.014)
    panel("Number", 0, 0.718, 5.989, 0.422, 0.212)
    for s in [-1, 1]:
        for j in range(3):
            box(K, s * (0.358 + j * 0.077), 0.47, 5.957, 0.017, 0.206, 0.015)
        x = s * 0.921
        box(E, x, 0.685, 5.901, 0.421, 0.585, 0.132, 0.057)
        box(H, x, 0.695, 5.948, 0.382, 0.492, 0.068, 0.035)
        box(K, x, 0.702, 5.963, 0.345, 0.413, 0.043, 0.019)
        for j in [-1, 1]:
            disc("Crystal", x + j * 0.079, 0.754, 5.98, 0.075, 0.024, n=16)
            disc(E, x + j * 0.079, 0.754, 5.993, 0.056, 0.004, n=16)
            disc("Projector", x + j * 0.079, 0.754, 5.997, 0.04, 0.006, n=20)
            if not far:
                ring(H, x + j * 0.079, 0.754, 5.996, 0.058, 0.004, n=24)
        for y, w, m in [(0.894, 0.319, "Amber"), (0.612, 0.312, "Projector"), (0.547, 0.26, "Crystal")]:
            box(m, x, y, 5.985, w, 0.045, 0.025, 0.009)
        box(B, s * 0.984, 1.431, 5.762, 0.389, 0.797, 0.334, 0.091)
        box(E, s * 0.973, 1.39, 5.923, 0.211, 0.478, 0.031, 0.015)
        for j in range(4):
            box(K, s * 0.973, 1.24 + 0.094 * j, 5.944, 0.193, 0.046, 0.024, 0.008)
        box("Amber", s * 1.15, 0.913, 5.682, 0.025, 0.071, 0.236, 0.011)
        box("Projector", s * 0.984, 0.377, 5.932, 0.205, 0.039, 0.021, 0.009)
    # Angular center ornament
    face(B, 1.556, 5.975, 0.344, 0.186, 0.018, 0.07)
    for s in [-1, 1]:
        beam(H, (0, 1.521, 5.993), (s * 0.105, 1.594, 5.993), 0.021, 0.013, 0.004)


def glazing():
    # Curved screen seats in the sloping front pillars.
    def front(x, y):
        return 5.949 - 0.133 * (y - 1.948) - 0.084 * (x / 1.08) ** 4

    x, y = np.meshgrid(np.linspace(-1.074, 1.074, 31), np.linspace(1.95, 3.001, 6))
    surface("Windshield", np.stack([x, y, front(x, y)], 2))
    for yy in [1.963, 2.983]:
        tube(F, [(xx, yy, front(xx, yy)) for xx in x[0]], 0.034)
    box(B, 0, 1.883, 5.739, 2.261, 0.201, 0.416, 0.077)
    box(E, 0, 1.901, 5.925, 2.122, 0.11, 0.06, 0.028)
    for a in [-0.698, -0.005, 0.683]:
        pts = [
            (a + i, 2.053 + i * 0.091, front(a + i, 2.053 + i * 0.091) + 0.022)
            for i in np.linspace(-0.31, 0.31, 9)
        ]
        tube(F, pts, 0.014, 6)
        beam(K, (a - 0.225, 1.911, 5.975), pts[4], 0.026, 0.021, 0.004)
    for s in [-1, 1]:
        x = s * 1.122
        box(B, x * 0.99, 2.451, 3.886, 0.129, 1.262, 0.911, 0.054)
        box(B, x * 0.983, 1.501, 4.68, 0.169, 0.924, 2.497, 0.064)
        box(B, x * 0.985, 1.757, 5.019, 0.152, 0.393, 1.535, 0.047)
        panel_side = [(x, 1.953, 4.346), (x, 1.953, 5.706), (x, 3, 5.563), (x, 3, 4.346)]
        quad("Glass", *(panel_side if s == -1 else panel_side[::-1]))
        tube(F, panel_side + panel_side[:1], 0.033, 8)
        tube(F, [(1.064 * s, y, front(1.064, y)) for y in [1.957, 3]], 0.042)
        beam(B, (1.09 * s, 1.913, 5.765), (1.09 * s, 3.052, 5.617), 0.171, 0.221, 0.053)
        box(B, 1.113 * s, 2.968, 4.777, 0.133, 0.127, 1.918, 0.047)
        box(K, 1.139 * s, 2.472, 4.343, 0.068, 1.126, 0.085, 0.023)
        # Door reveal, waist rail, handle and latch.
        for z in [4.238, 5.69]:
            box(F, s * 1.191, 1.5, z, 0.009, 0.732, 0.014)
        box(F, s * 1.191, 1.144, 4.965, 0.008, 0.016, 1.459)
        box(B, s * 1.193, 1.385, 4.977, 0.019, 0.047, 1.403, 0.009)
        box(E, s * 1.191, 1.731, 4.496, 0.054, 0.133, 0.286, 0.027)
        box(M, s * 1.219, 1.747, 4.497, 0.031, 0.046, 0.237, 0.012)
        box(F, s * 1.179, 2.405, 4.234, 0.005, 1.112, 0.015)
        for i in range(5):
            box(K, s * 1.179, 2.156 + i * 0.094, 3.743, 0.012, 0.05, 0.362, 0.005)
        # Compact forward-mounted double mirrors within the box width.
        tube(
            K,
            [
                (s * 1.072, 2.906, 5.667),
                (s * 1.211, 2.947, 5.688),
                (s * 1.216, 2.851, 5.709),
                (s * 1.216, 2.012, 5.767),
                (s * 1.122, 1.923, 5.724),
            ],
            0.026,
        )
        for h, l in [(2.552, 0.474), (2.169, 0.223)]:
            with pose((s * 1.167, h, 5.735), ry(-s * 0.23)):
                box(E, 0, 0, 0, 0.133, l, 0.131, 0.051)
                box("Mirror", 0, 0, -0.063, 0.111, l - 0.048, 0.012, 0.005)
                box(K, 0, 0.012, 0.056, 0.122, l - 0.069, 0.019, 0.008)
        if not far:
            for j in range(3):
                box(H, s * 1.193, 1.537, 5.458 + j * 0.059, 0.011, 0.051, 0.033, 0.004)
    box(B, 0, 3.072, 4.611, 2.364, 0.214, 2.389, 0.098)
    box(B, 0, 3.176, 4.599, 2.282, 0.137, 2.283, 0.065)
    box(K, 0, 2.996, 5.781, 2.181, 0.072, 0.21, 0.029)
    for x in [-0.946, -0.828, 0, 0.828, 0.946]:
        box("Amber", x, 3.097, 5.8, 0.086, 0.048, 0.031, 0.013)
    box(B, 0, 2.086, 3.474, 2.31, 1.946, 0.117, 0.045)
    # Air deflector rises towards the box.
    x, t = np.meshgrid(np.linspace(-1, 1, 23), np.linspace(0, 1, 13))
    y = 3.19 + 0.463 * np.sin(t * 1.56) ** 1.34 - 0.139 * x**8
    surface(B, np.stack([x * 1.123, y, 5.565 - 2.155 * t - 0.097 * x**4], 2))
    for j in [0, -1]:
        a = np.stack([x[:, j] * 1.123, y[:, j], 5.468 - 2.155 * t[:, j]], 1)
        surface(B, np.stack([a, a * [0.985, 0, 1] + [0, 3.14, 0]]), rev=j == -1)


def curtains():
    # Two front leaves overlap by 5.2 cm. One-piece sides stack at the B pillars.
    matcolor = rgb("45627d")
    for name, s in [("CurtainFront", 0), ("CurtainR", -1), ("CurtainL", 1)]:
        target = []
        with node(name):
            for a in [-1, 1] if s == 0 else [s]:
                u, v = np.meshgrid(
                    np.linspace(0, 1, 153 if not far else 57), np.linspace(0, 1, 21 if not far else 4)
                )
                phase = (
                    u * tau * (16 if s else 13)
                    + 0.43 * np.sin(31 * u + v * 2)
                    + 0.45 * np.sin(9 * u - v * 3)
                )
                wave = np.cos(phase) + 0.18 * np.sin(2 * phase)
                hem = 0.007 * np.sin(27 * u + v) + 0.006 * wave
                y = 1.912 + 1.102 * v + hem * (1 - v)

                def coords(opened):
                    amp = 0.022 + 0.003 * (1 - v) if not opened else 0.027
                    if s:
                        length = 1.563 - 0.141 * v if not opened else 0.136 + 0.057 * (2 * v - 1) ** 2
                        return np.stack([s * (1.043 + amp * wave), y, 4.266 + u * length], 2)
                    length = 1.105 if not opened else 0.129 + 0.056 * (2 * v - 1) ** 2
                    return np.stack(
                        [
                            a * (1.079 - u * length),
                            y,
                            5.795 - 0.135 * v + amp * wave + 0.03 * a * np.maximum(0, 10 * u - 9),
                        ],
                        2,
                    )

                dark = 0.77 + 0.17 * wave + 0.046 * np.sin(11 * u) + 0.15 * (v < 0.08)
                surface("Folds", coords(False), c=matcolor * dark[..., None], rev=a == 1)
                target.append(coords(True).reshape(-1, 3))
        if not far:
            keys[name] = {"open": np.concatenate(target)}
    if far:
        return
    with node("RestSign", (-1.097, 2.431, 4.976), ry(-pi / 2)):
        box(G, 0, 0, 0, 0.661, 0.406, 0.008, 0.004, c="f7f3dc")
        panel("Notice", 0, 0, 0.0045, 0.659, 0.403)
        for x in [-0.219, 0.219]:
            tube(F, [(x, 0.171, 0.007), (0, 0.512, 0.011)], 0.004)
            disc("Satin", x, 0.171, 0.005, 0.013, 0.005, n=16)
            disc(F, x, 0.171, 0.008, 0.007, 0.004, n=12)
        disc("Satin", 0, 0.516, 0.011, 0.032, 0.015)
        disc(F, 0, 0.516, 0.018, 0.013, 0.005)


def cabin():
    box(K, 0, 1.143, 4.608, 2.293, 0.163, 2.33, 0.036)
    box("Cotton", 0, 1.238, 4.6, 2.12, 0.033, 2.116, c="36343a")
    box(K, 0, 1.638, 5.583, 2.074, 0.606, 0.368, 0.084)
    box(F, 0, 1.907, 5.55, 2.111, 0.108, 0.431, 0.052)
    for s in [-1, 1]:
        x = 0.625 * s
        box(K, x, 1.371, 4.838, 0.404, 0.269, 0.417, 0.058)
        box("Cotton", x, 1.524, 4.841, 0.573, 0.145, 0.523, 0.062, c="405468")
        with pose((x, 1.914, 4.54), rx(-0.107)):
            box("Cotton", 0, 0, 0, 0.538, 0.806, 0.139, 0.065, c="405468")
            box("Cotton", 0, 0.488, 0, 0.361, 0.221, 0.151, 0.068, c="263949")
            for i in [-1, 1]:
                box("Cotton", 0.219 * i, 0, 0.055, 0.119, 0.719, 0.102, 0.05, c="293b4c")
                box("Cotton", 0.241 * i, -0.333, 0.29, 0.098, 0.106, 0.46, 0.047, c="293b4c")
                cyl(M, i * 0.095, 0.395, 0, 0.013, 0.12)
            if not far:
                for i in range(8):
                    box("Cotton", 0, -0.207 + i * 0.065, 0.069, 0.298, 0.009, 0.008, 0.004, c="627386")
        box(K, s * 1.066, 1.558, 4.972, 0.098, 0.713, 1.43, 0.039)
        box(E, s * 1.014, 1.688, 4.937, 0.114, 0.079, 0.514, 0.034)
        tube(M, [(s * 1.019, 1.739, 4.889), (s * 0.987, 1.759, 4.992), (s * 1.019, 1.759, 5.06)], 0.014)
    if far:
        return
    # Cab trim, safety belts, an adjustable latch and twin stalks.
    for s in [-1, 1]:
        box("Cotton", s * 0.992, 2.225, 4.287, 0.035, 1.353, 0.096, 0.016, c="243341")
        box(K, s * 0.969, 2.421, 4.39, 0.057, 0.357, 0.094, 0.021)
        tube(F, [(s * 0.953, 2.476, 4.403), (s * 0.921, 2.369, 4.494), (s * 0.967, 1.343, 4.521)], 0.019)
        box(M, s * 0.949, 2.392, 4.476, 0.089, 0.064, 0.021, 0.009)
        box(E, s * 0.949, 1.721, 4.756, 0.084, 0.069, 0.165, 0.021)
        for j in range(2):
            box(K, s * 0.941, 1.758, 4.728 + j * 0.061, 0.046, 0.012, 0.043, 0.005)
        box(K, s * 0.308, 1.579, 4.681, 0.056, 0.123, 0.082, 0.023)
        box("Enamel", s * 0.308, 1.641, 4.682, 0.038, 0.016, 0.051, 0.006, c="b72e21")
        tube(
            F,
            [
                (-0.625, 1.919, 5.231),
                (-0.625 + 0.142 * s, 1.929, 5.248),
                (-0.625 + 0.208 * s, 1.967, 5.261),
            ],
            0.012,
        )
        tube(K, [(-0.625 + 0.184 * s, 1.952, 5.256), (-0.625 + 0.254 * s, 1.995, 5.275)], 0.022)
    with node("Bunk"):
        box(K, 0, 1.393, 3.911, 2.166, 0.289, 0.772, 0.045)
        box("Cotton", 0, 1.535, 3.918, 2.134, 0.144, 0.746, 0.071, c="eee7d4")
        a = np.linspace(0, tau, 61)
        tube(
            "Cotton",
            np.stack([-0.774 + 0.226 * np.cos(a), a * 0 + 1.681, 3.913 + 0.271 * np.sin(a)], 1),
            0.004,
            c="ddc8a4",
        )
        ell("Cotton", -0.774, 1.681, 3.913, 0.227, 0.076, 0.271, 36, 16, c="fff6e2")
        for j in range(3):
            tube(
                "Cotton",
                [(x, 1.55 + j * 0.018, 4.292 + 0.004 * sin(14 * x)) for x in np.linspace(-1, 1, 41)],
                0.005,
                c="b38961",
            )
        box(K, 0, 2.755, 3.736, 2.081, 0.337, 0.391, 0.035)
        for s in [-1, 1]:
            box("Satin", s * 0.513, 2.747, 3.94, 0.975, 0.27, 0.023, 0.011, c="ccc5bd")
            box(F, s * 0.513, 2.694, 3.958, 0.155, 0.029, 0.02, 0.008)
        box("Cotton", 0, 2.257, 3.552, 2.037, 1.427, 0.062, 0.03, c="887d72")
        for x in [-0.81, -0.4, 0, 0.4, 0.81]:
            box("Cotton", x, 2.242, 3.581, 0.009, 1.355, 0.008, c="625548")
    box(G, 0, 2.932, 4.101, 0.321, 0.059, 0.176, 0.023, c="faf5df")
    box(K, 0, 2.909, 5.427, 1.847, 0.118, 0.317, 0.035)
    for x in [-0.57, 0.57]:
        box(F, x, 2.823, 5.453, 0.605, 0.066, 0.244, 0.029)
    box(K, 0, 1.584, 4.896, 0.388, 0.241, 0.706, 0.039)
    cyl(F, 0, 1.713, 4.957, 0.062, 0.023, 22)
    box(F, -0.625, 1.958, 5.417, 0.566, 0.242, 0.268, 0.086)
    with pose((-0.625, 1.969, 5.287), ry(pi)):
        for x in [-0.126, 0.126]:
            disc(M, x, 0, 0, 0.092, 0.017)
            disc(E, x, 0, 0.012, 0.085, 0.015)
            for j in range(13):
                with pose((x, 0, 0.022), rz(-2.29 + j * 0.384)):
                    box(G, 0, 0.069, 0, 0.004, 0.014, 0.003)
            beam(G, (x, 0, 0.023), (x - 0.044, 0.048, 0.023), 0.005, 0.004, c="ea603d")
    box(E, 0, 1.778, 5.38, 0.322, 0.2, 0.069, 0.026)
    box(G, 0, 1.778, 5.341, 0.277, 0.145, 0.011, c="3b6380")
    for x in [-0.209, 0.212, 0.874]:
        box(F, x, 1.797, 5.381, 0.121, 0.153, 0.031, 0.01)
        for y in range(5):
            box(M, x, 1.744 + y * 0.026, 5.36, 0.099, 0.007, 0.007)
    tube(K, [(-0.625, 1.29, 5.354), SW], 0.071, 16)
    with node("SteeringWheel", SW, rx(ANGLE)):
        extras["SteeringWheel"] = dict(axis=AXIS)
        ring(F, 0, 0, 0, 0.23, 0.021, n=72)
        for i in [-1, 1]:
            beam(K, (i * 0.038, 0, 0), (i * 0.225, 0.023, 0), 0.052, 0.039, 0.012)
            beam(M, (i * 0.039, -0.038, 0), (i * 0.103, -0.2, 0), 0.028, 0.023, 0.009)
            for j in range(3):
                box(M, i * (0.098 + 0.026 * j), 0.009, -0.021, 0.017, 0.017, 0.008, 0.003)
        box(F, 0, 0, 0, 0.181, 0.139, 0.082, 0.034)
        disc(H, 0, 0.003, -0.042, 0.03, 0.006)
        disc(K, 0, 0.003, -0.046, 0.023, 0.005)


def make(lod):
    global far
    far = lod
    palette()
    with node("Car"):
        freight()
        with node("Cab"):
            extras["Cab"] = dict(
                driver_hip=HIP,
                steering_center=SW,
                steering_axis=AXIS,
                steering_radius=0.23,
                floor_y=1.2545,
            )
            grille()
            glazing()
            cabin()
            curtains()
        chassis()
    scene("truck_far" if far else "truck")


if __name__ == "__main__":
    for lod in [False, True]:
        make(lod)
