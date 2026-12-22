from script import *
import os

THREADS = 4 if (W.parent / "models/done.flag").is_file() else 2
os.environ["OMP_NUM_THREADS"] = str(THREADS)
if hasattr(os, "sched_setaffinity"):
    os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[:THREADS])
import bpy, bmesh, math, random, time, cv2, numpy as np
from mathutils import Vector as V, Matrix, Quaternion as Q, Euler
from math import pi, sin, cos, sqrt, radians as rad

cv2.setNumThreads(1)


def clamp(x):
    return min(1, max(0, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def smooth(t, a, b):
    return ease((t - a) / (b - a))


def mix(a, b, u):
    return a + (b - a) * u


def loc(a, b, u):
    return V(a).lerp(V(b), u)


def col(h):
    return (
        tuple((int(h[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
        if isinstance(h, str)
        else tuple(h)
    )


def node(m, n):
    return m.node_tree.nodes.new("ShaderNode" + n)


def wire(m, a, b, j=0, i=0):
    m.node_tree.links.new(a.outputs[j], b.inputs[i])


def mat(h, r=0.42, metal=0, light=0, grain=0):
    if isinstance(h, bpy.types.Material):
        return h
    key = (h, r, metal, light, grain)
    if key in mats:
        return mats[key]
    m = mats[key] = bpy.data.materials.new(str(h))
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*col(h), 1)
    p.inputs["Roughness"].default_value = r
    p.inputs["Metallic"].default_value = metal
    if light:
        p.inputs["Emission Color"].default_value = (*col(h), 1)
        p.inputs["Emission Strength"].default_value = light
        m.cycles.emission_sampling = "NONE"
    if grain:
        n = node(m, "TexNoise")
        n.inputs["Scale"].default_value = grain
        n.inputs["Detail"].default_value = 4
        wire(m, node(m, "TexCoord"), n, "Object", "Vector")
        b = node(m, "Bump")
        b.inputs["Strength"].default_value = 0.35
        b.inputs["Distance"].default_value = 0.008 if grain < 10 else 0.0015
        wire(m, n, b, 0, "Height")
        wire(m, b, p, 0, "Normal")
        ramp = node(m, "ValToRGB")
        for e, k in zip(ramp.color_ramp.elements, [0.31, 1.45]):
            e.color = (*(v * k for v in col(h)), 1)
        wire(m, n, ramp)
        wire(m, ramp, p, 0, "Base Color")
    return m


def obj(data=None, p=(0, 0, 0), par=None, name="unit"):
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    if par is not None:
        o.parent = par
    o.location = p
    return o


def mesh(p, v, f, m, par=None):
    d = bpy.data.meshes.new("mesh")
    d.from_pydata(v, [], f)
    d.materials.append(mat(m))
    return obj(d, p, par)


def shape(kind, p, d, m, bevel=0, par=None, profile=0.0):
    m = mat(m)
    key = (kind, tuple(d), m, bevel, profile)
    if key not in cache:
        g = bmesh.new()
        if kind == "box":
            bmesh.ops.create_cube(g, size=1)
        elif kind == "ball":
            bmesh.ops.create_uvsphere(g, u_segments=24, v_segments=14, radius=0.5)
        else:
            bmesh.ops.create_cone(g, cap_ends=True, segments=32, radius1=0.5, radius2=0.5, depth=1)
        bmesh.ops.scale(g, vec=V(d), verts=g.verts[:])
        if bevel:
            bmesh.ops.bevel(
                g,
                geom=g.edges[:],
                offset=min(bevel, min(d) * 0.49),
                segments=4,
                affect="EDGES",
                profile=profile,
            )
        for f in g.faces:
            f.smooth = kind == "ball" or kind == "tube" and len(f.verts) == 4
        a = cache[key] = bpy.data.meshes.new(kind)
        g.to_mesh(a)
        g.free()
        a.materials.append(m)
    return obj(cache[key], p, par)


def box(p, d, m, b=0, par=None, profile=0.0):
    # Profile 0 cuts a stepped notch along every edge. Use 0.5 for a round edge.
    return shape("box", p, d, m, b, par, profile)


def ball(p, d, m, par=None):
    return shape("ball", p, d, m, 0, par)


def cyl(p, r, h, m, par=None):
    return shape("tube", p, (2 * r, 2 * r, h), m, 0, par)


def rod(a, b, r, m, par=None):
    delta = V(b) - V(a)
    o = cyl((V(a) + V(b)) * 0.5, r, delta.length, m, par)
    o.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return o


def label(s, p, h, m, par=None):
    f = bpy.data.curves.new("type", "FONT")
    f.body = s
    f.size = h
    f.align_x = f.align_y = "CENTER"
    f.extrude = 0.0008
    f.materials.append(mat(m))
    o = obj(f, p, par)
    o.rotation_euler.x = pi / 2
    return o


def lamp(p, power, color="ffffff", size=1, at=None, par=None):
    d = bpy.data.lights.new("light", "AREA" if at is not None else "POINT")
    o = obj(d, p, par)
    d.energy = power
    d.color = col(color)
    if at is not None:
        d.shape = "DISK"
        d.size = size
        o.rotation_euler = (V(at) - V(p)).to_track_quat("-Z", "Y").to_euler()
    else:
        d.shadow_soft_size = size
    return o


def cam(p, at, lens=40, roll=0, shake=0.002, focus=0):
    o = bpy.context.scene.camera
    t = state.t
    o.location = V(p) + V((sin(13 * t), sin(t * 9), cos(11 * t))) * shake
    v = V(at) - o.location
    o.rotation_euler = (
        v.to_track_quat("-Z", "Y") @ Q((0, 0, 1), rad(roll) + shake * 1.7 * sin(t * 6))
    ).to_euler()
    o.data.lens = lens
    o.data.dof.use_dof = bool(focus)
    o.data.dof.focus_distance = v.length
    o.data.dof.aperture_fstop = focus or 4


class state:
    pass


mats = {}
cache = {}


def reset(full=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cache.clear()
    mats.clear()
    state.full = full
    state.t = 0
    random.seed(122)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.render.threads_mode = "FIXED"
    s.render.threads = THREADS
    s.cycles.device = "CPU"
    s.render.use_persistent_data = True
    s.cycles.max_bounces = 3 if full else 0
    s.cycles.diffuse_bounces = 1 if full else 0
    s.cycles.glossy_bounces = 2 if full else 1
    s.cycles.transparent_max_bounces = 10
    s.cycles.use_denoising = full
    s.cycles.denoising_prefilter = "NONE"
    s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    s.cycles.use_adaptive_sampling = False
    s.cycles.samples = 6 if full else 1
    s.cycles_curves.shape = "THICK"
    s.cycles_curves.subdivisions = 1
    s.render.resolution_percentage = 100
    s.render.resolution_x = 720 if full else 360
    s.render.resolution_y = 1280 if full else 640
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = 0.12
    s.world = bpy.data.worlds.new("dusk")
    s.world.use_nodes = True
    s.world.cycles.sampling_method = "NONE"
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.1, 0.15, 0.25, 1)
    s.camera = obj(bpy.data.cameras.new("lens"))
    s.camera.data.clip_start = 0.012
    return s


def render(path):
    s = bpy.context.scene
    s.render.filepath = str(path)
    t = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    return time.perf_counter() - t


def draft_lighting(actors_only=False):
    """Low-noise Cycles preview shader, world-space sky, key and fire rim."""
    for m in list(bpy.data.materials):
        if actors_only and m in mats.values():
            continue
        if not m.node_tree:
            continue
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        out = nt.nodes.get("Material Output")
        if (
            not bs
            or not out
            or m.name.startswith("gas")
            or bs.inputs["Emission Strength"].default_value > 0
        ):
            continue
        if not out.inputs[0].links or out.inputs[0].links[0].from_node != bs:
            continue
        if (bs.inputs["Alpha"].is_linked and "Rescue" not in nt.nodes) or bs.inputs[
            "Alpha"
        ].default_value < 0.99:
            continue
        normal = node(m, "NewGeometry")
        key = node(m, "VectorMath")
        key.operation = "DOT_PRODUCT"
        key.inputs[1].default_value = (0.41, -0.629, 0.66)
        wire(m, normal, key, "Normal", 0)
        ramp = node(m, "ValToRGB")
        a, b = ramp.color_ramp.elements
        a.position = 0
        b.position = 1
        a.color = (0.138, 0.202, 0.306, 1) if actors_only else (0.11, 0.16, 0.25, 1)
        b.color = (1.36, 1.25, 1.18, 1)
        wire(m, key, ramp, "Value", 0)
        rim = node(m, "VectorMath")
        rim.operation = "DOT_PRODUCT"
        rim.inputs[1].default_value = (-0.86, 0.43, 0.29)
        wire(m, normal, rim, "Normal", 0)
        add = node(m, "MixRGB")
        add.blend_type = "ADD"
        wire(m, rim, add, "Value", 0)
        wire(m, ramp, add, 0, 1)
        add.inputs[2].default_value = (1.49, 0.55, 0.22, 1)
        blend = node(m, "MixRGB")
        blend.blend_type = "MULTIPLY"
        blend.inputs[0].default_value = 1
        base = bs.inputs["Base Color"]
        if base.is_linked:
            nt.links.new(base.links[0].from_socket, blend.inputs[1])
        else:
            blend.inputs[1].default_value = base.default_value
        wire(m, add, blend, 0, 2)
        em = node(m, "Emission")
        wire(m, blend, em)
        wire(m, em, out)
        m.cycles.emission_sampling = "NONE"


def diagram_shader():
    # Direct normal-based shading, including glowing trim. Supersample the edges.
    for m in bpy.data.materials:
        if m.node_tree and (bs := m.node_tree.nodes.get("Principled BSDF")):
            bs.inputs["Emission Strength"].default_value = 0
    draft_lighting()


def panorama(dusk=False, city=False):
    """Wrap a sky in scene space. Clouds and the horizon stay put through a moving shot."""
    nx, ny = 2048, 512
    rng = np.random.default_rng(228)
    h = np.linspace(-0.18, 1.35, ny, dtype="f")[:, None]
    cloud = np.zeros((ny, nx), "f")
    for k in range(5):
        a = rng.standard_normal((6 * 2**k, 17 * 2**k), dtype="f")
        cloud += cv2.resize(a, (nx, ny), interpolation=cv2.INTER_CUBIC) * 0.54**k
    soft = np.clip(0.57 + 0.23 * cloud, 0, 1)

    def ramp(start, end, c, d):
        u = np.clip((h - start) / (end - start), 0, 1) ** 0.84
        return (1 - u[..., None]) * np.array(c) + u[..., None] * np.array(d)

    if dusk:
        sky = ramp(-0.01, 0.31, (1.6, 0.473, 0.154), (0.039, 0.175, 0.43))
        sky = sky * (1 - 0.47 * soft[..., None])
        sky += 0.17 * (1 - soft[..., None]) * np.exp(-abs(h[..., None] - 0.12) * 9)
    else:
        sky = ramp(0.03, 0.48, (0.045, 0.078, 0.114), (0.002, 0.006, 0.018))
        sky = sky * (0.27 + 0.92 * soft[..., None] ** 2)
        sky += np.array([0.045, 0.017, 0.008]) * np.exp(-abs(h[..., None]) * 13)
    if city and not dusk:
        # Light scattered up into the underside of low storm clouds.
        az = np.linspace(0, 2 * pi, nx, dtype="f")[None, :]
        pools = (0.5 + 0.25 * np.sin(7 * az - 1.9) + 0.25 * np.sin(13 * az + 0.2)) ** 2
        low = (0.31 + 0.69 * pools) * np.exp(-abs(h - 0.104 + 0.046 * cloud) * 4.3)
        breaklight = np.clip(0.54 + 0.29 * cloud, 0, 1) ** 2
        sky += (0.19 + 0.81 * breaklight[..., None]) * np.array([0.022, 0.039, 0.064])
        sky += (low * (0.36 + 0.98 * soft))[..., None] * np.array([0.117, 0.059, 0.024])
    im = bpy.data.images.new("Twilight", nx, ny, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    buf = np.ones((ny, nx, 4), "f")
    buf[:, :, :3] = sky
    im.pixels.foreach_set(buf.ravel())
    im.update()
    m = bpy.data.materials.new("Skyline")
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"
    tex = node(m, "TexImage")
    tex.image = im
    em = node(m, "Emission")
    wire(m, tex, em)
    wire(m, em, m.node_tree.nodes["Material Output"])
    v = []
    for j in range(129):
        a = j * pi / 64
        for z in (-0.18, 1.35):
            v.append((68 * cos(a), 68 * sin(a), 68 * z + 1.34))
    o = mesh((0, 0, 0), v, [(k, k + 2, k + 3, k + 1) for k in range(0, 256, 2)], m)
    o.visible_shadow = False
    o.visible_diffuse = False
    uv = o.data.uv_layers.new()
    for loop in o.data.loops:
        i = loop.vertex_index
        uv.data[loop.index].uv = (i // 2 / 128, i % 2)
