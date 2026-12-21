"""Compact-specific pressed trim, unbranded lamp clusters, hatch and rail covers."""

from detail import plate
from mesh import (
    X,
    Y,
    Z,
    ball,
    box,
    disc,
    grid,
    hoop,
    lin,
    mix,
    np,
    panel,
    part,
    patch,
    pi,
    pipe,
    rect,
    rot,
    roundloop,
    sin,
    spin,
    sqrt,
    unit,
)


def sides(c):
    for s, label in [(-1, "R"), (1, "L")]:
        part("Frame")

        def at(z, y, d, s=s):
            return (s * (c.x(z, y) + d), y, z)

        # Recess and stainless track behind the sliding leaf.
        track = lin(c.tail + 0.042, c.c - 0.006, 34)
        for m, levels in [
            ("Seal", [(-0.025, 0.001), (-0.021, 0.006), (0.017, 0.007), (0.024, 0.001)]),
            ("Machine", [(-0.021, 0.007), (-0.015, 0.011), (-0.008, 0.008)]),
            ("Body", [(0.008, 0.008), (0.013, 0.015), (0.031, 0.008), (0.036, 0.001)]),
        ]:
            grid(m, [[at(z, 0.952 + y + 0.027 * (z + 1) ** 2, d) for z in track] for y, d in levels])
        for z in [track[0], track[-1]]:
            box("Piano", at(z, 0.952 + 0.027 * (z + 1) ** 2, 0.005), (0.016, 0.048, 0.018), 0.006)
        # Diamond-cut sill with a fine rose-gold return.
        for m, rows in [
            ("Body", [(0.159, -0.010), (0.17, 0.014), (0.199, 0.021), (0.22, 0.001)]),
            ("Chrome", [(0.181, 0.018), (0.187, 0.025), (0.201, 0.024), (0.209, 0.014)]),
            ("Rose", [(0.187, 0.0255), (0.192, 0.026)]),
        ]:
            grid(m, [[at(z, y, d) for z in lin(-1.004, 0.878, 58)] for y, d in rows])
        for a, b, name in [
            (c.d0 + 0.012, c.b, "Frame"),
            (c.b + 0.01, c.hinge - 0.008, "Door_" + label),
            (c.hinge, c.a0, "Frame"),
        ]:
            part(name)
            grid(
                "Blade",
                [
                    [c.upper(s, z, t, d) for z in lin(a, b, 28)]
                    for t, d in [(-0.016, 0.008), (-0.004, 0.014), (0.009, 0.014), (0.017, 0.004)]
                ],
            )
        # Door-mounted indicator repeaters.
        part("Door_" + label)
        z = c.hinge - 0.056
        y = c.belt(z) + 0.102
        pipe(
            "Turn_" + label,
            [
                (
                    s * (c.W + 0.104 + u),
                    y - 0.027 + 0.035 * u,
                    z + 0.205 * u + 0.086 * sqrt(max(0.02, 0.966 - (2 * u / 0.209) ** 2)) + 0.011,
                )
                for u in lin(-0.058, 0.095, 28)
            ],
            0.004,
            8,
        )


def nose(c):
    part("Nose", parent="Car")

    def pt(x, y, d=0):
        return c.at(-1 if x < 0 else 1, abs(x), y, d)

    # Upper grille, three individually folded bars and a bottom intake.
    for h, w, y, r in [(0.261, 0.846, 0.772, 0.048), (0.248, 0.983, 0.383, 0.075)]:

        def seat(a, b, d, y=y):
            return pt(a * (1 + 0.55 * b), y + b, d)

        outline = rect(w, h, r, 7, 12)
        panel("Housing", outline, seat, [(1.06, -0.02), (1.029, 0.011), (1, 0.019)], False, False)
        panel(
            "Machine",
            outline,
            seat,
            [(1.001, 0.019), (0.986, 0.026), (0.948, 0.027), (0.929, 0.018)],
            False,
            False,
        )
        patch(
            "Void",
            lin(-0.461, 0.461, 13),
            lin(-0.473, 0.473, 38),
            lambda u, t, w=w, h=h: seat(w * u, h * t, 0.012),
        )
        for x in np.arange(-w * 0.44, w * 0.46, 0.037):
            pipe("Graphite", [seat(x, t, 0.016) for t in lin(-h * 0.405, h * 0.405, 14)], 0.0033, 6)
        for i in range(-2, 3):
            pipe(
                "Shadow chrome", [seat(x, i * 0.039, 0.021) for x in lin(-w * 0.452, w * 0.452, 44)], 0.006, 6
            )
    for i in range(3):

        def blade(x, y, d, i=i):
            return pt(x, 0.7 + 0.078 * i + 0.032 * (x / 0.39) ** 2 + y, d)

        for m, rows in [
            ("Chrome", [(-0.024, 0.018), (-0.016, 0.044), (-0.005, 0.051), (0.019, 0.042), (0.027, 0.019)]),
            ("Blade", [(-0.009, 0.05), (-0.004, 0.052), (0.002, 0.0505)]),
            ("Graphite", [(-0.018, 0.033), (-0.016, 0.045), (-0.012, 0.049)]),
        ]:
            grid(
                m, [[blade(x, y, d) for x in lin(-0.362 - 0.023 * i, 0.362 + 0.023 * i, 53)] for y, d in rows]
            )
    plate(c, False, c.F + 0.034, 0.416)
    for s, label in [(-1, "R"), (1, "L")]:
        # Two projectors behind a stepped clear shield and a bracket-shaped light guide.
        def lamp(x, y, d=0, s=s):
            return pt(s * x, y, d)

        path = roundloop(
            [
                (0.398, 0.699),
                (0.382, 0.908),
                (0.67, 0.953),
                (0.751, 0.907),
                (0.734, 0.734),
                (0.666, 0.686),
                (0.488, 0.681),
            ],
            0.045,
            8,
            5,
        )
        panel("Seal", path, lamp, [(1.1, -0.023), (1.046, 0.013), (1.014, 0.027)], False, False)
        panel(
            "Chrome", path, lamp, [(1.022, 0.026), (0.99, 0.035), (0.952, 0.036), (0.92, 0.025)], False, False
        )
        # Gentle cylindrical camber under the lens.
        patch(
            "Housing",
            lin(0, 1, 12),
            lin(0.399, 0.72, 25),
            lambda x, t: lamp(
                x, mix(0.699 + 0.035 * (x - 0.5) ** 2, 0.899 + 0.044 * (x - 0.398) / 0.32, t), 0.024
            ),
        )
        for x, y, radius in [(0.472, 0.801, 0.062), (0.603, 0.817, 0.056)]:
            o = np.array(lamp(x, y, 0.037))
            a = unit(Z + s * X * (0.205 if x < 0.5 else 0.38))
            disc("Piano", o, a, radius + 0.011, 0.026, 44, 0.004)
            spin(
                "Chrome",
                o,
                a,
                [(0.007, radius + 0.005), (0.018, radius), (0.02, radius - 0.006), (0.009, radius - 0.014)],
                48,
            )
            disc("Blue glass", o + 0.013 * a, a, radius - 0.012, 0.011, 48)
            spin(
                "Beam",
                o,
                a,
                [(0.017, radius - 0.021), (0.025, radius - 0.029), (0.031, 0.014), (0.033, 0.0004)],
                44,
            )
            hoop("Blade", o + a * 0.019, a, radius - 0.015, 0.0027, 40)
        guide = roundloop(
            [(0.408, 0.868), (0.42, 0.718), (0.638, 0.716), (0.697, 0.756), (0.706, 0.858)],
            0.033,
            9,
            8,
            False,
        )
        pipe("Daylight", [lamp(x, y, 0.054) for x, y in guide], 0.0105, 10)
        for x in lin(0.437, 0.675, 17):
            box(
                "Turn_" + label,
                lamp(x, 0.878 + 0.109 * (x - 0.437), 0.05),
                (0.012, 0.021, 0.01),
                0.002,
                rot(Y, 0.26 * s),
                1,
            )
        part("LightOptics", parent="Car")
        patch(
            "Lens",
            lin(0, 1, 14),
            lin(0, 1, 25),
            lambda u, t: lamp(
                0.397 + 0.326 * u,
                mix(0.696 + 0.03 * u**6, 0.893 + 0.042 * u, t),
                0.041 + 0.038 * sin(pi * u) ** 0.5 * sin(pi * t) ** 0.5,
            ),
        )
        part("Nose")
        # Recessed bumper corners with a folded bright metal surround and fog projector.
        outline = roundloop(
            [(0.5, 0.285), (0.531, 0.554), (0.686, 0.611), (0.738, 0.576), (0.716, 0.299), (0.641, 0.26)],
            0.053,
            8,
            5,
        )
        panel("Body", outline, lamp, [(1.175, -0.025), (1.1, 0.015), (0.981, 0.024)], False, False)
        panel("Piano", outline, lamp, [(1, 0.025), (0.973, 0.035), (0.908, 0.034)], False, False)
        patch(
            "Housing",
            lin(0, 1, 15),
            lin(0, 1, 14),
            lambda u, t: lamp(0.522 + 0.026 * t + 0.153 * u, 0.299 + 0.243 * t + 0.028 * u, 0.021),
        )
        for y in [0.443, 0.476, 0.509]:
            pipe("Graphite", [lamp(x, y + 0.13 * (x - 0.552), 0.038) for x in lin(0.559, 0.684, 19)], 0.009)
        arr = roundloop([(0.542, 0.55), (0.709, 0.591), (0.687, 0.304), (0.613, 0.279)], 0.032, 7, 7, False)
        pipe("Chrome", [lamp(x, y, 0.042) for x, y in arr], 0.014, 10)
        p = np.array(lamp(0.617, 0.37, 0.051))
        a = unit(Z + s * 0.493 * X)
        disc("Piano", p, a, 0.064, 0.029, 44, 0.006)
        hoop("Machine", p + 0.014 * a, a, 0.05, 0.006, 48)
        disc("Crystal", p + 0.014 * a, a, 0.042, 0.009, 44)
        hoop("Daylight", p + 0.019 * a, a, 0.031, 0.003, 42)
        pipe("Seal", [lamp(x, 0.63 + 0.024 * (x - 0.402), 0.004) for x in lin(0.41, 0.764, 29)], 0.0032)
        disc("Satin", lamp(0.465, 0.521, 0.024), Z, 0.013, 0.009, 20)
    for m, levels in [
        ("Piano", [(0.166, 0.006), (0.186, 0.026), (0.208, 0.024), (0.246, 0.004)]),
        ("Chrome", [(0.2, 0.023), (0.211, 0.03), (0.22, 0.027), (0.23, 0.016)]),
    ]:
        grid(m, [[pt(x, y + 0.035 * (x / 0.723) ** 4, d) for x in lin(-0.721, 0.721, 76)] for y, d in levels])


def tail(c):
    part("Liftgate", parent="Car")

    def pt(x, y, d=0):
        return c.at(-1 if x < 0 else 1, abs(x), y, d, True)

    def rear(u, t, d):
        return c.glass(1 if u >= 0 else -1, abs(u), t, True, d)

    for s, label in [(-1, "R"), (1, "L")]:
        path = roundloop(
            [(0, 0.529), (0.5, 0.529), (0.587, 0.591), (0.58, 1.023), (0.565, 1.092)], 0.03, 6, 8, False
        )
        pipe("Seal", [pt(x * s, y, 0.003) for x, y in path], 0.004)
        pipe("Seal", [pt(x * s, 0.465, 0.003) for x in lin(0.001, 0.746, 38)], 0.004)

        # Vertical jewel stacks wrap from painted panel to the D pillar.
        def jewel(u, y, d, s=s):
            h = max(0, y - 1.045)
            return (
                s * (0.663 + u - h * 0.112),
                y,
                -1.81 + 0.24 * u + 0.165 * h + 0.018 * max(0, (y - 1.39) / 0.19) ** 2 - d,
            )

        def inset(m, w, h, y, r, depth):
            outline = rect(w, h, r, 9, 5)
            panel(
                m,
                outline,
                lambda u, v, d: jewel(u, v + y, d),
                [
                    (0.94, depth - 0.075),
                    (1, depth - 0.017),
                    (0.998, depth - 0.012),
                    (0.939, depth - 0.003),
                    (0.82, depth),
                ],
            )

        inset("Piano", 0.163, 1.008, 1.09, 0.069, 0.05)
        inset("Garnet", 0.145, 0.969, 1.094, 0.062, 0.059)
        for y, h in [(0.696, 0.135), (1.214, 0.681)]:
            inset("Ruby", 0.134, h, y, 0.039, 0.066)
            pipe(
                "Brake", [jewel(x, y + t, 0.076) for x, t in rect(0.099, h - 0.034, 0.036, 9, 6)], 0.0102, 10
            )
            for f in np.arange(-h / 2 + 0.052, h / 2 - 0.042, 0.039):
                pipe("Brake", [jewel(x, y + f + 0.112 * x, 0.075) for x in lin(-0.035, 0.035, 5)], 0.009)
        for i, m in [(0, "Ribbon"), (1, "Turn_" + label)]:
            y = 0.78 + i * 0.061
            inset("Machine", 0.125, 0.057, y, 0.018, 0.07)
            for x in lin(-0.044, 0.044, 7):
                box(m, jewel(x, y, 0.072), (0.011, 0.037, 0.014), 0.004, rot(Y, s * 0.24), 2)
        pipe("Chrome", [jewel(-0.077, y, 0.042) for y in lin(0.67, 1.502, 37)], 0.005)

        def refl(u, y, d, s=s):
            return pt(s * (0.592 + u), y + 0.317, d)

        ref = rect(0.21, 0.054, 0.026, 6, 4)
        panel("Piano", ref, refl, [(1.16, 0), (1.075, 0.009), (0.976, 0.012)])
        panel("Ruby", ref, refl, [(0.958, 0.013), (0.887, 0.019), (0.773, 0.02)])
        for x in [0.216, 0.572]:
            disc("Satin", pt(s * x, 0.41, 0.003), Z, 0.015, 0.007, 23)
            disc("Body", pt(s * x, 0.41, 0.008), Z, 0.012, 0.005, 23)
    for m, rows in [
        ("Graphite", [(0.165, 0.006), (0.207, 0.013), (0.244, 0.008)]),
        ("Chrome", [(0.229, 0.013), (0.238, 0.02), (0.246, 0.018), (0.255, 0.002)]),
        ("Piano", [(0.874, 0.01), (0.91, 0.027), (0.942, 0.018)]),
        ("Blade", [(0.893, 0.03), (0.916, 0.046), (0.945, 0.047), (0.956, 0.024)]),
        ("Machine", [(0.951, 0.032), (0.96, 0.027), (0.968, 0.009)]),
    ]:
        grid(m, [[pt(x, y + 0.023 * (x / 0.571) ** 2, d) for x in lin(-0.567, 0.567, 55)] for y, d in rows])
    outline = rect(0.536, 0.243, 0.063, 8, 8)
    panel(
        "Body",
        outline,
        lambda x, y, d: pt(x, y + 0.717, d),
        [(1.125, 0), (1.071, 0.012), (0.98, 0.014), (0.922, -0.002)],
        False,
        False,
    )
    box("Piano", pt(0, 0.855, 0.024), (0.369, 0.036, 0.061), 0.012)
    box("Chrome", pt(0, 0.866, 0.056), (0.399, 0.024, 0.019), 0.009)
    disc("Housing", pt(-0.15, 0.847, 0.058), Z, 0.014, 0.021)
    plate(c, True, c.F - 0.014, 0.713)
    for j in range(8):
        pipe("Satin", [rear(u, 0.161 + j * 0.083, -0.001) for u in lin(-0.877, 0.877, 48)], 0.00046, 4)
    # Wiper on the driver's half. The adhesive graphic sits on the other side.
    o = rear(0, 0.103, 0.03)
    disc("Seal", o, Z, 0.03, 0.04)
    pipe("Graphite", [o, rear(-0.34, 0.128, 0.045), rear(-0.516, 0.142, 0.035)], [0.019, 0.013, 0.011])
    pipe("Seal", [rear(u, 0.143, 0.012) for u in lin(-0.21, -0.786, 24)], 0.009)
    for s in (-1, 1):
        patch(
            "Roof",
            [
                (0.894, 0.003),
                (0.973, 0.002),
                (0.996, 0.071),
                (0.969, 0.151),
                (0.898, 0.157),
                (0.88, 0.14),
                (0.894, 0.003),
            ],
            lin(0, 1, 28),
            lambda u, q, s=s: rear(s * u, q[0], q[1] * (1 - 0.71 * u**4)),
        )
        pipe("Garnet", [rear(s * u, 0.917, 0.157) for u in lin(0, 0.369, 19)], 0.022, 10)
        pipe("CentreStop", [rear(s * u, 0.919, 0.171) for u in lin(0, 0.351, 22)], 0.014, 10)
    part("Frame")
    ball("Body", (0, c.H - 0.024, -1.26), (0.038, 0.062, 0.108), rot(X, 0.28))
