"""Build Kanamori. Run with Blender's bpy 5.3.
Front is -Y, +X is the actor's left. Heights in the profiles increase
downwards, on the same 1226-unit drawing grid as Minase.
"""

import argparse
import sys
from math import atan2, copysign, cos, exp, pi, radians, sin, sqrt
from pathlib import Path
from time import perf_counter

import bpy  # isort: skip
import bmesh  # isort: skip
import numpy as np
from mathutils import Quaternion, Vector

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art" / "kanamori3d"
WORK = HERE.parent / ".work" / "kanamori"
HEIGHT = 1.84
UNIT = HEIGHT / 1226
MODEL = HERE / "kanamori.blend"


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
        "Snakeskin",
        "Shirt",
        "Slacks and shoes",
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
        [
            (h - z * cos(t), x * sin(t), y * sin(t), b, a)
            for t in np.linspace(0.025, pi - 0.025, m + 1)
        ],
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
                Vector(p[:3])
                + u * (max(0.01, p[3]) * cos(t))
                + v * (max(0.01, p[3]) * flat * sin(t))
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
        if not tree or "CPU light" not in tree.nodes or "EEVEE light" not in tree.nodes:
            continue
        nodes = tree.nodes
        tree.links.new(
            nodes["CPU light"].outputs["Value"], nodes["Ink and cel"].inputs[0]
        )
        tree.nodes.remove(nodes["EEVEE light"])


def open_hands():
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
        rows("Palm" + side, grid, "Skin")
        for j, (y, length, r) in enumerate(
            [(-17, 60, 6.5), (-4, 65, 6.7), (9, 59, 6.2), (21, 47, 5.1)]
        ):
            pts = [
                (
                    s * (477 + length * t),
                    y * (0.93 + t * 0.33),
                    265 + t * 2 + t * t * 3 + j * 0.8,
                    r * a,
                )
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
            tube(f"Digit {j}{side}", pts, 1, "Skin", 10, 2, 1.04, (0, 1, 0))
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
            "Skin",
            12,
            3,
        )
        orb("Thumbnail" + side, (s * 498, -37, 268), (5.8, 4, 1.3), "Ear", 8, 5)


def ease(x, start, end):
    t = min(1, max(0, (x - start) / (end - start)))
    return t * t * (3 - 2 * t)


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
    tree = bpy.data.node_groups.new("Kanamori | Outline", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(
        name="Image", in_out="OUTPUT", socket_type="NodeSocketColor"
    )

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


def camera(angle=0, h=625, size=1320, focus_y=0):
    cam = scene.camera
    if not cam:
        cam = bpy.data.objects.new(
            "Kanamori • Ortho", bpy.data.cameras.new("Sheet camera")
        )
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


def studio():
    ink()
    camera()
    for name, vec, strength in [
        ("Key", (-0.38, -0.68, 0.625), 3.05),
        ("Fill", (0.5, 0.7, 0.4), 0.62),
    ]:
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
                space.region_3d.view_location = (0, 0, 0.91)
                space.shading.color_type = "MATERIAL"
                if screen.name == "Layout":
                    space.shading.type = "MATERIAL"
                    space.shading.use_scene_lights = True
                    space.shading.use_scene_world = True
                space.overlay.show_overlays = False


def layer(name, bone):
    global section, binding
    section, binding = name, bone


def setup():
    init()
    for row in [
        ("Skin", "ffc399", "f4af83", "ce815e", "793f36"),
        ("Ear", "e59670", "cb7758", "a55640"),
        ("Ruby", "c93646", "a82537", "701c2c", "421523"),
        ("Rever", "ed4955", "c73046", "891d34", "4a1826"),
        ("Merlot", "73182b", "531329", "370f1d"),
        ("Onyx", "303039", "22222b", "16151d", "100e15"),
        ("Satin", "45444d", "2e2c36", "1c1a23", "0d0c12"),
        ("Worsted", "444350", "343340", "22212d", "151420"),
        ("Calfskin", "302d37", "211e28", "100f18", "0a080d"),
        ("Gleam", "74717d", "53505a", "35323d"),
        ("Auburn", "a94021", "802816", "4c1b19", "341518"),
        ("Copper", "c95627", "983016", "611b12", "3d1914"),
        ("Roots", "54251e", "421c1a", "281619", "221116"),
        ("Beard", "48221b", "32191a", "211217", "1c1014"),
        ("Gold", "ffe28a", "e5a033", "9d521a", "753813"),
        ("Bronze", "be7921", "a15b19", "74360e"),
        ("Dial", "24304a", "182339", "0f1323"),
        ("Ink", "15121b"),
        ("Seam", "461023"),
        ("Hem", "242030"),
        ("Hairline", "371416"),
        ("Honey", "f99149"),
        ("Shine", "fffae0"),
        ("Thread", "e8595d"),
        ("Crease", "b46b50"),
    ]:
        paint(*row)
    for m in ("Ruby", "Rever"):
        scales(m)


def scales(name):
    """Intersecting arcs on the rest garment. Bend with the cloth during poses."""
    tree = mats[name].node_tree
    link = tree.links.new

    def node(kind, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    def calc(op, a, b, x, y):
        n = node("Math", x, y)
        n.operation = op
        for inp, v in zip(n.inputs, [a, b]):
            if isinstance(v, (int, float)):
                inp.default_value = v
            else:
                link(v, inp)
        return n.outputs[0]

    uv = node("Attribute", -1520, -540)
    uv.attribute_name = "Scales"
    sep = node("SeparateXYZ", -1300, -540)
    link(uv.outputs["Vector"], sep.inputs[0])
    u, v, _ = sep.outputs
    wave = calc("COSINE", u, 0, -1100, -500)
    bend = calc(
        "MULTIPLY", calc("MULTIPLY", wave, wave, -1250, -810), 0.47, -1090, -850
    )
    arc = calc("COSINE", calc("ADD", v, bend, -1080, -1090), 0, -920, -720)
    pattern = calc("ADD", wave, arc, -910, -500)
    edges = calc("ABSOLUTE", pattern, 0, -730, -500)
    # Dark edges, a fine reflected rim, two tones inside the scales.
    r = node("ValToRGB", -485, -520)
    link(calc("MULTIPLY", edges, 0.5, -740, -720), r.inputs[0])
    cr = r.color_ramp
    cr.elements[0].color = color("873847")
    cr.elements[1].color = color("e7bcc2")
    for p, c in [
        (0.085, "b67783"),
        (0.14, "fffefd"),
        (0.21, "f6eeef"),
        (0.7, "f6dddd"),
    ]:
        cr.elements.new(p).color = color(c)
    noise = node("TexNoise", -960, -1020)
    link(uv.outputs["Vector"], noise.inputs[0])
    noise.inputs["Scale"].default_value = 0.058
    noise.inputs["Detail"].default_value = 2
    n = node("ValToRGB", -670, -1040)
    link(noise.outputs["Fac"], n.inputs[0])
    n.color_ramp.elements[0].position = 0.385
    n.color_ramp.elements[0].color = color("9e4959")
    n.color_ramp.elements[1].position = 0.48
    emit = next(n for n in tree.nodes if n.type == "EMISSION")
    src = emit.inputs[0].links[0].from_socket
    for i, factor in enumerate([n, r]):
        mix = node("MixRGB", 400 + i * 200, -410)
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        link(src, mix.inputs[1])
        link(factor.outputs[0], mix.inputs[2])
        src = mix.outputs[0]
    link(src, emit.inputs[0])
    emit.location = (840, 0)
    next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").location = (1040, 0)


def tailor():
    for ob in groups["Snakeskin"].objects:
        if ob.data.materials[0].name not in ("Ruby", "Rever"):
            continue
        # Per-corner UVs put the sleeve seam under the arm. The opening
        # in the jacket lets its pattern continue all the way across the back.
        attr = ob.data.attributes.new("Scales", "FLOAT_VECTOR", "CORNER")
        for poly in ob.data.polygons:
            sleeve = bindings[ob].startswith("arm")
            for i in poly.loop_indices:
                idx = ob.data.loops[i].vertex_index
                x, y, z = ob.data.vertices[idx].co / UNIT
                h = 1238 - z
                if sleeve:
                    t = (idx % 28 - 7) % 28
                    if t == 0 and any((v % 28 - 7) % 28 == 27 for v in poly.vertices):
                        t = 28
                    u, vv = t * TAU * 16 / 28, x * 0.39
                else:
                    u, vv = atan2(x, y) * 49, h * 0.48
                attr.data[i].vector = (u, vv, y * 0.25)


def hands(arm):
    # Preserve the original hand topology and the full curl at Grip=1.
    open_hands()
    for s, side in pose_sides:
        hand = arm.pose.bones["Hand" + side]
        hand["Point"] = 0.0
        hand.id_properties_ui("Point").update(
            min=0.0, max=1.0, description="Keep index finger extended during Grip"
        )
    grips(arm)
    for ob in groups["Hands"].objects:
        side = bindings[ob][-2:]
        s = 1 if side == ".L" else -1
        keys = ob.data.shape_keys
        if ob.name in ("Digit 0" + side, "Nail" + side):
            d = keys.animation_data.drivers[0].driver
            d.variables[0].name = "curl"
            var = d.variables.new()
            var.name = "point"
            var.type = "SINGLE_PROP"
            var.targets[0].id = arm
            var.targets[0].data_path = arm.pose.bones["Hand" + side].path_from_id(
                '["Point"]'
            )
            d.type = "SCRIPTED"
            d.expression = "curl*(1-point)"
        for verts in [ob.data.vertices] + (
            [key.data for key in keys.key_blocks] if keys else []
        ):
            for v in verts:
                x, y, z = v.co / UNIT
                v.co = xyz(
                    (
                        s * (454 + (s * x - 421) * 1.09),
                        y * 1.23,
                        267 + (1238 - z - 266) * 1.25,
                    )
                )
    for s, side in pose_sides:
        layer("Hands", "Forearm" + side)
        tube(
            "Wrist" + side,
            [
                (s * x, 0, 267, r)
                for x, r in [(407, 21), (434, 20), (451, 18), (466, 17)]
            ],
            1,
            "Skin",
            18,
            2,
            0.79,
            (0, 1, 0),
        )


def watch():
    layer("Jewelry", "Forearm.L")
    for i in range(18):
        t = TAU * i / 18
        for offset, hw, r, mat in [
            (0, 5.9, 23, "Gold"),
            (-9, 3.4, 22, "Bronze"),
            (9, 3.4, 22, "Bronze"),
        ]:
            a, b = t - 0.163, t + 0.163
            grid = [
                [
                    (440 + x + offset, rad * sin(u), 267 - 0.83 * rad * cos(u))
                    for u, rad in [(a, r - 4), (a, r), (b, r), (b, r - 4)]
                ]
                for x in (-hw, hw)
            ]
            rows("Link", grid, mat, smooth=False)
    loft(
        "Case",
        [
            (237, 15, 15, 0, 440),
            (240, 18, 18, 0, 440),
            (248, 17, 17, 0, 440),
            (251, 14, 14, 0, 440),
        ],
        "Gold",
        32,
        1,
    )
    loft(
        "Midnight dial",
        [(236.7, 14.4, 14.4, 0, 440), (238, 14.5, 14.5, 0, 440)],
        "Dial",
        32,
        1,
    )
    seam(
        "Bezel",
        [(440 + 15 * cos(t), 15 * sin(t), 237) for t in np.linspace(0, TAU, 33)],
        "Shine",
        0.7,
        1,
    )
    for i in range(12):
        seam(
            "Index",
            [(440 + r * cos(i * pi / 6), r * sin(i * pi / 6), 236) for r in (10, 13)],
            "Gold",
            0.8,
            1,
        )
    seam("Hands", [(434, -6, 236), (440, 0, 236), (450, -5, 236)], "Shine", 0.75, 1)
    orb("Crown", (459, 0, 243), (2, 3, 3), "Gold", 8, 4)


# Width and depth stations measured from the front and side drawings.
skull = spline(
    [
        (40, 5, 0, 13),
        (48, 35, -28, 51),
        (65, 54, -54, 67),
        (84, 63, -64, 73),
        (102, 65, -69, 77),
        (116, 65, -68, 75),
        (126, 64, -67, 73),
        (135, 63, -68, 71),
        (141, 62, -69, 68),
        (146, 61, -69, 64),
        (153, 60, -70, 59),
        (161, 59, -71, 53),
        (171, 57, -70, 44),
        (180, 54, -69, 31),
        (187, 48, -70, 11),
        (194, 36, -70, -16),
        (200, 21, -68, -42),
        (203, 6, -62, -52),
    ],
    3,
).T


def cheek(x, h):
    hh, w, f, b = skull
    w, f, b = [np.interp(h, hh, a) for a in (w, f, b)]
    p = 2.55 if h < 180 else 2.55 - (h - 180) * 0.017
    d = max(0, 1 - (abs(x) / w) ** p) ** (1 / p)
    nose = (
        16 * exp(-(((h - 141) / 6) ** 2)) + 8 * exp(-(((h - 133) / 13) ** 2))
    ) * exp(-((x / 9) ** 2))
    return (
        (b + f - (b - f) * d) / 2
        - nose
        - 1.8 * exp(-(((h - 164) / 7) ** 2) - (x / 19) ** 2)
    )


def head(arm):
    layer("Face", "Head")
    grid = []
    for h, w, f, b in skull.T:
        ring = []
        for t in np.arange(88) * TAU / 88:
            x = w * sin(t)
            y = cheek(x, h) if cos(t) >= 0 else (f + b - (b - f) * cos(t)) / 2
            ring.append((x, y, h))
        grid.append(ring)
    ob = rows("Kanamori • face", grid, "Skin")
    normals = []
    for vert in ob.data.vertices:
        x, y, z = vert.co / UNIT
        h = 1238 - z
        w = np.interp(h, skull[0], skull[1])
        ideal = Vector(
            (x / w, -sqrt(max(0, 1 - (x / w) ** 2)), (127 - h) / 104)
        ).normalized()
        normals.append(
            vert.normal.lerp(
                ideal, 0.69 * ease(-y, 18, 47) * ease(h, 78, 109) * ease(h, 203, 184)
            ).normalized()
        )
    ob.data.normals_split_custom_set_from_vertices(normals)
    expressions(ob, arm)
    for s, side in pose_sides:
        orb("Ear" + side, (s * 62, 0, 155), (11, 14, 21), "Skin", 14, 10)
        orb("Concha" + side, (s * 69, -5, 155), (3.7, 7.5, 12), "Ear")
        tube(
            "Helix" + side,
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (67, -10, 164, 1),
                    (69, -12, 148, 2),
                    (71, -4, 141, 2),
                    (72, 5, 148, 2),
                    (71, 3, 157, 0.6),
                ]
            ],
            1,
            "Skin",
        )
        seam(
            "Smile line",
            [
                (s * x, cheek(x, h) - 0.36, h)
                for x, h in [(32, 149), (37, 155), (36, 161)]
            ],
            "Crease",
            0.48,
        )
    layer("Face", "neck")
    loft(
        "Neck",
        [
            (148, 42, 41, 12),
            (181, 45, 47, 9),
            (211, 46, 49, 6),
            (239, 52, 62, -1),
            (266, 69, 70, -7),
        ],
        "Skin",
        32,
    )
    layer("Hair", "Head")
    for i in range(-10, 11):
        x = i * 2.1
        h = 186 + abs(i) * 0.93 + sin(i * 7) * 2
        end = 206 - abs(i) * 0.75
        tube(
            "Chin tuft",
            [
                (x * 0.95, cheek(x * 0.95, h), h, 0.17),
                (x, cheek(x, 195) - 0.7, 195, 2.1),
                (x * 0.89, cheek(x * 0.89, min(end - 3, 201)) - 2, end - 3, 2.5),
                (x * 0.74, -58, end, 0.22),
            ],
            1,
            "Beard" if i % 4 else "Roots",
            6,
            2,
        )
    for i in range(-2, 3):
        tube(
            "Soul patch",
            [
                (i * 2, cheek(i * 2, 179) - 0.6, 179, 1.45),
                (i * 1.5, cheek(i * 1.5, 182) - 0.8, 182, 1.25),
                (i, cheek(i, 188) - 1, 188, 0.1),
            ],
            1,
            "Beard",
            5,
            2,
        )
    glasses()


def control(socket, arm, index):
    d = socket.driver_add("default_value").driver
    var = d.variables.new()
    var.name = "mood"
    var.type = "SINGLE_PROP"
    var.targets[0].id = arm
    var.targets[0].data_path = 'pose.bones["Head"]["Expression"]'
    d.expression = f"1.0 if abs(mood-{index}) < 0.5 else 0.0"


def expressions(ob, arm):
    """Three packed decals share an anchor for the nose and a switch on Head."""
    head = arm.pose.bones["Head"]
    head["Expression"] = 0.0
    head.id_properties_ui("Expression").update(
        min=0.0, max=2.0, description="0 Smirk / 1 Shock / 2 Downcast"
    )
    mat = mats["Skin"].copy()
    mat.name = "Kanamori | Expression"
    ob.data.materials[0] = mat
    tree = mat.node_tree
    link = tree.links.new

    def add(typ, x, y):
        node = tree.nodes.new("ShaderNode" + typ)
        node.location = (x, y)
        return node

    emit = next(n for n in tree.nodes if n.type == "EMISSION")
    skin = emit.inputs[0].links[0].from_socket
    ob.data.attributes.new("Whites", "FLOAT_VECTOR", "POINT")
    read = add("Attribute", -200, -500)
    read.attribute_name = "Whites"
    sep = add("SeparateXYZ", 0, -450)
    link(read.outputs["Vector"], sep.inputs[0])
    # Coordinates below refer to an 850-square proof of each decal.
    names = ("face", "surprise", "sad")
    for j, name in enumerate(names):
        uv = ob.data.uv_layers.new(name=name)
        for loop in ob.data.loops:
            i = loop.vertex_index
            x, y, z = ob.data.vertices[i].co / UNIT
            h = 1238 - z
            u = 425 + x / 0.124
            t = np.interp(
                h,
                [80, 120, 143, 176, 186],
                [
                    [-40, 331, 493, 760, 850],
                    [-25, 328, 493, 803, 870],
                    [-20, 384, 493, 745, 850],
                ][j],
            )
            # Project only the front, clipping off the back of the head.
            uv.data[loop.index].uv = (
                (max(0.002, min(0.998, u / 850)), 1 - max(0.002, min(0.998, t / 850)))
                if y < -22
                else (float(x > 0), 0)
            )
        # Vary the base from skin to white inside the eye and teeth outlines.
        for i, v in enumerate(ob.data.vertices):
            x, y, z = v.co / UNIT
            h = 1238 - z
            if y > -25:
                continue
            a = abs(x)
            if j == 1:
                eye = ((a - 22) / 16) ** 2 + ((h - 120) / 12.8) ** 2
                mouth = (x / 17) ** 2 + ((h - 163) / 13) ** 2
            elif j == 0:
                eye = ((a - 23) / 15.5) ** 4 + (
                    (h - 121 + 0.076 * (a - 23)) / 3.65
                ) ** 2
                mouth = (x / 24) ** 4 + ((h - 163 + 0.20 * x) / 10.5) ** 2
            else:
                eye = ((a - 23) / 14.2) ** 4 + ((h - 121.3) / 3.8) ** 2
                mouth = 4
            ob.data.attributes["Whites"].data[i].vector[j] = ease(
                min(eye, mouth), 1.6, 0.52
            )
        height = -350 - j * 410
        coords = add("UVMap", 225, height - 160)
        coords.uv_map = name
        img = add("TexImage", 426, height - 100)
        img.image = bpy.data.images.load(str(ART / (name + ".png")))
        img.image.pack()
        img.extension = "EXTEND"
        link(coords.outputs[0], img.inputs[0])
        whites = add("MixRGB", 480, height + 90)
        link(sep.outputs[j], whites.inputs[0])
        link(skin, whites.inputs[1])
        whites.inputs[2].default_value = (1, 1, 1, 1)
        ink = add("MixRGB", 790, height)
        ink.blend_type = "MULTIPLY"
        ink.inputs[0].default_value = 1
        link(whites.outputs[0], ink.inputs[1])
        link(img.outputs[0], ink.inputs[2])
        if not j:
            result = ink.outputs[0]
        else:
            switch = add("MixRGB", 850 + j * 230, height + 180)
            control(switch.inputs[0], arm, j)
            link(result, switch.inputs[1])
            link(ink.outputs[0], switch.inputs[2])
            result = switch.outputs[0]
    link(result, emit.inputs[0])
    emit.location = (1550, -300)
    next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").location = (1780, -300)


def glasses():
    layer("Jewelry", "Head")
    paint("Amber", "d77b13")
    mat = mats["Amber"]
    mat.surface_render_method = "BLENDED"
    tree = mat.node_tree
    mix = tree.nodes.new("ShaderNodeMixShader")
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    emit = next(n for n in tree.nodes if n.type == "EMISSION")
    out = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    mix.inputs[0].default_value = 0.42
    tree.links.new(clear.outputs[0], mix.inputs[1])
    tree.links.new(emit.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out.inputs[0])
    for s, side in pose_sides:

        def lens(x, h, s=s):
            return (
                s * x,
                -81 + 0.185 * (x - 8) - 0.11 * (h - 132),
                h - 0.07 * (x - 30),
            )

        path = [
            lens(31 + 22 * signpow(cos(t), 0.36), 132 + 7.8 * signpow(sin(t), 0.38))
            for t in np.arange(32) * TAU / 32
        ]
        frame = path + [path[0]]
        tube("Gold rim" + side, frame, 1.14, "Gold", 7, 1)
        mesh("Amber lens" + side, path, [tuple(range(32))], "Amber", False, False)
        seam("Reflection", [lens(10, 128), lens(14, 126), lens(21, 126)], "Shine", 0.51)
        tube(
            "Temple" + side,
            [
                lens(52, 129),
                (s * 59, -69, 128),
                (s * 67, -55, 130),
                (s * 72, -20, 135),
                (s * 70, 5, 138),
                (s * 65, 12, 147),
            ],
            1.42,
            "Gold",
            7,
            2,
        )
        orb("Hinge" + side, lens(54, 130), (2.2, 2, 2.3), "Gold", 8, 5)
    tube(
        "Bridge",
        [(-10, -81, 131), (-6, -84, 128), (0, -85, 127), (6, -84, 128), (10, -81, 131)],
        1.1,
        "Gold",
        7,
        2,
    )


def hair():
    layer("Hair", "Head")
    # The undercut follows a changing hairline from temple to nape.
    grid = []
    for h, w, d, y, t0 in spline(
        [
            (55, 44, 46, 6, 0.02),
            (70, 62, 66, 5, 0.02),
            (79, 66, 71, 4, 0.17),
            (86, 68, 74, 4, 0.78),
            (100, 69, 78, 5, 0.91),
            (118, 68, 78, 6, 1.03),
            (132, 66, 73, 7, 1.14),
            (140, 65, 72, 6, 1.91),
            (157, 60, 65, 3, 1.97),
            (176, 50, 51, 1, 2.24),
            (185, 42, 42, 1, 2.34),
        ],
        3,
    ):
        grid.append(
            [
                (w * signpow(sin(t), 0.83), y - d * signpow(cos(t), 0.83), h)
                for t in np.linspace(t0, TAU - t0, 45)
            ]
        )
    rows("Taper fade", grid, "Roots", False, False)
    for s, side in pose_sides:
        tube(
            "Sideburn" + side,
            [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (59, -37, 93, 9),
                    (63, -32, 117, 8),
                    (64, -28, 132, 6),
                    (61.7, -25, 149, 0.3),
                ]
            ],
            1,
            "Roots",
            9,
            3,
            1.5,
            (1, 0, 0),
        )
        for j in range(5):
            tube(
                "Combed sides",
                [
                    (s * x, y, h + j * 5, r)
                    for x, y, h, r in [
                        (55, -49, 83, 0.1),
                        (66, -29, 92, 0.85),
                        (69, -1, 99, 1.2),
                        (65, 33, 109, 1),
                        (47, 64, 122, 0.1),
                    ]
                ],
                1,
                "Beard" if j % 2 else "Roots",
                5,
                2,
            )
    loft(
        "Pompadour",
        [
            (19, 12, 19, -33),
            (27, 38, 52, -20),
            (40, 53, 75, -9),
            (53, 64, 84, -1),
            (69, 69, 84, 6),
            (79, 68, 78, 12),
            (91, 63, 60, 28),
            (104, 45, 38, 46),
            (116, 20, 12, 68),
        ],
        "Auburn",
        36,
        2,
    )

    def lock(points, mat, axis=(1, 0, 0)):
        return tube("Swept roll", points, 1, mat, 16, 3, 0.78, axis)

    # Sweep the crown up and back. Locks diverge from the widow's peak.
    for s, side in pose_sides:
        for j in range(5):
            p = [
                (s * x, y, h, r)
                for x, y, h, r in [
                    (1 + j * 10, -68 + j * 4, 82 - j * 0.8, 0.6),
                    (10 + j * 12, -84 + j * 6, 62 + j * 4, 11 - j * 0.55),
                    (18 + j * 12, -70 + j * 7, 36 + j * 9, 14 - j * 0.9),
                    (15 + j * 13, -38 + j * 9, 24 + j * 10, 15 - j * 0.73),
                    (9 + j * 13, 12 + j * 5, 31 + j * 10, 16 - j * 0.76),
                    (7 + j * 11, 57 + j * 3, 47 + j * 9, 14),
                    (5 + j * 8, 84 - j, 73 + j * 6, 11),
                    (j * 4, 83 - j, 110 + j * 4, 0.34),
                ]
            ]
            lock(p, "Copper" if j in (0, 2, 4) else "Auburn")
            for dx, mat, r in [(2, "Roots", 0.65), (-2, "Honey", 0.9)]:
                pts = [
                    (x + s * dx, y - d, h - e)
                    for (x, y, h, radius), (d, e) in zip(
                        p,
                        [
                            (-3, 0),
                            (8, 2),
                            (8, 7),
                            (1, 11),
                            (-3, 10),
                            (-7, 7),
                            (-6, 3),
                            (6, 0),
                        ],
                    )
                ]
                tube(
                    "Striation",
                    [
                        (x, y, h, r if i not in (0, 7) else 0.07)
                        for i, (x, y, h) in enumerate(pts)
                    ],
                    1,
                    mat,
                    5,
                    3,
                )
        for j in range(3):
            lock(
                [
                    (s * x, y, h, r)
                    for x, y, h, r in [
                        (40, -52, 80, 0.3),
                        (62, -42, 78 + 6 * j, 8),
                        (71, -14, 68 + 10 * j, 9),
                        (68, 29, 72 + 10 * j, 10),
                        (53, 61, 82 + 10 * j, 9),
                        (26, 82, 99 + 8 * j, 7),
                        (4, 81, 118 + 6 * j, 0.25),
                    ]
                ],
                "Copper" if j == 1 else "Auburn",
                (0, 0, 1),
            )
    # Fold the quiff back into itself at the brow.
    curl = lock(
        [
            (0, -69, 84, 0.7),
            (-4, -83, 73, 12),
            (-8, -90, 50, 19),
            (0, -81, 32, 21),
            (12, -54, 26, 20),
            (14, -19, 32, 17),
            (3, 27, 45, 8),
            (0, 65, 69, 0.3),
        ],
        "Copper",
    )
    # Carry the bands of reflected light along the actual curved roll.
    from mathutils.bvhtree import BVHTree

    data = curl.data
    bvh = BVHTree.FromPolygons(
        [v.co for v in data.vertices], [p.vertices[:] for p in data.polygons]
    )
    for j in range(-4, 5):
        path = []
        for i, (x, h, dx) in enumerate(
            spline(
                [
                    (0, 78, 0.25),
                    (-5, 63, 2.3),
                    (-7, 49, 4),
                    (-5, 36, 4),
                    (1, 25, 3.6),
                    (9, 17, 2.6),
                    (11, 14, 1.6),
                ],
                4,
            )
        ):
            x += dx * j
            hit = bvh.ray_cast(Vector(xyz((x, -170, h))), Vector((0, 1, 0)))[0]
            if hit is not None:
                path.append((x, hit.y / UNIT - 0.23, h))
        if len(path) > 5:
            tube(
                "Quiff striation",
                [
                    (*pt, (0.44 if j % 2 else 0.74) * sin(pi * i / (len(path) - 1)))
                    for i, pt in enumerate(path)
                ],
                1,
                "Roots" if j in (-4, 2, 4) else "Auburn",
                5,
                1,
            )
            if j < 1:
                start = round(len(path) * 0.48) + (j % 2)
                tube(
                    "Glint",
                    [
                        (*pt[:1], pt[1] - 0.55, pt[2], r)
                        for pt, r in zip(
                            path[start : start + 5], [0.1, 0.9, 1.25, 0.79, 0.08]
                        )
                    ],
                    1,
                    "Honey",
                    6,
                    2,
                )
    for s in [-1, 1]:
        for j in range(3):
            tube(
                "Crown sweep",
                [
                    (s * x, y, h, r)
                    for x, y, h, r in [
                        (7 + j * 13, 5, 22 + j * 10, 1),
                        (12 + j * 15, 34, 28 + j * 12, 5),
                        (14 + j * 13, 66, 46 + j * 11, 6),
                        (11 + j * 11, 85, 68 + j * 10, 6),
                        (5 + j * 7, 86, 94 + j * 8, 3),
                        (4 + j * 4, 79, 115 + j * 4, 0.1),
                    ]
                ],
                1,
                "Copper" if j == 1 else "Auburn",
                8,
                3,
                0.64,
                (1, 0, 0),
            )


def skeleton():
    data = bpy.data.armatures.new("Kanamori • skeleton")
    arm = bpy.data.objects.new("Kanamori | Pose", data)
    groups["Rig"].objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    data.display_type = "STICK"
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, start, end, parent=None):
        b = data.edit_bones.new(name)
        b.head, b.tail = xyz(start), xyz(end)
        if parent:
            b.parent = data.edit_bones[parent]
            b.use_connect = (b.parent.tail - b.head).length < 1e-6

    bone("Root", (0, 0, 1238), (0, 0, 1138))
    bone("Hips", (0, 0, 613), (0, 0, 519), "Root")
    bone("Spine", (0, 0, 519), (0, 0, 363), "Hips")
    bone("Chest", (0, 0, 363), (0, 5, 223), "Spine")
    bone("Neck", (0, 5, 223), (0, 6, 167), "Chest")
    bone("Head", (0, 6, 167), (0, 6, 43), "Neck")
    bone("Skirt", (0, 0, 613), (0, 0, 920), "Hips")
    for s, side in pose_sides:
        bone("UpperArm" + side, (s * 139, 5, 267), (s * 295, 0, 270), "Chest")
        bone("Forearm" + side, (s * 295, 0, 270), (s * 454, 0, 267), "UpperArm" + side)
        bone("Hand" + side, (s * 454, 0, 267), (s * 530, 0, 266), "Forearm" + side)
        bone("Thigh" + side, (s * 74, 0, 613), (s * 95, -14, 861), "Hips")
        bone("Shin" + side, (s * 95, -14, 861), (s * 114, -4, 1150), "Thigh" + side)
        bone("Foot" + side, (s * 114, -4, 1150), (s * 123, -88, 1215), "Shin" + side)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


# h, half width, half depth, depth of centre, open edge at front
jacket = spline(
    [
        (199, 53, 53, 6, 49),
        (211, 80, 63, 6, 52),
        (218, 135, 71, 7, 56),
        (227, 152, 78, 7, 58),
        (245, 161, 85, 7, 59),
        (269, 163, 92, 6, 61),
        (305, 165, 98, 4, 65),
        (345, 163, 103, 1, 68),
        (388, 154, 107, -4, 72),
        (423, 151, 110, -9, 75),
        (468, 156, 113, -12, 78),
        (518, 164, 115, -10, 83),
        (562, 175, 118, -5, 87),
        (606, 184, 121, -1, 92),
        (625, 188, 122, 1, 95),
        (640, 189, 122, 2, 99),
        (648, 189, 122, 2, 111),
    ],
    3,
).T
shirt = spline(
    [
        (208, 49, 39, 4),
        (224, 86, 63, 5),
        (245, 121, 73, 4),
        (273, 144, 84, 2),
        (305, 149, 93, -2),
        (354, 144, 99, -7),
        (407, 141, 103, -13),
        (461, 142, 106, -20),
        (501, 141, 105, -20),
        (525, 138, 101, -18),
        (536, 136, 100, -16),
        (550, 126, 96, -12),
        (565, 123, 94, -12),
    ],
    3,
).T


def surface(x, h, profile):
    w, d, y = [np.interp(h, profile[0], col) for col in profile[1:4]]
    return y - d * max(0, 1 - (abs(x) / w) ** 2.36) ** (1 / 2.36)


def facing(name, points, mat, profile, edge=None):
    # Ruled cloth between two cut lines. Keep pointed notches sharp.
    from itertools import pairwise

    grid = []
    for a, b in pairwise(points):
        for t in np.linspace(0, 1, 5):
            if grid and t == 0:
                continue
            l, r, h, lift = np.array(a) * (1 - t) + np.array(b) * t
            grid.append(
                [(x, surface(x, h, profile) - lift, h) for x in np.linspace(l, r, 11)]
            )
    if points[-1][1] < points[-1][0]:
        grid = [line[::-1] for line in grid]
    rows(name, grid, mat, False, False)
    outline = (
        [row[0] for row in grid]
        + grid[-1][1:]
        + [row[-1] for row in grid[-2::-1]]
        + grid[0][-2::-1]
    )
    outline.append(outline[0])
    rows(
        name + " • facing",
        [outline, [(x, surface(x, h, profile) + 0.5, h) for x, y, h in outline]],
        mat,
        False,
        False,
        False,
    )
    if edge:
        seam(name + " • edge", [(x, y - 0.3, h) for x, y, h in outline], edge, 0.92, 1)


def outfit():
    layer("Shirt", "torso")
    loft("Black shirt", shirt.T, "Onyx", 46, 1, 2 / 2.36)
    # Exposed chest, open collar and the folds along the placket.
    facing(
        "Open neck",
        [(-45, 45, 208, 1), (-47, 47, 229, 2), (-35, 35, 269, 2), (-1, 1, 323, 2)],
        "Skin",
        shirt,
    )
    for s, side in pose_sides:

        def panel(name, points, mat, profile=shirt, edge="Ink", s=s, side=side):
            facing(
                name + side,
                [(s * a, s * b, h, d) for a, b, h, d in points],
                mat,
                profile,
                edge,
            )

        panel(
            "Collar",
            [
                (43, 46, 195, 4),
                (35, 54, 220, 6),
                (32, 66, 236, 7),
                (42, 65, 262, 6),
                (1, 3, 324, 5),
            ],
            "Satin",
        )
        panel(
            "Collar tip",
            [(43, 46, 196, 7), (31, 55, 222, 9), (33, 62, 241, 10), (54, 55, 275, 10)],
            "Onyx",
        )
        for h in [363, 390, 503, 524]:
            panel(
                "Tuck",
                [(55, 67, h - 16, 1.2), (26, 71, h - 11, 1.1), (7, 10, h + 5, 1.3)],
                "Calfskin",
                edge=None,
            )
        seam(
            "Clavicle",
            [
                (s * x, surface(x, h, shirt) - 2.2, h)
                for x, h in [(2, 259), (12, 255), (31, 249)]
            ],
            "Crease",
            0.8,
        )
    seam(
        "Placket",
        [(-4, surface(-4, h, shirt) - 1, h) for h in np.linspace(321, 543, 44)],
        "Ink",
        0.92,
        1,
    )
    for h in (345, 397, 452, 512):
        y = surface(4, h, shirt)
        orb("Button", (4, y - 1, h), (6.6, 3, 6.6), "Ink", 12, 6)
        orb("Button face", (4, y - 3, h), (4.8, 2, 4.8), "Satin", 10, 4)
        seam("Thread", [(2, y - 5, h), (6, y - 5, h)], "Ink", 0.78)

    layer("Jewelry", "torso")

    def chain(t):
        x = 41 * t
        h = 280 - 24 * t * t
        return Vector((x, surface(x, h, shirt) - 6, h))

    for j, t in enumerate(np.linspace(-1, 1, 23)):
        a = chain(t)
        u = (chain(t + 0.01) - chain(t - 0.01)).normalized()
        v = Vector((0, 0.75 if j % 2 else -0.75, 0.65)).cross(u).normalized()
        tube(
            "Curb link",
            [a + u * 4.4 * cos(w) + v * 2.55 * sin(w) for w in np.linspace(0, TAU, 11)],
            1.52,
            "Gold",
            6,
            1,
        )

    layer("Snakeskin", "torso")
    grid = []
    for h, w, d, y, gap in jacket.T:
        t0 = np.arcsin((gap / w) ** 1.18)
        line = []
        for t in np.linspace(t0, TAU - t0, 55):
            x = w * signpow(sin(t), 2 / 2.36)
            yy = y - d * signpow(cos(t), 2 / 2.36)
            lift = ease(h, 562, 648) * (10 - 13 * cos(t))
            line.append((x, yy, h - lift))
        grid.append(line)
    rows("Open blazer", grid, "Ruby", False, False)
    # A dark lining is visible from below and through the open front.
    inside = [[(x * 0.981, y * 0.974, h) for x, y, h in line[::-1]] for line in grid]
    rows("Lining", inside, "Merlot", False, False)
    for i in [0, -1]:
        path = [row[i] for row in grid]
        rows(
            "Turnback", [path, [row[-1 - i] for row in inside]], "Merlot", False, False
        )
        seam("Jacket edge", path, "Seam", 1, 1)
        rows("Hem", [grid[i], inside[i][::-1]], "Merlot", False, False)
    seam("Hem stitch", grid[-1], "Seam", 1, 1)
    seam(
        "Centre back",
        [(x, y + 1, h) for x, y, h in (line[27] for line in grid)],
        "Seam",
        0.95,
        1,
    )
    for s, side in pose_sides:
        panel(
            "Notch",
            [
                (49, 51, 198, 3),
                (55, 92, 224, 6),
                (58, 118, 251, 7),
                (60, 92, 265, 6),
                (63, 66, 294, 5),
            ],
            "Rever",
            jacket,
            "Seam",
        )
        panel(
            "Peak",
            [(60, 62, 245, 8), (62, 125, 272, 9), (67, 111, 332, 10), (75, 79, 455, 7)],
            "Rever",
            jacket,
            "Seam",
        )
        panel(
            "Pocket flap",
            [
                (121, 145, 478, 4),
                (119, 149, 483, 5),
                (125, 150, 509, 5),
                (130, 149, 513, 4),
            ],
            "Ruby",
            jacket,
            "Seam",
        )
        for x, h in [(87, 462), (92, 517)]:
            y = surface(x, h, jacket)
            orb("Horn button", (s * x, y - 2, h), (6, 3.7, 7), "Calfskin", 12, 6)
        if s == 1:
            panel(
                "Breast welt",
                [
                    (144, 145, 315, 3),
                    (110, 146, 320, 4),
                    (109, 146, 331, 4),
                    (109, 110, 336, 3),
                ],
                "Ruby",
                jacket,
                "Seam",
            )
        layer("Snakeskin", "arm" + side)
        profile = [
            (100, 33, 28, 5, 259),
            (121, 53, 46, 5, 262),
            (148, 57, 54, 5, 266),
            (166, 55, 52, 5, 267),
            (185, 51, 49, 4, 268),
            (214, 47, 47, 3, 270),
            (244, 46, 44, 2, 270),
            (276, 44, 42, 1, 270),
            (290, 44, 42, 1, 270),
            (301, 43, 41, 0, 270),
            (319, 44, 42, 0, 270),
            (370, 39, 39, 0, 270),
            (419, 37, 37, 0, 271),
            (427, 37, 37, 0, 271),
            (430, 36, 36, 0, 271),
        ]
        grid = []
        for x, w, d, y, h in spline(profile, 3):
            line = []
            for t in np.arange(28) * TAU / 28:
                crease = sum(
                    amp * exp(-(((x - peak - slope * sin(t)) / 7) ** 2))
                    for amp, peak, slope in [
                        (5, 175, -19),
                        (-3, 182, -20),
                        (4, 198, -23),
                        (-2, 216, -17),
                        (3, 275, 21),
                        (-3, 289, 24),
                        (3, 302, 17),
                    ]
                )
                line.append(
                    (s * x, y - (w + crease) * cos(t), h + (d + crease) * sin(t))
                )
            grid.append(line)
        rows("Sleeve" + side, grid, "Ruby")
        for ring in [grid[6], grid[-2]]:
            seam("Sleeve seam", ring + [ring[0]], "Seam", 1, 1)
        tube(
            "Cuff" + side,
            [
                (s * x, 0, 269, r)
                for x, r in [(424, 29), (429, 30), (431 if s > 0 else 442, 28)]
            ],
            1,
            "Onyx",
            22,
            1,
        )
        for x in [385, 400, 415]:
            orb("Cuff button", (s * x, -34, 289), (6.4, 3, 6.4), "Calfskin", 12, 6)
            orb("Thread", (s * x, -36, 289), (2.3, 1.6, 2.3), "Gleam", 8, 4)
        layer("Snakeskin", "torso")
    tailor()
    watch()


def lower():
    layer("Slacks and shoes", "Hips")
    loft(
        "Trouser rise",
        [
            (540, 134, 96, -10),
            (569, 143, 103, -8),
            (596, 149, 104, -6),
            (618, 151, 102, -3),
            (648, 143, 91, -2),
            (665, 123, 77, -3),
            (679, 54, 49, -2),
            (684, 15, 17, 1),
        ],
        "Worsted",
        36,
        2,
        0.78,
    )
    loft(
        "Belt",
        [
            (541, 136, 103, -11),
            (544, 139, 106, -11),
            (564, 143, 107, -9),
            (570, 142, 106, -8),
        ],
        "Calfskin",
        44,
        1,
        0.82,
    )
    rim = [
        (-22, -121, 543),
        (22, -121, 543),
        (22, -121, 569),
        (-22, -121, 569),
        (-22, -121, 543),
    ]
    tube("Buckle", rim, 3.4, "Gold", 8, 1)
    seam("Tongue", [(-25, -124, 556), (-11, -124, 556)], "Gold", 2, 1)
    seam(
        "Fly",
        [
            (-4, -113, 571),
            (-4, -111, 592),
            (-4, -106, 617),
            (-4, -94, 640),
            (-4, -81, 657),
        ],
        "Hem",
        0.93,
    )
    for s, side in pose_sides:
        layer("Slacks and shoes", "Hips")
        tube(
            "Belt loop",
            [(s * 66, -107, 540), (s * 66, -110, 555), (s * 66, -108, 571)],
            5.6,
            "Onyx",
            8,
            2,
            0.54,
            (1, 0, 0),
        )
        layer("Slacks and shoes", "leg" + side)
        leg = []
        for h, w, d, y, x in spline(
            [
                (576, 55, 71, 0, 72),
                (592, 69, 88, 0, 75),
                (622, 78, 99, 0, 76),
                (650, 79, 99, -1, 76),
                (690, 77, 94, -3, 78),
                (734, 72, 84, -4, 82),
                (788, 63, 71, -9, 88),
                (828, 56, 62, -13, 93),
                (850, 56, 59, -14, 95),
                (865, 55, 57, -14, 96),
                (882, 51, 54, -11, 97),
                (911, 53, 56, -3, 100),
                (954, 52, 58, 4, 103),
                (1003, 48, 55, 5, 107),
                (1064, 43, 49, 3, 110),
                (1091, 41, 47, 1, 111),
                (1109, 44, 48, 0, 112),
                (1127, 42, 46, -3, 113),
                (1145, 42, 48, -5, 114),
                (1153, 42, 49, -5, 114),
            ],
            3,
        ):
            line = []
            for t in np.arange(32) * TAU / 32:
                fold = sum(
                    amp * exp(-(((h - peak - k * sin(t)) / sigma) ** 2))
                    for peak, k, amp, sigma in [
                        (843, 40, -5, 6),
                        (850, 41, 4, 7),
                        (872, -28, 5, 7),
                        (881, -24, -4, 8),
                        (1090, 33, -4, 8),
                        (1102, 31, 5, 8),
                        (1120, -31, -4, 7),
                    ]
                )
                crease = 2.5 * abs(cos(t)) ** 90
                line.append(
                    (
                        s * (x + (w + fold) * signpow(sin(t), 0.92)),
                        y - (d + fold + crease) * signpow(cos(t), 0.92),
                        h + 5 * ease(h, 1128, 1153) * cos(t),
                    )
                )
            leg.append(line)
        rows("Pressed slacks" + side, leg, "Worsted")
        for i in [0, 16]:
            seam(
                "Pressed crease",
                [
                    (x, y + (-0.36 if i == 0 else 0.36), h)
                    for x, y, h in (line[i] for line in leg[10:])
                ],
                "Hem",
                0.64,
                1,
            )
        seam("Trouser cuff", leg[-1] + [leg[-1][0]], "Hem", 1.0, 1)

        layer("Slacks and shoes", "Foot" + side)

        def shoe(x, y, h, s=s):
            return (s * (114 + 0.922 * x - 0.387 * y), 0.387 * x + 0.922 * y - 4, h)

        # Profile from heel to pointed toe, with a raised arch between the soles.
        profile = spline(
            [
                (46, 5, 1179, 1223),
                (40, 25, 1148, 1226),
                (22, 32, 1126, 1227),
                (-5, 34, 1122, 1227),
                (-22, 33, 1130, 1218),
                (-43, 32, 1151, 1217),
                (-62, 36, 1173, 1224),
                (-81, 39, 1187, 1228),
                (-101, 36, 1195, 1228),
                (-124, 28, 1200, 1226),
                (-142, 17, 1207, 1223),
                (-153, 4, 1218, 1220),
            ],
            3,
        )
        upper = []
        sole = []
        for y, w, top, bot in profile:
            upper.append(
                [
                    shoe(
                        w * signpow(cos(t), 0.83),
                        y,
                        bot - (bot - top) * max(0, sin(t)) ** 0.73,
                    )
                    for t in np.linspace(0, pi, 21)
                ]
            )
            sole.append(
                [
                    shoe(x * (w + 1), y, bot + b)
                    for x, b in [
                        (-1, -1),
                        (1, -1),
                        (1, 6),
                        (0.95, 10),
                        (-0.95, 10),
                        (-1, 6),
                    ]
                ]
            )
        rows("Oxford" + side, upper, "Calfskin")
        rows("Welt sole" + side, sole, "Ink", smooth=False)
        rows(
            "Stacked heel" + side,
            [
                [
                    shoe(x * w, y, h)
                    for x, h in [(-1, 1216), (1, 1216), (0.97, 1238), (-0.97, 1238)]
                ]
                for y, w in [(41, 24), (28, 31), (-4, 32), (-15, 30)]
            ],
            "Calfskin",
            smooth=False,
        )
        for row in [12, 14, 16, 18]:
            path = upper[row][7:14]
            seam("Lace", [(x, y - 0.7, h - 1) for x, y, h in path], "Gleam", 1.25, 1)
        seam(
            "Toe cap", [(x, y - 0.68, h - 0.72) for x, y, h in upper[22]], "Ink", 1.0, 1
        )
        for i in [5, 15]:
            tube(
                "Leather shine",
                [
                    (*line[i][:2], line[i][2] - 1.28, r)
                    for line, r in zip(upper[22:33:2], [0.1, 1.7, 2.4, 2, 1, 0.1])
                ],
                1,
                "Gleam",
                5,
                2,
            )


def weights(tag, x, y, h):
    def pair(a, b, t):
        return {a: 1 - t, b: t}

    if tag == "neck":
        return pair("Neck", "Head", ease(h, 212, 170))
    if tag == "torso":
        if h < 440:
            return pair("Chest", "Spine", ease(h, 328, 440))
        if h < 559:
            return pair("Spine", "Hips", ease(h, 440, 533))
        return pair("Hips", "Skirt", ease(h, 559, 662) * ease(y, 38, -88))
    if tag.startswith("arm"):
        side = tag[-2:]
        if abs(x) < 222:
            return pair("Chest", "UpperArm" + side, ease(abs(x), 99, 165))
        return pair("UpperArm" + side, "Forearm" + side, ease(abs(x), 249, 343))
    if tag.startswith("leg"):
        side = tag[-2:]
        if h < 759:
            return pair("Hips", "Thigh" + side, ease(h, 570, 682))
        if h < 1030:
            return pair("Thigh" + side, "Shin" + side, ease(h, 803, 921))
        return pair("Shin" + side, "Foot" + side, ease(h, 1090, 1175))
    return {tag: 1}


def bind(arm):
    for ob, tag in bindings.items():
        bins = {}
        for v in ob.data.vertices:
            x, y, z = v.co / UNIT
            for name, w in weights(tag, x, y, 1238 - z).items():
                w = round(w, 5)
                if w:
                    bins.setdefault((name, w), []).append(v.index)
        for (name, w), indices in bins.items():
            assert name in arm.data.bones
            vg = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
            vg.add(indices, w, "REPLACE")
        mod = ob.modifiers.new("Kanamori • deformation", "ARMATURE")
        mod.object = arm
        mod.use_deform_preserve_volume = True
        ob.parent = arm


def poses(arm):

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
        (97, "Lean back"),
        (121, "Point"),
        (145, "Shocked"),
        (169, "Downcast"),
    ]:
        world = {}
        if frame in (25, 49):
            world["Skirt"] = rx(-61)
            world["Spine"] = rx(-7)
            world["Chest"] = rx(-10)
            world["Neck"] = rz(9 if frame == 49 else 0)
            world["Head"] = rz(32 if frame == 49 else 0) @ rx(4)
            for s, side in pose_sides:
                world["Thigh" + side] = rx(-71)
                world["Shin" + side] = rx(-17)
                world["Foot" + side] = rx(-8)
                world["UpperArm" + side] = point(
                    "UpperArm" + side, (s * 0.30, -0.69, -0.68)
                )
                world["Forearm" + side] = point(
                    "Forearm" + side, (-s * 0.26, -0.94, 0.28)
                )
                world["Hand" + side] = palm(side, (-s * 0.17, -0.93, 0.34), (-s, 0, 0))
        if frame == 73:
            world["Head"] = rz(-15)
            for s, side in pose_sides:
                world["UpperArm" + side] = point(
                    "UpperArm" + side,
                    (s * 0.41, -0.12, -0.95) if s < 0 else (0.82, -0.46, -0.39),
                )
                world["Forearm" + side] = point(
                    "Forearm" + side,
                    (-0.19, -0.2, -0.96) if s < 0 else (0.21, -0.34, 0.94),
                )
                world["Hand" + side] = palm(
                    side,
                    (-0.17, -0.19, -0.99) if s < 0 else (-0.08, -0.1, 0.99),
                    (1, 0, 0) if s < 0 else (0, -1, 0),
                )
        if frame >= 97:
            slump = frame == 169
            world["Spine"] = rx(12 if slump else -6)
            world["Chest"] = rx(18 if slump else -10)
            world["Neck"] = rx(22 if slump else -6)
            world["Head"] = rx(27 if slump else -8)
            for s, side in pose_sides:
                world["UpperArm" + side] = point(
                    "UpperArm" + side, (s * 0.35, -0.14 if slump else 0.11, -0.94)
                )
                world["Forearm" + side] = point(
                    "Forearm" + side, (s * 0.14, -0.32, -0.94)
                )
                world["Hand" + side] = palm(side, (s * 0.03, -0.1, -1), (-s, -0.2, 0))
        if frame == 121:
            world["Head"] = rz(39) @ rx(-6)
            world["UpperArm.L"] = point("UpperArm.L", (0.61, -0.77, -0.21))
            world["Forearm.L"] = point("Forearm.L", (0.74, -0.64, 0.22))
            world["Hand.L"] = palm(".L", (0.72, -0.68, 0.19), (-0.68, -0.72, 0))
        if frame == 145:
            world["Head"] = rx(-1)
            for s, side in pose_sides:
                world["UpperArm" + side] = point(
                    "UpperArm" + side, (s * 0.44, -0.29, -0.85)
                )
                world["Forearm" + side] = point(
                    "Forearm" + side, (s * 0.14, -0.86, 0.51)
                )
                world["Hand" + side] = palm(side, (s * 0.09, -0.48, 0.88), (0, -1, 0))
        head = arm.pose.bones["Head"]
        head["Expression"] = float({145: 1, 169: 2}.get(frame, 0))
        head.keyframe_insert(data_path='["Expression"]', frame=frame, group=head.name)
        for s, side in pose_sides:
            hand = arm.pose.bones["Hand" + side]
            pointing = frame == 121 and s == 1
            hand["Grip"] = (
                1.0
                if frame in (25, 49) or pointing
                else (0.43 if frame in (97, 121) else 0.07)
            )
            if frame == 1:
                hand["Grip"] = 0.0
            hand["Point"] = float(pointing)
            for key in ("Grip", "Point"):
                hand.keyframe_insert(
                    data_path=f'["{key}"]', frame=frame, group=hand.name
                )
        scene.timeline_markers.new(label, frame=frame)
        for b in arm.pose.bones:
            rest = b.bone.matrix_local.to_quaternion()
            parent = (
                world.get(b.parent.name, Quaternion()) if b.parent else Quaternion()
            )
            q = (
                rest.inverted()
                @ parent.inverted()
                @ world.get(b.name, Quaternion())
                @ rest
            )
            b.rotation_mode = "QUATERNION"
            if q.w < 0:
                q.negate()
            b.rotation_quaternion = q
            b.keyframe_insert(
                data_path="rotation_quaternion", frame=frame, group=b.name
            )
    arm.animation_data.action.name = "Kanamori | Pose samples"
    for layer in arm.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if "Expression" in curve.data_path:
                        for key in curve.keyframe_points:
                            key.interpolation = "CONSTANT"
    scene.frame_end = 169
    scene.frame_set(1)


def guides():
    from mathutils import Euler

    # Image empties only appear on axis in orthographic viewport, behind meshes.
    for view, cx, top, bottom, rot in [
        ("front", 625, 10, 1234, (pi / 2, 0, 0)),
        ("side", 438, 16, 1740, (pi / 2, 0, pi / 2)),
    ]:
        img = bpy.data.images.load(str(ART / f"{view}.png"))
        img.pack()
        scale = HEIGHT / (bottom - top)
        ob = bpy.data.objects.new("Guide | " + view, None)
        groups["Guides"].objects.link(ob)
        ob.empty_display_type = "IMAGE"
        ob.data = img
        ob.empty_display_size = max(img.size) * scale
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


def build():
    setup()
    arm = skeleton()
    head(arm)
    hair()
    outfit()
    hands(arm)
    lower()
    stats()
    bind(arm)
    poses(arm)
    guides()
    studio()
    scene.eevee.taa_render_samples = 32
    scene.render.compositor_device = "CPU"
    scene.render.filepath = "//kanamori_"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.view_layer.update()
    print("Bones", len(arm.data.bones))
    bpy.ops.wm.save_as_mainfile(filepath=str(MODEL), compress=True)


def preview(eevee):
    if eevee:
        scene.eevee.taa_render_samples = 5
    else:
        select_cpu()
        scene.cycles.samples = 6
    scene.frame_set(1)
    proof("turn", [0, 45, 90, 180], 1050, 625, 1300)
    for frame, angle in [
        (25, 67),
        (49, 34),
        (73, 0),
        (97, 0),
        (121, -12),
        (145, 5),
        (169, 19),
    ]:
        scene.frame_set(frame)
        proof(
            f"pose{frame}_",
            [angle],
            850,
            515 if frame in (25, 49) else 625,
            1110 if frame in (25, 49) else 1310,
        )
    scene.frame_set(97)
    proof("standing", [0, 38, 90, 180], 960, 625, 1290)
    for frame in (97, 145, 169):
        scene.frame_set(frame)
        proof(f"portrait{frame}_", [0, 32], 660, 140, 300)


def benchmark():
    WORK.mkdir(parents=True, exist_ok=True)
    scene.frame_set(97)
    camera(15, 625, 1320)
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 32
    scene.render.filepath = str(WORK / "eevee_1080x1920.png")
    t = perf_counter()
    bpy.ops.render.render(write_still=True)
    print(f"EEVEE 1080x1920, 32 samples, PNG: {perf_counter() - t:.2f} s", flush=True)


def lineup(path, eevee):
    # Both rigs use the same stage, lights, lens, compositor and floor.
    with bpy.data.libraries.load(str(path.resolve()), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c not in ("Guides", "Studio")]
    for col in dst.collections:
        scene.collection.children.link(col)
    a = bpy.data.objects["Minase | Pose"]
    b = bpy.data.objects["Kanamori | Pose"]

    def hierarchy(arm):
        return {
            bone.name: (bone.parent.name if bone.parent else None, bone.use_connect)
            for bone in arm.data.bones
        }

    assert hierarchy(a) == hierarchy(b) and len(a.data.bones) == 19
    print("Matching bone names, parents and connections", flush=True)
    if eevee:
        scene.eevee.taa_render_samples = 5
    else:
        select_cpu()
        scene.cycles.samples = 8
    scene.frame_set(97)
    for rig, x in [(a, -0.39), (b, 0.32)]:
        rig.location.x = x
    proof("cast", [0], 1440, 625, 1315)
    a.rotation_euler.z = radians(32)
    b.rotation_euler.z = radians(-32)
    a.location.x = -0.31
    b.location.x = 0.29
    camera(0, 283, 995)
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 920
    scene.render.filepath = str(WORK / "conversation.png")
    bpy.ops.render.render(write_still=True)


def main():
    global scene
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument(
        "--load", action="store_true", help="Reopen kanamori.blend without rebuilding"
    )
    args.add_argument(
        "--benchmark",
        action="store_true",
        help="Time a vertical 32-sample EEVEE render",
    )
    args.add_argument(
        "--lineup",
        type=Path,
        nargs="?",
        const=HERE / "minase.blend",
        help="Append Minase to the preview in memory, optionally from a specific blend",
    )
    args.add_argument("--preview", choices=["cycles", "eevee"])
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    opts = args.parse_args(argv)
    if opts.load:
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        scene = bpy.context.scene
    else:
        build()
    if opts.benchmark:
        benchmark()
    if opts.preview:
        preview(opts.preview == "eevee")
    if opts.lineup:
        lineup(opts.lineup, opts.preview == "eevee")


if __name__ == "__main__":
    main()
