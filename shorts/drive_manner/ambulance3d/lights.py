"""Folded roof lenses, dual horns, front fascia, mirrors and rear combination lamps."""

from math import cos, pi, sin, sqrt

from body import SIDES, face, flank, fw, leading, rear, trailing, width
from geometry import (
    axes,
    bezel,
    car,
    disc,
    front,
    grid,
    loft,
    mirrored,
    mix,
    offset,
    panel,
    part,
    pipe,
    rr,
    seq,
    slab,
    spun,
    steps,
    strips,
    top,
    tube,
)


def node(role, k, p, banks=(), parent="World"):
    # Positions of scattering sprites are stored relative to the light pivot.
    part(
        role + "_" + k,
        p,
        parent,
        role=role,
        side=k,
        emitters=[
            {"p": [round(a - b, 6) for a, b in zip(q, p)], "n": list(n), "width": w} for q, n, w in banks
        ],
    )


def roof_lens(s, back=False):
    """Unrolled horizontal distance u curves around the corner and along the side."""

    def project(u, y, d=0):
        a = 0.601 if back else 0.629
        b = 0.925 if back else 0.978
        t = max(0, min(1, (u - a) / (b - a))) * pi / 2
        k = (y - 2.119) / 0.35
        x = min(u, a) + ((0.245 if back else 0.225) - 0.027 * k + d) * sin(t)
        if back:
            z = (
                -2.674
                + 0.019 * (min(a, u) / a) ** 2
                + 0.036 * k
                + 0.257 * (1 - cos(t))
                + max(0, u - b)
                - d * cos(t)
            )
        else:
            z = (
                2.084
                - 0.039 * (min(a, u) / a) ** 2
                - 0.121 * k
                - 0.26 * (1 - cos(t))
                - max(0, u - b)
                + d * cos(t)
            )
        return s * x, y, z

    return project


def pod(f, back):
    # Upper reflector rolls toward the roof. A full-depth red return is visible
    # in the bird's eye shots; the optical face uses a separate translucent shell.
    length = 1.535 if not back else 1.29
    start = 0.024 if not back else 0.357
    bottom = 2.126 if not back else 2.136
    high = 2.447 if not back else 2.393

    def fade(u):
        return max(0, (u - 0.9) / (length - 0.9))

    def wrapped(u, y, d):
        t = fade(u)
        return f(u, y + (2.248 - y) * (0.59 * t * t), d - 0.002 * t**3)

    us = seq(start, length, steps(60, 16))
    # Draw all exposed returns using the normals of the unrolled cross section.
    profile = [
        ("Gasket", bottom - 0.012, -0.143),
        ("Gasket", bottom - 0.012, 0.001),
        ("Blackout", bottom - 0.004, 0.009),
        ("Garnet", bottom + 0.011, 0.019),
        ("Ruby", bottom + 0.02, 0.02),
        ("Ruby", bottom + 0.035, 0.016),
        ("Ruby", high - 0.047, 0.015),
        ("Ruby", high - 0.026, 0.021),
        ("Ruby", high - 0.011, 0.013),
        ("Ruby", high + 0.005, -0.01),
        ("Ruby", high + 0.016, -0.047),
        ("Ruby", high + 0.019, -0.151),
        ("Ruby", high + 0.016, -0.281),
        ("Garnet", high - 0.012, -0.393),
    ]
    if back:
        profile = profile[:-1]
    if car.far:
        profile = [profile[i] for i in (0, 2, 4, 7, 9, -1)]

    def shape(u, y, d):
        if d >= -0.04:
            return wrapped(u, y, d)
        # Loft to an inner ledge on the roof. Normal offsets alone fold into
        # themselves where the offset exceeds the radius of the quarter panel.
        x, h, z = wrapped(u, y, -0.04)
        if y < 2.2:
            return wrapped(u, y, d)
        sign = 1 if x > 0 else -1
        t = (-d - 0.04) / (0.241 if back else 0.353)
        angle = min(1, max(0, (u - 0.626) / 0.377)) * pi / 2
        x1 = sign * (0.81 * min(u, 0.626) + 0.17 * sin(angle))
        z1 = (
            1.5 - 0.057 * (min(u, 0.626) / 0.626) ** 2 - 0.138 * (1 - cos(angle)) - 0.72 * max(0, u - 1.003)
        )
        if back:
            z1 = (
                -2.321
                + 0.044 * (min(u, 0.626) / 0.626) ** 2
                + 0.175 * (1 - cos(angle))
                + 0.58 * max(0, u - 1.003)
            )
        return mix(x, x1, t), h, mix(z, z1, t)

    reverse_f = mirrored(wrapped, 0.5, 2.2, 0.01)
    i = 0
    while i < len(profile) - 1:
        j = i + 1
        while j < len(profile) - 1 and profile[j][0] == profile[i][0]:
            j += 1
        v = [shape(u, y, d) for _, y, d in profile[i : j + 1] for u in us]
        car.add(profile[i][0], v, strips(len(us), j - i + 1), reverse_f)
        i = j
    for u, reverse in ((start, False), (length, True)):
        v = [shape(u, y, d) for _, y, d in profile]
        car.add("Ruby", v, [tuple(range(len(v)))], mirrored(wrapped, 0.5, 2.2, 0.01) ^ reverse)
    u0 = 0.37 if back else 0.238
    lo = bottom + 0.041
    hi = high - 0.049
    if car.far:
        panel("Lamp core", wrapped, u0, length - 0.056, lo + 0.018, hi - 0.006, 0.029, 15, 2)
        for a in seq(u0, length - 0.056, 12):
            pipe("Ruby", wrapped, [(a, lo), (a, hi)], 0.006, 4, 0.034)
        pipe("Garnet", wrapped, [(a, (lo + hi) / 2) for a in us if a >= u0], 0.006, 4, 0.033)
        return
    panel("Garnet", wrapped, u0 - 0.015, length - 0.025, lo - 0.004, hi + 0.004, 0.019, 44, 3)
    # Two banks of moulded TIR optics, a horizontal light pipe and vertical prisms.
    for a, b, count in (
        (u0, 0.608, 4 if not back else 3),
        (0.63, 0.949, 4),
        (0.969, length - 0.05, 6 if not back else 4),
    ):
        pitch = (b - a) / count
        for i in range(count):
            u = a + (i + 0.5) * pitch
            h = (hi - lo) / 2
            for j in range(2):
                y = lo + h * (j + 0.5)
                slab("Ruby", wrapped, u, y, 0.023, pitch - 0.003, h - 0.006, 0.016, 0.012, 0, 3)
                slab("Lamp core", wrapped, u, y, 0.032, pitch - 0.013, h - 0.014, 0.019, 0.018, 0.004, 3)
                slab("Flare", wrapped, u, y, 0.043, pitch * 0.58, h * 0.31, 0.008, 0.009, 0.002, 2)
                for a0 in (-0.34, 0.34):
                    slab("Reflector", wrapped, u + pitch * a0, y, 0.043, 0.004, h * 0.68, 0.007)
    for y in (lo - 0.003, (lo + hi) / 2, hi + 0.003):
        pipe("Lamp core", wrapped, [(u, y) for u in seq(u0, length - 0.03, 42)], 0.006, 7, 0.049)
    for i, u in enumerate(seq(u0 - 0.009, length - 0.018, 63)):
        pipe("Ruby", wrapped, [(u, lo - 0.015), (u, hi + 0.014)], 0.00185, 4, 0.054)
    panel("Ruby lens", wrapped, u0 - 0.012, length - 0.012, lo - 0.017, hi + 0.017, 0.055, 56, 4)
    for y in (lo - 0.017, hi + 0.017):
        panel(
            "Ruby lens",
            lambda u, d, t, y=y: wrapped(u, y + t, d),
            u0 - 0.012,
            length - 0.012,
            0.012,
            0.055,
            0,
            48,
            flip=y < lo,
        )
    for u in (u0 - 0.012, length - 0.012):
        panel(
            "Ruby lens",
            lambda d, y, t, u=u: wrapped(u + t, y, d),
            0.012,
            0.055,
            lo - 0.017,
            hi + 0.017,
            0,
            1,
            3,
            flip=u < u0,
        )


def pa():
    # Centre PA grille. Both horns are modelled through the grille right up to the throat.
    f = axes((0, 2.274, 2.072), v=(0, 1, -0.351), d=(0, 0.063, 1))
    part("Speaker", f(0, 0, 0.058), "Lightbar")
    slab("Paint", f, 0, 0, -0.056, 0.491, 0.351, 0.311, 0.06, 0.034, 7)
    slab("Gasket", f, 0, 0, 0.087, 0.463, 0.266, 0.048, 0.053, 0.019, 7)
    slab("Graphite", f, 0, 0, 0.106, 0.442, 0.249, 0.035, 0.048, 0.009, 7)
    slab("Intake", f, 0, 0, 0.12, 0.413, 0.215, 0.022, 0.038, 0.007, 6)
    if car.far:
        for i in range(6):
            slab("Satin", f, 0, (i - 2.5) * 0.031, 0.144, 0.381, 0.012, 0.026)
        return
    bezel("Alloy", f, 0, 0, 0.129, 0.447, 0.254, 0.049, 0.009, 0.007, 7)
    loft(
        "Graphite",
        f,
        [
            (rr(0, 0, w, h, r, 7), d)
            for w, h, r, d in [
                (0.427, 0.236, 0.043, 0.115),
                (0.427, 0.235, 0.042, 0.173),
                (0.418, 0.226, 0.041, 0.189),
                (0.396, 0.208, 0.038, 0.189),
                (0.388, 0.204, 0.036, 0.181),
                (0.388, 0.204, 0.036, 0.127),
            ]
        ],
    )
    for s, k in SIDES:
        x = s * 0.099
        spun(
            "Satin",
            f,
            x,
            0,
            [(0.089, 0.162), (0.086, 0.161), (0.068, 0.151), (0.051, 0.137), (0.036, 0.132)],
            48,
        )
        spun(
            "Satin",
            f,
            x,
            0,
            [(0.089, 0.159), (0.092, 0.164), (0.092, 0.168), (0.088, 0.17), (0.085, 0.165)],
            48,
        )
        disc("Gasket", f, x, 0, 0.136, 0.039, 0.012, 36, 0.004)
        disc("Alloy", f, x, 0, 0.144, 0.024, 0.021, 32, 0.004)
        spun("Satin", f, x, 0, [(0.019, 0.154), (0.014, 0.159), (0.009, 0.161), (0.005, 0.162)], 36, True)
        for a in (-1, 1):
            disc("Seal", f, s * 0.195, 0.093 * a, 0.189, 0.0095, 0.007, 18, 0.001)
            disc("Alloy", f, s * 0.195, 0.093 * a, 0.193, 0.006, 0.003, 6)
            disc("Gasket", f, s * 0.195, 0.093 * a, 0.195, 0.0026, 0.002, 6)
        # Side pockets and stanchions. The slots between the vanes are open.
        for a in (0.023, 0.182):
            slab("Gasket", f, s * a, 0, 0.154, 0.009, 0.183, 0.044, 0.004, 0.003)
    for i in range(-4, 5):
        y = i * 0.0214
        w = 0.393 - 0.02 * (abs(i) / 4) ** 3
        slab("Seal", f, 0, y, 0.170, w, 0.009, 0.023, 0.004, 0.003, 3)
        slab("Graphite", f, 0, y + 0.003, 0.182, w - 0.009, 0.004, 0.004, 0.002)
    slab("Graphite", f, 0, 0, 0.182, 0.013, 0.213, 0.015, 0.006, 0.003)
    # White moulding bridging the lamps above the windshield.
    part("Coachwork")
    slab("Paint", f, 0, 0.015, -0.194, 0.457, 0.306, 0.474, 0.075, 0.042, 7)
    # Common central spine between the two red lens returns.
    slab("Paint", top, 0, 1.77, 2.424, 0.114, 0.47, 0.091, 0.044, 0.034, 6)


def lightbar():
    part("Lightbar", (0, 2.117, 1.754))
    for s, k in SIDES:
        f = roof_lens(s)
        banks = [
            (f(0.458, 2.268, 0.082), (0, 0, 1), 0.63),
            (f(0.786, 2.273, 0.073), (s * 0.707, 0, 0.707), 0.494),
            (f(1.197, 2.272, 0.071), (s, 0, 0), 0.49),
        ]
        node("BeaconRoof", k, f(0.457, 2.26, 0.029), banks, "Lightbar")
        pod(f, False)
        b = roof_lens(s, True)
        banks = [
            (b(0.511, 2.258, 0.077), (0, 0, -1), 0.54),
            (b(0.82, 2.259, 0.074), (0.87 * s, 0, -0.5), 0.44),
        ]
        node("BeaconRear", k, b(0.57, 2.248, 0.022), banks)
        pod(b, True)
        f = flank(s)
        node("BeaconSide", k, f(-0.435, 2.244, 0.024), [(f(-0.435, 2.244, 0.074), (s, 0, 0), 0.413)])
        repeater(f, -0.435, 2.244, 0.324, 0.119)
        part("Coachwork")
        for z in (-1.46, 0.496):
            slab("Seal", f, z, 2.239, 0.004, 0.318, 0.104, 0.033, 0.04, 0.011, nv=3)
            slab("Alloy", f, z, 2.239, 0.022, 0.302, 0.092, 0.023, 0.034, 0.009, nv=3)
            slab("Prism", f, z, 2.239, 0.037, 0.266, 0.063, 0.018, 0.029, 0.007, nv=3)
            if not car.far:
                for i in range(-4, 5):
                    disc("Headlamp", f, z + 0.028 * i, 2.239, 0.049, 0.011, 0.009, 12, 0.002)
    pa()


def repeater(f, x, y, w, h, z=0):
    slab("Gasket", f, x, y, z + 0.016, w + 0.024, h + 0.022, 0.045, 0.028, 0.009, nv=3)
    slab("Chrome", f, x, y, z + 0.033, w + 0.012, h + 0.012, 0.02, 0.024, 0.007, nv=3)
    slab("Garnet", f, x, y, z + 0.044, w, h, 0.028, 0.024, 0.006, nv=3)
    if car.far:
        slab("Lamp core", f, x, y, z + 0.061, w - 0.008, h - 0.008, 0.025, 0.015)
        return
    n = 6
    for i in range(n):
        x1 = x + (i - (n - 1) / 2) * (w - 0.018) / n
        slab("Lamp core", f, x1, y, z + 0.056, (w - 0.027) / n, h - 0.019, 0.017, 0.012, 0.004, 3)
        for a in (-1, 1):
            disc("Flare", f, x1, y + a * h * 0.185, z + 0.069, h * 0.121, 0.009, 12, 0.002)
    slab("Ruby lens", f, x, y, z + 0.056, w + 0.003, h + 0.002, 0.045, 0.024, 0.007, nv=4)
    for t in seq(x - w * 0.45, x + w * 0.45, 25):
        pipe("Ruby", f, [(t, y - h * 0.397), (t, y + h * 0.397)], 0.0013, 4, z + 0.079)


def mirrors(s, k):
    part("Door_" + k)
    f = flank(s)
    z = 2.104
    slab("Gasket", f, z, 1.347, 0.02, 0.182, 0.202, 0.072, 0.039, 0.019)
    tube("Seal", [f(z, 1.372, 0.033), f(z, 1.362, 0.128), f(z + 0.028, 1.414, 0.181)], 0.041, 10)
    # Large commercial mirror with a separate wide-angle lower section.
    mirror = axes((s * 1.079, 1.523, 2.131), u=(s, 0, -0.186), d=(-0.186 * s, 0, -1))
    slab("Gasket", mirror, 0, 0, -0.001, 0.195, 0.321, 0.148, 0.056, 0.035, 6)
    slab("Paint", mirror, 0, 0.008, -0.05, 0.203, 0.308, 0.113, 0.058, 0.046, 6)
    slab("Obsidian", mirror, 0, -0.002, 0.062, 0.196, 0.319, 0.042, 0.05, 0.014, 6)
    slab("Mirror", mirror, 0, 0.031, 0.083, 0.163, 0.213, 0.015, 0.036, 0.006, 5)
    slab("Mirror", mirror, 0, -0.109, 0.083, 0.155, 0.055, 0.013, 0.019, 0.005)
    if not car.far:
        bezel("Seal", mirror, 0, 0.033, 0.094, 0.176, 0.231, 0.041, 0.006, 0.007, 5)
        pipe("Gasket", mirror, [(x, -0.081) for x in (-0.082, 0.082)], 0.005, 6, 0.089)
    node("SignalSide", k, mirror(0, -0.014, -0.108), parent="Door_" + k)
    slab("Seal", mirror, 0, -0.018, -0.103, 0.178, 0.037, 0.021, 0.017, 0.004)
    slab("Indicator", mirror, 0, -0.017, -0.115, 0.166, 0.018, 0.013, 0.008, 0.005)
    if not car.far:
        slab("Indicator", mirror, 0.094, -0.018, -0.048, 0.017, 0.021, 0.123, 0.008, 0.004)
        slab("Lens", mirror, 0, -0.018, -0.118, 0.167, 0.022, 0.024, 0.01, 0.005)


def plate(f, y, z):
    slab("Gasket", f, 0, y, z, 0.383, 0.217, 0.051, 0.014, 0.006, nu=4)
    slab("Alloy", f, 0, y, z + 0.024, 0.357, 0.186, 0.011, 0.009, 0.003, nu=4)
    slab("Plate", f, 0, y, z + 0.032, 0.331, 0.167, 0.012, 0.006)
    if not car.far:
        for a in (-1, 1):
            disc("Satin", f, a * 0.104, y + 0.06, z + 0.041, 0.006, 0.006, 10, 0.001)


def projector(f, x, y, d, r):
    if car.far:
        spun("Chrome", f, x, y, [(r, d - 0.019), (r, d + 0.001), (0.74 * r, d + 0.003)], 12)
        disc("Projector", f, x, y, d, r * 0.78, 0.01, 12)
        disc("Headlamp", f, x, y, d + 0.006, r * 0.26, 0.006, 8)
        return
    for m, curve in [
        ("Satin", [(1, -0.024), (1, -0.008), (0.96, -0.002), (0.89, 0)]),
        (
            "Chrome",
            [(0.9, -0.006), (0.91, 0.001), (0.85, 0.006), (0.75, 0.008), (0.71, 0.004), (0.67, -0.012)],
        ),
        (
            "Projector",
            [(0.7, -0.011), (0.66, -0.009), (0.57, 0.001), (0.45, 0.008), (0.31, 0.014), (0.16, 0.017)],
        ),
    ]:
        spun(m, f, x, y, [(u * r, d + h) for u, h in curve], 36)
    disc("Headlamp", f, x, y, d + 0.016, r * 0.23, 0.007, 24, 0.002)
    for a in (0.73, 0.925):
        pipe(
            "Headlamp",
            f,
            [(x + r * a * cos(t), y + r * a * sin(t)) for t in seq(0.05, pi - 0.05, 16)],
            0.002,
            5,
            d + 0.005,
        )


def head(s, k):
    f = offset(face, sx=s)
    # Asymmetric outer corners wrap from the nose onto the short wing.
    shape = lambda u, v, d: f(u + 0.089 * (v - 0.827), v + 0.063 * (u - 0.634), d)
    node("Headlight", k, shape(0.631, 0.817, 0.051))
    for m, z, w, h, b in [
        ("Gasket", 0.019, 0.388, 0.26, 0.045),
        ("Chrome", 0.026, 0.376, 0.246, 0.027),
        ("Graphite", 0.039, 0.357, 0.225, 0.026),
    ]:
        slab(m, shape, 0.632, 0.832, z, w, h, b, 0.032, 0.008, nu=6)
    slab("Blackout", shape, 0.627, 0.837, 0.054, 0.332, 0.181, 0.029, 0.022, 0.009, nu=6)
    for u, r in ((0.548, 0.073), (0.695, 0.061)):
        projector(shape, u, 0.823, 0.089, r)
    slab("Day running", shape, 0.622, 0.925, 0.085, 0.313, 0.017, 0.022, 0.008, 0.005, nu=7)
    slab("Chrome", shape, 0.622, 0.743, 0.074, 0.315, 0.016, 0.017, 0.008, 0.004, nu=5)
    if not car.far:
        slab("Lens", shape, 0.632, 0.832, 0.084, 0.362, 0.224, 0.071, 0.031, 0.018, 5, nu=9)
    node("SignalFront", k, shape(0.784, 0.824, 0.062))
    slab("Indicator", shape, 0.789, 0.824, 0.084, 0.023, 0.14, 0.027, 0.009, 0.006)

    # A wrap-around polycarbonate turn lens with a ribbed return along the side.
    def corner(t, y, d=0):
        u = t * pi / 2
        x = fw(y) - 0.028 + (0.146 + d) * sin(u)
        z = leading(y) + (0.253 + d) * cos(u)
        return s * x, y + 0.032 * (1 - t), z

    us = seq(0, 1, steps(19, 6))
    for m, a, b, d in [
        ("Gasket", 0.714, 0.960, 0.004),
        ("Chrome", 0.725, 0.949, 0.011),
        ("Blackout", 0.74, 0.933, 0.015),
        ("Indicator", 0.784, 0.905, 0.019),
    ]:
        grid(m, corner, us, [a, b], d)
    for edge in (0.714, 0.96):
        grid(
            "Gasket",
            lambda u, d, t, edge=edge: corner(u, edge + t, d),
            us,
            [-0.035, 0.006],
            flip=edge < 0.8,
        )
    for edge in (0, 1):
        grid(
            "Seal",
            lambda d, y, t, edge=edge: corner(edge + t, y, d),
            [-0.03, 0.024],
            [0.714, 0.96],
            flip=edge < 1,
        )
    if not car.far:
        for edge in (0, 1):
            pipe("Gasket", corner, [(edge, 0.715), (edge, 0.96)], 0.006, 7, 0.022)
        for t in us[1:-1]:
            pipe("Prism", corner, [(t, 0.796), (t, 0.899)], 0.00165, 5, 0.022)
        for y in (0.754, 0.921):
            pipe("Alloy", corner, [(t, y) for t in us], 0.006, 7, 0.021)
        grid("Lens", corner, us, [0.727, 0.944], 0.026)
    part("Headlight_" + k)
    slab("Gasket", f, 0.694, 0.446, 0.008, 0.236, 0.172, 0.033, 0.052, 0.009)
    slab("Graphite", f, 0.694, 0.446, 0.021, 0.211, 0.144, 0.019, 0.044, 0.007)
    projector(f, 0.692, 0.442, 0.036, 0.054)
    if not car.far:
        slab("Lens", f, 0.692, 0.442, 0.059, 0.12, 0.119, 0.019, 0.054, 0.008)
        for y in (0.37, 0.529):
            slab("Chrome", f, 0.695, y, 0.024, 0.175, 0.011, 0.016, 0.005, 0.003)


def grille():
    part("Fascia")
    # Recessed multi-slat grille. The opening narrows at the lower chrome edge.
    f = lambda u, y, d: face(u * (1 + 0.29 * (y - 0.813)), y, d)
    for m, z, w, h, dp, r in [
        ("Gasket", 0.009, 0.908, 0.349, 0.031, 0.032),
        ("Chrome", 0.027, 0.89, 0.331, 0.03, 0.032),
        ("Intake", 0.043, 0.836, 0.284, 0.022, 0.023),
    ]:
        slab(m, f, 0, 0.805, z, w, h, dp, r, 0.008, nu=16, nv=4)
    if not car.far:
        for i in range(-16, 17):
            slab("Seal", f, i * 0.0243, 0.803, 0.059, 0.006, 0.257, 0.014)
    for i in range(4):
        y = 0.695 + i * 0.069
        slab("Graphite", f, 0, y, 0.064, 0.825, 0.036, 0.034, 0.01, 0.006, nu=14)
        slab("Chrome", f, 0, y + 0.01, 0.081, 0.824, 0.012, 0.019, 0.004, 0.003, nu=16)
    for s, k in SIDES:
        node(
            "BeaconGrille", k, f(s * 0.268, 0.805, 0.126), [(f(s * 0.268, 0.805, 0.178), (0, 0, 1), 0.414)]
        )
        repeater(f, s * 0.268, 0.805, 0.224, 0.105, 0.083)
    part("Fascia")
    # Lower radiator, bumper lip, unlettered plate and parking sensors.
    g = lambda x, y, d: face(x * (1 - 0.71 * (y - 0.421)), y, d)
    slab("Gasket", g, 0, 0.423, 0.011, 1.155, 0.232, 0.031, 0.049, 0.011, nu=12, nv=4)
    slab("Intake", g, 0, 0.423, 0.025, 1.114, 0.202, 0.019, 0.042, 0.007, nu=12, nv=4)
    for y in (0.352, 0.401, 0.45, 0.499):
        slab("Graphite", g, 0, y, 0.039, 1.075, 0.019, 0.021, 0.007, 0.003, nu=16)
    if not car.far:
        for x in seq(-0.483, 0.483, 12):
            slab("Seal", g, x, 0.423, 0.031, 0.016, 0.182, 0.031, 0.007)
        for x in (-0.758, -0.457, 0.457, 0.758):
            disc("Satin", face, x, 0.577, 0.004, 0.014, 0.011, 16, 0.003)
            disc("Paint", face, x, 0.577, 0.01, 0.01, 0.004, 16)
        pipe("Gasket", face, [(x, 0.612) for x in seq(-0.823, 0.823, 28)], 0.004, 7, 0.002)
        pipe("Satin", face, [(x, 0.301) for x in seq(-0.729, 0.729, 28)], 0.007, 8, 0.006)
    plate(axes((0, 0, 2.76)), 0.44, 0.059)
    for s, k in SIDES:
        head(s, k)
        mirrors(s, k)


def tail(s, k):
    # The same lens follows the quarter panel from the hatch to the body side.
    def wrap(u, y, d=0):
        a = min(pi / 2, max(0, (u - 0.109) / 0.256) * pi / 2)
        start = width(y) - 0.116
        x = start + min(0, u - 0.109) + (0.12 + d) * sin(a)
        z = trailing(y) - (0.196 + d) * cos(a) + max(0, u - 0.365)
        return s * x, y, z

    part("Fascia")
    n = steps(24, 7)

    # Cross sections include a convex lens crown and a lip with visible thickness.
    def sector(mat, a, b, d, lo=0.006, hi=0.388, r=0.021):
        radius = min((b - a) * 0.45, r)

        def profile(t, y, q=0):
            v = max(0, a + radius - y, y - b + radius)
            off = radius - sqrt(max(0, radius**2 - v * v))
            return wrap(mix(lo + off, hi - off, t), y, d + q + 0.003 * sin(pi * t))

        grid(
            mat, profile, seq(0, 1, n), [a, a + radius * 0.26, a + radius, b - radius, b - radius * 0.26, b]
        )

    sector("Gasket", 0.528, 1.217, 0.008, 0, 0.394, 0.034)
    sector("Garnet", 0.539, 1.206, 0.012, 0.008, 0.386, 0.029)
    us = seq(0.019, 0.376, n)
    for y in (0.538, 1.206):
        grid("Garnet", lambda u, d, t, y=y: wrap(u, y + t, d), us, [-0.042, 0.014], flip=y < 0.7)
    for u in (0.007, 0.389):
        grid("Seal", lambda d, y, t, u=u: wrap(u + t, y, d), [-0.046, 0.013], [0.554, 1.19], flip=u < 0.2)
    sector("Alloy", 0.726, 0.991, 0.016)
    sector("Prism", 0.737, 0.852, 0.022, 0.017, 0.377)
    if not car.far:
        for y in (0.751, 0.771, 0.791, 0.811, 0.832):
            pipe("Chrome", wrap, [(u, y) for u in us], 0.0035, 6, 0.029)
    node("SignalRear", k, wrap(0.086, 0.922, 0.03))
    sector("Indicator", 0.867, 0.982, 0.022, 0.016, 0.378)
    node("Brake", k, wrap(0.089, 1.101, 0.028))
    for a, b in [(0.552, 0.714), (1.002, 1.196)]:
        sector("Stop", a, b, 0.021, 0.017, 0.378, 0.027)
        if not car.far:
            for u in seq(0.038, 0.36, 10):
                for v in seq(a + 0.028, b - 0.028, 3):
                    slab("Brake strip", wrap, u, v, 0.028, 0.022, 0.016, 0.009, 0.004)
            for v in (a + 0.013, b - 0.013):
                pipe("Garnet", wrap, [(u, v) for u in us], 0.003, 5, 0.03)
            sector("Ruby lens", a, b, 0.036, 0.016, 0.377)
        else:
            grid("Brake strip", wrap, us, [a + 0.058, b - 0.058], 0.027)
    if not car.far:
        part("Fascia")
        for u in seq(0.029, 0.369, 22):
            pipe("Prism", wrap, [(u, 0.881), (u, 0.972)], 0.0017, 4, 0.027)
        sector("Lens", 0.738, 0.986, 0.034, 0.012, 0.382)


def aft():
    for s, k in SIDES:
        tail(s, k)
    part("Liftgate")
    plate(axes((0, 0.702, -2.688), d=(0, 0, -1)), 0, 0.02)
    node("Brake", "C", rear(0, 2.031, 0.038), parent="Liftgate")
    slab("Garnet", rear, 0, 2.022, 0.024, 0.481, 0.045, 0.036, 0.022, 0.009, nu=9)
    slab("Brake strip", rear, 0, 2.022, 0.045, 0.452, 0.023, 0.021, 0.011, 0.005, nu=8)
    part("Fascia")
    # Bumper step, inset retroreflectors and reversing sensors.
    slab("Gasket", top, 0, -2.733, 0.463, 1.377, 0.223, 0.062, 0.051, 0.021)
    slab("Graphite", top, 0, -2.751, 0.495, 1.311, 0.172, 0.017, 0.036, 0.007)
    slab("Alloy", front, 0, 0.45, -2.843, 1.261, 0.019, 0.011, 0.008, 0.004)
    for s, k in SIDES:
        slab("Seal", rear, s * 0.706, 0.376, 0.013, 0.215, 0.064, 0.022, 0.026, 0.007)
        slab("Reflector", rear, s * 0.706, 0.376, 0.028, 0.193, 0.047, 0.02, 0.019, 0.006)
        if not car.far:
            for x in (0.302, 0.538):
                disc("Graphite", rear, s * x, 0.385, 0.009, 0.015, 0.017, 16, 0.003)
                disc("Paint", rear, s * x, 0.385, 0.017, 0.012, 0.006, 14)
            for j in range(6):
                pipe(
                    "Prism",
                    rear,
                    [(s * (0.63 + 0.025 * j), 0.36), (s * (0.645 + 0.025 * j), 0.391)],
                    0.0015,
                    4,
                    0.039,
                )
    if not car.far:
        for i in range(-21, 22):
            slab("Seal", top, i * 0.029, -2.754, 0.504, 0.016, 0.123, 0.009, 0.006, 0.003, 2)
        # Small trailer-style work lights under the rear roof lip.
        for s, k in SIDES:
            slab("Gasket", rear, s * 0.191, 2.23, 0.014, 0.227, 0.115, 0.046, 0.028, 0.011)
            slab("Alloy", rear, s * 0.191, 2.23, 0.036, 0.206, 0.099, 0.028, 0.021, 0.008)
            slab("Prism", rear, s * 0.191, 2.23, 0.052, 0.177, 0.075, 0.025, 0.012, 0.009)
            for i in range(-2, 3):
                disc("Headlamp", rear, s * 0.191 + i * 0.031, 2.23, 0.065, 0.013, 0.011, 16, 0.002)


def lights():
    lightbar()
    grille()
    aft()
