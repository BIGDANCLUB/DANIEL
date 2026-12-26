"""Seated pose, studio, water, pegs and life vest shared by the later episodes."""

from script import *
from people import *
from paint import *
from wear import *


def mouth(r, d=(0, 0, 0)):
    q = head_q(r)
    e = r.data.bones["LeftEye"].head_local - r.data.bones["Head"].head_local
    return joint(r, "Head") + q @ (V((0, e.y - 0.022, e.z - 0.068)) + V(d))


def head_q(r):
    return transform(r).to_quaternion() @ rig.rotation(r, "Head")


def sit(r, p, yaw, h=0.47, lean=6, width=0.17, fwd=0.4):
    """Seated: pelvis over p at height h, feet planted fwd in front."""
    b = r.data.bones["Hips"].head_local
    rig.pose(r, "rest")
    turn = Q((0, 0, 1), rad(yaw))
    r.rotation_euler = (0, 0, rad(yaw))
    r.location = V(p) + V((0, 0, h + 0.1 - b.z))
    rotate(r, "Hips", xyz(-6))
    rotate(r, "Spine", xyz(6 + lean * 0.5))
    rotate(r, "Spine2", xyz(lean * 0.5))
    f = r.data.bones["LeftFoot"].head_local.z
    for s, i in sides:
        ankle(r, s, V(p) + turn @ V((i * width, -fwd - 0.03 * i, f)), 0, i * 0, pole=(0.12 * i, -1, 0.25))
        hang_arm(r, s, i)


def knee(r, s):
    return joint(r, s + "Leg")


def studio(back="1f5a63", floor="2c7480"):
    box((0, 2.4, 1.5), (12, 0.1, 7), mat(back, 0.85, light=0.12))
    box((0, 0, -0.05), (12, 9, 0.1), mat(floor, 0.5))
    lamp((-1.8, -2.4, 3.2), 230, "ffe6c4", 1.3, (0, 0, 0.8))
    lamp((2.2, -1.6, 2.2), 130, "a9dcff", 1.0, (0, 0, 0.8))
    lamp((0.2, 1.7, 3.0), 110, "ffd9a6", 1.2, (0, 0.2, 0.6))


def clear(h, a=0.35, rough=0.08, light=0.0, wave=0.0, scale=6.0):
    """See-through tinted surface. a is how much of it is paint."""
    m = bpy.data.materials.new("Clear")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col(h), 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Alpha"].default_value = a
    if light:
        p.inputs["Emission Color"].default_value = (*col(h), 1)
        p.inputs["Emission Strength"].default_value = light
        m.cycles.emission_sampling = "NONE"
    if wave:
        n, b = node(m, "TexNoise"), node(m, "Bump")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 3
        wire(m, node(m, "TexCoord"), n, "Object", "Vector")
        b.inputs["Strength"].default_value = wave
        b.inputs["Distance"].default_value = 0.05
        wire(m, n, b, 0, "Height")
        wire(m, b, p, 0, "Normal")
    return m


def people_pegs(cols, rows, special, dx=0.1, dy=0.12, size=1.0, base="e6e0d2", hot="e02418", total=None, gap=None):
    """Little figures in a block. special: indices that are separate and may change colour. Returns their roots."""
    k = size
    g = bmesh.new()
    bmesh.ops.create_cone(g, segments=14, radius1=0.032 * k, radius2=0.021 * k, depth=0.09 * k, cap_ends=True)
    bmesh.ops.translate(g, verts=g.verts[:], vec=(0, 0, 0.045 * k))
    h = bmesh.new()
    bmesh.ops.create_icosphere(h, subdivisions=2, radius=0.03 * k)
    bmesh.ops.translate(h, verts=h.verts[:], vec=(0, 0, 0.115 * k))
    V0, F0 = [], []
    for q in (g, h):
        q.verts.ensure_lookup_table()
        j = len(V0)
        V0 += [v.co[:] for v in q.verts]
        F0 += [[j + v.index for v in f.verts] for f in q.faces]
    total = total or cols * rows
    at_ = []
    for i in range(total):
        c, r = i % cols, i // cols
        x = (c - (cols - 1) / 2) * dx + (0 if gap is None else (0.5 if c >= cols // 2 else -0.5) * gap)
        at_.append(V((x, ((rows - 1) / 2 - r) * dy, 0)))
    A = np.array(V0, "f")
    P = np.array([p for i, p in enumerate(at_) if i not in special], "f")
    if len(P):
        v = (A[None] + P[:, None]).reshape(-1, 3)
        f = [[a + j * len(A) for a in q] for j in range(len(P)) for q in F0]
        smooth_(mesh((0, 0, 0), v.tolist(), f, mat(base, 0.5)))
    roots = []
    for i in special:
        r = obj(None, at_[i])
        o = smooth_(mesh((0, 0, 0), A.tolist(), F0, mat(hot, 0.4, light=0.45), r))
        z = smooth_(mesh((0, 0, 0), A.tolist(), F0, mat(base, 0.5), r))
        r["hot"], r["cold"] = o.name, z.name
        roots.append(r)
    return roots


def recolour(r, on):
    bpy.data.objects[r["hot"]].hide_render = not on
    bpy.data.objects[r["cold"]].hide_render = on


def smooth_(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def sprites(n, h="ffffff", seed=2, light=1.0, a=0.85):
    """Soft round billboards for smoke, spray and foam. Caller sets location and scale, then aim(items)."""
    bpy.context.scene.cycles.transparent_max_bounces = 64
    rng = random.Random(seed)
    yy, xx = np.mgrid[-1:1:128j, -1:1:128j].astype("f")
    ms = []
    for k in range(3):
        f = fbm(128, 128, 70 + k + seed, 5, (3, 3), 0.6, False)
        al = np.clip(1.15 - 1.5 * np.sqrt(xx**2 + yy**2) + 0.4 * f, 0, 1) ** 1.2 * a
        al *= np.clip((1 - np.sqrt(xx**2 + yy**2)) / 0.25, 0, 1)
        shade = np.clip(0.8 + 0.2 * yy + 0.12 * f, 0, 1.15)[..., None] * np.array(col(h)) * light
        m = bpy.data.materials.new("Sprite")
        m.use_nodes = True
        m.cycles.emission_sampling = "NONE"
        tex = node(m, "TexImage")
        tex.image = image(shade, al, "Sprite")
        em, tr, mx = node(m, "Emission"), node(m, "BsdfTransparent"), node(m, "MixShader")
        wire(m, tex, em)
        m.node_tree.links.new(tex.outputs["Alpha"], mx.inputs[0])
        wire(m, tr, mx, 0, 1)
        wire(m, em, mx, 0, 2)
        wire(m, mx, m.node_tree.nodes["Material Output"])
        d = bpy.data.meshes.new("sprite")
        d.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        d.materials.append(m)
        uv = d.uv_layers.new()
        for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l.uv = c
        ms.append(d)
    out = []
    for k in range(n):
        o = obj(ms[k % 3])
        o.visible_shadow = o.visible_glossy = False
        out.append((o, V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))), rng.random()))
    return out


def aim(items):
    """Turn sprites to the lens; call after cam()."""
    q = bpy.context.scene.camera.rotation_euler.to_quaternion()
    for o, d, a in items:
        o.rotation_euler = (q @ Q((0, 0, 1), a * 6.28)).to_euler()


YELLOW = "ffc400"


class Vest(Fit):
    """Airline life vest: a flat bib that swells into two chambers round the neck. fill(0..1)."""

    def __init__(self, r):
        super().__init__(r)
        self.chest = self.mount("Spine2")
        B = self.B
        z0, x1 = B["LeftArm"].z, B["LeftArm"].x
        ts = [t for v in self.trees.values() for t in v]

        def front(x, z):
            hit = [p for t in ts for p in [t.ray_cast(V((x, -1, z)), V((0, 1, 0)))[0]] if p]
            return min(hit, key=lambda p: p.y) if hit else V((x, -0.1, z))

        def back(x, z):
            hit = [p for t in ts for p in [t.ray_cast(V((x, 1, z)), V((0, -1, 0)))[0]] if p]
            return max(hit, key=lambda p: p.y) if hit else V((x, 0.1, z))

        neck = B["Neck"]
        w = max(0.075, x1 * 0.42)
        path = []  # centre line, outward normal
        rows = [(w * 1.02, z0 - 0.33 + 0.05 * k) for k in range(7)]
        # Cloth folds are smoothed by keeping the outermost of the neighbours.
        ys = [min(front(x + d, z).y for d in (-0.06, -0.03, 0, 0.03, 0.06)) for x, z in rows]
        ys = [min(ys[max(0, k - 1) : k + 2]) for k in range(len(ys))]
        side = [(V((x, y, z)), V((0, -1, 0.12))) for (x, z), y in zip(rows, ys)]
        top = [min(front(w * q, z0 - 0.02).y for q in (0.7, 1, 1.3)), 0]
        over = [
            (V((w * 1.0, top[0] + 0.012, z0 + 0.04)), V((0.1, -0.75, 0.65))),
            (V((w * 1.02, neck.y - 0.02, z0 + 0.095)), V((0.25, -0.1, 1))),
            (V((w * 0.8, neck.y + 0.075, z0 + 0.085)), V((0.35, 0.6, 0.7))),
        ]
        half = side + over
        mid = [(V((0, neck.y + 0.105, z0 + 0.08)), V((0, 0.8, 0.6)))]
        path = half + mid + [(V((-p.x, p.y, p.z)), V((-n.x, n.y, n.z))) for p, n in reversed(half)]
        P = [p for p, _ in path]
        for _ in range(2):
            P = [P[0]] + [P[k - 1] * 0.22 + P[k] * 0.56 + P[k + 1] * 0.22 for k in range(1, len(P) - 1)] + [P[-1]]
        ns = 16
        flat, full, f = [], [], []
        m = len(P)
        for k, p in enumerate(P):
            n = path[k][1].normalized()
            tan = (P[min(k + 1, m - 1)] - P[max(k - 1, 0)]).normalized()
            n = (n - tan * n.dot(tan)).normalized()
            s = tan.cross(n)
            u = min(k, m - 1 - k) / 9
            end = min(1, (min(k, m - 1 - k) + 0.35) / 1.6) ** 0.5
            W_ = (0.066 if u < 0.7 else 0.05)
            R_ = (0.074 if u < 0.7 else 0.06) * end
            for q in range(ns):
                a = 2 * pi * q / ns
                c, d = cos(a), sin(a)
                e = lambda x: abs(x) ** 0.55 * (1 if x > 0 else -1)
                flat.append(p + s * W_ * e(c) * (0.7 + 0.3 * end) + n * (0.012 + 0.009 * d))
                full.append(p + s * R_ * c * 1.06 + n * (0.01 + R_ * (0.86 + d)))
            if k:
                a, b = (k - 1) * ns, k * ns
                f += [(a + q, a + (q + 1) % ns, b + (q + 1) % ns, b + q) for q in range(ns)]
        f += [tuple(range(ns))[::-1], tuple(range((m - 1) * ns, m * ns))]
        cloth = mat(YELLOW, 0.36, light=0.12)
        o = self.body = smooth_(mesh((0, 0, 0), flat, f, cloth, self.chest))
        o.shape_key_add(name="Basis")
        k = o.shape_key_add(name="Full")
        for q, c in zip(k.data, full):
            q.co = c
        self.key = k
        # Waist strap, buckle, red pull tabs on short cords.
        z = z0 - 0.35
        ring = []
        for q in np.linspace(0, 2 * pi, 29)[:-1]:
            d = V((sin(q), -cos(q), 0))
            c = V((0, B["Spine2"].y, z))
            far = [h for t in ts for h in [t.ray_cast(c + d * 0.6, -d)[0]] if h and (h - c).length < 0.3]
            ring.append(c + d * (max(((h - c).length for h in far), default=0.16) + 0.008))
        n_ = len(ring)
        for _ in range(3):
            ring = [(ring[k - 1] + ring[k] * 2 + ring[(k + 1) % n_]) / 4 + (ring[k] - V((0, B["Spine2"].y, z))) * 0.01 for k in range(n_)]
        v = [p + V((0, 0, h)) for p in ring for h in (-0.017, 0.017)]
        self.strap = smooth_(mesh((0, 0, 0), v, [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * n_), (2 * k + 2) % (2 * n_)) for k in range(n_)], mat("22282e", 0.6), self.chest))
        box(ring[0] + V((0, -0.01, 0)), (0.062, 0.02, 0.045), mat("15191d", 0.35), 0.006, self.chest)
        self.tabs = {}
        for s_, i in sides:
            q = obj(None, side[0][0] + V((i * side[0][0].x - side[0][0].x, -0.028, 0.005)), self.chest)
            rod((0, 0, 0), (0, 0, -0.045), 0.0035, mat("1b1f22", 0.5), q)
            box((0, 0, -0.065), (0.04, 0.014, 0.046), mat("d8261a", 0.4, light=0.25), 0.006, q)
            self.tabs[s_] = q
        label("", (0, 0, 0), 0.01, "000000", self.chest)

    def fill(self, k):
        self.key.value = k
        for s_, i in sides:
            if "y0" not in self.tabs[s_]:
                self.tabs[s_]["y0"] = self.tabs[s_].location.y
            self.tabs[s_].location.y = self.tabs[s_]["y0"] - 0.11 * k

    def tab(self, s_="Right"):
        update()
        return self.tabs[s_].matrix_world @ V((0, 0, -0.065))

    def hide(self, x=True):
        for o in self.chest.children_recursive:
            o.hide_render = x


def doll(par, h="e9e2d2"):
    """Jointless wooden figure, 1.6 tall, facing +X. Limbs trail loosely."""
    m = mat(h, 0.45)
    ball((0, 0, 1.44), (0.24, 0.22, 0.26), m, par)
    ball((0, 0, 1.06), (0.24, 0.32, 0.5), m, par)
    ball((0, 0, 0.8), (0.22, 0.28, 0.22), m, par)
    limbs = []
    for i in (-1, 1):
        for z, L, r in ((1.22, 0.56, 0.05), (0.76, 0.74, 0.066)):
            o = obj(None, (0, i * (0.17 if z > 1 else 0.08), z), par)
            rod((0, 0, 0), (0, 0, -L), r, m, o)
            ball((0, 0, 0), (r * 2.05,) * 3, m, o)
            ball((0.02, 0, -L), (r * 2.6, r * 2.1, r * 2.1), m, o)
            limbs.append((o, z > 1, i))
    return limbs


def disc(r0, r1, h, light, z=0.004, n=72):
    v = [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), 0) for k in range(n) for r in (r0, r1)]
    f = [(2 * k, 2 * k + 1, (2 * k + 3) % (2 * n), (2 * k + 2) % (2 * n)) for k in range(n)]
    m = mat(h, 0.6, light=light).copy()
    m.cycles.emission_sampling = "NONE"
    return mesh((0, 0, z), v, f, m)
