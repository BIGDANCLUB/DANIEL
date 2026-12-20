"""なろう系もしも　教室。正面の窓は +Y 側。原点付近は人物用に空ける。"""

import random
from math import cos, pi, sin

if __package__:
    from .chars import box, linear, link, material, mesh, puff
else:
    from chars import box, linear, link, material, mesh, puff


def _daylight(color, power):
    m = material(color).copy()
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Emission Color"].default_value = (*linear(color), 1)
    bs.inputs["Emission Strength"].default_value = power
    return m


def _desk(room, x, y, angle):
    desk = link("desk and chair", room, (x, y, 0))
    desk.rotation_euler.z = angle

    def part(name, mat, pos, dims, r=0.012):
        box(desk, name, mat, pos, dims, r)

    steel = "777877"
    part("oak", "d49961", (0, 0, 1.395), (1.39, 0.899, 0.103), 0.048)
    part("shelf", "9b8b7e", (0, 0, 1.24), (1.211, 0.731, 0.225), 0.033)
    part("opening", "57443d", (0, 0.365, 1.238), (1.088, 0.025, 0.148))
    part("seat", "cd8d54", (0, 0.89, 0.839), (0.875, 0.82, 0.091), 0.04)
    part("back", "d19659", (0, 1.254, 1.757), (0.911, 0.104, 0.447), 0.046)
    for sg in (-1, 1):
        for sy in (-1, 1):
            part("leg", steel, (0.54 * sg, 0.301 * sy, 0.606), (0.082, 0.082, 1.201))
            part(
                "chair leg",
                steel,
                (0.359 * sg, 0.89 + sy * 0.301, 0.409),
                (0.069, 0.069, 0.811),
            )
        part("rail", steel, (0.363 * sg, 1.18, 1.391), (0.069, 0.076, 1.15))
        part("foot", steel, (0.54 * sg, 0, 0.057), (0.119, 0.866, 0.101))
        puff(desk, "bolt", "9a8973", (0.365 * sg, 1.201, 1.764), (0.046, 0.031, 0.046))


def _drape(room, x):
    verts = []
    faces = []
    for i in range(31):
        f = i / 30
        width = 0.63 - 0.424 * sin(pi * f) ** 8 if f < 0.5 else 0.63 - 0.424 * sin(pi * f) ** 5
        for j in range(49):
            t = j / 48
            verts.append(
                (
                    x + (t - 0.5) * width * 1.63 + 0.066 * sin(f * 5),
                    5.64 + (0.038 + 0.069 * width) * cos(8 * pi * t),
                    1.37 + 3.89 * f + 0.041 * cos(8 * pi * t) * (1 - f),
                )
            )
            if i and j:
                k = len(verts) - 1
                faces.append((k - 50, k - 49, k, k - 1))
    mesh("linen", room, (0, 0, 0), "7daba8", verts, faces, True)
    box(
        room,
        "tieback",
        "c8b08c",
        (x + 0.038, 5.635, 3.29),
        (0.421, 0.212, 0.109),
        0.044,
    )


def build_classroom():
    """教室一式を生成。返す Empty で配置する。照明・カメラは撮影側で設定。"""
    room = link("classroom", None, (0, 0, 0))
    rng = random.Random(138)

    def part(name, c, pos, dims, r=0):
        return box(room, name, c, pos, dims, r)

    part("underfloor", "664034", (0, 0.5, -0.096), (24, 16, 0.115))
    for j in range(33):
        for i in range(-4, 4):
            c = rng.choice(["aa6946", "bb8059", "aa724d", "975939", "ac704b", "b8794e"])
            part(
                "plank",
                c,
                ((i + j % 3 / 3) * 2.7, j * 0.341 - 5.05, -0.026),
                (2.69, 0.335, 0.052),
                0.005,
            )
    wall = "e4d5bc"
    part("wainscot", wall, (0, 6, 0.665), (21, 0.2, 1.33))
    part("baseboard", "785041", (0, 5.86, 0.111), (21, 0.109, 0.222))
    part("lintel", wall, (0, 6, 5.72), (21, 0.24, 1.37))
    part("sill", "ba885b", (-2.9, 5.88, 1.302), (13.44, 0.511, 0.112), 0.014)
    for i in range(-4, 2):
        x = i * 2.1 - 0.6
        part("mullion", "eee0cb", (x, 6, 3.202), (0.137, 0.217, 3.813))
        part("rail", "e8d6bd", (x + 1.05, 6, 3.93), (2.1, 0.202, 0.096))
        part("window latch", "9a846d", (x, 5.888, 2.551), (0.058, 0.092, 0.237), 0.017)
        if i % 2:
            part("pillar", wall, (x, 5.926, 3.161), (0.321, 0.347, 3.91))
            _drape(room, x - 0.154)
    part("board wall", wall, (6.68, 6, 3.19), (6.39, 0.3, 4.05))
    part("frame", "9a6e4d", (6.16, 5.781, 3.173), (4.877, 0.207, 2.825), 0.05)
    part("chalkboard", "365956", (6.16, 5.661, 3.173), (4.666, 0.081, 2.619))
    part("tray", "b59374", (6.16, 5.479, 1.837), (4.858, 0.389, 0.065))
    for i, c in enumerate(["f5eee0", "e6b3a3", "fff4ac"]):
        part("chalk", c, (4.05 + 0.231 * i, 5.4, 1.902), (0.17, 0.041, 0.054), 0.014)
    for k in range(6):
        x = 1.562 + 0.696 * k
        part("locker", "89847f", (x, 5.312, 1.024), (0.698, 0.812, 2.048), 0.021)
        part("door", "c2beb4", (x, 4.883, 1.06), (0.661, 0.055, 1.921), 0.016)
        part("handle", "665c51", (x + 0.213, 4.842, 1.107), (0.069, 0.057, 0.22), 0.014)
        part("name card", "efe6cf", (x, 4.843, 1.862), (0.235, 0.029, 0.082))
        for j in range(3):
            part("vent", "786e62", (x, 4.846, 1.594 + 0.062 * j), (0.277, 0.021, 0.023))
    for x in (-6.1, -4.112, -2.11, 0.36, 2.411, 4.527, 6.589):
        for y in (1.674, 3.866):
            if y > 3 and x > 1:
                continue
            _desk(room, x, y + rng.uniform(-0.111, 0.111), rng.uniform(-0.122, 0.122))
    sky = part("sky", _daylight("acd5ec", 1.684), (0, 22, 6), (64, 0.1, 35))
    sky.visible_shadow = False
    tree = sky.active_material.node_tree
    tex = tree.nodes.new("ShaderNodeTexCoord")
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    for e, z, color in zip(ramp.color_ramp.elements, (0.378, 0.537), ("ffe6c9", "78b7d0")):
        e.position = z
        e.color = (*linear(color), 1)
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs[1].default_value = 1.57
    tree.links.new(tex.outputs["Generated"], split.inputs[0])
    tree.links.new(split.outputs["Z"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], emission.inputs[0])
    tree.links.new(emission.outputs[0], tree.nodes["Material Output"].inputs[0])
    for i in range(-11, 10):
        x = i * 1.83
        z = rng.uniform(0.85, 2.902)
        part(
            "town",
            _daylight(rng.choice(["c8c7be", "dbd7ce", "c1cacf"]), 1.04),
            (x, 15, z - 2),
            (1.81, 2, 4),
        )
        for j in range(4):
            part(
                "glass",
                "879ea3",
                (x + 0.411 * (j - 1.5), 13.988, z - 0.389),
                (0.24, 0.02, 0.383),
            )
    foliage = [_daylight(c, 0.693) for c in ("788963", "8ca67a", "aab973", "b8bd7b", "73927e")]
    for i in range(12):
        x = rng.uniform(-11, 5)
        for j in range(8):
            puff(
                room,
                "leaves",
                rng.choice(foliage),
                (x + rng.uniform(-1, 1), rng.uniform(8, 12), rng.uniform(0.28, 1.841)),
                (1.411, 1.28, 1.359),
                1,
            )
    return room


def bedroom():
    room = link("bedroom", None, (0, 0, 0))
    box(room, "wall", "645d83", (0, 3, 3), (14, 0.1, 7))
    box(room, "window", "353763", (-2.2, 2.8, 3.45), (3.9, 0.2, 3.5))
    box(room, "midnight", _daylight("2d408e", 0.63), (-2.2, 2.68, 3.45), (3.7, 0.04, 3.3))
    rand = random.Random(7)
    for i in range(12):
        x = -3.92 + i * 0.31
        h = rand.uniform(0.35, 1.48)
        box(room, "building", "252742", (x, 2.55, 1.8 + h / 2), (0.32, 0.08, h))
        for j in range(int(h / 0.17)):
            if rand.random() < 0.47:
                box(
                    room,
                    "window",
                    _daylight("ffd493", 1.2),
                    (x, 2.5, 1.9 + j * 0.17),
                    (0.12, 0.02, 0.063),
                )
    for x in (-3.92, -2.1, -0.57):
        box(room, "sash", "36365a", (x, 2.42, 3.45), (0.083, 0.15, 3.46))
    for i in range(7):
        puff(room, "curtain", "7375a1", (-0.62 + 0.17 * i, 2.17, 3.3), (0.32, 0.32, 4.8), 0.24)
    box(room, "bookcase", "784e67", (2.24, 2.3, 2.76), (2.95, 0.41, 3.17))
    for z in (1.62, 2.45, 3.28):
        box(room, "shelf", "ad765f", (2.2, 1.93, z), (2.91, 0.54, 0.09))
        for i in range(13):
            h = rand.uniform(0.41, 0.72)
            box(
                room,
                "book",
                rand.choice(["736990", "d79069", "698b9e", "efc495"]),
                (1 + 0.19 * i, 1.95, z + 0.04 + h / 2),
                (0.17, 0.32, h),
            )
    box(room, "headboard", "94645e", (0, 0.98, 1.53), (3.74, 0.2, 1.8), 0.09)
    puff(room, "pillow", "cfdbff", (0, 0.58, 1.81), (3.38, 0.72, 1.26), 0.47)


def phone(actor):
    for child in actor.children:
        if child.name.split(".")[0] in {
            "tie",
            "knot",
            "shirt",
            "lapel",
            "brass",
            "pocket",
            "collar",
        }:
            child.hide_render = True
    puff(actor, "hood", "506287", (0, 0.024, 2.076), (1, 0.71, 0.31))
    puff(actor, "quilt", "8594ce", (0, -0.9, 1.15), (3.62, 3.32, 0.77), 0.43)
    puff(actor, "fold", "b6c5dd", (0, -0.48, 1.37), (3.65, 0.68, 0.43), 0.46)
    # Along the raised arm, the local -Z axis points towards the camera.
    grip = link("phone", actor["arm.L"], (-0.117, 0.145, -0.925))
    grip.rotation_euler.x = 1.48
    box(grip, "case", "69789d", (0, 0, 0), (0.337, 0.063, 0.661), 0.029)
    box(grip, "display", _daylight("b2ddff", 2), (0, 0.033, 0), (0.309, 0.008, 0.627))
    box(grip, "camera module", "292944", (-0.079, -0.037, 0.231), (0.116, 0.028, 0.145), 0.013)
    for z in (0.204, 0.261):
        puff(grip, "lens", "53618a", (-0.079, -0.056, z), (0.042, 0.02, 0.042))


def kitchen(reverse=False):
    room = link("kitchen", None, (0, 0, 0))
    box(room, "wall", "fff0de", (0, 3.5, 3), (18, 0.15, 7))
    wood = "bb8157"
    mint = "7cb7a8"
    if reverse:
        box(room, "doorway", wood, (1.3, 3.28, 2.22), (2.81, 0.24, 4.44))
        box(room, "hall", "d19d7e", (1.3, 3.12, 2.15), (2.59, 0.14, 4.28))
        for i in range(3):
            box(room, "frame", wood, (-2.64 + i * 0.83, 3.31, 3.46 - i * 0.34), (0.72, 0.1, 0.96))
            box(
                room,
                "print",
                ("feb984", "a1d4d3", "eb9186")[i],
                (-2.64 + i * 0.83, 3.24, 3.46 - i * 0.34),
                (0.59, 0.07, 0.83),
            )
        return room
    for i in range(-12, 13):
        for j in range(5):
            box(
                room,
                "backsplash",
                "b6dcd2",
                (i * 0.49, 3.31, 1.71 + j * 0.38),
                (0.481, 0.07, 0.373),
            )
    for i in range(-5, 6):
        x = i * 1.17
        for z in (1, 4.58):
            if z > 4 and -3.6 < x < 0.1:
                continue
            box(room, "cabinet", wood, (x, 2.83, z), (1.17, 0.87, 1.69))
            box(room, "panel", "fff1d3" if z > 4 else mint, (x, 2.37, z), (1.14, 0.1, 1.62), 0.028)
            box(room, "handle", "9c6946", (x, 2.28, 4 if z > 4 else 1.51), (0.43, 0.11, 0.069))
    box(room, "worktop", "e9ba86", (0, 2.33, 1.86), (14, 1.96, 0.17), 0.05)
    box(room, "window frame", wood, (-2.05, 3.11, 3.99), (4.38, 0.21, 3.36))
    box(room, "sunlight", _daylight("fff6d6", 2), (-2.05, 2.98, 4), (4.16, 0.05, 3.17))
    for x in (-3.36, -1.98, -0.6):
        box(room, "mullion", "fff7e2", (x, 2.89, 4), (0.077, 0.14, 3.23))
    box(room, "crossbar", "fff7e2", (-2.05, 2.87, 3.68), (4.18, 0.13, 0.09))
    for i in range(4):
        x = 1.52 + 0.49 * i
        h = 0.48 + i % 2 * 0.15
        puff(
            room,
            "canister",
            ("f3ede2", "ffcc86")[i % 2],
            (x, 2.14, 1.94 + h / 2),
            (0.39, 0.41, h),
            0.3,
        )
        puff(room, "lid", wood, (x, 2.14, 1.94 + h), (0.41, 0.45, 0.108), 0.35)
    puff(room, "pot", "db6151", (-1.59, 1.87, 2.22), (1.18, 0.98, 0.56), 0.34)
    puff(room, "lid", "f28163", (-1.59, 1.87, 2.531), (1.22, 1.09, 0.16))
    puff(room, "knob", "583b3d", (-1.59, 1.87, 2.67), (0.21, 0.18, 0.16))
    for sg in (-1, 1):
        box(room, "handle", "563f44", (-1.59 + sg * 0.68, 1.87, 2.33), (0.32, 0.22, 0.113))
    for x in (-3.25, 4):
        puff(room, "planter", "eb9373", (x, 1.99, 2.23), (0.67, 0.61, 0.58), 0.5)
        for i in range(-3, 4):
            puff(
                room,
                "leaf",
                "69a978" if i % 2 else "9abc5d",
                (x + i * 0.123, 1.94, 2.76 - abs(i) * 0.048),
                (0.23, 0.31, 0.71),
                tilt=i * 21,
            )
    return room


def mother():
    root = link("mother", None, (0, 0, 0))
    hair, skin, apron = "493036", "ffdcc4", "dc7967"
    joint = link("neck", root, (0, 0, 2.43))
    root["head"] = joint
    puff(joint, "neck", skin, (0, 0, 0.023), (0.35, 0.37, 0.55))
    puff(joint, "head", skin, (0, -0.034, 0.68), (1.14, 1.18, 1.27))
    puff(joint, "hair", hair, (0, 0.062, 0.773), (1.29, 1.29, 1.32))
    puff(joint, "band", "efb776", (0, 0.55, 1.08), (0.71, 0.43, 0.3))
    puff(joint, "bun", hair, (0, 0.61, 1.238), (0.83, 0.7, 0.74))
    for i in range(-3, 4):
        puff(
            joint,
            "gathered lock",
            "50353b",
            (i * 0.141, 0.414, 0.726),
            (0.247, 0.39, 0.94),
            tilt=-i * 8,
        )
    puff(root, "blouse", "fff2db", (0, 0, 1.83), (1.07, 0.664, 1.19), 0.56)
    puff(root, "apron", apron, (0, 0, 0.88), (1.29, 0.91, 1.58), 0.53)
    puff(root, "sash", "ffac8c", (0, 0, 1.58), (1.16, 0.83, 0.226), 0.47)
    for sg, side in ((-1, "R"), (1, "L")):
        box(root, "strap", apron, (0.115 * sg, 0.365, 2.01), (0.134, 0.058, 0.944), 0.023, sg * 25)
        puff(root, "bow", apron, (sg * 0.148, 0.467, 1.59), (0.348, 0.19, 0.237), 0.6, sg * -13)
        box(root, "ribbon", apron, (sg * 0.104, 0.454, 1.35), (0.127, 0.073, 0.49), 0.018, -sg * 17)
        arm = link("arm", root, (sg * 0.49, 0, 2.158))
        root["arm." + side] = arm
        puff(arm, "sleeve", "fff2db", (0, 0, -0.29), (0.394, 0.39, 0.937), 0.59)
        puff(arm, "hand", skin, (0, 0, -0.802), (0.24, 0.26, 0.31))
    puff(root, "knot", "ff9977", (0, 0.529, 1.589), (0.23, 0.17, 0.191))
    return root


def street():
    road = link("朝の通学路", None, (0, 0, 0))

    def part(name, c, pos, dims, r=0.015):
        return box(road, name, c, pos, dims, r)

    part("asphalt", "969596", (0, 0, -0.085), (42, 40, 0.15))
    part("stripe", "fff6db", (0, 1.68, 0.002), (42, 0.15, 0.008))
    for i in range(-4, 5):
        x = i * 5.4
        part("curb", "d1c9b9", (x, 2.56, 0.07), (5.37, 1.2, 0.15))
        part("house", ["ebcbb1", "fff1d7", "bacdd1"][i % 3], (x, 7, 3), (5, 4, 6))
        for z in (3.63, 6.12):
            part("eaves", "495867", (x, 6.8, z), (5.28, 4.6, 0.27))
            for dx in (-1.45, 0.94):
                part("sash", "fffbec", (x + dx, 4.92, z - 1.32), (1.62, 0.16, 1.56))
                for k in (-0.37, 0.37):
                    part(
                        "glass",
                        "83b3c5",
                        (x + dx + k, 4.81, z - 1.32),
                        (0.684, 0.08, 1.35),
                    )
        part("wall", "ddcfb7", (x + 1.7, 3.23, 1.13), (3.34, 0.32, 2))
        part("cap", "9d9083", (x + 1.7, 3.21, 2.16), (3.45, 0.49, 0.114))
        for j in range(11):
            part(
                "gate", "7a5350", (x - 1.96 + j * 0.19, 3.29, 1.02), (0.156, 0.16, 1.86)
            )
        for dx in (-2.04, 0.04):
            part("post", "e2d7c6", (x + dx, 3.17, 1.31), (0.34, 0.5, 2.5))
        part("mail", "496974", (x + 0.61, 3, 1.53), (0.67, 0.16, 0.27))
        part("trunk", "886343", (x + 2.45, 3.85, 2), (0.3, 0.31, 4))
        for j in range(9):
            puff(
                road,
                "canopy",
                ["76a25a", "adc95e", "578b58"][j % 3],
                (
                    x + 2.45 + sin(j * 4) * 0.88,
                    3.75 + 0.45 * cos(j * 3),
                    3.55 + 0.84 * cos(j * 4),
                ),
                (1.62, 1.49, 1.64),
                1,
            )
        for j in range(6):
            puff(
                road,
                "hedge",
                ["7caa56", "93be65"][j % 2],
                (x + 0.56 + 0.49 * j, 3.54, 2.28),
                (0.93, 0.86, 0.86),
            )
    for x in (-4, 4.56):
        part("utility pole", "817e7a", (x, 2.46, 4), (0.29, 0.29, 8))
        part("warning", "e1aa47", (x, 2.46, 1.27), (0.311, 0.311, 0.69))
        for z in (1.04, 1.42):
            part("band", "3d3942", (x, 2.46, z), (0.32, 0.32, 0.133))
        part("crossarm", "595459", (x, 2.46, 6.61), (1.29, 0.255, 0.152))
    for j in range(3):
        part("wire", "4d4850", (0, 2.5, 6.7 + 0.34 * j), (40, 0.047, 0.04))
    return road


def kiosk():
    hall = link("昼の購買", None, (0, 0, 0))

    def part(name, c, pos, dims):
        box(hall, name, c, pos, dims, 0.02)

    part("floor", "cca17c", (0, 0, 0), (26, 25, 0.08))
    part("tiles", "efdebb", (0, 4, 3), (26, 0.2, 8))
    for z in (0.88, 2.36, 3.85):
        part("shelf", "966346", (0, 3.21, z), (8, 0.94, 0.102))
        for j in range(13):
            part(
                "tin",
                ["ce7458", "6d978f", "edcb81"][j % 3],
                (0.56 * (j - 6), 3.23, z + 0.41),
                (0.43, 0.4, 0.7),
            )
    for sg in (-1, 1):
        x = sg * 3.26
        part("wall", "ffedce", (x + sg * 4, -0.72, 3), (8, 0.32, 8))
        part("panel", "84ada5", (x + sg * 4, -0.91, 0.73), (8, 0.28, 1.6))
        part("frame", "864e36", (x, -0.88, 2.98), (0.25, 0.39, 6))
        part("notice", "fffcde", (x + sg * 0.86, -0.92, 3.03), (1.05, 0.08, 1.39))
        part("print", "ce6f53", (x + sg * 0.86, -0.98, 3.46), (0.88, 0.05, 0.24))
    for i in range(-5, 6):
        part(
            "awning",
            "e2694d" if i % 2 else "fff0cc",
            (0.584 * i, -1.1, 5.26),
            (0.584, 0.48, 0.87),
        )
    return hall
