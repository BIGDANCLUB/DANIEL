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
