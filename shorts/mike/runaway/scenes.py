"""Pictures for RUN-007. Each scene function returns animate(t, u, name)."""

from road import *
from natural import Natural
from xray import *

V70 = 20.0  # metres per second the scenery slides by: slower than life, or it only strobes


def T0(n, t):
    return t - SHOTS[n][0]


def cabin_light(k=1.0, par=None):
    lamp((0.38, -0.55, 1.72), 15 * k, "fff0dc", 0.35, par=par)
    lamp((0.1, -2.4, 2.3), 70 * k, "fff4e4", 0.9, (0.3, 0, 1.2), par=par)
    # The instrument box is lit so strongly by these lamps that it must be dark plastic.
    b = mat("9fd8ff", 0.4, light=0.8).node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.02, 0.03, 0.04, 1)
    b.inputs["Emission Strength"].default_value = 0.12


def hands(r, roll=0.0, only=None):
    for s, i in sides:
        if only in (None, s):
            grip(r, s, i, roll)


# ---------------------------------------------------------------- outside, sunny


def highway(n):
    """Nothing wrong yet."""
    day(0.4)
    road = Highway(sign=True)
    car = Car("d8572e", see=0.35)
    cars = Traffic(("e6e2d8", "3f6f4a"))
    r, lids = commuter()

    def go(t, u, n):
        d = V70 * t
        road.go(d)
        roll_wheels(car, -d * 0.7)
        car.wheel.rotation_euler.z = 0
        in_seat(r, 0.4, 2)
        look(r, 0, 0, 0)
        face(r, t)
        update()
        hands(r)
        cars.v[0].location = (LANE * 2, 9 - 3 * u, 0)
        cars.v[1].location = (LANE, -26 + 2 * u, 0)
        cars.v[2].location = (LANE, 17 - 1.2 * u, 0)
        cam((-4.6 + 0.8 * u, -8.2 + 0.6 * u, 2.3 + 0.5 * u), (0.5, -0.4, 0.95), 30, 0, 0.004)

    return go


def passing(n):
    """Out from behind a truck."""
    day(0.4)
    road = Highway()
    car = Car("d8572e", see=0.35)
    cars = Traffic(("e6e2d8",))
    r, lids = commuter()

    def go(t, u, n):
        d = V70 * 1.2 * t
        road.go(d)
        roll_wheels(car, -d * 0.7)
        k = smooth(u, 0.0, 0.85)
        x = LANE * k
        car.root.location.x = x
        car.root.rotation_euler.z = rad(9 * sin(pi * k))
        in_seat(r, 0.4, 2)
        r.location.x += x
        face(r, t)
        update()
        cars.v[1].location = (0, mix(-9.5, -5.0, u), 0)
        cars.v[0].location = (LANE * 2, -24, 0)
        cam((3.4 - 0.5 * u, 9.0 - 0.8 * u, 3.3), (1.4, -5, 1.0), 30, 0, 0.005)

    return go


def curve(n):
    """The road bends. The car does not."""
    day(0.1)
    # Ground, straight run, then a bend to the left around a centre at +X.
    box((0, -60, -0.06), (420, 460, 0.1), mat("9a9a4a", 0.95, grain=5))
    move = obj(None, (0, 0, 0))
    asphalt, white, yellow = mat("4a4d52", 0.85, grain=26), mat("eceae2", 0.6), mat("f2b822", 0.55)

    def strip(r0, r1, z, m, a1=1.5, y0=60.0):
        """Straight from y0 to 0, then an arc of centre (R, 0)."""
        R = 34.0
        path = [(0, y0 * (1 - k / 6)) for k in range(6)] + [(None, a) for a in np.linspace(0, a1, 40)]
        v = []
        for x, y in path:
            for r_ in (r0, r1):
                v.append((r_, y, z) if x is not None else (R - (R - r_) * cos(y), -(R - r_) * sin(y), z))
        return mesh((0, 0, 0), v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(path) - 1)], m, move)

    strip(-3.6, 8.5, 0.0, asphalt)
    strip(-1.9, -1.74, 0.012, white)
    strip(6.9, 7.06, 0.012, yellow)
    for a in np.arange(0, 1.4, 0.13):
        R = 34.0 - 1.8
        o = box((34 - R * cos(a), -R * sin(a), 0.01), (0.15, 2.4, 0.006), white, 0, move)
        o.rotation_euler.z = -a
    steel_ = mat("c3cace", 0.35, 0.5)
    chev, black = mat("ffd21f", 0.45, light=0.5), mat("15181c", 0.6)
    for a in np.linspace(-0.12, 1.4, 34):
        R = 34.0 + 4.3
        p = (34 - R * cos(a), -R * sin(a), 0)
        for z in (0.52, 0.72):
            o = box((p[0], p[1], z), (0.07, 1.84, 0.16), steel_, 0.03, move)
            o.rotation_euler.z = -a
        o = box((p[0], p[1], 0.36), (0.12, 0.12, 0.72), mat("7d6a55", 0.8), 0.01, move)
    for a in (0.3, 0.42, 0.54, 0.66, 0.78):  # arrow boards that say: turn
        R = 34.0 + 5.4
        g = obj(None, (34 - R * cos(a), -R * sin(a), 0), move)
        g.rotation_euler.z = pi - a * 0.35
        cyl((0, 0, 0.8), 0.05, 1.6, mat("8d9296", 0.5), g)
        box((0, -0.03, 1.75), (0.95, 0.04, 1.15), chev, 0.03, g)
        for s in (-1, 1):
            q = box((0.02, -0.06, 1.75 + s * 0.2), (0.2, 0.02, 0.56), black, 0, g)
            q.rotation_euler.y = rad(s * 45)
        g.scale = (1.25,) * 3
    for k in range(10):
        oak((-14 - 5 * (k % 3), -8 - 7 * k, 0), 1.7, k, move)
    car = Car("d8572e", see=0.4)
    flash_ = Flashers(car)
    r, lids = commuter()

    def go(t, u, n):
        move.location.y = mix(-10.0, 14.0, u)
        roll_wheels(car, -40 * t)
        car.root.location.x = 0.0
        in_seat(r, 0.4, 34)
        rotate(r, "Spine2", xyz(18, 0, 8))
        look(r, 40, 0, 0)
        face(r, t)
        update()
        flash_.go(t, False, 0)
        cam((mix(2.4, 1.5, u), mix(7.6, 5.4, u), mix(3.0, 2.3, u)), (0.2, -7, 1.0), mix(27, 31, u), -4 * u, 0.006 + 0.02 * u)

    return go


def aftermath(n):
    """Broken rail, two skid marks, a hubcap that takes a while to lie down."""
    day(0.1)
    road = Highway(gap=(1, -9.0, -4.4))
    road.go(3)
    x = road.x0 - 0.35
    dark = mat("1c1d20", 0.9)
    for k in (0, 1.45):
        o = mesh((0, 0, 0), [(-0.9 + k + 0.0, 8, 0.013), (-0.65 + k, 8, 0.013), (x + 0.7 + 0.25, -6.3 + k, 0.013), (x + 0.7, -6.3 + k, 0.013)], [(0, 1, 2, 3)], dark)
    steel_ = mat("c3cace", 0.35, 0.5)
    for y, s in ((-9.0, -1), (-4.4, 1)):  # torn ends bent outward
        for z in (0.52, 0.7):
            o = box((x - 0.42, y - s * 0.55, z - 0.06), (0.07, 1.4, 0.15), steel_, 0.03)
            o.rotation_euler = (rad(8 * s), 0, rad(38 * s))
    for k in range(16):
        rng = random.Random(k)
        o = box((x + rng.uniform(-1.6, 2.2), -6.6 + rng.uniform(-2, 2.2), 0.03), (rng.uniform(0.04, 0.2), rng.uniform(0.04, 0.16), 0.03), ("d8572e", "22272e", "c8d0d4")[k % 3], 0.008)
        o.rotation_euler = (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3))
    hub = obj(None, (0, 0, 0))
    cyl((0, 0, 0), 0.24, 0.05, mat("c9d1d6", 0.2, 0.6), hub)
    cyl((0, 0, 0.02), 0.09, 0.05, mat("5d666c", 0.4, 0.5), hub)
    for k in range(5):
        a = k * 2 * pi / 5
        box((0.14 * cos(a), 0.14 * sin(a), 0.03), (0.13, 0.05, 0.02), mat("5d666c", 0.4, 0.5), 0.006, hub).rotation_euler.z = a
    dust = sprites(34, "e2d6b4", 4, 0.9, 0.5)
    lamp((-1.0, -2.0, 3.0), 60, "fff0d8", 1.0, (-2.4, -4, 0.2))

    def go(t, u, n):
        w = mix(48, 5, u)
        spin = 9 * u
        hub.location = (-2.35, -3.4, 0.03 + 0.24 * sin(rad(w)))
        hub.rotation_euler = (Q((0, 0, 1), spin) @ Q((1, 0, 0), rad(w)) @ Q((0, 0, 1), -spin * 1.1)).to_euler()
        for o, d, a in dust:
            q = clamp(0.15 + u * 0.6 + 0.3 * a)
            o.location = (x - 1.2 + 1.3 * d.x, -6.8 + 1.4 * d.y, 0.3 + 1.5 * q * a)
            o.scale = (0.75 * (1 - q) + 1e-4,) * 3
        cam((-0.9 - 0.15 * u, 0.7 - 0.25 * u, 1.25), (-3.6, -5.6, 0.5), 28, 0, 0.0015)
        aim(dust)

    return go


# ---------------------------------------------------------------- through the windshield


def front(n):
    """From the hood: the driver, his hands, and the road running away behind."""
    mike = n in ("hero", "off")
    day(2.6)
    road = Highway()
    car = Car(BLUE_ if mike else "d8572e", see=0.03)
    cabin_light()
    cars = Traffic(("e6e2d8",))
    if mike:
        r = cast("mike")
    else:
        r, lids = commuter()
        yell = Scream(r)
    key = obj(None, (0.215, -0.60, 0.99))
    cyl((0, 0, 0), 0.026, 0.05, mat("aeb6bc", 0.3, 0.6), key).rotation_euler.x = pi / 2
    k_ = obj(None, (0, 0.03, 0), key)
    box((0, 0.02, 0), (0.012, 0.05, 0.026), mat("d8c06a", 0.3, 0.6), 0.002, k_)
    box((0, 0.05, 0), (0.014, 0.03, 0.05), mat("15181c", 0.4), 0.006, k_)
    # Warning lamps on top of the dash glow through the wheel.
    warn = [box((0.33 + 0.07 * i, -0.668, 1.125), (0.05, 0.02, 0.032), mat(h, 0.4, light=4).copy(), 0.006) for i, h in enumerate(("ff3a2c", "ffb01f", "ff3a2c"))]

    def go(t, u, n):
        d = V70 * 1.3 * t
        road.go(-d)  # the lens looks back down the road
        cars.v[0].location = (LANE, 12 + 6 * u, 0)
        cars.v[1].location = (-0.2 + LANE * 2, 24 + 4 * u, 0)
        if n == "hero":
            in_seat(r, 0.4, 1)
            k = smooth(t, when(6, "mike") - 0.25, when(6, "mike") + 0.25)
            look(r, 3 - 4 * k, 0, 6 * (1 - k))
            face(r, t, down=7 * (1 - k), Focus=0.6, Smile=0.35 * k, OpenMouth=0.01)
            update()
            hands(r)
            cam((0.0 + 0.15 * u, -3.0 + 0.7 * u, 1.70 - 0.06 * u), (0.24 + 0.08 * u, -0.5, 1.22 + 0.02 * u), 31 + 2 * u, 0, 0.004)
        elif n == "off":
            road.go(0)
            a = when(8, "engine off")
            k = smooth(t, a - 0.35, a + 0.12)
            z = smooth(t, a + 0.2, a + 0.42)
            in_seat(r, 0.4, 5)
            look(r, 14 * k, 0, -12 * k)
            face(r, t, Focus=0.5, OpenMouth=0.01)
            update()
            hands(r, 0, "Left")
            g = V((0.40 - 0.168, -0.545, 1.075)).lerp(V((0.215, -0.515, 1.0)), k)
            contact(r, "Right", g, at(r, (-0.62, 0.05, 0.92)), V((0.15, -0.95, -0.05)), V((0.55, 0.05, -0.8)), 50 + 12 * k)
            k_.rotation_euler.y = rad(70 * z)
            for o in warn:
                o.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3 * (1 - z)
            cam((-0.62 + 0.05 * u, -1.75 + 0.12 * u, 1.72), (0.3, -0.42, 1.12), 34, 0, 0.0012)
        elif n == "kill":
            a = when(5, "engine")
            k = smooth(t, SHOTS[n][0] - 0.1, a)
            z = smooth(t, a, a + 0.12)
            in_seat(r, 0.4, 8)
            look(r, 10, 0, -14)
            lids.value = -0.5
            yell.go(0.35)
            face(r, t)
            update()
            hands(r, 0, "Left")
            g = V((0.40 - 0.168, -0.545, 1.075)).lerp(V((0.215, -0.515, 1.0)), k)
            contact(r, "Right", g, at(r, (-0.62, 0.05, 0.92)), V((0.15, -0.95, -0.05)), V((0.55, 0.05, -0.8)), 62)
            k_.rotation_euler.y = rad(70 * z)
            for o in warn:
                o.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5 * (1 if z > 0.5 else 0.05)
            cam((-0.62, -1.75 + 0.2 * u, 1.72), (0.3, -0.42, 1.14), 34, 3 * sin(t * 9), 0.012)
        elif n == "reach":
            k = smooth(u, 0.12, 0.6)
            in_seat(r, 0.4, 3 + 36 * k)
            rotate(r, "Spine2", xyz(4 + 20 * k, 0, 10 * k))
            look(r, 26 + 24 * k, 0, 0)
            lids.value = -0.2
            yell.go(0.2)
            face(r, t)
            update()
            hands(r, 6 * sin(t * 6), "Left")
            contact(r, "Right", V((0.40 - 0.168, -0.545, 1.075)).lerp(V((0.28, -0.62, 0.62)), k), at(r, (-0.55, 0.0, 0.8)), V((0.1, -0.75, 0.3)).lerp(V((0.05, -0.5, -0.9)), k), V((0.3, -0.1, -1)).lerp(V((0.2, 0.9, -0.3)), k), 40)
            cam((0.0, -2.75 + 0.35 * u, 1.72), (0.26, -0.5, 1.15), 31, -4 * u, 0.012)

    return go


# ---------------------------------------------------------------- the feet


WEAK = 0.62  # seconds between the pumps of the "weaker" shot


def feet(n):
    """All the footwell shots."""
    mike = n in ("press", "hook")
    single = n == "hook"
    loose = n in ("mats", "weaker", "pumps", "stuck", "pump", "brick", "dont", "stack")
    day(0.0, 0.0)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    w = Well(old=not single, new=loose or n == "press", clip=single, seat=n not in ("mats", "stack", "hook"))
    if single:
        w.mat_((0.0, -0.36), "6d727a", 0.004, 0.62)
    w.press("gas", 0), w.press("brake", 0)
    if mike:
        r = cast("mike")
        lids = None
    else:
        r, lids = commuter()
    if n in ("pumps", "weaker"):  # seen from the driver's side of the lens: both pedals plain
        lamp((-0.35, -0.2, 0.62), 9, "fff2dc", 0.3, (0, -0.75, 0.15))
        w.pad["brake"][1].scale = (1.35, 1, 1.25)
    drop = n in ("mats", "stack")
    arcs = None

    def go(t, u, n):
        T = T0(n, t)
        if n == "mats":
            drive(r, 0.72, 0.30, 46)
            r.location.x += 0.05
            a, b = when(4, "mat"), when(4, "right")
            k = smooth(t, SHOTS[n][0] + 0.25, a + 0.25)
            w.new.location = (0, mix(0.35, -0.40, k), 0.02 + 0.55 * (1 - k) ** 1.4)
            w.new.rotation_euler = (rad(-32 * (1 - k)), rad(10 * (1 - k)), 0)
            for s, i in sides:
                ankle(r, s, V((0.02 + 0.33 * i, 0.32, 0.1)), 0, pole=(0.3 * i, -1, 0.2))
            update()
            for s, i in sides:  # he lets the mat fall the last few centimetres
                g = w.new.matrix_world @ V((i * 0.235, 0.10, 0.0)) + V((0, 0.16, 0.26)) * smooth(k, 0.72, 1.0)
                contact(r, s, g, at(r, (i * 0.55, 0.1, 0.9)), V((-i * 0.25, -0.85, -0.45)), V((-i * 0.7, 0, -0.7)), 46 - 30 * smooth(k, 0.72, 0.85))
            z = smooth(t, b - 0.1, b + 0.7)
            cam((mix(-1.25, -0.72, z), mix(0.35, -0.32, z), mix(1.15, 0.5, z)), (0.0, mix(-0.25, -0.72, z), mix(0.2, 0.13, z)), mix(25, 33, z), 0, 0.001)
        elif n == "stack":
            k = smooth(u, 0.0, 0.45)
            drive(r, 3.5)
            w.new.location = (0, mix(0.2, -0.40, k), 0.02 + 0.5 * (1 - k) ** 1.4)
            w.new.rotation_euler = (rad(-30 * (1 - k)), 0, 0)
            cam((-0.92 + 0.08 * u, -0.05, 0.72), (0.0, -0.52, 0.1), 28, 0, 0.001)
        elif n == "hook":
            drive(r, 3.5)
            cam((-0.42 + 0.05 * u, 0.34 - 0.05 * u, 0.66), (0.0, -0.26, 0.03), 28, 0, 0.0008)
        else:
            drive(r)
            stuck = 0.95
            w.press("gas", stuck)
            if n == "pumps":
                p = 0.5 + 0.5 * cos(T * 2 * pi / 0.30)
                foot_on(r, "Right", w, "brake", 0.72 * (1 - p), 0.075 * p)
                cam((-0.46 + 0.02 * u, -0.26 - 0.02 * u, 0.57), (-0.05, -0.78, 0.26), 28 + 3 * u, 0, 0.003)
            elif n == "weaker":  # three pumps, each with less in it
                k = min(2, int(T / WEAK))
                q = sin(pi * clamp((T / WEAK - k) / 0.72)) ** 2 if T < 3 * WEAK else 0
                foot_on(r, "Right", w, "brake", (0.85, 0.5, 0.2)[k] * q, 0.07 * (1 - q))
                cam((-0.46 + 0.03 * u, -0.26 - 0.04 * u, 0.57), (-0.05, -0.78, 0.27), 28 + 6 * u, 0, 0.002 + 0.004 * q)
            elif n == "stuck":
                k = smooth(T, 0.0, 0.3)
                g = smooth(T, 0.45, 0.72)  # he lifts his foot; the pedal stays
                foot_on(r, "Right", w, "gas", stuck * k, 0.09 * g)
                w.press("gas", stuck * k)
                cam((-0.72 + 0.06 * u, -0.34 - 0.05 * u, 0.40), (-0.06, -0.74, 0.17), 31 + 4 * u, 0, 0.002)
            elif n == "pump":
                a, b, c = when(5, "he pumps"), when(5, "once"), when(5, "twice")
                hit = lambda x: math.exp(-(((t - x) / 0.13) ** 2))
                q = max(hit(a + 0.3), hit(b + 0.1), hit(c + 0.1))
                reach_ = 0.85 if t < b - 0.2 else 0.55 if t < c - 0.2 else 0.28  # less travel each time
                foot_on(r, "Right", w, "brake", reach_ * q, 0.07 * (1 - q))
                cam((-0.74 + 0.05 * u, -0.30 - 0.04 * u, 0.42), (0.0, -0.73, 0.2), 30 + 4 * u, 2 * sin(t * 7), 0.004)
            elif n == "brick":
                foot_on(r, "Right", w, "brake", 0.06, 0.0)
                r.location += V((0.0, 0.004 * sin(t * 60), 0.003 * sin(t * 71)))
                cam((-0.66 + 0.1 * u, -0.36 - 0.08 * u, 0.36), (0.02, -0.76, 0.2), 32 + 8 * u, 4 * sin(t * 11), 0.007)
            elif n == "press":
                a = when(7, "hit")
                h = when(7, "hard")
                k = 0.25 * smooth(t, a, a + 0.15) + 0.75 * smooth(t, h - 0.12, h + 0.05)
                foot_on(r, "Right", w, "brake", k, 0.05 * (1 - smooth(t, a - 0.1, a + 0.05)))
                cam((-0.74 + 0.1 * k, -0.28 - 0.06 * k, 0.42), (0.0, -0.73, 0.18), 30 + 5 * k, 0, 0.002 + 0.01 * math.exp(-max(0, t - h) * 9) * (t > h - 0.05))
            elif n == "dont":
                foot_on(r, "Right", w, "brake", 0.2, 0.05)
                rotate(r, "Spine", xyz(40))
                rotate(r, "Spine2", xyz(28))
                look(r, 30, 0, 0)
                update()
                k = smooth(u, 0.05, 0.4)
                g = V((-0.2, -0.35, 0.42)).lerp(V((-0.215, -0.60, 0.10)), k)
                contact(r, "Right", g, V((-0.42, 0.1, 0.45)), V((0.35, -0.75, -0.5)), V((0.2, 0.2, -1)), 30 + 25 * k)
                cam((-0.98 + 0.06 * u, -0.42, 0.62), (0.0, -0.58, 0.2), 27, 3 * sin(t * 5), 0.004)

    return go


# ---------------------------------------------------------------- the booster


def booster(n):
    """Why the brake goes hard: the engine lends the muscle, and wide-open throttle takes it back."""
    b = Booster()
    small, big = arrow("ffd93b", 2.0), arrow("4af397", 2.0)
    lost = arrow("ff4a3d", 2.0)

    def go(t, u, n):
        for o in (small, big, lost):
            show(o, False)
        if n == "booster":
            a = when(2, "assist")
            k = smooth(t, a - 0.12, a + 0.3)
            b.go(t, k, 1.0)
            show(small, t > a - 0.45)
            place(small, (-1.12, -0.25, 1.08), 90, 0.36, 0.55 + 0.45 * smooth(t, a - 0.45, a - 0.2))
            show(big, t > a)
            place(big, (0.52, -0.28, 1.2), 90, 0.62, 0.3 + 0.7 * spring((t - a) * 1.6))
            cam((0.02, -4.1 + 0.25 * u, 1.55), (-0.03, 0, 1.45), 35, 0, 0.001)
        elif n == "gone":
            a = when(2, "floor")
            v = 1 - 0.68 * smooth(t, a + 0.35, SHOTS[n][1] - 0.15)
            b.go(t, 0.05, v, 1.0 if t > a + 0.25 else 0)
            show(lost, t > a + 0.45)
            place(lost, (0.02, -0.3, 1.62), 28, 0.5, 0.8 + 0.2 * sin(t * 9))
            cam((0.1, -3.7 + 0.2 * u, 1.65), (0.1, 0, 1.55), 35, 0, 0.0015)
        else:
            c = when(2, "until")
            s = SHOTS[n][0]
            if t < c + 0.1:
                f = (t - s) / 0.30
                q = 0.5 - 0.5 * cos(2 * pi * f)
                left = max(0.0, 0.32 - 0.1 * math.floor(f + 0.5))
                b.go(t, q * mix(0.8, 0.25, clamp(f / 4)), left)
            else:
                brick = t > when(2, "brick") - 0.12
                b.go(t, 0.02 + 0.015 * sin(t * 50), 0.0, 0, brick)
            z = smooth(t, c, c + 0.6)
            cam((mix(0.0, -0.5, z), mix(-4.2, -2.9, z), mix(1.55, 1.2, z)), (mix(-0.02, -0.5, z), 0, mix(1.42, 1.06, z)), 35, 0, 0.0012)

    return go


def arrow(h, k):
    """Unit arrow along +Z in the picture plane."""
    o = obj(None, (0, 0, 0))
    m = glow(h, k)
    box((0, 0, 0.28), (0.24, 0.02, 0.56), m, 0, o)
    mesh((0, 0, 0), [(-0.3, 0, 0.55), (0.3, 0, 0.55), (0, 0, 1.0)], [(0, 1, 2)], m, o)
    return o


def show(o, on):
    for c in [o] + list(o.children_recursive):
        c.hide_render = not on


def place(o, p, clock, size, k=1.0):
    """clock: degrees clockwise from straight up as seen by the lens."""
    o.location = p
    o.rotation_euler = (0, rad(clock), 0)
    o.scale = (size * (0.6 + 0.4 * k), 1, size * k)


# ---------------------------------------------------------------- gag


def tortoise(n):
    """Racing helmet, tie, open-top car, top speed finally in reach."""
    studio("ff7a4d", "e0552f")
    lamp((0.9, -2.8, 2.0), 120, "fff0d8", 0.9, (0, 0, 0.9))
    b = obj(None, (0, 0, 0))
    b.rotation_euler.z = rad(34)
    red, cream, black = mat("2a6fd6", 0.22), mat("f4ead2", 0.4), mat("17181c", 0.6)
    # Little convertible, nose to -X.
    ball((0, 0, 0.40), (2.2, 1.05, 0.56), red, b)
    box((0.12, 0, 0.62), (0.86, 0.72, 0.2), black, 0.09, b)
    box((0, 0, 0.27), (2.0, 0.96, 0.14), black, 0.05, b)
    for i in (-1, 1):
        ball((-0.98, i * 0.33, 0.46), (0.16, 0.2, 0.2), cream, b)
        ball((-1.05, i * 0.33, 0.46), (0.06, 0.13, 0.13), mat("fff2b0", 0.3, light=2), b)
        for x in (-0.66, 0.66):
            for R, w, m in ((0.27, 0.17, black), (0.15, 0.19, cream), (0.05, 0.21, red)):
                o = cyl((x, i * 0.5, 0.27), R, w, m, b)
                o.rotation_euler.x = pi / 2
    box((-1.08, 0, 0.3), (0.06, 0.86, 0.09), cream, 0.03, b)
    o = mesh((0, 0, 0), [(-0.36, -0.33, 0.66), (-0.36, 0.33, 0.66), (-0.24, 0.29, 0.93), (-0.24, -0.29, 0.93)], [(0, 1, 2, 3)], clear("dff2ff", 0.3), b)
    o = pipe([(-0.36, -0.33, 0.66), (-0.24, -0.29, 0.93), (-0.24, 0.29, 0.93), (-0.36, 0.33, 0.66)], 0.014, cream, b)
    for q in o.data.splines[0].bezier_points:
        q.handle_left_type = q.handle_right_type = "VECTOR"
    # Tortoise.
    T = obj(None, (0.2, 0, 0.74), b)
    skin, shell_, belly = mat("8fae4c", 0.65), mat("8a5a2e", 0.6), mat("d9c07a", 0.6)
    ball((0.13, 0, 0.17), (0.5, 0.62, 0.62), shell_, T)
    ball((0.02, 0, 0.13), (0.42, 0.5, 0.52), belly, T)
    rng = random.Random(2)
    for k in range(9):
        a, e = k * 2 * pi / 8, 0.75 if k < 8 else 0
        o = ball((0.13 + 0.235 * cos(e) , 0.29 * sin(e) * cos(a), 0.17 + 0.29 * sin(e) * sin(a)), (0.06, 0.17, 0.17), mat("b57a3c", 0.55), T)
        o.rotation_euler = (0, 0, 0)
    head = obj(None, (-0.13, 0, 0.46), T)
    rod((0.12, 0, -0.16), (0.0, 0, 0.06), 0.075, skin, head)
    ball((-0.04, 0, 0.12), (0.32, 0.27, 0.27), skin, head)
    ball((-0.14, 0, 0.075), (0.17, 0.21, 0.14), skin, head)
    smile = pipe([(-0.185, -0.085, 0.075), (-0.225, -0.04, 0.045), (-0.232, 0.0, 0.038), (-0.225, 0.04, 0.045), (-0.185, 0.085, 0.075)], 0.006, mat("4a5a22", 0.6), head)
    lids = []
    for i in (-1, 1):
        ball((-0.13, i * 0.075, 0.155), (0.085, 0.095, 0.105), mat("ffffff", 0.2), head)
        ball((-0.166, i * 0.078, 0.155), (0.03, 0.048, 0.056), mat("16181c", 0.15), head)
        ball((-0.182, i * 0.07, 0.172), (0.01, 0.014, 0.014), mat("ffffff", 0.2, light=1.5), head)
        o = pipe([(-0.165 + 0.012 * abs(cos(a)), i * 0.076 + 0.058 * cos(a), 0.155 + 0.062 * sin(a)) for a in np.linspace(0, 2 * pi, 9)[:-1]], 0.013, mat("3a2417", 0.5), head)
        o.data.splines[0].use_cyclic_u = True
    # Leather helmet with goggle strap and a stripe.
    hel = mat("e23b2a", 0.25)
    o = ball((0.0, 0, 0.17), (0.32, 0.315, 0.28), hel, head)
    box((0.0, 0, 0.305), (0.24, 0.06, 0.02), mat("ffffff", 0.3), 0.009, head)
    # Tie.
    tie = obj(None, (-0.19, 0, 0.27), T)
    ball((0, 0, 0), (0.05, 0.07, 0.05), mat("ffd21f", 0.5), tie)
    for k in range(4):
        box((-0.01 + 0.02 * k, 0, -0.05 - 0.05 * k), (0.02, 0.06 + 0.012 * k, 0.06), mat("ffd21f" if k % 2 else "e0a010", 0.5), 0.008, tie)
    # Wheel and arms.
    w = obj(None, (-0.23, 0, 0.12), T)
    w.rotation_euler.y = rad(-62)
    o = pipe([(0.15 * cos(a), 0.15 * sin(a), 0) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.015, black, w)
    o.data.splines[0].use_cyclic_u = True
    for i in (-1, 1):
        rod((0.02, i * 0.24, 0.17), (-0.2, i * 0.15, 0.15), 0.052, skin, T)
        ball((-0.22, i * 0.145, 0.15), (0.1, 0.1, 0.1), skin, T)
    scarf = [box((0, 0, 0), (0.17, 0.11, 0.02), mat("ffffff", 0.7), 0.008, T) for _ in range(6)]
    streak = [box((0, 0, 0), (0.9, 0.012, 0.012), mat("ffe2c0", 0.5, light=1.2)) for _ in range(16)]
    case = obj(None, (0.72, 0, 0.72), b)
    box((0, 0, 0.08), (0.34, 0.44, 0.24), mat("6a4326", 0.5), 0.03, case)
    box((0, 0, 0.21), (0.05, 0.16, 0.03), mat("3a2417", 0.5), 0.01, case)
    puff = sprites(24, "ffffff", 3, 1.0, 0.7)

    def go(t, u, n):
        s = sin(t * 21)
        b.location.z = 0.012 * abs(s)
        b.rotation_euler.x = rad(0.7 * sin(t * 17))
        head.rotation_euler = (rad(3 * sin(t * 5)), rad(4 * sin(t * 9)), rad(-16 + 26 * smooth(u, 0.35, 0.55)))
        w.rotation_euler.z = 0.2 * sin(t * 4)
        for k, o in enumerate(scarf):
            o.location = (0.12 + 0.13 * k, -0.02, 0.36 + 0.035 * sin(t * 24 - k * 1.1) + 0.012 * k)
            o.rotation_euler.y = 0.32 * cos(t * 24 - k * 1.1)
        for k, o in enumerate(streak):
            q = (t * 2.6 + k * 0.37) % 1
            c = V((mix(-2.2, 2.6, q), 0.9 + 0.9 * ((k * 0.61) % 1), 0.25 + 1.7 * ((k * 0.43) % 1)))
            o.location = b.matrix_world.to_quaternion() @ c
            o.rotation_euler.z = b.rotation_euler.z
        for o, d, a in puff:
            q = (t * 1.8 + a) % 1
            p = V((1.1 + 1.0 * q, 0.35 * d.y * q, 0.25 + 0.4 * q * abs(d.z)))
            o.location = Q((0, 0, 1), b.rotation_euler.z) @ p
            o.scale = (0.2 * sin(pi * q) + 1e-4,) * 3
        cam((-0.5 + 0.35 * u, -4.4 + 0.3 * u, 1.25), (0.02, 0, 0.76), 33, 2 * sin(t * 3), 0.004)
        aim(puff)

    return go


# ---------------------------------------------------------------- dials


def dial(n):
    """The needle climbs by itself."""
    day(2.6)
    box((0, 0.35, 0), (5, 0.1, 4), mat("1c2026", 0.7))
    box((0, 0.1, 1.05), (4, 0.7, 0.16), mat("2a2e35", 0.7), 0.06)
    d = Dash()
    lamp((-1.1, -1.8, 1.4), 40, "fff0dc", 0.8, (0, 0, 0))
    side = Dash(8, 6.5, "x1000 RPM")
    side.root.location = (1.28, 0, -0.08)
    lamp_ = box((0, -0.02, -0.40), (0.16, 0.02, 0.09), mat("ff3a2c", 0.4, light=5).copy(), 0.02)

    def go(t, u, n):
        a, b, c = when(5, "eighty"), when(5, "ninety"), when(5, "a hundred")
        s = SHOTS[n][0]
        v = 72 + 8 * smooth(t, s - 0.2, a + 0.15) + 10 * smooth(t, a + 0.3, b + 0.15) + 10 * smooth(t, b + 0.3, c + 0.2) + 4 * smooth(t, c + 0.3, c + 1.2)
        d.go(v + 0.4 * sin(t * 31))
        side.go(4 + 2.6 * u + 0.05 * sin(t * 37))
        lamp_.material_slots[0].material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6 if int(t * 5) % 2 else 0.4
        cam((-0.1 + 0.15 * u, -2.75 + 0.55 * u, 0.12), (0.02, 0, 0.0), 40, 3 * sin(t * 6), 0.003 + 0.004 * u)

    return go


SCENE = {}
for f_, names in (
    (highway, "highway"), (passing, "passing"), (curve, "curve"), (aftermath, "glasses"), (front, "hero off kill reach"),
    (feet, "mats weaker pumps stuck pump brick press dont stack hook"), (booster, "booster gone burns"), (tortoise, "tortoise"), (dial, "needle"),
):
    for k_ in names.split():
        SCENE[k_] = f_


def going_home(n):
    import home

    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


for k_ in "porch react chase catch hug".split():
    SCENE[k_] = going_home

from reframe import reframed

# Room for the Shorts app's buttons: see cap.py
FRAME = {"hundred": (0.80, 130), "stopped": (0.88, 110), "heavy": (0.80, 120), "gears": (0.80, 120)}


def build(n):
    go = compose(n)
    return reframed(go, *FRAME[n]) if n in FRAME else go


def compose(n):
    try:
        import xscenes, kickoff
    except ModuleNotFoundError:
        return Natural(SCENE[n](n))
    if n in kickoff.NEW:
        return Natural(kickoff.NEW[n](n))
    if n in xscenes.NEW:
        go = xscenes.NEW[n](n)
        return go if n in xscenes.SCANS else Natural(go)
    return Natural(SCENE[n](n))
