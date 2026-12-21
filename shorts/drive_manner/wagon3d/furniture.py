"""Rear left seat insert, with a fixed shell, webbing, folded blanket and hood."""

from mesh import (
    X,
    Y,
    Z,
    ball,
    box,
    cos,
    disc,
    ease,
    grid,
    hoop,
    lin,
    mat,
    np,
    part,
    patch,
    pi,
    pipe,
    rot,
    sin,
)


def nursery(c):
    x, y, z, _ = c.second_row
    y -= 0.0805

    def p(a, b, d):
        return np.array([x + a, y + b, z + d])

    for name, col in [
        ("Shell", "262838"),
        ("Harness", "282936"),
        ("Buckle", "cb3835"),
        ("Denim", "344859"),
        ("Padding", "658997"),
        ("Cloud", "f1ebd9"),
        ("Quilt", "f1a746"),
        ("Binding", "fff0c2"),
        ("Apricot", "ef8156"),
        ("Knit", "aed4cb"),
        ("Dusk", "1f2d38"),
        ("Sleeper", "e9b493"),
    ]:
        mat(
            name,
            col,
            0.01,
            0.53 if name == "Shell" else 0.87,
            norm=None if name in ("Shell", "Sleeper", "Buckle") else "Weave",
            scale=0.25,
        )
    part("ChildSeat", parent="Car", info={"row": 2, "side": "left", "facing": "+Z", "cover": "closed"})
    for s in (-1, 1):
        box("Graphite", p(s * 0.139, 0.024, 0.019), (0.028, 0.027, 0.268), 0.008)
        box("Shell", p(s * 0.139, 0.027, -0.089), (0.045, 0.049, 0.088), 0.012)
        box("Knit", p(s * 0.139, 0.048, -0.056), (0.029, 0.011, 0.023), 0.004)
    box("Shell", p(0, 0.06, 0.142), (0.451, 0.117, 0.435), 0.048, n=5)
    box("Denim", p(0, 0.129, 0.176), (0.427, 0.103, 0.453), 0.048, rot(X, -0.084), 5)
    box("Padding", p(0, 0.176, 0.171), (0.362, 0.075, 0.411), 0.036, rot(X, -0.12), 4)
    box("Shell", p(0, 0.405, 0.032), (0.424, 0.681, 0.119), 0.058, rot(X, -0.174), 5)
    box("Denim", p(0, 0.438, 0.09), (0.416, 0.648, 0.112), 0.055, rot(X, -0.174), 5)
    box("Padding", p(0, 0.557, 0.082), (0.328, 0.305, 0.12), 0.052, rot(X, -0.174), 5)
    for s in (-1, 1):
        ball("Shell", p(0.196 * s, 0.418, 0.135), (0.049, 0.324, 0.14), rot(X, -0.24), 32, 18, 0.66)
        ball("Denim", p(0.169 * s, 0.436, 0.146), (0.063, 0.311, 0.146), rot(X, -0.23), 32, 18, 0.67)
        ball("Padding", p(0.14 * s, 0.553, 0.145), (0.049, 0.129, 0.158), rot(X, -0.174), 28, 16, 0.62)
        ball("Denim", p(0.179 * s, 0.197, 0.257), (0.067, 0.094, 0.168), rot(X, 0.12), 28, 16, 0.73)
        pipe(
            "Knit",
            [p(s * 0.231, 0.18 + 0.375 * t, 0.368 - 0.129 * t + 0.027 * sin(t * pi)) for t in lin(0, 1, 37)],
            0.003,
        )
        disc("Machine", p(s * 0.237, 0.52, 0.116), X, 0.054, 0.024)
        disc("Shell", p(s * 0.251, 0.52, 0.116), X, 0.042, 0.011)
        disc("Padding", p(s * 0.257, 0.52, 0.116), X, 0.02, 0.007)
    box("Shell", p(0, 0.058, 0.364), (0.171, 0.056, 0.033), 0.014)
    box("Padding", p(0, 0.062, 0.381), (0.083, 0.02, 0.008), 0.004)
    # A fully covered head under the hood. No facial features on the hidden surface.
    part("SleepingChild", parent="ChildSeat")
    ball("Dusk", p(0, 0.609, 0.183), (0.112, 0.119, 0.115), n=40, l=22)
    ball("Cloud", p(0, 0.364, 0.23), (0.114, 0.16, 0.095), rot(X, -0.21), 36, 22, 0.78)
    for s in (-1, 1):
        ball("Knit", p(s * 0.106, 0.382, 0.252), (0.052, 0.101, 0.05), rot(X, -0.28), n=28)
        ball("Cloud", p(s * 0.067, 0.242, 0.335), (0.065, 0.065, 0.129), rot(X, 0.08), n=28)
        ball("Knit", p(s * 0.075, 0.182, 0.44), (0.048, 0.097, 0.05), rot(X, -0.338))
    part("FivePointHarness", parent="ChildSeat")
    # Both shoulder straps follow the onesie all the way to a central latch.
    for s in (-1, 1):
        pts = [
            p(s * a, b, d)
            for a, b, d in [
                (0.077, 0.482, 0.13),
                (0.072, 0.49, 0.23),
                (0.069, 0.463, 0.29),
                (0.06, 0.425, 0.317),
                (0.049, 0.37, 0.327),
                (0.023, 0.325, 0.331),
                (0.012, 0.308, 0.339),
            ]
        ]
        grid("Harness", [[v + X * e for e in [-0.019, 0.019]] for v in pts])
        for u in [-0.017, 0.017]:
            pipe("Padding", [v + X * u + 0.001 * Z for v in pts], 0.0013, 5)
        box(
            "Denim", p(s * 0.059, 0.427, 0.32), (0.049, 0.088, 0.02), 0.009, rot(X, -0.37) @ rot(Z, -s * 0.15)
        )
        pipe(
            "Harness",
            [p(0.181 * s, 0.214, 0.226), p(0.113 * s, 0.266, 0.325), p(0.024 * s, 0.302, 0.338)],
            0.015,
        )
    pipe("Harness", [p(0, 0.187, 0.361), p(0, 0.293, 0.344)], 0.019)
    box("Shell", p(0, 0.301, 0.345), (0.082, 0.064, 0.029), 0.013)
    box("Buckle", p(0, 0.301, 0.362), (0.042, 0.031, 0.01), 0.004)
    part("Blanket", parent="ChildSeat")

    # Quilted lap blanket. The leading hem curls forward above the small socks.
    def quilt(u, t, d=0):
        a = u * (0.168 + 0.023 * sin(pi * t) - 0.022 * t)
        b = (
            0.324
            - 0.038 * t
            - 0.098 * ease((t - 0.54) / 0.46)
            - 0.076 * u**4
            + 0.013 * cos(u * 2 * pi) * sin(t * pi)
        )
        b += 0.004 * sin(t * 19 + 2 * u) + 0.012 * cos(u * 4.8 * pi + 0.6 * t) * t
        return p(a, b + d, 0.351 + 0.15 * t - 0.006 * sin(12 * u) + d * t)

    patch("Quilt", lin(0, 1, 34), lin(-1, 1, 64), quilt)
    for t in [0, 1]:
        pipe("Binding", [quilt(u, t) for u in lin(-1, 1, 59)], 0.009, 10)
    for u in [-1, 1]:
        pipe("Apricot", [quilt(u, t) for t in lin(0, 1, 31)], 0.006)
    for i in range(6):
        for j in range(3):
            u, t = -0.84 + i * 0.31 + 0.107 * (j % 2), 0.176 + 0.317 * j
            star = [
                quilt(u + 0.072 * sin(a) * r, t + 0.079 * cos(a) * r, 0.002)
                for a, r in [(i * pi / 5, 1 if i % 2 == 0 else 0.464) for i in range(11)]
            ]
            grid("Binding", [[quilt(u, t, 0.0027)] * len(star), star])
    for s in (-1, 1):
        # Ankle ribbing, heel, contrast toe, and an embroidered sleeping bear.
        foot = p(s * 0.079, 0.116, 0.491)
        B = rot(Y, s * 0.176) @ rot(X, -0.175)

        def local(a, b, d, foot=foot, B=B):
            return foot + B @ np.array([a, b, d])

        ball("Cloud", foot, (0.043, 0.053, 0.07), B, 32, 18, 0.81)
        ball("Knit", local(0, 0, 0.044), (0.043, 0.052, 0.033), B, 32, 18, 0.87)
        for h in [0.029, 0.041, 0.052]:
            hoop("Cloud", local(0, h, -0.021), B @ Y, 0.042, 0.0058, 28)
        for a in [-1, 1]:
            ball("Cloud", local(0.024 * a, 0.026, 0.067), (0.012, 0.012, 0.006), B, n=14)
        ball("Cloud", local(0, 0.002, 0.076), (0.029, 0.026, 0.004), B, n=22)
        for a in [-1, 1]:
            ball("Dusk", local(0.012 * a, 0.006, 0.08), (0.0027, 0.003, 0.002), B, n=10)
        ball("Apricot", local(0, -0.003, 0.08), (0.004, 0.003, 0.002), B, n=10)
    part("Sunshade", parent="ChildSeat")

    # Segmented fabric awning, with a turned-down valance and a dark lining.
    def cover(a, t, d=0):
        r = 0.236 + d + 0.005 * sin(t * 4 * pi) ** 2
        return p(
            r * sin(a),
            0.515 + (0.227 + 0.094 * sin(pi * t) - 0.119 * t**4 + d) * cos(a),
            -0.078 + 0.477 * t + 0.023 * cos(a) * sin(pi * t),
        )

    aa = lin(-pi / 2, pi / 2, 54)
    tt = lin(0, 1, 48)
    for m, d in [("Denim", 0), ("Dusk", -0.004)]:
        patch(m, tt, aa, lambda a, t, d=d: cover(a, t, d))
    for t in [0, 0.25, 0.5, 0.75, 1]:
        pipe("Knit" if t == 1 else "Padding", [cover(a, t, 0.001) for a in aa], 0.008 if t == 1 else 0.004)
    for a in [-pi / 2, pi / 2]:
        pipe("Denim", [cover(a, t) for t in tt], 0.009)

    def flap(a, t):
        v = cover(a, 1)
        return v - Y * (0.02 + 0.068 * cos(a) ** 2) * t + Z * (0.012 * t + 0.005 * sin(9 * a) * t)

    patch("Denim", lin(0, 1, 12), aa, flap)
    pipe("Knit", [flap(a, 1) for a in aa], 0.006)
    for a in lin(-1.35, 1.35, 30):
        pipe("Cloud", [flap(u, 0.765) + Z * 0.001 for u in [a, a + 0.044]], 0.00085, 5)
