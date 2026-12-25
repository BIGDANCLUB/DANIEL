"""Props fitted to a character's surface in the rest pose, then carried by the bones."""

from script import *
from people import *
from set_bus import pipe
from mathutils.bvhtree import BVHTree


class Fit:
    def __init__(self, r, parts=("Skin", "Henley", "Jacket", "Denim", "Trousers", "Sweater", "Slacks", "Pants")):
        rig.pose(r, "rest")
        r.location, r.rotation_euler = (0, 0, 0), (0, 0, 0)
        update()
        self.r = r
        self.B = {b.name: b.head_local.copy() for b in r.data.bones}
        dg = bpy.context.evaluated_depsgraph_get()
        self.trees = {}
        for o in r.children:
            k = (o.get("part") or "").split(".")[0]
            if o.type != "MESH" or o.hide_render or k not in parts:
                continue
            e = o.evaluated_get(dg)
            me = e.to_mesh()
            self.trees.setdefault(k, []).append(BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [list(p.vertices) for p in me.polygons]))
            e.to_mesh_clear()

    def mount(self, bone):
        o = obj()
        o.parent = self.r
        o.parent_type = "BONE"
        o.parent_bone = bone
        o.matrix_world = Matrix.Identity(4)
        update()
        return o

    def surface(self, c, d, skin=False, far=0.16):
        """Outermost hit travelling out from inside the limb."""
        d = V(d).normalized()
        best = 0
        for k, ts in self.trees.items():
            if skin and k != "Skin":
                continue
            for tr in ts:
                p, n, i, dist = tr.ray_cast(V(c), d, far)
                if p:
                    best = max(best, dist)
        return best or 0.04

    def limb(self, a, b):
        a, b = self.B[a], self.B[b]
        ax = (b - a).normalized()
        return a, b, ax

    def axes(self, side, ax):
        """Back of the hand and its thumb side."""
        i = 1 if side == "Left" else -1
        out = V((i, 0, 0.55))
        out = (out - ax * out.dot(ax)).normalized()
        return out, ax.cross(out)

    def sleeve(self, side, bones, u0, u1, m, off=0.004, n=28, rows=8, skin=False, tilt=0.0, bone=None):
        """Wrap that follows the skin between two stations of a limb."""
        a, b, ax = self.limb(side + bones[0], side + bones[1])
        out, th = self.axes(side, ax)
        R = np.zeros((rows, n))
        for j in range(rows):
            u = u0 + (u1 - u0) * j / (rows - 1)
            for k in range(n):
                q = 2 * pi * k / n
                c = a.lerp(b, u) + ax * tilt * cos(q)
                R[j, k] = self.surface(c, out * cos(q) + th * sin(q), skin)
        for _ in range(3):
            R = np.maximum(R, (np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 2)
        v, f = [], []
        for j in range(rows):
            u = u0 + (u1 - u0) * j / (rows - 1)
            for k in range(n):
                q = 2 * pi * k / n
                lip = 0.0 if j in (0, rows - 1) else off
                v.append(a.lerp(b, u) + ax * tilt * cos(q) + (out * cos(q) + th * sin(q)) * (R[j, k] + lip))
                if j:
                    p, z = (j - 1) * n, j * n
                    f.append((p + k, p + (k + 1) % n, z + (k + 1) % n, z + k))
        o = mesh((0, 0, 0), v, f, m, self.mount(bone or side + bones[0]))
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    def spot(self, side, bones, u, around=0.0, skin=True):
        """Point and normal on a limb. around 0 is the back of the hand side, degrees."""
        a, b, ax = self.limb(side + bones[0], side + bones[1])
        out, th = self.axes(side, ax)
        d = out * cos(rad(around)) + th * sin(rad(around))
        c = a.lerp(b, u)
        return c + d * self.surface(c, d, skin), d, ax


def flush(fit, side="Right", colour="b8301f", r0=0.05, r1=0.15):
    """Redness spreading from the bite. Returns a setter 0..1."""
    skin = part(fit.r, "Skin")
    p = fit.B[side + "Hand"].lerp(fit.B[side + "HandMiddle1"], 0.6)
    co = np.array([v.co for v in skin.data.vertices])
    lo, size = co.min(0), np.maximum(co.max(0) - co.min(0), 1e-6)
    q = skin.matrix_world.inverted() @ p
    vals = []
    for m in skin.data.materials:
        if not m or m.name.split(".")[0] not in ("Complexion", "Skin") and "omplex" not in m.name:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if not b:
            continue
        b = b.inputs["Base Color"]
        tex, mul, dist, rng_, k, mixer = (node(m, x) for x in ("TexCoord", "VectorMath", "VectorMath", "MapRange", "Math", "MixRGB"))
        mul.operation, dist.operation, k.operation = "MULTIPLY", "DISTANCE", "MULTIPLY"
        L = m.node_tree.links
        L.new(tex.outputs["Generated"], mul.inputs[0])
        mul.inputs[1].default_value = tuple(size)
        L.new(mul.outputs[0], dist.inputs[0])
        dist.inputs[1].default_value = tuple(np.array(q) - lo)
        L.new(dist.outputs["Value"], rng_.inputs["Value"])
        for name, v in (("From Min", r0), ("From Max", r1), ("To Min", 1), ("To Max", 0)):
            rng_.inputs[name].default_value = v
        L.new(rng_.outputs[0], k.inputs[0])
        k.inputs[1].default_value = 0
        L.new(k.outputs[0], mixer.inputs[0])
        if b.is_linked:
            L.new(b.links[0].from_socket, mixer.inputs[1])
        else:
            mixer.inputs[1].default_value = b.default_value
        mixer.inputs[2].default_value = (*col(colour), 1)
        L.new(mixer.outputs[0], b)
        vals.append(k.inputs[1])

    def go(x):
        for v in vals:
            v.default_value = x

    go.n = len(vals)
    return go


def bites(fit, side="Right"):
    """Two small red marks on the back of the hand."""
    root = fit.mount(side + "Hand")
    m = mat("a3160f", 0.4)
    for k in (-1, 1):
        p, n, ax = fit.spot(side, ("Hand", "HandMiddle1"), 0.62, 24 * k)
        ball(p, (0.0075, 0.0075, 0.0075), m, root)
    return root


def swell(r, side, k):
    """Puff the hand and lower forearm. Call after posing."""
    r.pose.bones[side + "Hand"].scale = (1 + 0.36 * k, 1 + 0.06 * k, 1 + 0.5 * k)
    for f in ("Index", "Middle", "Ring", "Pinky", "Thumb"):
        r.pose.bones[side + "Hand" + f + "1"].scale = (1 + 0.16 * k, 1, 1 + 0.16 * k)


def tuck_boots(r, z0=0.115, keep=0.72):
    """Narrow boot shafts hidden inside trousers so they never poke through the cloth."""
    for o in r.children:
        if o.type != "MESH" or (o.get("part") or "").split(".")[0] != "Lace up":
            continue
        o.data = o.data.copy()
        M = o.matrix_world
        inv = M.inverted()
        w = [r.matrix_world.inverted() @ (M @ v.co) for v in o.data.vertices]
        hi = [p for p in w if p.z > z0]
        if not hi:
            continue
        cx, cy = (sum(p[i] for p in hi) / len(hi) for i in (0, 1))
        for v, p in zip(o.data.vertices, w):
            k = min(1, max(0, (p.z - z0) / 0.03))
            q = 1 - (1 - keep) * k
            v.co = inv @ (r.matrix_world @ V((cx + (p.x - cx) * q, cy + (p.y - cy) * q, p.z)))
