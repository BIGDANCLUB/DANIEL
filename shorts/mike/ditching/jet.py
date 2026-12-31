"""Cabin, airliner exterior, sea and raft for DIT-005."""

from script import *
from people import *
from paint import *
from props import *
from set_bus import pipe

ROW = 0.86  # seat pitch
NAVY, TEAL = "27406b", "1f8f97"


# ---------------------------------------------------------------- cabin


def seat(p, par=None, cloth=NAVY):
    """Faces -Y. p is the point on the floor under the cushion."""
    r = obj(None, p, par)
    c = mat(cloth, 0.85, grain=60)
    d = mat("1c2a45", 0.8)
    box((0, 0, 0.4), (0.44, 0.46, 0.13), c, 0.045, r)
    b = box((0, 0.25, 0.74), (0.43, 0.11, 0.66), c, 0.05, r)
    b.rotation_euler.x = rad(-9)
    h = box((0, 0.275, 1.06), (0.36, 0.1, 0.2), mat("e8e6df", 0.8), 0.045, r)
    h.rotation_euler.x = rad(-9)
    t = box((0, 0.345, 0.77), (0.34, 0.02, 0.27), mat("aeb6bd", 0.4), 0.008, r)
    t.rotation_euler.x = rad(-9)
    for i in (-1, 1):
        box((i * 0.235, 0.02, 0.6), (0.045, 0.38, 0.04), mat("39424e", 0.5), 0.014, r)
        box((i * 0.2, 0.1, 0.17), (0.03, 0.05, 0.34), mat("8c959c", 0.35, 0.6), 0.006, r)
    return r


def cabin(rows=range(-1, 7), glow="d9efff", power=1.0, dark=False, outside="9fd0f0", bins_open=(), skip=()):
    """Single aisle along Y, seats facing -Y. The lens usually stands at -Y looking back."""
    y0, y1 = (min(rows) - 1.2) * ROW, (max(rows) + 1.4) * ROW
    L, my = y1 - y0, (y0 + y1) / 2
    wall = mat("dfe3e2" if not dark else "b9c3cb", 0.55)
    box((0, my, -0.03), (3.6, L, 0.06), mat("3b4a63", 0.95, grain=40))
    box((0, my, 0.002), (0.46, L, 0.006), mat("55657f", 0.95, grain=40))
    # Side wall: a curved shell pierced by glowing window panes.
    ang = np.linspace(-0.42, 0.95, 15)
    for i in (-1, 1):
        pts = [(i * 1.78 * cos(a), 0.92 + 1.38 * sin(a)) for a in ang]
        v = [(x, y, z) for x, z in pts for y in (y0, y1)]
        f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(pts) - 1)]
        smooth_(mesh((0, 0, 0), v, f, wall))
        for k in rows:
            for q in (0,):
                y = k * ROW - 0.18
                fr = box((i * 1.765, y, 1.07), (0.05, 0.31, 0.42), mat("f3f4f2", 0.5), 0.09)
                w = box((i * 1.742, y, 1.07), (0.04, 0.22, 0.32), mat(outside, 0.4, light=1.5 if not dark else 0.25), 0.075)
        # Bins.
        for k in rows:
            y = k * ROW
            open_ = (i, k) in bins_open
            box((i * 1.2, y, 1.87), (0.72, ROW - 0.02, 0.34), mat("eceeed", 0.42), 0.09)
            if open_:
                box((i * 0.9, y, 1.86), (0.2, ROW - 0.12, 0.25), mat("2a3036", 0.9), 0.02)
                lid = box((i * 0.9, y, 2.14), (0.4, ROW - 0.06, 0.03), mat("f4f5f4", 0.4), 0.012)
                lid.rotation_euler.y = rad(i * 24)
            else:
                box((i * 0.835, y, 1.79), (0.014, 0.16, 0.03), mat("8f989d", 0.35, 0.6), 0.005)
        box((i * 0.93, my, 1.685), (0.18, L, 0.03), mat("cfd6d8", 0.5), 0.01)
    box((0, my, 2.16), (1.9, L, 0.04), mat("e9ecec", 0.6))
    strip = mat(glow, 0.4, light=3.0 * power if not dark else 0.5)
    for i in (-1, 1):
        box((i * 0.62, my, 2.12), (0.09, L, 0.02), strip)
    # Rear bulkhead with the exit sign.
    box((0, y1, 1.05), (3.6, 0.06, 2.3), mat("c4ccd0", 0.6))
    for k in rows:
        for x in (-1.42, -0.95, -0.48, 0.48, 0.95, 1.42):
            if (k, round(x, 2)) not in skip:
                seat((x, k * ROW, 0))
    if not dark:
        lamp((0, y0 - 0.2, 1.95), 60 * power, "fff1dc", 0.9, (0, my, 0.7))
        lamp((-0.1, my, 2.05), 55 * power, "ffffff", 1.3, (0, my, 0))
        lamp((1.5, y0 + 0.6, 1.5), 28 * power, glow, 0.8, (0, my * 0.6, 0.9))
    return y0, y1


def exit_sign(p, par=None, face=0.0, s=1.0):
    r = obj(None, p, par)
    r.rotation_euler.z = face
    r.scale = (s, s, s)
    box((0, 0, 0), (0.44, 0.04, 0.17), mat("0f3b1f", 0.5), 0.015, r)
    box((0, -0.018, 0), (0.41, 0.012, 0.14), mat("18a043", 0.4, light=1.6), 0.008, r)
    label("EXIT", (0, -0.028, -0.004), 0.125, mat("ffffff", 0.4, light=3), r)
    return r


def surface(h="2f86a6", a=0.5, wave=0.8, scale=5.0, size=(3.6, 9.0), y=2.4):
    """Indoor water plane. Returns the object: set location.z."""
    m = clear(h, a, 0.06, 0.05, wave, scale)
    n, k = 40, 90
    xs, ys = np.linspace(-size[0] / 2, size[0] / 2, n), np.linspace(y - size[1] / 2, y + size[1] / 2, k)
    v = [(x, yy, 0) for yy in ys for x in xs]
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(k - 1) for i in range(n - 1)]
    o = smooth_(mesh((0, 0, 0), v, f, m))
    base = np.array(v, "f")

    def go(z, t, amp=0.03):
        c = base.copy()
        c[:, 2] = amp * (np.sin(c[:, 0] * 3.1 + t * 4.2) + 0.7 * np.sin(c[:, 1] * 2.3 - t * 5.1) + 0.5 * np.sin((c[:, 0] + c[:, 1]) * 6.3 + t * 7))
        o.data.vertices.foreach_set("co", c.ravel())
        o.data.update()
        o.location.z = z

    return go


def bubbles(n=60, box_=((-1.2, 1.2), (-0.5, 2.5), (0, 2)), seed=3, r=(0.006, 0.026)):
    rng = random.Random(seed)
    m = clear("d9f4ff", 0.55, 0.1, 0.35)
    items = [(ball((0, 0, 0), (1, 1, 1), m), *(rng.uniform(*b) for b in box_), rng.uniform(*r), rng.uniform(0.35, 0.9)) for _ in range(n)]

    def go(t, top=2.1):
        lo = box_[2][0]
        for o, x, y, z, s, v in items:
            o.location = (x + 0.02 * sin(t * 6 + z * 9), y, lo + (z - lo + v * t) % (top - lo))
            o.scale = (s, s, s * 0.85)

    return go


def blue_room(k=1.0):
    """Submerged light: cold key from above, dim fill."""
    lamp((0, -0.6, 2.0), 46 * k, "8fe0ff", 1.6, (0, 1.2, 0.6))
    lamp((-1.3, -1.6, 1.4), 26 * k, "6fc3ea", 1.0, (0, 0.8, 1.2))
    lamp((1.2, 0.2, 1.2), 16 * k, "ffd8a0", 0.6, (0, 0.8, 1.4))


# ---------------------------------------------------------------- outside


def sea_sky(kind="day", spin=0.0):
    """Painted sky with cloud banks, dark sea haze below the horizon."""
    lat, lon = polar(1024, 2048)
    rows = {
        "day": ((0, (0.62, 0.78, 0.9)), (0.09, (0.4, 0.63, 0.88)), (0.35, (0.13, 0.36, 0.76)), (1.2, (0.03, 0.14, 0.45))),
        "storm": ((0, (0.55, 0.6, 0.62)), (0.12, (0.36, 0.43, 0.5)), (0.45, (0.2, 0.27, 0.37)), (1.2, (0.08, 0.12, 0.2))),
        "dusk": ((0, (1.0, 0.56, 0.26)), (0.08, (0.92, 0.48, 0.32)), (0.26, (0.45, 0.36, 0.52)), (0.7, (0.14, 0.18, 0.42)), (1.4, (0.05, 0.07, 0.22))),
        "winter": ((0, (0.86, 0.84, 0.8)), (0.1, (0.62, 0.74, 0.86)), (0.4, (0.25, 0.47, 0.76)), (1.2, (0.08, 0.2, 0.46))),
    }[kind]
    sky = np.broadcast_to(ramp(np.maximum(lat, 0), rows), (1024, 2048, 3)).copy()
    n = fbm(1024, 2048, 8, 7, (9, 10))
    puff = np.clip((n - (0.25 if kind == "storm" else 0.5)) * 1.1, 0, 1) * np.clip((lat + 0.0) / 0.06, 0, 1) * np.clip((0.9 - lat) / 0.5, 0, 1)
    lit = {"day": (1.02, 1.0, 0.98), "storm": (0.62, 0.66, 0.7), "dusk": (1.0, 0.62, 0.45), "winter": (0.98, 0.96, 0.94)}[kind]
    under = np.clip(np.roll(n, 12, 0) - n + 0.35, 0, 1)
    sky += (np.array(lit) * (0.7 + 0.36 * under[..., None]) - sky) * (puff[..., None] * 0.88)
    fog = np.exp(np.minimum(lat, 0) * 7)[..., None] * 0.42
    low = np.array(rows[0][1]) * fog + np.array((0.015, 0.09, 0.15)) * (1 - fog)
    sky = np.where((lat < 0)[..., None], low, sky)
    dome(np.roll(sky, int(spin * 2048 / (2 * pi)), 1))
    k = {"day": (3.4, "fff0d2"), "storm": (2.0, "dfe8f0"), "dusk": (3.0, "ffb27a"), "winter": (3.0, "fff0dc")}[kind]
    suns((((-0.55, -0.6, 0.6), k[0], k[1], 2), ((0.8, -0.5, 0.35), 1.0, "a9cdf2", 30), ((0.2, 0.9, 0.4), 1.6, "ffe6c8", 6)))


def ocean(h="0e4a63", size=160, n=150, chop=0.12, foam=True):
    """Rolling sea. Returns go(t, drift) which moves the waves."""
    m = bpy.data.materials.new("Sea")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col(h), 1)
    p.inputs["Roughness"].default_value = 0.16
    tc, mp, tx, b = node(m, "TexCoord"), node(m, "Mapping"), node(m, "TexNoise"), node(m, "Bump")
    wire(m, tc, mp, "Object", "Vector")
    wire(m, mp, tx, 0, "Vector")
    tx.inputs["Scale"].default_value = 1.7
    tx.inputs["Detail"].default_value = 6
    b.inputs["Strength"].default_value = 0.6
    b.inputs["Distance"].default_value = 0.16
    wire(m, tx, b, 0, "Height")
    wire(m, b, p, 0, "Normal")
    if foam:
        fx, rp, mx = node(m, "TexNoise"), node(m, "ValToRGB"), node(m, "MixRGB")
        wire(m, mp, fx, 0, "Vector")
        fx.inputs["Scale"].default_value = 0.9
        fx.inputs["Detail"].default_value = 8
        fx.inputs["Roughness"].default_value = 0.68
        rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.63, 0.74
        wire(m, fx, rp)
        m.node_tree.links.new(rp.outputs[0], mx.inputs[0])
        mx.inputs[1].default_value = (*col(h), 1)
        mx.inputs[2].default_value = (0.78, 0.88, 0.92, 1)
        m.node_tree.links.new(mx.outputs[0], p.inputs["Base Color"])
    o = grid(size, n, lambda x, y: x * 0, m)
    base = np.empty(len(o.data.vertices) * 3, "f")
    o.data.vertices.foreach_get("co", base)
    base = base.reshape(-1, 3)

    def height(x, y, t):
        return chop * (np.sin(x * 0.9 + t * 1.6) + 0.8 * np.sin(y * 0.7 - t * 1.3 + 0.4 * x) + 0.5 * np.sin((x - y) * 1.6 + t * 2.2)) + chop * 1.4 * np.sin(x * 0.21 + y * 0.17 + t * 0.7)

    def go(t, drift=(0, 0)):
        c = base.copy()
        c[:, 2] = height(c[:, 0] + drift[0], c[:, 1] + drift[1], t)
        o.data.vertices.foreach_set("co", c.ravel())
        o.data.update()
        mp.inputs["Location"].default_value = (drift[0], drift[1], 0.12 * t)

    go.height = height
    go.obj = o
    return go


def airliner(par=None, stripe=TEAL):
    """Nose toward -X. Unit scale: length 7.4, radius 0.42."""
    r = obj(None, (0, 0, 0), par)
    white = mat("eef1f2", 0.25)
    R = 0.42
    prof = [(-3.7, 0.02, -0.1), (-3.62, 0.13, -0.09), (-3.45, 0.23, -0.06), (-3.15, 0.335, -0.025), (-2.8, 0.4, 0), (-2.4, R, 0), (1.3, R, 0), (2.1, 0.37, 0.05), (2.8, 0.26, 0.14), (3.4, 0.13, 0.24), (3.7, 0.05, 0.29)]
    n = 36
    v = [(x, q * sin(2 * pi * k / n), z + q * cos(2 * pi * k / n)) for x, q, z in prof for k in range(n)]
    f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)]
    smooth_(mesh((0, 0, 0), v, f, white, r))
    band = mat(stripe, 0.3)
    for i in (-1, 1):
        pts = [(x, i * 0.424 * cos(a), 0.424 * sin(a)) for x in np.linspace(-2.45, 1.35, 3) for a in (-0.32, -0.12)]
        mesh((0, 0, 0), pts, [(0, 1, 3, 2), (2, 3, 5, 4)], band, r)
        glass_ = mat("16222e", 0.12)
        for x in np.arange(-2.35, 1.5, 0.13):
            box((x, i * 0.408, 0.1), (0.05, 0.03, 0.075), glass_, 0.012, r)
        for x in (-2.62, 1.68):
            box((x, i * (0.4 if x < 0 else 0.392), 0.02), (0.17, 0.035, 0.34), mat("c9d2d6", 0.35), 0.02, r)
        # Wing.
        w = [(-0.75, i * 0.3, -0.2), (0.75, i * 0.3, -0.2), (1.45, i * 3.5, 0.08), (1.05, i * 3.5, 0.08)]
        th = 0.05
        wv = [(x, y, z + th * (1 if abs(y) < 1 else 0.3)) for x, y, z in w] + [(x, y, z - th * (1 if abs(y) < 1 else 0.3)) for x, y, z in w]
        fw = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mesh((0, 0, 0), wv, fw, mat("d5dbde", 0.32), r)
        tv = [(1.4, i * 3.48, 0.06), (1.1, i * 3.48, 0.06), (1.45, i * 3.62, 0.42), (1.6, i * 3.62, 0.42)]
        mesh((0, 0, 0), tv + [(x, y + i * 0.02, z) for x, y, z in tv], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], band, r)
        # Tailplane.
        s = [(2.75, i * 0.12, 0.22), (3.4, i * 0.12, 0.24), (3.75, i * 1.2, 0.34), (3.45, i * 1.2, 0.34)]
        mesh((0, 0, 0), s + [(x, y, z - 0.04) for x, y, z in s], fw, mat("d5dbde", 0.32), r)
    fin = [(2.35, 0.03, 0.36), (3.35, 0.03, 0.34), (3.85, 0.015, 1.5), (3.45, 0.015, 1.5)]
    mesh((0, 0, 0), fin + [(x, -y, z) for x, y, z in fin], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], band, r)
    box((-3.33, 0, 0.13), (0.2, 0.34, 0.09), mat("141c26", 0.12), 0.03, r)
    pods = []
    for i in (-1, 1):
        e = obj(None, (-0.42, i * 1.18, -0.36), r)
        c = cyl((0, 0, 0), 0.19, 0.72, mat("e2e7e9", 0.25), e)
        c.rotation_euler.y = pi / 2
        c = cyl((-0.33, 0, 0), 0.2, 0.09, mat("9aa5ab", 0.25, 0.7), e)
        c.rotation_euler.y = pi / 2
        c = cyl((-0.372, 0, 0), 0.165, 0.012, mat("1a2026", 0.4), e)
        c.rotation_euler.y = pi / 2
        fan = obj(None, (-0.385, 0, 0), e)
        for k in range(9):
            b = box((0, 0.075 * cos(k * 2 * pi / 9), 0.075 * sin(k * 2 * pi / 9)), (0.008, 0.125, 0.034), mat("7f8b92", 0.3, 0.6), 0, fan)
            b.rotation_euler.x = k * 2 * pi / 9
        ball((-0.02, 0, 0), (0.1, 0.075, 0.075), mat("cfd6d9", 0.3), fan)
        box((0.1, 0, 0.2), (0.5, 0.045, 0.16), mat("d5dbde", 0.32), 0.015, e)
        pods.append((e, fan))
    return r, pods


def puffs(n=26, h="d8dee2", seed=2, light=0.25):
    """Soft round smoke or spray balls. Returns items to be placed by the caller."""
    rng = random.Random(seed)
    m = clear(h, 0.55, 0.9, light)
    return [(ball((0, 0, 0), (1, 1, 1), m), V((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))), rng.random()) for _ in range(n)]


def raft(par=None):
    """Round life raft, inside radius about 0.95. Origin at the waterline centre."""
    r = obj(None, (0, 0, 0), par)
    for z, R, k in ((0.1, 1.12, "ff8a1f"), (0.31, 1.1, "ffb52e")):
        p = pipe([(R * cos(a), R * sin(a), z) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.145, mat(k, 0.4, light=0.06), r)
        p.data.splines[0].use_cyclic_u = True
        p.data.bevel_resolution = 5
        p.data.resolution_u = 6
    cyl((0, 0, 0.09), 1.08, 0.05, mat("c65f12", 0.6), r)
    for k in range(10):
        a = k * 2 * pi / 10
        box((1.25 * cos(a), 1.25 * sin(a), 0.31), (0.05, 0.05, 0.09), mat("22282e", 0.6), 0.01, r).rotation_euler.z = a
    return r
