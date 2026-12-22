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
