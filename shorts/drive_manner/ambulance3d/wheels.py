"""Commercial van tyres, vented six-lug rims and the four X-axis pivots."""

from math import cos, pi, sin

from body import AXLES, RADIUS, SIDES, TRACK
from geometry import car, disc, loft, offset, part, pipe, rr, side, slab, spun, tube


def wheel(s, k, axle):
    p = (s * TRACK, RADIUS, axle)
    front_wheel = axle > 0
    name = "Wheel_" + k + "_" + str(round(abs(axle) * 1000)) + ("Front" if front_wheel else "Rear")
    part(name, p, radius=RADIUS, front=front_wheel, side=k)
    f = offset(side(s), axle, RADIUS, TRACK)
    if car.far:
        spun(
            "Tyre",
            f,
            0,
            0,
            [(0.312, -0.104), (0.345, -0.079), (0.345, 0.079), (0.312, 0.105), (0.215, 0.105)],
            32,
            True,
        )
        spun(
            "Alloy",
            f,
            0,
            0,
            [(0.213, 0.105), (0.206, 0.109), (0.194, 0.099), (0.147, 0.12), (0.07, 0.116)],
            20,
            True,
        )
        disc("Satin", f, 0, 0, 0.123, 0.075, 0.03, 10)
        for i in range(12):
            a = (i + 0.5) * pi / 6
            disc("Intake", f, 0.157 * cos(a), 0.157 * sin(a), 0.115, 0.023, 0.009, 6)
        return name

    def hoop(m, profile, count=64, cap=False):
        spun(m, f, 0, 0, profile, count, cap)

    # Grooves cut into the rolling surface. Each tyre touches the ground at y=0.
    profile = [
        (0.198, -0.084),
        (0.237, -0.096),
        (0.261, -0.105),
        (0.298, -0.106),
        (0.321, -0.101),
        (0.337, -0.089),
        (0.343, -0.077),
        (0.345, -0.064),
    ]
    for t in (-0.048, -0.016, 0.016, 0.048):
        profile.extend([(0.345, t - 0.004), (0.338, t - 0.0025), (0.338, t + 0.0025), (0.345, t + 0.004)])
    profile.extend(
        [
            (0.345, 0.067),
            (0.342, 0.081),
            (0.336, 0.09),
            (0.329, 0.097),
            (0.314, 0.103),
            (0.294, 0.107),
            (0.268, 0.108),
            (0.241, 0.104),
            (0.224, 0.099),
            (0.21, 0.098),
        ]
    )
    hoop("Tyre", profile, 96)
    hoop("Sidewall", [(0.31, 0.105), (0.308, 0.107), (0.304, 0.1075), (0.302, 0.106)], 72)
    hoop("Sidewall", [(0.253, 0.106), (0.252, 0.108), (0.239, 0.106), (0.236, 0.104)], 72)
    hoop("Tread", [(0.232, 0.103), (0.229, 0.105), (0.224, 0.102)], 72)
    for i in range(60):
        a = 2 * pi * i / 60
        for sign in (-1, 1):
            curve = []
            for j, (r, d) in enumerate(
                ((0.34284, 0.054), (0.3419, 0.078), (0.3348, 0.091), (0.324, 0.0985), (0.319, 0.1017))
            ):
                ang = a + sign * (0.008 * j + 0.013)
                curve.append(f(r * cos(ang), r * sin(ang), sign * d))
            tube("Tread", curve, 0.0021, 4)
        if i % 2 == 0:
            z = 0.273 * cos(a)
            y = 0.273 * sin(a)
            pipe("Sidewall", f, [(z, y), (1.056 * z, 1.056 * y)], 0.0015, 4, 0.107)
    # Barrel, brake disc, concentric lip, dished cover and its twelve vent windows.
    hoop(
        "Graphite",
        [(0.197, -0.091), (0.215, -0.09), (0.216, 0.078), (0.207, 0.085), (0.197, 0.081)],
        48,
        True,
    )
    disc("Rotor", f, 0, 0, 0.068, 0.174, 0.021, 48, 0.004)
    hoop(
        "Alloy",
        [
            (0.207, 0.085),
            (0.219, 0.099),
            (0.219, 0.106),
            (0.214, 0.11),
            (0.208, 0.11),
            (0.2, 0.092),
            (0.185, 0.084),
            (0.174, 0.103),
            (0.164, 0.112),
            (0.145, 0.12),
            (0.128, 0.123),
            (0.111, 0.121),
            (0.103, 0.107),
        ],
        64,
        True,
    )
    hoop("Chrome", [(0.218, 0.106), (0.216, 0.111), (0.208, 0.111)], 64)
    hoop("Satin", [(0.201, 0.094), (0.194, 0.091), (0.185, 0.091), (0.182, 0.093)], 64)
    for i in range(12):
        a = (i + 0.5) * 2 * pi / 12

        def hole(u, v, d, a=a):
            return f(u * cos(a) - v * sin(a), u * sin(a) + v * cos(a), d - 0.46 * (u - 0.153))

        loops = []
        for w, h, d in ((0.052, 0.059, 0.113), (0.047, 0.054, 0.119), (0.035, 0.042, 0.12)):
            loops.append((rr(0.151, 0, w, h, 0.015, 3), d))
        loft("Satin", hole, loops)
        slab("Intake", hole, 0.151, 0, 0.117, 0.037, 0.044, 0.004, 0.017, 0, 3)
    hoop("Satin", [(0.101, 0.108), (0.099, 0.113), (0.068, 0.115), (0.065, 0.119)], 48, True)
    disc("Alloy", f, 0, 0, 0.125, 0.064, 0.031, 36, 0.005)
    disc("Satin", f, 0, 0, 0.142, 0.05, 0.009, 32, 0.003)
    for i in range(6):
        a = i * pi / 3
        z, y = 0.084 * cos(a), 0.084 * sin(a)
        disc("Graphite", f, z, y, 0.115, 0.015, 0.004, 12)
        disc("Chrome", f, z, y, 0.124, 0.011, 0.018, 6, 0.002)
    disc("Gasket", f, -0.14, 0.136, 0.108, 0.005, 0.028, 8)
    return name


def running_gear():
    return [wheel(s, k, z) for z in reversed(AXLES) for s, k in SIDES]
