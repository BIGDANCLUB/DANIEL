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


def passage(t, c, house):
    """Return skeleton, root, yaw and local support surface. None for detail inserts."""

    def local(r, p, yaw=pi, support=None):
        return r, house + p, yaw, support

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

        def hall(d):
            y = d - 0.424
            return vec(0.403, y, c.ground(y)), 0

        r, _ = sample(u, hall) if t >= 104.94 else sample(max(0, min(u, 4.85)))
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


def shake(r, t, k=1):
    r.worried = k > 0.2
    r.head[0] += 0.015 * sin(45 * t) * k
    r.shoulder[0] += 0.012 * sin(45 * t) * k
    r.head[2] -= 0.04 * k
    r.mouth *= 1 - k
    r.tongue *= 1 - k
    r.ears = tuple((a + 0.35 * k, b + 0.23 * k) for a, b in r.ears)
    return r


def change(r, q, k):
    """Transfer weight, lifting paws instead of sliding between poses."""
    for prop in ("hip", "shoulder", "head", "blink", "mouth", "tongue", "fold", "wag"):
        setattr(r, prop, mix(getattr(r, prop), getattr(q, prop), k))
    r.ears = mix(np.array(r.ears), np.array(q.ears), k)

    # Blend the local rotations on the shortest arc.
    def blend(a, b):
        R = b @ a.T
        v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
        length = np.linalg.norm(v)
        if length < 1e-7:
            return a
        x, y, z = v / length
        H = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        theta = k * np.arctan2(length, np.trace(R) - 1)
        return (np.eye(3) + sin(theta) * H + (1 - cos(theta)) * H @ H) @ a

    r.axes = tuple(blend(a, b) for a, b in zip(r.axes, q.axes))
    for key, paw in r.paws.items():
        step = ease(k, 0.20 * (key[1] > 0), 0.8 + 0.2 * (key[1] > 0))
        paw[:] = mix(paw, q.paws[key], step)
        paw[2] += 0.038 * sin(pi * step)
    return r


def tucked():
    from pup import DOG_STYLE

    r = pose("curl")
    if DOG_STYLE != "NOW":
        r.head += vec(0.013, 0.05, 0.035)
        r.axes = (*r.axes[:2], rz(2.57 - pi) @ rx(0.88) @ ry(0.17))
    return r


def blocking(t, c, house):
    def local(r, x, y, yaw=pi, z=None, support=None):
        return r, house + vec(x, y, c.bed if z is None else z), yaw, support

    if t < 5.92:
        if t < 3.0:
            return
        if t >= 5.17:
            # Reverse angle once all four paws have crossed the threshold.
            r = pose("sit")
            r.wag = sin(15 * t)
            animate(r, t, nod=0.095, tilt=0.17 * ease(t, 5.17, 5.67))
            return local(r, 0, 0.181)
        radius = 0.49
        arc = radius * pi / 2
        lead = 0.842
        length = lead + arc + 0.544

        def entrance(d):
            if d < lead:
                return vec(-radius - lead + d, -0.66, 0), -pi / 2
            a = min(pi / 2, (d - lead) / radius)
            return (
                vec(
                    -radius * (1 - sin(a)),
                    -0.17 - radius * cos(a) + max(0, d - lead - arc),
                    0,
                ),
                a - pi / 2,
            )

        def floor(y):
            return c.floor * ease(y, -0.106, 0)

        u = (t - 3) / 2.17
        d = length * (u - 0.09 * sin(2 * pi * u))
        r, p, a = travel(entrance, d, length, floor, cycle=0.35)
        r.head[2] -= 0.085 * between(p[1], -0.62, 0.23, 0.21)
        r.wag = 0.89 * sin(t * 14)
        animate(r, t, look=-0.22 * (1 - ease(t, 3.59, 4.13)))
        return local(
            r,
            *p[:2],
            a,
            p[2],
            lambda v: c.floor * ((v @ rz(a).T)[:, 1] + p[1] >= 0) - p[2]
        )
    if t < 11.39:
        # A hard landing, then a second, cushioned attempt.
        soft = ease(t, 8.13, 9.48)
        down = pulse(t, 6.83, 0.54) + ease(t, 9.58, 10.62)
        r = pose("down")
        r.head[2] -= 0.082 * down
        r.worried = 6.84 < t < 9.29
        r.head[2] += 0.033 * pulse(t, 7.13, 0.22)
        r.wag = 0.7 * sin(10 * t) * soft
        animate(r, t, tilt=0.28 * between(t, 7.01, 8.46), sleep=ease(t, 10, 10.65))
        return local(r, 0.21, 0.673, z=c.floor + 0.024 * soft)
    if 112.76 <= t < 116.21 or 129.58 <= t < 136.77 or 170 <= t < 173:
        return
    if 162 <= t < 166:
        k = between(t, 162.16, 165.91, 0.69)
        r = pose("sit")
        r.head[2] += 0.046 * k
        r.wag = sin(14 * t)
        animate(
            r,
            t,
            nod=0.22 * k,
            look=0.38 * sin(2.6 * t),
            tilt=0.22 * pulse(t, 165.20, 0.57),
        )
        return local(r, 0, 0.313)
    if 166 <= t < 168:
        r, p, a, s = straight(t, -0.599, 0.591, 166, 167.96, 0, c.floor)
        r.wag = sin(13 * t)
        return local(
            r,
            0,
            p[1],
            a,
            p[2],
            lambda v: s(v) + 0.024 * ((v[:, 1] + p[1] >= 0.17) & (v[:, 0] >= -0.126)),
        )
    if t >= 168:
        if t < 170:
            r = pose("down")
            animate(shake(r, t, 0.8), t)
            return local(r, 0, 0.742)
        r = pose("sit")
        r.wag = sin(12 * t)
        animate(r, t, nod=0.12, look=0.2 * cos(3 * t))
        return local(r, 0, 0.33)
    if t < 23.21:
        k = between(t, 12.62, 20.82, 0.47)
        r = change(pose(), pose("down"), ease(t, 21.15, 21.92))
        r.paws[1, 1][2] += 0.123 * between(t, 13.14, 16.64, 0.34)
        animate(shake(r, t, k * 0.68), t, nod=-0.56 * k, sleep=ease(t, 21.63, 22.13))
        return local(r, 0, 0.416)
    if t < 34.25:
        r = pose("sit")
        wet = between(t, 26.95, 29.34, 0.15)
        r.head[2] -= 0.052 * pulse(t, 27, 0.19)
        r.blink = pulse(t, 27.05, 0.25)
        r.worried = wet > 0.15
        r.wag = sin(10 * t) * 0.88
        r.tongue *= 1 - wet
        r.mouth *= 1 - wet
        animate(
            r,
            t,
            nod=0.24 * between(t, 25.4, 26.98) + 0.12 * ease(t, 30, 31),
            look=0.16 * sin(t * 3),
        )
        return local(r, 0, 0.21)
    if t < 49:
        k = between(t, 36.56, 43.7, 0.65)
        ang = 2 * pi * ease(t, 43.74, 45.07)
        r, p, yaw = travel(
            lambda d: (vec(0, 0.644, c.bed), pi + d / 0.19),
            ang * 0.19,
            2 * pi * 0.19,
            cycle=0.195,
        )
        if t < 43.74:
            r = change(pose("down"), pose(), ease(t, 36.8, 37.54))
            shake(r, t, k)
            r.head[2] -= 0.09 * k
        if t >= 45.07:
            r = settle(pose(), t, 45.07)
            for (front, side), paw in r.paws.items():
                if front:
                    stretch = ease(t, 46.92 + 0.13 * side, 47.51 + 0.13 * side)
                    paw[1] += 0.081 * stretch
                    paw[2] += 0.034 * sin(pi * stretch)
            r.head[2] -= 0.056 * ease(t, 47.3, 48.0)
        animate(r, t, sleep=ease(t, 47.3, 48.1))
        return local(r, *p[:2], yaw)
    if t < 57.95:
        r = pose()
        tap = between(t, 52.62, 53.75, 0.18)
        r.paws[1, -1][2] += (
            0.106 * tap * (1 - max(pulse(t, 53.03, 0.15), pulse(t, 53.50, 0.15)))
        )
        r.paws[1, -1][0] -= 0.115 * tap
        r.paws[1, -1][2] += 0.0235 * tap
        r.head[2] -= 0.047
        cold = between(t, 53.79, 57.97, 0.41)
        r = change(r, tucked(), cold)
        r.blink = 0.43 * cold
        animate(shake(r, t, cold), t, nod=-0.53 * (1 - cold), look=0.61 * (1 - cold))
        r.head[2] += 0.029 * cold
        return local(
            r,
            -0.295,
            0.606,
            support=lambda v: np.where(
                (v[:, 0] < -0.1689 - 0.92 * ease(t, 55.34, 56.23)) & (v[:, 0] > -0.947),
                0.0235,
                0,
            ),
        )
    if t < 63.38:
        ang = 2 * pi * ease(t, 59.06, 60.45)
        r, p, yaw = travel(
            lambda d: (vec(0, 0.63, c.bed), pi + d / 0.19),
            ang * 0.19,
            2 * pi * 0.19,
            cycle=0.195,
        )
        dig = between(t, 58, 59.05, 0.23)
        r.head[2] -= (0.11 + 0.033 * cos(19 * t)) * dig
        for side in [-1, 1]:
            paw = r.paws[1, side]
            paw[1] += 0.10 * dig * sin(t * 18) * side
            paw[2] += 0.066 * dig * (0.53 + 0.47 * cos(t * 18) * side)
        if t >= 60.45:
            r = change(pose(), tucked(), ease(t, 60.45, 61.38))
        animate(r, t, nod=-0.58 * dig, sleep=ease(t, 61, 61.62))
        return local(r, *p[:2], yaw)
    if t < 69.96:
        start, end = (63.42, 65.36) if t < 68.07 else (68.08, 69.81)
        r, p, a, s = straight(t, 0.61, -0.74, start, end, pi, c.bed)
        # No sill on the first exit yet. Duck under the lower lintel.
        r.head[2] -= 0.041 * between(t, 63.71, 64.46, 0.23)
        r.wag = 0.65 * sin(17 * t)
        animate(r, t, nod=-0.23, look=0.59 * ease(t, end - 0.31, end))
        return local(r, *p[:2], a, p[2], s)
    if t < 75.45 or 153.16 <= t < 156.94:
        summer = t > 100
        u = min(t - 83.63, 71.99) if summer else t
        chin = ease(u, 70.10, 70.83) * (1 - ease(u, 72.37, 73.13))
        r = settle(pose(), min(u, 69.61 + 74.22 - u), 69.61, chin)
        r.head[2] += (c.sill - c.straw) * chin + 0.012
        for paw in r.paws.values():
            paw[2] += (c.sill - c.straw) * ease(paw[1], 0.20, 0.24)
        gust = 0 if summer else between(t, 72.52, 75.46, 0.53)
        r.ears = tuple(
            (a + 0.52 * gust, b + gust * (0.53 + 0.32 * sin(22 * t + i)))
            for i, (a, b) in enumerate(r.ears)
        )
        animate(shake(r, t, 0.44 * gust), t, sleep=chin, nod=0.14 * gust)
        return local(
            r,
            c.entry,
            0.30,
            pi,
            c.bed,
            lambda v: walkway(0.30 - v[:, 1], c.bed) - c.bed,
        )
    if t < 86.38:
        u = min(t - 75.45, 86.38 - t)
        r, p, a, s = straight(u, 0.30, 0.742, 0, 1.28, pi, c.bed)
        if u > 1.28:
            r = settle(pose(), u, 1.28)
        gust = between(t, 84.02, 86.38, 0.38)
        r.ears = tuple(
            (a + 0.29 * gust, b + gust * (0.58 + 0.29 * sin(24 * t + i)))
            for i, (a, b) in enumerate(r.ears)
        )
        animate(
            shake(r, t, 0.69 * gust),
            t,
            nod=0.23 * gust,
            sleep=between(t, 77.25, 84.38, 0.32),
        )
        return local(r, *p[:2], a, p[2], s)
    if t < 98.73:
        u = float(
            np.interp(
                t,
                [86.38, 88.28, 91.72, 95.26, 98.73],
                [85.27, 87.11, 89.55, 95.04, 98.45],
            )
        )
        r, pos, a, s = passage(u, c, house)
        if t >= 94.76:
            curled = pose("curl")
            R = rz(2.23)
            base = vec(-0.322, 0.606, c.bed)
            for point in (
                curled.head,
                curled.hip,
                curled.shoulder,
                *curled.paws.values(),
            ):
                point[:] = R @ point + base
            curled.axes = tuple(R @ axis for axis in curled.axes)
            from pup import DOG_STYLE

            if DOG_STYLE != "NOW":
                curled.head += vec(0.021, -0.013, 0.061)
                curled.axes = (*curled.axes[:2], rz(2.63) @ rx(1.06) @ ry(0.21))
            change(r, curled, ease(t, 94.76, 95.54))
            r.ears = ((0.43, 0.28), (0.46, 0.22))
        return r, pos, a, s
    if t < 102.05:
        r = pose("down")
        gust = between(t, 99.24, 100.19, 0.33) + between(t, 100.41, 102, 0.40)
        animate(shake(r, t, 0.76 * gust), t, sleep=1 - gust)
        return local(r, -0.03, 0.719)
    if t < 109.61:
        # Keep the original nose push, then walk straight into the single room.
        u = float(
            np.interp(
                t,
                [102.05, 103.69, 104.9, 105.61, 106.45, 107.23],
                [105, 106.16, 106.91, 107.59, 108.11, 108.20],
            )
        )
        r, pos, a, s = passage(u, c, house)
        return r, pos - vec(0.403, 0, 0), a, s
    if t < 129.58:
        tight = ease(t, 110.63, 112.21) * (1 - ease(t, 116.77, 117.98))
        r = change(pose("down"), tucked(), tight)
        r.blink = 0.32 * tight
        r.head[2] += 0.05 * between(t, 119, 124.42, 0.63)
        animate(
            shake(r, t, tight * 0.45),
            t,
            nod=0.34 * between(t, 120, 122.4),
            sleep=max(pulse(t, 122.44, 0.24), between(t, 117.6, 119.04)),
        )
        return local(r, -0.234, 0.69)
    if t < 138.94:
        r, p, a, s = straight(t, -0.42, 0.646, 136.77, 137.81, 0, c.bed)
        jump = 0.073 * sin(pi * ease(t, 136.79, 137.65))
        if t >= 137.81:
            r = change(pose(), pose("down"), ease(t, 137.81, 138.72))
        animate(r, t, nod=-0.15)
        return local(r, 0, p[1], a, p[2] + jump, lambda v: s(v) - jump)
    if t < 148.87:
        k = between(t, 140.02, 141.96, 0.43) + between(t, 145.39, 149.38, 0.76)
        r = pose()
        r.mouth = 0.3 + 0.7 * k
        r.head[:] = mix(r.head, vec(0, 0.319, 0.253), k)
        r.head[1] += 0.029 * pulse(t, 140.83, 0.22)
        r.head[2] += (
            0.013 * pulse(t, 141.46, 0.27)
            - 0.019 * pulse(t, 140.83, 0.20)
            + 0.031 * pulse(t, 142.08, 0.22)
        )
        r.shoulder[2] -= 0.026 * k
        r.head[2] += 0.010 * k
        r.tongue = 0.53 * pulse(t, 141.46, 0.24) + (
            0.82 + 0.30 * sin(20 * t)
        ) * between(t, 146.09, 148.88, 0.23)
        animate(
            r,
            t,
            nod=-0.55 * k,
            look=-0.45 * (1 - k),
            tilt=0.20 * pulse(t, 142.23, 0.38),
        )
        r.blink = max(r.blink, pulse(t, 141.83, 0.19))
        return r, vec(-0.122, -1.925, 0), -pi / 2, None
    if t < 153.16:
        r, p, a, s = straight(t, 0.50, -0.63, 149.45, 151.13, pi, c.bed, c.entry)
        # The dog watches from the lawn while the house moves into the shade.
        p[0] -= 0.986 * ease(t, 151.16, 152.26)
        r.tongue = 1 + 0.23 * sin(24 * t)
        r.head[2] += 0.012 * cos(18 * t)
        animate(r, t, look=0.45 * ease(t, 150.59, 151.1))
        return local(r, *p[:2], a, p[2], s)
    if t < 158.95:
        return local(
            animate(shake(pose(), t), t, nod=0.25), -0.201, -0.42, pi + 0.36, 0
        )
    # Run across the porch into the warm light.
    d = 2.016 * ease(t, 159.04, 161.69)
    r, p, a = travel(lambda u: (vec(-0.455, 1.862 + u, 0.867), 0), d, 2.016)
    r.wag = 0.70 * sin(12 * t)
    animate(
        r,
        t,
        look=0.69 * pulse(t, 159.32, 0.38) - 0.49 * pulse(t, 161.32, 0.32),
        nod=0.17,
    )
    return r, p, a, None
