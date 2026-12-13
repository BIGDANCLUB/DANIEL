"""Reusable metre-scale geometry, paint and summer daylight for draft 1."""

from math import cos, pi, sin, tau
from pathlib import Path

import bpy  # isort: skip
import bmesh  # isort: skip
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WORK = BASE / ".work" / "d1"
WORK.mkdir(parents=True, exist_ok=True)


def init():
    global scene, materials, group, parent
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    r = scene.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps = 30
    r.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.eevee.taa_render_samples = 32
    materials = {}
    group = scene.collection
    parent = None
    return scene


def layer(name, root=None):
    global group, parent
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    parent = root
    return group


def color(hexcode):
    return tuple((int(hexcode[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1.0,)


def paint(name, h, metal=0, rough=0.45, glow=0, alpha=1, coat=0):
    m = materials[name] = bpy.data.materials.new(name)
    c = color(h)
    m.diffuse_color = (*c[:3], alpha)
    bs = m.node_tree.nodes.get("Principled BSDF")
    for key, v in [
        ("Base Color", c),
        ("Metallic", metal),
        ("Roughness", rough),
        ("Coat Weight", coat),
        ("Coat Roughness", 0.15),
        ("Emission Color", c),
        ("Emission Strength", glow),
    ]:
        bs.inputs[key].default_value = v
    if alpha < 1:
        bs.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = False
        m.use_transparent_shadow = True
    return m


def obj(name, data, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    group.objects.link(o)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def empty(name, loc=(0, 0, 0)):
    o = obj(name, None, loc)
    o.empty_display_type = "PLAIN_AXES"
    o.empty_display_size = 0.13
    return o


def mesh(
    name,
    verts,
    faces,
    mat,
    loc=(0, 0, 0),
    smooth=False,
    bevel=0,
    rot=(0, 0, 0),
    fix=False,
):
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    if fix:
        bm = bmesh.new()
        bm.from_mesh(d)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(d)
        bm.free()
    d.materials.append(materials[mat] if isinstance(mat, str) else mat)
    if smooth:
        d.polygons.foreach_set("use_smooth", np.ones(len(d.polygons), bool))
    o = obj(name, d, loc, rot)
    if bevel:
        mod = o.modifiers.new("Rolled edge", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        mod.harden_normals = True
    return o


def box(name, p, size, mat, b=0, rot=(0, 0, 0)):
    x, y, z = [v / 2 for v in size]
    return mesh(
        name,
        [(i * x, j * y, k * z) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)],
        [
            (0, 2, 3, 1),
            (4, 5, 7, 6),
            (0, 1, 5, 4),
            (1, 3, 7, 5),
            (3, 2, 6, 7),
            (2, 0, 4, 6),
        ],
        mat,
        p,
        bevel=b,
        rot=rot,
    )


def grid(name, rows, mat, loop=False, cap=False, smooth=True, b=0):
    w = len(rows[0])
    l = w * (len(rows) - 1)
    f = [
        (j + i, j + (i + 1) % w, j + w + (i + 1) % w, j + w + i)
        for j in range(0, l, w)
        for i in range(w if loop else w - 1)
    ]
    if cap:
        f += [tuple(reversed(range(w))), tuple(range(l, l + w))]
    return mesh(
        name, [p for row in rows for p in row], f, mat, smooth=smooth, bevel=b, fix=cap
    )


def oval(name, p, r, mat, n=20, k=12, rot=(0, 0, 0), smooth=True):
    v = [
        (r[0] * cos(t) * sin(a), r[1] * sin(t) * sin(a), -r[2] * cos(a))
        for a in [pi * j / k for j in range(1, k)]
        for t in [tau * i / n for i in range(n)]
    ]
    m = len(v)
    v += [(0, 0, -r[2]), (0, 0, r[2])]
    f = [
        (j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i)
        for j in range(0, m - n, n)
        for i in range(n)
    ]
    for i in range(n):
        f.extend([(m, (i + 1) % n, i), (m + 1, m - n + i, m - n + (i + 1) % n)])
    return mesh(name, v, f, mat, p, smooth, rot=rot)


def lathe(name, p, profile, mat, n=36, axis=(0, 0, 1), caps=True):
    R = Vector((0, 0, 1)).rotation_difference(Vector(axis))
    return grid(
        name,
        [
            [
                Vector(p) + R @ Vector((r * cos(tau * i / n), r * sin(tau * i / n), h))
                for i in range(n)
            ]
            for h, r in profile
        ],
        mat,
        True,
        caps,
    )


def pipe(name, path, r, mat, n=10):
    pts = list(map(Vector, path))
    rings = []
    a = None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = (
            d.orthogonal().normalized()
            if a is None or abs(a.dot(d)) > 0.999
            else (a - d * a.dot(d)).normalized()
        )
        v = d.cross(a)
        radius = r[i] if isinstance(r, (list, tuple)) else r
        rings.append(
            [
                p + radius * (a * cos(tau * j / n) + v * sin(tau * j / n))
                for j in range(n)
            ]
        )
    return grid(name, rings, mat, True, True)


def ring(name, p, r, w, mat, axis=(0, 0, 1), n=48):
    return lathe(
        name,
        p,
        [(w * sin(tau * i / 12), r + w * cos(tau * i / 12)) for i in range(13)],
        mat,
        n,
        axis,
        False,
    )


def camera(loc, target, lens=45, name="Preview"):
    c = obj(name, bpy.data.cameras.new(name), loc)
    c.rotation_euler = (
        (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    )
    c.data.lens = lens
    c.data.clip_start = 0.012
    scene.camera = c
    return c


def daylight():
    # A procedural horizon with bright clouds and darker foliage for reflections.
    world = scene.world = bpy.data.worlds.new("Late morning")
    tr = world.node_tree
    tr.nodes.clear()

    def new(label, x, y):
        a = tr.nodes.new("ShaderNode" + label)
        a.location = (x, y)
        return a

    link = tr.links.new
    co = new("TexCoord", -950, 100)
    xyz = new("SeparateXYZ", -730, 120)
    link(co.outputs["Normal"], xyz.inputs[0])
    add = new("Math", -510, 140)
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = -0.85
    add.inputs[2].default_value = 0.35
    link(xyz.outputs[2], add.inputs[0])
    noise = new("TexNoise", -730, -200)
    link(co.outputs["Normal"], noise.inputs[0])
    noise.inputs["Scale"].default_value = 7
    noise.inputs["Detail"].default_value = 4
    grad = new("ValToRGB", -265, 110)
    link(add.outputs[0], grad.inputs[0])
    cr = grad.color_ramp
    cr.elements[0].color = color("817878")
    cr.elements[1].color = color("4389fe")
    for pos, h in [
        (0.22, "b0a499"),
        (0.27, "444655"),
        (0.33, "263549"),
        (0.36, "e2f7ff"),
        (0.55, "80c6ff"),
    ]:
        cr.elements.new(pos).color = color(h)
    clouds = new("ValToRGB", -265, -175)
    link(noise.outputs[0], clouds.inputs[0])
    clouds.color_ramp.elements[0].position = 0.56
    clouds.color_ramp.elements[1].position = 0.67
    mix = new("MixRGB", 10, 80)
    sky = new("Math", -235, 360)
    sky.operation = "GREATER_THAN"
    sky.inputs[1].default_value = 0.385
    link(add.outputs[0], sky.inputs[0])
    mask = new("Math", -20, 375)
    mask.operation = "MULTIPLY"
    link(sky.outputs[0], mask.inputs[0])
    link(clouds.outputs[0], mask.inputs[1])
    link(mask.outputs[0], mix.inputs[0])
    link(grad.outputs[0], mix.inputs[1])
    mix.inputs[2].default_value = (1.55, 1.62, 1.78, 1)
    bg = new("Background", 235, 60)
    link(mix.outputs[0], bg.inputs[0])
    link(bg.outputs[0], new("OutputWorld", 490, 50).inputs[0])
    for name, direction, strength, angle, tint in [
        ("Sun", (-5, -4, 8), 2.25, 0.145, "fff0d9"),
        ("Sky", (4, 1, 5), 0.68, 0.55, "d7e9ff"),
    ]:
        l = bpy.data.lights.new(name, "SUN")
        l.energy = strength
        l.angle = angle
        l.color = color(tint)[:3]
        l.use_shadow = name == "Sun"
        obj(name, l, direction, Vector(direction).to_track_quat("Z", "Y").to_euler())


def save(path):
    bpy.context.view_layer.update()
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type == "VIEW_3D":
                v = a.spaces.active
                v.region_3d.view_perspective = "CAMERA"
                v.overlay.show_overlays = False
                v.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
