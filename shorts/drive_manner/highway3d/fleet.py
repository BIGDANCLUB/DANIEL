"""Original traffic bodies and common running gear. +Z ahead, driver's side -X."""

from common import *

# Half length, half width, height, tyre radius, axles aft/fore, side glass Z endpoints
# at sill and cant rail. The wagon is a long roof, the compact a short overhang hatch.
bodies = {
    'sedan': (2.371, 0.906, 1.471, 0.334, -1.392, 1.431, -1.749, 1.074, -0.986, 0.304, 'a7b0bb'),
    'compact': (1.947, 0.846, 1.529, 0.302, -1.217, 1.242, -1.681, 1.069, -1.304, 0.37, 'b72631'),
    'wagon': (2.306, 0.901, 1.567, 0.334, -1.366, 1.412, -2.091, 1.099, -1.721, 0.352, '17385e'),
    'patrol': (2.426, 0.916, 1.493, 0.343, -1.425, 1.491, -1.798, 1.101, -1.034, 0.325, 'f7f8f5'),
}


def materials(color, low):
    mat('Paint', color, 0.249, 0.45, coat=0.88, cr=0.13, both=True)
    mat('Lacquer', '111317', 0.22, 0.49, coat=0.87, both=True)
    mat('Gasket', '17191c', 0.56, both=True)
    mat('Tyre', '1b1a1a', 0.72)
    mat('Tread grooves', '0b0c0d', 0.73)
    mat('Alloy', 'b9bec1', 0.26, 0.85, both=True)
    mat('Chrome', 'e5e9ee', 0.143, 0.95, both=True)
    mat('Barrel', '505154', 0.39, 0.78, both=True)
    mat('Intake', '090a0d', 0.42, both=True)
    mat('Projector', 'd5e6f4', 0.18, 0.67, coat=0.85)
    mat('Day running', 'e6faff', 0.22, 0.3, em='daeaff', glow=0.75, both=True)
    mat('Indicator', 'f38a1e', 0.28, 0.43, coat=0.65)
    mat('Stop', 'aa0613', 0.25, 0.33, em='930015', glow=0.59, coat=0.88, both=True)
    mat('Brake strip', 'ff1b16', 0.24, 0.16, em='ff0702', glow=1.35, both=True)
    mat('Plate', 'f4f3e7', 0.43, 0.13)
    mat('Window', '263645' if low else '537483', 0.123, 0.27, coat=0.54, alpha=1 if low else 0.34, both=True)
    mat('Tint', '16212a' if low else '243944', 0.155, 0.22, coat=0.47, alpha=1 if low else 0.65, both=True)
    mat('Leather', '303134', 0.65, both=True)
    mat('Gauge', '647f8b', 0.34, 0.45)


def wheel(x, z, R, W, style, low, truck=False):
    # Model along the outer axle normal, with centre of rotation on the axle.
    s = 1 if x > 0 else -1
    tag = 'Wheel_' + ('L' if s > 0 else 'R') + '_' + str(round(abs(z) * 1000)) + ('Front' if z > 0 else 'Rear')
    n = 16 if low else 48
    with node(tag, (x, R, z), rz(-pi * 0.5 * s)):
        if low:
            lathe(
                'Tyre',
                0,
                0,
                0,
                [(0.01, -W), (0.92 * R, -W), (R, -0.76 * W), (R, 0.76 * W), (0.92 * R, W), (0.62 * R, W)],
                n,
            )
            cyl('Alloy', 0, W * 0.937, 0, R * 0.66, W * 0.12, n)
            cyl('Barrel', 0, W, 0, R * 0.48, 0.004, n)
            cyl('Alloy', 0, W + 0.003, 0, R * 0.24, 0.008, 9)
            return
        rim = 0.59 if truck else 0.666
        sections = [(0.48, -0.88), (0.8, -1), (0.94, -0.975), (0.983, -0.89), (1, -0.70)]
        for i in (-0.46, -0.15, 0.15, 0.46):
            sections += [(1, i - 0.049), (0.982, i - 0.035), (0.982, i + 0.035), (1, i + 0.049)]
        sections += [
            (1, 0.71),
            (0.991, 0.84),
            (0.966, 0.943),
            (0.924, 0.993),
            (0.848, 1.015),
            (rim + 0.042, 0.981),
            (rim, 0.94),
            (rim - 0.073, 0.91),
        ]
        lathe('Tyre', 0, 0, 0, [(a * R, b * W) for a, b in sections], n)
        for a in (0.87, rim + 0.051):
            torus('Tyre', 0, (1.006 if a > 0.85 else 0.981) * W, 0, a * R, 0.00193, 40, 4)
        lathe(
            'Barrel',
            0,
            0,
            0,
            [
                (0, -W),
                (0.59 * R, -W),
                (R * rim, 0.91 * W),
                (R * (rim - 0.038), 0.94 * W),
                (R * (rim - 0.058), 0.86 * W),
                (R * (rim - 0.061), 0.3 * W),
                (0, 0.3 * W),
            ],
            32,
        )
        torus('Alloy', 0, W * 0.944, 0, R * (rim - 0.012), 0.0089, n, 6)
        cyl('Alloy', 0, W * 0.45, 0, 0.405 * R, 0.023, 32)
        spokes = [7, 8, 5][style % 3]
        for i in range(spokes):
            with pose(r=ry(i * tau / spokes)):
                if truck:
                    cyl('Alloy', 0, W * 0.69, 0.35 * R, 0.112 * R, W * 0.36, 8)
                else:
                    for k in ([1, -1] if style != 1 else [1]):
                        a = V([k * 0.011, W * 0.88, R * 0.101])
                        b = V([k * 0.042, W * 0.932, R * 0.618])
                        beam('Barrel', a - Y * 0.016, b - Y * 0.015, 0.037, 0.029)
                        beam('Alloy', a, b, 0.022 if style != 1 else 0.035, 0.022)
        cyl('Alloy', 0, W * 0.856, 0, R * (0.34 if truck else 0.226), W * 0.21, 24)
        cyl('Barrel', 0, W * 0.971, 0, R * 0.108, 0.011, 24)
        for i in range(8 if truck else 5):
            a = tau * i / (8 if truck else 5)
            cyl('Chrome', sin(a) * R * 0.158, W * 0.983, cos(a) * R * 0.158, 0.009, 0.015, 6)


def plate(y, z, low=False):
    box('Gasket', 0, y, z, 0.37, 0.186, 0.04, 0.012 if not low else 0)
    box('Plate', 0, y, z + 0.022, 0.334, 0.167, 0.009, 0.004 if not low else 0)
    if not low:
        for x in (-0.111, 0.111):
            tube('Alloy', [(x, y + 0.055, z + 0.026), (x, y + 0.055, z + 0.029)], 0.007, 8)


def cockpit(w, top, a, b, low):
    if low:
        return
    # Opaque inner liners sit behind the glazing. Steering and instruments on the right.
    box('Leather', 0, 0.41, -0.091, 2 * w - 0.22, 0.37, 2.73, 0.095)
    for s in (-1, 1):
        box('Gasket', s * (w - 0.145), 0.641, -0.141, 0.102, 0.55, 2.14, 0.039)
        for j, z in enumerate([0.01, max(-0.981, a + 0.371)]):
            x = s * w * 0.477
            with pose((x, 0.736, z - 0.17), rx(-0.197)):
                box('Leather', 0, 0, 0, 0.495, 0.65, 0.17, 0.073)
                box('Gasket', 0, 0.376, 0, 0.128, 0.157, 0.061)
                box('Leather', 0, 0.411, 0, 0.285, 0.225, 0.157, 0.065)
                for k in (-1, 1):
                    box('Leather', k * 0.199, 0.006, 0.064, 0.101, 0.535, 0.144, 0.047)
            box('Leather', x, 0.492, z + 0.11, 0.484, 0.177, 0.492, 0.075)
    box('Leather', 0, 0.769, b - 0.114, w * 1.77, 0.242, 0.448, 0.072)
    box('Gasket', 0, 0.681, b - 0.248, 0.404, 0.36, 0.211, 0.041)
    box('Gauge', 0, 0.806, b - 0.369, 0.249, 0.135, 0.04, 0.011)
    box('Leather', 0, 0.572, 0.189, 0.238, 0.36, 0.838, 0.067)
    x = -w * 0.447
    box('Gasket', x, 0.893, b - 0.241, 0.49, 0.14, 0.249, 0.06)
    box('Intake', x, 0.885, b - 0.37, 0.394, 0.113, 0.016, 0.007)
    for k in (-0.114, 0.114):
        pipe_arc('Alloy', x + k, 0.886, b - 0.381, 0.043, -0.56, 3.72, 0.003)
        beam('Stop', (x + k, 0.886, b - 0.382), (x + k - 0.029, 0.904, b - 0.382), 0.004)
    with pose((x, 0.814, b - 0.517), rx(1.276)):
        torus('Gasket', 0, 0, 0, 0.167, 0.017, 40, 9)
        cyl('Leather', 0, 0, 0, 0.072, 0.095, 24, b=0.019)
        for a1 in (0, pi, pi * 0.5):
            with pose(r=ry(a1)):
                beam('Gasket', (0.043, 0, 0), (0.165, 0, 0), 0.044, 0.04, 0.012)
    box('Gasket', 0, top - 0.136, b - 0.577, 0.24, 0.075, 0.048, 0.02)
    box('Barrel', 0, top - 0.135, b - 0.602, 0.218, 0.058, 0.008)
    box('Leather', 0, 0.838, a - 0.012, w * 1.61, 0.119, 0.41, 0.036)


def car(name, low=False):
    L, W, H, R, rear, front, a, b, A, B, color = bodies[name]
    police = name == 'patrol'
    style = {'compact': 1, 'wagon': 2}.get(name, 0)
    dark = 'Lacquer' if police else 'Paint'
    materials(color, low)

    def run(a, b, l, h):
        return np.linspace(a, b, l if low else h)

    def strip(m, p, rev=False):
        surface(m, p, rev=rev)

    def belt(z):
        t = max(0, (z - b) / (L - b))
        return 0.929 + (0.052 if style else 0) - 0.026 * z - 0.167 * t**1.68

    def width(z):
        # Roll the sheet metal around the corners instead of cutting a flat end.
        d = max(0, 0.199 - (L - abs(z)))
        return (
            W
            - 0.029 * (z / L) ** 2
            - 0.018 * (abs(z) / L) ** 8
            - 0.094 * (1 - sqrt(max(0, 1 - (d / 0.199) ** 2)))
        )

    def offset(z, t):
        return (0.114 if z > 0 else -0.094) * (abs(z) / L) ** 5 * (1 - t * t)

    def section(z, u):  # transverse coordinates along bonnet and boot
        return V([u * (width(z) - 0.079), belt(z) + 0.057 * (1 - u**2), z + offset(z, u)])

    def wall(z, y, d=0):
        t = (y - 0.166) / (belt(z) - 0.166)
        inset = np.interp(
            t,
            [0, 0.067, 0.25, 0.58, 0.826, 0.90, 0.956, 1],
            [0.051, 0.025, 0.018, 0.003, 0, 0.016, 0.032, 0.079],
        )
        return V([width(z) - inset + d, y, z])

    def under(z):
        k = min(abs(z - rear), abs(z - front))
        radius = R + 0.057
        return R + sqrt(max(0, radius**2 - k**2)) if k <= radius else 0.166

    # The outer door skin follows the top of the wheel cut-outs. Split at the two-tone line.
    points = (
        list(run(-L, L, 19, 49))
        + [a, b]
        + [s * (L - q) for s in [-1, 1] for q in (0.001, 0.004, 0.010, 0.022, 0.05, 0.083, 0.14, 0.19)]
    )
    for axle in (rear, front):
        for sign in (-1, 1):
            points.append(axle + sign * (R + 0.062))
        points.extend(axle + np.sin(run(-pi / 2, pi / 2, 11, 23)) * (R + 0.057 - 0.000001))
    zz = sorted(set(points))
    box('Intake', 0, 0.232, 0, 2 * W - 0.572, 0.142, 2 * L - 0.169, 0.0 if low else 0.064)
    with node('Coachwork'):
        for s in (-1, 1):
            mirror = V([s, 1, 1])
            for m, levels in [(dark, [0, 0.105, 0.50, 1]), ('Paint', [1, 1.28, 1.675, 1.79, 1.92, 2])]:

                def row(z, t):
                    y0 = under(z)
                    line = max(y0 + 0.0001, min(0.503, belt(z) - 0.012))
                    y = mix(y0, line, t) if t <= 1 else mix(line, belt(z), t - 1)
                    return wall(z, y) * mirror

                strip(m, [[row(z, t) for z in zz] for t in levels], s > 0)
            for axle in [rear, front]:
                angs = run(-0.34, pi + 0.34, 13, 33)
                p = [wall(axle + (R + 0.057) * cos(t), R + (R + 0.057) * sin(t), 0.001) * mirror for t in angs]
                strip('Intake', [p, [v - V([s * 0.3, 0, 0]) for v in p]])
                tube('Gasket' if style == 2 else dark, p, 0.014 if style == 2 else 0.009, 4 if low else 7)
                if not low:
                    tube('Paint', [v + Y * 0.023 - X * s * 0.004 for v in p[3:-3]], 0.0065, 5)
                with pose((s * (W - 0.31), R, axle), rz(-pi * 0.5 * s)):
                    cyl('Intake', 0, 0, 0, R + 0.056, 0.043, 20)
            beam(
                'Gasket',
                (s * (W - 0.046), 0.167, rear + R + 0.046),
                (s * (W - 0.046), 0.167, front - R - 0.047),
                0.068,
                0.057,
                0.0 if low else 0.013,
            )
            if not low:
                for za, zb in [(b - 0.109, front - R - 0.117), (-0.154, -0.146), (a + 0.447, rear + R + 0.129)]:
                    zt = np.linspace(0, 1, 24)
                    path = []
                    for u in zt:
                        z = mix(zb, za, u**2)
                        y = mix(0.19, belt(z), u)
                        if y > under(z) - 0.009:
                            path.append(wall(z, y, 0.002) * mirror)
                    tube('Gasket', path, 0.0043, 5)
                for x in [0.042, -0.924 if style != 1 else -0.806]:
                    y = belt(x) - 0.147
                    v = wall(x, y, 0.0) * mirror
                    ell('Gasket', *v, 0.009, 0.024, 0.085, 14, 6)
                    box(
                        'Chrome' if not police else 'Paint',
                        *(v + X * s * 0.015 + Y * 0.008),
                        0.032,
                        0.029,
                        0.191,
                        0.013
                    )
                tube(
                    'Chrome' if style == 2 else dark,
                    [
                        wall(z, 0.211, 0.004) * mirror
                        for z in np.linspace(rear + R + 0.063, front - R - 0.063, 12)
                    ],
                    0.009,
                    7,
                )
            base = [z for z in zz if a <= z <= b]
            tube('Chrome' if not police else 'Gasket', [section(z, s) for z in base], 0.014, 5 if low else 9)
        for start, end in [(-L, a), (b, L)]:
            strip('Paint', [[section(z, u) for u in run(-1, 1, 9, 25)] for z in zz if start <= z <= end], True)
        for s in (-1, 1):
            z = s * L
            split = (0.503 - 0.166) / (belt(z) - 0.166)
            for m, levels in [(dark, [0, 0.067, 0.25, split]), ('Paint', [split, 0.826, 0.90, 0.956, 1])]:

                def endPt(u, t):
                    q = wall(z, mix(0.166, belt(z), t))
                    p = section(z, u)
                    return [q[0] * u, q[1] + 0.057 * max(0, (t - split) / (1 - split)) ** 2 * (1 - u * u), p[2]]

                strip(m, [[endPt(u, t) for u in run(-1, 1, 11, 27)] for t in levels], s < 0)
    with node('Greenhouse'):
        # A common boundary for side glass, front/rear glass, curved roof and painted pillars.
        def edge(z0, z1, t):
            z = mix(z0, z1, t)
            return V([width(z) - 0.079 - 0.176 * t**1.59, mix(belt(z), H - 0.063, t), z])

        def cross(z0, z1, t, u, sign):
            x, y, z = edge(z0, z1, t)
            curve = 1 - u**2
            return V([x * u, y + curve * mix(0.057, 0.063, t), z + curve * mix(offset(z0, 0), 0.086 * sign, t)])

        for z0, z1, sign in [(a, A, -1), (b, B, 1)]:
            for matname, lo, hi in [
                ('Gasket', 0, 0.051),
                ('Window' if sign == 1 else 'Tint', 0.051, 0.936),
                ('Lacquer', 0.936, 1),
            ]:
                strip(
                    matname,
                    [[cross(z0, z1, t, u, sign) for u in run(-1, 1, 11, 23)] for t in run(lo, hi, 3, 7)],
                    sign < 0,
                )
            if not low:
                for s in (-1, 1):
                    tube('Gasket', [cross(z0, z1, t, 0.987 * s, sign) for t in run(0, 1, 5, 11)], 0.018, 7)
                for u in ([-0.9, 0.214 if police else 0.088] if sign == 1 else [-0.23]):
                    if sign == -1 and not style:
                        continue
                    q = cross(z0, z1, 0.045, u + 0.13, sign) + Z * sign * 0.008
                    v = cross(z0, z1, 0.123, u + 0.6, sign) + Z * sign * 0.013
                    tube('Gasket', [q, v], 0.011, 7)
                    tube(
                        'Gasket',
                        [
                            cross(z0, z1, 0.115, w, sign) + Z * sign * 0.017
                            for w in np.linspace(u + 0.09, u + 0.779, 13)
                        ],
                        0.009,
                        6,
                    )
        roof = V(
            [
                [cross(mix(a, b, t), mix(A, B, t), 1, u, 2 * t - 1) for u in run(-1, 1, 12, 27)]
                for t in run(0, 1, 5, 14)
            ]
        )
        strip('Paint', roof, True)
        if not low:
            strip('Leather', roof - Y * 0.023)
            for end in [-1, 0]:
                strip('Gasket', [roof[end], roof[end] - Y * 0.024])
            # High mounted stop lamp and a pair of character lines along the bonnet.
            with pose((0, H - 0.088, A - 0.051)):
                box('Stop', 0, 0, 0, 0.355, 0.043, 0.082, 0.011)
                box('Brake strip', 0, 0.004, -0.041, 0.293, 0.016, 0.004)
            for sign in (-1, 1):
                tube(
                    'Gasket',
                    [section(z, sign * 0.908) + Y * 0.001 for z in np.linspace(b, L - 0.14, 22)],
                    0.0034,
                    5,
                )
                tube(
                    'Paint',
                    [section(mix(b, L - 0.146, t), sign * mix(0.731, 0.677, t)) for t in np.linspace(0, 1, 18)],
                    0.0038,
                    6,
                )
        for s in (-1, 1):

            def side(z0, z1, t):
                return edge(z0, z1, t) * [s, 1, 1]

            for kind, c0, c1, d0, d1 in [
                ('Paint', a, A, a + 0.298, A + 0.208),
                ('Tint', a + 0.298, A + 0.208, -0.214, -0.237),
                ('Lacquer', -0.214, -0.237, -0.096, -0.112),
                ('Window', -0.096, -0.112, b - 0.105, B - 0.064),
                ('Paint', b - 0.105, B - 0.064, b, B),
            ]:
                strip(
                    kind,
                    [
                        [side(mix(c0, d0, q), mix(c1, d1, q), t) for q in run(0, 1, 4, 11)]
                        for t in run(0, 1, 5, 12)
                    ],
                    s > 0,
                )
                if not low:
                    tube('Gasket', [side(c0, c1, t) for t in run(0, 1, 5, 13)], 0.012, 6)
            tube('Paint', [side(z, z, 1) for z in run(A, B, 6, 18)], 0.025, 7)
            if style and not low:
                tube(
                    'Lacquer',
                    [side(mix(a, -0.214, 0.46), mix(A, -0.237, 0.4), t) for t in run(0, 1, 5, 13)],
                    0.024,
                    7,
                )
            if style == 2:
                tube(
                    'Alloy',
                    [
                        V([s * 0.489, H - 0.023 + (0.079 if abs(t - 0.5) < 0.47 else -0.01), mix(A, B, t)])
                        for t in [0, 0.049, 0.11, 0.88, 0.95, 1]
                    ],
                    0.022,
                    7,
                )
            beam(
                'Gasket',
                (s * (W - 0.09), belt(b) + 0.052, b - 0.27),
                (s * (W + 0.057), belt(b) + 0.113, b - 0.363),
                0.058,
                0.045,
            )
            with pose((s * (W + 0.074), belt(b) + 0.127, b - 0.38), ry(-s * 0.224)):
                ell('Paint', 0, 0.0, 0, 0.124, 0.068, 0.091, 8 if low else 20, 4 if low else 9)
                ell('Gasket', 0, -0.003, -0.05, 0.116, 0.062, 0.058, 10, 5)
                if not low:
                    ell('Chrome', 0, -0.001, -0.081, 0.102, 0.051, 0.031)
                    box('Day running', s * 0.039, -0.016, 0.072, 0.126, 0.01, 0.013, 0.003)
        if style and not low:
            # The hatch spoiler follows the curvature of the roof.
            lip = roof[0].copy()
            wing = lip - Z * (0.148 if style == 1 else 0.10) - Y * 0.017
            surface('Paint', [wing, lip], rev=True)
            surface('Lacquer', [wing - Y * 0.028, lip - Y * 0.028])
            surface('Paint', [wing - Y * 0.028, wing], rev=True)
            for k in [0, -1]:
                surface('Paint', [[wing[k], lip[k]], [wing[k] - Y * 0.028, lip[k] - Y * 0.028]])
        if not low:
            with pose((0, H + 0.028, A + 0.18), rx(-0.37)):
                ell('Paint', 0, 0, 0, 0.035, 0.053, 0.098)
    cockpit(W, H, a, b, low)
    for axle in [rear, front]:
        for s in [-1, 1]:
            wheel(s * (W - 0.136), axle, R, 0.104, style, low)
    fascia(L, W, belt, section, style, low, dark)
    if police:
        patrol(H, W, b, wall)
    save(
        name + ('_far' if low else ''),
        0 if low else 28,
        dict(size=[2 * W, H, 2 * L + 0.208], radius=R, axles=[rear, front]),
    )


def fascia(L, W, belt, section, style, low, dark):
    with node('Fascia'):
        for sign in (-1, 1):
            rear = sign < 0
            z = sign * L
            with pose((0, 0, z), ry(pi if rear else 0)):

                def face(x, y, d=0):
                    return V([x, y, abs(section(z, x / (W - 0.182))[2]) - L + d])

                # Each grille is a stack of arched rows following the sheet metal.
                samples = 9 if low else 23
                if not rear:
                    vents = [
                        [(0.529, 0.426, 0.173, 0.97, 1.0), (0.309, 0.541, 0.137, 1.0, 0.88)],
                        [(0.565, 0.307, 0.090, 0.92, 1.0), (0.32, 0.481, 0.195, 1.0, 0.81)],
                        [(0.492, 0.415, 0.231, 0.882, 1.0), (0.286, 0.448, 0.087, 1.0, 0.91)],
                    ][style]
                    for y, width, height, bottom, top in vents:
                        upper = y > 0.4

                        def slat(f, d):
                            w = width * mix(bottom, top, f)
                            if style == 2 and upper:
                                w += width * 0.06 * sin(pi * f)
                            return [
                                face(u * w, y + (f - 0.5) * height + (0.017 * u * u if style else 0), d)
                                for u in np.linspace(-1, 1, samples)
                            ]

                        rows = [slat(f, 0.015) for f in (0, 0.5, 1)]
                        surface('Intake', rows)
                        border = 'Chrome' if (upper and style != 1) or (not upper and style == 1) else 'Lacquer'
                        for f in [0, 1]:
                            tube(border, slat(f, 0.026), 0.011, 5)
                        for k in [0, -1]:
                            tube(border, [slat(f, 0.026)[k] for f in (0, 0.5, 1)], 0.012, 5)
                        if not low:
                            count = 2 if upper and style else 5
                            for j in range(count):
                                silver = upper and (style == 2 or (style == 0 and j == count - 1))
                                tube(
                                    'Chrome' if silver else 'Barrel',
                                    slat((j + 0.5) / count, 0.024),
                                    0.011 if silver else 0.005,
                                    6,
                                )
                            if style == 2 and upper:
                                for x in np.linspace(-0.35, 0.35, 19):
                                    beam('Barrel', face(x, 0.39, 0.019), face(x, 0.61, 0.019), 0.005)
                else:
                    # A stepped boot lip, hatch shut lines, the rear apron and two inset reflectors.
                    hw = W - 0.207

                    def arc(y, d=0.024, w=hw, c=0.009):
                        return [face(x, y + c * (x / w) ** 2, d) for x in np.linspace(-w, w, samples)]

                    def apron(y, d):
                        row = arc(y, d, hw + 0.023)
                        for s in [-1, 1]:
                            corner = [
                                V(
                                    [
                                        s * (hw + 0.023 + 0.158 * sin(t * 1.44) - 0.054 * t**6),
                                        y + 0.009,
                                        mix(row[0][2], -0.292, t**1.79),
                                    ]
                                )
                                for t in np.linspace(0.18, 1, 4 if low else 7)
                            ]
                            row = corner[::-1] + row if s < 0 else row + corner
                        return row

                    surface(
                        dark,
                        [
                            apron(y, d)
                            for y, d in [
                                (0.17, 0.003),
                                (0.24, 0.034),
                                (0.372, 0.037),
                                (0.405, 0.032),
                                (0.428, 0.009),
                            ]
                        ],
                    )
                    surface('Lacquer', [arc(0.17, 0.024, hw - 0.04), arc(0.234, 0.046, hw - 0.04)])
                    tube('Alloy', arc(0.238, 0.045, hw - 0.05), 0.007, 5)
                    tube('Gasket', arc(0.436, 0.012, hw - 0.098), 0.005, 5)
                    if style == 2:
                        surface('Stop', [arc(0.755, 0.022, 0.51), arc(0.821, 0.022, 0.51)])
                        tube('Brake strip', arc(0.798, 0.026, 0.49), 0.006, 6)
                    else:
                        tube('Chrome' if style == 0 else 'Lacquer', arc(0.679, 0.023, 0.55), 0.012, 6)
                    if not low:
                        top = belt(z) - 0.026
                        surface(
                            'Paint',
                            [
                                arc(y, d, hw - 0.064, -0.012)
                                for y, d in [
                                    (top - 0.054, 0.003),
                                    (top, 0.022),
                                    (top + 0.012, 0.019),
                                    (top + 0.015, 0.006),
                                ]
                            ],
                        )
                        for s in [-1, 1]:
                            trace = [
                                face(s * x, y, 0.012)
                                for x, y in [
                                    (hw - 0.104, 0.436),
                                    (hw - 0.081, 0.47),
                                    (hw - 0.062, 0.706),
                                    (hw - 0.067, top - 0.033),
                                ]
                            ]
                            tube('Gasket', trace, 0.0042, 5)
                            box('Gasket', s * 0.101, 0.634, 0.102, 0.069, 0.024, 0.014, 0.006)
                            box('Day running', s * 0.101, 0.628, 0.111, 0.052, 0.009, 0.004)
                for s in (-1, 1):
                    start = ([0.36, 0.434, 0.344] if rear else [0.431, 0.347, 0.436])[style]

                    def lamp(t, h, d=0.027):
                        x = mix(start, W - 0.14, t)
                        if rear:
                            y = 0.783 + h * [0.152, 0.182, 0.109][style] + [0.064, 0.077, 0.042][style] * t**2
                        elif style == 1:
                            y = 0.57 + h * (0.142 + 0.048 * sin(pi * t)) + 0.081 * t**2
                        else:
                            y = 0.566 + h * (0.108 if not style else 0.12) + 0.071 * t**2
                        return face(x * s, y, d)

                    def light(m, bot, top, d):
                        surface(
                            m,
                            [[lamp(u, t, d) for u in np.linspace(0, 1, 6 if low else 15)] for t in [bot, top]],
                            rev=s < 0,
                        )

                    light('Stop' if rear else 'Intake', -0.5, 0.56, 0.019)
                    if rear:
                        light('Brake strip', 0.22, 0.419, 0.023)
                        light('Day running', -0.332, -0.17, 0.024)
                        beam(
                            'Stop',
                            face(s * (W - 0.419), 0.306, 0.044),
                            face(s * (W - 0.24), 0.325, 0.044),
                            0.031,
                            0.013,
                        )
                        if not low:
                            light('Brake strip', -0.013, 0.084, 0.022)
                            for j in range(12):
                                beam(
                                    'Stop',
                                    lamp(0.06 + j * 0.076, 0.45),
                                    lamp(0.06 + j * 0.076, -0.39),
                                    0.005,
                                    0.006,
                                )
                    else:
                        light('Day running', 0.379, 0.529, 0.034)
                        light('Alloy', -0.445, -0.339, 0.03)
                        if style == 2:
                            for u in [0.141, 0.319, 0.497, 0.675, 0.853]:
                                beam(
                                    'Projector',
                                    lamp(u, -0.202, 0.027),
                                    lamp(u, 0.191, 0.027),
                                    0.043,
                                    0.025,
                                    0.0 if low else 0.005,
                                )
                        else:
                            for u, r in (
                                [(0.262, 0.041), (0.63, 0.059)]
                                if style == 1
                                else [(0.19, 0.032), (0.474, 0.032), (0.748, 0.032)]
                            ):
                                p = lamp(u, 0, 0.032)
                                with pose(p, ry(s * 0.197) @ rx(pi / 2)):
                                    if not low:
                                        torus('Chrome', 0, 0, 0, r + 0.002, 0.005, 16, 5)
                                    ell('Projector', 0, 0, 0, r, 0.016, r, 7 if low else 14, 4 if low else 6)
                        beam('Indicator', lamp(0.935, -0.27), lamp(0.935, 0.37), 0.017, 0.031)
                        if not low:
                            # Inset fog lamp and a body-colour surround in the lower air dam.
                            p = face(s * (W - 0.267), 0.321, 0.013)
                            with pose(p, ry(s * 0.24)):
                                box('Gasket', 0, 0, 0, 0.154, 0.102, 0.034, 0.016)
                                if style == 1:
                                    ell('Projector', 0, 0, 0.019, 0.038, 0.017, 0.017)
                                    with pose((0, 0, 0.02), rx(pi / 2)):
                                        torus('Alloy', 0, 0, 0, 0.036, 0.006, 16, 5)
                                else:
                                    for h in [-0.016, 0.015]:
                                        box('Projector', 0, h, 0.018, 0.121, 0.017, 0.009, 0.003)
                            for h in [0.426, 0.249]:
                                path = [
                                    face(s * (W - 0.175 - 0.19 * t), h - 0.024 * t, 0.014)
                                    for t in np.linspace(0, 1, 8)
                                ]
                                tube(dark, path, 0.011, 6)

                    # Wrap the lamp around the flanks. Backs and bezels share the same edge.
                    def wrap(t, h):
                        v = lamp(1, h, 0.022)
                        span = 0.336 if rear else 0.282
                        return [
                            s * (W - 0.14 + 0.136 * sin(t * pi * 0.52) ** 0.78),
                            v[1] + 0.021 * t - h * 0.069 * t,
                            mix(v[2], -span, t**1.64),
                        ]

                    def ret(m, lo, hi, d):
                        surface(
                            m,
                            [
                                [V(wrap(t, h)) + X * s * d for t in np.linspace(0, 1, 6 if low else 14)]
                                for h in [lo, hi]
                            ],
                            rev=s < 0,
                        )

                    ret('Stop' if rear else 'Intake', -0.49, 0.557, 0)
                    ret(
                        'Brake strip' if rear else 'Day running',
                        0.234 if rear else 0.383,
                        0.418 if rear else 0.53,
                        0.0031,
                    )
                    if not low:
                        for h in [-0.475, 0.548]:
                            tube('Barrel', [wrap(t, h) for t in np.linspace(0, 1, 14)], 0.005, 6)
                if not rear:
                    tube(
                        'Lacquer',
                        [face(x, 0.191, 0.004) for x in np.linspace(-W + 0.199, W - 0.199, 14)],
                        0.032,
                        6,
                    )
                plate(0.538 if rear else 0.398, 0.110 if rear else 0.125, low)


def patrol(H, W, b, wall):
    mask = Image.new('RGBA', (960, 380), (10, 16, 23, 0))
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 307, index=0)
    ImageDraw.Draw(mask).text((480, 177), '警察', (10, 16, 23, 255), font=font, anchor='mm')
    pic('Door kanji', mask, png=True)
    # Use the same paint stack on the decal and sheet metal.
    mat('Marking', diff='Door kanji', cut=0.5, rough=0.249, metal=0.45, coat=0.88, cr=0.13)
    mat('Ruby lens', 'e30510', 0.161, 0.14, coat=0.93, alpha=0.52, both=True, em='ae0005', glow=0.41)
    mat('Lamp core', 'ff2526', 0.29, 0.34, em='f50103', glow=0.86)
    mat('Flare', 'ff6769', 0.25, 0.17, em='ff0809', glow=3.4)
    mat('Camera optic', '152636', 0.084, 0.58, coat=0.92)
    mat('Record', 'ff2304', 0.38, em='ff1902', glow=1.4)
    with node('Livery'):
        for s in (-1, 1):
            u, v = np.meshgrid(np.linspace(0, 1, 17), np.linspace(1, 0, 9))
            pts = V(
                [
                    [wall(0.435 - s * (a - 0.5) * 0.642, 0.819 - d * 0.274, 0.0025) * [s, 1, 1] for a in ts]
                    for d, ts in zip(v[:, 0], u)
                ]
            )
            surface('Marking', pts, np.stack([u, v], 2))
    with node('Lightbar', (0, H, 0.015)):
        for s in (-1, 1):
            box('Gasket', s * 0.418, 0.002, 0, 0.143, 0.1, 0.279, 0.032)
            beam('Alloy', (s * 0.39, 0.023, 0), (s * 0.319, 0.091, 0), 0.083, 0.156, 0.012)
            with pose((s * 0.28, 0.129, -0.027), ry(s * 0.218)):
                box('Lacquer', 0, -0.043, 0, 0.622, 0.062, 0.278, 0.026)
                box('Alloy', 0, -0.012, 0, 0.608, 0.011, 0.268, 0.005)
                box('Ruby lens', 0, 0.055, 0, 0.621, 0.143, 0.262, 0.059)
                for x in np.linspace(-0.269, 0.269, 22):
                    for z in (-0.128, 0.128):
                        box('Lamp core', x, 0.05, z, 0.002, 0.084, 0.002)
                for x in (-0.14, 0.14):
                    cyl('Lamp core', x, 0.045, 0, 0.096, 0.087, 32, b=0.01)
                    torus('Chrome', x, 0.095, 0, 0.081, 0.003, 24, 5)
                    with node('Rotor' + ('L' if s > 0 else 'R') + ('A' if x > 0 else 'B'), (x, 0.05, 0)):
                        for j in range(2):
                            with pose(r=ry(j * pi)):
                                box('Flare', 0, 0, 0.099, 0.128, 0.094, 0.038, 0.014)
                                for t in (-0.032, 0, 0.032):
                                    box('Projector', t, 0, 0.119, 0.011, 0.059, 0.004)
        box('Gasket', 0, 0.137, 0.026, 0.19, 0.127, 0.28, 0.028)
        box('Alloy', 0, 0.206, 0.026, 0.186, 0.019, 0.251, 0.009)
    # Shroud the opening up to the base of the windscreen.
    box('Leather', 0, 0.858, b - 0.053, 1.481, 0.109, 0.238, 0.043)
    box('Gasket', 0, 0.888, b + 0.031, 1.416, 0.103, 0.222, 0.036)
    with node('DashCam', (0.115, 0.917, b - 0.319)):
        box('Gasket', 0, 0.009, 0, 0.134, 0.026, 0.116, 0.011)
        beam('Barrel', (0, 0, 0), (0, 0.122, 0.017), 0.035, 0.054, 0.005)
        box('Gasket', 0, 0.078, 0.007, 0.053, 0.038, 0.062, 0.009)
        with pose((0, 0.053, 0)):
            box('Lacquer', 0, 0.089, 0.021, 0.163, 0.087, 0.062, 0.014)
            box('Gauge', 0, 0.089, -0.011, 0.112, 0.06, 0.004, 0.001)
            with node('Monitor', (0, 0.089, -0.0133), ry(pi)):
                mat('Video', diff=pic('Screen', Image.new('RGB', (16, 9), '#263a48')), unlit=True)
                panel('Video', 0, 0, 0, 0.107, 0.0598)
            with pose((-0.031, 0.091, 0.049), rx(pi / 2)):
                for m, y, w, r in [
                    ('Gasket', 0.012, 0.029, 0.041),
                    ('Alloy', 0.026, 0.004, 0.04),
                    ('Gasket', 0.033, 0.011, 0.038),
                    ('Camera optic', 0.039, 0.004, 0.031),
                ]:
                    cyl(m, 0, y, 0, r, w, 36, b=0.0012)
                ell('Camera optic', 0, 0.04, 0, 0.019, 0.008, 0.019, 20, 8)
                cyl('Record', 0.087, 0.008, 0, 0.0037, 0.005, 12)
            tube(
                'Gasket',
                [
                    (0.068, 0.07, 0.02),
                    (0.106, 0.055, 0.017),
                    (0.118, 0.022, 0.022),
                    (0.146, 0.007, 0.049),
                    (0.189, -0.015, 0.049),
                    (0.207, -0.042, 0.047),
                    (0.214, -0.088, 0.048),
                ],
                0.003,
                8,
            )
            cyl('Gasket', 0.214, -0.079, 0.048, 0.012, 0.008, 12)


def truck(big, low):
    # Same cab construction at two different scales. Freight lengths, axles, tanks
    # and overhangs are set independently in world units.
    name = 'lorry' if big else 'delivery'
    k = 1 if big else 0.801
    length = 11.26 if big else 5.74
    fore = length * 0.5
    W = 1.216 * k
    R = 0.493 * k
    axles = [fore - 1.32 * k, -fore + 2.252 * k]
    if big:
        axles.append(-fore + 3.667)
    materials('e6e6e2' if big else '217383', low)
    mat('Box', 'd9dbdb', 0.46, 0.37)
    mat('Coaming', '747b82', 0.31, 0.61)
    mat('Vinyl', 'e9b727', 0.43)
    mat('Reflective', 'd52f16', 0.35)
    with node('Chassis'):
        for axle in axles:
            for s in (-1, 1):
                wheel(s * (W - 0.181 * k), axle, R, 0.149 * k, 0, low, True)
                with pose((s * (W - 0.19 * k), R, axle), ry(-s * pi * 0.5), scale=k):
                    if not low:
                        box('Gasket', -0.608, 0.008, 0, 0.053, 0.472, 0.378, 0.018)
                    arc = V(
                        [
                            [(0.609 * cos(t), 0.609 * sin(t), z) for t in np.linspace(0, pi, 18)]
                            for z in [-0.191, 0.46]
                        ]
                    )
                    surface('Gasket', arc)
                    tube('Barrel', arc[0], 0.036, 5)
            tube('Intake', [(-W + 0.24, R, axle), (W - 0.24, R, axle)], 0.127, 10)
        box('Intake', 0, 0.684 * k, 0, W * 1.31, 0.512 * k, length - 0.35)
        for s in (-1, 1):
            z0, z1 = max(a for a in axles if a < 0) + 0.724 * k, axles[0] - 0.755 * k
            box(
                'Coaming',
                s * 0.767 * k,
                0.701 * k,
                (z1 + z0) / 2,
                0.65 * k,
                0.624 * k,
                0.9 * (z1 - z0),
                0.0 if low else 0.092,
            )
            for y in [0.41, 0.63, 0.85]:
                box('Alloy', s * (W - 0.074), y * k, (z1 + z0) / 2, 0.05, 0.069 * k, z1 - z0)
            if not low:
                for z in np.linspace(z0 + 0.12, z1 - 0.12, 5):
                    box('Barrel', s * (W - 0.12), 0.65 * k, z, 0.05, 0.58 * k, 0.059)
    with node('Cab', (0, 0, fore), scale=k):
        # Cab front is at local Z=0, with the engine beneath the seat.
        box('Paint', 0, 1.41, -1.125, 2.286, 0.69, 2.141, 0.108)
        box('Paint', 0, 1.048, -0.362, 2.282, 0.351, 0.648, 0.056)
        box('Gasket', 0, 0.689, -0.286, 2.286, 0.514, 0.568, 0.066)
        box('Paint', 0, 0.691, -0.119, 2.317, 0.461, 0.219, 0.062)
        box('Lacquer', 0, 1.249, -0.052, 1.514, 0.827, 0.149, 0.064)
        for y in np.linspace(0.934, 1.557, 4 if low else 7):
            box('Alloy' if y > 1.4 else 'Barrel', 0, y, 0.035, 1.41, 0.046, 0.048, 0 if low else 0.014)
        box('Intake', 0, 0.62, -0.005, 1.299, 0.192, 0.066)
        plate(0.661, 0.034, low)
        # Wraparound windshield, glazing gaskets and a roof fairing.
        box('Paint', 0, 2.236, -1.911, 2.284, 1.132, 0.578, 0.069)
        box('Paint', 0, 2.823, -1.21, 2.32, 0.228, 1.999, 0.098)
        with pose((0, 2.219, -0.162), rx(-0.133)):
            box('Window', 0, 0, 0, 2.15, 1.06, 0.014)
            for y in (-0.497, 0.501):
                box('Gasket', 0, y, 0, 2.19, 0.077, 0.063)
            if not low:
                for x in (-0.729, 0, 0.729):
                    beam('Gasket', (x - 0.23, -0.501, 0.06), (x + 0.131, -0.34, 0.061), 0.023)
                    beam('Gasket', (x - 0.29, -0.36, 0.067), (x + 0.269, -0.32, 0.067), 0.022)
        if not low:
            for x in (-0.566, 0.566):
                box('Leather', x, 1.934, -1.238, 0.617, 0.828, 0.242, 0.099)
                box('Gasket', x, 2.411, -1.23, 0.33, 0.257, 0.166, 0.066)
            box('Gasket', 0, 1.772, -0.437, 2.113, 0.192, 0.51, 0.061)
            with pose((-0.6, 1.946, -0.726), rx(0.636)):
                torus('Leather', 0, 0, 0, 0.204, 0.026)
        for s in [-1, 1]:
            beam('Paint', (s * 1.087, 1.713, -0.071), (s * 1.087, 2.769, -0.215), 0.13, 0.142, 0.019)
            box('Window', s * 1.096, 2.201, -0.967, 0.019, 1.032, 1.469)
            for z in [-1.57, -0.431]:
                box('Gasket', s * 1.111, 2.221, z, 0.066, 1.065, 0.068)
            box('Gasket', s * 1.145, 1.634, -1.531, 0.035, 0.067, 0.212)
            box('Leather', s * 0.979, 0.693, -0.018, 0.319, 0.314, 0.091, 0.043)
            box('Projector', s * 0.943, 0.695, 0.024, 0.238, 0.222, 0.04, 0.016)
            box('Indicator', s * 1.093, 0.697, 0.023, 0.052, 0.235, 0.041)
            mirror = V([s * 1.426, 2.273, -0.027])
            tube(
                'Gasket',
                [
                    (s * 1.074, 2.731, -0.483),
                    (s * 1.409, 2.71, -0.007),
                    mirror,
                    (s * 1.399, 1.953, -0.034),
                    (s * 1.048, 1.716, -0.28),
                ],
                0.026,
                7,
            )
            box('Gasket', *mirror, 0.263, 0.467, 0.15, 0.049)
            if not low:
                box('Chrome', *(mirror - Z * 0.078), 0.232, 0.431, 0.009, 0.004)
                box('Alloy', s * 0.934, 0.335, -0.404, 0.452, 0.067, 0.441, 0.022)
                tube('Gasket', [(s * 1.181, 1.13, -1.71), (s * 1.181, 2.75, -1.71)], 0.006, 5)
        f = V(
            [
                [(u * w, y - 0.079 * u**4, z) for u in np.linspace(-1, 1, 11)]
                for z, y, w in [
                    (-0.31, 2.893, 1.09),
                    (-0.62, 3.087, 1.086),
                    (-1.27, 3.59, 1.091),
                    (-1.78, 3.783, 1.134),
                    (-2.14, 3.814, 1.151),
                ]
            ]
        )
        surface('Paint', f)
        for s in [-1, 1]:
            side = f[:, 0 if s < 0 else -1]
            surface('Paint', [side, side * [1, 0, 1] + Y * 2.87])
    d = length - 2.37 * k
    with node('Container', (0, 0, -fore + d / 2)):
        lowY = 1.139 * k
        h = 2.692 * k
        y = lowY + h / 2
        box('Box', 0, y, 0, W * 2 - 0.05, h, d, 0.0 if low else 0.028)
        for s in (-1, 1):
            for edge in (-1, 1):
                box('Alloy', s * (W - 0.033), y, edge * (d / 2 - 0.013), 0.066, h, 0.074)
            for a in [lowY, lowY + h]:
                box('Alloy', s * (W - 0.029), a, 0, 0.085, 0.074, d + 0.057)
            box('Coaming', s * (W - 0.031), lowY + 0.697 * k, 0, 0.061, 0.042, d)
            for v in np.linspace(-d * 0.47, d * 0.47, 7 if big else 4):
                box('Indicator', s * W, lowY - 0.066, v, 0.027, 0.048, 0.113)
            if not low:
                for v in np.arange(lowY + 0.081, lowY + h - 0.069, 0.045):
                    box('Box', s * (W - 0.025), v, 0, 0.021, 0.025, d - 0.08)
                for v in np.linspace(-d * 0.46, d * 0.46, 9 if big else 4):
                    box('Barrel', s * W, lowY, v, 0.033, 0.137, 0.038)
        with pose((0, 0, -d / 2), ry(pi)):
            box('Gasket', 0, y, 0, 0.029, h, 0.04)
            box('Coaming', 0, 0.867 * k, 0, W * 1.969, 0.312 * k, 0.179)
            box('Alloy', 0, 0.438 * k, 0, W * 1.85, 0.152 * k, 0.181)
            for s in (-1, 1):
                box('Barrel', s * 0.68 * k, 0.653 * k, 0, 0.078, 0.475 * k, 0.16)
                box('Stop', s * (W - 0.339 * k), 0.859 * k, 0.101, 0.546 * k, 0.172 * k, 0.06, 0.013)
                box('Indicator', s * (W - 0.161 * k), 0.86 * k, 0.132, 0.125 * k, 0.157 * k, 0.012)
                box('Brake strip', s * (W - 0.386 * k), 0.89 * k, 0.134, 0.344 * k, 0.039 * k, 0.01)
                for x in [0.211, 0.826]:
                    cyl('Chrome', s * x * W, y, 0.048, 0.022, h - 0.159, 8)
                    for height in [lowY + 0.165, lowY + 0.672 * k, lowY + h - 0.139]:
                        box('Coaming', s * x * W, height, 0.039, 0.1, 0.056, 0.087)
                for height in np.linspace(lowY + 0.25, lowY + h - 0.24, 4):
                    box('Coaming', s * (W - 0.091), height, 0.035, 0.198, 0.062, 0.057)
                box('Vinyl', s * 0.471 * W, lowY + 0.191, 0.02, 0.711 * W, 0.16, 0.017)
                for n in range(3):
                    beam(
                        'Reflective',
                        (s * (0.18 + n * 0.228) * W, lowY + 0.112, 0.032),
                        (s * (0.27 + n * 0.228) * W, lowY + 0.271, 0.032),
                        0.05,
                        0.011,
                    )
                beam(
                    'Alloy',
                    (s * 0.21 * W, lowY + 0.693 * k, 0.078),
                    (s * 0.41 * W, lowY + 0.707 * k, 0.078),
                    0.032,
                )
            plate(0.861 * k, 0.103, low)
    save(
        name + ('_far' if low else ''),
        0 if low else 24,
        dict(size=[2 * W, 3.831 * k, length + 0.19], axles=axles, radius=R),
    )


if __name__ == '__main__':
    for key in sys.argv[1:] or [*bodies, 'lorry', 'delivery']:
        for lod in ([False] if key == 'patrol' else [False, True]):
            if key in bodies:
                car(key, lod)
            else:
                assert key in ('lorry', 'delivery')
                truck(key == 'lorry', lod)
