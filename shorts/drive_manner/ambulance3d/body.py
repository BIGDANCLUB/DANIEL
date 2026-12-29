"""Continuous high-roof shell, cut-out windows, moving skins and running boards."""

import itertools
from math import cos, pi, sin, sqrt

from geometry import (
    bezel,
    box,
    car,
    disc,
    grid,
    interp,
    label,
    loft,
    mirrored,
    mix,
    offset,
    part,
    pipe,
    rr,
    seq,
    side,
    slab,
    steps,
    strips,
    top,
    tube,
)

AXLES = (-1.49, 1.68)
RADIUS = 0.345
TRACK = 0.803
ARCH = 0.407
BELT = (0.996, 1.126)
LOW = 0.258
SILL = 1.206
COWL = 1.27
HEADER = 2.045
SIDES = ((-1, "R"), (1, "L"))
B0, B1 = -0.714, 0.965
PIVOT = 2.237
TAIL = 0.725
BASE = [
    (0.258, 0.895),
    (0.275, 0.919),
    (0.31, 0.931),
    (0.36, 0.937),
    (0.392, 0.938),
    (0.414, 0.944),
    (0.456, 0.947),
    (0.55, 0.948),
    (0.81, 0.949),
    (0.91, 0.95),
    (0.996, 0.949),
    (1.126, 0.946),
    (1.171, 0.944),
    (1.192, 0.94),
    (1.206, 0.936),
    (1.27, 0.931),
    (1.64, 0.905),
    (1.93, 0.876),
    (2.045, 0.861),
    (2.068, 0.868),
    (2.09, 0.869),
    (2.123, 0.861),
    (2.28, 0.842),
    (2.36, 0.823),
    (2.412, 0.796),
    (2.449, 0.752),
    (2.467, 0.698),
    (2.476, 0.617),
    (2.482, 0.528),
]
NOSE = [
    (0.258, 2.648),
    (0.277, 2.73),
    (0.328, 2.763),
    (0.447, 2.772),
    (0.528, 2.77),
    (0.557, 2.758),
    (0.592, 2.741),
    (0.609, 2.729),
    (0.68, 2.716),
    (0.98, 2.664),
    (0.996, 2.66),
    (1.126, 2.624),
    (1.19, 2.598),
    (1.24, 2.565),
    (1.27, 2.538),
    (1.58, 2.33),
    (1.92, 2.077),
    (2.045, 1.975),
    (2.068, 1.973),
    (2.09, 1.964),
    (2.123, 1.976),
    (2.28, 1.928),
    (2.36, 1.85),
    (2.412, 1.79),
    (2.449, 1.688),
    (2.467, 1.58),
    (2.476, 1.50),
    (2.482, 1.41),
]
BACK = [
    (0.258, -2.63),
    (0.31, -2.714),
    (0.374, -2.728),
    (0.458, -2.728),
    (0.483, -2.71),
    (0.51, -2.684),
    (0.67, -2.69),
    (0.996, -2.686),
    (1.126, -2.683),
    (1.206, -2.68),
    (1.86, -2.625),
    (2.045, -2.599),
    (2.068, -2.607),
    (2.09, -2.615),
    (2.123, -2.616),
    (2.28, -2.611),
    (2.36, -2.594),
    (2.412, -2.568),
    (2.449, -2.52),
    (2.467, -2.452),
    (2.476, -2.38),
    (2.482, -2.3),
]


def width(y):
    return interp(BASE, y)


def zfront(y):
    return interp(NOSE, y)


def zback(y):
    return interp(BACK, y)


def leading(y):
    return zfront(y) - 0.255


def trailing(y):
    return zback(y) + 0.168


def fw(y):
    return width(y) - 0.115


def rw(y):
    return width(y) - 0.118


def face(x, y, d=0):
    return x, y, zfront(y) - 0.058 * (x / fw(y)) ** 2 + d


def rear(x, y, d=0):
    return x, y, zback(y) + 0.018 * (x / rw(y)) ** 2 - d


def flank(s):
    return lambda z, y, d=0: (s * (width(y) + d), y, z)


def cab_edge(y):
    return min(PIVOT, leading(y) - 0.056)


def fillet(s, head):
    # Quarter-elliptical returns have the same endpoints as the adjacent sheet metal.
    if head:
        return lambda t, y, d=0: (s * (fw(y) + (0.115 + d) * sin(t)), y, leading(y) + (0.197 + d) * cos(t))
    return lambda t, y, d=0: (s * (rw(y) + (0.118 + d) * sin(t)), y, trailing(y) - (0.15 + d) * cos(t))


def sections(lo, hi):
    levels = sorted({lo, hi, *[y for y, x in BASE + NOSE + BACK if lo < y < hi]})
    if car.far:
        keep = [
            0.31,
            0.447,
            0.51,
            0.592,
            0.81,
            *BELT,
            1.19,
            1.24,
            SILL,
            COWL,
            1.93,
            HEADER,
            2.09,
            2.28,
            2.412,
            2.467,
        ]
        levels = [y for y in levels if y in keep or y in (lo, hi)]
    return levels


def livery(f, us, ys, d=0):
    # Paint and reflective belt share their edges. No floating coplanar stripe planes.
    a = ys[0]
    for b in [v for v in BELT if a < v < ys[-1]] + [ys[-1]]:
        rows = [y for y in ys if a <= y <= b]
        grid("Stripe" if BELT[0] < (a + b) / 2 < BELT[1] else "Paint", f, us, rows, d)
        a = b


def returns():
    part("Coachwork")
    levels = sections(LOW, 2.482)
    for a, b in ((LOW, 0.51), (HEADER, 2.482)):
        grid("Paint", lambda t, y, d: rear(t * rw(y), y, d), seq(-1, 1, steps(24, 8)), sections(a, b))
    for s, k in SIDES:
        for head in (False, True):
            livery(fillet(s, head), seq(0, pi / 2, steps(8, 3)), levels)
        # Rear shoulders, adjacent to the hinged hatch.
        livery(
            lambda t, y, d, s=s: rear(s * mix(TAIL, rw(y), t), y, d),
            seq(0, 1, steps(3)),
            sections(0.51, HEADER),
        )
    head = lambda t, y, d: face(t * fw(y), y, d)
    livery(head, seq(-1, 1, steps(36, 12)), sections(LOW, COWL))
    grid("Paint", head, seq(-1, 1, steps(28, 8)), sections(HEADER, 2.482))
    for s, k in SIDES:
        upper = lambda t, y, d, s=s: flank(s)(mix(trailing(y), leading(y), t), y, d)
        grid("Paint", upper, seq(0, 1, steps(26, 6)), sections(HEADER, 2.482))
    # Fill the crown between the curved end returns with one lightly domed panel.
    w = width(2.482)

    def roof_edge(x, head):
        y = 2.482
        u = fw(y) if head else rw(y)
        if abs(x) <= u:
            return (face if head else rear)(x, y)[2]
        t = (abs(x) - u) / (w - u)
        c = sqrt(max(0, 1 - t * t))
        return leading(y) + 0.197 * c if head else trailing(y) - 0.15 * c

    def crown(x, t, d):
        return (
            x,
            2.482 + 0.018 * (1 - (x / w) ** 2) * sin(pi * t) + d,
            mix(roof_edge(x, False), roof_edge(x, True), t),
        )

    xs = seq(-fw(2.482), fw(2.482), steps(18, 6))
    for s, k in SIDES:
        xs.extend(s * (fw(2.482) + 0.115 * sin(a)) for a in seq(0, pi / 2, steps(8, 3))[1:])
    grid("Paint", crown, sorted(xs), seq(0, 1, steps(22, 4)))
    # Overlapping underside of bumpers and belly.
    box("Well", (0, 0.255, -0.012), (1.36, 0.152, 5.08), 0.048)
    for z, l in ((2.45, 0.55), (-2.376, 0.595)):
        box("Gasket", (0, 0.267, z), (1.76, 0.06, l), 0.027)
    if car.far:
        slab("Paint", top, 0, -1.62, 2.524, 0.854, 0.728, 0.083, 0.125)
        for x in (-0.48, -0.24, 0.24, 0.48):
            slab("Paint", top, x, -0.48, 2.488, 0.057, 3.22, 0.037, 0.027)
        return
    # Rolled rain gutters and roof stiffeners catch the light from above.
    for s, k in SIDES:
        f = flank(s)
        pipe("Seal", f, [(trailing(2.05), 2.05), (leading(2.05), 2.05)], 0.006, 7, 0.004)
        pipe("Paint", f, [(trailing(2.067), 2.067), (leading(2.067), 2.067)], 0.013, 9, 0.004)
        for x in (0.23, 0.39, 0.55):
            slab("Paint", top, s * x, -0.48, 2.483, 0.063, 3.38, 0.036, 0.031, 0.01)
    slab("Paint", top, 0, -0.56, 2.488, 0.085, 3.18, 0.036, 0.04, 0.01)
    # Low ventilation pod above the medical compartment.
    for mat, y, w, h, t, r in [
        ("Seal", 2.504, 0.84, 0.72, 0.02, 0.127),
        ("Paint", 2.521, 0.854, 0.729, 0.051, 0.131),
        ("Paint", 2.552, 0.79, 0.662, 0.051, 0.115),
    ]:
        slab(mat, top, 0, -1.62, y, w, h, t, r, 0.45 * t, 7)
    for s in (-1, 1):
        for i in range(7):
            slab("Graphite", side(s), -1.74 + 0.054 * i, 2.55, 0.396, 0.029, 0.018, 0.005, 0.006)
    # Low-profile radio antenna on a sealed foot.
    disc("Gasket", top, 0.456, 0.72, 2.506, 0.057, 0.044, 28, 0.007)
    tube("Seal", [(0.456, 2.52, 0.72), (0.456, 2.555, 0.68), (0.456, 2.598, 0.466)], 0.006, 9)
    tube("Gasket", [(0.456, 2.523, 0.72), (0.456, 2.551, 0.684)], 0.017, 10)


def opening(f, x, y, w, h, r, glass, trim=0.044, nu=12, nv=6):
    """Fill an entire rectangular wall with a radiused, inset window and a solid reveal."""
    n = steps(6, 2)
    nu, nv = steps(nu, 3), steps(nv, 2)

    def loop(i, radius):
        return rr(x, y, w - 2 * i, h - 2 * i, radius, n, nu, nv)

    outer = loop(0, 0.0002)
    rim = loop(trim, r)
    loft("Paint", f, [(outer, 0), (rim, 0)])
    if not car.far:
        loft(
            "Paint",
            f,
            [(rim, 0), (loop(trim + 0.008, r - 0.008), -0.006), (loop(trim + 0.01, r - 0.01), -0.043)],
        )
        loft("Liner", f, [(loop(trim + 0.01, r - 0.01), -0.043), (loop(trim + 0.02, r - 0.02), -0.066)])
        loft("Liner", f, [(loop(trim + 0.02, r - 0.02), -0.066), (outer, -0.066)])
    border = trim + 0.026
    inner = loop(border, r - 0.026)
    seals = (
        [(rim, 0.002), (inner, 0.007)]
        if car.far
        else [
            (rim, 0.001),
            (loop(trim + 0.006, r - 0.006), 0.009),
            (loop(trim + 0.013, r - 0.013), 0.011),
            (loop(trim + 0.019, r - 0.019), 0.005),
            (inner, 0.004),
        ]
    )
    loft("Gasket", f, seals)
    if not car.far:
        loft("Obsidian", f, [(inner, 0.004), (loop(border + 0.012, r - 0.038), 0.0025)])
        loft(
            "Gasket",
            f,
            [
                (loop(border + 0.012, r - 0.038), 0.0025),
                (loop(border + 0.013, r - 0.039), -0.016),
                (loop(border + 0.01, r - 0.036), -0.029),
                (loop(trim + 0.019, r - 0.019), -0.049),
            ],
        )
    # Structured fill instead of a nonplanar ngon. The top band of the privacy pane
    # is darker, like the sliding ventilation pane above a sandblasted screen.
    b = border + (0.009 if not car.far else -0.002)
    x0 = x - w / 2 + b
    x1 = x + w / 2 - b
    y0 = y - h / 2 + b
    y1 = y + h / 2 - b
    radius = r - b + trim

    def pane(t, v, d):
        a = max(0, y0 + radius - v, v - y1 + radius)
        q = radius - sqrt(max(0, radius**2 - a * a))
        return f(mix(x0 + q, x1 - q, t), v, d)

    split = y + h * 0.153
    values = sorted(
        {
            *seq(y0 + radius, y1 - radius, nv),
            *[y0 + radius * (1 - cos(t)) for t in seq(0, pi / 2, n)],
            *[y1 - radius * (1 - cos(t)) for t in seq(0, pi / 2, n)],
        }
    )
    values = sorted({round(v, 8) for v in values})
    if glass == "Frost":
        if not car.far:
            grid("FrostBack", pane, seq(0, 1, nu), values, -0.04, flip=True)
            for yp in (split - 0.016, split - 0.031, y0 + 0.035):
                pipe(
                    "Etching",
                    f,
                    [(mix(x0 + 0.016, x1 - 0.016, j / nu), yp) for j in range(nu + 1)],
                    0.00155,
                    4,
                    0.005,
                )
        grid("Frost", pane, seq(0, 1, nu), [v for v in values if v < split] + [split], 0.002)
        grid("Tint", pane, seq(0, 1, nu), [split] + [v for v in values if v > split], 0.002)
        if not car.far:
            pipe("Seal", f, [(mix(x0, x1, i / nu), split) for i in range(nu + 1)], 0.005, 6, 0.006)
    else:
        grid(glass, pane, seq(0, 1, nu), values, 0.002)


def windshield():
    part("Greenhouse")
    # Only the glazing is transparent, the cowl and the A pillars are separate metal.
    f = lambda x, y, d: face(x * fw(y) / 0.81, y, d)
    opening(f, 0, (HEADER + COWL) / 2, 1.62, HEADER - COWL, 0.087, "Windshield", 0.014, 26, 10)
    label(face, 0, 1.19, 0.009 if car.far else 0.004, 0.295, 0.112)
    if car.far:
        for x in (-0.64, 0.075):
            pipe("Gasket", f, [(x, 1.309), (x + 0.253, 1.366), (x + 0.64, 1.384)], 0.009, 5, 0.023)
        return
    for x in (-0.64, 0.075):
        a = x + 0.098
        start = (x, 1.308)
        end = (a + 0.226, 1.378)
        disc("Gasket", f, *start, 0.018, 0.021, 0.04, 16)
        pipe("Seal", f, [start, (x + 0.039, 1.342), end], 0.011, 8, 0.037)
        blade = [
            (u, 1.352 + 0.071 * (u - a) + 0.008 * cos((u - a) * 5)) for u in seq(a - 0.119, a + 0.53, 13)
        ]
        pipe("Gasket", f, blade, 0.011, 8, 0.021)
        pipe("Graphite", f, blade, 0.005, 6, 0.031)
        slab("Seal", f, *end, 0.036, 0.06, 0.019, 0.031, 0.006)
    for s, k in SIDES:
        pipe("Seal", face, [(s * fw(y) * 0.99, y) for y in seq(COWL, HEADER, 12)], 0.005, 7, 0.003)
        pipe("Paint", face, [(s * fw(y) * 0.964, y) for y in seq(COWL, HEADER, 12)], 0.014, 9, 0.003)
    pipe("Gasket", face, [(x, 1.256) for x in seq(-0.828, 0.828, 20)], 0.004, 6, 0.001)
    # Shallow press lines either side of the bonnet.
    for s, k in SIDES:
        pipe("Seal", face, [(s * (0.622 + 0.13 * (y - 0.97)), y) for y in sections(0.99, 1.256)], 0.003, 6)


def archline(z0, z1):
    """Bottom edge of the stamped panel. Wheel openings are real cutouts."""
    line = [(z0, LOW)]
    a = z0
    for axle in AXLES:
        if not z0 < axle < z1:
            continue
        left = axle - ARCH
        right = axle + ARCH
        line.extend((z, LOW) for z in seq(a, left, steps(4))[1:])
        line.extend((axle - ARCH * cos(t), RADIUS + ARCH * sin(t)) for t in seq(0, pi, steps(34, 12)))
        line.append((right, LOW))
        a = right
    line.extend((z, LOW) for z in seq(a, z1, steps(8, 2))[1:])
    return line


def bottom_skin(f, z0, z1):
    line = archline(z0, z1)
    groups = [[]]
    for z, y in line:
        if groups[-1] and abs(groups[-1][-1][0] - z) < 0.00001:
            groups.append([])
        groups[-1].append((z, y))
    for us in groups:
        if len(us) < 2:
            continue
        # Adjacent plates sample the same cross sections, including the spring
        # line of the wheel arch. This keeps the seam closed at either LOD.
        base = LOW if us[0][1] == LOW else RADIUS
        levels = sorted(
            {
                base,
                0.81,
                RADIUS,
                *[y for y, w in BASE if base < y < 0.81],
                *([0.447, 0.51, 0.592] if car.far else []),
            }
        )
        if car.far:
            levels = [y for y in levels if y in (base, 0.31, RADIUS, 0.447, 0.51, 0.592, 0.81)]
        for depth, mat in [(0, "Paint")] if car.far else [(0, "Paint"), (-0.035, "Liner")]:
            v = [f(z, mix(y, 0.81, (h - base) / (0.81 - base)), depth) for h in levels for z, y in us]
            car.add(mat, v, strips(len(us), len(levels)), mirrored(f, 0, 0.7, 0) ^ (depth < 0))
        if not car.far and us[0][1] == LOW:
            grid("Paint", lambda z, d, y: f(z, LOW - y, d), [a for a, b in us], [-0.052, 0])
    for axle in AXLES:
        if not z0 < axle < z1:
            continue
        arc = seq(0, pi, steps(34, 12))

        def radial(t, q, d, axle=axle):
            return f(axle - (ARCH + q) * cos(t), RADIUS + (ARCH + q) * sin(t), d)

        grid("Paint", lambda t, d, q: radial(t, -q, d), arc, [-0.036, 0.003])
        skin = car.active
        part("Coachwork")
        grid("Well", lambda t, d, q: radial(t, -q, d), arc, [-0.278, -0.037])
        grid("Seal", lambda t, q, d: radial(t, q, d), arc, [0.002, 0.024], -0.037)
        if not car.far:
            grid("Well", lambda t, d, q: radial(t, 0.024 + q, d), arc, [-0.271, -0.037])
        grid("Well", radial, arc, [-0.399, 0], -0.264)
        for a in (-1, 1):
            grid(
                "Well",
                lambda d, y, b, axle=axle, a=a: f(axle + a * (ARCH - b), y, d),
                [-0.27, -0.037],
                [LOW, RADIUS],
            )
        part(skin)
        if car.far:
            grid("Paint", lambda t, q, d: radial(t, q, d), arc, [0, 0.029], 0.008)
        if not car.far:
            for a in (-1, 1):
                grid(
                    "Paint",
                    lambda d, y, b, axle=axle, a=a: f(axle + a * (ARCH - b), y, d),
                    [-0.037, 0.001],
                    [LOW, RADIUS],
                )
            # Rolled lip and inner liner, surrounding the tire.
            vals = [(0, 0.003), (0.007, 0.011), (0.019, 0.012), (0.033, 0.004), (0.041, 0.0009)]
            for (q0, h0), (q1, h1) in itertools.pairwise(vals):
                grid(
                    "Paint",
                    lambda t, a, d, q0=q0, q1=q1, h0=h0, h1=h1: radial(
                        t, mix(q0, q1, a), mix(h0, h1, a) + d
                    ),
                    arc,
                    [0, 1],
                )
            pipe("Well", f, [(axle - ARCH * cos(t), RADIUS + ARCH * sin(t)) for t in arc], 0.006, 6, -0.021)
            part("Coachwork")
            slab("Well", f, axle - 0.404, 0.262, -0.094, 0.025, 0.208, 0.194, 0.01, 0.008)
            part(skin)
    grid("Paint", f, sorted({z for z, y in line}), sections(0.81, 0.996))
    grid("Stripe", f, seq(z0, z1, steps(10, 2)), list(BELT))
    grid("Paint", f, seq(z0, z1, steps(10, 2)), sections(BELT[1], SILL))


def car_side(s, k):
    f = flank(s)
    for index, (z0, z1) in enumerate(((-2.414, B0), (B0, B1), (B1, PIVOT))):
        if index == 0:
            part("Coachwork")
        if index == 1:
            part("Slide_" + k, (s * 0.93, 0.305, B0), travel=-1.43)
        if index == 2:
            part("Door_" + k, (s * 0.922, 0.31, PIVOT), degreesOpen=-s * 58)
        bottom_skin(f, z0, z1)

        def panel_frame(z, y, d=0, index=index, z0=z0, z1=z1):
            back = trailing(y) if index == 0 else z0
            head = cab_edge(y) if index == 2 else z1
            return f(mix(back, head, (z - z0) / (z1 - z0)), y, d)

        opening(
            panel_frame,
            (z0 + z1) / 2,
            (SILL + HEADER) / 2,
            z1 - z0,
            HEADER - SILL,
            0.083 if index != 2 else 0.073,
            "Window" if index == 2 else "Frost",
            0.041 if index == 2 else 0.053,
            16,
            9,
        )
        if car.far and index > 0:
            for b in [z0, z1] if index == 2 else [z0]:
                pipe("Seal", panel_frame, [(b, y) for y in sections(LOW, HEADER)], 0.006, 4, 0.006)
        if not car.far:
            # Close the inner sill and top rail, also visible from the opposite side.
            grid("Liner", f, seq(z0, z1, 8), sections(0.81, SILL), -0.035, flip=True)
            grid("Seal", lambda z, d, v: f(z, SILL + v, d), seq(z0, z1, 8), [-0.067, -0.034])
            grid("Paint", lambda z, d, v: panel_frame(z, HEADER + v, d), seq(z0, z1, 12), [-0.066, 0])
            for b in (z0, z1):
                # Door jambs and trim. A rolled edge extends inward at each joint.
                if index == 0 and b == z0:
                    continue
                jamb = lambda x, y, d, b=b: panel_frame(b + d, y, x)
                grid("Paint", jamb, [-0.035, 0], sections(LOW, SILL), flip=b == z0)
                grid("Paint", jamb, [-0.066, 0], sections(SILL, HEADER), flip=b == z0)
                if b == z0 or index == 2:
                    # The bumper has extra stations close to the sill. Sample the seal
                    # from the side profile here to avoid a kink tighter than its radius.
                    edge = [(b, y) for y, w in BASE if y < SILL] + [(b, y) for y in sections(SILL, HEADER)]
                    pipe("Gasket", panel_frame, edge, 0.0051, 7, 0.0022)
            pipe("Gasket", panel_frame, [(z0, 2.038), (z1, 2.038)], 0.005, 6, 0)
            if index:
                pipe("Seal", panel_frame, [(z0 + 0.039, 1.245), (z1 - 0.04, 1.245)], 0.009, 6, 0.006)
        if index == 0 and car.far:
            slab("Seal", f, -1.534, 1.169, 0.004, 1.595, 0.024, 0.013)
        if index == 1:
            # u points toward the reader's right, on both sides.
            label(offset(f, 0.025, sx=-s), 0, 0.751, 0.003, 0.686, 0.274)
        if index > 0:
            z = 1.118 if index == 2 else 0.796
            y = 1.053
            slab("Garnet", f, z, y, 0.002, 0.207, 0.073, 0.009, 0.036, 0.002)
            slab("Gasket", f, z, y, 0.011, 0.161, 0.05, 0.02, 0.021, 0.004)
            slab("Alloy", f, z, y + 0.011, 0.032, 0.186, 0.033, 0.041, 0.016, 0.011)
            if not car.far:
                slab("Chrome", f, z, y + 0.019, 0.051, 0.153, 0.009, 0.005, 0.004)
                disc("Graphite", f, z - 0.065, y + 0.011, 0.054, 0.009, 0.004, 14)
        elif not car.far:
            # Covered sliding-door runner, service access flap, sill reflector.
            slab("Seal", f, -1.534, 1.169, 0.004, 1.595, 0.032, 0.014, 0.012, 0.004)
            slab("Paint", f, -1.534, 1.181, 0.013, 1.592, 0.017, 0.017, 0.008, 0.006)
            if s < 0:
                bezel("Seal", f, -2.148, 0.771, 0.003, 0.245, 0.197, 0.036, 0.004)
                slab("Paint", f, -2.148, 0.771, 0.002, 0.235, 0.187, 0.031, 0.031, 0.006)
            slab("Reflector", f, -2.245, 0.483, 0.007, 0.155, 0.034, 0.013, 0.012, 0.004)
        if index != 2 and not car.far:
            z = mix(z0, z1, 0.61 if index else 0.5)
            slab("Seal", f, z, 1.86, 0.008, 0.027, 0.22, 0.013, 0.006)
            slab("Graphite", f, z + 0.039, 1.765, 0.021, 0.081, 0.022, 0.019, 0.009, 0.005)
    part("Coachwork")
    # End closure strips and the B pillar are fixed when doors open.
    for head in (False, True):
        fz = PIVOT if head else -2.414
        t = lambda u, y, d, head=head, fz=fz: f(
            mix(cab_edge(y) if head else fz, leading(y) if head else trailing(y), u), y, d
        )
        livery(t, seq(0, 1, steps(3)), sections(LOW, HEADER if head else SILL))
        if head or not car.far:
            grid("Liner", t, [0, 1], sections(LOW, HEADER if head else SILL), -0.031, flip=True)
            grid(
                "Liner", fillet(s, head), seq(0, pi / 2, steps(8, 3)), sections(LOW, 2.4), -0.026, flip=True
            )
    if not car.far:
        grid(
            "Liner",
            lambda t, y, d: rear(s * mix(TAIL + 0.002, rw(y) + 0.008, t), y, d),
            seq(0, 1, 4),
            sections(0.48, HEADER),
            -0.037,
            flip=True,
        )
        grid(
            "Seal",
            lambda a, y, d: rear(s * (TAIL + 0.001 - d), y, a),
            [-0.11, -0.001],
            sections(0.51, HEADER),
        )

        # Fixed hinge pillar closes the nose when the door swings away.
        # Taper from the full hinge block to the narrower window frame.
        def depth(y):
            return interp([(LOW, 0.149), (1.18, 0.149), (1.27, 0.063), (HEADER, 0.063)], y)

        ys = sections(LOW, HEADER)
        jamb = lambda a, y, d: f(cab_edge(y) - d, y, -a * depth(y))
        grid("Paint", jamb, [0, 1], ys)
        grid("Liner", jamb, [0, 1], ys, -0.049, flip=True)
        grid("Liner", lambda z, y, d: f(cab_edge(y) + z, y, -depth(y) - d), [0, 0.049], ys)
        pipe("Seal", f, [(cab_edge(y), y) for y in sections(0.31, HEADER)], 0.008, 7, -0.03)
        for h in (0.56, 1.054):
            slab("Alloy", f, PIVOT + 0.014, h, -0.05, 0.072, 0.066, 0.029, 0.012, 0.006)
        for t, h in ((B1, 0.55), (-1.34, 0.551)):
            slab("Seal", f, t, h, -0.055, 0.057, 0.032, 0.057, 0.009)
        # A flat entry step between the wheel arch and the door post.
        box("Seal", (s * 0.796, 0.406, 1.115), (0.221, 0.14, 0.296), 0.026)
        slab("Satin", top, s * 0.803, 1.114, 0.483, 0.19, 0.269, 0.017, 0.022, 0.007)
        for i in range(5):
            slab("Graphite", top, s * (0.739 + 0.032 * i), 1.112, 0.497, 0.01, 0.252, 0.008, 0.004)
    # Lowered step under the sliding door and a rubber sill.
    slab("Seal", f, 0.079, 0.25, -0.006, 1.89, 0.083, 0.111, 0.018, 0.012)
    slab("Alloy", f, 0.079, 0.258, 0.054, 1.85, 0.036, 0.018, 0.012, 0.007)
    if not car.far:
        for i in range(7):
            slab("Graphite", top, s * (0.846 + i * 0.018), 0.085, 0.292, 0.01, 1.777, 0.008, 0.003)
        for z in (B0, B1):
            slab("Paint", f, z, 1.333, -0.091, 0.067, 1.408, 0.067, 0.016, 0.012, nv=8)
            slab("Gasket", f, z, 1.141, -0.041, 0.068, 1.766, 0.027, 0.019, 0.009, nv=5)
        for z in (-0.794, 0.931):
            slab("Prism", f, z, 0.411, 0.007, 0.085, 0.023, 0.012, 0.008, 0.003)
        # Low horizontal press line on each of the long rear sections.
        for z0, z1 in ((-2.373, -1.887), (-1.093, B0 - 0.014), (B0 + 0.014, B1 - 0.014)):
            slab("Paint", f, (z0 + z1) / 2, 0.442, 0.002, z1 - z0, 0.058, 0.016, 0.027, 0.007)


def tailgate():
    part("Liftgate", (0, 2.03, -2.598), degreesOpen=86)
    # Door back-face normals point toward -Z. Lettering is reversed in local X
    # so it reads naturally looking toward the front of the vehicle.
    livery(rear, seq(-TAIL, TAIL, steps(26, 6)), sections(0.51, SILL))
    opening(rear, 0, (HEADER + SILL) / 2, 2 * TAIL, HEADER - SILL, 0.106, "Frost", 0.066, 22, 10)
    label(offset(rear, sx=-1), 0, 1.54, 0.008, 0.486, 0.185)
    if car.far:
        for s, k in SIDES:
            pipe("Gasket", rear, [(s * TAIL, 0.51), (s * TAIL, 1.18), (s * TAIL, 2.015)], 0.007, 4, 0.005)
        pipe("Gasket", rear, [(0.093, 1.284), (0.142, 1.338), (0.589, 1.398)], 0.014, 4, 0.036)
        return
    for s, k in SIDES:
        pipe("Gasket", rear, [(s * TAIL, y) for y in sections(0.51, HEADER)], 0.0053, 7, 0.004)
        grid("Paint", lambda a, y, d, s=s: rear(s * (TAIL + d), y, a), [-0.08, 0], sections(0.51, HEADER))
    # Complete the back of the hatch up to the inner face of the window reveal.
    grid("Liner", rear, seq(-TAIL, TAIL, 20), sections(0.51, SILL), -0.08, flip=True)
    grid("Liner", rear, seq(-TAIL, TAIL, 20), [HEADER - 0.052, HEADER], -0.08, flip=True)
    for s, k in SIDES:
        grid(
            "Liner", rear, [s * (TAIL - 0.046), s * TAIL], sections(SILL, HEADER - 0.052), -0.08, flip=True
        )
    grid("Liner", rear, seq(-TAIL + 0.046, TAIL - 0.046, 20), [SILL, SILL + 0.047], -0.08, flip=True)
    for y in (0.51, HEADER):
        pipe("Gasket", rear, [(x, y) for x in seq(-TAIL, TAIL, 20)], 0.006, 7, 0.004)
        grid("Paint", lambda x, a, d, y=y: rear(x, y + d, a), seq(-TAIL, TAIL, 20), [-0.08, 0], flip=y < 1)
    # Glass wiper, washer nozzle and high level camera.
    disc("Gasket", rear, 0.092, 1.285, 0.022, 0.028, 0.049, 24, 0.004)
    pipe("Seal", rear, [(0.093, 1.284), (0.142, 1.338), (0.311, 1.39)], 0.014, 8, 0.045)
    pipe("Gasket", rear, [(x, 1.356 + 0.082 * x) for x in seq(0.074, 0.604, 12)], 0.011, 8, 0.027)
    slab("Paint", rear, 0, 1.98, 0.021, 0.32, 0.055, 0.054, 0.022, 0.012)
    slab("Gasket", rear, 0, 1.967, 0.051, 0.082, 0.041, 0.031, 0.009, 0.006)
    disc("Screen", rear, 0, 1.966, 0.069, 0.014, 0.011, 24, 0.003)
    for s in (-1, 1):
        slab("Paint", rear, s * 0.49, 2.021, 0.023, 0.12, 0.044, 0.044, 0.013, 0.009)
    # Lift handle, inset for licence plate and downward-facing plate lamps.
    slab("Gasket", rear, 0, 0.923, 0.01, 0.38, 0.071, 0.032, 0.029, 0.008, nu=5)
    slab("Chrome", rear, 0, 0.944, 0.036, 0.446, 0.041, 0.068, 0.015, 0.012, nu=5)
    for x in (-0.132, 0.132):
        slab("Prism", rear, x, 0.925, 0.049, 0.068, 0.013, 0.026, 0.004)
    bezel("Satin", rear, 0, 0.708, 0.003, 0.531, 0.291, 0.039, 0.006)


def shell():
    returns()
    windshield()
    for s, k in SIDES:
        car_side(s, k)
    tailgate()
