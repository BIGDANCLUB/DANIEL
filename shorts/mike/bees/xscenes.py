"""Cutaways and Mike's half of BEE-008."""

from scenes import *

SCANS = {"breath", "face", "throat"}


def chased(n):
    """hero, go, noswat, shirt, eyes, yards: Mike runs, the camera runs with him."""
    yard(near=(1.0, -4), pool=False, spin=2.4, house=n == "hero", tree_=n == "hero")  # he runs to the house: never show it behind him
    fill((0, -0.5, 1.3), 0.9)
    m = cast("mike")
    hood_ = Hood(m)
    sw = Swarm(900, 0.052 if n != "hero" else 0.08, 4)
    marks = []
    if n == "yards":
        for k in range(1, 4):
            box((0, 6 - 2.7432 * k, 0.012), (2.6, 0.07, 0.012), glow("ffd21f", 1.6))

    def go(t, u, n):
        T = T0(n, t)
        a = SHOTS[n][0]
        if n == "hero":
            q = when(6, "mike") - 0.2
            turn = smooth(t, q, q + 0.35)
            body(m, (0, 0, 0), mix(150, 0, turn), 0.03, 4, 0, 0.18, 0.06)
            look(m, 0, 0, 22 * (1 - turn))
            face(m, t, Focus=0.5, Smile=0.12 * turn)
            hood_.go(0)
            update()
            k = smooth(u, 0.05, 0.9)
            sw.go(t, (0.3 * sin(t), mix(4.6, 2.2, k), mix(2.0, 1.75, k)), (1.7, 0.8, 0.9), share=0.4 + 0.6 * k)
            cam((-0.45 + 0.35 * u, -3.3 + 0.35 * u, 1.35), (0, 0, 1.32), 33, 0, 0.002)
            return
        v = 5.4
        y0 = 7.0 if n != "yards" else 6.4
        up = {"go": 0, "noswat": 0, "yards": 1, "eyes": 1}.get(n, smooth(t, when(7, "pull") + 0.05, when(7, "over") + 0.25))
        gait(m, T, (0, y0, 0), 0, v, 0.46, True, 0.1, 8)
        look(m, 4, 0, 0)
        face(m, t, Focus=0.6)
        hood_.go(up)
        y = y0 - v * T
        update()
        if n == "shirt" and 0.02 < up < 0.98 or n == "eyes":
            for s, i in sides:
                h = joint(m, "Neck") + V((i * 0.11, -0.10, mix(-0.02, 0.27, up) if n == "shirt" else -0.03))
                contact(m, s, h, at(m, (i * 0.62, -0.1, 1.15)), V((-i * 0.35, 0.1, 1)), V((-i * 0.4, 0.9, 0.1)), 55)
        lead = lambda q: np.stack([np.zeros_like(q), y0 - v * (q - a) + 0.95, np.full_like(q, 1.65)], 1)
        sw.go(t, lead, (0.85, 0.8, 0.6), trail=0.36, share=1, avoid=(tuple(joint(m, "Head")), 0.3))
        if n == "go":
            cam((-0.75, y - 3.3 + 0.4 * u, 0.85), (0.02, y, 1.12), 28, -4 + 6 * u, 0.012)
        elif n == "noswat":
            cam((-2.9, y - 1.6, 1.2), (0, y + 0.12, 1.12), 27, 0, 0.008)
        elif n == "shirt":
            cam((0.45 - 0.3 * u, y - 2.35 + 0.3 * u, 1.5), (0, y - 0.05, 1.42), 32, 0, 0.007)
        elif n == "eyes":
            cam((-0.18 + 0.12 * u, y - 1.18 + 0.12 * u, 1.62), (0, y - 0.05, 1.60), 36, 0, 0.004)
        else:
            cam((-3.4, y - 3.4, 2.2), (0, y + 0.3, 0.85), 26, 0, 0.008)

    return go


def straight(n):
    """From above: one straight line to the door."""
    leaf = yard(near=(1.5, 4), door=True, tree_=False)
    m = cast("mike")
    sw = Swarm(500, 0.075, 4)
    A, B = V((0.6, -1.0, 0.03)), V((4.6, 10.3, 0.03))
    d = (B - A).normalized()
    side = V((-d.y, d.x, 0))
    g = glow("38e07a", 1.6)
    dashes = []
    for k in range(17):
        c = A + (B - A) * (k + 0.5) / 17
        o = mesh((0, 0, 0), [c + d * 0.24 * i + side * 0.13 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], g)
        dashes.append(o)
    tip = mesh((0, 0, 0), [B + d * 0.5, B - d * 0.3 + side * 0.5, B - d * 0.3 - side * 0.5], [(0, 1, 2)], g)
    yaw = math.degrees(math.atan2(d.x, -d.y))

    def go(t, u, n):
        T = T0(n, t)
        gait(m, T, A + d * 1.0, yaw, 5.4, 0.46, True, 0.1, 8)
        p = A + d * (1.0 + 5.4 * T)
        update()
        for k, o in enumerate(dashes):
            o.hide_render = k / 17 > 3.2 * u
        tip.hide_render = u < 0.28
        s0, a = np.array(A + d * 1.0 + V((0, 0, 1.4)), "f"), SHOTS[n][0]
        sw.go(t, lambda q: s0 + np.array(d, "f") * (5.4 * (q - a) - 1.3)[:, None], (0.7, 0.7, 0.4), trail=0.4)
        cam((1.6, -3.0 + 0.8 * u, 9.0), (2.4, 4.6, 0.3), 25, 0, 0.003)

    return go


def quarter(n):
    """A tabletop map: hive, danger ring growing to a quarter mile, the house beyond."""
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.78, 0.95, 1)
    box((0, 0, -0.06), (40, 40, 0.1), mat("8fbb58", 0.9, grain=3))
    s = bpy.data.lights.new("s", "SUN")
    s.energy, s.angle = 3.2, 0.05
    obj(s).rotation_euler = (rad(38), rad(-22), 0)
    rng = random.Random(6)
    road_ = mat("7d8288", 0.9)
    box((0.95, 0, 0.0), (0.22, 40, 0.02), road_)
    box((0, 3.55, 0.0), (40, 0.22, 0.02), road_)
    def house_(x, y, h, z=1.0):
        box((x, y, 0.11 * z), (0.34 * z, 0.28 * z, 0.22 * z), mat("f0e6d2", 0.8))
        w, dd, e = 0.2 * z, 0.17 * z, 0.22 * z
        mesh((x, y, e), [(-w, -dd, 0), (w, -dd, 0), (w, dd, 0), (-w, dd, 0), (-w, 0, 0.16 * z), (w, 0, 0.16 * z)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], mat(h, 0.8))
    for k in range(46):
        x, y = rng.uniform(-3.2, 3.2), rng.uniform(-3.4, 6.5)
        if abs(x - 0.95) < 0.25 or abs(y - 3.55) < 0.25 or abs(x) < 0.3 or abs(x - 0.55) < 0.6 and y > 2.6:
            continue
        z = rng.uniform(0.2, 0.42)
        ball((x, y, z * 0.55), (z, z, z), mat(("4f8038", "659446", "5a8a3c")[k % 3], 0.95))
    for x, y in ((1.5, -1.6), (1.55, 0.4), (-1.6, -0.6), (-1.5, 1.8), (1.6, 1.9)):
        house_(x, y, "8d5a46", 0.9)
    house_(0, 3.0, "2f7f8f", 1.5)
    H = V((0, -2.0, 0))
    cyl(H + V((0, 0, 0.16)), 0.06, 0.32, mat("7a5a3e", 0.9))
    for k in range(5):
        ball(H + V((0.12 * cos(k * 1.3), 0.12 * sin(k * 1.3), 0.42)), (0.3,) * 3, mat("4a7830", 0.95))
    ring = disc(0.975, 1.0, "ff4a3a", 2.0, 0.03)
    ring.location = H + V((0, 0, 0.03))
    area = disc(0.0, 1.0, "ff4a3a", 0.5, 0.0)
    area.data.materials[0] = clear("ff5a45", 0.16, 1, 0.4)
    area.location = H + V((0, 0, 0.02))
    rule = box((0, 0, 0), (1, 1, 1), glow("ffffff", 1.5))
    man = ball((0, 0, 0), (0.13, 0.13, 0.13), glow("3fa8ff", 1.8))
    sw = Swarm(320, 0.05, 4)
    L = 4.4

    def go(t, u, n):
        a, b = SHOTS[n][0], when(8, "quarter mile") + 0.25
        k = smooth(t, a, b + 0.35)
        R = L * k + 0.01
        ring.scale = area.scale = (R, R, 1)
        rule.location = H + V((0, R / 2, 0.05))
        rule.scale = (0.045, R, 0.02)
        y = -2.0 + L * k
        man.location = (0, min(y + 0.45, 2.75), 0.14 + 0.05 * abs(sin(t * 14)))
        sw.go(t, (0, y - 0.15, 0.32), (0.32, 0.34, 0.14))
        cam((-1.3 + 0.4 * u, -5.2 + 1.2 * k, 7.4), (0, 0.35 + 0.35 * k, 0), 27, 0, 0.001)

    return go


def door(n):
    """inside: he goes through the door. shut: it slams on the swarm."""
    leaf = yard(near=(3, 6), pool=False, door=True, spin=2.2)
    fill((4.2, 9.4, 1.2), 0.9)
    m = cast("mike")
    hood_ = Hood(m)
    hood_.go(1)
    sw = Swarm(700, 0.036, 4)
    y0 = 11.05

    def go(t, u, n):
        T = T0(n, t)
        a, e = SHOTS[n]
        v = 5.2
        if n == "inside":
            y = 3.0 + v * T
            gait(m, T, (4.6, 3.0, 0.0), 180, v, 0.46, True, 0.1, 8)
            m.hide_render = False
            gone_ = y > y0 - 0.15
            for o in m.children_recursive:
                if gone_:
                    o.hide_render = True
            leaf.rotation_euler.z = rad(mix(-100, 0, smooth(t, a + 1.52, a + 1.72)))
            s0 = np.array((4.6, 3.0 - 1.3, 1.6), "f")
            path = lambda q: np.stack([np.full_like(q, 4.6), np.minimum(s0[1] + v * (q - a), y0 - 0.55), np.full_like(q, 1.5)], 1)
            sw.go(t, path, (0.6, 0.55, 0.5), trail=0.35)
            z = smooth(u, 0, 0.75)
            cam((2.9 + 0.2 * u, mix(-0.6, 4.4, z), 1.6), (4.5, mix(6.0, 9.6, z), 1.15), 28, 0, 0.004 + 0.02 * (0 < t - a - 1.7 < 0.12))
        update()

    return go


def indoors(n):
    """shut and better: safe side of the glass."""
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.80, 1.0, 1)
    wall, trim = mat("ecdcc0", 0.85), mat("fbf7ee", 0.5)
    for k in range(28):
        box((-3.6 + 0.265 * k, 0.4, -0.05), (0.26, 9, 0.1), mat(("a8764a", "b07e50", "9f6e44")[k * 7 % 3], 0.45), 0.004)
    for x, w in ((-3.05, 4.1), (3.05, 4.1)):
        box((x, 2.0, 1.4), (w, 0.12, 3.6), wall)
    box((0, 2.0, 2.76), (2.3, 0.11, 0.78), wall)
    box((0, 0.4, 3.1), (8, 9, 0.1), mat("f4efe2", 0.9))
    for x in (-3.4, 3.4):
        box((x, -0.6, 1.4), (0.1, 6, 3.6), wall)
    frame_ = box((-1.75, 1.92, 1.75), (0.62, 0.04, 0.8), mat("2f7f8f", 0.5), 0.02)
    box((-1.75, 1.9, 1.75), (0.5, 0.03, 0.68), mat("f7e6b8", 0.7))
    for k in range(3):
        ball((-1.88 + 0.13 * k, 1.885, 1.68 + 0.09 * (k % 2)), (0.16, 0.02, 0.16), mat(("ef7a35", "d8322a", "3f8f6a")[k], 0.6))
    box((0, 2.0, 0.35), (2.3, 0.11, 0.7), wall) if n != "shut" else None
    out_ = box((0, 6, 1.0), (16, 0.1, 9), mat("9cc46a", 0.9, light=0.7))
    for k in range(9):
        ball((-4 + k, 5.6, 1.3 + 0.4 * sin(k * 2)), (1.9, 0.4, 2.0), mat(("6f9f4a", "85b45a")[k % 2], 0.9, light=0.5))
    lamp((0, 3.2, 2.6), 160, "fff3df", 2.0, (0, 0.5, 1.2))
    lamp((-1.9, -2.6, 2.4), 90, "ffe7c8", 1.4, (0, 0.8, 1.2))
    lamp((1.9, -1.8, 1.6), 45, "e2efff", 1.2, (0, 0.8, 1.2))
    m = cast("mike")
    hood_ = Hood(m)
    sw = Swarm(1100, 0.07, 4)
    few = [Bee(None, 0.075, False) for _ in range(5)]
    glass_ = clear("dff2f8", 0.10, 0.05, 0.1)
    if n == "shut":
        for x in (-1.06, 1.06):
            box((x, 1.97, 1.2), (0.12, 0.18, 2.5), trim, 0.01)
        leaf = obj(None, (1.0, 1.98, 0))
        for x, z, w, h in ((-1.88, 1.18, 0.24, 2.36), (-0.12, 1.18, 0.24, 2.36), (-1.0, 0.45, 1.6, 0.9), (-1.0, 2.24, 1.6, 0.24)):
            box((x, 0, z), (w, 0.06, h), mat("2f7f8f", 0.4), 0.01, leaf)
        box((-1.0, 0, 1.5), (1.55, 0.02, 1.3), glass_, 0, leaf)
        ball((-1.86, -0.07, 1.05), (0.075,) * 3, mat("e0b84a", 0.25, 0.7), leaf)
    else:
        for x, z, w, h in ((0, 0.72, 2.2, 0.1), (0, 2.34, 2.2, 0.1), (-1.03, 1.53, 0.1, 1.6), (1.03, 1.53, 0.1, 1.6), (0, 1.53, 0.05, 1.6)):
            box((x, 1.95, z), (w, 0.16, h), trim, 0.01)
        box((0, 2.0, 1.53), (2.0, 0.012, 1.6), glass_)

    def go(t, u, n):
        T = T0(n, t)
        hood_.go(1 if n == "shut" else 0 if n == "better" else 1 - smooth(u, 0.05, 0.35))
        if n == "shut":
            k = smooth(T, 0.22, 0.44)
            leaf.rotation_euler.z = rad(mix(-78, 0, k))
            body(m, (0.15, 1.05, 0), mix(150, 176, k), 0.05, 10 * k, 0, 0.19, 0.12)
            look(m, 0, 0, 0)
            face(m, t)
            update()
            for s, i in sides:
                contact(m, s, V((0.15 - i * 0.33, 1.86 - 0.4 * (1 - k), 1.28 + 0.06 * i)), at(m, (i * 0.7, 0.05, 1.05)), V((0, 0.1, 1)), V((0, 1, 0)), 6)
            sw.go(t, (0, 2.95, 1.45), (0.9, 0.42, 0.6), floor=0.1)
            shake = 0.025 * (0 < T - 0.42 < 0.14)
            cam((-1.35 + 0.2 * u, -2.0, 1.55), (0.05, 1.7, 1.2), 27, 0, 0.003 + shake)
        else:
            body(m, (-0.42, 0.75, 0), mix(20, -6, u), 0, 0, 0, 0.18)
            look(m, 0, 0, 30 * sin(u * 3))
            face(m, t, Relief=0.3, Smile=0.2)
            update()
            for s, i in sides:
                hang_arm(m, s, i, 0.05, 0.26, 0.3, 16)
            sw.go(t, (0, 2.75, 1.5), (0.95, 0.30, 0.62), floor=0.1)
            if n == "better":
                cam((0.75 - 0.2 * u, -1.35, 1.55), (0.1, 1.2, 1.5), 27, 0, 0.0015)
            else:
                cam((0.35, -1.75 + 0.2 * u, 1.5), (0.05, 0.9, 1.45), 27, 0, 0.0015)
        for k, b in enumerate(few):
            w = t * (1.9 + 0.17 * k) + k * 1.3
            c = V((0.45 + 0.25 * cos(k * 1.9), 0.55, 1.62 + 0.13 * (k - 2)))
            b.root.location = c + V((0.24 * cos(w), 0.16 * sin(w), 0.06 * sin(2.2 * w)))
            b.root.rotation_euler = (0, 0, w + pi / 2)
            b.buzz(t)

    return go


# ---------------------------------------------------------------- the stinger


def section(n):
    """Skin in section. The bee has gone; the sac has not stopped."""
    box((0, 1.6, 1.0), (7, 0.1, 6), mat("1f3b46", 0.9, light=0.3))
    lamp((-1.4, -2.2, 2.4), 120, "ffe6c4", 1.0, (0, 0, 0.8))
    lamp((1.7, -1.4, 1.6), 60, "a9dcff", 0.8, (0, 0, 0.8))
    for z0, z1, h in ((0.86, 0.95, "e6b08a"), (0.58, 0.86, "e88f86"), (0.24, 0.58, "f0c46a"), (-0.6, 0.24, "b8423c")):
        box((0, 0.35, (z0 + z1) / 2), (2.6, 0.7, z1 - z0), mat(h, 0.55, grain=14), 0.012)
    rng = random.Random(3)
    for k in range(34):
        ball((rng.uniform(-1.0, 1.0), 0.005, rng.uniform(0.29, 0.53)), (0.1, 0.03, 0.08), mat("f7d88c", 0.4))
    for z in (0.14, 0.02):
        pipe([(-1.3, -0.01, z), (-0.3, -0.012, z + 0.03), (0.4, -0.012, z - 0.02), (1.3, -0.01, z + 0.02)], 0.022, "d8261e")
    st = Stinger((0, -0.06, 0.95), 1.55)
    b = Bee(None, 0.46, False)
    ven = glow("d8ff3a", 1.6)
    core = glow("d8ff3a", 1.2)
    for m_ in st.sac.data.materials:
        pass
    inner = smooth_(ball((-0.03, -0.045, 0.085), (0.10, 0.06, 0.12), core, st.root))
    drops = [(ball((0, 0, 0), (1, 1, 1), ven), rng.uniform(-1, 1), rng.uniform(-1, 0.6), rng.random()) for _ in range(80)]
    pinch = card = None
    if n == "tweezers":
        pinch = obj(None, (0, -0.1, 1.1))
        for i in (-1, 1):
            pipe([(i * 0.10, 0, 0.0), (i * 0.16, 0, 0.35), (i * 0.13, 0, 0.8), (0, 0, 1.3)], 0.032, mat("cfd6da", 0.2, 0.8), pinch)
    if n == "scrape":
        card = obj(None, (0, 0, 0))
        box((0, 0, 0.42), (0.03, 0.62, 0.84), mat("2f86e0", 0.3), 0.008, card)
        box((-0.017, -0.05, 0.62), (0.004, 0.5, 0.14), mat("ffd21f", 0.4), 0, card)

    def go(t, u, n):
        T = T0(n, t)
        k = st.pulse(t)
        inner.scale = (1 - 0.12 * k,) * 3
        b.root.hide_render = n != "pulse"
        fly = smooth(T, 0.55, 1.6)
        b.root.location = (9, 0, 0) if n != "pulse" else (0.12 + 1.9 * fly, -0.05, 1.42 + 1.1 * fly)
        b.root.rotation_euler = (0, rad(-62 + 30 * fly), rad(0))
        b.buzz(t)
        g = smooth(u, 0.12, 1.0) if n == "pulse" else 1
        for o, x, z, a in drops:
            r_ = g**0.7 * (0.12 + 0.55 * a)
            o.location = (x * r_, -0.03 - 0.03 * a, 0.62 + z * 0.34 * r_)
            s = (0.02 + 0.05 * ((a * 7) % 1)) * smooth(g, a * 0.7, a * 0.7 + 0.2) * (1 + 0.15 * k)
            o.scale = (s + 1e-5, 0.6 * s + 1e-5, s + 1e-5)
        if pinch:
            q = spring(T * 2.4)
            pinch.location = (0.02 * sin(t * 26), -0.1, mix(2.3, 1.08, min(1.02, q)))
            st.root.scale = (1.55 * (1 - 0.3 * smooth(T, 0.4, 0.55)), 1.55, 1.55)
        if card:
            a = when(10, "scrape") + 0.32
            q = smooth(t, a, a + 0.46)
            card.location.x = mix(-1.5, 1.7, q)
            card.location.z = 0.955
            card.rotation_euler = (0, rad(-24), 0)
            f = max(0, t - a - 0.215)
            st.root.location = (3.4 * f, -0.06 - 0.6 * f, 0.95 + 3.4 * f - 5 * f * f)
            st.root.rotation_euler = (0, f * 14, 0)
        cam((0.16 - 0.16 * u, -3.7 + 0.3 * u, 1.05), (0.02, 0, 0.98), 38, 0, 0.0015)

    return go


# ---------------------------------------------------------------- the other man


def shout(n):
    """back, yell, call."""
    if n == "back":
        yard(near=(0, -2), pool=False, spin=2.2)
        fill((0, 0, 1.3), 0.9)
        r, lids = gardener()
        yell = Scream(r)
        sw = Swarm(800, 0.036, 4)
        m = cast("mike")

        def go(t, u, n):
            body(r, (0.62, 3.4, 0), 10 * sin(t * 5), 0.06, 8 + 6 * sin(t * 7), 18 * sin(t * 6), 0.19)
            look(r, 0, 8 * sin(t * 9), 20 * sin(t * 7))
            lids.value = -0.6
            yell.go(1)
            face(r, t)
            update()
            flap(r, t)
            sw.go(t, (0.62, 3.4, 1.35), (0.75, 0.75, 0.55), avoid=(tuple(joint(r, "Head") + V((0, -0.1, 0.08))), 0.16))
            stop = smooth(t, when(11, "don't run") - 0.1, when(11, "don't run") + 0.25)
            body(m, (-0.55, 0.0, 0), 160, 0.03, 6 * (1 - stop), 0, 0.17, 0.22 * (1 - stop))
            look(m, 0, 6 * sin(t * 14) * smooth(t, when(11, "back in") - 0.1, when(11, "back in") + 0.2) * 0, 0)
            face(m, t)
            update()
            hang_arm(m, "Left", 1, 0.05, 0.28, 0.3, 24)
            hang_arm(m, "Right", -1, 0.05, 0.28, 0.3, 24)
            cam((-0.75 + 0.15 * u, -2.7, 1.75), (0.08, 2.0, 1.2), 28, 0, 0.002)

        return go
    yard(near=(0, -2), pool=False, spin=3.9)
    fill((0, 0, 1.4), 1.0)
    m = cast("mike")
    from shots import phone

    cell = phone() if n == "call" else None

    def go(t, u, n):
        body(m, (0, 0, 0), 14 if n == "yell" else -8, 0.0, 4 if n == "yell" else 0, 0, 0.19)
        look(m, -4 if n == "yell" else 4, 0, 6)
        k = abs(sin(t * 9))
        if n == "yell":
            face(m, t, OpenMouth=0.45 + 0.4 * k, Focus=0.5)
            update()
            for s, i in sides:
                contact(m, s, mouth(m, (i * 0.085, -0.05, -0.055)), at(m, (i * 0.62, -0.1, 1.1)), V((i * 0.10, -0.62, 0.78)), V((-i * 0.9, 0.35, 0.15)), 16)
            cam((0.42, -1.75 + 0.15 * u, 1.55), (0.0, 0, 1.55), 33, 0, 0.006)
        else:
            face(m, t, Focus=0.5, OpenMouth=0.05)
            update()
            c = V((0.02, -0.52, 1.40))
            cell.location = c
            cell.rotation_euler = (rad(-6), 0, rad(-4))
            cell.scale = (1.35,) * 3
            contact(m, "Right", c + V((-0.02, 0.05, -0.05)), at(m, (-0.55, -0.1, 0.95)), V((0.25, -0.1, 1)), V((0, -1, 0)), 40)
            cam((0.02, -1.55 + 0.25 * u, 1.46), (0.01, 0, 1.46), 34, 0, 0.0015)

    return go


# ---------------------------------------------------------------- scans


def breath(n):
    """Lungs running down under water."""
    scan("06243a", "0f4a66")
    r, lids = gardener(False)
    x = XRay(r)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.2))
    m = glow("ff8fc0", 1.2)
    c = r.data.bones["Spine2"].head_local
    top = r.data.bones["Neck"].head_local.z
    lungs = []
    for i in (-1, 1):
        o = obj(None, V((i * 0.072, c.y - 0.02, top - 0.07)), x.mount("Spine2"))
        smooth_(ball((0, 0, -0.1), (0.1, 0.09, 0.22), m, o))
        smooth_(ball((i * 0.008, 0, -0.16), (0.115, 0.095, 0.14), m, o))
        lungs.append(o)
    top_ = box((0, 0.1, 1.98), (5, 0.25, 0.012), clear("66d8ff", 0.35, 0.05, 1.0, 0.8, 3))
    sw = Swarm(420, 0.05, 6, 0.5)
    bub = bubbles(60, ((-1.0, 1.0), (-0.4, 0.8), (0, 2)), 3, (0.008, 0.026))

    def go(t, u, n):
        k = smooth(u, 0.0, 0.95)
        floating(r, (0, 0, 1.30 + 0.02 * sin(t * 3)), t)
        look(r, -12, 0, 0)
        update()
        x.beat(t, mix(90, 170, k), 0.25)
        for o in lungs:
            o.scale = (1.12 - 0.5 * k, 1.05 - 0.4 * k, 1.08 - 0.4 * k)
        set_glow(m, tuple(np.array(col("ff8fc0")) * (1 - k) + np.array(col("5a2c6a")) * k), 1.3 - 0.7 * k)
        bub(t, 1.95)
        sw.go(t, (0, 0.1, 2.18), (0.9, 0.3, 0.12), floor=2.02)
        cam((0.2 - 0.2 * u, -2.95 + 0.75 * u, 1.62), (0, 0, mix(1.67, 1.77, u)), 35, 0, 0.002)

    return go


def head_target(n):
    """They aim for breath, eyes, mouth."""
    scan()
    r, lids = gardener(False)
    x = XRay(r)
    lamp((-1.2, -2.0, 2.4), 80, "bfe8ff", 1.0, (0, 0, 1.6))
    rings = [disc(0.86, 1.0, "ff4238", 2.4, 0) for _ in range(3)]
    sw = Swarm(300, 0.026, 6, 0.55)
    puff = sprites(16, "9fe4ff", 4, 1.0, 0.35)

    def go(t, u, n):
        T = T0(n, t)
        body(r, (0, 0, 0), 0)
        look(r, -4, 0, 4 * sin(t * 2))
        update()
        x.beat(t, 160, 0.25)
        h = joint(r, "Head")
        spots = [V((-0.034, -0.17, 0.083)), V((0.034, -0.17, 0.083)), V((0, -0.17, 0.018))]
        a = when(2, "your face") - 0.35
        for i, (o, p) in enumerate(zip(rings, spots)):
            k = spring((t - a - 0.13 * i) * 2.4)
            o.location = h + p
            o.rotation_euler = (pi / 2, 0, 0)
            s = (0.05 if i < 2 else 0.062) * k * (1 + 0.08 * sin(t * 16)) + 1e-4
            o.scale = (s, s, 1)
        k = smooth(t, a - 0.5, a + 0.35)
        f = h + V((0, -0.22, 0.05))
        w = mix(0.62, 0.17, k)
        sw.go(t, tuple(f + V((0, -0.05, 0))), (w, 0.14, w), share=1 - 0.4 * k, avoid=(tuple(h + V((0, -0.06, 0.05))), 0.19 - 0.02 * k))
        for o, d, q0 in puff:
            q = (t * 0.9 + q0) % 1
            o.location = h + V((0.12 * d.x * q, -0.13 - 0.35 * q, 0.0 + 0.10 * d.z * q))
            o.scale = (0.12 * q * (1 - q) * 4 + 1e-4,) * 3
        cam((0.25 - 0.25 * u, -1.75 + 0.45 * u, 1.66), (0, 0, 1.63), 36, 0, 0.0015)
        aim(puff)

    return go


def throat(n):
    """The airway swelling shut."""
    scan()
    r, lids = gardener(False)
    x = XRay(r)
    lamp((-1.2, -2.0, 2.4), 80, "bfe8ff", 1.0, (0, 0, 1.4))
    B = r.data.bones
    nk, hd = B["Neck"].head_local, B["Head"].head_local
    red = glow("ff4a3f", 1.6)
    air = glow("7fe3ff", 1.8)
    holder = x.mount("Neck")
    c = nk.lerp(hd, 0.45) + V((0, -0.055, 0))
    walls = [smooth_(ball(c + V((i * 0.027, 0, -0.01)), (0.030, 0.036, 0.095), red, holder)) for i in (-1, 1)]
    tube = pipe([hd + V((0, -0.09, -0.005)), hd + V((0, -0.045, -0.02)), c, nk + V((0, -0.05, -0.06)), nk + V((0, -0.045, -0.13))], 0.017, "7fe3ff", holder)
    tube.data.materials[0] = air
    beads = [ball((0, 0, 0), (0.016,) * 3, glow("ffffff", 2.0)) for _ in range(12)]
    m = glow("ff8fc0", 1.0)
    lungs = []
    s2 = B["Spine2"].head_local
    for i in (-1, 1):
        o = obj(None, V((i * 0.072, s2.y - 0.02, nk.z - 0.07)), x.mount("Spine2"))
        smooth_(ball((0, 0, -0.1), (0.1, 0.09, 0.22), m, o))
        smooth_(ball((i * 0.008, 0, -0.16), (0.115, 0.095, 0.14), m, o))
        lungs.append(o)

    def go(t, u, n):
        k = smooth(u, 0.0, 0.55)
        body(r, (0, 0, 0), -14)
        look(r, -6, 0, 0)
        update()
        contact(r, "Right", joint(r, "Neck") + V((-0.10, -0.12, -0.15)), at(r, (-0.55, -0.15, 1.05)), V((0.8, 0.05, 0.4)), V((0.1, 1, 0)), 26)
        x.beat(t, mix(110, 170, k), 0.25)
        for w, i in zip(walls, (-1, 1)):
            w.scale = (1 + 0.6 * k, 1 + 0.3 * k, 1 + 0.15 * k)
        set_glow(red, k=1.0 + 1.0 * k + 0.4 * sin(t * 12))
        P = tube.data.splines[0].bezier_points
        for j, q in enumerate(P):
            q.radius = 1 - (0.78 * k if j == 2 else 0.25 * k)
        M = transform(r)
        L = [transform(r) @ v for v in (hd + V((0, -0.09, -0.005)), c, nk + V((0, -0.045, -0.13)))]
        for j, o in enumerate(beads):
            q = (t * mix(1.0, 0.35, k) + j / 12) % 1
            o.location = (L[0].lerp(L[1], q * 2) if q < 0.5 else L[1].lerp(L[2], q * 2 - 1)) + V((0, -0.03, 0))
            o.hide_render = j / 12 > 1 - 0.8 * k
        for o in lungs:
            o.scale = (1.05 - 0.25 * k + 0.05 * sin(t * 7),) * 3
        cam((0.22 - 0.2 * u, -1.95 + 0.4 * u, 1.55), (0, 0, 1.55), 40, 0, 0.0015)

    return go


NEW = {
    **dict.fromkeys("hero go noswat shirt eyes yards".split(), chased),
    "line": straight,
    "quarter": quarter,
    "inside": door,
    **dict.fromkeys("shut few better".split(), indoors),
    **dict.fromkeys("pulse tweezers scrape".split(), section),
    **dict.fromkeys("back yell call".split(), shout),
    "breath": breath,
    "wait": None,
    "face": head_target,
    "throat": throat,
}


def wait(n):
    """Looking up through the water at what is waiting."""
    deep(1.0, 0.0, -2.2)
    r, lids = gardener(False)
    yell = Scream(r)
    sw = Swarm(1100, 0.10, 6, 0.0)
    bub = bubbles(50, ((-0.9, 0.9), (-0.5, 1.6), (-1.8, 0)), 3, (0.008, 0.026))

    def go(t, u, n):
        floating(r, (0.05, 0.6, -0.95), t)
        look(r, -36, 0, 0)
        lids.value = -0.7
        yell.go(0)
        face(r, t)
        update()
        w = t * 1.4
        sw.go(t, lambda q: np.stack([0.25 * np.cos(q * 2.2 + 6.3 * q), 0.6 + 0.2 * np.sin(q * 2.2), np.full_like(q, 0.32)], 1), (0.95, 0.95, 0.14), floor=0.08)
        bub(t, -0.03)
        cam((0.55 - 0.4 * u, -0.75 + 0.15 * u, mix(-1.80, -1.15, u)), (0.02, 0.55, mix(-0.40, -0.15, u)), 22, 0, 0.003)

    return go


NEW["wait"] = wait
