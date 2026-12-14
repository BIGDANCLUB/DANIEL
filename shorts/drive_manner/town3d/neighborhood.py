from mesh import *
from street import hedge, tree
from building import frame, hip_roof


def pane(x, y, w, h, seed, screen=False):
    r = Random(seed)
    with pose((x, y, 0)):
        col = r.choice(["465058", "334148", "40535b", "5f7480"])
        box("Iron", 0, 0, 0.022, w + 0.09, h + 0.082, 0.066)
        box("Metal", 0, 0, 0.057, w, h, 0.026, c=col)
        # Aluminium sliding sash, a reveal, lintel flashing and fine horizontal rails.
        for dx in [-0.5, 0, 0.5]:
            box("Zinc", dx * w, 0, 0.083, 0.037, h, 0.048)
        for a in [-0.5, 0.5]:
            box("Zinc", 0, h * a, 0.077, w + 0.032, 0.041, 0.064)
        box("Rail", 0, h * 0.54 + 0.035, 0.114, w + 0.21, 0.047, 0.252)
        if screen:
            for i in range(8):
                box(
                    "Metal",
                    w * 0.207,
                    (i * 0.114 - 0.413) * h,
                    0.099,
                    w * 0.412,
                    h * 0.066,
                    0.043,
                    c="958978",
                )
        elif r.random() < 0.66:
            for dx in [-1, 1]:
                box("Metal", dx * w * 0.414, 0, 0.072, w * 0.121, h * 0.952, 0.003, c="aaa699")
            box("Zinc", 0, -h * 0.169, 0.074, w, 0.022, 0.045)


def ac(x, y, z):
    with pose((x, y, z)):
        box("Rail", 0, 0, 0, 0.844, 0.549, 0.333)
        box("Grate", -0.108, 0.003, 0.168, 0.484, 0.473, 0.006)
        for j in range(11):
            box("Rail", -0.108, -0.211 + j * 0.041, 0.181, 0.492, 0.014, 0.026)
        box("Zinc", 0.26, 0.138, 0.172, 0.146, 0.081, 0.014)
        for dx in [-0.289, 0.289]:
            box("Cement", dx, -0.314, 0, 0.134, 0.098, 0.403)
        tube("Rail", [(0.379, 0.087, 0), (0.513, 0.153, -0.074), (0.501, 0.432, -0.181)], 0.031, 6)


def balcony(x, y, w, c):
    with pose((x, y, 0.028)):
        box("Cement", 0, 0, 0.547, w, 0.183, 1.179)
        box("Plaster", 0, 0.384, 1.058, w, 0.883, 0.155, c=c)
        for dx in [-1, 1]:
            box("Plaster", dx * (w / 2 - 0.071), 0.383, 0.515, 0.143, 0.884, 1.027, c=c)
        box("Metal", 0, 0.845, 1.063, w + 0.041, 0.048, 0.205, c="5c5450")
        box("Iron", 0, 1.072, 1.078, w, 0.052, 0.048)
        for j in range(15):
            box("Iron", w * (j / 14 - 0.49), 0.953, 1.076, 0.021, 0.222, 0.026)
        for i in [-1, 1]:
            box("Zinc", w * 0.432 * i, 1.121, 0.136, 0.031, 2.431, 0.081)
            box("Zinc", w * 0.432 * i, 2.082, 0.346, 0.062, 0.049, 0.497)
        tube("Zinc", [(-w * 0.472, 2.134, 0.474), (w * 0.472, 2.134, 0.474)], 0.022, 6)


def fence(x, z, w, h):
    with pose((x, 0, z)):
        box("Block", 0, h * 0.5, 0, w, h, 0.213)
        box("Cement", 0, h, 0, w + 0.054, 0.078, 0.258)
        for j in [-1, 1]:
            box("Cement", 0.5 * (w - 0.2) * j, h * 0.629, 0, 0.306, 1.28 * h, 0.311)
        for j in range(6):
            box("Metal", 0, h + 0.09 + j * 0.094, 0, w - 0.142, 0.059, 0.035, c="4b4541")


def home(x, z, ang, seed, kind=0, close=False):
    r = Random(seed)
    w = r.uniform(7.16, 8.91)
    d = r.uniform(6.23, 8.09)
    wall = r.choice(["eee6d0", "e4d5be", "dbc5ac", "ecede3", "d8d3c5", "bac5c6"])
    accent = r.choice(["8c7661", "6a625c", "bb9d7a", "cab095", "8a807a", "bbb9b3"])
    with pose((x, -0.013, z), ry(ang)):
        box("Cement", 0, 0.204, -d / 2, w + 0.23, 0.477, d + 0.14, c=0.83)
        box("Plaster", 0, 1.773, -d / 2, w, 2.943, d, c=wall)
        upper = kind != 2
        roof = 6.216 if upper else 3.251
        recess = 0.454 if upper and seed % 3 != 1 else 0.026
        if upper:
            box("Plaster", 0, 4.696, -d / 2 - recess / 2, w - 0.307, 3.014, d - recess, c=wall)
            box("Metal", 0, 3.184, -d / 2, w + 0.209, 0.119, d + 0.232, c=accent)
            with pose((0, 0, -recess)):
                for side in [-1, 1]:
                    pane(side * w * 0.243, 4.541, 2.309, 1.996 if side > 0 else 1.496, seed + side)
                if kind != 1:
                    balcony(w * 0.212, 3.309, 3.576, accent)
                if kind == 1:
                    box("Metal", 0, 5.713, 0.225, w + 0.126, 0.096, 0.631, c="4c5151")
        with pose((0, roof, -d * 0.5)):
            if kind == 1:
                box("Plaster", 0, 0.077, 0, w + 0.627, 0.31, d + 0.432, c=wall)
                box("Zinc", 0, 0.25, 0, w + 0.693, 0.078, d + 0.483)
                for j in (-1, 1):
                    box("Grate", j * w * 0.435, 0.34, 0, 0.092, 0.263, d * 0.89)
            else:
                hip_roof(
                    w + 0.853, d + 0.822, 0, 1.313, shade=V([0.67, 0.76, 0.92]) * r.uniform(0.81, 1.189)
                )
        for dx in (-1, 1):
            tube(
                "Metal",
                [
                    (dx * (w * 0.5 - 0.146), 0.097, 0.083),
                    (dx * (w * 0.5 - 0.146), 3.278, 0.083),
                    (dx * (w * 0.5 - 0.342), 3.38, 0.083 - recess),
                    (dx * (w * 0.5 - 0.342), roof, -recess + 0.032),
                ],
                0.052,
                7,
                c="796859",
            )
            if close:
                with pose((dx * w * 0.5, 0, -d * 0.5), ry(dx * pi * 0.5)):
                    pane(0.971, 1.859, 1.319, 1.03, seed, True)
                    if upper:
                        with pose((-0.393, 0, -0.153)):
                            pane(0.923, 4.583, 1.673, 1.298, seed + 3)
                            pane(-1.717, 4.94, 1.024, 0.648, seed + 5)
                    ac(-0.96, 0.36, 0.219)
                    box("Metal", -1.201, 1.359, 0.118, 0.483, 0.932, 0.207, c="d2cbbf")
                    for i in [-1, 1]:
                        tube(
                            "Zinc",
                            [(-1.19 + i * 0.135, 0.002, 0.136), (-1.19 + i * 0.135, 0.957, 0.136)],
                            0.023,
                            6,
                        )
        if kind == 1:
            box("Brick", 0, 1.675, 0.017, w - 0.03, 2.837, 0.047)
            box("Iron", 0, 1.417, 0.056, w * 0.81, 2.527, 0.067)
            for j in range(5):
                dx = (j - 2) * w * 0.158
                box("Tint", dx, 1.454, 0.118, w * 0.149, 2.339, 0.072)
                box("Zinc", dx, 0.602, 0.17, w * 0.154, 0.066, 0.073)
            box("Paint", 0, 3.037, 0.122, w * 0.871, 0.989, 0.166, c="f5eddd")
            panel("Flowers" if seed % 2 else "Bakery", 0, 3.049, 0.211, w * 0.761, 0.927)
            with pose((0, 2.574, 0.487), rx(0.332)):
                box("Paint", 0, 0, 0, w * 0.865, 0.083, 0.91, c="456558" if seed % 2 else "944122")
                box(
                    "Paint", 0, -0.092, 0.436, w * 0.865, 0.139, 0.056, c="456558" if seed % 2 else "944122"
                )
            for s in [-1, 1]:
                box("Timber", s * w * 0.276, 0.338, 0.657, 1.147, 0.711, 0.678)
                hedge(s * w * 0.276, 0.668, 0.639, 1.052, 0.526, 0.742, seed + s + 3)
        else:
            pane(-w * 0.271, 1.684, 2.637, 1.681, seed + 1, seed % 4 == 0)
            box("Metal", 0.431, 1.433, 0.086, 1.268, 2.314, 0.176, c="3a3331")
            box("OakDark", 0.398, 1.451, 0.186, 1.092, 2.251, 0.048, vertical=True)
            for dx in [-0.352, -0.243, -0.134]:
                box("Tint", 0.398 + dx, 1.642, 0.236, 0.057, 1.698, 0.042)
            box("Zinc", 0.798, 1.371, 0.276, 0.04, 0.541, 0.057)
            box("Cement", 0.421, 0.128, 0.451, 1.841, 0.329, 1.041)
            box("Cement", 0.421, 0.072, 1.091, 2.021, 0.161, 0.354)
            box("Metal", 0.442, 2.713, 0.502, 2.386, 0.134, 1.16, c=accent)
            if seed % 3 == 0:
                box("Iron", w * 0.312, 1.395, 0.036, 2.451, 2.731, 0.079)
                for j in range(17):
                    box("Metal", w * 0.312, 0.176 + j * 0.152, 0.087, 2.286, 0.141, 0.049, c="a2a09c")
            else:
                pane(w * 0.318, 1.937, 1.419, 0.941, seed)
                ac(w * 0.328, 0.362, 0.278)
            fence(-w * 0.278, 2.191, 0.468 * w, 0.811)
            hedge(-w * 0.281, 0, 1.472, 0.386 * w, 0.76, 1.506, seed)
            if close:
                tree(-w * 0.386, 0, 1.463, 4.752, seed + 242, 0.64, True)
            box("Block", 1.755, 0.663, 2.169, 0.523, 1.316, 0.359)
            box("Iron", 1.756, 1.049, 2.348, 0.436, 0.177, 0.04)
            box("Rail", 1.756, 1.059, 2.382, 0.294, 0.038, 0.054)


def blocks():
    with node("Neighbors"):
        for side in [-1, 1]:
            for i in range(4):
                x = (16.472 + 10.861 * i) * side
                home(
                    x,
                    9.814 if side < 0 and i == 0 else 9.286,
                    0,
                    22 + side + 2 * i,
                    [0, 1, 0, 2][i] if side < 0 else [1, 0, 0, 2][i],
                    i < 2,
                )
                if i < 2:
                    home(x, -2.111, 0, 118 + side + i, 0, i == 0)
        for j in range(10):
            x = -45.912 + j * 10.578
            home(x, 28.536 + 0.643 * cos(j), pi, 34 + j, [0, 1, 2, 0, 1, 0, 0, 2, 1, 0][j], 2 <= j <= 7)
    r = Random(5856)
    with node("Horizon"):
        for side in [0, 1, 2, 3]:
            with pose(r=ry(side * pi * 0.5)):
                for j in range(13):
                    x = -62 + j * 10.2
                    z = (
                        40 + r.uniform(3, 17)
                        if side == 0
                        else (22 + r.uniform(-3, 6) if side == 2 else 58 + r.uniform(-1, 4))
                    )
                    h = r.uniform(5.25, 15.45)
                    box(
                        "Plaster",
                        x,
                        h / 2,
                        z,
                        9.568,
                        h,
                        8.63,
                        c=r.choice(["a6acaf", "ddd4ba", "b5abab", "d4c1a8"]),
                    )
                    box("Zinc", x, h + 0.116, z, 9.912, 0.225, 8.937)
                    box("Cement", x + 2.144, h + 0.677, z + 0.271, 2.165, 1.371, 2.56)
                    for f in range(int(h // 2.831)):
                        y = h - 1.777 - f * 2.831
                        for k in range(4):
                            dx = x - 3.37 + 2.245 * k
                            box("Tint", dx, y, z - 4.333, 1.351, 1.382, 0.085)
                            if side == 2 and abs(dx) < 23:
                                box("Metal", dx, y, z - 4.384, 0.052, 1.381, 0.03, c="bac0ba")
                                box("Zinc", dx, y - 0.707, z - 4.397, 1.427, 0.076, 0.154)
                                box("Metal", dx, y + 0.728, z - 4.481, 1.6, 0.093, 0.392, c="ada69b")
                        if j % 3:
                            box("Plaster", x, y - 0.771, z - 4.571, 9.193, 0.47, 0.834, c="c3c7c6")
                if side == 2:
                    for j in range(9):
                        x = -38.821 + j * 9.823
                        box("Block", x, 0.881, 8.83, 9.817, 1.833, 0.239)
                        hedge(x, 0, 8.151, 9.605, 0.777, 2.596, 22 + j)
        # Hazy ridges beyond the last row of houses.
        for k in [0, 1]:
            a = np.linspace(0, tau, 161)
            height = (
                10
                + k * 5
                + 3.61 * np.sin(a * 6 + k)
                + 2.626 * np.sin(a * 13)
                + 1.71 * np.sin(a * 24)
                + np.cos(43 * a)
            )
            p = np.stack([np.cos(a) * (69 + 13 * k), np.zeros_like(a), np.sin(a) * (69 + 13 * k)], -1)
            surface("Paint2", [p - Y * 1.2, p + height[:, None] * Y], c=["76877e", "85939c"][k])
