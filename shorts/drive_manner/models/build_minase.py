"""Rebuild Minase with bpy 5.3. Run with python3, from any working directory.
All profile coordinates use front.png pixels relative to the centre x.
Depth is positive behind her. Vertical coordinates increase towards the soles.
"""

import argparse
import sys
from itertools import pairwise
from math import copysign, cos, exp, pi, radians, sin, sqrt
from pathlib import Path

import bpy  # isort: skip
import bmesh  # isort: skip
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "minase3d"
WORK = HERE.parent / ".work" / "minase"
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
        "Winter coat",
        "Skirt",
        "Boots and tights",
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
    for pos, c in [(0.09, dark), (0.15, mid), (0.42, mid), (0.51, light)]:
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
        ("Wool", "eed8bf", "e6cdb3", "c9aa94", "715146"),
        ("Lapels", "f4dfc8", "ecd4bc", "d0b29b", "8f6c58"),
        ("Cashmere", "fff7eb", "f7eade", "dfcdbc", "b19885"),
        ("Pleats", "343951", "2b3049", "202339", "141526"),
        ("Hosiery", "4f4950", "433e45", "332f38", "201c24"),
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
        ("Linen", "d3bba5"),
        ("Seam", "a3816d"),
        ("Fold", "74584b"),
        ("Stitch", "926957"),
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


def seam(name, pts, mat="Seam", r=0.62, k=2):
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
    (132, 60.8, -63.5, 68),
    (142, 59, -64.4, 64),
    (151, 56, -64.4, 59),
    (158, 53, -63, 51),
    (164, 50, -62.8, 43),
    (170, 46, -62, 32),
    (176, 41, -61.4, 18),
    (182, 34, -59, 2),
    (189, 23, -57, -17),
    (196, 10, -54, -37),
    (199.5, 2, -51, -48),
]
skull_xyz = spline(skull, 3).T


def face_y(x, h):
    hh, w, f, b = skull_xyz
    w, f, b = [np.interp(h, hh, a) for a in [w, f, b]]
    c = (b + f) / 2
    power = 2.38 if h < 154 else max(2, 2.38 - (h - 154) * 0.013)
    depth = (1 - min(abs(x) / w, 1) ** power) ** (1 / power)
    nose = (
        7.2 * exp(-(((h - 151) / 6.5) ** 2))
        + 4 * exp(-(((h - 144) / 12) ** 2))
        + 3 * exp(-(((h - 163) / 9) ** 2))
    ) * exp(-((x / 8.2) ** 2))
    lip = 1.1 * exp(-(((h - 173) / 3.5) ** 2) - (x / 11) ** 2)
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
        orb("Ear" + side, (s * 59, 10, 141), (8, 12, 18), "Porcelain", 16, 10)
        orb("Concha" + side, (s * 65, 8, 142), (2.6, 5.4, 8.5), "Ear")
        tube(
            "Helix" + side,
            [
                (s * 64, 1, 147, 1),
                (s * 66, 2, 135, 1.8),
                (s * 66, 12, 131, 2),
                (s * 66, 16, 139, 1.4),
                (s * 65, 12, 144, 0.6),
            ],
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
        [(157, 26, 28, 11), (183, 23, 25, 8), (208, 24, 26, 6), (230, 31, 34, 5)],
        "Porcelain",
        32,
    )
    section, binding = "Jewelry", "Head"
    for s, side in pose_sides:
        x = s * 55
        orb("Stud" + side, (s * 57, 0.5, 158), (3.4, 3.4, 3.4), "Gold")
        tube("Chain" + side, [(s * 57, 0.5, 158), (x, -3, 163), (x, -4, 168)], 0.84, "Gold")
        path = [
            (x, -4, 166),
            (x + 5.4, -4 + 2.5 * s, 178),
            (x, -4, 189),
            (x - 5.4, -4 - 2.5 * s, 178),
            (x, -4, 166),
        ]
        tube("Bezel" + side, path, 0.87, "Gold", 6, 1)
        rows(
            "Blue drop" + side,
            [
                [
                    (x + r * sin(t), -4 - r * 0.76 * cos(t) + 0.46 * r * sin(t) * s, h)
                    for t in np.arange(8) * TAU / 8
                ]
                for h, r in [(167, 0.1), (176, 4.3), (179, 4.4), (188, 0.15)]
            ],
            "Sapphire",
            smooth=False,
        )
        orb("Catchlight" + side, (x - 1, -7.1, 176), (1, 0.48, 1.6), "Sky", 8, 5)


def fringe(name, knots, mat, glint=0):
    # A flattened lock with varying cross section and a sweep around the temple.
    path = spline(knots, 4)
    path[:, 1] += np.maximum(0, -path[:, 1] - 70) * 0.46 * np.clip((path[:, 2] - 74) / 35, 0, 1)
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
        for j, (u, start, end) in enumerate(
            [(-0.41, -4, 4), (-0.17, -2, 7), (0.12, -7, 2), (0.28, -3, 4)]
        ):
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
    for u in np.linspace(0.018, 1, 17):
        ring = []
        for t in np.arange(56) * TAU / 56:
            stop = 1.92 - 0.82 * max(cos(t), 0) ** 0.95 - 0.29 * exp(-(((cos(t) + 0.08) / 0.31) ** 2))
            a = u * stop
            ring.append((76 * sin(t) * sin(a), 5 - 86 * cos(t) * sin(a), 106 - 91 * cos(a)))
        grid.append(ring)
    rows("Crown", grid, "Raven", True, False)
    # Shoulder-length transition into individual, waist-length tapered locks.
    binding = "hair"
    # h, half span, side depth, relief to rear, thickness
    shell = [
        (13, 3, 0, 4, 1),
        (19, 28, 0, 32, 4),
        (37, 51, -2, 62, 7),
        (65, 70, -1, 83, 8),
        (98, 78, 14, 78, 10),
        (125, 79, 33, 60, 13),
        (165, 79, 38, 56, 17),
        (208, 81, 25, 71, 18),
        (282, 89, 38, 64, 16),
        (360, 99, 32, 75, 19),
        (416, 104, 28, 82, 23),
        (454, 101, 31, 75, 18),
        (480, 94, 42, 54, 10),
        (503, 80, 56, 20, 0.3),
    ]
    for i in range(-7, 8):
        frac = i / 7
        terminal = 505 - 38 * abs(frac) ** 1.6 + 5 * sin(4 * i)
        grid = []
        path = []
        for h, w, y, d, th in spline(shell, 2):
            a = max(0, (h - 395) / 108)
            b = max(0, (h - 428) / 75)
            center = frac * 1.49 + 0.036 * sin(i * 7 + h * 0.012) + 0.034 * sin(i * 3 + h * 0.021) * a
            center *= 1 - 0.23 * a**3
            center -= copysign(min(0.155, abs(center) * 0.93), center) * a**4
            span = (0.125 + 0.008 * sin(i * 4)) * (1 - 0.99 * b**3.4)
            zz = h + (terminal - 503) * a * a
            ring = []
            for t in np.arange(10) * TAU / 10:
                ang = center + sin(t) * span
                x = w * sin(ang)
                off = 0.8 * sin(i * 2 + 0.01 * h)
                dep = y + d * cos(ang) + off
                strength = th * (0.72 + 0.28 * cos(ang))
                x += strength * signpow(cos(t), 0.7) * sin(ang) * 0.39
                dep += strength * signpow(cos(t), 0.74) * (0.85 + 0.15 * cos(ang)) - 0.58 * th
                ring.append((x, dep, zz))
            path.append((*ring[0], 0.52))
            grid.append(ring)
        rows(f"Long lock {i + 8:02d}", grid, ["Jet", "Raven", "Jet", "Silk", "Raven"][i % 5])
        if i % 2 == 0:
            seam("Hair filament", [(x + 1, y + 0.35, z, 0.38) for x, y, z, r in path[6:]], "Raven", k=1)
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
                    a = frac * 1.49 + 0.036 * sin(i * 7 + z * 0.012) + 0.033 * (j - 1)
                    glint.append(((w + th * 0.36) * sin(a), y + d * cos(a) + th * 0.41 + 1, z, r))
                tube("Back shine", glint, 1, "Lustre", 4, 1, 0.42, (1, 0, 0))
    binding = "Head"
    for s in (-1, 1):

        def mirror(points, s=s):
            return [(x * s, y, h, w, d, slope * s) for x, y, h, w, d, slope in points]

        fringe(
            "Temple",
            mirror(
                [
                    (4, -18, 17, 4, 4, 0),
                    (35, -44, 37, 12, 10, 0.4),
                    (57, -48, 68, 12, 11, 0.97),
                    (68, -31, 93, 9, 12, 1.3),
                    (72, 0, 112, 6, 9, 1.5),
                    (73, 30, 123, 0.25, 0.25, 1.1),
                ]
            ),
            "Jet",
            60,
        )
        fringe(
            "Cheek lock",
            mirror(
                [
                    (7, -25, 20, 4, 4, 0.12),
                    (27, -54, 36, 9, 7, 0.3),
                    (45, -65, 61, 10, 6, 0.58),
                    (53, -58, 91, 7, 6, 0.6),
                    (55, -48, 121, 5, 5, 0.72),
                    (51, -43, 143, 2, 2, 0.6),
                    (42, -48, 157, 0.1, 0.15, 0),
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
                    (60, -41, 102, 4, 6, 0.98),
                    (59, -32, 136, 2.1, 2, 0.83),
                    (54, -33, 150, 1.2, 1.5, 1),
                    (46, -41, 165, 0.1, 0.1, 0.3),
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
        tube(
            "Outer wisp",
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (72, 28, 135, 0.6),
                    (79, 29, 205, 2.1),
                    (91, 25, 301, 2.6),
                    (110, 35, 393, 2.2),
                    (113, 49, 445, 1.6),
                    (103, 64, 477, 0.15),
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


# Heights follow front.png and depth follows side.png with shoulder at y=5.
coat_stations = [
    (213, 37, 35, 5),
    (219, 56, 43, 4),
    (228, 84, 55, 3),
    (234, 96, 58, 3),
    (255, 96, 64, 0),
    (286, 92, 74, -9),
    (308, 88, 77, -15),
    (325, 84, 75, -18),
    (362, 72, 63, -19),
    (400, 66, 53, -25),
    (420, 69, 55, -23),
    (455, 84, 69, -17),
    (501, 103, 81, -12),
    (536, 115, 87, -10),
    (551, 117, 88, -10),
    (555, 116, 87, -10),
]
coat_curve = spline(coat_stations, 3).T


def surface(x, h):
    hh, w, d, y = coat_curve
    w, d, y = [np.interp(h, hh, a) for a in [w, d, y]]
    return y - d * max(0, 1 - (abs(x) / w) ** 2.32) ** (1 / 2.32)


def panel(name, points, mat, edge="Fold", div=9, steps=3):
    # Ruled panel between two piecewise-linear edges on the coat.
    grid = []
    for row, nxt in pairwise(points):
        for t in np.arange(steps) / steps:
            a, b, h, ofs = np.array(row) * (1 - t) + np.array(nxt) * t
            grid.append([(x, surface(x, h) - ofs * 0.55, h) for x in np.linspace(a, b, div)])
    a, b, h, ofs = points[-1]
    grid.append([(x, surface(x, h) - ofs * 0.55, h) for x in np.linspace(a, b, div)])
    # Back the lapels with fabric down to the wool surface in profile.
    outline = [p[0] for p in grid] + grid[-1][1:] + [p[-1] for p in grid[-2::-1]] + grid[0][-2::-1]
    rows(name, grid, mat, False, False)
    rows(
        "Facing",
        [outline, [(x, surface(x, z) + 0.55, z) for x, y, z in outline]],
        mat,
        False,
        False,
        False,
    )
    if edge:
        seam(
            "Piping",
            [
                (x, y - 0.3, z)
                for x, y, z in ([p[0] for p in grid] + grid[-1][1:] + [p[-1] for p in grid[-2::-1]])
            ],
            edge,
            0.72,
            1,
        )


def coat():
    global section, binding
    section, binding = "Winter coat", "torso"
    loft(
        "Princess coat",
        coat_stations,
        "Wool",
        56,
        3,
        2 / 2.32,
        lambda x, y, h, t: (x, y, h - 6 * sin(t) ** 2 * max(0, (h - 490) / 65)),
    )
    # Rolled knitted collar with vertical ribs
    neck = [
        (197, 29, 31, 5),
        (199, 33, 33, 5),
        (205, 34, 35, 4),
        (216, 32, 42, 2),
        (232, 34, 56, -4),
        (238, 34, 60, -5),
        (240, 32, 60, -5),
    ]
    loft("Rollneck", neck, "Cashmere", 56, 2)
    for t in np.arange(26) * TAU / 26:
        seam(
            "Collar rib",
            [(w * sin(t), y - d * cos(t) - 0.1, h) for h, w, d, y in neck],
            "Linen",
            0.48,
            2,
        )
    seam(
        "Rollneck edge",
        [(33.5 * sin(t), -5 - 60 * cos(t), 239) for t in np.linspace(-1.2, 1.2, 24)],
        "Seam",
        0.64,
        1,
    )
    panel(
        "Merino bib",
        [(-30, 30, 215, 2), (-33, 33, 231, 2), (-31, 31, 248, 2), (-19, 19, 274, 2), (-1, 1, 308, 2)],
        "Cashmere",
        None,
        16,
        6,
    )
    for i in range(-4, 5):
        x = i * 6.6
        seam(
            "Rib knit",
            [(x, surface(x, h) - 1.32, h) for h in np.linspace(216, 305 - abs(x) * 2.24, 22)],
            "Linen",
            0.48,
            1,
        )
    for s in (-1, 1):
        panel(
            "Collar leaf",
            [
                (25 * s, 29 * s, 214, 4),
                (26 * s, 51 * s, 225, 4),
                (31 * s, 68 * s, 253, 4),
                (47 * s, 67 * s, 255, 4),
            ],
            "Lapels",
            None,
            11,
            8,
        )
        p = [(29, 214), (51, 225), (68, 253), (67, 255), (45, 254)]
        p = [np.array(a) * (1 - t) + np.array(b) * t for a, b in pairwise(p) for t in np.arange(6) / 6]
        seam("Collar stay", [(s * x, surface(x, z) - 2.6, z) for x, z in p], "Fold", 0.86, 1)
        end = (14, 336) if s < 0 else (5, 320)
        panel(
            "Notched lapel",
            [
                (s * 30, s * 31, 239, 6),
                (s * 25, s * 47, 252, 6),
                (s * 17, s * 65, 268, 6),
                (s * 4, s * 33, 298, 5.5),
                (end[0] - 0.5, end[0] + 0.5, end[1], 5),
            ],
            "Lapels",
            "Fold",
            10,
            5,
        )
        p = [(83, 270), (69, 289), (56, 314), (49, 349), (47, 397), (54, 445), (65, 499), (73, 551)]
        path = spline(p, 5)
        seam("Princess seam", [(s * x, surface(x, h) - 0.36, h) for x, h in path], "Seam", 0.53, 1)
        # Welt pocket
        grid = []
        for h in (454, 456, 459, 462, 464):
            grid.append(
                [
                    (s * x, surface(x, z) - 1.5, z)
                    for x in np.linspace(38, 80, 11)
                    for z in [h - (x - 38) * 0.073]
                ]
            )
        rows("Welt pocket", grid, "Lapels", False, False)
        for j in [0, 2, -1]:
            seam("Welt", grid[j], "Fold" if j != 2 else "Seam", 0.68, 1)
        for j in (0, -1):
            seam("Bar tack", [line[j] for line in grid], "Fold", 0.68, 1)
    seam("Overlap", [(14, surface(14, h) - 0.54, h) for h in np.linspace(335, 554, 32)], "Fold", 1, 1)
    for h in (345, 400, 455):
        y = surface(0, h) + 1
        seam("Buttonhole", [(-14, y - 1, h), (1, y - 1, h)], "Fold", 1, 1)
        orb("Horn button", (0, y - 4, h), (8.4, 4, 8.4), "Leather", 20, 10)
        tube(
            "Button rim",
            [(6 * cos(t), y - 7, h + 6 * sin(t)) for t in np.linspace(0, TAU, 17)],
            0.76,
            "Sole",
            5,
            1,
        )
        for j in [-1, 1]:
            orb("Thread", (j * 1.7, y - 8, h), (1, 0.5, 1), "Sole", 8, 4)
    seam(
        "Coat hem",
        [
            (x, y, h)
            for t in np.linspace(0, TAU, 97)
            for x, y, h in [
                (
                    116.8 * signpow(sin(t), 2 / 2.32),
                    -10 - 87.8 * signpow(cos(t), 2 / 2.32),
                    554 - 6 * sin(t) ** 2,
                )
            ]
        ],
        "Fold",
        0.82,
        1,
    )
    for s, side in pose_sides:
        binding = "arm" + side
        profile = [
            (65, 20, 23, 4, 262),
            (79, 37, 38, 4, 265),
            (96, 41, 39, 5, 267),
            (111, 39, 37, 5, 267),
            (130, 36, 34, 4, 268),
            (153, 34, 31, 3, 269),
            (198, 31, 29, 2, 270),
            (226, 30, 28, 1, 270),
            (239, 30, 29, 0, 270),
            (255, 29, 28, 0, 270),
            (268, 31, 29, 0, 270),
            (284, 31, 29, 0, 270),
            (372, 29, 27, 0, 271),
            (410, 29, 27, 0, 271),
            (413, 28, 26, 0, 271),
        ]
        grid = []
        for x, ry, rz, y, h in spline(profile, 3):
            ring = []
            for t in np.arange(28) * TAU / 28:
                # Slight diagonals in the wool at the elbow and shoulder
                fold = sum(
                    amp * exp(-(((x - peak - slope * sin(t)) / sigma) ** 2))
                    for amp, peak, slope, sigma in [
                        (3, 120, -21, 5),
                        (-2, 130, -22, 6),
                        (2, 149, -16, 6),
                        (-2.5, 168, -18, 9),
                        (1.8, 231, 11, 5),
                        (-1.5, 247, 12, 4),
                        (1.5, 259, 9, 5),
                    ]
                )
                ring.append((s * x, y - (ry + fold) * cos(t), h + (rz + fold) * sin(t)))
            grid.append(ring)
        rows("Sleeve" + side, grid, "Wool")
        for ring in (grid[6], grid[-2]):
            seam("Sleeve topstitch", ring + [ring[0]], "Seam", 0.67, 1)
        tube(
            "Knit cuff" + side,
            [(s * x, 0, 267, r) for x, r in [(408, 20), (411, 21), (419, 20), (421, 18)]],
            1,
            "Cashmere",
            24,
            2,
        )
        for t in np.arange(16) * TAU / 16:
            seam(
                "Cuff rib",
                [(s * x, -r * cos(t), 267 + r * sin(t)) for x, r in [(412, 21), (419, 20)]],
                "Linen",
                0.52,
                1,
            )


def hands():
    global section, binding
    section = "Hands"
    for s, side in pose_sides:
        binding = "Hand" + side
        grid = []
        for x, w, d, y, h in spline(
            [
                (414, 15, 10, 0, 266),
                (426, 16, 11, 0, 266),
                (445, 23, 14, 0, 267),
                (462, 26, 14, 0, 267),
                (474, 25, 11, 1, 266),
                (483, 22, 8, 1, 265),
            ],
            2,
        ):
            grid.append(
                [
                    (s * x, y + w * signpow(cos(t), 0.8), h + d * signpow(sin(t), 0.8))
                    for t in np.arange(18) * TAU / 18
                ]
            )
        rows("Palm" + side, grid, "Porcelain")
        for j, (y, length, r) in enumerate([(-17, 60, 6.5), (-4, 65, 6.7), (9, 59, 6.2), (21, 47, 5.1)]):
            pts = [
                (s * (477 + length * t), y * (0.93 + t * 0.33), 265 + t * 2 + t * t * 3 + j * 0.8, r * a)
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
                (s * (477 + length * 0.874), y * 1.22, 269 + j * 0.8 - r * 0.73),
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
    pleats = 16
    for h, w, d, y, amp in spline(
        [
            (449, 69, 50, -12, 2),
            (497, 89, 65, -12, 2),
            (530, 102, 75, -10, 3),
            (553, 111, 81, -9, 5),
            (585, 120, 88, -7, 8),
            (627, 131, 95, -6, 10),
            (680, 146, 103, -4, 13),
            (730, 159, 111, -3, 15),
            (780, 171, 119, -2, 17),
            (820, 181, 128, -1, 19),
            (866, 192, 138, -1, 21),
            (889, 195, 140, 0, 22),
            (893, 195, 140, 0, 22),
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
                (0.82, 1),
                (0.94, 0.62),
                (0.99, 0.18),
            ]:
                t = (i + u + 0.12) * TAU / pleats
                fold = amp * (f + 0.025 * sin(3 * t))
                hem = max(0, (h - 680) / 213) * (-7 * sin(t) ** 2 - 5 * f)
                ring.append(((w - fold) * sin(t), y - (d - fold) * cos(t), h + hem))
        grid.append(ring)
    skirt = rows("Knife pleats", grid, "Pleats", True, False)
    skirt.data.materials.append(mats["Hem"])
    for p in skirt.data.polygons:
        if p.index % 10 in (5, 6):
            p.material_index = 1
            p.use_smooth = False
    seam("Turned hem", grid[-1] + grid[-1][:1], "Hem", 1, 1)
    section = "Boots and tights"
    for s, side in pose_sides:
        binding = "leg" + side
        loft(
            "Tights" + side,
            [
                (h, w, d, y, s * x)
                for h, w, d, y, x in [
                    (481, 43, 50, -6, 46),
                    (532, 50, 61, -6, 50),
                    (626, 49, 60, -5, 52),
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
            "Hosiery",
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
        v = ease(h, 135, 315)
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
        if abs(x) < 150:
            return pair("Chest", "UpperArm" + side, ease(abs(x), 66, 121))
        return pair("UpperArm" + side, "Forearm" + side, ease(abs(x), 210, 288))
    if tag.startswith("leg"):
        side = tag[-2:]
        if h < 705:
            return pair("Hips", "Thigh" + side, ease(h, 475, 560))
        if h < 1000:
            return pair("Thigh" + side, "Shin" + side, ease(h, 780, 859))
        return pair("Shin" + side, "Foot" + side, ease(h, 1050, 1145))
    return {tag: 1}


def seated_pleats():
    """Corrective cloth morph. Counter-rotate target stations over the knees.
    Driven by Skirt's local bend so editing the pose also updates the hem.
    """
    # h, width, depth in rest, centre in rest, seated width,
    # front/back depth, front/back height
    section_map = np.array(
        [
            (547, 109, 80, -9, 108, -77, 31, 463, 595),
            (585, 120, 88, -7, 114, -109, -36, 466, 612),
            (625, 131, 94, -6, 118, -154, -87, 480, 628),
            (680, 146, 103, -4, 119, -211, -152, 502, 640),
            (732, 159, 111, -3, 120, -269, -208, 528, 650),
            (780, 171, 119, -2, 120, -321, -251, 550, 657),
            (820, 182, 129, -2, 121, -346, -252, 588, 666),
            (858, 190, 137, -1, 124, -358, -252, 636, 677),
            (893, 195, 140, 0, 127, -364, -261, 700, 704),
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
            if bindings[ob] != hand.name or ob.name.startswith("Palm"):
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
        ("front", 627, 12, 1238, (pi / 2, 0, 0)),
        ("side", 627, 9, 1233, (pi / 2, 0, pi / 2)),
    ]:
        img = bpy.data.images.load(str(ART / f"{view}.png"))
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
    proof("portrait", [0, 45, 90], 450, 124, 246)
    for frame, angle in [(25, 73), (49, 36), (73, 0)]:
        scene.frame_set(frame)
        proof(f"pose{frame}_", [angle], 760, 625 if frame == 73 else 500, 1300 if frame == 73 else 1050)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--preview", choices=["cycles", "eevee"], help="Render test plates after saving")
    args.add_argument("--load", action="store_true", help="Use an existing minase.blend for the test")
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    opts = args.parse_args(argv)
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
        coat()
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


if __name__ == "__main__":
    main()
