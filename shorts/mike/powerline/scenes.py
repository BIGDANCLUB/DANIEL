"""Pictures for PWR-006. Each scene function returns animate(t, u, name)."""

from script import *
from street import *
from natural import Natural

E_ = 90  # facing away from the driver's side


def limbs_arcs(r, t, off=(0.14, 0, 0)):
    """Links that wander over the body, pushed toward the lens."""
    J = lambda k: joint(r, k) + V(off)
    return [
        (J("RightHand"), J("Spine2")), (J("LeftHand"), J("Spine2")), (J("Spine2"), J("Hips")), (J("Hips"), J("LeftFoot")),
        (J("Hips"), J("RightFoot")), (J("Head"), J("RightHand")), (J("LeftLeg"), J("RightLeg")),
    ]


def storm_light(flash=True):
    a = lamp((4.6, 3.4, 3.8), 330, "ffd9a0", 0.9, (1.0, 0, 0.9))
    b = lamp((3.6, -3.4, 2.6), 170, "a9c8ff", 1.4, (1.0, 0, 1.0))
    z = lamp((-3.4, -4.5, 5.0), 0, "d8e8ff", 1.0, (0, 0, 1.0))
    return a, b, z


def flash(t, at, d=0.3):
    q = (t - at) / d
    return 0 if q < 0 or q > 1 else (1 - q) * (0.55 + 0.45 * sin(q * 38))


def step_out(r, k, t=0, tense=0.0, y=0.0):
    """One foot still on the sill, one reaching for the road. k 0 seated edge, 1 planted."""
    x = 1.3
    body(r, (x, y, 0), E_, 0.02 + 0.1 * (1 - k), 8 - 10 * tense, 0, 0.13, 0.2, lift=(0.3 * (1 - k), SILL), toe=(-14 * (1 - k), 0), back=0.16)


def hold_frame(r, car, side="Right", u=0.75):
    p = car.rim(u)
    contact(r, side, p + V((0, 0.0, 0.012)), at(r, (-0.6, 0.0, 1.05)), V((0.1, -0.9, -0.12)), V((0, 0, -1)), 52)


# ---------------------------------------------------------------- the man who got out


def first_step(n):
    """Door, foot, current. Used for the cold open and for the mistake itself."""
    night()
    street()
    car = Car("b5332a")
    rain = Rain(centre=(2.2, 0.4))
    wire_on_hood()
    warm, cool, bolt = storm_light()
    lamp((0.3, 0.2, 1.75), 14, "ffd9a0", 0.3)
    zap = lamp((2.6, 0.9, 1.4), 0, "bfe0ff", 0.4, (1.0, 0, 0.9))
    r, lids = driver()
    if n == "foot":  # close on a bent ankle: the shaft must stay inside the cuff
        tuck_boots(r, 0.1, 0.5)
    arcs = Arc(9, 0.008, seg=11)
    ground = Arc(6, 0.007, seg=8)
    spit = Sparks(40, seed=5)

    def go(t, u, n):
        T = t - SHOTS[n][0]
        if n == "out":
            k = smooth(u, 0.0, 0.35)
            car.open(k)
            s = smooth(u, 0.4, 0.78)
            step_out(r, s)
            look(r, 8, 8 * sin(t * 15), 34 * sin(t * 12))
            lids.value = -0.5
            on = u > 0.8
        elif n == "open":
            k = smooth(u, 0.2, 0.75)
            car.open(k)
            in_seat(r, 0.42 + 0.06 * smooth(u, 0.6, 1), 4)
            look(r, 10, 0, 40 * smooth(u, 0.05, 0.3))
            lids.value = -0.1
            on = False
        elif n == "foot":
            car.open(1)
            s = smooth(u, 0.15, 0.85)
            step_out(r, s)
            look(r, 24, 0, 0)
            lids.value = 0
            on = False
        else:
            car.open(1)
            step_out(r, 1, tense=1)
            look(r, -16 + 4 * sin(t * 47), 6 * sin(t * 41), 5 * sin(t * 37))
            lids.value = -0.9 if int(t * 12) % 3 else 1.2
            on = True
        update()
        if n == "open":
            p = car.door.matrix_world @ V((-0.09, 0.72, 0.9))
            contact(r, "Left", p, at(r, (0.55, 0.0, 1.05)), V((0.75, -0.5, -0.1)), V((0.6, 0, -0.6)), 40)
            contact(r, "Right", V((0.24, -0.56, 1.06)), at(r, (-0.5, 0, 1.0)), V((0.2, -0.9, 0.2)), V((0, -0.2, -1)), 60)
        else:
            hold_frame(r, car)
            if n in ("jolt", "wire"):
                w = 0.05 * sin(t * 53)
                contact(r, "Left", at(r, (0.42 + w, -0.26, 1.42 + w)), at(r, (0.75, 0.1, 1.2)), to(r, (0.4, -0.5, 0.75)), to(r, (0, -1, 0.1)), 4)
            else:
                hang_arm(r, "Left", 1, 0.12, 0.42, 0.3, 24)
                if n == "out":  # flapping while he scrambles
                    w = sin(t * 17)
                    contact(r, "Left", at(r, (0.5 + 0.06 * w, -0.24, 1.18 + 0.2 * sin(t * 17 + 1))), at(r, (0.75, 0.1, 1.05)), to(r, (0.45, -0.5, 0.7)), to(r, (0, -1, 0)), 10)
        live = on and (n != "wire" or u > 0.02)
        face(r, t, Fear=1)
        if live:
            r.location += V((0.006 * sin(t * 61), 0.006 * sin(t * 71), 0))
            update()
        arcs.go(t, limbs_arcs(r, t, (0.15, 0.05, 0)), 0.1, live)
        f = joint(r, "LeftFoot")
        ground.go(t + 3, [((f.x, f.y, 0.05), (f.x + 0.9 * cos(a), f.y + 0.9 * sin(a), 0.03)) for a in np.linspace(-1.2, 1.6, 6)], 0.07, live)
        spit.go(t, (f.x, f.y, 0.06), live, 0.45)
        zap.data.energy = (190 + 160 * sin(t * 71)) if live else 0
        bolt.data.energy = 2600 * flash(t, SHOTS[n][0] + 0.05) if n in ("out", "open") else 0
        if n == "foot":
            cam((3.0 - 0.2 * u, 1.55, 0.62), (1.32, 0, 0.42 + 0.1 * u), 36, 0, 0.002)
        elif n == "open":
            cam((3.7 - 0.2 * u, 1.75, 1.55), (0.72, -0.1, 1.12), 34, 0, 0.002)
        elif n == "out":
            cam((3.9 - 0.3 * u, 1.75, 1.3), (1.05, -0.1, 1.12), 30, 3 - 3 * u, 0.008)
        else:
            cam((3.7 - 0.35 * u, 1.7, 1.25), (1.12, -0.1, 1.1), 31, 4 * sin(t * 17), 0.016)
        rain.go(t)

    return go


def down(n):
    """On the wet road beside the open door. Eyes shut."""
    night()
    street()
    car = Car("b5332a")
    car.open(1)
    rain = Rain(centre=(2.4, 0.6))
    wire_on_hood()
    warm, cool, bolt = storm_light()
    r, lids = driver()
    arcs = Arc(5, 0.006, seg=8)
    spit = Sparks(22, seed=8)

    def go(t, u, n):
        k = smooth(u, 0.0, 0.3)
        lids.value = mix(0.4, 1.6, k)

        def fall():
            body(r, (1.35, 0.1, 0), E_, 0.5, 30, 0, 0.14, 0.15)
            hang_arm(r, "Left", 1, 0.5, 0.3)
            hang_arm(r, "Right", -1, 0.5, 0.3)

        def flat():
            lying(r, (1.45, -0.55), -14, 0.13, 8, 0.2, 0.1)
            spread_arms(r, 0.9, -0.7)
            look(r, 0, 0, -26)

        mixpose(r, fall, flat, k)
        face(r, t, OpenMouth=0.05)
        update()
        h = joint(r, "Hips")
        arcs.go(t, [((h.x - 0.2, h.y + 0.5 * i, 0.06), (h.x + 0.55, h.y + 0.5 * i + 0.3, 0.05)) for i in (-1, 0, 1, 2)], 0.08, u < 0.4)
        spit.go(t, h, u < 0.4, 0.4)
        bolt.data.energy = 2400 * flash(t, SHOTS[n][0] + 0.7, 0.35)
        cam((2.75 - 0.1 * u, -1.75 + 0.15 * u, 2.45 - 0.2 * u), (1.5, 0.52, 0.12), 31, -7 + 4 * u, 0.012 * (1 - k) + 0.002)
        rain.go(t)

    return go


def pole_top(n):
    """Crack, tilt, and the wire lets go."""
    night(spin=2.0)
    street()
    root, top, pins = pole((0, 0, 0))
    root.location = (0, 0, 0)
    far, _, fp = pole((0.6, 26, 0))
    wires = []
    for k, x in enumerate((-0.98, -0.45, 0.45, 0.98)):
        c = pipe([(x, 0, 7.07), (x + 0.3, 13, 6.2), (x + 0.6, 26, 7.07)], 0.018, mat("101215", 0.5))
        d = pipe([(x, 0, 7.07), (x - 0.2, -9, 6.3), (x - 0.4, -18, 7.07)], 0.018, mat("101215", 0.5))
        wires.append((c, d, x))
    lamp((2.6, -3.2, 5.4), 420, "bcd2ff", 1.2, (0, 0, 6.2))
    lamp((-2.6, -2.4, 4.4), 210, "ffcf96", 1.0, (0, 0, 6.2))
    bolt = lamp((-3, 5, 9), 0, "e4efff", 1.5, (0, 0, 6))
    pop = lamp((0.4, -0.5, 6.9), 0, "bfe0ff", 0.4)
    arcs, spit = Arc(5, 0.012, seg=8), Sparks(60, seed=2, s=0.018)
    rain = Rain(centre=(0, 0), size=(9, 9, 11))
    chips = [box((0, 0, 0), (0.05, 0.03, 0.2), mat("a87d55", 0.9)) for _ in range(9)]

    def go(t, u, n):
        a = SHOTS[n][0] + 0.62
        q = max(0, t - a)
        fall = min(1, q * 1.05) ** 2 * 30
        top.location = (0, 0, 0)
        R = Matrix.Translation((0, 0, 4.4)) @ Matrix.Rotation(rad(fall), 4, "Y") @ Matrix.Translation((0, 0, -4.4))
        top.matrix_basis = R
        for c, d, x in wires:
            p = R @ V((x, 0, 7.07))
            for w, mid in ((c, V((x + 0.3, 13, 6.2 - 0.02 * fall))), (d, V((x - 0.2, -9, 6.3 - 0.05 * fall)))):
                b = w.data.splines[0].bezier_points
                b[0].co = p
                if w is d and x > 0.9 and q > 0:
                    b[1].co = V((x + 0.6 * q, -2.0, 6.2 - 5 * q * q))
                    b[2].co = V((x + 1.2 * q, -4.5 + q, max(-1, 5.6 - 9 * q * q)))
                else:
                    b[1].co = mid
        for k, o in enumerate(chips):
            o.location = (0.1 * sin(k * 2.1) + q * 1.4 * cos(k * 1.3), -0.15 - q * abs(sin(k)) * 1.8, 4.4 + q * (2.2 * abs(cos(k * 1.7))) - 4.9 * q * q)
            o.rotation_euler = (k + q * 9, k * 2 + q * 7, 0)
            o.hide_render = q <= 0
        p = R @ V((0.98, 0, 7.05))
        on = 0 < q < 0.75
        arcs.go(t, [(p, p + V((0.8 * cos(i * 1.9), -0.4, 0.7 * sin(i * 1.9)))) for i in range(5)], 0.12, on)
        spit.go(t, p, q > 0, 1.5, 1.1)
        pop.location = p + V((0.2, -0.5, 0.2))
        pop.data.energy = (380 + 300 * sin(t * 71)) if on else 0
        bolt.data.energy = 9000 * flash(t, a - 0.32, 0.36)
        cam((1.9 - 0.2 * u, -7.6, 3.5), (0.35, 0, 6.0 - 0.3 * u), 34, 3 * sin(t * 4) * u, 0.01)
        rain.go(t)

    return go


def hood(n):
    """Through the windshield: the wire lands; then nothing happens."""
    night()
    street(spin=0)
    car = Car("b5332a" if n in ("drop", "listen") else "2f6fb5", see=0.05)
    mike = n not in ("drop", "listen")
    lamp((0.38, -0.5, 1.7), 11 if mike else 9, "ffdcae", 0.3)
    lamp((0.4, -0.72, 1.13), 3.0, "9fd8ff", 0.25)
    lamp((2.6, -4.6, 2.9), 210, "b4ccff", 1.2, (0, -1.2, 1.1))
    lamp((-3.0, -3.6, 3.2), 150, "ffcf96", 1.0, (0, -1.2, 1.0))
    bolt = lamp((-2, -6, 7), 0, "e4efff", 1.5, (0, 0, 1))
    land = lamp((0.1, -2.1, 1.7), 0, "bfe0ff", 0.4)
    arcs, spit = Arc(7, 0.009, seg=9), Sparks(70, seed=2, s=0.012)
    rain = Rain(centre=(0, -2.4))
    if n == "drop":
        line = pipe([(3.0, -5.5, 6.9), (1.6, -2.4, 4), (0.5, -1.62, 3), (-0.6, -1.65, 3), (-1.25, -2.05, 3)], 0.019, mat("101215", 0.5))
    else:
        line, tip = wire_on_hood()
    if mike:
        r = cast("mike")
        phone_ = None
        if n == "call":
            from shots import phone

            phone_ = phone()
            phone_.scale = (1.05,) * 3
    else:
        r, lids = driver()
    if n == "smoke":
        fume = sprites(56, "b9bec4", 7, 0.5, 0.55)
        ember = lamp((0.1, -1.7, 1.35), 0, "ff7a2a", 0.4)

    def go(t, u, n):
        a = SHOTS[n][0] + 0.55
        q = t - a
        if n == "drop":
            k = clamp((t - SHOTS[n][0]) / 0.55) ** 2
            end = [V((3.0, -5.5, 6.9)), V((1.9, -2.6, 2.6)), V((0.55, -1.62, 1.155)), V((-0.6, -1.62, 1.15)), V((-1.25, -2.05, 0.04))]
            hop = 0.16 * max(0, sin(min(q, 0.3) / 0.3 * pi)) if q > 0 else 0
            for b, p, h in zip(line.data.splines[0].bezier_points, end, (0, 1.6, 3.0, 3.4, 3.6)):
                b.co = p + V((0, 0, h * (1 - k) + hop))
            on = 0 < q < 0.85
            arcs.go(t, [(V((x, -1.62, 1.17)), V((x + 0.5 * cos(i * 2.2), -1.62 - 0.5 * abs(sin(i * 1.7)), 1.3 + 0.35 * abs(cos(i))))) for i, x in enumerate(np.linspace(-0.7, 0.7, 7))], 0.1, on)
            spit.go(t, (0.1, -1.7, 1.18), 0 < q < 1.3, 1.0)
            land.data.energy = (260 + 200 * sin(t * 73)) if on else 0
            bolt.data.energy = 5000 * flash(t, a, 0.4)
            in_seat(r, 0.4, 0)
            k2 = smooth(q, 0, 0.12)
            look(r, 2 - 6 * k2, 0, 0)
            lids.value = -0.9 * k2
            face(r, t, Fear=k2)
            r.location.z += 0.04 * max(0, sin(clamp(q / 0.25) * pi))
        else:
            for o in (arcs,):
                o.go(t, [], on=False)
            spit.go(t, (0, 0, 0), False)
        if n == "listen":
            in_seat(r, 0.4, 6)
            b_ = smooth(t, when(5, "no sound") - 0.15, when(5, "no sound") + 0.15)
            c_ = smooth(t, when(5, "so he") - 0.05, when(5, "so he") + 0.3)
            look(r, 10 - 4 * c_, 9 * b_ * (1 - c_), 14 * sin(t * 2.1) * (1 - b_) - 16 * b_ * (1 - c_))
            lids.value = -0.4 + 0.5 * c_
            face(r, t)
        if n in ("drop", "listen"):
            update()
            for s, i in sides:
                p = V((0.4 + i * 0.165, -0.545, 1.075))
                if n == "listen" and s == "Left":
                    ear = joint(r, "Head") + head_q(r) @ V((0.13, -0.02, 0.07))
                    p = p.lerp(ear, b_ * (1 - c_))
                    contact(r, s, p, at(r, (0.62, -0.05, 1.05)), V((-0.1, -0.7, 0.5)).lerp(V((-0.1, 0.0, 1)), b_ * (1 - c_)), V((-0.3, 0.1, -1)).lerp(V((-0.7, 0.7, 0)), b_ * (1 - c_)), 58 - 40 * b_ * (1 - c_))
                else:
                    contact(r, s, p, at(r, (i * 0.62, 0, 0.95)), V((-i * 0.1, -0.75, 0.5)), V((-i * 0.3, -0.1, -1)), 60)
            cam((0.0 - 0.1 * u, -4.15 + 0.35 * u, 1.75), (0.16, -0.7, 1.28), 34 + (6 * u if n == "listen" else 0), 2 * sin(t * 19) * (n == "drop") * (q > 0) * max(0, 1 - q), 0.003)
        elif mike:
            in_seat(r, 0.4, 1)
            update()
            wheel = lambda s, i: contact(r, s, V((0.4 + i * 0.168, -0.545, 1.075)), at(r, (i * 0.64, 0.05, 0.95)), V((-i * 0.1, -0.75, 0.5)), V((-i * 0.3, -0.1, -1)), 60)
            lap = lambda s, i: contact(r, s, knee(r, s).lerp(joint(r, s + "UpLeg"), 0.35) + V((0, 0, 0.115)), at(r, (i * 0.62, 0.05, 0.92)), V((-i * 0.15, -1, -0.02)), V((0, 0, -1)), 12)
            if n == "hero":
                k = smooth(t, when(6, "mike") - 0.25, when(6, "mike") + 0.25)
                look(r, 4 - 5 * k, 0, 12 * (1 - k))
                face(r, t, down=8 * (1 - k), Focus=0.55, Smile=0.3 * k, OpenMouth=0.01)
                update()
                wheel("Left", 1), wheel("Right", -1)
                spit.go(t, (-1.2, -2.0, 0.06), True, 0.5)
                bolt.data.energy = 3800 * flash(t, SHOTS[n][0] + 0.3, 0.4)
                cam((-0.12 + 0.2 * u, -4.2 + 1.05 * u, 1.8 - 0.08 * u), (0.14 + 0.1 * u, -0.6, 1.3 + 0.04 * u), 34 + 3 * u, 0, 0.002)
            elif n == "stays":
                look(r, 0, 0, -4)
                face(r, t, Focus=0.4, Smile=0.15)
                update()
                lap("Left", 1), lap("Right", -1)
                cam((0.62, -2.75 + 0.15 * u, 1.62), (0.4, -0.2, 1.32), 38, 0, 0.0015)
            elif n == "call":
                look(r, 2, -4, 12)
                face(r, t, Focus=0.5, OpenMouth=0.1 + 0.14 * abs(sin(t * 9)))
                update()
                q_ = head_q(r)
                ear = joint(r, "Head") + q_ @ V((0.118, -0.03, 0.045))
                phone_.location = ear
                phone_.rotation_euler = (q_ @ (Q((0, 0, 1), rad(90)) @ Q((0, 1, 0), rad(14)))).to_euler()
                contact(r, "Left", ear + q_ @ V((0.022, -0.01, -0.03)), at(r, (0.62, -0.1, 1.05)), q_ @ V((-0.05, 0.2, 1)), q_ @ V((-1, 0, 0)), 34)
                lap("Right", -1)
                cam((0.75, -2.55 + 0.1 * u, 1.62), (0.42, -0.2, 1.36), 42, 0, 0.0015)
            elif n == "smoke":
                k = smooth(t, when(9, "smoke") - 0.15, when(9, "smoke") + 0.2)
                g = smooth(t, when(9, "only") - 0.1, when(9, "only") + 0.3)
                look(r, 6 - 2 * g, 0, -8 * k + 34 * g)
                face(r, t, Focus=0.7, Fear=0.2 * k, OpenMouth=0.02)
                update()
                wheel("Right", -1)
                p = V((0.4 + 0.168, -0.545, 1.075)).lerp(car.door.matrix_world @ V((-0.09, 0.72, 0.9)), g)
                contact(r, "Left", p, at(r, (0.62, 0.0, 1.0)), V((-0.1, -0.75, 0.5)).lerp(V((0.75, -0.5, -0.1)), g), V((-0.3, -0.1, -1)).lerp(V((0.6, 0, -0.6)), g), 56 - 16 * g)
                car.open(0.3 * smooth(t, when(9, "get") - 0.15, when(9, "out") + 0.1))
                ember.data.energy = 26 + 12 * sin(t * 23) + 6 * sin(t * 37)
                grow = smooth(u, -0.1, 0.35)
                cam((-0.35 + 0.3 * u, -4.05 + 0.3 * u, 1.72), (0.14, -0.7, 1.3), 34, 0, 0.002)
                for o, d, b in fume:
                    q_ = (t * 0.42 + b) % 1.0
                    o.location = (-0.35 + 0.3 * d.x + 0.9 * q_ * 0.4 - 0.5 * q_, -1.6 + 0.12 * d.y - 0.2 * q_, 1.1 + 1.9 * q_)
                    s = (0.1 + 0.42 * q_) * grow * min(1, (1 - q_) * 3)
                    o.scale = (s + 1e-4,) * 3
                aim(fume)
        rain.go(t)

    return go


def rescuer(n):
    """The neighbour comes running, one step too close."""
    night()
    street()
    car = Car("b5332a")
    car.open(1)
    wire_on_hood()
    warm, cool, bolt = storm_light()
    r, lids = driver()
    w, wl = neighbour()
    rain = Rain(centre=(3.2, 1.2))
    arcs, more = Arc(6, 0.006, seg=9), Arc(8, 0.008, seg=9)
    spit = Sparks(40, seed=6)
    zap = lamp((3.6, 0.6, 1.6), 0, "bfe0ff", 0.4, (2.4, 1.6, 0.9))

    def go(t, u, n):
        T = t - SHOTS["neighbor"][0]
        step_out(r, 1, tense=1)
        look(r, -10 + 3 * sin(t * 47), 0, 0)
        lids.value = -0.6
        face(r, t, Fear=1)
        update()
        hold_frame(r, car)
        contact(r, "Left", at(r, (0.4, -0.28, 1.3)), at(r, (0.7, 0.1, 1.1)), to(r, (0.3, -0.6, 0.6)), to(r, (0, -1, 0.1)), 6)
        r.location += V((0.005 * sin(t * 61), 0.005 * sin(t * 71), 0))
        update()
        arcs.go(t, limbs_arcs(r, t, (0.14, 0.06, 0)), 0.09, True)
        yaw = -62
        run = lambda: gait(w, T, (5.9, 4.0, 0), yaw, 2.35, 0.62, running=True, lean=10)
        if n == "neighbor":
            run()
            look(w, 0, 0, 0)
            wl.value = -0.5
            face(w, t, Fear=0.8)
            update()
            on = False
        else:
            k = smooth(u, 0.0, 0.25)
            p = V((2.75, 2.28, 0))

            def freeze():
                body(w, p, yaw, 0.09, 6, 0, 0.13, 0.27)

            gait_t = SHOTS["close"][0] - SHOTS["neighbor"][0]
            mixpose(w, lambda: gait(w, gait_t, (5.9, 4.0, 0), yaw, 2.35, 0.62, running=True, lean=10), freeze, k)
            on = u > 0.2
            look(w, -14 + 4 * sin(t * 43) * on, 6 * sin(t * 39) * on, 0)
            wl.value = -0.9
            face(w, t, Fear=1)
            update()
            for s, i in sides:
                contact(w, s, at(w, (i * 0.36, -0.36, 1.3 + 0.03 * sin(t * 53 + i))), at(w, (i * 0.65, 0.05, 1.1)), to(w, (i * 0.3, -0.6, 0.6)), to(w, (0, -1, 0.1)), 5)
            if on:
                w.location += V((0.006 * sin(t * 67), 0.006 * sin(t * 59), 0))
                update()
        off = (0.1, 0.02, 0.0)
        more.go(t + 5, [(joint(w, "LeftFoot") + V(off), joint(w, "LeftLeg") + V(off)), (joint(w, "LeftLeg") + V(off), joint(w, "Hips") + V(off)), (joint(w, "Hips") + V(off), joint(w, "RightLeg") + V(off)), (joint(w, "RightLeg") + V(off), joint(w, "RightFoot") + V(off)), (joint(r, "LeftFoot"), joint(w, "LeftFoot")), (joint(w, "Hips") + V(off), joint(w, "Spine2") + V(off))], 0.09, on)
        f = joint(w, "LeftFoot")
        spit.go(t, (f.x, f.y, 0.05), on, 0.45)
        zap.data.energy = 150 + 110 * sin(t * 71) + 190 * on
        if n == "neighbor":
            cam((4.7 - 0.4 * u, -2.6, 1.5), (5.2 - 2.4 * u, 3.5 - 1.2 * u, 0.98), 36, 2 * sin(t * 6), 0.01)
        else:
            cam((5.5, 3.1, 1.45), (2.0, 1.15, 0.95), 31, 3 * sin(t * 15) * on, 0.012)
        rain.go(t)

    return go


def umbrella(n):
    """An umbrella rolling on the wet road, and nobody under it."""
    night()
    street()
    car = Car("b5332a")
    car.open(1)
    wire_on_hood()
    storm_light()
    rain = Rain(centre=(2.8, 1.4))
    r = obj(None, (2.9, 1.7, 0.3))
    n_ = 8
    m1, m2 = mat("e0b030", 0.5, light=0.05), mat("c8952a", 0.5, light=0.05)
    R = 0.55
    for k in range(n_):
        a, b = 2 * pi * k / n_, 2 * pi * (k + 1) / n_
        v, f = [], []
        for j in range(7):
            q = j / 6 * 1.12
            for i in range(5):
                w = a + (b - a) * i / 4
                sag = 1 - 0.05 * sin(pi * i / 4) * (j / 6) ** 2
                v.append((R * sin(q) * cos(w) * sag, R * sin(q) * sin(w) * sag, R * cos(q) - R * 0.43))
        for j in range(6):
            for i in range(4):
                f.append((j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5))
        smooth_(mesh((0, 0, 0), v, f, (m1, m2)[k % 2], r))
        rod((0, 0, R * 0.55), (R * 0.9 * cos(a), R * 0.9 * sin(a), R * 0.43 - R * 0.43), 0.004, mat("9aa5ab", 0.3, 0.6), r)
    rod((0, 0, R * 0.62), (0, 0, -0.52), 0.009, mat("9aa5ab", 0.3, 0.6), r)
    h = pipe([(0, 0, -0.5), (0, 0, -0.58), (0.045, 0, -0.63), (0.09, 0, -0.59)], 0.017, mat("3a2417", 0.5), r)

    def go(t, u, n):
        a = 0.5 + 0.35 * sin(u * 2.6)
        r.location = (2.85 + 0.12 * u, 1.6, 0.36)
        r.rotation_euler = (rad(112), rad(10 * sin(t * 2)), a)
        cam((3.75, 3.75 - 0.15 * u, 0.95), (2.55, 1.0, 0.42), 34, 0, 0.0012)
        rain.go(t)

    return go


# ---------------------------------------------------------------- diagrams


RINGS = ("ff3b22", "ff6a22", "ff9b26", "ffc832", "e6dc58", "a8c86a", "5f9a86", "36607a")


def ground_rings(n):
    """Voltage falls with distance; two feet on two rings is a circuit."""
    studio("1b2836", "24333f")
    if n == "rings":
        s = 0.155
        o = obj(None, (0, 0, 0))
        o.scale = (s,) * 3
        car = Car("d9dcd8", o)
        R = 35 * FT * s
        rows = [disc(0.24 + (R - 0.24) * k / 8, 0.24 + (R - 0.24) * (k + 1) / 8 - 0.02, h, 0.5) for k, h in enumerate(RINGS)]
        pipe([(0.55, -0.9, 1.5), (0.22, -0.32, 0.3), (0.06, -0.26, 0.182), (-0.12, -0.27, 0.178), (-0.19, -0.33, 0.012)], 0.0055, mat("0c0e10", 0.5))
        arcs = Arc(9, 0.004, seg=9)
        bar = [box((0, 0, 0.03), (0.02, 0.02, 0.05), mat("ffffff", 0.5, light=1.2)) for _ in range(2)]
        line = box((0, 0, 0.03), (1, 0.014, 0.014), mat("ffffff", 0.5, light=1.2))
    else:
        rows = [disc(0.3 + 0.36 * k, 0.3 + 0.36 * (k + 1) - 0.03, h, 0.45) for k, h in enumerate(RINGS)]
        for o in rows:
            o.location.x = -1.35
        r, lids = driver()
        flow = [ball((0, 0, 0), (0.07,) * 3, hot("fff3a0", 9)) for _ in range(16)]
        glow = Arc(5, 0.007, seg=10)

    def go(t, u, n):
        wave = (t * 1.6) % 1.0
        for k, o in enumerate(rows):
            p = o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            q = (k / 8 - wave) % 1.0
            p.default_value = (0.45 + 0.7 * math.exp(-((min(q, 1 - q)) * 7) ** 2)) * (1 if n == "legs" else smooth(t, SHOTS[n][0] + 0.06 * k, SHOTS[n][0] + 0.06 * k + 0.25))
        if n == "rings":
            far = 0.25 + 0.9 * math.exp(-(t - SHOTS[n][0]) * 2.2)
            arcs.go(t, [((-0.19, -0.33, 0.02), (-0.19 + far * cos(i * 1.3), -0.33 + far * sin(i * 1.3), 0.03)) for i in range(9)], 0.12)
            k = smooth(t, when(2, "thirty") - 0.15, when(2, "feet") + 0.1)
            L = R * k + 0.001
            line.scale.x = L
            line.location = (L / 2, -0.0, 0.32)
            for b, x in zip(bar, (0, L)):
                b.location = (x, 0, 0.32)
                b.scale = (1, 1, 2.2)
            T = t - SHOTS[n][0]
            for k, o in enumerate(rows):  # the rings burst outward one after another
                x = max(0, T - 0.045 * k) / 0.3
                g = max(0.02, (1 - math.exp(-5 * x) * cos(6 * x) * 1.15)) if x else 0.02
                o.scale = (g, g, 1)
            c = 1 - (1 - clamp(T / 0.75)) ** 3  # swoop up from beside the car
            z = rad(mix(-34, 0, c))
            d, h = mix(1.5, 4.3 - 0.15 * u, c), mix(0.45, 4.3, c)
            cam((d * sin(z) + 0.12 * (1 - u) * c, -d * cos(z), h), (0, 0.02, 0.0), mix(27, 29, c), mix(-9, 0, c), 0.0008)
        else:
            a, b = when(2, "one step"), when(2, "current")
            k = smooth(t, a + 0.05, a + 0.55)
            body(r, (0.0, 0.1, 0), 90, 0.07, 3, 0, 0.11, 0.06 + 0.3 * k, lift=(0.13 * sin(pi * k), 0))
            update()
            on = t > b - 0.3
            J = lambda q: joint(r, q) + V((0, -0.13, 0))
            back, front = "RightFoot", "LeftFoot"
            path = [V((J(back).x - 0.02, J(back).y, 0.05)), J("RightLeg"), J("Hips") + V((0, -0.05, -0.03)), J("LeftLeg"), V((J(front).x + 0.02, J(front).y, 0.05))]
            seg = [(p - q).length for p, q in zip(path[1:], path)]
            for i, o in enumerate(flow):
                d = ((t * 0.95 + i / len(flow)) % 1.0) * sum(seg)
                j = 0
                while j < 3 and d > seg[j]:
                    d -= seg[j]
                    j += 1
                o.location = path[j].lerp(path[j + 1], min(1, d / seg[j]))
                o.hide_render = not on
            glow.go(t, list(zip(path, path[1:])), 0.04, on)
            cam((0.28 - 0.1 * u, -2.5 + 0.1 * u, 0.72), (0.0, 0.05, 0.6), 34, 0, 0.0008)

    return go


def flamingo(n):
    """One leg, one rain boot, no worries."""
    studio("5a1f6e", "3a1550")
    rows = [disc(0.3 + 0.3 * k, 0.3 + 0.3 * (k + 1) - 0.025, h, 0.4) for k, h in enumerate(RINGS)]
    for o in rows:
        o.location.x = -1.0
    lamp((0.8, -2.4, 1.8), 90, "ffe6cc", 0.8, (0, 0, 0.9))
    b = obj(None, (0, 0, 0))
    pink, deep, black = mat("ff7f9f", 0.55), mat("f0527e", 0.6), mat("1b1b1f", 0.35)
    trunk = obj(None, (0, 0, 0.98), b)
    ball((0, 0, 0), (0.56, 0.36, 0.38), pink, trunk)
    ball((0.24, 0, 0.04), (0.34, 0.24, 0.24), pink, trunk)  # tail end
    for i in (-1, 1):
        for k in range(5):
            f = ball((0.05 + 0.07 * k, i * (0.15 - 0.012 * k), 0.04 - 0.022 * k), (0.36 - 0.02 * k, 0.09, 0.2 - 0.018 * k), deep if k % 2 else pink, trunk)
            f.rotation_euler.y = rad(10)
    neck = pipe([(-0.2, 0, 0.06), (-0.37, 0, 0.16), (-0.33, 0, 0.38), (-0.2, 0, 0.55), (-0.27, 0, 0.76)], 0.05, pink, trunk)
    neck.data.bevel_resolution = 4
    neck.data.resolution_u = 8
    head = obj(None, (-0.27, 0, 0.78), trunk)
    ball((0, 0, 0), (0.18, 0.15, 0.155), pink, head)
    for a, c, m, r in (((-0.06, 0, -0.01), (-0.15, 0, -0.045), mat("ffe2d2", 0.4), 0.036), ((-0.14, 0, -0.04), (-0.175, 0, -0.11), black, 0.03)):
        rod(a, c, r, m, head)
        ball(c, (2 * r,) * 3, m, head)
    for i in (-1, 1):
        ball((-0.028, i * 0.062, 0.022), (0.06, 0.04, 0.066), mat("ffffff", 0.2), head)
        ball((-0.036, i * 0.08, 0.022), (0.036, 0.018, 0.042), black, head)
        ball((-0.043, i * 0.0885, 0.031), (0.012, 0.006, 0.012), mat("ffffff", 0.2, light=1), head)
    leg = mat("f2708f", 0.5)
    rod((0.03, 0, 0.84), (0.03, 0, 0.26), 0.02, leg, b)
    ball((0.03, 0, 0.5), (0.062,) * 3, leg, b)
    up = obj(None, (0.05, -0.05, 0.86), b)
    rod((0, 0, 0), (-0.21, 0, -0.2), 0.019, leg, up)
    ball((-0.21, 0, -0.2), (0.056,) * 3, leg, up)
    rod((-0.21, 0, -0.2), (0.07, 0, -0.27), 0.017, leg, up)
    foot = mesh((0.07, 0, -0.27), [(0, 0, 0), (0.12, -0.045, -0.03), (0.135, 0, -0.035), (0.12, 0.045, -0.03)], [(0, 1, 2), (0, 2, 3)], leg, up)
    foot.modifiers.new("t", "SOLIDIFY").thickness = 0.012
    boot = mat("ffd21f", 0.18)
    cyl((0.03, 0, 0.17), 0.068, 0.25, boot, b)
    cyl((0.03, 0, 0.295), 0.075, 0.025, mat("e0aa10", 0.25), b)
    ball((-0.03, 0, 0.055), (0.25, 0.15, 0.13), boot, b)
    box((-0.02, 0, 0.012), (0.25, 0.145, 0.024), mat("c8950c", 0.5), 0.011, b)
    # Rain hat.
    hat = mat("ffd21f", 0.25)
    ball((0.005, 0, 0.065), (0.19, 0.17, 0.13), hat, head)
    o = cyl((0.012, 0, 0.05), 0.135, 0.012, hat, head)
    o.scale = (1.12, 1, 1)
    o.rotation_euler.y = rad(8)
    arcs = Arc(6, 0.006, seg=9)

    def go(t, u, n):
        for k, o in enumerate(rows):
            q = (k / 8 - (t * 1.6) % 1.0) % 1.0
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.4 + 0.7 * math.exp(-((min(q, 1 - q)) * 7) ** 2)
        s = sin(t * 2.2)
        trunk.rotation_euler = (rad(2 * s), rad(3 * sin(t * 1.7)), 0)
        trunk.location.z = 0.98 + 0.012 * sin(t * 4)
        k = smooth(t, when(3, "one leg") - 0.1, when(3, "one leg") + 0.2)
        head.rotation_euler = (0, rad(5 * s), rad(46 * smooth(u, 0.1, 0.3) - 8 * k))
        up.rotation_euler.y = rad(5 * s - 10 * k)
        b.rotation_euler.z = rad(22)
        arcs.go(t, [((-1.0 + 0.2 * cos(i), 0.2 * sin(i), 0.03), (-1.0 + 0.95 * cos(i * 1.9), 0.95 * sin(i * 1.9), 0.03)) for i in range(6)], 0.08)
        cam((0.35 - 0.3 * u, -3.55 + 0.25 * u, 1.1), (-0.05, 0, 0.88), 33, 0, 0.001)

    return go


def shell(n):
    """Tyres crossed out. Metal shell lit, current running round it."""
    studio("1b2836", "24333f")
    lamp((3.4, -3.0, 3.6), 260, "cfe0ff", 1.4, (0, 0, 0.8))
    root = obj(None, (0, 0, 0))
    root.scale = (0.62,) * 3
    car = Car("7fb6e8", root, ghost=n == "shell")
    root.rotation_euler.z = rad(38)
    inside = obj(None, (0.4, 0.2, 0.5), root)
    doll_ = [ball((0, 0, 0.95), (0.27, 0.25, 0.29), mat("e9e2d2", 0.45), inside), ball((0, 0.02, 0.5), (0.36, 0.28, 0.6), mat("e9e2d2", 0.45), inside)]
    line = pipe([(3.0, -2.5, 6), (1.2, -1.7, 1.9), (0.9, -1.62, 1.12), (0.0, -1.55, 1.15), (-0.7, -1.62, 1.13)], 0.024, mat("0c0e10", 0.5), root)
    tyre_hot = mat("ff3b22", 0.4, light=1.2)
    shell_hot = mat("53e08a", 0.3, light=0.5)
    # Routes over the outside: hood, pillars, roof, sills, wheels, ground.
    routes = [
        [(0.2, -1.6, 1.16), (0.93, -1.6, 0.95), (0.97, -1.5, 0.4), (1.0, -1.5, 0.02), (1.9, -1.9, 0.02)],
        [(0.2, -1.6, 1.16), (0.86, -0.98, 1.1), (0.79, -0.42, 1.88), (0.8, 1.0, 1.93), (0.76, 2.2, 1.85), (0.95, 2.2, 0.8), (0.97, 1.42, 0.4), (1.0, 1.42, 0.02), (1.9, 1.9, 0.02)],
        [(0.2, -1.6, 1.16), (0.4, -1.0, 1.12), (0.3, -0.45, 1.9), (0.0, 0.8, 1.94), (-0.76, 1.2, 1.9), (-0.92, 1.3, 0.9), (-0.97, 1.42, 0.02), (-1.8, 1.8, 0.02)],
        [(0.2, -1.6, 1.16), (0.0, -2.36, 0.9), (0.0, -2.42, 0.4), (0.3, -2.5, 0.02), (0.6, -3.3, 0.02)],
        [(0.2, -1.6, 1.16), (0.93, -1.1, 0.9), (0.96, 0.4, 0.75), (0.96, 1.2, 0.7), (0.97, 1.42, 0.4), (1.0, 1.42, 0.02)],
    ]
    beads = [(ball((0, 0, 0), (0.085,) * 3, hot("bfe8ff", 9), root), r, k / 12) for r in routes for k in range(12)] if n == "shell" else []
    arcs = Arc(12, 0.008, seg=7)

    def go(t, u, n):
        if n == "tires":
            a, b = when(7, "tires"), when(7, "metal")
            red = a - 0.1 < t < b - 0.1
            for o in car.tyres:
                o.material_slots[0].link = "OBJECT"
                o.material_slots[0].material = tyre_hot if red and int(t * 7) % 2 == 0 else mat("14161a", 0.85)
            p = car.paint.node_tree.nodes["Principled BSDF"]
            p.inputs["Emission Color"].default_value = (*col("6fe0ff"), 1)
            k = smooth(t, b - 0.1, b + 0.15)
            p.inputs["Emission Strength"].default_value = k * (0.55 + 0.3 * sin(t * 9))
            arcs.go(t, [], on=False)
            cam((0.25 - 0.2 * u, -4.9 + 0.2 * u, 1.75), (0, 0, 0.55), 33, 0, 0.0008)
        else:
            for o, r, a in beads:
                L = [(V(q) - V(p)).length for p, q in zip(r, r[1:])]
                d = ((t * 0.62 + a) % 1.0) * sum(L)
                j = 0
                while j < len(L) - 1 and d > L[j]:
                    d -= L[j]
                    j += 1
                o.location = V(r[j]).lerp(V(r[j + 1]), min(1, d / L[j]))
            update()
            M = root.matrix_world
            arcs.go(t, [(M @ V(p), M @ V(q)) for r in routes for p, q in zip(r, r[1:])][:: 2], 0.03)
            cam((0.2 - 0.3 * u, -4.9 + 0.2 * u, 2.0 - 0.1 * u), (0, 0, 0.52), 33, 0, 0.0008)

    return go


def both(n):
    """One hand on the car, one foot on the ground."""
    studio("1b2836", "24333f")
    rows = [disc(0.4 + 0.36 * k, 0.4 + 0.36 * (k + 1) - 0.03, h, 0.4) for k, h in enumerate(RINGS)]
    for o in rows:
        o.location.x = -0.9
    root = obj(None, (-1.35, 0.25, 0))
    car = Car("7fb6e8", root)
    lamp((2.6, -2.6, 2.6), 150, "ffe6c4", 1.0, (0.2, 0, 1.0))
    m = obj(None, (0, 0, 0))
    limbs = doll(m)
    red = mat("ff3b22", 0.4, light=0.7)
    parts = [o for o in m.children_recursive if o.type == "MESH"]
    arcs = Arc(8, 0.009, seg=9)

    def go(t, u, n):
        a = when(9, "ground") - 0.05
        on = t > a
        k = smooth(t, when(9, "touch") - 0.1, when(9, "car") + 0.1)
        g = smooth(t, when(9, "ground") - 0.35, a)
        m.location = (0.14, -0.25, 0.05 + 0.16 * (1 - g))
        m.rotation_euler = (0, 0, rad(180))
        for o, arm, i in limbs:
            if arm:
                # Figure faces the car: its left hand is at -Y after the turn.
                o.rotation_euler.y = rad(-88 * k) if i > 0 else rad(-12)
            else:
                o.rotation_euler.y = rad(-34 * (1 - g)) if i > 0 else rad(6)
        for o in parts:
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = red if on and int(t * 10) % 3 else mat("e9e2d2", 0.45)
        update()
        hand = m.matrix_world @ V((0.6, 0.17, 1.22))
        arcs.go(t, [(hand, m.matrix_world @ V((0.05, 0.15, 1.2))), (m.matrix_world @ V((0.05, 0.1, 1.2)), m.matrix_world @ V((0, 0.05, 0.75))), (m.matrix_world @ V((0.05, 0.05, 0.75)), m.matrix_world @ V((0.02, 0.05, 0.03))), (m.matrix_world @ V((0, 0, 0.03)), V((0.8, -0.5, 0.03)))], 0.09, on)
        cam((2.1 - 0.15 * u, -4.6 + 0.2 * u, 1.3), (-0.12, -0.1, 0.9), 33, 0, 0.0008)

    return go


# ---------------------------------------------------------------- Mike


def bystanders(n):
    """From the car: hands up, everyone holds at thirty-five feet."""
    night()
    street()
    car = Car("2f6fb5", see=0.05)
    wire_on_hood(start=(9, -2.5, 7))
    storm_light()
    lamp((0.38, -0.4, 1.7), 34, "ffdcae", 0.3)
    lamp((1.15, -1.7, 1.95), 70, "cfe0ff", 0.4, (0.4, 0.1, 1.4))
    m = cast("mike")
    rain = Rain(centre=(3, 1.6), size=(9, 9, 5))
    w, wl = neighbour()
    a = cast("npc_man")
    dye(a, ["Outerwear"], "6a5a86")
    tuck_boots(a)
    lamp((3.2, 8.4, 3.6), 340, "ffd9a0", 0.8, (2.0, 11, 1))
    D = 35 * FT
    line = [box((0.6 + D * sin(q), D * cos(q), 0.018), (0.36, 0.09, 0.006), mat("fff2b0", 0.5, light=1.2)) for q in np.linspace(-0.15, 1.0, 15)]
    for o, q in zip(line, np.linspace(-0.15, 1.0, 15)):
        o.rotation_euler.z = -q
    label("35 FT", (2.0, D + 0.9, 2.55), 0.95, mat("53e08a", 0.4, light=3))

    def go(t, u, n):
        in_seat(m, 0.4, 2)
        rotate(m, "Spine2", xyz(2, 0, 30))
        look(m, 0, 0, 62)
        face(m, t, OpenMouth=0.45 + 0.4 * abs(sin(t * 10)), Focus=0.5)
        update()
        lip = mouth(m)
        q = head_q(m)
        contact(m, "Left", lip + q @ V((0.075, -0.05, 0.0)), at(m, (0.6, -0.1, 1.05)), q @ V((-0.12, -0.5, 0.75)), q @ V((-0.9, -0.25, 0.1)), 14)
        # near hand stays on the wheel, so the shouting face is seen
        contact(m, "Right", V((0.4 - 0.168, -0.545, 1.075)), at(m, (-0.64, 0.05, 0.95)), V((0.1, -0.75, 0.5)), V((0.3, -0.1, -1)), 60)
        for r, p, yaw, k in ((w, (1.55, 11.0, 0), 4, 0), (a, (2.6, 11.3, 0), -4, 1)):
            body(r, p, yaw, 0.02, -4)
            look(r, 0, 0, 0)
            face(r, t)
            update()
            for s, i in sides:
                contact(r, s, at(r, (i * 0.26, -0.36, 1.32)), at(r, (i * 0.6, 0, 1.05)), to(r, (i * 0.15, -0.2, 0.95)), to(r, (0, -1, 0.1)), 4)
        wl.value = -0.5
        cam((1.36 - 0.06 * u, -3.4, 1.66), (0.86, 0.3, 1.36), 33, 0, 0.002)
        rain.go(t)

    return go


def quiet_wire(n):
    """The loose end on wet road. Silent, and still live."""
    night()
    street()
    car = Car("2f6fb5" if n != "quiet" else "b5332a")
    line, tip = wire_on_hood()
    lamp((-3.4, -4.4, 2.2), 150, "a9c8ff", 0.9, (-1.6, -2.4, 0.1))
    lamp((-0.4, -4.6, 1.6), 60, "ffd9a0", 0.7, (-1.6, -2.4, 0.1))
    rain = Rain(centre=(-1.6, -3.0), size=(4, 4, 3))
    rings = [disc(0.88, 1.0, "9fd0ff", 0.35, 0.013) for _ in range(9)]
    pulse = [disc(0.985, 1.0, "ff5a30", 2.0, 0.016) for _ in range(3)]
    rng = random.Random(4)
    spots = [(tip.x + rng.uniform(-0.5, 0.6), tip.y + rng.uniform(-0.6, 0.35), rng.random()) for _ in rings]
    arcs = Arc(3, 0.004, seg=7)
    burst, spit = Arc(6, 0.006, seg=10), Sparks(90, seed=9, s=0.013)
    blast = lamp(tuple(tip + V((0.1, -0.5, 0.7))), 0, "bfe0ff", 0.4)
    sky_ = lamp((-3.4, -7, 6), 0, "d8e8ff", 1.5, (-1.6, -2.4, 0.1))

    def go(t, u, n):
        on = n == "back" and t > when(8, "back on") - 0.05
        burst.go(t, [(tip, tip + V((0.5 * cos(i * 1.1), 0.4 * sin(i * 1.1) - 0.05, 0.05 + 0.34 * abs(sin(i * 1.9))))) for i in range(6)], 0.13, on)
        spit.go(t, tip, on, 1.3, 1.2)
        blast.data.energy = (170 + 140 * sin(t * 71)) if on else 0
        sky_.data.energy = 2600 * flash(t, when(8, "back on") - 0.05, 0.3) if n == "back" else 0
        for o, (x, y, a) in zip(rings, spots):
            q = (t * 1.8 + a) % 1.0
            o.location = (x, y, 0.014)
            o.scale = (0.01 + 0.07 * q,) * 2 + (1,)
            o.hide_render = q > 0.85
        k = smooth(t, when(8, "live") - 0.1, when(8, "live") + 0.1) if n == "silent" else 0
        for i, o in enumerate(pulse):
            q = ((t - SHOTS[n][0]) * 0.75 + i / 3) % 1.0
            o.location = (tip.x, tip.y, 0.015)
            o.scale = ((0.05 + 0.75 * q) * k + 1e-4,) * 2 + (1,)
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3 * (1 - q)
        b = 0
        arcs.go(t, [(tip, tip + V((-0.12, 0.05 * i, 0.0))) for i in (-1, 0, 1)], 0.1, n == "silent" and abs((t * 1.1) % 1 - 0.5) < 0.05)
        if n == "quiet":  # slow push along the dead-looking end
            cam((-1.35 - 0.1 * u, -3.75 + 0.35 * u, 0.42), (-1.6, -2.3, 0.12), 38, 0, 0.001)
        elif n == "back":
            cam((-2.2 + 0.1 * u, -4.2 - 0.35 * on, 0.75), (-1.55, -2.3, 0.3), 36, 4 * sin(t * 23) * on, 0.002 + 0.016 * on)
        else:
            cam((-2.05 + 0.12 * u, -3.85 + 0.15 * u, 0.62), (-1.62, -2.3, 0.1), 40, 0, 0.001)
        rain.go(t)

    return go


def crossed(m, k=1.0):
    """Arms folded tight across the chest."""
    y = -0.235
    contact(m, "Left", at(m, (-0.13, y - 0.04, 1.33)), at(m, (0.42, -0.34, 1.05)), to(m, (-0.93, 0.08, 0.36)), to(m, (0, 1, 0)), 14)
    contact(m, "Right", at(m, (0.13, y - 0.0, 1.29)), at(m, (-0.42, -0.32, 1.03)), to(m, (0.93, 0.08, 0.36)), to(m, (0, 1, 0)), 14)


def leap(n):
    """Sill, arms crossed, feet together, clear jump, two-foot landing."""
    night()
    street(lot=True)
    car = Car("2f6fb5")
    car.open(1)
    wire_on_hood()
    warm, cool, bolt = storm_light()
    m = cast("mike")
    rain = Rain(centre=(2.6, 0.8))
    fume = sprites(40, "b9bec4", 7, 0.5, 0.5)
    ember = lamp((0.1, -1.7, 1.4), 30, "ff7a2a", 0.4)
    # Splash ring on landing.
    drops = [(ball((0, 0, 0), (1, 1, 1), clear("cfe6ff", 0.7, 0.05, 0.4)), 2 * pi * k / 26, 0.7 + 0.6 * ((k * 0.37) % 1)) for k in range(26)]
    X0, X1, Y = 1.0, 2.35, 0.12

    def go(t, u, n):
        a, b = SHOTS["jump"]
        land = b - 0.12
        q = clamp((t - a - 0.12) / (land - a - 0.12))
        z = 0
        if n == "cross":
            x, crouch, lift = X0, 0.015 + 0.04 * smooth(u, 0.85, 1), SILL
        elif t < a + 0.12:
            x, crouch, lift = X0, 0.05 + 0.12 * smooth(t, a, a + 0.1), SILL
        elif q < 1:
            x = mix(X0, X1, q)
            lift = SILL * (1 - q) + 1.25 * q * (1 - q)
            crouch = 0.17 - 0.13 * sin(pi * clamp(q * 1.2))
        else:
            s = t - land
            x, lift = X1, 0
            crouch = 0.04 + 0.17 * math.exp(-s * 4.5) * (1 - math.exp(-s * 30))
        body(m, (x, Y, lift), E_, crouch, 6 + 40 * crouch, 0, 0.055, 0.0, back=0.35 * crouch)
        look(m, 12 if n != "land" else 6, 0, 0 if n != "land" else -20 * smooth(u, 0.35, 0.6))
        face(m, t, Focus=0.8, OpenMouth=0.02)
        update()
        k = smooth(u, 0.12, 0.42) if n == "cross" else 1
        if k < 1:
            hang_arm(m, "Left", 1)
            hang_arm(m, "Right", -1)
            goal = [at(m, (i * mix(0.33, -0.13, k), -0.2 - 0.075 * k, mix(0.95, 1.31, k))) for _, i in sides]
            for (s, i), g in zip(sides, goal):
                contact(m, s, g, at(m, (i * 0.46, -0.25, 1.05)), to(m, V((-i * 0.2, -0.3, -0.9)).lerp(V((-i * 0.93, 0.08, 0.36)), k)), to(m, V((-i, 0, 0)).lerp(V((0, 1, 0)), k)), 14)
        else:
            crossed(m)
        s = t - land
        for o, w, v in drops:
            o.hide_render = not 0 < s < 0.45
            o.location = (X1 + (0.12 + v * s * 1.7) * cos(w), Y + (0.12 + v * s * 1.7) * sin(w), max(0.01, 0.02 + v * 2.3 * s - 4.9 * s * s))
            o.scale = (0.022, 0.022, 0.03)
        ember.data.energy = 30 + 14 * sin(t * 23)
        bolt.data.energy = 3200 * flash(t, a + 0.3, 0.35) if n == "jump" else 0
        if n == "cross":
            cam((3.9 - 0.25 * u, 2.05, 1.5), (0.95, 0.05, 1.32), 34, 0, 0.002)
        elif n == "jump":
            cam((4.7, 2.6, 0.95), (1.65, 0.05, 1.05), 28, 0, 0.004)
        else:
            cam((4.55 - 0.15 * u, 1.9, 0.85), (2.2, 0.1, 0.92), 29, 0, 0.002 + 0.01 * math.exp(-max(0, s) * 9))
        for o, d, b_ in fume:
            q_ = (t * 0.42 + b_) % 1.0
            o.location = (-0.3 + 0.35 * d.x - 0.4 * q_, -1.6 + 0.2 * d.y, 1.1 + 2.0 * q_)
            g = (0.12 + 0.5 * q_) * min(1, (1 - q_) * 3)
            o.scale = (g, g, g)
        aim(fume)
        rain.go(t)

    return go


def shuffle(n):
    """Feet together, sliding. Thirty-five feet of it."""
    night()
    street(lot=True)
    car = Car("2f6fb5")
    car.open(1)
    wire_on_hood()
    storm_light()
    m = cast("mike")
    D = 35 * FT
    if n == "ruler":
        ticks = []
        for k in range(8):
            x = 1.0 + k * 5 * FT
            box((x, 0, 0.09), (0.06, 1.3, 0.012), mat("fff2b0", 0.5, light=1.6 if k < 7 else 0.2))
            q = label(f"{5 * k}", (x + 0.02, -1.0, 0.1), 0.62, mat("fff2b0" if k < 7 else "53e08a", 0.5, light=1.6 if k < 7 else 3))
            q.rotation_euler = (0, 0, 0)
        safe = box((1.0 + D, 0, 0.1), (0.1, 2.4, 0.02), mat("53e08a", 0.4, light=3))
        lamp((6.5, -4, 6), 700, "c9dcff", 2, (6, 0, 0))
        rain = Rain(centre=(6, -2), size=(14, 10, 8))
    else:
        rain = Rain(centre=(3.4, 0.6), size=(5, 5, 4))
        lamp((4.4, 1.4, 0.9), 40, "ffe2b8", 0.6, (3.0, 0.1, 0.2))

    def go(t, u, n):
        T = t - SHOTS[n][0]
        if n == "shuffle":
            step = 0.105
            f = T / 0.46
            x = 2.4 + step * f
            # Each foot slides only half a shoe ahead of the other.
            s = 0.055 * sin(2 * pi * f / 2)
            body(m, (x, 0.12, 0), E_, 0.045, 7, 0, 0.057, s, back=0.02)
            look(m, 20, 0, 0)
            face(m, t, Focus=0.7, OpenMouth=0.02)
            update()
            crossed(m)
            k = smooth(t, when(10, "never") - 0.2, when(10, "never") + 0.25)
            cam((x + mix(2.1, 1.35, k), 1.5 - 0.35 * k, mix(1.0, 0.36, k)), (x + 0.02, 0.1, mix(0.92, 0.12, k)), mix(29, 38, k), 0, 0.0015)
        else:
            x = 1.0 + D * mix(0.55, 1.03, smooth(u, 0, 0.95))
            f = T / 0.3
            body(m, (x, 0.1, 0.09), E_, 0.045, 7, 0, 0.057, 0.055 * sin(pi * f), back=0.02)
            look(m, 10, 0, 0)
            face(m, t, Focus=0.6)
            update()
            crossed(m)
            cam((x - 0.6, -7.6, 5.2), (x - 0.6, 0.15, 0.45), 33, 0, 0.0015)
        rain.go(t)

    return go


def line_crew(n):
    """Dawn. The power company makes it safe."""
    night("dawn", 0.8)
    street()
    car = Car("2f6fb5")
    car.root.location = (-1.0, 8.6, 0)
    car.root.rotation_euler.z = rad(12)
    # Bucket truck behind.
    truck = obj(None, (2.0, 8.0, 0))
    white, amber = mat("eef0ee", 0.3), mat("ffa21f", 0.3, light=5)
    box((0, 0.4, 0.95), (2.1, 4.4, 0.9), white, 0.08, truck)
    box((0, -2.1, 1.25), (2.0, 1.3, 1.6), white, 0.16, truck)
    box((0, -2.74, 1.62), (1.7, 0.06, 0.6), mat("1b2836", 0.15), 0.05, truck)
    box((0, -2.78, 0.8), (1.5, 0.06, 0.26), mat("22272e", 0.5), 0.03, truck)
    for i in (-1, 1):
        box((i * 0.78, -2.78, 0.95), (0.3, 0.05, 0.2), mat("fff2cf", 0.3, light=4), 0.03, truck)
        for y in (-1.7, 1.6):
            o = cyl((i * 0.98, y, 0.46), 0.46, 0.3, mat("14161a", 0.85), truck)
            o.rotation_euler.y = pi / 2
    box((0, 0.4, 0.78), (2.13, 4.3, 0.12), mat("f08a1c", 0.35), 0.01, truck)
    beacons = [box((i * 0.6, -2.1, 2.12), (0.3, 0.2, 0.14), amber, 0.04, truck) for i in (-1, 1)]
    boom = mat("f08a1c", 0.35)
    rod((0, 1.2, 1.4), (0.3, 0.6, 4.4), 0.14, boom, truck)
    rod((0.3, 0.6, 4.4), (1.6, -0.6, 6.4), 0.11, boom, truck)
    box((1.7, -0.75, 6.4), (0.75, 0.75, 1.0), white, 0.06, truck)
    pole((3.9, 7.4, 0))
    blink = lamp((2.0, 5.4, 2.4), 0, "ffa21f", 0.4)
    lamp((-2.6, -2.8, 2.8), 210, "ffd9b0", 1.2, (0.2, 0, 1.2))
    lamp((2.8, -1.8, 2.0), 90, "a9c8ff", 1.0, (0.2, 0, 1.2))
    for x, y in ((-1.5, 2.4), (0.6, 2.7), (2.3, 2.5)):
        o = obj(None, (x, y, 0))
        for k, (z, r_, h) in enumerate(((0.12, 0.15, "ff6a1f"), (0.28, 0.115, "f4f4f0"), (0.42, 0.085, "ff6a1f"), (0.56, 0.05, "ff6a1f"))):
            cyl((0, 0, z), r_, 0.16, mat(h, 0.5), o)
        box((0, 0, 0.02), (0.4, 0.4, 0.04), mat("22272e", 0.6), 0.01, o)
    w = cast("npc_a")
    dye(w, ["Outerwear"], "ff7a1f", bands=[(0.2, 0.27), (0.55, 0.62)])
    dye(w, ["Slacks"], "3a4a6b")
    tuck_boots(w)
    q = Fit(w)
    hat = q.mount("Head")
    hb = q.B["Head"]
    ball(hb + V((0, 0.0, 0.135)), (0.235, 0.28, 0.2), mat("f4f5f3", 0.25), hat)
    ball(hb + V((0, -0.03, 0.115)), (0.29, 0.38, 0.03), mat("f4f5f3", 0.25), hat)
    m = cast("mike")

    def go(t, u, n):
        blink.data.energy = 900 * max(0, sin(t * 7)) ** 3
        for i, o in enumerate(beacons):
            o.scale = (1, 1, 1)
        a = when(11, "dead") - 0.15
        k = smooth(t, a, a + 0.3)
        body(w, (0.52, 0.1, 0), -24, 0, 0, 0, 0.17)
        look(w, 0, 3 * k, -22 + 6 * k)
        face(w, t)
        update()
        hang_arm(w, "Left", 1)
        p = at(w, (-0.2, -0.36, 1.2))
        contact(w, "Right", at(w, (-0.36, -0.1, 0.95)).lerp(p, k), at(w, (-0.6, 0.1, 1.0)), to(w, V((0, -0.2, -1)).lerp(V((0.75, -0.6, 0.1)), k)), to(w, V((1, 0, 0)).lerp(V((0.5, 0.8, 0.0)), k)), 74)
        if k > 0.5:
            hand = "RightHand"
            for j in (1, 2, 3):
                rotate(w, hand + "Thumb" + str(j), xyz(0, 0, 0))
        body(m, (-0.55, 0.0, 0), 22, 0, 0, 0, 0.18)
        look(m, 0, 0, 24 - 20 * smooth(t, a + 0.35, a + 0.7))
        face(m, t, Relief=0.4 * k, Smile=0.45 * k, OpenMouth=0.02)
        update()
        crossed(m)
        cam((0.12 - 0.12 * u, -3.7 + 0.25 * u, 1.45), (0.0, 0.1, 1.2), 32, 0, 0.0015)

    return go


def going_home(n):
    import home

    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


SCENE = {}
for f_, names in (
    (first_step, "out jolt open foot wire"), (down, "down"), (ground_rings, "rings"), (flamingo, "flamingo"), (pole_top, "pole"),
    (hood, "drop listen hero stays call smoke"), (rescuer, "neighbor close"), (umbrella, "glasses"), (shell, "tires shell"), (bystanders, "yell"),
    (quiet_wire, "silent quiet back"), (both, "both"), (leap, "cross jump land"), (shuffle, "shuffle ruler"), (line_crew, "crew"),
    (going_home, "porch react chase catch hug"),
):
    for k_ in names.split():
        SCENE[k_] = f_


from reframe import reframed

# Room for the Shorts app's buttons: see cap.py
FRAME = {"legs": (0.84, -40), "circuit": (0.85, 150), "cross": (0.93, 40), "land": (0.9, 85), "shuffle": (0.88, 55), "run": (0.88, 75)}


def build(n):
    go = compose(n)
    return reframed(go, *FRAME[n]) if n in FRAME else go


def compose(n):
    """New explanatory shots live in xscenes, which builds on this file."""
    import xscenes, kickoff

    if n in kickoff.NEW:
        return Natural(kickoff.NEW[n](n))
    if n in xscenes.NEW:
        go = xscenes.NEW[n](n)
        return go if n in xscenes.SCANS else Natural(go)
    return Natural(SCENE[n](n))
