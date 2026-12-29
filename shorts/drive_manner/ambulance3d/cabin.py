"""Right-hand-drive cab, occupant coordinates, door cards and a closed ambulance bay."""

from math import cos, pi, sin

from body import AXLES, PIVOT, RADIUS, SIDES, TRACK, flank, rear
from geometry import (
    axes,
    box,
    car,
    disc,
    front,
    part,
    pipe,
    rr,
    seq,
    side,
    slab,
    top,
    tube,
)

SX = 0.454
SEAT_Y = 0.981
SEAT_Z = 1.338
DASHZ = 1.824
FLOOR = 0.547
STEER = (-SX, 1.335, DASHZ)
ANGLE = 0.442
WHEEL = 0.187


def seats_data(wheels):
    return {
        "size_m": [1.9, 2.5, 5.6],
        "body_width_excludes_mirrors": True,
        "floor_y": FLOOR,
        "driver_hip": [-SX, SEAT_Y, SEAT_Z],
        "passenger_hip": [SX, SEAT_Y, SEAT_Z],
        "seats": [
            {
                "row": 1,
                "node": "Seat_" + k,
                "position": "driver" if s < 0 else "passenger",
                "hip": [s * SX, SEAT_Y, SEAT_Z],
                "cushion_top": [s * SX, 0.89, 1.398],
            }
            for s, k in SIDES
        ],
        "steering_center": list(STEER),
        "steering_axis": [0, -sin(ANGLE), cos(ANGLE)],
        "steering_node": "SteeringWheel",
        "steering_radius": WHEEL,
        "driver_door": {
            "node": "Door_R",
            "axis": [0, 1, 0],
            "pivot": [-0.922, 0.31, PIVOT],
            "open_degrees": 58,
        },
        "wheels": {
            "radius": RADIUS,
            "spin_nodes": wheels,
            "axles": list(AXLES),
            "track": 2 * TRACK,
            "centers": {
                ("F" if a > 0 else "R") + k: [s * TRACK, RADIUS, a] for s, k in SIDES for a in AXLES
            },
        },
    }


def seat(s, k):
    x = s * SX
    part("Seat_" + k, (x, SEAT_Y, SEAT_Z))
    # Sculpted pad over the engine cover.
    box("Seal", (x, 0.746, 1.419), (0.512, 0.155, 0.487), 0.045)
    box("Leather", (x, 0.811, 1.429), (0.525, 0.121, 0.526), 0.046, 4)
    box("Fabric", (x, 0.865, 1.429), (0.367, 0.05, 0.461), 0.021)
    back = axes((x, 1.193, 1.176), v=(0, 1, -0.155), d=(0, 0.155, 1))
    slab("Leather", back, 0, 0, 0, 0.512, 0.649, 0.138, 0.078, 0.054, 5)
    slab("Fabric", back, 0, 0.001, 0.065, 0.367, 0.492, 0.044, 0.053, 0.021)
    for i in range(4):
        t = -0.163 + i * 0.107
        pipe("Leather", back, [(-0.16, t), (-0.1, t - 0.01), (0.1, t - 0.01), (0.16, t)], 0.0027, 5, 0.087)
    for a in (-1, 1):
        slab("Leather", back, a * 0.205, -0.017, 0.049, 0.091, 0.513, 0.119, 0.042, 0.039)
        pipe("Stitch", back, [(a * 0.183, v) for v in (-0.218, -0.125, 0.132, 0.192)], 0.0021, 5, 0.105)
        slab("Leather", top, x + a * 0.215, 1.417, 0.875, 0.079, 0.45, 0.079, 0.036, 0.029)
        tube("Chrome", [(x + a * 0.072, 1.478, 1.123), (x + a * 0.072, 1.613, 1.123)], 0.01, 9)
    slab("Leather", back, 0, 0.479, 0.014, 0.297, 0.247, 0.165, 0.064, 0.051, 6)
    slab("Fabric", back, 0, 0.479, 0.086, 0.243, 0.203, 0.041, 0.058, 0.019, 5)
    pipe("Stitch", back, rr(0, 0.479, 0.267, 0.216, 0.057, 5), 0.0021, 5, 0.09, True)
    # Parked seat belt, D ring and catch.
    xf = s * 0.791
    tube("Seal", [(xf, 0.764, 1.064), (xf, 1.706, 1.025)], 0.022, 6)
    box("Gasket", (xf, 1.655, 1.045), (0.064, 0.113, 0.048), 0.018)
    box("Alloy", (xf, 1.645, 1.075), (0.048, 0.013, 0.019), 0.004)
    box("Gasket", (s * 0.168, 0.921, 1.354), (0.049, 0.097, 0.074), 0.013)
    box("Stripe", (s * 0.168, 0.97, 1.354), (0.035, 0.017, 0.049), 0.006)


def floor_panel(mat, center, size, axle, radius):
    # Keep the rotating tyre volume clear while carrying the full-width floor
    # right up to the fixed wheel boxes on both sides.
    _, y, z = center
    w, h, length = size
    box(mat, (0, y, z), (1.33, h, length), radius)
    for a, b in ((z - length / 2, axle - 0.396), (axle + 0.396, z + length / 2)):
        if b - a < 0.015:
            continue
        for s, k in SIDES:
            box(mat, (s * (w / 4 + 0.323), y, (a + b) / 2), (w / 2 - 0.646, h, b - a), min(radius, 0.012))


def cockpit():
    part("Cockpit")
    floor_panel("Dashboard", (0, 0.47, 1.52), (1.73, 0.152, 1.625), AXLES[1], 0.018)
    floor_panel("Seal", (0, 0.607, 1.457), (1.673, 0.172, 0.751), AXLES[1], 0.023)
    box("Dashboard", (0, 0.643, 2.29), (1.71, 0.22, 0.216), 0.02)
    box("Dashboard", (0, 0.967, 2.213), (1.672, 0.531, 0.47), 0.078)
    box("Leather", (0, 1.18, 2.213), (1.71, 0.201, 0.472), 0.078)
    box("Seal", (-SX, 1.282, 2.091), (0.542, 0.181, 0.311), 0.079)
    dash = axes((0, 1.122, 1.959), u=(-1, 0, 0), d=(0, 0, -1))
    slab("Graphite", dash, -0.449, -0.027, 0.008, 0.529, 0.216, 0.03, 0.042, 0.014)
    slab("Dashboard", dash, -0.449, -0.026, 0.025, 0.508, 0.182, 0.02, 0.035, 0.006)
    slab("Seal", dash, -0.449, 0.002, 0.039, 0.159, 0.028, 0.019, 0.012, 0.006)
    for a in (-0.748, 0.748):
        slab("Gasket", dash, a, 0.052, 0.023, 0.112, 0.102, 0.041, 0.021, 0.009)
        for j in range(4):
            slab("Satin", dash, a, 0.024 + 0.018 * j, 0.047, 0.095, 0.006, 0.008)
    # Navigation display, dispatch radio, rotary controls, handset and gooseneck mic.
    slab("Obsidian", dash, 0, -0.008, 0.03, 0.312, 0.365, 0.083, 0.03, 0.014)
    slab("Screen", dash, 0, 0.061, 0.076, 0.238, 0.136, 0.01, 0.008, 0.004)
    for i in range(5):
        disc("Satin", dash, (i - 2) * 0.053, -0.126, 0.088, 0.02, 0.037, 16, 0.004)
        disc("Gasket", dash, (i - 2) * 0.053, -0.126, 0.107, 0.015, 0.009, 16)
    for x in (-0.096, -0.047, 0.002, 0.051, 0.1):
        box("Gauge", (-x, 1.076, 1.883), (0.019, 0.009, 0.012))
    slab("Graphite", dash, -0.066, 0.226, 0.013, 0.254, 0.084, 0.154, 0.017, 0.011)
    slab("Screen", dash, -0.08, 0.228, 0.095, 0.148, 0.047, 0.011, 0.007)
    disc("Seal", dash, 0.027, 0.229, 0.101, 0.022, 0.034, 16, 0.006)
    pipe(
        "Seal", dash, [(-0.187, 0.177), (-0.232, 0.237), (-0.231, 0.308), (-0.205, 0.359)], 0.008, 8, 0.063
    )
    slab("Gasket", dash, -0.2, 0.364, 0.065, 0.045, 0.075, 0.038, 0.018, 0.012)
    for j in range(5):
        slab("Satin", dash, -0.2, 0.349 + 0.008 * j, 0.086, 0.029, 0.002, 0.005)
    # Two dials, with physical tick marks only.
    for x in (SX - 0.092, SX + 0.092):
        disc("Alloy", dash, x, 0.152, 0.042, 0.079, 0.049, 36, 0.007)
        disc("Intake", dash, x, 0.152, 0.068, 0.072, 0.01, 36)
        for a in seq(-0.24 * pi, 1.24 * pi, 18):
            pipe(
                "Gauge",
                dash,
                [(x + r * cos(a), 0.152 + r * sin(a)) for r in (0.057, 0.065)],
                0.0018,
                4,
                0.075,
            )
        pipe("Reflector", dash, [(x, 0.152), (x - 0.043, 0.184)], 0.0027, 5, 0.078)
    for x in (-0.347, -0.499):
        box("Gasket", (x, 0.652, 2.076), (0.084, 0.115, 0.041), 0.016)
    part("SteeringWheel", STEER)
    wheel = axes(STEER, v=(0, cos(ANGLE), sin(ANGLE)), d=(0, -sin(ANGLE), cos(ANGLE)))
    tube("Leather", [wheel(WHEEL * cos(t), WHEEL * sin(t), 0) for t in seq(0, 2 * pi, 56)], 0.019, 10, True)
    disc("Seal", wheel, 0, 0, 0.103, 0.048, 0.217, 24)
    slab("Gasket", wheel, 0, 0, -0.004, 0.148, 0.132, 0.087, 0.044, 0.024)
    slab("Leather", wheel, 0, 0, -0.046, 0.135, 0.112, 0.018, 0.039, 0.007)
    for a in (-1, 1):
        pipe("Gasket", wheel, [(0, 0), (0.124 * a, 0.007), (0.18 * a, 0.032)], 0.023, 8)
        pipe("Alloy", wheel, [(0.067 * a, -0.013), (0.16 * a, 0.003)], 0.006, 6, -0.015)
    pipe("Graphite", wheel, [(0, -0.038), (0, -0.178)], 0.023, 9)
    # Centre mirror and short sun visors.
    part("Cabin")
    tube("Gasket", [(0, 1.966, 2.003), (0, 1.884, 1.928)], 0.018, 9)
    box("Seal", (0, 1.859, 1.904), (0.279, 0.089, 0.046), 0.022)
    box("Mirror", (0, 1.859, 1.879), (0.252, 0.072, 0.012), 0.005)
    box("Liner", (0, 2.077, 1.384), (1.62, 0.089, 0.858), 0.037)
    for s, k in SIDES:
        box("Liner", (s * 0.465, 1.999, 1.844), (0.476, 0.055, 0.179), 0.02)
        for z in (1.345, 2.027):
            box("Liner", (s * 0.795, 1.974, z - 0.211), (0.064, 0.069, 0.204), 0.021)
        part("Door_" + k)
        f = flank(s)
        slab("Dashboard", f, 1.571, 0.951, -0.055, 1.143, 0.39, 0.074, 0.038, 0.031, nv=6)
        slab("Leather", f, 1.571, 1.083, -0.085, 1.136, 0.144, 0.069, 0.027, 0.02)
        slab("Seal", f, 1.584, 0.99, -0.123, 0.566, 0.091, 0.102, 0.039, 0.032)
        slab("Alloy", f, 1.835, 1.103, -0.119, 0.135, 0.025, 0.015, 0.011, 0.005)
        part("Cabin")


def bay():
    # Compartment envelope and a partition. The scene calls for no patient.
    part("Cabin")
    floor_panel("Graphite", (0, 0.416, -0.86), (1.782, 0.212, 3.516), AXLES[0], 0.016)
    floor_panel("Liner", (0, 0.538, -0.806), (1.763, 0.035, 3.406), AXLES[0], 0.009)
    box("Medic", (0, 2.172, -0.832), (1.678, 0.092, 3.506), 0.042)
    box("Medic", (0, 1.312, 0.949), (1.691, 1.539, 0.071), 0.024)
    box("Medic", (0, 2.105, 0.934), (1.647, 0.151, 0.124), 0.025)
    aft_wall = axes((0, 1.635, 0.913), d=(0, 0, -1))
    slab("Seal", aft_wall, 0, 0, 0.002, 0.718, 0.454, 0.027, 0.059, 0.01)
    slab("Tint", aft_wall, 0, 0, 0.017, 0.681, 0.417, 0.014, 0.045, 0.005)
    slab("Seal", front, 0, 1.635, 0.987, 0.718, 0.454, 0.031, 0.061, 0.013)
    slab("Tint", front, 0, 1.635, 1.006, 0.681, 0.417, 0.019, 0.045, 0.009)
    for s, k in SIDES:
        box("Medic", (s * 0.777, 0.842, -1.732), (0.216, 0.15, 1.634), 0.031)
        box("Medic", (s * 0.65, 0.69, -1.732), (0.056, 0.316, 1.634), 0.018)
        box("Medic", (s * 0.762, 1.262, -2.5), (0.099, 1.528, 0.082), 0.027)
        part("Slide_" + k)
        slab("Medic", flank(s), 0.117, 0.875, -0.056, 1.612, 0.62, 0.036, 0.021, 0.012, nv=5)
        part("Coachwork")
        slab("Medic", flank(s), -1.602, 1.001, -0.061, 1.728, 0.395, 0.054, 0.017, 0.012, nv=3)
        for z in (-0.823, 0.834):
            pipe(
                "Alloy",
                side(s),
                [(z, 0.985), (z + 0.043, 1.04), (z + 0.043, 1.645), (z, 1.702)],
                0.016,
                9,
                0.73,
            )
    part("Liftgate")
    slab("Medic", rear, 0, 0.869, -0.055, 1.419, 0.65, 0.055, 0.052, 0.021, nu=8)
    part("Cabin")
    for x in (-0.45, 0.45):
        box("Prism", (x, 2.103, -0.801), (0.086, 0.037, 2.53), 0.017)


def fittings():
    """A few elements visible through the open rear and side doors."""
    part("Cabin")
    # Cabinets sit on the right wheel box. The sliding doorway remains unobstructed.
    shelf = axes((-0.531, 1.039, -1.692), u=(0, 0, -1), d=(1, 0, 0))
    slab("Medic", shelf, 0, -0.025, -0.155, 1.455, 0.462, 0.316, 0.044, 0.022)
    slab("Medic", shelf, 0, -0.344, -0.056, 1.455, 0.278, 0.123, 0.019, 0.009)
    slab("Satin", shelf, 0, 0.19, -0.158, 1.474, 0.031, 0.344, 0.013, 0.007)
    slab("Medic", shelf, 0, 0.209, -0.158, 1.474, 0.026, 0.344, 0.012, 0.006)
    for z in (-0.456, 0, 0.456):
        slab("Seal", shelf, z, 0, 0.009, 0.441, 0.312, 0.021, 0.021, 0.006)
        for dy in (-0.075, 0.075):
            slab("Medic", shelf, z, dy, 0.021, 0.428, 0.142, 0.029, 0.016, 0.009)
            slab("Graphite", shelf, z, dy + 0.018, 0.038, 0.177, 0.048, 0.027, 0.014, 0.006)
            slab("Alloy", shelf, z, dy + 0.021, 0.053, 0.157, 0.018, 0.023, 0.008, 0.005)
        slab("Medic", shelf, z, -0.302, 0.008, 0.429, 0.246, 0.031, 0.024, 0.006)
        slab("Alloy", shelf, z, -0.226, 0.029, 0.167, 0.021, 0.027, 0.008, 0.005)
    # Inboard-facing folding bench with a tubular grab rail on the opposite side.
    bench = axes((0.714, 0.932, -1.697), u=(0, 0, 1), d=(-1, 0, 0))
    slab("Satin", bench, 0, -0.099, 0.073, 1.366, 0.073, 0.41, 0.026, 0.014)
    for z in (-0.326, 0.326):
        slab("Fabric", bench, z, -0.021, 0.09, 0.634, 0.108, 0.401, 0.045, 0.034)
        slab("Leather", bench, z, 0.232, -0.031, 0.634, 0.385, 0.129, 0.05, 0.036)
        slab("Fabric", bench, z, 0.223, 0.028, 0.571, 0.316, 0.046, 0.041, 0.016)
        slab("Gasket", bench, z - 0.263, 0.041, 0.108, 0.054, 0.069, 0.052, 0.012, 0.008)
        slab("Stripe", bench, z - 0.263, 0.079, 0.108, 0.042, 0.013, 0.038, 0.005)
    pipe(
        "Alloy", bench, [(-0.713, -0.11), (-0.713, 0.25), (-0.682, 0.274), (-0.614, 0.277)], 0.014, 8, 0.211
    )
    for s, k in SIDES:
        x = s * 0.411
        tube(
            "Alloy",
            [
                (x, 2.144, -2.197),
                (x, 2.033, -2.161),
                (x, 2.01, -2.124),
                (x, 2.01, 0.661),
                (x, 2.033, 0.693),
                (x, 2.144, 0.727),
            ],
            0.016,
            10,
        )
        for z in (-2.197, -0.748, 0.727):
            box("Seal", (x, 2.099, z), (0.052, 0.084, 0.048), 0.008)
        box("Liner", (s * 0.792, 2.101, -0.784), (0.076, 0.177, 3.374), 0.023)
    slab("Seal", top, 0, -2.558, 0.552, 1.445, 0.153, 0.034, 0.023, 0.011)
    slab("Alloy", top, 0, -2.557, 0.578, 1.41, 0.129, 0.023, 0.017, 0.008)
    for z in (-2.591, -2.558, -2.525):
        slab("Graphite", top, 0, z, 0.592, 1.35, 0.012, 0.009, 0.005)
    # Grab and trim for the top-hinged hatch.
    part("Liftgate")
    slab("Seal", rear, 0.361, 0.69, -0.092, 0.278, 0.115, 0.041, 0.027, 0.009)
    pipe("Graphite", rear, [(0.251, 0.676), (0.478, 0.676)], 0.018, 10, -0.12)


def distant_cab():
    part("Cabin")
    box("Dashboard", (0, 1.049, 2.188), (1.597, 0.421, 0.508), 0.046)
    box("Liner", (0, 1.33, 0.949), (1.645, 1.432, 0.074), 0.013)
    box("Tint", (0, 1.56, 0.996), (0.706, 0.428, 0.028), 0.024)
    box("Liner", (0, 2.079, 1.374), (1.594, 0.089, 0.876), 0.037)
    for s, k in SIDES:
        part("Seat_" + k, (s * SX, SEAT_Y, SEAT_Z))
        box("Leather", (s * SX, 1.196, 1.161), (0.48, 0.62, 0.148), 0.046)
        box("Fabric", (s * SX, 1.669, 1.121), (0.289, 0.236, 0.156), 0.041)
        box("Fabric", (s * SX, 0.811, 1.432), (0.512, 0.156, 0.511), 0.04)
    part("SteeringWheel", STEER)
    f = axes(STEER, v=(0, cos(ANGLE), sin(ANGLE)), d=(0, -sin(ANGLE), cos(ANGLE)))
    tube("Leather", [f(WHEEL * cos(t), WHEEL * sin(t), 0) for t in seq(0, 2 * pi, 16)], 0.022, 5, True)
    slab("Gasket", f, 0, 0, 0, 0.352, 0.051, 0.055, 0.019)


def cabin():
    if car.far:
        distant_cab()
        return
    cockpit()
    for s, k in SIDES:
        seat(s, k)
    bay()
    fittings()
