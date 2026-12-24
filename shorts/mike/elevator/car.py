"""Elevator car, shaft and machinery. Car floor z=0, doors face -Y, metres.

Inside a car the button panel is on the -X wall next to the doors (a passenger's right hand
when he faces the doors). Walls are grouped, so a shot can lift one out for the lens.
"""

from script import *
from stage import *
from set_bus import chrome, led, pipe, rubber

HW, HD, H = 1.08, 1.08, 2.46
DOOR = 0.62
FLOOR = 3.4
teal = "285a6b"
amber = "ffb45e"


def steel(h="8fa3ad", r=0.31):
    return mat(h, r, 0.72)


class Car:
    def __init__(self, hide=(), at=(0, 0, 0), detail=True):
        self.root = obj(None, at)
        self.g = {k: obj(None, par=self.root) for k in "floor ceil left right back front shell".split()}
        self.lights = []
        self.build(detail)
        for k in hide:
            for o in self.g[k].children_recursive:
                o.hide_render = True

    def wall(self, g, x0, x1, place):
        """Panels along one wall. place(u, z, depth) maps to car space."""
        n = 4
        for i in range(n):
            a = mix(x0, x1, (i + 0.5) / n)
            w = abs(x1 - x0) / n - 0.018
            for z, h, m in (
                (1.62, 1.44, mat(teal, 0.36, 0.25)),
                (0.5, 0.72, mat("9a5a37", 0.42, grain=19)),
            ):
                p, d = place(a, z, 0.0, w, h, 0.036)
                box(p, d, m, 0.01, g)
        for z, h in ((0.9, 0.05), (0.075, 0.15), (2.37, 0.075)):
            p, d = place((x0 + x1) / 2, z, 0.01, abs(x1 - x0), h, 0.05)
            box(p, d, steel(), 0.006, g)
        p, d = place((x0 + x1) / 2, 1.2, -0.04, abs(x1 - x0) + 0.08, 2.5, 0.04)
        box(p, d, "1a2a34", 0, g)

    def build(self, detail):
        g = self.g
        stone = mat("6f6a66", 0.27, 0.1, grain=8)
        box((0, 0, -0.03), (2 * HW + 0.1, 2 * HD + 0.1, 0.06), "2a333b", 0, g["floor"])
        for i in range(4):
            for j in range(4):
                box(
                    ((i - 1.5) * 0.54, (j - 1.5) * 0.54, 0.0), (0.532, 0.532, 0.012),
                    stone if (i + j) % 2 else mat("8c857d", 0.25, 0.1, grain=8), 0.002, g["floor"],
                )
        box((0, -HD - 0.03, 0.0), (1.3, 0.1, 0.02), steel("c1a36a"), 0.003, g["floor"])

        def side(sign):
            return lambda u, z, dep, w, h, d: ((sign * (HW - dep), u, z), (d, w, h))

        self.wall(g["left"], -HD, HD, side(-1))
        self.wall(g["right"], -HD, HD, side(1))
        self.wall(g["back"], -HW, HW, lambda u, z, dep, w, h, d: ((u, HD - dep, z), (w, d, h)))
        # Handrail with brackets.
        for k, a, b in (
            ("back", (-0.86, HD - 0.1, 0.98), (0.86, HD - 0.1, 0.98)),
            ("right", (HW - 0.1, -0.8, 0.98), (HW - 0.1, 0.8, 0.98)),
            ("left", (-HW + 0.1, 0.08, 0.98), (-HW + 0.1, 0.86, 0.98)),
        ):
            rod(a, b, 0.021, chrome(), g[k])
            for u in (0.08, 0.5, 0.92):
                p = V(a).lerp(V(b), u)
                q = p + (V((0, 0.1, 0)) if k == "back" else V((0.1 if k == "right" else -0.1, 0, 0)))
                rod(p, q, 0.012, chrome(), g[k])
        # Ceiling: dark coffer, four luminous panels.
        box((0, 0, H + 0.03), (2 * HW + 0.1, 2 * HD + 0.1, 0.06), "24343d", 0, g["ceil"])
        self.glow = mat("fff0d2", light=5.1)
        for i in (-1, 1):
            for j in (-1, 1):
                box((i * 0.5, j * 0.5, H - 0.012), (0.8, 0.8, 0.03), steel(), 0.008, g["ceil"])
                box((i * 0.5, j * 0.5, H - 0.03), (0.7, 0.7, 0.012), self.glow, 0.004, g["ceil"])
        # Front: returns, header, two sliding leaves.
        for i in (-1, 1):
            w = HW - DOOR
            box((i * (DOOR + w / 2), -HD, 1.05), (w, 0.06, 2.1), steel("7e929c"), 0.008, g["front"])
        box((0, -HD, 2.28), (2 * HW, 0.06, 0.36), steel("7e929c"), 0.008, g["front"])
        self.doors = []
        for i in (-1, 1):
            d = obj(None, (i * DOOR / 2, -HD - 0.035, 1.05), g["front"])
            box((0, 0, 0), (DOOR - 0.006, 0.034, 2.1), steel("a9b7bd", 0.35), 0.005, d)
            box((0, 0.018, 0), (DOOR - 0.11, 0.008, 1.94), steel("8fa0a8", 0.4), 0.004, d)
            box((-i * (DOOR / 2 - 0.012), 0.004, 0), (0.02, 0.04, 2.08), rubber, 0.004, d)
            self.doors.append(d)
        self.panel(g["left"])

    def panel(self, par):
        o = self.cop = obj(None, (-HW + 0.045, -0.62, 1.3), par)
        o.rotation_euler.z = pi / 2  # local -Y faces the passenger, local X runs along the wall
        box((0, 0, 0), (0.36, 0.03, 1.3), steel("bfc8cb", 0.3), 0.012, o)
        box((0, -0.017, 0.53), (0.25, 0.008, 0.15), "0c1116", 0.006, o)
        self.digits = label("12", (0, -0.024, 0.53), 0.11, led("ff8a33", 4.5), o)
        self.buttons = []
        for k in range(12):
            x, z = (k % 3 - 1) * 0.095, 0.36 - (k // 3) * 0.095
            b = obj(None, (x, -0.02, z), o)
            q = cyl((0, 0, 0), 0.036, 0.016, steel("dfe6e8", 0.25), b)
            q.rotation_euler.x = pi / 2
            q = cyl((0, -0.006, 0), 0.029, 0.014, led("ffe6a8", 0.9), b)
            q.rotation_euler.x = pi / 2
            label(str(12 - k), (0, -0.0145, 0), 0.026, "26323a", b)
            self.buttons.append(b)
        self.alarm = obj(None, (-0.075, -0.02, -0.12), o)
        for r, dy, m in ((0.055, 0, steel("dfe6e8", 0.25)), (0.045, -0.01, led("e8291c", 1.5))):
            q = cyl((0, dy, 0), r, 0.02, m, self.alarm)
            q.rotation_euler.x = pi / 2
        label("ALARM", (0, -0.0215, 0), 0.021, led("ffffff", 1.5), self.alarm)
        q = cyl((0.085, -0.02, -0.12), 0.04, 0.02, steel("dfe6e8", 0.25), o)
        q.rotation_euler.x = pi / 2
        label("CALL", (0.085, -0.032, -0.12), 0.02, "26323a", o)
        # Emergency phone in an open pocket.
        box((0, -0.017, -0.41), (0.29, 0.01, 0.37), "9b241c", 0.012, o)
        label("EMERGENCY PHONE", (0, -0.0235, -0.255), 0.025, "ffffff", o)
        box((0, -0.026, -0.42), (0.13, 0.02, 0.25), "14191d", 0.02, o)
        self.handset = obj(None, (0, -0.056, -0.42), o)
        handset(self.handset)

    def open(self, u):
        for i, d in zip((-1, 1), self.doors):
            d.location.x = i * (DOOR / 2 + u * (DOOR - 0.05))

    def light(self, warm=62, cool=26, red=0):
        """Ceiling glow plus a lens-side fill. red adds the emergency beacon."""
        p = self.root
        self.lights = [
            (lamp((0.45, 0.35, 2.3), warm, "ffd7a0", 0.9, (-0.1, -0.1, 0.8), p), warm),
            (lamp((-0.55, -0.45, 2.3), warm * 0.72, "ffdcae", 0.8, (0.1, 0.1, 0.8), p), warm * 0.72),
        ]
        self.fill = lamp((0.9, -2.4, 1.9), cool, "a5d4ff", 1.9, (0, 0, 1.2), p)
        self.rim = lamp((-0.7, 0.92, 1.9), cool * 0.8, "8fd6ff", 0.7, (0, -0.2, 1.3), p)
        self.red = lamp((0.62, 0.7, 2.25), red, "ff3c22", 0.4, (0, -0.1, 1.0), p)
        self.redpower = red

    def flicker(self, k, red=0.0):
        """k scales the house lights. red sets the beacon from 0 to 1."""
        for o, e in self.lights:
            o.data.energy = e * k
        self.red.data.energy = self.redpower * red
        self.glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5.1 * k


def handset(par):
    m = mat("e04a32", 0.32)
    pipe([(0, 0, -0.1), (0, -0.034, -0.05), (0, -0.034, 0.05), (0, 0, 0.1)], 0.017, m, par)
    for i in (-1, 1):
        ball((0, 0.004, i * 0.105), (0.052, 0.046, 0.052), m, par)


def beat(t):
    """Emergency beacon, about three pulses a second."""
    return 0.45 + 0.55 * max(0, sin(t * 10.5))


def failing(t):
    """House lights cutting in and out while the car falls."""
    return 0.14 if sin(t * 23) + sin(t * 37.0) > 0.55 else 0.44


def papers(n=9, seed=4):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        o = box((0, 0, 0), (0.148, 0.21, 0.0012), "e8e2d4")
        out.append((o, [rng.uniform(-1, 1) for _ in range(6)]))

    def move(t, u, centre=(0, 0.25, 1.3), size=(0.85, 0.5, 0.9)):
        for o, r in out:
            o.location = [
                c + s * a + 0.07 * sin(t * (1.6 + b) + 5 * a)
                for c, s, a, b in zip(centre, size, r[:3], r[3:])
            ]
            o.location.z += 0.22 * u
            o.rotation_euler = (r[3] * 3 + t * (1.1 + r[0]), r[4] * 3 + t * r[1], r[5] * 3 + 0.8 * t)

    move.items = [o for o, _ in out]
    return move


def shaft(levels=range(-4, 6), cars=True, cut="left"):
    """Side cutaway. The lens is on -X; landings are on -Y, which is screen right."""
    root = obj()
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.022, 0.034, 1)
    wall = mat("4a5d69", 0.8, grain=5)
    rail = steel("a7b4ba", 0.3)
    z0, z1 = FLOOR * min(levels) - 1, FLOOR * (max(levels) + 1)
    mid, tall = (z0 + z1) / 2, z1 - z0
    box((0.4, 1.47, mid), (3.4, 0.2, tall), wall, 0, root)
    box((1.55, 0, mid), (0.2, 3.1, tall), wall, 0, root)
    for y in (-0.34, 0.34):
        rod((1.36, y, z0), (1.36, y, z1), 0.05, rail, root)
    for k in levels:
        z = k * FLOOR
        for dz in (0.7, 2.4):
            box((1.42, 0, z + dz), (0.1, 1.2, 0.12), rail, 0.01, root)
            box((0.4, 1.36, z + dz), (2.4, 0.05, 0.14), "4b5a63", 0.01, root)
        # Slab and lintel leave a 2.15 m opening at the landing edge y = -1.24.
        box((0.4, -4.24, z - 0.2), (3.4, 6, 0.4), mat("6c5c50", 0.7, grain=6), 0.01, root)
        box((0.4, -1.31, z + 2.58), (3.4, 0.14, 0.86), mat("55636b", 0.7, grain=6), 0, root)
        box((0.4, -4.3, z + 2.9), (3.4, 5.9, 0.2), "3a474e", 0, root)
        box((1.6, -4.3, z + 1.5), (0.1, 5.9, 3), mat("b98757", 0.7, grain=4), 0, root)
        box((1.53, -4.3, z + 0.5), (0.06, 5.9, 0.08), "f0c58b", 0, root)
        box((1.54, -2.55, z + 1.02), (0.05, 0.95, 2.04), "3f6673", 0.02, root)
        box((1.5, -1.62, z + 1.72), (0.03, 0.42, 0.3), "173843", 0.01, root)
        o = label(str(k + 8), (1.47, -1.62, z + 1.72), 0.24, led("ffca7a", 2.4), root)
        o.rotation_euler = (pi / 2, 0, -pi / 2)
        box((0.6, -2.7, z + 2.78), (0.5, 1.7, 0.05), led("ffd8a0", 4.5), 0.01, root)
        box((0.35, -1.27, z + 0.004), (1.5, 0.12, 0.02), steel("c1a36a"), 0.003, root)
    return root


def landing_lamps(ks, power=95):
    for k in ks:
        z = k * FLOOR
        lamp((0.2, -2.5, z + 2.6), power, "ffce90", 1.0, (0.4, -1.8, z + 0.4))


def outside_car(car):
    """Frame, roof gear and ropes on the hidden sides of a car seen in the shaft."""
    g = car.g["shell"]
    s = steel("6d7f89", 0.4)
    for z in (-0.2, H + 0.16):
        box((0, 0, z), (2.2, 2.2, 0.16), "31434e", 0.02, g)
        box((0, 0, z), (2.3, 0.34, 0.24), s, 0.02, g)
    box((1.16, 0, 1.2), (0.1, 0.34, 2.9), s, 0.01, g)
    box((0, 0, H + 0.36), (0.96, 0.42, 0.2), "d8912f", 0.03, g)
    for i in range(6):
        cyl(((i - 2.5) * 0.14, 0, H + 0.52), 0.036, 0.14, steel("8a9ba5"), g)
    ropes = []
    for i in range(6):
        ropes.append(rod(((i - 2.5) * 0.14, 0, H + 0.5), ((i - 2.5) * 0.14, 0, H + 16), 0.013, steel("ccd5d8", 0.3), g))
    return ropes


def sparks(n=46, m=None):
    """Short glowing streaks, re-thrown on every frame."""
    m = m or led("ffb347", 13)
    a = [rod((0, 0, 0), (0, 0, 0.1), 0.004, m) for _ in range(n)]

    def throw(t, origins, power=1.0, up=1.0, spread=0.5):
        rng = random.Random(round(t * 240))
        for k, o in enumerate(a):
            p = V(origins[k % len(origins)])
            v = V((rng.gauss(0, spread), rng.gauss(0, spread), up * rng.uniform(0.2, 1.5)))
            age = rng.uniform(0.02, 0.32)
            o.location = p + v * age * 1.9 + V((0, 0, -2.5 * age * age))
            v.z -= 3 * age
            o.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
            o.scale = (1, 1, 0.3 + 1.1 * v.length)
            o.hide_render = rng.random() > power
            
    return throw
