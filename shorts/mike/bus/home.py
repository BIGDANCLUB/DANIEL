"""Warm porch at the end of a blue garden. The catch runs across cuts in world space."""

from acting import *


def foyer():
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.055, 0.145, 0.356, 1)
    wood = mat("805849", grain=10)
    trim = mat("c4beb2", grain=25)
    brass = mat("9e6946", 0.28, 0.78)
    amber = mat("ffbc62", light=6)
    warm = mat("ffab4d", light=1.28)
    # Entrance faces along the walk. Return wall with a lit bay window.
    for i in range(28):
        for x, y, dx, dy in [(3.7, 0, 0.16, 10), (2.1, 2.53, 3.24, 0.16)]:
            box((x, y, i * 0.153), (dx, dy, 0.151), mat("36526a", grain=34), 0.008)
    for i in range(-26, 19):
        box((0, i * 0.23, -0.041), (11, 0.226, 0.078), wood, 0.006)
    for y in (-1.63, 1.63):
        for x in (1.93, 3.42):
            box((x, y, 1.54), (0.157, 0.157, 3.1), trim, 0.008)
            box((x, y, 0.31), (0.215, 0.215, 0.63), trim, 0.012)
            box((x, y, 0.55), (0.26, 0.26, 0.07), trim, 0.01)
        box((3.37, y * 0.74, 1.91), (0.23, 0.25, 0.45), amber, 0.03)
        for z in (1.67, 2.15):
            box((3.37, y * 0.74, z), (0.29, 0.32, 0.073), brass, 0.01)
        for i in (-1, 1):
            rod((3.25, y * 0.74 + i * 0.113, 1.68), (3.25, y * 0.74 + i * 0.113, 2.14), 0.013, brass)
    box((3.51, 0, 1.27), (0.13, 1.4, 2.54), "234048", 0.026)
    for i in (-1, 1):
        box((3.39, i * 0.72, 1.28), (0.17, 0.093, 2.59), trim, 0.009)
        box((3.43, i * 0.32, 1.72), (0.06, 0.56, 1.18), warm, 0.025)
        box((3.43, i * 0.32, 0.56), (0.06, 0.56, 0.9), "1b313f", 0.023)
        for j in range(3):
            box((3.38, i * 0.32, 1.32 + 0.38 * j), (0.048, 0.59, 0.04), trim)
    ball((3.34, 0.529, 1.028), (0.09, 0.067, 0.067), brass)
    box((1.79, 2.38, 1.46), (1.99, 0.12, 1.88), warm, 0.027)
    for i in range(5):
        box((0.79 + i * 0.5, 2.293, 1.46), (0.06, 0.14, 1.93), trim, 0.006)
        box((1.79, 2.29, 0.53 + i * 0.47), (2.09, 0.12, 0.06), trim, 0.008)
    box((1.79, 2.24, 0.5), (2.25, 0.34, 0.09), trim, 0.011)
    for x, y in ((0.72, 2.03), (2.68, -1.022), (3.12, 1.03), (-0.92, 2.16)):
        cyl((x, y, 0.214), 0.204, 0.438, wood)
        cyl((x, y, 0.392), 0.23, 0.06, brass)
        for j in range(33):
            a = j * 2.4
            ball(
                (x + 0.17 * sin(a), y + 0.17 * cos(a), 0.49 + 0.35 * random.random()),
                (0.09, 0.07, 0.36),
                random.choice(["215453", "385f3e", "7f9951"]),
            ).rotation_euler = (0.7 * cos(a), 0.73 * sin(a), 0)
    for j in range(14):
        x = -4 + j * 0.32
        box((x, 2.29, 0.451), (0.066, 0.071, 0.92), trim, 0.012)
    box((-2, 2.29, 0.948), (4.54, 0.14, 0.098), wood, 0.022)
    for j in range(31):
        x = j * 0.28 - 5
        z = 2.08 + 0.19 * sin(2 * x)
        ball((x, 1.961, z), (0.044,) * 3, amber)
        rod((x, 1.961, z), (x + 0.28, 1.961, 2.08 + 0.19 * sin(2 * x + 0.56)), 0.004, "352820")
    for j in range(110):
        a = random.uniform(0.85, 4.3)
        x, y = 7 * cos(a), 7 * sin(a)
        z = random.uniform(0.3, 3.9)
        ball((x, y, z), (1.4, 1.4, 1.67), random.choice(["0a2c36", "112c39", "254558"]))
        if j % 2:
            ball(
                (x * 0.77, y * 0.77, z),
                (0.085,) * 3,
                random.choice([warm, amber, mat("79d8ff", light=4)]),
            )
    lamp((0.95, 1.39, 2.39), 315, "ffa547", 1.09, (0.04, 0, 1.39))
    lamp((-1.66, 0.76, 2.51), 231, "78baff", 1.22, (0, 0, 1.44))
    lamp((1.95, -1.79, 2.29), 126, "ffe1ba", 1.92, (0.24, 0, 1.46))
    lamp((-1.49, -1.71, 1.75), 88, "bedbff", 2.3, (0, 0, 1.37))
    lamp((3.34, 0.32, 2.29), 221, "ffb55a", 1.23, (1.79, 0, 1.37))


def home(n):
    foyer()
    if n == "porch":
        lamp((-1.93, -1.18, 0.82), 84, "ffb66b", 1.71, (-2.9, 0, 0.5))
        m = cast("mike", True)

        def walk(t, u, n):
            gait(m, t - SHOTS["catch"][0], (-0.158, 0.079, 0), 89, 0.77, 1.13, lean=7)
            up = smooth(u, 0.15, 0.81)
            absolute(m, "Head", xyz(19 - 16 * smooth(u, 0.54, 1), -5, -4))
            face(m, t, down=9 - 12 * up, Pain=0.32, Relief=0.18, Focus=0.1, OpenMouth=0.11)
            update()
            p = m.location
            cam(
                (p.x + 1.39 + 0.32 * up, -0.62 - 0.14 * up, 0.16 + 1.48 * up),
                (p.x + 0.135, p.y, 0.278 + 1.247 * up),
                38 + 23 * up,
                0,
                0.0017,
                2.4,
            )

        return walk
    if n in ("react", "chase"):
        e = cast("emily")
        flow = part(e, "Flow controls").data.shape_keys.key_blocks

        def notice(t, u, n):
            if n == "react":
                e.location = (2.571, -0.068, -0.035 - 0.074 * smooth(u, 0.76, 1))
                e.rotation_euler.z = rad(-71)
                z = smooth(u, 0, 0.38)
                rotate(e, "Spine", xyz(4 + 8 * smooth(u, 0.73, 1) - 6 * z, 3, 4 - 14 * z))
                absolute(e, "Head", xyz(11 - 16 * z - 5 * sin(pi * z), 4, -34 + 19 * z))
                e["Tear"] = bool(u > 0.39)
                e.update_tag()
                face(
                    e,
                    t,
                    -3 + 14 * (1 - z),
                    down=-3 * z,
                    Blink=0.53 * (1 - z),
                    JoyTears=0.93 * z * (1 - smooth(u, 0.48, 0.945)),
                    Smile=0.64 * smooth(u, 0.51, 0.94),
                    OpenMouth=0.117 * sin(pi * u) ** 2 + 0.03,
                    Relief=0.09 * smooth(u, 0.69, 0.94),
                )
                update()
                p = joint(e, "LeftEye").lerp(joint(e, "RightEye"), 0.5)
                cam(
                    (p.x - 1.18 + 0.17 * u, p.y - 0.264, p.z - 0.009),
                    p + V((0, 0, -0.065)),
                    68,
                    0,
                    0.0006,
                    2.5,
                )
            else:
                v = t - SHOTS["catch"][0] - 0.15
                gait(e, v, (0.148, -0.06, 0), -90, 1.815, 0.594, True, 0.38)
                flow["SwayRight"].value = 0.58 + 0.23 * sin(t * 10)
                absolute(e, "Head", xyz(-9, 2, 5))
                face(e, t, down=-6, Smile=0.56, OpenMouth=0.21)
                cam(
                    (e.location.x - 0.94 + 0.8 * u, -3.09 + 0.29 * u, 1.13 - 0.19 * u),
                    (e.location.x - 0.19, -0.05, 1.023),
                    37 + 6 * u,
                    0,
                    0.003,
                    2.6,
                )

        return notice
    m, e = cast("mike", True), cast("emily")
    rig.embrace(m, e)
    rotate(m, "Neck", xyz(14, 6, -24))
    absolute(m, "Head", xyz(17, 11, -52))
    rotate(e, "Neck", xyz(8, -7, 20))
    absolute(e, "Head", xyz(5, -17, 47))
    reach(
        m, "Left", (0.312, -0.243, 1.385), (0.347, 0.14, 1.27), (-0.84, -0.56, 0.155), (-0.51, 0.89, 0)
    )
    curl(m, "Left", 10)
    update()
    end = [capture(r) for r in (m, e)]
    flow = part(e, "Flow controls").data.shape_keys.key_blocks
    a, b = SHOTS["catch"]

    def together(t, u, n):
        h = (t - a) / (b - a)
        tuck = smooth(h, 0.01, 0.396)
        lift = smooth(h, 0.37, 0.81)
        shift = 0.045 * sin(5.03 * h) * lift
        settle = 0.03 * sin(pi * lift) - 0.015 * smooth(h, 0.91, 1.36)
        dip = 0.105 * sin(pi * clamp((h - 0.084) / 0.642)) ** 2
        for i, r in enumerate((m, e)):
            dt = min(0, t - a - 0.15)
            if tuck < 1:
                gait(
                    r,
                    dt,
                    end[i][0],
                    -90 if i else 86,
                    1.815 if i else 0.59,
                    0.594 if i else 1.06,
                    bool(i),
                    0.38 * i,
                )
                if i:
                    for side, sg in sides:
                        ankle(
                            e,
                            side,
                            (0.251 + 0.116 * sg, -0.06 - 0.139 * sg, 0.097 + 0.069 * (1 + sg)),
                            pitch=11 + 9 * sg,
                        )
                for side, sg in sides:
                    point(r, side + "Arm", (sg * 0.58, -0.78, -0.39 if i else -0.71))
                    point(r, side + "ForeArm", (-sg * 0.06, -1, 0.17))
                blend(r, capture(r), end[i], tuck)
            else:
                blend(r, end[i], end[i], 0)
            r.location.x += shift
            r.location.z += tuck * (
                -dip + 0.011 + settle + i * (0.085 * lift + 0.044 * sin(pi * smooth(h, 0.45, 1.16)))
            )
            if i:
                flow["SwayRight"].value = 0.41 + 0.15 * sin(10 * h) * (1 - lift)
                flow["FallForward"].value = 0.45 * sin(tuck * pi)
                for side, sg in sides:
                    rotate(
                        r,
                        side + "Leg",
                        xyz((34 + sg * 12) * lift + 11 * sin(pi * smooth(h, 0.47, 1.24))),
                    )
            else:
                if tuck > 0.02:
                    update()
                    for side, sg in sides:
                        ankle(m, side, (-0.16 + 0.097 * sg, 0.079 + 0.159 * sg, 0.099))
            face(
                r,
                t + i,
                Smile=(0.48 - 0.44 * lift if i else 0.22 * tuck),
                CloseEyes=smooth(h, 0.18 + i * 0.05, 0.58),
                Relief=0.17 * tuck,
                OpenMouth=0.09 * (1 - tuck),
            )
        if n == "catch":
            a1 = -0.64 + 0.91 * ease(u)
            cam(
                (sin(a1) * 3.21, -cos(a1) * 3.21, 1.18 + 0.19 * u),
                (shift, 0, 0.962 + 0.12 * u),
                47 + 2 * u,
                0,
                0.001,
                2.4,
            )
        else:
            z = smooth(h, 1, 1.64)
            cam(
                (0.18 - 0.235 * z, -2.44 + 0.2 * z, 1.61),
                (shift + 0.062, -0.055, 1.496),
                56 + 4 * z,
                0,
                0,
                2.15,
            )

    return together
