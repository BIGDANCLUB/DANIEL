"""Open-front recording corner. The operator stands behind the desk, facing +Z."""

from common import (
    Random,
    V,
    X,
    Y,
    Z,
    bez,
    box,
    colors,
    coral,
    cos,
    cyl,
    disc,
    ell,
    ivory,
    lathe,
    mat,
    node,
    np,
    panel,
    pi,
    pose,
    pot,
    rgb,
    ring,
    rx,
    ry,
    rz,
    sin,
    sun,
    surface,
    tau,
    teal,
    torus,
    tube,
    unit,
)
from pictures import pictures


def frame(x, y, z, w, h, m="Oak", c=1, b=0.037, d=0.052):
    for s in [-1, 1]:
        box(m, x + s * (w - b) / 2, y, z, b, h, d, 0.005, c, step=0.087, vertical=True)
        box(m, x, y + s * (h - b) / 2, z, w - 2 * b, b, d, 0.005, c, step=0.087)


def clock():
    with pose((-0.997, 1.911, -1.213)):
        disc("Enamel", 0, 0, 0.023, 0.229, 0.056, teal, 92, 0.012)
        ring("Enamel", 0, 0, 0.051, 0.213, 0.013, teal, 88)
        t = np.linspace(0, tau, 97)
        edge = V([np.cos(t), np.sin(t), t * 0]).T
        p = np.stack([edge * 0.206, edge * 0]) + 0.052 * Z
        surface("Dial", p, p[:, :, :2] / [0.425, -0.425] + 0.5)
        for theta, h, w, z, c in [
            (9 + 40 / 60, 0.117, 0.016, 0.057, "384448"),
            (8, 0.173, 0.011, 0.062, "d75836"),
        ]:
            with pose((0, 0, z), rz(-theta * tau / 12)):
                box("Enamel", 0, h / 2 - 0.012, 0, w, h + 0.024, 0.005, 0.0024, c)
        disc("Enamel", 0, 0, 0.065, 0.016, 0.012, sun)


def pinboard():
    with pose((0.367, 1.605, -1.21)):
        box("Cork", 0, 0, 0.012, 1.926, 0.89, 0.029, 0.009, step=0.052)
        frame(0, 0, 0.028, 1.95, 0.9, b=0.042)
        for x, y, w, h, a, m, c in [
            (-0.626, 0.099, 0.506, 0.377, 0.067, "Crayon 1", "ffda91"),
            (-0.091, 0.113, 0.485, 0.362, -0.07, "Crayon 2", "b6e0d2"),
            (0.554, 0.008, 0.521, 0.63, 0.014, "Schedule", "fbf3dc"),
        ]:
            with pose((x, y, 0.031), rz(a)):
                box("Paper", 0, 0, 0, w + 0.023, h + 0.023, 0.006, 0.002, c, step=0.04)
                panel(m, 0, 0, 0.0033, w, h)
                for s in [-1, 1]:
                    disc(
                        "Enamel",
                        s * (w / 2 - 0.018),
                        h / 2 - 0.013,
                        0.01,
                        0.014,
                        0.015,
                        teal if s < 0 else coral,
                        16,
                        0.003,
                    )
        # Paper tulips with folded petals and raised leaves.
        for i in range(6):
            with pose((i * 0.184 - 0.804, -0.352, 0.034), rz(0.118 * sin(2 * i))):
                box("Paper", 0, 0.054, 0, 0.009, 0.118, 0.006, 0.002, "789345")
                for s in [-1, 1]:
                    with pose((s * 0.025, 0.042, 0.006), rz(-s * 0.7)):
                        ell("Paper", 0, 0, 0, 0.017, 0.042, 0.004, 10, 5, "96bd54")
                c = [coral, "ffb938", "ff9eae"][i % 3]
                for j in [-1, 0, 1]:
                    with pose((j * 0.022, 0.137, 0.012 if j == 0 else 0.008), rz(-j * 0.45)):
                        ell("Paper", 0, 0, 0, 0.026, 0.045, 0.007, 12, 6, c)

    def at(t):
        return V([2.86 * t - 1.43, 2.402 - 0.184 * 4 * t * (1 - t), -1.195 + 0.044 * sin(t * pi)])

    tube("Cotton", [at(t) for t in np.linspace(0, 1, 49)], 0.004, 7, "bc9048")
    for i in range(13):
        a, b = at((i + 0.088) / 13), at((i + 0.91) / 13)
        q = (a + b) / 2
        tip = q + V([0.012, -0.157, 0.014])
        surface(
            "Cotton",
            [[tip - 0.001 * X, tip + 0.01 * Z, tip + 0.001 * X], [a, q + 0.01 * Z, b]],
            c=colors[i % 6],
        )
    for s in [0, 1]:
        disc("Enamel", *at(s), 0.015, 0.052, sun)


def bookcase():
    R = Random(128)
    with pose((-1.031, 0, -1.025)):
        box("Oak", 0, 0.545, -0.165, 0.886, 1.08, 0.025, 0.002, step=0.087)
        for s in [-1, 1]:
            box("Oak", 0.43 * s, 0.546, 0, 0.029, 1.092, 0.351, 0.005, step=0.072, vertical=True)
        for y in [0.065, 0.389, 0.742, 1.091]:
            box("Oak", 0, y, 0, 0.916 if y > 1 else 0.84, 0.032, 0.365, 0.006, step=0.067)
        for j, y in enumerate([0.081, 0.405, 0.758]):
            if j == 0:
                for s in [-1, 1]:
                    box("Enamel", 0.201 * s, y + 0.127, 0.035, 0.382, 0.254, 0.276, 0.012, "eddcb8", step=0.042)
                    box("Clay", 0.201 * s, y + 0.163, 0.175, 0.095, 0.032, 0.007, 0.003, "896147")
                    box("Enamel", 0.201 * s, y + 0.238, 0.033, 0.387, 0.03, 0.291, 0.007, teal)
                continue
            x = -0.402
            for i in range(14):
                w = R.uniform(0.034, 0.064)
                h = R.uniform(0.18, 0.303)
                if x + w > 0.406:
                    break
                z = R.uniform(-0.023, 0.011)
                c = R.choice(colors + ["f7dba9", "eb8f9a", "537497"])
                box("Paper", x + w / 2, y + h / 2, z, w, h, 0.245, 0.004, c, step=0.079)
                box("Paper", x + w / 2, y + h * 0.59, z + 0.123, w * 0.72, 0.085, 0.0016, 0.0006, ivory)
                for t in [0.03, h - 0.019]:
                    box("Paper", x + w / 2, y + t, z + 0.123, w * 0.87, 0.006, 0.0015, 0.0006, ivory)
                if j == 1:
                    disc("Graphite", x + w / 2, y + 0.063, z + 0.123, 0.009, 0.003, n=12)
                x += w + 0.002
        for j in range(3):
            with pose((0.221, 1.125 + 0.036 * j, 0.028), ry(j * 0.14)):
                box("Paper", 0, 0, 0, 0.263, 0.035, 0.186, 0.003, ivory)
                for s in [-1, 1]:
                    box("Paper", 0, s * 0.016, 0, 0.27, 0.004, 0.191, 0.001, colors[j])
    pot(-1.209, 1.107, -1.008, 0.782, 9, "f9ca67")
    pot(1.218, 0, -0.797, 1.33, 57)


def curtain(x, y, z, s, h, w):
    a, t = np.meshgrid(np.linspace(-1, 1, 43), np.linspace(0, 1, 32))
    gather = np.exp(-(((t - 0.334) / 0.19) ** 2))
    u = x + s * (0.064 * gather + w * 0.5 * a * (1 - 0.62 * gather) - 0.057 * t)
    v = y + h * t + 0.018 * np.cos(a * pi * 4) * ((1 - t) ** 6 + 0.28 * t**6)
    q = z + 0.056 * np.cos(a * pi * 4 + 0.44) * (1 - 0.58 * gather) + 0.028 * t
    c = rgb("ffdd8d") * np.where(np.abs(a[..., None]) > 0.96, 0.83, 1)
    surface("Cotton", np.stack([u, v, q], 2), c=c, rev=s < 0)
    box("Cotton", x + 0.044 * s, y + 0.334 * h, z, 0.19, 0.068, 0.096, 0.014, teal)


def walls():
    box("Maple floor", 0, -0.02, 0, 3.2, 0.04, 2.6, 0.003, step=0.052)
    box("Plaster", 0, 1.25, -1.26, 3.2, 2.5, 0.08, 0.003, step=0.082)
    for s in [-1, 1]:
        with pose((s * 1.56, 0, 0.04), ry(-s * pi / 2)):
            if s == -1:
                box("Plaster", 0, 1.25, 0, 2.52, 2.5, 0.08, 0.004, step=0.093)
                box("Cork", -0.1, 1.565, 0.06, 1.58, 0.84, 0.036, 0.006, step=0.06)
                frame(-0.1, 1.565, 0.082, 1.59, 0.86)
                for i in range(2):
                    with pose((-0.46 + i * 0.732, 1.58, 0.084), rz(0.043 * (-1) ** i)):
                        panel("Crayon " + str(3 - i), 0, 0, 0, 0.67, 0.506)
                        box("Paper", 0, 0.248, 0.003, 0.131, 0.052, 0.005, 0.0014, sun)
            else:
                # The exterior image sits beyond the sill in an actual opening.
                for u in [-1, 1]:
                    box("Plaster", u * 1.038, 1.25, 0, 0.444, 2.5, 0.08, 0.003, step=0.087)
                box("Plaster", 0, 0.442, 0, 1.634, 0.884, 0.08, 0.003, step=0.089)
                box("Plaster", 0, 2.341, 0, 1.634, 0.318, 0.08, 0.003, step=0.088)
                panel("Outside", 0, 1.532, -0.033, 1.642, 1.314)
                frame(0, 1.532, 0.052, 1.678, 1.336, b=0.055, d=0.106)
                for j in [-1, 1]:
                    frame(0.393 * j, 1.532, 0.034 + j * 0.017, 0.795, 1.23, "Enamel", "fff4d8", 0.027, 0.031)
                    box("Enamel", 0.393 * j, 1.36, 0.034 + j * 0.017, 0.773, 0.021, 0.031, 0.003, ivory)
                box("Oak", 0, 0.874, 0.094, 1.802, 0.048, 0.234, 0.006, step=0.131)
                tube("Oak", [(-1, 2.283, 0.185), (1, 2.283, 0.185)], 0.017, 16)
                for j in [-1, 1]:
                    tube("Nickel", [(j * 0.932, 2.283, 0.027), (j * 0.932, 2.283, 0.188)], 0.012, 10)
                    ell("Oak", j * 1.023, 2.283, 0.185, 0.04, 0.04, 0.04)
                    curtain(j * 0.797, 0.89, 0.187, j, 1.397, 0.337)
                    for x in np.linspace(0.591, 0.892, 6):
                        with pose((j * x, 2.28, 0.184), rz(pi / 2)):
                            torus("Nickel", 0, 0, 0, 0.026, 0.004, 16, 6)
    for x, z, a, w in [(0, -1.22, 0, 3.05), (-1.52, 0.04, pi / 2, 2.52), (1.52, 0.04, -pi / 2, 2.52)]:
        with pose((x, 0, z), ry(a)):
            box("Enamel", 0, 0.392, 0.009, w, 0.784, 0.018, 0.003, "a8d0bf", step=0.073)
            for i in range(1, int(w / 0.13)):
                box("Enamel", i * 0.13 - w / 2, 0.375, 0.018, 0.005, 0.746, 0.004, 0.001, "86b8ac")
            for y, h in [(0.042, 0.084), (0.786, 0.04)]:
                box("Oak", 0, y, 0.019, w, h, 0.04, 0.004, step=0.143)


def furniture():
    with node("Desk", (0, 0, 0.41)):
        box("Oak", 0, 0.738, 0, 1.693, 0.044, 0.7, 0.009, step=0.025)
        box("Oak", 0, 0.695, 0, 1.62, 0.042, 0.653, 0.005, step=0.072)
        for x in [-0.769, 0.769]:
            for z in [-0.275, 0.275]:
                box("Powder coat", x, 0.347, z, 0.061, 0.682, 0.064, 0.008, "efe4c9", step=0.086)
                box("Graphite", x, 0.012, z, 0.066, 0.024, 0.069, 0.006)
            box("Powder coat", x, 0.131, 0, 0.044, 0.056, 0.536, 0.007, "efe4c9")
        box("Enamel", 0, 0.477, 0.254, 1.51, 0.391, 0.035, 0.004, "6caaa1", step=0.084)
        for y in [0.312, 0.64]:
            box("Powder coat", 0, y, 0.272, 1.494, 0.012, 0.003, 0.001, "87bfb0")
            for x in [-0.697, 0.697]:
                disc("Nickel", x, y, 0.275, 0.009, 0.006, n=12)
        box("Oak", 0.537, 0.388, -0.032, 0.391, 0.577, 0.516, 0.004, step=0.074)
        for j in range(3):
            box("Enamel", 0.537, 0.201 + j * 0.187, -0.302, 0.378, 0.178, 0.025, 0.004, ivory)
            box("Nickel", 0.537, 0.25 + j * 0.187, -0.32, 0.105, 0.022, 0.019, 0.005)
        # Clip pad, blank memo and pencil crock.
        with pose((-0.53, 0.765, -0.037), ry(-0.165)):
            box("Clay", 0, 0, 0, 0.241, 0.01, 0.306, 0.004, "377976")
            box("Paper", 0, 0.007, 0, 0.215, 0.005, 0.289, 0.001, "fff9e8")
            box("Nickel", 0, 0.013, 0.131, 0.082, 0.009, 0.033, 0.003)
            for k in range(9):
                box("Paper", 0, 0.0098, 0.085 - 0.02 * k, 0.178, 0.0005, 0.0015, 0.0002, "89b4be")
        with pose((-0.573, 0.76, 0.219)):
            lathe(
                "Enamel",
                0,
                0,
                0,
                [
                    (0, 0),
                    (0.046, 0),
                    (0.051, 0.006),
                    (0.054, 0.103),
                    (0.052, 0.108),
                    (0.046, 0.107),
                    (0.044, 0.012),
                    (0, 0.012),
                ],
                32,
                sun,
            )
            torus("Enamel", 0, 0.08, 0, 0.053, 0.0025, c=ivory)
            for j in range(7):
                with pose(r=ry(j * tau / 7)):
                    with pose((0, 0.008, 0.011), rx(0.249)):
                        h = 0.138 + 0.031 * (j % 3)
                        cyl("Enamel", 0, h / 2, 0, 0.0065, h, 6, colors[j % 6])
                        lathe("Clay", 0, h, 0, [(0.0065, 0), (0.0018, 0.013)], 6, "efc883")
                        cyl("Graphite", 0, h + 0.014, 0, 0.0018, 0.004, 6)
        pot(0.571, 0.76, 0.159, 0.475, 68, teal, True)


def console():
    mat("Charcoal", "39464e", 0.41, 0.23)
    mat("Signal green", "679f74", 0.38, em="65fb85")
    mat("Recording red", "ef3526", 0.28, em="e3170d")
    mat("Ivory ABS", "eedfc6", 0.34)
    with node("Console", (0, 0.76, 0.335)):
        for x in [-0.236, 0.236]:
            for z in [-0.13, 0.13]:
                cyl("Rubber", x, 0.006, z, 0.026, 0.012, 16, b=0.002)
        box("Rubber", 0, 0.022, 0, 0.548, 0.024, 0.332, 0.006, step=0.036)
        box("Charcoal", 0, 0.067, 0, 0.561, 0.088, 0.338, 0.009, step=0.018)
        box("Powder coat", 0, 0.111, 0, 0.542, 0.005, 0.327, 0.002, "607680", step=0.018)
        for s in [-1, 1]:
            box("Oak", s * 0.282, 0.069, 0, 0.021, 0.107, 0.35, 0.006, step=0.047)
            for z in [-0.151, 0.151]:
                cyl("Nickel", s * 0.258, 0.114, z, 0.004, 0.002, 12)
        # Raised illuminated tally, protected by a dark bezel.
        box("Graphite", 0, 0.123, 0.153, 0.239, 0.079, 0.048, 0.007, step=0.014)
        box("Nickel", 0, 0.125, 0.178, 0.22, 0.064, 0.005, 0.002)
        box("Enamel", 0, 0.125, 0.181, 0.211, 0.056, 0.003, 0.0014, "9d191c")
        with node("OnAir", (0, 0.125, 0.1826)):
            panel("OnAir", 0, 0, 0, 0.205, 0.051)
        for s in [-1, 1]:
            for j in range(13):
                box("Rubber", s * (0.144 + 0.0092 * j), 0.065, 0.169, 0.0045, 0.045, 0.002, 0.00089)
            for x in [0.132, 0.259]:
                disc("Nickel", x * s, 0.06, 0.17, 0.004, 0.003, n=12)
        for j in range(6):
            x = -0.199 + j * 0.079
            box("Graphite", x, 0.116, -0.111, 0.064, 0.008, 0.061, 0.003)
            box(
                "Enamel",
                x,
                0.122,
                -0.111,
                0.055,
                0.013,
                0.052,
                0.004,
                [teal, ivory, ivory, sun, teal, coral][j],
            )
            box("Signal green" if j in [0, 4] else "Rubber", x, 0.115, -0.066, 0.022, 0.004, 0.005, 0.001)
        for x in [-0.213, -0.151, 0.166, 0.228]:
            cyl("Graphite", x, 0.115, -0.017, 0.027, 0.004, 36, b=0.001)
            cyl("Nickel", x, 0.122, -0.017, 0.02, 0.013, 36, b=0.002)
            cyl("Rubber", x, 0.142, -0.017, 0.022, 0.034, 40, b=0.002)
            cyl("Ivory ABS", x, 0.159, -0.017, 0.019, 0.003, 36, b=0.001)
            for a in np.linspace(-2.44, 2.44, 15):
                with pose((x, 0.119, -0.017), ry(a)):
                    box("Ivory ABS", 0, 0, 0.025, 0.0015, 0.0013, 0.003, 0.0004)
            with pose((x, 0.161, -0.017), ry(x * 9)):
                box("Graphite", 0, 0, 0.012, 0.003, 0.0015, 0.013, 0.0004)
        for i in range(2):
            x = -0.21 + i * 0.077
            box("Rubber", x, 0.115, 0.085, 0.066, 0.004, 0.093, 0.0017)
            for j in range(10):
                box(
                    ("Signal green" if j < 5 else "Enamel"),
                    x,
                    0.118,
                    0.049 + 0.008 * j,
                    0.043,
                    0.002,
                    0.004,
                    0.0007,
                    1 if j < 5 else ("ff9945" if j < 7 else "724746"),
                )
        for x in [-0.076, -0.03, 0.016]:
            box("Rubber", x, 0.115, 0.02, 0.007, 0.004, 0.127, 0.0017)
            for j in range(11):
                box("Paper", x - 0.01, 0.114, -0.034 + j * 0.011, 0.008, 0.0009, 0.0013, 0.0003, ivory)
            z = 0.013 + 0.026 * cos(68 * x)
            box("Graphite", x, 0.127, z, 0.031, 0.021, 0.021, 0.003)
            box("Ivory ABS", x, 0.137, z, 0.031, 0.003, 0.003, 0.0008)
        # Cable runs into a rubber-lined desk grommet.
        tube(
            "Rubber",
            bez((0.289, 0.047, 0.105), (0.38, 0.04, 0.117), (0.386, 0.006, 0.119), (0.407, 0.006, 0.163)),
            0.006,
            12,
        )
        tube(
            "Rubber",
            bez((0.407, 0.006, 0.163), (0.426, 0.006, 0.209), (0.447, 0.027, 0.236), (0.447, 0.003, 0.254)),
            0.006,
            12,
        )
        cyl("Graphite", 0.447, 0.002, 0.254, 0.032, 0.006, 32, b=0.001)
        torus("Nickel", 0.447, 0.004, 0.254, 0.029, 0.0016)
        cyl("Rubber", 0.447, 0.005, 0.254, 0.019, 0.002, 24)
    with node("Mic", (0.091, 0.874, 0.283)):
        lathe(
            "Graphite",
            0,
            0,
            0,
            [
                (0, 0),
                (0.036, 0),
                (0.036, 0.009),
                (0.033, 0.014),
                (0.023, 0.019),
                (0.02, 0.041),
                (0.016, 0.048),
                (0, 0.048),
            ],
            36,
        )
        for h in [0.02, 0.036]:
            torus("Nickel", 0, h, 0, 0.021, 0.0018, 32, 6)
        theta = -1.19
        tip = V([-0.091, 1.28 - 0.874, -0.06 - 0.283])
        axis = rx(theta) @ Y
        end = tip - axis * 0.118
        path = bez((0, 0.042, 0), (0, 0.313, 0), end - axis * 0.141, end, k=109)
        tube("Graphite", path, 0.011, 16)
        for p, t in zip(path[1:-1], np.gradient(path, axis=0)[1:-1]):
            n = unit(t)
            u = unit(np.cross(n, X))
            with pose(p, np.stack([u, n, np.cross(u, n)], axis=1)):
                torus("Charcoal", 0, 0, 0, 0.0109, 0.00108, 14, 5)
        with pose(end, rx(theta)):
            lathe(
                "Graphite",
                0,
                0,
                0,
                [(0.012, -0.016), (0.015, -0.013), (0.015, 0.011), (0.024, 0.044), (0.023, 0.059)],
                40,
            )
            for y, r in [(-0.011, 0.014), (0.033, 0.021), (0.042, 0.023)]:
                torus("Nickel", 0, y, 0, r, 0.00175, 40, 7)
            cyl("Recording red", 0, 0.038, 0, 0.023, 0.006, 40, b=0.0009)
            lathe(
                "Acoustic foam",
                0,
                0,
                0,
                [
                    (0.022, 0.05),
                    (0.027, 0.051),
                    (0.031, 0.056),
                    (0.033, 0.067),
                    (0.033, 0.089),
                    (0.032, 0.098),
                    (0.029, 0.106),
                    (0.024, 0.112),
                    (0.016, 0.116),
                    (0.009, 0.1175),
                    (0, 0.118),
                ],
                52,
            )
        with node("MicTip", tip):
            pass


def room():
    pictures()
    mat("Plaster", "ffefcf", 0.89)
    with node("Interior"):
        walls()
        clock()
        pinboard()
        bookcase()
    furniture()
    console()
    with node("Stand", (0, 0, -0.35)):
        pass
