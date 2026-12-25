"""Noise, painted backgrounds and sun sets shared by the outdoor episodes."""

from script import *
from people import *


def fbm(h, w, seed, octaves=6, base=(4, 8), gain=0.55, wrap=True):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), "f")
    for k in range(octaves):
        a = rng.standard_normal((base[0] * 2**k + 1, base[1] * 2**k), dtype="f")
        if wrap:
            a = np.c_[a, a[:, :1]]
        out += cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) * gain**k
    return out


def image(rgb, alpha=None, name="img"):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=alpha is not None, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    buf = np.ones((h, w, 4), "f")
    buf[:, :, :3] = rgb
    if alpha is not None:
        buf[:, :, 3] = alpha
    im.pixels.foreach_set(buf.ravel())
    im.update()
    return im


def dome(rgb):
    bpy.context.scene.world = w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    w.cycles.sampling_method = "NONE"
    nt = w.node_tree
    tex = nt.nodes.new("ShaderNodeTexEnvironment")
    tex.image = image(np.maximum(0, rgb).astype("f"), name="Sky")
    nt.links.new(tex.outputs[0], nt.nodes["Background"].inputs[0])


def polar(h=1024, w=2048):
    lat = (((np.arange(h, dtype="f") + 0.5) / h - 0.5) * pi)[:, None]
    lon = (((np.arange(w, dtype="f") + 0.5) / w - 0.5) * 2 * pi)[None, :]
    return lat, lon


def ramp(x, stops):
    xs = [s for s, _ in stops]
    c = np.array([v for _, v in stops], "f")
    return np.stack([np.interp(x, xs, c[:, k]) for k in range(3)], -1).astype("f")


def suns(rows):
    for d, p, c, ang in rows:
        o = obj(bpy.data.lights.new("sun", "SUN"))
        o.data.energy = p
        o.data.color = col(c)
        o.data.angle = rad(ang)
        o.rotation_euler = V(d).to_track_quat("Z", "Y").to_euler()


def grid(size, n, height, m, at=(0, 0)):
    """Ground patch. height(x, y) takes arrays."""
    a = np.linspace(-0.5, 0.5, n + 1, dtype="f")
    a = np.sign(a) * (2 * np.abs(a)) ** 1.7 / 2 * size  # finer near the middle
    x, y = np.meshgrid(a + at[0], a + at[1])
    z = height(x, y)
    v = np.stack([x, y, z], -1).reshape(-1, 3)
    i = np.arange(n * (n + 1)).reshape(n, n + 1)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + n + 2, i + n + 1], -1)
    o = mesh((0, 0, 0), v.tolist(), f.tolist(), m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def rock(p, d, colour="a9694a", seed=1, rough=0.22, rot=0.0):
    g = bmesh.new()
    bmesh.ops.create_icosphere(g, subdivisions=4, radius=0.5)
    r = random.Random(seed)
    waves = [(V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1.4))) * f, r.uniform(0, 6), a) for f, a in ((2.2, 1), (3.6, 0.7), (6.5, 0.4), (12, 0.18), (12, 0.18)) for _ in range(2)]
    for v in g.verts:
        k = sum(a * sin(w.dot(v.co) * 2 + ph) for w, ph, a in waves)
        # Bedded sandstone: step the profile a little.
        v.co *= 1 + rough * 0.34 * k
        v.co.z += 0.008 * sin(v.co.z * 26)
        v.co = V((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))
    me = bpy.data.meshes.new("rock")
    g.to_mesh(me)
    for q in me.polygons:
        q.use_smooth = True
    me.materials.append(mat(colour, 0.88, grain=7))
    o = obj(me, p)
    o.rotation_euler.z = rot
    return o


def blades(xy, h, lean, width, m, seed=0):
    """One mesh of upright grass blades at the given points."""
    rng = np.random.default_rng(seed)
    n = len(xy)
    a = rng.uniform(0, 2 * pi, n)
    L = rng.uniform(0.55, 1, n) * h
    dx, dy = np.cos(a) * width, np.sin(a) * width
    lx, ly = rng.normal(0, lean, n), rng.normal(0, lean, n)
    z = np.zeros(n)
    v = np.stack([np.c_[xy[:, 0] - dx, xy[:, 1] - dy, z], np.c_[xy[:, 0] + dx, xy[:, 1] + dy, z], np.c_[xy[:, 0] + lx, xy[:, 1] + ly, L]], 1).reshape(-1, 3)
    return mesh((0, 0, 0), v.tolist(), [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(n)], m)
