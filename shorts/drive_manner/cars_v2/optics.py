"""Optical inserts share the existing switchable materials and lamp pivots."""

import numpy as np

from panels import Wagon, hardware, scene_for, final_form
from mesh import X, Y, Z, disc, grid, hoop, lin, part, pipe, spin, unit, ease


def compact(c, s):
    part("Nose")
    # A narrow highlight on each of the three folded grille blades.
    for i in range(3):
        pipe(
            "Blade",
            [
                c.at(s, x, 0.703 + 0.078 * i + 0.032 * (x / 0.39) ** 2, 0.052)
                for x in lin(0, 0.354 + 0.023 * i, 42)
            ],
            0.0022,
            7,
        )
        # Return each blade to the perimeter instead of ending in mid-air.
        end = 0.362 + 0.023 * i
        grid(
            "Chrome",
            [
                [
                    c.at(
                        s,
                        end + 0.018 * t,
                        0.7
                        + 0.078 * i
                        + 0.032 * ((end + 0.018 * t) / 0.39) ** 2
                        + (1 - 0.34 * t) * v,
                        d - 0.019 * t,
                    )
                    for t in lin(0, 1, 5)
                ]
                for v, d in [
                    (-0.024, 0.018),
                    (-0.016, 0.044),
                    (-0.005, 0.051),
                    (0.019, 0.042),
                    (0.027, 0.019),
                ]
            ],
        )
    for x, y, r in [(0.472, 0.801, 0.062), (0.603, 0.817, 0.056)]:
        o = np.array(c.at(s, x, y, 0.037))
        a = unit(Z + s * X * (0.205 if x < 0.5 else 0.38))
        # Fluted reflector, dark inner ring and a domed switchable light.
        for t in lin(0, 2 * np.pi, 24)[:-1]:
            spin("Blade", o, a, [(0.021, r - 0.006), (0.022, r - 0.011)], 3, False, t, t + 0.16)
        spin(
            "Blue glass",
            o,
            a,
            [(0.019, r - 0.019), (0.027, 0.032), (0.033, 0.025), (0.034, 0.018)],
            48,
        )
        hoop("Chrome", o + a * 0.033, a, 0.024, 0.0016, 44)
        spin("Beam", o, a, [(0.033, 0.018), (0.036, 0.013), (0.038, 0.006), (0.0385, 0.0001)], 44)
        hoop("Daylight", o + a * 0.023, a, r - 0.01, 0.002, 48, 6, 0.28, 2.86)
    fog = np.array(c.at(s, 0.617, 0.37, 0.051))
    axis = unit(Z + s * 0.493 * X)
    spin("Blue glass", fog, axis, [(0.018, 0.028), (0.022, 0.023), (0.026, 0.012)], 40)
    disc("Daylight", fog + axis * 0.025, axis, 0.011, 0.004, 32)
    part("Liftgate")

    def jewel(u, y):
        h = max(0, y - 1.045)
        return [
            s * (0.663 + u - h * 0.112),
            y,
            -1.81 + 0.24 * u + 0.165 * h + 0.018 * max(0, (y - 1.39) / 0.19) ** 2 - 0.088,
        ]

    for y, h in [(0.696, 0.135), (1.214, 0.681)]:
        for f in np.arange(-h / 2 + 0.052, h / 2 - 0.042, 0.039):
            pipe("Ruby", [jewel(x, y + f + 0.112 * x) for x in lin(-0.033, 0.033, 6)], 0.0026, 7)
        pipe(
            "Ruby",
            [jewel(0.049, t) for t in lin(y - h / 2 + 0.058, y + h / 2 - 0.058, 28)],
            0.0032,
            8,
        )


def saloon(c, s):
    part("Fascia")
    # Follow the swept cover instead of projecting all cups onto a flat plane.
    for i in range(3):
        x, y = 0.528 + 0.111 * i, 0.657 + 0.017 * i

        def bowl(m, profile):
            grid(
                m,
                [
                    [
                        c.end(
                            s * (x + r * np.cos(t)), y + r * (np.sin(t) + 0.14 * np.cos(t)), False, d
                        )
                        for t in lin(0, 2 * np.pi, 40)
                    ]
                    for r, d in profile
                ],
            )

        bowl("Black nickel", [(0.028, 0.05), (0.026, 0.057), (0.024, 0.059)])
        bowl("Chrome", [(0.024, 0.059), (0.022, 0.061), (0.02, 0.061), (0.018, 0.058)])
        bowl("Optical glass", [(0.018, 0.058), (0.016, 0.062), (0.011, 0.065), (0.008, 0.066)])
        bowl("Projector", [(0.009, 0.066), (0.006, 0.067), (0.0001, 0.068)])
    pipe(
        "LED",
        [
            c.end(s * x, 0.695 + 0.207 * (x - 0.526) - 0.046 * ((0.5 - x) / 0.022) ** 2, False, 0.044)
            for x in lin(0.478, 0.5, 14)
        ],
        0.0042,
        8,
    )
    # Small bevels on the separate switchable amber guide.
    for x in lin(0.572, 0.804, 14):
        y = 0.612 + 0.172 * (x - 0.609)
        pipe(
            "Indicator",
            [c.end(s * (x + t * 0.002), y + t * 0.006, False, 0.051) for t in (-1, 1)],
            0.0016,
            5,
        )
    # Deep, ribbed intake between the three bright horizontal louvres.
    for x in lin(0.705, 0.803, 6):
        pipe("Black nickel", [c.end(s * x, y, False, 0.034) for y in lin(0.269, 0.39, 14)], 0.0031, 6)
    for j in (0, 1):
        pipe(
            "Brake strip",
            [
                c.end(
                    s * x,
                    0.789 + 0.033 * (x - 0.32) + 0.048 * ease((x - 0.55) / 0.31) - 0.029 * j,
                    True,
                    0.056,
                )
                for x in lin(0.328 + 0.027 * j, 0.837, 60)
            ],
            0.0042,
            8,
        )
    for x in lin(0.42, 0.647, 11):
        pipe(
            "Ruby",
            [
                c.end(
                    s * (x + 0.006 * t),
                    0.786 + 0.033 * (x - 0.32) + 0.048 * ease((x - 0.55) / 0.31) - 0.02 * t,
                    True,
                    0.054,
                )
                for t in (0, 1)
            ],
            0.0022,
            6,
        )


def kei(c, s):
    part("Nose")
    o = np.array([s * 0.519, 0.776, c.F - 0.123])
    a = unit(0.217 * s * X + 0.12 * Y + Z)
    spin("Machine", o, a, [(0.047, 0.055), (0.053, 0.049), (0.055, 0.044), (0.051, 0.041)], 64)
    spin("Piano", o, a, [(0.054, 0.042), (0.059, 0.039), (0.06, 0.032)], 60)
    spin("Crystal", o, a, [(0.06, 0.033), (0.064, 0.029), (0.068, 0.02), (0.069, 0.012)], 60)
    hoop("Chrome", o + a * 0.061, a, 0.032, 0.0018, 60)
    spin("Ribbon", o, a, [(0.068, 0.013), (0.07, 0.009), (0.071, 0.0001)], 44)
    # Upper and lower guide arcs concentric with the existing round eyes.
    for start in (0.14, np.pi + 0.14):
        hoop("Ribbon", o + a * 0.041, a, 0.084, 0.0038, 48, 7, start, start + np.pi - 0.28)
    part("Liftgate")
    pipe(
        "Seal",
        [c.at(s, 0.469 - 0.008 * t, c.belt(c.tail) + 0.024 * t, 0.004, True) for t in lin(0, 1, 7)],
        0.0036,
    )
    for y, m in [(0.812, "Garnet"), (0.894, "Amber"), (0.730, "Ribbon")]:
        o = np.array(c.at(s, 0.591, y, 0.042, True))
        for r in (0.015, 0.024, 0.032):
            hoop(m, o - Z * 0.012, Z, r, 0.002, 32, 6)
        if m == "Garnet":
            for d in [-0.01, 0.0, 0.01]:
                pipe("TailLED", [o + [x, d, -0.015] for x in (-0.023, 0.023)], 0.0024, 7)
    for dx in (-0.052, 0.052):
        pipe(
            "TailLED", [c.at(s, 0.591 + dx, y, 0.055, True) for y in lin(0.735, 0.889, 14)], 0.0028, 7
        )


def inserts(c):
    scene = scene_for(c)
    hardware(c)
    for s in (-1, 1):
        (saloon if c.v else compact if isinstance(c, Wagon) else kei)(c, s)
    groups = scene.pack()
    if not c.v:
        final_form(c, groups)
    return groups


def shields(car, c):
    if not isinstance(c, Wagon):
        return
    # Recut both rectangular backing sheets and the lens to follow the
    # chamfers of the chrome surround. Keep the same row count and winding.
    scene = scene_for(c)
    for s in (-1, 1):
        for cover in [False, True]:
            part("LightOptics" if cover else "Nose")
            rows = []
            for t in lin(0, 1, 14 if cover else 12):
                row = []
                for u in lin(0, 1, 25):
                    x = 0.397 + 0.326 * u
                    lo = 0.696 + 0.028 * ease((u - 0.8) / 0.2) + 0.012 * ease((0.1 - u) / 0.1)
                    hi = 0.893 + 0.042 * u - 0.026 * ease((u - 0.82) / 0.18)
                    d = (
                        0.05 + 0.044 * np.sqrt(np.sin(np.pi * u) * np.sin(np.pi * t))
                        if cover
                        else 0.024
                    )
                    row.append(c.at(s, x, lo + (hi - lo) * t, d))
                rows.append(row)
            grid("Lens" if cover else "Housing", rows)
    groups = scene.pack()
    final_form(c, groups)
    for node, m, pr in car.parts():
        key = node["name"], m
        if key not in groups:
            continue
        p, n, _, _ = groups[key]
        a = pr["attributes"]
        for i, j in enumerate([0, 390] if m == "Lens" else [462, 1040]):
            count = len(p) // 2
            sl = slice(j, j + count)
            src = slice(i * count, (i + 1) * count)
            pos = car.array(a["POSITION"])
            assert np.max(abs(pos[sl, 0] - p[src, 0])) < 0.01
            pos[sl] = p[src]
            car.array(a["NORMAL"])[sl] = n[src]
