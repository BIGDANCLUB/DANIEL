"""Stormy street, SUV, pole, wire, rain and electricity for PWR-006."""

from script import *
from people import *
from paint import *
from props import *
from set_bus import pipe

FT = 0.3048
SILL = 0.4
glow_ = {}


def hot(h="bfe4ff", k=9.0):
    return mat(h, 0.4, light=k)


# ---------------------------------------------------------------- weather and place


def night(kind="storm", spin=0.0):
    lat, lon = polar(768, 1536)
    rows = {
        "storm": ((0, (0.13, 0.17, 0.25)), (0.15, (0.075, 0.105, 0.17)), (0.6, (0.035, 0.05, 0.095)), (1.4, (0.015, 0.02, 0.045))),
        "dawn": ((0, (0.62, 0.42, 0.33)), (0.12, (0.42, 0.36, 0.42)), (0.5, (0.16, 0.22, 0.38)), (1.4, (0.06, 0.1, 0.22))),
    }[kind]
    sky = np.broadcast_to(ramp(np.maximum(lat, 0), rows), (768, 1536, 3)).copy()
    n = fbm(768, 1536, 9, 7, (6, 8))
    lit = np.array((0.16, 0.2, 0.28) if kind == "storm" else (0.75, 0.52, 0.42))
    sky += (lit * (0.7 + 0.5 * np.clip(np.roll(n, 10, 0) - n + 0.3, 0, 1))[..., None] - sky) * (np.clip((n - 0.1) * 0.9, 0, 1) * np.clip(lat / 0.08, 0, 1))[..., None] * 0.8
    sky = np.where((lat < 0)[..., None], np.array((0.03, 0.04, 0.055)), sky)
    dome(np.roll(sky, int(spin * 1536 / (2 * pi)), 1))
    k = 1.0 if kind == "storm" else 1.5
    suns((((-0.5, -0.5, 0.75), 1.05 * k, "9fc0ff" if kind == "storm" else "ffd2a8", 4), ((0.75, -0.55, 0.4), 0.5 * k, "8fb0e8", 30), ((0.1, 0.9, 0.45), 1.0 * k, "a8c4ff" if kind == "storm" else "ffc79a", 8)))


def house(p, h, yaw=0.0, lit=(1, 0, 1)):
    r = obj(None, p)
    r.rotation_euler.z = yaw
    w = mat(h, 0.8)
    box((0, 0, 1.45), (5.2, 4.0, 2.9), w, 0.02, r)
    mesh((0, 0, 2.9), [(-2.9, -2.35, 0), (2.9, -2.35, 0), (2.9, 2.35, 0), (-2.9, 2.35, 0), (-2.9, 0, 1.5), (2.9, 0, 1.5)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], mat("2b3038", 0.9), r)
    for x, k in zip((-1.6, 0.0, 1.6), lit):
        if x == 0:
            box((0.0, -2.02, 1.05), (0.95, 0.06, 2.1), mat("5a3a28", 0.6), 0.02, r)
            continue
        box((x, -2.02, 1.6), (1.16, 0.06, 1.26), mat("d8dbd8", 0.6), 0.02, r)
        box((x, -2.05, 1.6), (0.98, 0.03, 1.08), mat("ffcf86", 0.4, light=2.6) if k else mat("1b2430", 0.2), 0, r)
        box((x, -2.07, 1.6), (0.04, 0.03, 1.08), mat("d8dbd8", 0.6), 0, r)
    return r


def tree(p, s=1.0, seed=1):
    r = obj(None, p)
    rod((0, 0, 0), (0, 0, 1.6 * s), 0.11 * s, mat("33281f", 0.9), r)
    rng = random.Random(seed)
    for k in range(7):
        a = rng.uniform(0, 6.3)
        q = 0.55 * s * (k > 0)
        ball((q * cos(a), q * sin(a), (2.0 + rng.uniform(0, 1.0)) * s), (1.35 * s,) * 3, mat(("1f3a2a", "26452f")[k % 2], 0.95, grain=9), r)
    return r


def pole(p, tilt=0.0, transformer=True):
    r = obj(None, p)
    wood = mat("6a4c34", 0.9, grain=14)
    top = obj(None, (0, 0, 0), r)
    rod((0, 0, 0), (0, 0, 7.4), 0.13, wood, top)
    box((0, 0, 6.85), (2.2, 0.12, 0.14), wood, 0.01, top)
    box((0, 0, 6.2), (1.5, 0.1, 0.12), wood, 0.01, top)
    pins = []
    for x in (-0.98, -0.45, 0.45, 0.98):
        cyl((x, 0, 6.98), 0.05, 0.13, mat("cfe4e8", 0.2), top)
        cyl((x, 0, 7.02), 0.07, 0.03, mat("cfe4e8", 0.2), top)
        pins.append((x, 0, 7.07))
    if transformer:
        cyl((0.3, -0.12, 5.6), 0.21, 0.62, mat("9aa4aa", 0.4), top)
        cyl((0.3, -0.12, 5.93), 0.225, 0.05, mat("848e94", 0.4), top)
    return r, top, pins


def street(houses=True, wet=0.12, spin=0.0, lot=False):
    """Road along Y, kerbs either side. Car stands at the origin."""
    road = mat("2b2f36", wet + (0.26 if lot else 0.1), grain=26)
    box((0, 0, -0.05), (90, 90, 0.1), mat("23372a", 0.95, grain=6))
    box((-0.7, 0, -0.03), (7.6, 90, 0.08), road)
    if lot:  # open asphalt on the driver's side
        box((14.6, 0, -0.03), (23, 90, 0.08), road)
    for x in (-4.6,) if lot else (-4.6, 3.2):
        box((x, 0, 0.03), (0.2, 90, 0.14), mat("8d9296", 0.7), 0.02)
        s = 1 if x > 0 else -1
        box((x + s * 0.95, 0, 0.02), (1.7, 90, 0.11), mat("6f757a", 0.75, grain=20))
    for k in range(-9, 10):
        box((-1.9, k * 3.2, 0.012), (0.13, 1.5, 0.004), mat("c9a83a", 0.5, light=0.08))
    if houses:
        for k, (x, y, h, yaw, lit) in enumerate(((9.5, 4, "7f97a5", -pi / 2, (1, 0, 0)), (9.5, -6, "b08d6a", -pi / 2, (0, 0, 1)), (-11, 6, "9a7f8c", pi / 2, (1, 0, 1)), (-11, -4, "7d9280", pi / 2, (0, 0, 1)), (1.0, 19, "8d8a7c", 0, (1, 0, 1)), (-7.5, 20, "a5806f", 0, (0, 0, 1)))):
            if not (lot and x > 5):
                house((x, y, 0), h, yaw, lit)
        for k, (x, y, s) in enumerate(((5.6, 7.5, 1.2), (-6.6, 1.0, 1.1), (6.2, -1.2, 1.0), (-6.4, 11, 1.4), (4.6, 14, 1.3))):
            if not (lot and x > 0):
                tree((x, y, 0), s, k + 2)
        if lot:
            for k, (x, h) in enumerate(((8.5, "9a7f8c"), (16, "7d9280"), (23.5, "8d8a7c"))):
                house((x, 20, 0), h, 0, (k % 2, 0, 1))
                tree((x + 4, 18, 0), 1.3, k + 9)


class Rain:
    def __init__(self, n=520, size=(7, 7, 5), centre=(0, 0), seed=4, a=0.34, slant=0.16):
        rng = np.random.default_rng(seed)
        self.p = rng.random((n, 3)).astype("f") * np.array(size, "f")
        self.size, self.slant = size, slant
        self.c = centre
        self.o = mesh((0, 0, 0), [(0, 0, 0)] * (3 * n), [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(n)], clear("bcd3ee", a, 0.3, 0.8))
        self.o.visible_shadow = False
        self.k = rng.uniform(0.8, 1.2, n).astype("f")

    def go(self, t, at=None):
        q = self.p.copy()
        q[:, 2] = (q[:, 2] - t * 11 * self.k) % self.size[2]
        c = at or self.c
        q[:, 0] += c[0] - self.size[0] / 2 + self.slant * q[:, 2]
        q[:, 1] += c[1] - self.size[1] / 2
        eye = np.array(bpy.context.scene.camera.location, "f")
        d = q - eye
        side = np.stack([-d[:, 1], d[:, 0], d[:, 0] * 0], 1)
        far = np.linalg.norm(d, axis=1, keepdims=True)
        side = side / np.maximum(1e-3, np.linalg.norm(side, axis=1, keepdims=True)) * (0.0011 * np.clip(far, 0.8, 6))
        top = q + np.array((self.slant * 0.34, 0, 0.34), "f")
        v = np.stack([q - side, q + side, top], 1)
        v[far[:, 0] < 0.7] = 0  # never right on the lens
        self.o.data.vertices.foreach_set("co", v.astype("f").ravel())
        self.o.data.update()


class Arc:
    """Jagged discharge redrawn every 1/12 s."""

    def __init__(self, n=4, r=0.007, h="cfeaff", k=16.0, seg=9):
        self.items = []
        self.seg = seg
        for i in range(n):
            c = bpy.data.curves.new("arc", "CURVE")
            c.dimensions = "3D"
            c.bevel_depth = r * (1 if i % 2 == 0 else 0.6)
            c.bevel_resolution = 1
            c.materials.append(hot(h, k))
            s = c.splines.new("POLY")
            s.points.add(seg - 1)
            o = obj(c)
            o.visible_shadow = False
            self.items.append((o, s))

    def go(self, t, links, jag=0.09, on=True):
        step = int(t * 12)
        for i, (o, s) in enumerate(self.items):
            rng = random.Random(step * 131 + i * 17)
            hide = not on or not links or rng.random() < 0.12
            o.hide_render = hide
            if hide:
                continue
            a, b = (V(p) for p in links[i % len(links)])
            L = (b - a).length
            for j, p in enumerate(s.points):
                q = j / (self.seg - 1)
                k = sin(pi * q) * jag * (0.5 + L)
                p.co = (*(a.lerp(b, q) + V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * k * 0.6), 1)
            o.data.update_tag()


class Sparks:
    def __init__(self, n=40, h="ffe2a0", seed=3, s=0.011):
        rng = random.Random(seed)
        m = hot(h, 14)
        self.items = [(ball((0, 0, 0), (1, 1, 1), m), V((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) + 0.5)), rng.random(), s * rng.uniform(0.6, 1.4)) for _ in range(n)]

    def go(self, t, p, on=True, reach=0.7, rate=1.7):
        for o, d, a, s in self.items:
            q = (t * rate + a) % 1.0
            o.hide_render = not on
            o.location = V(p) + V((d.x * reach * q, d.y * reach * q, d.z * reach * 1.4 * q - 2.6 * q * q * reach))
            if o.location.z < 0.02:
                o.location.z = 0.02
            k = s * (1 - q * 0.7)
            o.scale = (k, k, k)


# ---------------------------------------------------------------- car


class Car:
    """Boxy SUV. Nose toward -Y, driver on the +X side, hinged driver's door."""

    def __init__(self, paint="b5332a", par=None, see=0.14, interior=True, ghost=False):
        r = self.root = obj(None, (0, 0, 0), par)
        body_ = mat(paint, 0.2) if not ghost else clear(paint, 0.32, 0.2, 0.1)
        self.paint = body_
        dark, trim = mat("171b20", 0.55), mat("22272e", 0.5)
        chrome_ = mat("c8d0d4", 0.2, 0.7)
        # Lower body.
        box((0, -1.62, 0.76), (1.8, 1.36, 0.62), body_, 0.13, r)
        h = box((0, -1.55, 1.08), (1.62, 1.22, 0.1), body_, 0.045, r)
        h.rotation_euler.x = rad(3)
        box((-0.875, 0.65, 0.76), (0.1, 3.2, 0.68), body_, 0.04, r)  # far side
        box((0.875, 1.27, 0.76), (0.1, 1.98, 0.68), body_, 0.04, r)  # behind the driver's door
        box((0, 2.24, 0.78), (1.84, 0.14, 0.72), body_, 0.06, r)
        box((0, 0.62, 0.34), (1.66, 3.2, 0.09), trim, 0.01, r)
        for i in (-1, 1):
            box((i * 0.9, 0.62, 0.36), (0.1, 3.2, 0.085), trim, 0.02, r)  # sill
        # Greenhouse.
        box((0, 0.88, 1.87), (1.6, 2.72, 0.085), body_, 0.04, r)
        for i in (-1, 1):
            rod((i * 0.84, -0.98, 1.08), (i * 0.75, -0.44, 1.86), 0.038, body_, r)
            for y0, y1, w in ((0.32, 0.36, 0.09), (1.3, 1.28, 0.09), (2.2, 2.12, 0.12)):
                q = box((i * 0.815, (y0 + y1) / 2, 1.47), (0.05, w, 0.8), body_ if w > 0.1 else dark, 0.012, r)
                q.rotation_euler.y = rad(-i * 6.5)
        g = clear("a8c4d2", see, 0.03)
        self.glass = [
            mesh((0, 0, 0), [(-0.83, -0.98, 1.1), (0.83, -0.98, 1.1), (0.74, -0.44, 1.84), (-0.74, -0.44, 1.84)], [(0, 1, 2, 3)], g, r),
            mesh((0, 0, 0), [(-0.84, -0.88, 1.1), (-0.84, 2.16, 1.1), (-0.76, 2.12, 1.83), (-0.76, -0.4, 1.83)], [(0, 1, 2, 3)], g, r),
            mesh((0, 0, 0), [(0.84, 0.36, 1.1), (0.84, 2.16, 1.1), (0.76, 2.12, 1.83), (0.76, 0.38, 1.83)], [(0, 1, 2, 3)], g, r),
            mesh((0, 0, 0), [(-0.8, 2.26, 1.12), (0.8, 2.26, 1.12), (0.72, 2.18, 1.83), (-0.72, 2.18, 1.83)], [(0, 1, 2, 3)], g, r),
        ]
        # Face.
        box((0, -2.31, 0.8), (1.02, 0.06, 0.3), dark, 0.03, r)
        for k in range(4):
            box((0, -2.345, 0.7 + 0.066 * k), (0.96, 0.012, 0.016), chrome_, 0.003, r)
        box((0, -2.3, 0.5), (1.86, 0.18, 0.17), trim, 0.05, r)
        box((0, -2.4, 0.5), (0.36, 0.012, 0.13), mat("e8e6da", 0.5), 0.008, r)
        self.lights = []
        for i in (-1, 1):
            box((i * 0.71, -2.3, 0.83), (0.3, 0.06, 0.2), trim, 0.04, r)
            box((i * 0.71, -2.325, 0.83), (0.25, 0.04, 0.15), mat("fff2cf", 0.3, light=5), 0.03, r)
            box((i * 0.78, 2.32, 0.92), (0.16, 0.03, 0.3), mat("d8261a", 0.3, light=1.4), 0.015, r)
            for y in (-1.5, 1.42):
                a = cyl((i * 0.9, y, 0.42), 0.47, 0.05, dark, r)
                a.rotation_euler.y = pi / 2
                for q, (rad_, w, c) in enumerate(((0.385, 0.23, mat("14161a", 0.85)), (0.235, 0.245, mat("a5adb2", 0.3, 0.6)), (0.07, 0.262, mat("5d666c", 0.4, 0.5)))):
                    o = cyl((i * 0.85, y, 0.385), rad_, w, c, r)
                    o.rotation_euler.y = pi / 2
                    if q == 0:
                        self.tyres = getattr(self, "tyres", []) + [o]
                for k in range(5):
                    a_ = k * 2 * pi / 5
                    o = box((i * 0.966, y + 0.13 * sin(a_), 0.385 + 0.13 * cos(a_)), (0.02, 0.05, 0.17), mat("5d666c", 0.4, 0.5), 0.008, r)
                    o.rotation_euler.x = -a_
        # Driver's door, hinged at its front edge.
        d = self.door = obj(None, (0.875, -0.9, 0), r)
        box((0, 0.575, 0.76), (0.085, 1.14, 0.68), body_, 0.035, d)
        box((-0.045, 0.575, 0.78), (0.03, 1.04, 0.56), mat("3a3f47", 0.8), 0.015, d)
        box((-0.07, 0.6, 0.86), (0.05, 0.5, 0.05), mat("2a2e35", 0.7), 0.015, d)
        box((0.048, 0.98, 0.92), (0.02, 0.17, 0.035), chrome_, 0.008, d)
        for a, b in (((-0.01, 0.02, 1.09), (-0.1, 0.5, 1.8)), ((-0.1, 0.5, 1.8), (-0.1, 1.18, 1.8)), ((-0.1, 1.18, 1.8), (-0.02, 1.14, 1.09))):
            rod(a, b, 0.022, dark, d)
            ball(b, (0.044,) * 3, dark, d)
        mesh((0, 0, 0), [(-0.01, 0.04, 1.1), (-0.02, 1.13, 1.1), (-0.1, 1.17, 1.79), (-0.1, 0.5, 1.79)], [(0, 1, 2, 3)], g, d)
        box((0.11, 0.1, 1.16), (0.18, 0.08, 0.14), body_, 0.03, d)
        if interior:
            seat_ = mat("4a4238", 0.75, grain=40)
            for x in (0.4, -0.4):
                box((x, 0.2, 0.62), (0.5, 0.52, 0.17), seat_, 0.06, r)
                b = box((x, 0.5, 1.0), (0.48, 0.14, 0.72), seat_, 0.06, r)
                b.rotation_euler.x = rad(-10)
                b = box((x, 0.6, 1.45), (0.28, 0.1, 0.18), seat_, 0.045, r)
            box((0, 1.4, 0.62), (1.4, 0.5, 0.17), seat_, 0.06, r)
            box((0, 1.7, 1.0), (1.4, 0.14, 0.7), seat_, 0.06, r)
            box((0, -0.82, 0.95), (1.6, 0.36, 0.26), mat("2a2e35", 0.7), 0.07, r)
            box((0.4, -0.65, 1.06), (0.36, 0.05, 0.1), mat("9fd8ff", 0.4, light=0.8), 0.02, r)
            w = self.wheel = obj(None, (0.4, -0.52, 1.0), r)
            w.rotation_euler.x = rad(62)
            p = pipe([(0.185 * cos(a), 0.185 * sin(a), 0) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.017, mat("15181c", 0.6), w)
            p.data.splines[0].use_cyclic_u = True
            for a in (0, pi, -pi / 2):
                rod((0, 0, 0), (0.18 * cos(a), 0.18 * sin(a), 0), 0.014, mat("15181c", 0.6), w)
            cyl((0, 0, 0), 0.055, 0.03, mat("22272e", 0.5), w)
            rod((0.4, -0.54, 0.98), (0.4, -0.75, 0.88), 0.03, mat("15181c", 0.6), r)
        if ghost:
            pass

    def open(self, k):
        self.door.rotation_euler.z = rad(-72 * k)

    def rim(self, u=0.8):
        """A point on the open door's top frame, in the world."""
        update()
        return self.door.matrix_world @ V((-0.1, mix(0.5, 1.18, u), 1.82))


def in_seat(r, x=0.4, lean=2, fwd=0.44):
    sit(r, (x, 0.14, 0.37), 0, 0.31, lean, 0.13, fwd)


def wire_on_hood(car=None, start=(3.0, -5.5, 6.9), end=(-1.75, -2.5, 0.03), tip=True):
    """Fallen line: pole top, sag, over the hood, down the far wing, loose end on the road."""
    s = V(start)
    pts = [s, s.lerp(V((1.0, -1.75, 1.2)), 0.45) + V((0, 0, -1.35)), V((1.02, -1.72, 1.13)), V((0.5, -1.62, 1.152)), V((0.0, -1.55, 1.158)), V((-0.5, -1.6, 1.15)), V((-0.96, -1.7, 1.02)), V((-1.12, -1.85, 0.4)), V((-1.25, -2.05, 0.04)), V(end)]
    p = pipe([tuple(q) for q in pts], 0.019, mat("101215", 0.5))
    p.data.resolution_u = 10
    p.data.bevel_resolution = 3
    if tip:
        for k in range(4):
            a = k * 1.6
            rod(end, V(end) + V((-0.1, 0.03 * cos(a), 0.025 + 0.03 * sin(a))), 0.004, mat("c98a4a", 0.3, 0.8))
    return p, V(end)


def suit_up(r):
    tuck_boots(r)
    return r


def driver():
    """He waits, then doesn't: green rain jacket."""
    r = cast("npc_a")
    dye(r, ["Outerwear"], "3f8f6a")
    dye(r, ["Slacks"], "4a4f58")
    dye(r, ["Complexion"], "c98a63", 7)
    dye(r, ["Hair roots", "Brows"], "2a1b12")
    dye_hair(r, "33221a")
    tuck_boots(r)
    return r, squint(r)


def neighbour():
    r = cast("npc_b")
    dye(r, ["Outerwear"], "e0b030")
    dye(r, ["Slacks"], "3b4a63")
    tuck_boots(r)
    return r, squint(r)
