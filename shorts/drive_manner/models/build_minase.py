"""Rebuild Minase with bpy 5.3. Run with python3, from any working directory.
Profile coordinates follow the original skeleton at 1226 units per 1.65 m.
Depth is positive behind her. Vertical coordinates increase towards the soles.
"""

import argparse
import sys
from math import copysign, cos, exp, pi, radians, sin, sqrt
from pathlib import Path

import bpy  # isort: skip
import bmesh  # isort: skip
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "minase3d"
WORK = ART / ".work" / "minase_v3"
REFERENCE = HERE.parents[1] / "mamoru/ref/anime/turnaround.webp"
UNIT = 1.65 / (1238 - 12)
TAU = 2 * pi
scene = None
groups = {}
mats = {}
bindings = {}
pose_sides = [(1, ".L"), (-1, ".R")]


def xyz(p):
    x, y, h = p
    return x * UNIT, y * UNIT, (1238 - h) * UNIT


def init():
    global scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.view_settings.view_transform = "Standard"
    scene.render.engine = "BLENDER_EEVEE"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.34, 0.34, 0.34)
    scene.render.film_transparent = True
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_x = scene.render.resolution_y = 1080
    for name in [
        "Face",
        "Hair",
        "Knit and belt",
        "Arms",
        "Skirt",
        "Boots and legs",
        "Hands",
        "Jewelry",
        "Rig",
        "Guides",
        "Studio",
    ]:
        groups[name] = col = bpy.data.collections.new(name)
        scene.collection.children.link(col)


def color(s):
    def lin(n):
        x = int(n, 16) / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return tuple(lin(s[i : i + 2]) for i in [0, 2, 4]) + (1,)


def paint(name, light, mid=None, dark=None, edge=None):
    m = mats[name] = bpy.data.materials.new(name)
    m.diffuse_color = color(light)
    tree = m.node_tree
    tree.nodes.clear()

    def node(typ, x, y, label=""):
        n = tree.nodes.new("ShaderNode" + typ)
        n.location = (x, y)
        if label:
            n.label = n.name = label
        return n

    link = tree.links.new
    out = node("OutputMaterial", 710, 0)
    emit = node("Emission", 500, 0)
    link(emit.outputs[0], out.inputs[0])
    if mid is None:
        emit.inputs[0].default_value = color(light)
        return
    # EEVEE gets light and shadow bands from the scene. For CPU proofs use
    # the same palette with a world-space key (no ShaderToRGB in Cycles).
    diffuse = node("BsdfDiffuse", -950, 190)
    diffuse.inputs[0].default_value = (1, 1, 1, 1)
    toon = node("ShaderToRGB", -700, 190, "EEVEE light")
    link(diffuse.outputs[0], toon.inputs[0])
    geo = node("NewGeometry", -960, -90)
    dot = node("VectorMath", -700, -90, "CPU light")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (-0.38, -0.68, 0.625)
    link(geo.outputs["Normal"], dot.inputs[0])
    ramp = node("ValToRGB", -400, 160, "Ink and cel")
    link(toon.outputs[0], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.interpolation = "LINEAR"
    cr.elements[0].color = color(dark)
    cr.elements[1].color = color(light)
    # A softer transition on the knit keeps the ribs legible in shadow.
    stops = (0.025, 0.24, 0.31, 0.62) if name == "Garnet" else (0.09, 0.15, 0.42, 0.51)
    for pos, c in zip(stops, (dark, mid, mid, light)):
        cr.elements.new(pos).color = color(c)
    if edge:
        facing = node("LayerWeight", -420, -245)
        fac = node("Math", -155, -190)
        fac.operation = "POWER"
        fac.inputs[1].default_value = 5
        link(facing.outputs["Facing"], fac.inputs[0])
        mix = node("MixRGB", 160, 0)
        link(fac.outputs[0], mix.inputs[0])
        link(ramp.outputs[0], mix.inputs[1])
        mix.inputs[2].default_value = color(edge)
        link(mix.outputs[0], emit.inputs[0])
    else:
        link(ramp.outputs[0], emit.inputs[0])


def palette():
    for row in [
        ("Porcelain", "ffe4d6", "ffdfcf", "f7c7b6", "9d6457"),
        ("Ear", "f5c5b2", "e9a993", "ce8977"),
        ("Garnet", "b93843", "ab2e39", "942330", "521527"),
        ("Rib", "932332", "832132", "671825"),
        ("Navy", "313958", "222947", "151b34", "171329"),
        ("Onyx", "252532", "171724", "11101c", "090914"),
        ("Keeper", "343444", "292936", "1e1d2b"),
        ("Pleats", "343951", "2b3049", "202339", "141526"),
        ("Leather", "67493e", "52392f", "382623", "20171a"),
        ("Sole", "3b2927", "312221", "211a1b"),
        ("Jet", "38373e", "2a292f", "222128", "131219"),
        ("Raven", "323139", "28272e", "1e1d23", "121118"),
        ("Silk", "414047", "302f37", "27262d", "17151d"),
        ("Gold", "ffdf96", "deaa59", "9b612e"),
        ("Sapphire", "53bbf3", "2863a1", "173366"),
        ("Ink", "231d26"),
        ("Hairline", "16141c"),
        ("Lustre", "56535e"),
        ("Lip", "894e4b"),
        ("Blush", "ffb8a8"),
        ("Inside pleat", "23283e", "202339", "1b1e30"),
        ("Hem", "191a2e"),
        ("Shine", "fffdf6"),
        ("Sky", "99e5ff"),
    ]:
        paint(*row)


section = "Face"
binding = "Head"


def mesh(name, v, f, mat, closed=True, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata([xyz(p) for p in v], [], f)
    if closed:
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
    data.update()
    data.materials.append(mats[mat])
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(f))
    obj = bpy.data.objects.new(name, data)
    groups[section].objects.link(obj)
    bindings[obj] = binding
    return obj


def rows(name, grid, mat, wrap=True, caps=True, smooth=True):
    n = len(grid[0])
    v = [p for row in grid for p in row]
    f = []
    for j in range(len(grid) - 1):
        for i in range(n if wrap else n - 1):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append((a, a + n, b + n, b))
    if caps and wrap:
        f.extend([tuple(range(n)), tuple(range(len(v) - 1, len(v) - n - 1, -1))])
    return mesh(name, v, f, mat, caps and wrap, smooth)


def spline(points, k=3):
    a = np.array(points, dtype=float)
    if k == 1:
        return a
    # Hermite, with endpoint tangents. All cross sections share stations.
    vel = np.gradient(a, axis=0)
    ret = []
    for i in range(len(a) - 1):
        for t in np.arange(k) / k:
            ret.append(
                (1 - t) ** 2 * ((1 + 2 * t) * a[i] + t * vel[i])
                + t * t * ((3 - 2 * t) * a[i + 1] - (1 - t) * vel[i + 1])
            )
    return np.array(ret + [a[-1]])


def signpow(x, k):
    return copysign(abs(x) ** k, x)


def loft(name, profile, mat, n=24, k=2, ex=1, warp=None):
    grid = []
    for h, w, d, y, x in spline([(*p, *([0] * (5 - len(p)))) for p in profile], k):
        ring = []
        for i in range(n):
            t = TAU * i / n
            a, b = x + w * signpow(sin(t), ex), y - d * signpow(cos(t), ex)
            ring.append((a, b, h) if warp is None else warp(a, b, h, t))
        grid.append(ring)
    return rows(name, grid, mat)


def orb(name, p, r, mat, n=12, m=8):
    a, b, h = p
    x, y, z = r
    return loft(
        name,
        [(h - z * cos(t), x * sin(t), y * sin(t), b, a) for t in np.linspace(0.025, pi - 0.025, m + 1)],
        mat,
        n,
        1,
    )


def tube(name, pts, r, mat, n=6, k=2, flat=1, axis=None):
    a = spline([(*p, r) if len(p) == 3 else p for p in pts], k)
    grid = []
    u = Vector(axis) if axis else None
    for p, tan in zip(a, np.gradient(a[:, :3], axis=0)):
        tangent = Vector(tan).normalized()
        if u is None:
            u = tangent.orthogonal().normalized()
        v = tangent.cross(u).normalized()
        u = v.cross(tangent).normalized()
        grid.append(
            [
                Vector(p[:3]) + u * (max(0.01, p[3]) * cos(t)) + v * (max(0.01, p[3]) * flat * sin(t))
                for t in np.arange(n) * TAU / n
            ]
        )
    return rows(name, grid, mat)


def seam(name, pts, mat, r=0.62, k=2):
    return tube(name, pts, r, mat, 4, k)


def select_cpu():
    scene.render.compositor_device = "CPU"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 3
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 0
    scene.cycles.use_adaptive_sampling = False
    for m in bpy.data.materials:
        tree = m.node_tree
        if not tree or "CPU light" not in tree.nodes:
            continue
        nodes = tree.nodes
        tree.links.new(nodes["CPU light"].outputs["Value"], nodes["Ink and cel"].inputs[0])
        tree.nodes.remove(nodes["EEVEE light"])


# Head width, front and back silhouettes traced from body/front and side.
skull = [
    (26, 3, 0, 10),
    (31, 25, -23, 35),
    (43, 43, -44, 53),
    (62, 55, -58, 66),
    (81, 61, -63, 72),
    (104, 62, -65, 73),
    (119, 61.8, -64.4, 71),
    (130, 60.8, -63, 68),
    (138, 60, -62.8, 66),
    (144, 58.5, -63.3, 63),
    (150, 56.5, -63.8, 59),
    (155, 54, -64.1, 54),
    (162, 51, -64, 46),
    (168, 48, -64.4, 35),
    (173, 44, -64, 25),
    (176, 41, -62.8, 18),
    (181, 35.5, -62.5, 5),
    (187, 26, -60, -11),
    (194, 14, -58.5, -32),
    (198, 6, -56, -43),
    (199, 1, -52, -49),
]
skull_xyz = spline(skull, 3).T


def face_y(x, h):
    hh, w, f, b = skull_xyz
    w, f, b = [np.interp(h, hh, a) for a in [w, f, b]]
    c = (b + f) / 2
    power = 2.38 if h < 154 else max(2, 2.38 - (h - 154) * 0.013)
    depth = (1 - min(abs(x) / w, 1) ** power) ** (1 / power)
    nose = np.interp(
        h, [128, 136, 142, 146, 149, 150, 152, 157, 162, 168, 174], [0, 1, 4, 8, 13, 14, 13, 9, 5, 3.4, 0]
    ) * exp(-((x / 7.7) ** 2))
    lip = (2.3 * exp(-(((h - 171) / 3.6) ** 2)) + 1.7 * exp(-(((h - 176) / 2.8) ** 2))) * exp(
        -((x / 10) ** 2)
    )
    return c - (c - f) * depth - nose - lip


def facial_uv(ob, material):
    data = ob.data
    uv = data.uv_layers.new(name="Expression")
    for poly in data.polygons:
        for j in poly.loop_indices:
            x, y, z = data.vertices[data.loops[j].vertex_index].co
            x, h = x / UNIT, 1238 - z / UNIT
            u = (x / 0.218 + 320) / 640
            v = 1 - ((h - 132) / 0.224 + 292) / 640
            uv.data[j].uv = (u, v) if y < 0 else ((0.01 if x < 0 else 0.99), v)
    ob.data.materials[0] = material


def expression():
    # Sample the original sheet, with separate skin and eye-white bases.
    img = bpy.data.images.load(str(ART / "face.png"))
    img.pack()
    for base, title in [("Porcelain", "Expression"), ("Shine", "Eyes")]:
        m = mats[title] = mats[base].copy()
        m.name = title
        tree = m.node_tree
        e = next(n for n in tree.nodes if n.type == "EMISSION")
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = "EXTEND"
        tex.interpolation = "Closest"
        tex.location = (150, -380)
        mul = tree.nodes.new("ShaderNodeMixRGB")
        mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1
        mul.location = (500, -280)
        if e.inputs[0].is_linked:
            tree.links.new(e.inputs[0].links[0].from_socket, mul.inputs[1])
        else:
            mul.inputs[1].default_value = (1, 1, 1, 1)
        tree.links.new(tex.outputs[0], mul.inputs[2])
        tree.links.new(mul.outputs[0], e.inputs[0])
        e.location = (750, 0)
        next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").location = (980, 0)


def head():
    global section, binding
    section, binding = "Face", "Head"
    expression()
    grid = []
    for h, w, f, b in skull_xyz.T:
        ring = []
        for i in range(88):
            t = TAU * i / 88
            x = w * sin(t)
            y = face_y(x, h) if cos(t) >= 0 else (f + b - (b - f) * cos(t)) / 2
            ring.append((x, y, h))
        grid.append(ring)
    face = rows("Minase • face", grid, "Porcelain")
    # Smooth the cheeks independently of the chin and nose silhouette.
    normals = []
    for v in face.data.vertices:
        x, y, z = v.co / UNIT
        h = 1238 - z
        w = np.interp(h, skull_xyz[0], skull_xyz[1])
        ideal = Vector((x / w, -sqrt(max(0, 1 - (x / w) ** 2)), (122 - h) / 95)).normalized()
        t = ease(-y, 10, 40) * ease(h, 75, 118) * ease(h, 200, 179)
        normals.append(v.normal.lerp(ideal, 0.74 * t).normalized())
    face.data.normals_split_custom_set_from_vertices(normals)
    facial_uv(face, mats["Expression"])
    for s, side in pose_sides:
        # White meets ink on the drawn eyelid. Project onto the cheek.
        grid = []
        for u, top, bot in spline(
            [
                (106, 284, 289),
                (116, 276, 306),
                (131, 267, 320),
                (153, 260, 330),
                (184, 257, 335),
                (212, 261, 332),
                (234, 271, 319),
                (249, 287, 304),
                (255, 296, 299),
            ],
            3,
        ):
            x = (320 - u) * 0.218 * s
            grid.append(
                [(x, face_y(x, h) - 0.34, h) for h in (np.linspace(top, bot, 9) - 292) * 0.224 + 132]
            )
        eye = rows("Iris and lashes" + side, grid, "Shine", False, False)
        facial_uv(eye, mats["Eyes"])
        # Tilt the upper part of the ear back. The rim curls around the
        # shallow inner bowl and returns to a narrower lobe at the bottom.
        pinna = []
        for scale, depth in [
            (0.05, 61),
            (0.5, 62),
            (0.68, 65.5),
            (0.83, 66),
            (1, 62),
            (0.95, 56),
            (0.6, 49),
        ]:
            ring = []
            for t in np.arange(20) * TAU / 20:
                u, v = scale * cos(t), scale * sin(t)
                ring.append((s * (depth - 3 * v + 2 * u), 12 + (11 - 2 * v) * u - 3 * v, 141 + 15.5 * v))
            pinna.append(ring)
        ear = rows("Ear" + side, pinna, "Porcelain")
        ear.data.materials.append(mats["Ear"])
        for p in ear.data.polygons:
            if p.index < 40 or p.index == 120:
                p.material_index = 1
        tube(
            "Antihelix" + side,
            [(s * 64, 5, 140, 0.4), (s * 64, 9, 136, 1.3), (s * 64, 14, 139, 1.2), (s * 63, 14, 143, 0.25)],
            1,
            "Porcelain",
            6,
            3,
        )
        for j in range(3):
            x = s * (31 + 3 * j)
            seam(
                "Cheek",
                [(x, face_y(x, 148) - 0.3, 148), (x - 1.3, face_y(x - 1.3, 150) - 0.3, 150)],
                "Blush",
                0.36,
            )
    binding = "neck"
    loft(
        "Neck",
        [(157, 26, 28, 11), (183, 23, 25, 8), (208, 24, 26, 6), (218, 24.5, 26, 5)],
        "Porcelain",
        32,
    )
    section, binding = "Jewelry", "Head"
    for s, side in pose_sides:
        x = s * 56
        orb("Stud" + side, (s * 61, 7, 154), (2.65, 2.65, 2.65), "Gold")
        tube("Chain" + side, [(s * 61, 7, 154), (s * 59, 6, 160), (x, 5, 166)], 0.8, "Gold")
        path = [
            (x, 5, 165),
            (x + 5.4, 5 + 3.4 * s, 177),
            (x, 5, 188),
            (x - 5.4, 5 - 3.4 * s, 177),
            (x, 5, 165),
        ]
        tube("Bezel" + side, path, 0.91, "Gold", 6, 1)
        rows(
            "Blue drop" + side,
            [
                [
                    (x + r * sin(t), 5 - r * 0.85 * cos(t) + 0.63 * r * sin(t) * s, h)
                    for t in np.arange(8) * TAU / 8
                ]
                for h, r in [(166, 0.1), (175, 4.3), (178, 4.4), (187, 0.15)]
            ],
            "Sapphire",
            smooth=False,
        )
        orb("Catchlight" + side, (x - 1, 1.3 - s * 0.6, 175), (1, 0.48, 1.6), "Sky", 8, 5)


def fringe(name, knots, mat, glint=0):
    # A flattened lock with varying cross section and a sweep around the temple.
    path = spline(knots, 4)
    # A convex arc across the forehead, bending in just above the lashes.
    for p in path:
        p[1] += ease(-p[1], 49, 80) * (5.8 * exp(-(((p[2] - 68) / 30) ** 2)) + 13 * ease(p[2], 98, 138))
    grid = []
    for x, y, h, w, d, slope in path:
        grid.append(
            [(x + w * sin(t), y + slope * w * sin(t) - d * cos(t), h) for t in np.arange(10) * TAU / 10]
        )
    rows(name, grid, mat)
    for sign in (-1, 1):
        p = [
            (
                x + sign * w * 0.96,
                y + slope * sign * w * 0.96 - d * 0.28 - 0.35,
                h,
                0.44 if h < path[-2, 2] else 0.12,
            )
            for x, y, h, w, d, slope in path[3:]
        ]
        seam("Fine edge", p, "Hairline", k=1)
    if glint:
        for j, (u, start, end) in enumerate([(-0.41, -4, 4), (-0.17, -2, 7), (0.12, -7, 2), (0.28, -3, 4)]):
            p = []
            for a, r in [(start, 0.06), (0, 1.2 if j != 1 else 2), (end, 0.05)]:
                h = glint + a
                x, y, _, w, d, slope = [np.interp(h, path[:, 2], col) for col in path.T]
                p.append((x + w * u, y + w * u * slope - d * sqrt(1 - u * u) - 0.38, h, r))
            tube("Fringe shine", p, 1, "Lustre", 4, 1, 0.42, (1, 0, 0))


def hair():
    global section, binding
    section, binding = "Hair", "Head"
    # Front hairline lifts above the brows at centre, exposing the temples.
    grid = []
    for u in np.linspace(0.007, 1, 22):
        ring = []
        for t in np.arange(56) * TAU / 56:
            stop = 1.92 - 0.82 * max(cos(t), 0) ** 0.95 - 0.29 * exp(-(((cos(t) + 0.08) / 0.31) ** 2))
            a = u * stop
            ring.append((73 * sin(t) * sin(a), 3 - 83 * cos(t) * sin(a), 105 - 92.3 * cos(a)))
        grid.append(ring)
    rows("Crown", grid, "Raven", True, False)
    # Shoulder-length transition into individual, waist-length tapered locks.
    binding = "hair"
    # h, half span, side depth, relief to rear, thickness
    shell = [
        (13, 2, 0, 4, 1),
        (19, 28, 0, 31, 4),
        (37, 51, 0, 59, 6),
        (65, 68, 3, 74, 8),
        (98, 75, 16, 69, 9),
        (125, 75, 28, 59, 10),
        (165, 74, 32, 56, 12),
        (208, 75, 44, 46, 12),
        (282, 79, 51, 43, 12),
        (360, 86, 41, 59, 14),
        (416, 90, 37, 66, 14),
        (454, 88, 38, 64, 12),
        (480, 82, 41, 54, 6),
        (503, 71, 44, 38, 0.3),
    ]
    for i in range(-7, 8):
        frac = i / 7
        terminal = 501 - 31 * abs(frac) ** 1.4 + 9 * sin(4 * i)
        grid = []
        for h, w, y, d, th in spline(shell, 3):
            a = max(0, (h - 395) / 108)
            b = max(0, (h - 428) / 75)
            center = frac * 1.49 + 0.016 * sin(i * 7 + h * 0.012) + 0.069 * sin(i * 3 + h * 0.021) * a
            center *= 1 - 0.19 * a**3
            center -= copysign(min(0.155, abs(center) * 0.93), center) * a**4
            span = (0.125 + 0.008 * sin(i * 4)) * (1 - 0.99 * b**2.1)
            zz = h + (terminal - 503) * a * a
            ring = []
            for t in np.arange(10) * TAU / 10:
                ang = center + sin(t) * span
                x = w * sin(ang)
                off = 0.8 * sin(i * 2 + 0.01 * h)
                dep = y + d * cos(ang) + off + 14 * sin(i * 1.8) * a**3
                strength = th * (0.72 + 0.28 * cos(ang))
                x += strength * signpow(cos(t), 0.7) * sin(ang) * 0.39
                dep += strength * signpow(cos(t), 0.74) * (0.85 + 0.15 * cos(ang)) - 0.58 * th
                ring.append((x, dep, zz))
            grid.append(ring)
        rows(f"Long lock {i + 8:02d}", grid, ["Jet", "Raven", "Jet", "Silk", "Raven"][i % 5])
        # Thin lines follow the turn of each lock including its tapered end.
        seam(
            "Hair filament",
            [(*row[1], 0.46 if j < len(grid) - 2 else 0.12) for j, row in enumerate(grid) if j >= 3],
            "Hairline",
            k=1,
        )
        if abs(i) < 7:
            for j in range(3):
                offset = sin(i) * 4
                glint = []
                for z, r in [
                    (52 + offset + j * 3, 0.03),
                    (62 + offset + j, 1.8),
                    (70 + offset - j * 2, 0.04),
                ]:
                    w, y, d, th = [
                        np.interp(z, *[np.array(shell).T[a] for a in (0, col)]) for col in (1, 2, 3, 4)
                    ]
                    a = frac * 1.49 + 0.016 * sin(i * 7 + z * 0.012) + 0.033 * (j - 1)
                    glint.append(((w + th * 0.36) * sin(a), y + d * cos(a) + th * 0.41 + 1, z, r))
                tube("Back shine", glint, 1, "Lustre", 4, 1, 0.42, (1, 0, 0))
    binding = "Head"
    for s in (-1, 1):

        def mirror(points, s=s):
            return [(x * s, y, h, w, d, slope * s) for x, y, h, w, d, slope in points]

        # Swept layers follow the curve of the temple. Across the ear the
        # forward lip of the dark lock recedes, leaving the stud exposed.
        def swept(name, knots, mat, s=s):
            grid = []
            trail = spline(knots, 4)
            for x, y, h, width, depth, tilt in trail:
                grid.append(
                    [
                        (s * (x + depth * cos(t) + tilt * width * sin(t)), y + width * sin(t), h)
                        for t in np.arange(12) * TAU / 12
                    ]
                )
            rows(name, grid, mat)
            seam("Temple ink", [(*row[-2], 0.38) for row in grid[2:-1]], "Hairline", k=1)
            if name in ("Temple sweep", "Behind ear"):
                for j in range(5):
                    u = 0.29 * (j - 2)
                    stroke = []
                    mid = 59 + (4 if name == "Behind ear" else 0) + 2 * sin(3.7 * j)
                    for dh, r in [(-6 - j % 2 * 2, 0.04), (0, 1.5 - j % 2 * 0.6), (5 + j % 3, 0.04)]:
                        x, y, h, w, d, bias = [np.interp(mid + dh, trail[:, 2], col) for col in trail.T]
                        stroke.append((s * (x + d * sqrt(1 - u * u) + bias * w * u + 0.6), y + u * w, h, r))
                    tube("Temple glint", stroke, 1, "Lustre", 4, 1, 0.38, (0, 1, 0))

        swept(
            "Sideburn",
            [
                (42, -36, 53, 6, 5, 0.5),
                (54, -32, 75, 14, 7, 0.45),
                (64, -20, 99, 17, 6, 0.33),
                (66, -8, 117, 15, 5, 0.16),
                (63, -1, 127, 5, 3.4, 0.08),
                (60, -2, 137, 0.15, 0.1, 0.12),
            ],
            "Raven",
        )
        swept(
            "Temple sweep",
            [
                (30, -33, 31, 6, 6, 0.3),
                (51, -32, 54, 13, 10, 0.5),
                (63, -24, 78, 18, 8, 0.35),
                (71, -10, 99, 19, 6, 0.17),
                (73, 5, 114, 15, 4, 0.06),
                (70, 20, 126, 5, 2, -0.18),
                (68, 24, 137, 0.1, 0.2, -0.22),
            ],
            "Jet",
        )
        binding = "hair"
        swept(
            "Behind ear",
            [
                (29, -9, 24, 8, 5, 0.18),
                (51, -8, 43, 17, 7, 0.26),
                (65, -2, 69, 21, 9, 0.25),
                (73, 10, 95, 19, 6, 0.08),
                (74, 22, 118, 14, 5, -0.02),
                (73, 26, 137, 13, 5, -0.04),
                (73, 29, 161, 13, 5, -0.01),
                (75, 33, 205, 13, 5, 0.02),
                (75, 50, 269, 10, 4, 0.07),
                (71, 57, 365, 5, 3, 0.1),
                (61, 69, 450, 0.1, 0.2, -0.3),
            ],
            "Raven",
        )
        swept(
            "Over ear",
            [
                (53, -13, 60, 7, 4, 0.16),
                (70, -8, 87, 12, 6, 0.24),
                (74, 6, 108, 11, 5, 0.14),
                (73, 14, 122, 6, 4, 0.1),
                (70, 15, 138, 4, 3, 0.04),
                (66, 15.5, 152, 2.5, 2, 0.06),
                (62, 13, 161, 0.1, 0.2, 0),
            ],
            "Silk",
        )
        binding = "Head"
        # Fine hairs below the swept temple and two loose strands at
        # the brow. Their tips follow different paths around the eye.
        for j in range(3):
            seam(
                "Under temple",
                [
                    (s * x, y - j * 1.6, h - 1.6 * j, r)
                    for x, y, h, r in [
                        (68, -15, 110, 0.35),
                        (67, -8, 122, 1.2),
                        (63, -3, 130, 0.78),
                        (61, -3, 138, 0.08),
                    ]
                ],
                "Jet",
                k=3,
            )
        seam(
            "Flyaway",
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (10, -43, 26, 0.1),
                    (33, -70, 48, 0.62),
                    (40, -80, 75, 0.84),
                    (40, -79, 98, 0.71),
                    (43, -68, 118, 0.49),
                    (47, -56, 126, 0.04),
                ]
            ],
            "Jet",
            k=4,
        )
        seam(
            "Temple wisp",
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (50, -51, 78, 0.5),
                    (58, -44, 105, 1.12),
                    (56, -36, 132, 1.05),
                    (53, -36, 152, 0.64),
                    (45, -44, 166, 0.04),
                ]
            ],
            "Jet",
            k=4,
        )
        fringe(
            "Feathered bang",
            mirror(
                [
                    (14, -51, 37, 3, 3, 0.26),
                    (32, -73, 63, 5, 4, 0.4),
                    (38, -74, 91, 3.4, 4, 0.45),
                    (40, -68, 114, 1.6, 2, 0.45),
                    (45, -58, 129, 0.1, 0.1, 0.48),
                ]
            ),
            "Jet",
            62,
        )
        fringe(
            "Cheek lock",
            mirror(
                [
                    (7, -25, 20, 4, 4, 0.12),
                    (27, -54, 36, 9, 7, 0.3),
                    (45, -65, 61, 10, 6, 0.58),
                    (53, -58, 91, 7, 6, 0.6),
                    (55, -40, 121, 5, 4.3, 0.72),
                    (54, -32, 143, 3, 3, 0.6),
                    (45, -36, 165, 0.1, 0.15, 0),
                ]
            ),
            "Raven",
            59,
        )
        fringe(
            "Sidelock",
            mirror(
                [
                    (40, -49, 44, 3, 4, 0.5),
                    (58, -52, 77, 7, 5, 0.86),
                    (60, -35, 102, 3.8, 4, 0.98),
                    (61, -23, 134, 1.4, 1.6, 0.83),
                    (55, -23, 156, 0.8, 0.7, 1),
                    (41.5, -32, 176, 0.1, 0.1, 0.3),
                ]
            ),
            "Jet",
        )
        seam(
            "Loose strand",
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (25, -41, 27, 0.36),
                    (60, -46, 53, 1),
                    (77, -8, 93, 1.1),
                    (84, 34, 133, 0.83),
                    (75, 39, 188, 0.18),
                ]
            ],
            "Raven",
            k=4,
        )
        binding = "hair"
        # Separate a few tips from the mass at the waist, especially in profile.
        for j, lock in enumerate(
            [
                [
                    (35, 79, 277, 1),
                    (41, 97, 377, 4),
                    (42, 105, 430, 4.2),
                    (40, 110, 456, 3.4),
                    (35, 107, 478, 2.2),
                    (25, 95, 498, 0.12),
                ],
                [
                    (65, 60, 302, 0.7),
                    (73, 75, 389, 3),
                    (76, 81, 435, 3.3),
                    (72, 79, 457, 2),
                    (62, 63, 482, 0.1),
                ],
            ]
        ):
            tube(
                "Tapered ends",
                [(s * x, y, h - j * 4 * s, r) for x, y, h, r in lock],
                1,
                "Jet" if j else "Raven",
                8,
                3,
                0.65,
                (1, 0, 0),
            )
        tube(
            "Outer wisp",
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (72, 28, 135, 0.6),
                    (79, 37, 205, 2.1),
                    (83, 47, 301, 2.6),
                    (94, 35, 393, 2.2),
                    (98, 45, 445, 1.6),
                    (88, 68, 477, 0.15),
                ]
            ],
            1,
            "Jet",
            7,
            4,
        )
        binding = "Head"
    # Offset part and asymmetrical, pointed curtain across the bridge.
    for i, (mat, knots) in enumerate(
        [
            (
                "Jet",
                [
                    (6, -24, 19, 3, 2, 0),
                    (-23, -56, 37, 13, 7, -0.38),
                    (-43, -65, 63, 12, 6, -0.56),
                    (-50, -65, 94, 8, 6, -0.57),
                    (-51, -58, 122, 4, 4, -0.62),
                    (-48, -54, 143, 0.12, 0.2, -0.4),
                ],
            ),
            (
                "Silk",
                [
                    (7, -25, 19, 3, 2, 0),
                    (-12, -62, 36, 10, 6, -0.18),
                    (-31, -75, 65, 10, 7, -0.32),
                    (-38, -77, 98, 7, 5, -0.36),
                    (-46, -72, 128, 0.1, 0.1, -0.35),
                ],
            ),
            (
                "Raven",
                [
                    (6, -24, 19, 2, 2, 0),
                    (-10, -62, 35, 9, 7, -0.16),
                    (-22, -81, 65, 9, 6, -0.24),
                    (-27, -84, 98, 6, 5, -0.19),
                    (-37, -79, 123, 0.08, 0.1, -0.33),
                ],
            ),
            (
                "Jet",
                [
                    (6, -25, 18, 4, 4, 0.1),
                    (19, -58, 34, 11, 9, 0.22),
                    (34, -72, 61, 11, 8, 0.4),
                    (43, -70, 88, 6, 6, 0.54),
                    (46, -60, 123, 0.12, 0.1, 0.54),
                ],
            ),
            (
                "Raven",
                [
                    (7, -29, 21, 3, 2, 0.14),
                    (19, -68, 43, 9, 7, 0.2),
                    (25, -79, 72, 7, 7, 0.25),
                    (23, -80, 104, 5, 5, 0.27),
                    (15, -79, 121, 2.5, 2, 0.14),
                    (5, -77, 131, 0.1, 0.1, 0),
                ],
            ),
            (
                "Jet",
                [
                    (5, -30, 21, 3, 3, 0),
                    (2, -68, 40, 10, 7, 0.07),
                    (-5, -85, 70, 11, 6, 0.02),
                    (-8, -89, 102, 7, 5, 0.07),
                    (-18, -85, 125, 0.15, 0.2, -0.06),
                ],
            ),
            (
                "Silk",
                [
                    (7, -30, 21, 3, 3, 0.1),
                    (12, -65, 38, 10, 9, 0.14),
                    (11, -86, 67, 10, 7, 0.09),
                    (9, -91, 95, 9, 5, 0.05),
                    (2, -89, 118, 6, 4, 0.02),
                    (-10, -82, 132, 0.08, 0.1, 0),
                ],
            ),
        ]
    ):
        fringe(f"Bangs {i:02d}", knots, mat, 62 + sin(i * 3) * 6)


def camera(angle=0, h=625, size=1320, focus_y=0):
    cam = scene.camera
    if not cam:
        cam = bpy.data.objects.new("Minase • Ortho", bpy.data.cameras.new("Sheet camera"))
        groups["Studio"].objects.link(cam)
        scene.camera = cam
        cam.data.type = "ORTHO"
    cam.data.ortho_scale = size * UNIT
    a = radians(angle)
    cam.location = xyz((2400 * sin(a), focus_y - 2400 * cos(a), h))
    cam.rotation_euler = (pi / 2, 0, a)


def proof(name, angles, pixels, h, size):
    WORK.mkdir(parents=True, exist_ok=True)
    scene.render.resolution_x = scene.render.resolution_y = pixels
    for i, angle in enumerate(angles):
        camera(angle, h, size)
        scene.render.filepath = str(WORK / f"{name}{i}.png")
        bpy.ops.render.render(write_still=True)


def stats():
    nf = nt = 0
    for col in groups.values():
        f = t = 0
        for o in col.objects:
            if o.type != "MESH":
                continue
            f += len(o.data.polygons)
            t += len(o.data.loop_triangles)
        print(col.name, f, t)
        nf += f
        nt += t
    print("TOTAL", nf, nt)


# Each station describes the red panel from centre to armhole. The opening
# angle closes at the collar and again below the arm, joining front to back.
# Height, half width, front, back, side seam, opening and rib angles (degrees).
# Trace the front separately so adding depth does not push out the back.
knit = [
    (232, 31, -26, 36, 5, 90, 55),
    (234, 32, -27, 37, 5, 68, 52),
    (240, 36, -29, 41, 5, 53, 48),
    (251, 47, -34, 47, 4, 47, 46),
    (267, 57, -47, 52, 3, 48, 47),
    (285, 66, -66, 57, 1, 55, 53),
    (304, 74, -88, 60, -1, 64, 61),
    (321, 81, -104, 60, -3, 73, 68),
    (333, 84, -108.5, 60, -5, 80, 72),
    (338, 85, -109, 60, -6, 90, 73.5),
    (350, 84.5, -109, 58, -8, 90, 75),
    (365, 79.5, -104, 53, -11, 90, 75),
    (379, 70, -94, 47, -14, 90, 74),
    (390, 66, -84, 44, -16, 90, 73),
    (407, 63, -79, 41, -18, 90, 72),
    (417, 64, -80, 41, -18, 90, 72),
    (425, 66.5, -82, 42, -18, 90, 72),
    (434, 64, -78, 40, -18, 90, 72),
    (443, 62, -76, 38, -18, 90, 72),
]


OPENING_STEPS = 18  # At height 338 the front and back panels meet.


def upper():
    global section, binding
    section, binding = "Knit and belt", "torso"
    # Use the same samples for the narrow welt, the ribbed body, and the
    # armhole of the skin mesh so they stay together throughout the motion.
    stations = spline(knit, 2)
    # A horizontal tangent where the front and back of the armhole meet.
    stations[OPENING_STEPS - 1, 0] = 337
    edges = []
    for face in (-1, 1):
        grid = []
        for h, w, front, back, y, angle, fan in stations:
            # Keep the centre of the knit continuous and gently rounded.
            # The extra width of the arc fades into the waist and neckline.
            fullness = ease(h, 266, 333) * ease(h, 397, 356) if face < 0 else 0
            depth = y - front if face < 0 else back - y

            def stitch(t, groove=0):
                g = groove * (1 + 0.18 * cos(t * 8 + h * 0.082))
                ripple = ease(h, 394, 427) * 0.48 * sin(0.26 * h + 4 * t)
                d = depth * (1 + 0.27 * fullness * sin(t) ** 2)
                return (w - g + ripple) * sin(t), y + face * (d - g + ripple) * cos(t), h

            # Rib spacing follows the whole garment, independent of the
            # sharp turn of the binding at the bottom of the armhole.
            edge = radians(min(angle, 90))  # No spline overshoot past the side seam.
            pitch = radians(fan) / 6.5
            margin = (edge + 6.09 * pitch) / 2
            ring = [stitch(-edge), stitch(-margin)]
            for i in range(-6, 7):
                for u, groove in [(-0.09, 0.09), (-0.031, 0.24), (0.031, 0.24), (0.09, 0.09)]:
                    ring.append(stitch((i + u) * pitch, groove))
                if i < 6:
                    ring.append(stitch((i + 0.5) * pitch))
            ring.extend([stitch(margin), stitch(edge)])
            grid.append(ring)
        panel = rows("Ribbed knit", grid if face < 0 else grid[::-1], "Garnet", False, False)
        panel.data.materials.append(mats["Rib"])
        for poly in panel.data.polygons:
            column = poly.index % (len(grid[0]) - 1)
            if column % 5 == 3:
                poly.material_index = 1
        edges.append([line[-1] for line in grid[: OPENING_STEPS + 1]])

    for s, side in pose_sides:
        loop = [(s * x, y, h) for x, y, h in edges[0] + edges[1][-2:0:-1]]
        section, binding = "Knit and belt", "torso"
        tube("Navy armhole" + side, loop + loop[:1], 3.5, "Navy", 10, 1)
        bare_arm(s, side, loop)

    section, binding = "Knit and belt", "torso"
    # The front of the collar sits slightly lower than the nape.
    collar = [
        (205, 28, 29, 5),
        (206, 29, 30, 5),
        (212, 29, 30, 5),
        (213, 28.6, 29.6, 5),
        (225, 29, 30, 5),
        (230, 31, 32, 5),
        (230.5, 32.5, 33, 5),
        (236, 35.5, 36, 5),
        (237, 35, 35, 5),
    ]
    band = loft("Mock neck", collar, "Garnet", 56, 1, warp=lambda x, y, h, t: (x, y, h + 3 * cos(t)))
    band.data.materials.append(mats["Navy"])
    for p in band.data.polygons:
        if p.index // 56 not in (2, 3, 4):
            p.material_index = 1

    loft(
        "Leather belt",
        [(434, 65, 61, -18), (436, 67, 63, -18), (454, 68, 64, -18), (457, 67, 63, -18)],
        "Onyx",
        64,
        2,
    )
    for s in (-1, 1):
        for phi in (0.66, 1.34, 2.48):
            tabs = []
            for h, w, d in [(435, 68, 64), (456, 69, 65)]:
                tabs.append(
                    [
                        (s * w * sin(t), -18 - d * cos(t), h)
                        for t in np.linspace(phi - 0.044, phi + 0.044, 5)
                    ]
                )
            rows("Belt keeper", tabs, "Keeper", False, False)
    # Four rounded corners around an open centre.
    frame = []
    for j, (x, h) in enumerate([(9.5, 453.5), (-9.5, 453.5), (-9.5, 437.5), (9.5, 437.5)]):
        frame.extend(
            [
                (x + 1.5 * cos(t), -83, h + 1.5 * sin(t))
                for t in np.linspace(j * pi / 2, (j + 1) * pi / 2, 4)
            ]
        )
    tube("Square brass buckle", frame + frame[:1], 1.6, "Gold", 8, 1, 1, (0, 1, 0))
    tube("Pin", [(-11, -83, 445.5), (-5, -83, 445.5)], 0.93, "Gold")


def bare_arm(s, side, loop):
    """Continuous surface from the bodice over the deltoid to the knuckles."""
    global section, binding
    section, binding = "Arms", "arm" + side
    # The bottom of each ring returns towards the armpit. Blend from the
    # actual opening to the oval of the upper arm, then to a flatter wrist.
    profile = [
        # x, half-depth, half-height, y, h, offset towards torso at bottom
        (85, 29, 31, 4, 275, 5),
        (97, 28.5, 28, 4, 271, 3),
        (111, 28, 27, 4, 270, 2),
        (128, 27, 25.6, 4, 270, 0),
        (149, 25, 24, 3, 270, 0),
        (177, 24.5, 23.5, 2, 270, 0),
        (210, 22, 21, 1, 269, 0),
        (233, 19, 18.5, 1, 269, 0),
        (247, 18.5, 17.5, 1, 270, 0),
        (263, 20, 19, 0, 270, 0),
        (282, 21.5, 20, 0, 269, 0),
        (307, 20.7, 19, 0, 268, 0),
        (345, 17.6, 15.8, 0, 267, 0),
        (384, 15.4, 12.6, 0, 266, 0),
        (408, 14.5, 10.8, 0, 266, 0),
        (420, 15, 10.4, 0, 266, 0),
        (430, 17, 11.5, 0, 266, 0),
        (445, 23, 14, 0, 267, 0),
        (462, 26, 14, 0, 267, 0),
        (474, 25, 11, 1, 266, 0),
        (483, 22, 8, 1, 265, 0),
    ]
    grid = [loop]
    for x, ry, rz, y, h, inset in spline(profile, 2):
        ring = []
        for t in np.arange(len(loop)) * TAU / len(loop):
            exponent = 1 - 0.2 * ease(x, 375, 445)
            ring.append(
                (
                    s * (x + inset * cos(t)),
                    y - ry * signpow(sin(t), exponent),
                    h - rz * signpow(cos(t), exponent),
                )
            )
        grid.append(ring)
    shoulder = []
    for edge, pit, cap in zip(*grid[:3]):
        p, q, r = map(np.array, (edge, pit, cap))
        mid = p * 0.57 + q * 0.43
        mid[2] -= 0.6
        mid[0] += s * 3 * ease(p[2], 324, 338)
        shoulder.append(spline([p, mid, q, r], 3)[:6])
    grid = list(zip(*shoulder)) + grid[1:]
    # Relax the transition loops without moving the sewn edge or the wrist.
    grid = np.array(grid)
    for _ in range(3):
        segment = grid[1:12]
        segment[:] = 0.36 * segment + 0.16 * (
            grid[:11] + grid[2:13] + np.roll(segment, 1, axis=1) + np.roll(segment, -1, axis=1)
        )
    ob = rows("Shoulder to palm" + side, grid, "Porcelain", True, False)
    # Close the end underneath the fingers, and orient mirrored faces.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bm.faces.new(list(bm.verts)[-len(loop) :])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(ob.data)
    bm.free()


def hands():
    global section, binding
    section = "Hands"
    for s, side in pose_sides:
        binding = "Hand" + side
        for j, (y, length, r) in enumerate([(-17, 60, 6.5), (-4, 65, 6.7), (9, 59, 6.2), (21, 47, 5.1)]):
            pts = [
                (s * (477 + length * t), y * (0.93 + t * 0.16), 265 + t * 2 + t * t * 3 + j * 0.8, r * a)
                for t, a in [
                    (0, 1.08),
                    (0.33, 1),
                    (0.54, 0.89),
                    (0.71, 0.86),
                    (0.88, 0.76),
                    (0.97, 0.57),
                    (1, 0.14),
                ]
            ]
            tube(f"Digit {j}{side}", pts, 1, "Porcelain", 10, 2, 1.04, (0, 1, 0))
            orb(
                "Nail" + side,
                (s * (477 + length * 0.874), y * 1.07, 269 + j * 0.8 - r * 0.73),
                (5.6, r * 0.57, 1.12),
                "Ear",
                8,
                5,
            )
        tube(
            "Thumb" + side,
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (439, -11, 269, 10),
                    (454, -20, 273, 10),
                    (470, -27, 274, 8.5),
                    (486, -32, 274, 7.2),
                    (500, -35, 273, 6.2),
                    (507, -35, 272, 2),
                ]
            ],
            1,
            "Porcelain",
            12,
            3,
        )
        orb("Thumbnail" + side, (s * 498, -37, 268), (5.8, 4, 1.3), "Ear", 8, 5)


def lower():
    global section, binding
    section, binding = "Skirt", "skirt"
    grid = []
    pleats = 12
    for h, w, d, y, amp in spline(
        [
            (447, 65, 61, -18, 0.6),
            (461, 69, 64, -18, 0.8),
            (497, 88, 70, -15, 1.3),
            (530, 102, 76, -11, 3),
            (553, 111, 81, -9, 5),
            (585, 120, 88, -7, 8),
            (627, 131, 95, -6, 10),
            (680, 146, 103, -4, 13),
            (730, 159, 111, -3, 15),
            (780, 171, 119, -2, 17),
            (820, 179, 128, -1, 19),
            (866, 187, 138, -1, 21),
            (889, 191, 143, 0, 22),
            (921, 196, 149, 0, 24),
            (946, 200, 153, 0, 25),
            (950, 201, 154, 0, 25),
        ],
        2,
    ):
        ring = []
        for i in range(pleats):
            for u, f in [
                (0, 0.02),
                (0.12, 0),
                (0.32, 0),
                (0.62, 0.022),
                (0.77, 0.045),
                (0.79, 0.09),
                (0.772, 0.94),
                (0.81, 1),
                (0.96, 0.48),
                (0.99, 0.18),
            ]:
                t = (i + u + 0.12) * TAU / pleats
                fold = amp * (f + 0.025 * sin(3 * t))
                hem = max(0, (h - 680) / 213) * (-11 * sin(t) ** 2 - 3 * sin(2 * t) ** 2 - 5 * f)
                ring.append(((w - fold) * sin(t), y - (d - fold) * cos(t), h + hem))
        grid.append(ring)
    skirt = rows("Knife pleats", grid, "Pleats", True, False)
    skirt.data.materials.append(mats["Inside pleat"])
    for p in skirt.data.polygons:
        if p.index % 10 in (5, 6, 7):
            p.material_index = 1
            p.use_smooth = False
    seam("Turned hem", grid[-1] + grid[-1][:1], "Hem", 1, 1)
    section = "Boots and legs"
    for s, side in pose_sides:
        binding = "leg" + side
        loft(
            "Leg" + side,
            [
                (h, w, d, y, s * x)
                for h, w, d, y, x in [
                    (616, 42, 49, -6, 52),
                    (652, 44, 51, -6, 54),
                    (736, 34, 40, -9, 60),
                    (796, 30, 35, -13, 63),
                    (820, 30, 34, -14, 64),
                    (847, 28, 30, -11, 65),
                    (876, 28, 29, -8, 67),
                    (926, 31, 33, -3, 71),
                    (961, 29, 32, -2, 73),
                    (1017, 23, 25, -3, 74),
                    (1078, 17, 21, -4, 75),
                    (1123, 16, 19, -4, 76),
                    (1157, 19, 21, -5, 76),
                ]
            ],
            "Porcelain",
            24,
            3,
        )
        binding = "Foot" + side
        # Leather shaft, slightly gathered at the instep.
        loft(
            "Ankle boot" + side,
            [
                (z, w, d, y, s * 76)
                for z, w, d, y in [
                    (1088, 22, 27, -4),
                    (1091, 23, 28, -4),
                    (1106, 22, 27, -4),
                    (1131, 21, 26, -4),
                    (1143, 22, 28, -4),
                    (1149, 21, 27, -4),
                    (1155, 23, 29, -5),
                    (1164, 22, 32, -6),
                    (1178, 24, 37, -9),
                    (1195, 26, 41, -13),
                    (1203, 26, 42, -15),
                ]
            ],
            "Leather",
            28,
            2,
            0.91,
        )
        seam(
            "Binding",
            [(s * (76 + 22 * sin(t)), -4 - 27 * cos(t), 1089) for t in np.linspace(0, TAU, 33)],
            "Sole",
            1.25,
            1,
        )
        seam(
            "Boot seam",
            [
                (s * (76 + w), y, h)
                for w, y, h in [
                    (23, -3, 1091),
                    (21, -4, 1132),
                    (22, -5, 1148),
                    (22, -4, 1160),
                    (25, -5, 1184),
                    (26, -6, 1204),
                ]
            ],
            "Sole",
            0.74,
            2,
        )
        # Y stations across the toe box, arch and heel, upper and sole
        stations = [
            (-102, 3, 1223, 1230),
            (-100, 14, 1217, 1230),
            (-94, 23, 1212, 1230),
            (-83, 30, 1209, 1230),
            (-64, 31, 1204, 1230),
            (-47, 29, 1191, 1229),
            (-30, 26, 1172, 1216),
            (-16, 25, 1162, 1209),
            (1, 25, 1160, 1203),
            (16, 24, 1167, 1201),
            (25, 19, 1177, 1201),
            (28, 6, 1190, 1201),
        ]
        for sole in (False, True):
            grid = []
            for y, w, top, bot in spline(stations, 3):
                ring = []
                for t in np.arange(22) * TAU / 22:
                    x = 76 - y * 0.046 + (w + sole) * signpow(sin(t), 0.8)
                    if sole:
                        h = bot + 2 - 5 * signpow(cos(t), 0.52)
                    else:
                        h = bot - (bot - top) * (0.5 + 0.5 * signpow(cos(t), 0.7))
                    ring.append((s * x, y, h))
                grid.append(ring)
            rows(("Outsole" if sole else "Vamp") + side, grid, "Sole" if sole else "Leather")
        loft(
            "Stacked heel" + side,
            [
                (h, w, d, 10, s * 75.5)
                for h, w, d in [(1198, 21, 16), (1208, 21, 16), (1235, 19, 15), (1238, 18, 15)]
            ],
            "Leather",
            20,
            1,
            0.48,
        )
        loft(
            "Heel cap" + side,
            [(1234, 19.2, 15.4, 10, s * 75.5), (1238, 19, 15, 10, s * 75.5)],
            "Sole",
            20,
            1,
            0.48,
        )


def ease(x, start, end):
    t = min(1, max(0, (x - start) / (end - start)))
    return t * t * (3 - 2 * t)


def weights(tag, x, y, h):
    """Partition of unity per vertex, in reference coordinates.
    Keep layered details with their backing cloth and small rigid objects intact.
    """

    def pair(a, b, t):
        return {a: 1 - t, b: t}

    if tag == "neck":
        return pair("Neck", "Head", ease(h, 204, 168))
    if tag == "hair":
        v = ease(h, 132, 245)
        return pair("Head", "Chest", v)
    if tag == "torso":
        if h < 404:
            return pair("Chest", "Spine", ease(h, 310, 404))
        if h < 478:
            return pair("Spine", "Hips", ease(h, 404, 478))
        return pair("Hips", "Skirt", ease(h, 478, 579))
    if tag == "skirt":
        return pair("Hips", "Skirt", ease(h, 478, 579))
    if tag.startswith("arm"):
        side = tag[-2:]
        # Match the knit at the lower part of the opening when the spine bends.
        if h >= 310:
            return weights("torso", x, y, h)
        if abs(x) < 155:
            k = ease(h, 242, 298)
            t = ease(abs(x), 61 + k * 23, 126 + k * 9)
            return pair("Chest", "UpperArm" + side, t)
        if abs(x) > 370:
            return pair("Forearm" + side, "Hand" + side, ease(abs(x), 395, 443))
        return pair("UpperArm" + side, "Forearm" + side, ease(abs(x), 219, 278))
    if tag.startswith("leg"):
        side = tag[-2:]
        if h < 705:
            return pair("Hips", "Thigh" + side, ease(h, 475, 560))
        if h < 1000:
            return pair("Thigh" + side, "Shin" + side, ease(h, 780, 859))
        return pair("Shin" + side, "Foot" + side, ease(h, 1050, 1145))
    return {tag: 1}


def underarms(arm):
    """Unfold the skin at the inside of the shoulder as the arm swings.
    The correction moves the two sides of the crease apart along the chest.
    Convert that offset into rest space using the same blend as the armature.
    """
    from mathutils import Quaternion

    for s, side in pose_sides:
        ob = bpy.data.objects["Shoulder to palm" + side]
        ob.shape_key_add(name="Basis")
        for reach in [False, True]:
            key = ob.shape_key_add(name="Reach" if reach else "Arm down", from_mix=False)
            axis = Vector((0, -0.71 if reach else -0.075, 0.70 if reach else 0.97)).normalized()
            q = Quaternion()
            swing = Quaternion(
                Vector((s, 0, 0)).cross(Vector((0, axis.y, -axis.z))), radians(78 if reach else 75)
            )
            for v in ob.data.vertices:
                ring = v.index // (2 * OPENING_STEPS)
                if ring == 0 or ring > 17:
                    continue
                x, y, z = v.co / UNIT
                h = 1238 - z
                inside = Vector((0, y - 4, h - 270)).normalized().dot(axis)
                shift = np.interp(
                    ring,
                    [0, 3, 6, 8, 9, 10, 11, 12, 13, 14, 16, 18],
                    [0, -2, -6, -6, -3, 0, 6, 11, 10, 8, 3, 0],
                )
                drop = 0
                if not reach:
                    # Drop the axillary fold slightly as the shoulder relaxes.
                    shift += np.interp(ring, [0, 3, 6, 8, 18], [0, 2.8, 4.2, 0, 0])
                    drop = 15 * ease(ring, 0, 8) * ease(ring, 16, 8) * ease(inside, 0.0, 0.84)
                shift *= ease(inside, 0.18, 0.9)
                if not reach:
                    # Let the deltoid settle inwards when the arm hangs down.
                    cap = ease(ring, 0, 7) * ease(ring, 18, 10) * ease(inside, 0.6, -0.65)
                    shift -= 7 * cap
                    drop += 6 * cap
                t = weights("arm" + side, x, y, h).get("UpperArm" + side, 0)
                rot = (q * (1 - t) + swing * t).normalized()
                key.data[v.index].co += rot.inverted() @ Vector((s * shift * UNIT, 0, -drop * UNIT))
            drv = key.driver_add("value").driver
            for name, component in [("down", "ROT_X"), ("forward", "ROT_Z")]:
                var = drv.variables.new()
                var.name = name
                var.type = "TRANSFORMS"
                target = var.targets[0]
                target.id = arm
                target.bone_target = "UpperArm" + side
                target.transform_type = component
                target.transform_space = "LOCAL_SPACE"
                target.rotation_mode = "QUATERNION"
            amount = f"max(0,{-s}*forward)/0.435" if reach else "max(0,-down-abs(forward))/0.577"
            drv.expression = f"min(1,({amount})*min(1,sqrt(down*down+forward*forward)/0.60))"


def seated_pleats():
    """Corrective cloth morph. Counter-rotate target stations over the knees.
    Driven by Skirt's local bend so editing the pose also updates the hem.
    """
    # h, width, depth in rest, centre in rest, seated width,
    # front/back depth, front/back height
    section_map = np.array(
        [
            (547, 109, 80, -9, 108, -77, 59, 463, 595),
            (585, 120, 88, -7, 114, -109, -36, 466, 612),
            (625, 131, 94, -6, 118, -154, -87, 480, 628),
            (680, 146, 103, -4, 119, -211, -152, 502, 640),
            (732, 159, 111, -3, 120, -269, -208, 528, 650),
            (780, 171, 119, -2, 120, -321, -251, 550, 657),
            (820, 179, 129, -2, 121, -346, -252, 588, 666),
            (858, 186, 137, -1, 124, -358, -252, 636, 677),
            (893, 192, 144, 0, 127, -364, -243, 692, 704),
            (950, 201, 154, 0, 130, -377, -249, 749, 756),
        ]
    )
    mm = spline(section_map, 4).T
    for obj in groups["Skirt"].objects:
        obj.shape_key_add(name="Basis")
        key = obj.shape_key_add(name="Seated drape")
        for v in key.data:
            x, y, z = v.co / UNIT
            h = 1238 - z
            if h < 547:
                continue
            w, d, cy, width, yf, yb, hf, hb = [np.interp(h, mm[0], a) for a in mm[1:]]
            u = ((y - cy) / d + 1) * 0.5
            yy = yf * (1 - u) + yb * u
            hh = hf * (1 - u) + hb * u
            a = radians(-73)
            ya = yy * cos(a) - (hh - 522) * sin(a)
            ha = 522 + (hh - 522) * cos(a) + yy * sin(a)
            v.co = v.co.lerp(Vector(xyz((x * width / w, ya, ha))), ease(h, 547, 582))
        drv = key.driver_add("value").driver
        d = drv.variables.new()
        d.name = "bend"
        d.type = "TRANSFORMS"
        t = d.targets[0]
        t.id = obj.parent
        t.bone_target = "Skirt"
        t.transform_type = "ROT_X"
        t.transform_space = "LOCAL_SPACE"
        drv.expression = "min(1,abs(bend)/1.27409)"


def grips(arm):
    """One curl control per hand, for the wheel. Thumb folds separately."""
    for s, side in pose_sides:
        hand = arm.pose.bones["Hand" + side]
        hand["Grip"] = 0.0
        hand.id_properties_ui("Grip").update(min=0.0, max=1.0)
        for ob in groups["Hands"].objects:
            if bindings[ob] != hand.name:
                continue
            ob.shape_key_add(name="Basis")
            key = ob.shape_key_add(name="Grip")
            for v in key.data:
                x, y, z = v.co / UNIT
                x *= s
                h = 1238 - z
                if ob.name.startswith("Thumb"):
                    t = ease(x, 451, 505)
                    x, y, h = x - 23 * t, y + 13 * t, h + 26 * t
                else:
                    base = 266.5
                    start = 477
                    extent = x - start
                    a = 0
                    xx = start
                    for length, new_angle in [(19, 29), (20, 102), (35, 160)]:
                        a = radians(new_angle) * ease(x, 475, 488)
                        l = min(length, extent)
                        xx += cos(a) * l
                        base += sin(a) * l
                        extent -= l
                        if extent <= 0:
                            break
                    x = xx - (h - 266.5) * sin(a)
                    h = base + (h - 266.5) * cos(a)
                v.co = xyz((s * x, y, h))
            driver = key.driver_add("value").driver
            driver.type = "AVERAGE"
            ctrl = driver.variables.new()
            ctrl.type = "SINGLE_PROP"
            ctrl.targets[0].id = arm
            ctrl.targets[0].data_path = hand.path_from_id('["Grip"]')


def ink():
    """A one-pixel outside contour, retaining film alpha for compositing."""
    tree = bpy.data.node_groups.new("Minase | Outline", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")

    def node(name, x, y):
        n = tree.nodes.new(name)
        n.location = (x, y)
        return n

    render = node("CompositorNodeRLayers", -620, 170)
    grow = node("CompositorNodeDilateErode", -350, -110)
    grow.inputs["Size"].default_value = 1
    mask = node("CompositorNodeSetAlpha", -90, -80)
    mask.inputs["Image"].default_value = tuple(c * 0.74 for c in color("422f39"))
    over = node("CompositorNodeAlphaOver", 175, 80)
    out = node("NodeGroupOutput", 435, 80)
    link = tree.links.new
    link(render.outputs["Alpha"], grow.inputs["Mask"])
    link(grow.outputs[0], mask.inputs["Alpha"])
    link(render.outputs["Image"], over.inputs["Foreground"])
    link(mask.outputs[0], over.inputs["Background"])
    link(over.outputs[0], out.inputs[0])


def rig():
    data = bpy.data.armatures.new("Minase • skeleton")
    arm = bpy.data.objects.new("Minase | Pose", data)
    groups["Rig"].objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    arm.show_in_front = False
    data.display_type = "STICK"
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, start, end, parent=None):
        b = data.edit_bones.new(name)
        b.head, b.tail = xyz(start), xyz(end)
        if parent:
            b.parent = data.edit_bones[parent]
            b.use_connect = (b.parent.tail - b.head).length < 1e-6

    bone("Root", (0, 0, 1238), (0, 0, 1138))
    bone("Hips", (0, 0, 522), (0, 0, 458), "Root")
    bone("Spine", (0, 0, 458), (0, 0, 350), "Hips")
    bone("Chest", (0, 0, 350), (0, 4, 220), "Spine")
    bone("Neck", (0, 4, 220), (0, 6, 166), "Chest")
    bone("Head", (0, 6, 166), (0, 6, 43), "Neck")
    bone("Skirt", (0, 0, 522), (0, 0, 889), "Hips")
    for s, side in pose_sides:
        bone("UpperArm" + side, (s * 91, 5, 267), (s * 248, 0, 270), "Chest")
        bone("Forearm" + side, (s * 248, 0, 270), (s * 421, 0, 267), "UpperArm" + side)
        bone("Hand" + side, (s * 421, 0, 267), (s * 491, 0, 266), "Forearm" + side)
        bone("Thigh" + side, (s * 49, 0, 522), (s * 64, -14, 820), "Hips")
        bone("Shin" + side, (s * 64, -14, 820), (s * 76, -4, 1144), "Thigh" + side)
        bone("Foot" + side, (s * 76, -4, 1144), (s * 79, -81, 1217), "Shin" + side)
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob, tag in bindings.items():
        bins = {}
        for v in ob.data.vertices:
            x, y, z = v.co / UNIT
            d = weights(tag, x, y, 1238 - z)
            assert abs(sum(d.values()) - 1) < 1e-5
            for name, w in d.items():
                w = round(w, 5)
                if w:
                    bins.setdefault((name, w), []).append(v.index)
        for (name, w), indices in bins.items():
            assert name in data.bones, name
            vg = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
            vg.add(indices, w, "REPLACE")
        mod = ob.modifiers.new("Minase • deformation", "ARMATURE")
        mod.object = arm
        mod.use_deform_preserve_volume = True
        ob.parent = arm
    grips(arm)
    underarms(arm)
    seated_pleats()
    poses(arm)
    return arm


def poses(arm):
    from mathutils import Quaternion

    # FK examples expressed relative to the rest pose in armature space.
    def rx(deg):
        return Quaternion((1, 0, 0), radians(deg))

    def rz(deg):
        return Quaternion((0, 0, 1), radians(deg))

    def point(name, vec):
        b = arm.data.bones[name]
        return (b.tail_local - b.head_local).rotation_difference(Vector(vec))

    def palm(side, vec, normal):
        direct = point("Hand" + side, vec)
        axis = Vector(vec).normalized()
        n = Vector(normal)
        n = (n - axis * axis.dot(n)).normalized()
        oriented = direct @ Vector((0, 0, -1))
        return oriented.rotation_difference(n) @ direct

    for frame, label in [
        (1, "T pose"),
        (25, "Drive"),
        (49, "Look left"),
        (73, "Wave"),
        (97, "Standing"),
    ]:
        world = {}
        if frame in (25, 49):
            world["Skirt"] = rx(-73)
            world["Neck"] = rz(9 if frame == 49 else 0)
            world["Head"] = rz(32 if frame == 49 else 0) @ rx(4)
            for s, side in pose_sides:
                world["Thigh" + side] = rx(-71)
                world["Shin" + side] = rx(-17)
                world["Foot" + side] = rx(-8)
                world["UpperArm" + side] = point("UpperArm" + side, (s * 0.19, -0.71, -0.7))
                world["Forearm" + side] = point("Forearm" + side, (-s * 0.05, -0.95, 0.31))
                world["Hand" + side] = palm(side, (-s * 0.17, -0.93, 0.34), (-s, 0, 0))
        if frame == 73:
            world["Head"] = rz(-15)
            for s, side in pose_sides:
                world["UpperArm" + side] = point(
                    "UpperArm" + side, (s * 0.33, -0.12, -0.95) if s < 0 else (0.82, -0.46, -0.39)
                )
                world["Forearm" + side] = point(
                    "Forearm" + side, (-0.19, -0.2, -0.96) if s < 0 else (0.21, -0.34, 0.94)
                )
                world["Hand" + side] = palm(
                    side,
                    (-0.17, -0.19, -0.99) if s < 0 else (-0.08, -0.1, 0.99),
                    (1, 0, 0) if s < 0 else (0, -1, 0),
                )
        if frame == 97:
            for s, side in pose_sides:
                world["UpperArm" + side] = point("UpperArm" + side, (s * 0.24, -0.075, -0.97))
                world["Forearm" + side] = point("Forearm" + side, (s * 0.285, -0.12, -0.95))
                world["Hand" + side] = palm(side, (s * 0.08, -0.015, -1), (-s, -0.33, 0))
        for s, side in pose_sides:
            hand = arm.pose.bones["Hand" + side]
            hand["Grip"] = 1.0 if frame in (25, 49) else (0.25 if frame == 97 else 0.0)
            hand.keyframe_insert(data_path='["Grip"]', frame=frame, group=hand.name)
        scene.timeline_markers.new(label, frame=frame)
        for b in arm.pose.bones:
            rest = b.bone.matrix_local.to_quaternion()
            parent = world.get(b.parent.name, Quaternion()) if b.parent else Quaternion()
            q = rest.inverted() @ parent.inverted() @ world.get(b.name, Quaternion()) @ rest
            b.rotation_mode = "QUATERNION"
            if q.w < 0:
                q.negate()
            b.rotation_quaternion = q
            b.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=b.name)
    arm.animation_data.action.name = "Minase | Pose samples"
    scene.frame_end = 97
    scene.frame_set(1)


def guides():
    from mathutils import Euler

    # Image empties only appear on axis in orthographic viewport, behind meshes.
    for view, cx, top, bottom, rot in [
        ("front", 284, 9, 1015, (pi / 2, 0, 0)),
        ("side", 759, 9, 1015, (pi / 2, 0, pi / 2)),
    ]:
        img = bpy.data.images.load(str(REFERENCE), check_existing=True)
        if not img.packed_file:
            img.pack()
        scale = 1.65 / (bottom - top)
        ob = bpy.data.objects.new("Guide | " + view, None)
        groups["Guides"].objects.link(ob)
        ob.empty_display_type = "IMAGE"
        ob.data = img
        ob.empty_display_size = img.size[0] * scale
        ob.rotation_euler = Euler(rot)
        offset = (img.size[0] / 2 - cx) * scale
        h = (bottom - img.size[1] / 2) * scale
        ob.location = (offset, 0.5, h) if view == "front" else (-1, offset, h)
        ob.empty_image_depth = "BACK"
        ob.show_empty_image_orthographic = True
        ob.show_empty_image_perspective = False
        ob.show_empty_image_only_axis_aligned = True
        ob.color = (1, 1, 1, 0.52)
        ob.use_empty_image_alpha = True
        ob.hide_render = ob.hide_select = True


def studio():
    ink()
    camera()
    for name, vec, strength in [("Key", (-0.38, -0.68, 0.625), 3.05), ("Fill", (0.5, 0.7, 0.4), 0.62)]:
        light = bpy.data.lights.new(name, "SUN")
        light.energy = strength
        light.angle = 0.16
        ob = bpy.data.objects.new(name, light)
        ob.rotation_euler = Vector(vec).to_track_quat("Z", "Y").to_euler()
        groups["Studio"].objects.link(ob)
        ob.location = vec
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_rotation = (sqrt(0.5), sqrt(0.5), 0, 0)
                space.region_3d.view_perspective = "ORTHO"
                space.region_3d.view_distance = 3.0
                space.region_3d.view_location = (0, 0, 0.82)
                space.shading.color_type = "MATERIAL"
                if screen.name == "Layout":
                    space.shading.type = "MATERIAL"
                    space.shading.use_scene_lights = True
                    space.shading.use_scene_world = True
                space.overlay.show_overlays = False


def render_tests(use_eevee=False):
    if use_eevee:
        scene.eevee.taa_render_samples = 5
        scene.render.compositor_device = "CPU"
    else:
        select_cpu()
        scene.cycles.samples = 6
    scene.frame_set(1)
    proof("turn", [0, 45, 90, 180], 1050, 625, 1300)
    scene.frame_set(97)
    proof("standing", [0, 90, 180], 960, 625, 1280)
    # Match the reference crop from row 70 to 410, including the belt.
    scale = 1226 / 1006
    proof("torso", [0, 90], 800, 12 + (240 - 9) * scale, 340 * scale)
    for frame, angle, detail in [(25, 68, 90), (49, -22, -52), (73, 0, 30)]:
        scene.frame_set(frame)
        proof(f"pose{frame}_", [angle], 960, 625 if frame == 73 else 505, 1300 if frame == 73 else 1050)
        proof(f"detail{frame}_", [detail], 760, 285, 440)


def sheets(out):
    """Assemble unretouched renders at matching scales alongside the source."""
    from subprocess import check_output

    from PIL import Image, ImageDraw, ImageFont, ImageOps

    out.mkdir(exist_ok=True, parents=True)
    font = ImageFont.truetype(check_output(["fc-match", "-f", "%{file}", "Noto Sans CJK JP"]).decode(), 28)
    paper, ink, line = "#f4f5f8", "#222d47", "#d4dae3"

    def label(canvas, x, y, title):
        ImageDraw.Draw(canvas).text((x, y), title, fill=ink, font=font, anchor="mm")

    def save(canvas, path):
        canvas.save(path, quality=96, subsampling=0)

    def read(stem):
        return Image.open(WORK / (stem + ".png")).convert("RGBA")

    def place(canvas, img, x, y):
        canvas.paste(img, (x - img.width // 2, y - img.height // 2), img)

    sizes = (970, 750, 380, 970)
    turn = Image.new("RGB", (sum(sizes), 1110), paper)
    for i, title in enumerate(["正面", "斜め", "横", "後ろ"]):
        x = sum(sizes[:i]) + sizes[i] // 2
        place(turn, read(f"turn{i}"), x, 525)
        label(turn, x, 1064, title)
    save(turn, WORK / "minase3d_turn_v3.jpg")

    # 1006 px in the original and 1226 units in the model represent 1.65 m.
    ref = Image.open(REFERENCE).convert("RGB")
    compare = Image.new("RGB", (2280, 1610), "white")
    draw = ImageDraw.Draw(compare)
    draw.rectangle((0, 0, 2279, 79), fill=paper)
    label(compare, 570, 39, "水無瀬　／　参考の三面図")
    label(compare, 1710, 39, "水無瀬　／　3D モデル　v3")
    for i, cx in enumerate((284, 759, 1253)):
        figure = ref.crop((cx - 190, 0, cx + 190, 1024)).resize((348, 938), Image.Resampling.LANCZOS)
        x = 190 + 380 * i
        compare.paste(figure, (x - 174, 91))
        place(compare, read(f"standing{i}"), x + 1140, 560)
        if i < 2:
            upper_body = ref.crop((cx - 170, 70, cx + 170, 410)).resize((570, 570), Image.Resampling.LANCZOS)
            compare.paste(upper_body, (i * 570, 1040))
            torso = read(f"torso{i}").resize((570, 570), Image.Resampling.LANCZOS)
            place(compare, torso, 1425 + i * 570, 1325)
    draw.line((1140, 0, 1140, 1610), line, 2)
    draw.line((0, 1040, 2280, 1040), line, 2)
    save(compare, out / "minase3d_compare_v3.jpg")

    poses = Image.new("RGB", (1740, 1520), paper)
    for i, (frame, title) in enumerate([(25, "運転"), (49, "横を向く"), (73, "左手を上げる")]):
        img = read(f"pose{frame}_0")
        img = ImageOps.contain(img.crop(img.getbbox()), (550, 820), Image.Resampling.LANCZOS)
        x = 290 + 580 * i
        place(poses, img, x, 443)
        label(poses, x, 899, title)
        detail = read(f"detail{frame}_0").resize((550, 550), Image.Resampling.LANCZOS)
        poses.paste("white", (x - 275, 950, x + 275, 1500))
        place(poses, detail, x, 1225)
    save(poses, HERE / "minase_poses_v3.jpg")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--preview", choices=["cycles", "eevee"], help="Render test plates after saving")
    args.add_argument("--load", action="store_true", help="Use an existing minase.blend for the test")
    args.add_argument("--sheets", type=Path, metavar="DIR", help="Make v3 JPEG sheets from preview PNGs")
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    opts = args.parse_args(argv)
    if opts.sheets and not opts.preview:
        sheets(opts.sheets)
        return
    path = HERE / "minase.blend"
    global scene
    if opts.load:
        bpy.ops.wm.open_mainfile(filepath=str(path))
        scene = bpy.context.scene
    else:
        init()
        palette()
        head()
        hair()
        upper()
        hands()
        lower()
        stats()
        arm = rig()
        guides()
        studio()
        scene.eevee.taa_render_samples = 32
        scene.render.filepath = "//minase_"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.context.view_layer.update()
        print("Bones", len(arm.data.bones))
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    if opts.preview:
        render_tests(opts.preview == "eevee")
    if opts.sheets:
        sheets(opts.sheets)


if __name__ == "__main__":
    main()
