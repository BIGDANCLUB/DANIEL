"""New explanatory pictures for the second cut of PWR-006: where the current runs in a body."""

from scenes import *
from xray import *

AMP = "ffc400"


def live_rings(x=0.0, w=0.34, first=0.26):
    rows = [disc(first + w * k, first + w * (k + 1) - 0.03, h, 0.45) for k, h in enumerate(RINGS)]
    for o in rows:
        o.location.x = x

    def go(t):
        for k, o in enumerate(rows):
            q = (k / 8 - (t * 1.6) % 1.0) % 1.0
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.4 + 0.8 * math.exp(-((min(q, 1 - q)) * 7) ** 2)

    return go


def leg_path(r, a="RightFoot", b="LeftFoot"):
    s, d = a[:-4], b[:-4]
    hip = joint(r, "Hips") + V((0, 0, -0.03))
    f = lambda k: V((joint(r, k).x, joint(r, k).y, 0.04))
    return [f(a), joint(r, a), joint(r, s + "Leg"), joint(r, s + "UpLeg"), hip, joint(r, d + "UpLeg"), joint(r, d + "Leg"), joint(r, b), f(b)]


def legs(n):
    """One step across two rings: up one leg, down the other."""
    scan()
    box((0, 0, -0.03), (12, 5.8, 0.04), mat("0d2233", 0.6))
    rings_ = live_rings(-1.15)
    r, lids = driver()
    x = XRay(r)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.0))
    amp = Flow(AMP, 0.012, 16, 0.04, vein=None, k=1.3)
    arcs = Arc(6, 0.006, seg=9)

    def go(t, u, n):
        rings_(t)
        a, b, c = when(2, "one step"), when(2, "current"), when(2, "down")
        k = smooth(t, a + 0.05, a + 0.5)
        body(r, (0.05, 0.1, 0), 72, 0.07, 3, 0, 0.11, 0.05 + 0.3 * k, lift=(0.13 * sin(pi * k), 0))
        look(r, 18 * k * (t < b))
        for s, i in sides:
            hang_arm(r, s, i, 0.1, 0.4)
        on = t > b - 0.15
        if on:
            r.location += V((0.006 * sin(t * 61), 0.006 * sin(t * 71), 0))
        update()
        x.beat(t, 120, 0.25)
        P = leg_path(r)
        amp.go(t, P, mix(0.05, 0.5, smooth(t, b - 0.15, when(2, "up") + 0.35)) + 0.5 * smooth(t, c - 0.15, c + 0.3), 1.3, on)
        arcs.go(t, [(P[0], P[0] + V((0.25 * cos(i * 2.1), 0.2 * sin(i * 2.1), 0.02))) for i in range(3)] + [(P[-1], P[-1] + V((0.25 * cos(i * 2.1), 0.2 * sin(i * 2.1), 0.02))) for i in range(3)], 0.07, on)
        z = smooth(t, b - 0.3, b + 0.3)
        cam((0.3 - 0.1 * u, -3.3 + 0.7 * z, mix(1.05, 0.85, z)), (0.02, 0.05, mix(0.9, 0.62, z)), 36, 0, 0.0008 + 0.004 * on)

    return go


def circuit(n):
    """Hand on the frame, foot on the road, heart in between."""
    scan()
    box((0, 0, -0.03), (12, 5.8, 0.04), mat("0d2233", 0.6))
    rings_ = live_rings(0.3)
    r, lids = driver()
    x = XRay(r)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.2))
    car = glow("ff5a3a", 0.85)
    post = V((-0.56, -0.3, 0))
    rod(post + V((0, 0, 0.35)), post + V((0.04, 0, 2.0)), 0.028, car)
    rod(post + V((0.04, 0, 2.0)), (-1.6, 0.1, 2.05), 0.028, car)
    box((-0.85, 0.12, 0.3), (1.35, 0.5, 0.1), car, 0.02)
    amp = Flow(AMP, 0.0125, 22, 0.042, vein=None, k=1.3, push=(0, -0.05, 0))
    arcs = Arc(8, 0.006, seg=9)
    halo = [disc(0.93, 1.0, "ff4a30", 2.0, 0) for _ in range(2)]

    def go(t, u, n):
        rings_(t)
        body(r, (0.12, 0, 0), 14, 0.05, -4, 0, 0.17, 0.06, lift=(0, 0.34), back=0.05)
        look(r, -14 + 3 * sin(t * 47), 5 * sin(t * 41), 0)
        hang_arm(r, "Left", 1, 0.1, 0.5)
        contact(r, "Right", post + V((0.03, -0.02, 1.42)), at(r, (-0.7, 0.0, 1.05)), V((0.15, -0.2, 0.95)), V((-1, 0.2, 0)), 58)
        r.location += V((0.006 * sin(t * 61), 0, 0.004 * sin(t * 71)))
        update()
        h = when(5, "heart")
        bad = smooth(t, h - 0.15, h + 0.05)
        x.beat(t, 110, 0.2)
        if bad:  # the beat falls apart
            x.heart.scale = (1 + 0.16 * sin(t * 67) + 0.1 * sin(t * 103), 1, 1 + 0.16 * sin(t * 83))
            set_glow(x.hm, k=1.6 + 0.9 * sin(t * 77))
        c = x.chest()
        f = joint(r, "LeftFoot")
        P = [joint(r, "RightHandMiddle1"), joint(r, "RightHand"), joint(r, "RightForeArm"), joint(r, "RightArm"), c, joint(r, "Hips"), joint(r, "LeftUpLeg"), joint(r, "LeftLeg"), f, V((f.x, f.y, 0.04))]
        amp.go(t, P, mix(0.08, 1.0, smooth(t, SHOTS[n][0], SHOTS[n][0] + 1.35)), 1.5)
        arcs.go(t, [(P[0], P[0] + V((0.22 * cos(i * 1.7), -0.05, 0.22 * sin(i * 1.7)))) for i in range(4)] + [(P[-1], P[-1] + V((0.3 * cos(i * 1.7), 0.2 * sin(i * 1.7), 0.02))) for i in range(4)], 0.07)
        for k, o in enumerate(halo):
            q = (t * 2.2 + k / 2) % 1
            o.location = c + V((0, -0.16, 0))
            o.rotation_euler = (pi / 2, 0, 0)
            s = (0.07 + 0.2 * q) * bad + 1e-4
            o.scale = (s, s, 1)
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5 * (1 - q)
        z = smooth(t, h - 0.75, h + 0.1)
        cam((0.25 - 0.2 * u, mix(-3.55, -1.9, z), mix(1.15, 1.4, z)), (mix(-0.05, 0.05, z), 0, mix(0.98, 1.24, z)), 37, 3 * sin(t * 13) * bad, 0.003)

    return go


def run(n):
    """Long strides bridge the rings again and again."""
    scan()
    box((0, 0, -0.03), (12, 5.8, 0.04), mat("0d2233", 0.6))
    rings_ = live_rings(-1.5)
    r, lids = driver()
    x = XRay(r)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.0))
    amp = Flow(AMP, 0.012, 14, 0.04, vein=None, k=1.3)
    arcs = Arc(6, 0.006, seg=9)

    def go(t, u, n):
        rings_(t)
        gait(r, t - SHOTS[n][0], (-0.2, 0, 0), 78, 2.4, 0.5, True, 0.25, 8)
        update()
        x.beat(t, 170, 0.3)
        P = leg_path(r)
        amp.go(t, P, 1, 2.2)
        arcs.go(t, [(p, p + V((0.25 * cos(i * 2.1), 0.2 * sin(i * 2.1), 0.02))) for p in (P[0], P[-1]) for i in range(3)], 0.07)
        c = r.location.x
        cam((c + 0.35, -3.3, 1.0), (c + 0.05, 0, 0.88), 36, 4 - 8 * u, 0.006)

    return go


def touch(n):
    """Somebody down. The helper reaches, and joins the circuit."""
    night()
    street()
    car = Car("b5332a")
    car.open(1)
    rain = Rain(centre=(2.4, 0.6))
    wire_on_hood()
    storm_light()
    r, lids = driver()
    w, wl = neighbour()
    arcs, more = Arc(6, 0.007, seg=9), Arc(9, 0.009, seg=10)
    spit = Sparks(40, seed=5)
    zap = lamp((3.0, -0.8, 1.6), 0, "bfe0ff", 0.4, (2.2, 0.4, 0.5))

    def go(t, u, n):
        lying(r, (1.45, -0.55), -14, 0.13, 8, 0.2, 0.1)
        spread_arms(r, 0.9, -0.7)
        look(r, 0, 0, -26)
        lids.value = 1.6
        face(r, t, OpenMouth=0.05)
        update()
        hit_ = when(11, "or you're") + 0.05
        k = smooth(u, 0.05, 0.45)
        on = t > hit_
        body(w, (2.55, 0.95, 0), -78, 0.12 + 0.36 * k, 12 + 26 * k, 0, 0.16, 0.16, back=0.1 + 0.2 * k)
        look(w, 10 - 26 * on + 4 * sin(t * 43) * on, 6 * sin(t * 39) * on, 0)
        wl.value = -0.3 - 0.6 * on
        face(w, t, Fear=0.5 + 0.5 * on)
        update()
        goal = joint(r, "LeftArm") + V((0.05, 0.0, 0.1))
        q = smooth(t, SHOTS[n][0] + 0.4, hit_)
        for s, i in sides:
            a = at(w, (i * 0.2, -0.45, 1.05))
            g = goal + V((0.05, 0.12 * i, 0.02 + 0.03 * (i > 0)))
            contact(w, s, a.lerp(g, q * (1 if s == "Right" else 0.7)), at(w, (i * 0.6, -0.1, 0.9)), (g - joint(w, s + "Arm")).normalized(), V((0, 0, -1)), 14)
        if on:
            w.location += V((0.007 * sin(t * 67), 0.007 * sin(t * 59), 0))
            update()
        h = joint(r, "Hips")
        arcs.go(t, [((h.x - 0.2, h.y + 0.4 * i, 0.06), (h.x + 0.5, h.y + 0.4 * i + 0.3, 0.05)) for i in (-1, 0, 1)], 0.07, int(t * 5) % 2 == 0 or on)
        J = lambda p: joint(w, p) + V((0.06, -0.08, 0.02))
        more.go(t, [(J("RightHand"), J("RightForeArm")), (J("RightForeArm"), J("RightArm")), (J("RightArm"), J("Spine2")), (J("Spine2"), J("Hips")), (J("Hips"), J("LeftLeg")), (J("LeftLeg"), J("LeftFoot")), (J("Hips"), J("RightLeg")), (J("RightLeg"), J("RightFoot")), (goal, J("RightHand"))], 0.08, on)
        spit.go(t, goal, on, 0.6)
        zap.data.energy = (260 + 190 * sin(t * 71)) if on else 0
        cam((4.6 - 0.2 * u, -2.4 + 0.15 * u, 1.6), (1.95, 0.45, 0.6), 33, 4 * sin(t * 17) * on, 0.002 + 0.012 * on)
        rain.go(t)

    return go


NEW = {"legs": legs, "circuit": circuit, "run": run, "touch": touch}
SCANS = {"legs", "circuit", "run"}
