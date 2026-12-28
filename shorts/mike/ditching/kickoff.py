"""The first five seconds of DIT-005: crash, wall of water, tumble, ceiling, still. (third cut, louder)"""

from scenes import *
from kick import *


def foamwall(items, y, u, t, top=2.0):
    """Broken white water filling the tube from wall to wall."""
    for o, d, a in items:
        b = (a * 7.3) % 1
        back = abs(d.y) * 0.55
        lip = 0.22 * sin(d.x * 3 + t * 21)
        o.location = (max(-1.6, min(1.6, d.x * 0.85)), y + back + lip, 0.08 + top * b * (0.75 + 0.25 * sin(t * 17 + a * 9)))
        s = 0.13 + 0.24 * a
        o.scale = (s, s, s)


def luggage():
    return [box((0, 0, 0), d, mat(c, 0.5), 0.045) for d, c in (((0.42, 0.24, 0.3), "b5432e"), ((0.34, 0.2, 0.44), "2f7f6a"), ((0.24, 0.12, 0.34), "e0b030"), ((0.3, 0.02, 0.2), "f1efe6"), ((0.4, 0.22, 0.28), "7a4fa0"))]


def slam(n):
    """Nose first into the sea, right beside the lens."""
    sea_sky("storm")
    r, pods = airliner()
    sea = ocean(chop=0.17)
    spray = sprites(260, "f2fafc", 6, 1.0, 0.85)
    smoke = sprites(80, "3a3e44", 9, 0.9, 0.7)
    fire = sprites(70, "ff9a38", 4, 3.6, 0.9)
    lamps = [lamp((0.5, 0, 0.1), 60, "ff8a3a", 0.3, par=e) for e, _ in pods]
    hit_ = 0.25

    def go(t, u, n):
        k = clamp(t / hit_)
        q = max(0, t - hit_)
        e = out(q / 0.4, 2)
        x, z = mix(1.5, 0.0, k) - 1.4 * e, mix(1.75, 0.34, k**1.15) - 0.1 * sin(pi * clamp(q / 0.3)) + 0.12 * e
        r.location = (x, 0.35, z)
        r.rotation_euler = (rad(mix(-17, -7, k) + 11 * sin(q * 17) * (q > 0)), rad(mix(-13, -9, k) + 17 * e), rad(-4 + 7 * e))
        for _, fan in pods:
            fan.rotation_euler.x = t * 31
        sea(t, (-t * 5, 0))
        update()
        for g, reach, size in ((smoke, 3.4, 0.62), (fire, 1.3, 0.4)):
            for j, (o, d, a) in enumerate(g):
                f = (t * 3.1 + a) % 1
                o.location = pods[j % 2][0].matrix_world @ V((0.4 + reach * f, 0.07 * d.y * (1 + 4 * f), 0.07 * d.z * (1 + 4 * f) + 0.5 * f * (reach > 1)))
                s = 0.08 + size * (f if reach > 1 else (1 - f) * 0.8)
                o.scale = (s,) * 3
        for j, l in enumerate(lamps):
            l.data.energy = 70 + 40 * sin(t * 61 + j)
        for j, (o, d, a) in enumerate(spray):
            i = 1 if j % 2 else -1
            f = (j * 0.618) % 1
            p = clamp((q - 0.10 * a) / 0.38)
            rise = (0.7 + 1.1 * abs(d.z)) * (1.15 - 0.5 * f)
            o.location = (-3.6 + 0.2 - 1.5 * e + 4.2 * f - 3.3 * p * (1 - f) * (0.4 + a), 0.35 + i * (0.3 + 2.3 * p * (0.3 + 0.5 * abs(d.y))), 0.05 + rise * 3.4 * p * (1 - 0.45 * p))
            s = (0.1 + 0.75 * p) * (0.5 + 0.8 * a)
            o.scale = (s,) * 3 if p > 0.01 else (0.001,) * 3
        cam((-6.0 - 0.2 * k, -2.5 + 0.2 * u, 0.55 + 0.25 * e), (mix(-0.9, -2.1, k), 0.2, mix(1.35, 0.95, k)), 27, mix(13, -7, k) + 5 * sin(q * 24) * (q > 0), 0.012 + 0.05 * math.exp(-q * 7) * (q > 0))
        aim(spray), aim(smoke), aim(fire)

    return go


def burst(n):
    """He runs from a wall of water and pulls the tab. The vest goes off like a bomb."""
    cabin(range(-2, 9), power=0.6, outside="3c88a8", bins_open=((1, 1), (-1, 3)))
    r, lids, v = traveller()
    v.key.slider_max = 1.6
    yell = Scream(r)
    foam = sprites(300, "f4fcff", 4, 1.5, 1.0)
    body_ = sprites(150, "4fb2cf", 14, 1.0, 1.0)
    level = surface("2f86a6", 0.62, 1.0, 7)
    bags = luggage()
    white = mat("e6f7fb", 0.15, light=0.4)
    rng = random.Random(8)
    drops = [(smooth_(ball((0, 0, 0), (1, 1, 1), white)), rng.uniform(-1, 1), rng.random(), rng.uniform(0.5, 1.4), rng.uniform(0.004, 0.011)) for _ in range(150)]
    key = lamp((0.5, 0, 1.9), 55, "ffe2ba", 0.7, (0, 1, 1.2))
    lamp((0, 5, 1.7), 60, "bfe6ff", 0.8, (0, 2, 1.0))
    puff = sprites(34, "ffffff", 11, 1.0, 0.7)

    def go(t, u, n):
        T = t - SHOTS[n][0]
        y0, v0 = 3.7, 2.7
        y = y0 - v0 * T
        gait(r, T, (0.02, y0, 0), 0, v0, 0.4, True, 0.1, 8)
        pop = T - 0.36
        k = 0 if pop < 0 else spring(pop / 0.34, 0.75, 2.6)
        look(r, 6 - 20 * clamp(pop * 9), 9 * sin(t * 17), 16 * sin(t * 13) * (pop > 0))
        lids.value = -0.95
        yell.go(0.7 + 0.3 * clamp(pop * 12) + 0.1 * sin(t * 40))
        face(r, t)
        shrug(r, Left=clamp(k), Right=clamp(k))
        update()
        v.fill(max(0, k))
        if pop < 0:
            pull(r, v, "Right", smooth(T, 0.12, 0.32), 0.14, 0.05)
        for s, i in sides:
            if pop >= 0 or s == "Left":
                w = sin(t * 21 + i)
                contact(r, s, at(r, (i * 0.56, -0.24 - 0.12 * w, 1.5 + 0.2 * sin(t * 21 + 2 * i))), at(r, (i * 0.8, 0.1, 1.2)), to(r, (i * 0.35, -0.45, 0.85)), to(r, (0, -1, 0)), 8)
        for j, (o, d, a) in enumerate(puff):
            p = clamp(pop / 0.26)
            c = at(r, (0, -0.24, 1.32))
            o.location = c + V((d.x, d.y - 0.6, d.z)) * 0.42 * out(p)
            s = 0.13 * sin(pi * p) * (0.5 + a) + 1e-3
            o.scale = (s,) * 3
        edge = mix(y + 1.25, y + 0.36, smooth(u, 0, 0.8))
        foamwall(foam, edge, u, t)
        for o, d, a in body_:  # the green water behind the crest
            o.location = (max(-1.6, min(1.6, d.x)), edge + 0.75 + 0.3 * abs(d.y), 0.1 + 1.95 * ((a * 5.1) % 1))
            o.scale = (0.42 + 0.2 * a,) * 3
        level(0.2 + 0.14 * u, t * 1.6, 0.06)
        for o, x, a, sp, rad_ in drops:
            q = (t * 2.3 + a) % 1
            o.location = (x * 1.2 * (0.6 + 0.5 * q), edge - 2.6 * q * sp, 0.6 + 1.0 * a + 1.1 * q - 1.9 * q * q)
            o.scale = (rad_, rad_ * 2.4, rad_)
        for j, o in enumerate(bags):
            q = clamp((T - 0.1 * j + 0.12) / 0.62)
            i = (-1) ** j
            o.location = (i * mix(1.0, 0.42 + 0.12 * j, q), edge + 0.6 - 3.6 * q, 1.75 + 0.55 * sin(pi * q) - 0.95 * q)
            o.rotation_euler = (t * 7 + j, t * 5 + 2 * j, t * 4)
        key.location = (0.5, y - 1.5, 1.9)
        cam((0.12 - 0.22 * u, y - 1.95 + 0.42 * smooth(u, 0.4, 0.6), 1.12 + 0.1 * u), (0, y, 1.4), 22, 10 * sin(t * 8.5), 0.03)
        aim(foam), aim(puff), aim(body_)

    return go


def swept(n):
    """The wave has him: head over heels down the aisle, straight at the lens."""
    cabin(range(-2, 7), dark=True, outside="1d6f8f")
    blue_room(2.2)
    lamp((0.3, 0.2, 1.8), 34, "d9f6ff", 0.6, (0, 1.6, 1.1))
    r, lids, v = traveller()
    yell = Scream(r)
    foam = sprites(210, "d9f3fa", 4, 0.8, 0.5)
    bub = bubbles(110, seed=5, box_=((-1.2, 1.2), (-0.6, 3.6), (0.1, 2.0)), r=(0.008, 0.034))
    bags = luggage()

    def go(t, u, n):
        k = u**0.85
        v.fill(1)
        y = mix(2.7, 0.55, k)
        fling(r, (0.22 * sin(u * 7), y, 1.32 + 0.1 * sin(u * 9)), 20 + 385 * k, 14 * sin(u * 6), 28 * sin(u * 5), t, 0.75, 1.0)
        look(r, -10, 0, 22 * sin(t * 12))
        lids.value = -0.9
        yell.go(1)
        face(r, t)
        bub(t * 2.4)
        for o, d, a in foam:
            f = (t * 2.1 + a) % 1
            ang = d.x * 3
            rr = 0.35 + 0.75 * ((a * 5.7) % 1)
            o.location = (rr * 1.25 * cos(ang + 3.4 * f), 5.2 - 6.4 * f, 1.08 + rr * 0.95 * sin(ang + 3.4 * f))
            s = 0.045 + 0.15 * ((a * 3.1) % 1)
            o.scale = (s, s, s)
        for j, o in enumerate(bags):
            f = clamp(u * 1.35 - 0.1 * j)
            o.location = ((-0.75, 0.8, -0.6, 0.45, 0.7)[j], mix(4.4, -0.9, f), (1.5, 0.95, 0.7, 1.7, 1.55)[j])
            o.rotation_euler = (t * 6 + j, t * 4, t * 5 + j)
        cam((0.08 * sin(t * 9), -1.15, 1.5), (0, 1.5, 1.32), 22, -34 + 72 * k, 0.025)
        aim(foam)

    return go


def bang(n):
    """Up like a cork, into the ceiling."""
    cabin(range(-1, 6), dark=True, outside="1d6f8f")
    blue_room(1.7)
    lamp((0.2, -0.5, 0.9), 22, "d9f6ff", 0.4, (0, 0.9, 1.6))
    r, lids, v = traveller()
    yell = Scream(r)
    bub = bubbles(90, seed=5, box_=((-1.1, 1.1), (-0.3, 2.6), (0.1, 2.0)))
    jet = sprites(70, "e6f8fd", 5, 0.9, 0.65)
    bags = luggage()
    knock = 0.17

    def go(t, u, n):
        T = t - SHOTS[n][0]
        q = T - knock
        rise = clamp(T / knock) ** 1.6
        z = mix(0.75, 1.68, rise) - (0.10 * abs(sin(q * 15)) * math.exp(-q * 6) if q > 0 else 0)
        v.fill(1)
        afloat(r, (0.05 * sin(t * 9), 1.0, z), 26 + 8 * sin(t * 12), 10 * sin(t * 9), 9 * sin(t * 11), t * 1.7, 1.6)
        look(r, (-26 if q < 0 else 2) + 9 * sin(t * 15), 14 * sin(t * 17), 26 * sin(t * 14))
        lids.value = -0.95
        yell.go(1 - 0.5 * clamp((q - 0.2) * 4))
        face(r, t)
        update()
        for s, i in sides:
            if q > 0:
                claw(r, t * 1.5, i, s)
            else:
                contact(r, s, at(r, (i * 0.42, -0.2, 1.72)), at(r, (i * 0.7, 0.1, 1.2)), to(r, (i * 0.2, -0.2, 0.95)), to(r, (0, -1, 0.1)), 10)
        bub(t * 1.8)
        head = joint(r, "Head")
        for o, d, a in jet:
            f = clamp((T + 0.06) * 2.6 - 0.35 * a)
            p = clamp((q - 0.05 * a) / 0.35)
            low_ = V((0.45 * d.x * (0.3 + f), 1.0 + 0.3 * d.y, z - 0.5 - 0.9 * f * a))
            flat_ = V((head.x + 0.8 * d.x * out(p), head.y + 0.55 * d.y * out(p), 2.03 - 0.25 * a * p))
            o.location = low_ if j_(a) else flat_
            s = (0.13 * (1 - f) if j_(a) else 0.17 * (1 - p) * (q > 0)) * (0.5 + a) + 1e-3
            o.scale = (s,) * 3
        for j, o in enumerate(bags):
            zz = mix((0.3, 0.5, 0.2, 0.7, 0.4)[j], (1.72, 1.9, 1.6, 2.0, 1.8)[j], out((T - 0.04 * j) / 0.4))
            o.location = ((-0.82, 0.8, -0.55, 0.5, 0.9)[j], (1.3, 0.75, 0.35, 1.9, 1.7)[j], zz)
            o.rotation_euler = (t * 2 + j, t * 2.6, t + j)
        c = out((T - knock) / 0.3)
        cam((-0.1 + 0.05 * u, mix(-0.85, -0.45, c), mix(1.0, 1.36, c)), (0, 0.95, mix(1.38, 1.68, c)), mix(20, 24, c), mix(-22, 9, u) + 4 * sin(t * 23), 0.012 + 0.05 * math.exp(-max(0, q) * 8) * (q > 0))
        aim(jet)

    return go


def j_(a):
    return a < 0.45


def limp(n):
    """The lens tears backwards down the aisle; he hangs there, smaller and smaller."""
    cabin(range(-4, 6), dark=True, outside="1d6f8f")
    lights = [lamp((0, -0.6, 2.0), 0, "8fe0ff", 1.6, (0, 1.2, 0.6)), lamp((-1.1, -1.3, 1.4), 0, "6fc3ea", 1.0, (0, 0.8, 1.2)), lamp((0.0, 2.6, 1.9), 0, "bff0ff", 0.7, (0, 0.9, 1.3))]
    r, lids, v = traveller()
    bub = bubbles(120, seed=9, box_=((-0.9, 0.9), (-3.2, 2.6), (0.1, 2.0)))
    bags = luggage()

    def go(t, u, n):
        k = smooth(u, 0, 0.22)
        c = out(u / 1.05, 2.4)
        v.fill(1)
        afloat(r, (0.02, 1.05, 1.66 + 0.02 * sin(t * 3)), 26 - 6 * u, 26 * u, 7 * sin(t * 2.2), t, 0.35 * (1 - k))
        look(r, 14 * k, 16 * k, 5)
        lids.value = mix(-0.6, 1.6, k)
        face(r, t, OpenMouth=0.12, Pain=0.1)
        for s, i in sides:
            point(r, s + "Arm", (i * mix(0.9, 0.6, k), -0.25, mix(0.6, -0.4, k)))
            point(r, s + "ForeArm", (i * mix(0.5, 0.4, k), -0.3, mix(0.9, -0.8, k)))
            curl(r, s, 24)
        bub(t)
        dip = 0.25 if 0.18 < u < 0.27 or 0.46 < u < 0.52 else 1  # two dips only: no strobing
        for l, e in zip(lights, (75, 42, 60)):
            l.data.energy = e * dip * mix(1.15, 0.7, u)
        for j, o in enumerate(bags):
            o.location = ((-0.72, 0.7, -0.5, 0.42, 0.62)[j], (0.1, -0.8, -1.7, 0.4, -2.3)[j], (1.5, 0.95, 1.65, 1.8, 1.4)[j] + 0.05 * sin(t * 2 + j))
            o.rotation_euler = (t * 0.9 + j, t * 0.7 + 2 * j, t * 0.8)
        cam((0.12 * sin(u * 4), mix(0.05, -2.55, c), mix(1.62, 1.28, c)), (0.0, 1.05, mix(1.78, 1.42, c)), mix(22, 26, c), mix(-26, 5, c), 0.004)

    return go


def notin(n):
    """Crash zoom from the whole section to the vest."""
    go_ = cutaway("cross")

    def go(t, u, n):
        go_(t, u, n)
        T = t - SHOTS[n][0]
        k = spring(T / 0.42, 0.25, 1.6)
        cam((0.9 * (1 - k) - 0.1, mix(-7.6, -2.9, k), mix(1.9, 1.3, k)), (-0.05, 0, mix(1.0, 1.12, k)), 42 + 5 * u, mix(-16, 4, k) - 5 * u, 0.002)

    return go


NEW = {f.__name__: f for f in (slam, burst, swept, bang, limp, notin)}
