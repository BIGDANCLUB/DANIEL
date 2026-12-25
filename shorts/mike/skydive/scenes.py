"""Pictures for SKY-003. Each scene function returns animate(t, u, name)."""

from script import *
from sky import *
from wear import tuck_boots
from natural import Natural
from scale import height, height_z

TAN = "c98a63"


def jumper():
    """The weekend jumper: yellow suit, blue helmet."""
    r = cast("npc_a")
    dye(r, ["Outerwear", "Slacks"], "e0a81c")
    dye(r, ["Complexion"], TAN, 7)
    tuck_boots(r)
    g = Gear(r)
    goggles(r, helmet="2f6fb5")
    d = altimeter(r)
    return r, g, d


def hero():
    m = cast("mike")
    g = Gear(m, b=BLUE)
    d = altimeter(m)
    return m, g, d


def place(r, p, q):
    """Hips at p, body turned by q."""
    r.rotation_euler = q.to_euler()
    r.location = V(p) - q @ r.data.bones["Hips"].head_local


def hang(r, p, yaw, t=0, kick=0.0, swing=0.0, lean=0.0, together=0.0):
    """Suspended upright in the harness."""
    rig.pose(r, "rest")
    place(r, p, Q((0, 0, 1), rad(yaw)) @ Q((1, 0, 0), rad(lean)) @ Q((0, 1, 0), rad(swing)))
    rotate(r, "Spine", xyz(3 + 2 * sin(t * 2)))
    for s, i in sides:
        k = kick * sin(t * 11 + (pi if i > 0 else 0))
        w = mix(0.13, 0.03, together)
        point(r, s + "UpLeg", (i * w, -0.34 - 0.6 * k, -1))
        point(r, s + "Leg", (i * w * 0.7, 0.16 + 0.55 * max(0, -k) + 0.25 * kick, -1))
        absolute(r, s + "Foot", xyz(24 - 12 * k, 0, i * 8 * (1 - together)))
        hang_arm(r, s, i, 0.25, 0.5, 0.4, 20)


def arch(r, p, yaw, rise=40, t=0, k=1.0):
    """Falling face to earth. rise lifts the head; 0 is flat, 90 upright."""
    rig.pose(r, "rest")
    place(r, p, Q((0, 0, 1), rad(yaw)) @ Q((1, 0, 0), rad(90 - rise)))
    rotate(r, "Spine", xyz(-9 * k))
    rotate(r, "Spine2", xyz(-9 * k))
    for s, i in sides:
        f = 0.05 * sin(t * 17 + i)
        point(r, s + "UpLeg", (i * 0.28, 0.12, -1))
        point(r, s + "Leg", (i * 0.16, 0.8 + f, -0.8))
        absolute(r, s + "Foot", xyz(62, 0, i * 6))
        shrug(r, **{s: 0.4})
        point(r, s + "Arm", (i, 0.18 + f, 0.12))
        point(r, s + "ForeArm", (i * 0.35, 0.02 + f, 1))
        curl(r, s, 6)
    look(r, -min(38, (90 - rise) * 0.62))


def on_risers(r, g, t=0, jerk=0.0, high=0.27, fists=70):
    """Both hands close round the webbing above the shoulders."""
    q = g.chest.matrix_world.to_quaternion()
    for s, i in sides:
        p = g.world("shoulder" + s) + q @ V((i * 0.035, -0.01, high - jerk * 0.13 * (0.5 + 0.5 * sin(t * 13 + i))))
        contact(r, s, p, g.world("shoulder" + s) + q @ V((i * 0.6, -0.12, -0.2)), q @ V((-i * 0.55, 0.62, 0.28)), q @ V((-i * 0.65, -0.72, 0.0)), fists)


def wing(c, g, yaw, tilt=(0, 0)):
    """Hang a canopy from the harness."""
    c.root.location = g.risers()
    c.root.rotation_euler = (Q((0, 0, 1), rad(yaw)) @ Q((1, 0, 0), rad(tilt[0])) @ Q((0, 1, 0), rad(tilt[1]))).to_euler()


def grip(r, g, side, d, open_hand=0.0):
    """Hand on a chest handle, which follows it by d in body space."""
    i = 1 if side == "Left" else -1
    h = g.silver if side == "Left" else g.red
    h.location = g.at["handle" + side] + V(d)
    q = g.chest.matrix_world.to_quaternion()
    p = g.chest.matrix_world @ h.location
    contact(r, side, p + q @ V((0, -0.006, 0)), g.chest.matrix_world @ V((i * 0.62, -0.12, g.top - 0.42)),
            q @ V((-i * 0.75, 0.12, -0.55)), q @ V((-i * 0.2, 1, 0)), 66 * (1 - open_hand))
    if V(d).length > 0.01:
        n = q @ V((-i * 0.2, 1, 0))
        palm = joint(r, side + "HandMiddle1").lerp(joint(r, side + "Hand"), 0.18) + n.normalized() * 0.04
        h.location = g.chest.matrix_world.inverted() @ palm - V((0, 0, 0.012))


# ---------------------------------------------------------------- the ordinary jumper


def tangled(n):
    """Under the bow-tie: yanking, spinning, kicking."""
    world(900 if n in ("spin", "whirl") else 1300)
    suns()
    r, g, d = jumper()
    lids = squint(r)
    c = Canopy()
    puff = clouds(6, 4)

    def go(t, u, n):
        fast = n in ("spin", "whirl")
        s = t - SHOTS[n][0]
        yaw = {"yank": -18 + 26 * u, "tug": 24 - 38 * u}.get(n, 330 * s * (0.8 + 0.5 * u))
        sway = 24 if fast else 9
        p = V((0.35 * sin(rad(yaw)) * fast, -0.35 * cos(rad(yaw)) * fast, 0.03 * sin(t * 15)))
        hang(r, p, yaw, t, 0.9 if n in ("yank", "tug") else 0.5, sway * (1 if fast else sin(t * 6)), -6)
        look(r, -30 if not fast else -8, 0, 10 * sin(t * 7))
        lids.value = -0.7
        d.set(3400 - 300 * s)
        update()
        on_risers(r, g, t, 1.0 if not fast else 0.3)
        wing(c, g, yaw, (6 * sin(t * 5), sway * 0.7))
        c.shape(t, 1, 0.82, 0.07, (0.04, 0, 0.95 + 0.05 * sin(t * 13)), 1.3)
        puff(t, 22, (0, 0, 1), 26)
        if n == "yank":
            cam((0.5 - 0.3 * u, -4.1 + 0.5 * u, -0.95), (0, 0, 0.95), 24, -8 + 10 * u, 0.02)
        elif n == "tug":
            cam((-0.9 + 0.4 * u, -3.5, -0.5), (0, 0, 0.62), 25, 6 - 5 * u, 0.018)
        elif n == "spin":
            cam((0.3, -5.0 + 0.7 * u, -1.0), (0, 0, 1.25), 25, 14 - 30 * u, 0.03)
        else:
            cam((0.4, -6.4 + 0.5 * u, 2.4 - 2.2 * u), (0, 0, 1.5), 26, -16 + 34 * u, 0.03)

    return go


def meadow(blades=14000, spread=4.2, at=(0, 0)):
    """Mown grass with loose blades near the lens, tree line far off."""
    world(60, haze=0.4)
    suns((-0.6, -0.4, 0.7), 3.3, 1.2, 1.3, 0.2)
    box((0, 0, -0.5), (160, 160, 1), mat("4d7a24", 0.9, grain=3))
    rng = np.random.default_rng(6)
    for h, k in (("5f9a2c", 0), ("80b53a", 1), ("3f7420", 2)):
        m = blades // 3
        xy = rng.uniform(-spread, spread, (m, 2)) + np.array(at)
        a = rng.uniform(0, 2 * pi, m)
        L = rng.uniform(0.035, 0.1, m)
        w = 0.0042
        dx, dy = np.cos(a) * w, np.sin(a) * w
        lx, ly = rng.normal(0, 0.025, m), rng.normal(0, 0.025, m)
        v = np.stack([
            np.c_[xy[:, 0] - dx, xy[:, 1] - dy, np.zeros(m)],
            np.c_[xy[:, 0] + dx, xy[:, 1] + dy, np.zeros(m)],
            np.c_[xy[:, 0] + lx, xy[:, 1] + ly, L],
        ], 1).reshape(-1, 3)
        mesh((0, 0, 0), v.tolist(), [(3 * j, 3 * j + 1, 3 * j + 2) for j in range(m)], mat(h, 0.7, light=0.05))
    r = random.Random(8)
    for j in range(90):
        a = 2 * pi * j / 90
        s = r.uniform(3.5, 7)
        ball((62 * cos(a), 62 * sin(a), s * 0.32), (s * 1.5, s * 1.5, s), mat(r.choice(["2c5a24", "3a6a2a", "254d22"]), 0.9))


def spill(p, a=ORANGE, b=WHITE, width=2.2, length=3.4, seed=2.0):
    """Cloth lying where it fell."""
    c = Streamer(a, b, 60, 34)
    v = np.zeros((60, 34, 3), "f")
    u, w = np.mgrid[0:1:60j, -1:1:34j].astype("f")
    v[..., 0] = p[0] + w * width / 2 + 0.2 * np.sin(5 * u + seed)
    v[..., 1] = p[1] + u * length
    v[..., 2] = 0.07 + 0.11 * np.abs(np.sin(6 * w + 4 * u + seed) * np.sin(5 * u - 3 * w + seed)) + 0.09 * np.sin(11 * w + seed) ** 2 * np.sin(8 * u) ** 2
    c.o.data.vertices.foreach_set("co", v.ravel())
    c.o.data.update()
    return c


def flop(n):
    meadow()
    r, g, d = jumper()
    lids = squint(r)
    g.pack.hide_render = True
    for o in g.pack.children_recursive:
        o.hide_render = True
    c = spill((0.4, 0.3))
    a0 = SHOTS[n][0]

    def falling():
        body(r, (0, 0, 0), 24, 0.42, 34, width=0.18, stagger=0.16, back=0.16)
        look(r, 20)
        for s, i in sides:
            hang_arm(r, s, i, 0.5, 0.5, 0.5)

    def down():
        lying(r, (0.25, -0.85), 14, 0.15, 7, 0.24, 0.12)
        look(r, 6, 6, 32)
        for s, i in sides:
            point(r, s + "Arm", (i * 1, 0.06, -0.1 if i > 0 else -0.8))
            point(r, s + "ForeArm", (i * 0.5, 0.0, 0.85 if i > 0 else -1))
            curl(r, s, 30)

    def go(t, u, n):
        k = smooth(t, a0, a0 + 0.3)
        mixpose(r, falling, down, k**1.4)
        if k == 1:
            r.location.z += 0.045 * sin(pi * smooth(t, a0 + 0.3, a0 + 0.5))
        lids.value = -0.4 + 2.1 * smooth(t, a0 + 0.3, a0 + 0.55)
        d.set(0)
        jolt = 0.06 * math.exp(-7 * max(0, t - a0 - 0.26)) * (t > a0 + 0.26)
        cam((1.25 - 0.15 * u, -2.0 + 0.1 * u, 1.75 - 0.2 * u), (0.03, 0.15, 0.32), 30, 7 - 5 * u, 0.004 + jolt)

    return go


def drop_line(n):
    """Flat side view against a height scale drawn by overlay.py. 18 m of sky fill the frame."""
    world(1100, spin=0.6)
    suns()
    r, g, d = jumper() if n == "fall" else hero()
    c = Canopy(*((ORANGE, WHITE) if n == "fall" else (BLUE, WHITE)))
    puff = clouds(5, 9, 7, (4, 12))

    def go(t, u, n):
        ft = height(t, n)
        z = height_z(ft)
        yaw = 40 + (150 * (t - SHOTS[n][0]) if n == "fall" else 14 * sin(t * 2))
        hang(r, (0.95, 0, z), yaw, t, 0.7 if n == "fall" else 0.12, 8 * sin(t * 4))
        look(r, -14 if n == "fall" else 12, 0, 0 if n == "fall" else 20)
        update()
        if n == "fall":
            on_risers(r, g, t, 0.8)
        else:
            contact(r, "Left", g.chest.matrix_world @ V((0.02, -0.42, g.top - 0.02)), g.chest.matrix_world @ V((0.6, -0.1, g.top - 0.4)),
                    g.chest.matrix_world.to_quaternion() @ V((-1, -0.1, 0.25)), g.chest.matrix_world.to_quaternion() @ V((0, 0.4, -1)), 40)
        wing(c, g, yaw, (0, 8 * sin(t * 3)))
        c.shape(t, 1, 0.8, 0.06, (0.03, 0, 0.95), 0.4)
        puff(t, 9, (0, 0, 0), 26)
        cam((0, -15.5, 0), (0, 0, 0), 41, 0, 0.002)

    return go


def octopus(n):
    """The one creature with enough hands."""
    world(1300, spin=1.0)
    suns(k=3.0)
    c = Canopy(ORANGE, WHITE, 4.0, 1.8, 2.5)
    c.root.location = (0, 0.25, 1.55)
    skin = mat("d8578a", 0.32)
    pale = mat("f4a9c0", 0.35)
    dark = mat("161a22", 0.15)
    white = mat("fbfaf5", 0.25)
    b = obj()
    ball((0, 0, 0.42), (0.86, 0.8, 0.98), skin, b)
    ball((0, -0.02, 0.0), (0.72, 0.68, 0.5), skin, b)
    for i in (-1, 1):
        ball((i * 0.17, -0.33, 0.3), (0.24, 0.16, 0.28), white, b)
        ball((i * 0.155, -0.4, 0.29), (0.13, 0.06, 0.17), dark, b)
        ball((i * 0.135, -0.43, 0.335), (0.042, 0.02, 0.048), mat("ffffff", 0.2, light=2), b)
        ball((i * 0.29, -0.3, 0.12), (0.12, 0.05, 0.07), pale, b)
    pipe([(-0.1, -0.355, 0.075), (0, -0.375, 0.035), (0.1, -0.355, 0.075)], 0.013, dark, b)
    # Sailor's cap.
    cap = obj(None, (0.05, 0.02, 0.9), b)
    cap.rotation_euler = (-0.12, 0.2, 0)
    cyl((0, 0, 0), 0.27, 0.1, mat("1d3f7a", 0.5), cap)
    q = ball((0, 0, 0.1), (0.74, 0.7, 0.2), white, cap)
    b_ = cyl((0, -0.22, -0.045), 0.17, 0.022, dark, cap)
    anchor = label("⚓", (0, -0.275, 0.0), 0.09, mat("f0c64c", 0.3, 0.5), cap)
    anchor.data.body = "CAPT."
    anchor.data.size = 0.075
    arms = []
    for k in range(8):
        o = pipe([(0, 0, 0)] * 7, 0.1, skin, b)
        o.data.bevel_resolution = 5
        o.data.resolution_u = 8
        sp = o.data.splines[0].bezier_points
        for j, p in enumerate(sp):
            p.radius = mix(1.05, 0.2, j / 6)
        arms.append(sp)
    card = obj(None, (0, 0, 0), b)
    box((0, 0, 0), (0.42, 0.014, 0.27), mat("fdf7e4", 0.4), 0.004, card)
    box((0, -0.008, 0.095), (0.42, 0.006, 0.08), mat("1d5fa8", 0.4), 0.002, card)
    label("SAILING LICENSE", (0, -0.0125, 0.094), 0.041, mat("ffffff", 0.4, light=0.6), card)
    ball((-0.125, -0.01, -0.035), (0.1, 0.012, 0.13), skin, card)
    for k in range(3):
        box((0.06, -0.009, 0.015 - 0.045 * k), (0.19, 0.004, 0.012), mat("8a8f97", 0.5), 0, card)
    rope = [pipe([(0, 0, 0)] * 6, 0.011, mat("efe6cf", 0.7)) for _ in range(6)]
    puff = clouds(5, 12)

    def go(t, u, n):
        b.location = (0.04 * sin(t * 1.7), 0, 0.05 * sin(t * 2.6))
        b.rotation_euler = (0, 0.05 * sin(t * 2.1), 0.1 * sin(t * 1.4))
        c.shape(t, 1 - 0.75 * smooth(u, 0.45, 0.95), 0.8, 0.05, (0.03, 0, 0.8) if u < 0.6 else None, 0.7)
        tips = []
        for k, sp in enumerate(arms):
            side = -1 if k % 2 else 1
            row = k // 2
            w = t * (5 + 0.7 * row) + k * 1.9
            root = V((side * (0.12 + 0.07 * row), -0.05 + 0.12 * (row - 1.5), -0.1))
            if k == 0:
                tip = V((0.63, -0.52, 0.18 + 0.03 * sin(t * 3)))
            elif row == 3 and side < 0:
                tip = V((-0.62, -0.3, -0.78 + 0.05 * sin(w)))
            else:
                # Busy hands among the lines.
                tip = V((side * (0.22 + 0.15 * row) + 0.09 * sin(w), -0.32 + 0.09 * cos(w * 1.3), 1.28 + 0.17 * row + 0.12 * sin(w * 1.1)))
            out = V((side * (0.72 + 0.08 * row), -0.28, 0.02 if tip.z > 0.5 else -0.38))
            for j, p in enumerate(sp):
                v = j / 6
                q = (1 - v) ** 2 * root + 2 * v * (1 - v) * out * 1.25 + v * v * tip
                q = q + V((0.035 * sin(w + 4 * v), 0, 0.03 * cos(w + 5 * v))) * sin(pi * v)
                p.co = q
                p.handle_left_type = p.handle_right_type = "AUTO"
            tips.append(tip)
        card.location = tips[0] + V((0.02, -0.06, 0.13))
        card.rotation_euler = (0.1, 0.06 * sin(t * 3), -0.18)
        for k, o in enumerate(rope):
            a = b.location + tips[k + 1] if tips[k + 1].z > 0.5 else b.location + tips[3]
            z = c.root.location + V((0.7 * (k - 2.5) / 2.5, 0, 1.7))
            for j, p in enumerate(o.data.splines[0].bezier_points):
                v = j / 5
                p.co = a.lerp(z, v) + V((0.12 * sin(6 * v + k + 2 * t), 0.07 * cos(5 * v + k), 0)) * sin(pi * v)
        puff(t, 7, (0, 2, 0), 26)
        cam((0.22 - 0.3 * u, -4.5 + 0.3 * u, 0.75), (0.02, 0, 0.98), 31, 0, 0.0015)

    return go


def doorway(n):
    """A small jump plane. He leans out and goes."""
    world(1500, spin=0.3)
    suns((-0.4, -0.75, 0.6), 3.2)
    paint, trim = mat("eef0f0", 0.28), mat("1f5fae", 0.3)
    dark = mat("222a31", 0.7)
    a = obj()
    for x, w in ((-2.55, 4.0), (2.75, 4.4)):
        box((x, 0.05, 0.85), (w, 0.1, 1.95), paint, 0.03, a)
        box((x, -0.005, 0.62), (w, 0.02, 0.2), trim, 0.004, a)
        box((x, -0.005, 0.45), (w, 0.02, 0.05), mat(ORANGE, 0.3), 0.004, a)
    box((0.05, 0.05, 1.88), (9.2, 0.1, 0.3), paint, 0.03, a)
    box((0, 0.07, -0.22), (9.2, 0.14, 0.24), paint, 0.05, a)
    box((0, 0.45, 2.12), (9.2, 1.0, 0.24), paint, 0.1, a)
    for x in (-1.45, 1.45, 2.4):
        box((x, -0.002, 1.24), (0.46, 0.03, 0.36), mat("12222e", 0.12, 0.3), 0.012, a)
        box((x, 0.004, 1.24), (0.54, 0.02, 0.44), steel("c4ccd0"), 0.01, a)
    for s_ in (-0.57, 0.57):
        box((s_, -0.01, 0.86), (0.07, 0.06, 1.98), steel("aab4b9"), 0.01, a)
        for k in range(8):
            q = cyl((s_, -0.045, 0.05 + 0.23 * k), 0.012, 0.012, steel("7f8a90"), a)
            q.rotation_euler.x = pi / 2
    box((0, -0.08, -0.14), (1.25, 0.3, 0.05), steel("9ca6ab"), 0.01, a)
    # Cabin.
    box((0, 1.6, 0.85), (3.4, 0.08, 2.2), mat("5e6b72", 0.7), 0, a)
    box((0, 0.9, -0.13), (3.4, 1.6, 0.06), dark, 0, a)
    box((0, 0.9, 1.9), (3.4, 1.6, 0.06), mat("77848b", 0.7), 0, a)
    box((0, 1.42, 0.22), (3.0, 0.34, 0.1), mat("a13c2e", 0.6), 0.03, a)
    for x in (-0.8, 0.0, 0.8):
        box((x, 1.55, 1.2), (0.42, 0.03, 0.3), led("cfe8ff", 1.4), 0.01, a)
    lamp((0, 0.7, 1.8), 26, "ffd9a0", 0.5, (0, 0.5, 0.6), a)
    # High wing and strut above the door.
    box((0.3, -1.6, 2.5), (1.7, 5.4, 0.16), paint, 0.07, a)
    rod((0.75, 0, 0.1), (0.75, -2.6, 2.42), 0.045, paint, a)
    r, g, d = jumper()
    lids = squint(r)
    puff = clouds(6, 15, 9, (5, 14))
    go_at = when(4, "steps") - 0.05

    def stand(t):
        body(r, (0, 0.12, -0.1), 0, 0.05, 12 + 6 * smooth(t, go_at - 0.4, go_at), width=0.15, stagger=0.1)
        look(r, 12, 0, 10 * sin(t * 2))
        update()
        for s, i in sides:
            contact(r, s, (i * 0.56, -0.06, 1.12), (i * 0.7, 0.35, 0.9), (i * 0.3, -0.75, 0.55), (i, 0.35, 0), 40)

    def go(t, u, n):
        f = max(0, t - go_at)
        a.location.z = 0.03 * sin(t * 3)
        k = smooth(f, 0, 0.35)
        if k < 1:
            mixpose(r, lambda: stand(t), lambda: arch(r, (0, -0.55, 0.75), 0, 62, t, 0.6), k)
        else:
            arch(r, (0, -0.55, 0.75), 0, mix(62, 30, smooth(f, 0.35, 0.95)), t, 0.8)
        r.location += V((0.1 * f, -1.7 * f * k, -1.9 * f * f))
        lids.value = 0
        d.set(10000)
        puff(t, 1.5, (4 - 5 * t % 9, 3, 0), 22)
        cam((0.95 - 0.2 * u, -4.2, 1.15 - 0.25 * u), (0.0, -0.4, 0.85 - 0.5 * smooth(f, 0.1, 0.9)), 27, -4 + 3 * u, 0.012)

    return go


def ripcord(n):
    """He reaches back for the main handle."""
    world(1500, spin=0.2)
    suns()
    r, g, d = jumper()
    lids = squint(r)
    puff = clouds(8, 7)

    def go(t, u, n):
        arch(r, (0, 0, 0), 24, 52, t)
        lids.value = -0.1
        d.set(4200)
        update()
        k = smooth(u, 0.25, 0.9)
        base = g.at["handleRight"]
        h = g.pack.location + V((-0.17, 0.0, -0.25))
        w = g.chest.matrix_world
        q = w.to_quaternion()
        p = w @ (h + V((-0.42, -0.02, 0.18)) * k)
        g.hackey.location = V((-0.15, 0.02, -0.25)) + V((-0.42, -0.02, 0.18)) * k
        contact(r, "Right", p, w @ V((-0.75, 0.32, g.top - 0.35)), q @ V((0.35, 0.3, -0.8)), q @ V((0.8, 0.1, 0.4)), 72)
        puff(t, 24, (0, 0, 0), 24)
        cam((-1.35, -2.0, -0.35), (-0.05, 0, 0.12), 30, 8 - 6 * u, 0.014)

    return go


def look_up(n):
    """Straight up the lines at what came out."""
    world(1300, spin=2.0)
    suns((-0.4, -0.6, 0.5), 3.0, 1.4, 1.2, 1.3)
    c = Canopy(*((ORANGE, WHITE) if n == "knot" else (BLUE, WHITE)))
    puff = clouds(6, 21, 7, (3, 9))

    def go(t, u, n):
        s = t - SHOTS[n][0]
        yaw = (60 * s if n == "knot" else 14 * sin(t * 1.5)) + 8
        grow = smooth(s, 0.0, 0.5) if n == "knot" else 1
        c.root.rotation_euler = (0.1 * sin(t * 4), 0.12 * sin(t * 3), rad(yaw))
        c.shape(t, 0.25 + 0.75 * smooth(s, 0.15, 0.75) if n == "knot" else 1, 0.1 + 0.72 * grow, 0.08, (0.05, 0, 1.05), 0.2)
        puff(t, 12, (0, 1, 6), 22)
        cam((0.5 - 0.2 * u, -1.75, -0.55), (0.0, 0.1, 2.2), 24, 10 - 16 * u, 0.02 if n == "knot" else 0.008)

    return go


def wrist(n):
    """Insert of the dial. The lens sits on the dial's own axis."""
    world(1200 if n == "check" else 700, spin=1.2)
    suns(k=2.6, fill=1.6)
    r, g, d = jumper() if n == "dial" else hero()
    puff = clouds(6, 31, 5, (3, 8))

    def go(t, u, n):
        hang(r, (0, 0, 0), 0, t, 0.1, 3 * sin(t * 5))
        look(r, 24, 0, 16)
        ft = mix(3150, 1250, u) if n == "dial" else mix(3600, 3380, u)
        d.set(ft)
        update()
        w = g.chest.matrix_world
        jit = 0.02 * sin(t * 17) if n == "dial" else 0.003 * sin(t * 5)
        contact(r, "Left", w @ V((-0.02 + jit, -0.4, g.top - 0.16 + jit)), w @ V((0.62, -0.12, g.top - 0.42)), V((-1, -0.1, 0.12)), V((0, 0.35, -1)), 62)
        hang_arm(r, "Right", -1, 0.3, 0.5, 0.4, 30)
        update()
        M = d.root.matrix_world
        n_ = (M.to_quaternion() @ V((0, 0, 1))).normalized()
        o = M.translation
        puff(t, 22, (0, 1, 0), 18)
        eye = o + n_ * (0.36 - 0.05 * u) + V((0.0, -0.03, 0.02))
        cam(eye, o + V((0, 0, 0.0)), 35, 0, 0.0035 if n == "dial" else 0.0008)

    return go


def into_the_mess(n):
    """The spare fired up through a canopy that is still attached."""
    world(800, spin=1.6)
    suns()
    r, g, d = jumper()
    lids = squint(r)
    c = Canopy()
    s2 = Streamer(WHITE, "dfe6ea")
    s3 = Streamer(ORANGE, WHITE)
    puff = clouds(7, 17)

    def go(t, u, n):
        s = t - SHOTS[n][0]
        spinning = 70 * t
        puff(t, 22, (0, 0, 1), 26)
        yaw = 12 + 10 * sin(t * 3) if n == "spare" else spinning
        hang(r, (0, 0, 0), yaw, t, 0.5, 9 * sin(t * 5), -4)
        look(r, 16 if n == "spare" and u < 0.5 else -26, 0, 12 if u < 0.5 else 0)
        lids.value = -0.7
        d.set(1100)
        update()
        top = g.risers()
        q = Q((0, 0, 1), rad(yaw))
        if n == "spare":
            pull = when(5, "fires") - 0.02
            k = smooth(t, pull - 0.12, pull + 0.18)
            grip(r, g, "Left", V((0.26, -0.2, -0.16)) * k)
            i = -1
            p = g.world("shoulderRight") + V((-0.03, -0.01, 0.24))
            contact(r, "Right", p, g.world("shoulderRight") + q @ V((-0.6, -0.1, -0.2)), q @ V((0.55, 0.62, 0.28)), q @ V((0.65, -0.72, 0)), 70)
            wing(c, g, yaw, (5 * sin(t * 5), 5))
            c.shape(t, 1, 0.82, 0.07, (0.04, 0, 0.95), 1.3)
            fly_ = smooth(t, pull + 0.05, pull + 0.75)
            s2.o.hide_render = fly_ <= 0
            s3.o.hide_render = True
            s2.shape(top + q @ V((0.1, 0.16, -0.1)), top + q @ V((0.35, 0.1, 3.9)), t, 0.75, 0.9, 1.0 + 2 * t, 0.12, 0.16, max(0.02, fly_))
            v = smooth(t, pull, pull + 0.5)
            cam((0.6 - 0.3 * u, -2.6 - 2.0 * v, -0.1 - 0.7 * v), (0.02, 0, 0.3 + 1.0 * v), 29 - 3 * v, -4 + 6 * u, 0.018)
        else:
            on_risers(r, g, t, 0.7)
            c.root.location = (0, 0, -90)
            tight = 0.34 - 0.2 * smooth(u, 0, 0.9)
            for o, ph in ((s2, 0.0), (s3, pi)):
                o.o.hide_render = False
                o.shape(top + V((0, 0, 0.75)), top + V((0.15 * sin(t * 4), 0, 4.3)), t, 0.95, 2.3 + 0.7 * u, ph + rad(spinning), tight, 0.1)
            for k, sp in enumerate(tie):
                x = (k % 4 - 1.5) / 1.5
                a = top + q @ V((0.13 * (1 if k > 3 else -1), 0, 0.0))
                b = top + V((0.12 * cos(k + rad(spinning)), 0.12 * sin(k + rad(spinning)), 0.85))
                for j, p in enumerate(sp):
                    p.co = (*a.lerp(b, j / 3), 1)
            cam((0.55 - 0.4 * u, -5.1 + 0.5 * u, -1.1), (0, 0, 1.55), 25, -10 + 22 * u, 0.022)

    curve = bpy.data.curves.new("tie", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.006
    curve.materials.append(mat("e9e6dc", 0.6))
    tie = []
    if n == "wrap":
        obj(curve)
        for _ in range(8):
            sp = curve.splines.new("POLY")
            sp.points.add(3)
            tie.append(sp.points)
    return go


def left_field(n):
    """Only his altimeter, in the grass."""
    meadow(12000, 1.5)
    d = altimeter(None, scale=2.4)
    d.root.location = (0, 0, 0.085)
    d.root.rotation_euler = (0.42, 0.1, 0.35)
    d.set(0)
    band = pipe([(0.0, 0.1, 0.05), (0.05, 0.22, 0.04), (0.02, 0.36, 0.03), (-0.05, 0.47, 0.035)], 0.02, mat("1b2026", 0.6))
    band.scale = (1, 1, 0.5)
    band2 = pipe([(0.0, -0.1, 0.05), (-0.05, -0.2, 0.04), (0.03, -0.32, 0.03)], 0.02, mat("1b2026", 0.6))
    c = spill((0.2, 1.1), width=2.6, length=2.6)

    def go(t, u, n):
        d.root.rotation_euler.z = 0.2
        cam((0.2 - 0.1 * u, -1.15 + 0.06 * u, 0.62), (0, 0.12, 0.1), 34, 0, 0.0008, 5)

    return go


# ---------------------------------------------------------------- Mike


def cutaway(n):
    """Hero, decision, right handle, clean fall, left handle."""
    world(1300, spin=0.9)
    suns((-0.55, -0.7, 0.6), 3.4)
    m, g, d = hero()
    c = Canopy(BLUE, WHITE)
    puff = clouds(8, 23)
    pull = when(8, "throws") + 0.1

    def go(t, u, n):
        s = t - SHOTS[n][0]
        d.set(2900)
        q0 = Q((0, 0, 1), rad(8))
        attached = n in ("hero", "throw")
        c.root.hide_render = False
        if n == "hero":
            v = smooth(t, when(6, "mike") - 0.35, when(6, "mike") + 0.25)
            yaw = 20 - 10 * v
            hang(m, (0, 0, 0.02 * sin(t * 7)), yaw, t, 0.08, 4 * sin(t * 2.4))
            look(m, -28 + 28 * v, 4 * (1 - v), -14 + 8 * v)
            face(m, t, look=-3 + 3 * v, down=-8 + 8 * v, Focus=0.9 - 0.3 * v, OpenMouth=0.02, Smile=0.18 * v)
            update()
            on_risers(m, g, 0, 0, 0.25)
            wing(c, g, yaw, (3 * sin(t * 3), 4))
            c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
            cam((0.6 - 0.25 * u, -3.4 + 1.1 * v, -0.35 + 0.35 * v), (0.0, 0, 0.75 - 0.3 * v), 25 + 5 * v, -6 + 6 * u, 0.008)
        elif n == "throw":
            k = smooth(t, pull - 0.1, pull + 0.22)
            reach_ = smooth(t, when(8, "does") - 0.2, when(8, "feels"))
            hang(m, (0, 0, 0), 6, t, 0.06, 3 * sin(t * 2.4), 6 * reach_)
            rotate(m, "Spine2", xyz(-6 * reach_))
            look(m, 30 * reach_ * (1 - 0.6 * k), 0, -14 * reach_ * (1 - k))
            face(m, t, look=-5 * reach_, down=10 * reach_, Focus=0.95, OpenMouth=0.04 + 0.14 * k)
            update()
            d_ = V((-0.24, -0.2, -0.1)) * k
            grip(m, g, "Right", d_)
            if reach_ < 1:
                hand0 = joint(m, "RightHand")
            # Left hand waits on the reserve handle.
            grip(m, g, "Left", (0, 0, 0))
            f = max(0, t - pull - 0.12)
            wing(c, g, 6, (3 * sin(t * 3), 4))
            c.root.location += V((0.5 * f, 0.4 * f, 9 * f * f + 3 * f))
            c.shape(t, 1, 0.82, 0.06, (0.04, 0, 0.95), 1.3)
            cam((0.42 - 0.3 * u, -2.0 + 0.1 * u, 0.4), (-0.03, 0, 0.42), 31, 3 - 4 * u, 0.006 + 0.02 * k * math.exp(-5 * f))
        elif n == "loose":
            f = s + 0.12
            arch(m, (0.0, 0, 1.6 - 3.0 * smooth(u, 0.0, 1.0)), 24, mix(80, 46, smooth(u, 0, 0.8)), t)
            face(m, t, Focus=0.8)
            update()
            grip(m, g, "Right", V((-0.3, -0.2, -0.02)))
            c.root.location = V((0.25 + 0.2 * f, 0.1, 2.05 + 0.6 * f + 0.5 * f * f))
            c.root.rotation_euler = (0.3 * sin(2 * f), 0.25 * f, rad(24 + 60 * f))
            c.shape(t, 1, 0.82 - 0.1 * u, 0.12, (0.04, 0, 0.95), 1.3)
            cam((0.7, -8.8, -0.5), (0.1, 0, 1.95 - 0.8 * u), 29, -4 + 5 * u, 0.012)
        elif n == "clear":
            arch(m, (0, 0, 0), 18 - 12 * u, 44, t)
            face(m, t, Focus=0.75, OpenMouth=0.04)
            for o in g.red.children_recursive:
                o.hide_render = True
            c.root.location = (1.2, 7, 6.5 + 3 * u)
            c.root.rotation_euler = (0.4, 0.5, 1 + t)
            c.shape(t, 1, 0.7, 0.12, (0.04, 0, 0.95), 1.3)
            cam((0.5 - 0.3 * u, -3.0, -0.7), (0, 0, 0.18), 29, -8 + 8 * u, 0.014)
        else:
            p = SHOTS[n][0] + 0.55
            k = smooth(t, p, p + 0.3)
            arch(m, (0, 0, 0), -10, 62, t, 0.8)
            face(m, t, down=6 * (1 - k), Focus=0.95, OpenMouth=0.1)
            look(m, 2 - 14 * k, 0, 10 * (1 - k))
            for o in g.red.children_recursive:
                o.hide_render = True
            c.root.location = (0, 0, -90)
            update()
            grip(m, g, "Left", V((0.22, -0.22, -0.06)) * k)
            hang_arm(m, "Right", -1, -0.1, 0.9, 0.2, 12)
            cam((0.45 - 0.2 * u, -1.95, 0.05), (0.03, 0, 0.36), 31, 4 - 5 * u, 0.014)
        puff(t, 7 if attached and n != "throw" else 20, (0, 0, 0), 24)

    return go


def reserve(n):
    """A clean white wing: opening, cruising, coming in."""
    world({"open": 900, "once": 700}.get(n, 320), spin=2.4, haze=0.8)
    suns((-0.5, -0.7, 0.65), 3.3)
    m, g, d = hero()
    for o in g.red.children_recursive + g.silver.children_recursive:
        o.hide_render = True
    c = Canopy(WHITE, RED, 4.9, 2.1, 3.3)
    puff = clouds(6, 29)

    def go(t, u, n):
        s = t - SHOTS[n][0]
        if n == "open":
            k = smooth(s, 0.05, 0.75)
            jerk = 0.35 * math.exp(-3 * s) * sin(9 * s)
            mixpose(m, lambda: arch(m, (0, 0, -1.2), 10, 60, t), lambda: hang(m, (0, 0, -1.2 + 0.9 * k + jerk * 0.4), 10, t, 0.1, 5 * sin(4 * t) * (1 - 0.5 * k), 10 * (1 - k)), smooth(s, 0.05, 0.4))
            look(m, -30 * k)
            face(m, t, down=-8, Focus=0.5 * (1 - k), Relief=0.5 * k, OpenMouth=0.08, Smile=0.4 * smooth(u, 0.6, 1))
            update()
            if k > 0.4:
                on_risers(m, g, 0, 0, 0.27, 60)
            wing(c, g, 10, (0, 3 * sin(4 * t)))
            c.shape(t, 0.35 * (1 - k), 0.06 + 0.94 * k, 0.08 * (1 - 0.6 * k), None)
            cam((0.7 - 0.2 * u, -6.0 - 1.0 * k, -1.9), (0, 0, 1.0), 26, -5 + 5 * u, 0.02 * (1 - k) + 0.002)
            puff(t, mix(20, 4, k), (0, 0, 0), 24)
        elif n == "once":
            yaw = 28 + 10 * sin(t * 0.8)
            hang(m, (0.0, 0, -2.6), yaw, t, 0.05, 3 * sin(1.7 * t))
            look(m, 4, 0, -10)
            face(m, t, Relief=0.4, Smile=0.3)
            update()
            on_risers(m, g, 0, 0, 0.27, 60)
            wing(c, g, yaw, (0, 3 * sin(1.7 * t)))
            c.shape(t, 0, 1, 0.012)
            cam((1.0, -10.2, -2.6), (0, 0, 1.3), 26, 0, 0.0015)
            puff(t, 2, (0, 4, 0), 24)
        else:
            yaw = 14 + 16 * smooth(u, 0, 0.7)
            hang(m, (0, 0, 0), yaw, t, 0.0, -8 * sin(pi * u))
            look(m, 26, 0, -8)
            face(m, t, down=8, Focus=0.5, Smile=0.12)
            update()
            on_risers(m, g, 0, 0, 0.27, 60)
            wing(c, g, yaw, (0, -9 * sin(pi * u)))
            c.shape(t, 0, 1, 0.012, steer=0.1 * sin(pi * u))
            cam((0.8 - 0.5 * u, -4.8, 3.2), (0, 0, 0.7), 25, 7 * sin(pi * u), 0.004)
            puff(t, 3, (0, 4, 0), 26)

    return go


def bench(n):
    """A rigger's loft: folding the reserve, and the little computer beside it."""
    wall = mat("6f7f86", 0.8, grain=4)
    box((0, 1.7, 1.3), (6, 0.1, 3.4), wall)
    box((0, 0, -0.05), (6, 6, 0.1), mat("8c6a48", 0.45, grain=6))
    box((0, 0.1, 0.84), (2.2, 0.8, 0.07), mat("c79a62", 0.4, grain=9), 0.012)
    for x in (-0.95, 0.95):
        for y in (-0.2, 0.4):
            box((x, y, 0.4), (0.07, 0.07, 0.8), mat("8b6236", 0.5), 0.008)
    # Pegboard with spools and tools.
    box((0, 1.62, 1.75), (3.6, 0.04, 1.2), mat("d8b98a", 0.7), 0.01)
    for k in range(9):
        x = -1.4 + 0.35 * k
        q = cyl((x, 1.54, 2.05), 0.07, 0.12, mat([ORANGE, BLUE, RED, "e0b23a", "3f8f5a"][k % 5], 0.5))
        rod((x - 0.05, 1.56, 1.72), (x + 0.03, 1.56, 1.42), 0.014, steel("aab4b9"))
    lamp((-1.4, -1.6, 2.6), 190, "ffe2b6", 1.0, (0, 0, 0.9))
    lamp((1.6, -1.2, 2.2), 90, "a9d4ff", 0.9, (0, 0.1, 1.0))
    lamp((0, 1.2, 2.7), 60, "ffcf95", 0.8, (0, 0.2, 1.0))
    if n == "rigger":
        w, lids = companion()
        dye(w, ["Outerwear", "Lapel"], "2b5c86")
        cloth = nylon("f4f1ea", 0.05)
        folds = []
        for k in range(6):
            o = box((0, 0, 0), (0.62 - 0.03 * k, 0.42, 0.028), cloth if k % 2 == 0 else nylon("e6e3da", 0.04), 0.013)
            folds.append(o)
        box((-0.72, 0.05, 0.96), (0.33, 0.44, 0.17), mat("20262e", 0.6, grain=26), 0.05)
        box((-0.72, -0.18, 0.96), (0.2, 0.02, 0.1), mat(BLUE, 0.5), 0.01)
        tag = obj(None, (0.68, -0.12, 0.885))
        box((0, 0, 0), (0.3, 0.2, 0.006), mat("fdf7e4", 0.5), 0.002, tag)
        for k, s_ in enumerate(("RESERVE", "PACKED BY", "CERTIFIED RIGGER")):
            q = label(s_, (0, 0.058 - 0.05 * k, 0.005), 0.028 if k else 0.036, mat("b8281c" if k == 0 else "20262e", 0.5), tag)
            q.rotation_euler.x = 0
        tag.rotation_euler.z = 0.12

        def go(t, u, n):
            body(w, (0.0, 0.7, 0), 0, 0.02, 15, width=0.13)
            look(w, 24, 0, 4 * sin(t * 1.4))
            lids.value = 0.3
            press = 0.5 + 0.5 * sin(t * 5)
            for k, o in enumerate(folds):
                last = k == 5
                fold = smooth(u, 0.05, 0.6) if last else 1
                o.location = (0.0, 0.05 + 0.32 * (1 - fold), 0.893 + 0.026 * k + 0.12 * sin(pi * fold) * last)
                o.rotation_euler.x = -0.9 * (1 - fold)
            update()
            for s, i in sides:
                contact(w, s, (i * (0.15 + 0.03 * press), -0.02 + 0.2 * (1 - smooth(u, 0.05, 0.6)), 1.038 + 0.05 * (1 - smooth(u, 0.05, 0.6)) + 0.012 * press),
                        (i * 0.55, 0.75, 1.0), (-i * 0.25, -1, -0.08), (0, -0.05, -1), 6)
            cam((0.35 - 0.25 * u, -1.9, 1.62), (0.02, 0.35, 1.08), 34, 0, 0.0008)

        return go
    unit = obj(None, (0, 0, 1.0))
    box((0, 0, 0), (0.36, 0.09, 0.24), mat("2b3138", 0.35), 0.022, unit)
    box((0, -0.044, 0.02), (0.27, 0.012, 0.14), mat("0e1a14", 0.2), 0.006, unit)
    screen = label("ON", (0, -0.0525, 0.02), 0.095, led("7dffb0", 3.2), unit)
    button = cyl((0.0, -0.045, -0.085), 0.013, 0.012, mat(RED, 0.4, light=0.4), unit)
    button.rotation_euler.x = pi / 2
    # Cable to the cutter that sets the reserve free.
    pipe([(0.17, 0, -0.03), (0.36, -0.02, -0.02), (0.44, -0.04, 0.12), (0.33, -0.04, 0.24), (0.1, -0.02, 0.26)], 0.011, mat("15181d", 0.4), unit)
    q = cyl((0.0, -0.02, 0.26), 0.028, 0.2, chrome(), unit)
    q.rotation_euler.y = pi / 2
    loop = pipe([(-0.05, -0.02, 0.12), (-0.05, -0.025, 0.26), (-0.05, -0.02, 0.4), (-0.02, -0.02, 0.44), (0.01, -0.02, 0.4)], 0.006, mat("fdf7e4", 0.6), unit)

    def go(t, u, n):
        speed = when(10, "fire")
        screen.data.body = "ON" if t < when(10, "small") else "ARMED"
        screen.data.size = 0.095 if t < when(10, "small") else 0.062
        blinking = sin(t * 12) > -0.3 or t < when(10, "small")
        screen.hide_render = not blinking
        unit.rotation_euler.z = 0.32 - 0.3 * u
        cam((0.12 - 0.15 * u, -1.35 + 0.12 * u, 1.24), (0.02, 0, 1.08), 40, 0, 0.0008, 5)

    return go


def touchdown(n):
    """Feet together, knees together, and roll."""
    meadow(16000, 4.6)
    m, g, d = hero()
    for o in g.red.children_recursive + g.silver.children_recursive:
        o.hide_render = True
    c = Canopy(WHITE, RED, 4.9, 2.1, 3.3)
    a0 = SHOTS[n][0]
    hit = when(11, "knees")

    def drop(t):
        def f():
            z = max(0, 2.6 * (hit - t))
            hang(m, (0, 0, 1.0 + z), 40, t, 0, 0, 4, 1)
            look(m, 14)
            for s, i in sides:
                point(m, s + "UpLeg", (i * 0.02, -0.3, -1))
                point(m, s + "Leg", (i * 0.02, 0.3, -1))
        return f

    def crouch():
        body(m, (0, 0, 0), 40, 0.42, 26, width=0.075, back=0.12)
        look(m, 16)
        for s, i in sides:
            point(m, s + "Arm", (i * 0.4, -0.7, -0.5))
            point(m, s + "ForeArm", (-i * 0.2, -0.5, 0.9))
            curl(m, s, 55)

    def side_():
        # On the right side, knees still together.
        rig.pose(m, "rest")
        q = Q((0, 0, 1), rad(30)) @ Q((0, 1, 0), rad(-82)) @ Q((0, 0, 1), rad(10))
        place(m, (-0.42, 0.12, 0.24), q)
        rotate(m, "Spine", xyz(20))
        look(m, 22)
        for s, i in sides:
            point(m, s + "UpLeg", (i * 0.03, -0.75, -0.7))
            point(m, s + "Leg", (i * 0.03, 0.55, -0.85))
            point(m, s + "Arm", (i * 0.3, -0.8, -0.4))
            point(m, s + "ForeArm", (-i * 0.2, -0.5, 0.9))
            curl(m, s, 55)

    def kneel(t):
        def f():
            body(m, (-0.75, 0.28, 0), 34, 0.45, 8, width=0.15, stagger=0.0)
            h = m.data.bones["LeftFoot"].head_local.z
            q = Q((0, 0, 1), rad(34))
            hips = V((-0.75, 0.28, 0))
            ankle(m, "Left", hips + q @ V((0.16, -0.4, h)), 0, pole=(0.1, -1, 0.2))
            ankle(m, "Right", hips + q @ V((-0.13, 0.42, h + 0.07)), 58, pole=(-0.1, -1, -0.4))
            look(m, -4, 0, 4)
            for s, i in sides:
                hang_arm(m, s, i, 0.35 if i > 0 else 0.05, 0.34, 0.5, 30)
        return f

    def go(t, u, n):
        a, b, e = smooth(t, hit, hit + 0.24), smooth(t, hit + 0.2, hit + 0.62), smooth(t, hit + 0.8, SHOTS[n][1] - 0.35)
        if t < hit + 0.22:
            mixpose(m, drop(t), crouch, a)
        elif t < hit + 0.8:
            mixpose(m, crouch, side_, b)
        else:
            mixpose(m, side_, kneel(t), e)
        face(m, t, Focus=0.6 * (1 - e), Relief=0.6 * e, Smile=0.5 * e, OpenMouth=0.05)
        d.set(0)
        update()
        fall = smooth(t, hit, hit + 1.25)
        if t < hit + 0.1:
            on_risers(m, g, 0, 0, 0.27, 60)
        c.root.location = g.risers()
        c.root.rotation_euler = (rad(-104 * fall), 0, rad(40 * (1 - fall) - 12 * fall))
        c.shape(t, 0.3 * fall, 1 - 0.25 * fall, 0.03 + 0.07 * fall * (1 - 0.7 * smooth(t, hit + 1.2, hit + 1.6)))
        v = smooth(t, hit + 0.7, SHOTS[n][1])
        jolt = 0.03 * math.exp(-8 * max(0, t - hit)) * (t > hit)
        cam((0.7 - 0.6 * v, -4.3 + 0.9 * v, 1.0), (-0.12 - 0.5 * v, 0.1, 0.82 - 0.1 * v), 29, 0, 0.003 + jolt)

    return go


def going_home(n):
    import home

    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


SCENE = {}
for f, names in (
    (tangled, "yank spin tug whirl"), (flop, "flop"), (drop_line, "fall limit"), (octopus, "octo"), (doorway, "door"),
    (ripcord, "pull"), (look_up, "knot judge"), (wrist, "dial check"), (into_the_mess, "spare wrap"), (left_field, "glasses"),
    (cutaway, "hero throw loose clear second"), (reserve, "open once glide"), (bench, "rigger backup"), (touchdown, "land"),
    (going_home, "porch react chase catch hug"),
):
    for k in names.split():
        SCENE[k] = f
assert set(SCENE) == set(SHOTS), set(SCENE) ^ set(SHOTS)


def build(n):
    return Natural(SCENE[n](n))
