"""The see-through and side-by-side pictures of RUN-007, and Mike's outside shots."""

from scenes import *


def scan_seat():
    m = glow("3f7f9c", 0.55)
    for p, d, a in (((0.4, 0.2, 0.5), (0.5, 0.54, 0.12), 0), ((0.4, 0.5, 0.95), (0.48, 0.1, 0.8), -10)):
        o = box(p, d, clear("3f7f9c", 0.35, 0.4), 0.05)
        o.rotation_euler.x = rad(a)


def scan_wheel():
    w = obj(None, (0.4, -0.52, 1.0))
    w.rotation_euler.x = rad(62)
    m = glow("dfefff", 0.9)
    p = pipe([(0.185 * cos(a), 0.185 * sin(a), 0) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.017, m, w)
    p.data.splines[0].use_cyclic_u = True
    for a in (0, pi, -pi / 2):
        rod((0, 0, 0), (0.18 * cos(a), 0.18 * sin(a), 0), 0.012, m, w)
    cyl((0, 0, 0), 0.05, 0.03, m, w)
    rod((0.4, -0.54, 0.98), (0.4, -1.1, 0.72), 0.022, m)
    return w


def heavy(n):
    """Without the engine's help, two arms fight the whole front axle."""
    scan()
    scan_seat()
    r, lids = commuter()
    x = XRay(r)
    w = scan_wheel()
    lamp((-0.9, -2.4, 2.4), 80, "bfe8ff", 1.2, (0.4, 0, 1.1))
    strain_ = glow("ff4a30", 1.6)
    names = ["LeftArm", "LeftForeArm", "RightArm", "RightForeArm", "LeftHand", "RightHand"]
    tinted = [False]
    # Two front tyres that hardly turn, below.
    tyres = []
    for i in (-1, 1):
        o = obj(None, (0.4 + i * 0.42, -0.95, 0.40))
        q = cyl((0, 0, 0), 0.21, 0.12, clear("9fd8ff", 0.3, 0.4), o)
        q.rotation_euler.y = pi / 2
        for x_ in (-0.06, 0.06):
            p = pipe([(x_, 0.21 * cos(a), 0.21 * sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.012, glow("8fd8ff", 1.0), o)
            p.data.splines[0].use_cyclic_u = True
        tyres.append(o)
    rod((0.0, -0.95, 0.40), (0.8, -0.95, 0.40), 0.02, glow("8fd8ff", 0.9))

    def go(t, u, n):
        a = when(5, "power")
        k = smooth(t, a - 0.15, a + 0.05)
        if k > 0.5 and not tinted[0]:
            tinted[0] = True
            x.tint(names, strain_)
        push = 7 * smooth(u, 0.1, 0.9) + 0.9 * sin(t * 43) * (0.4 + k)
        w.rotation_euler = (Q((1, 0, 0), rad(62)) @ Q((0, 0, 1), rad(push))).to_euler()
        in_seat(r, 0.4, 10 + 5 * u)
        look(r, 6, 6 * sin(t * 5), 0)
        r.location.x += 0.004 * sin(t * 61)
        update()
        hands(r, push)
        update()
        x.beat(t, 165, 0.3)
        for o in tyres:
            o.rotation_euler.z = rad(2.2 * smooth(u, 0.2, 1) + 0.4 * sin(t * 43))
        set_glow(strain_, k=1.2 + 0.7 * sin(t * 19))
        cam((0.4 - 1.25 + 0.2 * u, -2.9 + 0.35 * u, 1.45), (0.47, -0.25, 0.95), 35, 2 * sin(t * 9), 0.003)

    return go


def hold(n):
    """One steady push, foot to brake, and it stays there."""
    scan()
    r = cast("mike")
    x = XRay(r)
    w = Well(old=False, new=False, bright=0.3)
    see = ghost("3f86a8", 0.8, 0.05)
    for o in list(bpy.context.scene.objects):  # the car turns to glass, the pedals stay
        if o.type in ("MESH", "CURVE") and o.name not in [c.name for c in r.children_recursive]:
            anc, keep = o, False
            while anc:
                keep = keep or anc in (w.pad["gas"][0], w.pad["brake"][0])
                anc = anc.parent
            big = max(o.dimensions) > 5
            if not keep and not big and not any(s.material and s.material.name.startswith("Glow") for s in o.material_slots):
                mats_hot(o, see)
    pad = glow("4af397", 2.0)
    for o in w.pad["brake"][1].children:
        mats_hot(o, pad)
    lamp((-1.6, -1.2, 1.6), 60, "bfe8ff", 1.0, (0, -0.4, 0.4))
    force = Flow("4af397", 0.012, 12, 0.036, vein=None, k=1.6, push=(-0.09, 0, 0))

    def go(t, u, n):
        drive(r, lean=6)
        foot_on(r, "Right", w, "brake", 0.9)
        w.press("gas", 0.95)
        for s, i in sides:
            contact(r, s, V((0.02 + i * 0.17, -0.42, 0.86)), at(r, (i * 0.62, 0, 0.92)), V((-i * 0.1, -0.75, 0.5)), V((-i * 0.3, -0.1, -1)), 60)
        update()
        x.beat(t, 70, 0.2)
        p, nrm = w.face("brake")
        P = [joint(r, "Hips"), joint(r, "RightUpLeg"), joint(r, "RightLeg"), joint(r, "RightFoot"), p]
        force.go(t, P, smooth(u, -0.2, 0.45), 1.3)
        cam((-2.35 + 0.2 * u, -0.85, 0.85), (0.0, -0.24, 0.50), 33, 0, 0.001)

    return go


def shifter(n):
    """Drive to neutral."""
    day(0.0, 0.25)
    m = cast("mike")
    dark, trim = mat("30343c", 0.55), mat("22262c", 0.4)
    c = obj(None, (0, 0, 0))
    box((0, 0, 0.1), (0.42, 0.9, 0.2), dark, 0.05, c)
    box((0, -0.02, 0.202), (0.24, 0.42, 0.012), trim, 0.01, c)
    box((0, 0.62, 0.32), (0.4, 0.4, 0.2), mat("8a6f52", 0.75, grain=40), 0.06, c)
    box((0, -0.62, 0.35), (1.6, 0.35, 0.5), dark, 0.09, c)
    box((0, -0.45, 0.42), (0.3, 0.03, 0.16), mat("6fc4ff", 0.4, light=0.5), 0.012, c)
    box((0, 0, -0.02), (6, 6, 0.04), mat("4d5058", 0.95, grain=70))
    letters = {}
    Ys = {"P": -0.15, "R": -0.075, "N": 0.0, "D": 0.075}
    for k, y in Ys.items():
        L = mat("ffffff", 0.4, light=0.9).copy()
        o = label(k, (-0.075, y, 0.212), 0.072, L, c)
        o.rotation_euler = (0, 0, pi)
        letters[k] = L
    box((0, -0.035, 0.209), (0.03, 0.30, 0.004), mat("090b0d", 0.6), 0, c)
    lever = obj(None, (0, 0, 0.12), c)
    rod((0, 0, 0), (0, 0, 0.2), 0.011, mat("c8d0d4", 0.2, 0.7), lever)
    knob = box((0, 0, 0.225), (0.052, 0.072, 0.08), mat("17191d", 0.35), 0.022, lever)
    box((0, -0.0, 0.268), (0.03, 0.045, 0.006), mat("c8d0d4", 0.25, 0.6), 0.003, lever)
    lamp((-0.6, 0.5, 1.3), 24, "fff0d8", 0.6, (0, 0, 0.2))
    lamp((0.8, -0.3, 0.9), 10, "cfe4ff", 0.5, (0, 0, 0.2))

    def go(t, u, n):
        a = when(7, "neutral") - 0.05
        k = smooth(t, a, a + 0.22)
        y = mix(Ys["D"], Ys["N"], k) * 1.45
        lever.rotation_euler.x = -math.atan2(y, 0.21) * 1.0
        sit(m, (0.52, 0.46, -0.2), 0, 0.4, 2, 0.13, 0.5)
        look(m, 20, 0, -20)
        update()
        p = lever.matrix_world @ V((0, 0, 0.25))
        contact(m, "Right", p + V((0.0, 0.0, 0.018)), at(m, (-0.55, 0.15, 0.85)), V((-0.35, -0.9, -0.12)), V((0, -0.1, -1)), 58)
        for q, L in letters.items():
            on = q == ("N" if k > 0.6 else "D")
            b = L.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value = (*col("4af397" if on and q == "N" else "ffd93b" if on else "ffffff"), 1)
            b.inputs["Emission Strength"].default_value = 3.0 if on else 0.35
        cam((-0.30 + 0.08 * u, 0.42 - 0.05 * u, 0.98), (0.02, -0.02, 0.2), 38, 0, 0.0015)

    return go


class Engine:
    """Four pistons on a crank, drawn as light. Sits in the nose of a glass car."""

    def __init__(self, par, at_=(0, -1.62, 0.78), s=1.0):
        r = self.root = obj(None, at_, par)
        r.scale = (s,) * 3
        self.m = glow("ff7a3a", 1.6)
        box((0, 0, 0), (0.62, 0.86, 0.5), ghost("dfe8ee", 0.9, 0.08), 0.04, r)
        self.p = []
        for k in range(4):
            y = -0.3 + 0.2 * k
            o = cyl((0, y, 0), 0.08, 0.12, self.m, r)
            q = rod((0, y, 0), (0, y, -0.2), 0.014, mat("dfe6ea", 0.3, 0.5), r)
            self.p.append((o, q, k))
        rod((0, -0.42, -0.22), (0, 0.5, -0.22), 0.025, mat("dfe6ea", 0.3, 0.5), r)
        self.at = V(at_)

    def go(self, t, rate, heat=1.0):
        for o, q, k in self.p:
            z = 0.07 * cos(rate * t + (k % 3 > 0) * pi)
            o.location.z = 0.08 + z
            q.location.z = -0.06 + z
        set_glow(self.m, k=heat)
        self.root.location = self.at + V((0.006 * sin(t * 71), 0.004 * sin(t * 57), 0.007 * sin(t * 83))) * heat


def glass_car():
    """The whole car as a glowing outline; tyres stay solid."""
    bpy.context.scene.cycles.transparent_max_bounces = 64
    root = obj(None, (0, 0, 0))
    car = Car("7fb6e8", root)
    see, tyre = ghost("6fc4f4", 1.0, 0.045), ghost("a9dcff", 0.8, 0.16)
    for o in root.children_recursive:
        if o.type in ("MESH", "CURVE"):
            mats_hot(o, tyre if o in car.tyres else see)
    for o in car.glass:
        o.hide_render = True
    return root, car


def howl(n):
    """Neutral: the engine races, and nothing happens to the car."""
    scan()
    box((0, 0, -0.03), (12, 5.8, 0.04), mat("0d2233", 0.6))
    lamp((3.4, -3.0, 3.6), 120, "cfe0ff", 1.4, (0, 0, 0.8))
    root, car = glass_car()
    root.scale = (0.66,) * 3
    root.rotation_euler.z = rad(34)
    e = Engine(root)
    hot_ = lamp((0, 0, 0), 0, "ff7a2a", 0.3)
    waves = [disc(0.93, 1.0, "ff9a4a", 2.0, 0) for _ in range(4)]
    d = Dash(8, 6.5, "x1000 RPM")
    d.root.location = (0.12, -1.0, 2.02)
    d.root.scale = (0.62,) * 3

    def go(t, u, n):
        a = when(7, "let")
        k = smooth(T0(n, t), 0.0, 0.5)
        calm = smooth(t, a, a + 0.3)
        e.go(t, 46, 1.0 + 1.6 * k)
        update()
        c = root.matrix_world @ V((0, -1.62, 0.95))
        hot_.location = c + V((0, -0.3, 0.5))
        hot_.data.energy = 20 * k * (1 + 0.3 * sin(t * 40))
        for i, o in enumerate(waves):
            q = (t * 1.7 + i / 4) % 1
            o.location = c + V((0, -0.05, 0.05))
            o.rotation_euler = (pi / 2, 0, 0)
            s = 0.3 + 0.75 * q
            o.scale = (s, s, 1)
            o.hide_render = k < 0.2
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.4 * (1 - q) ** 2
        d.go(3.0 + 4.1 * k + 0.12 * sin(t * 53))
        cam((0.3 - 0.2 * u, -5.0 + 0.25 * u, 1.75), (0.2, 0, 1.12), 34, 1.2 * sin(t * 21) * (1 - calm), 0.004 * (1 - calm) + 0.001)

    return go


def gear(R, teeth, m, w=0.16, par=None):
    r = obj(None, (0, 0, 0), par)
    n = teeth * 4
    v, f = [], []
    for y in (-w / 2, w / 2):
        for k in range(n):
            a = 2 * pi * k / n
            q = R * (1.0 if k % 4 in (0, 1) else 0.84)
            v.append((q * cos(a), y, q * sin(a)))
    f += [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    mesh((0, 0, 0), v, f, m, r)
    for k in range(5):
        a = k * 2 * pi / 5
        o = cyl((0.52 * R * cos(a), -w / 2 - 0.002, 0.52 * R * sin(a)), 0.15 * R, 0.01, mat("0b1218", 0.7), r)
        o.rotation_euler.x = pi / 2
    o = cyl((0, -0.02, 0), 0.2 * R, w + 0.06, mat("dfe6ea", 0.3, 0.6), r)
    o.rotation_euler.x = pi / 2
    return r


def gears(n):
    """Engine side races, wheel side coasts, daylight in between."""
    scan()
    lamp((-1.6, -2.8, 2.8), 150, "fff0dc", 1.2, (0, 0, 1.2))
    lamp((1.8, -2.4, 1.2), 70, "a9dcff", 1.0, (0, 0, 1.2))
    a_ = obj(None, (0, 0, 0))
    b_ = obj(None, (0, 0, 0))
    ga = gear(0.42, 14, mat("ff7a3a", 0.35, 0.3), par=a_)
    gb = gear(0.42, 14, mat("5fb4f0", 0.35, 0.3), par=b_)
    # Shaft up to a small engine, shaft down to a wheel.
    sh = mat("dfe6ea", 0.3, 0.6)
    rod((0, 0.12, 0), (0, 0.12, 0.62), 0.045, sh, a_)
    e = Engine(a_, (0, 0.12, 0.92), 0.85)
    rod((0, 0.12, 0), (0, 0.12, -0.62), 0.045, sh, b_)
    wh = obj(None, (0, 0.0, -0.93), b_)
    for R, w, c in ((0.36, 0.2, mat("14161a", 0.85)), (0.22, 0.215, mat("a5adb2", 0.3, 0.6)), (0.06, 0.24, mat("5d666c", 0.4, 0.5))):
        cyl((0, 0, 0), R, w, c, wh).rotation_euler.x = pi / 2
    for k in range(5):
        q = k * 2 * pi / 5
        o = box((0.13 * cos(q), -0.112, 0.13 * sin(q)), (0.17, 0.02, 0.05), mat("5d666c", 0.4, 0.5), 0.008, wh)
        o.rotation_euler.y = -q
    gap_ = [box((x, -0.1, 1.2), (0.09, 0.012, 0.03), glow("4af397", 2.2)) for x in np.linspace(-0.8, 0.8, 9)]

    def go(t, u, n):
        T = T0(n, t)
        k = smooth(t, when(7, "not") - 0.05, when(7, "connected") + 0.05)
        a_.location = (0, 0, 1.2 + 0.375 + 0.12 * k)
        b_.location = (0, 0, 1.2 - 0.375 - 0.12 * k)
        fast = 9 * T
        slow = 9 * min(T, 0.25) + 2.2 * (1 - math.exp(-1.6 * max(0, T - 0.25)))
        ga.rotation_euler.y = fast
        gb.rotation_euler.y = -slow + 2 * pi / 28
        wh.rotation_euler.y = -slow
        e.go(t, 46, 2.2)
        for o in gap_:
            o.hide_render = k < 0.6
        cam((0.5 - 0.35 * u, -4.3 + 0.2 * u, 1.35), (0, 0, 1.24), 34, 0, 0.0012)

    return go


def rolling(n):
    """Mike's car from outside: hazards, shoulder, stop."""
    day(0.4)
    road = Highway(sign=n == "shoulder")
    car = Car(BLUE_, see=0.3)
    lamps = Flashers(car)
    cars = Traffic(("e6e2d8",))
    m = cast("mike")
    hot_ = mat("ff6a2a", 0.4, light=0.1).copy()
    if n == "halt":
        for i in (-1, 1):
            o = cyl((i * 0.985, -1.5, 0.385), 0.19, 0.012, "ffffff", car.root)
            o.rotation_euler.y = pi / 2
            mats_hot(o, hot_)
    smoke = Smoke(26, "f4f2ec", 5, 0.95, 0.45)

    def go(t, u, n):
        T = T0(n, t)
        a = SHOTS["hazards"][0]
        z = SHOTS["halt"][1] - 0.35
        # Distance under a steady stop from the first flash to a standstill.
        q = clamp((t - a) / (z - a))
        d = V70 * 1.1 * (z - a) * (q - q * q / 2)
        v = 1 - q
        road.go(d + 7)
        roll_wheels(car, -d * 2.6)
        k = smooth(t, SHOTS["shoulder"][0] - 0.1, SHOTS["halt"][0] + 0.35)
        x = -LANE * 0.98 * k
        car.root.location = (x, 0, 0)
        dive = 1.5 * smooth(q, 0, 0.2) * (1 if q < 1 else math.exp(-(t - z) * 9) * cos((t - z) * 16))
        car.root.rotation_euler = (rad(dive), 0, rad(-6 * sin(pi * k)))
        lamps.go(t - a + 0.02, True, 1.0)
        in_seat(m, 0.4, 2)
        m.location.x += x
        face(m, t, Focus=0.5)
        update()
        cars.v[0].location = (LANE, mix(16, -30, clamp((t - a) / 3.4)), 0)
        cars.v[1].location = (LANE * 2, mix(30, -26, clamp((t - a) / 3.4)), 0)
        if n == "hazards":
            cam((-2.6 + 0.4 * u, 7.4 - 0.5 * u, 1.75), (0.3, -1.0, 0.95), 31, 0, 0.004)
        elif n == "shoulder":
            cam((0.2 - 0.3 * u, 10.4 - 0.6 * u, 4.4), (-1.5 - 1.1 * u, -4.5, 0.4), 28, 0, 0.004)
        else:
            c = x - 0.9
            hot_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * v + 0.2
            cam((x - 1.25 + 0.1 * u, -6.0 + 0.35 * u, 0.55), (x - 0.12, -0.8, 0.92), 28, 0, 0.003 * v + 0.001)
        if n == "halt":
            smoke.go(t, [(x - 0.9, -1.2, 0.1), (x + 0.9, -1.2, 0.1)], (0, 2.0 * v + 0.2, 0), 0.34, 1.4, 0.9 * v)
            smoke.aim()
        else:
            smoke.go(t, [(0, 0, 0)], on=0)

    return go


def feeds(n):
    """What the running engine still does for him."""
    scan()
    box((0, 0, -0.03), (12, 5.8, 0.04), mat("0d2233", 0.6))
    lamp((3.4, -3.0, 3.6), 120, "cfe0ff", 1.4, (0, 0, 0.8))
    root, car = glass_car()
    root.scale = (0.66,) * 3
    root.rotation_euler.z = rad(38)
    e = Engine(root)
    steer = [[(0.1, -1.5, 0.95), (0.32, -1.1, 1.05), (0.4, -0.72, 0.95), (0.4, -0.54, 1.0)], [(0.0, -1.6, 0.6), (0.45, -1.55, 0.45), (0.85, -1.5, 0.4)], [(0.0, -1.6, 0.6), (-0.45, -1.55, 0.45), (-0.85, -1.5, 0.4)]]
    brake = [[(0.1, -1.4, 0.7), (0.4, -1.2, 0.5), (0.88, -1.46, 0.42)], [(0.1, -1.4, 0.7), (-0.4, -1.2, 0.5), (-0.88, -1.46, 0.42)],
             [(0.1, -1.2, 0.6), (0.3, 0.2, 0.42), (0.5, 1.2, 0.42), (0.88, 1.42, 0.42)], [(0.1, -1.2, 0.6), (-0.3, 0.2, 0.42), (-0.5, 1.2, 0.42), (-0.88, 1.42, 0.42)]]
    F1 = [Flow("ffd93b", 0.024, 7, 0.075, vein=None, k=1.7, push=(0, 0, 0)) for _ in steer]
    F2 = [Flow("4af397", 0.022, 9, 0.07, vein=None, k=1.7, push=(0, 0, 0)) for _ in brake]
    sm, bm = glow("ffd93b", 0.1), glow("4af397", 0.1)
    for o in car.wheel.children:
        mats_hot(o, sm)
    for i in (-1, 1):
        for y in (-1.5, 1.42):
            for x in (0.975, 0.725):
                o = cyl((i * x, y, 0.385), 0.2, 0.014, "ffffff", root)
                o.rotation_euler.y = pi / 2
                mats_hot(o, bm)

    def go(t, u, n):
        a, b = when(8, "steering"), when(8, "your brakes")
        e.go(t, 20, 1.7)
        update()
        M = root.matrix_world
        s, k = smooth(t, a - 0.35, a + 0.1), smooth(t, b - 0.35, b + 0.1)
        for f, p in zip(F1, steer):
            f.go(t, [M @ V(q) for q in p], s, 0.9, s > 0.02)
        for f, p in zip(F2, brake):
            f.go(t, [M @ V(q) for q in p], k, 0.9, k > 0.02)
        set_glow(sm, k=0.25 + 2.4 * s)
        set_glow(bm, k=0.05 + 2.0 * k)
        cam((0.5 - 0.3 * u, -4.6 + 0.2 * u, 2.5), (0.22, 0, 0.62), 35, 0, 0.001)

    return go


def hundred(n):
    """One second at seventy, seen from above, with a ruler beside it."""
    box((0, 0, -0.06), (200, 200, 0.1), mat("8f9a48", 0.95, grain=4))
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.62, 0.75, 1)
    suns((((-0.5, -0.3, 0.8), 3.2, "fff0d6", 1.6), ((0.6, 0.4, 0.6), 0.9, "b8d8f5", 30)))
    s = 0.1  # 1 unit is 10 m
    L = 100 * FT * s
    box((0, 0, -0.045), (1.12, 60, 0.1), mat("4a4d52", 0.85, grain=26))
    for x, h in ((-0.5, "eceae2"), (0.5, "f2b822")):
        box((x, 0, 0.007), (0.018, 60, 0.004), mat(h, 0.6))
    for k in range(-20, 20):
        for x in (-0.17, 0.17):
            box((x, k * 0.6, 0.007), (0.014, 0.24, 0.004), mat("eceae2", 0.6))
    car = Car("d8572e")
    car.root.scale = (s * 1.15,) * 3
    trail_ = [box((x, 0, 0.012), (0.03, 1, 0.004), clear("ff8a4a", 0.75, 0.5, 0.8)) for x in (-0.07, 0.07)]
    rule = mat("ffffff", 0.5, light=1.3)
    X = -0.74
    bar = box((X, 0, 0.03), (0.03, 1, 0.01), rule)
    ticks = [box((X - (0.03 if k % 5 else 0.05), L / 2 - L * k / 10, 0.03), (0.09 if k % 5 else 0.15, 0.018, 0.01), rule) for k in range(11)]
    for k in range(16):
        rng = random.Random(k)
        i = rng.choice((-1, 1))
        o = oak((i * rng.uniform(1.15, 1.9), rng.uniform(-3, 3), 0), 0.11 * rng.uniform(0.8, 1.4), k)
        if i < 0:
            o.location.x -= 0.25

    def go(t, u, n):
        a = when(9, "one second")
        k = clamp((t - a) / 1.0)
        y = L / 2 - L * k
        car.root.location = (-0.0, y, 0)
        roll_wheels(car, -k * 60)
        for o in trail_:
            o.scale.y = max(1e-3, L * k)
            o.location.y = L / 2 - L * k / 2 + 0.2
        bar.scale.y = max(1e-3, L * k)
        bar.location.y = L / 2 - L * k / 2
        for j, o in enumerate(ticks):
            o.hide_render = k < j / 10 - 1e-6 or k <= 0
        cam((0.06, -0.12, 6.3 - 0.25 * u), (0.06, 0.0, 0), 48, 0, 0.0006)
        c = bpy.context.scene.camera
        c.rotation_euler = (0, 0, rad(6 - 3 * u))

    return go


def roadside(n):
    """Off the road, behind the rail, on the phone."""
    day(1.2)
    road = Highway(gap=(1, -6.0, -2.4))
    road.go(2)
    car = Car(BLUE_, see=0.3)
    x = -LANE * 0.98
    car.root.location = (x, 0.2, 0)
    lamps = Flashers(car)
    m = cast("mike")
    from shots import phone

    phone_ = phone()
    phone_.scale = (1.05,) * 3
    lamp((x - 4.4, -5.2, 3.0), 190, "fff4e2", 1.2, (x - 2.6, -1.4, 1.2))
    tow = lorry_tow()
    X = road.x0 - 1.25

    def go(t, u, n):
        lamps.go(t, True, 0)
        k = 0 if n == "stopped" else 1
        body(m, (X, -1.7, 0), -14 if not k else 6, 0, 0, 0, 0.18)
        if not k:
            q = smooth(u, 0.35, 0.6)
            look(m, 2, 0, 26 * (1 - q) - 6 * q)
            face(m, t, Focus=0.45, OpenMouth=0.01)
            update()
            show(phone_, False)
            for s, i in sides:
                contact(m, s, at(m, (-i * 0.13, -0.275 + 0.04 * (i < 0), 1.31 - 0.02 * i)), at(m, (i * 0.44, -0.33, 1.04)), to(m, (-i * 0.93, 0.08, 0.36)), to(m, (0, 1, 0)), 14)
        else:
            look(m, 2, -4, -8)
            face(m, t, Focus=0.35, OpenMouth=0.1 + 0.14 * abs(sin(t * 9)))
            update()
            show(phone_, True)
            hq = head_q(m)
            ear = joint(m, "Head") + hq @ V((0.118, -0.03, 0.045))
            phone_.location = ear
            phone_.rotation_euler = (hq @ (Q((0, 0, 1), rad(90)) @ Q((0, 1, 0), rad(14)))).to_euler()
            contact(m, "Left", ear + hq @ V((0.022, -0.01, -0.03)), at(m, (0.62, -0.1, 1.05)), hq @ V((-0.05, 0.2, 1)), hq @ V((-1, 0, 0)), 34)
        tow.location = (x, mix(17, 11.5, u) if k else 60, 0)
        if n == "stopped":
            cam((X + 0.75, -5.3 + 0.3 * u, 1.5), (X + 0.25, 0, 1.12), 32, 0, 0.0015)
        else:
            cam((X - 1.1, -4.6 + 0.15 * u, 1.62), (X + 0.75, 0, 1.36), 33, 0, 0.0015)

    return go


def lorry_tow():
    r = obj(None, (0, 0, 0))
    y_, dark = mat("ffb81f", 0.3), mat("22272e", 0.5)
    box((0, -1.6, 1.35), (2.2, 1.9, 1.7), y_, 0.2, r)
    box((0, -2.56, 1.7), (1.9, 0.06, 0.66), mat("1b2836", 0.15), 0.05, r)
    box((0, -2.6, 0.85), (1.7, 0.08, 0.36), dark, 0.04, r)
    box((0, 1.2, 0.85), (2.2, 4.0, 0.3), dark, 0.04, r)
    rod((0, 0.3, 1.0), (0, 2.9, 2.3), 0.13, y_, r)
    for i in (-1, 1):
        box((i * 0.8, -2.62, 0.95), (0.3, 0.05, 0.2), mat("fff2cf", 0.3, light=4), 0.03, r)
        box((i * 0.5, -1.7, 2.28), (0.42, 0.22, 0.14), mat("ff9a1a", 0.3, light=6), 0.04, r)
        for y in (-1.7, 1.9):
            cyl((i * 0.98, y, 0.46), 0.46, 0.3, mat("14161a", 0.85), r).rotation_euler.y = pi / 2
    return r


def recall(n):
    """The two faults first, then the size of the recall."""
    if n == "recall":
        studio("1f4a5e", "2a5f75")
        return two_faults()
    studio("1f4a5e", "2a5f75")
    N = 9
    protos = [Car(h, interior=False, see=0.6) for h in ("d8572e", "2f6fb5", "e6e2d8", "3f8f6a", "f2b822")]
    # One joined mesh per colour, then plain instances.
    kinds = []
    for c in protos:
        update()
        g = bmesh.new()
        ms = []
        for o in c.root.children_recursive:
            if o.type != "MESH":
                continue
            j = len(g.faces)
            tmp = o.data.copy()
            tmp.transform(o.matrix_world)
            m = o.material_slots[0].material
            if m not in ms:
                ms.append(m)
            g.from_mesh(tmp)
            g.faces.ensure_lookup_table()
            for f in g.faces[j:]:
                f.material_index = ms.index(m)
            bpy.data.meshes.remove(tmp)
        d = bpy.data.meshes.new("toy")
        g.to_mesh(d)
        g.free()
        for m in ms:
            d.materials.append(m)
        kinds.append(d)
        for o in [c.root] + list(c.root.children_recursive):
            o.hide_render = True
    toys = []
    for j in range(20):
        for i in range(11):
            o = obj(kinds[(i * 3 + j * 2) % 5])
            o.scale = (0.1,) * 3
            o.rotation_euler.z = rad(28)
            o.location = ((i - 5) * 0.33, -0.9 + j * 0.42, 0)
            toys.append((o, (abs(i - 5) + j * 0.7)))

    def go(t, u, n):
        a = when(10, "recalls")
        for o, r_ in toys:
            q = (t - a + 0.12) * 1.0 - 0.075 * r_
            k = spring(q * 2.2) if q > 0 else 0
            o.scale = (0.1 * max(1e-3, k),) * 3
            o.hide_render = q <= 0
        z = smooth(u, 0, 0.75)
        cam((0.0, mix(-2.4, -4.0, z), mix(1.0, 2.9, z)), (0, mix(-0.45, 0.75, z), 0.1), 33, 0, 0.001)

    return go


def two_faults():
    """A mat over a pedal, a pedal that will not come back."""
    lamp((-0.4, -2.2, 1.6), 60, "fff0dc", 0.8, (0, 0, 0.8))
    sets = []
    for x, mat_on in ((-0.42, True), (0.42, False)):
        r = obj(None, (x, 0, 0.62))
        box((0, 0.12, 0.28), (0.72, 0.05, 1.05), mat("2a5f75", 0.7), 0.06, r)
        ped = obj(None, (0, 0.02, 0.72), r)
        steel_ = mat("c6d0d6", 0.3, 0.5)
        rod((0, 0, 0), (0, -0.09, -0.36), 0.018, steel_, ped)
        q = obj(None, (0, -0.1, -0.5), ped)
        q.rotation_euler.x = rad(-16)
        box((0, 0, 0), (0.17, 0.04, 0.36), mat("1d2026", 0.5), 0.02, q)
        for k in range(6):
            box((0, -0.024, -0.13 + 0.052 * k), (0.13, 0.012, 0.014), steel_, 0.004, q)
        m = None
        if mat_on:
            m = obj(None, (0, -0.16, -0.18), r)
            n = 18
            v = [(sx * 0.3, -0.54 + 0.30 * k / n, 0.42 * (k / n) ** 2.2) for k in range(n) for sx in (-1, 1)]
            o = mesh((0, 0, 0), v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n - 1)], mat("d0432f", 0.7), m)
            o.modifiers.new("t", "SOLIDIFY").thickness = 0.02
            dark = mat("26282c", 0.8)
            line = lambda x, a, b: pipe([(x, *v[2 * k][1:]) for k in (a, (2 * a + b) // 3, (a + 2 * b) // 3, b)], 0.008, dark, m)
            for x in (-0.3, 0.3):
                line(x, 0, 17).data.bevel_depth = 0.014
            for x in np.linspace(-0.22, 0.22, 6):
                line(x, 2, 15).location.y = -0.004
            for k in (0, 17):
                rod((-0.3, *v[2 * k][1:]), (0.3, *v[2 * k][1:]), 0.014, dark, m)
        sets.append((r, ped, m))

    def go(t, u, n):
        a, b = when(10, "loose"), when(10, "sticky")
        for (r, ped, m), at_ in zip(sets, (a, b)):
            k = spring((t - at_ + 0.1) * 1.8) if t > at_ - 0.1 else 0
            r.scale = (max(1e-3, k),) * 3
            show(r, k > 0)
        r, ped, m = sets[0]
        z = smooth(t, a + 0.25, a + 0.6)
        m.location = (0, mix(-0.5, 0.02, z), -0.12)
        ped.rotation_euler.x = 0
        r, ped, m = sets[1]
        ped.rotation_euler.x = rad(11 * smooth(t, b + 0.1, b + 0.25) - 1.5 * abs(sin(t * 16)) * (t > b + 0.35))
        cam((0.1 - 0.15 * u, -3.15 + 0.12 * u, 1.35), (0, 0, 0.95), 34, 0, 0.001)

    return go


NEW = {"heavy": heavy, "hold": hold, "neutral": shifter, "scream": howl, "gears": gears, "hazards": rolling, "shoulder": rolling, "halt": rolling,
       "feeds": feeds, "hundred": hundred, "stopped": roadside, "tow": roadside, "recall": recall, "millions": recall}
SCANS = {"heavy", "hold"}
