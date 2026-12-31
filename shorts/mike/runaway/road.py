"""Sunny highway, traffic, footwell, dashboard and the see-through brake booster for RUN-007."""

from street import *
from kick import *

LANE = 3.6
BLUE_ = "2f6fb5"


StreetCar = Car


class Car(StreetCar):
    """Same car with calm windows: a flat sky tint instead of sun glitter, which only made noise."""

    def __init__(self, paint="b5332a", par=None, see=0.14, interior=True, ghost=False):
        super().__init__(paint, par, see, interior, ghost)
        m = bpy.data.materials.new("Window")
        m.use_nodes = True
        m.cycles.emission_sampling = "NONE"
        e, tr, mx = node(m, "Emission"), node(m, "BsdfTransparent"), node(m, "MixShader")
        e.inputs["Color"].default_value = (*col("5f7f95"), 1)
        e.inputs["Strength"].default_value = 0.8
        mx.inputs[0].default_value = see
        wire(m, tr, mx, 0, 1)
        wire(m, e, mx, 0, 2)
        wire(m, mx, m.node_tree.nodes["Material Output"])
        for o in self.glass + [c for c in self.door.children if c.type == "MESH" and len(c.data.polygons) == 1]:
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = m


# ---------------------------------------------------------------- weather and place


def day(spin=0.0, k=1.0):
    """Clear blue sky, fair-weather cloud, three rows of soft hills, dry grass below the horizon."""
    lat, lon = polar(1024, 2048)
    s = np.degrees(lat) * np.ones_like(lon)
    sky = ramp(s, [(0, (0.78, 0.9, 0.98)), (6, (0.52, 0.76, 0.96)), (22, (0.2, 0.5, 0.9)), (60, (0.05, 0.22, 0.62)), (90, (0.03, 0.14, 0.45))])
    n = fbm(1024, 2048, 21, 7, (8, 9))
    puff = np.clip((n - 0.62) * 1.7, 0, 1) * np.clip(s / 5, 0, 1) * np.clip((56 - s) / 24, 0, 1)
    under = np.clip(np.roll(n, 12, 0) - n + 0.35, 0, 1)
    sky += (np.array((1.12, 1.1, 1.08)) * (0.86 + 0.24 * under[..., None]) - sky) * (puff[..., None] * 0.92)
    x = lon[0]
    for j, (base, amp, c, seed) in enumerate(((3.4, 1.7, (0.34, 0.5, 0.62), 3), (2.1, 1.3, (0.28, 0.43, 0.36), 7), (0.9, 0.9, (0.25, 0.38, 0.17), 12))):
        h = base + amp * fbm(1, len(x), seed, 5, (1, 8))[0]
        h = np.convolve(np.r_[h[-4:], h, h[:4]], np.hanning(11)[1:-1] / np.hanning(11).sum(), "same")[4:-4]
        m = (np.clip((h[None] - s) / 0.26 + 0.5, 0, 1) * (s > -1))[..., None]  # soft ridge: no stepped texels
        sky = sky * (1 - m) + np.array(c) * (0.92 + 0.1 * n[..., None]) * m
    m = np.clip(0.5 - s / 0.26, 0, 1)[..., None]
    sky = sky * (1 - m) + np.array((0.36, 0.38, 0.17)) * m
    dome(np.roll(sky, int(spin * 2048 / (2 * pi)), 1))
    suns((((-0.55, -0.62, 0.72), 3.3 * k, "fff0d6", 1.6), ((0.8, -0.5, 0.35), 0.9 * k, "b8d8f5", 30), ((0.25, 0.9, 0.45), 1.5 * k, "ffe9cc", 6)))


def oak(p, s=1.0, seed=1, par=None):
    r = obj(None, p, par)
    rod((0, 0, 0), (0, 0, 1.7 * s), 0.13 * s, mat("5b4330", 0.9), r)
    rng = random.Random(seed)
    for k in range(7):
        a, q = rng.uniform(0, 6.3), 0.62 * s * (k > 0)
        ball((q * cos(a), q * sin(a), (2.2 + rng.uniform(0, 1.1)) * s), (1.5 * s,) * 3, mat(("4d7a35", "5f8c3c", "3f6a31")[k % 3], 0.95, grain=9), r)
    return r


class Highway:
    """Three lanes along Y, our lane centred on x = 0. go(d) slides everything back by d metres."""

    P = 96.0

    def __init__(self, rail=True, trees=True, sign=False, seed=3, gap=None, exit_=False):
        self.items = []
        box((0, -60, -0.06), (420, 460, 0.1), mat("9a9a4a", 0.95, grain=5))
        road = mat("4a4d52", 0.85, grain=26)
        self.x0, self.x1 = -LANE * 0.5 - 3.4, LANE * 2.5 + 1.2  # right shoulder edge, median edge
        box(((self.x0 + self.x1) / 2, -60, -0.045), (self.x1 - self.x0, 460, 0.1), road)
        white, yellow = mat("eceae2", 0.6), mat("f2b822", 0.55)
        box((-LANE / 2, -60, 0.008), (0.16, 460, 0.006), white)
        box((LANE * 2.5, -60, 0.008), (0.16, 460, 0.006), yellow)
        for k in range(12):
            for x in (LANE / 2, LANE * 1.5):
                self.add(box((x, 0, 0.008), (0.15, 3.0, 0.006), white), k * 8)
        # Rumble strip and a strip of darker grass keep the edge moving.
        rng = random.Random(seed)
        for k in range(44):
            x = rng.choice((self.x0 - rng.uniform(0.4, 9), self.x1 + rng.uniform(0.6, 9)))
            s = rng.uniform(0.2, 0.6)
            o = smooth_(ball((x, 0, 0.05), (s * 2, s * 1.6, s), mat(("b0a550", "7f8f3e", "c4b465")[k % 3], 0.95, grain=9)))
            self.add(o, rng.uniform(0, self.P))
        steel_ = mat("c3cace", 0.35, 0.5)
        self.rails = []
        if rail:
            for x, i in ((self.x0 - 0.35, 1), (self.x1 + 0.35, -1)):
                pieces = ((-290, 170),)
                if gap and i == gap[0]:
                    pieces = ((-290, gap[1]), (gap[2], 170))
                for a, b in pieces:
                    for z in (0.52, 0.7):
                        q = box((x + 0.02 * i, (a + b) / 2, z), (0.07, b - a, 0.15), steel_, 0.03)
                        self.rails.append(q)
                    self.rails.append(box((x - 0.01 * i, (a + b) / 2, 0.61), (0.03, b - a, 0.2), steel_))
                for k in range(24):
                    self.add(box((x - 0.07 * i, 0, 0.36), (0.1, 0.12, 0.72), mat("7d6a55", 0.8), 0.01), k * 4)
        if trees:
            for k in range(14):
                i = rng.choice((-1, 1))
                x = (self.x0 - rng.uniform(5, 26)) if i < 0 else (self.x1 + rng.uniform(5, 26))
                self.add(oak((x, 0, 0), rng.uniform(1.2, 2.3), k), k * self.P / 14)
        if sign:
            g = obj(None, (self.x0 - 1.5, 0, 0))
            for x in (-1.0, 1.0):
                cyl((x, 0, 1.6), 0.07, 3.2, mat("9aa4aa", 0.4), g)
            box((0, 0.05, 3.2), (3.4, 0.08, 1.7), mat("1f7a4a", 0.5), 0.04, g)
            box((0, 0.1, 3.2), (3.24, 0.02, 1.54), mat("eceae2", 0.5), 0.04, g)
            box((0, 0.115, 3.2), (3.14, 0.02, 1.44), mat("1f7a4a", 0.5), 0.03, g)
            for s, z, h in (("REST AREA", 3.5, 0.42), ("1 MILE", 2.9, 0.42)):
                q = label(s, (0, 0.14, z), h, mat("ffffff", 0.5, light=0.3), g)
                q.rotation_euler = (pi / 2, 0, pi)
            self.add(g, 40)

    def add(self, o, y):
        self.items.append((o, y))
        return o

    def go(self, d, back=26.0):
        """back: how far behind the origin a thing travels before it returns far ahead."""
        for o, y in self.items:
            o.location.y = back - ((back - y - d) % self.P)


class Traffic:
    """Plain cars and one box truck that share the road. set(k, x, y)."""

    def __init__(self, paints=("e6e2d8", "3f6f4a", "c9a23a"), truck=True, flip=()):
        self.v = [Car(h, interior=False, see=0.55).root for h in paints]
        if truck:
            self.v.append(lorry())


def lorry(h="f3f3ef", cab="c8442f"):
    r = obj(None, (0, 0, 0))
    box((0, 1.9, 2.05), (2.45, 7.2, 2.7), mat(h, 0.5), 0.05, r)
    box((0, 1.9, 1.35), (2.47, 7.0, 0.28), mat(cab, 0.4), 0.01, r)
    box((0, 1.6, 0.62), (2.2, 7.8, 0.24), mat("22272e", 0.6), 0.02, r)
    box((0, -2.75, 1.45), (2.3, 1.7, 1.9), mat(cab, 0.3), 0.18, r)
    box((0, -3.6, 1.85), (2.0, 0.06, 0.75), mat("1b2836", 0.15), 0.05, r)
    box((0, -3.63, 0.95), (1.6, 0.06, 0.4), mat("22272e", 0.5), 0.04, r)
    box((0, 5.53, 1.95), (2.3, 0.03, 2.4), mat("dfe2e0", 0.5), 0.02, r)
    box((0, 5.56, 1.95), (0.04, 0.02, 2.4), mat("6f757a", 0.5), 0, r)
    for i in (-1, 1):
        box((i * 0.85, -3.62, 0.95), (0.32, 0.08, 0.24), mat("fff2cf", 0.3, light=2), 0.03, r)
        box((i * 1.0, 5.56, 0.72), (0.3, 0.04, 0.16), mat("d8261a", 0.3, light=1.5), 0.02, r)
        for y in (-2.6, 3.0, 4.3):
            for rr, w, c in ((0.48, 0.3, "14161a"), (0.25, 0.32, "a5adb2")):
                o = cyl((i * 1.08, y, 0.48), rr, w, mat(c, 0.7), r)
                o.rotation_euler.y = pi / 2
    return r


def roll_wheels(car, a):
    """Turn the spokes that the plain Car leaves still."""
    if not hasattr(car, "spin"):
        car.spin = []
        for o in list(car.root.children):
            if o.type == "MESH" and abs(abs(o.location.x) - 0.966) < 0.004:
                y = -1.5 if o.location.y < 0 else 1.42
                car.spin.append((o, y, o.rotation_euler.x))
    for o, y, r0 in car.spin:
        w = r0 + a
        o.rotation_euler.x = w
        o.location.y, o.location.z = y - 0.13 * sin(w), 0.385 + 0.13 * cos(w)


class Flashers:
    """Four amber hazard lights."""

    def __init__(self, car, brake=False):
        self.m = mat("ff9a1a", 0.3, light=0.2).copy()
        self.b = mat("ff2a1c", 0.3, light=0.6).copy()
        for i in (-1, 1):
            for y in (-2.335, 2.34):
                o = box((i * 0.86, y, 0.8 if y < 0 else 0.68), (0.12, 0.04, 0.13), "ffffff", 0.02, car.root)
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = self.m
            o = box((i * 0.78, 2.345, 0.93), (0.15, 0.03, 0.28), "ffffff", 0.02, car.root)
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = self.b
        o = box((0, 2.24, 1.8), (0.5, 0.03, 0.05), "ffffff", 0.01, car.root)
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = self.b

    @staticmethod
    def put(m, k):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = k

    def go(self, t, on=True, brake=0.0):
        self.put(self.m, 14 if on and (t * 2.6) % 1 < 0.55 else 0.1)
        self.put(self.b, 0.4 + 11 * brake)


class Smoke:
    """Puffs that stream back from moving wheels. at: points, wind: metres carried per life."""

    def __init__(self, n=60, h="f2f0ea", seed=5, light=0.9, a=0.7):
        self.p = sprites(n, h, seed, light, a)

    def go(self, t, at, wind=(0, 4, 0), size=0.5, rate=1.6, on=1.0, up=0.5):
        for k, (o, d, a) in enumerate(self.p):
            q = (t * rate + a) % 1.0
            p = V(at[k % len(at)])
            o.location = p + V(wind) * q + V((d.x * 0.25, d.y * 0.25, 0.1 + abs(d.z) * 0.12)) * (0.4 + 2 * q) + V((0, 0, up * q))
            s = size * (0.25 + 1.0 * q) * min(1, (1 - q) * 2.5) * on
            o.scale = (s + 1e-4,) * 3
            o.hide_render = on < 0.02

    def aim(self):
        aim(self.p)


# ---------------------------------------------------------------- people


def commuter():
    """The man with two floor mats: sky-blue shirt, khakis."""
    r = cast("npc_a")
    dye(r, ["Outerwear"], "4f8fd0")
    dye(r, ["Slacks"], "b59a6a")
    dye(r, ["Complexion"], "d9a27c", 7)
    dye(r, ["Hair roots", "Brows"], "4a2f1c")
    dye_hair(r, "6a4428")
    tuck_boots(r)
    return r, squint(r)


def grip(r, s, i, roll=0.0, tight=60):
    """Hand on the rim of the car's wheel, which may be turned by roll degrees."""
    a = rad(8 if i > 0 else 172) + rad(roll)
    q = Q((1, 0, 0), rad(62))
    p = V((0.4, -0.52, 1.0)) + q @ V((0.172 * cos(a), 0.185 * sin(a), 0))
    contact(r, s, p + V((0, 0.005, 0.012)), at(r, (i * 0.62, 0.02, 0.92)), V((-i * 0.1, -0.75, 0.5)), V((-i * 0.3, -0.1, -1)), tight)


# ---------------------------------------------------------------- footwell


class Well:
    """Where the feet go, seen from the passenger side. Driver faces -Y; gas is nearer the lens."""

    GAS, BRAKE = -0.135, 0.035

    def __init__(self, old=True, new=True, clip=False, bright=1.0, seat=True):
        carpet = mat("4d5058", 0.95, grain=70)
        box((-0.6, 0.6, -0.02), (2.4, 3.4, 0.04), carpet)
        o = box((0, -1.0, 0.30), (2.6, 0.05, 0.80), carpet)
        o.rotation_euler.x = rad(24)
        box((0, -1.12, 1.2), (2.6, 0.05, 1.4), mat("30343c", 0.7))
        box((0.46, 0.9, 0.62), (0.05, 4.4, 1.4), mat("6b655c", 0.7))  # door side
        box((0.43, -0.2, 0.5), (0.03, 1.3, 0.05), mat("3a3f47", 0.6), 0.012)
        box((0.05, -0.72, 0.75), (0.95, 0.42, 0.16), mat("30343c", 0.6), 0.05)  # underside of the dash
        seat_ = mat("8a6f52", 0.75, grain=40)
        if seat:
            box((0.02, 0.3, 0.2), (0.52, 0.62, 0.2), seat_, 0.06)
            box((0.02, 0.62, 0.62), (0.5, 0.15, 0.78), seat_, 0.06)
        lamp((-1.3, -0.3, 1.5), 44 * bright, "fff0d8", 0.6, (0, -0.55, 0.1))
        lamp((-0.7, 0.9, 1.3), 22 * bright, "cfe4ff", 0.6, (0, -0.5, 0.1))
        lamp((-0.5, -1.0, 0.62), 6 * bright, "ffd9b0", 0.3, (0, -0.6, 0.1))
        metal_ = mat("aeb6bc", 0.3, 0.7)
        self.pad = {}
        for k, x, w, h, m in (("gas", self.GAS, 0.06, 0.17, mat("23262c", 0.5)), ("brake", self.BRAKE, 0.115, 0.075, mat("23262c", 0.5))):
            o = obj(None, (x, -0.80, 0.52))
            z = -0.36
            rod((0, 0, 0), (0, 0.05, z * 0.6), 0.009, metal_, o)
            rod((0, 0.05, z * 0.6), (0, 0.055, z), 0.009, metal_, o)
            q = obj(None, (0, 0.066, z), o)
            q.rotation_euler.x = rad(28 if k == "brake" else 20)
            box((0, 0, 0), (w, 0.018, h), m, 0.008, q)
            for j in range(3 if k == "brake" else 6):
                box((0, 0.011, (j - (1 if k == "brake" else 2.5)) * 0.024), (w * 0.8, 0.006, 0.007), metal_, 0.002, q)
            self.pad[k] = (o, q)
        if old:
            self.old = self.mat_((0.0, -0.36), "6d727a", 0.004, 0.62)
        if new:
            self.new = self.mat_((0.0, -0.40), "b3402e", 0.02, 0.70, True)
        if clip:
            for x in (-0.13, 0.13):
                cyl((x, -0.08, 0.024), 0.022, 0.012, mat("e8b62a", 0.35, 0.3))
                cyl((x, -0.08, 0.034), 0.012, 0.014, mat("e8b62a", 0.35, 0.3))
                rod((x, -0.08, 0.035), (x, -0.045, 0.028), 0.006, mat("e8b62a", 0.35, 0.3))

    def mat_(self, p, h, z, L, curl_=False):
        """Ribbed rubber mat. curl_: its front edge rides up the pedals."""
        r = obj(None, (p[0], p[1], z))
        n = 26
        m, dark = mat(h, 0.75), mat("2a2c31", 0.7)
        W2 = 0.235

        def lift(y):  # y runs from +L/2 (seat) to -L/2 (pedals)
            q = clamp((-y - L * 0.2) / (L * 0.3))
            return 0.15 * q**1.7 if curl_ else 0.02 * q

        v = [(x, y, lift(y) + e) for y in np.linspace(L / 2, -L / 2, n) for x, e in ((-W2, 0), (W2, 0))]
        o = mesh((0, 0, 0), v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n - 1)], m, r)
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.011
        for x in np.linspace(-W2 + 0.045, W2 - 0.045, 8):
            pipe([(x, y, lift(y) + 0.008) for y in np.linspace(L / 2 - 0.05, -L / 2 + 0.05, 7)], 0.005, dark, r)
        edge = [(-W2, L / 2), (W2, L / 2), (W2, 0), (W2, -L * 0.3), (W2, -L / 2), (-W2, -L / 2), (-W2, -L * 0.3), (-W2, 0)]
        e = pipe([(x, y, lift(y) + 0.004) for x, y in edge], 0.008, dark, r)
        e.data.splines[0].use_cyclic_u = True
        for b in e.data.splines[0].bezier_points:
            b.handle_left_type = b.handle_right_type = "VECTOR"
        return r

    def press(self, k, d):
        self.pad[k][0].rotation_euler.x = rad(-20 * d)

    def face(self, k):
        """Centre of a pad and the way it faces."""
        update()
        m = self.pad[k][1].matrix_world
        return m.translation.copy(), (m.to_quaternion() @ V((0, 1, 0)))


def foot_on(r, side, well, k, d, off=0.0, heel=0.0):
    """Ball of a foot against a pedal pressed by d, or held off it by a few centimetres."""
    well.press(k, d)
    p, n = well.face(k)
    pitch = mix(-34, -14, d)  # toes up
    f = r.data.bones[side + "Foot"].head_local
    toe = r.data.bones[side + "ToeBase"].head_local if side + "ToeBase" in r.data.bones else f + V((0, -0.13, -0.06))
    sole = xyz(pitch) @ (V((0, toe.y - 0.02, 0.0)) - V((0, f.y, f.z)))  # ankle to the tread under the ball
    goal = p + n * (0.012 + off) - sole + V((0, 0, heel))
    ankle(r, side, goal, pitch, pole=(-0.06, -1, 0.35))


def drive(r, y=0.2, h=0.235, lean=2):
    """Seated in the footwell set, left foot resting."""
    sit(r, (0.02, y, 0), 0, h, lean, 0.13, 0.5)
    ankle(r, "Left", V((0.24, -0.66, 0.13)), -22, pole=(0.12, -1, 0.35))


# ---------------------------------------------------------------- brake booster diagram


def mats_hot(o, m):
    for s in o.material_slots:
        s.link = "OBJECT"
        s.material = m


class Booster:
    """Side view: shoe, pedal, big round drum full of blue vacuum, hose to the engine. x runs to the front of the car."""

    def __init__(self):
        from xray import scan, ghost, glow, Flow

        scan()
        lamp((-1.2, -2.6, 2.6), 100, "dff0ff", 1.2, (0, 0, 1.0))
        lamp((1.6, -2.2, 1.0), 40, "8fc8ff", 1.0, (0, 0, 1.0))
        steel_ = mat("c6d0d6", 0.3, 0.5)
        # Pedal, hinged at the top.
        self.pedal = o = obj(None, (-0.72, 0, 1.55))
        rod((0, 0, 0), (0.0, 0, -0.62), 0.022, steel_, o)
        self.pad = q = obj(None, (-0.03, 0, -0.66), o)
        q.rotation_euler.y = rad(-24)
        self.plate = box((0, 0, 0), (0.05, 0.2, 0.22), mat("2a2e35", 0.5), 0.015, q)
        self.brick = [box((-0.05, 0, 0), (0.2, 0.3, 0.26), mat("b5452f", 0.9, grain=30), 0.012, q)]
        for x, z in ((0, 0.3),):
            pass
        self.rod = obj(None, (0, 0, 0))
        rod((-0.7, 0, 1.2), (-0.2, 0, 1.2), 0.018, steel_, self.rod)
        # Shoe.
        self.shoe = s = obj(None, (-0.86, 0, 0.88))
        sm, sole = mat("7a4a2c", 0.45), mat("2a1c14", 0.7)
        smooth_(ball((-0.05, 0, 0.03), (0.36, 0.17, 0.15), sm, s))
        smooth_(ball((-0.17, 0, 0.08), (0.2, 0.16, 0.2), sm, s))
        box((-0.06, 0, -0.045), (0.34, 0.15, 0.035), sole, 0.016, s)
        rod((-0.19, 0, 0.12), (-0.34, 0, 0.5), 0.072, mat("b59a6a", 0.8), s)
        s.rotation_euler.y = rad(-62)
        # Drum: see-through shell, inner disc, blue filling.
        shell = ghost("9fe0ff", 1.0, 0.07)
        d = self.drum = obj(None, (0.05, 0, 1.2))
        for x, R, L in ((0, 0.44, 0.34), (0.18, 0.36, 0.08), (-0.18, 0.36, 0.08)):
            o = cyl((x, 0, 0), R, L, shell, d)
            o.rotation_euler.y = pi / 2
        for x in (-0.17, 0.17):
            o = pipe([(x, 0.44 * cos(a), 0.44 * sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.013, glow("8fd8ff", 1.1), d)
            o.data.splines[0].use_cyclic_u = True
        self.plate2 = cyl((0, 0, 0), 0.4, 0.02, clear("dfe8ec", 0.5, 0.3), d)
        self.plate2.rotation_euler.y = pi / 2
        # Master cylinder and line to the wheels.
        o = cyl((0.42, 0, 1.2), 0.075, 0.34, steel_)
        o.rotation_euler.y = pi / 2
        box((0.42, 0, 1.33), (0.24, 0.12, 0.1), clear("fff0c0", 0.6, 0.2), 0.02)
        # Engine with intake flap.
        e = self.engine = obj(None, (0.72, 0, 1.95))
        box((0, 0, 0), (0.62, 0.4, 0.42), mat("8a949b", 0.4, 0.4), 0.05, e)
        box((0, 0, 0.24), (0.52, 0.34, 0.09), mat("d0432f", 0.35), 0.03, e)
        for k in range(4):
            box((-0.2 + 0.133 * k, -0.21, 0.02), (0.05, 0.03, 0.3), mat("5d666c", 0.4, 0.5), 0.01, e)
        self.hose = [(-0.02, 0, 1.62), (-0.02, 0, 1.86), (0.12, 0, 1.98), (0.4, 0, 1.96)]
        pipe([(x, y, z) for x, y, z in self.hose], 0.055, ghost("9fe0ff", 0.9, 0.1))
        rng = random.Random(3)
        self.vac = glow("35b8ff", 2.2)
        self.bits = []
        for k in range(150):
            a, q = rng.uniform(0, 2 * pi), 0.4 * sqrt(rng.random())
            o = ball((0, 0, 0), (rng.uniform(0.022, 0.045),) * 3, self.vac)
            self.bits.append((o, V((rng.uniform(-0.15, 0.15), q * cos(a), q * sin(a))), rng.random(), k / 150))
        self.flow = [ball((0, 0, 0), (0.035,) * 3, self.vac) for _ in range(14)]
        # Gauge.
        g = self.gauge = obj(None, (-0.62, 0, 2.02))
        o = cyl((0, 0, 0), 0.2, 0.05, mat("10161c", 0.4), g)
        o.rotation_euler.x = pi / 2
        o = pipe([(0.2 * cos(a), 0, 0.2 * sin(a)) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.014, mat("dfe8ec", 0.3, 0.4), g)
        o.data.splines[0].use_cyclic_u = True
        for k in range(9):
            a = rad(215 - 250 * k / 8)
            h = "ff4a3d" if k < 3 else "35b8ff"
            q = box((0.155 * cos(a), -0.03, 0.155 * sin(a)), (0.05, 0.006, 0.016), glow(h, 1.6), 0, g)
            q.rotation_euler.y = -a
        self.needle = obj(None, (0, -0.036, 0), g)
        rod((0, 0, 0), (0.125, 0, 0), 0.009, glow("ffffff", 1.8), self.needle)
        ball((0, 0, 0), (0.04, 0.02, 0.04), glow("ffffff", 1.4), self.needle)

    def go(self, t, push, vac, pull=0.0, brick=False, stop=1.0):
        """push 0..1 pedal travel, vac 0..1 how much is left, pull: flow in the hose."""
        self.pedal.rotation_euler.y = rad(-17 * push)
        update()
        c = self.pad.matrix_world.translation
        self.shoe.location = c + V((-0.10 if not brick else -0.22, 0, -0.02))
        self.rod.location.x = 0.17 * push
        self.plate2.location.x = -0.1 + 0.18 * push
        for o in self.brick:
            o.hide_render = not brick
        for o, p, a, k in self.bits:
            on = k < vac
            o.hide_render = not on
            o.location = self.drum.location + p + V((0.018 * sin(t * 5 + a * 20), 0, 0.018 * cos(t * 4 + a * 30)))
        H = [V(p) for p in self.hose]
        L = [(b - a).length for a, b in zip(H, H[1:])]
        for k, o in enumerate(self.flow):
            d = ((t * 0.9 + k / 14) % 1.0) * sum(L)
            j = 0
            while j < 2 and d > L[j]:
                d -= L[j]
                j += 1
            o.location = H[j].lerp(H[j + 1], min(1, d / L[j])) + V((0, -0.03, 0.02 * sin(k * 9)))
            o.hide_render = pull < 0.5
        self.needle.rotation_euler.y = -rad(215 - 250 * vac + 3 * sin(t * 40) * (vac < 0.95))
        self.engine.location = V((0.72, 0, 1.95)) + V((0.006 * sin(t * 70), 0, 0.006 * sin(t * 83))) * (1 + 2 * (pull > 0.5))


# ---------------------------------------------------------------- dashboard


class Dash:
    """Speedometer face, 0 to 120, seen square on."""

    def __init__(self, top=120, red=90, big="MPH", par=None):
        r = self.root = obj(None, (0, 0, 0), par)
        self.top = top
        o = cyl((0, 0.05, 0), 0.62, 0.08, mat("0d1116", 0.5), r)
        o.rotation_euler.x = pi / 2
        for R, w, c in ((0.62, 0.03, mat("aeb6bc", 0.25, 0.7)), (0.55, 0.006, hot("7fd0ff", 1.6))):
            p = pipe([(R * cos(a), 0, R * sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]], w, c, r)
            p.data.splines[0].use_cyclic_u = True
        n = 12 if top == 120 else 8
        for k in range(n * 2 + 1):
            a = self.ang(top * k / (2 * n))
            bigk = k % 2 == 0
            hot_ = top * k / (2 * n) >= red
            m = mat("ff4a3d" if hot_ else "ffffff", 0.4, light=2.0 if hot_ else 1.0)
            q = box((0.5 * cos(a), -0.005, 0.5 * sin(a)), (0.075 if bigk else 0.04, 0.008, 0.014), m, 0, r)
            q.rotation_euler.y = -a
            if k % 4 == 0 or top < 100 and bigk:
                v = top * k / (2 * n)
                label(f"{v:g}", (0.385 * cos(a), -0.012, 0.385 * sin(a) - 0.0), 0.1, m, r)
        label(big, (0, -0.012, -0.24), 0.075, mat("cfe0ea", 0.4, light=0.8), r)
        self.needle = obj(None, (0, -0.03, 0), r)
        nm = mat("ff5a2a", 0.4, light=3.0)
        mesh((0, 0, 0), [(-0.1, 0, -0.016), (0.47, 0, -0.003), (0.47, 0, 0.003), (-0.1, 0, 0.016)], [(0, 1, 2, 3)], nm, self.needle)
        o = cyl((0, -0.01, 0), 0.055, 0.04, mat("1b2026", 0.4), self.needle)
        o.rotation_euler.x = pi / 2

    def ang(self, v):
        return rad(220 - 260 * v / self.top)

    def go(self, v):
        self.needle.rotation_euler.y = -self.ang(v)
