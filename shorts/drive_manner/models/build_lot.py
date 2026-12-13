"""Four parking bays, café, counter service and the last crème caramel."""

import sys
from itertools import pairwise
from math import cos, sin, tau
from random import Random

import bpy
import stage as S
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from stage import box, empty, lathe, mesh, oval, paint, pipe, ring


def palette():
    for name, h in {
        "Road": "505665",
        "Concrete": "cfc8b7",
        "Marking": "fffbea",
        "Cloud": "f0faff",
        "Cloud shade": "c9d9ee",
        "Curb": "a7a7ac",
        "House": "efd8b5",
        "Brick": "ac5741",
        "Slate": "35485c",
        "Pale blue": "95c5d8",
        "Fern": "598b35",
        "Leaf": "89b93f",
        "Lime": "bed754",
        "Ivy": "255839",
        "Trunk": "76503b",
        "Pink": "ff8f82",
        "Painted wood": "19615c",
        "Canvas": "13776b",
        "Linen": "fff2d5",
        "Walnut": "774329",
        "Oak": "c58852",
        "Panel": "975939",
        "Tile": "f5d8a9",
        "Espresso": "3e2525",
        "Chalk": "284842",
        "Cloth": "e3ecf8",
        "Apron": "144644",
        "Bow": "a02b26",
        "Hair": "3b2227",
        "Hair sheen": "632f26",
        "Staff skin": "ffd1a4",
        "Blush": "ec886f",
        "Ink": "261829",
        "Mouth": "7b242c",
        "White": "fffdf9",
    }.items():
        paint(name, h)
    paint("Cafe glass", "82d1f0", 0.16, 0.16, alpha=0.095)
    paint("Glass rim", "b9ebf6", 0.18, 0.24, alpha=0.55)
    paint("Distant windows", "5a89a0", 0.36, 0.25)
    paint("Brass", "edab42", 0.66, 0.24)
    paint("Lamp light", "ffca77", glow=1.5)
    paint("Ceramic", "fff4e3", 0.03, 0.2, coat=0.4)
    paint("Metal", "e7eefc", 0.88, 0.13)
    paint("Custard", "ffc34e", 0, 0.33, 0.12, coat=0.35)
    paint("Caramel", "9d330b", 0.08, 0.19, 0.08, coat=0.58)
    paint("Cherry", "e90826", 0.08, 0.16, 0.15, coat=0.75)
    paint("Cream swirl", "fffae2", 0.02, 0.34)
    # Fine grain for the tarmac and elongated grain for the wood.
    for key, h, scale in [
        ("Road", "353d49", 92),
        ("Oak", "a36137", 4),
        ("Panel", "6c3729", 5),
    ]:
        m = S.materials[key]
        tree = m.node_tree

        def new(t, x, y, tree=tree):
            no = tree.nodes.new("ShaderNode" + t)
            no.location = (x, y)
            return no

        link = tree.links.new
        co = new("TexCoord", -1160, 0)
        mp = new("VectorMath", -950, 0)
        mp.operation = "MULTIPLY"
        mp.inputs[1].default_value = (1, 1, 1) if key == "Road" else (1, 14, 17)
        link(co.outputs["Object"], mp.inputs[0])
        noise = new("TexNoise", -714, 0)
        link(mp.outputs[0], noise.inputs[0])
        noise.inputs["Scale"].default_value = scale
        ramp = new("ValToRGB", -462, 0)
        link(noise.outputs[0], ramp.inputs[0])
        ramp.color_ramp.elements[0].color = S.color(h)
        ramp.color_ramp.elements[1].color = m.diffuse_color
        link(ramp.outputs[0], tree.nodes.get("Principled BSDF").inputs["Base Color"])


def sign(name, x, y, z, w, lines, fg="#983221", bg="#fff8e2"):
    # Rasterise once and pack. No dependency on Japanese fonts in Blender or Colab.
    im = Image.new("RGB", (1440, 842), bg)
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((22, 22, 1417, 819), 37, outline=fg, width=12)
    for j, line in enumerate(lines):
        size = min(1270 // len(line), 324 if len(lines) == 2 else 510)
        font = ImageFont.truetype(
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", size
        )
        l, t, r, b = font.getbbox(line)
        dr.text(
            (720 - (l + r) / 2, 421 + (j - (len(lines) - 1) / 2) * 359 - (t + b) / 2),
            line,
            font=font,
            fill=fg if j or len(lines) == 1 else "#3c2a24",
        )
    path = S.WORK / (name + ".png")
    im.save(path)
    image = bpy.data.images.load(str(path))
    image.pack()
    mat = paint(name, "ffffff")
    tr = mat.node_tree
    tex = tr.nodes.new("ShaderNodeTexImage")
    tex.image = image
    tex.location = (-655, 100)
    bs = tr.nodes["Principled BSDF"]
    tr.links.new(tex.outputs[0], bs.inputs["Base Color"])
    tr.links.new(tex.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.35
    bs.inputs["Roughness"].default_value = 0.8
    root = S.parent
    node = empty(name + " board", (x, y, z))
    S.parent = node
    h = w * 842 / 1440
    box("Wood frame", (0, 0.022, 0), (w + 0.047, 0.044, h + 0.047), "Walnut", 0.014)
    o = mesh(
        name,
        [
            (-w / 2, -0.003, -h / 2),
            (w / 2, -0.003, -h / 2),
            (w / 2, -0.003, h / 2),
            (-w / 2, -0.003, h / 2),
        ],
        [(0, 1, 2, 3)],
        mat,
    )
    uv = o.data.uv_layers.new()
    for i, p in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = p
    S.parent = root
    return node


def tree(x, y, s, rng):
    pipe(
        "Zelkova",
        [(x, y, 0), (x + 0.082 * s, y, 1.5 * s), (x, y, 3.27 * s)],
        [0.174 * s, 0.125 * s, 0.06 * s],
        "Trunk",
    )
    for i in range(9):
        a = i * 2.4
        ox, oy = x + s * 1.16 * cos(a), y + s * 1.16 * sin(a)
        z = (2.7 + 0.107 * i) * s
        pipe(
            "Branch",
            [
                (x, y, z - 1.34 * s),
                (0.39 * x + 0.61 * ox, 0.47 * y + 0.53 * oy, z - 0.62 * s),
                (ox, oy, z),
            ],
            [0.084 * s, 0.056 * s, 0.019 * s],
            "Trunk",
            7,
        )
        for j in range(3):
            oval(
                "Crown",
                (
                    ox + rng.uniform(-0.38, 0.38) * s,
                    oy + rng.uniform(-0.38, 0.38) * s,
                    z + j * 0.38 * s,
                ),
                (0.89 * s, 0.83 * s, 0.74 * s),
                rng.choice([["Fern", "Ivy"], ["Leaf", "Fern"], ["Leaf", "Lime"]][j]),
                9,
                6,
                (0.29, 0.37, a),
                False,
            )
    oval(
        "Canopy",
        (x, y, 4.32 * s),
        (1.35 * s, 1.4 * s, 1.04 * s),
        "Leaf",
        12,
        7,
        smooth=False,
    )
    # Clusters of sunlit leaves around the silhouette.
    for mat in ["Fern", "Leaf", "Lime"]:
        verts = []
        faces = []
        for i in range(280):
            a = rng.random() * tau
            b = rng.uniform(-0.62, 1.17)
            r = rng.uniform(1.98, 2.39) * s
            pos = Vector(
                (
                    x + r * cos(a) * cos(b),
                    y + r * sin(a) * cos(b),
                    3.61 * s + r * sin(b) * 0.78,
                )
            )
            d = (
                Vector(
                    (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.9, 0.68))
                )
                * 0.15
                * s
            )
            e = Vector((-d.y, d.x, 0.022)) * 0.44
            faces.append(tuple(range(len(verts), len(verts) + 4)))
            verts.extend((pos - d, pos + e, pos + d, pos - e))
        mesh("Leaf spray", verts, faces, mat)


def street():
    rng = Random(86)
    S.layer("Street")
    box("Asphalt", (0, -3, -0.092), (120, 95, 0.18), "Road")
    for x in [-5, -2.5, 0, 2.5, 5]:
        box("Bay line", (x, -0.23, 0.002), (0.092, 5.94, 0.007), "Marking")
    for x in [-3.75, -1.25, 1.25, 3.75]:
        for u in (-0.67, 0.67):
            box("Wheel stop", (x + u, 2.50, 0.069), (0.55, 0.164, 0.142), "Curb", 0.033)
            box("Reflector", (x + u, 2.413, 0.079), (0.21, 0.008, 0.044), "Lamp light")
    for x in (-6.05, 6.05):
        box("Flower bed", (x, 0, 0.156), (1.42, 6, 0.312), "Concrete", 0.063)
        for j in range(15):
            oval(
                "Shrub",
                (x, j * 0.396 - 2.82, 0.558),
                (0.647, 0.36, 0.39),
                rng.choice(["Fern", "Leaf", "Ivy"]),
                10,
                6,
                smooth=False,
            )
            for k in range(3):
                oval(
                    "Azalea",
                    (
                        x + rng.uniform(-0.57, 0.57),
                        j * 0.4 - 2.82,
                        rng.uniform(0.75, 0.94),
                    ),
                    (0.101, 0.092, 0.088),
                    rng.choice(["Pink", "Linen"]),
                    8,
                    5,
                )
        for y in [-1.87, 2.22]:
            tree(x, y, rng.uniform(0.91, 1.18), rng)
    for i in range(22):
        x = (i - 10.5) * 0.94
        box("Walkway", (x, 3.633, 0.06), (0.936, 1.55, 0.12), "Concrete", 0.008)
        box("Kerb", (x, 2.816, 0.056), (0.928, 0.158, 0.112), "Curb", 0.009)
    for i in range(9):
        x = (i - 4) * 3.55
        box("Road dash", (x, -11, 0.005), (1.82, 0.13, 0.007), "Marking")
    for i in range(14):
        side = -1 if i % 2 else 1
        x = side * (11 + 3 * rng.random()) if i < 8 else (i - 10.5) * 5.3
        y = (i // 2) * 6 - 10 if i < 8 else -18
        h = rng.choice([6, 9, 12])
        box(
            "Neighbour",
            (x, y, h / 2),
            (5, 5, h),
            rng.choice(["House", "Concrete", "Pale blue"]),
            0.051,
        )
        for j in range(h // 3):
            for q in [-1.32, 1.32]:
                box(
                    "Bay window",
                    (x + q, y + 2.508, 1.55 + j * 3),
                    (1.91, 0.061, 1.47),
                    "Distant windows",
                )
                box(
                    "Window",
                    (x - side * 2.524, y + q, 1.55 + j * 3),
                    (0.051, 1.86, 1.42),
                    "Distant windows",
                )
            box("Balcony", (x, y, 0.63 + j * 3), (5.52, 5.55, 0.184), "Linen")
        box("Cornice", (x, y, h), (5.23, 5.23, 0.261), "Slate")
    for x in [-8, 1, 9]:
        tree(x, -13.6, 0.95, rng)
        pipe("Pole", [(x, -12.8, 0), (x, -12.8, 6.55)], 0.077, "Slate")
        for z in (5.92, 6.26):
            pipe(
                "Wire",
                [(x - 9, -12.8, z), (x - 4.5, -12.8, z - 0.35), (x, -12.8, z)],
                0.014,
                "Slate",
                5,
            )


def cafe():
    S.layer("Cafe")
    box("Floor", (0, 7.692, 0.056), (12, 6.67, 0.128), "Panel")
    for i in range(24):
        box(
            "Floorboard",
            (i * 0.5 - 5.75, 7.69, 0.12),
            (0.497, 6.58, 0.009),
            "Oak" if i % 3 else "Panel",
        )
    for x in [-5.95, 5.95]:
        box("End wall", (x, 7.7, 1.9), (0.13, 6.61, 3.63), "Tile")
    box("Back wall", (0, 10.923, 1.9), (12, 0.15, 3.63), "Linen")
    box("Ceiling", (0, 7.65, 3.667), (12.43, 6.85, 0.231), "Walnut", 0.046)
    box("Fascia", (0, 4.41, 3.25), (12.24, 0.275, 0.728), "Tile", 0.04)
    for i in range(29):
        x = (i - 14) * 0.411
        c = "Canvas" if i % 4 != 0 else "Linen"
        box("Awning", (x, 3.926, 2.964), (0.412, 1.109, 0.084), c, 0.012, (0.374, 0, 0))
        box("Valance", (x, 3.417, 2.691), (0.413, 0.083, 0.252), c, 0.038)
    posts = [-5.91, -4.385, -2.79, -1.51, 0.224, 2.16, 4.06, 5.91]
    for x in posts:
        box("Mullion", (x, 4.427, 1.54), (0.097, 0.162, 2.84), "Walnut", 0.012)
    for i, (l, r) in enumerate(pairwise(posts)):
        if i == 2:
            continue
        x = (l + r) / 2
        box("Window base", (x, 4.42, 0.29), (r - l, 0.156, 0.34), "Painted wood")
        box("Shop window", (x, 4.412, 1.667), (r - l, 0.012, 2.43), "Cafe glass")
        for z in [0.473, 2.46]:
            box("Window frame", (x, 4.421, z), (r - l, 0.145, 0.068), "Oak", 0.009)
    door = empty("Cafe door", (-2.79, 4.394, 0.132))
    S.parent = door
    for x in [0.071, 1.216]:
        box("Stile", (x, 0, 1.37), (0.112, 0.091, 2.74), "Painted wood", 0.019)
    for z, h in [(0.256, 0.492), (2.652, 0.173)]:
        box("Rail", (0.631, 0, z), (1.19, 0.085, h), "Painted wood", 0.014)
    box("Door glass", (0.633, 0, 1.511), (1.092, 0.016, 2.134), "Cafe glass")
    for side in [-1, 1]:
        pipe(
            "Pull",
            [
                (1.19, 0, 1.15),
                (1.19, side * 0.123, 1.15),
                (1.19, side * 0.123, 0.844),
                (1.19, 0, 0.844),
            ],
            0.028,
            "Brass",
        )
    bell = empty("Door chime", (0.975, -0.087, 2.644))
    S.parent = bell
    pipe("Hanger", [(0, 0, 0), (0, 0, -0.072)], 0.008, "Espresso")
    lathe(
        "Bell",
        (0, 0, -0.08),
        [(-0.124, 0.091), (-0.113, 0.09), (-0.096, 0.073), (-0.024, 0.044), (0, 0.014)],
        "Brass",
    )
    oval("Clapper", (0, 0, -0.219), (0.021, 0.021, 0.026), "Brass")
    S.parent = None
    for x in [-3.58, -0.63]:
        for u in [-0.37, 0.37]:
            pipe(
                "String", [(x, 4.317, 2.443), (x + u, 4.318, 1.819)], 0.009, "Espresso"
            )
    sign("Parking", -3.58, 4.274, 1.52, 1.18, ["駐車は", "１台１枠"])
    sign("Limited", -0.63, 4.274, 1.52, 1.18, ["限定プリン", "あと１個"])
    for i in range(3):
        y = 5.24 + 1.76 * i
        for x in (-4.53, 4.47):
            lathe(
                "Table",
                (x, y, 0.12),
                [
                    (0, 0.29),
                    (0.039, 0.247),
                    (0.086, 0.06),
                    (0.673, 0.057),
                    (0.682, 0.483),
                    (0.747, 0.484),
                ],
                "Walnut",
            )
            for d in [-1, 1]:
                xx = x + d * 0.753
                box(
                    "Seat", (xx, y, 0.592), (0.464, 0.488, 0.118), "Painted wood", 0.055
                )
                box(
                    "Back",
                    (xx + d * 0.199, y, 0.788),
                    (0.075, 0.468, 0.537),
                    "Painted wood",
                    0.037,
                )
                for a in [-1, 1]:
                    pipe(
                        "Leg",
                        [(xx, y + a * 0.19, 0.123), (xx, y + a * 0.19, 0.568)],
                        0.033,
                        "Walnut",
                    )
    # Service counter, case, espresso shelves.
    box("Counter base", (0.37, 7.285, 0.598), (4.97, 0.802, 0.95), "Panel", 0.027)
    for i in range(32):
        box(
            "Fluted oak",
            (-2.01 + 0.153 * i, 6.865, 0.581),
            (0.109, 0.037, 0.827),
            "Oak",
            0.016,
        )
    box("Countertop", (0.37, 7.24, 1.061), (5.13, 1.018, 0.107), "Oak", 0.033)
    box("Foot rail", (0.37, 6.763, 0.272), (4.94, 0.06, 0.059), "Brass", 0.024)
    box(
        "Display base",
        (-0.707, 7.193, 1.155),
        (1.34, 0.611, 0.081),
        "Painted wood",
        0.018,
    )
    for x in [-1.367, -0.047]:
        box("Case side", (x, 7.18, 1.418), (0.008, 0.574, 0.458), "Cafe glass")
        for y in [6.891, 7.469]:
            pipe("Edge", [(x, y, 1.181), (x, y, 1.647)], 0.011, "Brass")
    box("Display glass", (-0.707, 6.893, 1.415), (1.32, 0.007, 0.458), "Cafe glass")
    box("Case lid", (-0.707, 7.179, 1.65), (1.365, 0.62, 0.012), "Cafe glass", 0.006)
    for y in [6.891, 7.469]:
        box("Case rim", (-0.707, y, 1.648), (1.363, 0.024, 0.02), "Brass", 0.008)
    sign("Sold", -0.697, 6.842, 1.41, 0.666, ["完売"], "#fffce9", "#cc1722")
    box("Register", (2.58, 7.321, 1.298), (0.327, 0.28, 0.351), "Espresso", 0.047)
    box("Back counter", (0, 10.394, 0.622), (10.78, 0.867, 1), "Panel")
    rng = Random(205)
    for z in (1.575, 2.099, 2.622):
        box("Shelf", (0, 10.595, z), (9.5, 0.445, 0.077), "Walnut", 0.014)
        for i in range(25):
            x = -4.354 + i * 0.359
            c = rng.choice(["Ceramic", "Canvas", "Panel", "Brick"])
            lathe(
                "Coffee jar",
                (x, 10.541, z + 0.039),
                [(0, 0.095), (0.21, 0.106), (0.261, 0.083)],
                c,
                14,
            )
            lathe(
                "Lid", (x, 10.541, z + 0.297), [(0, 0.09), (0.037, 0.093)], "Brass", 14
            )
    for x in (-4.52, -1.43, 1.27, 4.58):
        pipe("Cable", [(x, 7.4, 3.62), (x, 7.4, 2.597)], 0.014, "Espresso")
        lathe(
            "Pendant",
            (x, 7.4, 2.647),
            [(-0.172, 0.261), (-0.106, 0.226), (0.07, 0.06), (0.136, 0.053)],
            "Painted wood",
        )
        oval("Bulb", (x, 7.4, 2.505), (0.118, 0.118, 0.096), "Lamp light")
    for x in (-2, 2):
        l = bpy.data.lights.new("Warm bounce", "AREA")
        l.energy = 132
        l.shape = "DISK"
        l.size = 3.85
        l.use_shadow = False
        l.color = (1, 0.83, 0.66)
        S.obj("Ceiling light", l, (x, 6.834, 3.389))


def dessert():
    S.layer("Dessert")
    dish = empty("Service", (-0.707, 7.132, 1.196))
    S.parent = dish
    lathe(
        "Porcelain plate",
        (0, 0, 0),
        [
            (0, 0.104),
            (0.008, 0.153),
            (0.029, 0.195),
            (0.033, 0.192),
            (0.014, 0.135),
            (0.013, 0.014),
        ],
        "Ceramic",
        64,
    )
    ring("Gold rim", (0, 0, 0.032), 0.189, 0.0026, "Brass")
    oval("Sauce", (0, 0, 0.016), (0.143, 0.131, 0.005), "Caramel", 52, 8)
    pud = empty("Pudding", (0, 0, 0.018))
    S.parent = pud
    lathe(
        "Flan",
        (0, 0, 0),
        [
            (0, 0.104),
            (0.007, 0.112),
            (0.02, 0.112),
            (0.133, 0.088),
            (0.147, 0.083),
            (0.151, 0.071),
        ],
        "Custard",
        64,
    )
    lathe(
        "Glaze",
        (0, 0, 0),
        [
            (0.136, 0.0885),
            (0.145, 0.086),
            (0.152, 0.081),
            (0.156, 0.064),
            (0.157, 0.005),
        ],
        "Caramel",
        64,
    )
    for a, h in [(-1.87, 0.025), (-0.937, 0.013), (0.235, 0.016)]:
        oval(
            "Drip",
            (0.088 * cos(a), 0.088 * sin(a), 0.141 - h * 0.52),
            (0.007, 0.007, h * 0.68),
            "Caramel",
        )
    pipe(
        "Cream",
        [
            (
                0.039 * (1 - i / 108) * cos(i * 0.158),
                0.039 * (1 - i / 108) * sin(i * 0.158),
                0.17 + i * 0.00063,
            )
            for i in range(98)
        ],
        [0.019 * (1 - (i / 98) ** 6) for i in range(98)],
        "Cream swirl",
        12,
    )
    oval("Morello", (0.005, -0.011, 0.239), (0.034, 0.034, 0.033), "Cherry", 32, 22)
    pipe(
        "Stem",
        [
            (0.004, -0.01, 0.264),
            (0.009, -0.008, 0.294),
            (0.027, -0.009, 0.324),
            (0.041, -0.001, 0.335),
        ],
        [0.0024, 0.002, 0.0017, 0.0009],
        "Ivy",
    )
    oval("Sugar glint", (-0.007, -0.041, 0.25), (0.006, 0.002, 0.004), "White")
    S.parent = dish
    spoon = empty("Spoon", (-0.137, -0.061, 0.036))
    S.parent = spoon
    oval("Bowl", (0, 0, 0), (0.026, 0.043, 0.007), "Metal", 24, 10)
    pipe(
        "Stem",
        [(0, -0.034, 0), (0, -0.108, 0.014), (0, -0.207, 0.023), (0, -0.224, 0.024)],
        [0.006, 0.004, 0.009, 0.006],
        "Metal",
    )
    S.parent = None


def staff():
    S.layer("Service staff")
    root = empty("Clerk", (0.568, 8.082, 0.126))
    S.parent = root
    for s in (-1, 1):
        pipe(
            "Trousers",
            [(s * 0.116, 0, 0.109), (s * 0.096, 0, 0.87)],
            [0.073, 0.101],
            "Slate",
        )
        oval("Oxford", (s * 0.116, -0.041, 0.082), (0.086, 0.149, 0.068), "Espresso")
        pipe(
            "White shirt",
            [
                (s * 0.19, 0, 1.363),
                (s * 0.277, -0.041, 1.107),
                (s * 0.131, -0.242, 1.042),
            ],
            [0.089, 0.071, 0.064],
            "White",
            16,
        )
        oval("Cuff", (s * 0.131, -0.237, 1.05), (0.073, 0.07, 0.07), "Cloth")
        oval("Hand", (s * 0.079, -0.269, 1.046), (0.086, 0.058, 0.054), "Staff skin")
    oval("Shirt", (0, 0, 1.184), (0.262, 0.154, 0.321), "White", 32, 18)
    box("Apron", (0, -0.026, 0.953), (0.444, 0.293, 0.611), "Apron", 0.081)
    for s in (-1, 1):
        pipe(
            "Apron strap",
            [
                (s * 0.141, -0.155, 1.149),
                (s * 0.139, -0.148, 1.331),
                (s * 0.123, -0.077, 1.453),
                (s * 0.122, 0.078, 1.438),
            ],
            0.022,
            "Apron",
        )
        oval("Button", (s * 0.142, -0.173, 1.232), (0.013, 0.006, 0.013), "Brass")
        oval(
            "Bow tie",
            (s * 0.044, -0.137, 1.383),
            (0.049, 0.026, 0.038),
            "Bow",
            16,
            10,
            (0, -0.34 * s, 0),
        )
        mesh(
            "Collar",
            [
                (0, -0.139, 1.401),
                (s * 0.121, -0.084, 1.461),
                (s * 0.095, -0.156, 1.333),
            ],
            [(0, 1, 2)],
            "Cloth",
        )
    oval("Tie knot", (0, -0.158, 1.38), (0.024, 0.018, 0.024), "Bow")
    pipe("Neck", [(0, 0, 1.38), (0, 0, 1.546)], 0.076, "Staff skin")
    head = empty("Clerk head", (0, 0, 1.584))
    S.parent = head
    oval("Face", (0, -0.01, 0.012), (0.128, 0.126, 0.162), "Staff skin", 40, 30)
    oval("Cropped hair", (0, 0.019, 0.078), (0.14, 0.128, 0.138), "Hair", 32, 20)
    for s in [-1, 1]:
        oval("Ear", (s * 0.123, -0.004, -0.011), (0.027, 0.025, 0.04), "Staff skin")
        oval("Sideburn", (s * 0.114, -0.038, 0.061), (0.018, 0.049, 0.07), "Hair")
        oval(
            "Eye",
            (s * 0.05, -0.125, 0.012),
            (0.022, 0.0045, 0.014),
            "White",
            24,
            10,
            (0, 0, s * 0.365),
        )
        oval("Iris", (s * 0.049, -0.131, 0.014), (0.01, 0.004, 0.012), "Ink")
        oval(
            "Catchlight",
            (s * 0.049 - 0.003, -0.135, 0.017),
            (0.003, 0.0018, 0.003),
            "White",
        )
        pipe(
            "Upper lash",
            [
                (s * x, y, z)
                for x, y, z in [
                    (0.029, -0.135, 0.017),
                    (0.046, -0.133, 0.028),
                    (0.061, -0.126, 0.028),
                    (0.073, -0.118, 0.019),
                ]
            ],
            0.0026,
            "Ink",
        )
        pipe(
            "Brow",
            [
                (s * x, y, z)
                for x, y, z in [
                    (0.029, -0.131, 0.051),
                    (0.053, -0.122, 0.057),
                    (0.078, -0.108, 0.05),
                ]
            ],
            [0.003, 0.005, 0.002],
            "Hair",
        )
        ring(
            "Glasses",
            (s * 0.053, -0.137, 0.011),
            0.039,
            0.0023,
            "Espresso",
            (0.22 * s, -1, 0),
        )
        pipe(
            "Temple",
            [(s * 0.091, -0.128, 0.014), (s * 0.132, -0.007, 0.026)],
            0.0023,
            "Espresso",
        )
    pipe(
        "Bridge",
        [(-0.014, -0.144, 0.011), (0, -0.148, 0.016), (0.014, -0.144, 0.011)],
        0.0022,
        "Espresso",
    )
    oval("Nose", (0, -0.136, -0.017), (0.012, 0.008, 0.011), "Staff skin")
    pipe(
        "Smile",
        [
            (-0.029, -0.123, -0.043),
            (-0.014, -0.125, -0.049),
            (0, -0.126, -0.05),
            (0.015, -0.125, -0.049),
            (0.029, -0.123, -0.043),
        ],
        0.002,
        "Mouth",
    )
    oval("Clerk voice", (0, -0.126, -0.051), (0.021, 0.002, 0.012), "Mouth")
    for i in range(9):
        x = -0.116 + i * 0.028
        oval(
            "Fringe",
            (x, -0.085 + 4 * x * x, 0.126 + abs(x - 0.06) * 0.112),
            (0.042, 0.042, 0.077 - abs(x - 0.048) * 0.087),
            "Hair" if i % 3 else "Hair sheen",
            16,
            10,
            (0.08, 0.71 if i < 7 else -0.42, 0),
        )
    S.parent = None


def build():
    sc = S.init()
    palette()
    street()
    cafe()
    dessert()
    staff()
    S.layer("Daylight")
    S.daylight()
    S.layer("Studio")
    S.camera((-3.6, -12.8, 4.47), (0, 4, 1.61), 41)
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    bpy.data.objects["Sold board"].location.z = -4
    S.save(S.HERE / "cafe_lot.blend")
    if "--proof" in sys.argv:
        sc.eevee.taa_render_samples = 4
        sc.render.resolution_percentage = 62
        for key, loc, target, lens in [
            ("Lot", None, None, 0),
            ("Sign", (-2.15, 1.01, 1.611), (-2.15, 4.32, 1.511), 25),
            ("Desk", (-0.513, 4.794, 1.917), (0, 7.716, 1.432), 51),
            ("Sweet", (-0.881, 6.224, 1.715), (-0.707, 7.132, 1.342), 78),
        ]:
            if loc:
                S.camera(loc, target, lens)
            sc.render.filepath = str(S.WORK / (key + ".png"))
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
