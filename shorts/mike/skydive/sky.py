"""Sky, ground, canopies and parachute gear. z is up, metres."""

from script import *
from people import *
from set_bus import chrome, led, pipe
from mathutils.bvhtree import BVHTree

ORANGE, WHITE, BLUE, RED = "f0641e", "f4f1ea", "1f6fc4", "d8281e"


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


def world(alt=1500.0, spin=0.0, bright=1.0, haze=1.0):
    """Painted sky all round, and a patchwork of fields below for a lens at height alt."""
    H, WW = 1280, 2560
    v = (np.arange(H, dtype="f") + 0.5) / H
    lat = (v - 0.5)[:, None] * pi
    lon = (((np.arange(WW, dtype="f") + 0.5) / WW - 0.5) * 2 * pi)[None, :]
    s = np.clip(lat / (pi / 2), 0, 1)
    low, mid, top = np.array([0.42, 0.68, 0.95]), np.array([0.1, 0.33, 0.8]), np.array([0.02, 0.11, 0.42])
    a = np.clip(s / 0.28, 0, 1)[..., None] ** 0.8
    b = np.clip((s - 0.2) / 0.8, 0, 1)[..., None]
    sky = (low * (1 - a) + mid * a) * (1 - b) + top * b
    sky = np.broadcast_to(sky, (H, WW, 3)).copy()
    n = fbm(H, WW, 5, 7, (7, 12))
    puff = np.clip((n - 0.45) * 1.15, 0, 1) * np.clip((lat + 0.02) / 0.1, 0, 1) * np.clip((1.05 - lat) / 0.5, 0, 1)
    under = np.clip(np.roll(n, 14, 0) - n + 0.35, 0, 1)
    cloud = np.array([1.05, 1.03, 1.0]) * (0.72 + 0.32 * under[..., None])
    sky += (cloud - sky) * (puff[..., None] ** 1.2 * 0.93)
    # Ground seen through the lower half.
    dep = np.maximum(-lat, 1e-3)
    dist = alt / np.tan(np.minimum(dep, pi / 2 - 1e-3))
    gx, gy = dist * np.cos(lon + spin), dist * np.sin(lon + spin)
    wob = 26 * np.sin(gx / 310) + 21 * np.sin(gy / 270 + 1)
    size = 230.0
    cx, cy = np.floor((gx + 0.3 * gy + wob) / size), np.floor((gy - 0.25 * gx + wob) / (size * 0.72))
    r1 = np.modf(np.abs(np.sin(cx * 12.9898 + cy * 78.233) * 43758.5453))[0]
    r2 = np.modf(np.abs(np.sin(cx * 39.346 + cy * 11.135) * 24634.6345))[0]
    pal = np.array([[0.16, 0.3, 0.06], [0.25, 0.39, 0.09], [0.42, 0.44, 0.15], [0.55, 0.45, 0.2], [0.1, 0.22, 0.06], [0.33, 0.25, 0.13]], "f")
    g = pal[np.minimum(5, (r1 * 6).astype(int))] * (0.82 + 0.36 * r2)[..., None]
    fx = np.modf(np.abs((gx + 0.3 * gy + wob) / size))[0]
    fy = np.modf(np.abs((gy - 0.25 * gx + wob) / (size * 0.72)))[0]
    edge = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy))
    g = np.where((edge < 0.03)[..., None], np.array([0.07, 0.15, 0.05]), g)
    rows = 0.5 + 0.5 * np.sin((gx * np.cos(r1 * 6) + gy * np.sin(r1 * 6)) / 5)
    g = g * (0.94 + 0.1 * rows * np.clip(1 - dist / (alt * 1.6), 0, 1))[..., None]
    road = np.abs(gy * 0.92 + gx * 0.39 - 340 + 60 * np.sin(gx / 700)) < 11
    g = np.where(road[..., None], np.array([0.62, 0.58, 0.5]), g)
    river = np.abs(gx - 0.35 * gy + 520 + 160 * np.sin(gy / 420)) < 46
    g = np.where(river[..., None], np.array([0.12, 0.33, 0.45]), g)
    fog = 1 - np.exp(-(dist / (alt * 9 + 900)) * haze)
    g = g * (1 - fog[..., None]) + np.array([0.42, 0.66, 0.92]) * fog[..., None]
    sky = np.where((lat < 0)[..., None], g * 0.92, sky)
    bpy.context.scene.world = w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    w.cycles.sampling_method = "NONE"
    nt = w.node_tree
    tex = nt.nodes.new("ShaderNodeTexEnvironment")
    tex.image = image(np.maximum(0, sky) * bright, name="Sky")
    nt.links.new(tex.outputs[0], nt.nodes["Background"].inputs[0])


def suns(key=(-0.5, -0.65, 0.75), k=3.4, fill=1.15, rim=1.5, under=0.55):
    for d, p, c, ang in (
        (key, k, "ffeccb", 1.5),
        ((0.7, -0.7, 0.35), fill, "bcdcff", 30),
        ((0.25, 0.9, 0.55), rim, "fff0d6", 6),
        ((0.1, -0.35, -1), under, "b7d69a", 30),
    ):
        o = obj(bpy.data.lights.new("sun", "SUN"))
        o.data.energy = p
        o.data.color = col(c)
        o.data.angle = rad(ang)
        o.rotation_euler = V(d).to_track_quat("Z", "Y").to_euler()


def clouds(n=7, seed=3, spread=9, depth=(6, 16), size=(3, 6)):
    """Soft billboards that stream upwards past a falling body."""
    rng = random.Random(seed)
    items = []
    yy, xx = np.mgrid[-1:1:256j, -1:1:256j].astype("f")
    for k in range(3):
        f = fbm(256, 256, 40 + k, 6, (3, 3), 0.6, False)
        al = np.clip(1.25 - 1.55 * np.sqrt(xx**2 + (yy * 1.35) ** 2) + 0.33 * f, 0, 1) ** 1.3 * 0.82
        al *= np.clip((1 - np.maximum(np.abs(xx), np.abs(yy))) / 0.22, 0, 1)
        shade = np.clip(0.86 + 0.16 * yy + 0.08 * f, 0, 1.1)[..., None] * np.array([1.0, 1.0, 1.02])
        m = bpy.data.materials.new("Cloud")
        m.use_nodes = True
        m.cycles.emission_sampling = "NONE"
        tex = node(m, "TexImage")
        tex.image = image(shade, al, "Cloud")
        em, tr, mx = node(m, "Emission"), node(m, "BsdfTransparent"), node(m, "MixShader")
        wire(m, tex, em)
        m.node_tree.links.new(tex.outputs["Alpha"], mx.inputs[0])
        wire(m, tr, mx, 0, 1)
        wire(m, em, mx, 0, 2)
        wire(m, mx, m.node_tree.nodes["Material Output"])
        items.append(m)
    out = []
    for k in range(n):
        s = rng.uniform(*size)
        o = mesh((0, 0, 0), [(-s, 0, -s * 0.7), (s, 0, -s * 0.7), (s, 0, s * 0.7), (-s, 0, s * 0.7)], [(0, 1, 2, 3)], items[k % 3])
        uv = o.data.uv_layers.new()
        for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l.uv = c
        o.visible_shadow = o.visible_glossy = False
        out.append((o, rng.uniform(-spread, spread), rng.uniform(*depth), rng.uniform(0, 1), rng.uniform(0.8, 1.25)))

    def go(t, speed=16, centre=(0, 0, 0), span=30):
        c = V(centre)
        for o, x, y, ph, k in out:
            o.location = c + V((x, y, ((ph + t * speed * k / span) % 1 - 0.5) * span))

    return go


# ---------------------------------------------------------------- cloth


def nylon(h, glow=0.16):
    m = mat(h, 0.55).copy()
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (*col(h), 1)
    p.inputs["Emission Strength"].default_value = glow
    m.cycles.emission_sampling = "NONE"
    return m


class Canopy:
    """Nine-cell ram-air wing. pinch 0 is a clean wing, 1 a bow-tie choked in the middle."""

    NS, NC = 72, 13
    CELLS = 9

    def __init__(self, a=ORANGE, b=WHITE, span=4.7, chord=2.05, drop=3.3):
        self.span, self.chord, self.drop = span, chord, drop
        self.root = obj()
        ns, nc = self.NS, self.NC
        faces, tint = [], []
        ring = 2 * nc
        for i in range(ns):
            for j in range(ring):
                p, q = i * ring + j, i * ring + (j + 1) % ring
                faces.append((p, q, q + ring, p + ring))
                cell = int(i / ns * self.CELLS)
                tint.append(1 if cell % 2 else 0)
        for i in (0, ns):
            faces.append(tuple(i * ring + j for j in range(ring)))
            tint.append(0)
        d = bpy.data.meshes.new("canopy")
        d.from_pydata([(0, 0, 0)] * ((ns + 1) * ring), [], faces)
        for h in (a, b):
            d.materials.append(nylon(h))
        d.polygons.foreach_set("material_index", tint)
        d.polygons.foreach_set("use_smooth", [True] * len(faces))
        self.o = obj(d, par=self.root)
        c = bpy.data.curves.new("lines", "CURVE")
        c.dimensions = "3D"
        c.bevel_depth = 0.0045
        c.bevel_resolution = 1
        c.materials.append(mat("e9e6dc", 0.6))
        self.ribs = [(i, j) for i in range(0, ns + 1, 8) for j in (1, 4, 8, 11)]
        self.sp = []
        for _ in self.ribs:
            s = c.splines.new("POLY")
            s.points.add(4)
            self.sp.append(s.points)
        self.lines = obj(c, par=self.root)
        web = mat("20262e", 0.62, grain=30)
        for i in (-1, 1):
            for j in (-1, 1):
                o = rod((i * 0.125, 0.0, 0.0), (i * 0.17, 0.03 * j, 0.43), 0.012, web, self.root)
                o.scale = (1.5, 0.5, 1)

    def shape(self, t=0, pinch=0.0, open=1.0, flap=0.05, knot=None, seed=0.0, steer=0.0):
        """Vertices in canopy space. Risers meet around the origin, the wing sits drop above."""
        ns, nc = self.NS, self.NC
        s = np.linspace(-1, 1, ns + 1)[:, None]
        c = np.linspace(0, 1, nc)[None, :]
        half = self.span / 2 * (0.16 + 0.84 * open)
        R = self.drop * 1.28
        th = s * half / R
        neck = np.abs(s) ** 0.85
        w = 1 - pinch * 0.86 * np.exp(-((s + 0.12 * pinch) / 0.34) ** 2)
        chord = self.chord * w * (0.35 + 0.65 * open)
        prof = (np.sqrt(np.maximum(c, 1e-5)) * 1.48 - 0.63 * c - 1.76 * c**2 + 1.42 * c**3 - 0.52 * c**4) * 0.36
        scal = np.abs(np.cos(pi * (s + 1) / 2 * self.CELLS))
        thick = chord * prof * (1 - 0.42 * scal**2 * np.ones_like(c)) * (0.5 + 0.5 * open)
        wave = flap * (np.sin(9 * s + 11 * t + seed) * 0.6 + np.sin(17 * s - 15 * t + 5 * c + seed)) * (0.3 + 0.7 * c)
        crump = pinch * (0.16 * np.sin(23 * s + 7 * c + 9 * t + seed) + 0.12 * np.sin(13 * s - 17 * c - 6 * t)) * np.exp(-((s / 0.7) ** 2))
        x = np.sin(th) * R * np.ones_like(c)
        z = self.drop - R + np.cos(th) * R - pinch * 0.42 * np.exp(-((s / 0.3) ** 2))
        y = (c - 0.36) * chord + pinch * 0.42 * s * np.sin(3 * t + seed)
        tilt = pinch * 0.85 * np.sign(s) * neck + steer * s
        cy, cz = y * np.cos(tilt) + crump, z + y * np.sin(tilt) + wave + crump
        nx, nz = np.sin(th), np.cos(th)
        top = np.stack([x + nx * thick, cy, cz + nz * thick], -1)
        bot = np.stack([x + 0.0 * thick, cy, cz - 0.12 * thick], -1)
        v = np.concatenate([top, bot[:, ::-1]], 1).reshape(-1, 3).astype("f")
        self.o.data.vertices.foreach_set("co", v.ravel())
        self.o.data.update()
        kn = V(knot) if knot is not None else None
        for (i, j), p in zip(self.ribs, self.sp):
            a = V(bot[i, j])
            side = 1 if i > ns / 2 else -1 if i < ns / 2 else (1 if j % 2 else -1)
            foot = V((side * 0.17, 0.03 * (j - 6) / 6, 0.42))
            for k in range(5):
                u = k / 4
                q = foot.lerp(a, u)
                if kn is not None:
                    # Lines run together through the twist, then fan out.
                    q = foot.lerp(kn, min(1, u / 0.45)) if u <= 0.45 else kn.lerp(a, (u - 0.45) / 0.55)
                    q += V((0.05 * sin(5 * u * pi + i), 0.05 * cos(4 * u * pi + j), 0)) * sin(pi * u)
                p[k].co = (*q, 1)


class Streamer:
    """A failed canopy: long pleated cloth, twisted round an axis from a to b."""

    def __init__(self, a, b, n=70, m=22):
        self.n, self.m = n, m
        f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
        d = bpy.data.meshes.new("streamer")
        d.from_pydata([(0, 0, 0)] * (n * m), [], f)
        for h in (a, b):
            d.materials.append(nylon(h))
        d.polygons.foreach_set("material_index", [(j // 5) % 2 for i in range(n - 1) for j in range(m - 1)])
        d.polygons.foreach_set("use_smooth", [True] * len(f))
        self.o = obj(d)

    def shape(self, a, b, t=0, width=0.8, turns=1.4, phase=0.0, radius=0.0, flap=0.12, grow=1.0):
        a, b = V(a), V(b)
        ax = (b - a).normalized()
        e = ax.orthogonal().normalized()
        g = ax.cross(e)
        e, g, ax_, a_ = (np.array(k) for k in (e, g, ax, a))
        L = (b - a).length * grow
        u = np.linspace(0, 1, self.n)[:, None]
        w = np.linspace(-1, 1, self.m)[None, :]
        ang = 2 * pi * turns * u + phase
        env = np.clip(u * 5, 0.12, 1) * (0.8 + 0.2 * np.sin(5 * u + phase))
        p = w * width / 2 * env
        q = 0.13 * width * np.sin(w * 11 + 5 * u + phase) * env + flap * np.sin(7 * u - 13 * t + phase) * u
        cx = radius * np.cos(ang) * np.clip(4 * u, 0, 1)
        cy = radius * np.sin(ang) * np.clip(4 * u, 0, 1)
        X = cx + p * np.cos(ang + pi / 2) - q * np.sin(ang + pi / 2)
        Y = cy + p * np.sin(ang + pi / 2) + q * np.cos(ang + pi / 2)
        v = a_ + X[..., None] * e + Y[..., None] * g + (u * L)[..., None] * ax_
        self.o.data.vertices.foreach_set("co", v.astype("f").ravel())
        self.o.data.update()


# ---------------------------------------------------------------- gear


class Gear:
    """Harness and container fitted to a character in the rest pose, then carried by the bones."""

    def __init__(self, r, a="20262e", b=ORANGE):
        self.r = r
        rig.pose(r, "rest")
        r.location, r.rotation_euler = (0, 0, 0), (0, 0, 0)
        update()
        dg = bpy.context.evaluated_depsgraph_get()
        vs, fs = [], []
        for o in r.children:
            if o.type != "MESH" or o.hide_render:
                continue
            if (o.get("part") or "").split(".")[0] not in ("Henley", "Jacket", "Denim", "Trousers", "Sweater", "Coat skirts", "Slacks", "Pants", "Skin"):
                continue
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            k = len(vs)
            vs += [e.matrix_world @ v.co for v in me.vertices]
            fs += [[k + i for i in p.vertices] for p in me.polygons]
            e.to_mesh_clear()
        self.tree = BVHTree.FromPolygons(vs, fs)
        B = {b_.name: b_.head_local.copy() for b_ in r.data.bones}
        self.top = B["LeftArm"].z
        self.B = B
        web = mat(a, 0.62, grain=30)
        self.chest = self.mount("Spine2")
        self.pelvis = self.mount("Hips")
        z = self.top
        self.at = {}
        back = self.back(0, z - 0.2)
        for s, i in sides:
            x = i * (0.105 if B["LeftArm"].x > 0.2 else 0.098)
            pts = [self.front(x * (1.25 - 0.25 * u), z - 0.5 + 0.42 * u) for u in np.linspace(0, 1, 9)]
            c = V((x, 0.02, z - 0.06))
            pts += [self.ray(c, V((0, -cos(a_), sin(a_)))) for a_ in np.linspace(0.75, 2.3, 9)]
            self.ribbon(pts, 0.046, web, self.chest)
            self.at["shoulder" + s] = V((x * 1.05, 0.015, z + 0.075))
            p, n = self.front(x * 1.12, z - 0.27)
            self.at["handle" + s] = p + n * 0.03
            # Leg strap.
            h = B[s + "UpLeg"]
            loop = []
            for a_ in np.linspace(0, 2 * pi, 25):
                d = V((cos(a_), sin(a_), 0))
                loop.append(self.ray(V((h.x + i * 0.012, h.y, h.z - 0.1 + 0.07 * i * cos(a_))), d, 0.3))
            self.ribbon(loop, 0.05, web, self.mount(s + "UpLeg"))
        # Saddle webbing closes the gap the leg loops leave between the thighs.
        h = B["LeftUpLeg"]
        box((0, h.y, h.z - 0.115), (0.07, 0.13, 0.05), web, 0.012, self.pelvis)
        self.ribbon([self.front(x, z - 0.16) for x in np.linspace(-0.115, 0.115, 9)], 0.028, web, self.chest)
        p, n = self.front(0, z - 0.16)
        box(p + n * 0.012, (0.05, 0.014, 0.036), chrome(), 0.004, self.chest)
        # Handles: soft red pillow on the right, metal loop on the left.
        h = self.at["handleRight"]
        self.red = obj(None, h, self.chest)
        box((0, 0, 0), (0.052, 0.034, 0.12), mat(RED, 0.5, light=0.25), 0.016, self.red)
        h = self.at["handleLeft"]
        self.silver = obj(None, h, self.chest)
        k = pipe([(0.036 * cos(q), 0, 0.055 * sin(q)) for q in np.linspace(0, 2 * pi, 13)[:-1]], 0.0085, chrome(), self.silver)
        k.data.splines[0].use_cyclic_u = True
        # Container.
        self.pack = obj(None, (0, back[0].y + 0.075, z - 0.24), self.chest)
        box((0, 0, 0), (0.33, 0.17, 0.52), mat(a, 0.55, grain=26), 0.065, self.pack)
        box((0, 0.075, 0.1), (0.24, 0.05, 0.24), mat(b, 0.5), 0.022, self.pack)
        box((0, 0.075, -0.15), (0.24, 0.05, 0.2), mat(a, 0.5), 0.022, self.pack)
        for i in (-1, 1):
            box((i * 0.1, 0.1, -0.15), (0.018, 0.012, 0.19), mat(b, 0.5), 0.004, self.pack)
        self.hackey = ball((-0.15, 0.02, -0.25), (0.05, 0.05, 0.05), mat(b, 0.5), self.pack)

    def mount(self, bone):
        o = obj()
        o.parent = self.r
        o.parent_type = "BONE"
        o.parent_bone = bone
        o.matrix_world = Matrix.Identity(4)
        update()
        return o

    def ray(self, c, d, far=0.5):
        d = V(d).normalized()
        p, n, *_ = self.tree.ray_cast(V(c) + d * far, -d)
        return (p, n) if p else (V(c) + d * 0.1, d)

    def front(self, x, z):
        p, n, *_ = self.tree.ray_cast(V((x, -1, z)), V((0, 1, 0)))
        return (p, n) if p else (V((x, -0.1, z)), V((0, -1, 0)))

    def back(self, x, z):
        p, n, *_ = self.tree.ray_cast(V((x, 1, z)), V((0, -1, 0)))
        return (p, n) if p else (V((x, 0.12, z)), V((0, 1, 0)))

    def ribbon(self, pts, w, m, par):
        P = [p for p, _ in pts]
        N = [n for _, n in pts]
        # Webbing is stiff: smooth out cloth folds.
        for _ in range(3):
            N = [N[0]] + [(N[k - 1] + N[k] * 2 + N[k + 1]).normalized() for k in range(1, len(N) - 1)] + [N[-1]]
        lift = [0.0] * len(P)
        for k in range(1, len(P) - 1):
            chord = (P[k - 1] + P[k + 1]) / 2
            lift[k] = max(0, (chord - P[k]).dot(N[k]))
        v, f = [], []
        for k, (p, n) in enumerate(zip(P, N)):
            tan = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized()
            side = tan.cross(n).normalized() * w / 2
            up = n.normalized()
            c = p + up * (0.006 + lift[k])
            v += [c - side - up * 0.012, c - side + up * 0.005, c + side + up * 0.005, c + side - up * 0.012]
            if k:
                a, b = 4 * k - 4, 4 * k
                f += [(a + i, a + (i + 1) % 4, b + (i + 1) % 4, b + i) for i in range(4)]
        return mesh((0, 0, 0), v, f, m, par)

    def world(self, name):
        return self.chest.matrix_world @ self.at[name]

    def risers(self):
        """Midpoint of the two shoulder rings, in the world."""
        return (self.world("shoulderLeft") + self.world("shoulderRight")) / 2


def goggles(r, tint="ffb02e", helmet=None):
    """Clear wrap goggles, and an open-face helmet for the ordinary jumper."""
    o = obj()
    rig.pose(r, "rest")
    r.location, r.rotation_euler = (0, 0, 0), (0, 0, 0)
    update()
    o.parent = r
    o.parent_type = "BONE"
    o.parent_bone = "Head"
    o.matrix_world = Matrix.Identity(4)
    h = (r.data.bones["LeftEye"].head_local + r.data.bones["RightEye"].head_local) / 2
    rim = mat("15181d", 0.4)
    if helmet:
        c = h + V((0, 0.125, 0.035))
        g = bmesh.new()
        bmesh.ops.create_uvsphere(g, u_segments=40, v_segments=26, radius=1)
        bmesh.ops.scale(g, vec=(0.118, 0.148, 0.145), verts=g.verts[:])
        cut = [f for f in g.faces if f.calc_center_median().y < -0.062 and f.calc_center_median().z < 0.055 or f.calc_center_median().z < -0.085]
        bmesh.ops.delete(g, geom=cut, context="FACES")
        for f in g.faces:
            f.smooth = True
        d = bpy.data.meshes.new("helmet")
        g.to_mesh(d)
        d.materials.append(mat(helmet, 0.22))
        q = obj(d, c, o)
        q.modifiers.new("s", "SOLIDIFY").thickness = 0.012
        for i in (-1, 1):
            rod(c + V((i * 0.112, -0.03, -0.07)), h + V((i * 0.035, 0.055, -0.135)), 0.007, rim, o)
    return o


def altimeter(r=None, s="Left", scale=1.0):
    """Wrist dial. Needle turns with .set(feet)."""
    o = obj()
    q = cyl((0, 0, 0), 0.041, 0.016, mat("14181d", 0.35), o)
    q = cyl((0, 0, 0.0085), 0.0365, 0.002, mat("f4f1e6", 0.5, light=0.35), o)
    # Red sector 0 to 2,500 ft on a 12,000 ft dial.
    n = 14
    v = [(0, 0, 0)] + [(0.034 * sin(a), 0.034 * cos(a), 0) for a in np.linspace(0, 2 * pi * 2.5 / 12, n)]
    mesh((0, 0, 0.0102), v, [(0, k + 1, k) for k in range(1, n)], mat(RED, 0.5, light=0.5), o)
    for k in range(12):
        a = 2 * pi * k / 12
        t = label(str(k), (0.0275 * sin(a), 0.0275 * cos(a), 0.0112), 0.0105, "14181d", o)
        t.rotation_euler = (0, 0, 0)
    needle = obj(None, (0, 0, 0.0125), o)
    box((0, 0.012, 0), (0.0032, 0.032, 0.001), mat("101010", 0.4), 0, needle)
    cyl((0, 0, 0), 0.0045, 0.003, mat("101010", 0.3), needle)
    o.scale = (scale,) * 3

    class Dial:
        root = o

        def set(self, ft):
            needle.rotation_euler.z = -2 * pi * ft / 12000

    if r is not None:
        rig.pose(r, "rest")
        r.location, r.rotation_euler = (0, 0, 0), (0, 0, 0)
        update()
        b = r.data.bones
        i = 1 if s == "Left" else -1
        el, wr = b[s + "ForeArm"].head_local, b[s + "Hand"].head_local
        axis = (wr - el).normalized()
        out = V((i, 0, 0.55))
        out = (out - axis * out.dot(axis)).normalized()
        c = wr - axis * 0.055 + out * 0.047
        # Dial top points to the thumb side, so the jumper reads it upright.
        m = Matrix((-axis, axis.cross(out), out)).transposed()
        o.parent = r
        o.parent_type = "BONE"
        o.parent_bone = s + "Hand"
        o.matrix_world = Matrix.LocRotScale(c, m.to_quaternion(), V((scale,) * 3))
        band = [wr - axis * 0.055 + (out * cos(a) + axis.cross(out) * sin(a)) * (0.041 if s == "Left" else 0.041) for a in np.linspace(0, 2 * pi, 17)[:-1]]
        k = pipe(band, 0.008, mat("1b2026", 0.6))
        k.data.splines[0].use_cyclic_u = True
        k.parent = r
        k.parent_type = "BONE"
        k.parent_bone = s + "Hand"
        k.matrix_world = Matrix.Identity(4)
    return Dial()
