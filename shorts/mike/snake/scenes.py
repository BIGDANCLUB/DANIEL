"""Pictures for SNK-004. Each scene function returns animate(t, u, name)."""

from script import *
from desert import *
from natural import Natural


TIE = ("Elastic", "Red hair tie")


def mouth(r, d=(0, 0, 0)):
    """World point at the lips, following the head."""
    q = transform(r).to_quaternion() @ rig.rotation(r, "Head")
    e = r.data.bones["LeftEye"].head_local - r.data.bones["Head"].head_local
    return joint(r, "Head") + q @ (V((0, e.y - 0.022, e.z - 0.068)) + V(d))


def head_q(r):
    return transform(r).to_quaternion() @ rig.rotation(r, "Head")


def suck_hand(r, t, k=1.0):
    """Bitten right hand at the lips, left hand clamped on its wrist."""
    q = head_q(r)
    contact(r, "Right", mouth(r, (-0.012, -0.066, -0.012)), at(r, (-0.55, -0.12, 1.2)), q @ V((0.92, -0.1, 0.38)), q @ V((0.05, -1, -0.1)), 34)
    w = joint(r, "RightHand")
    a = (w - joint(r, "RightForeArm")).normalized()
    contact(r, "Left", w - a * 0.06 + q @ V((0, -0.03, 0)), at(r, (0.6, -0.12, 1.12)), q @ V((-0.85, -0.3, 0.42)), q @ V((-0.1, 1, 0.05)), 58)


def sit(r, p, yaw, h=0.47, lean=6, width=0.17, fwd=0.4):
    """Seated: pelvis over p at height h, feet planted fwd in front."""
    b = r.data.bones["Hips"].head_local
    rig.pose(r, "rest")
    turn = Q((0, 0, 1), rad(yaw))
    r.rotation_euler = (0, 0, rad(yaw))
    r.location = V(p) + V((0, 0, h + 0.1 - b.z))
    rotate(r, "Hips", xyz(-6))
    rotate(r, "Spine", xyz(6 + lean * 0.5))
    rotate(r, "Spine2", xyz(lean * 0.5))
    f = r.data.bones["LeftFoot"].head_local.z
    for s, i in sides:
        ankle(r, s, V(p) + turn @ V((i * width, -fwd - 0.03 * i, f)), 0, i * 0, pole=(0.12 * i, -1, 0.25))
        hang_arm(r, s, i)


def knee(r, s):
    return joint(r, s + "Leg")


# ---------------------------------------------------------------- the day hiker


def panic(n):
    """Hand in his mouth, eyes wide."""
    trail(turn=0.3)
    r, f = hiker()
    lids = squint(r)
    strap = belt_on(f) if n == "swell" else None

    def go(t, u, n):
        s = t - SHOTS[n][0]
        bob = sin(t * 19)
        body(r, (0, 0, 0.01 * bob), -8 + 5 * sin(t * 7), 0.05, 9 + 2 * bob, width=0.17, stagger=0.06)
        look(r, 6 + 2 * bob, 4 * sin(t * 9), 7 * sin(t * 11))
        lids.value = -0.75
        update()
        suck_hand(r, t)
        if n == "suck":
            cam((0.32 - 0.25 * u, -1.75 + 0.35 * u, 1.34), (0.0, 0, 1.4), 31, -8 + 9 * u, 0.012)
        else:
            cam((-0.5 + 0.35 * u, -1.55, 1.3), (0.0, 0, 1.45), 34, 4 - 5 * u, 0.01)

    return go


def belt_on(f):
    """His own belt cinched round the upper arm."""
    m = mat("4a2a18", 0.45, grain=30)
    o = f.sleeve("Right", ("Arm", "ForeArm"), 0.5, 0.66, m, 0.012, bone="RightArm")
    p, d, ax = f.spot("Right", ("Arm", "ForeArm"), 0.58, -70, skin=False)
    root = f.mount("RightArm")
    b = obj(None, p + d * 0.018, root)
    b.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
    box((0, 0, 0), (0.05, 0.012, 0.052), mat("d8b04a", 0.25, 0.8), 0.006, b)
    f.belt = p + d * 0.02
    return o


def lunge(n):
    """He goes back for it, and it gets him again."""
    trail(turn=-0.5, seed=4)
    r, f = hiker()
    if n != "again":
        belt_on(f)
    lids = squint(r)
    k = Rattler(1.25)
    hit = {"again": SHOTS["again"][0] + 0.3, "grab": 1e9, "rebite": SHOTS["rebite"][0] + 0.3}[n]

    def go(t, u, n):
        s = smooth(t, hit - 0.09, hit) * (1 - smooth(t, hit + 0.1, hit + 0.34))
        flee = smooth(t, hit + 0.03, hit + 0.3)
        creep = smooth(u, 0, 0.9) if n == "grab" else 1
        x = -0.98 + 0.2 * creep - 0.2 * flee
        body(r, (x, 0.05, 0), 80, 0.4 - 0.22 * flee, 34 - 38 * flee, width=0.17, stagger=0.13, back=0.2 * (1 - flee))
        look(r, -14 + 6 * flee, 0, 0)
        lids.value = -0.85 * max(flee, 0.3)
        update()
        shake = 0.02 * sin(t * 9)
        for sd, i in sides:
            a = V((x + 0.62 + shake, 0.05 - 0.15 * i * (1 - 0.3 * creep), 0.44 + 0.02 * i))
            b = V((x + 0.16 + 0.1 * i, -0.12 - 0.3 * i, 1.35 + 0.1 * i))
            contact(r, sd, a.lerp(b, flee), at(r, (i * 0.6, -0.2, 0.9)), V((0.95, -0.1 * i, -0.15)).lerp(V((0.3, 0, 1)), flee), V((0, i * 0.8, -0.6)).lerp(V((1, 0, 0)), flee), 16)
        hand = joint(r, "RightHandMiddle1")
        rest = V((0.24 + 0.012 * sin(t * 5), 0.0, 0.4 + 0.01 * sin(t * 7)))
        h = rest.lerp(hand + V((0.05, -0.02, 0.0)) if s else rest, s)
        k.coil((0.5, 0.06, 0), 200, h, V((-1, 0.05, 0.05 + 0.1 * s)), t, clamp(s * 1.5) if t < hit + 0.05 else s, 1, s)
        if n == "grab":
            cam((0.0 - 0.15 * u, -3.0 + 0.3 * u, 0.85), (-0.3, 0, 0.66), 28, 0, 0.004)
        else:
            z = 0.025 * math.exp(-7 * max(0, t - hit)) * (t > hit)
            cam((-0.2 + 0.15 * u, -2.65, 0.75), (-0.3, 0, 0.74), 28, -6 + 6 * u, 0.008 + z)

    return go


def sprawl(n):
    """Two staggering steps, then the ground."""
    trail(turn=0.9, seed=5)
    r, f = hiker()
    lids = squint(r)
    a0 = SHOTS[n][0]
    hat = straw_hat((0, 0, 0))
    down_at = a0 + 0.55

    def running(t):
        s = min(t - a0, 0.6)
        gait(r, s, (-0.1, 1.25, 0), 6, 2.3, 0.52, True, 0.2, 10)
        look(r, -12, 0, 10 * sin(t * 12))

    def falling():
        body(r, (-0.05, 0.1, 0), 10, 0.45, 42, width=0.18, stagger=0.2, back=0.1)
        look(r, 14)
        for s, i in sides:
            hang_arm(r, s, i, 0.7, 0.5, 0.3)

    def flat():
        lying(r, (0.12, -0.95), 8, 0.15, 5, 0.22, 0.1)
        look(r, 4, 8, 28)
        for s, i in sides:
            point(r, s + "Arm", (i, 0.06, -0.25 if i > 0 else -0.7))
            point(r, s + "ForeArm", (i * 0.6, 0.02, 0.8 if i > 0 else -1))
            curl(r, s, 28)

    def go(t, u, n):
        if t < a0 + 0.35:
            running(t)
        elif t < down_at + 0.12:
            mixpose(r, lambda: running(t), falling, smooth(t, a0 + 0.35, down_at + 0.12))
        else:
            mixpose(r, falling, flat, smooth(t, down_at + 0.12, down_at + 0.45) ** 1.3)
        lids.value = -0.6 + 2.3 * smooth(t, a0 + 1.15, a0 + 1.4)
        swell(r, "Right", 1)
        f.hat.scale = (0.0001,) * 3 if t > down_at + 0.1 else (1, 1, 1)
        q = smooth(t, down_at + 0.1, down_at + 0.55)
        hat.hide_render = t <= down_at + 0.1
        for o in hat.children:
            o.hide_render = hat.hide_render
        hat.location = V((0.0, -0.15, 1.1)).lerp(V((0.62, -0.75, 0.03)), q) + V((0, 0, 0.3 * sin(pi * q)))
        hat.rotation_euler = (0.9 * (1 - q), 0.3 * (1 - q), 2.2 * q)
        jolt = 0.04 * math.exp(-7 * max(0, t - down_at - 0.4)) * (t > down_at + 0.4)
        z = smooth(t, a0 + 0.3, down_at + 0.5)
        cam((0.85 - 0.1 * u, -2.75 + 0.4 * z, 1.15 + 0.5 * z), (0.02, 0.12 - 0.1 * z, 0.92 - 0.68 * z), 28, 5 - 5 * u, 0.006 + jolt)

    return go


def studio(back="1f5a63", floor="2c7480"):
    """Teal cyclorama for the diagrams."""
    box((0, 2.4, 1.5), (12, 0.1, 7), mat(back, 0.85, light=0.12))
    box((0, 0, -0.05), (12, 9, 0.1), mat(floor, 0.5))
    lamp((-1.8, -2.4, 3.2), 230, "ffe6c4", 1.3, (0, 0, 0.8))
    lamp((2.2, -1.6, 2.2), 130, "a9dcff", 1.0, (0, 0, 0.8))
    lamp((0.2, 1.7, 3.0), 110, "ffd9a6", 1.2, (0, 0.2, 0.6))


def glass(h="dff3f6", a=0.16):
    m = bpy.data.materials.new("Glass")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col(h), 1)
    p.inputs["Roughness"].default_value = 0.06
    p.inputs["Alpha"].default_value = a
    return m


def tube_test(n):
    """Everything that went in beside what the pump got back."""
    studio()
    g = glass()
    ven = mat("e6a81e", 0.18, light=0.35)
    white = mat("f2f4f4", 0.35)
    for x in (-0.36, 0.42):
        cyl((x, 0, 0.03), 0.27, 0.06, white)
        v, fs = [], []
        for k in range(25):
            a = pi * k / 24
            v += [(x + 0.215 * cos(a), 0.215 * sin(a), 0.06), (x + 0.215 * cos(a), 0.215 * sin(a), 1.28)]
            if k:
                fs.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
        mesh((0, 0, 0), v, fs, mat("a9d6dc", 0.25))
        for z in (0.065, 1.28):
            rim = pipe([(x + 0.215 * cos(a), 0.215 * sin(a), z) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.012, "e6f6f8")
            rim.data.splines[0].use_cyclic_u = True
        for i in (-1, 1):
            rod((x + i * 0.213, -0.02, 0.06), (x + i * 0.213, -0.02, 1.28), 0.008, mat("e6f6f8", 0.2))
        for k in range(1, 10):
            box((x - 0.12, -0.215, 0.08 + 0.115 * k), (0.07 if k % 5 else 0.11, 0.01, 0.008), white)
    fill = cyl((-0.36, 0, 0), 0.198, 1, ven)
    top = cyl((-0.36, 0, 0), 0.198, 0.004, mat("ffd35a", 0.12, light=0.6))
    # A suction pump over the right-hand tube.
    p = obj(None, (0.42, 0, 1.62))
    cyl((0, 0, 0.12), 0.095, 0.36, mat("f3c327", 0.3), p)
    cyl((0, 0, -0.1), 0.055, 0.12, mat("dfeff2", 0.2), p)
    cyl((0, 0, -0.19), 0.085, 0.05, mat("dfeff2", 0.2), p)
    rodp = obj(None, (0, 0, 0), p)
    cyl((0, 0, 0.42), 0.022, 0.32, steel("c9d1d4", 0.25), rodp)
    cyl((0, 0, 0.59), 0.1, 0.035, mat("d8281e", 0.35), rodp)
    drop = ball((0.42, 0, 1), (0.05, 0.05, 0.062), ven)
    puddle = cyl((0.42, 0, 0.066), 0.05, 0.004, ven)

    def go(t, u, n):
        k = smooth(u, 0.02, 0.4)
        h = 1.02 * k + 0.02
        fill.scale.z = h
        fill.location.z = 0.065 + h / 2
        top.location.z = 0.067 + h
        rodp.location.z = 0.13 * (0.5 + 0.5 * sin(t * 7)) * (t < when(2, "got")) - 0.06
        d0 = when(2, "less")
        f = max(0, t - d0)
        z = 1.38 - 4.9 * f * f
        drop.location.z = max(0.09, z)
        drop.hide_render = t < d0 or z < 0.09
        puddle.hide_render = z > 0.09
        cam((0.05 - 0.1 * u, -4.6 + 0.35 * u, 1.25), (0.03, 0, 1.02), 38, 0, 0.0008)

    return go


def mosquito(n):
    """Dr. Mosquito, with diploma."""
    box((0, 1.5, 2.4), (6, 0.1, 6), mat("3a1f6e", 0.8, light=0.18))
    box((0, 1.44, 0.45), (6, 0.04, 0.9), mat("251447", 0.6))
    box((0, 0, -0.05), (6, 5, 0.1), mat("1a0f33", 0.3))
    lamp((-0.7, -1.9, 3.1), 150, "fff0da", 0.5, (0.05, 0, 1.1))
    lamp((1.9, -1.2, 1.7), 90, "ff5fc8", 0.8, (0, 0, 1.1))
    lamp((-1.9, 0.6, 1.9), 90, "5f8cff", 0.8, (0, 0.2, 1.1))
    spot = lamp((0.52, 0.5, 2.7), 0, "ffe9b0", 0.3, (0.52, 1.42, 1.93))
    fr = obj(None, (0.52, 1.42, 1.93))
    box((0, 0, 0), (0.86, 0.05, 0.6), mat("7a4a22", 0.35), 0.015, fr)
    box((0, -0.028, 0), (0.75, 0.01, 0.49), mat("fdf6e0", 0.5, light=0.15), 0, fr)
    label("M.D.", (0, -0.036, 0.09), 0.2, mat("20262e", 0.5), fr)
    label("DOCTOR OF MEDICINE", (0, -0.036, -0.06), 0.052, mat("20262e", 0.5), fr)
    ball((0.24, -0.036, -0.15), (0.1, 0.012, 0.1), mat("c0281c", 0.4), fr)
    # Patient: a balloon-smooth arm on a cushion.
    skin = mat("e8b48e", 0.45)
    box((-0.1, -0.1, 0.33), (1.7, 0.7, 0.62), mat("3f8fa0", 0.55), 0.06)
    box((-0.1, -0.1, 0.68), (1.5, 0.5, 0.1), mat("f2f4f4", 0.6), 0.045)
    arm = pipe([(-1.5, -0.1, 0.84), (-0.8, -0.1, 0.83), (-0.2, -0.1, 0.8), (0.12, -0.1, 0.79)], 0.1, skin)
    arm.data.bevel_resolution = 6
    pal = ball((0.27, -0.1, 0.79), (0.3, 0.21, 0.13), skin)
    for k in range(4):
        q = pipe([(0.33, -0.17 + 0.05 * k, 0.8), (0.45, -0.18 + 0.055 * k, 0.8), (0.56 - 0.02 * abs(k - 1.4), -0.18 + 0.056 * k, 0.78)], 0.024, skin)
        q.data.bevel_resolution = 4
    pipe([(0.2, -0.18, 0.8), (0.28, -0.26, 0.8), (0.37, -0.28, 0.79)], 0.027, skin).data.bevel_resolution = 4
    for k in (-1, 1):
        ball((-0.02 + 0.03 * k, -0.11, 0.895), (0.016, 0.016, 0.01), mat("a3160f", 0.4))
    m = obj()
    dark, grey, stripe = mat("4b3f47", 0.45), mat("7d6f78", 0.45), mat("e6dcd0", 0.5)
    ball((0, 0.1, 0.0), (0.3, 0.36, 0.33), dark, m)
    abd = obj(None, (0, 0.22, -0.05), m)
    abd.rotation_euler.x = -0.55
    for k in range(6):
        ball((0, 0.09 + 0.1 * k, 0), (0.24 - 0.022 * k, 0.15, 0.22 - 0.02 * k), stripe if k % 2 else grey, abd)
    h = obj(None, (0, -0.16, 0.1), m)
    ball((0, 0, 0), (0.29, 0.26, 0.28), dark, h)
    for i in (-1, 1):
        ball((i * 0.095, -0.09, 0.035), (0.17, 0.12, 0.2), mat("fbfaf5", 0.2), h)
        ball((i * 0.085, -0.145, 0.02), (0.07, 0.035, 0.09), mat("161a22", 0.1), h)
        ball((i * 0.07, -0.162, 0.05), (0.022, 0.01, 0.026), mat("ffffff", 0.2, light=2), h)
        pipe([(i * 0.05, -0.02, 0.13), (i * 0.12, -0.07, 0.27), (i * 0.2, -0.14, 0.31)], 0.008, dark, h)
    # Head mirror.
    band = pipe([(0.147 * cos(a), 0.135 * sin(a), 0.085) for a in np.linspace(0, 2 * pi, 17)[:-1]], 0.012, "20262e", h)
    band.data.splines[0].use_cyclic_u = True
    q = cyl((0, -0.14, 0.16), 0.062, 0.014, steel("e4ebee", 0.1), h)
    q.rotation_euler.x = pi / 2 - 0.25
    # Bow tie and stethoscope.
    for i in (-1, 1):
        o = ball((i * 0.055, -0.16, -0.13), (0.1, 0.04, 0.075), mat("d8281e", 0.4), m)
    st = pipe([(-0.1, -0.05, 0.02), (-0.12, -0.16, -0.1), (0, -0.2, -0.2), (0.12, -0.16, -0.1), (0.1, -0.05, 0.02)], 0.011, "1c5fa8", m)
    q = cyl((0, -0.21, -0.215), 0.035, 0.02, steel("d5dcde", 0.2), m)
    q.rotation_euler.x = pi / 2
    beak = pipe([(0, -0.1, -0.07), (0, -0.24, -0.2), (0, -0.3, -0.42)], 0.016, "2a2026", h)
    beak.data.splines[0].bezier_points[2].radius = 0.35
    legs = []
    for k in range(6):
        i = -1 if k % 2 else 1
        y = 0.0 + 0.1 * (k // 2)
        o = pipe([(i * 0.1, y, -0.1), (i * 0.34, y - 0.04, 0.06), (i * 0.42, y - 0.06, -0.2), (i * 0.46, y - 0.12, -0.4)], 0.012, "3a3038", m)
        legs.append((o, i))
    wing = glass("dff4fa", 0.6)
    wings = []
    for i in (-1, 1):
        w = obj(None, (i * 0.07, 0.12, 0.15), m)
        v = [(0, 0, 0)] + [(i * (0.33 + 0.33 * cos(a)), 0.12 + 0.16 * sin(a), 0.02) for a in np.linspace(pi, -pi, 25)]
        mesh((0, 0, 0), v, [(0, j, j + 1) for j in range(1, 25)], wing, w)
        wings.append((w, i))

    def go(t, u, n):
        spot.data.energy = 60 * smooth(t, when(3, "medical") - 0.08, when(3, "medical") + 0.06)
        dip = 0.5 + 0.5 * sin(t * 4.2)
        m.location = (0.02 + 0.015 * sin(t * 3), 0.23, 1.42 - 0.05 * dip)
        m.rotation_euler = (0.1 + 0.05 * dip, 0.05 * sin(t * 3), 0.5 + 0.12 * sin(t * 1.4))
        for w, i in wings:
            w.rotation_euler.y = -i * (0.35 + 0.55 * sin(t * 97))
        cam((0.4 - 0.35 * u, -2.75 + 0.25 * u, 1.5), (0.1, 0, 1.28), 33, 0, 0.001)

    return go


def on_trail(n):
    """Late afternoon. He has no idea."""
    trail(turn=0.2, seed=2)
    r, f = hiker()
    pack = obj(None, (0, 0, 0), f.mount("Spine2"))
    box((0, 0.21, 1.32), (0.3, 0.17, 0.42), mat("3f6b4a", 0.7, grain=20), 0.06, pack)
    k = Rattler(1.2)

    def go(t, u, n):
        s = t - SHOTS[n][0]
        gait(r, s, (-0.55, 3.0, 0), 14, 1.25, 1.05, False, 0.1, 2)
        look(r, -4, 0, 18 * sin(s * 1.6))
        k.coil((0.42, -0.35, 0), 30, (0.3, -0.12 + 0.01 * sin(t * 4), 0.3), (-0.5, 1, 0.05), t, 0, 0.6)
        cam((0.35 - 0.12 * u, -2.6, 0.62 + 0.1 * u), (0.02, 0.8, 0.86), 28, 0, 0.0015)

    return go


def blind_reach(n):
    """Hand over the rock, and what waits on the other side."""
    trail(turn=0.45, seed=7)
    rock((-0.02, 0.16, 0.2), (1.3, 0.55, 0.72), "a65f3f", 21, 0.2)
    r, f = hiker()
    lids = squint(r)
    k = Rattler(1.25)
    hit = when(4, "two") + 0.22 if n == "fangs" else 1e9

    def go(t, u, n):
        s = smooth(t, hit - 0.08, hit) * (1 - smooth(t, hit + 0.12, hit + 0.4))
        away = smooth(t, hit + 0.05, hit + 0.4)
        go_ = smooth(u, 0.05, 0.85) if n == "reach" else 1
        body(r, (0.12, 0.76, 0), 4, 0.12 + 0.12 * go_, 14 + 42 * go_ - 30 * away, width=0.17, stagger=0.08, back=0.16 * go_)
        look(r, -26 * go_ + 10 * away, 0, 34 * (1 - away))
        lids.value = -0.9 * away
        update()
        hand = V((-0.2, 0.55, 1.05)).lerp(V((-0.12, -0.24, 0.5 + 0.015 * sin(t * 6))), go_)
        up = V((-0.16, 0.08, 1.02))
        contact(r, "Right", hand.lerp(up, away), at(r, (-0.7, -0.3, 1.1)), V((0.1, -0.85, -0.5)).lerp(V((0.5, -0.2, 0.85)), away), V((0, -0.4, -0.9)).lerp(V((0, 1, 0.2)), away), 14)
        contact(r, "Left", V((0.42, 0.3, 0.6)).lerp(V((0.1, 0.06, 0.93)), away), at(r, (0.75, -0.2, 0.9)), V((0.2, -1, -0.25)).lerp(V((-0.95, -0.1, 0.4)), away), V((0, -0.2, -1)).lerp(V((0, 1, 0)), away), 14 + 40 * away)
        rest = V((0.13 + 0.01 * sin(t * 4), -0.5, 0.36))
        if s and not hasattr(go, "at"):
            go.at = joint(r, "RightHandMiddle1") + V((0.015, -0.06, 0.0))
        h = rest.lerp(go.at, s) if s else rest
        d = V((-0.62, 0.55, 0.12)).lerp(V((-0.65, 0.62, 0.3)), s)
        k.coil((0.3, -0.55, 0), 60, h, d, t, clamp(1.4 * s), 1, s)
        if n == "reach":
            cam((-0.15 + 0.1 * u, -2.55 + 0.35 * u, 0.62), (0.05, 0.1, 0.72), 32, 0, 0.0015)
        else:
            z = smooth(t, hit + 0.15, hit + 0.75)
            j = 0.02 * math.exp(-6 * max(0, t - hit)) * (t > hit)
            cam((-0.55 + 0.3 * z, -1.75 + 0.15 * z, 0.62 + 0.4 * z), (0.0, -0.2, 0.53 + 0.44 * z), 34, 5 - 5 * u, 0.003 + j)

    return go


def remedies(n):
    """Belt, whiskey."""
    trail(turn=0.35, seed=8)
    r, f = hiker()
    lids = squint(r)
    belt_on(f)
    tail = pipe([(0, 0, 0)] * 4, 0.003, "4a2a18") if n == "belt" else None
    if tail:
        tail.data.extrude = 0.02
    fl = flask() if n == "whiskey" else None

    def go(t, u, n):
        lids.value = -0.5
        body(r, (0, 0, 0), 10 if n == "belt" else -14, 0.02, 5, width=0.17)
        look(r, 14 if n == "belt" else -12 * smooth(u, 0.15, 0.6), 0, -26 if n == "belt" else 4)
        update()
        if n == "belt":
            tug = 0.5 + 0.5 * sin(t * 12)
            shrug(r, Right=0.25)
            point(r, "RightArm", (-0.55, -0.35, -0.8))
            point(r, "RightForeArm", (0.15, -1, 0.35))
            curl(r, "Right", 40)
            swell(r, "Right", 0.4)
            update()
            b = joint(r, "RightArm").lerp(joint(r, "RightForeArm"), 0.58) + to(r, (0.0, -0.06, 0.02))
            g = at(r, (0.12 + 0.05 * tug, -0.42 - 0.02 * tug, 1.5 + 0.03 * tug))
            contact(r, "Left", g, at(r, (0.62, -0.25, 1.2)), to(r, (-0.75, -0.25, 0.3)), to(r, (-0.2, 0.5, -0.8)), 74)
            for j, p in enumerate(tail.data.splines[0].bezier_points):
                p.co = b.lerp(g + (g - b).normalized() * 0.09, j / 3) + V((0, 0, -0.012 * sin(pi * j / 3)))
                p.handle_left_type = p.handle_right_type = "AUTO"
            tail.scale = (1, 1, 1)
            cam((-0.1 + 0.15 * u, -1.75, 1.42), (-0.05, 0, 1.36), 36, 0, 0.004)
        else:
            tip = smooth(u, 0.12, 0.55)
            point(r, "RightArm", (-0.35, -0.3, -1))
            point(r, "RightForeArm", (0.5, -1, 0.1))
            curl(r, "Right", 20)
            swell(r, "Right", 0.6)
            q = head_q(r)
            lip = mouth(r, (0, -0.02, 0))
            neck = V((0, 0.35, 1)).lerp(V((0, 0.8, -0.6)), tip).normalized()
            rot = q @ neck.to_track_quat("Z", "Y")
            fl.rotation_euler = rot.to_euler()
            top = lip.lerp(lip + V((0.06, -0.16, -0.16)), 1 - tip)
            c = top - rot @ V((0, 0, 0.104))
            fl.location = c
            contact(r, "Left", c + q @ V((0.05, 0, 0)), at(r, (0.6, -0.35, 1.2)), q @ V((0.05, -0.85, 0.35)), q @ V((-1, 0, 0.05)), 58)
            cam((-1.05 + 0.15 * u, -1.35, 1.5), (0.0, -0.05, 1.46), 37, 0, 0.003)

    return go


def swelling(n):
    """The hand on its own: his, then the clean explanation."""
    if n == "swell":
        trail(turn=0.6, seed=8, plants=False)
    else:
        studio()
    r, f = hiker(False)
    if n == "swell":
        belt_on(f)
    red = flush(f)
    band = f.sleeve("Right", ("Hand", "HandMiddle1"), -0.42, -0.16, mat("20262e", 0.4), 0.014, bone="RightForeArm") if n == "trap" else None
    if n == "trap":
        p, d, ax = f.spot("Right", ("Hand", "HandMiddle1"), -0.29, 0)
        root = f.mount("RightForeArm")
        w = obj(None, p + d * 0.032, root)
        w.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        cyl((0, 0, 0), 0.028, 0.012, steel("d5dcde", 0.2), w)
        cyl((0, 0, 0.007), 0.024, 0.002, mat("f4f1e6", 0.4, light=0.3), w)
        ring = f.sleeve("Right", ("HandRing1", "HandRing2"), 0.35, 0.62, mat("f0c64c", 0.2, 0.9), 0.0028, n=22, rows=4, bone="RightHandRing1")

    def go(t, u, n):
        body(r, (0, 0, 0), 0, 0)
        update()
        k = smooth(u, 0.0, 0.85) if n == "swell" else smooth(t, when(8, "swelling"), when(8, "trap") + 0.1)
        c = V((-0.12, -0.52, 1.25))
        contact(r, "Right", c, at(r, (-0.6, -0.3, 0.95)), (0.52, -0.62, 0.35), (0.15, -0.1, -1), 14)
        if n == "swell":
            contact(r, "Left", joint(r, "RightHand") + V((0.0, 0.03, -0.045)), at(r, (0.5, -0.2, 0.95)), (-1, -0.2, 0.0), (0, 0.1, 1), 40)
        red(0.35 + 0.4 * k if n == "swell" else 0.7 * k)
        swell(r, "Right", 0.5 + 0.6 * k if n == "swell" else 1.15 * k)
        update()
        h = joint(r, "RightHandMiddle1").lerp(joint(r, "RightHand"), 0.5)
        if n == "swell":
            cam(h + V((0.05, -0.62 + 0.1 * u, 0.42)), h + V((0.0, 0.0, -0.01)), 54, 6 - 6 * u, 0.004)
        else:
            cam(h + V((0.02, -0.62 + 0.06 * u, 0.42)), h + V((-0.03, 0.0, 0.0)), 54, 0, 0.0008)

    return go


def bolt(n):
    """The worst idea of all: running."""
    trail(turn=0.1, seed=9)
    r, f = hiker()
    if n == "bolt":
        belt_on(f)
    lids = squint(r)

    def go(t, u, n):
        s = t - SHOTS[n][0]
        gait(r, s, (0.35, 1.0, 0) if n == "bolt" else (-0.3, 1.0, 0), -8 if n == "bolt" else 12, 3.4, 0.6 if n == "bolt" else 0.44, True, 0.0, 6)
        look(r, -8, 0, 10 * sin(t * 6))
        lids.value = -0.7
        swell(r, "Right", 0.7)
        c = r.location
        cam((0.55 - 0.2 * u, c.y - 3.0, 0.95), (c.x * 0.9 + 0.02, c.y, 1.02), 31, 5 - 9 * u, 0.018)

    return go


def left_hat(n):
    """Only his hat on the trail."""
    trail(dusk=0.55, turn=0.4, seed=3)
    h = straw_hat((0.0, 0, 0.03))
    fl = flask()
    fl.location = (0.36, 0.2, 0.03)
    fl.rotation_euler = (pi / 2 - 0.08, 0, 0.7)

    def go(t, u, n):
        h.rotation_euler = (0.03 * sin(t * 5), 0.05 + 0.03 * sin(t * 4), 0.3 + 0.03 * sin(t * 3))
        cam((0.25 - 0.1 * u, -1.75 + 0.08 * u, 0.62), (0.05, 0.1, 0.16), 34, 0, 0.0008)

    return go


# ---------------------------------------------------------------- Mike


def hero_kit(marks=True):
    m = cast("mike")
    f = Fit(m)
    if marks:
        f.dots = bites(f, "Left")
    f.ties = [o for o in m.children if (o.get("part") or "").split(".")[0] in TIE]
    pts = [o.matrix_world @ V(q) for o in f.ties for q in o.bound_box]
    f.centre = sum(pts, V((0, 0, 0))) / len(pts)
    return m, f


def cradle(m, t, h=(0.1, -0.33, 1.13), lift=0.0):
    """Bitten left arm carried across the body, held from below at the wrist."""
    c = V(h) + V((0, 0, lift + 0.003 * sin(t * 4)))
    contact(m, "Left", at(m, c), at(m, (0.52, -0.08, 0.95)), to(m, (-0.86, -0.32, 0.22)), to(m, (0.1, 0.45, -0.85)), 26)
    w = joint(m, "LeftHand")
    a = (w - joint(m, "LeftForeArm")).normalized()
    contact(m, "Right", w - a * 0.085 + to(m, (0, 0, -0.045)), at(m, (-0.55, -0.1, 0.95)), to(m, (0.75, -0.62, 0.1)), to(m, (0.05, 0.25, 1)), 46)


def stand_off(n):
    """Mike and the snake. He gives it room."""
    trail(dusk=0.12, turn=0.3, seed=12)
    m, f = hero_kit()
    k = Rattler(1.3)
    lamp((-0.9, -1.9, 1.9), 16, "ffd9a6", 0.7, (0, 0.4, 1.4))
    if n == "away":
        from props import disc

        zone = [disc(a, b, h, k_, 0.035) for a, b, h, k_ in ((0.6, 0.64, "e0402a", 0.8), (0.95, 1.05, "ff2a14", 1.5))]
        for o in zone:
            o.location.x, o.location.y = 0.15, -0.72

    def go(t, u, n):
        if n == "away":
            for o in zone:
                o.scale = (smooth(u, 0.12, 0.35) + 1e-4,) * 2 + (1,)
        if n == "hero":
            v = smooth(t, when(6, "mike") - 0.35, when(6, "mike") + 0.25)
            strike = smooth(t, when(6, "strikes") - 0.1, when(6, "strikes")) * (1 - smooth(t, when(6, "strikes") + 0.12, when(6, "strikes") + 0.5))
            body(m, (0.0, 0.5, 0), 10 - 6 * v, 0.02, 3, width=0.2, stagger=0.06)
            look(m, 18 - 17 * v, 2 * (1 - v), -10 + 8 * v)
            face(m, t, look=-3 + 3 * v, down=8 - 7 * v, Focus=0.9 - 0.25 * v, OpenMouth=0.02, Smile=0.14 * v)
            update()
            contact(m, "Left", at(m, (0.1, -0.27, 1.12)), at(m, (0.55, -0.05, 0.95)), to(m, (-0.88, -0.3, 0.2)), to(m, (0.05, 0.9, -0.4)), 26)
            hang_arm(m, "Right", -1, 0.05, 0.3, 0.35, 45)
            h = V((0.02, -0.62, 0.42)).lerp(V((0.1, -0.1, 0.62)), strike)
            k.coil((0.28, -0.75, 0), 40, h, V((-0.15, 1, 0.1 + 0.2 * strike)), t, strike, 1, strike)
            cam((0.45 - 0.25 * v, -2.75 + 0.2 * v, 0.95 + 0.1 * v), (0.04, 0.3, 0.92), 30 + 2 * v, -5 + 5 * u, 0.004)
        else:
            s = t - SHOTS[n][0]
            p = clamp(s / (SHOTS[n][1] - SHOTS[n][0] - 0.5))
            y = 0.35 + 0.95 * p
            step = sin(s * 5.4) * (p < 1)
            body(m, (0.02, y, 0), 4, 0.05, 6, width=0.19, stagger=0.13 * step, lift=(0.04 * max(0, cos(s * 5.4)) * (p < 1), 0.04 * max(0, -cos(s * 5.4)) * (p < 1)))
            look(m, 20 - 4 * p, 0, -4)
            face(m, t, down=10, Focus=0.7, OpenMouth=0.03)
            update()
            contact(m, "Left", at(m, (0.1, -0.24, 1.14)), at(m, (0.52, -0.05, 0.95)), to(m, (-0.9, -0.2, 0.2)), to(m, (0, 1, -0.2)), 26)
            contact(m, "Right", at(m, (-0.24, -0.5, 1.12 + 0.02 * sin(t * 5))), at(m, (-0.6, -0.1, 0.9)), to(m, (0.05, -0.35, 0.95)), to(m, (0, -1, -0.3)), 6)
            k.coil((0.2, -0.85, 0), 40, (0.0, -0.7 + 0.01 * sin(t * 5), 0.42), (-0.1, 1, 0.12), t, 0, 1)
            cam((0.3 - 0.15 * u, -2.75 + 0.1 * u, 0.86), (0.03, 0.4, 0.92), 30, 0, 0.0012)

    return go


def dead_snake(n):
    """Limp on the sand, and the jaws still snap."""
    trail(dusk=0.2, turn=0.7, seed=6, plants=False)
    k = Rattler(1.5)
    x = np.linspace(0, 1, 80)
    P = np.stack([0.85 - 1.15 * x + 0.05 * np.sin(x * 9), 0.55 - 0.75 * x + 0.16 * np.sin(x * 8.5), 0.055 + 0 * x], -1)
    stick = rod((-0.75, -0.62, 0.35), (-0.42, -0.31, 0.09), 0.013, mat("6b4a2e", 0.8, grain=12))

    def go(t, u, n):
        b = when(7, "bite")
        s = smooth(t, b - 0.12, b - 0.04) - 0.75 * smooth(t, b + 0.0, b + 0.05)
        s = max(0, s) if t < b + 0.6 else 0.25
        poke = 0.02 * sin(t * 5)
        stick.location.y = 0
        k.along(P, (-0.85, -0.5, 0.06 + 0.12 * s), t, s, 0, False)
        k.h.rotation_euler.rotate_axis("Y", 0.5 * (1 - s))
        cam((-0.5 + 0.1 * u, -1.25 + 0.1 * u, 0.62), (-0.1, 0.02, 0.05), 38, 0, 0.0008 + 0.02 * math.exp(-8 * max(0, t - b)) * (t > b))

    return go


def tie_off(n):
    """Emily's hair tie slides over the hand."""
    trail(dusk=0.2, turn=0.35, seed=12)
    m, f = hero_kit()
    lamp((-0.8, -1.7, 1.9), 16, "ffd9a6", 0.7, (0, 0, 1.3))
    B = f.B
    ax = (B["LeftHandMiddle1"] - B["LeftHand"]).normalized()
    root = f.mount("LeftHand")
    c0 = f.centre
    hold = obj(None, c0, root)
    update()
    for e in f.ties:
        w = e.matrix_world.copy()
        e.parent_type = "OBJECT"
        e.parent = hold
        update()
        e.matrix_world = w

    def go(t, u, n):
        k = smooth(t, when(8, "emily's") + 0.05, when(8, "tie") + 0.3)
        far = 0
        body(m, (0, 0, 0), 6, 0.02, 4, width=0.19)
        look(m, 22, 0, 6)
        face(m, t, look=3, down=9, Focus=0.55, OpenMouth=0.02)
        update()
        contact(m, "Left", at(m, (0.02, -0.38, 1.2)), at(m, (0.55, -0.12, 1.0)), to(m, (-0.88, -0.35, 0.12)), to(m, (0.05, 0.2, -1)), 5)
        update()
        hold.location = c0 + ax * (0.215 * k)
        hold.scale = (1 + 0.25 * sin(pi * k),) * 3
        update()
        ring = hold.matrix_world.translation
        q = transform(m).to_quaternion()
        d = (joint(m, "LeftHandMiddle1") - joint(m, "LeftHand")).normalized()
        g = ring + to(m, (-0.02, -0.035, 0.02))
        contact(m, "Right", g + d * 0.02, at(m, (-0.6, -0.25, 1.05)), to(m, (0.9, -0.05, 0.12)), to(m, (0.1, 0.72, -0.6)), 52)
        cam((0.0, -1.2 + 0.08 * u, 1.5), (0.0, -0.3, 1.19), 56, 0, 0.001, 6)

    return go


def seat_rock():
    return rock((0, 0.12, 0.17), (0.95, 0.75, 0.66), "a65f3f", 33, 0.12)


def bandage(f):
    return f.sleeve("Left", ("Hand", "HandMiddle1"), 0.22, 0.98, mat("f3f1ea", 0.85, grain=50), 0.005, bone="LeftHand")


def seated(n):
    """Down, still, calling."""
    trail(dusk=0.35 if n in ("call", "clean", "mark") else 0.8, turn=0.35, seed=12)
    seat_rock()
    m, f = hero_kit(n in ("call", "clean"))
    for o in f.ties:
        o.hide_render = True
    fill = lamp((-1.2, -2.2, 2.0), 30 if n in ("call", "clean", "mark") else 34, "ffdcae", 0.9, (0, 0, 1.0))
    if n in ("mark", "still", "help"):
        wrap = bandage(f)
        lines(f)
        if n == "still":
            wrap.hide_render = f.line.hide_render = f.time.hide_render = True
    if n == "call":
        from shots import phone

        cell = phone()
        cell.scale = (1.1,) * 3
    if n == "clean":
        bottle = obj()
        cyl((0, 0, 0), 0.036, 0.19, mat("9fd4ea", 0.15), bottle)
        cyl((0, 0, -0.02), 0.037, 0.08, mat("2a7fc0", 0.4), bottle)
        cyl((0, 0, 0.115), 0.017, 0.045, mat("cfeaf4", 0.15), bottle)
        water = [pipe([(0, 0, 0)] * 4, 0.0055, mat("bfe6f5", 0.08, light=0.25)) for _ in range(3)]
    if n == "mark":
        pen = obj()
        rod((0, 0, 0.012), (0, 0, 0.14), 0.0055, mat("16181c", 0.3), pen)
        rod((0, 0, 0), (0, 0, 0.012), 0.0022, mat("16181c", 0.4), pen)
    if n == "help":
        w = cast("npc_b")
        dye(w, ["Outerwear"], "22406e", bands=[(0.3, 0.36), (0.62, 0.68)])
        dye(w, ["Slacks"], "1d2c48")
        wl = squint(w)
        case = obj(None, (0.62, -0.72, 0.16))
        box((0, 0, 0), (0.42, 0.24, 0.28), mat("d8361f", 0.45), 0.04, case)
        for d in ((0.13, 0.035), (0.035, 0.13)):
            box((0, -0.123, 0), (d[0], 0.008, d[1]), mat("ffffff", 0.5, light=0.5), 0, case)
        red = lamp((2.4, 1.6, 1.8), 60, "ff3524", 0.5, (0, 0, 1))
        blue = lamp((-2.2, 1.8, 1.8), 60, "3f7bff", 0.5, (0, 0, 1))
        van = obj(None, (1.15, 5.4, 0))
        box((0, 0, 1.25), (2.0, 1.6, 1.9), mat("f2f4f4", 0.35), 0.08, van)
        box((0, -0.81, 1.0), (2.02, 0.02, 0.22), mat("d8361f", 0.4), 0, van)
        label("AMBULANCE", (0, -0.83, 1.75), 0.26, mat("d8361f", 0.4), van)
        for i in (-1, 1):
            q = cyl((i * 0.62, -0.72, 0.36), 0.33, 0.24, mat("16181c", 0.7), van)
            q.rotation_euler.x = pi / 2
        bars = [box((i * 0.42, -0.6, 2.28), (0.5, 0.2, 0.14), led("ff3a24" if i < 0 else "3f7bff", 6), 0.03, van) for i in (-1, 1)]

    def go(t, u, n):
        sit(m, (0, 0.1, 0), 8, 0.47, 8 if n != "still" else 4)
        still = n in ("still", "help")
        look(m, {"clean": 26, "mark": 28, "call": 4, "still": -2, "help": 6}[n], 0, {"clean": 8, "mark": 8, "call": 14, "still": -10, "help": -22}[n])
        face(m, t, down={"clean": 8, "mark": 8}.get(n, 0), Focus=0.35, Relief=0.4 * still, Smile=0.2 * (n == "help"), OpenMouth=0.05 + 0.12 * (n == "call") * sin(t * 14) ** 2)
        update()
        kn = knee(m, "Left")
        hip = joint(m, "LeftUpLeg")
        top = kn.lerp(hip, 0.12) + V((0, 0, 0.115))
        contact(m, "Left", top, at(m, (0.62, 0.0, 0.85)), to(m, (-0.12, -1, -0.02)), (0, 0, -1), 10)
        if n == "call":
            k = smooth(u, 0.0, 0.4)
            q = head_q(m)
            ear = joint(m, "Head") + q @ V((-0.102, -0.045, 0.045))
            p = (at(m, (-0.2, -0.42, 1.2))).lerp(ear, k)
            rot = q @ Q((0, 0, 1), -pi / 2) @ Q((1, 0, 0), 0.0) @ Q((0, 1, 0), -0.42)
            cell.location = p
            cell.rotation_euler = rot.to_euler()
            contact(m, "Right", p + q @ V((-0.02, -0.004, -0.03)), at(m, (-0.55, -0.22, 1.02)), q @ V((0.25, -0.45, 0.86)), q @ V((1, 0.1, 0)), 36)
            cam((0.42 - 0.2 * u, -2.75 + 0.2 * u, 1.12), (0.05, 0, 0.8), 33, 0, 0.0008)
        elif n == "clean":
            h = joint(m, "LeftHandMiddle1").lerp(joint(m, "LeftHand"), 0.4)
            c = h + V((-0.2, -0.06, 0.3))
            ang = 1.95
            bottle.location = c
            bottle.rotation_euler = (0, ang, 0.2)
            q = bottle.rotation_euler.to_quaternion()
            lip = c + q @ V((0, 0, 0.14))
            contact(m, "Right", c + V((-0.01, 0.0, 0.03)), at(m, (-0.6, -0.15, 1.0)), V((0.2, -0.95, -0.1)), V((0.2, -0.1, -1)), 50)
            for i, w_ in enumerate(water):
                for j, p in enumerate(w_.data.splines[0].bezier_points):
                    v = j / 3
                    p.co = lip.lerp(h + V((0.0, 0, 0.03)), v) + V((0.03 * sin(pi * v), 0.008 * (i - 1) + 0.006 * sin(t * 40 + j * 2 + i), 0))
                    p.handle_left_type = p.handle_right_type = "AUTO"
            cam(h + V((0.22, -0.95, 0.52)), h + V((-0.06, 0, 0.1)), 36, 0, 0.0008)
        elif n == "mark":
            update()
            a = f.root.matrix_world @ f.mark
            t0, t1, t2 = when(10, "mark"), when(10, "edge"), when(10, "time") + 0.1
            q_ = clamp((t - when(10, "cover") - 0.02) / 0.22)
            wrap.hide_render = q_ <= 0
            t3 = when(10, "write") - 0.15
            k = smooth(t, t0 - 0.1, t1)
            gone = smooth(t, t2, t2 + 0.3)
            f.line.hide_render = t < t0 + 0.12
            f.time.hide_render = t < t3 + 0.4
            R = f.root.matrix_world.to_quaternion()
            nrm, along = (R @ f.normal).normalized(), (R @ f.axis).normalized()
            side_ = nrm.cross(along).normalized()
            write = smooth(t, t3, t3 + 0.25)
            tip = a + nrm * 0.004 + side_ * mix(-0.03, 0.03, k) * (1 - write) - along * (0.045 * write) + V((0.006 * sin(t * 25), 0, 0.006 * cos(t * 21))) * write
            tip += V((-0.3, -0.12, 0.12)) * max(gone, 1 - smooth(t, t0 - 0.5, t0 - 0.08))
            v = (nrm * 0.45 + V((-0.6, -0.35, 0.4))).normalized()
            pen.location = tip
            pen.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
            contact(m, "Right", tip + v * 0.06 + V((-0.02, -0.01, 0.01)), at(m, (-0.6, -0.4, 0.95)), V((0.85, 0.05, -0.3)), V((0.15, 0.6, -0.6)), 44)
            cam(a + V((0.1, -0.72, 0.45)), a + V((-0.03, 0.0, -0.02)), 42, 0, 0.0006)
        else:
            kr = knee(m, "Right").lerp(joint(m, "RightUpLeg"), 0.2) + V((0, 0, 0.115))
            contact(m, "Right", kr, at(m, (-0.62, 0.0, 0.85)), to(m, (0.12, -1, -0.02)), (0, 0, -1), 12)
            if n == "still":
                cam((0.62 - 0.1 * u, -2.6 + 0.15 * u, 1.1), (0.12, 0, 0.8), 40, 0, 0.0008)
            else:
                b = 0.5 + 0.5 * sin(t * 13)
                red.data.energy, blue.data.energy = 90 * b, 90 * (1 - b)
                for o, z in zip(bars, (b, 1 - b)):
                    o.scale = (1, 1, 0.8 + 0.3 * z)
                s = smooth(u, 0, 0.7)
                body(w, (-0.78 + 0.1 * s, -0.35, 0), 118, 0.12 + 0.3 * s, 14 + 14 * s, width=0.13, stagger=0.14, back=0.05 + 0.13 * s)
                look(w, 8, 0, 10)
                wl.value = 0.1
                update()
                contact(w, "Right", joint(m, "RightArm").lerp(joint(m, "RightForeArm"), 0.35) + V((-0.075, -0.02, 0.01)), at(w, (-0.4, -0.2, 1.0)), V((0.45, 0.35, 0.4)), V((1, 0.1, 0)), 22)
                hang_arm(w, "Left", 1, 0.3, 0.3, 0.6, 20)
                cam((0.3 - 0.1 * u, -3.5 + 0.2 * u, 1.15), (0.05, 0.1, 0.95), 31, 0, 0.0008)

    return go


def lines(f):
    """Ink line at the edge of the swelling, and the time."""
    ink = mat("0d1016", 0.5)
    f.line = f.sleeve("Left", ("ForeArm", "Hand"), 0.7, 0.716, ink, 0.0012, rows=3, skin=True, bone="LeftForeArm")
    p, d, ax = f.spot("Left", ("ForeArm", "Hand"), 0.7, 0)
    f.root = f.mount("LeftForeArm")
    f.mark, f.normal, f.axis = p, d, ax
    q, _, _ = f.spot("Left", ("ForeArm", "Hand"), 0.6, 0)
    M = Matrix((-ax, d.cross(-ax), d)).transposed()  # runs along the arm, read from the front
    f.time = label("4:10", (0, 0, 0), 0.027, ink, f.root)
    f.time.location = q + d * 0.004
    f.time.rotation_euler = M.to_euler()
    f.time.data.extrude = 0.0006


def refuse(n):
    """Belt, ice, whiskey: none of it."""
    trail(dusk=0.3, turn=0.5, seed=12)
    rock((0, 0.05, 0.28), (2.3, 1.1, 0.66), "a65f3f", 33, 0.05)
    lamp((-1.0, -1.6, 2.0), 36, "ffe0b4", 0.8, (0, 0, 0.7))
    z = 0.63
    roots = [obj(None, (x, -0.05, z)) for x in (-0.38, 0.0, 0.38)]
    leather = mat("4a2a18", 0.45, grain=30)
    b = pipe([((0.12 + 0.006 * k / 8) * cos(k * pi / 4), (0.12 + 0.006 * k / 8) * sin(k * pi / 4), 0.028) for k in range(17)], 0.012, "4a2a18", roots[0])
    v, fs = [], []
    for k in range(60):
        a = k / 59 * 4 * pi
        rr = 0.1 + 0.03 * k / 59
        v += [(rr * cos(a), rr * sin(a), 0.0), (rr * cos(a), rr * sin(a), 0.062)]
        if k:
            fs.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
    b.hide_render = True
    s = mesh((0, 0, 0), v, fs, leather, roots[0])
    s.modifiers.new("s", "SOLIDIFY").thickness = 0.007
    box((0.0, -0.135, 0.031), (0.085, 0.012, 0.075), mat("d8b04a", 0.25, 0.8), 0.008, roots[0])
    bag = ball((0, 0, 0.1), (0.3, 0.26, 0.22), mat("4aa3d8", 0.45), roots[1])
    cyl((0, 0, 0.215), 0.062, 0.05, mat("f2f4f4", 0.35), roots[1])
    label("ICE", (0, -0.137, 0.1), 0.085, mat("ffffff", 0.4, light=0.6), roots[1])
    cyl((0, 0, 0.14), 0.075, 0.28, mat("a3581a", 0.12), roots[2])
    cyl((0, 0, 0.34), 0.028, 0.13, mat("a3581a", 0.12), roots[2])
    cyl((0, 0, 0.42), 0.033, 0.05, mat("20262e", 0.4), roots[2])
    box((0, -0.075, 0.14), (0.135, 0.012, 0.13), mat("f6ecd2", 0.5), 0.004, roots[2])
    label("WHISKEY", (0, -0.0825, 0.14), 0.029, mat("20262e", 0.5), roots[2])

    def go(t, u, n):
        for o, k in zip(roots, ("belt", "ice", "whiskey")):
            f = clamp((t - when(11, k) + 0.12) / 0.2)
            o.scale = (0.0001 + f * (1.2 + 0.25 * sin(pi * f)),) * 3
        roots[0].rotation_euler = (rad(62), 0, rad(8))
        roots[0].location.z = z + 0.13
        cam((0, -2.35 + 0.06 * u, 1.12), (0, 0, 0.78), 38, 0, 0.0008)

    return go


def hospital(warm=1.0):
    box((0, 1.9, 1.4), (7, 0.1, 4), mat("9fcfca", 0.8, light=0.06))
    box((0, 1.84, 0.5), (7, 0.04, 1.0), mat("e9f2f0", 0.6))
    box((0, 0, -0.05), (7, 6, 0.1), mat("c9d5d4", 0.3))
    w = obj(None, (0.95, 1.83, 1.75))
    box((0, 0, 0), (1.15, 0.03, 0.85), mat("f4f7f7", 0.4), 0.01, w)
    box((0, -0.017, 0), (1.05, 0.01, 0.75), led("ffe3b4", 2.4), 0, w)
    for x in (0,):
        box((x, -0.03, 0), (0.04, 0.02, 0.75), mat("f4f7f7", 0.4), 0, w)
    lamp((-1.6, -2.2, 2.9), 190, "fff0da", 1.2, (0, 0, 1.0))
    lamp((1.9, -1.2, 2.2), 95, "bfe0ff", 1.0, (0, 0, 1.0))
    lamp((0.8, 1.4, 2.6), 80, "ffd9a0", 0.9, (0, 0.2, 1.0))


def vial(n):
    """The one thing that fights venom."""
    hospital()
    box((0, 0, 0.42), (1.5, 0.75, 0.84), mat("e9eeee", 0.4), 0.03)
    box((0, -0.02, 0.86), (0.86, 0.5, 0.03), steel("cfd8da", 0.2), 0.012)
    g = mat("d3ebf0", 0.08)
    liquid = mat("f3d98a", 0.2, light=0.25)
    root = obj(None, (0, -0.05, 0.875))
    cyl((0, 0, 0.17), 0.13, 0.34, g, root)
    cyl((0, 0, 0.13), 0.1305, 0.25, liquid, root)
    cyl((0, 0, 0.37), 0.062, 0.07, g, root)
    cyl((0, 0, 0.415), 0.075, 0.055, mat("2a8f5a", 0.35), root)
    # Wrapped label.
    v, fs = [], []
    for k in range(25):
        a = -pi / 2 + (k / 24 - 0.5) * 2.7
        v += [(0.133 * cos(a), 0.133 * sin(a), 0.07), (0.133 * cos(a), 0.133 * sin(a), 0.265)]
        if k:
            fs.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
    mesh((0, 0, 0), v, fs, mat("ffffff", 0.45, light=0.15), root)
    label("ANTIVENOM", (0, -0.147, 0.19), 0.036, mat("b8281c", 0.5), root)
    label("HOSPITAL USE", (0, -0.147, 0.135), 0.019, mat("20262e", 0.5), root)
    for x, s in ((-0.29, 0.62), (0.3, 0.62)):
        o = obj(None, (x, 0.1, 0.875))
        o.scale = (s,) * 3
        cyl((0, 0, 0.17), 0.13, 0.34, g, o)
        cyl((0, 0, 0.13), 0.1305, 0.25, liquid, o)
        cyl((0, 0, 0.4), 0.075, 0.07, mat("2a8f5a", 0.35), o)
    # Drip stand.
    rod((-0.62, 0.7, 0), (-0.62, 0.7, 2.15), 0.016, steel("d5dcde", 0.2))
    rod((-0.76, 0.7, 2.13), (-0.48, 0.7, 2.13), 0.011, steel("d5dcde", 0.2))
    bag = box((-0.62, 0.68, 1.84), (0.24, 0.07, 0.36), mat("dff1f6", 0.15), 0.04)
    box((-0.62, 0.68, 1.78), (0.21, 0.06, 0.22), mat("d6ecf2", 0.2, light=0.2), 0.03)

    def go(t, u, n):
        root.rotation_euler.z = 0.12 * sin(t * 0.9)
        cam((0.18 - 0.2 * u, -2.0 + 0.45 * u, 1.35 - 0.08 * u), (0, 0, 1.13), 37, 0, 0.0006, 5)

    return go


def crowd(n):
    """7,500 pegs, five of them red."""
    studio("243a52", "31506e")
    cols, rows = 75, 100
    g = bmesh.new()
    bmesh.ops.create_cone(g, segments=8, radius1=0.011, radius2=0.008, depth=0.034, cap_ends=True)
    bmesh.ops.translate(g, verts=g.verts[:], vec=(0, 0, 0.017))
    h = bmesh.new()
    bmesh.ops.create_icosphere(h, subdivisions=1, radius=0.0115)
    bmesh.ops.translate(h, verts=h.verts[:], vec=(0, 0, 0.044))
    V0, F0 = [], []
    for q in (g, h):
        q.verts.ensure_lookup_table()
        k = len(V0)
        V0 += [v.co[:] for v in q.verts]
        F0 += [[k + v.index for v in f.verts] for f in q.faces]
    V0 = np.array(V0, "f")
    red = [(17, 31), (39, 12), (58, 44), (29, 66), (50, 60)]
    pts = [((i - 37) * 0.029, (j - 34) * 0.036, 0.0) for j in range(rows) for i in range(cols) if (i, j) not in red]
    P = np.array(pts, "f")
    P[:, :2] += np.random.default_rng(1).normal(0, 0.0022, (len(P), 2))
    v = (V0[None] + P[:, None]).reshape(-1, 3)
    f = [[a + k * len(V0) for a in q] for k in range(len(P)) for q in F0]
    o = mesh((0, 0, 0.0), v.tolist(), f, mat("e6e0d2", 0.5))
    hot = mat("e02418", 0.4, light=0.5)
    pegs = []
    for i, j in red:
        r = obj(None, ((i - 37) * 0.029, (j - 34) * 0.036, 0))
        c = cyl((0, 0, 0.028), 0.0125, 0.055, hot, r)
        ball((0, 0, 0.066), (0.032,) * 3, hot, r)
        pegs.append(r)

    def go(t, u, n):
        a = when(11, "about")
        for k, r in enumerate(pegs):
            s = smooth(t, a + 0.07 * k, a + 0.07 * k + 0.25)
            r.scale = (1 + 1.1 * s, 1 + 1.1 * s, 1 + 1.5 * s)
            r.hide_render = False
        cam((0.12 - 0.12 * u, -2.0 + 0.25 * u, 1.95 - 0.2 * u), (0, 0.15, 0.0), 33, 0, 0.0006)

    return go


def ward(n):
    """Treated early. Bandaged, sitting up, smiling."""
    hospital()
    box((0, 0.35, 0.3), (1.9, 0.95, 0.3), mat("e6ecec", 0.5), 0.05)
    box((0, 0.35, 0.47), (1.86, 0.92, 0.12), mat("bfe0ea", 0.8, grain=10), 0.05)
    rod((0.78, 0.75, 0), (0.78, 0.75, 2.05), 0.016, steel("d5dcde", 0.2))
    box((0.78, 0.73, 1.78), (0.22, 0.07, 0.34), mat("d6ecf2", 0.2, light=0.2), 0.04)
    m, f = hero_kit(False)
    for o in f.ties:
        o.hide_render = True
    bandage(f)
    lines(f)
    w, lids = companion()
    dye(w, ["Outerwear", "Lapel"], "2f8f8a")

    def go(t, u, n):
        sit(m, (0.12, 0.05, 0), 6, 0.53, 2, fwd=0.36)
        look(m, 0, 2, -16 + 10 * smooth(u, 0.3, 0.8))
        face(m, t, Relief=0.5, Smile=0.5 * smooth(u, 0.1, 0.5), OpenMouth=0.03)
        body(w, (-0.5, -0.32, 0), 62, 0.012, 3, width=0.12)
        look(w, 5, 0, 12)
        lids.value = 0.1
        update()
        for s, i in sides:
            k = knee(m, s).lerp(joint(m, s + "UpLeg"), 0.16) + V((0, 0, 0.115))
            contact(m, s, k, at(m, (i * 0.62, 0, 0.9)), to(m, (-i * 0.12, -1, -0.02)), (0, 0, -1), 10)
        contact(w, "Left", joint(m, "RightArm") + V((-0.02, -0.04, 0.085)), at(w, (0.4, -0.1, 1.0)), V((0.85, -0.05, 0.1)), V((0.1, 0, -1)), 14)
        hang_arm(w, "Right", -1, 0.1, 0.24)
        cam((0.25 - 0.15 * u, -2.75 + 0.15 * u, 1.25), (-0.05, 0.1, 1.05), 32, 0, 0.0006)

    return go


def going_home(n):
    import home

    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


SCENE = {}
for f_, names in (
    (panic, "suck mouth"), (sprawl, "sprawl"), (tube_test, "pump"), (mosquito, "mozzie"),
    (on_trail, "trail"), (blind_reach, "reach fangs"), (remedies, "belt"), (swelling, "trap"), (bolt, "bolt dash"),
    (left_hat, "glasses"), (stand_off, "hero away"), (dead_snake, "dead"), (tie_off, "tie"), (seated, "call clean mark still help"),
    (refuse, "nope"), (vial, "vial"), (ward, "early"), (going_home, "porch react chase catch hug"),
):
    for k_ in names.split():
        SCENE[k_] = f_


def build(n):
    """New explanatory shots live in xscenes, which builds on this file."""
    import xscenes

    if n in xscenes.NEW:
        go = xscenes.NEW[n](n)
        return go if n in xscenes.SCANS else Natural(go)
    return Natural(SCENE[n](n))
