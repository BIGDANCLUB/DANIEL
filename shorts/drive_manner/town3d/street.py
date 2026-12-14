from mesh import *
from lot import cover
from building import frame, hip_roof
from plants import tree, hedge


def rail(x, z, w, facing):
    with pose((x, 0.023, z), ry(pi if facing == -1 else 0)):
        n = math.ceil(w / 2.25)
        for j in range(n + 1):
            dx = -w / 2 + w * j / n
            cyl("Rail", dx, 0.321, -0.055, 0.057, 0.673, 10)
            cyl("Zinc", dx, 0.656, -0.055, 0.058, 0.018, 10)
            box("Grate", dx, 0.474, 0.002, 0.049, 0.091, 0.098)
            for y in [0.426, 0.543]:
                ell("Zinc", dx, y, 0.137, 0.016, 0.017, 0.008, 8, 4)
            if j % 2 == 0:
                cyl("Zinc", dx, 0.714, -0.052, 0.018, 0.125, 8)
                tube("Rail", [(dx - 0.023, 0.802, -0.052), (dx + 0.023, 0.802, -0.052)], 0.048, 12)
                tube(
                    "Paint",
                    [(dx - 0.027, 0.802, -0.052), (dx + 0.027, 0.802, -0.052)],
                    0.039,
                    12,
                    c="ec9235",
                )
        profile = [
            (0.313, 0.075),
            (0.335, 0.113),
            (0.36, 0.127),
            (0.383, 0.127),
            (0.45, 0.074),
            (0.498, 0.074),
            (0.578, 0.129),
            (0.599, 0.128),
            (0.621, 0.112),
            (0.644, 0.064),
        ]
        lines = []
        for y, d in profile:
            lines.append(
                [
                    (x, y, d + dz)
                    for x, dz in [
                        (-w / 2 - 0.218, 0.084),
                        (-w / 2 - 0.211, 0.037),
                        (-w / 2 - 0.18, 0),
                        (w / 2 + 0.18, 0),
                        (w / 2 + 0.211, 0.037),
                        (w / 2 + 0.218, 0.084),
                    ]
                ]
            )
        surface("Rail", lines)
        surface("Rail", V(lines) - [0, 0, 0.006], rev=True)
        for j in (1, -1):
            with pose((w * j * 0.5, 0.484, 0.022)):
                box("Rail", 0.175 * j, 0, 0.029, 0.092, 0.331, 0.071, 0.02)


def crossing():
    for k in range(7):
        box("Paint", 18.677, -0.126, 16.946 + k * 0.929, 3, 0.002, 0.48, c="eee9d5")
    for x, z in [(15.4, 21.37), (22.013, 18.034)]:
        box("White", x, -0.126, z, 0.389, 0.003, 2.84)


def roadway():
    r = Random(111)
    with node("Street"):
        box("Soil", 0, -0.432, 0, 173, 0.48, 161)
        box("Cement", 0, -0.125, -15, 131, 0.227, 57.988)
        box("Cement", 0, -0.07, 42.586, 131, 0.113, 34.4)
        box("Tar", 0, -0.157, 19.701, 128, 0.057, 6.94)
        # Centre and shoulder paint, drainage strip. Lowered driveway exactly at the gate.
        for i in range(90):
            box(
                "Paint",
                -62.3 + i * 1.399,
                -0.126,
                19.71,
                1.399,
                0.002,
                0.145,
                c=rgb("e99b41") * r.uniform(0.81, 1.0),
            )
        for z in [16.716, 22.682]:
            box("White", 0, -0.126, z, 125, 0.003, 0.131, c=0.827)
        for i in range(2):
            sidewalk = 15.119 + 9.151 * i
            direction = (-1) ** i
            z = 16.234 + 6.934 * i
            for k in range(-39, 40):
                isgate = abs(k) <= 2 and (not i)
                isramp = (k == 3 or k == -3) and not i
                x = k * 1.8
                c = r.uniform(0.54, 0.74)
                if isgate:
                    sheet("Cement", (x, -0.054, sidewalk - 0.05), (1.8, 0, 0), (0, 0.108, -2.141), c=c)
                elif isramp:
                    # Taper from the sloping driveway to the level footway.
                    sign = 1 if x > 0 else -1
                    a, b, c1 = x - 0.9 * sign, x - 0.21 * sign, x + 0.9 * sign
                    grid = [
                        [(a, -0.108, 16.134), (b, 0.0265, 16.134), (c1, 0.0265, 16.134)],
                        [(a, 0, 13.998), (b, 0.0265, 13.998), (c1, 0.0265, 13.998)],
                    ]
                    surface("Cement", grid, c=c, rev=sign < 0)
                else:
                    box("Cement", x, -0.051, sidewalk, 1.797, 0.155, 2.234, c=c)
                for j in [-0.45, 0.45]:
                    shade = r.uniform(0.71, 0.89)
                    if isramp and j * x < 0:
                        offset = x + j
                        side = 1 if x > 0 else -1
                        beam(
                            "Cement",
                            (offset - 0.448 * side, -0.115, z),
                            (offset + 0.448 * side, 0.05, z),
                            0.044,
                            0.203,
                            c=shade,
                        )
                    else:
                        box(
                            "Cement",
                            x + j,
                            -0.119 if isgate else -0.024,
                            z,
                            0.896,
                            0.028 if isgate else 0.19,
                            0.203,
                            c=shade,
                        )
                box("Cement", x, -0.147, z + 0.228 * direction, 1.796, 0.044, 0.278, c=0.58)
                if (k + 2) % 6 == 0:
                    with pose((x, -0.122, z + 0.227 * direction)):
                        box("Iron", 0, 0, 0, 0.564, 0.004, 0.221)
                        for b in range(14):
                            box("Grate", b * 0.04 - 0.264, 0.004, 0, 0.017, 0.009, 0.219, c=1.6)
                if not isgate and abs(x) < 34:
                    dx = x + (math.copysign(0.36, x) if isramp else 0)
                    width = 1.076 if isramp else 1.796
                    box("Paint", dx, 0.027, sidewalk - 0.178 * direction, width, 0.004, 0.289, c="c9a85c")
                    for l in range(4):
                        box(
                            "Paint",
                            dx,
                            0.032,
                            sidewalk + (0.06 * l - 0.265) * direction,
                            width,
                            0.007,
                            0.026,
                            c="e0bf68",
                        )
        for x in [-15.15, -7.17, 7.84, 17.08, 26.14]:
            bed(x, 15.71)
        for i in range(8):
            bed(-28.07 + i * 8.229, 23.67)
        for i in [-1, 1]:
            rail(i * 10.15, 16.014, 10.634, 1)
            rail(i * 7.88, 23.363, 14.343, -1)
            rail(i * 28.38, 16.038, 9.626, 1)
        crossing()
        for x in (-11.72, 6.54, 24.87):
            cover(x, 18.729, -0.126)


def bed(x, z):
    box("Soil", x, 0.069, z, 1.762, 0.074, 0.721)
    for side in [-1, 1]:
        box("Cement", x, 0.081, z + side * 0.359, 1.83, 0.105, 0.085)
        box("Cement", x + side * 0.884, 0.081, z, 0.085, 0.105, 0.67)


def pole(x, z, elec=True):
    with pose((x, 0, z)):
        lathe(
            "Cement",
            0,
            0,
            0,
            [(0.178, 0), (0.169, 1.1), (0.113, 10.76), (0.105, 11.7), (0, 11.721)],
            12,
            c=0.73,
        )
        for h in [1.534, 3.344, 4.857, 5.592, 6.364, 7.558, 8.692, 9.373, 10.435, 11.167]:
            cyl("Grate", 0, h, 0, 0.173 - 0.0045 * h, 0.067, 12)
        for j in range(15):
            h = 2.611 + 0.48 * j
            beam("Grate", (0, h, 0.024), (0.294 * (-1) ** j, h, 0.024), 0.022)
        cyl("Rubber", 0, 0.906, 0, 0.176, 1.105, 16)
        for h in [0.398, 0.487, 1.284, 1.4]:
            cyl("Paint", 0, h, 0, 0.179, 0.053, 16, c="efac29")
        box("Paint", 0, 2.08, 0.155, 0.199, 0.462, 0.025, c="115c75")
        panel("Pole", 0, 2.08, 0.17, 0.193, 0.443)
        with pose(r=ry(pi)):
            box("Zinc", 0, 2.08, 0.155, 0.201, 0.453, 0.026)
            panel("Pole", 0, 2.08, 0.17, 0.193, 0.443)
        for h, w in [(11.133, 2.615), (9.33, 1.876), (6.398, 0.991)]:
            box("Zinc", 0, h, 0, 0.119, 0.112, w)
            for j in [-1, 1]:
                beam("Grate", (0, h - 0.63, 0.08 * j), (0, h, 0.421 * w * j), 0.041, 0.035)
            for dz in [-0.434 * w, 0, 0.434 * w]:
                cyl("Iron", 0, h + 0.134, dz, 0.022, 0.288, 8)
                for q in range(3):
                    cyl("Ivory", 0, h + 0.097 + 0.064 * q, dz, 0.078, 0.038, 8)
        if elec:
            for sign in [-1, 1]:
                dz = 0.466 * sign
                cyl("Metal", 0, 8.516, dz, 0.22, 0.739, 16, c="9d9f95")
                for h in [8.165, 8.238, 8.761, 8.881]:
                    cyl("Zinc", 0, h, dz, 0.253, 0.038, 16)
                cyl("White", 0, 8.967, dz, 0.048, 0.18, 10)
                box("Zinc", 0, 8.118, 0, 0.215, 0.075, 1.26)
                tube(
                    "Black",
                    bez(
                        (0, 9.558, dz * 1.76),
                        (-0.32, 8.904, dz * 1.688),
                        (-0.211, 8.855, dz),
                        (0, 9.018, dz),
                    ),
                    0.012,
                    5,
                )
            box("Grate", -0.085, 5.522, 0.278, 0.49, 0.345, 0.273)
            for i in range(2):
                with pose((i * 0.197 - 0.17, 5.33, 0.323), rz(pi * 0.5)):
                    torus("Black", 0, 0, 0, 0.241, 0.019, 16, 5)
        tube("Zinc", [(0, 5.198, 0), (0, 5.232, 0.437), (0, 5.462, 0.842)], 0.031)
        box("Rail", 0, 5.47, 0.921, 0.198, 0.097, 0.681, 0.025)
        box("Ivory", 0, 5.42, 0.921, 0.163, 0.019, 0.628, 0.004)


def electric():
    with node("Power"):
        xs = [-55, -32.194, -11.284, 10.913, 31.71, 54]
        for j, x in enumerate(xs):
            pole(x, 15.681, j % 2 == 0)
        wires = [
            (11.411, -1.135, 0.013, 0.472),
            (11.411, 0, 0.012, 0.475),
            (11.411, 1.135, 0.013, 0.429),
            (9.601, -0.811, 0.016, 0.671),
            (9.601, 0.811, 0.016, 0.64),
            (7.513, 0.135, 0.021, 0.57),
            (6.664, -0.43, 0.026, 0.706),
            (6.664, 0.43, 0.014, 0.587),
            (5.582, 0.17, 0.025, 0.717),
            (5.798, 0.2, 0.009, 0.744),
            (5.936, 0.27, 0.011, 0.846),
        ]

        def sag(a, b, k, thick):
            t = np.linspace(0, 1, 17)[:, None]
            p = V(a) * (1 - t) + V(b) * t - 4 * k * t * (1 - t) * Y
            tube("Black", p, thick, 5, caps=False)

        for ia, (x, x2) in enumerate(zip(xs, xs[1:])):
            for y, d, r, k in wires:
                sag((x, y, d + 15.681), (x2, y, d + 15.681), k, r)
            for i in (0, 1):
                sag((x, 7.523 + i * 0.1, 15.681), (x - 3.55, 6.035 + i * 0.149, 26.61), 0.682, 0.011)
        for x in [-11.284, 10.913]:
            for i in (0, 1):
                end = (x * 0.572, 3.57 + i * 0.092, 0.037)
                sag((x, 6.51 + i * 0.074, 15.681), end, 1.045, 0.012)
        for x in [-35.744, -14.834, 7.363, 28.16]:
            cyl("Cement", x, 3.078, 26.61, 0.127, 6.156, 10, c=0.66)
            box("Grate", x, 6.035, 26.61, 0.147, 0.174, 0.572)


def convex_mirror():
    with pose((-4.956, 0, 15.503), ry(2.35)):
        orange = "f18231"
        cyl("Paint", 0, 1.43, 0, 0.039, 2.847, 14, c=orange)
        box("Metal", 0, 2.574, 0, 0.541, 0.056, 0.064, c=orange)
        with pose((-0.263, 2.802, 0.083), rx(pi * 0.56)):
            cyl("Paint", 0, 0, 0, 0.345, 0.091, 36, c=orange)
            ell("Nickel", 0, 0.034, 0, 0.327, 0.071, 0.327, 32, 9)
            torus("Rubber", 0, 0.052, 0, 0.327, 0.011, 36, 5)
        box("White", 0, 1.746, 0, 0.204, 0.37, 0.087, 0.006)
        panel("Caution", 0, 1.746, 0.045, 0.193, 0.355)
        for y in [0.27, 0.432, 1.271]:
            cyl("White", 0, y, 0, 0.041, 0.091, 14)


def standing():
    with node("Coffee_blade", (-8.902, 0, 2.628)):
        cyl("Cement", 0, 0.135, 0, 0.206, 0.261, 16, b=0.014)
        cyl("Green", 0, 2.095, 0, 0.091, 4.181, 16)
        for h in [0.246, 0.329, 2.577, 3.898, 4.159]:
            cyl("Brass", 0, h, 0, 0.098, 0.052, 16)
        box("Green", 0, 3.317, 0, 1.255, 1.765, 0.257, 0.046)
        for k in [0, pi]:
            with pose(r=ry(k)):
                panel("Blade", 0, 3.317, 0.13, 1.166, 1.654)
        cyl("Brass", 0, 1.608, 0, 0.095, 0.381)
        box("Rail", 0, 1.602, 0.031, 0.59, 0.589, 0.185, 0.021)
        panel("P_mark", 0, 1.602, 0.125, 0.554, 0.554)
        box("Zinc", 0, 4.221, 0, 1.324, 0.072, 0.34, 0.013)
    convex_mirror()


def vending(x, z, angle=0):
    with pose((x, 0.002, z), ry(angle)):
        for i in [-1, 1]:
            box("Cement", i * 0.383, 0.044, 0, 0.196, 0.086, 0.819, 0.009)
            box("Black", i * 0.383, 0.118, 0, 0.113, 0.083, 0.593)
        box("Paint", 0, 0.996, 0, 1.231, 1.709, 0.691, 0.031, c="b32320")
        box("Paint", 0, 0.996, 0.337, 1.214, 1.684, 0.129, 0.026, c="c72b24")
        box("Rail", 0, 1.33, 0.405, 1.124, 0.856, 0.048, 0.013)
        panel("Vending", 0, 0.618, 0.409, 0.628, 0.123)
        box("Rubber", 0.021, 0.389, 0.407, 0.816, 0.214, 0.038, 0.014)
        box("Tint", 0.021, 0.41, 0.431, 0.742, 0.145, 0.031, 0.008)
        box("Nickel", 0.021, 0.341, 0.458, 0.746, 0.026, 0.039)
        for i in range(5):
            box("Grate", -0.468, 0.217 + 0.017 * i, 0.403, 0.125, 0.008, 0.007)
        for i in range(3):
            y = 1.49 - i * 0.268
            box("Iron", 0, y, 0.435, 1.097, 0.061, 0.081)
            box("Paint", 0, y - 0.022, 0.479, 1.068, 0.013, 0.006, c="449ace")
            for j in range(11):
                x = -0.48 + j * 0.096
                cc = ["23272a", "b13b22", "f8cb44", "1f632e", "315b9b", "e7eaec", "9dc046"][
                    (i + j * 3 + j // 4) % 7
                ]
                bottle = i == 0 or (i + j) % 2 == 0
                cyl("Paint", x, y + 0.114, 0.46, 0.033, 0.147, 10, c=cc)
                cyl("Rail", x, y + 0.183, 0.46, 0.033, 0.013, 10)
                th = np.linspace(-1.16, 1.16, 7)
                row = np.stack(
                    [x + 0.034 * np.sin(th), np.full(th.shape, y + 0.061), 0.46 + 0.034 * np.cos(th)], 1
                )
                surface(
                    "Drink" + str((i + j * 3 + j // 4) % 7),
                    [row, row + [0, 0.104, 0]],
                    uv=np.stack(np.meshgrid(np.linspace(0, 1, 7), [1, 0]), -1),
                )
                if bottle:
                    cyl("Paint", x, y + 0.202, 0.46, 0.017, 0.029, 10, c=cc)
                box("Bulb", x, y + 0.007, 0.479, 0.048, 0.014, 0.015)
                box("Paint", x, y + 0.006, 0.487, 0.025, 0.009, 0.002, c="4c6888")
        panel("Glass", 0, 1.343, 0.496, 1.092, 0.809)
        box("Nickel", 0.41, 0.716, 0.429, 0.235, 0.312, 0.087, 0.015)
        panel("Cash", 0.406, 0.799, 0.474, 0.172, 0.076)
        box("Black", 0.418, 0.725, 0.478, 0.128, 0.023, 0.026)
        tube("Grate", [(0.351, 0.649, 0.473), (0.351, 0.649, 0.489)], 0.032)
        box("Black", -0.441, 0.704, 0.429, 0.179, 0.103, 0.064, 0.005)
        box("Iron", -0.441, 0.708, 0.468, 0.135, 0.023, 0.026)
        with pose((0.934, 0, 0.153)):
            cyl("Rail", 0, 0.435, 0, 0.211, 0.822, 18, b=0.04)
            cyl("Zinc", 0, 0.824, 0, 0.216, 0.056, 20)
            for i in [-1, 1]:
                cyl("Black", 0.091 * i, 0.853, 0, 0.064, 0.009, 16)


def street():
    from lettering import card

    card("P_mark", (432, 432), "#225784", [(216, 216, "P", 336, "#f9faf7", "Sans", "Black")], "#fff4e3")
    roadway()
    electric()
    standing()
    with node("Vendor"):
        vending(9.388, 1.989, -0.156)
        vending(-5.379, 26.149, pi)
