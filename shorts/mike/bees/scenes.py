"""Pictures for BEE-008. Each scene function returns animate(t, u, name)."""

from yard import *
from natural import Natural
from xray import *
from jet import bubbles

T0 = lambda n, t: t - SHOTS[n][0]
PX = (POOL[0] + POOL[1]) / 2


def fill(p=(0, 0, 1.2), k=1.0):
    """Soft light on faces that turn away from the sun."""
    lamp((p[0] + 1.8, p[1] - 3.0, p[2] + 1.2), 120 * k, "fff1dc", 1.4, p)


def line_path(p0, v, start):
    """Leader moving in a straight line from p0 at velocity v since `start`."""
    p0, v = np.array(p0, "f"), np.array(v, "f")
    return lambda q: p0 + v * np.asarray(q - start)[:, None]


def flap(r, t, k=1.0, rate=15, high=1.35):
    """Both arms beating at the air around the head."""
    for s, i in sides:
        a = t * rate + (1.9 if i > 0 else 0)
        g = at(r, (i * (0.34 + 0.16 * sin(a)) * k, -0.34 - 0.14 * cos(a * 0.9), high + 0.26 * sin(a * 1.1 + 0.6)))
        contact(r, s, g, at(r, (i * 0.75, 0.05, 1.05)), to(r, (i * 0.25, -0.45, 0.85)), to(r, (-i * 0.4, -0.85, 0.1)), 8)


# ---------------------------------------------------------------- before


def quiet(n):
    """Saturday morning."""
    yard(near=(0, -1))
    fill((0, 0, 1.0))
    r, lids = gardener()
    m = mower()
    sw = Swarm(26, 0.03, 5)

    def go(t, u, n):
        T = T0(n, t)
        push(r, m, t, -0.9 + 0.55 * T, 0)
        sw.go(t, tuple(HIVE + V((-0.1, -0.3, 0))), (0.35, 0.35, 0.35))
        cam((-2.6 + 0.5 * u, -8.2 + 0.5 * u, 2.3 - 0.1 * u), (-0.55, 2.0, 1.15), 27, 0, 0.002)

    return go


def push(r, m, t, x, y, speed=0.55, yaw=180):
    """Walking behind the mower toward -Y."""
    y0 = y
    m.location = (0, x, 0)
    gait(r, t, (0, x + 1.32 + speed * t, 0), 0, speed, 1.15, lean=6)
    face(r, t, down=6)
    look(r, 8, 0, 0)
    update()
    for s, i in sides:
        contact(r, s, V((i * 0.15, x + 1.02, 1.0)), at(r, (i * 0.6, 0.05, 1.0)), V((-i * 0.05, -0.95, -0.15)), V((0, -0.1, -1)), 60)


def starting(n):
    """He pulls the cord; the lens finds what is behind the bush."""
    yard(near=(0.3, 0))
    fill((0.3, 0.6, 1.0))
    r, lids = gardener()
    m = mower()
    m.location = (0, 0, 0)
    sw = Swarm(150, 0.06, 5)
    cord = pipe([(0, 0, 0)] * 3, 0.005, "f2f2ee")
    grip_ = cyl((0, 0, 0), 0.014, 0.12, mat("17191c", 0.5))
    puff = Smoke(22, "dfe4e6", 5, 0.9, 0.5)

    def go(t, u, n):
        a = SHOTS[n][0]
        b = when(4, "right")
        pull = smooth(t, a + 0.62, a + 0.86)
        z = smooth(t, b - 0.15, b + 0.55)
        body(r, (-0.22, 0.98, 0), 14, 0.16 - 0.06 * pull, mix(34, 10, pull), 16 * pull, 0.17, 0.12, back=0.1)
        look(r, mix(26, 8, pull), 0, 0)
        face(r, t, Focus=0.4)
        lids.value = 0.1
        update()
        o = V((0.12, 0.2, 0.42))
        h = o.lerp(V((-0.12, 0.98, 1.12)), pull)
        contact(r, "Right", h, at(r, (-0.6, 0.2, 1.05)), V((0.3, -0.7, -0.5)).lerp(V((0.5, -0.6, 0.1)), pull), V((0.2, 0.1, -1)), 72)
        contact(r, "Left", V((0.18, 1.02, 1.0)), at(r, (0.6, 0.1, 1.05)), V((-0.1, -0.9, -0.3)), V((0, -0.1, -1)), 60)
        P = cord.data.splines[0].bezier_points
        for q, k in zip(P, (0, 0.5, 1)):
            q.co = o.lerp(h, k)
        grip_.location = h
        grip_.rotation_euler = (0, pi / 2, 0)
        if t > a + 0.86:
            m.location.z = 0.006 * sin(t * 77)
        puff.go(t, [(0.2, 0.2, 0.35)], (0.7, 0.2, 0), 0.22, 1.5, 0.8 * smooth(t, a + 0.86, a + 1.1), 0.5)
        sw.go(t, tuple(HIVE + V((-0.1, -0.32, 0.0))), (0.28, 0.22, 0.32), share=0.25 + 0.75 * z)
        cam((mix(-1.5, 0.35, z), mix(-4.4, -2.5, z), mix(1.35, 1.65, z)), (mix(-0.05, 1.45, z), mix(0.6, 1.2, z), mix(0.95, 1.36, z)), mix(29, 33, z), 0, 0.0015)
        puff.aim()

    return go


# ---------------------------------------------------------------- the attack


def sting(n):
    """One bee, the back of a neck."""
    r, lids = macro()
    b = Bee(None, 0.34)

    def go(t, u, n):
        k = smooth(u, 0.0, 0.4)
        z = smooth(u, 0.45, 0.65)
        b.root.location = (mix(0.7, 0.05, k), -0.12, mix(1.25, 0.685, k) - 0.02 * z)
        b.root.rotation_euler = (0, rad(mix(20, -14, k) - 26 * z), rad(180 + 12 * (1 - k)))
        b.buzz(t, k > 0.98)
        cam((0.1, -1.75 + 0.2 * u, 0.98), (0.02, 0, 0.70), 40, 4 * sin(t * 40) * (z > 0.2) * (1 - u), 0.002 + 0.006 * (z > 0.3) * (1 - u))

    return go


def macro():
    """A hill of skin under a big lens, garden blurred behind."""
    box((0, 3.4, 1.2), (12, 0.1, 9), mat("86b45a", 0.9, light=0.35))
    for k in range(16):
        rng = random.Random(k)
        ball((rng.uniform(-2.6, 2.6), 3.1, rng.uniform(-0.5, 3.4)), (rng.uniform(0.5, 1.3),) * 3, mat(("a8cf74", "6c9c48", "cfe39a")[k % 3], 0.9, light=0.35))
    lamp((-1.6, -2.4, 2.8), 130, "fff0dc", 1.0, (0, 0, 0.6))
    lamp((1.8, -1.2, 1.8), 60, "cfe4ff", 1.0, (0, 0, 0.6))
    skin = mat("e6ab86", 0.5, grain=26)
    v, f = [], []
    n = 60
    for j in range(n):
        for i in range(n):
            x, y = (i / (n - 1) - 0.5) * 4, (j / (n - 1) - 0.5) * 3
            v.append((x, y, 0.62 - 0.10 * x * x - 0.26 * (y + 0.1) ** 2 + 0.006 * sin(9 * x + 3 * y)))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]
    smooth_(mesh((0, 0, 0), v, f, skin))
    rng = random.Random(5)
    for k in range(60):
        x, y = rng.uniform(-1.2, 1.2), rng.uniform(-0.9, 0.5)
        z = 0.62 - 0.10 * x * x - 0.26 * (y + 0.1) ** 2
        pipe([(x, y, z), (x + 0.03, y, z + 0.06), (x + 0.09, y + 0.01, z + 0.09)], 0.0022, mat("9a6a3c", 0.6))
    return None, None


class Stinger:
    """What the bee leaves behind: barbed shaft, pulsing sac, two pumping muscles."""

    def __init__(self, p, s=1.0):
        r = self.root = obj(None, p)
        r.scale = (s,) * 3
        dark, sac = mat("4a2a16", 0.35), mat("efe0b0", 0.25, light=0.25)
        q = pipe([(0, 0, 0.0), (0.0, 0, -0.12), (0.01, 0, -0.27)], 0.016, dark, r)
        for a, w in zip(q.data.splines[0].bezier_points, (1.2, 0.8, 0.1)):
            a.radius = w
        for k in range(5):
            for i in (-1, 1):
                rod((0, 0, -0.07 - 0.035 * k), (i * 0.022, 0, -0.045 - 0.035 * k), 0.004, dark, r)
        self.sac = smooth_(ball((-0.03, 0, 0.09), (0.15, 0.13, 0.17), sac, r))
        self.mus = [smooth_(ball((i * 0.05, -0.02, 0.02), (0.06, 0.05, 0.09), mat("c9604a", 0.4), r)) for i in (-1, 1)]

    def pulse(self, t, rate=2.4):
        k = max(0, sin(2 * pi * rate * t)) ** 2
        self.sac.scale = (1 - 0.14 * k, 1 - 0.14 * k, 1 + 0.08 * k)
        for m, i in zip(self.mus, (-1, 1)):
            m.scale.x = 1 + 0.35 * k
        return k


def scent(n):
    """The sting stays, and so does a smell: banana."""
    macro()
    s = Stinger((0.0, -0.15, 0.64), 1.0)
    haze = sprites(46, "ffe23a", 4, 1.0, 0.55)
    b = Bee(None, 0.3, False)
    bunch = None
    if n == "banana":
        bunch = obj(None, (0.06, 0.0, 1.42))
        ym, tip = mat("ffd21f", 0.4, light=0.08), mat("5a3d1c", 0.7)
        for k in range(4):
            a = rad(-38 + 25 * k)
            pts = [V((0, 0, 0.0)), V((0.16, 0, -0.14)), V((0.23, 0, -0.36)), V((0.14, 0, -0.56))]
            pts = [Q((0, 0, 1), a - 0.4) @ p + V((0, -0.05 * k, 0)) for p in pts]
            o = pipe([tuple(p) for p in pts], 0.075, ym, bunch)
            for q, w in zip(o.data.splines[0].bezier_points, (0.45, 1.0, 1.0, 0.4)):
                q.radius = w
            o.data.bevel_resolution = 3
            ball(pts[-1], (0.05,) * 3, tip, bunch)
        rod((0, 0, -0.03), (-0.02, 0, 0.12), 0.05, mat("b99a2a", 0.6), bunch)

    def go(t, u, n):
        s.pulse(t)
        b.root.hide_render = False
        b.root.location = (0.35 + 1.3 * u, -0.1, 1.0 + 0.8 * u) if n == "scent" else (9, 0, 0)
        b.root.rotation_euler = (0, rad(-30), 0)
        b.buzz(t)
        g = smooth(u, 0, 0.5) if n == "scent" else 1
        for o, d, a in haze:
            q = (t * 0.55 + a) % 1
            o.location = (0.0 + 0.55 * d.x * q + 0.12 * sin(t * 2 + a * 9), 0.05 + 0.2 * d.y * q, 0.78 + 0.95 * q)
            o.scale = ((0.05 + 0.26 * q) * min(1, (1 - q) * 2.2) * g + 1e-4,) * 3
        if bunch:
            k = spring((t - SHOTS[n][0] + 0.02) * 2.2)
            bunch.scale = (max(1e-3, k),) * 3
            bunch.rotation_euler = (0, rad(6 * sin(t * 5)), rad(24 * u))
        cam((0.12 - 0.1 * u, -2.35 + 0.2 * u, 1.12), (0.02, 0, 0.98), 36, 0, 0.001)
        aim(haze)

    return go


def hive(n):
    """Inside the trunk: every bee gets the message at once, and out they come."""
    yard(near=(1, -1), pool=False)
    fill(tuple(HIVE), 0.7)
    sw = Swarm(700, 0.055, 9)
    wave = [disc(0.93, 1.0, "ffd21f", 2.4, 0) for _ in range(4)]
    glow_ = lamp(tuple(HIVE + V((0, -0.35, 0))), 0, "ffb020", 0.25)

    def go(t, u, n):
        T = T0(n, t)
        a = when(5, "sting here") - 0.05
        k = smooth(t, a - 0.25, a + 0.5)
        p0 = np.array(HIVE + V((0, -0.05, 0)), "f")

        def path(q):  # each bee waits in the hollow, then streams at the lens
            s = np.clip(q - (a - 0.25), 0, None)
            return p0 + np.array((-0.55, -2.6, 0.35), "f") * s[:, None] + np.array((0, 0, 0.5), "f") * np.sin(s * 3)[:, None] * (s[:, None] > 0)

        sw.go(t, path, (0.16 + 0.5 * k, 0.10 + 0.6 * k, 0.24 + 0.4 * k), trail=0.7)
        for i, o in enumerate(wave):
            q = (T * 1.5 - i * 0.25) % 1
            o.location = V((mix(0.5, HIVE.x - 0.05, q), mix(-1.2, HIVE.y - 0.1, q), mix(1.15, HIVE.z, q)))
            o.rotation_euler = (pi / 2, 0, rad(-22))
            s = mix(0.5, 0.26, q)
            o.scale = (s, s, 1)
            o.hide_render = t > a + 0.1
        glow_.data.energy = 30 * k * (0.7 + 0.3 * sin(t * 30))
        cam((0.55 - 0.1 * u, -2.0 - 0.35 * k, 1.5), (HIVE.x - 0.22, HIVE.y, HIVE.z - 0.02), 31, 3 * sin(t * 9) * k, 0.002 + 0.012 * k)

    return go


def swat(n):
    """The dance that makes it worse."""
    yard(near=(0, 0))
    fill((0, 0, 1.3))
    r, lids = gardener()
    yell = Scream(r)
    m = mower()
    m.location = (1.1, -0.5, 0)
    m.rotation_euler.z = rad(40)
    sw = Swarm(1000, 0.05, 4)

    def go(t, u, n):
        big = n == "thousands"
        body(r, (0.02 * sin(t * 9), 0, 0), 10 * sin(t * 5), 0.06 + 0.04 * sin(t * 9), 8 + 6 * sin(t * 7), 18 * sin(t * 6), 0.19, 0.08 * sin(t * 6))
        look(r, 6 * sin(t * 9), 10 * sin(t * 8), 22 * sin(t * 7))
        lids.value = -0.6
        yell.go(0.55 + 0.45 * abs(sin(t * 6)))
        face(r, t)
        update()
        flap(r, t)
        g = mix(0.10, 0.34, u) if not big else mix(0.36, 1.0, smooth(u, 0.0, 0.7))
        w = 0.62 if not big else mix(0.7, 1.35, u)
        sw.go(t, (0, 0.05, 1.35), (w, w, w * 0.72), share=g, avoid=(tuple(joint(r, "Head") + V((0, -0.1, 0.08))), 0.17))
        if big:
            cam((0.5 - 0.3 * u, -3.6 - 1.2 * u, 1.25 + 0.4 * u), (0.0, 0.2, 1.25), 30, 4 * sin(t * 4), 0.008)
        else:
            cam((-0.55 + 0.3 * u, -3.1 + 0.2 * u, 1.4), (0.0, 0, 1.28), 31, 3 * sin(t * 7), 0.008)

    return go


def dives(n):
    """Off the edge, swarm and all."""
    yard(near=(-1.5, 0))
    fill((PX, 0, 1.0))
    r, lids = gardener()
    yell = Scream(r)
    sw = Swarm(800, 0.036, 4)
    sp = Spray(130)
    y0 = -2.2

    def go(t, u, n):
        T = T0(n, t)
        jump, land = 0.38, 0.95
        E = V((PX + 0.3, POOL[2] - 0.35, 0))
        if T < jump:
            gait(r, T, (E.x, E.y - 3.4 * jump, 0), 180, 3.4, 0.5, True, 0.15, 10)
            look(r, 0, 0, 0)
            p = E + V((0, -3.4 * (jump - T), 1.3))
        else:
            q = clamp((T - jump) / (land - jump))
            p = V((E.x, E.y + 2.3 * q, 1.3 + 0.85 * sin(pi * q * 0.72) - 1.5 * q * q))
            fling(r, p, mix(10, 72, q), 180, 0, t, 0.35, 0.8, 0.9)
            if T > land:
                r.location.z -= 9 * (T - land)
            look(r, -10, 0, 0)
        lids.value = -0.6
        yell.go(1)
        face(r, t)
        update()
        hit_ = V((E.x, E.y + 2.35, WATER))
        sp.go(T - land + 0.03, hit_, 1.0)
        lead = lambda q: np.stack([np.full_like(q, E.x), np.clip(E.y - 3.4 * (jump - (q - SHOTS[n][0])), -9, E.y + 2.4), np.full_like(q, 1.45)], 1)
        sw.go(t, lead, (0.55, 0.6, 0.42), trail=0.5, share=1, floor=0.25)
        cam((POOL[0] - 0.6 + 0.4 * u, 4.6 - 0.4 * u, 1.35), (PX + 0.1, 0.6 + 0.9 * u, 0.85 - 0.2 * u), 28, 3 * sin(t * 5), 0.006 + 0.02 * (T > land))
        sp.aim()

    return go


def floating(r, p, t, tilt=0, spread_=0.8, hold=1.0):
    """Hanging in the water, cheeks full."""
    fling(r, p, tilt, 0, 4 * sin(t * 2), t * 0.28, 0.25, 0.5, 0.35)
    for s, i in sides:
        w = sin(t * 3 + i)
        point(r, s + "Arm", (i, -0.15, 0.15 * w - 0.1))
        point(r, s + "ForeArm", (i * 0.75, -0.35, 0.35 + 0.35 * w))
        curl(r, s, 6)


def under(n):
    """Ten, twenty, thirty. Out of air."""
    deep()
    r, lids = gardener(False)
    yell = Scream(r)
    bub = bubbles(70, ((-1.4, 1.4), (-0.6, 2.4), (-2.0, 0)), 3, (0.008, 0.03))
    own = sprites(1, "ffffff", 2)
    sw = Swarm(700, 0.10, 6, 0.0)
    ring = [smooth_(ball((0, 0, 0), (1, 1, 1), clear("d9f4ff", 0.6, 0.1, 0.5))) for _ in range(26)]
    lamp((0.0, -2.2, -0.5), 20, "ffe9d6", 0.8, (0, 0, -0.7))

    def go(t, u, n):
        if n == "count":
            a, b, c = when(5, "ten"), when(5, "twenty"), when(5, "thirty")
            tire = smooth(t, b, c + 0.4)
            floating(r, (0, 0.1, -0.82 + 0.03 * sin(t * 2)), t)
            look(r, -18 - 8 * tire, 8 * sin(t * 3) * tire, 0)
            lids.value = -0.4 - 0.4 * tire
            yell.go(0)
            face(r, t)
            update()
            for s, i in sides:  # both hands clamped over the mouth
                w = joint(r, "Spine2")
                contact(r, s, mouth(r, (i * 0.035, -0.035 - 0.02 * (i > 0), -0.085)), w + V((i * 0.55, -0.28, -0.1)), V((-i * 1.0, -0.05, 0.28)), V((0, 1, 0.05)), 8)
            cam((0.25 - 0.25 * u, -2.45 + 0.65 * u, -0.92), (0, 0.1, -0.56), 32, 4 * sin(t * 1.7), 0.003)
        else:  # air: up he goes
            floating(r, (0, 0.1, mix(-1.05, -0.42, smooth(u, 0.05, 0.95))), t * 1.6)
            for s, i in sides:
                point(r, s + "Arm", (i * 0.4, -0.2, 0.9))
                point(r, s + "ForeArm", (i * 0.1, -0.25, 1))
            look(r, -34, 0, 0)
            lids.value = -0.9
            yell.go(0.2)
            face(r, t)
            update()
            cam((0.35, -2.3 + 0.1 * u, -1.75), (0, 0.15, -0.35), 27, 5 * sin(t * 4), 0.008)
        lip = mouth(r, (0, -0.02, 0))
        for k, o in enumerate(ring):
            q = (t * 0.9 + k / 26) % 1
            o.location = lip + V((0.10 * sin(k * 2.3) * q, -0.03 + 0.06 * cos(k * 1.7) * q, 1.1 * q))
            s = (0.012 + 0.03 * ((k * 0.37) % 1)) * (0.5 + q)
            o.scale = (s, s, s * 0.8)
            o.hide_render = o.location.z > -0.02
        bub(t, -0.03)
        sw.go(t, (0, 0.3, 0.34), (1.3, 1.1, 0.16), floor=0.06)

    return go


def hover(n):
    """Above: they hang over the one spot. Below: a dark shape."""
    yard(near=(-1, -3))
    fill((PX, 1.8, 0.4), 0.8)
    sw = Swarm(900, 0.036, 4)
    shade = [ball((PX + 0.05, 1.9, WATER - 0.35), (0.55, 1.5, 0.2), mat("1f4a5c", 0.6)), ball((PX + 0.05, 1.05, WATER - 0.33), (0.26, 0.3, 0.2), mat("1f4a5c", 0.6))]
    rings = [disc(0.95, 1.0, "e9fbff", 0.7, WATER + 0.012) for _ in range(4)]

    def go(t, u, n):
        for k, o in enumerate(rings):
            q = (t * 0.6 + k / 4) % 1
            o.location.x, o.location.y = PX, 1.6
            o.scale = (0.3 + 1.2 * q,) * 2 + (1,)
            o.hide_render = q > 0.9
        for i, o in enumerate(shade):
            o.location.x = PX + 0.05 + 0.03 * sin(t * 3 + i)
        sw.go(t, (PX, 1.7, 0.62), (0.75, 0.8, 0.34), floor=0.06)
        cam((PX - 1.3 + 0.4 * u, -3.0 + 0.3 * u, 1.75), (PX, 1.7, 0.30), 31, 0, 0.003)

    return go


def cap_left(n):
    """A red cap going round on still water."""
    yard(near=(-1, -3))
    fill((PX, 1.8, 0.2), 0.6)
    c = obj(None, (PX, 1.6, WATER))
    c.scale = (1.5,) * 3
    parts(c, V((0, 0, -0.10)))
    sw = Swarm(60, 0.05, 4)
    rings = [disc(0.96, 1.0, "e9fbff", 0.6, WATER + 0.012) for _ in range(3)]

    def go(t, u, n):
        c.location = (PX + 0.06 * u, 1.6, WATER - 0.02 + 0.012 * sin(t * 3))
        c.rotation_euler = (rad(5 * sin(t * 2)), rad(6 * sin(t * 1.6)), 0.6 + 0.7 * u)
        for k, o in enumerate(rings):
            q = (t * 0.4 + k / 3) % 1
            o.location.x, o.location.y = c.location.x, c.location.y
            o.scale = (0.16 + 0.7 * q,) * 2 + (1,)
        sw.go(t, (PX, 2.0, 1.0 + 0.6 * u), (0.9, 0.9, 0.4), floor=0.2)
        cam((PX - 0.3, 0.1 - 0.12 * u, 0.72), (PX + 0.03, 1.62, -0.02), 34, 0, 0.0012)

    return go


# ---------------------------------------------------------------- gag


def duck(n):
    """Beekeeper's hat, veil, not a care in the world."""
    studio("7a3fc0", "5a2a9c")
    lamp((0.8, -2.6, 1.8), 110, "fff0d8", 0.9, (0, 0, 0.8))
    water_ = cyl((0, 0.2, 0.14), 1.55, 0.28, mat("35b9dc", 0.12, light=0.12))
    for R, z in ((1.6, 0.16),):
        p = pipe([(R * cos(a), 0.2 + R * sin(a), z) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.16, mat("ff6f91", 0.3))
        p.data.splines[0].use_cyclic_u = True
        p.data.bevel_resolution = 4
    b = obj(None, (0, 0.1, 0.30))
    b.scale = (1.15,) * 3
    yel, org, dark = mat("ffd21f", 0.22), mat("ff7a1f", 0.3), mat("16120e", 0.15)
    smooth_(ball((0, 0, 0.18), (0.92, 0.66, 0.54), yel, b))
    o = smooth_(ball((0.42, 0, 0.36), (0.36, 0.3, 0.26), yel, b))
    o.rotation_euler.y = rad(-38)
    for i in (-1, 1):
        o = smooth_(ball((0.08, i * 0.31, 0.22), (0.5, 0.13, 0.3), mat("f5bd10", 0.25), b))
        o.rotation_euler.y = rad(-12)
    h = obj(None, (-0.24, 0, 0.62), b)
    smooth_(ball((0, 0, 0), (0.5, 0.48, 0.46), yel, h))
    o = smooth_(ball((-0.28, 0, -0.03), (0.24, 0.25, 0.07), org, h))
    o = smooth_(ball((-0.26, 0, -0.065), (0.18, 0.2, 0.05), mat("d85a10", 0.3), h))
    for i in (-1, 1):
        smooth_(ball((-0.17, i * 0.135, 0.07), (0.1, 0.09, 0.13), mat("ffffff", 0.2), h))
        smooth_(ball((-0.205, i * 0.15, 0.07), (0.05, 0.055, 0.08), dark, h))
        ball((-0.228, i * 0.145, 0.098), (0.016, 0.018, 0.024), mat("ffffff", 0.2, light=1.4), h)
    straw = mat("e8c77a", 0.8, grain=60)
    hat = obj(None, (0.02, 0, 0.17), h)
    cyl((0, 0, 0.02), 0.46, 0.025, straw, hat)
    smooth_(ball((0, 0, 0.05), (0.46, 0.46, 0.3), straw, hat))
    cyl((0, 0, 0.05), 0.236, 0.05, mat("d8352a", 0.6), hat)
    # Veil: fine threads hanging from the brim.
    net = clear("f4f4f0", 0.5, 0.5, 0.1)
    for k in range(40):
        a = 2 * pi * k / 40
        pipe([(0.44 * cos(a), 0.44 * sin(a), 0.01), (0.45 * cos(a), 0.45 * sin(a), -0.22), (0.36 * cos(a), 0.36 * sin(a), -0.42)], 0.0032, net, hat)
    for z, R in ((-0.08, 0.448), (-0.17, 0.452), (-0.26, 0.44), (-0.34, 0.41), (-0.42, 0.36)):
        p = pipe([(R * cos(a), R * sin(a), z) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.0032, net, hat)
        p.data.splines[0].use_cyclic_u = True
    glasses_ = obj(None, (1.0, -0.3, 0.42))
    cyl((0, 0, 0), 0.075, 0.2, clear("ffd9a0", 0.55, 0.05), glasses_)
    cyl((0, 0, 0.02), 0.066, 0.15, mat("ff8a3a", 0.2), glasses_)
    rod((0.02, 0, 0.0), (0.09, 0, 0.24), 0.009, mat("ffffff", 0.4), glasses_)
    ball((-0.03, 0, 0.11), (0.09, 0.03, 0.09), mat("ffb52e", 0.4), glasses_)
    bees_ = [Bee(None, 0.16, False) for _ in range(7)]
    rings = [disc(0.96, 1.0, "d9f8ff", 0.5, 0.285) for _ in range(3)]

    def go(t, u, n):
        b.location.z = 0.30 + 0.022 * sin(t * 3.2)
        b.rotation_euler = (rad(3 * sin(t * 2.6)), rad(3 * sin(t * 3.2)), rad(52 + 7 * sin(t * 1.5)))
        h.rotation_euler = (0, rad(5 * sin(t * 4)), rad(-10 + 24 * smooth(u, 0.4, 0.6)))
        glasses_.location.z = 0.40 + 0.02 * sin(t * 3 + 1)
        for k, o in enumerate(rings):
            q = (t * 0.6 + k / 3) % 1
            o.location.x, o.location.y = 0, 0.1
            o.scale = (0.5 + 0.9 * q,) * 2 + (1,)
        for k, a in enumerate(bees_):
            w = t * (1.5 + 0.13 * k) + k * 0.9
            hop = 0.05 * abs(sin(t * 7 + k))
            R = 0.92 + 0.1 * sin(k * 2.2) + hop
            a.root.location = (R * cos(w), 0.1 + 0.62 * R * sin(w), 1.18 + 0.26 * sin(k * 1.7 + t * 1.3))
            a.root.rotation_euler = (0, 0, w + pi / 2)
            a.buzz(t)
        cam((-0.35 + 0.3 * u, -4.2 + 0.3 * u, 1.55), (0.0, 0, 0.78), 34, 0, 0.001)

    return go


SCENE = {}
for f_, names in (
    (quiet, "yard"), (starting, "mower"), (sting, "sting"), (scent, "scent banana"), (hive, "hive"), (swat, "swat thousands"), (dives, "dives"),
    (under, "count air"), (hover, "still"), (cap_left, "glasses"), (duck, "duck"),
):
    for k_ in names.split():
        SCENE[k_] = f_


def going_home(n):
    import home

    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


for k_ in "porch react chase catch hug".split():
    SCENE[k_] = going_home

from reframe import reframed

# Room for the Shorts app's buttons: see cap.py
FRAME = {"swat": (0.88, 110), "thousands": (0.9, 60), "hero": (0.88, 110), "go": (0.9, 90), "back": (0.86, 120), "yards": (0.9, 70), "shut": (0.92, 70), "line": (0.92, 70), "swarm": (0.92, 60)}


def build(n):
    go = compose(n)
    return reframed(go, *FRAME[n]) if n in FRAME else go


def compose(n):
    import xscenes, kickoff

    if n in kickoff.NEW:
        return Natural(kickoff.NEW[n](n))
    if n in xscenes.NEW:
        go = xscenes.NEW[n](n)
        return go if n in xscenes.SCANS else Natural(go)
    return Natural(SCENE[n](n))
