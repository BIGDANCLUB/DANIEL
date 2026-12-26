"""New explanatory pictures for the second cut of SNK-004: scans, cutaways and the drive."""

from scenes import *
from xray import *
from street import Car as Suv, in_seat

LIME = "86f000"


def needle(n):
    """Two fangs through a block of skin. Venom leaves the tips far below the surface."""
    box((0, 1.6, 1.0), (7, 0.1, 6), mat("162a3c", 0.9, light=0.25))
    lamp((-1.4, -2.2, 2.2), 120, "ffe6c4", 1.0, (0, 0, 0.6))
    lamp((1.7, -1.4, 1.6), 60, "a9dcff", 0.8, (0, 0, 0.6))
    for z0, z1, h in ((0.86, 0.95, "e2aa84"), (0.62, 0.86, "f0c46a"), (0.0, 0.62, "b8423c"), (-0.6, 0.0, "8f2c2c")):
        box((0, 0.35, (z0 + z1) / 2), (2.4, 0.7, z1 - z0), mat(h, 0.55, grain=14), 0.012)
    rng = random.Random(3)
    for k in range(26):  # fat cells and muscle strands on the cut face
        ball((rng.uniform(-0.9, 0.9), 0.005, rng.uniform(0.67, 0.82)), (0.09, 0.03, 0.07), mat("f7d88c", 0.4))
    for k in range(9):
        pipe([(-1.2, -0.004, 0.07 * k + 0.03), (0, -0.006, 0.07 * k + 0.045), (1.2, -0.004, 0.07 * k + 0.02)], 0.008, "cf5a50")
    for z in (0.3, 0.14):
        pipe([(-1.2, -0.01, z), (-0.3, -0.012, z + 0.03), (0.4, -0.012, z - 0.02), (1.2, -0.01, z + 0.02)], 0.024, "d8261e")
    jaw = obj(None, (0, -0.05, 0))
    ball((0, 0.22, 1.16), (0.86, 0.6, 0.34), mat("c98a5a", 0.5, grain=30), jaw)
    ball((0, 0.17, 1.09), (0.72, 0.52, 0.24), mat("e58c8c", 0.35), jaw)
    ivory = mat("f7efdc", 0.2, light=0.12)
    tips = []
    for i in (-1, 1):
        ball((i * 0.2, 0.0, 1.03), (0.15, 0.13, 0.16), mat("e07c80", 0.35), jaw)
        p = pipe([(i * 0.2, 0.0, 1.03), (i * 0.21, -0.02, 0.8), (i * 0.2, 0.0, 0.55), (i * 0.175, 0.03, 0.34)], 0.036, "f7efdc", jaw)
        for q, w in zip(p.data.splines[0].bezier_points, (1.2, 1, 0.62, 0.08)):
            q.radius = w
        p.data.bevel_resolution = 4
        p.data.materials[0] = ivory
        tips.append(V((i * 0.178, -0.03, 0.36)))
    ven = glow(LIME, 1.0)
    drops = [(ball((0, 0, 0), (1, 1, 1), ven), tips[k % 2], rng.uniform(-1, 1), rng.uniform(-0.9, 0.35), rng.random()) for k in range(70)]

    def go(t, u, n):
        k = smooth(u, 0.0, 0.24)
        jaw.location.z = 0.62 * (1 - k)
        g = smooth(u, 0.2, 1.0)
        for o, c, x, z, a in drops:
            r = g ** 0.6 * (0.1 + 0.32 * a)
            o.location = c + V((x * r, -0.03 - 0.03 * a, z * r))
            s = (0.02 + 0.045 * ((a * 7) % 1)) * smooth(g, a * 0.6, a * 0.6 + 0.2)
            o.scale = (s + 1e-5, 0.6 * s + 1e-5, s + 1e-5)
        cam((0.12 - 0.12 * u, -3.0 + 0.35 * u, 0.86), (0, 0, 0.66), 39, 3 - 3 * u, 0.002 + 0.012 * (u < 0.3))

    return go


def scan_man(hat=False):
    r, f = hiker(False)
    x = XRay(r)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.2))
    return r, x


def arm_scan(n):
    """inside: venom runs up the arm. choke: a belt stops the blood and the hand goes dark."""
    scan()
    r, x = scan_man()
    ven = Flow(LIME, 0.0095, 12, 0.026)
    if n == "choke":
        band = x.f.sleeve("Right", ("Arm", "ForeArm"), 0.46, 0.64, mat("7a4a26", 0.45, light=0.25), 0.014, bone="RightArm")
        blood = Flow("ff1408", 0.0115, 14, 0.03, vein="4a1a22", k=1.0, push=(0.0, -0.045, 0.012))
        dead = glow("d7ecf5", 0.45)
        x.tint(("RightHand", "RightForeArm"), dead)
        ven.fill.hide_render = True

    def go(t, u, n):
        body(r, (0, 0, 0), 14, 0.0, 0)
        look(r, 6, 0, -24)
        hang_arm(r, "Left", 1)
        contact(r, "Right", at(r, (-0.3, -0.5, 1.24)), at(r, (-0.62, -0.2, 0.98)), to(r, (0.12, -0.8, 0.55)), to(r, (0.1, -0.55, -0.8)), 16)
        update()
        P = limb_path(x)
        if n == "inside":
            x.beat(t, 96)
            ven.go(t, P, 0.1 + 0.8 * smooth(u, 0.0, 0.95), 0.55)
            c = joint(r, "RightForeArm")
            cam((-0.5 + 0.2 * u, -1.75 + 0.05 * u, 1.36), (-0.15, -0.1, 1.25), 46, -4 + 4 * u, 0.0015)
        else:
            x.beat(t, 110)
            ven.go(t, P, 0.3, 0.5)
            k = smooth(t, when(5, "blood") - 0.1, when(5, "get") + 0.1)
            blood.go(t, P[::-1], mix(1.0, 0.42, k), 0.8)
            d = smooth(t, when(5, "and his"), when(5, "die") + 0.15)
            a, b = np.array(col("d7ecf5")), np.array(col("3a1030"))
            set_glow(dead, tuple(a + (b - a) * d), 0.45 + 0.25 * d)
            cam((-0.66 + 0.1 * u, -1.62, 1.34), (-0.2, -0.12, 1.24), 47 + 5 * u, 0, 0.0015)

    return go


def spread(n):
    """Running: a hammering heart drives it everywhere."""
    scan()
    r, x = scan_man()
    V_ = [Flow(LIME, 0.0095, 10, 0.026) for _ in range(5)]

    def go(t, u, n):
        s = t - SHOTS[n][0]
        gait(r, s, (0, 0, 0), 24, 3.0, 0.62, True, 0.1, 9)
        r.location.x = r.location.y = 0
        look(r, -6, 0, 0)
        update()
        x.beat(t, 175, 0.32)
        P = limb_path(x)
        c = x.chest()
        V_[0].go(t, P, 1, 1.5)
        k = smooth(u, 0.12, 0.9)
        hip = joint(r, "Hips")
        ways = [[c, joint(r, "Neck"), joint(r, "Head") + V((0, 0, 0.12))], [c, joint(r, "LeftArm"), joint(r, "LeftForeArm"), joint(r, "LeftHand")]]
        ways += [[c, hip + V((0, 0, 0.1)), joint(r, s_ + "UpLeg"), joint(r, s_ + "Leg"), joint(r, s_ + "Foot")] for s_, _ in sides]
        for f, w in zip(V_[1:], ways):
            f.go(t, w, k, 1.4)
        cam((0.25 - 0.2 * u, -2.8 + 0.4 * u, 1.12), (0, 0, 0.94), 37, 4 - 8 * u, 0.006)

    return go


def slow(n):
    """Same scan, Mike sitting still: slow heart, venom barely past the wrist."""
    scan()
    m = cast("mike")
    x = XRay(m, h="5fe0b0", heart="ff5a48")
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.0))
    v = Flow(LIME, 0.0095, 12, 0.024)
    box((0, 0.14, 0.24), (0.7, 0.6, 0.46), glow("14506a", 0.9), 0.05)

    def go(t, u, n):
        sit(m, (0, 0.1, 0), 8, 0.47, 4)
        look(m, 0, 0, -6)
        update()
        for s, i in sides:
            k = knee(m, s).lerp(joint(m, s + "UpLeg"), 0.16) + V((0, 0, 0.115))
            contact(m, s, k, at(m, (i * 0.62, 0, 0.88)), to(m, (-i * 0.12, -1, -0.02)), (0, 0, -1), 10)
        update()
        x.beat(t, 58, 0.16)
        v.go(t, limb_path(x, "Left"), 0.16 + 0.1 * u, 0.12)
        cam((0.42 - 0.15 * u, -2.35 + 0.15 * u, 1.1), (0.03, 0, 0.86), 39, 0, 0.0008)

    return go


def tight(n):
    """Ring and watch slide off, one after the other."""
    studio()
    r, f = hiker(False)
    B = f.B

    def sliding(side, bones, parts, bone):
        a, b, ax = f.limb(*bones)
        c = a.lerp(b, 0.5) if bone != "RightForeArm" else a.lerp(b, -0.29)
        h = obj(None, c, f.mount(bone))
        update()
        for o in parts:
            w = o.matrix_world.copy()
            o.parent_type = "OBJECT"
            o.parent = h
            update()
            o.matrix_world = w
        return h, c, ax

    band = f.sleeve("Right", ("Hand", "HandMiddle1"), -0.42, -0.16, mat("20262e", 0.4), 0.014, bone="RightForeArm")
    p, d, ax = f.spot("Right", ("Hand", "HandMiddle1"), -0.29, 0)
    face_ = obj(None, p + d * 0.032, f.mount("RightForeArm"))
    face_.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    cyl((0, 0, 0), 0.028, 0.012, steel("d5dcde", 0.2), face_)
    cyl((0, 0, 0.007), 0.024, 0.002, mat("f4f1e6", 0.4, light=0.3), face_)
    ring = f.sleeve("Right", ("HandRing1", "HandRing2"), 0.35, 0.62, mat("f0c64c", 0.2, 0.9), 0.0028, n=22, rows=4, bone="RightHandRing1")
    R = sliding("Right", ("RightHandRing1", "RightHandRing2"), [ring], "RightHandRing1")
    L = sliding("Right", ("RightHand", "RightHandMiddle1"), [band, face_], "RightForeArm")

    def go(t, u, n):
        body(r, (0, 0, 0), 0, 0)
        update()
        contact(r, "Right", V((-0.12, -0.52, 1.25)), at(r, (-0.6, -0.3, 0.95)), (0.52, -0.62, 0.35), (0.15, -0.1, -1), 4)
        a, b = when(8, "rings"), when(8, "watches")
        for (h, c, x), k, far in ((R, smooth(t, a - 0.05, a + 0.42) ** 1.4, 0.2), (L, smooth(t, b - 0.05, b + 0.5) ** 1.4, 0.42)):
            h.location = c + x * far * k
            h.scale = (1 + 0.16 * smooth(k, 0, 0.35),) * 3
        update()
        h = joint(r, "RightHandMiddle1").lerp(joint(r, "RightHand"), 0.5)
        cam(h + V((0.06, -0.72 + 0.05 * u, 0.5)), h + V((0.0, 0.0, 0.0)), 47, 0, 0.0008)

    return go


def grabs(n):
    """Inside a vessel: Y-shaped antibodies lock onto venom and it goes grey."""
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.006, 0.01, 1)
    v, f = [], []
    N, M_ = 40, 30
    for j in range(M_):
        for k in range(N):
            a = 2 * pi * k / N
            q = 1.25 + 0.05 * sin(5 * a + j) + 0.05 * sin(j * 1.3)
            v.append((q * cos(a), -3.6 + 0.4 * j, 1.0 + q * sin(a)))
    for j in range(M_ - 1):
        for k in range(N):
            f.append((j * N + k, j * N + (k + 1) % N, (j + 1) * N + (k + 1) % N, (j + 1) * N + k))
    smooth_(mesh((0, 0, 0), v, f, mat("a3262a", 0.4, light=0.1)))
    lamp((0.4, -2.6, 1.9), 60, "ffd0c0", 0.7, (0, 0, 1.0))
    lamp((-0.6, 2.4, 1.2), 70, "ff8a70", 0.8, (0, 6, 1.0))
    rng = random.Random(6)
    red = mat("d8322c", 0.35)
    cells = []
    for k in range(26):
        o = obj()
        q = smooth_(ball((0, 0, 0), (0.36, 0.36, 0.11), red, o))
        a = rng.uniform(0, 2 * pi)
        d = rng.uniform(0.66, 1.05)
        cells.append((o, d * cos(a), 1.0 + d * sin(a), rng.random(), rng.uniform(0, 6)))
    blue = mat("8fdcff", 0.3, light=0.5)
    foes = []
    for k, (x, y, z) in enumerate(((0.0, 0.0, 1.02), (-0.42, 0.9, 1.42), (0.44, 0.7, 0.62), (0.36, 1.5, 1.5), (-0.46, 1.3, 0.66))):
        o = obj(None, (x, y, z))
        g = glow(LIME, 0.95)
        smooth_(ball((0, 0, 0), (0.24,) * 3, g, o))
        for i in range(16):  # knobs over the ball
            c = 1 - 2 * (i + 0.5) / 16
            s = math.sqrt(1 - c * c)
            d = V((s * cos(i * 2.4), s * sin(i * 2.4), c))
            rod(d * 0.1, d * 0.165, 0.014, g, o)
            ball(d * 0.17, (0.045,) * 3, g, o)
        ys = []
        for i in range(4):
            a = pi / 4 + i * pi / 2 + 0.3 * k
            w = obj(None, (0, 0, 0), o)
            w.rotation_euler = (0, -a, 0)
            y_ = obj(None, (0.2, 0, 0), w)
            rod((0.14, 0, 0), (0.33, 0, 0), 0.026, blue, y_)
            for j in (-1, 1):
                rod((0.14, 0, 0), (0.0, 0, j * 0.105), 0.024, blue, y_)
                ball((0.0, 0, j * 0.105), (0.062,) * 3, blue, y_)
            ball((0.14, 0, 0), (0.06,) * 3, blue, y_)
            ball((0.33, 0, 0), (0.06,) * 3, blue, y_)
            ys.append(y_)
        foes.append((o, g, ys, V((x, y, z)), k))
    A, B_ = np.array(col(LIME)), np.array(col("6a6f74"))

    def go(t, u, n):
        T = t - SHOTS[n][0]
        for o, x, z, a, s in cells:
            o.location = (x, -2.4 + ((a + T * 0.16) % 1.0) * 8, z)
            o.rotation_euler = (s + T * 0.9, s * 2 + T * 0.6, 0)
        for o, g, ys, p, k in foes:
            o.location = p + V((0.03 * sin(t * 2 + k), 0, 0.03 * cos(t * 1.7 + k)))
            o.rotation_euler = (0.2 * sin(t + k), 0.4 * T + k, 0.2)
            q = smooth(t, when(11, "it grabs") + 0.05 + 0.07 * k, when(11, "poison") + 0.05 + 0.07 * k)
            for i, y_ in enumerate(ys):
                y_.location = (0.2 + 1.0 * (1 - q), 0, 0.25 * (1 - q) * (1 if i % 2 else -1))
            e = smooth(t, when(11, "shuts") - 0.05 + 0.05 * k, when(11, "down") + 0.05 * k)
            set_glow(g, tuple(A + (B_ - A) * e), mix(0.95, 0.25, e))
        cam((0.12 - 0.12 * u, -2.35 + 0.45 * u, 1.05), (0, 1.0, 1.02), 27, -5 + 7 * u, 0.0015)

    return go


def fine(n):
    """He feels fine. The clock runs. Then it hits."""
    studio("1f4a66", "2a6482")
    r, f = hiker(False)
    lids = squint(r)
    red = flush(f)
    box((0, 0.14, 0.23), (0.62, 0.52, 0.46), mat("d9b57a", 0.6), 0.05)
    c = obj(None, (0, 1.6, 1.52))
    for rr, h, y in ((0.92, "20262e", 0.0), (0.84, "fbf7ea", -0.03)):
        o = cyl((0, y, 0), rr, 0.06, mat(h, 0.5, light=0.12 if y else 0), c)
        o.rotation_euler.x = pi / 2
    for k in range(12):
        a = k * pi / 6
        o = box((0.72 * sin(a), -0.075, 0.72 * cos(a)), (0.035, 0.02, 0.13 if k % 3 else 0.2), mat("20262e", 0.5), 0, c)
        o.rotation_euler.y = a
    hands = []
    for L, w, h in ((0.42, 0.06, "20262e"), (0.64, 0.04, "20262e")):
        o = obj(None, (0, -0.095, 0), c)
        box((0, 0, L / 2), (w, 0.02, L), mat(h, 0.4), 0.004, o)
        hands.append(o)
    ball((0, -0.1, 0), (0.09, 0.05, 0.09), mat("d8281e", 0.4), c)

    def go(t, u, n):
        a0, a1 = when(12, "it can") - 0.1, when(12, "hit") + 0.1
        spin = smooth(t, a0, a1)
        hrs = 4.17 + 7.0 * spin
        hands[0].rotation_euler.y = 2 * pi * hrs / 12
        hands[1].rotation_euler.y = 2 * pi * hrs
        k = smooth(t, when(12, "hit") - 0.12, when(12, "you") + 0.35)
        sit(r, (0, 0.1, 0), 0, 0.47, 4 + 20 * k)
        look(r, -4 + 26 * k, 7 * k * sin(t * 6), 8 * sin(t * 2.4) * (1 - k))
        lids.value = 0.1 + 0.95 * k
        face(r, t, Smile=0.7 * (1 - k), Pain=0.8 * k, OpenMouth=0.03 + 0.2 * k)
        red(0.15 + 0.7 * spin)
        swell(r, "Right", 0.15 + 0.95 * spin)
        update()
        for s, i in sides:
            q = knee(r, s).lerp(joint(r, s + "UpLeg"), 0.2) + V((0, 0, 0.105))
            if s == "Left" and k > 0:
                q = q.lerp(joint(r, "Head") + V((0.1, -0.13, 0.02)), k)
                contact(r, s, q, at(r, (0.55, -0.35, 0.85)), to(r, V((-0.1, -1, 0)).lerp(V((-0.35, 0.15, 0.9)), k)), V((0, 0, -1)).lerp(V((-0.6, 0.8, 0)), k), 14)
            else:
                contact(r, s, q, at(r, (i * 0.62, 0, 0.9)), to(r, (-i * 0.12, -1, -0.02)), (0, 0, -1), 10)
        cam((0.2 - 0.2 * u, -3.0 + 0.3 * u, 1.2), (0, 0.2, 1.1), 36, 5 * k * sin(t * 3), 0.0008 + 0.003 * k)

    return go


def wheel(n):
    """Behind the wheel, going under."""
    trail(dusk=0.55, turn=0.3, seed=9, plants=True)
    r, f = hiker(False)
    lids = squint(r)
    car = Suv("e9e4d6", see=0.04)
    lamp((0.38, -0.5, 1.72), 13, "ffe0b0", 0.3)
    lamp((0.4, -0.72, 1.13), 2.5, "9fd8ff", 0.25)
    lamp((2.6, -4.6, 2.9), 200, "ffd2a0", 1.2, (0, -1.2, 1.1))
    red = flush(f)
    dust = sprites(36, "c99a72", 5, 0.5, 0.5)

    def go(t, u, n):
        k = smooth(t, when(12, "pass") - 0.3, when(12, "out") + 0.12)
        q = smooth(u, 0.15, 0.5)
        red(0.8)
        in_seat(r, 0.4, 3 + 34 * k)
        look(r, 4 + 16 * q + 14 * k, 8 * q * sin(t * 4) + 10 * k, 10 * (1 - q) * sin(t * 3))
        lids.value = mix(0.2, 0.9 + 0.35 * sin(t * 7), q) + 0.7 * k
        face(r, t, Pain=0.6 * q * (1 - k), OpenMouth=0.06 + 0.12 * k)
        swell(r, "Right", 1)
        update()
        for s, i in sides:
            contact(r, s, V((0.4 + i * 0.168, -0.545, 1.075)), at(r, (i * 0.64, 0.05, 0.95)), V((-i * 0.1, -0.75, 0.5)), V((-i * 0.3, -0.1, -1)), 60)
        drift = 5 * sin(t * 2.2) * q + 9 * k
        car.root.rotation_euler.y = rad(0.7 * sin(t * 11))
        for o, d, a in dust:
            z = (t * 0.8 + a) % 1
            o.location = ((1.15 if d.x > 0 else -1.15) + 0.3 * d.y, 1.5 + 4.0 * z, 0.3 + 0.5 * z)
            s = 0.25 + 0.9 * z
            o.scale = (s * (1 - z) * 1.6 + 1e-4,) * 3
        cam((0.12 - 0.05 * u, -3.55 + 0.6 * u, 1.72), (0.3, -0.7, 1.3), 41 + 5 * k, drift, 0.006 + 0.006 * k)
        aim(dust)

    return go


NEW = {"needle": needle, "inside": arm_scan, "choke": arm_scan, "spread": spread, "slow": slow, "tight": tight, "grabs": grabs, "fine": fine, "wheel": wheel}
SCANS = {"needle", "inside", "choke", "spread", "slow", "grabs"}
