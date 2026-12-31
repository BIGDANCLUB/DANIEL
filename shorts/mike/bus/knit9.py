"""Effort in the faces of the two passengers during the escape inserts.

The hem, underarm and waistband corrections that used to live here are part of the
rebuilt models now (models/articulation.py).
"""

from acting import *


def positions(me):
    v = np.empty((len(me.vertices), 3), "f")
    me.vertices.foreach_get("co", v.ravel())
    return v


def fade(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Effort:
    def __init__(self, r):
        self.r = r
        self.wide = r.get("actor") == "npc_b"
        eye = positions(part(r, "Globe.Left").data)
        self.eye = (eye.min(axis=0) + eye.max(axis=0)) * 0.5
        self.face = []
        for o in (part(r, "Skin"), part(r, "Brows")):
            rest = positions(o.data)
            if not o.data.shape_keys:
                o.shape_key_add(name="Basis", from_mix=False)
            key = o.shape_key_add(name="Exertion", from_mix=False)
            key.value = 1
            self.face.append((o, rest, key))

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
        for o, rest, key in self.face:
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
            key.data.foreach_set("co", v.ravel())
            o.data.update()

def fit_passengers(step, n):
    actors = [
        Effort(o)
        for o in list(bpy.context.scene.objects)
        if o.type == "ARMATURE" and o.get("actor") in ("npc_a", "npc_b")
    ]

    def animate(t, u, n):
        step(t, u, n)
        for face in actors:
            face.exert()

    return animate
