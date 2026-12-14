"""Floor units. Each leaf turns about its actual steel pin in the street-side bearing."""

from math import atan2, cos, pi, sin

import numpy as np

from finish import BAYS, clip, cv2, fb, image
from mesh import (
    V,
    X,
    add,
    box,
    cyl,
    mat,
    mix,
    node,
    plane,
    pose,
    rx,
    ry,
    rz,
    sheet,
    surface,
    unit,
)

CENTRE_Z = 4.8
PIN = (0, 0.034, 0.105)
UP = 0.58


def coatings():
    # Powder film, oxide, exposed steel. Same chip field drives colour, height
    # and roughness so that the scratches glint and go dark as the leaf moves.
    rng = np.random.default_rng(218)
    w, h = 2048, 256
    v, u = np.mgrid[:h, :w].astype("f")

    def noise(s, t=None):
        return fb(rng, w, h, s, t)

    grain = noise(1)
    coarse = noise(14) + 0.72 * noise(46)
    scuff = np.zeros((h, w), "uint8")
    for k in range(190):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        a = rng.normal(1.57, 0.31) if k % 3 else rng.uniform(-pi, pi)
        length = rng.uniform(6, 145)
        for j in range(rng.integers(1, 6)):
            ox, oy = x + rng.normal() * 6, y + rng.normal() * 6
            dx, dy = length * rng.uniform(0.21, 1) * cos(a), length * rng.uniform(0.42, 1) * sin(a)
            cv2.line(
                scuff,
                (round(ox), round(oy)),
                (round(ox + dx), round(oy + dy)),
                int(rng.uniform(70, 250)),
                int(rng.choice([1, 1, 1, 2, 3])),
                cv2.LINE_AA,
            )
    cuts = scuff.astype("f") / 255
    edges = np.maximum(0, 1 - np.minimum(v, h - v) / 9)
    scratch = 1.76 * cuts + 0.48 * edges + 0.19 * coarse + 0.23 * noise(3) + 0.16 * grain
    worn = np.clip((scratch - 0.91) * 3.3, 0, 1)
    rust = np.clip((scratch - 0.76) * 3, 0, 1) - 0.78 * worn
    exposed = 142 + grain * 26 + noise(1, 8) * 11
    paint = 1 + 0.019 * grain + 0.016 * coarse - 0.13 * cuts - 0.09 * edges + 0.018 * noise(4, 24)
    height = noise(2) * 0.037 + grain * 0.024 - 0.54 * worn - cuts * 0.11
    dy, dx = np.gradient(height)
    normal = unit(np.stack([-dx, dy, np.ones_like(dx)], -1))
    micro = image("Enamel chips / normal", clip(normal * 127 + 128), 94)
    arm = image(
        "Enamel chips / orm",
        clip(
            np.stack(
                [248 - 32 * rust, 114 + grain * 11 + coarse * 8 + 57 * rust - 39 * worn, 36 + 203 * worn],
                -1,
            )
        ),
        94,
    )
    for name, color, striped in [
        ("Signal", "ffb711", False),
        ("Stripes", "ffb711", True),
        ("Carriage", "353940", False),
    ]:
        albedo = np.array(list(bytes.fromhex(color))) * paint[..., None]
        if striped:
            mask = ((abs(u - w * 0.5) + v * 0.68 + 156) % 348 < 133) & (v > 8) & (v < h - 9)
            albedo[mask] = paint[mask, None] * [26, 29, 28]
        albedo = mix(albedo, V([104, 69, 40]), rust[..., None])
        albedo = mix(albedo, exposed[..., None] + [15, 13, 10], worn[..., None])
        mat(
            name,
            diff=image(name + " / powder coat", clip(albedo), 95),
            nor=micro,
            arm=arm,
            tile=V([1.29, 0.16125]),
            rough=1,
            metal=1,
            strength=0.83,
            coat=0.11,
            ao=0.85,
        )
    # Separate brushed and rubber finishes for the turned shaft, anti-slip pad
    # and fasteners. A fine anisotropic grain also runs across the meter fascia.
    a = fb(rng, 512, 512, 1) * 3.8 + fb(rng, 512, 512, 58, 1) * 8 + fb(rng, 512, 512, 120, 36) * 3
    mat(
        "Brushed",
        rough=0.375,
        metal=0.81,
        diff=image("Brushed steel", clip(a[..., None] + [188, 190, 192]), 92),
        tile=0.29,
    )
    mat("Tread pad", "1e2122", 0.76, nor="Lime / normal", tile=0.15, strength=0.62)
    mat("Plate zinc", "c1c0b7", 0.32, 0.88)
    mat("Reflector", "ff8118", 0.29, 0.28, em="7d3805", coat=0.26)


def bolt(x, y, z, r=0.011, angle=0):
    """Washer, hex head with turned bevel, and a black recessed hex socket."""
    with pose((x, y, z), ry(angle)):
        cyl("Iron", 0, 0.0005, 0, r * 1.66, 0.0014, 16)
        cyl("Plate zinc", 0, 0.00155, 0, r * 1.43, 0.0016, 16)
        cyl("Brushed", 0, 0.002 + r * 0.31, 0, r, 0.64 * r, 6, b=0.11 * r)
        cyl("Iron", 0, 0.002 + r * 0.644, 0, 0.455 * r, 0.00028, 6)


def ramp(s):
    # Sloped leading edges meeting a flat sole. Extrude with closed end faces.
    shape = V(
        [[0.126, 0.004], [0.126, 0.039], [0.138, 0.042], [0.16, 0.042], [0.245, 0.009], [0.25, 0.004]]
    )
    shape[:, 0] *= s
    for i in range(len(shape) - 1):
        a, h = shape[i]
        b, k = shape[i + 1]
        sheet(
            "Carriage",
            [0, (h + k) / 2, (a + b) / 2],
            X * 1.36 * s,
            [0, h - k, a - b],
            (16, 1),
            offset=(0.57, 0.4 * i + s * 0.05),
        )
    for side in (-1, 1):
        end = np.array([[0.68 * side, y, z] for z, y in shape])
        f = [[0, j, j + 1] for j in range(1, len(shape) - 1)]
        add("Carriage", end, side * X, f if side == s else np.flip(f, 1), shape / 0.18)
    pitch = atan2(0.033, 0.085)
    with pose((0, 0.0255, s * 0.2025), ry(0 if s > 0 else pi) @ rx(pitch)):
        box("Signal", 0, -0.00045, 0, 1.347, 0.003, 0.086, 0.001, step=0.135, off=(0.504, 0.524))
        for x in [-0.624, -0.542, 0.542, 0.624]:
            bolt(x, 0.001, 0, 0.008, x * 31)
        for x in np.linspace(-0.46, 0.46, 25):
            box("Carriage", x, 0.0015, 0, 0.018, 0.003, 0.069)
        for k in (-1, 1):
            box("Tread pad", k * 0.324, 0.002, 0, 0.282, 0.004, 0.077, 0.0015)
            for z in (-0.024, 0, 0.024):
                box("Iron", k * 0.324, 0.004, z, 0.265, 0.0025, 0.007)
        box("Carriage", 0, 0.002, 0, 0.321, 0.004, 0.072, 0.0015)
        plane("Flap warning", 0, 0.0044, 0, 0.30, 0.0575)


def casing(s, i):
    # Cast drive pod with a bolted service cap and a small prismatic reflector.
    with pose((s * 0.806, 0, 0)):
        box("Carriage", 0, 0.018, 0, 0.247, 0.033, 0.459, 0.012, off=(0.25 * i, 0.42))
        box("Signal", 0, 0.046, 0, 0.233, 0.05, 0.34, 0.019, off=(0.23 * i, 0.8 * s))
        for a in [-1, 1]:
            with pose((0, 0.030, a * 0.193), rx(a * 0.495)):
                box("Signal", 0, 0, 0, 0.232, 0.029, 0.122, 0.009, off=(0.19 * i, 0.24 * s))
                box("Iron", 0, 0.014, 0, 0.151, 0.006, 0.031, 0.002)
                box("Reflector", 0, 0.017, 0, 0.136, 0.004, 0.019)
                for k in range(-6, 7):
                    box("Reflector", k * 0.01, 0.019, 0, 0.002, 0.0014, 0.016, c=0.58)
                for k in [-1, 1]:
                    bolt(k * 0.092, 0.014, 0, 0.008, k + a)
        box("Iron", 0, 0.070, 0, 0.195, 0.004, 0.268, 0.002)
        box("Signal", 0, 0.073, 0, 0.189, 0.006, 0.261, 0.003, off=(0.42 * s, 0.22 * i))
        for a in [-1, 1]:
            for b in [-1, 1]:
                bolt(a * 0.074, 0.076, b * 0.105, 0.008, b * i)
        box("Iron", 0, 0.077, -0.013, 0.148, 0.004, 0.123, 0.002)
        plane(f"Bay {i}", 0, 0.0793, -0.013, 0.138, 0.112)
        for k in range(4):
            box("Carriage", 0, 0.077, 0.062 + 0.012 * k, 0.093, 0.004, 0.006)
        # Shaft bushing facing inwards, end lock and retaining washer.
        with pose((s * 0.116, 0.037, 0.076), rz(-s * pi / 2)):
            cyl("Iron", 0, 0.0005, 0, 0.027, 0.005, 20)
            cyl("Brushed", 0, 0.0035, 0, 0.018, 0.004, 20)
            cyl("Zinc", 0, 0.006, 0, 0.012, 0.003, 6)


def blade(i):
    with node(f"Flap_{i}", PIN):
        # Folded tray and lower reinforcing ribs stay rigid with the leaf.
        box("Carriage", 0, 0.001, -0.11, 1.30, 0.017, 0.190, 0.004, step=0.115, off=(0.313 * i, 0.183 * i))
        for x in [-0.57, -0.38, -0.19, 0, 0.19, 0.38, 0.57]:
            box("Brushed", x, -0.009, -0.114, 0.027, 0.007, 0.157, 0.002)
        box("Signal", 0, 0.009, -0.112, 1.293, 0.005, 0.177, 0.002, step=0.095, off=(0.185 * i, 0.82))
        # Mirror the asymmetric abrasion on neighbouring bays, preserving the tape pattern.
        u, v = np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 5))
        surface(
            "Stripes",
            np.stack([(u - 0.5) * 1.282, 0 * v + 0.01165, -0.027 - 0.162 * v], -1),
            np.stack([u if i % 2 else 1 - u, 1 - v], -1),
        )
        box("Plate zinc", 0, 0.008, -0.202, 1.298, 0.009, 0.016, 0.0025)
        box("Tread pad", 0, 0.008, -0.202, 1.266, 0.019, 0.019, 0.005, step=0.097)
        for x in (-0.595, -0.30, 0, 0.30, 0.595):
            cyl("Iron", x, 0.012, -0.174, 0.011, 0.0012, 16)
            cyl("Brushed", x, 0.0129, -0.174, 0.008, 0.0019, 6)
        for x in [-0.622, -0.347, 0, 0.347, 0.622]:
            box("Carriage", x, -0.001, -0.022, 0.067, 0.015, 0.042, 0.003)
            with pose((x, 0, 0), rz(pi / 2)):
                cyl("Brushed", 0, 0, 0, 0.019, 0.068, 16, b=0.001)
                for k in (-1, 1):
                    cyl("Iron", 0, k * 0.026, 0, 0.0193, 0.003, 16)


def unit_at(i, center_x):
    with node(f"Lock_{i}", (center_x, 0, CENTRE_Z)):
        box("Tread pad", 0, 0.003, 0.0, 1.846, 0.006, 0.474, 0.002)
        box("Carriage", 0, 0.009, 0, 1.411, 0.011, 0.337, 0.004, step=0.087)
        for k in range(-6, 7):
            box("Iron", k * 0.102, 0.014, -0.013, 0.086, 0.005, 0.17)
        for s in (-1, 1):
            ramp(s)
            casing(s, i)
            box("Iron", s * 0.67, 0.025, 0, 0.026, 0.037, 0.255, 0.004)
            with pose((s * 0.674, PIN[1], PIN[2]), rz(pi / 2)):
                cyl("Iron", 0, 0, 0, 0.027, 0.031, 20)
                cyl("Plate zinc", 0, 0, 0, 0.022, 0.036, 20)
        with pose(PIN, rz(pi / 2)):
            cyl("Plate zinc", 0, 0, 0, 0.0125, 1.39, 24)
            for x in (-0.495, -0.173, 0.173, 0.495):
                cyl("Carriage", 0, x, 0, 0.017, 0.191, 16)
                for side in (-1, 1):
                    cyl("Brass", 0, x + 0.096 * side, 0, 0.0174, 0.004, 16)
        blade(i)


def locks():
    for i, x in enumerate(BAYS, 1):
        unit_at(i, x)
