"""Version 2 pictures: the two impacts, and Mike's calm, step-by-step cutaway."""

import scenes as S
from scenes import *
from props import sprites, aim, clear, smooth_

DIRT = ("4a3420", "6b4a2c", "382718")


# ---------------------------------------------------------------- the ground wins


def fallpose(r, x, y, z, yaw, t):
    """Back first, limbs dragged up by the wind."""
    lying(r, (x, y), yaw, z, 5 * sin(t * 9), 0.2, 0.1)
    look(r, 14, 0, 10 * sin(t * 13))
    for s, i in sides:
        w = 0.14 * sin(t * 31 + i)
        point(r, s + "UpLeg", (i * 0.2, -0.75 + w, -0.8))
        point(r, s + "Leg", (i * 0.16, -0.25 - w, -1))
        point(r, s + "Arm", (i * 0.62, -1, 0.12 + w))
        point(r, s + "ForeArm", (i * 0.3, -1, 0.25 - w))
        curl(r, s, 14)


def splat(r, x, y, z, yaw):
    """The instant of contact: everything driven flat."""
    lying(r, (x, y), yaw, z, 0, 0.42, 0.0)
    look(r, -10, 0, 0)
    for s, i in sides:
        point(r, s + "Arm", (i, 0.03, 0.18))
        point(r, s + "ForeArm", (i * 0.75, 0.0, 0.7))
        curl(r, s, 4)


def rebound(r, x, y, z, yaw):
    """Thrown back up by the middle, limbs left behind."""
    lying(r, (x, y), yaw, z, -9, 0.26, -0.2)
    rotate(r, "Spine", xyz(-12))
    look(r, -24, 0, 8)
    for s, i in sides:
        point(r, s + "UpLeg", (i * 0.24, 0.3, -1))
        point(r, s + "Leg", (i * 0.2, 0.55, -1))
        point(r, s + "Arm", (i * 0.8, 0.45, 0.1))
        point(r, s + "ForeArm", (i * 0.6, 0.5, 0.35))
        curl(r, s, 20)


def limp(r, x, y, yaw):
    lying(r, (x, y), yaw, 0.15, 7, 0.24, 0.12)
    look(r, 4, 4, 52)
    for s, i in sides:
        point(r, s + "Arm", (i * 1, 0.06, -0.1 if i > 0 else -0.8))
        point(r, s + "ForeArm", (i * 0.5, 0.0, 0.85 if i > 0 else -1))
        curl(r, s, 30)


class Blast:
    """Turf and soil thrown out of a fresh crater, with a rolling skirt of dust."""

    def __init__(self, clods=130, dust=34, radius=0.98, seed=4):
        rng = random.Random(seed)
        self.r = radius
        lumps = []
        for k, h in enumerate((*DIRT, "4a3420", "6b4a2c", "4b6a2a")):
            g_ = bmesh.new()
            bmesh.ops.create_icosphere(g_, subdivisions=2, radius=1)
            for v_ in g_.verts:
                v_.co *= rng.uniform(0.72, 1.18)
            d_ = bpy.data.meshes.new("clod")
            g_.to_mesh(d_)
            d_.materials.append(mat(h, 0.95, grain=9))
            lumps.append(d_)
        self.items = []
        for k in range(clods):
            a, v = rng.uniform(0, 2 * pi), rng.uniform(1.4, 5.4)
            up = rng.uniform(2.2, 7.5)
            s = 0.014 + 0.075 * rng.random() ** 2.2
            if sin(a) < -0.2:  # nothing big flies at the lens
                v, up, s = v * 0.6, up * 0.8, s * 0.7
            o = obj(rng.choice(lumps))
            o.scale = (s * rng.uniform(0.7, 1.4), s, s * rng.uniform(0.6, 1.1))
            self.items.append((o, V((cos(a) * v, sin(a) * v, up)), V((cos(a), sin(a), 0)) * rng.uniform(0.1, 0.8) * radius, rng.uniform(-9, 9), s))
        self.dust = sprites(dust, "b59d7c", seed, 0.95, 0.52)
        # Crater: raised lumpy rim, dark bowl.
        n, m = 72, 14
        v, f = [], []
        g = np.random.default_rng(seed)
        lump = g.normal(0, 1, (m, n))
        for j in range(m):
            q = j / (m - 1)
            for i in range(n):
                a = 2 * pi * i / n
                R = radius * 1.28 * q * (1 + 0.07 * sin(3 * a + 1) + 0.04 * sin(7 * a) + 0.03 * lump[j, i] * q)
                h = 0.012 + 0.085 * math.exp(-(((q - 0.8) / 0.13) ** 2)) * (1 + 0.28 * lump[j, i]) - 0.02 * (q > 0.97)
                v.append((R * cos(a), R * sin(a) * 1.12, h))
        for j in range(m - 1):
            for i in range(n):
                f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        f.append(tuple(range(n)))
        self.crater = mesh((0, 0, 0), v, f, mat("5a4026", 0.97, grain=14))
        smooth_(self.crater)

    def go(self, q, at=(0, 0)):
        """q: seconds since contact."""
        on = q >= 0
        self.crater.hide_render = not on
        self.crater.location = (*at, 0)
        k = min(1, 0.55 + q * 9) if on else 0.01
        self.crater.scale = (k, k, k)
        for o, v, p, w, s in self.items:
            o.hide_render = not on
            if not on:
                continue
            land = (v.z + math.sqrt(v.z**2 + 19.6 * 0.05)) / 9.8
            d = min(q, land)
            o.location = V((*at, 0.05)) + p + V((v.x * d, v.y * d, v.z * d - 4.9 * d * d))
            o.location.z = max(o.location.z, s * 0.6)
            o.rotation_euler = (w * d, 0.7 * w * d, 0)
        for j, (o, d, a) in enumerate(self.dust):
            o.hide_render = not on or q > 2.2
            if o.hide_render:
                continue
            g = 1 - math.exp(-4.2 * q)
            ang = 2 * pi * (j + a) / len(self.dust)
            # A skirt that races outwards and leaves the body in view.
            back = 0.5 + 0.5 * sin(ang)
            R = 0.75 + (1.3 + 1.5 * a) * g
            o.location = V((*at, 0)) + V((R * cos(ang), R * sin(ang), 0.12 + (0.25 + 0.75 * back) * g * a))
            s = (0.22 + 0.6 * g) * (0.6 + 0.6 * a) * (0.55 + 0.6 * back) * max(0.02, 1 - (q / 1.7) ** 1.5)
            if q > 1.65:
                o.hide_render = True
            o.scale = (s, s, s)


def meadow_hole(blades, spread, radius):
    """Lawn whose centre can be torn away at contact."""
    before = set(bpy.data.objects)
    meadow(blades, spread)
    turf = []
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH" and len(o.data.vertices) > 3000:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            inside = [f for f in bm.faces if f.calc_center_median().xy.length < radius]
            keep = bm.copy()
            bmesh.ops.delete(bm, geom=inside, context="FACES")
            keep.faces.ensure_lookup_table()
            bmesh.ops.delete(keep, geom=[f for f in keep.faces if f.calc_center_median().xy.length >= radius], context="FACES")
            d = o.data.copy()
            keep.to_mesh(d)
            bm.to_mesh(o.data)
            turf.append(obj(d))
    return turf


def impact(n):
    """He hits the field at full speed, is thrown back up, and comes down still."""
    turf = meadow_hole(14000, 4.4, 1.08)
    r, g, d = jumper()
    lids = squint(r)
    g.pack.hide_render = True
    for o in g.pack.children_recursive:
        o.hide_render = True
    first = n == "flop"
    boom = Blast(130 if first else 170, 34 if first else 44, seed=4 if first else 11)
    a1, a2 = Streamer(ORANGE, WHITE, 60, 30), Streamer(WHITE, "dfe6ea", 60, 30)
    hit = SHOTS[n][0] + (0.24 if first else 0.3)
    yaw = -72 if first else -112
    q0 = Q((0, 0, 1), rad(yaw))
    foot = q0 @ V((0, -0.95, 0))

    def go(t, u, n):
        q = t - hit
        for o in turf:
            o.hide_render = q >= 0
        x, y = foot.x, foot.y
        up1, up2 = 0.44, 0.24
        if q < 0:
            fallpose(r, x, y, 0.13 - 27 * q, yaw, t)
        elif q < 0.06:
            splat(r, x, y, 0.1, yaw)
        elif q < 0.06 + up1:
            k = (q - 0.06) / up1
            z = 0.1 + 0.52 * 4 * k * (1 - k)
            a, b, c = (lambda: splat(r, x, y, z, yaw)), (lambda: rebound(r, x, y, z, yaw)), (lambda: limp(r, x, y, yaw))
            if k < 0.5:
                mixpose(r, a, b, smooth(k, 0, 0.45))
            else:
                mixpose(r, b, a, smooth(k, 0.55, 1))
        else:
            k = min(1, (q - 0.06 - up1) / up2)
            mixpose(r, lambda: splat(r, x, y, 0.11, yaw), lambda: limp(r, x, y, yaw), smooth(k, 0, 1))
            r.location.z += 0.1 * sin(pi * k)
        lids.value = -0.9 if q < 0 else mix(-0.9, 1.7, smooth(q, 0.02, 0.12))
        d.set(0)
        boom.go(q)
        # The useless cloth arrives a moment later.
        update()
        neck = joint(r, "Neck")
        f = max(0, q)
        fall = smooth(f, 0.05, 0.85)
        side = V((-0.35, 1, 0))
        for o, ph, w in ((a1, 0.0, 1.5), (a2, pi, 1.2)):
            top = V((0.25 * sin(t * 9 + ph), 0.2, 4.6)).lerp(V((side.x * 2.6 + (0.7 if ph else -0.5), side.y * 2.4, 0.2)), fall)
            top.z += 0.8 * sin(pi * fall)
            o.shape(neck + V((0, 0, 0.05)), neck + top, t * (1 - fall) + 3, w, 1.7 - 0.9 * fall, ph + 5 * t * (1 - fall), 0.22, 0.14 * (1 - 0.7 * fall))
        jolt = 0.13 * math.exp(-5.5 * f) * (q >= 0) + 0.035 * math.exp(-9 * max(0, q - 0.5)) * (q >= 0.5)
        v = smooth(q, 0.1, 1.5)
        if first:
            cam((1.9 - 0.5 * v, -3.9 + 0.95 * v, 1.0 + 0.55 * v), (0.02, 0.1, 0.78 - 0.4 * v), 26, 5 - 4 * v, 0.004 + jolt)
        else:
            cam((-1.75 + 0.45 * v, -3.0 + 0.5 * v, 0.42 + 0.75 * v), (0.0, 0.05, 0.85 - 0.55 * v), 24, -7 + 6 * v, 0.004 + 1.25 * jolt)
        aim(boom.dust)

    return go


def plunge(n):
    """Looking down past him at a field that gets bigger much too fast."""
    world(500, haze=0.6)
    suns((-0.6, -0.4, 0.7), 3.3, 1.2, 1.2, 0.3)
    rng = np.random.default_rng(12)
    cell, N = 13.0, 44
    quads = {}
    pal = ["55763a", "728a4c", "8a8b5b", "9c8c66", "48663a", "77694d"]
    for i in range(N):
        for j in range(N):
            x, y = (i - N / 2) * cell, (j - N / 2) * cell
            k = 0 if math.hypot(x + cell / 2, y + cell / 2) < 20 else int(abs(math.sin((i // 3) * 12.98 + (j // 4) * 78.2) * 4375.5) % 1 * 6)
            quads.setdefault(k, []).append((x, y))
    for k, qs in quads.items():
        v, f = [], []
        for x, y in qs:
            b = len(v)
            v += [(x, y, 0), (x + cell, y, 0), (x + cell, y + cell, 0), (x, y + cell, 0)]
            f.append((b, b + 1, b + 2, b + 3))
        mesh((0, 0, 0), v, f, mat(pal[k], 0.95, grain=2))
    box((27, 0, 0.03), (6, 600, 0.06), mat("6a6d70", 0.9))
    for k in range(-20, 20):
        box((27, k * 9, 0.07), (0.3, 4, 0.03), mat("e9e6dc", 0.8))
    r_ = random.Random(3)
    for k in range(210):
        a, R = r_.uniform(0, 2 * pi), 17 + 150 * r_.random() ** 0.8
        p = (R * cos(a), R * sin(a))
        if abs(p[0] - 27) < 6:
            continue
        s = r_.uniform(2.6, 5.6)
        ball((*p, s * 0.45), (s, s, s), mat(r_.choice(["2c5a24", "3a6a2a", "254d22"]), 0.9))
    for x, y, a in ((39, 14, 0.1), (40, -22, 0.0), (14, 33, 0.7), (-30, 24, 0.3), (-26, -31, 1.2), (43, 48, 0.1)):
        h = obj(None, (x, y, 0))
        h.rotation_euler.z = a
        box((0, 0, 1.6), (8, 6, 3.2), mat("e6dcc6", 0.8), 0, h)
        for i in (-1, 1):
            q = box((0, i * 1.7, 4.0), (8.8, 4.2, 0.25), mat("9c3f2c", 0.8), 0, h)
            q.rotation_euler.x = -i * 0.62
    r, g, d = jumper()
    lids = squint(r)
    s1, s2 = Streamer(ORANGE, WHITE), Streamer(WHITE, "dfe6ea")

    def go(t, u, n):
        z = mix(170, 7.5, u**0.92)
        yaw = 10 + 70 * u
        fallpose(r, 0, 0, z, yaw, t)
        r.location += V((0, 0, z)) - joint(r, "Hips")
        look(r, 4, 0, 12 * sin(t * 12))
        lids.value = -1
        d.set(0)
        update()
        neck = joint(r, "Neck")
        for s, ph in ((s1, 0.0), (s2, pi)):
            s.shape(neck, neck + V((1.35 + 0.2 * sin(t * 6), 1.5, 3.4)), t, 0.8, 2.6, ph + 7 * t, 0.2, 0.12)
        cam((-0.45, -1.15, z + 3.5 - 0.5 * u), (0.05, 0.12, z), 25, 20 - 40 * u, 0.012 + 0.03 * u)

    return go


# ---------------------------------------------------------------- Mike keeps his head


class Pack:
    """Rear panels that can be lit: lower one is the main that already left, upper one is the reserve."""

    def __init__(self, g):
        p = g.pack
        self.kids = [o for o in p.children if o.type == "MESH"]
        shell = next(o for o in self.kids if abs(o.location.z - 0.1) < 1e-3 and abs(o.location.y - 0.075) < 1e-3)
        low = next(o for o in self.kids if abs(o.location.z + 0.15) < 1e-3 and abs(o.location.y - 0.075) < 1e-3)
        low.hide_render = True  # empty: the main is out
        self.shell = shell
        cloth = [nylon("fbfaf6", 0.3), nylon("e4ecf2", 0.22)]
        self.inside = [box((0, 0.094 + 0.004 * (k % 2), 0.018 + 0.027 * k), (0.2, 0.05, 0.03), cloth[k % 2], 0.012, p) for k in range(7)]
        self.window = box((0, 0.108, 0.1), (0.25, 0.05, 0.25), clear("bfe6ff", 0.16, 0.05), 0.022, p)

        def frame(z, h, c):
            k = pipe([(0.135, 0.136, z - h), (0.135, 0.136, z + h), (-0.135, 0.136, z + h), (-0.135, 0.136, z - h)], 0.0065, led(c, 3.0), p)
            for b in k.data.splines[0].bezier_points:
                b.handle_left_type = b.handle_right_type = "VECTOR"
            k.data.splines[0].use_cyclic_u = True
            return k

        self.up = {c: frame(0.1, 0.128, h) for c, h in (("w", "ffffff"), ("g", "4af397"))}
        self.low = {c: frame(-0.15, 0.1, h) for c, h in (("w", "ffffff"), ("r", "ff4a3d"))}
        self.cross = [pipe([(-0.075 * i, 0.135, -0.215), (0.075 * i, 0.135, -0.085)], 0.013, led("ff4a3d", 3.0), p) for i in (-1, 1)]
        self.hollow = box((0, 0.079, -0.15), (0.22, 0.02, 0.17), mat("0d1013", 0.9), 0.008, p)
        self.show()

    def show(self, up=None, low=None, xray=False, pulse=1.0):
        for d, c in ((self.up, up), (self.low, low)):
            for k, o in d.items():
                o.hide_render = k != c
        for o in self.cross:
            o.hide_render = low != "r"
        for o in self.inside + [self.window]:
            o.hide_render = not xray
        self.shell.hide_render = xray


def composed(n):
    """Calm face, then his back: one parachute out, one still packed."""
    world(1300, spin=0.9)
    suns((-0.55, -0.7, 0.6), 3.4) if n == "calm" else suns((0.45, 0.75, 0.7), 3.2, 1.2, 1.2, 0.9)
    m, g, d = hero()
    c = Canopy(BLUE, WHITE)
    pk = Pack(g) if n != "calm" else None
    puff = clouds(7, 23, depth=(6, 16) if n == "calm" else (-16, -7))

    def go(t, u, n):
        d.set(3500)
        if n == "calm":
            v = smooth(t, when(9, "panic") - 0.1, when(9, "panic") + 0.45)
            hang(m, (0, 0, 0.012 * sin(t * 6)), 8, t, 0.04, 2.5 * sin(t * 2.2))
            look(m, -26 + 27 * v, 0, -8 + 4 * v)
            face(m, t, look=-3 + 3 * v, down=-8 + 8 * v, Focus=0.75 - 0.55 * v, Relief=0.35 * v, Smile=0.45 * v, OpenMouth=0.02)
            update()
            on_risers(m, g, 0, 0, 0.25)
            wing(c, g, 8, (3 * sin(t * 3), 4))
            c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
            cam((0.35 - 0.15 * u, -1.75 + 0.25 * u, 0.42 + 0.1 * u), (0, 0, 0.62), 33, -3 + 3 * u, 0.004)
            puff(t, 7, (0, 0, 0), 24)
            return
        yaw = 180 + (22 - 10 * u if n == "two" else 12 - 8 * u)
        hang(m, (0, 0, 0.012 * sin(t * 6)), yaw, t, 0.05, 2.5 * sin(t * 2.2))
        look(m, 4, 0, 0)
        update()
        on_risers(m, g, 0, 0, 0.25)
        wing(c, g, yaw, (3 * sin(t * 3), 4))
        c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
        if n == "two":
            both = t >= when(9, "two") - 0.05
            used = t >= when(9, "used") - 0.05
            pk.show("g" if used else "w" if both else None, "r" if used else "w" if both else None)
            k = smooth(u, 0.1, 0.75)
            cam((0.5 - 0.3 * u, -3.0 + 1.35 * k, 0.5 - 0.02 * k), (0, 0, 0.62 - 0.34 * k), 27 + 4 * k, 3 - 3 * u, 0.004)
        else:
            pk.show("g", None, True)
            cam((0.42 - 0.22 * u, -1.35 + 0.16 * u, 0.5), (0, 0, 0.33), 34, 0, 0.003)
        puff(t, 7, (0, 0, 0), 24)

    return go


def whatif(n):
    """A ghost of the wrong move: the spare shot into the tangle. Then it is taken back."""
    world(1300, spin=0.9)
    suns((-0.55, -0.7, 0.6), 3.4)
    m, g, d = hero()
    c = Canopy(BLUE, WHITE)
    s2 = Streamer(WHITE, "dfe6ea")
    s2.o.data.materials[0] = clear("ffffff", 0.62, 0.4, 0.55)
    s2.o.data.materials[1] = clear("ff8d84", 0.62, 0.4, 0.55)
    puff = clouds(7, 23)

    def go(t, u, n):
        u = (t - SHOTS["whatif"][0]) / (SHOTS["order"][1] - SHOTS["whatif"][0])
        d.set(2900)
        yaw = 12
        hang(m, (0, 0, 0), yaw, t, 0.05, 3 * sin(t * 2.2))
        back = when(12, "so")
        k = smooth(t, when(12, "flies") - 0.1, when(12, "tangle") + 0.15)
        gone = smooth(t, back - 0.1, back + 0.3)
        look(m, -24 + 22 * gone, 0, -10)
        face(m, t, look=-3 * (1 - gone), down=-7 * (1 - gone), Focus=0.7)
        update()
        on_risers(m, g, 0, 0, 0.25)
        wing(c, g, yaw, (3 * sin(t * 3), 4))
        c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
        top = g.risers()
        q = Q((0, 0, 1), rad(yaw))
        fly_ = k * (1 - gone)
        s2.o.hide_render = fly_ < (0.35 if gone > 0 else 0.02)
        # Same mess as the ordinary jumper made: up between the lines, round the cloth.
        s2.shape(top + q @ V((0.05, 0.16, -0.12)), top + q @ V((0.12, 0.05, 4.0)), t, 0.8, 1.9, 1 + 2.4 * t, 0.2, 0.14, max(0.02, fly_))
        cam((0.7 - 0.5 * u, -5.4 + 0.5 * u, -0.75), (0.0, 0, 1.5), 25, -5 + 8 * u, 0.006)
        puff(t, 7, (0, 0, 0), 24)

    return go


def two_handles(n):
    """Chest insert: which handle does what, then one quiet hand on each."""
    world(1300, spin=0.9)
    suns((-0.45, -0.8, 0.55), 3.2, 1.3)
    m, g, d = hero()
    c = Canopy(BLUE, WHITE)
    puff = clouds(7, 23)
    ring = {}
    for s, h, colour in (("Right", g.red, "ff4a3d"), ("Left", g.silver, "ffffff")):
        a, b = (0.052, 0.088) if s == "Right" else (0.058, 0.076)
        ring[s] = pipe([(a * cos(q), -0.035, b * sin(q)) for q in np.linspace(0, 2 * pi, 17)[:-1]], 0.0048, led(colour, 3.4), h)
        ring[s].data.splines[0].use_cyclic_u = True

    def go(t, u, n):
        d.set(2900)
        k = smooth(t, when(14, "he") - 0.05, when(14, "handle") - 0.1)
        red = t >= when(13, "one") and t < when(14, "he")
        ring["Right"].hide_render = not red
        ring["Right"].scale = (1 + 0.07 * sin(t * 9),) * 3
        ring["Left"].hide_render = True
        breath = 1.2 * sin(t * 2.6)

        hang(m, (0, 0, 0), 5, t, 0.03, 2 * sin(t * 2.0))
        rotate(m, "Spine2", xyz(breath - 3 * k))
        look(m, 6 + 22 * k * (1 - smooth(t, when(14, "calm") - 0.1, when(14, "calm") + 0.3)), 0, -10 * k)
        update()
        if k <= 0:
            on_risers(m, g, 0, 0, 0.25)
        elif k >= 1:
            grip(m, g, "Right", (0, 0, 0))
            grip(m, g, "Left", (0, 0, 0))
        else:
            # Hands come down in front of the chest, elbows staying low.
            q = g.chest.matrix_world.to_quaternion()
            for s, i in sides:
                h = g.silver if s == "Left" else g.red
                up = g.world("shoulder" + s) + q @ V((i * 0.035, -0.01, 0.25))
                low_ = g.chest.matrix_world @ h.location + q @ V((0, -0.006, 0))
                p = up.lerp(low_, k) + q @ V((i * 0.07, -0.17, 0)) * sin(pi * k)
                hint = (g.world("shoulder" + s) + q @ V((i * 0.6, -0.12, -0.2))).lerp(g.chest.matrix_world @ V((i * 0.62, -0.12, g.top - 0.42)), k)
                fingers = V((-i * 0.55, 0.62, 0.28)).lerp(V((-i * 0.75, 0.12, -0.55)), k)
                palm = V((-i * 0.65, -0.72, 0)).lerp(V((-i * 0.2, 1, 0)), k) + V((-i * 0.8, 0, 0)) * sin(pi * k)
                contact(m, s, p, hint, q @ fingers, q @ palm, 70 - 36 * sin(pi * k))
        v = smooth(t, when(14, "calm") - 0.15, when(14, "calm") + 0.5)
        face(m, t, look=-4 * k * (1 - v), down=9 * k * (1 - v), Focus=0.5, Smile=0.22 * v)
        update()
        wing(c, g, 5, (3 * sin(t * 3), 4))
        c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
        cam((0.22 - 0.3 * u, -1.3 - 0.45 * k, 0.4 + 0.02 * v), (0, 0, 0.41 + 0.05 * k), 32, 0, 0.003)
        puff(t, 7, (0, 0, 0), 24)

    return go


def shoulders(n):
    """Rings at the shoulders open and both straps leave."""
    world(1300, spin=0.9)
    suns((-0.45, -0.8, 0.55), 3.3, 1.3)
    m, g, d = hero()
    c = Canopy(BLUE, WHITE)
    puff = clouds(7, 23)
    steel_ = chrome()

    def hoop(R, w, par, p):
        k = pipe([(R * cos(q), 0, R * sin(q)) for q in np.linspace(0, 2 * pi, 17)[:-1]], w, steel_, par)
        k.data.splines[0].use_cyclic_u = True
        k.location = p
        return k

    stay, leave = [], []
    for i in (-1, 1):
        stay.append((i, hoop(0.03, 0.0062, g.chest, g.at["shoulder" + ("Left" if i > 0 else "Right")] + V((0, -0.035, -0.02)))))
        leave.append((i, [hoop(0.022, 0.0052, c.root, (i * 0.128, -0.036, 0.035)), hoop(0.015, 0.0042, c.root, (i * 0.131, -0.036, 0.068))]))

    def go(t, u, n):
        d.set(2850)
        hit = when(16, "let") + 0.05
        f = max(0, t - hit)
        hang(m, (0, 0, -0.1 * f * f), 6, t, 0.04, 2 * sin(t * 2.0))
        look(m, -10 - 14 * smooth(f, 0, 0.3), 0, -16)
        face(m, t, look=-3, down=-5, Focus=0.8, OpenMouth=0.03)
        update()
        grip(m, g, "Right", V((-0.24, -0.2, -0.1)))
        grip(m, g, "Left", (0, 0, 0))
        wing(c, g, 6, (2 * sin(t * 3), 3))
        c.root.location += V((0.12 * f, 0.1 * f, 1.0 * f + 7 * f * f))
        c.root.rotation_euler.y += 0.5 * f
        c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
        cam((-0.34 + 0.12 * u, -0.95, 0.72 + 0.04 * u), (-0.03, 0, 0.7 + 0.06 * u), 40, -4 + 6 * u, 0.003 + 0.025 * math.exp(-7 * f) * (f > 0))
        puff(t, 7 + 6 * smooth(f, 0, 0.5), (0, 0, 0), 24)

    return go


def ready(n):
    """Falling again, unbothered. The lens swings round to the reserve on his back."""
    world(1200, spin=0.9)
    suns((-0.3, 0.1, 1.0), 3.2, 1.3, 1.4)
    m, g, d = hero()
    for o in g.red.children_recursive:
        o.hide_render = True
    pk = Pack(g)
    puff = clouds(6, 27, 9, (6, 15))

    def go(t, u, n):
        d.set(2750)
        k = smooth(t, when(18, "worried") + 0.1, when(18, "still") + 0.55)
        arch(m, (0, 0, 0.03 * sin(t * 3)), 14 - 10 * u, 34, t)
        face(m, t, Focus=0.3, Relief=0.35, Smile=0.4 * smooth(t, when(18, "but"), when(18, "worried")), OpenMouth=0.02)
        update()
        pk.show("g" if t >= when(18, "still") else None, None, t >= when(18, "still"))
        # Swing over the shoulder: front and below, to above and behind.
        a = mix(-84, 58, k)
        e = mix(-12, 44, k)
        R = mix(3.0, 2.15, k)
        o = V((0, 0, mix(0.15, 0.32, k)))
        eye = o + R * V((cos(rad(a)) * cos(rad(e)), sin(rad(a)) * cos(rad(e)), sin(rad(e))))
        cam(eye, o, 29 + 3 * k, 0, 0.008 * (1 - 0.6 * k))
        puff(t, 20, (0, 0, 0), 24)

    return go


for f, names in ((impact, "flop slam"), (plunge, "plunge"), (composed, "calm two clean"), (whatif, "whatif order"), (two_handles, "handles"), (shoulders, "rings"), (ready, "ready")):
    for k in names.split():
        SCENE[k] = f
assert set(SCENE) == set(SHOTS), set(SCENE) ^ set(SHOTS)


def build(n):
    return Natural(SCENE[n](n))
