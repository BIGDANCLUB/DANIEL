"""The two highway bodies receive a new cabin. The kei flatbed is built here."""

import assets

# isort: split
# assets makes the shared highway3d generator available to this process.
import fleet
from common import (
    S,
    V,
    Z,
    beam,
    box,
    cos,
    cyl,
    ell,
    mat,
    node,
    np,
    pi,
    pipe_arc,
    pose,
    quad,
    rgb,
    rx,
    ry,
    sin,
    surface,
    torus,
    tube,
)

# driver.glb's steering centre is [0,.814,.557] and its head at [0,1.169,.1].
# Keep actor mounting data in the GLB, not as independent camera constants.
models = {
    "sedan": ("mob1_sedan", "c1c7ce", "39404a", "655444", [-0.404, 0.838, 0.558]),
    "compact": ("mob2_compact", "df6043", "383b49", "ac8260", [-0.377, 0.884, 0.562]),
    "kei_truck": ("kei_truck", "eeeede", "535e65", "75828c", [-0.333, 1.076, 1.169]),
}


def metadata(key):
    _, _, _, _, wheel = models[key]
    x, y, z = wheel
    return {
        "steering_center": wheel,
        "steering_radius": 0.167,
        "steering_axis": [0, cos(1.276), sin(1.276)],
        "driver_hip": [x, y - 0.265, z - 0.516],
        "standin_origin": [x, y - 0.814, z - 0.557],
        "eyes": [x, y + 0.366, z - 0.361],
        "driver_side": "right",
        "seats": 2 if key == "kei_truck" else 5,
        "floor_y": y - 0.563,
        "model": key,
    }


def furnishings(key):
    _, colour, cloth, edge, _ = models[key]
    pb = S.materials["Paint"]["pbrMetallicRoughness"]
    pb["baseColorFactor"] = [*rgb(colour), 1]
    pb["metallicFactor"] = 0.63 if key == "sedan" else 0.29
    glass = S.materials["Window"]
    glass["pbrMetallicRoughness"].update(
        baseColorFactor=[*rgb("9fbac3"), 0.143], metallicFactor=0.14
    )
    glass["extensions"]["KHR_materials_clearcoat"]["clearcoatFactor"] = 0.25
    S.materials["Tint"]["pbrMetallicRoughness"]["baseColorFactor"] = [
        *rgb("405661"),
        0.44,
    ]
    mat("Twill", cloth, 0.85)
    mat("Piping", edge, 0.72)
    mat("Stitch", "b8b19f", 0.81)
    mat("Ivory", "c1bdb2", 0.87)
    mat("LCD", "172435", 0.27, 0.13)
    mat("Notches", "ecebdd", 0.36, 0.17, em="f0faff", glow=0.4)
    mat("Dim", "58c4de", 0.37, 0.19, em="65d9ed", glow=0.7)
    mat("Needle", "fc502d", 0.59, em="f2240e", glow=0.44)
    mat("Clip", "c32a20", 0.52)


def seat(x, y, z, w):
    # y is the driver's hip. Curved cushion, bolsters, twin headrest posts.
    with pose((x, y, z)):
        box("Gasket", 0, -0.203, 0.097, w - 0.093, 0.134, 0.431, 0.025)
        box("Twill", 0, -0.104, 0.101, w, 0.175, 0.487, 0.072)
        for k in [-1, 1]:
            box("Twill", k * (w / 2 - 0.047), -0.043, 0.105, 0.089, 0.094, 0.429, 0.038)
            tube(
                "Piping",
                [
                    (k * (w / 2 - 0.086), -0.019, -0.043),
                    (k * (w / 2 - 0.086), -0.018, 0.288),
                ],
                0.0034,
                5,
            )
        with pose((0, 0.208, -0.176), rx(-0.146)):
            box("Twill", 0, 0, 0, w, 0.598, 0.161, 0.071)
            box("Piping", 0, 0.004, 0.073, w - 0.161, 0.439, 0.044, 0.02)
            for a in np.arange(-0.186, 0.204, 0.054):
                box("Twill", 0, a, 0.089, w - 0.195, 0.046, 0.029, 0.011)
            for k in [-1, 1]:
                box(
                    "Twill",
                    k * (w / 2 - 0.049),
                    0.002,
                    0.051,
                    0.099,
                    0.495,
                    0.16,
                    0.041,
                )
                tube(
                    "Stitch",
                    [
                        (k * (w / 2 - 0.095), -0.193, 0.094),
                        (k * (w / 2 - 0.095), 0.195, 0.094),
                    ],
                    0.0023,
                    5,
                )
                cyl("Chrome", 0.063 * k, 0.336, 0, 0.008, 0.125, 8)
                cyl("Gasket", 0.063 * k, 0.296, 0, 0.017, 0.019, 9)
            box("Twill", 0, 0.431, 0.024, 0.279, 0.212, 0.147, 0.059)
            box("Piping", 0, 0.432, 0.087, 0.212, 0.146, 0.025, 0.011)
        side = -1 if x > 0 else 1
        with pose(((w * 0.5 + 0.024) * side, -0.017, 0), rx(0.23)):
            box("Gasket", 0, 0, 0, 0.055, 0.093, 0.07, 0.012)
            box("Clip", 0, 0.043, 0, 0.045, 0.019, 0.052, 0.004)


def instruments(x, y, z, width, roof, truck):
    # Right hand dashboard. Dial faces and trim stay independent of brake bulbs.
    with node("Dash", (x, y, z)):
        d = 0.118 if truck else 0.20
        box("Leather", -x, -0.065, 0.239 + d * 0.48, width * 2, 0.219, d + 0.121, 0.043)
        box(
            "Gasket",
            -x,
            0.006,
            0.229 + d * 0.48,
            width * 2 - 0.065,
            0.079,
            d + 0.093,
            0.026,
        )
        box("Barrel", -x, -0.084, 0.172, width * 2 - 0.04, 0.009, 0.019, 0.003)
        box("Gasket", 0, 0.092, 0.222, 0.427, 0.141, 0.169, 0.057)
        box("Intake", 0, 0.088, 0.131, 0.393, 0.119, 0.016, 0.007)
        for dx in [-0.097, 0.097]:
            for m, r in [("Alloy", 0.0525), ("Dim", 0.048)]:
                pipe_arc(m, dx, 0.08, 0.119, r, -0.61, 3.751, 0.0017, 26)
            for i, t in enumerate(np.linspace(-0.61, 3.75, 19)):
                a = 0.032 if i % 3 == 0 else 0.039
                beam(
                    "Notches",
                    (dx + a * cos(t), 0.08 + a * sin(t), 0.12),
                    (dx + 0.045 * cos(t), 0.08 + 0.045 * sin(t), 0.12),
                    0.0018,
                    0.002,
                )
            beam("Needle", (dx, 0.08, 0.113), (dx - 0.036, 0.099, 0.113), 0.003, 0.003)
        box("Gasket", -x, -0.032, 0.147, 0.222, 0.157, 0.047, 0.016)
        box("LCD", -x, -0.028, 0.12, 0.202, 0.119, 0.011, 0.005)
        for k in (-1, 1):
            xx = -x + k * (width - 0.091)
            box("Barrel", xx, -0.019, 0.163, 0.139, 0.123, 0.046, 0.008)
            box("Intake", xx, -0.019, 0.136, 0.129, 0.105, 0.019, 0.006)
            for dy in range(-2, 3):
                box(
                    "Leather",
                    xx,
                    -0.016 + 0.018 * dy,
                    0.124,
                    0.118,
                    0.009,
                    0.018,
                    0.002,
                )
            tube(
                "Alloy",
                [(-x + k * 0.073, -0.161, 0.164), (-x + k * 0.073, -0.161, 0.119)],
                0.022,
                16,
            )
            tube(
                "Gasket",
                [(k * 0.023, 0.014, 0.079), (k * 0.171, 0.049, 0.059)],
                [0.012, 0.015],
                9,
            )
        tube("Gasket", [(0, 0, 0.016), (0, -0.027, 0.258)], [0.056, 0.079], 14)
        # Rear-view mirror and mounting arm clear the driver's view.
        my = roof - y - 0.149
        tube("Gasket", [(-x, my + 0.094, 0.035), (-x, my, 0.011)], 0.012, 7)
        with pose((-x, my, 0), ry(0.16)):
            box("Gasket", 0, 0, 0, 0.219, 0.071, 0.046, 0.019)
            box("Gauge", 0, 0, -0.023, 0.204, 0.058, 0.008, 0.004)
    with node("SteeringWheel", (x, y, z), rx(1.276)):
        torus("Gasket", 0, 0, 0, 0.167, 0.0168, 62, 11)
        torus("Leather", 0, 0, 0, 0.149, 0.0025, 48, 6)
        cyl("Leather", 0, 0, 0, 0.066, 0.075, 32, b=0.012)
        for theta in (0, pi, pi * 1.5):
            with pose(r=ry(theta)):
                box("Gasket", 0.105, 0, 0, 0.119, 0.036, 0.051, 0.014)
                box("Barrel", 0.098, -0.018, 0, 0.096, 0.01, 0.025, 0.004)
                if theta != pi * 1.5:
                    box("Intake", 0.083, -0.021, 0, 0.041, 0.012, 0.031, 0.005)
                    for k in [-1, 1]:
                        box(
                            "Leather",
                            0.083 + k * 0.009,
                            -0.027,
                            0,
                            0.014,
                            0.006,
                            0.02,
                            0.002,
                        )


def cabin(key, w, h):
    furnishings(key)
    truck = key == "kei_truck"
    spec = metadata(key)
    x, y, z = spec["driver_hip"]
    floor = spec["floor_y"]
    depth = 0.988 if truck else 2.597
    with node("Trim"):
        box(
            "Gasket",
            0,
            floor - 0.045,
            z + 0.209 if truck else -0.095,
            2 * w - 0.133,
            0.09,
            depth,
        )
        for s in [-1, 1]:
            seat(s * x, y, z, 0.453 if truck else 0.494)
            dx = s * (w - 0.092)
            box("Twill", dx, y + 0.052, z + 0.229, 0.104, 0.491, 0.997, 0.046)
            box(
                "Piping",
                dx - 0.051 * s,
                y + 0.132,
                z + 0.208,
                0.035,
                0.137,
                0.792,
                0.015,
            )
            box(
                "Gasket",
                dx - 0.081 * s,
                y + 0.017,
                z + 0.232,
                0.118,
                0.082,
                0.543,
                0.034,
            )
            box(
                "Barrel",
                dx - 0.083 * s,
                y + 0.171,
                z + 0.389,
                0.048,
                0.037,
                0.144,
                0.013,
            )
            for u in [-0.057, 0, 0.057]:
                box(
                    "Leather",
                    dx - 0.105 * s,
                    y + 0.058,
                    z + 0.337 + u,
                    0.044,
                    0.014,
                    0.044,
                    0.006,
                )
            box(
                "Gasket",
                dx - 0.023 * s,
                y + 0.525,
                z - 0.187,
                0.06,
                0.104,
                0.069,
                0.014,
            )
            box(
                "Alloy",
                dx - 0.061 * s,
                y + 0.521,
                z - 0.171,
                0.022,
                0.039,
                0.072,
                0.005,
            )
            if not truck:
                box("Twill", dx, y + 0.075, -0.705, 0.103, 0.485, 0.935, 0.044)
                box(
                    "Piping",
                    dx - 0.035 * s,
                    y + 0.162,
                    -0.668,
                    0.064,
                    0.123,
                    0.816,
                    0.021,
                )
                box("Ivory", s * (w - 0.229), 1.219, -0.175, 0.052, 0.369, 0.104, 0.019)
                box("Ivory", s * 0.312, h - 0.068, 0.222, 0.387, 0.024, 0.15, 0.01)
                tube(
                    "Ivory",
                    [(s * (w - 0.357), h - 0.063, p) for p in [-0.61, -0.425]],
                    0.016,
                    8,
                )
        if not truck:
            for s in (-1, 1):
                seat(s * x, y - 0.02, -0.921, 0.468)
            box("Twill", 0, y + 0.2, -1.067, 0.361, 0.517, 0.144, 0.048)
            box("Twill", 0, y - 0.089, -0.88, 0.38, 0.161, 0.46, 0.041)
            box("Leather", 0, 0.826, -1.335, 2 * w - 0.39, 0.105, 0.489, 0.039)
            box("Gasket", 0, y - 0.062, 0.154, 0.229, 0.251, 0.927, 0.04)
            box("Twill", 0, y + 0.055, -0.036, 0.223, 0.133, 0.431, 0.036)
        tube(
            "Gasket",
            [(0, floor + 0.093, z + 0.34), (0, y + 0.143, z + 0.303)],
            [0.043, 0.014],
            9,
        )
        ell("Leather", 0, y + 0.143, z + 0.303, 0.038, 0.052, 0.044)
    instruments(*spec["steering_center"], w - 0.132, h, truck)


def passengers():
    # Bind the two extension points only for this build in this interpreter.
    original = fleet.cockpit, fleet.save
    try:
        for key in ["sedan", "compact"]:

            def interior(w, top, a, b, low, key=key):
                cabin(key, w, top)

            def write(name, n, data, key=key):
                assets.save(models[key][0], {**data, **metadata(key)}, 32)

            fleet.cockpit, fleet.save = interior, write
            fleet.car(key)
    finally:
        fleet.cockpit, fleet.save = original


def chassis():
    with node("RunningGear"):
        for z in [-0.977, 1.032]:
            tube("Barrel", [(-0.597, 0.251, z), (0.597, 0.251, z)], 0.058, 10)
            ell("Gasket", 0, 0.254, z, 0.125, 0.123, 0.157, 12, 7)
        tube("Intake", [(0, 0.274, -0.911), (0, 0.324, 0.944)], 0.043, 9)
        box("Barrel", 0, 0.396, 0.535, 1.019, 0.297, 0.893, 0.068)
        for z in np.arange(-1.44, 1.569, 0.405):
            box("Barrel", 0, 0.536, z, 1.237, 0.081, 0.08, 0.011)
        for s in [-1, 1]:
            box("Gasket", s * 0.421, 0.441, -0.014, 0.104, 0.155, 3.109, 0.012)
            for z in [-0.977, 1.032]:
                box("Gasket", s * 0.604, 0.248, z - 0.345, 0.212, 0.36, 0.025, 0.011)
                for u in [0.33, 0.21]:
                    tube(
                        "Intake",
                        [
                            (s * 0.447, 0.263 + 0.054 * t * t, z + t * u)
                            for t in np.linspace(-1, 1, 9)
                        ],
                        0.013,
                        6,
                    )
                tube(
                    "Barrel",
                    [(s * 0.411, 0.312, z), (s * 0.556, 0.519, z + 0.104)],
                    0.027,
                    9,
                )
        box("Barrel", 0.492, 0.338, -0.164, 0.328, 0.311, 0.701, 0.059)
        for z in [-0.396, 0.059]:
            box("Gasket", 0.492, 0.341, z, 0.336, 0.323, 0.044, 0.017)
        box("Gasket", -0.511, 0.361, -0.176, 0.296, 0.269, 0.588, 0.028)
        box("Barrel", -0.668, 0.366, -0.176, 0.013, 0.218, 0.517, 0.005)
        for z in [-0.373, -0.188, -0.003]:
            box("Intake", -0.674, 0.354, z, 0.009, 0.055, 0.106)
        tube(
            "Barrel",
            [(-0.538, 0.313, -1.181), (-0.49, 0.259, -1.399), (-0.465, 0.243, -1.655)],
            0.029,
            11,
        )
        # Crescent front wings leave a cut-out round the wheel.
        for s in [-1, 1]:
            for x0, x1, m, r in [
                (0.422, 0.692, "Gasket", 0.305),
                (0.69, 0.727, "Paint", 0.335),
            ]:
                arc = np.linspace(0, pi, 31)
                p = V(
                    [
                        [(s * x, 0.273 + r * sin(t), 1.032 + r * cos(t)) for t in arc]
                        for x in [x0, x1]
                    ]
                )
                surface(m, p, rev=s > 0)
                if m == "Paint":
                    tube("Paint", p[-1], 0.016, 8)
                    q = p[1].copy()
                    q[:, 1] = 0.706
                    surface("Paint", [p[1], q])
            for z, d in [(0.524, 0.371), (1.489, 0.233)]:
                box("Paint", s * 0.668, 0.483, z, 0.117, 0.414, d, 0.023)
    for z in [-0.977, 1.032]:
        for s in [-1, 1]:
            fleet.wheel(s * 0.604, z, 0.261, 0.083, 1, False, True)


def cab():
    with node("Cab"):
        # Front panel below the cowl, heel board and outer door stampings.
        box("Paint", 0, 0.812, 1.544, 1.434, 0.477, 0.19, 0.065)
        box("Paint", 0, 0.643, 0.99, 1.396, 0.114, 1.24, 0.045)
        box("Gasket", 0, 0.563, 1.519, 1.179, 0.489, 0.121, 0.034)
        box("Paint", 0, 0.406, 1.547, 1.452, 0.314, 0.25, 0.055)
        box("Gasket", 0, 0.41, 1.654, 1.042, 0.198, 0.052, 0.026)
        for j in [-1, 0, 1]:
            box("Barrel", 0, 0.398 + j * 0.052, 1.683, 0.918, 0.014, 0.023, 0.006)
        box("Gasket", 0, 0.783, 1.649, 0.747, 0.192, 0.038, 0.016)
        for i in range(3):
            box("Alloy", 0, 0.72 + i * 0.066, 1.672, 0.721, 0.016, 0.018, 0.005)
        # Blank yellow plates, recessed screw heads and a two-piece air inlet.
        for s in [-1, 1]:
            box("Paint", s * 0.685, 0.838, 0.94, 0.083, 0.434, 1.205, 0.036)
            box("Gasket", s * 0.727, 1.022, 0.924, 0.018, 0.043, 1.16, 0.008)
            for z in [0.406, 1.393]:
                box("Gasket", s * 0.728, 0.823, z, 0.009, 0.389, 0.009, 0.003)
            box("Gasket", s * 0.731, 0.906, 0.582, 0.015, 0.064, 0.18, 0.007)
            box("Barrel", s * 0.741, 0.916, 0.582, 0.017, 0.02, 0.147, 0.006)
            box("Paint", s * 0.651, 1.366, 0.395, 0.143, 0.817, 0.187, 0.035)
            beam(
                "Paint",
                (s * 0.656, 1.029, 1.554),
                (s * 0.625, 1.749, 1.315),
                0.099,
                0.099,
                0.021,
            )
            beam(
                "Gasket",
                (s * 0.651, 1.045, 1.484),
                (s * 0.628, 1.681, 1.277),
                0.056,
                0.048,
                0.012,
            )
            beam(
                "Paint",
                (s * 0.625, 1.726, 0.369),
                (s * 0.625, 1.72, 1.314),
                0.083,
                0.096,
                0.018,
            )
            # Continuous side glass, single skin. Rounded weather strip.
            p = V(
                [
                    (s * 0.699, 1.04, 0.474),
                    (s * 0.694, 1.04, 1.523),
                    (s * 0.632, 1.696, 1.308),
                    (s * 0.653, 1.696, 0.474),
                ]
            )
            quad("Window", *p)
            tube("Gasket", np.vstack((p, p[:1])), 0.016, 8)
            with pose((s * 0.532, 0.794, 1.639), ry(0.032 * s)):
                box("Gasket", 0, 0, 0, 0.314, 0.213, 0.071, 0.034)
                box("Alloy", 0, 0.008, 0.037, 0.287, 0.182, 0.035, 0.017)
                box("Projector", -0.028 * s, 0.011, 0.057, 0.194, 0.141, 0.022, 0.011)
                box("Indicator", 0.103 * s, 0.01, 0.054, 0.049, 0.151, 0.034, 0.013)
                box("Day running", -0.026 * s, 0.087, 0.062, 0.189, 0.009, 0.011)
                for i in range(-4, 5):
                    box(
                        "Chrome",
                        s * (-0.032 + i * 0.02),
                        0.005,
                        0.068,
                        0.003,
                        0.124,
                        0.003,
                    )
            box("Indicator", s * 0.726, 0.872, 1.363, 0.012, 0.042, 0.101, 0.005)
            beam(
                "Gasket",
                (s * 0.675, 1.108, 1.364),
                (s * 0.831, 1.186, 1.325),
                0.051,
                0.058,
                0.011,
            )
            with pose((s * 0.828, 1.245, 1.348), ry(-s * 0.17)):
                box("Gasket", 0, 0, 0, 0.17, 0.219, 0.102, 0.047)
                box("Chrome", 0, 0.002, -0.048, 0.146, 0.193, 0.012, 0.006)
        # Rear window in the cab wall. Headboard has open slats.
        box("Paint", 0, 0.822, 0.351, 1.42, 0.613, 0.092, 0.033)
        box("Paint", 0, 1.652, 0.352, 1.324, 0.195, 0.082, 0.03)
        for s in [-1, 1]:
            box("Paint", s * 0.557, 1.31, 0.335, 0.14, 0.551, 0.063, 0.012)
        box("Tint", 0, 1.335, 0.349, 1.017, 0.458, 0.008)
        for y in [1.112, 1.552]:
            box("Gasket", 0, y, 0.333, 1.062, 0.024, 0.028, 0.006)
        for x in [-0.499, 0.499]:
            box("Gasket", x, 1.33, 0.333, 0.024, 0.45, 0.028, 0.006)

        # Raked, convex windscreen and twin wipers.
        def windshield(u, t):
            return [
                u * (0.667 - 0.048 * t),
                1.028 + 0.682 * t,
                1.557 - 0.238 * t + 0.051 * (1 - u * u),
            ]

        pane = V(
            [
                [windshield(u, t) for u in np.linspace(-1, 1, 21)]
                for t in np.linspace(0, 1, 8)
            ]
        )
        surface("Window", pane)
        for edge in [pane[0], pane[-1], pane[:, 0], pane[:, -1]]:
            tube("Gasket", edge, 0.024, 9)
        for i in [-0.85, 0.035]:
            arm = V([windshield(i, 0.02), windshield(i + 0.399, 0.123)]) + Z * 0.036
            tube("Gasket", arm, 0.011, 8)
            blade = (
                V([windshield(t, 0.116) for t in np.linspace(i - 0.025, i + 0.786, 12)])
                + Z * 0.028
            )
            tube("Gasket", blade, 0.012, 7)
        box("Paint", 0, 1.773, 0.856, 1.414, 0.111, 1.141, 0.05)
        box("Ivory", 0, 1.717, 0.856, 1.307, 0.03, 1.05, 0.012)
        for x in [-0.656, 0.656]:
            box("Paint", x, 1.817, 0.864, 0.036, 0.041, 1.079, 0.014)
        for i in range(-2, 3):
            box("Paint", i * 0.209, 1.82, 0.794, 0.108, 0.028, 0.791, 0.012)


def deck():
    with node("FlatBed"):
        box("Paint", 0, 0.647, -0.672, 1.464, 0.107, 1.969, 0.016)
        for i in range(-6, 7):
            box("Paint", i * 0.102, 0.705, -0.671, 0.051, 0.014, 1.779, 0.005)
        # Fold-down pressed side gates, rope hooks, latches and galvanized hinge pins.
        for s in [-1, 1]:
            x = s * 0.711
            box("Paint", x, 0.856, -0.661, 0.039, 0.328, 1.913, 0.011)
            for y in [0.728, 0.879, 1.011]:
                box("Paint", x, y, -0.663, 0.059, 0.047, 1.928, 0.012)
            for z in np.linspace(-1.512, 0.176, 4):
                box("Paint", x, 0.855, z, 0.058, 0.29, 0.056, 0.007)
                box("Paint", x, 0.685, z, 0.049, 0.098, 0.067, 0.01)
                tube(
                    "Barrel",
                    [(s * 0.739, 0.671, z - 0.06), (s * 0.739, 0.671, z + 0.06)],
                    0.014,
                    9,
                )
                tube(
                    "Alloy",
                    [
                        (x, 0.665, z - 0.129),
                        (x, 0.589, z - 0.129),
                        (x + s * 0.025, 0.576, z - 0.129),
                    ],
                    0.007,
                    6,
                )
            for z in [-1.56, 0.207]:
                box("Barrel", s * 0.742, 0.971, z, 0.016, 0.075, 0.047, 0.006)
                box("Alloy", s * 0.752, 0.942, z, 0.01, 0.097, 0.023, 0.004)
            # Open headboard protects the cabin behind the bench.
            box("Paint", s * 0.678, 1.239, 0.269, 0.064, 1.063, 0.049, 0.009)
            for y in [1.215, 1.407, 1.597]:
                box("Gasket", s * 0.674, y, 0.244, 0.066, 0.062, 0.04, 0.008)
        for y in [1.056, 1.248, 1.497, 1.74]:
            box("Paint", 0, y, 0.258, 1.389, 0.043, 0.044, 0.007)
        for z in [0.253, -1.639]:
            box("Paint", 0, 0.86, z, 1.424, 0.334, 0.047, 0.014)
            for y in [0.721, 0.856, 1.013]:
                box("Paint", 0, y, z, 1.446, 0.042, 0.068, 0.007)
        box("Gasket", 0, 0.498, -1.54, 1.368, 0.201, 0.101, 0.016)
        for s in [-1, 1]:
            box("Paint", s * 0.541, 0.873, -1.654, 0.065, 0.269, 0.047, 0.008)
            tube(
                "Barrel",
                [(s * 0.387, 0.684, -1.665), (s * 0.514, 0.684, -1.665)],
                0.018,
                10,
            )
            box("Stop", s * 0.459, 0.513, -1.606, 0.324, 0.147, 0.053, 0.018)
            box("Brake strip", s * 0.436, 0.528, -1.634, 0.17, 0.056, 0.01, 0.004)
            box("Indicator", s * 0.604, 0.514, -1.637, 0.091, 0.139, 0.017, 0.008)
            box("Alloy", s * 0.191, 0.363, -1.563, 0.092, 0.046, 0.181, 0.009)
        box("Stop", 0, 1.69, 0.274, 0.31, 0.052, 0.041, 0.009)
        box("Brake strip", 0, 1.69, 0.251, 0.261, 0.029, 0.007)
    mat("Blank", "ffd044", 0.38, 0.06)
    with node("Plates"):
        for s in [-1, 1]:
            with pose(
                (0, 0.432 if s < 0 else 0.404, s * (1.616 if s < 0 else 1.689)),
                ry(0 if s > 0 else pi),
            ):
                box("Gasket", 0, 0, 0, 0.343, 0.179, 0.019, 0.009)
                box("Blank", 0, 0, 0.01, 0.323, 0.161, 0.009, 0.004)
                for x in [-0.107, 0.107]:
                    tube("Alloy", [(x, 0.054, 0.012), (x, 0.054, 0.018)], 0.006, 8)


def flatbed():
    key = "kei_truck"
    fleet.materials(models[key][1], False)
    cabin(key, 0.737, 1.817)
    chassis()
    cab()
    deck()
    assets.save(
        key,
        dict(
            **metadata(key),
            size=[1.475, 1.837, 3.39],
            radius=0.261,
            axles=[-0.977, 1.032],
            deck=[1.385, 1.87],
            sides=0.328,
        ),
        36,
    )


if __name__ == "__main__":
    passengers()
    flatbed()
