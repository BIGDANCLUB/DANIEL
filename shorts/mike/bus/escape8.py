"""Escape insert. World Z is vertical. Along X is the aisle, +Y is the old roof.
The free rail rotates about the upper (roof-side) hinge. All contacts use that transform.
"""

from shots import *

Z = 2.49
H = 1.81
SEAT = 0.913
OPEN = rad(67)
LIFT = 17


def environment(exterior=False):
    panorama(city=True)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
        0.01,
        0.021,
        0.04,
        1,
    )
    steel = chrome()
    ink = mat("17263b", 0.24, 0.31)
    vinyl = mat("263946", 0.43, 0.08, grain=35)
    paint = mat("b1c3c7", 0.28, 0.23, grain=23)
    for i in (-1, 1):
        x = i * 3.09
        box((x, 1.27, 2.49), (3.89, 1.15, 0.06), mat("163347", 0.138, 0.51, light=0.21), 0.024)
        for j in range(4):
            box((i * (1.143 + j * 1.11), 1.27, 2.47), (0.1, 1.23, 0.133), rubber, 0.026)
            box((i * (1.143 + j * 1.11), 1.27, 2.408), (0.054, 1.16, 0.02), steel, 0.008)
        for j in range(3):
            for k in range(2):
                seat_on_side(i * (1.57 + j * 0.91), k * 1.35 + 0.54)
        for j in range(3):
            p = obj(None, (i * (1.54 + j * 0.91), 2.24, 1.73))
            rod((0, 0, 0), (0, 0, 0.39), 0.015, steel, p)
            rod((0, 0, 0), (0, -0.05, -0.14), 0.012, gold, p)
            rod((0, -0.05, -0.14), (0, 0.05, -0.14), 0.013, gold, p)
            rod((0, 0.05, -0.14), (0, 0, 0), 0.012, gold, p)
    for y, width in [(2.113, 0.585)] + ([(0.33, 0.72)] if exterior else []):
        box((0, y, 2.51), (10, width, 0.114), paint, 0.044)
        for i in range(-4, 5):
            for z in [2.45, 2.57]:
                cyl((i * 0.28, y, z), 0.011, 0.012, steel)
        box((0, y, 0.042), (10, width, 0.115), paint, 0.04)
    box((0, 1.27, 0.042), (10, 1.17, 0.063), ink, 0.021)
    for x in range(-4, 5):
        box((x, 1.27, 0.09), (0.069, 1.18, 0.058), rubber, 0.022)
    # A cutaway through the old floor for the broadside view.
    if not exterior:
        box((0, 2.39, 1.26), (10, 0.13, 2.52), vinyl, 0.049)
        for z in [0.18, 0.46, 1.89, 2.14, 2.31]:
            box((0, 2.292, z), (10, 0.079, 0.077), seal, 0.029)
            box((0, 2.245, z), (10, 0.019, 0.017), led("88cafa" if z > 1 else "ff9f47", 2.4), 0.006)
        for j in range(-4, 5):
            x = j * 1.33
            box((x, 2.312, 1.198), (1.28, 0.046, 1.29), mat("556573", grain=93), 0.022)
            for z in [0.735, 1.64]:
                for k in range(6):
                    box((x, 2.282, z + 0.021 * k), (0.9, 0.021, 0.013), seal, 0.004)
                for i in (-1, 1):
                    cyl((x + i * 0.52, 2.27, z), 0.018, 0.024, steel).rotation_euler.x = pi / 2
            box((x, 2.27, 1.25), (0.93, 0.067, 0.14), ink, 0.026)
            for i in (-1, 1):
                box((x + i * 0.428, 2.223, 1.25), (0.034, 0.021, 0.081), led("ff6a3f", 2), 0.009)
        for x in [-1.36, 1.36]:
            rod((x, 1.96, 0.19), (x, 1.96, 2.32), 0.025, steel)
            for z in [0.21, 0.9, 1.63, 2.28]:
                rod((x, 1.96, z), (x, 2.3, z), 0.021, steel)
                ball((x, 1.96, z), (0.081,) * 3, gold)
        lamp((-0.87, 0.16, 1.86), 43, "ffd4ad", 1.21, (0, 1.15, 1.73))
        lamp((1.15, 0.29, 2.11), 33, "acd6ff", 1.17, (0, 1.21, 1.59))
        lamp((0.7, 2.19, 1.76), 52, "77cbff", 1.28, (0, 1, 1.74))
        lamp((-1.76, 1.93, 1.44), 47, "ff8335", 0.62, (0, 1, 1.53))
        box((0, 1.896, 0.31), (2.25, 0.585, 0.275), seal, 0.064)
        for x in [-0.83, -0.29, 0.29, 0.83]:
            seat_on_side(x, 0.663)
            # Reinforced upholstered side of the overturned seat, below each shoe.
            box((x, 1.10, SEAT - 0.078), (0.538, 0.605, 0.156), mat("19536d", grain=96), 0.051)
            for y in [0.865, 1.329]:
                rod((x - 0.23, y, SEAT - 0.006), (x + 0.23, y, SEAT - 0.006), 0.006, "81a9b3")
    else:
        box((0, 2.39, 1.24), (10, 0.128, 2.51), paint, 0.045)
        for x1, x2 in [(-5, 0.707), (2.044, 5)]:
            box(((x1 + x2) * 0.5, 2.46, 0.84), (x2 - x1, 0.047, 0.23), "195272", 0.017)
        for z in [0.51, 0.67, 1.91, 2.31]:
            for x1, x2 in [(-5, 0.707), (2.044, 5)]:
                rod((x1, 2.47, z), (x2, 2.47, z), 0.026, steel)
        for i in range(-6, 7):
            box((i * 0.75, 2.46, 1.37), (0.016, 0.025, 2.17), seal, 0.004)
            if i != 2:
                box((i * 0.75, 2.498, 0.56), (0.21, 0.037, 0.051), led("ff812f", 2), 0.011)
            for j in range(6):
                o = box(
                    (i * 0.75 + random.uniform(-0.23, 0.23), 2.458, random.uniform(0.12, 0.41)),
                    (0.24, 0.018, 0.01),
                    seal,
                    0.003,
                )
                o.rotation_euler.y = random.uniform(-0.41, 0.41)
        box((0, 3, -0.059), (50, 50, 0.113), mat("314754", 0.2, 0.45, grain=12))
        for y in [3.5, 6.4]:
            box((0, y, 0.001), (19, 0.105, 0.003), "f5e8bc")
        lamp((-2, 3.61, 4.22), 291, "ffad6f", 2, (0, 2, 1.6))
        lamp((2, 4.62, 3.75), 226, "c5ecff", 2, (0, 2, 1.9))
        lamp((-0.7, 1, 4.25), 169, "c3e6ff", 1, (0, 2.1, 2.11))
        for i in range(-5, 6):
            box((i * 2, -5, 2), (1.9, 1.71, random.uniform(3, 5)), ink, 0.064)
            for j in range(5):
                box(
                    (i * 2, -4.12, 0.75 * j + 1),
                    (0.85, 0.034, 0.39),
                    led(random.choice(["ff9f54", "4a85b2", "112837"]), 1.12),
                    0.017,
                )
    for x in (-1.085, 1.085):
        box((x, 1.25, Z), (0.097, 1.19, 0.132), steel, 0.03)
    for y in ([0.684, H] if exterior else [H]):
        box((0, y, Z), (2.21, 0.073, 0.11), rubber, 0.02)
        rod((-1.12, y, Z - 0.043), (1.12, y, Z - 0.043), 0.014, steel)
    # The night sky and highlights are revealed by the moving pane.
    lamp((0, 1.17, 3.75), 125, "83ceff", 1.72, (0, 1.01, 1.24))
    pivot = obj(None, (0, H, Z))
    box(
        (0, -0.53, 0.01),
        (2.08, 1.038, 0.041),
        mat("284862", 0.149, 0.51, light=0.29, grain=65),
        0.017,
        pivot,
    )
    for x in [-1.006, 1.006]:
        box((x, -0.535, 0), (0.066, 1.054, 0.094), steel, 0.024, pivot)
        rod((x, -0.93, 0.006), (x, -0.14, 0.006), 0.016, seal, pivot)
    for y in [-0.956, -0.042]:
        box((0, y, 0), (2.065, 0.167, 0.099), ink, 0.03, pivot)
        for d in [-0.065, 0.065]:
            box((0, y + d, -0.045), (2.02, 0.021, 0.018), steel, 0.006, pivot)
    for x in (-0.68, -0.33, 0.33, 0.68):
        box((x, -0.675, -0.03), (0.121, 0.583, 0.042), steel, 0.018, pivot)
        box((x, -0.674, -0.05), (0.089, 0.554, 0.01), seal, 0.004, pivot)
        for i in range(8):
            box((x, -0.45 - 0.054 * i, -0.056), (0.085, 0.01, 0.005), gold, 0.002, pivot)
    for x in (-0.9, -0.35, 0.35, 0.9):
        rod((x - 0.093, 0, 0), (x + 0.093, 0, 0), 0.036, steel, pivot)
        box((x, -0.059, 0.051), (0.165, 0.11, 0.021), steel, 0.008, pivot)
    box((0, -0.228, -0.027), (1.528, 0.202, 0.018), mat("cc1e13", light=0.64), 0.008, pivot)
    label(
        "EMERGENCY EXIT", (0, -0.228, -0.038), 0.159, led("fff8dd", 2.6), pivot
    ).rotation_euler.x = pi
    for j in range(72):
        x = random.uniform(-0.94, 0.94)
        y = random.uniform(-0.84, -0.367)
        r = random.uniform(0.002, 0.013)
        ball((x, y, -0.011), (r, r * 1.41, 0.004), mat("80adc0", 0.1, 0.42), pivot)
    bar = obj(None, (0, -0.842, -0.054), pivot)
    for i in [-1, 1]:
        box((i * 0.294, 0, -0.01), (0.102, 0.087, 0.072), steel, 0.028, bar)
        rod((i * 0.294, 0, 0), (i * 0.294, -0.143, -0.068), 0.022, seal, bar)
    box((0, -0.143, -0.068), (0.645, 0.04, 0.036), mat("e83016", 0.25, light=0.26), 0.026, bar)
    label("PULL", (0, -0.143, -0.087), 0.032, led("fff8e1", 1.33), bar).rotation_euler.x = pi
    latch = box((-0.312, -1.056, -0.038), (0.079, 0.186, 0.053), steel, 0.017, pivot)
    # The reflections on the die-cast lever mounts reveal even small facets.
    for o in [*bar.children, latch]:
        if o.type != "MESH":
            continue
        polished(o)
    return pivot, bar, latch


def polished(o):
    for poly in o.data.polygons:
        poly.use_smooth = True
    mod = o.modifiers.new("Continuous radius", "SUBSURF")
    mod.levels = mod.render_levels = 2
    normal = o.modifiers.new("Face highlights", "WEIGHTED_NORMAL")
    normal.weight = 30


def seat_on_side(x, z):
    pivot = obj(None, (x - 0.175, 0, z))
    pivot.rotation_euler = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_euler()
    seat(pivot, 0, 0)


def root(r, x, y, h, yaw=0, bend=0):
    rig.pose(r, "stand")
    r.rotation_euler.z = rad(yaw)
    r.location = (x, y, h - r.data.bones["Hips"].head_local.z)
    rotate(r, "Hips", xyz(bend))


def feet(r, x, y, floor=SEAT, wide=0.172):
    for s, i in sides:
        ankle(
            r,
            s,
            (x + i * wide, y + 0.028 * i, floor + r.data.bones[s + "Foot"].head_local.z),
            pole=(i * 0.34, -1, 0),
        )


def hand(r, s, p, pole, axis=(0, -1, 0), normal=(0, 0, 1), bend=3):
    contact(r, s, p, pole, axis, normal, bend)


def openpose(t, pivot, bar, latch):
    release = smooth(t, when(15, "release"), when(15, "hands") - 0.11)
    bar.rotation_euler.x = 1.43 * release
    latch.location.y = -1.056 + 0.17 * release
    force = smooth(t, when(15, "legs") + 0.143, when(15, "together") + 0.077)
    strain = smooth(t, when(15, "drive"), when(15, "legs"))
    tremble = sin(t * 40) * strain * (1 - force)
    angle = (
        force * OPEN
        + 0.024 * tremble
        + 0.024 * sin(pi * smooth(t, when(15, "together"), when(16, "holds")))
    )
    pivot.rotation_euler.x = -angle
    return release, force, strain, tremble, angle


def tuck_sleeves(r, depth=0.013):
    """Draw the skin in under a sleeve. Overhead, the deltoid otherwise breaks through the knit."""
    from mathutils.bvhtree import BVHTree

    skin, shirt = part(r, "Skin"), part(r, "Henley")
    tree = BVHTree.FromPolygons(
        [v.co for v in shirt.data.vertices], [tuple(f.vertices) for f in shirt.data.polygons]
    )
    group = skin.vertex_groups.new(name="Under sleeve")
    for s, i in sides:
        arm, fore = [r.data.bones[s + k].head_local for k in ("Arm", "ForeArm")]
        u = (fore - arm).normalized()
        def near(v):
            d = v.co - arm
            return -0.09 < d.dot(u) < 0.26 and (d - u * d.dot(u)).length < 0.13

        # The hem is the furthest point of the sleeve along the upper arm.
        hem = max((v.co - arm).dot(u) for v in shirt.data.vertices if near(v))
        for v in skin.data.vertices:
            if not near(v):
                continue
            hit = tree.find_nearest(v.co, 0.045)
            if hit[0] is None:
                continue
            w = smooth(hem - (v.co - arm).dot(u), 0.012, 0.045)
            if w > 0.01:
                group.add([v.index], w, "REPLACE")
    mod = skin.modifiers.new("Under sleeve", "DISPLACE")
    mod.vertex_group = group.name
    mod.mid_level = 0
    mod.strength = -depth
    while skin.modifiers.find(mod.name) > skin.modifiers.find("Finish"):
        skin.modifiers.move(skin.modifiers.find(mod.name), skin.modifiers.find(mod.name) - 1)


def push_pair(n):
    window = environment()
    ceiling = cover()
    pane, bar, latch = window
    m, a = cast("mike", True), cast("npc_a")
    b = cast("npc_b") if n == "boost" else None
    tuck_sleeves(m)
    if n in ("signal", "thrust", "boost", "grips"):
        lamp(
            (0.05, 0.136, 1.881),
            17 if n == "signal" else 9 if n == "boost" else 18 if n == "thrust" else 34,
            "ffe2c9",
            1.4,
            (0, 1.26, 1.945),
        )
        lamp(
            (1.08, 0.706, 2.31),
            11 if n in ("signal", "boost", "thrust") else 19,
            "d5e8ff",
            0.86,
            (0.32, 1.34, 2),
        )
    if b:
        # In the section view retain the gripped length of the sill,
        # cutting it away on the camera side of Mike's arms.
        edge = box((0.461, 0.628, Z), (1.27, 0.144, 0.059), seal, 0.023)
        edgebar = rod((-0.174, 0.705, Z + 0.049), (1.09, 0.705, Z + 0.049), 0.018, chrome())

    def step(t, u, n):
        release, v, strain, jitter, theta = openpose(t, *window)
        ceiling.location.z = 10 if t >= when(15, "drive") + 0.54 else 0
        for r, x, side in [(m, -0.505, 1), (a, 0.505, -1)]:
            rise = smooth(t, when(15, "two") - 0.11, when(15, "pull") - 0.08)
            brace = strain * (1 - v)
            z = (
                1.315
                + 0.312 * rise
                - 0.116 * brace
                + 0.282 * v
                + 0.139 * sin(pi * v)
                + 0.016 * jitter
                # Hang a little lower while the bar comes down: a pull, not a folded arm.
                - 0.15 * rise * (1 - smooth(t, when(15, "hands") - 0.1, when(15, "frame")))
            )
            y = 1.082 + 0.207 * v + 0.451 * (1 - rise)
            if b and r == a:
                continue
            if n == "signal" and t < when(15, "two"):
                x = -side * (0.246 + 0.011 * cos(6 * t))
                y += side * 0.149
                z += -0.026 if r == m else 0.027
            root(r, x, y, z, 0, 9 + 6 * brace - 11 * v)
            rotate(
                r,
                "Spine",
                xyz(-12 - 12 * brace + 4 * v, side * 2 * sin(4 * t), side * 9 * (1 - rise)),
            )
            glance = 1 - smooth(t, when(14, "up"), when(15, "step"))
            delay = 0.123 if r == a else 0
            nod = sin(pi * smooth(t, when(14, "team") + delay, when(14, "up") + 0.21 + delay))
            if n == "signal":
                beat = when(14, "team")
                facing = glance * smooth(t, beat - 0.745 + delay, beat - 0.312 + delay)
                nod = sin(pi * smooth(t, beat - 0.21 + delay * 2.2, beat + 0.173 + delay * 2.2))
                rotate(r, "Spine2", xyz(4 * nod, side * 5 * sin(pi * rise), side * 13 * facing))
                glance = facing
            absolute(
                r, "Head", xyz(-39 + 34 * glance + 19 * nod + 6 * v, -4 * side, side * 58 * glance)
            )
            face(
                r,
                t,
                look=side * 14 * glance,
                down=-13 + 12 * glance,
                Focus=0.72,
                Pain=0.96 * brace,
                OpenMouth=0.09 + 0.61 * brace,
                **{"Flex.Left": 0.76, "Flex.Right": 0.86}
            )
            if r == a and n == "thrust":
                a["Exertion"] = (0.52 + 0.48 * strain) * (1 - v)
            for s, i in sides:
                # The collarbone rises with an overhead arm. Without it the sleeve fans out.
                if n != "signal":
                    up = smooth(t, when(15, "bar") - 0.31, when(15, "flat"))
                    rotate(r, s + "Shoulder", xyz(0, -i * LIFT * up, 0))
                lead = i == side
                f = smooth(
                    t,
                    when(15, "two") + (0.0 if lead else 0.47),
                    when(15, "seats") + (0.0 if lead else 0.47),
                )
                foot_z = mix(0.447, SEAT, smooth(f, 0, 0.431)) + 0.076 * sin(pi * f)
                ankle(
                    r,
                    s,
                    (
                        x + i * 0.191,
                        1.822 - 0.704 * smooth(f, 0.196, 1),
                        foot_z + r.data.bones[s + "Foot"].head_local.z,
                    ),
                    pole=(0.22 * i, -1, 0),
                )
                # Hands travel with the free rail, sliding towards the hinge once it rises.
                along = 0.95 - (0.45 if r == m else 0.48) * v**0.72
                # The contact helper places the metacarpals 24 mm from the target.
                # Allow for the additional thickness of the extended fingers and thumb.
                local = V((x + 0.175 * i, -along, -0.0665 if r == m else -0.0642))
                rot = Q((1, 0, 0), -theta)
                contact_point = pane.location + rot @ local
                normal = rot @ V((0, 0, 1))
                direction = rot @ V((i * 0.09, -1, 0))
                land = smooth(
                    t, when(15, "bar") - 0.31 + 0.12 * (i < 0), when(15, "flat") + 0.14 * (i < 0)
                )
                target = loc(
                    (x + i * 0.285, 1.168 - 0.35 * rise, 1.031 + 1.127 * rise), contact_point, land
                )
                if n == "signal":
                    # Reach in sequence. Counterbalance with the outside arm during the first step.
                    high = smooth(
                        t, when(15, "two") + (0.04 if lead else 0.43), when(15, "pull") - 0.04
                    )
                    # Relaxed at the sides, then forearms forward for balance on the step.
                    # The elbows hang below the shoulders throughout.
                    low = V(
                        (
                            x + i * (0.3 + 0.02 * nod - 0.02 * rise),
                            y - 0.13 - 0.05 * nod * lead - 0.15 * rise,
                            z - 0.02 + 0.012 * sin(4 * t + i) + 0.05 * nod * lead + 0.13 * rise,
                        )
                    )
                    high *= 0.12
                    target = loc(low, target, high)
                    direction = loc((0.11 * i, -0.46, -0.98), direction, high)
                    normal = loc((-i, -0.09, 0.1), normal, high)
                if r == m and i == 1:
                    turn = Q((1, 0, 0), bar.rotation_euler.x)
                    grip = pane.location + bar.location + turn @ V((-0.174, -0.143, -0.068))
                    grab = smooth(t, when(15, "seats") - 0.26, when(15, "release") - 0.06)
                    letgo = smooth(t, when(15, "hands") - 0.12, when(15, "flat") + 0.15)
                    f = grab * (1 - letgo) * (n != "signal")
                    target = loc(target, grip + V((0, -0.011, -0.004)), f)
                    target.z -= 0.121 * sin(pi * letgo)
                    # Overhand on the bar: fingers go up and over, the knuckles face Mike.
                    direction = loc(direction, (0.05, -0.4, 0.92), f)
                    normal = loc(normal, (0, -0.92, -0.4), f)
                    at = (x + 0.49 + 0.58 * v, 0.76 + 0.43 * v, 1.82 + 0.53 * v) if n != "signal" else (x + 0.5, y + 0.33, z + 0.08)
                    hand(r, s, target, at, direction, normal, 4 + 44 * f if n != "signal" else 24)
                else:
                    if n == "signal":
                        elbow = (x + i * 0.5, y + 0.33, z + 0.08)
                    else:
                        elbow = (x + i * (0.47 + 0.6 * v), 0.796 + 0.4 * v, 1.85 + 0.5 * v)
                    hand(r, s, target, elbow, direction, normal, 24 if n == "signal" else 3)
                flat = land * (1 - f if r == m and i == 1 else 1)
                if flat > 0:
                    # Uncurl the sculpted rest pose as pressure transfers to the heel of the hand.
                    for finger in ("Index", "Middle", "Ring", "Pinky", "Thumb"):
                        bone = s + "Hand" + finger + "1"
                        axis = (0, i, 0) if finger == "Thumb" else (1, 0, 0)
                        angle = 31 if finger == "Thumb" else (17 if r == m else 15)
                        absolute(
                            r, bone, Q(rot @ V(axis), rad(angle * flat)) @ rig.rotation(r, bone)
                        )
        if n == "signal":
            if t < when(15, "two"):
                cam((0.04, -0.531 + 0.224 * u, 1.96), (0, 1.46, 1.872), 54, 0, 0.001)
            else:
                cam((-0.89, -1.72 + 0.4 * u, 0.84), (0, 1.19, 1.352 + 0.285 * rise), 31, 2, 0.001)
        if n == "grips":
            if t < when(15, "hands"):
                cam(
                    (-0.647, 0.17, 1.853 + 0.06 * u),
                    (-0.15, 0.878, 2.348 - 0.034 * release),
                    38,
                    3,
                    0.001,
                    4,
                )
            else:
                rack = smooth(t, when(15, "hands"), when(15, "frame"))
                cam(
                    (-0.387 + 0.242 * rack, 0.024 - 0.256 * rack, 1.853 - 0.052 * rack),
                    (-0.493 + 0.358 * rack, 0.962, 2.359),
                    32 - 9 * rack,
                    -2,
                    0.001,
                )
        if n == "thrust":
            if t >= when(16, "someone"):
                cam((-0.16, -0.408, 1.424 + 0.242 * u), (-0.138, 1.17, 2.533), 23, -2, 0.001)
            elif t < when(15, "drive") + 0.54:
                # Match the two upturned faces on the same eyeline before the wide.
                if t < when(15, "drive") + 0.176:
                    cam((0.372, -0.635, 2.156), (0.502, 1.09, 2.155), 46, 1, 0.001 + 0.003 * brace)
                else:
                    cam(
                        (-0.416, -0.617, 2.165),
                        (-0.489, 1.09, 2.154),
                        46,
                        -1,
                        0.002 + 0.004 * brace,
                    )
            else:
                cam(
                    (2.41 - 0.65 * u, -2.51 + 0.41 * u, 1.43),
                    (0.0, 1.19, 1.841 + 0.07 * v),
                    33,
                    0,
                    0.002 + 0.009 * brace,
                )
        if n == "boost":
            # Cut from the unobstructed low view to the sill as she takes it.
            edge.hide_render = edgebar.hide_render = t < when(16, "boost") - 0.41
            assist(t, u, n, a, b)

    return step


def build_insert(n):
    if n in ("signal", "grips", "thrust", "boost"):
        return push_pair(n)
    if n == "rebound":
        return rebound()
    if n in ("panes", "laminate", "load"):
        return diagram8(n)
    if n == "descent":
        return descent()
    if n == "lend":
        return lend()
    if n == "detour":
        return detour()


def cover():
    """Return of the old floor above a low camera. Remove it for a cutaway."""
    p = obj()
    box((0, -0.327, Z + 0.033), (8, 2.03, 0.139), mat("526574", grain=72), 0.031, p)
    for y in [0.612, 0.547, 0.034]:
        box((0, y, Z - 0.05), (8, 0.034, 0.051), rubber, 0.014, p)
        box((0, y, Z - 0.076), (8, 0.016, 0.011), led("b9e7ff", 1.42), 0.004, p)
    for x in [-1.19, 1.19]:
        box((x, 0.412, 2.441), (0.079, 0.52, 0.039), chrome(), 0.015, p)
    return p


def rebound():
    pane, _, _ = environment()
    cover()
    b = cast("npc_b")
    prop = bag()
    # Fold down the handle while the passenger is gripping both ends.
    for child in prop.children:
        if child.location.z > 0.17:
            child.hide_render = True

    def step(t, u, n):
        hit = when(13, "bounces")
        baghit = when(13, "windows") - 0.146
        swap = when(13, "many") - 0.164
        dt = max(0, t - hit)
        pane.rotation_euler.x = -0.013 * sin(dt * 91) * math.exp(-14 * dt)
        if t < swap:
            prop.location.z = -20
            up = smooth(t, hit - 0.197, hit - 0.005)
            down = smooth(t, hit + 0.022, hit + 0.164)
            shake = smooth(t, hit + 0.068, hit + 0.178)
            pull = sin(pi * smooth(t, hit - 0.627, hit - 0.092))
            force = up - down
            wind = sin(pi * smooth(t, SHOTS[n][0], hit - 0.35))
            root(
                b,
                -0.07 + force * 0.049,
                1.268,
                1.456 + 0.035 * wind - 0.084 * pull + 0.051 * force - 0.068 * down,
                0,
                6 - 11 * down,
            )
            rotate(b, "Spine", xyz(-12 + 6 * pull, 8 * pull - 7 * force, 14 * force - 9 * pull))
            absolute(
                b,
                "Head",
                xyz(
                    -39
                    + 11 * wind
                    + 54 * down
                    - 25 * smooth(dt, 0.16, 0.32)
                    + 6 * sin(43 * t) * shake,
                    10 * shake,
                    -14 * down + 55 * smooth(dt, 0.135, 0.347),
                ),
            )
            face(b, t, look=11 * shake, down=-12 + 15 * down)
            feet(b, -0.055, 1.17)
            p = V(
                (
                    0.165 + 0.113 * pull + (0.127 + 0.109 * sin(35 * dt)) * shake,
                    0.917 + 0.277 * force - 0.067 * pull,
                    1.969
                    + 0.123 * wind
                    - 0.285 * pull
                    + 0.403 * force
                    + 0.036 * down
                    + 0.125 * shake * sin(29 * dt),
                )
            )
            reach(
                b,
                "Left",
                p,
                (0.465, 1.246, 1.728),
                (0.72 * shake * cos(35 * dt), 0.12, 1),
                (-1, -0.16, 0.02),
            )
            curl(b, "Left", 78 - (64 + 10 * sin(35 * dt)) * shake)
            # Close the thumb outside the index and middle fingers. Gradually
            # release it after recoil as the wrist starts shaking.
            for j, axis in enumerate(
                ((-0.74, 0.33, 0.58), (-0.544, -0.64, 0.56), (0.19, -0.96, 0.23)), 1
            ):
                bone = "LeftHandThumb" + str(j)
                original = b.pose.bones[bone].rotation_quaternion.copy()
                point(b, bone, axis)
                pb = b.pose.bones[bone]
                pb.rotation_quaternion = pb.rotation_quaternion.slerp(original, shake)
            b["Exertion"] = sin(pi * smooth(t, hit + 0.025, hit + 0.521))
            hand(
                b,
                "Right",
                (-0.412, 0.936, 1.674 + 0.107 * force - 0.083 * down),
                (-0.46, 1.16, 1.69),
                (0, -1, 0.41),
                (1, 0, 0),
                34,
            )
            punch = smooth(t, hit - 0.25, hit - 0.02) - smooth(t, hit + 0.067, hit + 0.319)
            cam(
                (0.498 - 0.15 * u, -0.232 + 0.181 * punch, 1.639 + 0.072 * u + 0.172 * punch),
                (0.022 + 0.067 * punch, 1.19, 1.996 - 0.015 * down + 0.186 * punch),
                34 + 10 * punch,
                4 - 6 * u,
                0.001 + 0.004 * force,
            )
        else:
            b["Exertion"] = 0.0
            v = smooth(t, swap, baghit)
            recoil = smooth(t, baghit, SHOTS[n][1])
            q = v - recoil
            root(
                b,
                -0.066 - 0.093 * recoil,
                1.419 + 0.064 * recoil,
                1.497 + 0.14 * q,
                0,
                12 - 31 * recoil,
            )
            rotate(b, "Spine", xyz(-16 - 7 * recoil, -14 * recoil, 6))
            absolute(b, "Head", xyz(-37 + 53 * recoil, 13 * recoil, -11))
            feet(b, -0.055, 1.205)
            face(b, t, down=-12)
            prop.location = (-0.016 - 0.12 * recoil, 0.851 + 0.369 * q, 1.754 + 0.629 * q)
            prop.rotation_euler = (-1.57 * q, 0.51 * recoil, -0.22 * (1 - v))
            update()
            for s, i in sides:
                p = prop.matrix_world @ V((i * 0.312, 0.012, 0.03))
                hand(b, s, p, (0.38 * i, 1.09, 1.73), (0.1 * i, 0, 1), (-i, 0, 0), 14)
            cam(
                (1.436, -0.821 + 0.31 * v, 1.703),
                (-0.04, 1.174, 1.759 + 0.12 * v),
                35,
                -6 + 8 * recoil,
                0.002 + 0.012 * q,
            )

    return step


def assist(t, u, n, a, b):
    rise = smooth(t, when(16, "boost"), when(16, "time") + 0.37)
    lift = smooth(u, 0.15, 0.442)
    take = smooth(u, 0.02, 0.396)
    root(a, 0.739, 1.229, 1.455 + 0.228 * rise, -77, 23 - 34 * rise)
    absolute(a, "Head", xyz(22 - 57 * rise, 0, 8))
    face(a, t, down=6 - 14 * rise)
    for s, i in sides:
        ankle(a, s, (0.766 - 0.03 * i, 1.163 - 0.177 * i, SEAT + 0.076))
    floor = 1.411 + 0.575 * rise
    fx = 0.321
    for s, i in sides:
        hand(
            a,
            s,
            (fx + 0.015 * i, 1.09 - 0.063 * i, floor),
            (0.54, 1.203 - 0.29 * i, 1.487 + 0.338 * rise),
            (-0.91, i * 0.34, 0),
            (0, 0, 1),
            14,
        )
    root(
        b,
        0.104 + 0.132 * rise,
        1.143 - 0.09 * rise,
        1.616 + 0.123 * lift + 0.918 * rise,
        0,
        9 + 21 * rise**3,
    )
    absolute(b, "Head", xyz(-42 + 33 * rise, 0, 15))
    face(b, t, down=-11 + 24 * rise)
    ankle(
        b,
        "Left",
        (
            mix(0.206, fx, lift),
            1.143,
            SEAT + 0.074 + (floor - SEAT) * lift + 0.049 * sin(pi * lift),
        ),
        pole=(0.51, -1, 0.27),
    )
    ankle(
        b,
        "Right",
        (-0.126, 0.988, SEAT + 0.074 + 1.103 * rise + 0.178 * sin(pi * rise)),
        pitch=31 * sin(pi * rise),
    )
    for s, i in sides:
        p = loc((0.11 + 0.22 * i, 0.814, 1.83 + 0.054 * i), (0.17 + 0.294 * i, 0.689, 2.552), take)
        hand(
            b,
            s,
            p,
            (0.125 + 0.458 * i, 0.795, 1.769 + 0.2 * take + 0.75 * rise),
            (0, -1, 1.45 * (1 - take) - 0.14),
            (0, -1 + take, -1),
            18,
        )
    if t < when(16, "boost") - 0.41:
        cam((-0.49, -1.738, 1.53), (-0.129, 1.254, 2.077), 32, 0, 0.001)
    else:
        cam(
            (
                -0.16 - 0.17 * rise,
                -0.353 - 3.34 * rise,
                1.783 + 1.16 * rise - 0.39 * smooth(rise, 0.622, 1),
            ),
            (0.296 - 0.38 * rise, 1.187, 1.562 + 0.612 * rise),
            33 + 3 * rise,
            1,
            0.002,
        )


def descent():
    w, bar, latch = environment(True)
    # Flat wear panel between the horizontal body rub rails. Its face
    # coincides with the back and the heels during the entire slide.
    wall = mat("adb9c6", 0.32, 0.42, grain=56)
    box((1.375, 2.462, 1.262), (1.35, 0.033, 2.486), wall, 0.014)
    for i in (-1, 1):
        for j in range(8):
            cyl(
                (1.375 + 0.637 * i, 2.479, 0.163 + 0.304 * j), 0.011, 0.007, chrome()
            ).rotation_euler.x = (pi / 2)
    box((1.375, 2.4785, 0.84), (1.35, 0.001, 0.227), "195272", 0.0004)
    # Soft contact falloff in panel space follows the shoulder blades and
    # each heel. It remains visible in the flat-lit draft.
    markers = []
    bs = wall.node_tree.nodes.get("Principled BSDF")
    base = bs.inputs["Base Color"].links[0].from_node
    for size in [(0.396, 0.262, 0.78), (0.18, 0.17, 0.196), (0.18, 0.17, 0.196)]:
        marker = obj()
        marker.scale = size
        markers.append(marker)
        uv = node(wall, "TexCoord")
        uv.object = marker
        dist = node(wall, "VectorMath")
        dist.operation = "LENGTH"
        wire(wall, uv, dist, "Object", 0)
        shade = node(wall, "MixRGB")
        shade.blend_type = "MIX"
        shade.inputs[1].default_value = (0.014, 0.019, 0.026, 1)
        wire(wall, dist, shade, "Value", 0)
        wire(wall, base, shade, 0, 2)
        base = shade
    wire(wall, base, bs, 0, "Base Color")
    w.rotation_euler.x = -OPEN
    bar.rotation_euler.x = 1.43
    b = cast("npc_b")
    woman = cast("npc_woman")

    def step(t, u, n):
        sit = smooth(u, 0.0, 0.294)
        turn = smooth(u, 0.027, 0.43)
        down = smooth(u, 0.376, 0.933)
        settle = sin(pi * smooth(u, 0.871, 1))
        yaw = 91 + 89 * turn
        hip = V(
            (
                1.226 + 0.153 * turn,
                1.216 + 1.363 * smooth(u, 0, 0.397),
                2.684 + 0.007 * sit - 1.797 * down - 0.063 * settle,
            )
        )
        lean = smooth(u, 0.264, 0.48)
        root(b, *hip, yaw, 8 - 11 * lean + 7 * settle)
        rotate(b, "Spine", xyz(0.72 * lean))
        markers[0].location = (hip.x - 0.048, hip.y - 0.106, hip.z + 0.149)

        absolute(b, "Head", xyz(27 - 16 * down, -5, 6 * turn))
        face(b, t, down=16)
        f = V((sin(rad(yaw)), -cos(rad(yaw)), 0))
        side = V((cos(rad(yaw)), sin(rad(yaw)), 0))
        for s, i in sides:
            foot = hip + side * (0.128 * i) + f * (0.669 - 0.55 * down)
            fold = smooth(u, 0.27 + 0.019 * i, 0.462 + 0.012 * i)
            foot.z = mix(2.666, hip.z - 0.787, fold)
            foot.z = mix(foot.z, b.data.bones[s + "Foot"].head_local.z, smooth(u, 0.736, 0.89))
            foot.y = mix(foot.y, 2.5648, fold)
            markers[1 if i == 1 else 2].location = foot + V((-0.027, -0.086, -0.05))
            ankle(b, s, foot, 24 * (1 - fold), pole=(i * 0.121, -1, 0.61))
            # Let go as the shoulders pass the sill. The elbows stay below the hands and
            # the forearms swing down in front, towards the person helping.
            release = smooth(u, 0.432 + 0.014 * i, 0.672 + 0.014 * i)
            goal = hip + side * (0.26 * i) - f * 0.033
            goal.z = 2.575
            goal.y = min(2.448, goal.y)
            rest = hip + side * (0.31 * i) + f * 0.2 + V((0, 0, 0.12))
            goal = loc(goal, rest, release)
            goal += side * (0.1 * i * sin(pi * release)) + f * (0.09 * sin(pi * release))
            drop = smooth(u, 0.4, 0.56)
            hand(
                b,
                s,
                goal,
                hip + side * (0.62 - 0.1 * drop) * i + f * (0.12 - 0.2 * drop) + V((0, 0, 0.56 - 0.5 * drop)),
                loc(f, f * 0.7 + V((0, 0, -0.6)) + side * 0.2 * i, smooth(release, 0.1, 0.7)),
                loc((0, 0, -1), V((0, 0, -0.6)) - side * 0.8 * i, smooth(release, 0.1, 0.7)),
                16,
            )
        root(woman, 1.941 - 0.076 * down, 2.995, 0.881 - 0.076 * settle, -51, 10)
        absolute(woman, "Head", xyz(-41 + 38 * down, 0, -4))
        face(woman, t, down=-9)
        for s, i in sides:
            ankle(woman, s, (1.855 + 0.123 * i, 2.986 - 0.14 * i, 0.077))
            goal = (1.464 + 0.166 * i, 2.716 + 0.023 * (1 - down), 1.664 - 0.58 * down + 0.06 * i)
            hand(
                woman,
                s,
                goal,
                (1.79 + 0.2 * i, 2.93, 1.329 - 0.4 * down),
                (-0.354 - 0.3 * down, -0.61 - 0.2 * down, 0.751 - 0.6 * down),
                (-0.7, -1, -0.2),
                18,
            )
        if u < 0.346:
            cam((3.45, 4.697, 4.24), (1.068, 1.74 + 0.488 * turn, 2.607), 32, -2, 0.001)
        else:
            cam(
                (3.875, 6.307 - 0.332 * down, 2.135 - 0.834 * down),
                (1.331, 2.522, 2.126 - 1.139 * down),
                34 + 16 * down,
                0,
                0.001,
            )

    return step


def lend():
    _, (h, sp) = cabin(empty=True)
    h.rotation_euler.y = 1.554
    sp.rotation_euler.x = 1.49
    box((-5, 0, -0.071), (6, 19, 0.14), mat("304155", 0.18, 0.51, grain=6))
    for y in [-2.24, 2.24]:
        box((-3.2, y, 1.911), (0.115, 0.138, 0.69), led("ff6a25", 1.4), 0.051)
    lamp((-4.12, -1.028, 2.442), 96, "bce0ff", 1.61, (-2.56, 0, 1.126))
    lamp((-2.724, 1.427, 1.5), 51, "ffb576", 0.8, (-2.818, 0, 1.13))
    lamp((-1.876, -0.4, 1.9), 47, "ff963c", 0.87, (-2.818, 0, 1.13))
    woman = cast("npc_woman")
    a = cast("npc_a")

    def step(t, u, n):
        pull = smooth(u, 0.278, 0.88)
        root(woman, -3.05 - 0.172 * pull, 0.424, 0.846 + 0.025 * pull, 61, 12 - 16 * pull)
        absolute(woman, "Head", xyz(11 + 6 * pull, -3, -13))
        face(woman, t, down=8)
        for s, i in sides:
            ankle(woman, s, (-3.111 + 0.185 * i, 0.462 + 0.089 * i, 0.078))
        hand(
            woman,
            "Left",
            (-2.96 - 0.083 * pull, 0.449, 1.738),
            (-2.931, 0.756, 1.32),
            (1, 0, 0.03),
            (0, 0, 1),
            4,
        )
        root(
            a,
            -1.903 - 0.36 * pull,
            -0.159 - 0.049 * pull,
            1.046 - 0.132 * pull,
            -90,
            45 - 23 * pull,
        )
        rotate(a, "Spine", xyz(14, 0, -9))
        absolute(a, "Head", xyz(15, -5, -21))
        face(a, t, look=-12)
        for s, i in sides:
            # Trail the heels behind the pelvis while crossing the sill.
            # He is still being drawn out at the cut: the toes push along behind him.
            slide = 0.31 * smooth(u, 0.33 if i > 0 else 0.55, 0.72 if i > 0 else 0.97)
            ankle(
                a,
                s,
                (
                    -1.514 - slide,
                    -0.172 - 0.163 * i,
                    0.971,
                ),
                47,
                pole=(0.29 * i, -1, -0.12),
            )
        hand(
            a,
            "Left",
            (-2.323, -0.44, 0.777),
            (-2.123, -0.596, 1.129),
            (-1, 0, -0.16),
            (0, 0, -1),
            15,
        )
        join = smooth(u, 0.015, 0.32)
        grip = V((-2.728 - 0.35 * pull, 0.079 - 0.024 * pull, 1.0 + 0.03 * pull))
        hand(
            woman,
            "Right",
            grip + V((-0.118 * (1 - join), 0.017, 0.018)),
            (-3.204, 0.099, 1.022),
            (1, -0.34, 0.21),
            (0, -0.54, -1),
            35,
        )
        hand(
            a,
            "Right",
            grip + V((0.161 * (1 - join), -0.015, -0.017)),
            (-2.36 - 0.33 * pull, 0.12, 0.74),
            (-1, 0.31, 0.08),
            (0, 0.52, 1),
            32,
        )
        cam(
            (-4.881 + 0.32 * u, -1.387 + 0.293 * u, 1.259),
            (-2.664 - 0.262 * pull, 0.058, 1.118),
            37 + 4 * u,
            -2,
            0.001,
        )

    return step


def detour():
    base, (h, sp) = cabin(empty=True)
    fire = light_inside(behind=True)
    cloud, drift = layer((-1.13, 1.08, 1.894), 3.33, 1.32, True, angle=0.04, seed=6)
    m = cast("mike", True)
    # Inside the sealed pane, sky reflections and rivulets sit behind
    # the rubber gasket. The lower sill stays dark behind the captions.
    pane = mat("0a1c34", 0.21, 0.52, light=0.49)
    bs = pane.node_tree.nodes.get("Principled BSDF")
    noise = node(pane, "TexNoise")
    noise.inputs["Scale"].default_value = 3.3
    noise.inputs["Detail"].default_value = 6
    wire(pane, node(pane, "TexCoord"), noise, "Object", "Vector")
    ramp = node(pane, "ValToRGB")
    lo, hi = ramp.color_ramp.elements
    lo.position = 0.36
    hi.position = 0.69
    lo.color = (0.006, 0.015, 0.034, 1)
    hi.color = (0.18, 0.38, 0.63, 1)
    wire(pane, noise, ramp)
    wire(pane, ramp, bs, 0, "Emission Color")
    box((-1.241, -1.485, 2.35), (1.186, 0.997, 0.023), pane, 0.01)
    steel = chrome()
    for i in (-1, 1):
        for dx, dy, w, d in ((0.576 * i, 0, 0.086, 1.09), (0, 0.50 * i, 1.202, 0.063)):
            box((-1.24 + dx, -1.485 + dy, 2.314), (w, d, 0.074), rubber, 0.02)
            box((-1.24 + dx, -1.485 + dy, 2.276), (w * 0.88, d * 0.88, 0.009), steel, 0.004)
    box((-1.727, -1.485, 2.31), (0.162, 1.012, 0.06), seal, 0.018)
    box((-1.066, -1.485, 2.317), (0.154, 0.876, 0.032), mat("cb2418", light=0.59), 0.012)
    for i in (-1, 1):
        polished(box((-0.824, -1.485 + 0.279 * i, 2.30), (0.095, 0.109, 0.081), steel, 0.026))
        polished(
            rod(
                (-0.824, -1.485 + 0.279 * i, 2.28),
                (-0.855, -1.485 + 0.279 * i, 2.20),
                0.023,
                rubber,
            )
        )
    polished(
        box((-0.855, -1.485, 2.20), (0.069, 0.64, 0.06), mat("e52715", 0.24, light=0.34), 0.029)
    )
    label("PULL", (-0.855, -1.485, 2.168), 0.042, led("fffafa", 1.8)).rotation_euler = (
        pi,
        0,
        pi / 2,
    )
    rng = random.Random(17)
    beads = []
    for _ in range(255):
        x = rng.uniform(-1.748, -0.747)
        y = rng.uniform(-1.948, -1.012)
        k = rng.random() ** 3
        r = 0.0013 + 0.0048 * k
        o = ball(
            (x, y, 2.337), (r * (1.16 + 3 * k), r, r * 0.64), mat("497195", 0.16, 0.7, light=1.32)
        )
        o.rotation_euler.z = -0.28
        beads.append((o, x, y, k))
    # Reflected streaks on the wet pane, behind the signs and sill.
    streaks = []
    for j in range(60):
        x = rng.uniform(-1.731, -0.787)
        y = rng.uniform(-1.937, -1.014)
        size = rng.uniform(0.017, 0.072)
        o = rod((x, y, 2.334), (x - size, y - 0.38 * size, 2.334), 0.0018, led("b1d1e7", 0.69))
        streaks.append((o, o.location.copy(), rng.uniform(0.08, 0.24)))
    lamp((-0.96, -1.713, 1.911), 3, "9ce1ff", 0.38, (-0.855, -1.47, 2.22))
    # The old interior has small repeated sill plaques. Suppress the reversed
    # one behind the hero sign in this overhead view only.
    for child in base.children_recursive:
        if child.type == "FONT" and child.data.body == "EMERGENCY EXIT":
            child.hide_render = True
    o = label("EMERGENCY EXIT", (-1.066, -1.485, 2.298), 0.088, led("fffde6", 2))
    o.rotation_euler = (pi, 0, pi / 2)

    def step(t, u, n):
        fire(t)
        drift(t)
        if t < when(12, "get") + 0.15:
            q = sin(pi * smooth(u, 0, 0.29))
            root(m, -1.594 - 0.166 * q, 0.013, 0.847, -90, 9 + 4 * q)
            rotate(m, "Spine", xyz(4, 3, 4 + 9 * q))
            absolute(m, "Head", xyz(8, 0, 17 - 11 * q))
            face(m, t, Focus=0.77, Pain=0.5 * q)
            for s, i in sides:
                ankle(m, s, (-1.452 - 0.159 * i, -0.196 * i, 0.13))
                hand(
                    m,
                    s,
                    (-2.174, -0.294 * i, 1.362 + 0.048 * i),
                    (-1.714, -0.462 * i, 1.072),
                    (0, -0.22 * i, 1),
                    (-1, 0, 0),
                )
            cam((-0.922, -1.34, 1.466), (-1.927, 0.012, 1.224), 31 + 3 * q, 1, 0.002 + 0.005 * q)
        else:
            v = smooth(t, when(12, "get"), when(12, "exit"))
            low_walk(m, t, (-1.226, -0.188 - 1.15 * v, 0.564), 0, 1.11, 0.85 * (1 - v))
            glance = smooth(t, when(12, "smoke"), when(12, "find"))
            absolute(m, "Head", xyz(6 - 42 * glance, -7, 8))
            if t < when(12, "find"):
                cam(
                    (-0.644, -2.018 - 1.09 * v, 0.62),
                    (-1.17, -0.633 - 1.173 * v, 0.699),
                    29,
                    1,
                    0.002,
                )
            else:
                roll = smooth(t, when(12, "find"), when(12, "window") + 0.113)
                for o, x, y, k in beads:
                    drift_x = 0.058 * k * roll
                    o.location.x = x + drift_x
                    o.location.y = y - 0.28 * drift_x
                for o, where, rate in streaks:
                    o.location = where + V((-0.91, -0.38, 0)) * rate * (roll - 0.5)
                    o.hide_render = not (
                        -1.714 < o.location.x < -0.756 and -1.936 < o.location.y < -1.022
                    )
                cam(
                    (-0.241, -1.155, 0.576 + 0.093 * roll),
                    (-1.26 + 0.112 * roll, -1.478, 2.313),
                    30 + 2 * roll,
                    -4,
                    0.001,
                )

    return step


def diagram8(n):
    if n == "load":
        base, _ = cabin(True, vent=True)
        base.location = (1.153, 0, 1.101)
        pivot = obj(None, (-0.618, 0, 2.367))
        box((0.514, 0, 0), (1.028, 0.879, 0.092), led("3eafce", 1.11), 0.025, pivot)
        box((0.966, 0, 0.006), (0.114, 0.91, 0.163), "e3462b", 0.027, pivot)
        rod((0, -0.514, 0), (0, 0.514, 0), 0.082, gold, pivot)
        rod((0, -0.521, 0), (0, -0.515, 0), 0.037, seal, pivot)

        def step(t, u, n):
            pivot.rotation_euler.y = -1.23 * smooth(u, 0.15, 0.75) + 0.025 * sin(u * pi * 4)
            cam((0.021, -6.26, 1.214), (0, 0, 1.105), 34, 0, 0)

        return step
    if n == "laminate":
        environment()
        cover()
        r = cast("mike", True)

        def step(t, u, n):
            q = smooth(t, when(13, "so"), when(13, "open"))
            root(r, -0.399, 1.151, 1.534 + 0.083 * q, 0, 3)
            absolute(r, "Head", xyz(-28 - 7 * q, 0, 13))
            face(r, t, Focus=0.72, down=-17)
            feet(r, -0.399, 1.08)
            hand(
                r, "Right", (-0.604, 0.975, 1.559), (-0.81, 1.034, 1.616), (0, -1, 0), (1, 0, 0), 24
            )
            contact(
                r,
                "Left",
                (-0.076, 0.888, 2.086 + 0.252 * q),
                (-0.21, 0.717, 1.862),
                (0.27, 0, 1),
                (0, -1, 0.12),
                47,
                tip=True,
            )
            cam(
                (0.391, -0.34 + 0.32 * u, 1.425 + 0.072 * u),
                (-0.243, 1.084, 2.023 + 0.136 * q),
                35 + 4 * q,
                0,
                0.001,
            )

        return step

    def flat(t, u, n):
        cam((0, -5, 1), (0, 0, 1), 41, 0, 0)

    return flat
