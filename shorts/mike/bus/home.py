"""Warm porch at the end of a blue garden. The catch runs across cuts in world space."""

from acting import *
from garden import garden, curtains


def foyer():
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.055, 0.145, 0.356, 1)
    garden()
    wood = mat("805849", grain=10)
    trim = mat("c4beb2", grain=25)
    brass = mat("9e6946", 0.28, 0.78)
    amber = mat("ffbc62", light=6)
    curtains((3.377, 0, 1.72), -pi / 2, 1.26, 1.18)
    # Entrance faces along the walk. Return wall with a lit bay window.
    for i in range(28):
        for x, y, dx, dy in [(3.7, 0, 0.16, 10), (2.1, 2.53, 3.24, 0.16)]:
            box((x, y, i * 0.153), (dx, dy, 0.151), mat("36526a", grain=34), 0.008)
    for i in range(-26, 19):
        box((0, i * 0.23, -0.041), (11, 0.226, 0.078), wood, 0.006)["deck"] = True
    for y in (-1.63, 1.63):
        for x in ((3.42,) if y < 0 else (1.93, 3.42)):
            box((x, y, 1.54), (0.157, 0.157, 3.1), trim, 0.008)
            box((x, y, 0.31), (0.215, 0.215, 0.63), trim, 0.012)
            box((x, y, 0.55), (0.26, 0.26, 0.07), trim, 0.01)
        box((3.37, y * 0.74, 1.91), (0.23, 0.25, 0.45), amber, 0.03)
        for z in (1.67, 2.15):
            box((3.37, y * 0.74, z), (0.29, 0.32, 0.073), brass, 0.01)
        for i in (-1, 1):
            rod(
                (3.25, y * 0.74 + i * 0.113, 1.68), (3.25, y * 0.74 + i * 0.113, 2.14), 0.013, brass
            )
    box((3.51, 0, 1.27), (0.13, 1.4, 2.54), "234048", 0.026)
    for i in (-1, 1):
        box((3.39, i * 0.72, 1.28), (0.17, 0.093, 2.59), trim, 0.009)
        box((3.309, 0, 1.72), (0.052, 0.042, 1.22), trim, 0.007)
        box((3.43, i * 0.32, 0.56), (0.06, 0.56, 0.9), "1b313f", 0.023)
        for j in range(3):
            box((3.31, i * 0.32, 1.32 + 0.38 * j), (0.048, 0.59, 0.04), trim)
    ball((3.34, 0.529, 1.028), (0.09, 0.067, 0.067), brass)
    curtains((1.79, 2.382, 1.46), 0, 1.99, 1.88)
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
    lamp((0.95, 1.39, 2.39), 315, "ffa547", 1.09, (0.04, 0, 1.39))
    lamp((-1.66, 0.76, 2.51), 231, "78baff", 1.22, (0, 0, 1.44))
    lamp((1.95, -1.79, 2.29), 126, "ffe1ba", 1.92, (0.24, 0, 1.46))
    lamp((-1.49, -1.71, 1.75), 88, "bedbff", 2.3, (0, 0, 1.37))
    lamp((3.34, 0.32, 2.29), 132, "ffb55a", 1.23, (1.79, 0, 1.37))


def home(n):
    foyer()
    if n == "porch":
        lamp((-1.93, -1.18, 0.82), 48, "ffe5ba", 1.71, (-2.9, 0, 0.5))
        m = cast("mike", True)

        def walk(t, u, n):
            gait(m, t - SHOTS["catch"][0], (-0.158, 0.079, 0), 89, 0.77, 1.13, lean=7)
            up = smooth(u, 0.15, 0.81)
            absolute(m, "Head", xyz(19 - 16 * smooth(u, 0.54, 1), -5, -4))
            face(m, t, down=9 - 12 * up, Pain=0.32, Relief=0.18, Focus=0.1, OpenMouth=0.026)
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
        wardrobe(e, n == "chase")
        flow = part(e, "Flow controls").data.shape_keys.key_blocks

        def notice(t, u, n):
            if n == "react":
                e.location = (2.571, -0.068, -0.035 - 0.074 * smooth(u, 0.76, 1))
                e.rotation_euler.z = rad(-71)
                z = smooth(u, 0, 0.38)
                rotate(e, "Spine", xyz(4 + 8 * smooth(u, 0.73, 1) - 6 * z, 3, 4 - 14 * z))
                absolute(e, "Head", xyz(11 - 16 * z - 5 * sin(pi * z), 4, -34 + 19 * z))
                e["Tear"] = bool(u > 0.445)
                e.update_tag()
                face(
                    e,
                    t,
                    -3 + 14 * (1 - z),
                    down=-3 * z,
                    Blink=smooth(u, 0.513, 0.565) * (1 - smooth(u, 0.581, 0.665)),
                    JoyTears=0.8 * smooth(u, 0.106, 0.431) * (1 - smooth(u, 0.5, 0.918)),
                    Smile=0.174 * smooth(u, 0.61, 0.978),
                    OpenMouth=0.043 * sin(pi * clamp(u / 0.31)) ** 2,
                    Relief=0.41 * smooth(u, 0.636, 0.984),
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
                run_in(e, v)
                flow["SwayRight"].value = 0.58 + 0.23 * sin(t * 10)
                absolute(e, "Head", xyz(-9, 2, 5))
                face(e, t, down=-6, Smile=0.18, Relief=0.38, OpenMouth=0.02)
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
    lamp((-0.43, -1.35, 2.15), 34, "ffdc9c", 1.11, (-0.1, 0, 1.73))
    rig.embrace(m, e)
    wardrobe(e, n == "catch")
    rotate(m, "Neck", xyz(14, 6, -24))
    absolute(m, "Head", xyz(17, 11, -52))
    rotate(e, "Neck", xyz(8, -7, 20))
    absolute(e, "Head", xyz(5, -17, 47))
    reach(
        m,
        "Left",
        (0.312, -0.243, 1.385),
        (0.347, 0.14, 1.27),
        (-0.84, -0.56, 0.155),
        (-0.51, 0.89, 0),
    )
    curl(m, "Left", 16)
    update()
    end = [capture(r) for r in (m, e)]
    flow = part(e, "Flow controls").data.shape_keys.key_blocks
    # Use the tucked guides, not the rest hair. Keep the roots pinned.
    fall = part(e, "Flow controls").shape_key_add(name="Settle", from_mix=False)
    for v, tucked in zip(fall.data, flow["TuckBack"].data):
        x, y, z = tucked.co
        w = smooth(1.532 - z, 0, 0.231)
        v.co.y -= w * (max(0, y - 0.096) * 0.87 + 0.014)
        v.co.z -= w * (0.089 + 0.009 * sin(37 * x))
        v.co.x -= w * 0.39 * x
    a, b = SHOTS["catch"]

    def together(t, u, n):
        linger = u if n == "hug" else 0
        sigh = smooth(linger, 0.078, 0.932)
        cheek = smooth(linger, 0.202, 0.681)
        grip = smooth(linger, 0.373, 0.767) - 0.31 * smooth(linger, 0.795, 1)
        h = (t - a) / (b - a)
        tuck = smooth(h, 0.01, 0.396)
        lift = smooth(h, 0.37, 0.81)
        shift = 0.045 * sin(5.03 * min(h, 1.18)) * lift + 0.008 * sigh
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
                if i:
                    run_in(r, dt)
                blend(r, capture(r), end[i], tuck)
            else:
                blend(r, end[i], end[i], 0)
            r.location.x += shift
            r.location.z += tuck * (
                -dip + 0.011 + settle + i * (0.085 * lift + 0.044 * sin(pi * smooth(h, 0.45, 1.16)))
            )
            if i:
                if n == "catch":
                    for o in e.children:
                        if (
                            o.type == "MESH"
                            and o.data.shape_keys
                            and "Wake" in o.data.shape_keys.key_blocks
                        ):
                            o.data.shape_keys.key_blocks["Wake"].value = 0.86 * (
                                1 - smooth(h, 0, 0.4)
                            )
                rotate(e, "Neck", xyz(8 + 2 * cheek, -7 - 2 * cheek, 20 - 1.5 * cheek))
                absolute(e, "Head", xyz(5 + 3 * cheek, -17 - 3 * cheek, 47 - 4 * cheek))
                curl(e, "Left", 6 + 17 * grip)
                curl(e, "Right", 12 + 16 * grip)
                # Arrest, rebound, then a damped swing through the cut.
                sway = (0.51 * cos(12 * h) + 0.28 * sin(8 * h)) * math.exp(-2.36 * h)
                flow["SwayRight"].value = max(0, sway)
                flow["SwayLeft"].value = max(0, -sway)
                fall.value = clamp(
                    0.44 * smooth(h, 0.08, 0.41)
                    - 0.27 * sin(pi * lift)
                    + 0.56 * smooth(h, 0.69, 1.39)
                    - 0.025 * sin(pi * smooth(h, 1.39, 1.88))
                )
                flow["FallForward"].value = 0.45 * sin(tuck * pi)
                for side, sg in sides:
                    rotate(
                        r,
                        side + "Leg",
                        xyz((34 + sg * 12) * lift + 11 * sin(pi * smooth(h, 0.47, 1.24))),
                    )
            else:
                if n == "hug":
                    rotate(m, "Spine2", xyz(5 + 2.2 * sigh, 5 + 0.63 * sigh, -3))
                    absolute(m, "Head", xyz(17 + 2.5 * sigh, 11 + 0.71 * cheek, -52 + 3 * cheek))
                    rotate(m, "LeftShoulder", xyz(0, 3.6 * sigh, -33))
                    rotate(m, "RightShoulder", xyz(0, -3.6 * sigh, 16))
                if tuck > 0.02:
                    update()
                    for side, sg in sides:
                        ankle(m, side, (-0.16 + 0.097 * sg, 0.079 + 0.159 * sg, 0.099))
            if i == 0 and tuck > 0.2:
                for digit, spread, angle in zip(
                    ("Index", "Middle", "Ring", "Pinky"), (14, 4, -7, -17), (9, 12, 15, 18)
                ):
                    rotate(m, "LeftHand" + digit + "1", xyz(spread * tuck, angle + 9 * grip))
                    rotate(m, "LeftHand" + digit + "2", xyz(0, angle + 10 * grip))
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
            z = 0.52 * smooth(h, 1, 1.75) + 0.48 * u
            cam(
                (0.18 - 0.235 * z, -2.44 + 0.2 * z, 1.61),
                (shift + 0.062, -0.055, 1.496),
                56 + 7 * z,
                0,
                0,
                2.15,
            )

    return together


def wardrobe(e, run=False):
    # Keep the back wave behind the shoulder and the chain off the skin.
    flow = part(e, "Flow controls").data.shape_keys.key_blocks
    flow["TuckBack"].value = 1
    for name in ("Chain", "Pendant", "Citrine"):
        o = part(e, name)
        if o:
            o.location.y -= 0.0028
    m = part(e, "Skirt").data.materials[0]
    b = m.node_tree.nodes["Principled BSDF"]
    link = b.inputs["Base Color"].links[0]
    mult = node(m, "MixRGB")
    mult.blend_type = "MULTIPLY"
    mult.inputs[0].default_value = 1
    mult.inputs[2].default_value = (0.59, 0.88, 0.81, 1)
    m.node_tree.links.new(link.from_socket, mult.inputs[1])
    wire(m, mult, b, 0, "Base Color")
    if not run:
        return
    for o in e.children:
        partname = o.get("part", "").split(".")[0]
        if partname not in ("Skirt", "Blind hem", "Overlap", "Ribbon", "Flow controls"):
            continue
        if not o.data.shape_keys:
            o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="Wake", from_mix=False)
        for p in k.data:
            x, y, z = p.co
            if partname == "Flow controls":
                f = clamp((1.53 - z) / 0.26) ** 1.5
                p.co.y += f * 0.106
                p.co.z += f * (0.023 + 0.012 * sin(38 * x))
            else:
                f = clamp((0.95 - z) / 0.38) ** 1.45
                back = smooth(y, -0.162, 0.018)
                p.co.y += f * (0.123 * back - 0.034)
                p.co.z += f * (0.076 * back + 0.012 * sin(49 * x))
        k.value = 1


def run_in(e, v):
    stride = SHOTS["chase"][1] - SHOTS["chase"][0]
    cycle = stride * 2 / 3
    u = (v + 0.15 + stride) / stride
    speed = 2.06 / stride
    phase = u * 1.5 - 0.053
    a = 2 * pi * phase
    x = 0.148 - v * speed
    e.rotation_euler = (0, 0, -pi / 2)
    e.location = (x, -0.06 - 0.024 * sin(a), -0.054 + 0.022 * cos(2 * a + 0.51))
    extend = smooth(u, 0.19, 0.988)
    rotate(e, "Hips", xyz(2, 3 * sin(a), -6 * cos(a)))
    rotate(e, "Spine", xyz(17 - 6 * extend, -2 * sin(a), 8 * cos(a - 0.32)))
    rotate(e, "Spine2", xyz(4, 0, -3 * cos(a - 0.51)))
    for side, i in sides:
        f = (phase + (i < 0) * 0.5) % 1
        stance = 0.389
        swing = clamp((f - stance) / (1 - stance))
        step = speed * cycle * (stance / 2 - f + ease(swing))
        raised = sin(pi * swing)
        heel = 0.135 * raised * (1 - 0.45 * sin(2 * pi * (swing - 0.47)))
        ankle(
            e,
            side,
            (x - step, -0.06 - i * 0.089, 0.085 + heel),
            32 * raised - 9 * sin(2 * pi * swing),
            pole=(i * 0.03, -1, 0),
        )
        reachout = 0.45 + extend * 0.55
        point(
            e,
            side + "Arm",
            (i * 0.37, -reachout + 0.64 * i * cos(a - 0.29) * (1 - extend), -0.96 + 0.63 * extend),
        )
        point(e, side + "ForeArm", (i * 0.09, -1, 0.19 + 0.44 * i * sin(a - 0.49) * (1 - extend)))
        curl(e, side, 24 - 14 * extend)
    for o in e.children:
        if o.type == "MESH" and o.data.shape_keys and "Wake" in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks["Wake"].value = 0.84 + 0.14 * cos(2 * a - 0.87)
