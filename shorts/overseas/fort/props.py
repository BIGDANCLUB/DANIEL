import numpy as np
from kid import (
    Camera,
    Captions,
    I,
    at,
    colors,
    cos,
    ease,
    mark,
    pi,
    rod,
    ry,
    shirt,
    sin,
    sqrt,
    star,
    vec,
)
from bedroom import bulb, puff, room


def starbursts(s, x, y, z, t):
    for j in range(4):
        u = ease(t, 0.085 * j, 0.085 * j + 0.19) * (
            1 - ease(t, 0.085 * j + 0.25, 0.085 * j + 0.63)
        )
        if u > 0:
            p = vec(
                x + [0.34, -0.33, 0.13, -0.19][j],
                y,
                z + [0, -0.17, 0.167, 0.08][j] + 0.069 * t,
            )
            star(
                s,
                p,
                u * (0.113 if j == 0 else 0.073),
                s.mat("ffe67a", width=0, lit=1),
                ry(t * 0.71),
                4,
            )
            star(
                s,
                p + [0, 0.004, 0],
                u * 0.043,
                s.mat("ffffff", width=0, lit=1),
                ry(t * 0.71),
                4,
            )
            bulb(s, p, 0.107, [71 * u, 54 * u, 16 * u])


def bear(s, k, p, R=I, dress=1):
    m = s.mat("db813e", "aa4543", 1.18, 5)
    soft = s.mat("ffce89", "e49665", 0.74, 5)
    thread = s.mat("4c2437", width=0, lit=0.94)
    with at(s, p, R):
        if dress >= 0:
            # As the collar rolls up the belly, the cuffs follow the two arm axes.
            # Keep the paws beyond the openings and hide the covered joints.
            sleeve = ease(dress, 0.16, 0.84)
            s.oval((0, 0, -0.28), (0.153, 0.108, 0.182), m, n=40)
            for i in [-1, 1]:
                s.oval((i * 0.124, 0.054, -0.436), (0.088, 0.114, 0.084), m, n=32)
                s.oval((i * 0.124, 0.146, -0.436), (0.056, 0.023, 0.055), soft)
                origin = vec(i * 0.111, 0, -0.213)
                direction = vec(i * 0.111, 0.018, -0.11)
                rod(s, origin, origin + direction, 0.056, m)
                if sleeve:
                    root = origin + direction * (0.74 - 0.74 * sleeve)
                    tip = origin + direction * 0.79
                    rod(s, root, tip, 0.068, colors(s, k)[4])
                    s.oval(
                        tip, (0.071, 0.071, 0.018), colors(s, k)[5], ry(-i * 0.78), 32
                    )
            if dress > 0:
                with at(
                    s,
                    (0, 0.018, -0.275 - (1 - dress) * 0.053),
                    I,
                    1.18 * np.diag([1, 1, 0.34 + 0.66 * dress]),
                ):
                    shirt(s, k)
        h = len(s.verts)
        for i in [-1, 1]:
            s.oval((i * 0.156, -0.007, 0.117), (0.076, 0.05, 0.079), m, n=32)
            s.oval((i * 0.156, 0.028, 0.117), (0.046, 0.021, 0.05), soft, n=28)
        s.oval((0, 0, 0), (0.207, 0.138, 0.168), m, n=52)
        s.oval((0, 0.115, -0.053), (0.091, 0.044, 0.069), soft, n=36)
        for i in [-1, 1]:
            s.oval((i * 0.086, 0.126, 0.003), (0.024, 0.01, 0.027), thread, n=28)
            for u in [-1, 1]:
                s.line(
                    [
                        (i * 0.086 - 0.009, 0.137, -0.007 * u + 0.003),
                        (i * 0.086 + 0.009, 0.137, 0.007 * u + 0.003),
                    ],
                    0.0027,
                    soft,
                )
            s.line(
                [
                    (0, 0.161, -0.06),
                    (i * 0.023, 0.155, -0.078),
                    (i * 0.043, 0.152, -0.069),
                ],
                0.003,
                thread,
            )
        s.oval((0, 0.16, -0.034), (0.031, 0.018, 0.019), thread, n=28)
        s.line([(0, 0.16, -0.034), (0, 0.162, -0.062)], 0.003, thread)
        for z in np.arange(0.04, 0.15, 0.025):
            y = 0.138 * sqrt(1 - (z / 0.168) ** 2)
            s.line([(-0.011, y + 0.002, z), (0.011, y + 0.002, z)], 0.0026, soft)
        mark(s, h, "teddy")


def hallshot(s, t, door=0, mom=False, close=False):
    room(s, door, mom)
    if close:
        return Camera((-0.722, -0.827, 0.657), (-0.045, 1, 0.058), 1.487)
    return Camera((-0.719, -0.845, 0.381), (-0.095, 1, 0.19), 1.741)


def ripples(s, p, t):
    with at(s, p):
        for i in [-1, 1]:
            for j in range(3):
                a = np.linspace(-0.66, 0.66, 25)
                v = (t * 1.74 + j / 3) % 1
                r = 0.108 + 0.211 * v
                line = np.stack([i * (0.079 + r * np.cos(a)), a * 0, r * np.sin(a)], -1)
                s.line(
                    line,
                    0.001 + 0.008 * sin(v * pi),
                    s.mat("ffef88", width=0.36, lit=1, cast=False),
                )


def screen(s, u, failed=False, morning=False):
    # Game art is modelled in the plane of the device. A sprout misses a floating hoop.
    shell = s.mat("ffad39", "da533a", 1.1, 5)
    ink = s.mat("382952", "251e4c", 0.75, 6)

    def solid(c):
        return s.mat(c, width=0, lit=1, cast=False)

    puff(s, (0, 0, 0), (0.165, 0.043, 0.102), shell, ex=0.72)
    for i in [-1, 1]:
        s.oval(
            (i * 0.113, 0.002, -0.037),
            (0.056, 0.038, 0.086),
            shell,
            ry(-i * 0.38),
            n=32,
        )
        s.oval((i * 0.099, 0.009, 0.081), (0.025, 0.02, 0.018), ink)
        s.oval((i * 0.136, 0.035, -0.011), (0.016, 0.009, 0.023), ink, n=32)
        s.oval(
            (i * 0.136, 0.043, -0.01), (0.012, 0.006, 0.017), s.mat("fa7463", group=6)
        )
    puff(s, (0, 0.042, 0), (0.113, 0.007, 0.079), ink, ex=0.57)
    puff(s, (0, 0.049, 0), (0.105, 0.004, 0.071), solid("3288ac"), ex=0.52)
    for j in range(8):
        x = ((j * 0.084 - (0 if morning else u) * 0.12 + 0.09) % 0.174) - 0.087
        star(s, (x, 0.054, 0.029 * sin(j * 43)), 0.004, solid("96f7ee"), tips=4)
    for i in [-1, 1]:
        puff(
            s,
            (i * 0.066, 0.056, -0.041),
            (0.029, 0.003, 0.01),
            solid("a5f5b4"),
            ex=0.52,
        )
    a = np.linspace(0, pi * 2, 51)
    s.line(
        np.stack(
            [0.016 * np.cos(a) + 0.029, a * 0 + 0.056, 0.021 * np.sin(a) + 0.006], -1
        ),
        0.003,
        solid("ffdd55"),
    )
    for j in range(3):
        x = 0.014 - 0.016 * j
        col = solid("43477a" if j == 0 and failed and u > 0.42 else "ff6468")
        for i in [-1, 1]:
            s.oval(
                (x + i * 0.0026, 0.059, -0.055),
                (0.0038, 0.002, 0.006),
                col,
                ry(i * 0.63),
            )
    x = -0.071 + 0.043 * u if not failed else -0.028 + 0.02 * ease(u, 0, 0.4)
    z = (
        -0.011 + 0.003 * sin(u * 14)
        if not failed
        else -0.011 - 0.044 * ease(u, 0.02, 0.42)
    )
    if not failed or u < 0.42:
        s.oval((x, 0.063, z), (0.015, 0.004, 0.015), s.mat("d4ff71", lit=1), n=32)
        for i in [-1, 1]:
            s.oval(
                (x + i * 0.005, 0.065, z + 0.016),
                (0.007, 0.002, 0.003),
                solid("6feb78"),
                ry(-i * 0.49),
            )
            s.oval((x + i * 0.006, 0.068, z), (0.0018, 0.001, 0.0033), ink)
    else:
        for i in range(7):
            a = i * 2 * pi / 7
            star(
                s,
                (x + 0.024 * cos(a), 0.066, -0.025 + 0.024 * sin(a)),
                max(0.00001, 0.008 * (1 - ease(u, 0.46, 0.82))),
                solid("ffce82"),
                tips=4,
            )
    bulb(s, (0, 0.07, 0.01), (0.174, 0.097), [0, 24, 29])
    s.game = True
    return Camera((0, 0, 0), (0, 1, 0.0), 0.438 - 0.016 * u)


def overlay(img, s, cam):
    if getattr(s, "game", False):
        x, y = cam.project((0, 0.059, 0.045))
        c = Captions(img)
        box = c.label("LEVEL 1", "heading", (x, y))
        s.safe = [("screen", box)]
