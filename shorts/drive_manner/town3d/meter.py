"""Parking signs, marker plates and an outdoor cash terminal with an independent LCD."""

from math import cos, pi, sin

import numpy as np

from finish import BAYS
from flap import bolt
from mesh import beam, box, cyl, ell, mat, node, panel, pose, rx, ry, tube

METER = (-8.66, 0, 6.61)
YAW = 0.31
LCD = (0, 1.365, 0.2595)
TARIFF = (0, 2.55, -0.31)
RULES = (1.54, 0.114, 1.08)
RULE_FACE = (0, 1.432, 0.077)
TAG = (0, 0.315, 1.619)
FACE_W = 1.066


def fixtures():
    mat("Park green", "065054", 0.372, 0.15, coat=0.34)
    mat("Park yellow", "ffbe17", 0.38, 0.19, coat=0.22)
    mat("Cabinet", "e6e4da", 0.423, 0.2, nor="Lime / normal", tile=0.28, strength=0.112, coat=0.17)
    mat("Recess", "0b1415", 0.7)
    mat("Button", "f0f1e8", 0.32, 0.12, coat=0.33)
    mat("Indicator green", "3ed7a0", 0.24, em="34ffc6", glow=1.72)
    mat("Tariff light", "f8faf5", 0.33, em="ffeaca", glow=0.43)
    mat("Key rim", "272e31", 0.41, 0.43)


def screw(x, y, z, r=0.005):
    with pose((x, y, z), rx(pi / 2) @ ry((x + y) * 28)):
        cyl("Iron", 0, 0, 0, r * 1.11, 0.0007, 14)
        cyl("Brushed", 0, 0.0006, 0, r, 0.0016, 14)
        for a in (0, pi / 2):
            with pose(r=ry(a)):
                box("Key rim", 0, 0.00143, 0, r * 1.16, 0.0001, r * 0.26)


def rules():
    with node("Rule_sign", RULES):
        for dx in [-0.357, 0.357]:
            box("Cement", dx, 0.055, 0, 0.225, 0.11, 0.251, 0.009)
            box("Zinc", dx, 0.118, 0, 0.173, 0.012, 0.164, 0.002)
            for s in [-1, 1]:
                bolt(dx + 0.056 * s, 0.124, 0.051, 0.008)
            cyl("Zinc", dx, 1.094, 0, 0.026, 2.04, 20)
            cyl("Iron", dx, 0.195, 0, 0.033, 0.146, 18)
            cyl("Brushed", dx, 0.265, 0, 0.034, 0.011, 18)
            for h in [0.85, 1.48, 2.039]:
                cyl("Brushed", dx, h, 0, 0.035, 0.039, 16)
        for h in [0.85, 1.48, 2.039]:
            box("Zinc", 0, h, 0.033, 1.03, 0.035, 0.026, 0.004)
        _, h, z = RULE_FACE
        w = FACE_W
        height = w * 2048 / 1440
        box("Park green", 0, h, 0.059, w + 0.047, height + 0.047, 0.033, 0.009, step=0.16)
        box("Brushed", 0, h, 0.073, w + 0.013, height + 0.013, 0.0065, 0.002)
        panel("Parking rule", 0, h, z, w, height)
        for i in (-1, 1):
            for j in (-1, 1):
                screw(0.51 * i, h + 0.734 * j, z, 0.008)


def tags():
    for i, x in enumerate(BAYS, 1):
        with node(f"Bay_tag_{i}", (x, TAG[1], TAG[2])):
            box("Brushed", 0, 0.12 - TAG[1], -0.037, 0.149, 0.012, 0.111, 0.003)
            for s in (-1, 1):
                bolt(0.054 * s, 0.126 - TAG[1], -0.034, 0.008, s * i)
            cyl("Zinc", 0, (0.176 - TAG[1]) / 2, -0.037, 0.021, TAG[1] - 0.076, 16)
            cyl("Park green", 0, 0.162 - TAG[1], -0.037, 0.026, 0.068, 16)
            box("Brushed", 0, 0, -0.013, 0.312, 0.254, 0.024, 0.006)
            panel(f"Bay {i}", 0, 0, 0, 0.304, 0.247)
            for k in (-1, 1):
                screw(k * 0.128, 0, 0, 0.005)


def beacon():
    with node("Tariff_sign", TARIFF):
        for s in (-1, 1):
            x = 0.423 * s
            box("Brushed", x, -1.413, -0.105, 0.058, 2.05, 0.06, 0.003)
            box("Zinc", x, -2.403, -0.105, 0.131, 0.022, 0.144, 0.003)
            for a in (-1, 1):
                bolt(x + 0.046 * a, -2.392, -0.084, 0.008)
            box("Park green", x, -2.291, -0.105, 0.068, 0.21, 0.068, 0.005)
        for y in (-0.472, 0.472):
            box("Brushed", 0, y, -0.109, 1.375, 0.055, 0.058, 0.004)
        box("Park green", 0, 0, -0.017, 1.478, 1.198, 0.136, 0.018, step=0.16)
        box("Brushed", 0, 0, 0.044, 1.439, 1.158, 0.026, 0.006)
        panel("Parking tariff", 0, 0, 0.058, 1.41, 1.128)
        box("Park green", 0, 0.606, 0, 1.507, 0.033, 0.203, 0.009)
        for k in (-1, 1):
            for j in (-1, 1):
                screw(k * 0.686, j * 0.546, 0.058, 0.008)


def housing():
    # Plinth, rear cable, two steel guards and rain-shedding hood.
    box("Cement", 0, 0.065, -0.094, 1.21, 0.134, 0.883, 0.021, step=0.14)
    for s in [-1, 1]:
        x = s * 0.536
        with pose((x, 0, 0.205)):
            cyl("Iron", 0, 0.145, 0, 0.063, 0.029, 20)
            cyl("Park yellow", 0, 0.489, 0, 0.048, 0.678, 24, b=0.012)
            cyl("Brushed", 0, 0.824, 0, 0.049, 0.021, 24, b=0.006)
            for h in (0.689, 0.756):
                cyl("Rail", 0, h, 0, 0.0486, 0.038, 24)
            for a in range(4):
                bolt(0.049 * cos(a * pi / 2), 0.16, 0.049 * sin(a * pi / 2), 0.008)
        tube(
            "Iron",
            [
                (0.195 * s, 0.15, -0.309),
                (0.195 * s, 0.3, -0.309),
                (0.195 * s, 0.355, -0.29),
                (0.195 * s, 0.371, -0.258),
                (0.195 * s, 0.371, -0.206),
            ],
            0.018,
            12,
        )
    box("Iron", 0, 0.149, 0, 0.661, 0.035, 0.508, 0.008)
    box("Park green", 0, 0.236, 0, 0.595, 0.147, 0.432, 0.009)
    for x in [-0.307, 0.307]:
        for z in [-0.218, 0.218]:
            bolt(x, 0.167, z, 0.012, x + z)
    box("Cabinet", 0, 1.02, 0, 0.613, 1.456, 0.446, 0.017, step=0.119)
    box("Park green", 0, 1.616, 0, 0.622, 0.234, 0.456, 0.014, step=0.083)
    box("Park yellow", 0, 1.536, 0, 0.625, 0.024, 0.459, 0.004)
    box("Park green", 0, 1.754, 0.059, 0.736, 0.073, 0.648, 0.019, step=0.12)
    box("Park yellow", 0, 1.732, 0.066, 0.739, 0.017, 0.645, 0.006)
    box("Key rim", 0, 1.708, 0.243, 0.679, 0.026, 0.241, 0.01)
    box("Brushed", 0, 1.695, 0.323, 0.482, 0.016, 0.04, 0.006)
    box("Tariff light", 0, 1.688, 0.326, 0.453, 0.011, 0.027, 0.004)
    for s in (-1, 1):
        x = s * 0.311
        box("Park green", x, 1.626, 0.185, 0.028, 0.173, 0.296, 0.011)
        beam("Park green", (x, 1.674, 0.356), (x, 1.475, 0.213), 0.032, 0.046, 0.007)
        for k in range(2):
            y = 0.415 + 0.84 * k
            for j in range(10):
                box("Key rim", s * 0.306, y + j * 0.016, -0.019, 0.003, 0.005, 0.198)
                box("Cabinet", s * 0.307, y + 0.005 + j * 0.016, -0.019, 0.009, 0.009, 0.205, 0.003)
        for h in [0.399, 0.79, 1.385]:
            cyl("Brushed", s * 0.293, h, -0.222, 0.011, 0.073, 14)
    box("Recess", 0, 1.627, 0.228, 0.542, 0.124, 0.014, 0.004)
    panel("Meter header", 0, 1.627, 0.2354, 0.527, 0.1054)
    for s in (-1, 1):
        screw(0.253 * s, 1.627, 0.2355)
    box("Recess", 0, 0.463, 0.22, 0.568, 0.325, 0.017, 0.007)
    box("Cabinet", 0, 0.461, 0.231, 0.56, 0.312, 0.014, 0.006, step=0.093)
    panel("Meter name", 0, 0.503, 0.2384, 0.377, 0.058)
    for x in np.linspace(-0.16, 0.16, 23):
        box("Iron", x, 0.377, 0.238, 0.006, 0.039, 0.002)
    # Gasket and fascia, with a separate keyed lower service door.
    box("Recess", 0, 1.073, 0.222, 0.571, 0.884, 0.018, 0.007, step=0.09)
    box("Brushed", 0, 1.074, 0.231, 0.562, 0.875, 0.012, 0.005, step=0.075)
    for s in (-1, 1):
        for y in [0.659, 1.088, 1.488]:
            screw(0.262 * s, y, 0.237, 0.006)
        for h in [0.524, 0.847, 1.365]:
            if s < 0:
                cyl("Brushed", s * 0.285, h, 0.233, 0.01, 0.075, 16)
                cyl("Iron", s * 0.285, h, 0.233, 0.0105, 0.003, 16)
    for h in [0.471, 1.227]:
        with pose((0.245, h, 0.238), rx(pi / 2)):
            cyl("Key rim", 0, 0, 0, 0.019, 0.006, 24)
            cyl("Brushed", 0, 0.003, 0, 0.015, 0.005, 24, b=0.001)
            box("Recess", 0, 0.0057, 0, 0.003, 0.001, 0.016)


def keypad():
    x = -0.123
    box("Key rim", x, 1.013, 0.241, 0.21, 0.235, 0.012, 0.005)
    box("Cabinet", x, 1.013, 0.248, 0.203, 0.228, 0.008, 0.003)
    panel("Meter Number", x, 1.164, 0.238, 0.153, 0.032)
    for j in range(4):
        for k in range(3):
            cx, cy = x + 0.064 * (k - 1), 1.013 + 0.054 * (1.5 - j)
            name = ["Button", "Button", "Button"] if j < 3 else ["Paint", "Button", "Park green"]
            box("Key rim", cx, cy, 0.253, 0.061, 0.051, 0.009, 0.004)
            box(name[k], cx, cy, 0.260, 0.055, 0.046, 0.016, 0.005, c="c64b22" if j == 3 and k == 0 else 1)
            a, b = (k + 0.025) / 3, (j + 0.025) / 4
            e, f = (k + 0.975) / 3, (j + 0.975) / 4
            panel("Meter keys", cx, cy, 0.26825, 0.045, 0.036, uv=((a, f), (e, f), (e, b), (a, b)))
    # Tactile dot on 5.
    ell("Brushed", x, 1.056, 0.2685, 0.002, 0.002, 0.0015, 10, 5)
    for row in range(5):
        for k in range(11):
            with pose((-0.245, row * 0.009 + 1.31 + k * 0.0001, 0.2374), rx(pi / 2)):
                cyl("Recess", k * 0.0048 - 0.0235, 0, 0, 0.0017, 0.001, 8)


def slot(x, y, w, h, z, light=False):
    box("Recess", x, y, z + 0.003, w, h, 0.01, 0.004)
    box("Key rim", x, y, z + 0.012, w - 0.006, h - 0.004, 0.018, 0.006)
    box("Recess", x, y, z + 0.021, w - 0.019, h * 0.39, 0.002)
    for s in (-1, 1):
        box("Brushed", x, y + s * h * 0.236, z + 0.026, w - 0.017, 0.006, 0.011, 0.002)
    box("Key rim", x, y - h * 0.435, z + 0.035, w - 0.012, 0.01, 0.042, 0.004)
    if light:
        box("Indicator green", x, y + h * 0.414, z + 0.022, w - 0.032, 0.003, 0.003)


def operating_panel():
    box("Recess", 0, 1.366, 0.242, 0.44, 0.222, 0.016, 0.006)
    box("Key rim", 0, 1.366, 0.250, 0.434, 0.215, 0.017, 0.008, step=0.07)
    with node("Meter_screen", LCD):
        panel("Meter LCD", 0, 0, 0, 0.403, 0.186)
    box("Key rim", 0, 1.482, 0.258, 0.454, 0.015, 0.056, 0.005)
    for s in (-1, 1):
        box("Key rim", s * 0.220, 1.398, 0.255, 0.012, 0.166, 0.028, 0.004)
    panel("Meter Exit", 0, 1.217, 0.238, 0.308, 0.041)
    keypad()
    # Coin mouth with stepped die-cast cheeks, indicator, and return lever.
    panel("Meter Coin", 0.102, 1.164, 0.238, 0.118, 0.031)
    box("Key rim", 0.07, 1.073, 0.243, 0.115, 0.122, 0.015, 0.006)
    box("Brushed", 0.07, 1.073, 0.256, 0.105, 0.111, 0.016, 0.006)
    with pose((0.07, 1.076, 0.267), rx(pi / 2)):
        cyl("Iron", 0, 0, 0, 0.042, 0.012, 36, b=0.003)
        cyl("Brushed", 0, 0.006, 0, 0.037, 0.008, 36, b=0.002)
        box("Recess", 0, 0.0101, 0, 0.008, 0.003, 0.044, 0.001)
        for s in (-1, 1):
            box("Plate zinc", s * 0.007, 0.012, 0, 0.004, 0.008, 0.048, 0.001)
    with pose((0.188, 1.069, 0.247), rx(pi / 2)):
        cyl("Key rim", 0, 0, 0, 0.04, 0.019, 26, b=0.003)
        cyl("Park yellow", 0, 0.014, 0, 0.032, 0.02, 26, b=0.003)
        box("Signal", 0, 0.026, 0, 0.012, 0.017, 0.057, 0.004)
    box("Indicator green", 0.188, 1.125, 0.24, 0.046, 0.006, 0.005, 0.002)
    panel("Meter Cash", 0.119, 0.995, 0.238, 0.22, 0.031)
    panel("Meter Bills", 0.121, 0.952, 0.238, 0.178, 0.032)
    slot(0.121, 0.89, 0.208, 0.072, 0.238, True)
    box("Iron", 0, 0.831, 0.238, 0.53, 0.002, 0.001)
    panel("Meter Receipt", -0.123, 0.798, 0.238, 0.152, 0.032)
    slot(-0.123, 0.727, 0.20, 0.056, 0.238)
    panel("Meter Change", 0.122, 0.798, 0.238, 0.152, 0.032)
    box("Key rim", 0.123, 0.717, 0.25, 0.224, 0.111, 0.028, 0.01)
    box("Recess", 0.123, 0.72, 0.265, 0.196, 0.075, 0.004, 0.002)
    for s in (-1, 1):
        box("Brushed", 0.123 + 0.099 * s, 0.71, 0.276, 0.008, 0.072, 0.04, 0.003)
    box("Brushed", 0.123, 0.685, 0.281, 0.192, 0.007, 0.047, 0.003)
    box("Key rim", 0.123, 0.693, 0.302, 0.21, 0.029, 0.012, 0.004)
    box("Park yellow", 0.123, 0.706, 0.303, 0.204, 0.006, 0.012, 0.002)
    box("Iron", 0.123, 0.752, 0.278, 0.211, 0.019, 0.031, 0.004)


def install():
    tags()
    with node("Pay_station", METER, ry(YAW)):
        beacon()
        housing()
        operating_panel()
