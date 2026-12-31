"""Red-rock trail at golden hour."""

from rattler import *
from wear import *


def sky(dusk=0.0, turn=0.0):
    lat, lon = polar()
    s = np.degrees(lat) * np.ones_like(lon)
    a = ramp(s, [(-90, (0.5, 0.26, 0.14)), (-1, (0.62, 0.35, 0.2)), (0, (1.25, 0.72, 0.38)), (7, (1.08, 0.68, 0.45)), (18, (0.5, 0.58, 0.74)), (36, (0.16, 0.38, 0.76)), (90, (0.06, 0.2, 0.5))])
    b = ramp(s, [(-90, (0.2, 0.12, 0.12)), (-1, (0.24, 0.15, 0.16)), (0, (1.05, 0.42, 0.24)), (7, (0.72, 0.32, 0.36)), (20, (0.27, 0.24, 0.46)), (45, (0.09, 0.13, 0.33)), (90, (0.03, 0.05, 0.17))])
    c = a * (1 - dusk) + b * dusk
    H, WW = lat.shape[0], lon.shape[1]
    n = fbm(H, WW, 11, 6, (14, 5))
    streak = np.clip(n - 0.35, 0, 1) * np.clip(s / 6, 0, 1) * np.clip((50 - s) / 30, 0, 1)
    c += (np.array([1.35, 0.8, 0.55]) * (1 - 0.35 * dusk) - c) * (0.75 * np.clip(streak, 0, 1))[..., None]
    sun = np.exp(-((lon - 2.2 - turn) ** 2 * 9 + (lat - 0.09) ** 2 * 60))
    c += np.array([1.4, 0.8, 0.35]) * sun[..., None] * (1 - 0.5 * dusk)
    # Buttes in three hazy layers.
    x = lon[0]
    for k, (base, amp, haze, seed) in enumerate(((1.6, 6.0, 0.62, 1), (0.9, 9.0, 0.36, 5), (0.4, 5.5, 0.14, 9))):
        r = np.random.default_rng(seed)
        h = np.full_like(x, base)
        for _ in range(9):
            x0, w, z = r.uniform(-pi, pi), r.uniform(0.05, 0.22), r.uniform(0.35, 1) * amp
            d = np.abs((x - x0 + pi) % (2 * pi) - pi) / w
            h = np.maximum(h, base + z * np.clip((1.14 - d) / 0.14, 0, 1) ** 0.7)
            h = np.maximum(h, base + z * 0.45 * np.clip((1.75 - d) / 0.75, 0, 1))
        h += 0.16 * fbm(1, len(x), seed, 5, (1, 60))[0]
        m = (s < h[None, :]) & (s > -2)
        rockc = np.array([0.5, 0.2, 0.11]) * (0.82 + 0.25 * np.sin(s * 5.5 + k))[..., None]
        air = ramp(np.zeros_like(s) + 2, [(0, (1.1, 0.66, 0.44)), (90, (1, 1, 1))]) * (1 - 0.45 * dusk)
        q = rockc * (1 - 0.45 * dusk) * (1 - haze) + air * haze
        c = np.where(m[..., None], q, c)
    dome(c)


def light(dusk=0.0):
    suns([
        ((-0.75, -0.6, 0.5), 3.5 * (1 - 0.72 * dusk), "ffd29a", 1.2),
        ((0.7, -0.75, 0.5), 0.95, "a9c6ff", 30),
        ((0.55, 0.8, 0.35), 1.9 * (1 - 0.3 * dusk), "ffb070", 5),
    ])


def saguaro(p, h=2.6, seed=0, turn=0.0):
    r = random.Random(seed)
    m = mat(r.choice(["4c6b3a", "567545", "46633a"]), 0.75)

    def column(pts, w):
        n = 22
        v, f = [], []
        pts = [V(q) for q in pts]
        for i, q in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            e = d.orthogonal().normalized()
            g = d.cross(e)
            taper = min(1, 0.35 + 3 * (1 - i / (len(pts) - 1)))
            for j in range(n):
                a = 2 * pi * j / n
                rr = w * taper * (1 if j % 2 else 0.8)
                v.append(q + (e * cos(a) + g * sin(a)) * rr)
            if i:
                f += [((i - 1) * n + j, (i - 1) * n + (j + 1) % n, i * n + (j + 1) % n, i * n + j) for j in range(n)]
        f.append(tuple((len(pts) - 1) * n + j for j in range(n)))
        o = mesh(p, v, f, m)
        for q in o.data.polygons:
            q.use_smooth = True

    column([(0, 0, h * k / 11) for k in range(12)], 0.17 * h / 2.6)
    for i in (-1, 1):
        z, q = r.uniform(0.35, 0.55) * h, r.uniform(0.28, 0.42) * h
        x, y = i * cos(turn), i * sin(turn)
        w = 0.34 * h / 2.6
        column([(x * w * k, y * w * k, z - 0.06 * k * (1 - k)) for k in (0.2, 0.6, 1.0)] + [(x * w * 1.15, y * w * 1.15, z + q * k) for k in (0.18, 0.45, 0.75, 0.95, 1.0)], 0.1 * h / 2.6)


def trail(dusk=0.0, near=True, seed=2, plants=True, turn=0.0):
    sky(dusk, turn)
    light(dusk)
    waves = fbm(200, 200, seed, 5, (4, 4), 0.55, False)

    def z(x, y):
        i = np.clip(((x + 45) / 90 * 199), 0, 199).astype(int)
        j = np.clip(((y + 45) / 90 * 199), 0, 199).astype(int)
        far = np.clip((np.hypot(x, y) - 2.6) / 6, 0, 1)
        return waves[j, i] * 0.55 * far + 0.012 * np.sin(x * 5 + y) * np.sin(y * 6) - 0.006

    grid(90, 90, z, mat("bd7a4e", 0.93, grain=5))
    r = random.Random(seed)
    for k in range(70 if near else 26):
        a, d = r.uniform(0, 2 * pi), r.uniform(0.9, 6)
        s = r.uniform(0.03, 0.11)
        rock((d * cos(a), d * sin(a), s * 0.2), (s * 1.5, s * 1.2, s), r.choice(["9a5b3e", "b87a55", "8a5138"]), 100 + k % 9, rot=r.uniform(0, 6))
    if plants:
        for k in range(9):
            a = 0.15 + k * 0.36 + r.uniform(-0.1, 0.1)
            d = r.uniform(6, 15)
            saguaro((d * cos(a), d * sin(a), -0.05), r.uniform(2.2, 3.6), k, r.uniform(0, 3))
        for k in range(11):
            a, d = r.uniform(0.1, 3.05), r.uniform(4.5, 12)
            s = r.uniform(0.7, 1.7)
            rock((d * cos(a), d * sin(a), s * 0.02), (s * 1.6, s * 1.2, s), r.choice(["a65f3f", "b56c47"]), 40 + k, rot=r.uniform(0, 6))
        rng = np.random.default_rng(seed)
        P = []
        for k in range(26):
            a, d = rng.uniform(0, 2 * pi), rng.uniform(2.3, 9)
            P.append(rng.normal(0, 0.09, (60, 2)) + (d * cos(a), d * sin(a)))
        blades(np.concatenate(P), 0.34, 0.12, 0.006, mat("b3a15a", 0.8, light=0.03), seed)


def hiker(hat=True):
    """The day hiker: red checked shirt colour, sand trousers, straw hat, sandy hair."""
    r = cast("npc_a")
    dye(r, ["Outerwear"], "b5352a")
    dye(r, ["Slacks"], "b79a68")
    dye(r, ["Complexion"], "dba27c", 7)
    dye(r, ["Hair roots", "Brows"], "6a4526")
    dye_hair(r, "7d5530")
    tuck_boots(r)
    f = Fit(r)
    f.hat = None
    if hat:
        f.hat = f.mount("Head")
        straw_hat(f.B["Head"] + V((0, 0.005, 0.168)), f.hat)
    f.dots = bites(f, "Right")
    return r, f


def straw_hat(p, par=None):
    o = obj(None, p, par)
    straw = mat("dcb873", 0.75, grain=40)
    n, v, fs = 40, [], []
    for rr, zz in ((0.215, 0.012), (0.205, -0.003), (0.16, -0.012), (0.112, -0.004), (0.108, 0.03), (0.098, 0.085), (0.07, 0.108), (0.0, 0.1)):
        for j in range(n):
            a = 2 * pi * j / n
            v.append((rr * cos(a), rr * 1.13 * sin(a), zz + (0.035 * cos(a) ** 2 if rr > 0.15 else 0)))
    for i in range(7):
        fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    h = mesh((0, 0, 0), v, fs, straw, o)
    for q in h.data.polygons:
        q.use_smooth = True
    h.modifiers.new("s", "SOLIDIFY").thickness = 0.005
    b = pipe([(0.11 * cos(a), 0.124 * sin(a), 0.02) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.012, "3b2a20", o)
    b.data.splines[0].use_cyclic_u = True
    return o


def flask(par=None):
    o = obj(None, (0, 0, 0), par)
    shape_ = box((0, 0, 0), (0.1, 0.035, 0.15), steel("cfd6d9", 0.22), 0.016, o)
    cyl((0, 0, 0.085), 0.014, 0.03, steel("9aa4a9", 0.3), o)
    box((0, 0, -0.01), (0.102, 0.037, 0.07), mat("5a2f1c", 0.6, grain=20), 0.012, o)
    return o
