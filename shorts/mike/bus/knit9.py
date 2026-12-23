"""Local corrections for the two passengers in the escape inserts, in rig space."""

from acting import *


def positions(me):
    v = np.empty((len(me.vertices), 3), "f")
    me.vertices.foreach_get("co", v.ravel())
    return v


def fade(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Pullover:
    def __init__(self, r, rebound):
        self.r = r
        self.h = r.data.bones["Hips"].head_local.z
        self.wide = r.get("actor") == "npc_b"
        self.rx = 0.218 if self.wide else 0.207
        self.ry = 0.151 if self.wide else 0.15
        self.cy = -0.024
        # A few hip faces in the source skin are normally inside the
        # tailored suit. Remove just those faces on the appended actor.
        skin = part(r, "Skin")
        hidden = {g.index for g in skin.vertex_groups if "Leg" in g.name or g.name == "Hips"}
        ids = [
            v.index
            for v in skin.data.vertices
            if any(g.group in hidden and g.weight > 0.1 for g in v.groups)
        ]
        mask = skin.vertex_groups.new(name="Under clothes")
        mask.add(ids, 1, "REPLACE")
        m = skin.modifiers.new("Covered by trousers", "MASK")
        m.vertex_group = mask.name
        m.invert_vertex_group = True
        self.parts = []
        eye = positions(part(r, "Globe.Left").data)
        self.eye = (eye.min(axis=0) + eye.max(axis=0)) * 0.5
        self.face = [(o, positions(o.data)) for o in (skin, part(r, "Brows"))]
        for key in ("Jacket", "Trousers"):
            source = part(r, key)
            dest = source.copy()
            dest.data = source.data.copy()
            dest.name = "Fitted " + key
            dest["part"] = "Fitted " + key
            bpy.context.collection.objects.link(dest)
            source.hide_render = True
            # Read the armature result before the turned edge, then sew the
            # turned edge on the fitted render copy.
            dest.modifiers.clear()
            source.modifiers.remove(source.modifiers["Turned edge"])
            rest = positions(source.data)
            if key == "Jacket":
                material = source.data.materials[0]
                arms = {
                    g.index for g in source.vertex_groups if "Arm" in g.name or "Hand" in g.name
                }
                self.torso = np.array(
                    [
                        not any(g.group in arms and g.weight > 0.1 for g in v.groups)
                        for v in source.data.vertices
                    ]
                )
                # Smooth the underarm and sleeve folds without shifting the wrist seam.
                sleeve = dest.vertex_groups.new(name="Sleeve ease")
                ids = np.flatnonzero((np.abs(rest[:, 0]) > 0.105) & (rest[:, 2] > self.h + 0.14))
                sleeve.add(ids.tolist(), 1, "REPLACE")
                mod = dest.modifiers.new("Ease", "SMOOTH")
                mod.vertex_group = sleeve.name
                mod.factor = 0.56
                mod.iterations = 5
                if rebound:
                    # Ease the fabric between the lifted upper arm and the
                    # chest. Fade the smoothing into the adjacent rows.
                    fold = dest.vertex_groups.new(name="Underarm gusset")
                    x, y, z = rest.T
                    amount = (
                        fade(0.068, 0.14, x)
                        * fade(0.235, 0.164, x)
                        * fade(1.044, 1.19, z)
                        * fade(1.42, 1.32, z)
                    )
                    for i in np.flatnonzero(amount > 0.01):
                        fold.add([int(i)], float(amount[i]), "REPLACE")
                    iron = dest.modifiers.new("Spread underarm folds", "SMOOTH")
                    iron.vertex_group = fold.name
                    iron.factor = 0.76
                    iron.iterations = 32
                sub = dest.modifiers.new("Jersey", "SUBSURF")
                sub.levels = sub.render_levels = 1
            mod = dest.modifiers.new("Turned edge", "SOLIDIFY")
            mod.thickness = 0.0024
            mod.offset = -1
            self.parts.append((source, dest, rest))
        for o in r.children:
            if (
                o.get("part", "").startswith("Binding")
                and abs(o.bound_box[0][0]) < 0.235
                and abs(o.bound_box[0][2] - self.h) < 0.135
                and o.bound_box[6][0] > 0.1
                and o.bound_box[0][0] < -0.1
            ):
                o.hide_render = True
        # Continuous folded waistband. The lower edge stays level relative to
        # the pelvis even when the actor bends the torso or lifts a thigh.
        rings = [
            (-0.079, -0.017),
            (-0.079, -0.003),
            (-0.077, 0.001),
            (-0.073, 0.002),
            (-0.047, 0.002),
            (-0.043, 0.001),
            (-0.042, 0),
            (-0.04, 0.002),
            (-0.036, 0.003),
            (-0.029, 0.001),
            (-0.012, -0.012),
        ]
        n = 256
        t = np.arange(n) * 2 * pi / n
        loops = []
        for z, off in rings:
            d = off + 0.0007 * np.cos(96 * t)
            loops.extend(
                zip(
                    (self.rx + d) * np.sin(t),
                    self.cy - (self.ry + d) * np.cos(t),
                    self.h + z + 0.0007 * np.cos(6 * t),
                )
            )
        faces = [
            (k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
            for k in range(len(rings) - 1)
            for i in range(n)
        ]
        band = mesh((0, 0, 0), loops, faces, material, r)
        for f in band.data.polygons:
            f.use_smooth = True

    def exert(self):
        # These passengers have no expression keys. Knit the brows and
        # narrow the eyelid openings without scaling the off-centre globes.
        r = self.r
        if "Exertion" not in r:
            return
        value = r["Exertion"]
        ex, ey, ez = self.eye
        for side, _ in sides:
            part(r, "Globe." + side).scale.z = 1
        for o, rest in self.face:
            v = rest.copy()
            x, y, z = rest.T
            inner = 1 - fade(0.012, 0.053, np.abs(x))
            if o.get("part") == "Brows":
                v[:, 2] += value * (0.001 - 0.009 * inner)
                v[:, 1] -= 0.002 * value * inner
            else:
                front = fade(ey + 0.023, ey - 0.004, y)
                lid = front * np.exp(-(((abs(x) - ex) / 0.022) ** 4) - ((z - ez) / 0.014) ** 2)
                v[:, 2] -= value * lid * ((z - ez) * 0.79 + 0.001)
                v[:, 1] -= value * lid * 0.002
                lip = ez - (0.063 if self.wide else 0.075)
                mouth = front * np.exp(-((x / 0.038) ** 4) - ((z - lip) / 0.015) ** 2)
                v[:, 0] += value * mouth * x * 0.154
                v[:, 2] += (
                    value * mouth * (0.003 - 0.006 * fade(0.006, 0.026, abs(x)) - 0.23 * (z - lip))
                )
            o.data.vertices.foreach_set("co", v.ravel())
            o.data.update()

    def fit(self, dg):
        for source, dest, rest in self.parts:
            v = positions(source.evaluated_get(dg).data)
            x, y, z = rest.T
            if source.get("part") == "Jacket":
                h = z - self.h
                t = np.arctan2(x / self.rx, -(y - self.cy) / self.ry)
                # Decouple the hem from the thigh weights. The old scalloped
                # boundary is folded back inside the knit trim.
                pull = fade(-0.033, -0.082, h)
                h1 = np.maximum(h, -0.06)
                extra = 0.007 * np.exp(-(((h1 + 0.02) / 0.017) ** 2)) - 0.018 * pull
                extra += 0.002 * np.sin(4 * t + 62 * h1) * fade(-0.045, 0, h1)
                taper = fade(-0.01, 0.13, h1)
                p = np.column_stack(
                    (
                        (self.rx + extra - 0.052 * taper) * np.sin(t),
                        self.cy - 0.02 * taper - (self.ry + extra - 0.039 * taper) * np.cos(t),
                        self.h + h1,
                    )
                )
                waist = fade(0.139, 0.006, h) * self.torso
                v += (p - v) * waist[:, None]
            else:
                # The top of the slacks is tucked inside. Feather into the free thigh.
                q = v[:, :2] - [0, self.cy]
                r = np.linalg.norm(q / [self.rx - 0.013, self.ry - 0.013], axis=1)
                keep = fade(self.h - 0.155, self.h - 0.088, v[:, 2]) * fade(
                    self.h - 0.36, self.h - 0.205, z
                )
                # A high knee can cross the front of the waistband. Leave
                # clearance for the folded edge at the root of the thigh.
                b = fade(self.h - 0.35, self.h - 0.20, z) * fade(0.98, 1.25, r)
                v[:, 2] -= b * np.maximum(v[:, 2] - self.h + 0.095, 0)
                v[:, :2] -= q * (keep * np.maximum(0, 1 - 1 / np.maximum(r, 0.001)))[:, None]
            dest.data.vertices.foreach_set("co", v.ravel())
            dest.data.update()


def fit_passengers(step, n):
    actors = [
        Pullover(o, n == "rebound")
        for o in list(bpy.context.scene.objects)
        if o.type == "ARMATURE" and o.get("actor") in ("npc_a", "npc_b")
    ]
    if not actors:
        return step

    def animate(t, u, n):
        step(t, u, n)
        for outfit in actors:
            outfit.exert()
        update()
        dg = bpy.context.evaluated_depsgraph_get()
        for outfit in actors:
            outfit.fit(dg)

    return animate
