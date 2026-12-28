"""Back yard, pool, hollow tree, mower, a swarm that is one mesh, and a close-up bee for BEE-008."""

from road import *

POOL = (-6.4, -2.6, -0.4, 6.4)  # x0 x1 y0 y1
WATER = -0.10
HIVE = V((1.75, 1.25, 1.42))  # mouth of the hollow
GRASS = "6f9a3c"


# ---------------------------------------------------------------- bees


class Swarm:
    """Hundreds of small bees in a single mesh. Each follows the leader path a little late."""

    def __init__(self, n=500, size=0.036, seed=3, light=0.12):
        rng = np.random.default_rng(seed)
        self.n = n
        r1, r2 = 0.19, 0.18
        v = [(0.5, 0, 0)]
        for x, r in ((0.16, r1), (-0.2, r2)):
            v += [(x, r * cos(a), r * sin(a)) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)]
        v += [(-0.56, 0, -0.03)]
        w = len(v)
        for i in (-1, 1):
            v += [(0.12, i * 0.05, 0.17), (0.2, i * 0.5, 0.42), (-0.22, i * 0.46, 0.36), (-0.12, i * 0.05, 0.17)]
        self.v = np.array(v, "f")
        self.wing = np.array([w + 1, w + 2, w + 5, w + 6])
        f = [(0, 1 + k, 1 + (k + 1) % 4) for k in range(4)] + [(1 + k, 5 + k, 5 + (k + 1) % 4, 1 + (k + 1) % 4) for k in range(4)] + [(9, 5 + (k + 1) % 4, 5 + k) for k in range(4)]
        f += [(w, w + 1, w + 2, w + 3), (w + 4, w + 5, w + 6, w + 7)]
        kind = [0] * 4 + [1] * 4 + [0] * 4 + [2] * 2
        m = len(v)
        faces = [tuple(a + k * m for a in q) for k in range(n) for q in f]
        self.o = mesh((0, 0, 0), [(0, 0, 0)] * (n * m), faces, mat("20150c", 0.5))
        self.o.data.materials.append(mat("f7a90f", 0.45, light=light * 3))
        self.o.data.materials.append(mat("eef4f7", 0.4, light=light * 2))
        self.o.data.polygons.foreach_set("material_index", np.array(kind * n, "i"))
        self.s = (size * rng.uniform(0.8, 1.25, n)).astype("f")
        self.a = rng.uniform(0, 2 * pi, (n, 3, 3)).astype("f")
        self.w = rng.uniform(1.2, 4.2, (n, 3, 3)).astype("f") * rng.choice([-1, 1], (n, 3, 3))
        self.g = np.clip(rng.normal(0, 0.62, (n, 3)), -1.5, 1.5).astype("f")
        self.lag = rng.random(n).astype("f") ** 1.4
        self.rank = rng.permutation(n) / n

    def at(self, t, path, spread, trail, floor):
        k = np.sin(self.a + self.w * t)
        c = np.asarray(path(t - self.lag * trail), "f")
        if c.ndim == 1:
            c = np.broadcast_to(c, (self.n, 3))
        p = c + np.array(spread, "f") * (self.g + 0.42 * k[:, :, 0] + 0.26 * k[:, :, 1] + 0.12 * np.sin(self.a[:, :, 2] + self.w[:, :, 2] * 4 * t))
        p[:, 2] = np.where(p[:, 2] < floor, 2 * floor - p[:, 2], p[:, 2])
        return p

    def go(self, t, path, spread=(0.5, 0.5, 0.5), trail=0.0, share=1.0, floor=0.05, avoid=None):
        """path: point or function of an array of times. avoid: (centre, radius) kept clear."""
        f = path if callable(path) else (lambda q, p=np.array(path, "f"): np.broadcast_to(p, (len(q), 3)))
        a, b = self.at(t, f, spread, trail, floor), self.at(t + 0.03, f, spread, trail, floor)
        h = b - a
        h /= np.maximum(1e-5, np.linalg.norm(h, axis=1, keepdims=True))
        h[:, 2] *= 0.6
        h /= np.maximum(1e-5, np.linalg.norm(h, axis=1, keepdims=True))
        l = np.cross(np.array((0, 0, 1), "f"), h)
        l /= np.maximum(1e-5, np.linalg.norm(l, axis=1, keepdims=True))
        u = np.cross(h, l)
        if avoid:
            for c, r in avoid if isinstance(avoid, list) else [avoid]:
                d = a - np.array(c, "f")
                q = np.maximum(1e-4, np.linalg.norm(d, axis=1, keepdims=True))
                a = np.where(q < r, np.array(c, "f") + d / q * (r + 0.3 * (r - q) * 0.2), a)
        s = self.s * (self.rank < share)
        eye = np.array(bpy.context.scene.camera.location, "f")
        s = s * np.clip((np.linalg.norm(a - eye, axis=1) - 0.35) / 0.35, 0, 1)
        v = np.broadcast_to(self.v, (self.n, *self.v.shape)).copy()
        v[:, self.wing, 2] += (0.42 * np.sin(t * 90 + self.a[:, 0, 0]))[:, None]
        P = a[:, None] + s[:, None, None] * (v[:, :, :1] * h[:, None] + v[:, :, 1:2] * l[:, None] + v[:, :, 2:] * u[:, None])
        self.o.data.vertices.foreach_set("co", P.astype("f").ravel())
        self.o.data.update()


class Bee:
    """One bee for the macro shots, about a unit long, nose toward +X."""

    def __init__(self, par=None, s=1.0, sting=True):
        r = self.root = obj(None, (0, 0, 0), par)
        r.scale = (s,) * 3
        fur, amber, dark = mat("c8862a", 0.95, grain=60), mat("f2a51a", 0.4), mat("22160d", 0.35)
        smooth_(ball((0.12, 0, 0.02), (0.32, 0.3, 0.29), fur, r))
        v = []
        for x, d, m in ((-0.06, 0.25, dark), (-0.13, 0.29, amber), (-0.21, 0.30, dark), (-0.29, 0.285, amber), (-0.37, 0.24, dark), (-0.44, 0.17, amber), (-0.49, 0.1, dark)):
            smooth_(ball((x, 0, -0.012 - 0.10 * (x + 0.06) ** 2), (0.15, d, d), m, r))
        h = self.head = obj(None, (0.3, 0, 0.0), r)
        smooth_(ball((0, 0, 0), (0.17, 0.23, 0.21), fur, h))
        for i in (-1, 1):
            smooth_(ball((0.03, i * 0.09, 0.02), (0.1, 0.075, 0.14), mat("15100c", 0.08), h))
            ball((0.075, i * 0.10, 0.055), (0.018, 0.02, 0.026), mat("ffffff", 0.2, light=1.2), h)
            pipe([(0.07, i * 0.03, 0.06), (0.13, i * 0.06, 0.13), (0.21, i * 0.09, 0.10)], 0.009, dark, h)
        self.wings = []
        for i in (-1, 1):
            w = obj(None, (0.1, i * 0.08, 0.14), r)
            for a, L, W_ in ((18, 0.52, 0.17), (38, 0.34, 0.12)):
                q = [(0, 0, 0)] + [(-L * (0.5 - 0.5 * cos(b)) * cos(rad(a)) + W_ * sin(b) * 0.4, i * (L * (0.5 - 0.5 * cos(b)) * sin(rad(a)) + W_ * sin(b)), 0.0) for b in np.linspace(0.3, pi * 1.0, 9)]
                o = mesh((0, 0, 0), q, [tuple(range(len(q)))], clear("eaf5fb", 0.4, 0.1, 0.25), w)
            self.wings.append((w, i))
        for i in (-1, 1):
            for x, a in ((0.2, 0.5), (0.1, 0.0), (0.0, -0.6)):
                pipe([(x, i * 0.1, -0.08), (x + 0.1 * a, i * 0.23, -0.10), (x + 0.2 * a, i * 0.26, -0.24)], 0.015, dark, r)
        if sting:
            o = rod((-0.5, 0, -0.03), (-0.62, 0, -0.05), 0.012, dark, r)

    def buzz(self, t, fold=False):
        for w, i in self.wings:
            w.rotation_euler = (i * (0.1 if fold else 0.45 + 0.6 * sin(t * 95)), 0, 0)


# ---------------------------------------------------------------- the yard


def yard(pool=True, tree_=True, near=(0, 0), k=1.0, door=False, spin=2.0, tall=True, house=True):
    day(spin, k)
    lawn = mat(GRASS, 0.95, grain=7)
    x0, x1, y0, y1 = POOL
    B = 0.75
    for a, b, c, d in ((-60, x0 - B, -60, 60), (x1 + B, 60, -60, 60), (x0 - B, x1 + B, -60, y0 - B), (x0 - B, x1 + B, y1 + B, 60)):
        box(((a + b) / 2, (c + d) / 2, -0.05), (b - a, d - c, 0.1), lawn)
    if pool:
        basin(x0, x1, y0, y1, B)
    else:
        box(((x0 + x1) / 2, (y0 + y1) / 2, -0.05), (x1 - x0 + 2 * B, y1 - y0 + 2 * B, 0.1), lawn)
    # Fence.
    plank, plank2 = mat("c99a66", 0.8, grain=12), mat("bd8c58", 0.8, grain=12)
    for x in np.arange(-10.5, 11, 0.24):
        for y in (15.5,):
            box((x, y, 0.9), (0.2, 0.04, 1.8), plank if int(x * 50) % 2 else plank2, 0.01)
    for y in np.arange(-14, 15.5, 0.24):
        for x in (-10.5, 10.5):
            box((x, y, 0.9), (0.04, 0.2, 1.8), plank if int(y * 50) % 2 else plank2, 0.01)
    for j, (x, y, s) in enumerate(((-13, 6, 1.8), (-12.5, 18, 2.0), (-4, 19, 1.9), (13, 2, 1.7), (13, 13, 2.1), (3, 20, 1.8), (-13, -6, 1.7))):
        oak((x, y, 0), s, j)
    home_ = back_door(door) if house else None
    if tree_:
        hollow()
    rng = np.random.default_rng(4)
    if tall:
        P = np.concatenate([rng.normal(0, 0.12, (26, 2)) + rng.uniform(-3.4, 3.4, 2) + near for _ in range(130)])
        out_ = (P[:, 0] < x0 - B) | (P[:, 0] > x1 + B) | (P[:, 1] < y0 - B) | (P[:, 1] > y1 + B)
        blades(P[out_], 0.075, 0.03, 0.006, mat("7fae45", 0.8, light=0.02), 4)
    return home_


def basin(x0, x1, y0, y1, B=0.75, water=True):
    stone, tile = mat("e4dccb", 0.75, grain=16), mat("58c3e0", 0.25, light=0.05)
    for a, b, c, d in ((x0 - B, x0, y0 - B, y1 + B), (x1, x1 + B, y0 - B, y1 + B), (x0, x1, y0 - B, y0), (x0, x1, y1, y1 + B)):
        box(((a + b) / 2, (c + d) / 2, -0.03), (b - a, d - c, 0.1), stone, 0.02)
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    box((cx, cy, -1.75), (w, h, 0.1), tile)
    for x in (x0 - 0.03, x1 + 0.03):
        box((x, cy, -0.9), (0.06, h, 1.75), tile)
    for y in (y0 - 0.03, y1 + 0.03):
        box((cx, y, -0.9), (w, 0.06, 1.75), tile)
    if water:
        m = clear("39b3d8", 0.62, 0.05, 0.08, 0.7, 3.2)
        o = box((cx, cy, WATER), (w, h, 0.01), m)
        o.visible_shadow = False


def back_door(open_=False):
    """House along the far side, with a glass door at x = 4.6 and a car in the drive beside it."""
    y = 11.2
    r = obj(None, (0, 0, 0))
    wall, trim = mat("e9dcc3", 0.8, grain=10), mat("ffffff", 0.6)
    box((2.0, y + 2.0, 1.6), (9.0, 4.0, 3.2), wall, 0.02, r)
    mesh((2.0, y + 2.0, 3.2), [(-5, -2.5, 0), (5, -2.5, 0), (5, 2.5, 0), (-5, 2.5, 0), (-5, 0, 1.7), (5, 0, 1.7)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], mat("8a4f3c", 0.9), r)
    for x in (-0.9, 1.7):
        box((x, y - 0.03, 1.75), (1.5, 0.08, 1.3), trim, 0.02, r)
        box((x, y - 0.08, 1.75), (1.32, 0.03, 1.12), mat("6f97ad", 0.15), 0, r)
        box((x, y - 0.1, 1.75), (0.05, 0.03, 1.12), trim, 0, r)
    box((4.6, y - 0.02, 1.12), (1.2, 0.08, 2.24), trim, 0.02, r)
    box((4.6, y - 0.05, 1.08), (1.0, 0.04, 2.1), mat("3a2f28", 0.9) if open_ else mat("2f7f8f", 0.4), 0, r)
    leaf = obj(None, (4.1, y - 0.1, 0), r)
    box((0.5, 0, 1.08), (1.0, 0.05, 2.1), mat("2f7f8f", 0.4), 0.01, leaf)
    box((0.5, -0.03, 1.5), (0.6, 0.02, 0.8), mat("9fd0e4", 0.15), 0.01, leaf)
    ball((0.9, -0.06, 1.05), (0.07, 0.07, 0.07), mat("e0b84a", 0.25, 0.7), leaf)
    leaf.rotation_euler.z = rad(-100) if open_ else 0
    box((4.6, y - 0.7, 0.06), (1.8, 1.2, 0.12), mat("d8cfbd", 0.8, grain=16), 0.02, r)
    return leaf


def hollow():
    """Old tree with a hole, comb inside."""
    bark = mat("7a5a3e", 0.95, grain=16)
    x, y = HIVE.x + 0.12, HIVE.y + 0.42
    n, v, f = 26, [], []
    rng = random.Random(2)
    zs = np.linspace(0, 3.6, 19)
    for j, z in enumerate(zs):
        R = 0.44 + 0.22 * math.exp(-z * 2.6) - 0.02 * z
        for k in range(n):
            a = 2 * pi * k / n
            q = R * (1 + 0.06 * sin(a * 5 + z * 1.4) + 0.04 * sin(a * 9 - z * 2))
            v.append((x + q * cos(a), y + q * sin(a), z))
        if j:
            f += [((j - 1) * n + k, (j - 1) * n + (k + 1) % n, j * n + (k + 1) % n, j * n + k) for k in range(n)]
    smooth_(mesh((0, 0, 0), v, f, bark))
    # The mouth faces -Y.
    c = V((x - 0.02, y - 0.40, HIVE.z))
    o = ball(c, (0.42, 0.18, 0.66), mat("1b100a", 0.95))
    o = pipe([c + V((0.23 * cos(a), -0.05 - 0.02 * abs(sin(a)), 0.36 * sin(a))) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.055, mat("8d6a4a", 0.95, grain=16))
    o.data.splines[0].use_cyclic_u = True
    wax = mat("f0b437", 0.4, light=0.25)
    for i, dx in enumerate((-0.1, 0.0, 0.1)):
        smooth_(ball(c + V((dx, -0.05, 0.06 - 0.03 * abs(i - 1))), (0.055, 0.12, 0.42), wax))
    for k in range(9):
        a = rng.uniform(0, 6.3)
        q = 1.0 * (k > 0)
        ball((x + q * cos(a), y + q * sin(a), 3.6 + rng.uniform(0, 1.2)), (1.9,) * 3, mat(("4d7a35", "5f8c3c", "3f6a31")[k % 3], 0.95, grain=9))
    # Bush that hides it from the mower.
    for k in range(7):
        ball((x - 0.9 + 0.25 * k + rng.uniform(-0.1, 0.1), y - 0.5 + rng.uniform(-0.15, 0.1), 0.28), (0.55, 0.5, 0.6), mat(("5a8a38", "4a7830")[k % 2], 0.95, grain=9))


def mower(par=None):
    """Red push mower; handle toward +Y, deck at the origin."""
    r = obj(None, (0, 0, 0), par)
    red, dark = mat("d8352a", 0.25), mat("1d2024", 0.6)
    box((0, 0, 0.2), (0.56, 0.72, 0.17), red, 0.07, r)
    cyl((0, -0.02, 0.36), 0.16, 0.18, dark, r)
    cyl((0, -0.02, 0.47), 0.13, 0.05, mat("8a949b", 0.4, 0.4), r)
    box((0.12, 0.15, 0.36), (0.14, 0.16, 0.12), red, 0.03, r)
    for i in (-1, 1):
        for y in (-0.28, 0.28):
            for R, w, h in ((0.13, 0.06, "17191c"), (0.07, 0.07, "e8e6df")):
                cyl((i * 0.31, y, 0.13), R, w, mat(h, 0.6), r).rotation_euler.y = pi / 2
        rod((i * 0.22, 0.32, 0.26), (i * 0.22, 1.02, 1.0), 0.014, dark, r)
    rod((-0.22, 1.02, 1.0), (0.22, 1.02, 1.0), 0.017, dark, r)
    return r


# ---------------------------------------------------------------- people


def cap(f, h="d8322a"):
    m = f.mount("Head")
    c = f.B["Head"]
    parts(m, c, h)
    return m


def parts(m, c, h="d8322a"):
    b = mat(h, 0.75)
    smooth_(ball(c + V((0, 0.005, 0.145)), (0.205, 0.235, 0.17), b, m))
    smooth_(ball(c + V((0, -0.125, 0.135)), (0.17, 0.19, 0.024), b, m))
    ball(c + V((0, 0.005, 0.232)), (0.02, 0.02, 0.012), mat("ffffff", 0.6), m)
    box(c + V((0, -0.105, 0.165)), (0.07, 0.012, 0.045), mat("ffffff", 0.6), 0.01, m)


def gardener(cap_=True):
    """The man with the mower: orange shirt, grey trousers, sandy hair, red cap."""
    r = cast("npc_a")
    dye(r, ["Outerwear"], "ef7a35")
    dye(r, ["Slacks"], "5c6a78")
    dye(r, ["Complexion"], "e0ab86", 7)
    dye(r, ["Hair roots", "Brows"], "7a5530")
    dye_hair(r, "b98a4c")
    tuck_boots(r)
    if cap_:
        r["cap"] = cap(Fit(r)).name
    return r, squint(r)


class Hood(Fit):
    """Mike's shirt hauled up over his head, with a slot for the eyes. go(k) 0 down, 1 up."""

    def __init__(self, r):
        super().__init__(r)
        self.skin = [o for o in r.children if (o.get("part") or "").startswith("Hair") and o.get("part") != "Hair tie"]
        m = self.m = self.mount("Head")
        h, eye, neck = self.B["Head"], self.B["LeftEye"], self.B["Neck"]
        rows = [  # z, half width, front y, back y
            (neck.z - 0.055, 0.165, -0.125, 0.125), (neck.z - 0.01, 0.135, -0.115, 0.105), (h.z - 0.02, 0.105, -0.125, 0.09), (h.z + 0.02, 0.100, -0.142, 0.095),
            (h.z + 0.06, 0.101, -0.142, 0.108), (h.z + 0.10, 0.104, -0.135, 0.115), (h.z + 0.14, 0.106, -0.128, 0.118), (h.z + 0.18, 0.101, -0.112, 0.112), (h.z + 0.215, 0.082, -0.085, 0.092), (h.z + 0.238, 0.05, -0.05, 0.06), (h.z + 0.246, 0.012, -0.01, 0.02),
        ]
        Z = [q[0] for q in rows]
        fine = np.linspace(Z[0], Z[-1], 46)
        self.z0 = Z[0]
        n = 64
        v = []
        for z in fine:
            w, a, b = (np.interp(z, Z, [q[k] for q in rows]) for k in (1, 2, 3))
            for k in range(n):
                q = 2 * pi * k / n
                fold = 1 + 0.022 * sin(q * 7 + z * 60) * (1 - abs(z - eye.z) * 2) + 0.016 * sin(q * 13 - z * 95)
                s, c = sin(q), -cos(q)
                e = lambda x: abs(x) ** 0.86 * (1 if x > 0 else -1)
                v.append((w * e(s) * fold, h.y + ((-a if c < 0 else b) * e(c)) * fold - 0.0, z))
        # Keep the cloth clear of brow, nose and ears: measure the head from outside, then relax the bumps.
        R = np.array(v, "f").reshape(len(fine), n, 3)
        ax = np.array((0.0, h.y + 0.0), "f")
        rad_ = np.linalg.norm(R[:, :, :2] - ax, axis=2)
        need = np.zeros_like(rad_)
        for j in range(len(fine)):
            for k in range(n):
                d = V((*(R[j, k, :2] - ax), 0)).normalized()
                for part, ts in self.trees.items():
                    if part != "Skin":
                        continue
                    for tr in ts:
                        q = tr.ray_cast(V((ax[0], ax[1], fine[j])) + d * 0.4, -d, 0.4)[0]
                        if q:
                            need[j, k] = max(need[j, k], (V((q.x, q.y, 0)) - V((ax[0], ax[1], 0))).length + 0.011)
        up = fine > h.z - 0.03
        grown = np.where(up[:, None], np.maximum(rad_, need), rad_)
        top_ = fine > h.z + 0.150
        grown = np.where(top_[:, None], rad_, grown)
        for _ in range(3):
            near = (np.roll(grown, 1, 1) + np.roll(grown, -1, 1) + np.roll(grown, 1, 0) + np.roll(grown, -1, 0)) / 4
            grown = np.where(up[:, None], np.maximum(np.maximum(rad_, need), near), grown)
        j0 = int(np.argmax(top_))  # close the crown as a dome from the last measured ring
        for j in range(j0, len(fine)):
            q = (j - j0 + 1) / (len(fine) - j0)
            grown[j] = grown[j0 - 1] * math.sqrt(max(0.0, 1 - q**2.6))
            R[j, :, 2] = fine[j0 - 1] + (h.z + 0.262 - fine[j0 - 1]) * q
        R[:, :, :2] = ax + (R[:, :, :2] - ax) * (grown / np.maximum(1e-4, rad_))[:, :, None]
        v = [tuple(float(c) for c in q) for q in R.reshape(-1, 3)]
        f = []
        for j in range(len(fine) - 1):
            for k in range(n):
                q = [j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k]
                c = sum((V(v[i]) for i in q), V()) / 4
                if c.y < h.y - 0.03 and (c.x / 0.070) ** 2 + ((c.z - eye.z - 0.004) / 0.021) ** 2 < 1:
                    continue
                f.append(q)
        cloth = mat("38371f", 0.9, grain=120)
        o = self.o = smooth_(mesh((0, 0, 0), v, f, cloth, m))
        o.modifiers.new("t", "SOLIDIFY").thickness = 0.007
        rim = pipe([(0.071 * cos(a), self.front(v, 0.071 * cos(a), eye.z + 0.004 + 0.022 * sin(a)) - 0.001, eye.z + 0.004 + 0.022 * sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.0055, cloth, m)
        rim.data.splines[0].use_cyclic_u = True
        self.rim = rim
        self.base = np.array(v, "f")

    @staticmethod
    def front(v, x, z):
        A = np.array(v)
        A = A[A[:, 1] < 0.0]
        d = (A[:, 0] - x) ** 2 + (A[:, 2] - z) ** 2
        return float(A[np.argmin(d), 1])

    def go(self, k):
        on = k > 0.02
        self.o.hide_render = not on
        self.rim.hide_render = k < 0.97
        for o in self.skin:
            o.hide_render = k > 0.55
        c = self.base.copy()
        c[:, 2] = self.z0 + (c[:, 2] - self.z0) * k
        wide = 1 + 0.16 * (1 - k)
        c[:, 0] *= wide
        y = self.B["Head"].y
        c[:, 1] = y + (c[:, 1] - y) * (1 + 0.30 * (1 - k))
        self.o.data.vertices.foreach_set("co", c.ravel())
        self.o.data.update()


# ---------------------------------------------------------------- under water


def deep(k=1.0, top=0.0, bottom=-2.0, w=2.4):
    """Inside the pool: blue walls, bright skin of the water overhead."""
    b = bpy.context.scene.world.node_tree.nodes["Background"]
    b.inputs[0].default_value = (0.55, 0.85, 1.0, 1)
    b.inputs[1].default_value = 0.8 * k
    tile = mat("2f9cc4", 0.4, light=0.22)
    box((0, 0.5, bottom - 0.05), (9, 9, 0.1), mat("2787ad", 0.5, light=0.16))
    box((0, 3.4, bottom / 2 - 0.1), (9, 0.1, 2.6), tile)
    for x in (-w - 1.2, w + 1.2):
        box((x, 0.5, bottom / 2 - 0.1), (0.1, 9, 2.6), tile)
    line = mat("9fe0f2", 0.4, light=0.4)
    for i in range(-10, 11):
        box((i * 0.42, 3.33, bottom / 2 - 0.1), (0.014, 0.02, 2.6), line)
    for j in range(5):
        box((0, 3.33, bottom + 0.42 * j + 0.2), (9, 0.02, 0.014), line)
    m = clear("8fe4ff", 0.16, 0.04, 0.35, 0.9, 2.6)
    s = box((0, 0.5, top), (9, 9, 0.01), m)
    s.visible_shadow = False
    lamp((-0.6, -1.2, top - 0.1), 60 * k, "bfeeff", 1.2, (0, 0.4, -1.0))
    lamp((1.4, -2.0, -1.0), 26 * k, "7fd0f0", 1.0, (0, 0.3, -0.8))
    lamp((0.0, 2.0, top - 0.1), 40 * k, "ffffff", 1.4, (0, 0.2, -1.2))
    return s


class Spray:
    """Ballistic drops thrown from a point at a moment."""

    def __init__(self, n=120, seed=4, s=(0.012, 0.035), up=(2.0, 5.2), side=(0.3, 2.2), foam=1.0):
        self.k = foam
        rng = random.Random(seed)
        m = mat("d9f3fb", 0.1, light=0.4)
        self.d = [(ball((0, 0, 0), (1, 1, 1), m), rng.uniform(0, 2 * pi), rng.uniform(*side), rng.uniform(*up), rng.uniform(*s)) for _ in range(n)]
        self.f = sprites(50, "f2fbff", seed + 3, 1.0, 0.75)

    def go(self, T, p, k=1.0, floor=WATER):
        on = T > 0
        for o, a, v, vz, s in self.d:
            z = p[2] + (vz * T - 4.9 * T * T) * k
            o.hide_render = not on or z < floor
            o.location = (p[0] + v * T * cos(a) * k, p[1] + v * T * sin(a) * k, z)
            o.scale = (s, s, s * 1.8)
        for o, d, a in self.f:
            q = clamp(T / (0.45 + 0.35 * a))
            o.location = (p[0] + 0.55 * d.x * out(q) * k, p[1] + 0.55 * d.y * out(q) * k, p[2] + 0.15 + 1.5 * a * sin(pi * min(1, q * 0.8)) * k)
            o.scale = (0.30 * self.k * sin(pi * q) * k * on + 1e-4,) * 3

    def aim(self):
        aim(self.f)
