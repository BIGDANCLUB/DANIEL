"""Build the two cars from art/cars. Local forward is -Y, driver at -X."""

import sys
from math import cos, pi, sin, tau

import bpy
import stage as S
from mathutils import Vector
from stage import box, empty, grid, lathe, oval, paint, pipe, ring


def palette(v):
    paint(
        "Obsidian" if v else "Sorbet",
        "080d19" if v else "71dbb1",
        0.47 if v else 0.17,
        0.21,
        coat=0.28,
    )
    paint("Cream", "fff1d7", 0.1, 0.23, coat=0.3)
    paint("Brightwork", "d4e1f2", 0.86, 0.16)
    paint("Satin alloy", "95a2b5", 0.68, 0.23)
    paint("Piano", "111421", 0.3, 0.21)
    paint("Rubber", "1f202b", 0, 0.76)
    paint("Tire", "11111b", 0, 0.66)
    paint("Window seal", "080f1a", 0.14, 0.29)
    paint("Privacy", "14233c", 0.47, 0.16, alpha=0.93, coat=0.45)
    paint("Screen", "284460", 0.36, 0.18, alpha=0.67 if v else 0.39, coat=0.32)
    paint("Glass edge", "a1c7ed", 0.38, 0.18, alpha=0.35)
    paint("Leather", "3a3240" if v else "c99367", 0.03, 0.56)
    paint("Quilt", "5b4950" if v else "ffdeb0", 0.03, 0.54)
    paint("Fluting", "ad8258", 0.42, 0.32)
    paint("Lamp", "d6f3ff", 0.14, 0.18, 0.54)
    paint("Amber lamp", "ff9715", 0.25, 0.19, 0.38)
    paint("Stop", "d01426", 0.2, 0.21, 0.16)
    paint("Plate", "edf3f1" if v else "ffce29", 0.07, 0.38)
    paint("Gauge", "42dafa", 0.12, 0.23, 0.8)
    paint("Seat belt", "272633")
    paint("Seat latch", "8c2024")


def wheel(parent, s, y, v):
    x = s * (W - 0.096)
    r = 0.357 if v else 0.287
    child = empty("Rolling wheel", (x, y, r))
    child["radius"] = r
    S.parent = child
    axis = (s, 0, 0)
    lathe(
        "Tread",
        (0, 0, 0),
        [
            (-0.099, r * 0.65),
            (-0.11, r * 0.85),
            (-0.097, r * 0.95),
            (-0.075, r),
            (0.075, r),
            (0.096, r * 0.97),
            (0.11, r * 0.88),
            (0.115, r * 0.72),
            (0.095, r * 0.65),
        ],
        "Tire",
        48,
        axis,
    )
    for j in [-0.055, 0, 0.055]:
        ring("Tread rib", (s * j, 0, 0), r - 0.002, 0.004, "Rubber", axis)
    d = r * (0.73 if v else 0.68)
    lathe(
        "Rim",
        (0, 0, 0),
        [(0.085, d), (0.115, d), (0.118, d - 0.018)],
        "Piano",
        48,
        axis,
    )
    ring("Polished lip", (s * 0.119, 0, 0), d - 0.006, 0.009, "Brightwork", axis)
    ring("Sidewall", (s * 0.11, 0, 0), d + 0.021, 0.0035, "Rubber", axis)
    for i in range(10 if v else 8):
        a = tau * i / (10 if v else 8)
        if v:
            for q in (-1, 1):
                pipe(
                    "Split spokes",
                    [
                        (s * 0.122, 0.045 * cos(a), 0.045 * sin(a)),
                        (s * 0.13, 0.16 * cos(a + 0.08 * q), 0.16 * sin(a + 0.08 * q)),
                        (
                            s * 0.119,
                            (d - 0.01) * cos(a + 0.22 * q),
                            (d - 0.01) * sin(a + 0.22 * q),
                        ),
                    ],
                    [0.016, 0.011, 0.007],
                    "Brightwork",
                    7,
                )
        else:
            oval(
                "Petal",
                (s * 0.124, 0.113 * cos(a), 0.113 * sin(a)),
                (0.013, 0.064, 0.029),
                "Cream",
                12,
                6,
                (a, 0, 0),
            )
    lathe(
        "Hub",
        (0, 0, 0),
        [(0.119, 0.06), (0.14, 0.054), (0.144, 0.046)],
        "Satin alloy",
        32,
        axis,
    )
    for i in range(5):
        a = tau * i / 5
        oval(
            "Lug",
            (s * 0.143, 0.04 * cos(a), 0.04 * sin(a)),
            (0.005, 0.006, 0.006),
            "Brightwork",
            8,
            4,
        )
    S.parent = parent


def cabin(v):
    dx, dy, dz = DRIVER
    swy = dy - (0.404 if v else 0.421)
    swz = dz + (1.366 if v else 1.242)
    radius = 0.206 if v else 0.153
    box("Floor", (0, 0.26, 0.156), (W * 1.85, L * 1.63, 0.073), "Tire", 0.03)
    for s in [-1, 1]:
        x = -dx * s
        for y in [dy, 0.77, 1.75] if v else [dy, 0.96]:
            z = 0.665 if v else 0.67
            w = 0.56 if v else 0.49
            box("Plinth", (x, y, 0.4), (w * 0.77, 0.44, 0.39), "Piano", 0.055)
            box("Seat cushion", (x, y - 0.056, z), (w, 0.5, 0.142), "Leather", 0.064)
            box(
                "Bolster",
                (x, y + 0.183, z + 0.32),
                (w, 0.15, 0.625),
                "Leather",
                0.072,
                (-0.119, 0, 0),
            )
            box(
                "Quilt panel",
                (x, y + 0.133, z + 0.338),
                (w * 0.68, 0.065, 0.54),
                "Quilt",
                0.032,
                (-0.119, 0, 0),
            )
            for i in (-1, 1):
                pipe(
                    "Headrest peg",
                    [
                        (x + i * 0.081, y + 0.216, z + 0.55),
                        (x + i * 0.081, y + 0.234, z + 0.729),
                    ],
                    0.011,
                    "Brightwork",
                )
                pipe(
                    "Piping",
                    [
                        (x + i * w * 0.42, y + 0.102, z + 0.084),
                        (x + i * w * 0.42, y + 0.163, z + 0.589),
                    ],
                    0.005,
                    "Fluting",
                )
            box(
                "Headrest",
                (x, y + 0.244, z + 0.738),
                (0.324, 0.16, 0.232),
                "Leather",
                0.075,
                (-0.13, 0, 0),
            )
            box(
                "Buckle",
                (x - s * w * 0.49, y - 0.04, z + 0.088),
                (0.04, 0.065, 0.084),
                "Seat latch",
                0.012,
            )
        for r in (-1, 1):
            box(
                "Pedal",
                (x + r * 0.075, dy - 0.675, 0.29),
                (0.087, 0.05, 0.129),
                "Rubber",
                0.013,
                (-0.52, 0, 0),
            )
    box("Dashboard", (0, dy - 0.831, 0.881), (W * 1.79, 0.426, 0.322), "Rubber", 0.07)
    box("Trim", (0, dy - 0.611, 0.91), (W * 1.75, 0.03, 0.03), "Fluting", 0.012)
    box("Centre console", (0, dy - 0.1, 0.566), (0.24, 0.772, 0.47), "Leather", 0.042)
    box("Radio", (0, dy - 0.599, 1.004), (0.287, 0.055, 0.188), "Piano", 0.021)
    box("Display", (0, dy - 0.568, 1.008), (0.249, 0.008, 0.143), "Privacy", 0.003)
    for i in [-1, 1]:
        x = dx + 0.081 * i
        z = swz - 0.048
        oval("Gauge pod", (x, dy - 0.649, z), (0.102, 0.102, 0.094), "Rubber")
        ring("Gauge ring", (x, dy - 0.55, z), 0.066, 0.005, "Gauge", (0, 1, 0))
        pipe(
            "Gauge needle",
            [(x, dy - 0.543, z), (x + 0.04 * i, dy - 0.543, z + 0.012)],
            0.003,
            "Lamp",
        )
    centre = Vector((dx, swy, swz))
    axis = Vector((0, 1, 0.265)).normalized()
    pipe("Steering column", [(dx, dy - 0.81, 0.848), centre], 0.049, "Rubber")
    ring("Steering wheel", centre, radius, 0.019, "Rubber", axis, 64)
    for a in (0, pi, pi * 1.5):
        e = Vector((cos(a), -0.257 * sin(a), 0.966 * sin(a)))
        pipe(
            "Wheel spoke", [centre, centre + radius * e], [0.032, 0.018], "Satin alloy"
        )
    oval("Steering pad", centre, (0.088, 0.051, 0.064), "Piano")
    empty("Driver • frame 25", DRIVER)


def nose(v):
    if v:
        # Tapered grille, each slat rises toward its tips and is folded in depth.
        def edge(z):
            return 0.508 + (z - 0.22) * 0.245

        def front(x, z):
            return -L - 0.051 + 0.094 * x * x + 0.011 * (z - 0.5) ** 2

        grid(
            "Intake",
            [
                [
                    (x, front(x, z), z)
                    for x in [edge(z) * i / 12 for i in range(-12, 13)]
                ]
                for z in [0.155, 1.02]
            ],
            "Window seal",
        )
        for j in range(10):
            z = 0.202 + j * 0.084
            w = edge(z)
            for s in [-1, 1]:
                pipe(
                    "Chevron",
                    [
                        (x, front(x, z) - 0.011, z + abs(x) * 0.081)
                        for x in [s * w * i / 6 for i in range(7)]
                    ],
                    0.011,
                    "Satin alloy",
                    7,
                )
                for i in range(5):
                    x = s * w * i / 5
                    x2 = s * w * (i + 0.96) / 5
                    a = z + abs(x) * 0.081
                    grid(
                        "Folded chrome",
                        [
                            [
                                (xx, front(xx, z) - depth, zz)
                                for xx, zz in [(x, a + h), (x2, a + h + 0.032)]
                            ]
                            for depth, h in [
                                (0.012, -0.021),
                                (0.039, 0.003),
                                (0.019, 0.031),
                            ]
                        ],
                        "Brightwork",
                        smooth=False,
                    )
        for s in (-1, 1):
            pipe(
                "Grille surround",
                [
                    (s * edge(z), front(edge(z), z) - 0.028, z)
                    for z in [0.164, 0.5, 0.857, 1.025]
                ],
                0.018,
                "Brightwork",
            )
            x = 0.817 * s
            box(
                "Side vent",
                (x, -L + 0.019, 0.468),
                (0.222, 0.109, 0.566),
                "Piano",
                0.042,
                (0, -s * 0.08, 0),
            )
            for i in range(5):
                box(
                    "Louvre",
                    (x, -L - 0.039, 0.274 + 0.09 * i),
                    (0.157, 0.02, 0.019),
                    "Satin alloy",
                    0.008,
                )
            pipe(
                "Vertical LED",
                [(s * 0.837, -L - 0.055, 0.248), (s * 0.898, -L - 0.044, 0.732)],
                0.017,
                "Lamp",
            )
            pipe(
                "Bumper corner",
                [
                    (s * 0.578, -L - 0.062, 0.186),
                    (s * 0.878, -L - 0.058, 0.215),
                    (s * 0.91, -L - 0.054, 0.27),
                    (s * 0.93, -L - 0.033, 0.72),
                    (s * 0.863, -L - 0.049, 0.768),
                    (s * 0.734, -L - 0.062, 0.761),
                ],
                0.019,
                "Brightwork",
            )
            box(
                "Headlight",
                (s * 0.784, -L + 0.033, 0.934),
                (0.35, 0.155, 0.151),
                "Piano",
                0.048,
                (0, -s * 0.073, 0),
            )
            for i in range(3):
                box(
                    "Projector",
                    (s * (0.704 + 0.089 * i), -L - 0.047, 0.934 + i * 0.006),
                    (0.072, 0.022, 0.039),
                    "Lamp",
                    0.009,
                )
            pipe(
                "Strip",
                [
                    (s * 0.63, -L - 0.062, 0.863),
                    (s * 0.894, -L - 0.056, 0.878),
                    (s * 0.951, -L - 0.012, 0.917),
                    (s * 0.958, -L + 0.27, 0.969),
                ],
                0.011,
                "Lamp",
            )
        pipe(
            "Bonnet trim",
            [
                (x, front(x, 1) - 0.02, 1.022 + 0.024 * x * x)
                for x in [i * 0.075 for i in range(-12, 13)]
            ],
            0.021,
            "Brightwork",
        )
        pipe(
            "Chin",
            [
                (x, front(x, 0.155) - 0.012, 0.162)
                for x in [-0.876, -0.572, 0, 0.572, 0.876]
            ],
            0.019,
            "Brightwork",
        )
    else:
        box(
            "Lower air intake",
            (0, -L - 0.009, 0.355),
            (0.964, 0.076, 0.239),
            "Piano",
            0.038,
        )
        for z in (0.31, 0.393):
            box("Louvre", (0, -L - 0.054, z), (0.879, 0.02, 0.015), "Rubber", 0.007)
        for s in (-1, 1):
            for d, r, bulb in [
                (0, 0.172, "Brightwork"),
                (-0.015, 0.15, "Window seal"),
                (-0.023, 0.128, "Lamp"),
                (-0.04, 0.094, "Satin alloy"),
                (-0.056, 0.073, "Lamp"),
            ]:
                oval(
                    "Round headlamp",
                    (0.516 * s, -L + 0.012 + d, 0.777),
                    (r, 0.056, r),
                    bulb,
                    32,
                    14,
                )
            oval(
                "Signal",
                (0.592 * s, -L - 0.002, 0.35),
                (0.051, 0.03, 0.051),
                "Amber lamp",
            )
    for s in (-1, 1):
        box(
            "Tail light",
            (s * W * 0.865, L - 0.025, 0.849),
            (0.165, 0.108, 0.378),
            "Stop",
            0.046,
        )
        box(
            "Reverse light",
            (s * W * 0.865, L + 0.033, 0.82),
            (0.132, 0.012, 0.051),
            "Lamp",
            0.005,
        )
    for s in (-1, 1):
        z = (0.497 if v else 0.339) if s < 0 else 0.556
        y = s * (L + (0.111 if v else 0.07) if s < 0 else L + 0.029)
        box("Plate surround", (0, y, z), (0.385, 0.033, 0.219), "Satin alloy", 0.015)
        box("Blank plate", (0, y + s * 0.021, z), (0.351, 0.012, 0.19), "Plate", 0.006)


def car(v):
    global W, L, DRIVER
    sc = S.init()
    palette(v)
    name = "Van" if v else "Kei"
    S.layer(name)
    root = empty(name)
    S.parent = root
    W, L, top, belt = (0.985, 2.51, 1.936, 1.102) if v else (0.764, 1.70, 1.739, 1.013)
    DRIVER = (-0.452, -0.50, -0.09) if v else (-0.352, -0.157, -0.13)
    m = "Obsidian" if v else "Sorbet"
    roof = m if v else "Cream"
    fy, ry = (-1.549, 1.555) if v else (-1.104, 1.087)
    hood = -1.783 if v else -1.13
    tip = -0.995 if v else -0.725
    tail = L - 0.22
    post = 0.056 if v else 0.285
    hinge = -1.109 if v else -0.77
    B = belt - 0.046
    R = top - 0.121
    # Independently rounded bonnet, tail and sill. Arches are cut into the sides.
    box(
        "Bonnet",
        (0, (-L + hood) / 2 + 0.08, (belt + 0.146) / 2),
        (2 * W - 0.041, hood + L + 0.16, belt - 0.146),
        m,
        0.122 if v else 0.165,
    )
    box("Engine bay", (0, hood + 0.13, 0.607), (W * 1.66, 0.31, 0.84), m, 0.088)
    box("Cowl", (0, hood + 0.21, B - 0.08), (W * 1.88, 0.54, 0.198), m, 0.074)
    box(
        "Boot",
        (0, L - 0.32, (belt + 0.146) / 2),
        (2 * W - 0.046, 0.64, belt - 0.146),
        m,
        0.14,
    )
    box(
        "Roof",
        (0, (tip + tail) / 2, top - 0.074),
        (2 * W - 0.133, tail - tip + 0.215, 0.149),
        roof,
        0.073,
    )
    box(
        "Headlining",
        (0, (tip + tail) / 2, top - 0.14),
        (2 * W - 0.22, tail - tip, 0.053),
        "Rubber",
        0.026,
    )

    def bow(x):
        return (1 - x * x) * 0.073

    for front in [True, False]:
        rows = []
        for j in range(6):
            u = j / 5
            z = B + u * (R - B)
            rows.append(
                [
                    (
                        q * (W - 0.047 - 0.063 * u),
                        (
                            hood + (tip - hood) * u - bow(q)
                            if front
                            else L - 0.073 - 0.147 * u + bow(q)
                        ),
                        z,
                    )
                    for q in [i / 10 for i in range(-10, 11)]
                ]
            )
        grid(
            "Windscreen" if front else "Tail glass",
            rows,
            "Screen" if front else "Privacy",
        )
        for j in [0, -1]:
            pipe("Seal", rows[j], 0.035, "Window seal")
        if front:
            for s in [-1, 1]:
                pipe(
                    "Wiper",
                    [
                        (s * W * 0.87, hood - 0.024, B + 0.041),
                        (s * W * 0.44, hood - 0.072, B + 0.066),
                        (s * 0.076, hood - 0.093, B + 0.06),
                    ],
                    0.009,
                    "Rubber",
                )
    for s in (-1, 1):
        for y in (fy, ry):
            wheel(root, s, y, v)
        lip = 0.406 if v else 0.336
        for start, end, cy in [(-L + 0.161, hinge, fy), (post, L - 0.164, ry)]:
            ys = (
                [start, cy - lip]
                + [cy - lip * cos(pi * i / 32) for i in range(33)]
                + [cy + lip, end]
            )
            zs = (
                [0.175, 0.175]
                + [lip - 0.044 + lip * sin(pi * i / 32) for i in range(33)]
                + [0.175, 0.175]
            )
            rows = []
            for y, z in zip(ys, zs):
                rows.append(
                    [
                        (
                            s
                            * (
                                W
                                + off
                                - min(1, max(0, (abs(y) - L + 0.25) / 0.09)) * 0.038
                            ),
                            y,
                            h,
                        )
                        for off, h in [
                            (-0.055, z),
                            (-0.008, z + 0.012),
                            (0.001, z + 0.026),
                            (0.002, z + 0.061),
                            (0.002, B - 0.123),
                            (0.001, B - 0.05),
                            (-0.017, B + 0.013),
                            (-0.065, B + 0.034),
                        ]
                    ]
                )
            grid("Quarter panel", rows if s > 0 else rows[::-1], m)
            pipe(
                "Wheel arch",
                [(s * (W + 0.005), y, z + 0.019) for y, z in zip(ys[1:-1], zs[1:-1])],
                0.012,
                m,
            )
            grid(
                "Wheel housing",
                [
                    [(s * (W - 0.039), y, z + 0.022), (s * (W - 0.261), y, z + 0.022)]
                    for y, z in zip(ys[1:-1], zs[1:-1])
                ],
                "Tire",
            )
        box(
            "Skirt",
            (s * (W - 0.045), 0, 0.182),
            (0.082, 2 * (ry - lip), 0.098),
            m,
            0.034,
        )
        pipe(
            "Sill inlay",
            [(s * W, hinge, 0.202), (s * W, ry - lip, 0.202)],
            0.012,
            "Brightwork",
        )

        def side(y, z, s=s):
            return (s * (W - 0.016 - 0.09 * (z - B) / (R - B)), y, z)

        for y1, y2 in [(hood, tip), (post, post - 0.046), (L - 0.087, tail)]:
            pipe(
                "Pillar",
                [side(y1, B), side(y2, R + 0.005)],
                0.064,
                m if y1 != post else "Window seal",
                12,
            )
        for low, high, left, right in [
            (hood, tip, hinge, tip + 0.008),
            (post, post - 0.046, L - 0.087, tail),
        ]:
            grid(
                "Fixed glass",
                [[side(low, B), side(left, B)], [side(high, R), side(right, R)]],
                "Privacy" if low == post else "Screen",
                smooth=False,
            )
        if v:
            pipe("Rear divider", [side(1.29, B), side(1.236, R)], 0.029, "Window seal")
        for h in [B, R]:
            pipe(
                "Window trim",
                [
                    side(post if h == B else tip, h),
                    side(L - 0.083 if h == B else tail, h),
                ],
                0.018,
                "Brightwork" if v else "Piano",
            )
        pipe(
            "Quarter trim",
            [side(hood, B), side(hinge, B)],
            0.019,
            "Brightwork" if v else "Piano",
        )
        for y in [post + 0.228 if v else 0.891]:
            box(
                "Rear handle",
                (s * (W + 0.024), y, B - 0.132),
                (0.052, 0.168, 0.04),
                roof if not v else "Brightwork",
                0.019,
            )
        # Construct the opening leaf in car coordinates, then move its pivot.
        start = len(S.group.objects)
        box(
            "Front door",
            (s * (W - 0.036), (hinge + post) / 2, (B + 0.205) / 2),
            (0.084, post - hinge - 0.006, B - 0.199),
            m,
            0.032,
        )
        box(
            "Door card",
            (s * (W - 0.09), (hinge + post) / 2, (B + 0.222) / 2),
            (0.052, post - hinge - 0.078, B - 0.272),
            "Leather",
            0.024,
        )
        box(
            "Handle",
            (s * (W + 0.024), post - 0.143, B - 0.132),
            (0.049, 0.174, 0.041),
            "Brightwork",
            0.02,
        )
        pipe(
            "Shut line",
            [
                (s * (W + 0.004), y, h)
                for y, h in [(hinge, 0.997), (hinge, 0.218), (post, 0.218), (post, B)]
            ],
            0.005,
            "Window seal",
        )
        pipe(
            "Belt line",
            [side(hinge, B), side(post, B)],
            0.02,
            "Brightwork" if v else "Piano",
        )
        if not v or s > 0:
            grid(
                "Door glass",
                [
                    [side(hinge, B), side(post, B)],
                    [side(tip, R), side(post - 0.046, R)],
                ],
                "Screen",
            )
        pipe(
            "Mirror stalk",
            [
                (s * (W - 0.01), hinge + 0.01, B + 0.008),
                (s * (W + 0.113), hinge + 0.032, B + 0.127),
            ],
            0.034,
            "Window seal",
        )
        box(
            "Mirror",
            (s * (W + 0.166), hinge + 0.021, B + 0.158),
            (0.226, 0.155, 0.131),
            roof,
            0.058,
        )
        box(
            "Mirror silver",
            (s * (W + 0.166), hinge + 0.096, B + 0.158),
            (0.184, 0.012, 0.094),
            "Satin alloy",
            0.006,
        )
        pipe(
            "Repeat lamp",
            [
                (s * (W + 0.097), hinge - 0.055, B + 0.148),
                (s * (W + 0.228), hinge - 0.055, B + 0.148),
            ],
            0.008,
            "Lamp",
        )
        parts = list(S.group.objects)[start:]
        pivot = empty(
            name + (" • Driver door" if s < 0 else " • Passenger door"),
            (s * (W - 0.031), hinge, 0),
        )
        for o in parts:
            o.parent = pivot
            o.location -= pivot.location
        pivot["open_degrees"] = -s * 64
    cabin(v)
    nose(v)
    S.layer("Studio")
    S.daylight()
    paint("Studio floor", "828c9e")
    box("Ground", (0, 0, -0.036), (160, 160, 0.07), "Studio floor")
    S.camera((-4.61, -8.34, 2.14) if v else (-3.11, -5.67, 1.91), (0, 0, 0.89), 53)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 800
    S.save(S.HERE / (name.lower() + ".blend"))
    if "--proof" in sys.argv:
        sc.eevee.taa_render_samples = 5
        sc.render.resolution_percentage = 65
        sc.render.filepath = str(S.WORK / (name + ".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    car(True)
    car(False)
