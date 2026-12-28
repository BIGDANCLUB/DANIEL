"""The loud four seconds that open RUN-007. Five shots, a hit in every one."""

from scenes import *


def bent_nose(car, smoke=True):
    """Crumple the front of the plain car."""
    for o in car.root.children:
        if o.type == "MESH" and o.location.y < -1.2 and o.location.z > 0.45:
            r = random.Random(int(o.location.x * 100) + int(o.location.z * 77))
            o.rotation_euler = (o.rotation_euler.x + r.uniform(-0.16, 0.16), r.uniform(-0.12, 0.12), o.rotation_euler.z + r.uniform(-0.14, 0.14))
            o.location.y += 0.16


def driver_scared(car=None, x=0.0, lean=-4):
    r, lids = commuter()
    return r, lids, Scream(r)


def floor(n):
    """Straight at the lens, scraping past a truck."""
    day(2.6)
    road = Highway()
    car = Car("d8572e", see=0.03)
    cabin_light(1.5, car.root)
    cars = Traffic(("e6e2d8", "3f6f4a"))
    r, lids, yell = driver_scared()
    spit = Sparks(150, "ffd27a", seed=4, s=0.03)
    smoke = Smoke(50, "efece4", 5, 0.95, 0.6)
    glow_ = lamp((0, 0, 1), 0, "ffb35a", 0.4)
    top = V((0, 0, 0))

    def go(t, u, n):
        T = T0(n, t)
        road.go(-40 * t)
        y = mix(-4.3, -7.9, u**1.1)
        x = 0.35 * sin(T * 9.5)
        car.root.location = (x, y, 0)
        car.root.rotation_euler = (rad(-1.5), rad(2.4 * sin(T * 11)), rad(9 * cos(T * 9.5)))
        in_seat(r, 0.4, -6)
        look(r, -6, 5 * sin(t * 31), 6 * sin(t * 27))
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        q = car.root.rotation_euler.to_quaternion()
        r.location = car.root.location + q @ r.location
        r.rotation_euler = (q @ r.rotation_euler.to_quaternion()).to_euler()
        car.wheel.rotation_euler = (Q((1, 0, 0), rad(62)) @ Q((0, 0, 1), rad(24 * sin(T * 21)))).to_euler()
        update()
        w = car.wheel
        for s, i in sides:
            g = w.matrix_world @ V((i * 0.172, 0.02, 0.012))
            contact(r, s, g, at(r, (i * 0.62, 0.02, 0.92)), to(r, (-i * 0.1, -0.75, 0.5)), to(r, (-i * 0.3, -0.1, -1)), 60)
        cars.v[2].location = (-LANE * 0.66, mix(1.2, 9, u), 0)  # truck he scrapes along
        cars.v[0].location = (LANE * 0.95, mix(-7, 10, u), 0)
        cars.v[1].location = (LANE * 1.9, mix(4, 14, u), 0)
        cars.v[0].rotation_euler.z = rad(-7)
        p = V((x - 0.95, y - 0.6 + 0.6 * sin(t * 40), 0.95))
        spit.go(t, p, True, 1.5, 2.6)
        glow_.location = p + V((-0.1, -0.4, 0.3))
        glow_.data.energy = 90 + 50 * sin(t * 44)
        smoke.go(t, [(x - 0.9, y + 1.6, 0.15), (x + 0.9, y + 1.6, 0.15)], (0, 3.5, 0), 0.75, 1.9)
        cam((-0.75 + 0.9 * u, -11.9, 1.75 + 0.15 * u), (0.12 + 0.6 * x, y, 1.15), 29, mix(-9, 8, u), 0.03)
        smoke.aim()

    return go


def spin(n):
    """All four tyres let go."""
    day(0.6)
    road = Highway()
    car = Car("d8572e", see=0.10)
    cars = Traffic(("e6e2d8",))
    lamp((0.3, -0.2, 1.75), 26, "fff0dc", 0.4, par=car.root)
    r, lids, yell = driver_scared()
    smoke = Smoke(110, "f2efe8", 5, 0.98, 0.75)
    spit = Sparks(60, "ffd27a", seed=8, s=0.022)

    def go(t, u, n):
        T = T0(n, t)
        road.go(24 * t)
        z = mix(-14, 236, u**0.92)
        c = V((mix(0.6, -0.9, u), mix(1.2, -0.6, u), 0.05 * abs(sin(T * 14))))
        car.root.location = c
        car.root.rotation_euler = (rad(3 * sin(T * 13)), rad(-7 * sin(pi * u)), rad(z))
        q = car.root.rotation_euler.to_quaternion()
        in_seat(r, 0.4, -4)
        rotate(r, "Spine2", xyz(0, 14 * sin(T * 8), 10))
        look(r, -8, 12 * sin(t * 19), 0)
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        r.location = c + q @ r.location
        r.rotation_euler = (q @ r.rotation_euler.to_quaternion()).to_euler()
        update()
        for s, i in sides:
            contact(r, s, car.wheel.matrix_world @ V((i * 0.172, 0.02, 0.012)), at(r, (i * 0.62, 0.02, 0.92)), to(r, (-i * 0.1, -0.75, 0.5)), to(r, (-i * 0.3, -0.1, -1)), 60)
        W4 = [c + q @ V((i * 0.88, y, 0.12)) for i in (-1, 1) for y in (-1.5, 1.42)]
        smoke.go(t, W4, (0.3, 2.6, 0), 0.8, 1.7, 1.0, 0.7)
        spit.go(t, W4[1], True, 1.2, 2.4)
        cars.v[0].location = (LANE * 1.6, mix(-2, 11, u), 0)
        cars.v[1].location = (LANE * 1.0, mix(-24, -12, u), 0)
        cam((mix(-4.6, -3.4, u), mix(-6.0, -5.0, u), mix(0.75, 1.5, u)), (0.1, 0, 0.95), 26, mix(12, -8, u), 0.035)
        smoke.aim()

    return go


def flip(n):
    """Through the rail and over."""
    day(0.6)
    road = Highway(gap=(1, -3.2, 3.4))
    road.go(3)
    car = Car("d8572e", see=0.10)
    lamp((0.3, -0.2, 1.75), 26, "fff0dc", 0.4, par=car.root)
    r, lids, yell = driver_scared()
    spit = Sparks(170, "ffd27a", seed=8, s=0.03)
    dust = sprites(90, "d9c79a", 5, 0.95, 0.75)
    X = road.x0 - 0.35
    steel_ = mat("c3cace", 0.35, 0.5)
    rng = random.Random(3)
    bits = []
    for k in range(26):
        long_ = k < 5
        o = box((0, 0, 0), (0.07, 1.3, 0.16) if long_ else (rng.uniform(0.05, 0.24), rng.uniform(0.05, 0.2), 0.03), steel_ if long_ or k % 3 else mat("d8572e", 0.3), 0.012)
        bits.append((o, V((-rng.uniform(1.5, 7), rng.uniform(-3, 3), rng.uniform(1.5, 5.5))), rng.uniform(-14, 14)))

    def go(t, u, n):
        T = T0(n, t)
        c = V((mix(X + 1.4, X - 3.4, u), mix(0.4, -0.7, u), 0.12 + 1.75 * sin(pi * min(1, 0.05 + u * 0.75))))
        q = Q((0, 0, 1), rad(mix(62, 96, u))) @ Q((0, 1, 0), rad(mix(-6, -205, u**1.1))) @ Q((1, 0, 0), rad(mix(-8, 12, u)))
        piv = V((0, 0, 0.95))
        base = c + piv - q @ piv
        car.root.location = base
        car.root.rotation_euler = q.to_euler()
        in_seat(r, 0.4, -4)
        look(r, -10, 12 * sin(t * 19), 0)
        lids.value = -0.95
        yell.go(1)
        face(r, t)
        r.location = base + q @ r.location
        r.rotation_euler = (q @ r.rotation_euler.to_quaternion()).to_euler()
        update()
        for s, i in sides:
            contact(r, s, car.wheel.matrix_world @ V((i * 0.172, 0.02, 0.012)), at(r, (i * 0.62, 0.02, 0.92)), to(r, (-i * 0.1, -0.75, 0.5)), to(r, (-i * 0.3, -0.1, -1)), 60)
        for o, v, w in bits:
            o.location = V((X, 0, 0.6)) + V((0, v.y * 0.25, 0)) + v * T * 1.4 + V((0, 0, -4.9 * T * T))
            o.location.z = max(0.05, o.location.z)
            o.rotation_euler = (w * T, w * 0.7 * T, w * 0.4 * T)
        spit.go(t, (X, 0, 0.7), u < 0.8, 2.4, 2.0)
        for o, d, a in dust:
            f = clamp((T + 0.05) / (0.4 + 0.4 * a))
            o.location = (X - 0.4 + 1.3 * d.x * f - 1.2 * f, 1.7 * d.y * f, 0.2 + 1.5 * f * a)
            o.scale = ((0.15 + 0.75 * f) * (1 - 0.75 * f) + 1e-4,) * 3
        cam((X - mix(7.6, 7.0, u), mix(-5.4, -4.2, u), mix(0.55, 0.8, u)), (mix(X + 0.2, X - 2.6, u), -0.2, mix(1.05, 1.6, u)), 27, mix(12, -14, u), 0.05 * math.exp(-T * 4) + 0.012)
        aim(dust)

    return go


def out_(n):
    """It lands, rocks once, and is quiet. Eyes shut behind a white bag."""
    day(0.6, 0.95)
    box((0, 0, -0.05), (300, 300, 0.1), mat("9a9a4a", 0.95, grain=5))
    for k in range(7):
        oak((-9 + 4.2 * k, 14 + 2 * (k % 3), 0), 1.8, k)
    rng = np.random.default_rng(3)
    P = [rng.normal(0, 0.16, (70, 2)) + rng.uniform(-5, 5, 2) for _ in range(28)]
    P = np.concatenate(P)
    P = P[(np.abs(P[:, 0]) > 1.3) | (np.abs(P[:, 1]) > 2.6)]
    P = P[P[:, 1] > -3.0]
    blades(P, 0.34, 0.12, 0.008, mat("c4b465", 0.8, light=0.03), 3)
    car = Car("d8572e", see=0.03)
    bent_nose(car)
    root = car.root
    r, lids, yell = driver_scared()
    bag = smooth_(ball((0.4, -0.50, 1.10), (0.5, 0.34, 0.46), mat("f4f2ec", 0.9, grain=30), root))
    lamp((0.35, -0.55, 1.74), 17, "fff0dc", 0.35)
    lamp((-0.6, -3.4, 3.0), 130, "fff4e4", 1.0, (0.3, 0, 1.1))
    steam = sprites(56, "eef0f0", 7, 0.95, 0.6)
    dust = sprites(70, "d9c79a", 5, 0.95, 0.7)
    hub = cyl((0, 0, 0), 0.23, 0.05, mat("c9d1d6", 0.2, 0.6))
    hit_ = 0.10

    def go(t, u, n):
        T = T0(n, t)
        k = clamp(T / hit_)
        rock_ = math.exp(-max(0, T - hit_) * 5) * cos(max(0, T - hit_) * 17)
        z = 0.75 * (1 - k * k) + 0.10 * max(0, sin((T - hit_) * 12)) * math.exp(-(T - hit_) * 6) * (T > hit_)
        root.location.z = z
        root.rotation_euler = (rad(5 * rock_ * (T > hit_) - 9 * (1 - k)), rad(-4 + 7 * rock_), rad(-12))
        q = root.rotation_euler.to_quaternion()
        s_ = smooth(T, hit_, hit_ + 0.22)
        in_seat(r, 0.4, mix(-4, 20, s_) - 6 * rock_ * (T > hit_))
        rotate(r, "Spine2", xyz(6 * s_, 6 * s_, 0))
        look(r, mix(-8, 26, s_), 16 * s_, 12 * s_)
        lids.value = mix(-0.9, 1.6, smooth(T, hit_, hit_ + 0.15))
        yell.go(1 - 0.8 * smooth(T, hit_, hit_ + 0.3))
        face(r, t)
        r.location = root.location + q @ r.location
        r.rotation_euler = (q @ r.rotation_euler.to_quaternion()).to_euler()
        update()
        for s, i in sides:
            g = root.matrix_world @ V((0.4 + i * 0.27, -0.42, mix(1.14, 0.98, s_)))
            contact(r, s, g, at(r, (i * 0.55, 0.05, 0.85)), to(r, (-i * 0.1, -0.9, -0.2)), to(r, (-i * 0.2, 0, -1)), 24)
        b = out(T / 0.16) * (1 - 0.16 * smooth(T, 0.4, 0.95))
        bag.scale = (max(0.02, b),) * 3
        for o, d, a in steam:
            f = (t * 0.55 + a) % 1
            p = root.matrix_world @ V((-0.55 + 0.16 * d.x, -1.9 + 0.2 * d.y, 1.12))
            o.location = p + V((-0.7 * f + 0.15 * d.y * f, 0.3 * f, 2.0 * f))
            o.scale = ((0.08 + 0.42 * f) * min(1, (1 - f) * 2.4) * smooth(T, 0.05, 0.4) + 1e-4,) * 3
        for o, d, a in dust:
            f = clamp((T - hit_) / (0.45 + 0.5 * a))
            o.location = (1.5 * d.x * (0.6 + f), 2.0 * d.y * (0.6 + 0.5 * f) - 0.6, 0.15 + 0.7 * f * a)
            o.scale = (0.75 * sin(pi * f) * (T > hit_) + 1e-4,) * 3
        roll_ = clamp((T - 0.1) / 0.9)
        hub.location = (mix(0.9, 2.2, roll_), mix(-2.0, -3.4, roll_), 0.24)
        hub.rotation_euler = (0, pi / 2 - 0.35 * roll_, 1.0 + 5 * roll_)
        c = out((T - 0.03) / 1.0, 2)
        cam((mix(-0.5, 0.35, c), mix(-3.2, -4.2, c), mix(1.5, 2.35, c)), (mix(0.3, 0.2, c), -0.5, mix(1.2, 1.05, c)), mix(29, 31, c), mix(-13, 4, c), 0.05 * math.exp(-max(0, T - hit_) * 9) * (T > hit_) + 0.003)
        aim(steam)
        aim(dust)

    return go


NEW = {"floor": floor, "spin": spin, "flip": flip, "out": out_}
