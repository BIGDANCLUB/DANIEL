"""Character blocking in metres. All times are on the film's cue track."""

from math import sin, cos, pi, floor, atan
import numpy as np
from dog import pose
from house import walkway
from look import vec, rx, ry, rz
from motion import smooth, sample, level


def ease(t, a, b):
    return smooth((t - a) / (b - a))


def pulse(t, center, half):
    return smooth(1 - abs(t - center) / half)


def between(t, a, b, fade=0.35):
    return ease(t, a, a + fade) - ease(t, b - fade, b)


def mix(a, b, t):
    return a + (b - a) * t


def animate(r, t, tilt=0, nod=0, look=0, ear=0, sleep=0):
    # Eye shift precedes the nose. One ear catches a sound, then settles.
    r.gaze = (1.9 * sin((t + 0.21) * 3.2), 1.6 * cos(2.8 * (t + 0.21)))
    r.blink = max(
        sleep, r.blink, pulse(t % 2.83, 1.14, 0.134), pulse(t % 7.4, 1.5, 0.118)
    )
    r.ears = tuple(
        (
            a
            + 0.038 * sin(t * 4 + i)
            + (0.24 * pulse(t % 3.4, 1.72, 0.26) + ear if i else 0),
            b + 0.04 * cos(t * 6 + i) + (0.23 * ear if i else 0),
        )
        for i, (a, b) in enumerate(r.ears)
    )
    r.shoulder[2] += 0.003 * sin(t * 4.34)
    r.head[2] += 0.004 * sin(t * 4.34) * (1 - sleep)
    a, b, c = r.axes
    r.axes = (
        a,
        b,
        c
        @ rz(look + 0.045 * sin(t * 3.2) * (1 - sleep))
        @ ry(tilt)
        @ rx(nod + 0.031 * cos(t * 2.8) * (1 - sleep)),
    )
    return r


def travel(route, d, length, ground=lambda y: 0.0, cycle=0.302):
    """Sample a continuous path by distance. Each paw waits at a world point
    until the swing starts, and only then moves to its next footprint."""

    def point(s):
        return route(max(0, min(length, s)))

    center, yaw = point(d)
    z = ground(center[1])
    r = pose()
    stride = d / cycle
    weight = smooth(d / 0.11) * smooth((length - d) / 0.11)
    bounce = 0.007 * weight * sin(4 * pi * stride)
    for p, k in [(r.hip, -1), (r.shoulder, 1), (r.head, 1)]:
        p[2] += ground((center + rz(yaw) @ p)[1]) - z + k * bounce
    r.axes = (
        rz(point(d - 0.085)[1] - yaw),
        rz(point(d + 0.06)[1] - yaw),
        rz(point(d + 0.154)[1] - yaw),
    )
    r.wag = 0.44 * sin(2 * pi * stride)
    r.feet = {}
    for (front, side), p in r.paws.items():
        phase = (0.5 if side > 0 else 0) + front * 0.41
        step = floor(stride + phase)
        s = (step - phase + 0.27) * cycle

        def plant(u):
            # Clamp the initial and final contacts to the neutral stance.
            if u < 0.29 * cycle:
                u = 0
            if u > length - 0.73 * cycle:
                u = length
            base, ang = point(u)
            return base + rz(ang) @ p, ang

        a, aa = plant(s)
        b, bb = plant(s + cycle)
        u = max(0, ((stride + phase) % 1 - 0.54) / 0.46)
        k = smooth(u)
        if s <= 0 and s + cycle > 0:
            start = max(0, s + 0.27 * cycle)
            u = max(0, min(1, (d - start) / max(0.001, s + 0.73 * cycle - start)))
            k = smooth(u)
        pos = mix(a, b, k)
        h = 0.048 * sin(pi * u) ** 2 * min(1, np.linalg.norm(a - b) / 0.13)
        world_y = pos[1]
        p[:] = rz(-yaw) @ (pos - center)
        p[2] = ground(world_y) - z + h
        slope = atan((ground(world_y + 0.006) - ground(world_y - 0.006)) / 0.012)
        r.feet[front, side] = rz(-yaw) @ rx(slope) @ rz(mix(aa, bb, k))
    return r, center + vec(0, 0, z), yaw


def settle(r, t, start, chin=0):
    # Front toes first, shoulders, then the hindquarters.
    f = ease(t, start + 0.16, start + 0.65)
    h = ease(t, start + 0.43, start + 0.92)
    r.hip[2] -= 0.101 * h
    r.shoulder[2] -= 0.109 * f
    r.head[2] -= 0.149 * f + 0.10 * chin
    r.head[1] += 0.021 * f + 0.045 * chin
    r.fold = h
    r.mouth = 1 - f
    r.tongue = 0.9 * (1 - f)
    r.axes = (*r.axes[:2], rx(-0.08 * chin))
    for (front, side), p in r.paws.items():
        a = start + (0.0 if front else 0.39) + 0.08 * (side == 1)
        k = ease(t, a, a + 0.36)
        p[:] = mix(
            p, vec((0.067 if front else 0.103) * side, 0.295 if front else -0.073, 0), k
        )
        p[2] += 0.033 * sin(pi * k)
    return r


DECK = vec(-1.57, 1.08, 0)


def porch_dog(t):
    r0 = 0.254
    dist = 0.80 + pi * r0

    def track(s):
        a = max(0, s - 0.80) / r0
        return DECK + vec(r0 * (cos(a) - 1), min(s, 0.8) + r0 * sin(a), 0), a

    r, p, yaw = travel(track, dist * ease(t, -0.62, 4.98), dist)
    p[2] += 0.015 * ease(t, 3.2, 4)
    r.head[2] -= 0.051 * between(t, 1.67, 3.88)
    r.axes = (*r.axes[:2], r.axes[-1] @ rz(0.89 * pulse(t, 0.51, 1.21)))
    wet = ease(t, 4.4, 6.35)
    shake = between(t, 6.74, 8.1, 0.24) + between(t, 10.05, 11.42, 0.32)
    r.head[0] += 0.009 * sin(t * 40) * shake
    r.head[2] -= (
        0.047 * wet + 0.046 * pulse(t, 6.91, 0.27) + 0.03 * between(t, 8.3, 10.6)
    )
    r.shoulder[0] += 0.007 * sin(40 * t) * shake
    r.ears = ((0.33 + 0.51 * wet, 0.42 * wet), (0.37 + 0.36 * wet, 0.51 * wet))
    r.blink = max(pulse(t, 6.86, 0.22), 0.46 * shake)
    r.mouth *= 1 - wet
    r.tongue *= 1 - wet
    r.worried = wet > 0.5
    r.paws[1, 1][2] += 0.071 * between(t, 8.35, 9.82)
    r.paws[1, 1][1] += 0.04 * between(t, 8.35, 9.82)
    r.wag += 0.39 * sin(11 * t) * (1 - wet)
    sniff = between(t, -2.3, 0.53)
    animate(
        r,
        t,
        tilt=0.19 * sin(t * 3.9) * wet,
        nod=0.30 * pulse(t, 6.28, 0.75) - 0.54 * sniff - 0.45 * between(t, 8.15, 9.88),
        look=-0.48 * pulse(t, 0.78, 1.16) + 0.34 * pulse(t, 11.56, 1.05),
        ear=0.35 * pulse(t, 6.92, 0.23),
    )
    return r, p, yaw, None


def ramp(height):
    def support(v):
        return walkway(v[:, 1], height)

    return support


def straight(t, y0, y1, start, end, angle, depth, x=0):
    length = abs(y0 - y1)

    def route(d):
        return vec(x, y0 + (d if y1 > y0 else -d), 0), angle

    def ground(y):
        return float(walkway(y, depth))

    r, p, yaw = travel(route, length * ease(t, start, end), length, ground)
    duck = between(p[1], -0.61, 0.34, 0.22)
    r.head[2] -= 0.049 * duck
    r.ears = ((0.34, 0.39 * duck), (0.41, 0.47 * duck))
    r.axes = (*r.axes[:2], rx(-0.15 * duck))
    return r, p, yaw, lambda v: ramp(depth)(v @ rz(yaw).T + p) - p[2]


def blocking(t, c, house):
    """Return skeleton, root, yaw and local support surface. None for detail inserts."""
    if t < 12.33 or t >= 163:
        return porch_dog(t if t < 12.33 else t - 166.2)
    if 151.55 <= t < 158.12:
        # Follow the pup across the porch to the light inside the back door.
        d = 2.016 * ease(t, 152.05, 156.24)
        r, p, a = travel(lambda u: (vec(-0.455, 1.862 + u, 0.867), 0), d, 2.016)
        r.tongue *= ease(t, 154, 155)
        r.wag = 0.5 * sin(10 * t)
        animate(
            r,
            t,
            look=0.75 * pulse(t, 152.12, 0.72) - 0.62 * pulse(t, 155.92, 0.7),
            nod=0.17,
        )
        return r, p, a, None

    def local(r, p, yaw=pi, support=None):
        return r, house + p, yaw, support

    if t < 37.72:
        if 16.57 < t < 27.86:
            return None
        r = pose("sit", t)
        r.paws[1, 1][2] += 0.076 * pulse(t, 32.34, 0.44)
        r.tongue *= 0.54 + 0.4 * cos(t * 3)
        animate(
            r,
            t,
            tilt=0.27 * sin(t * 1.81),
            nod=0.49 * between(t, 13, 16)
            + 0.45 * between(t, 27.4, 32.1)
            + 0.56 * between(t, 33.26, 37.6)
            - 0.45 * between(t, 17.6, 21.26),
            look=0.53 + 0.34 * cos(t * 1.6),
        )
        return local(r, vec(-0.45, -0.365, 0), pi + 0.54)
    if t < 40.0:
        r, p, a, s = straight(t, -0.51, 0.62, 37.56, 39.97, 0, c.bed)
        return local(animate(r, t, nod=0.21 * pulse(t, 38.19, 0.36)), p, a, s)
    if t < 49.8:
        end = 3 * pi
        ang = pi * (ease(t, 39.99, 40.87) + 2 * ease(t, 41.23, 43.39))
        r, p, a = travel(
            lambda d: (vec(0, 0.62, c.floor), d / 0.19),
            ang * 0.19,
            end * 0.19,
            cycle=0.195,
        )
        if t >= 43.39:
            r = settle(pose(), min(t, 43.4 + 49.8 - t), 43.4)
        animate(
            r,
            t,
            nod=0.28 * pulse(t, 40.89, 0.42),
            tilt=0.16 * pulse(t, 44.94, 0.45),
            sleep=between(t, 45.21, 48.92, 0.47),
        )
        return local(r, p, a)
    if t < 61.17:
        r, p, a, s = straight(t, 0.62, -0.47, 49.8, 51.68, pi, c.floor)
        animate(
            r,
            t,
            look=0.95 * between(t, 51.5, 60.8) + 0.2 * sin(t * 2),
            nod=0.27 * sin(t * 2.4),
            tilt=0.3 * cos(t * 2),
        )
        return local(r, p, a, s)
    if t < 65.36:
        r, p, a, s = straight(t, 0.59, -0.69, 61.31, 63.61, pi, c.bed)
        animate(
            r, t, nod=-0.42 * pulse(t, 63.38, 0.68), look=0.87 * ease(t, 63.34, 64.5)
        )
        return local(r, p, a, s)
    if 75.65 < t < 85.27:
        u = min(t - 75.65, 85.27 - t)
        r, p, a, s = straight(u, 0.3, 0.738, 0, 1.65, pi, c.bed)
        if u > 1.65:
            r = settle(pose(), u, 1.68)
        wind = between(t, 81.41, 84.72, 0.51)
        animate(
            r,
            t,
            ear=0.36 * wind,
            nod=0.22 * wind,
            look=0.22 * sin(t * 4) * wind,
            sleep=between(t, 78.66, 81.54, 0.37),
        )
        return local(r, p, a, s)
    if t < 85.27:
        r, p, a, s = straight(t, 0.6, 0.3, 65.95, 67.58, pi, c.bed)
        if t > 67.58:
            chin = between(t, 68.44, 72.46, 0.73)
            r = settle(pose(), min(t, 67.68 + 75.65 - t), 67.68, chin)
            r.head[2] += (c.sill - c.straw) * chin + 0.007 * pulse(t, 72.18, 0.38)
            r.ears = ((0.36, 0.14), (0.46, 0.12))
            if t < 84:
                for (_, side), paw in r.paws.items():
                    if paw[1] > 0.2:
                        paw[2] += (c.sill - c.straw) * ease(paw[1], 0.20, 0.24)
        gust = between(t, 71.68, 75.7, 0.71) + between(t, 81.18, 84.93, 0.48)
        r.ears = tuple(
            (a + 0.42 * gust, b + gust * (0.55 + 0.19 * sin(21 * t + i)))
            for i, (a, b) in enumerate(r.ears)
        )
        r.worried = gust > 0.1
        r.shoulder[0] += 0.005 * gust * sin(45 * t)
        animate(
            r,
            t,
            nod=0.14 * gust,
            look=0.24 * sin(t * 3) * gust,
            ear=0.28 * pulse(t, 69.61, 0.22),
            sleep=max(between(t, 69.9, 72, 0.34), between(t, 78.97, 81.23, 0.4)),
        )
        return local(r, p, a, s)
    if t < 89.55:
        # Turn on the snow. Slide the entry only when all paws are clear.
        radius = 0.403 / 2
        length = 0.724 + pi * radius

        def route(u):
            a = max(0, u - 0.724) / radius
            return (
                vec(radius * (1 - cos(a)), 0.3 - min(u, 0.724) - radius * sin(a), 0),
                pi + a,
            )

        def ground(y):
            return float(walkway(y, c.bed))

        d = 0.724 * ease(t, 85.27, 87.11) + pi * radius * ease(t, 87.14, 89.04)
        r, p, a = travel(route, d, length, ground, cycle=0.22)
        if t >= 89.04:
            # Transfer the feet diagonally into the staggered entry gait.
            into, _ = sample(0.0)
            for (front, side), paw in r.paws.items():
                start = 89.04 + 0.208 * (front == (side > 0))
                k = ease(t, start, start + 0.293)
                paw[:] = mix(paw, into.paws[front, side] - p, k)
                paw[2] += 0.033 * sin(pi * k)
        r.head[2] -= 0.034 * between(t, 85.28, 87.28)
        return local(
            animate(r, t, nod=-0.15), p, a, lambda v: level(v @ rz(a).T + p) - p[2]
        )
    if t < 109.32:
        if t < 104.94:
            u = (t - 89.55) * 0.897
        else:
            u = float(
                np.interp(
                    t,
                    [106.23, 106.91, 107.35, 108.5, 109.32],
                    [0, 0.395, 0.754, 2.30, 3.28],
                )
            )
        r, _ = sample(max(0, min(u, 4.85)))
        # Clear the raised nosing. The leading paw lands on it, the following
        # hind paw clears it in one swing. Plant positions never depend on time.
        for (front, side), paw in r.paws.items():
            y = paw[1]
            if not front and side == 1:
                paw[1] -= 0.041 * between(y, -0.194, 0.065, 0.105)
            elif not front and side == -1:
                paw[1] += 0.024 * between(y, -0.045, 0.277, 0.113)
            paw[2] += (c.sill - c.straw) * between(paw[1], -0.119, 0.149, 0.078)
            paw[2] += 0.012 * between(paw[1], -0.132, 0.011, 0.064)
        if 104.51 < t < 107.12:
            push = ease(t, 106.16, 106.74)
            r.head[1] += (-0.038 + 0.104 * push) * (1 - ease(t, 106.74, 107.12))
            r.ears = ((0.43, 0.31), (0.38 + 0.21 * pulse(t, 106.19, 0.21), 0.22))
            r.axes = (*r.axes[:2], r.axes[-1] @ rx(0.091 * pulse(t, 106.57, 0.34)))
        if u > 4.85:
            r.shoulder[2] += 0.0034 * sin(4.24 * t)
            r.ears = ((0.41 + 0.22 * pulse(t % 2.7, 0.33, 0.25), 0.22), (0.46, 0.17))
        if u < 0.32:
            r.head[2] += 0.011 * sin(13 * u)
            r.axes = (*r.axes[:2], r.axes[-1] @ rx(0.09 * sin(10 * u)))
        return local(r, vec(0, 0, 0), 0, level)
    if t < 132.87:
        if 117.41 < t < 125.25:
            return None
        r = pose("sit", t)
        r.tongue = 0.59 + 0.18 * cos(t * 9)
        animate(
            r,
            t,
            look=0.73 + 0.21 * sin(t * 1.32),
            nod=0.32 + 0.26 * sin(t * 1.55),
            tilt=0.3 * pulse(t % 3, 1.3, 0.67),
        )
        return local(r, vec(-0.44, -0.299, 0), pi + 0.94)
    if t < 151.55:
        k = between(t, 142.35, 145.25, 0.64) + between(t, 149.48, 151.45, 0.57)
        r = pose("stand", t)
        r.mouth = 0.3 + 0.7 * k
        r.tongue = 0
        r.head[:] = mix(r.head, vec(0, 0.319, 0.253), k)
        r.shoulder[2] -= 0.026 * k
        r.tongue = (0.82 + 0.30 * sin(20 * t)) * (
            between(t, 143, 144.91, 0.22) + between(t, 150.03, 151.17, 0.19)
        )
        animate(
            r,
            t,
            nod=-0.55 * k - 0.24 * pulse(t, 137.76, 0.79),
            look=-0.57 * (1 - k) + 0.14 * sin(4 * t) * (1 - k),
            tilt=0.19 * sin(t * 2) * (1 - k),
        )
        return r, vec(-0.122, -1.925, 0), -pi / 2, None
    r = pose("curl")
    animate(r, t, ear=0.24 * pulse(t, 161.3, 0.23), sleep=1)
    return local(r, vec(-0.317, 0.581, c.bed), 0.04)
