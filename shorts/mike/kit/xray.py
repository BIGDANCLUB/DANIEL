"""See-through bodies: a glowing shell, bones, a beating heart and whatever runs through the vessels."""

from script import *
from props import *
from people import *
from paint import *
from wear import *

SHELL = ("Skin", "Henley", "Jacket", "Denim", "Trousers", "Sweater", "Slacks", "Pants", "Outerwear", "Complexion", "Boots", "Shoes")


def glow(h, k=1.0, name="Glow"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"
    e = node(m, "Emission")
    e.inputs["Color"].default_value = (*col(h), 1)
    e.inputs["Strength"].default_value = k
    wire(m, e, m.node_tree.nodes["Material Output"])
    m["em"] = e.name
    return m


def set_glow(m, h=None, k=None):
    e = m.node_tree.nodes[m["em"]]
    if h:
        e.inputs["Color"].default_value = (*(h if not isinstance(h, str) else col(h)), 1)
    if k is not None:
        e.inputs["Strength"].default_value = k


def ghost(h="58bdf0", rim=1.15, base=0.05):
    """Clear in the middle, bright at the edge."""
    m = bpy.data.materials.new("Ghost")
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"
    f, p, a, e, tr, mx = (node(m, k) for k in ("LayerWeight", "Math", "Math", "Emission", "BsdfTransparent", "MixShader"))
    f.inputs["Blend"].default_value = 0.5
    p.operation = "POWER"
    p.inputs[1].default_value = 2.6
    a.operation = "MULTIPLY_ADD"
    a.inputs[1].default_value = 0.62
    a.inputs[2].default_value = base
    nt = m.node_tree
    nt.links.new(f.outputs["Facing"], p.inputs[0])
    nt.links.new(p.outputs[0], a.inputs[0])
    nt.links.new(a.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    e.inputs["Color"].default_value = (*col(h), 1)
    e.inputs["Strength"].default_value = rim
    m["em"] = e.name
    return m


def scan(back="071a2c", line="0f3a55"):
    """Dark scanner wall with a faint grid."""
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.012, 0.025, 1)
    box((0, 3.0, 1.5), (14, 0.1, 9), glow(back, 1.0))
    g = glow(line, 1.0)
    for k in range(-12, 13):
        box((k * 0.4, 2.93, 1.5), (0.012, 0.01, 9), g)
        box((0, 2.93, 1.2 + k * 0.4), (14, 0.01, 0.012), g)


class XRay:
    """Turn a posed character into a scan. Build before posing; everything follows the bones."""

    def __init__(self, r, h="58bdf0", bone="d7ecf5", heart="ff3b30", keep=()):
        bpy.context.scene.cycles.transparent_max_bounces = 64
        self.r = r
        f = self.f = Fit(r)
        B = f.B
        self.shell = ghost(h)
        for o in r.children:
            if o.type != "MESH":
                if o.type in ("CURVES", "CURVE"):
                    o.hide_render = True
                continue
            k = (o.get("part") or "").split(".")[0]
            if k in keep:
                continue
            if k not in SHELL:
                o.hide_render = True
                continue
            for s in o.material_slots:
                s.link = "OBJECT"
                s.material = self.shell
        self.bone = mat(bone, 0.5, light=0.42)
        self.mounts = {}
        self.parts = {}
        M = self.mount
        for s, i in sides:
            for a, b, w in (("Arm", "ForeArm", 0.0135), ("ForeArm", "Hand", 0.0105), ("UpLeg", "Leg", 0.019), ("Leg", "Foot", 0.0155)):
                p, q = B[s + a], B[s + b]
                d = (q - p).normalized()
                n = M(s + a)
                side = d.cross(V((0, 1, 0))).normalized() * (0.013 if a in ("ForeArm", "Leg") else 0)
                L = [rod(p + d * 0.02 + side, q - d * 0.02 + side, w, self.bone, n)]
                if a in ("ForeArm", "Leg"):
                    L.append(rod(p + d * 0.03 - side, q - d * 0.02 - side, w * 0.72, self.bone, n))
                for c in (p, q):
                    L.append(smooth_(ball(c, (w * 3.6,) * 3, self.bone, n)))
                self.parts[s + a] = L
            hand = []
            for g in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
                js = [f"{s}Hand{g}{j}" for j in (1, 2, 3, 4) if f"{s}Hand{g}{j}" in B]
                if js:
                    hand.append(rod(B[s + "Hand"].lerp(B[js[0]], 0.12), B[js[0]], 0.0052, self.bone, M(s + "Hand")))
                for a, b in zip(js, js[1:]):
                    hand.append(rod(B[a], B[b], 0.0046, self.bone, M(a)))
                    hand.append(ball(B[a], (0.0135,) * 3, self.bone, M(a)))
            self.parts[s + "Hand"] = hand
            a = B[s + "Foot"]
            n = M(s + "Foot")
            for k in (-1, 0, 1):  # foot bones inside a simple shoe shell
                rod(a + V((0, 0.01, -0.02)), V((a.x + k * 0.022, a.y - 0.165, 0.03)), 0.0065, self.bone, n)
            smooth_(ball(V((a.x, a.y + 0.03, 0.04)), (0.055, 0.06, 0.055), self.bone, n))
            smooth_(ball(V((a.x, a.y - 0.075, 0.05)), (0.115, 0.32, 0.1), self.shell, n))
            smooth_(ball(V((a.x, a.y + 0.005, 0.1)), (0.11, 0.13, 0.17), self.shell, n))
            rod(B["Spine2"].lerp(B["Neck"], 0.8) + V((i * 0.02, -0.03, 0)), B[s + "Arm"], 0.0095, self.bone, M("Spine2"))
            o = smooth_(ball(B["Hips"].lerp(B[s + "UpLeg"], 0.62) + V((0, 0.01, 0.05)), (0.14, 0.09, 0.16), self.bone, M("Hips")))
            o.rotation_euler.y = i * 0.4
        self.pelvis = [o for o in M("Hips").children]
        lo, hi = B["Hips"], B["Neck"]
        for k in range(14):
            u = k / 13
            c = lo.lerp(hi, u) + V((0, 0.035, 0))
            n = M("Hips" if u < 0.18 else "Spine" if u < 0.42 else "Spine1" if "Spine1" in B and u < 0.6 else "Spine2")
            box(c, (0.045, 0.045, 0.026), self.bone, 0.008, n)
        n = M("Spine2")
        c0 = B["Spine2"]
        top = B["Neck"].z - 0.045
        for k in range(8):
            z = top - 0.037 * k
            w = (0.078, 0.105, 0.122, 0.132, 0.138, 0.138, 0.132, 0.118)[k]
            for i in (-1, 1):
                pts = [(0, 0.05, z + 0.02), (i * w * 0.8, 0.05, z + 0.012), (i * w, -0.02, z - 0.012), (i * w * 0.72, -0.092, z - 0.035), (i * 0.022, -0.108, z - 0.03 + 0.012 * max(0, k - 4))]
                pipe([V(p) + V((c0.x, c0.y, 0)) for p in pts], 0.0062, self.bone, n)
        box((c0.x, c0.y - 0.108, top - 0.12), (0.03, 0.012, 0.2), self.bone, 0.006, n)
        h, n = B["Head"], M("Head")
        smooth_(ball(h + V((0, -0.005, 0.105)), (0.15, 0.185, 0.165), self.bone, n))
        smooth_(ball(h + V((0, -0.055, 0.022)), (0.105, 0.09, 0.085), self.bone, n))
        dark = glow("06121d", 1.0)
        for i in (-1, 1):
            ball(h + V((i * 0.033, -0.088, 0.075)), (0.042, 0.03, 0.04), dark, n)
        ball(h + V((0, -0.099, 0.045)), (0.02, 0.02, 0.028), dark, n)
        for k in range(6):
            box(h + V((-0.025 + 0.01 * k, -0.1, 0.012)), (0.0075, 0.008, 0.016), mat("ffffff", 0.4, light=0.7), 0.001, n)
        # Heart, a little to his left.
        self.hm = glow(heart, 1.5)
        n = M("Spine2")
        self.heart = obj(None, V((c0.x + 0.028, c0.y - 0.045, top - 0.135)), n)
        for p, d in (((0.017, 0, 0.022), 0.062), ((-0.02, 0, 0.02), 0.056), ((0.002, 0, -0.008), 0.072), ((0.013, 0, -0.036), 0.046)):
            smooth_(ball(p, (d, d * 0.8, d), self.hm, self.heart))
        for p in ([(-0.012, 0, 0.035), (-0.014, 0, 0.07), (0.012, 0, 0.082), (0.035, 0, 0.07)], [(0.012, 0, 0.04), (0.006, 0, 0.075)]):
            pipe(p, 0.0085, self.hm, self.heart)

    def mount(self, b):
        if b not in self.mounts:
            self.mounts[b] = self.f.mount(b)
        return self.mounts[b]

    def beat(self, t, bpm=75, k=0.2, on=1.0):
        q = (t * bpm / 60) % 1
        s = math.exp(-((q - 0.1) * 14) ** 2) + 0.55 * math.exp(-((q - 0.32) * 12) ** 2)
        self.heart.scale = (1 + k * s * on,) * 3
        set_glow(self.hm, k=0.35 + on * (1.0 + 1.3 * s))

    def chest(self):
        return self.heart.matrix_world.translation.copy()

    def tint(self, names, m):
        for n in names:
            for o in self.parts[n]:
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = m


def curve(pts, n=40):
    """Even samples of a smooth path through world points."""
    P = [V(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(10):
            u = k / 10
            out.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u**3))
    out.append(P[-2])
    A = np.array([p[:] for p in out])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
    x = np.linspace(0, s[-1], n)
    return np.stack([np.interp(x, s, A[:, k]) for k in range(3)], -1)


class Flow:
    """A vessel and what travels in it. front 0..1 is how far the stuff has got."""

    N = 40

    def __init__(self, h="c8ff2e", r=0.0085, beads=10, bead=0.026, vein="a03038", k=2.2, push=(0, -0.03, 0)):
        self.push = V(push)
        self.vein = self.line(r * 0.62, glow(vein, 0.8)) if vein else None
        self.m = glow(h, k)
        self.fill = self.line(r, self.m)
        self.beads = [ball((0, 0, 0), (bead,) * 3, self.m) for _ in range(beads)]

    def line(self, r, m):
        d = bpy.data.curves.new("flow", "CURVE")
        d.dimensions = "3D"
        d.bevel_depth = r
        d.bevel_resolution = 2
        s = d.splines.new("POLY")
        s.points.add(self.N - 1)
        d.use_fill_caps = True
        d.materials.append(m)
        return obj(d)

    @staticmethod
    def lay(o, A):
        o.data.splines[0].points.foreach_set("co", np.c_[A, np.ones(len(A))].astype("f").ravel())
        o.data.update_tag()

    def go(self, t, pts, front=1.0, speed=0.5, on=True, back=0.0):
        A = curve([V(p) + self.push for p in pts], self.N)
        x = np.linspace(0, 1, self.N)
        if self.vein:
            self.lay(self.vein, A)
        at_ = lambda u: np.stack([np.interp(u, x, A[:, k]) for k in range(3)], -1)
        show = on and front - back > 0.01
        self.fill.hide_render = not show
        if show:
            self.lay(self.fill, at_(np.linspace(back, front, self.N)))
        for i, o in enumerate(self.beads):
            u = (t * speed + i / len(self.beads)) % 1.0
            o.hide_render = not show or not back <= u <= front
            o.location = V(at_(np.array([u]))[0])


def limb_path(x, side="Right", start="HandMiddle1"):
    """Bite to heart."""
    r = x.r
    a = joint(r, side + "Arm")
    c = x.chest()
    return [joint(r, side + start), joint(r, side + "Hand"), joint(r, side + "ForeArm"), a, a.lerp(c, 0.55) + V((0, 0, 0.03)), c]
