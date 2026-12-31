"""The first five seconds of PWR-006: the wire lands, he jumps out, lights up, flies, lies still. (third cut, louder)"""

from scenes import *
from kick import *

BLUE = dict(h="7cc8ff", k=7.0)  # keeps its colour; the bloom adds the white


def strike(n):
    """Low in front of the grille: the line comes down on the hood like a whip."""
    night()
    street(spin=0)
    car = Car("b5332a", see=0.05)
    lamp((0.38, -0.5, 1.7), 10, "ffdcae", 0.3)
    lamp((0.4, -0.72, 1.13), 3.0, "9fd8ff", 0.25)
    lamp((2.6, -4.6, 2.9), 210, "b4ccff", 1.2, (0, -1.2, 1.1))
    lamp((-3.0, -3.6, 3.2), 170, "ffcf96", 1.0, (0, -1.2, 1.0))
    bolt = lamp((-2, -6, 7), 0, "e4efff", 1.5, (0, 0, 1))
    land = lamp((0.1, -2.2, 1.7), 0, "bfe0ff", 0.4)
    line = pipe([(3.0, -5.5, 6.9), (1.6, -2.4, 4), (0.5, -1.62, 3), (-0.6, -1.65, 3), (-1.25, -2.05, 3), (-1.9, -2.6, 3)], 0.024, mat("101215", 0.5))
    line.data.resolution_u = 10
    arcs, web = Arc(14, 0.012, seg=11, **BLUE), Arc(10, 0.009, seg=12)
    spit, big = Sparks(130, seed=2, s=0.017), Sparks(60, "fff2d0", seed=9, s=0.026)
    fume = sprites(40, "aeb8c4", 7, 0.7, 0.5)
    rain = Rain(centre=(0, -2.8))
    r, lids = driver()
    yell = Scream(r)
    at_ = 0.09

    def go(t, u, n):
        q = t - at_
        k = clamp((t + 0.05) / (at_ + 0.05)) ** 2
        on = q > 0
        hop = 0.42 * abs(sin(q * 11)) * math.exp(-q * 4) if on else 0
        jump = 0.13 * abs(sin(q * 12)) * math.exp(-q * 5) if on else 0
        car.root.location.z = jump
        car.root.rotation_euler = (rad(3.2 * sin(q * 12) * math.exp(-q * 5) * on), rad(2.2 * sin(q * 17) * math.exp(-q * 5) * on), 0)
        whip = lambda j: V((0.5 * sin(t * 19 + j), -0.35 * abs(cos(t * 23 + j)), 0.75 * abs(sin(t * 16 + j)))) * (on * j)
        end = [V((3.0, -5.5, 6.9)), V((1.9, -2.6, 2.6)), V((0.55, -1.62, 1.17 + jump)), V((-0.6, -1.62, 1.17 + jump)), V((-1.25, -2.2, 0.7)) + whip(0.5), V((-1.7, -3.0, 0.8)) + whip(1.0)]
        for b, p, h in zip(line.data.splines[0].bezier_points, end, (0, 0.9, 1.7, 2.0, 2.2, 2.4)):
            b.co = p + V((0, 0, h * (1 - k) + hop * (h > 1.5) * 0.7))
        tip = line.data.splines[0].bezier_points[-1].co
        mid = V((-0.05, -1.75, 1.2 + jump))
        links = [(mid + V((0.75 * cos(i * 2.4), 0, 0)), mid + V((1.5 * cos(i * 2.4), -0.9 * abs(sin(i * 1.7)), 0.2 + 1.0 * abs(cos(i * 1.1))))) for i in range(13)] + [(tip, tip + V((0.7 * cos(i * 2.1), 0.7 * sin(i * 2.1), -0.6))) for i in range(3)]
        arcs.go(t, links, 0.13, on)
        web.go(t + 2, [(mid, V((2.2 * cos(i * 0.63 + 3.2), -2.6 + 1.5 * sin(i * 0.63 + 3.2), 0.04))) for i in range(10)], 0.12, on)
        spit.go(t, mid, on, 1.9, 2.1)
        big.go(t, tip, True, 1.1, 2.4)
        land.data.energy = (420 + 260 * sin(t * 73)) * math.exp(-q * 1.2) if on else 0
        bolt.data.energy = 7000 * flash(t, at_, 0.35)
        for o, d, a in fume:
            f = clamp((q - 0.1 * a) / 0.55)
            o.location = mid + V((d.x * (0.2 + 0.7 * f), 0.25 * d.y - 0.2 * f, 0.1 + 1.5 * f * (0.4 + a)))
            o.scale = ((0.06 + 0.42 * f) * (f > 0) * (1 - 0.6 * f) + 1e-4,) * 3
        in_seat(r, 0.4, 0)
        e = smooth(q, 0, 0.08)
        look(r, 2 - 12 * e, 9 * sin(t * 21) * e, 0)
        lids.value = -0.95
        yell.go(e)
        face(r, t)
        r.location.z += jump * 1.5
        update()
        for s, i in sides:
            wheel_ = V((0.4 + i * 0.165, -0.545, 1.075))
            up = at(r, (i * 0.3, -0.36, 1.42 + 0.04 * sin(t * 40 + i)))
            contact(r, s, wheel_.lerp(up, e), at(r, (i * 0.62, 0, 0.95)), V((-i * 0.1, -0.4, 0.85)), V((-i * 0.2, -1, -0.2)), mix(60, 6, e))
        cam((-0.75 + 0.5 * u, -4.75 + 0.75 * smooth(u, 0, 0.5), 0.95 + 0.25 * u), (0.05, -1.0, 1.42), 25, mix(-13, 6, u) + 5 * sin(q * 29) * math.exp(-q * 5) * on, 0.01 + 0.06 * math.exp(-q * 6) * on)
        aim(fume)
        rain.go(t)

    return go


def leap(n):
    """The door flies open and he comes out boot first, straight at the lens."""
    night()
    street(lot=True)
    car = Car("b5332a")
    rain = Rain(centre=(2.4, 0.4))
    wire_on_hood()
    warm, cool, bolt = storm_light()
    lamp((0.3, 0.2, 1.75), 16, "ffd9a0", 0.3)
    hot_ = lamp((0.4, -2.0, 1.6), 0, "bfe0ff", 0.4)
    r, lids = driver()
    yell = Scream(r)
    arcs, spit = Arc(12, 0.011, seg=11, **BLUE), Sparks(90, seed=5, s=0.015)

    def go(t, u, n):
        T = t - SHOTS[n][0]
        o = spring(T / 0.26, 0.2, 1.7)
        car.open(min(1.18, o))
        car.root.rotation_euler.y = rad(1.6 * sin(T * 26) * math.exp(-T * 6))
        k = smooth(u, 0.05, 0.92)
        air = sin(pi * clamp((u - 0.1) / 0.85))
        fling(r, (mix(0.72, 1.62, k), -0.05, mix(1.18, 1.32, k) + 0.12 * air), mix(24, -6, k), E_, 0, t, mix(0.8, 0.12, k), 0.35, 1.0)
        # One boot reaches for the road and fills the frame.
        point(r, "LeftUpLeg", (0.12, mix(-0.9, -0.5, k), mix(-0.35, -1, k)))
        point(r, "LeftLeg", (0.05, mix(0.1, -0.1, k), -1))
        absolute(r, "LeftFoot", xyz(-16, 0, 6))
        look(r, 8, 6 * sin(t * 19), 14 * sin(t * 15))
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        update()
        if u < 0.7:
            hold_frame(r, car)
        on = True
        arcs.go(t, [(V((0.9, -1.6 + 0.35 * i, 1.0)), V((1.25 + 0.3 * sin(i * 2), -1.5 + 0.55 * i, 0.04))) for i in range(6)] + [(V((1.0, -1.9, 0.6)), V((2.4 + 0.5 * cos(i), -1.4 + 0.5 * i, 0.03))) for i in range(6)], 0.12, on)
        spit.go(t, (0.7, -1.6, 1.15), True, 1.3, 2.2)
        hot_.data.energy = 240 + 150 * sin(t * 67)
        bolt.data.energy = 2600 * flash(t, SHOTS[n][0] + 0.02)
        cam((mix(3.5, 2.95, u), mix(1.35, 0.75, u), mix(0.75, 0.42, u)), (mix(0.9, 1.4, u), -0.05, mix(1.25, 1.36, u)), 22, mix(16, -8, u) + 3 * sin(t * 17), 0.03)
        rain.go(t)

    return go


def jolt(n):
    """Boot down. He turns into a skeleton twice, and the road lights up around him."""
    night()
    street(lot=True)
    car = Car("b5332a")
    car.open(1)
    rain = Rain(centre=(2.4, 0.4))
    wire_on_hood()
    warm, cool, bolt = storm_light()
    zap = lamp((2.6, 0.9, 1.4), 0, "bfe0ff", 0.4, (1.0, 0, 0.9))
    r, lids = driver()
    yell = Scream(r)
    scan_ = Flash(r)
    arcs, ground = Arc(13, 0.009, seg=11, **BLUE), Arc(18, 0.012, seg=12, **BLUE)
    spit = Sparks(140, seed=5, s=0.017)
    waves = [disc(0.86, 1.0, "bfe4ff", 5.0, 0.03) for _ in range(3)]

    def go(t, u, n):
        T = t - SHOTS[n][0]
        step_out(r, 1, tense=1)
        look(r, -22 + 6 * sin(t * 47), 9 * sin(t * 41), 8 * sin(t * 37))
        lids.value = -0.95
        yell.go(1)
        bones = 0.10 <= T < 0.24 or 0.42 <= T < 0.56  # two scans, slow enough not to strobe
        update()
        hold_frame(r, car)
        w = 0.07 * sin(t * 53)
        contact(r, "Left", at(r, (0.55 + w, -0.2, 1.62 + w)), at(r, (0.85, 0.1, 1.3)), to(r, (0.5, -0.3, 0.85)), to(r, (0, -1, 0.1)), 2)
        face(r, t)
        scan_.show(bones)
        yell.root.scale.z = 1e-3 if bones else yell.root.scale.z
        for o in (yell.hole, yell.teeth, yell.tongue):
            o.hide_render = bones
        r.location += V((0.014 * sin(t * 61), 0.014 * sin(t * 71), 0.02 * abs(sin(t * 57))))
        update()
        arcs.go(t, limbs_arcs(r, t, (0.16, 0.06, 0)) + [(joint(r, k), joint(r, k) + V((0.35, 0.65 * cos(i * 2.2), 0.65 * sin(i * 2.2)))) for i, k in enumerate(("Head", "LeftHand", "RightHand", "Spine2", "LeftHand", "Head", "Spine2"))], 0.13, True)
        f = joint(r, "LeftFoot")
        R = 0.8 + 2.4 * out(T / 0.4)
        ground.go(t + 3, [((f.x, f.y, 0.05), (f.x + R * cos(a), f.y + R * sin(a), 0.03)) for a in np.linspace(-2.2, 2.6, 18)], 0.1, True)
        spit.go(t, (f.x, f.y, 0.06), True, 1.4, 2.1)
        for k, o in enumerate(waves):
            q = (T * 2.4 + k / 3) % 1
            o.location = (f.x, f.y, 0.0)
            o.scale = (0.2 + 3.2 * q, 0.2 + 3.2 * q, 1)
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * (1 - q)
        zap.data.energy = 60 if bones else 190 + 80 * sin(t * 31)
        for l, e in ((warm, 330), (cool, 170)):
            l.data.energy = e * (0.25 if bones else 1)
        ang = mix(52, 8, smooth(u, 0, 1))
        d = mix(3.4, 2.6, u)
        cam((1.15 + d * cos(rad(ang)), -0.05 + d * sin(rad(ang)), mix(0.7, 1.05, u)), (1.15, -0.05, 1.12), 27, 7 * sin(t * 13), 0.035)
        rain.go(t)

    return go


LAND = V((3.35, -0.2, 0))  # hips on the road


def blown(n):
    """Thrown off the car, end over end, past the lens."""
    night()
    street(lot=True)
    car = Car("b5332a")
    car.open(1)
    rain = Rain(centre=(3.4, 0.4))
    wire_on_hood()
    warm, cool, bolt = storm_light()
    lamp((5.4, 2.4, 2.6), 200, "ffd9a0", 0.9, (2.6, 0, 1.3))
    burst_ = lamp((1.5, 0, 0.8), 0, "d6ecff", 0.4)
    r, lids = driver()
    yell = Scream(r)
    arcs, ground = Arc(10, 0.010, seg=10, **BLUE), Arc(14, 0.012, seg=12, **BLUE)
    spit, trail = Sparks(150, seed=5, s=0.018), Sparks(70, "cfeaff", seed=7, s=0.014)
    fume = sprites(50, "c4ccd6", 7, 0.8, 0.55)

    def go(t, u, n):
        T = t - SHOTS[n][0]
        c = V((mix(1.45, 3.1, u), mix(0.0, -0.1, u), 1.25 + 0.95 * sin(pi * min(1, 0.08 + u * 0.8)) - 0.35 * u))
        fling(r, c, mix(-8, 236, u**0.9), E_ + 16 * sin(u * 3), 14 * sin(u * 5), t, 0.45, 1.0, 1.2)
        look(r, -12, 0, 14 * sin(t * 12))
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        update()
        arcs.go(t, limbs_arcs(r, t, (0.1, 0.05, 0)) + [(V((1.3, 0, 0.1)), joint(r, k)) for k in ("LeftFoot", "RightFoot", "Hips")], 0.13, u < 0.6)
        ground.go(t + 3, [((1.3, 0, 0.05), (1.3 + 2.3 * cos(a), 2.3 * sin(a), 0.03)) for a in np.linspace(-2.0, 2.0, 14)], 0.1, u < 0.75)
        spit.go(t, (1.3, 0, 0.15), True, 2.0, 1.9)
        trail.go(t, c, True, 0.6, 2.2)
        burst_.data.energy = 520 * math.exp(-T * 6)
        for o, d, a in fume:
            f = clamp((T + 0.03) / (0.35 + 0.3 * a))
            o.location = (1.35 + 0.5 * d.x * f + 0.5 * f, 0.55 * d.y * f, 0.35 + 1.2 * f * a)
            o.scale = ((0.1 + 0.5 * f) * (1 - f * 0.8) + 1e-4,) * 3
        cam((mix(5.3, 5.0, u), mix(1.9, 0.9, u), mix(0.5, 0.75, u)), (mix(1.6, 2.9, u), 0, mix(1.35, 1.3, u)), 24, mix(-14, 16, u), 0.04 * math.exp(-T * 4) + 0.012)
        aim(fume)
        rain.go(t)

    return go


def down(n):
    """Hits, bounces, slides; then only the rain moves, and the lens climbs away."""
    night()
    street(lot=True)
    car = Car("b5332a")
    car.open(1)
    rain = Rain(centre=(3.4, 0.0))
    w_, tip = wire_on_hood()
    warm, cool, bolt = storm_light()
    lamp((5.2, 1.8, 3.4), 230, "ffd9a0", 0.9, (3.4, 0, 0.2))
    r, lids = driver()
    yell = Scream(r)
    arcs, spit = Arc(9, 0.012, seg=10, **BLUE), Sparks(90, seed=8, s=0.017)
    splash = sprites(70, "cfdfea", 5, 0.9, 0.6)
    white = mat("dcecf6", 0.1, light=0.35)
    rng = random.Random(4)
    drops = [(smooth_(ball((0, 0, 0), (1, 1, 1), white)), rng.uniform(0, 2 * pi), rng.uniform(0.5, 1.6), rng.uniform(1.4, 3.6), rng.uniform(0.007, 0.019)) for _ in range(120)]
    zap = lamp((0.9, -2.2, 1.0), 0, "bfe0ff", 0.4)
    first, second = 0.10, 0.40

    def go(t, u, n):
        T = t - SHOTS[n][0]
        k = clamp(T / first)
        slide = 0.55 * out((T - first) / 0.6)
        hop = 0.42 * sin(pi * clamp((T - first) / (second - first))) if T > first else 0
        z = mix(0.75, 0.13, k**1.5) + hop
        limp_ = smooth(T, second, second + 0.12)

        def flat():
            lying(r, (0, 0), 90, 0.13, 6 + 10 * hop, 0.24 + 0.3 * hop, 0.1 + 0.8 * hop)
            spread_arms(r, 0.95, mix(0.5, -0.45, limp_) + 1.6 * hop)

        def air():
            fling(r, (0, 0, 0), 250, E_, 0, t, 0.4, 0.6, 1.0)

        mixpose(r, air, flat, k)
        look(r, 0, 0, mix(0, -48, limp_))  # he comes to rest facing the lens
        lids.value = mix(-0.9, 1.6, smooth(T, first, second + 0.05))
        yell.go(1 - 0.75 * smooth(T, second - 0.05, second + 0.2))
        face(r, t)
        h = joint(r, "Hips")
        r.location += V((LAND.x + slide, LAND.y, z)) - V((h.x, h.y, 0.13 if k >= 1 else h.z))
        update()
        for a0, amp in ((first, 1.0), (second, 0.45)):
            if T >= a0:
                q, power = T - a0, amp
        for o, a, v, vz, s in drops:
            ok = T >= first
            zz = 0.03 + (vz * q - 5.2 * q * q) * power if ok else -1
            o.hide_render = not ok or zz < 0
            if ok:
                o.location = (LAND.x + slide + v * 1.7 * q * cos(a), LAND.y + 0.2 + v * 1.7 * q * sin(a), zz)
                o.scale = (s, s, s * 2)
        for o, d, a in splash:
            f = clamp((T - first) / (0.26 + 0.2 * a))
            o.location = (LAND.x + slide + 0.75 * d.x * out(f), LAND.y + 0.6 * max(-0.9, d.y) * out(f), 0.08 + 0.55 * a * sin(pi * f))
            o.scale = (0.19 * sin(pi * f) * (T > first) + 1e-4,) * 3
        arcs.go(t, [(tip, tip + V((0.9 * cos(i * 1.4), 0.9 * sin(i * 1.4), 0.5 * abs(sin(i))))) for i in range(4)] + [(V((0.9, -1.5, 1.0)), V((1.5 + 0.5 * cos(i * 2), -1.4 + 0.6 * i, 0.04))) for i in range(5)], 0.13, True)
        spit.go(t, (0.8, -1.65, 1.1), True, 1.3, 1.9)
        zap.data.energy = 200 + 110 * sin(t * 33)
        bolt.data.energy = 3200 * flash(t, SHOTS[n][0] + 0.78, 0.35)
        c = out((T - 0.05) / 1.25, 1.8)
        x = LAND.x + slide
        cam((mix(5.5, 4.3, c), mix(-2.7, -1.95, c), mix(0.5, 3.1, c)), (mix(x - 0.35, 3.55, c), mix(-0.1, -0.28, c), mix(0.6, 0.12, c)), mix(24, 27, c), mix(-13, 5, c), 0.05 * math.exp(-max(0, T - first) * 9) * (T > first) + 0.002)
        aim(splash)
        rain.go(t)

    return go


NEW = {f.__name__: f for f in (strike, leap, jolt, blown, down)}
