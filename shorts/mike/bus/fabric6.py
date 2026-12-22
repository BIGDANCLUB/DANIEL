"""Render-time contact for the two dressed rigs in the embrace only."""

from acting import *
from mathutils.bvhtree import BVHTree


def ramp(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


class Contact:
    """Apply corrections on posed geometry. The animation rig remains the source of every frame."""

    def __init__(self, m, e):
        self.pair = (m, e)
        self.copies = {}
        self.layout = {}
        self.parts = []
        for r in self.pair:
            for o in r.children:
                key = o.get("part", "").split(".")[0]
                if (
                    o.hide_render
                    or o.type != "MESH"
                    or key
                    not in (
                        "Henley",
                        "Skin",
                        "Bodice",
                        "Binding",
                        "Button",
                        "Placket",
                        "Buttonhole",
                        "Chain",
                        "Citrine",
                        "Pendant",
                        "Wrap binding",
                    )
                ):
                    continue
                self.parts.append((r, o, key))
                # Keep both render and evaluated topology identical.
                for mod in o.modifiers:
                    if mod.type == "SUBSURF":
                        mod.levels = mod.render_levels

    def vertices(self, o, me):
        data = np.empty((len(me.vertices), 3), "f")
        me.vertices.foreach_get("co", data.ravel())
        matrix = np.asarray(o.matrix_world)
        return data @ matrix[:3, :3].T + matrix[:3, 3]

    def regions(self, o, me):
        if o not in self.layout:
            groups = [g.name for g in o.vertex_groups]
            names = np.array(
                [
                    groups[max(v.groups, key=lambda g: g.weight).group] if v.groups else "-"
                    for v in me.vertices
                ]
            )
            is_arm = np.array([any(k in g for k in ("Hand", "Arm", "ForeArm")) for g in names])
            body = (~is_arm) & ~np.isin(names, ["Head", "Neck"])
            hand = np.flatnonzero(np.char.find(names, "Hand") >= 0)
            fore = np.flatnonzero(np.char.find(names, "ForeArm") >= 0)
            self.layout[o] = body, hand, fore
        return self.layout[o]

    def neckline(self, meshes):
        # Smooth the actual neckline loop after skinning. Keep the turned edge,
        # lining and facing sewn together while the shoulders rotate.
        e = self.pair[1]
        dress = part(e, "Bodice")
        cloth, p = meshes[dress]
        n = len(p) // 2
        if "neck" not in self.layout:
            # Rim links are the only edges between the two Solidify layers.
            edges = np.empty((len(cloth.edges), 2), "i")
            cloth.edges.foreach_get("vertices", edges.ravel())
            a, b = np.sort(edges, axis=1).T
            boundary = a[(a < n) & (b >= n)]
            rim = np.zeros(n, dtype=bool)
            rim[boundary] = 1
            # Use the boundary of the outer faces (ignore corner diagonals).
            pairs = {}
            for f in cloth.polygons:
                if max(f.vertices) < n:
                    for edge in f.edge_keys:
                        if edge in pairs:
                            del pairs[edge]
                        else:
                            pairs[edge] = True
            nxt = {}
            for i, j in pairs:
                nxt.setdefault(i, []).append(j)
                nxt.setdefault(j, []).append(i)
            rings = []
            while nxt:
                i = next(iter(nxt))
                ring = []
                while i in nxt:
                    ring.append(i)
                    i = next((j for j in nxt.pop(i) if j in nxt), None)
                rings.append(np.array(ring))
            neck = max(rings, key=len)
            facing = next(
                o
                for r, o, key in self.parts
                if r == e and key == "Binding" and len(meshes[o][1]) == 6 * (len(neck) + 1)
            )
            outer = edges[b < n]
            src, dst = np.vstack([outer, outer[:, ::-1]]).T
            self.layout["neck"] = (
                neck,
                facing,
                src,
                dst,
                np.maximum(1, np.bincount(src, minlength=n))[:, None],
                rim,
            )
        neck, facing, src, dst, count, rim = self.layout["neck"]
        q = p[:n].copy()
        line = q[neck]
        weights = np.exp(-0.5 * (np.arange(-18, 19) / 6) ** 2)
        curve = sum(
            w * np.roll(line, i, axis=0) for i, w in zip(range(-18, 19), weights / weights.sum())
        )
        near = ramp(-curve[:, 1], 0.05, 0.095) * ramp(curve[:, 0], 0.1, 0.19)
        curve += near[:, None] * np.array([-0.002, -0.005, 0.006])
        q[neck] = curve
        # Diffuse the edge displacement through the yoke without flattening the sleeve.
        blend = (0.54 * ramp(q[:, 2], 1.18, 1.415) * ramp(abs(q[:, 1] + 0.053), 0.22, 0.135))[
            :, None
        ]
        blend[rim] = 0
        for _ in range(12):
            mean = np.array([np.bincount(src, weights=v[dst], minlength=n) for v in q.T]).T / count
            q += blend * (mean - q)
        p[n:] += q - p[:n]
        p[:n] = q
        # Continuous round binding follows exactly the new outer edge.
        tangent = np.roll(curve, -1, axis=0) - np.roll(curve, 1, axis=0)
        tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
        up = np.cross(tangent, [0, 0, 1])
        up /= np.linalg.norm(up, axis=1, keepdims=True)
        v = np.cross(tangent, up)
        a = np.arange(6)[None, :, None] * pi / 3
        band = curve[:, None] + 0.003 * (up[:, None] * np.cos(a) + v[:, None] * np.sin(a))
        meshes[facing][1][:] = np.vstack((band, band[:1])).reshape(-1, 3)

    def solve(self, strength):
        update()
        dg = bpy.context.evaluated_depsgraph_get()
        meshes = {}
        for r, o, key in self.parts:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            p = self.vertices(o, me)
            # Soft compression normal to the shared chest plane. No change
            # to the silhouette of the outer shoulders, waist, or back.
            x, y, z = p.T
            body, hand, fore = self.regions(o, me)
            factor = (
                ramp(z, 1.06, 1.18)
                * ramp(z, 1.564, 1.46)
                * ramp(abs(y), 0.201, 0.127)
                * strength
                * body
            )
            side = 1 if r == self.pair[0] else -1
            split = 0.025 + 0.255 * (z - 1.17) + 0.27 * y
            delta = side * (x - split) + (0.003 if key == "Skin" else 0.00055)
            p[:, 0] -= side * np.logaddexp(0, delta / 0.011) * 0.011 * factor
            meshes[o] = (me, p)
        self.neckline(meshes)
        for r, other, target in (
            (self.pair[0], self.pair[1], "Bodice"),
            (self.pair[1], self.pair[0], "Henley"),
        ):
            garment = part(other, target)
            cloth, coords = meshes[garment]
            # Outer faces only, excluding the Solidify lining.
            if garment not in self.copies:
                count = len(coords) // 2
                self.layout[other] = [
                    f.vertices[:] for f in cloth.polygons if max(f.vertices) < count
                ]
            tree = BVHTree.FromPolygons(coords, self.layout[other])
            o = part(r, "Skin")
            skin, pt = meshes[o]
            _, hand, fore = self.layout[o]
            # Resolve the fingers against the curved surface of the garment.
            # Smooth offsets along the hand to preserve the knuckle contours.
            ids = np.concatenate((hand, fore))
            sampled = pt[ids]
            hit = [tree.find_nearest(v) for v in sampled]
            normals = np.array([h[1] for h in hit])
            d = ((sampled - np.array([h[0] for h in hit])) * normals).sum(1)
            floor = 0.0012
            relax = np.zeros_like(pt)
            pad = np.clip((floor - d), -0.009, 0.033) * ramp(abs(d), 0.057, 0.031)
            pad[len(hand) :] = np.maximum(pad[len(hand) :], 0)
            relax[ids] = normals * pad[:, None]
            if (r, "edge") not in self.layout:
                edges = np.empty((len(skin.edges), 2), "i")
                skin.edges.foreach_get("vertices", edges.ravel())
                edges = edges[np.isin(edges, ids).any(1)]
                self.layout[r, "edge"] = np.vstack((edges, edges[:, ::-1]))
            a, b = self.layout[r, "edge"].T
            cnt = np.maximum(1, np.bincount(a, minlength=len(pt)))[ids, None]
            for _ in range(9):
                avg = (
                    np.array(
                        [np.bincount(a, weights=row[b], minlength=len(pt))[ids] for row in relax.T]
                    ).T
                    / cnt
                )
                relax[ids] = 0.35 * relax[ids] + 0.65 * avg
                barrier = np.clip(pad - (relax[ids] * normals).sum(1), 0, 0.017)
                relax[ids] += normals * barrier[:, None]
            pt += strength * relax
        for r, o, key in self.parts:
            me, pts = meshes[o]
            inv = np.asarray(o.matrix_world.inverted())
            me.vertices.foreach_set(
                "co", np.ascontiguousarray(pts @ inv[:3, :3].T + inv[:3, 3], dtype="f").ravel()
            )
            me.update()
            if o not in self.copies:
                copy = bpy.data.objects.new("Pressed " + key, me)
                o.users_collection[0].objects.link(copy)
                o.hide_render = True
                self.copies[o] = copy
            else:
                copy = self.copies[o]
                prev = copy.data
                copy.data = me
                bpy.data.meshes.remove(prev)
            copy.matrix_world = o.matrix_world
        update()
