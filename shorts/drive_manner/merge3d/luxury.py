"""DM-004. An original three-box saloon, modelled closed in vehicle coordinates."""

import math
import os
import sys
from pathlib import Path

# shade.cpp accumulates visibility in floating point. Sum the 256 samples
# in a fixed order so a fresh bake reproduces the same GLB byte for byte.
if __name__ == "__main__":
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cars3d"))
from mesh import *
import mesh
from cars import Car, palette, textures
from body import lower
from cabin import door_card, seat, steering, instruments
from detail import plate
from finish import clear_wells
from wheels import running


class Saloon(Car):
    def __init__(self):
        super().__init__("luxury_sedan")
        self.v = True  # use the large chassis hardware, upholstery and tyre moulds
        self.W, self.H, self.F = 0.961, 1.483, 2.679
        self.R, self.track, self.tire = 0.362, 0.812, 0.265
        self.fw, self.rw = 1.671, -1.458
        self.sill, self.cut, self.floor = 0.167, 0.246, 0.198
        self.seatX, self.hipY, self.hipZ = 0.438, 0.435, 0.019
        self.wheel = np.array([-0.438, 0.825, 0.470])
        self.wr, self.tilt = 0.176, 0.377
        self.nose, self.tail = 2.275, -2.181
        self.a0, self.a1, self.b = 1.046, 0.337, -0.399
        self.c, self.d0, self.d1, self.hinge = -1.441, -1.749, -0.989, 0.906

    def belt(self, z):
        return curve(
            [(-2.2, 0.943), (-1.63, 0.990), (-0.55, 0.969), (0.98, 0.932), (1.69, 0.904), (2.3, 0.800)], z
        )

    def top(self, z):
        return self.H - 0.067 - 0.049 * min(1.0, ((z + 0.324) / 0.691) ** 2)

    def upper(self, s, z, t, out=0):
        w = self.x(z, self.belt(z)) - 0.126 * t - 0.068 * t**3 - 0.023 * ease((t - 0.88) / 0.12)
        w -= 0.037 * t * ((z + 0.29) / 0.89) ** 2
        return np.array([s * (w + out), mix(self.belt(z), self.top(z), t), z])

    def glass(self, s, u, t, back=False, out=0):
        z = mix(self.d0, self.d1, t) if back else mix(self.a0, self.a1, t)
        x, y, z = self.upper(s, z, t)
        f = 1 - u**2.5
        return np.array(
            [x * u, y + f * mix(0.037, 0.067, t), z + (-1 if back else 1) * (f * mix(0.098, 0.062, t) + out)]
        )

    def face(self, s, u, y, back=False, depth=0):
        # Rear datum chosen for the plate of the van at the existing 520 mm offset.
        base = self.tail if back else self.nose
        x = self.x(base, y) * u
        if back:
            profile = [
                (0.16, 0.119),
                (0.23, 0.079),
                (0.281, 0.061),
                (0.31, 0.029),
                (0.37, 0),
                (0.415, 0.006),
                (0.514, 0.019),
                (0.558, 0.04),
                (0.597, 0.072),
                (0.73, 0.071),
                (0.871, 0.057),
                (0.989, 0.079),
            ]
            d = 2.49725 - 0.145 * x * x - curve(profile, y)
        else:
            profile = [
                (0.16, 0.023),
                (0.20, 0.001),
                (0.32, 0.036),
                (0.448, 0.017),
                (0.556, 0.028),
                (0.66, 0.039),
                (0.825, 0.082),
            ]
            d = self.F - 0.174 * x * x - curve(profile, y)
        k = ease((u - 0.69) / 0.31)
        d = mix(d, abs(base), 1 - sqrt(max(0.0, 1 - k**1.45)))
        return np.array([s * x, y, (-1 if back else 1) * (d + depth)])

    def end(self, x, y, back=False, depth=0):
        return self.at(1 if x >= 0 else -1, abs(x), y, depth, back)


def shell(c):
    # The front doors and their mirrors are independent subtrees with real hinge pivots.
    part("Frame", parent="Car")
    for s in (-1, 1):
        part("Frame")
        lower(c, s)
        door_card(c, s)
    # Reposition the inherited rear pulls and fuel door on the longer quarter panel.
    for arrays in mesh.scene.parts["Frame"].values():
        for p, n, _, _ in arrays:
            if (
                (np.abs(p[:, 0]) > 0.91).all()
                and (np.abs(p[:, 2] - c.b + 0.137) < 0.11).all()
                and p[:, 1].min() > 0.76
            ):
                p[:, 2] -= 0.564
                p[:, 1] += 0.018
            if (p[:, 0] > 0.88).all() and (np.abs(p[:, 2] + 1.986) < 0.096).all() and p[:, 1].min() > 0.87:
                p[:, 1] -= 0.131
                p[:, 0] += 0.023
    # A dark back plate at each wheel arch is continuous across the steering relief.
    part("Houses", parent="Car")
    for z in (c.fw, c.rw):
        for s in (-1, 1):
            box("Well", (s * 0.49, 0.459, z), (0.056, 0.61, 0.81), 0.074)
            box("Well", (s * 0.638, 0.78, z), (0.338, 0.025, 0.68), 0.011)
    for rear in (False, True):
        base = c.tail if rear else c.nose

        def edge(u):
            return c.belt(base) + (1 - u * u) * (0.03 if rear else 0.013)

        us = lin(0, 0.68, 38) + lin(0.69, 1, 35)
        for s in (-1, 1):
            part("Fascia", parent="Car")
            ys = [
                0.167,
                0.22,
                0.26,
                0.281,
                0.31,
                0.35,
                0.37,
                0.38,
                0.415,
                0.47,
                0.514,
                0.558,
                0.60,
                0.69,
                0.741,
                0.793,
            ]
            if rear:
                ys += [0.863, 0.939]
            patch("Paint", span(ys, 3) + [None], us, lambda u, y: c.face(s, u, y or edge(u), rear))
            part("Coachwork", parent="Car")

            def deck(u, t):
                # Front and rear shut lines follow the creases pressed into the lids.
                a = c.face(s, u, edge(u), rear)
                b = c.glass(s, u, 0, rear)
                q = mix(a, b, t)
                z = mix(base, c.d0 if rear else c.a0, t)
                q[1] += (c.belt(z) - mix(c.belt(base), b[1] - 0.037 * (1 - u**2.5), t)) * u**2
                q[0] += (
                    u
                    * s
                    * (
                        c.x(z, c.belt(z))
                        - mix(abs(c.face(s, 1, edge(1), rear)[0]), abs(c.glass(s, 1, 0, rear)[0]), t)
                    )
                )
                peak = u - 0.54 - 0.247 * t
                flute = (0.009 if rear else 0.026) * math.exp(-(((peak - 0.064) / 0.115) ** 2))
                q[1] += sin(pi * t) * ((0.013 if rear else 0.036) * (1 - u**3) + flute * (1 - u**8))
                return q

            patch("Body", lin(0, 1, 33), us, deck)
            pipe("Seal", [deck(0.637 + 0.212 * t, t) for t in lin(0, 1, 38)], 0.003)
            if rear:
                pipe(
                    "Seal",
                    [c.face(s, 0.637, mix(edge(0.637), 0.554, t), True, 0.001) for t in lin(0, 1, 39)],
                    0.003,
                )
    part("Frame")
    box("Well", (0, 0.176, 0.08), (1.61, 0.059, 4.48), 0.029)


def canopy(c):
    # The front half of each side opening belongs to the door up to the B-pillar.
    for s in (-1, 1):
        door = "Door_R" if s < 0 else "Door_L"
        for rear in (False, True):
            part("Greenhouse", parent="Car")
            glass = lambda u, t: c.glass(s, u, t, rear)
            for a, b, m in [
                (0, 0.062, "Piano"),
                (0.062, 0.937, "Privacy" if rear else "Windshield"),
                (0.937, 1, "Piano"),
            ]:
                patch(m, lin(a, b, 22), lin(0, 0.928, 31), glass)
            patch("Piano", lin(0, 1, 31), lin(0.928, 0.952, 3), glass)
            patch("Body", lin(0, 1, 31), lin(0.952, 1, 8), glass)
            pipe("Seal", [glass(0.949, t) for t in lin(0, 1, 35)], 0.006)
            for y in [0, 1]:
                pipe("Seal", [glass(u, y) for u in lin(0, 1, 36)], 0.0045)
            if rear:
                for v in lin(0.16, 0.86, 12):
                    pipe("Shadow chrome", [glass(u, v) for u in lin(0, 0.919, 30)], 0.00083, 4)
            else:
                z = glass(0.47, 0.047)
                pipe(
                    "Trim",
                    [glass(u, 0.042 + 0.063 * (u - 0.13)) + Y * 0.008 for u in lin(0.13, 0.779, 20)],
                    0.009,
                )
                pipe("Seal", [glass(0.125, 0.021) + Y * 0.008, z + Y * 0.024], 0.007)
            base, top = (c.d0, c.d1) if rear else (c.a0, c.a1)

            def pane(t, k, d=0):
                a = mix(base, top, t)
                edge = c.b + 0.029 * t
                return c.upper(s, mix(edge, a, k), t, d)

            def bound(t):
                return (
                    (0.79 if rear else 0.877) - 0.121 * ease((t - 0.66) / 0.32) - 0.071 * (1 - ease(t / 0.19))
                )

            def split(t):
                return 0.048 + 0.035 * t

            for a, b, m in [
                (0, 0.072, "Body"),
                (0.072, 0.883, "Privacy" if rear else "Glass"),
                (0.883, 1, "Body"),
            ]:
                part("Greenhouse" if rear else door)

                def at(u, t):
                    return pane(t, mix(split(t), bound(t), u))

                patch(m, lin(a, b, 27), lin(0, 1, 27), at)
                patch("Piano", lin(a, b, 23), lin(0, 1, 5), lambda u, t: pane(t, u * split(t)))
                if not rear:
                    # The A-pillar is on the body. Leave the fixed quarter glass by the mirror.
                    part("Greenhouse")
                patch("Body", lin(a, b, 25), lin(0, 1, 10), lambda u, t: pane(t, mix(bound(t), 1.0, u)))
            part("Greenhouse" if rear else door)
            for t, r in ((0.072, 0.012), (0.883, 0.009)):
                pipe("Chrome", [pane(t, k, 0.004) for k in lin(0, bound(t), 36)], r, 10)
            pipe("Chrome", [pane(t, bound(t), 0.004) for t in lin(0.072, 0.883, 41)], 0.009, 10)
            pipe("Seal", [pane(t, split(t), 0.002) for t in lin(0.07, 0.89, 30)], 0.007)
            if rear:
                pipe("Piano", [pane(t, 0.575) for t in lin(0.081, 0.876, 30)], 0.013)
            part("Greenhouse")
            pipe("Trim", [pane(t, 0, -0.031) for t in lin(0, 1, 24)], 0.035, 12)
            pipe("Liner", [pane(t, 0.978, -0.022) for t in lin(0, 1, 25)], 0.029, 12)

        def roof(u, t):
            z = mix(c.d1, c.a1, t)
            p = c.upper(s, z, 1)
            p[0] *= u
            p[1] += 0.067 * (1 - u**2.5)
            p[2] += 0.062 * (1 - u**2.5) * (2 * t - 1)
            return p

        patch("Roof", lin(0, 1, 41), lin(0, 1, 29), roof)
        patch("Liner", lin(0, 1, 21), lin(0, 1, 23), lambda u, t: roof(u, t) - 0.028 * Y)
        pipe("Seal", [roof(0.926, t) for t in lin(0, 1, 34)], 0.006)
        pipe("Chrome", [roof(0.942, t) for t in lin(0, 1, 34)], 0.004)
        pipe("Trim", [roof(1, t) - 0.012 * Y for t in lin(0, 1, 31)], 0.022)
    # Raised centre brake strip behind the backlight
    p = c.glass(1, 0, 0.862, True) + np.array([0, -0.005, -0.004])
    box("Piano", p + [0, -0.012, 0.026], (0.37, 0.036, 0.071), 0.013)
    box("Brake strip", p - [0, 0, 0.009], (0.321, 0.016, 0.011), 0.005)


def cockpit(c):
    part("Cabin", parent="Car")
    box("Liner", (0, c.floor - 0.025, 0.012), (1.72, 0.05, 3.10), 0.02)
    box("Trim", (0, 0.527, c.a0), (1.67, 0.63, 0.098), 0.035)
    box("Trim", (0, 0.578, c.d0 + 0.085), (1.61, 0.76, 0.118), 0.047)
    box("Trim", (0, 0.948, -1.451), (1.59, 0.061, 0.558), 0.03)
    for s in (-1, 1):
        seat(c, s * c.seatX, c.hipY, c.hipZ, 0.572, True, 1, "driver" if s < 0 else "passenger")
        seat(c, s * 0.427, 0.455, -0.921, 0.55, False, 2, "right" if s < 0 else "left")
        box("Hide", (s * 0.789, 0.536, -1.017), (0.112, 0.752, 1.24), 0.043)
        box("Trim", (s * 0.829, 0.60, 0.974), (0.103, 0.66, 0.138), 0.041)
        box("Well", (s * 0.432, 0.199, 0.529), (0.497, 0.005, 0.666), 0.002)
    part("Cockpit", parent="Car")
    box("Trim", (0, 0.761, 0.889), (1.723, 0.292, 0.403), 0.078)
    box("Fascia", (0, 0.794, 0.694), (1.623, 0.059, 0.024), 0.011)
    box("Satin", (0, 0.774, 0.678), (1.601, 0.005, 0.006), 0.002)
    box("Trim", (0, 0.34, 0.118), (0.274, 0.327, 1.308), 0.061)
    box("Hide", (0, 0.536, -0.171), (0.271, 0.115, 0.548), 0.044)
    box("Fascia", (0, 0.494, 0.385), (0.259, 0.04, 0.549), 0.02)
    box("Plinth", (0, 0.708, 0.65), (0.406, 0.277, 0.111), 0.023)
    box("LCD", (0, 0.756, 0.589), (0.356, 0.157, 0.017), 0.008)
    box("Machine", (0, 0.528, 0.362), (0.101, 0.067, 0.126), 0.026)
    box("Piano", (0, 0.566, 0.371), (0.093, 0.042, 0.109), 0.021)
    for s in [-1, 1]:
        disc("Machine", (s * 0.139, 0.621, 0.584), Z, 0.024, 0.031)
        disc("Trim", (s * 0.139, 0.621, 0.568), Z, 0.021, 0.01)
    box("Piano", (0, 1.234, 0.544), (0.273, 0.077, 0.04), 0.019)
    box("Mirror", (0, 1.234, 0.522), (0.254, 0.059, 0.007), 0.003)
    pipe("Piano", [(0, 1.246, 0.555), (0, 1.294, 0.570), (0, 1.33, 0.511)], 0.014)
    instruments(c)
    steering(c)


def trim(c):
    part("Fascia")

    def edge(m, pts, back, height, r):
        pipe(m, [c.end(x, y, back, height) for x, y in pts], r, 9)

    # Shallow chrome louvres within a continuous, unbadged dark grille.
    shape = roundloop(
        [(-0.46, 0.711), (0.46, 0.711), (0.429, 0.497), (0.382, 0.435), (-0.382, 0.435), (-0.429, 0.497)],
        0.042,
        7,
        12,
    )

    def grille(x, y, d):
        return c.end(x, y, False, d)

    panel(
        "Chrome",
        shape,
        grille,
        [(1.041, -0.004), (1.043, 0.026), (1.011, 0.034), (0.983, 0.034)],
        False,
        False,
    )
    panel(
        "Void",
        shape,
        grille,
        [(0.99, 0.033), (0.975, 0.018), (0.7, 0.017), (0.39, 0.015), (0.1, 0.014)],
        True,
        False,
    )
    for i in range(7):
        y = 0.461 + i * 0.037
        w = 0.391 + 0.039 * ease(i / 2.8) + 0.011 * i / 6
        for name, d, r in [("Black nickel", 0.024, 0.008), ("Chrome", 0.033, 0.003)]:
            edge(name, [(x, y + 0.008 * (x / w) ** 2) for x in lin(-w, w, 44)], False, d, r)
    for s in [-1, 1]:

        def front(x, y, d):
            return c.end(s * x, y, False, d)

        def back(x, y, d):
            return c.end(s * x, y, True, d)

        brow = roundloop(
            [(0.463, 0.694), (0.792, 0.769), (0.879, 0.745), (0.855, 0.65), (0.724, 0.595), (0.485, 0.594)],
            0.031,
            8,
            6,
        )
        panel("Chrome", brow, front, [(1.02, -0.008), (1.021, 0.012), (1, 0.021)], False, False)
        panel(
            "Lamp shell",
            brow,
            front,
            [(1, 0.02), (0.977, 0.023), (0.8, 0.024), (0.5, 0.021), (0.1, 0.018)],
            True,
            False,
        )
        for i in range(3):
            x = 0.528 + 0.111 * i
            y = 0.657 + 0.017 * i
            lens = roundloop(
                [(x + a, y + b + 0.14 * a) for a, b in rect(0.087, 0.061, 0.014, 4, 2)[:-1]], 0.001
            )
            panel("Machine", lens, front, [(1, 0.026), (1, 0.044), (0.909, 0.047)])
            panel("Optical glass", lens, front, [(0.873, 0.048), (0.803, 0.051), (0.61, 0.054)])
            panel("Projector", lens, front, [(0.58, 0.055), (0.476, 0.058)])
        edge(
            "LED", [(s * x, 0.695 + 0.207 * (x - 0.526)) for x in lin(0.489, 0.816, 38)], False, 0.044, 0.0067
        )
        edge(
            "Indicator",
            [(s * x, 0.612 + 0.172 * (x - 0.609)) for x in lin(0.561, 0.817, 41)],
            False,
            0.042,
            0.0087,
        )
        # Brake duct, with an inset surround and a long taper on the lower intake.
        duct = roundloop([(0.61, 0.254), (0.686, 0.414), (0.827, 0.437), (0.83, 0.234)], 0.038, 7, 7)
        panel("Chrome", duct, front, [(1, -0.01), (1.02, 0.018), (1, 0.027), (0.946, 0.032)], False, False)
        panel("Piano", duct, front, [(0.94, 0.032), (0.918, 0.032), (0.6, 0.029), (0.1, 0.026)], True, False)
        for j in range(3):
            edge(
                "Shadow chrome",
                [(s * x, 0.276 + j * 0.048 + 0.019 * (x - 0.7)) for x in lin(0.664 + j * 0.021, 0.804, 12)],
                False,
                0.04,
                0.007,
            )
        edge(
            "Chrome",
            [(s * x, 0.226 + 0.009 * ease((x - 0.391) / 0.3)) for x in lin(0, 0.611, 32)],
            False,
            0.021,
            0.006,
        )
        # Ruby light blades with two fine brake rails and separate amber sections.
        rear = roundloop(
            [
                (0.269, 0.819),
                (0.565, 0.841),
                (0.809, 0.892),
                (0.886, 0.868),
                (0.858, 0.732),
                (0.656, 0.704),
                (0.373, 0.716),
            ],
            0.037,
            9,
            9,
        )
        panel("Piano", rear, back, [(1.03, -0.01), (1.029, 0.016), (1.021, 0.023)], False, False)
        panel(
            "Garnet",
            rear,
            back,
            [(1, 0.017), (0.977, 0.024), (0.83, 0.026), (0.632, 0.027), (0.38, 0.025), (0.09, 0.021)],
            True,
            False,
        )

        def rail(x):
            return 0.789 + 0.033 * (x - 0.32) + 0.048 * ease((x - 0.55) / 0.31)

        for j in range(2):
            edge(
                "Brake strip",
                [(s * x, rail(x) - j * 0.029) for x in lin(0.321 + 0.027 * j, 0.836, 55)],
                True,
                0.038,
                0.009,
            )
        edge("Stop", [(s * x, rail(x) - 0.012) for x in lin(0.329, 0.843, 55)], True, 0.033, 0.020)
        for j in range(10):
            x = 0.671 + 0.016 * j
            edge("Ruby", [(s * x, rail(x) - 0.033), (s * (x - 0.01), 0.741)], True, 0.036, 0.004)
        edge(
            "Day running",
            [(s * x, 0.733 + 0.026 * ease((x - 0.61) / 0.208)) for x in lin(0.429, 0.84, 54)],
            True,
            0.043,
            0.009,
        )
        edge(
            "Chrome",
            [
                (s * x, 0.828 + 0.014 * ease((x - 0.18) / 0.3) + 0.059 * ease((x - 0.51) / 0.36))
                for x in lin(0, 0.856, 45)
            ],
            True,
            0.033,
            0.008,
        )
        edge(
            "Seal", [(s * x, 0.561 + 0.004 * (x / 0.64) ** 2) for x in lin(0, 0.577, 49)], True, 0.002, 0.0033
        )
        edge(
            "Ruby",
            [(s * x, 0.327 + 0.032 * ease((x - 0.61) / 0.25)) for x in lin(0.621, 0.837, 29)],
            True,
            0.008,
            0.012,
        )
        exhaust = roundloop([(0.499, 0.262), (0.752, 0.269), (0.708, 0.193), (0.505, 0.19)], 0.025, 8, 4)
        panel(
            "Chrome",
            exhaust,
            back,
            [(1.02, -0.001), (1.011, 0.023), (0.983, 0.03), (0.896, 0.031)],
            False,
            False,
        )
        panel("Void", exhaust, back, [(0.896, 0.031), (0.87, 0.023), (0.4, 0.023)])
        edge(
            "Chrome",
            [(s * x, 0.276 + 0.006 * (x / 0.61) ** 2) for x in lin(0, 0.784, 52)],
            True,
            0.009,
            0.005,
        )
    intake = roundloop([(-0.591, 0.261), (-0.512, 0.368), (0.512, 0.368), (0.591, 0.261)], 0.031, 8, 10)
    panel("Void", intake, grille, [(1, -0.005), (1, 0.012), (0.74, 0.021), (0.4, 0.027), (0.112, 0.031)])
    for j in range(3):
        w = 0.538 - 0.019 * j
        edge("Graphite", [(x, 0.28 + j * 0.031) for x in lin(-w, w, 49)], False, 0.027, 0.006)
    plate(c, False, 2.695, 0.409)
    plate(c, True, 2.441, 0.709)


def build(bake):
    c = Saloon()
    scene = init()
    textures(scene)
    palette(c)
    for m in ["Paint", "Body", "Roof"]:
        mat(m, "090B10", 0.57, 0.18, 1, 0.048)
    mat("Glass", "18202D", 0.135, 0.093, 0.95, 0.063, 0.36)
    mat("Windshield", "162739", 0.13, 0.077, 1, 0.045, 0.36)
    mat("Privacy", "101622", 0.23, 0.099, 0.98, 0.042, 0.74)
    mat("Hide", "593A33", 0, 0.52, norm="Pebble", scale=0.35)
    mat("Fabric", "6E4C3C", 0, 0.74, norm="Weave", scale=0.24)
    mat("Brake strip", "C71822", 0.19, 0.233, 0.81, 0.06, 1, 0.16)
    mat("Stop", "6D0415", 0.37, 0.203, 0.91, 0.061)
    mat("Day running", "9B7355", 0.45, 0.196, 0.83, 0.06)
    mat("Indicator", "CE8033", 0.4, 0.25, 0.88, 0.08)
    part("Car")
    shell(c)
    canopy(c)
    trim(c)
    running(c, scene)
    # Fluted, broad centre faces over the split-spoke castings.
    part("Wheel_FL")
    for k in range(10):

        def spoke(u, t):
            r = 0.077 + 0.187 * t
            a = k * tau / 10 + 0.075 * t + u * (0.137 - 0.063 * t)
            d = 0.126 + 0.014 * sin(t * pi) - 0.004 * u * u
            return [c.track + d, c.R + r * cos(a), c.fw + r * sin(a)]

        patch("Shadow chrome", lin(0, 1, 15), lin(-1, 1, 8), spoke)
        patch(
            "Machine", lin(0.02, 0.974, 16), lin(-0.64, 0.64, 8), lambda u, t: np.add(spoke(u, t), 0.001 * X)
        )
    cockpit(c)
    spec = c.spec()
    spec["model"] = "luxury_sedan"
    spec["steering_node"] = "SteeringWheel"
    spec["wheels"]["steering_range_deg"] = [-25, 25]
    spec["wheels"]["forward_roll_axis"] = [1, 0, 0]
    spec["driver_door"]["open_degrees"] = 70
    spec["seats"].sort(key=lambda a: a["row"])
    scene.extras["Car"] = spec
    groups = scene.pack()
    clear_wells(c, groups)
    lo, hi = (
        np.vstack([p for p, n, f, uv in groups.values()]).min(0),
        np.vstack([p for p, n, f, uv in groups.values()]).max(0),
    )
    spec["bounds_m"] = [lo.tolist(), hi.tolist()]
    spec["size_m"][2] = round(float(hi[2] - lo[2]), 5)
    directory = HERE / "out"
    directory.mkdir(exist_ok=True)
    os.chdir(HERE.parent / "cars3d")  # shade.cpp and its existing compiler cache
    spec["mesh"] = scene.glb(directory / "luxury_sedan.glb", bake, groups)
    (directory / "luxury_seats.json").write_text(json.dumps(spec, indent=2) + "\n")


if __name__ == "__main__":
    build("--draft" not in sys.argv)
