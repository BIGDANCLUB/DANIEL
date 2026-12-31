"""The loud four seconds that open BEE-008. Four shots: chased, jumping, breathing bees, still. One clear picture each."""

from scenes import *


def swarm(n):
    """The mower is still roaring; the tree empties at him."""
    yard(near=(0, -1), pool=False)
    fill((0, 0, 1.3), 1.1)
    r, lids = gardener()
    yell = Scream(r)
    m = mower()
    sw = Swarm(1500, 0.060, 4)
    puff = Smoke(16, "e6e4dc", 5, 0.9, 0.4)

    def go(t, u, n):
        T = T0(n, t)
        gait(r, T, (0.1, 0.9, 0), 8, 5.0, 0.42, True, 0.35, 8)
        p = V(r.location)
        look(r, -4, 6 * sin(t * 14), 12 * sin(t * 10))
        lids.value = -0.9
        yell.go(1)
        face(r, t)
        update()
        flap(r, t, 1.0, 16, 1.35)
        m.location = (-1.5 - 0.3 * u, mix(0.9, 0.7, u), 0.05 * abs(sin(t * 20)))
        m.rotation_euler = (0, 0, rad(30 + 10 * u))
        a, y = SHOTS[n][0], p.y
        H = np.array(HIVE + V((0, -0.2, 0)), "f")
        E = np.array((p.x, y + 0.1, 1.45), "f")

        def path(q):  # a rope of bees from the hollow to his head
            s = np.clip((t - q) / 0.6, 0, 1)[:, None]
            return E * (1 - s) + H * s + np.array((0, 0, 0.35), "f") * np.sin(pi * s)

        sw.go(t, path, (0.55, 0.55, 0.5), trail=0.6, avoid=[(tuple(joint(r, "Head") + V((0, -0.1 - 0.35 * k, 0.05))), 0.25) for k in range(4)])
        puff.go(t, [tuple(m.location + V((0, 0, 0.3)))], (-0.6, 1.6, 0.5), 0.2, 0.9)
        cam((p.x - 0.45 + 0.25 * u, y - mix(2.75, 2.2, u), 1.25), (p.x + 0.02, y, mix(1.22, 1.34, u)), 29, mix(-2, 2, u), 0.010)
        puff.aim()

    return go


def dive(n):
    """Whole body at the water, swarm behind."""
    yard(near=(-1.5, -1))
    fill((PX, 1.0, 0.8), 1.2)
    r, lids = gardener()
    yell = Scream(r)
    sw = Swarm(1000, 0.05, 4)
    sp = Spray(110, 4, (0.012, 0.030), (1.8, 4.2), (0.9, 3.2), 0.32)
    lid = r["cap"]

    def go(t, u, n):
        T = T0(n, t)
        land = 0.60
        q = clamp(T / land)
        y = mix(-1.7, 1.2, q)
        z = 1.35 + 0.35 * sin(pi * min(1, q * 0.9)) - 1.35 * q * q
        fling(r, (PX, y, z - 7 * max(0, T - land)), mix(38, 86, q), 180, 8 * sin(T * 16), t, 0.2, 1.0, 1.3)
        look(r, -26, 0, 0)
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        update()
        sp.go(T - land + 0.04, V((PX, 1.35, WATER)), 1.15)
        a = SHOTS[n][0]
        sw.go(t, lambda w: np.stack([np.full_like(w, PX), np.clip(-2.2 + 8.0 * (w - a), -6, 1.3), np.full_like(w, 1.5)], 1), (0.7, 0.8, 0.5), trail=0.35, floor=0.2)
        cam((PX - 1.2 + 0.3 * u, 4.1 - 0.2 * u, 0.62 + 0.2 * u), (PX, mix(0.0, 0.9, u), mix(1.12, 0.62, u)), 30, mix(3, -2, u), 0.006 + 0.03 * (0 < T - land < 0.12))
        sp.aim()

    return go


def gulp(n):
    """Up for air, straight into them."""
    yard(near=(-1, -3), tall=False)
    fill((PX, 1.5, 0.6), 1.2)
    r, lids = gardener(False)
    yell = Scream(r)
    sw = Swarm(600, 0.034, 8)
    sp = Spray(60, 9, (0.01, 0.022), (1.6, 3.4), (1.2, 2.6), 0.5)
    foam = [disc(0.95, 1.0, "f2fcff", 0.8, WATER + 0.012) for _ in range(3)]

    def go(t, u, n):
        T = T0(n, t)
        k = out(T / 0.16)
        sink = 0.5 * smooth(T, 0.62, 0.9)
        c = V((PX, 1.6, WATER - 0.34 + 0.22 * k - 0.36 * sink))
        fling(r, c, 6, 0, 10 * sin(T * 17), t, 0.2, 0.8, 0.6)
        look(r, -16, 7 * sin(T * 14), 10 * sin(T * 11))
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        update()
        for s, i in sides:
            a = T * 24 + i
            contact(r, s, joint(r, "Head") + V((i * (0.26 + 0.12 * sin(a)), -0.2 - 0.1 * cos(a), 0.12 + 0.18 * sin(a * 1.1))), c + V((i * 0.6, -0.1, 0.05)), V((i * 0.3, -0.4, 0.85)), V((-i * 0.4, -0.85, 0.1)), 8)
        h = joint(r, "Head")
        z = smooth(T, 0.05, 0.28)
        w = mix(0.95, 0.42, z)
        sw.go(t, tuple(h + V((0, -0.05, mix(0.75, 0.12, z)))), (w * 1.25, w, 0.4), floor=0.0, avoid=[(tuple(h + V((0, -0.09, 0.06))), 0.27), (tuple(h + V((0, -0.45, 0.10))), 0.28), (tuple(h + V((0, -0.85, 0.16))), 0.28)])
        sp.go(T + 0.02, V((PX, 1.9, WATER)), 0.7)
        for i, o in enumerate(foam):
            q = clamp(T * 1.7 - 0.22 * i)
            o.location.x, o.location.y = PX, 1.55
            o.scale = (0.3 + 1.3 * q,) * 2 + (1,)
            o.hide_render = q <= 0 or q >= 1
        cam((PX + mix(0.5, -0.35, u), -0.35 + 0.15 * u, 0.42), (PX, 1.55, 0.14), 32, mix(-3, 2, u), 0.010)
        sp.aim()

    return go


def out_(n):
    """Hauled out on the deck, still. The swarm keeps circling."""
    yard(near=(-1, -4), tall=False)
    fill((PX, -1.4, 0.3), 1.1)
    r, lids = gardener(False)
    yell = Scream(r)
    sw = Swarm(320, 0.036, 4)
    F = V((PX + 1.0, POOL[2] - 0.42, 0.02))
    wet = ball((F.x - 0.75, F.y, 0.022), (2.3, 0.75, 0.004), mat("a79f8d", 0.15))
    drip = Spray(70, 5, (0.008, 0.022), (0.8, 2.4), (0.3, 1.5), 0.15)

    def go(t, u, n):
        T = T0(n, t)
        a = 0.14
        k = clamp(T / a)
        b = max(0, T - a)
        bounce = 0.10 * abs(sin(b * 17)) * math.exp(-b * 9)
        lying(r, F + V((0, 0, 0)), 90, 0.15 + 0.5 * (1 - k * k) + bounce, 6 * math.exp(-b * 7) * sin(b * 20), 0.2)
        look(r, 2, 0, 26 * smooth(b, 0.05, 0.3))
        for s, i in sides:
            point(r, s + "Arm", (i * 0.95, 0.06, -0.35 - 0.2 * i))
            point(r, s + "ForeArm", (i * 0.8, 0.04, -0.3))
            curl(r, s, 12)
        lids.value = 1.0
        yell.go(0.28)
        face(r, t, Blink=1.0)
        update()
        drip.go(T - a + 0.02, V((F.x - 0.9, F.y, 0.05)), 0.8, 0.03)
        sw.go(t, (F.x - 1.0, F.y + 0.1, 0.95 + 0.35 * smooth(u, 0.2, 1)), (0.85, 0.6, 0.32), floor=0.45)
        cam((F.x - 1.25, F.y - mix(2.6, 3.0, out(u)), mix(1.7, 2.3, out(u))), (F.x - 1.12, F.y, 0.10), 27, mix(4, 0, out(u)), 0.03 * math.exp(-b * 7) * (k == 1) + 0.002)
        drip.aim()

    return go


NEW = {"swarm": swarm, "dive": dive, "gulp": gulp, "out": out_}
