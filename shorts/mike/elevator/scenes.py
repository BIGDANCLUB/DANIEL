"""Pictures for ELV-002. Each scene function returns animate(t, u, name)."""

from script import *
from people import *
from natural import Natural
from car import *

MUG = dict(OpenMouth=0.22)


def interior(hide=("front",), warm=62, cool=26, red=46, rides=False):
    c = Car(hide)
    c.light(warm, cool, red)
    box((0, 0, -0.2), (12, 12, 0.1), "0c1319")
    return c


def tumble_lights(c, t, k=1.0):
    c.flicker(failing(t) * k, beat(t))


# ---------------------------------------------------------------- opening and failure


def at_panel(n):
    c = interior(red=120, cool=44)
    lamp((0.1, -2.0, 1.75), 17, "ffe6c8", 0.7, (-0.5, -0.5, 1.5))
    r, lids = victim()
    fly = papers(9)

    def go(t, u, n):
        fast = 21 if n == "panic" else 15
        bob = 0.045 + 0.03 * sin(t * 6.1)
        turn = -62 + 5 * sin(t * 7)
        body(r, (-0.4, -0.5, bob), turn, 0.02, 9 + 3 * sin(t * 12), width=0.17, stagger=0.09,
             lift=(0.03 * max(0, sin(t * 9)), 0.05 * max(0, -sin(t * 9))), toe=(14, 20))
        glance = smooth(sin(t * (5.2 if n == "panic" else 3.1)), -0.3, 0.5)
        look(r, -7 + 5 * glance, 0, 52 * glance - 6)
        lids.value = -0.7 + 0.2 * sin(t * 9) ** 2
        update()
        for s, i in sides:
            wave = 0.5 + 0.5 * sin(t * fast + (pi if i > 0 else 0))
            hit = wave**2
            y = -0.62 - i * 0.1 + 0.05 * sin(t * 3.7 + i)
            z = 1.47 + 0.13 * sin(t * 5.3 + 2 * i)
            p = V((-HW + 0.072 + 0.2 * (1 - hit), y, z + 0.07 * (1 - hit)))
            contact(r, s, p, (-0.42, -0.5 - i * 0.62, 1.05), (-0.45 - 0.2 * hit, -0.05 * i, 1), (-1, 0, -0.35), 16)
        for k, b in enumerate(c.buttons):
            b.children[1].hide_render = sin(t * 19 + k * 2.4) > 0.72
        c.digits.data.body = str(max(2, 12 - int(((t % 20) if n == "mash" else t) * 5.5) % 11))
        fly(t, u, (0.1, 0.3, 1.25))
        tumble_lights(c, t)
        if n == "panic":
            cam((0.62 - 0.2 * u, -2.5 + 0.2 * u, 1.64), (-0.47, -0.42, 1.47), 39, -5 + 7 * u, 0.02)
        else:
            cam((0.44, -1.98 + 0.12 * u, 1.72), (-0.66, -0.52, 1.44), 42, 4 - 5 * u, 0.012)

    return go


def through_doors(n):
    c = interior(hide=("back",) if False else (), warm=88, cool=9, red=130)
    r, lids = victim()
    lamp((0.1, -2.2, 1.5), 15, "ffe6c8", 0.6, (0, -0.8, 1.45))
    streak = lamp((0.3, -2.0, 3), 60, "ffd19a", 0.5)
    lamp((-0.5, -2.5, 1.9), 15, "a5d4ff", 1.0, (0, -1, 1.4))
    box((0, -1.24, 2.32), (3.2, 0.14, 0.4), "3a4a54")
    for i in (-1, 1):
        box((i * 1.2, -1.24, 1.05), (1.02, 0.14, 2.2), "3a4a54")
        box((i * 0.7, -1.32, 1.05), (0.07, 0.05, 2.2), steel(), 0.01)

    def go(t, u, n):
        falling = n == "claw"
        gap = 0.21 + 0.05 * smooth(u, 0, 0.9) + 0.012 * sin(t * 26) if falling else 0.2 + 0.42 * smooth(u, 0.05, 0.95)
        c.open((gap + 0.003) / (DOOR - 0.05))
        bob = 0.05 + 0.025 * sin(t * 6) if falling else 0
        body(r, (0, -0.66, bob), 0, 0.05, 11, 6 * sin(t * 8), width=0.2, stagger=0.12)
        look(r, 2 + 4 * sin(t * 9), 5 * sin(t * 6), 9 * sin(t * 7))
        lids.value = -0.75 + 0.15 * sin(t * 11)
        update()
        for s, i in sides:
            z = 1.36 - 0.1 * i
            # Fingers lie along the outer face of the leaf; nothing passes through the metal.
            contact(r, s, (i * (gap - 0.012), -1.152, z), (i * 0.5, -0.62, 1.08),
                    (i * 0.34, -1, 0.2), (i, 0.34, 0), 30)
            for j in range(1, 4):
                point(r, s + "HandThumb" + str(j), (-i * 0.05, -0.95, 0.5))
        if falling:
            tumble_lights(c, t)
            streak.location.z = 3.4 - (t * 13 % 4.4) + 0.2
            streak.data.energy = 85
            cam((0.16 - 0.2 * u, -2.62 + 0.2 * u, 1.5), (0, -0.9, 1.45), 47, 7 - 11 * u, 0.02)
        else:
            c.flicker(0.9 - 0.3 * (sin(t * 31) > 0.8), 0)
            streak.location.z = 2.3
            streak.data.energy = 30
            cam((0.1, -3.0, 1.05), (0, -0.9, 1.34), 37, -3 + 3 * u, 0.004)

    return go


def jump(n):
    c = interior(red=140, warm=66)
    lamp((0.35, -1.9, 1.25), 26, "ffe6c8", 0.7, (0, 0, 1.0))
    r, lids = victim()
    fly = papers(8, 6)
    chips = [box((0, 0, 0), (a, b, 0.018), "c9cdca", 0.004) for a, b in ((0.3, 0.22), (0.2, 0.12), (0.12, 0.16), (0.09, 0.07), (0.16, 0.1))]
    a0, _ = SHOTS[n]
    if n == "leap":
        spring, crash = a0 + 0.36, a0 + 0.84
    else:
        spring = when(5, "jumps") - 0.06 if n == "wait" else a0 - 0.35
        crash = when(5, "slams") + 0.05 if n == "slam" else 1e9

    def crouched(t):
        def f():
            w = smooth(t, a0, a0 + 0.3) if n == "leap" else smooth(t, a0, a0 + 0.8)
            body(r, (0.02, -0.12, 0.02), 8, 0.1 + 0.2 * w, 10 + 18 * w, width=0.19, back=0.05 + 0.1 * w)
            look(r, -20 * w + 3 * sin(t * 8), 0, -24 + 10 * w)
            for s, i in sides:
                hang_arm(r, s, i, -0.5 * w, 0.42, 0.55, 40)
        return f

    def flying(k):
        def f():
            body(r, (0.02, -0.12, 0.3 * k + 0.02), 8, 0.03 + 0.2 * (1 - k), 3, width=0.2, stagger=0.16, toe=(34, 48), lift=(0.03, 0.16))
            look(r, 4, 0, 6)
            for s, i in sides:
                rotate(r, s + "Shoulder", xyz(0, -i * 17, 0))
                point(r, s + "Arm", (i * 0.95, -0.35, 0.0))
                point(r, s + "ForeArm", (i * 0.62, -0.5, 0.62))
                curl(r, s, 9)
        return f

    def flat():
        lying(r, (0.52, 0.74), 160, 0.135, 11, 0.24, 0.16)
        look(r, 6, 9, 27)
        for s, i in sides:
            point(r, s + "Arm", (i * 1, 0.06, -0.15 if i > 0 else -0.75))
            point(r, s + "ForeArm", (i * 0.5, 0.02, 0.8 if i > 0 else -1))
            curl(r, s, 34)

    def knee(t):
        def f():
            rig.pose(r, "rest")
            r.rotation_euler = (0, 0, rad(24))
            r.location = (0.04, 0.34, 0.16 - r.data.bones["Hips"].head_local.z)
            hurt = sin(t * 13)
            rotate(r, "Hips", xyz(-13))
            rotate(r, "Spine", xyz(27 + 2 * hurt, 4, 6))
            rotate(r, "Spine2", xyz(12))
            look(r, 14 + 5 * hurt, 8, -6)
            ankle(r, "Left", at(r, (0.2, -0.82, r.data.bones["Hips"].head_local.z - 0.08)), -8, pole=(0.3, -0.3, 1))
            ankle(r, "Right", at(r, (-0.12, -0.42, r.data.bones["Hips"].head_local.z - 0.08)), 4, pole=(-0.25, -0.4, 1))
            update()
            k = joint(r, "RightLeg")
            q = Q((0, 0, 1), rad(24))
            for s, i in sides:
                contact(r, s, k + q @ V((i * 0.078, 0.02, 0.0)), k + q @ V((i * 0.42, 0.34, 0.0)),
                        q @ V((-i * 0.12, -0.72, -0.62)), q @ V((-i, 0.0, -0.08)), 26)
        return f

    def go(t, u, n):
        air = smooth(t, spring, spring + 0.24)
        if t < spring + 0.24:
            mixpose(r, crouched(t), flying(1), air)
        else:
            f = smooth(t, crash, crash + 0.25)
            mixpose(r, flying(1), knee(t) if n == "slam" else flat, f**1.5)
            if n == "slam" and f == 1:
                r.location.z += 0.05 * sin(pi * smooth(t, crash + 0.25, crash + 0.45))
        shut = smooth(t, crash + 0.05, crash + 0.3)
        lids.value = -0.65 + (2.3 if n == "leap" else 1.3) * shut
        down = clamp((t - crash) / 0.5)
        fly(t if down == 0 else crash, u, (0, 0.35, 1.3 - 1.27 * ease(down) if down else 1.3), (0.8, 0.45, 0.8 * (1 - ease(down)) + 0.004))
        if down:
            for o in fly.items:
                o.rotation_euler = [mix(v, 0, ease(down)) for v in o.rotation_euler[:2]] + [o.rotation_euler[2]]
                o.location.z = max(0.012, o.location.z)
        for k, o in enumerate(chips):
            age = max(0, t - crash - 0.05 - 0.05 * k)
            z = H - 0.05 - 4.9 * age * age
            o.hide_render = age == 0 or n == "wait"
            o.location = (-0.62 + 0.31 * k, 0.32 + 0.17 * sin(k * 5), max(0.02 + 0.01 * k, z))
            spin = min(age, 0.68) * (3 + k)
            o.rotation_euler = (spin if z > 0.03 else 0.04 * k, 0.05 * k if z < 0.03 else spin * 0.7, k + spin)
        c.digits.data.body = str(max(1, 5 - int(4 * u)))
        after = t > crash
        c.flicker((0.55 if n == "slam" else 0.42) * (1 - 0.6 * (sin(t * 47) > 0.6)) if after else failing(t), 1 if n == "leap" and after else beat(t) * (0.4 if after else 1))
        jolt = 0.075 * math.exp(-7 * max(0, t - crash)) * after
        if n == "leap":
            v = smooth(t, crash - 0.02, crash + 0.4)
            cam((0.2 + 0.3 * v, -2.95 + 0.66 * v, 0.95 + 0.56 * v), (0, -0.05 - 0.2 * v, 1.42 - 1.24 * v), 34 + 5 * v, -4 + 13 * v, 0.014 * (1 - v) + jolt)
        elif n == "wait":
            v = smooth(t, spring, spring + 0.3)
            cam((0.34, -2.9 + 0.35 * u, 0.62), (0, -0.05, 1.2 + 0.36 * v), 35, 3 - 3 * u, 0.01)
        else:
            v = smooth(t, crash, crash + 0.4)
            cam((0.55 - 0.2 * u, -2.75 + 0.42 * v + 0.12 * u, 1.2 - 0.14 * v), (0.03, 0.03, 1.55 - 0.97 * v), 36 + 7 * v, 5 - 8 * v, 0.004 + jolt)

    return go


def ride(n):
    """The quiet start, then the lights."""
    c = interior(warm=84, cool=30, red=40)
    r, lids = victim(True)

    def go(t, u, n):
        rig.pose(r, "stand")
        r.location = (0.05, 0.12, -0.012)
        r.rotation_euler.z = rad(-9)
        h = r.data.bones["LeftFoot"].head_local.z
        for s, i in sides:
            ankle(r, s, at(r, (i * 0.13, 0.0, h + 0.012)))
        start = smooth(u, 0.05, 0.4) if n == "flicker" else 0
        nod = 1.2 * sin(t * 1.7)
        rotate(r, "Spine2", xyz(1.2 * sin(t * 2.2) - 5 * start))
        look(r, (3 + nod) * (1 - start) - 24 * start, 0, -20 + 26 * start)
        lids.value = 0.25 * (1 - start) - 0.6 * start
        c.digits.data.body = str(12 - int(1.2 * u)) if n == "office" else "10"
        if n == "office":
            c.flicker(1)
            cam((0.3 - 0.12 * u, -3.5 + 0.42 * u, 1.38), (0, 0, 1.17), 37, 0, 0.0008)
        else:
            c.flicker(0.18 if int(u * 11) in (1, 2, 5, 8, 9) else 0.95, 0.9 * (u > 0.55))
            cam((0.16, -2.05, 1.52), (0.02, 0, 1.5), 46, 4 * sin(u * 9), 0.014)

    return go


def strand(points, r=0.013):
    d = bpy.data.curves.new("strand", "CURVE")
    d.dimensions = "3D"
    d.bevel_depth = r
    d.bevel_resolution = 2
    s = d.splines.new("POLY")
    s.points.add(points - 1)
    d.materials.append(steel("ccd5d8", 0.3))
    return obj(d), s.points


def roof(n):
    """Top of the car. One rope parts; or, later, one rope is shown to be enough."""
    shaft(range(-1, 6))
    box((-1.75, 0, 8), (0.2, 3.1, 24), mat("34434d", 0.8, grain=5))
    c = Car(detail=True)
    ropes = outside_car(c)
    lamp((-1.2, -1.0, H + 2.6), 74, "ffcf95", 0.8, (0, 0, H + 0.8))
    lamp((1.0, -0.9, H + 3.3), 60, "8fd0ff", 0.8, (0, 0, H + 1.2))
    lamp((0, -0.8, H + 7), 60, "a5d4ff", 0.9, (0, 0, H + 3))
    for o in ropes:
        o.scale = (1.7, 1.7, 1)
    if n == "cables":
        gold = led("ff9d0a", 0.75)
        ghost = mat("2e4350", 0.6)

        def count(t, u, n):
            one = when(7, "just")
            for k, o in enumerate(ropes):
                order = [0, 5, 1, 4, 2, 3].index(k)
                off = t > one + 0.09 * order and k != 3
                o.data.materials[0] = gold if k == 3 and t > one + 0.2 else ghost if off else steel("ccd5d8", 0.3)
                o.scale = (0.8, 0.8, 1) if off else ((2.3, 2.3, 1) if k == 3 and t > one + 0.2 else (1.7, 1.7, 1))
            cam((0.3 - 0.5 * u, -1.5, H + 1.55 - 0.1 * u), (0.0, 0.05, H + 1.5), 20, -2 + 3 * u, 0.0006)

        # Each rope owns its mesh, so one can change colour alone.
        for o in ropes:
            o.data = o.data.copy()
        return count
    _, low = strand(30, 0.021)
    _, top = strand(40, 0.021)
    burst = sparks(36)
    home_x = [o.location.x for o in ropes]
    hit = when(4, "bang")

    def snap(t, u, n):
        a = t - hit
        ropes[3].hide_render = a > 0
        c.root.location.z = -0.35 * u - (0.16 * (1 - math.exp(-9 * a)) + 0.02 * sin(40 * a) * math.exp(-5 * a) if a > 0 else 0)
        base = V((0.07, 0, H + 0.5 + c.root.location.z))
        # Frayed wobble before it lets go.
        for k, o in enumerate(ropes):
            o.location.x = home_x[k] + (0.006 * sin(t * 60 + k) if t > hit - 0.5 else 0)
        for i, p in enumerate(low):
            s = i / 29 * 1.5
            curlup = 1 - math.exp(-6 * max(0, a))
            w = curlup * s
            p.co = (*(base + V((0.75 * sin(2.6 * w + 3 * a) * w, -0.55 * w * abs(cos(1.6 * w + 4 * a)), s * (1 - 0.72 * curlup) + 0.2 * sin(3 * w)))), 1)
        for i, p in enumerate(top):
            s = i / 39 * 6
            f = max(0, a)
            whip = math.exp(-0.55 * s) * min(1, f * 5)
            z0 = base.z + 1.5 + 2.6 * (1 - math.exp(-2.4 * f))
            p.co = (0.07 + 0.62 * whip * sin(2.7 * s - 17 * f), -0.5 * whip * cos(2.1 * s - 13 * f), z0 + s, 1)
        burst(t, [(0.07, -0.03, H + 2)], 0 if not 0 < a < 0.4 else 1 - a, 0.6, 0.9)
        kick = 0.06 * math.exp(-6 * a) if a > 0 else 0.001
        cam((-0.6 + 0.15 * u, -1.5, H + 2.0), (0.03, 0.05, H + 1.5), 19, -7 + 5 * u, kick)

    return snap


def riders(c, mike=False):
    """Occupants for the side views."""
    if not mike:
        r, lids = victim()
        return [r]
    return [cast("mike"), companion()[0]]


def cutaway(n):
    building = shaft(range(-9, 5) if n == "drop" else range(-3, 4))
    c = Car(("left",))
    outside_car(c)
    c.light(66, 14, 44)
    c.fill.location = (-3.2, -0.8, 1.6)
    c.fill.rotation_euler = (V((0, 0, 1.1)) - c.fill.location).to_track_quat("-Z", "Y").to_euler()
    ks = range(-6, 2) if n == "drop" else range(-3, 3) if n == "speed" else range(-1, 2)
    for k in ks:
        q = lamp((-0.3, -2.6, k * FLOOR + 2.5), 88, "ffcb8c", 1.0, (0.4, -1.8, k * FLOOR + 0.4), building)
    lamp((-5, -2, 5), 330, "8bbbe0", 3, (0, 0, 0))
    if n in ("climb", "slip", "toll"):
        lamp((-2.6, -2.2, 0.6), 60, "9ed0ff", 1.0, (0, -0.9, 0.3))
        lamp((-1.4, 0.7, 0.2), 38, "ffc890", 0.8, (0.2, -0.6, -0.6))
    burst = sparks(60)
    hung = 1.5
    if n in ("speed", "drop", "hang"):
        r = riders(c)[0]
    elif n == "between":
        r, w = riders(c, True)
    elif n in ("climb", "slip"):
        r = riders(c)[0]
    if n == "toll":
        warn = led("ff1a0c", 1.0)
        arrow = obj(None, (-0.2, -0.86, 0))
        rod((0, 0, 1.12), (0, 0, 0.12), 0.055, warn, arrow)
        mesh((0, 0, 0), [(0, -0.2, 0.16), (0, 0.2, 0.16), (0, 0, -0.18), (0.08, -0.2, 0.16), (0.08, 0.2, 0.16), (0.08, 0, -0.18)],
             [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], warn, arrow)
    rails = [(1.36, y, z) for y in (-0.34, 0.34) for z in (-0.25, H + 0.2)]

    def fall(t, u, n):
        if n == "speed":
            s = t - SHOTS[n][0]
            building.location.z = (7 * s + 1.1 * s * s) % FLOOR
            leap = when(2, "jump") - 0.05
            hop = max(0, sin(pi * clamp((t - leap) / 0.55)))
            ready = smooth(t, leap - 0.5, leap) * (t < leap + 0.6)
            body(r, (0, 0, 0.03 + 0.26 * hop), -62, 0.03 + 0.2 * ready * (1 - hop), 5 + 16 * ready * (1 - hop), width=0.17, back=0.08 * ready)
            for sd, i in sides:
                point(r, sd + "Arm", (i * 0.6, -0.4, -0.8 + 1.2 * hop))
                point(r, sd + "ForeArm", (i * 0.3, -0.8, 0.1 + 0.7 * hop))
            c.flicker(1.1, 0.25)
            burst(t, rails, 0)
            cam((-8.6, -1.05, 1.7), (0, -1.05, 1.16), 41, 0, 0.003)
        elif n == "drop":
            s = t - SHOTS[n][0]
            z = -0.4 * s - 4.3 * s * s
            c.root.location.z = z
            body(r, (0, 0.05, z + 0.02 + 0.09 * smooth(s, 0, 0.5)), -58, 0.06, -7, width=0.2, lift=(0.05, 0.09), toe=(20, 30))
            for sd, i in sides:
                point(r, sd + "Arm", (i * 0.9, -0.2, 0.1 + 0.2 * sin(t * 9 + i)))
                point(r, sd + "ForeArm", (i * 0.5, -0.4, 0.7))
            tumble_lights(c, t, 1.6)
            burst(t, [(p[0] - 0.1, p[1], p[2] + z) for p in rails], 0.75 * smooth(s, 0.1, 0.5), 2.4, 0.35)
            q = z + 1.5 * smooth(s, 0.2, 1.7)
            cam((-6.7 + 0.5 * u, -1.0, 2.6 + q), (0, -0.85, 1.25 + z + 0.35 * smooth(u, 0.2, 1)), 36, -4 + 9 * u, 0.012)
        elif n == "hang":
            z = hung + 0.03 * sin(t * 7) * (1 - u)
            c.root.location.z = z
            body(r, (0, -0.1, z), -20, 0.06, 13, width=0.17, stagger=0.06, lift=(0, 0.05), toe=(0, 18))
            look(r, 24, 0, -20)
            c.flicker(1.25 - 0.4 * (sin(t * 29) > 0.75), 0.2)
            burst(t, rails, 0)
            cam((-7.3 + 0.5 * u, -0.95, 1.75), (0, -0.95, 1.62), 36, 0, 0.002)
        elif n == "between":
            s = smooth(u, 0, 0.36)
            z = hung + 1.9 * (1 - s) ** 2
            c.root.location.z = z
            v = 1 - s
            for who, y, yaw, i in ((r, -0.12, -50, 1), (w, 0.48, -70, -1)):
                body(who, (0.12 * i, y, z), yaw, 0.05 + 0.1 * v, 5, width=0.15)
                look(who, -4, 0, 18 * sin(t + i))
            c.flicker(1.25, 0.35 * beat(t))
            c.open(0.0)
            burst(t, [(p[0] - 0.1, p[1], p[2] + z) for p in rails], 1 - smooth(u, 0.1, 0.42), 1.6, 0.4)
            cam((-7.4 + 0.6 * u, -0.95, 1.9), (0, -0.95, 1.6), 36, 0, 0.012 * v)
        elif n == "toll":
            c.root.location.z = hung
            c.open(0.9)
            c.flicker(0.9 - 0.25 * (sin(t * 31) > 0.8), 0.3 + 0.2 * sin(t * 5))
            burst(t, rails, 0)
            v = ease(u)
            arrow.location.z = 0.1 - 0.2 * ((t * 1.6) % 1)
            cam((-5.6 + 1.1 * v, -1.5 + 0.1 * v, 1.5 - 0.25 * v), (0, -1.22, 1.22 - 0.35 * v), 38, 0, 0.001)
        else:
            c.root.location.z = hung
            c.open(0.95)
            c.flicker(1.15 - 0.3 * (sin(t * 27) > 0.8), 0.2)
            burst(t, rails, 0)
            a = SHOTS["climb"][0]
            s = smooth(t, a - 0.1, SHOTS["climb"][1])
            f = max(0, t - SHOTS["slip"][0] - 0.1)
            swing = 9 + 17 * s + 8 * smooth(f, 0, 0.35)
            sill = V((0.02, -1.15, hung + 0.03))
            rig.pose(r, "rest")
            q = Q((0, 0, 1), rad(180)) @ Q((1, 0, 0), rad(-swing))
            r.rotation_euler = q.to_euler()
            # Shoulders hang below the sill by the length of his arms.
            hold = V((0, -0.36, 1.62 + 0.36 * s))
            r.location = sill + V((0, 0, 0.02)) - q @ hold + V((0, 0.55 * f, -4.9 * f * f - 0.5 * f))
            look(r, 22 - 30 * smooth(f, 0, 0.2), 0, 8 * sin(t * 9))
            kick = sin(t * 11)
            for sd, i in sides:
                rotate(r, sd + "Shoulder", xyz(0, -i * 20 * s, 0))
                point(r, sd + "UpLeg", (i * 0.1, -0.28 - 0.2 * kick * i, -1))
                point(r, sd + "Leg", (i * 0.06, 0.35 + 0.2 * kick * i, -1))
                absolute(r, sd + "Foot", xyz(34))
                grip = sill + V((-i * 0.24, 0.03, 0.02))
                if f > 0:
                    grip = grip + V((0, -0.02, -4.9 * f * f - 0.4 * f + 0.06 * sin(pi * min(1, f * 4))))
                contact(r, sd, grip, grip + V((-i * 0.4, -0.55, -0.35)), (0, 1, 0.12), (0, 0, -1), 20)
            cam((-4.9 + 0.25 * s, -1.75, 1.15 - 0.2 * s), (0, -1.12, 0.95 - 0.3 * s - 0.8 * smooth(f, 0, 0.5)), 33, 2 * s, 0.003)

    if n in ("speed", "hang", "drop", "climb", "slip"):
        return fall
    return fall


def pit(n):
    shaft(range(-9, 1))
    box((-1.75, 0, -14), (0.2, 3.1, 40), mat("34434d", 0.8, grain=5))
    for k in range(-7, 1):
        lamp((0.2, -2.0, k * FLOOR + 2.0), 52, "ffc27c", 0.8, (0.2, 0.5, k * FLOOR + 0.6))
    lamp((-0.8, 0.5, 1.4), 26, "9ed0ff", 0.7, (0.2, -0.3, -3))
    shoe = obj()
    sole = mat("171314", 0.5)
    hide = mat("8a5633", 0.35)
    box((0, -0.03, 0), (0.1, 0.3, 0.03), sole, 0.014, shoe)
    ball((0, -0.09, 0.035), (0.1, 0.2, 0.085), hide, shoe)
    ball((0, 0.05, 0.055), (0.092, 0.16, 0.13), hide, shoe)

    def go(t, u, n):
        s = u * 2.1
        eye = V((0.1, -0.15, 1.25 - 0.3 * u))
        ray = (V((0.12, -0.47, -6)) - eye).normalized()
        shoe.location = eye + ray * (0.85 + 0.9 * s + 2.6 * s * s) + V((0.1 - 0.12 * s, 0.1 - 0.05 * s, 0))
        shoe.rotation_euler = (3 * s + 0.4, 5.1 * s, 2 * s)
        cam((0.1, -0.15, 1.25 - 0.3 * u), (0.12, -0.12 - 0.35, -6), 24, 12 * u, 0.0008)

    return go


def left_behind(n):
    c = interior(warm=70, cool=20, red=30)
    c.open(0.95)
    leather = mat("7a3f22", 0.42, grain=60)
    b = obj(None, (0.1, 0.1, 0.2))
    b.rotation_euler = (0, 0, 0.4)
    box((0, 0, 0), (0.44, 0.13, 0.34), leather, 0.022, b)
    box((0, -0.066, 0.08), (0.42, 0.02, 0.15), "5f2f19", 0.01, b)
    for i in (-1, 1):
        box((i * 0.12, -0.08, 0.02), (0.045, 0.015, 0.06), mat("ebc47e", 0.32, 0.8), 0.006, b)
        rod((i * 0.075, 0, 0.16), (i * 0.066, 0, 0.215), 0.012, leather, b)
    rod((-0.066, 0, 0.215), (0.066, 0, 0.215), 0.013, leather, b)
    fly = papers(5, 11)

    def go(t, u, n):
        fly(3, 0, (0, 0.2, 0.014), (0.75, 0.6, 0.002))
        for k, o in enumerate(fly.items):
            o.rotation_euler = (0, 0, k * 1.3)
            o.location.z = 0.012 + 0.002 * k
        c.flicker(0.9 if int(u * 13) not in (2, 5, 6, 9) else 0.3, 0.3)
        c.digits.data.body = "--"
        cam((0.5 - 0.2 * u, -2.55 + 0.55 * u, 0.85), (0.08, 0.1, 0.42), 38, 0, 0.0005)

    return go


# ---------------------------------------------------------------- the joke


def blob(parts, m, voxel=0.017, soften=9):
    """One soft body fused from ellipsoids."""
    g = bmesh.new()
    for p, d, *turn in parts:
        q = Matrix.LocRotScale(V(p), Euler([rad(a) for a in (turn[0] if turn else (0, 0, 0))]), V(d) * 0.5)
        bmesh.ops.create_uvsphere(g, u_segments=24, v_segments=14, radius=1, matrix=q)
    d = bpy.data.meshes.new("blob")
    g.to_mesh(d)
    g.free()
    d.materials.append(m)
    o = obj(d)
    q = o.modifiers.new("fuse", "REMESH")
    q.mode = "VOXEL"
    q.voxel_size = voxel
    q.use_smooth_shade = True
    q = o.modifiers.new("soft", "SMOOTH")
    q.iterations = soften
    q.factor = 0.6
    return o


def chain(points, r0, r1, n=6):
    out = []
    for a, b in zip(points, points[1:]):
        for k in range(n):
            out.append(V(a).lerp(V(b), k / n))
    return [((*p,), (2 * mix(r0, r1, i / len(out)),) * 3) for i, p in enumerate(out)]


def roo(n):
    c = interior(warm=96, cool=42, red=0)
    fur = mat("b0703f", 0.75, grain=70)
    cream = mat("e9cfa6", 0.8, grain=70)
    root = obj()
    parts = [((0, 0.08, 0.56), (0.5, 0.48, 0.62)), ((0, 0.0, 0.98), (0.36, 0.32, 0.62)), ((0, -0.05, 1.32), (0.19, 0.2, 0.34)),
             ((0, -0.1, 1.55), (0.21, 0.27, 0.22)), ((0, -0.25, 1.5), (0.13, 0.24, 0.125))]
    for i in (-1, 1):
        parts += [((0.21 * i, 0.0, 0.42), (0.23, 0.46, 0.42), (-20, 0, 0)), ((0.21 * i, 0.1, 0.16), (0.12, 0.34, 0.16), (25, 0, 0)),
                  ((0.2 * i, -0.17, 0.05), (0.13, 0.56, 0.1)),
                  ((0.082 * i, -0.04, 1.76), (0.085, 0.05, 0.34), (0, 14 * i, 0))]
    parts += chain([(0, 0.28, 0.42), (0.1, 0.55, 0.16), (0.42, 0.66, 0.07), (0.72, 0.55, 0.06)], 0.12, 0.045)
    parts += chain([(0.17, -0.04, 1.14), (0.27, -0.14, 0.98), (0.17, -0.31, 1.03)], 0.055, 0.045)
    parts += chain([(-0.17, -0.04, 1.14), (-0.29, -0.16, 1.0), (-0.2, -0.34, 1.2)], 0.055, 0.045)
    skin = blob(parts, fur)
    skin.parent = root
    belly = blob([((0, -0.1, 0.75), (0.33, 0.3, 0.6)), ((0, -0.29, 1.475), (0.1, 0.17, 0.08))], cream)
    belly.parent = root
    for i in (-1, 1):
        ball((0.083 * i, -0.064, 1.78), (0.045, 0.02, 0.23), "d99a86", root).rotation_euler.y = rad(14 * i)
        ball((0.074 * i, -0.2, 1.585), (0.05, 0.04, 0.06), mat("120c0a", 0.08), root)
        ball((0.066 * i, -0.222, 1.6), (0.013, 0.01, 0.015), led("ffffff", 3), root)
    ball((0, -0.37, 1.515), (0.066, 0.045, 0.045), mat("1d1210", 0.2), root)
    red, brass = mat("b3261f", 0.5), mat("e8b64a", 0.25, 0.8)
    # Bellhop cap, collar and bow tie.
    cyl((0, -0.09, 1.69), 0.088, 0.075, red, root)
    cyl((0, -0.09, 1.663), 0.092, 0.02, brass, root)
    ball((0, -0.09, 1.733), (0.028, 0.028, 0.02), brass, root)
    cyl((0, -0.05, 1.235), 0.118, 0.05, red, root)
    for i in (-1, 1):
        ball((0.055 * i, -0.165, 1.225), (0.09, 0.045, 0.07), red, root)
    ball((0, -0.18, 1.225), (0.032, 0.035, 0.036), brass, root)
    w = obj(None, (-0.2, -0.4, 1.24), root)
    for r, y, m in ((0.085, 0, brass), (0.073, -0.012, mat("f7f3e6", 0.3))):
        cyl((0, y, 0), r, 0.03, m, w).rotation_euler.x = pi / 2
    cyl((0, 0, 0.102), 0.013, 0.03, brass, w)
    for k in range(12):
        a = k * pi / 6
        box((0.06 * sin(a), -0.029, 0.06 * cos(a)), (0.006, 0.003, 0.014), "20242a", 0, w).rotation_euler.y = a
    hand = obj(None, (0, -0.031, 0), w)
    box((0, 0, 0.026), (0.007, 0.004, 0.06), "d4281c", 0, hand)
    w.rotation_euler = (0, 0, 0.1)
    lamp((0.3, -1.9, 1.9), 26, "fff1da", 0.8, (0, 0, 1.3))
    for o in root.children_recursive:
        o["cast"] = True

    def go(t, u, n):
        hand.rotation_euler.y = t * 7
        leap = when(3, "jump") - 0.12
        s = clamp((t - leap) / 0.72)
        ready = smooth(t, leap - 0.35, leap) * (t <= leap) + (0.8 * math.exp(-9 * (t - leap - 0.72)) if t > leap + 0.72 else 0)
        root.location = (0.02, 0.05, 1.5 * s * (1 - s))
        root.scale = (1 + 0.06 * ready, 1 + 0.05 * ready, 1 - 0.09 * ready + 0.03 * sin(t * 5) * 0.2)
        root.rotation_euler = (0, 0.03 * sin(t * 4), 0.12 + 0.05 * sin(t * 2.3))
        c.flicker(1)
        c.digits.data.body = "1"
        cam((0.24 - 0.2 * u, -3.0 + 0.3 * u, 1.3), (0, 0, 1.12), 37, 0, 0.001)

    return go


# ---------------------------------------------------------------- Mike


def pair(n):
    """Mike and the other passenger, upright in the falling or stopped car."""
    fallen = n in ("hero", "calm", "down")
    c = interior(warm=70 if fallen else 60, cool=32, red=120 if fallen else 40)
    m = cast("mike")
    w, lids = companion()
    fly = papers(8, 9) if fallen else None
    glow = lamp((0.5, -1.3, 1.75), 9, "ffe2bd", 0.5, (0, 0, 1.55))
    if n == "dial":
        from shots import phone

        cell = phone()
        cell.scale = (1.17,) * 3

    def squat(k, t):
        """Ease from standing into a crouch, one hand behind her."""
        body(m, (-0.34, 0.1, 0.02), 38, 0.03 + 0.42 * k, 6 + 24 * k, width=0.19, stagger=0.13, back=0.03 + 0.17 * k, toe=(0, 22 * k))
        body(w, (0.4, 0.22, 0.02), -30, 0.03 + 0.34 * k, 8 + 25 * k, width=0.14, stagger=0.1, back=0.03 + 0.14 * k, toe=(0, 20 * k))

    def go(t, u, n):
        if fallen:
            fly(t, u, (0, 0.55, 1.35), (0.9, 0.35, 0.85))
            tumble_lights(c, t, 1.25)
            c.digits.data.body = str(9 - int(t * 5) % 8)
        else:
            c.flicker(0.95, 0.5 * beat(t) if n == "back" else 0.2)
            c.digits.data.body = "--"
        bob = 0.022 + 0.018 * sin(t * 5.3) if fallen else 0
        if n == "hero":
            v = smooth(t, when(6, "mike") - 0.35, when(6, "mike") + 0.25)
            body(m, (-0.2, 0.06, bob), 16 - 6 * v, 0.03, 3, width=0.2, stagger=0.06)
            look(m, -13 + 15 * v, 3 * (1 - v), -30 + 25 * v)
            face(m, t, look=-7 + 7 * v, down=-6 + 7 * v, Focus=0.9 - 0.2 * v, OpenMouth=0.02, Smile=0.12 * v)
            body(w, (0.52, 0.6, bob), -18, 0.07, 9, width=0.13)
            look(w, 10, 0, -22 + 6 * sin(t * 6))
            lids.value = 0.5
            update()
            contact(w, "Left", (0.74, HD - 0.1, 1.0), (0.98, 0.5, 0.9), (0.5, 0.6, -0.3), (0, 0.4, -1), 55)
            shrug(m, Left=0.2)
            contact(m, "Right", (-HW + 0.1, 0.42, 1.0), (-0.72, 0.56, 1.0), (-0.75, -0.2, -0.45), (-0.3, 0, -1), 50)
            cam((0.34 - 0.2 * u, -2.25 + 0.4 * u, 1.36 + 0.06 * u), (0.03, 0.02, 1.36 + 0.09 * u), 42, -5 + 5 * u, 0.007)
        elif n == "calm":
            v = smooth(u, 0.02, 0.45)
            body(m, (-0.36, 0.08, bob), 34, 0.03, 4, width=0.19, stagger=0.08)
            body(w, (0.42, 0.2, bob), -36, 0.05, 6, width=0.13)
            look(m, 7, 0, 18)
            face(m, t, look=6, down=4, Focus=0.3, Relief=0.25, OpenMouth=0.05 + 0.1 * sin(t * 9) ** 2)
            look(w, -6, 0, -14)
            lids.value = 0.4 * (1 - v)
            update()
            shrug(m, Left=0.12)
            contact(m, "Left", (joint(w, "RightArm") + V((-0.035, -0.03, 0.05))).lerp(at(m, (0.3, -0.4, 1.0)), 1 - v), (0.02, -0.4, 1.05),
                    (0.9, 0.25, 0.1), (0.35, 0.3, -1), 20)
            contact(m, "Right", (-0.46, -0.42, 1.2 - 0.1 * sin(pi * u)), (-0.75, -0.1, 0.95), (0.45, -0.75, 0.35), (0.1, -0.2, -1), 9)
            cam((0.18, -2.5 + 0.14 * u, 1.42), (0.02, 0.02, 1.3), 40, 2, 0.007)
        elif n == "down":
            k = smooth(t, when(8, "he gets") - 0.12, SHOTS[n][1] - 0.1)
            squat(k, t)
            look(m, 12 + 8 * k, 0, 26)
            face(m, t, look=6, down=6, Focus=0.7, OpenMouth=0.08)
            look(w, 16 * k, 0, 8)
            lids.value = 0.35
            update()
            shoulder = joint(w, "Spine2")
            contact(m, "Left", shoulder + V((-0.04, 0.16, 0.03)), (0.0, -0.1, 1.3 - 0.4 * k), (0.95, 0.2, 0.1), (0.1, -1, -0.1), 14)
            contact(m, "Right", V((-0.62, -0.38, 0.95)).lerp(V((-0.66, -0.36, 0.06)), k), (-0.95, 0.15, 0.7 - 0.2 * k), (-0.1, -0.9, -0.25), (0, -0.1, -1), 7)
            for s, i in sides:
                goal = V((0.4 + 0.3 * i, -0.3, 0.98)).lerp(V((0.42 + 0.26 * i, -0.36, 0.05)), k)
                contact(w, s, goal, (0.4 + 0.62 * i, 0.0, 0.7 - 0.2 * k), (0.1 * i, -0.95, -0.2), (0, -0.1, -1), 8)
            cam((0.25 - 0.1 * u, -2.75, 1.45 - 0.35 * k), (0, 0, 1.18 - 0.52 * k), 37, -3 + 4 * u, 0.008)
        elif n in ("back", "stay"):
            v = 0.5 * sin(t * 1.9)
            body(m, (-0.3, 0.62, 0), 8, 0.012, 2, width=0.18, stagger=0.03)
            body(w, (0.34, 0.66, 0), -6, 0.012, 2, width=0.13, stagger=0.03)
            look(m, 1 + v, 0, 14 if n == "back" else -4)
            face(m, t, Relief=0.35, Smile=0.12, OpenMouth=0.03)
            look(w, 0, 0, -16 if n == "back" else 6)
            lids.value = 0.12
            update()
            shrug(m, Left=0.1)
            contact(m, "Left", joint(w, "RightArm") + V((0.12, 0.13, 0.03)), (0.0, 0.75, 1.0), (0.95, 0.15, -0.1), (0, -1, -0.15), 16)
            z = 0.12 if n == "stay" else 0
            cam((0.35 - 0.3 * u - 4 * z * 0.6, -2.7 + 0.25 * u + 5 * z, 1.35 + z), (0.0, 0.5, 1.12 + 2 * z), 36 + 60 * z, 0, 0.0008)
        elif n == "dial":
            k = smooth(u, 0.02, 0.4)
            body(m, (-0.02, 0.35, 0), 12, 0.02, 3, width=0.18)
            look(m, 17 - 4 * k, 0, -12)
            face(m, t, look=-3, down=9, Focus=0.75, OpenMouth=0.03)
            body(w, (0.62, 0.72, 0), -34, 0.012, 2, width=0.13)
            look(w, 4, 0, -18)
            update()
            cell.location = (-0.12, -0.13 + 0.03 * (1 - k), 1.33 + 0.08 * k)
            cell.rotation_euler = (0.2, -0.1, 0.42)

            def on(p):
                return cell.location + cell.rotation_euler.to_quaternion() @ (V(p) * 1.17)

            q = cell.rotation_euler.to_quaternion()
            contact(m, "Right", on((-0.032, 0.006, -0.007)), (-0.52, 0.1, 1.05), q @ V((-0.92, -0.22, 0.21)), q @ V((0, -1, 0)), 24)
            back = transform(m).to_quaternion().inverted() @ q
            for j in range(1, 4):
                point(m, "RightHandThumb" + str(j), back @ V((0.75, 0.45, 0.45)))
            tap = smooth(t, when(11, "nine") - 0.2, when(11, "nine"))
            contact(m, "Left", on((0.008 + 0.05 * (1 - tap), -0.016 - 0.04 * (1 - tap), -0.04)), (0.36, -0.1, 1.1), (-1, -0.05, 0.61), (0, 1, -0.64), 36, True)
            cam((0.22 - 0.1 * k, -1.22 + 0.08 * u, 1.5), (-0.05, 0.05, 1.45), 41, 0, 0.0008, 5)

    return go


def floor(n):
    """Both flat on their backs."""
    c = interior(hide=("ceil", "front") if n != "cover" else ("left", "ceil"), warm=58, cool=20, red=110)
    m = cast("mike")
    w, lids = companion()
    c.fill.location = (0.4, -1.2, 3.2)
    c.fill.rotation_euler = (V((0, 0.2, 0)) - c.fill.location).to_track_quat("-Z", "Y").to_euler()
    lamp((-1.6, 0.3, 2.4), 34, "b9deff", 1.2, (0, 0.3, 0.1))
    rng = random.Random(12)
    chips = []
    for k in range(13):
        s = rng.uniform(0.07, 0.27)
        o = box((0, 0, 0), (s, s * rng.uniform(0.5, 1), 0.016), "cdd0cb" if k % 3 else steel(), 0.003)
        chips.append((o, rng.uniform(-0.85, 0.85), rng.uniform(-0.6, 0.95), rng.uniform(0, 0.75), rng.uniform(-3, 3), rng.uniform(-3, 3)))

    def go(t, u, n):
        for r, x, z in ((m, -0.47, 0.135), (w, 0.5, 0.12)):
            y = -0.98 if r is m else -0.8
            lying(r, (x, y), 0, z + (0.012 + 0.008 * sin(t * 6 + x) if n != "odds" else 0), 0, 0.13 if n != "flat" else 0.2)
            if n == "flat":
                spread_arms(r, 0.62, -0.8)
        shield_k = {"flat": 0, "cover": smooth(u, 0.0, 0.27), "odds": 1}[n]
        if n != "flat":
            for r in (m, w):
                for s, i in sides:
                    point(r, s + "Arm", (i * 0.62, 0.05, -0.8))
                    point(r, s + "ForeArm", (i * 0.4, 0, -0.9))
                if shield_k:
                    shield(r, shield_k)
        face(m, t, look=0, down=0, Focus=0.75, Pain=0.2 * (n == "cover"), OpenMouth=0.03, **({"CloseEyes": 0.9 * smooth(u, 0.5, 0.62)} if n == "cover" else {}))
        lids.value = 0.5 + 0.7 * (n == "cover") * smooth(u, 0.3, 0.6)
        go_at = when(8, "pieces") - 0.12
        for o, x, y, d, a, b in chips:
            age = max(0, t - go_at - d)
            z = 2.5 - 4.9 * age * age
            ground = 0.02 if abs(x) > 0.9 else 0.02
            o.hide_render = n == "flat" or age == 0
            o.location = (x, y, max(ground, z))
            s = min(age, 0.7)
            o.rotation_euler = (a * s if z > ground else 0.05 * a, b * s if z > ground else 0.03 * b, a + s)
        tumble_lights(c, t, 1.3)
        if n == "flat":
            cam((0.05, -0.32 + 0.1 * u, 4.35 - 0.35 * u), (0.0, -0.02, 0), 38, -9 + 14 * u, 0.008)
        elif n == "cover":
            cam((-2.05 + 0.2 * u, -0.35, 1.42 - 0.1 * u), (0.02, 0.47, 0.2), 36, 2 - 5 * u, 0.008)
        else:
            cam((-0.22, 0.12, 2.9 - 0.4 * u), (-0.2, 0.46, 0.1), 38, 9 - 8 * u, 0.006)

    return go


def governor(n):
    """Overspeed governor, drawn as a clear working machine: sheave, two weights, trip jaw."""
    wall = mat("2b4450", 0.7, grain=5)
    box((0, 1.2, 1.2), (6, 0.1, 6), wall)
    box((0, 0.4, -0.1), (6, 3, 0.2), mat("42505a", 0.5, 0.2, grain=5))
    for x in (-1.1, 1.0):
        box((x, 1.12, 1.4), (0.5, 0.1, 1.5), mat("7e5236", 0.4), 0.03)
        for k in range(4):
            box((x, 1.06, 0.95 + 0.27 * k), (0.34, 0.02, 0.03), "26333b", 0.004)
    for i in (-1, 1):
        box((i * 0.2, 0.18, 0.62), (0.1, 0.12, 1.25), mat("d8912f", 0.36), 0.02)
    box((0, 0.18, 0.05), (1.0, 0.5, 0.1), mat("d8912f", 0.36), 0.02)
    wheel = obj(None, (0, 0, 1.32))
    hub = steel("8a9ba5", 0.34)

    def disc(r, y, d, m, par):
        o = cyl((0, y, 0), r, d, m, par)
        o.rotation_euler.x = pi / 2
        return o

    ring = pipe([(0.5 * cos(a * pi / 6), 0, 0.5 * sin(a * pi / 6)) for a in range(12)], 0.034, steel("c4ced2", 0.28), wheel)
    ring.data.splines[0].use_cyclic_u = True
    ring.data.bevel_resolution = 4
    ring.data.resolution_u = 12
    for k in range(6):
        a = k * pi / 3
        rod((0.08 * cos(a), 0.02, 0.08 * sin(a)), (0.48 * cos(a), 0.02, 0.48 * sin(a)), 0.026, hub, wheel)
    disc(0.11, 0, 0.14, hub, wheel)
    disc(0.05, -0.08, 0.06, mat("e8b64a", 0.25, 0.8), wheel)
    orange = mat("ee5a24", 0.3)
    arms = []
    for k in (0, 1):
        o = obj(None, (0.2 * cos(k * pi), -0.09, 0.2 * sin(k * pi)), wheel)
        o.rotation_euler.y = -k * pi
        box((0.02, 0, 0.13), (0.07, 0.05, 0.3), orange, 0.02, o)
        ball((0.02, 0, 0.28), (0.17, 0.09, 0.17), orange, o)
        disc(0.026, -0.03, 0.03, hub, o)
        arms.append(o)
    ropes = [rod((i * 0.5, 0, -3), (i * 0.5, 0, 1.32), 0.021, steel("d5dcde", 0.3)) for i in (-1, 1)]
    marks = [box((i * 0.5, -0.02, 0), (0.05, 0.05, 0.07), mat("e8b64a", 0.3), 0.01) for i in (-1, 1) for _ in range(5)]
    jaw = obj(None, (0.86, -0.02, 0.82))
    box((0, 0, 0), (0.42, 0.13, 0.16), mat("b8281c", 0.32), 0.03, jaw)
    box((-0.23, 0, 0), (0.07, 0.15, 0.2), steel("d5dcde", 0.25), 0.012, jaw)
    box((1.0, 0.1, 0.82), (0.16, 0.24, 0.5), steel("5f707a", 0.4), 0.02)
    burst = sparks(44)
    lamp((-1.3, -1.9, 2.7), 170, "ffd9a6", 1.0, (0, 0, 1.2))
    lamp((1.7, -1.2, 1.7), 105, "7cc7ff", 0.9, (0, 0, 1.1))
    lamp((0.1, 0.8, 2.6), 60, "ff9a50", 0.6, (0, 0.2, 1.2))

    def go(t, u, n):
        trip = when(9, "trips") - 0.02
        s = t - SHOTS[n][0]
        e = trip - SHOTS[n][0]

        def angle(x):
            return 5 * x + 5.5 * x * x

        x = min(s, e)
        after = max(0, s - e)
        a = angle(x) + (0.5 * (1 - math.exp(-9 * after)))
        wheel.rotation_euler.y = a
        swing = smooth(s, 0.15, e)
        for o, k in zip(arms, (0, 1)):
            o.rotation_euler.y = -k * pi + rad(8 + 62 * swing)
        jaw.location.x = 0.86 - 0.092 * smooth(after, 0, 0.09)
        for k, o in enumerate(marks):
            i = -1 if k < 5 else 1
            z = (k % 5) * 0.45 + i * -0.5 * a
            o.location.z = -0.75 + (z % 2.25)
            o.hide_render = o.location.z > 1.3
        burst(t, [(0.52, -0.05, 0.82)], 0 if not 0 < after < 0.55 else 1 - after, 0.8, 0.6)
        cam((-0.35 + 0.3 * u, -2.75 + 0.25 * u, 1.5), (0.1, 0, 1.12), 36, 0, 0.002 + 0.02 * math.exp(-8 * after) * (after > 0))

    return go


def safety(n):
    """Wedges under the car floor close on the guide rail."""
    s1 = steel("93a4ad", 0.33)
    rail = obj()
    box((0, 0.02, 0), (0.075, 0.24, 14), steel("c6d0d4", 0.24), 0.006, rail)
    box((0, 0.16, 0), (0.3, 0.04, 14), steel("8a9aa3", 0.35), 0.006, rail)
    for k in range(-14, 15):
        for i in (-1, 1):
            o = cyl((i * 0.1, 0.13, k * 0.5), 0.022, 0.03, mat("e8b64a", 0.3, 0.6), rail)
            o.rotation_euler.x = pi / 2
    box((0, 1.0, 0), (6, 0.1, 14), mat("2b4450", 0.8, grain=4), 0)
    for k in range(-5, 6):
        box((0, 0.93, k * 1.2), (6, 0.05, 0.1), "3c5865", 0, rail)
    # Car underside and the housing.
    box((0, -0.1, 1.05), (2.4, 1.2, 0.2), mat(teal, 0.4, 0.25), 0.03)
    for i in (-1, 1):
        box((i * 0.62, -0.02, 0.9), (0.95, 0.24, 0.16), s1, 0.02)
        for k in range(3):
            o = cyl((i * (0.35 + 0.27 * k), -0.15, 0.9), 0.03, 0.03, mat("e8b64a", 0.3, 0.6))
            o.rotation_euler.x = pi / 2
    house = []
    for i in (-1, 1):
        # Sloped guide: thick at the top, so a wedge pulled up is squeezed inwards.
        v = [(0.16, -0.13, 0.0), (0.56, -0.13, 0.0), (0.56, -0.13, 0.82), (0.3, -0.13, 0.82)]
        v = [(0.36, -0.13, -0.05), (0.62, -0.13, -0.05), (0.62, -0.13, 0.82), (0.2, -0.13, 0.82)]
        v += [(x, 0.13, z) for x, _, z in v]
        f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mesh((0, 0, 0), [(i * x, y, z) for x, y, z in v], f if i > 0 else [q[::-1] for q in f], mat("d8912f", 0.36))
        w = [(0.0, -0.11, 0), (0.2, -0.11, 0), (0.08, -0.11, 0.62), (0.0, -0.11, 0.62)]
        w += [(x, 0.11, z) for x, _, z in w]
        o = mesh((0, 0, 0), [(i * x, y, z) for x, y, z in w], f if i > 0 else [q[::-1] for q in f], mat("b8281c", 0.3, 0.3))
        for k in range(6):
            box((i * 0.004, -0.112, 0.07 + 0.09 * k), (0.03, 0.012, 0.02), steel("e6ecee", 0.2), 0.002, o)
        link = rod((i * 0.12, -0.08, -0.5), (i * 0.12, -0.08, 0.04), 0.02, s1, o)
        house.append((o, i))
    burst = sparks(110)
    hot = lamp((0, -0.35, 0.3), 0, "ff9a3c", 0.25)
    lamp((-1.2, -1.8, 0.2), 62, "ffdcae", 0.9, (0, 0, 0.4))
    lamp((1.4, -1.4, 1.0), 60, "7cc7ff", 0.8, (0, 0, 0.4))
    grab = SHOTS["bite"][0] + 0.28 if n == "bite" else when(9, "bite") - 0.04

    def go(t, u, n):
        k = smooth(t, grab - 0.12, grab)
        for o, i in house:
            o.location = (i * mix(0.145, 0.04, k), 0, mix(-0.32, 0.02, k))
        # The rail streams up while the car falls, then slows to a stop.
        s = t - SHOTS[n][0]
        g = grab - SHOTS[n][0]
        v0, stop = 9.0, 0.8
        x = min(s, g) * v0 + (0 if s < g else v0 * stop / 2 * (1 - (1 - min(1, (s - g) / stop)) ** 2))
        rail.location.z = x % 1.0 if False else ((x + 0.25) % 0.5)
        bite = (s > g) * max(0, 1 - (s - g) / (stop + 0.2))
        burst(t, [(-0.04, -0.12, 0.35), (0.04, -0.12, 0.35), (-0.04, -0.12, 0.6), (0.04, -0.12, 0.6)], bite, 2.1, 0.75)
        hot.data.energy = 55 * bite * (0.7 + 0.3 * sin(t * 70))
        side = -1 if n == "bite" else 1
        cam((side * (0.55 - 0.3 * u), -2.15 + 0.2 * u, 0.02), (0, 0, 0.36), 34 if n == "bite" else 37, side * (6 - 6 * u), 0.003 + 0.022 * bite)

    return go


def hands(n):
    """Leave the doors, press the alarm, pick up the phone."""
    c = interior(hide=("back",) if n == "alone" else ("front",), warm=74, cool=26, red=20)
    m = cast("mike")
    if n == "alone":
        w, lids = companion()
        c.fill.location = (0.6, 2.2, 1.9)
        c.fill.rotation_euler = (V((0, -0.8, 1.2)) - c.fill.location).to_track_quat("-Z", "Y").to_euler()
        lamp((-0.6, 0.9, 1.9), 20, "ffe2bd", 0.7, (0.1, -0.7, 1.5))
    else:
        lamp((-0.1, -1.5, 1.9), 15, "ffe8cd", 0.6, (-0.9, -0.5, 1.4))
    if n == "phone":
        line, cord = strand(220, 0.006)
        line.data.materials[0] = mat("20262b", 0.4)

    def go(t, u, n):
        c.flicker(1, 0.45 * beat(t))
        c.digits.data.body = "--"
        if n == "alone":
            v = smooth(u, 0, 0.5)
            # He turns his back on the seam and waves her off it.
            body(m, (0.2, -0.68, 0), 156, 0.02, 2, width=0.2, stagger=0.04)
            shake = 15 * sin(u * 13) * (u > 0.12)
            look(m, 3, 0, 9 + shake)
            face(m, t, look=2, Focus=0.55, OpenMouth=0.06)
            body(w, (-0.62, 0.0, 0), 118, 0.012, 2, width=0.13)
            look(w, 0, 0, 8)
            update()
            shrug(m, Right=0.15)
            contact(m, "Right", at(m, (-0.36 + 0.03 * sin(u * 13), -0.4, 1.3 + 0.05 * v)), at(m, (-0.55, -0.02, 0.95)), to(m, (-0.05, -0.12, 1)), to(m, (0, -1, -0.1)), 5)
            hang_arm(m, "Left", 1, 0.02, 0.3)
            cam((0.12 + 0.1 * u, 1.95, 1.5), (0.17, -0.7, 1.32), 38, 0, 0.0008)
        elif n == "alarm":
            press = smooth(t, when(11, "alarm") - 0.18, when(11, "alarm"))
            back = 0.012 * press
            body(m, (-0.5, -0.36, 0), -48, 0.03, 6, width=0.18)
            look(m, 14, 0, -6)
            face(m, t, down=8, Focus=0.7)
            c.alarm.location.y = -0.02 + back
            p = c.cop.location + V((0.045 - back, -0.075, -0.12))
            update()
            contact(m, "Right", p + V((0.12 * (1 - press), 0.02 * (1 - press), 0.015)), (-0.62, -0.02, 0.9), (-0.9, -0.38, 0.05), (-0.1, 0.1, -1), 48, True)
            hang_arm(m, "Left", 1, 0.1, 0.3)
            cam((-0.14 + 0.08 * u, -1.5, 1.42), (-0.9, -0.58, 1.18), 47, -2, 0.0008, 7)
        else:
            k = smooth(u, 0.0, 0.42)
            body(m, (-0.4, -0.3, 0), -6, 0.02, 3, width=0.18)
            look(m, 4, -5, 9)
            face(m, t, look=5, Focus=0.35, OpenMouth=0.05 + 0.13 * sin(t * 15) ** 2 * k)
            update()
            ear = joint(m, "Head") + to(m, (-0.112, -0.045, 0.035))
            start = c.cop.location + V((0.16, 0, -0.42))
            p = start.lerp(ear, k)
            grip = to(m, (-0.03, -0.25, 1))
            for o in (c.handset,):
                o.parent = None
                o.location = p
                # Receiver side faces the head.
                o.rotation_euler = (Q((0, 0, 1), rad(-6 + 90)) @ Q((1, 0, 0), rad(14))).to_euler()
            contact(m, "Right", p + to(m, (-0.03, -0.012, -0.02)), at(m, (-0.52, -0.2, 1.08)), to(m, (0.42, -0.55, 0.62)), to(m, (1, 0.15, 0.05)), 40)
            hang_arm(m, "Left", 1, 0.1, 0.3)
            foot = p - V((0, 0, 0.12))
            root = c.cop.location + V((0.05, 0, -0.52))
            for j, q in enumerate(cord):
                x = j / (len(cord) - 1)
                q.co = (*(root.lerp(foot, x) + V((0.012 * sin(x * 150), 0.012 * cos(x * 150), -0.9 * x * (1 - x)))), 1)
            cam((0.0, -1.85 + 0.1 * u, 1.55), (-0.45, -0.38, 1.42), 44, 0, 0.0008, 6)

    return go


def rescue(n):
    c = interior(hide=("back",) if n == "x" else (), warm=46, cool=9, red=10)
    c.fill.location = (0.4, 0.95, 2.1)
    c.fill.rotation_euler = (V((0, -1, 1.2)) - c.fill.location).to_track_quat("-Z", "Y").to_euler()
    for o in c.g["back"].children_recursive:
        o.hide_render = True
    f, wear = firefighter()
    g, wear2 = firefighter() if False else (None, None)
    m = cast("mike")
    w, lids = companion()
    # Landing with a lit corridor.
    box((0, -4.2, -0.05), (5, 6, 0.1), mat("8b6d52", 0.4, grain=6))
    box((0, -5.2, 1.5), (5, 0.1, 3.2), mat("d3a873", 0.7, grain=4))
    for i in (-1, 1):
        box((i * 1.9, -3.4, 1.5), (0.1, 4, 3.2), mat("b98757", 0.7, grain=4))
        box((i * 1.17, -1.24, 1.05), (1.0, 0.12, 2.3), "55636b")
    box((0, -1.24, 2.4), (3.4, 0.12, 0.55), "55636b")
    box((0, -5.12, 1.1), (1.0, 0.06, 2.2), "3f6673", 0.02)
    box((0, -5.08, 2.5), (0.7, 0.04, 0.22), led("35c274", 2.2), 0.01)
    # Text faces -Y by default and the lens looks that way, so turn it round.
    label("EXIT", (0, -5.05, 2.5), 0.15, led("ffffff", 3)).rotation_euler.z = pi
    lamp((0, -3.1, 2.7), 210, "ffe3b8", 1.3, (0, -1.4, 1))
    glow = lamp((0, -2.3, 2.3), 130, "fff0d8", 0.8, (0, 0.2, 1.0))
    lamp((0.9, 0.7, 2.2), 24, "9ed0ff", 0.6, (0, -0.4, 1.3))

    def go(t, u, n):
        k = smooth(t, when(12, "open") - 0.35, when(12, "open") + 0.55)
        early = smooth(u, 0.05, 0.3)
        c.open(0.04 * early + 0.94 * k)
        glow.data.energy = 12 + 150 * k
        c.flicker(1.0, 0.3 * beat(t) * (1 - k))
        c.digits.data.body = "8"
        ask = smooth(t, when(12, "doors") - 0.1, SHOTS[n][1] - 0.15)
        body(f, (0.12, -1.7 + 0.1 * ask, 0), 180, 0.03 + 0.03 * ask, 6 + 9 * ask, width=0.2, stagger=0.1)
        look(f, 4, 0, 6)
        update()
        shrug(f, Right=0.1)
        contact(f, "Right", V((0.42, -1.35, 1.1)).lerp(V((0.22, -0.98, 1.13)), ask), (0.6, -1.62, 0.95), (-0.15, 1, 0.12), (-0.5, 0.1, 0.9), 12)
        contact(f, "Left", V((-0.42 - 0.12 * k, -1.24, 1.32)), (-0.55, -1.6, 1.05), (-0.1, 0.9, 0.4), (-1, 0.1, 0), 20)
        wear()
        step = 0.3 * ask
        body(w, (0.42, 0.0 - step, 0), -6, 0.012, 3 + 4 * ask, width=0.13, stagger=0.1 * ask)
        look(w, 2, 0, -8)
        body(m, (-0.46, 0.16 - 0.1 * ask, 0), 14, 0.012, 2, width=0.18)
        look(m, 1, 0, 22)
        face(m, t, look=6, Relief=0.4, Smile=0.35 * k, OpenMouth=0.03)
        update()
        shrug(m, Left=0.12)
        contact(m, "Left", joint(w, "Spine2") + V((-0.07, 0.14, 0.02)), (-0.02, 0.28, 0.98), (0.9, -0.12, 0.1), (0.1, -1, 0), 14)
        if ask > 0.2:
            r = smooth(ask, 0.2, 0.9)
            contact(w, "Right", V((0.3, -0.42, 0.95)).lerp(joint(f, "RightHandMiddle1") + V((0.0, 0.03, 0.035)), r), (0.1, -0.2, 0.9), (0.05, -1, 0.1), (0.1, 0, -1), 16)
        cam((-0.02 + 0.2 * u, 2.25 - 0.25 * u, 1.62), (0.02, -0.95, 1.2), 37, 0, 0.0008)

    return go


def going_home(n):
    import home

    # He leaves an elevator, not a fire: the clean shirt.
    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


SCENE = {}
for f, names in (
    (at_panel, "panic mash"), (through_doors, "claw pry"), (jump, "leap wait slam"), (ride, "office flicker"),
    (roof, "snap cables"), (cutaway, "speed drop hang climb slip between toll"), (pit, "pit"), (left_behind, "glasses"),
    (roo, "roo"), (pair, "hero calm down back dial stay"), (floor, "flat cover odds"), (governor, "governor"),
    (safety, "bite jaws"), (hands, "alone alarm phone"), (rescue, "rescue"), (going_home, "porch react chase catch hug"),
):
    for k in names.split():
        SCENE[k] = f
assert set(SCENE) == set(SHOTS), set(SCENE) ^ set(SHOTS)


def build(n):
    return Natural(SCENE[n](n))
