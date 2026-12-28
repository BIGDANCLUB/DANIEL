"""Energy for the cold opens: bodies thrown about, scan flashes."""

from script import *
from props import *
from xray import XRay


def out(x, p=3):
    """Fast start, soft landing."""
    return 1 - (1 - clamp(x)) ** p


def spring(x, over=0.35, f=2.2):
    """0 to 1 with an overshoot that rings out."""
    x = max(0, x)
    return 1 - math.exp(-5 * x) * cos(f * pi * x) * (1 + over) if x else 0


def fling(r, chest, pitch=0, yaw=0, roll=0, t=0, tuck=0.5, kick=1.0, arms=1.0):
    """Thrown through the air or water. chest is Spine2 in the world; pitch somersaults forward."""
    rig.pose(r, "rest")
    q = Q((0, 0, 1), rad(yaw)) @ Q((0, 1, 0), rad(roll)) @ Q((1, 0, 0), rad(pitch))
    r.rotation_euler = q.to_euler()
    r.location = V(chest) - q @ r.data.bones["Spine2"].head_local
    for s, i in sides:
        w = sin(t * 15 + (1.6 if i > 0 else 0)) * kick
        point(r, s + "UpLeg", (i * (0.2 + 0.1 * tuck), -0.2 - 0.9 * tuck - 0.35 * w, -1 + 0.35 * tuck))
        point(r, s + "Leg", (i * 0.12, 0.35 + 0.8 * tuck + 0.22 * w, -1))
        absolute(r, s + "Foot", xyz(30, 0, i * 8))
        a = t * 13 + i * 1.1
        point(r, s + "Arm", (i, -0.35 - 0.35 * sin(a) * arms, 0.25 + 0.5 * cos(a) * arms))
        point(r, s + "ForeArm", (i * 0.7, -0.5 - 0.3 * cos(a) * arms, 0.55 + 0.45 * sin(a) * arms))
        curl(r, s, 8)


class Flash:
    """A dressed actor that can turn into a skeleton for a few frames."""

    def __init__(self, r):
        was = {o: (o.hide_render, [(s.link, s.material) for s in o.material_slots]) for o in r.children_recursive}
        XRay(r, "7fd4ff", "ffffff")
        self.now = {o: (o.hide_render, [(s.link, s.material) for s in o.material_slots]) for o in was}
        self.was = was
        self.bones = [o for o in r.children_recursive if o not in was]
        self.on = None
        self.show(False)

    def show(self, on):
        if on == self.on:
            return
        self.on = on
        for o, (h, ms) in (self.now if on else self.was).items():
            o.hide_render = h
            for s, (link, m) in zip(o.material_slots, ms):
                s.link = link
                s.material = m
        for o in self.bones:
            o.hide_render = not on


class Scream(Fit):
    """The passengers have no mouth shapes: drop the jaw, lift the brows, and open a dark mouth. Set 0..1."""

    def __init__(self, r):
        super().__init__(r)
        skin = next(o for o in r.children if o.get("part") == "Skin")
        eye, head = (r.data.bones[k].head_local for k in ("LeftEye", "Head"))
        n = len(skin.data.vertices)
        P = np.empty(n * 3, "f")
        skin.data.shape_keys.key_blocks["Basis"].data.foreach_get("co", P)
        P = P.reshape(-1, 3)
        z0 = eye.z - 0.0745  # the seam between the lips
        # Depth of the lips just above and below the seam, met from outside.
        hits = [p.y for z in (0.005, -0.006) for x in (-0.006, 0.0, 0.006) for tr in self.trees["Skin"] for p in [tr.ray_cast(V((x, -1, z0 + z)), V((0, 1, 0)))[0]] if p]
        self.lip = lip = V((0, sum(hits) / len(hits), z0))
        front = np.clip((eye.y + 0.055 - P[:, 1]) / 0.05, 0, 1)
        near = np.exp(-((P[:, 0] / 0.045) ** 2))
        S = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
        jaw = S((z0 + 0.0008 - P[:, 2]) / 0.0035) * S((P[:, 2] - (z0 - 0.105)) / 0.05) * front * near
        brow = np.exp(-(((P[:, 2] - eye.z - 0.024) / 0.013) ** 2)) * np.exp(-((P[:, 0] / 0.05) ** 2)) * front
        D = P.copy()
        D[:, 2] += -0.024 * jaw + 0.009 * brow
        k = self.key = skin.shape_key_add(name="Yell", from_mix=False)
        k.data.foreach_set("co", D.ravel())
        m = self.mount("Head")
        self.root = obj(None, lip, m)
        dark = mat("240a0b", 0.8)
        self.hole = smooth_(ball((0, 0.0092, -0.0115), (0.047, 0.024, 0.027), dark, self.root))
        self.teeth = box((0, 0.0012, -0.0028), (0.027, 0.006, 0.0055), mat("e9e4d8", 0.45), 0.0022, self.root)
        self.tongue = smooth_(ball((0, 0.006, -0.0185), (0.024, 0.012, 0.0085), mat("a8443d", 0.5), self.root))
        self.go(0)

    def go(self, k):
        self.key.value = clamp(k)
        self.root.scale = (0.8 + 0.2 * k, 1, max(0.02, k))
        for o in (self.hole, self.teeth, self.tongue):
            o.hide_render = k < 0.08
