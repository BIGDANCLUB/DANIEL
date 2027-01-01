"""DM-022 town bus. Author in car coordinates (metres, +Y up, +Z forward)."""

import contextlib
import io
import json
import os
import struct
import sys
import tempfile
from math import cos, pi, sin, tau
from pathlib import Path

# Limit the OpenMP bake even when another shoot is using this host.
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
sys.dont_write_bytecode = True
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE.parent / "cars3d"))
import mesh
import shade
from mesh import (
    X,
    Y,
    Z,
    cap,
    disc,
    ease,
    grid,
    hoop,
    lin,
    mat,
    part,
    pipe,
    rect,
    rot,
    roundloop,
    spin,
    unit,
)

# Chassis and glazing datums. Width includes the two forward outrigger mirrors.
W, F, B = 1.098, 4.335, 4.39
R, TRACK = 0.415, 0.941
AXLES = (2.32, -2.27)
DOORS = [(3.025, 4.015), (-1.08, 0.15)]
SW = np.array([-0.568, 1.345, 3.704])
TILT = 1.17
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


class Bus(mesh.Model):
    def put(self, m, p, f, n=None, uv=None):
        super().put(m, p, f, n)
        if uv is not None:
            bucket = self.parts[self.active][m]
            bucket[-1] = (*bucket[-1][:3], np.asarray(uv).reshape(-1, 2))


scene = mesh.scene = Bus()


def palette():
    mat("Body", "f4f5ed", 0.18, 0.27, 1)
    mat("Roof", "edf1ea", 0.18, 0.31, 0.8)
    mat("Glass", "163139", 0.12, 0.085, 0.6, alpha=0.365)
    mat("Windshield", "142832", 0.08, 0.08, 0.5, alpha=0.253)
    mat("Lens", "b2cde3", 0.13, 0.09, 1, alpha=0.139)
    mat("Projector", "cdefff", 0.54, 0.13, 0.85, glow=0.42)
    mat("LED", "e2f8ff", 0.22, 0.18, glow=0.75)
    mat("Brake", "bb0616", 0.18, 0.2, 0.8)
    mat("Brake strip", "ad0419", 0.13, 0.16)
    mat("Ruby", "760821", 0.2, 0.19, 0.7)
    mat("Indicator", "ee7712", 0.2, 0.15)
    mat("Turn_L", "ff930f", 0.18, 0.17, 0.6)
    mat("Turn_R", "ff930f", 0.18, 0.17, 0.6)
    for name, col, metal, rough in [
        ("Piano", "131d24", 0.29, 0.2),
        ("Graphite", "28323b", 0.43, 0.35),
        ("Seal", "111920", 0.06, 0.53),
        ("Void", "090e15", 0, 0.9),
        ("Rubber", "1e2429", 0, 0.76),
        ("Sidewall", "272c32", 0, 0.61),
        ("Tread", "292d32", 0, 0.71),
        ("Well", "10151a", 0, 0.85),
        ("Chrome", "edf4fa", 1, 0.11),
        ("Machine", "c3cbd1", 0.82, 0.27),
        ("Satin", "89929a", 0.68, 0.33),
        ("Mirror", "bacbd4", 1, 0.08),
        ("Lamp shell", "22282f", 0.46, 0.22),
        ("Crystal", "d8efff", 0.54, 0.19),
        ("Trim", "374854", 0.07, 0.58),
        ("Liner", "b9c6bf", 0, 0.7),
        ("Fabric", "296188", 0, 0.84),
        ("Hide", "1c394e", 0, 0.59),
        ("Rail", "ffaf36", 0.13, 0.33),
        ("Handle", "fff7d9", 0, 0.54),
        ("Coat", "213344", 0, 0.81),
        ("Jacket", "493946", 0, 0.8),
        ("Hair", "1c1c23", 0, 0.81),
        ("Skin", "936957", 0, 0.78),
        ("Cuff", "d4d8d3", 0.02, 0.71),
        ("Plate", "ffffff", 0.08, 0.39),
        ("Destination", "ffffff", 0, 0.78),
        ("Entry", "ffffff", 0, 0.65),
        ("Exit", "ffffff", 0, 0.65),
    ]:
        mat(name, col, metal, rough)
    # Let applyCarLook tint the sheet metal independently of the printed bands.
    mat("Jade", "008562", 0.23, 0.265, 0.74)
    mat("Leaf", "91d452", 0.14, 0.26, 0.65)


def box(m, p, size, r=0, rotation=None, n=1):
    mesh.box(m, p, size, r, rotation, n)


def oval(m, p, size, rotation=None):
    mesh.ball(m, p, size, rotation, n=16, l=9)


def slab(m, p, u, v, w, h, r, depth, bevel=0.002, n=4):
    """Extrude a rounded face. p is the centre of its visible surface."""
    a = np.cross(u, v)
    b = min(bevel, depth * 0.45, r * 0.85)
    rows = []
    for inset, d in [(b, -depth), (0, -depth + b), (0, -b), (b, 0)] if b else [(0, -depth), (0, 0)]:
        q = rect(w - 2 * inset, h - 2 * inset, r - inset, n)
        rows.append(p + a * d + q[:, :1] * u + q[:, 1:] * v)
    grid(m, rows)
    cap(m, rows[0][::-1])
    cap(m, rows[-1])


def frame(m, p, u, v, w, h, r, border, depth=0.015):
    """A gasket with an open centre, including its inside return."""
    a = np.cross(u, v)
    rows = []
    for inset, d in [
        (0, -depth),
        (0, -0.003),
        (0.003, 0),
        (border - 0.003, 0),
        (border, -0.003),
        (border, -depth),
        (0, -depth),
    ]:
        q = rect(w - 2 * inset, h - 2 * inset, max(0.002, r - inset), 6)
        rows.append(p + a * d + q[:, :1] * u + q[:, 1:] * v)
    grid(m, rows)


def label(m, p, u, v, w, h):
    active = scene.active
    part("Signs", parent="Car")
    grid(
        m,
        [[p + u * w * i + v * h * j for i in [-0.5, 0.5]] for j in [-0.5, 0.5]],
        uv=[(0, 0), (1, 0), (0, 1), (1, 1)],
    )
    part(active)


def artwork():
    def glyph(im, text, area, color):
        f = ImageFont.truetype(FONT, 200)
        mask = Image.new("L", (220 * len(text), 270))
        ImageDraw.Draw(mask).text((0, -14), text, font=f, fill=255)
        x, y, w, h = area
        mask = mask.crop(mask.getbbox()).resize((w, h), Image.Resampling.LANCZOS)
        im.paste(color, (x, y, x + w, y + h), mask)

    # The main sign is shared by both faces. Bright glyphs on a dim pixel grid.
    sign = Image.new("RGB", (1536, 224), "#0c1319")
    glyph(sign, "ひなた町", (58, 44, 653, 137), "#ffb438")
    glyph(sign, "経由", (762, 68, 210, 93), "#ffbd42")
    glyph(sign, "駅前", (1051, 22, 428, 179), "#ffce53")
    draw = ImageDraw.Draw(sign)
    draw.rounded_rectangle((734, 41, 1001, 182), 18, outline="#bb7923", width=5)
    pix = np.array(sign)
    pix[::7] = pix[::7] * 0.49
    pix[:, ::7] = pix[:, ::7] * 0.49
    plate = Image.new("RGB", (768, 384), "#095042")
    d = ImageDraw.Draw(plate)
    d.rounded_rectangle((6, 6, 761, 377), 24, outline="#edf5dd", width=6)
    glyph(plate, "か", (49, 160, 114, 106), "#fffff6")
    glyph(plate, "13-57", (200, 92, 507, 224), "#fffff6")
    images = {"Destination": Image.fromarray(pix), "Plate": plate}
    for name, text in [("Entry", "入口"), ("Exit", "出口")]:
        im = Image.new("RGB", (320, 154), "#13262c")
        glyph(im, text, (42, 25, 236, 103), "#faffef")
        images[name] = im
    return images


def body():
    part("Shell", parent="Car")
    box("Well", (0, 0.36, 0), (0.982, 0.32, 8.47), 0.06)
    box("Trim", (0, 0.526, -0.03), (0.99, 0.085, 8.52), 0.022)
    # Leave the full swept volume of the front pair and the paired rear tyres clear.
    for s in [-1, 1]:
        for a, b in [(-4.315, -2.784), (-1.756, 1.806), (2.834, 4.237)]:
            box("Trim", (s * 0.771, 0.526, (a + b) / 2), (0.574, 0.085, b - a), 0.017)
        for z, x in zip(AXLES, [0.615, 0.498]):
            box("Well", (s * x, 0.578, z), (0.021, 0.68, 1.027))
            box("Well", (s * 0.777, 0.9, z), (0.587, 0.126, 1.031), 0.025)
    for z in AXLES:
        disc("Well", (0, R, z), X, 0.089, 1.81, 20)
        for s in [-1, 1]:
            box("Well", (s * 0.864, 0.925, z), (0.416, 0.074, 1.12), 0.026)
            box("Trim", (s * 0.866, 0.934, z), (0.44, 0.121, 1.061), 0.06)
            box("Rubber", (s * 0.925, 0.29, z - 0.574), (0.318, 0.337, 0.033), 0.012)
    for s in [-1, 1]:
        side(s)
    for sign, end in [(1, F), (-1, B)]:
        # The front glass leans back. Corners draw inward to meet its rake.
        r = 0.218
        span = W - r
        for s in [-1, 1]:
            sill = 1.326 if sign < 0 else 1.036
            for m, ys in [("Body", [0.246, sill]), ("Piano", [sill, 1.424, 2.32, 2.601])]:
                rows = []
                for y in ys:
                    f = end - (max(0, y - 1.036) * 0.092 if sign == 1 else 0)
                    rows.append(
                        [
                            (s * (span + r * cos(t)), y, sign * (end - r + (f - end + r) * sin(t)))
                            for t in lin(0, pi / 2, 14)
                        ]
                    )
                grid(m, rows)
            z = sign * (end - r)
            a = 4.015 if sign == 1 else 4.09
            box(
                "Body",
                (s * (W - 0.034), (0.246 + sill) / 2, (z + sign * a) / 2),
                (0.068, sill - 0.246, abs(z) - a + 0.002),
            )
            box(
                "Piano",
                (s * (W - 0.035), (sill + 2.6) / 2, (z + sign * a) / 2),
                (0.07, 2.6 - sill, abs(z) - a + 0.002),
            )
            # continue the belt around the corners
            for m, y1, y2 in belts(4 * sign):
                grid(
                    m,
                    [
                        [
                            (s * (span + (r + 0.003) * cos(t)), y, sign * (end - r + (r + 0.003) * sin(t)))
                            for t in lin(0, pi / 2, 14)
                        ]
                        for y in [y1, y2]
                    ],
                )
                box(m, (s * (W + 0.0015), (y1 + y2) / 2, (z + sign * a) / 2), (0.003, y2 - y1, abs(z) - a))
        box("Body", (0, 0.64, sign * (end - 0.045)), (2 * span, 0.788, 0.09))
        if sign < 0:
            box("Body", (0, 1.18, -B + 0.019), (2 * span, 0.292, 0.038))
        for m, y1, y2 in belts(4 * sign):
            box(m, (0, (y1 + y2) / 2, sign * (end + 0.0015)), (2 * span, y2 - y1, 0.003))
        # Soft wraparound impact bar with a separate replaceable rub strip.
        slab("Graphite", (0, 0.356, sign * 4.488), sign * X, Y, 2.156, 0.198, 0.074, 0.236, 0.029, 8)
        slab("Body", (0, 0.455, sign * 4.478), sign * X, Y, 2.171, 0.15, 0.058, 0.236, 0.028, 8)
        slab("Seal", (0, 0.323, sign * 4.5), sign * X, Y, 2.00, 0.032, 0.015, 0.01)
        for s in [-1, 1]:
            # Bumper lamp set in a dark oval cup and two flush towing covers.
            slab("Seal", (s * 0.892, 0.388, sign * 4.496), sign * X, Y, 0.208, 0.087, 0.041, 0.036)
            slab(
                "Crystal" if sign == 1 else "Ruby",
                (s * 0.892, 0.389, sign * 4.5),
                sign * X,
                Y,
                0.163,
                0.043,
                0.021,
                0.014,
            )
            frame(
                "Graphite", (s * 0.558, 0.483, sign * 4.481), sign * X, Y, 0.116, 0.048, 0.021, 0.008, 0.012
            )
        slab("Piano", (0, 0.676, sign * (end + 0.049)), sign * X, Y, 0.512, 0.273, 0.034, 0.059, 0.009)
        slab("Chrome", (0, 0.676, sign * (end + 0.055)), sign * X, Y, 0.477, 0.247, 0.022, 0.018)
        label("Plate", (0, 0.676, sign * (end + 0.058)), sign * X, Y, 0.462, 0.231)
        for s in [-1, 1]:
            disc("Satin", (s * 0.156, 0.76, sign * (end + 0.06)), Z, 0.009, 0.007, 12)
    roof()


def belts(z):
    # Two unequal flowing lines rise separately at the rear of the saloon.
    t = ease((-z - 1.08) / 1.21)
    k = ease((-z - 1.23) / 1.13)
    return [("Jade", 0.794 + 0.176 * k, 0.961 + 0.148 * t), ("Leaf", 0.984 + 0.147 * t, 1.014 + 0.147 * t)]


def side(s):
    # Open arches, including wheel-well lining and a rolled outer edge.
    u = -s * Z
    for z in AXLES:
        path = (
            [(-0.514, 0.246)]
            + [(0.514 * cos(a), R + 0.514 * sin(a)) for a in lin(pi, 0, 34)]
            + [(0.514, 0.246)]
        )
        grid(
            "Body",
            [[(s * W, y, z + t) for t, y in path[1:-1]], [(s * W, 1.21, z + t) for t, y in path[1:-1]]],
        )
        # Start the return just inside the cut edge so it covers the metal end grain.
        grid("Well", [[(s * d, y, z + t * 0.996) for t, y in path] for d in [0.49, W + 0.001]])
        for m, profile in [
            ("Seal", [(0.497, W - 0.029), (0.499, W + 0.004), (0.509, W + 0.012), (0.537, W + 0.011)]),
            ("Body", [(0.536, W + 0.011), (0.544, W + 0.008), (0.55, W)]),
        ]:
            grid(
                m,
                [
                    [(s * d, 0.235, z - r)]
                    + [(s * d, R + r * sin(a), z + r * cos(a)) for a in lin(pi, 0, 36)]
                    + [(s * d, 0.246, z + r)]
                    for r, d in profile
                ],
            )
    gaps = [(z - 0.514, z + 0.514) for z in AXLES]
    if s > 0:
        gaps += DOORS
    start = -4.09
    for a, b in sorted(gaps) + [(4.015, 4.015)]:
        if a > start:
            box("Body", (s * (W - 0.042), 0.728, (start + a) / 2), (0.084, 0.964, a - start))
            box("Graphite", (s * (W - 0.003), 0.266, (start + a) / 2), (0.019, 0.045, a - start))
            box("Jade", (s * W, 0.319, (start + a) / 2), (0.007, 0.038, a - start))
        start = b
    for a, b in [(-4.09, -1.08), (0.15, 3.025)] if s > 0 else [(-4.09, 4.015)]:
        # Clip paint to the same arch profile as the metal.
        for j, m in enumerate(["Jade", "Leaf"]):
            rows = []
            for z in lin(a, b, round((b - a) * 40)):
                _, lo, hi = belts(z)[j]
                dz = min(abs(z - q) for q in AXLES)
                y = R + max(0, 0.525**2 - dz * dz) ** 0.5
                rows.append([(s * (W + 0.003), max(y, h), z) for h in [lo, hi]])
            grid(m, rows)
        box("Piano", (s * (W - 0.027), 1.236, (a + b) / 2), (0.079, 0.089, b - a))
        box("Machine", (s * (W + 0.012), 1.204, (a + b) / 2), (0.009, 0.014, b - a))
    # Service covers, quarter-turn locks and orange side repeaters.
    for z, width in [(-3.47, 1.02), (1.01, 1.304)] + ([] if s > 0 else [(-0.735, 1.396)]):
        frame("Graphite", (s * (W + 0.002), 0.554, z), u, Y, width, 0.38, 0.03, 0.008, 0.006)
        for t in [-1, 1]:
            disc("Machine", (s * (W + 0.006), 0.694, z + t * (width / 2 - 0.095)), X, 0.018, 0.009, 12)
            box("Seal", (s * (W + 0.012), 0.694, z + t * (width / 2 - 0.095)), (0.004, 0.005, 0.019))
    for z in [-3.921, -1.535, 1.581, 2.936]:
        slab("Graphite", (s * (W + 0.014), 0.446, z), u, Y, 0.127, 0.067, 0.022, 0.025)
        part("Fascia", parent="Car")
        slab("Indicator", (s * (W + 0.019), 0.446, z), u, Y, 0.102, 0.045, 0.016, 0.012)
        part("Shell")
    bounds = [(-4.09, -2.605), (-2.605, -1.08), (0.15, 1.588), (1.588, 3.025)]
    if s < 0:
        bounds += [(-1.08, 0.15), (3.025, 4.015)]
    for a, b in bounds:
        z = (a + b) / 2
        h = 1.342
        y = 1.901
        p = np.array([s * W, y, z])
        frame("Piano", p, u, Y, b - a + 0.001, h, 0.097, 0.075, 0.083)
        frame("Seal", p + s * 0.008 * X, u, Y, b - a - 0.109, h - 0.118, 0.06, 0.023, 0.033)
        q = rect(b - a - 0.138, h - 0.146, 0.047, 6)
        cap("Glass", p - 0.009 * s * X + q[:, :1] * u + q[:, 1:] * Y)
        # Piers close the rounded joins and house the sliding vent catch.
        for end in [a, b]:
            box("Piano", (s * (W - 0.041), y, end + (0.032 if end == a else -0.032)), (0.079, h, 0.064))
        if s > 0 and a == 1.588:
            slab("Piano", (W + 0.015, 2.327, z), u, Y, b - a - 0.074, 0.284, 0.028, 0.091)
            label("Destination", (W + 0.018, 2.327, z), u, Y, 1.277, 0.196)
        else:
            box("Graphite", (s * (W - 0.002), 2.181, z), (0.026, 0.039, b - a - 0.1))
            box("Satin", (s * (W + 0.012), 2.193, z), (0.006, 0.007, b - a - 0.103))
            box("Seal", (s * (W - 0.002), 2.338, z + 0.074), (0.024, 0.286, 0.031))
            box("Machine", (s * (W + 0.012), 2.218, z + 0.074), (0.014, 0.044, 0.066), 0.004)
        # Inner passenger guard, visible through each pane.
        if b < 3.1:
            pipe("Satin", [(s * 1.046, 1.432, a), (s * 1.046, 1.432, b)], 0.013)
            for t in [a + 0.061, b - 0.061]:
                disc("Graphite", (s * 1.046, 1.432, t), Z, 0.022, 0.04, 10)
    if s > 0:
        for i, (a, b) in enumerate(DOORS):
            door(i, a, b)
        part("Shell")


def door(i, a, b):
    name = ["FrontDoor", "MiddleDoor"][i]
    part(name, parent="Car")
    z = (a + b) / 2
    width = b - a
    frame("Seal", (W + 0.014, 1.411, z), -Z, Y, width, 2.328, 0.069, 0.051, 0.092)
    for k in [-1, 1]:
        c = z + k * (width - 0.086) * 0.25
        w = (width - 0.086) / 2
        frame("Graphite", (W + 0.009, 1.41, c), -Z, Y, w, 2.225, 0.039, 0.037, 0.049)
        for y, h in [(1.771, 1.462), (0.663, 0.674)]:
            frame("Piano", (W + 0.012, y, c), -Z, Y, w - 0.048, h, 0.052, 0.036, 0.045)
            box("Glass", (W - 0.019, y, c), (0.003, h - 0.049, w - 0.101))
        slab("Body", (W + 0.016, 0.961, c), -Z, Y, w - 0.05, 0.35, 0.025, 0.049)
        for m, lo, hi in belts(c):
            lo = max(lo, 0.795)
            if hi > lo:
                box(m, (W + 0.018, (hi + lo) / 2, c), (0.004, hi - lo, w - 0.05))
        # Attach the handle to the centre stile instead of terminating on glass.
        c = z + k * 0.052
        pipe(
            "Rail",
            roundloop(
                [(1.079, 0.565, c), (1.008, 0.642, c), (1.008, 1.495, c), (1.079, 1.584, c)],
                0.039,
                4,
                closed=False,
            ),
            0.019,
        )
        for y0 in [0.565, 1.584]:
            disc("Graphite", (1.079, y0, c), X, 0.036, 0.038, 16)
    box("Seal", (W + 0.017, 1.406, z), (0.02, 2.21, 0.031))
    for d in [-1, 1]:
        for y in [0.477, 1.339, 2.287]:
            t = z + d * (width * 0.5 - 0.043)
            disc("Graphite", (1.114, y, t), Y, 0.017, 0.145, 10)
            disc("Satin", (1.114, y, t), Y, 0.018, 0.015, 10)
    label("Exit" if i == 0 else "Entry", (W + 0.023, 0.962, z + width * 0.232), -Z, Y, 0.242, 0.117)
    box("Machine", (1.021, 0.312, z), (0.231, 0.064, width - 0.082), 0.012)
    box("Rail", (1.14, 0.323, z), (0.015, 0.024, width - 0.109))
    box("Rail", (1.047, 0.568, z), (0.031, 0.029, width - 0.086))
    slab("Graphite", (W + 0.029, 2.554, z), -Z, Y, width + 0.039, 0.059, 0.026, 0.077)
    slab("LED", (W + 0.032, 2.553, z), -Z, Y, 0.198, 0.025, 0.009, 0.005)


def roof():
    # Lofts through the shoulders keep the long highlight continuous.
    row = []
    for y, x, d, r in [
        (2.569, W - 0.01, 4.18, 0.213),
        (2.606, W + 0.007, 4.21, 0.227),
        (2.644, W + 0.008, 4.214, 0.224),
        (2.699, 1.084, 4.201, 0.221),
        (2.757, 1.021, 4.159, 0.191),
        (2.785, 0.912, 4.054, 0.176),
    ]:
        q = rect(2 * x, d + B + 0.012, r, 10)
        row.append(q[:, :1] * X + Y * y + Z * ((d - B - 0.012) / 2 - q[:, 1:]))
    grid("Roof", row)
    cap("Roof", row[-1])
    cap("Liner", row[0][::-1])
    for s in [-1, 1]:
        box("Seal", (s * 1.105, 2.573, -0.045), (0.026, 0.042, 8.116), 0.011)
        box("Piano", (s * 1.047, 2.534, -0.045), (0.08, 0.106, 8.17))
        for z in [-4.041, 3.974]:
            box("Piano", (s * 1.046, 2.5, z), (0.072, 0.166, 0.151))
        box("Jade", (s * 1.105, 2.636, -0.045), (0.012, 0.038, 8.078), 0.005)
    slab("Graphite", (0, 2.82, -0.552), X, -Z, 1.636, 3.212, 0.182, 0.047, 0.02)
    slab("Roof", (0, 2.929, -0.552), X, -Z, 1.617, 3.188, 0.181, 0.141, 0.054, 8)
    for z in [-1.163, -0.216]:
        disc("Satin", (0, 2.932, z), Y, 0.415, 0.011, 56)
        disc("Well", (0, 2.937, z), Y, 0.38, 0.009, 56)
        for t in lin(0, tau, 10)[:-1]:
            box("Satin", (0.216 * cos(t), 2.944, z + 0.216 * sin(t)), (0.312, 0.005, 0.024), 0, rot(Y, -t))
        for r in [0.09, 0.168, 0.241, 0.312, 0.369]:
            hoop("Machine", (0, 2.947, z), Y, r, 0.003, n=50, k=5)
    for s in [-1, 1]:
        for k in range(32):
            box("Graphite", (s * 0.594, 2.932, 0.744 - 0.082 * k), (0.235, 0.011, 0.033))
    for z in [-3.26, 2.462]:
        slab("Satin", (0, 2.808, z), X, -Z, 0.85, 0.64, 0.082, 0.039, 0.013)
        slab("Roof", (0, 2.842, z), X, -Z, 0.788, 0.583, 0.078, 0.041, 0.019)


def ends():
    part("Cab", parent="Car")
    # Raked single windshield with a separately sealed destination box.
    up = unit(Y - 0.092 * Z)
    norm = np.cross(X, up)

    def glass(x, y, d=0):
        return np.array([x, y, F - 0.092 * (y - 1.036)]) + norm * d

    p = glass(0, 1.664)
    frame("Piano", p, X, up, 1.822, 1.298, 0.117, 0.077, 0.061)
    # Back the rounded gasket corners and close the knee of each pillar.
    for s in [-1, 1]:
        slab("Piano", glass(s * 0.868, 1.735, -0.008), X, up, 0.113, 1.42, 0.024, 0.052)
        slab("Piano", glass(s * 0.832, 1.064, -0.009), X, up, 0.116, 0.078, 0.013, 0.037)
    frame("Seal", p + 0.008 * norm, X, up, 1.699, 1.24, 0.076, 0.025, 0.041)
    q = rect(1.668, 1.211, 0.056, 8)
    cap("Windshield", p - 0.004 * norm + q[:, :1] * X + q[:, 1:] * up)
    slab("Piano", glass(0, 2.427, 0.013), X, up, 1.821, 0.352, 0.074, 0.174, 0.015)
    slab("Seal", glass(0, 2.423, 0.02), X, up, 1.682, 0.292, 0.038, 0.026)
    label("Destination", glass(0, 2.417, 0.023), X, up, 1.577, 0.23)
    # Parallel parked arms, blade spine, rocker and pivot nuts.
    for s in [-1, 1]:
        x = s * 0.391
        for t in [0, 0.042]:
            pipe(
                "Graphite",
                [
                    glass(x + t + 0.178, 1.039, 0.036),
                    glass(x + t + 0.158, 1.095, 0.048),
                    glass(x + t - 0.062, 1.204, 0.039),
                ],
                0.012 if t else 0.016,
            )
            disc("Seal", glass(x + t + 0.178, 1.039, 0.023), norm, 0.029, 0.045, 14)
            disc("Satin", glass(x + t + 0.178, 1.039, 0.048), norm, 0.013, 0.009, 6)
        for m, h, d, r in [("Rubber", 0, 0.009, 0.009), ("Graphite", 0.014, 0.021, 0.009)]:
            pipe(
                m,
                [
                    glass(x + u, 1.206 + h - 0.235 * u, d + 0.014 * (1 - (u / 0.375) ** 2))
                    for u in lin(-0.375, 0.375, 9)
                ],
                r,
            )
        box("Graphite", glass(x - 0.023, 1.224, 0.041), (0.092, 0.036, 0.038), 0.01, rot(Z, -0.23))
        # The articulated arms stay inside the maximum envelope even at the tips.
        anchor = glass(s * 0.894, 2.474, -0.018)
        slab("Graphite", anchor + 0.038 * norm, X, up, 0.109, 0.16, 0.044, 0.083)
        path = [anchor, [s * 0.918, 2.499, 4.357], [s * 1.042, 2.46, 4.43], [s * 1.044, 2.217, 4.432]]
        pipe("Graphite", roundloop(path, 0.068, 5, closed=False), 0.027, 12)
        pipe("Satin", [(s * 1.044, 2.313, 4.433), (s * 1.044, 2.168, 4.433)], 0.021, 10)
        h = 1.991 if s < 0 else 1.92
        mx = s * 1.044
        slab("Seal", (mx, h, 4.485), X, Y, 0.212, 0.524, 0.084, 0.141, 0.029, 7)
        slab("Graphite", (mx, h + 0.023, 4.495), X, Y, 0.193, 0.44, 0.076, 0.072, 0.029, 7)
        slab("Machine", (mx, h - 0.103, 4.497), X, Y, 0.166, 0.022, 0.009, 0.013)
        slab("Mirror", (mx, h + 0.059, 4.34), -X, Y, 0.179, 0.34, 0.053, 0.014)
        slab("Mirror", (mx, h - 0.174, 4.34), -X, Y, 0.17, 0.094, 0.03, 0.014)
        if s > 0:
            pipe("Graphite", [(mx, 2.28, 4.431), (mx, 2.137, 4.431)], 0.023)
    # Rear framing and engine covers.
    p = np.array([0, 1.943, -B])
    box("Piano", (0, 2.542, -B + 0.021), (1.762, 0.124, 0.04))
    frame("Piano", p + 0.008 * Z, -X, Y, 1.799, 1.306, 0.052, 0.049, 0.083)
    for s in [-1, 1]:
        box("Piano", (s * 0.842, 1.944, -B + 0.029), (0.103, 1.292, 0.052))

    frame("Seal", (0, 1.912, -B - 0.014), -X, Y, 1.705, 1.193, 0.075, 0.036, 0.056)
    q = rect(1.665, 1.161, 0.054, 7)
    cap("Glass", p - Y * 0.031 - q[:, :1] * X + q[:, 1:] * Y)
    slab("Piano", (0, 2.454, -B - 0.026), -X, Y, 0.76, 0.098, 0.034, 0.046)
    pipe("Graphite", [(0.271, 1.33, -4.418), (0.134, 1.446, -4.44), (-0.102, 1.462, -4.431)], 0.015)
    pipe("Seal", [(-0.534, 1.501, -4.412), (0.367, 1.436, -4.412)], 0.012)
    disc("Satin", (0.271, 1.331, -4.435), Z, 0.046, 0.027, 20)
    frame("Graphite", (0, 0.891, -B - 0.013), -X, Y, 1.416, 0.751, 0.039, 0.009, 0.021)
    for s in [-1, 1]:
        for k in range(5):
            slab("Well", (s * 0.484, 0.591 + k * 0.056, -B - 0.012), -X, Y, 0.354, 0.032, 0.012, 0.022)
            box("Satin", (s * 0.484, 0.597 + k * 0.056, -B - 0.017), (0.331, 0.008, 0.009))
        slab("Graphite", (s * 0.395, 1.187, -B - 0.021), -X, Y, 0.116, 0.042, 0.017, 0.025)
        disc("Machine", (s * 0.395, 1.186, -B - 0.027), Z, 0.011, 0.009, 12)
    # Cooling grille below the front belt.
    slab("Seal", (0, 0.652, F + 0.019), X, Y, 1.013, 0.245, 0.065, 0.037, 0.008)
    for k in range(4):
        slab("Graphite", (0, 0.586 + 0.046 * k, F + 0.032), X, Y, 0.949, 0.023, 0.009, 0.023)
    for s in [-1, 1]:
        slab("Chrome", (s * 0.376, 0.745, F + 0.036), X, Y, 0.242, 0.015, 0.005, 0.014)
        for sign in [-1, 1]:
            disc("Seal", (s * 0.736, 0.378, sign * 4.488), Z, 0.022, 0.005, 18)
            disc("Graphite", (s * 0.736, 0.378, sign * 4.492), Z, 0.016, 0.002, 18)
    lamps()


def lamps():
    # Merge3d partitions these indexed emitters by the sign of vertex x.
    # The outer lenses keep the named channels for direct material animation.
    part("Fascia", parent="Car")
    slab("Brake", (0, 2.454, -4.423), -X, Y, 0.667, 0.052, 0.021, 0.021)
    slab("Brake strip", (0, 2.454, -4.429), -X, Y, 0.638, 0.029, 0.012, 0.015)
    for s in [-1, 1]:
        turn = "Turn_L" if s > 0 else "Turn_R"
        x = s * 0.764
        slab("Graphite", (x, 0.651, 4.368), X, Y, 0.486, 0.274, 0.109, 0.092, 0.019, 7)
        slab("Chrome", (x, 0.651, 4.375), X, Y, 0.459, 0.251, 0.101, 0.021, 0.006)
        slab("Lamp shell", (x, 0.651, 4.381), X, Y, 0.441, 0.233, 0.093, 0.017)
        for cx, r in [(0.657, 0.079), (0.811, 0.059)]:
            c = np.array([s * cx, 0.634, 4.383])
            spin("Chrome", c, Z, [(0, r), (0.022, r * 0.94), (0.026, r * 0.79), (0.005, r * 0.57)], 36)
            disc("Piano", c + 0.007 * Z, Z, r * 0.69, 0.013, 28)
            disc("Projector", c + 0.023 * Z, Z, r * 0.501, 0.022, 28, 0.008)
            hoop("Crystal", c + 0.027 * Z, Z, r * 0.733, 0.004, 32, 6)
        slab("LED", (s * 0.753, 0.738, 4.408), X, Y, 0.282, 0.015, 0.007, 0.021)
        slab(turn, (s * 0.922, 0.65, 4.405), X, Y, 0.064, 0.136, 0.031, 0.026)
        for k in [-1, 0, 1]:
            slab("Indicator", (s * 0.922, 0.65 + 0.035 * k, 4.411), X, Y, 0.051, 0.026, 0.012, 0.013)
        slab("Lens", (x, 0.65, 4.425), X, Y, 0.442, 0.235, 0.098, 0.012, 0.005, 7)
        cx = s * 0.891
        slab("Seal", (cx, 0.838, -4.423), -X, Y, 0.285, 0.683, 0.104, 0.084, 0.019, 8)
        slab("Chrome", (cx, 0.838, -4.429), -X, Y, 0.262, 0.662, 0.093, 0.024)
        slab("Lamp shell", (cx, 0.838, -4.432), -X, Y, 0.247, 0.65, 0.083, 0.022)
        for y, h, m in [(0.611, 0.139, "Crystal"), (0.783, 0.168, turn), (1.004, 0.231, "Brake")]:
            slab(m, (cx, y, -4.453), -X, Y, 0.218, h, 0.053, 0.032, 0.011, 6)
            if m == "Crystal":
                for t in [-1, 0, 1]:
                    box("Machine", (cx, 0.613 + t * 0.031, -4.454), (0.183, 0.008, 0.004))
                continue
            for t in range(4):
                slab(
                    "Indicator" if m == turn else "Brake strip",
                    (cx, y + (t - 1.5) * h * 0.212, -4.462),
                    -X,
                    Y,
                    0.183,
                    h * 0.143,
                    0.012,
                    0.015,
                )
        frame("Ruby", (cx, 1.004, -4.46), -X, Y, 0.227, 0.237, 0.056, 0.013)

        # Clearance lights.
        for d in [-1, 1]:
            z = 4.22 if d == 1 else -4.409
            slab("Graphite", (s * 0.837, 2.658, z), d * X, Y, 0.115, 0.054, 0.021, 0.066)
            slab(
                "Crystal" if d == 1 else "Ruby",
                (s * 0.837, 2.658, z + 0.005 * d),
                d * X,
                Y,
                0.097,
                0.039,
                0.016,
                0.012,
            )


def wheel(o, rear):
    # One machined disc per axle design. Rear hub is dished and has a second tyre.
    def lathe(m, profile, n=72):
        spin(m, o, X, profile, n)

    carcass = [
        (-0.115, 0.23),
        (-0.127, 0.254),
        (-0.132, 0.29),
        (-0.132, 0.34),
        (-0.125, 0.376),
        (-0.112, 0.398),
        (-0.094, 0.409),
        (-0.083, R),
    ]
    tread = [(-0.083, R)]
    for a in [-0.058, -0.02, 0.02, 0.058]:
        tread += [(a - 0.005, R), (a - 0.004, R - 0.01), (a + 0.004, R - 0.01), (a + 0.005, R)]
    tread.append((0.083, R))
    lathe("Sidewall", carcass)
    lathe("Tread", tread)
    lathe("Sidewall", [(-x, r) for x, r in carcass[::-1]])
    if rear:
        lathe(
            "Rubber",
            [(x - 0.274, r) for x, r in carcass + [(0.083, R)] + [(-x, r) for x, r in carcass[::-1]]],
            48,
        )
        disc("Well", o - 0.267 * X, X, 0.257, 0.278, 36)
    for r in [0.26, 0.268, 0.352, 0.366]:
        hoop("Rubber", o + (0.132 if 0.26 < r < 0.36 else 0.129) * X, X, r, 0.0025, 72, 5)
    for a in lin(0, tau, 60)[:-1]:
        grid(
            "Rubber",
            [
                [o + X * x + r * (Y * cos(t + b) + Z * sin(t + b)) for t in [a, a + 0.015]]
                for x, r, b in [(0.075, 0.415, 0), (0.1, 0.406, 0.04), (0.119, 0.39, 0.054)]
            ],
        )
    lathe(
        "Machine",
        [
            (-0.119, 0.239),
            (0.12, 0.244),
            (0.136, 0.24),
            (0.139, 0.229),
            (0.127, 0.216),
            (0.107, 0.203),
            (0.079 if rear else 0.121, 0.179),
            (0.09 if rear else 0.144, 0.129),
        ],
    )
    hoop("Chrome", o + 0.137 * X, X, 0.234, 0.005, 60)
    dx = 0.091 if rear else 0.143
    disc("Machine", o + X * (dx - 0.02), X, 0.137, 0.04, 56, 0.006)
    disc("Satin", o + X * (dx + 0.014), X, 0.084, 0.039, 40, 0.006)
    disc("Chrome", o + X * (dx + 0.031), X, 0.068, 0.015, 40, 0.005)
    for a in lin(0, tau, 8)[:-1]:
        v = Y * cos(a) + Z * sin(a)
        c = o + 0.173 * v + X * (0.089 if rear else 0.129)
        axis = unit(X + v * (0.42 if not rear else -0.32))
        disc("Satin", c, axis, 0.034, 0.009, 20)
        disc("Well", c + axis * 0.006, axis, 0.029, 0.008, 20)
        p = o + X * dx + 0.109 * (Y * cos(a + 0.39) + Z * sin(a + 0.39))
        disc("Graphite", p, X, 0.021, 0.012, 16)
        disc("Chrome", p + X * 0.015, X, 0.014, 0.022, 6, 0.0015)


def chassis():
    centers = {}
    for axle, z in zip("FR", AXLES):
        for side, s in [("L", 1), ("R", -1)]:
            name = axle + side
            o = np.array([s * TRACK, R, z])
            centers[name] = o.tolist()
            parent = part(("Steer_" if axle == "F" else "Axle_") + name, o, "Car")
            roll = part("Roll_" + name, o, parent, {"radius": R})
            node = part("Wheel_" + name, o, roll)
            if s < 0:
                scene.turn[node] = True
                scene.reuse[node] = "Wheel_" + axle + "L"
            else:
                wheel(o, axle == "R")
    scene.extras["Car"]["wheels"] = {
        "radius": R,
        "centers": centers,
        "steer_nodes": ["Steer_FR", "Steer_FL"],
        "spin_nodes": ["Roll_FR", "Roll_FL", "Roll_RR", "Roll_RL"],
        "steering_range_deg": [-25, 25],
        "forward_roll_axis": [1, 0, 0],
    }


def seat(x, y, z, driver=False):
    base = 0.943 if abs(x) > 0.5 and min(abs(z - q) for q in AXLES) < 0.52 else 0.766 if z < -1.5 else 0.563
    box("Trim", (x, (base + y - 0.12) / 2, z), (0.124, y - base - 0.12, 0.155))
    box("Hide", (x, y - 0.078, z + 0.058), (0.416, 0.145, 0.482), 0.049, n=2)
    box("Fabric", (x, y - 0.024, z + 0.072), (0.378, 0.068, 0.426), 0.033)
    tilt = rot(X, -0.119)
    top = 0.682 if driver else 0.542
    box("Hide", (x, y + top * 0.48, z - 0.205), (0.427, top + 0.075, 0.12), 0.049, tilt, 2)
    box("Fabric", (x, y + top * 0.48, z - 0.158), (0.359, top, 0.087), 0.039, tilt, 2)
    if driver:
        box("Hide", (x, y + top + 0.109, z - 0.254), (0.293, 0.199, 0.128), 0.05)
    else:
        pts = [
            (x + a, y + top + b, z - 0.262)
            for a, b in [(-0.15, -0.054), (-0.15, 0.087), (0.15, 0.087), (0.15, -0.054)]
        ]
        pipe("Liner", roundloop(pts, 0.05, 4, closed=False), 0.018)


def rider(number, x, y, z, angle):
    driver = number == 0
    part("Driver" if driver else f"Passenger_{number}", parent="Car")
    base = np.array([x, y, z])
    coat = "Coat" if number % 2 == 0 else "Jacket"
    h = [0.764, 0.693, 0.792, 0.743, 0.73, 0.739][number]
    for s in [-1, 1]:
        # Higher footrests over the arches, normal floor at the other seats.
        height = 1.058 if number in (1, 4) else 0.846 if number == 5 else 0.631
        knee = 0.121 if number in (1, 4) else 0.062
        foot = np.array([x + s * 0.112, height, z + 0.479])
        pipe(
            "Trim",
            [base + [s * 0.103, 0.104, 0], base + [s * 0.109, knee, 0.37], foot + [0, 0.042, -0.064]],
            [0.104, 0.084, 0.058],
            10,
        )
        oval("Hair", foot, (0.076, 0.062, 0.13))
        elbow = base + [s * 0.214, 0.221, 0.103]
        hand = SW + [s * 0.203, 0.04, 0.094] if driver else base + [s * 0.071, 0.157, 0.279]
        shoulder = base + [s * 0.161, h - 0.269, 0]
        oval(coat, shoulder, (0.087, 0.085, 0.083))
        pipe(coat, [shoulder, elbow, hand], [0.083, 0.07, 0.044], 12)
        oval(coat, elbow, (0.071, 0.071, 0.071))
        if driver:
            cuff = unit(hand - elbow)
            disc("Cuff", hand - 0.083 * cuff, cuff, 0.056, 0.048, 20, 0.008)
            oval("Cuff", hand, (0.054, 0.057, 0.074))
            oval("Cuff", hand + [-s * 0.036, 0.034, -0.018], (0.024, 0.029, 0.047))
        else:
            oval("Skin", hand, (0.05, 0.046, 0.068))
    # Tapered torso with sloping shoulders, head and hair silhouettes.
    rows = []
    for b, w, d, shift in [
        (0, 0.158, 0.109, 0.034),
        (0.135, 0.172, 0.121, 0),
        (0.34, 0.186, 0.123, -0.01),
        (h - 0.254, 0.211, 0.12, -0.017),
        (h - 0.195, 0.165, 0.092, -0.014),
        (h - 0.162, 0.075, 0.085, 0),
    ]:
        rows.append([base + [w * cos(t), b, d * sin(t) + shift] for t in lin(0, tau, 16)])
    grid(coat, rows)
    disc("Skin", base + Y * (h - 0.151), Y, 0.066, 0.164, 12)
    turn = rot(Y, angle)
    p = base + Y * h + Z * 0.018
    oval("Skin", p, (0.104, 0.14, 0.116), turn)
    oval("Skin", p + turn @ [0, -0.017, 0.108], (0.017, 0.025, 0.023), turn)
    for s in [-1, 1]:
        oval("Hair", p + turn @ [s * 0.044, 0.004, 0.106], (0.009, 0.011, 0.005), turn)
        pipe(
            "Hair",
            [
                p + turn @ [s * 0.024, 0.026, 0.113],
                p + turn @ [s * 0.051, 0.03, 0.103],
                p + turn @ [s * 0.065, 0.026, 0.091],
            ],
            0.0045,
            6,
        )
    pipe(
        "Jacket",
        [p + turn @ [x, -0.061 + x * x * 3, 0.105 - x * x * 4] for x in [-0.026, 0, 0.026]],
        0.003,
        6,
    )
    for s in [-1, 1]:
        oval("Skin", p + turn @ [s * 0.099, -0.009, 0.001], (0.019, 0.033, 0.019), turn)
    oval("Hair", p + turn @ [0, 0.055, -0.019], (0.113, 0.111, 0.126), turn)
    oval("Hair", p + turn @ [0, -0.008, -0.066], (0.111, 0.118, 0.078), turn)
    if number in (1, 3, 5):
        oval("Hair", p + turn @ [0, -0.081, -0.099], (0.115, 0.164, 0.083), turn)
    if number == 3:
        oval("Hair", p + turn @ [0, 0.056, -0.155], (0.082, 0.088, 0.077), turn)
    if driver:
        spin("Coat", p, Y, [(0.069, 0.115), (0.101, 0.119), (0.149, 0.145), (0.166, 0.139)], 32, True)
        disc("Satin", p + 0.101 * Y, Y, 0.121, 0.009, 32)
        oval("Graphite", p + [0, 0.076, 0.087], (0.132, 0.014, 0.105))

        def chest(m, points):
            cap(m, [base + [x, h + y, z] for x, y, z in points])

        chest("Cuff", [(-0.08, -0.177, 0.093), (0, -0.378, 0.125), (0.08, -0.177, 0.093)])
        chest(
            "Hair",
            [
                (0, -0.367, 0.132),
                (-0.021, -0.328, 0.132),
                (-0.01, -0.229, 0.118),
                (0.01, -0.229, 0.118),
                (0.021, -0.328, 0.132),
            ],
        )
        oval("Hair", base + [0, h - 0.215, 0.114], (0.022, 0.024, 0.011))
        for s in [-1, 1]:
            chest("Cuff", [(s * 0.074, -0.159, 0.097), (s * 0.049, -0.246, 0.122), (0, -0.196, 0.114)])
            chest(
                "Trim",
                [
                    (s * 0.086, -0.164, 0.09),
                    (0, -0.389, 0.131),
                    (s * 0.133, -0.254, 0.11),
                    (s * 0.101, -0.241, 0.112),
                    (s * 0.131, -0.21, 0.095),
                ],
            )
            box(
                "Satin", base + [s * 0.175, h - 0.201, 0.037], (0.071, 0.011, 0.051), 0.004, rot(Z, -s * 0.28)
            )
        box("Cuff", base + [-0.119, h - 0.319, 0.099], (0.055, 0.022, 0.011), 0.004)


def interior():
    part("Saloon", parent="Car")
    # The low aisle continues past the wheel boxes to a raised rear seating bay.
    box("Trim", (0, 0.676, -3.511), (2.031, 0.215, 1.413), 0.027)
    box("Trim", (0, 0.676, -2.307), (0.974, 0.215, 1.063), 0.027)
    riders = {
        (1, 2.13): (1, -0.24),
        (-1, 0.49): (2, -0.32),
        (-1, -1.146): (3, 0.44),
        (1, -2.821): (4, -0.18),
        (1, -3.68): (5, 0.32),
    }
    for s in [-1, 1]:
        for z in [2.13, 1.31, 0.49, -0.328, -1.146, -1.963, -2.821, -3.68]:
            if s > 0 and -1.3 < z < 0:
                continue
            y = 1.265 if z in (2.13, -2.821) else 1.209 if z < -1.5 else 1.035
            seat(s * 0.765, y, z)
            if z < -1.5:
                seat(s * 0.336, y, z)
            if (s, z) in riders:
                i, a = riders[s, z]
                rider(i, s * (0.336 if i == 5 else 0.765), y, z, a)
                part("Saloon")
        x = s * 0.461
        pipe("Satin", [(x, 2.371, -4.099), (x, 2.371, 3.133)], 0.019, 12)
        box("Liner", (s * 0.713, 2.467, -0.078), (0.443, 0.092, 8.11), 0.041)
        box("LED", (s * 0.713, 2.417, -0.078), (0.142, 0.016, 7.608), 0.008)
        for z in [-4.097, -1.548, 0.104, 1.821, 2.878]:
            pipe("Rail", [(x, 0.564, z), (x, 2.488, z)], 0.021, 12)
            for y in [0.651, 1.121, 2.372]:
                disc("Satin", (x, y, z), Y, 0.028, 0.057, 10)
            if z in (0.104, 2.878):
                box("Rail", (x, 1.446, z), (0.063, 0.123, 0.074), 0.023)
                box("Ruby", (x, 1.456, z + 0.04), (0.048, 0.043, 0.012), 0.004)
        for j in range(14):
            z = -3.672 + j * 0.464
            if abs(z - 1.821) < 0.118 or abs(z - 0.104) < 0.11:
                continue
            y = 2.128 - 0.073 * (j % 3 == 1)
            box("Handle", (x, (2.363 + y) / 2, z), (0.01, 2.363 - y, 0.043))
            disc("Machine", (x, y + 0.046, z), X, 0.009, 0.016, 8)
            pts = [(x, y + a, z + b) for a, b in [(0, 0), (-0.122, 0.071), (-0.122, -0.071)]]
            pipe("Handle", roundloop(pts, 0.042, 4), 0.015, 8)
    # Driver controls. The door in the car rig maps to the small cab gate.
    seat(-0.568, 1.131, 3.228, True)
    rider(0, -0.568, 1.131, 3.228, 0)
    part("Cockpit", parent="Car")
    # Demisters, fare reader and a stalk-mounted console display.
    for x in [-0.768, -0.456, -0.144]:
        slab("Seal", (x, 1.159, 4.124), X, -Z, 0.236, 0.072, 0.023, 0.016)
        for j in [-1, 0, 1]:
            box("Satin", (x, 1.162, 4.124 + j * 0.018), (0.195, 0.005, 0.005))
    pipe("Graphite", [(-0.124, 1.12, 4.031), (-0.124, 1.324, 3.927)], 0.017)
    slab("Piano", (-0.124, 1.35, 3.982), X, Y, 0.243, 0.166, 0.023, 0.086, 0.009)
    box("Trim", (-0.124, 1.35, 3.986), (0.127, 0.073, 0.018), 0.009)
    box("Graphite", (-0.404, 1.029, 4.015), (1.284, 0.261, 0.435), 0.06, n=3)
    box("Trim", (-0.58, 1.189, 3.92), (0.67, 0.202, 0.233), 0.081, n=3)
    for x in [-0.742, -0.415]:
        disc("Piano", (x, 1.194, 3.803), Z, 0.076, 0.021, 24)
        hoop("Machine", (x, 1.194, 3.79), Z, 0.067, 0.005, 24)
    pipe("Graphite", [(-0.568, 0.572, 3.84), SW], 0.053, 12)
    box("Trim", (0.155, 0.947, 3.451), (0.372, 0.766, 0.437), 0.054, n=2)
    box("Rail", (0.155, 1.332, 3.451), (0.344, 0.057, 0.411), 0.024)
    box("Piano", (0.155, 1.388, 3.493), (0.243, 0.081, 0.222), 0.026)
    pipe(
        "Rail",
        [(0.294, 0.565, 3.194), (0.294, 1.563, 3.194), (0.294, 1.563, 3.81), (0.294, 0.565, 3.81)],
        0.023,
    )
    slab("Piano", (0.074, 1.521, 3.223), X, Y, 0.221, 0.264, 0.048, 0.17)
    slab("Glass", (0.074, 1.534, 3.231), X, Y, 0.186, 0.199, 0.028, 0.021)
    pipe("Satin", [(-0.145, 0.611, 2.883), (-0.145, 2.487, 2.883)], 0.023)
    part("Door_R", (-0.145, 1, 2.883), "Car")
    pipe("Rail", [(-0.145, 1.175, 2.883), (-0.145, 1.175, 3.389)], 0.022)
    box("Trim", (-0.145, 0.924, 3.132), (0.044, 0.434, 0.488), 0.02)
    part("SteeringWheel", SW, "Car")
    axis = rot(X, TILT) @ Z
    hoop("Rubber", SW, axis, 0.227, 0.021, 48, 10)
    disc("Graphite", SW, axis, 0.078, 0.068, 28, 0.019)
    for a in [-pi / 2, 0.154, pi - 0.154]:
        pipe("Graphite", [SW, SW + rot(X, TILT) @ [0.223 * cos(a), 0.223 * sin(a), 0]], 0.024)


def check_wells(groups):
    # Conservative tyre cylinders, including the inboard rear tyres. Sample
    # vertices at steering limits as well as intermediate rack positions.
    for (node, m), (p, _, _, _) in groups.items():
        if node.startswith("Wheel_"):
            continue
        x, y, z = p.T
        for axle in AXLES:
            rear = axle < 0
            nearby = (y < 2 * R) & (abs(z - axle) < 0.5) & (abs(x) > 0.5)
            if not nearby.any():
                continue
            dx = abs(x[nearby]) - TRACK
            dy = y[nearby] - R
            dz = z[nearby] - axle
            for a in [0] if rear else np.deg2rad([-25, -15, 0, 15, 25]):
                u = dx * cos(a) - dz * sin(a)
                v = dx * sin(a) + dz * cos(a)
                radial = dy**2 + v**2
                hit = (u > (-0.406 if rear else -0.132)) & (u < 0.132) & (radial < R**2) & (radial > 0.1**2)
                assert not hit.any(), (node, m, axle, a, p[nearby][hit][0])
    print("Wheel clearance OK")


def blender(v):
    return np.asarray(v)[..., [0, 2, 1]] * [1, -1, 1]


def visibility(groups):
    # cars3d's depth integrator has a 5.87 m viewport. Fit the 9 m bus in it
    # and compile a private copy in the project scratch directory.
    def fit(p):
        return (p - Y * 1.47) * 0.52 + Y * 0.96

    geo = {k: (fit(p), n, f, uv) for k, (p, n, f, uv) in groups.items()}
    work = mesh.Model()
    work.mats = scene.mats
    work.turn, work.reuse = scene.turn, scene.reuse
    work.origins = {k: fit(p) for k, p in scene.origins.items()}
    os.environ.setdefault("AO_RAYS", "96")
    with tempfile.TemporaryDirectory(dir=HERE) as tmp, contextlib.chdir(tmp):
        src = HERE.parent / "cars3d/shade.cpp"
        Path("shade.cpp").write_bytes(src.read_bytes())
        return shade.ambient(work, geo)


def export():
    """Batch each assembly into one Blender mesh with material slots."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = scene.pack()
    check_wells(groups)
    ao = visibility(groups)
    materials = {}
    nodes = {}
    for name, parts in scene.parts.items():
        data = None
        if name in scene.reuse:
            data = nodes[scene.reuse[name]].data
        elif parts:
            data = bpy.data.meshes.new(name)
            pos, norm, faces, slots, tex = [], [], [], [], []
            levels = []
            offset = 0
            for i, m in enumerate(parts):
                p, n, f, uv = groups[name, m]
                if m not in materials:
                    materials[m] = bpy.data.materials.new(m)
                data.materials.append(materials[m])
                pos.append(p)
                norm.append(n)
                v = ao.get((name, m), np.ones(len(p)))
                weight = 0.76
                if m in ("Body", "Roof", "Jade", "Leaf", "Piano", "Seal"):
                    weight = 0.18
                if m in ("Plate", "Destination", "Entry", "Exit", "LED", "Indicator", "Brake strip"):
                    weight = 0
                if name == "Driver" or m in ("Skin", "Handle", "Rail"):
                    weight = 0.43
                levels.append(1 - weight * (1 - v))
                faces.append(f + offset)
                slots.append(np.full(len(f), i, dtype="i"))
                if uv is not None:
                    tex.append((sum(len(s) for s in slots[:-1]), uv[f]))
                offset += len(p)
            data.from_pydata(
                blender(np.vstack(pos) - scene.origins[name]).tolist(), [], np.vstack(faces).tolist()
            )
            data.polygons.foreach_set("material_index", np.concatenate(slots))
            data.polygons.foreach_set("use_smooth", np.ones(len(data.polygons), dtype=bool))
            data.update()
            data.normals_split_custom_set_from_vertices(blender(np.vstack(norm)).tolist())
            if name != "Signs":
                attr = data.color_attributes.new(name="Shade", type="BYTE_COLOR", domain="POINT")
                grey = np.concatenate(levels)
                attr.data.foreach_set(
                    "color", np.column_stack([grey, grey, grey, np.ones_like(grey)]).astype("f").ravel()
                )
            if tex:
                layer = data.uv_layers.new()
                for first, uv in tex:
                    for j, p in enumerate(uv.reshape(-1, 2)):
                        layer.data[3 * first + j].uv = p
        obj = bpy.data.objects.new(name, data)
        nodes[name] = obj
        bpy.context.scene.collection.objects.link(obj)
        parent = scene.parents[name]
        if parent:
            obj.parent = nodes[parent]
        obj.location = blender(scene.origins[name] - (scene.origins[parent] if parent else 0))
        if name in scene.turn:
            obj.rotation_euler.z = pi
    OUT.mkdir(exist_ok=True)
    # Publish only a fully packed, size-checked file, even during a rebuild.
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        file = Path(tmp) / "bus.glb"
        bpy.ops.export_scene.gltf(
            filepath=str(file),
            export_format="GLB",
            export_yup=True,
            export_animations=False,
            export_skins=False,
            export_morph=False,
            export_vertex_color="ACTIVE",
        )
        finish_glb(file)
        file.replace(OUT / "bus.glb")


def finish_glb(file):
    """Add the same glTF PBR profiles and nested rig extras as cars3d."""
    raw = file.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    buf = bytearray(raw[28 + size :])
    for node in doc["nodes"]:
        name = node["name"]
        if name in scene.extras:
            node["extras"] = scene.extras[name]
    doc["materials"] = [scene.mats[m["name"]] for m in doc["materials"]]
    doc["extensionsUsed"] = ["KHR_materials_clearcoat"]
    doc["images"], doc["textures"] = [], []
    for i, (name, im) in enumerate(artwork().items()):
        data = io.BytesIO()
        im.save(data, "PNG")
        doc["images"].append({"name": name, "bufferView": len(doc["bufferViews"]), "mimeType": "image/png"})
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": data.tell()})
        buf.extend(data.getvalue())
        buf.extend(bytes(-len(buf) % 4))
        doc["textures"].append({"source": i})
        m = scene.mats[name]
        m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": i}
        if name == "Destination":
            m["emissiveTexture"] = {"index": i}
            m["emissiveFactor"] = [1, 0.84, 0.55]
    doc["buffers"][0]["byteLength"] = len(buf)
    j = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    j += b" " * (-len(j) % 4)
    size = 28 + len(j) + len(buf)
    assert size <= 12_000_000, size
    file.write_bytes(
        struct.pack("<4sIII4s", b"glTF", 2, size, len(j), b"JSON")
        + j
        + struct.pack("<I4s", len(buf), b"BIN\0")
        + buf
    )
    print(OUT / "bus.glb", size, "bytes")


def build():
    palette()
    part(
        "Car",
        info={
            "model": "hinata_bus",
            "size_m": [2.3, 2.95, 9.0],
            "body_width_excludes_mirrors": False,
            "steering_node": "SteeringWheel",
            "steering_axis": (rot(X, TILT) @ Z).tolist(),
            "steering_center": SW.tolist(),
            "driver_door": {
                "node": "Door_R",
                "axis": [0, 1, 0],
                "pivot": [-0.145, 1, 2.883],
                "open_degrees": 62,
            },
        },
    )
    chassis()
    body()
    ends()
    interior()
    export()


if __name__ == "__main__":
    build()
