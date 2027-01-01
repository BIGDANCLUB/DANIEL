"""Resample the closed body in production coordinates, with original UV order."""

import importlib.util
import sys
from contextlib import ExitStack
from unittest.mock import patch

import numpy as np

from build import HERE
from form import body, cars, curve, ease, final_form

sys.path.extend(str(HERE.parent / d) for d in ("wagon3d", "merge3d"))
import luxury
import trim
from mesh import X, Y, disc, grid, lin, part, pipe, rect, unit

# Both generators are named build.py.
spec = importlib.util.spec_from_file_location("compact", HERE.parent / "wagon3d/build.py")
compact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compact)


class Skin:
    def x(self, z, y):
        base = super().x(z, y)
        k = (y - self.sill) / (self.belt(z) - self.sill)
        if k >= 1 or k <= 0 or z <= self.tail or z >= self.nose:
            return base
        # Keep the dies at the bumpers, sill and glazing. A broad crown with
        # a short shoulder crease avoids multiple reversals across the doors.
        blend = (
            ease((z - self.tail) / 0.21)
            * ease((self.nose - z) / 0.21)
            * ease((1 - k) / 0.083)
            * ease(k / 0.12)
        )
        inset = curve(self.section, k)
        r = min(np.hypot(z - w, max(0, y - self.R)) for w in (self.rw, self.fw))
        flare = np.exp(-((max(0, r - self.R - 0.046) / 0.125) ** 2)) * ease((0.93 - k) / 0.25)
        return base * (1 - blend) + blend * (
            self.W - inset * (1 - flare) - (0.0015 + 0.005 * ease((0.39 - k) / 0.2)) * flare
        )


class Wagon(Skin, compact.Compact):
    section = [
        (0, 0.05),
        (0.08, 0.022),
        (0.14, 0.018),
        (0.245, 0.030),
        (0.36, 0.026),
        (0.68, 0.009),
        (0.76, 0.007),
        (0.814, 0.009),
        (0.86, 0.005),
        (0.91, 0.008),
        (1, 0.032),
    ]


class Kei(Skin, cars.Car):
    section = [
        (0, 0.05),
        (0.065, 0.025),
        (0.14, 0.019),
        (0.24, 0.027),
        (0.42, 0.019),
        (0.66, 0.009),
        (0.78, 0.005),
        (0.86, 0.006),
        (0.925, 0.011),
        (1, 0.032),
    ]


class Sedan(Skin, luxury.Saloon):
    def face(self, s, u, y, back=False, depth=0):
        # Ease the last 7% into the quarter panel with a common tangent.
        p = super().face(s, u, y, back, depth)
        if 0.93 < u < 1:
            p[0] += (
                s * self.x(self.tail if back else self.nose, y) * (1 - u) * ((u - 0.93) / 0.07) ** 2
            )
        return p

    section = [
        (0, 0.05),
        (0.075, 0.017),
        (0.13, 0.018),
        (0.212, 0.039),
        (0.32, 0.035),
        (0.52, 0.020),
        (0.73, 0.009),
        (0.795, 0.011),
        (0.86, 0.005),
        (0.905, 0.007),
        (0.956, 0.019),
        (1, 0.047),
    ]


def scene_for(c):
    scene = cars.init()
    if isinstance(c, Wagon):
        compact.finish_paint(c, scene)
    else:
        cars.textures(scene)
        cars.palette(c)
        if c.v:
            scene.mats["Paint"] = scene.mats["Body"]
            scene.mats["Brake strip"] = scene.mats["Ruby"]
    part("Car")
    return scene


def panels(c):
    scene = scene_for(c)

    def trim_pipe(m, points, r, *args, **kw):
        if np.isscalar(r):
            if m == "Seal" and min(p[1] for p in points) > 0.89:
                r *= 0.64
            elif m == "Chrome" and r >= 0.009 and min(p[1] for p in points) > 0.92:
                r *= 0.72
            elif m == "Roof" and r < 0.01:
                r *= 0.85
            elif m == "Piano" and r == 0.017:
                r *= 0.69
        pipe(m, points, r, *args, **kw)

    with ExitStack() as edits:
        for mod in (body, luxury):
            edits.enter_context(patch.object(mod, "pipe", trim_pipe))
        if c.v:
            luxury.shell(c)
            luxury.canopy(c)
        else:
            body.exterior(c, sliding=isinstance(c, Wagon))
            if isinstance(c, Wagon):
                trim.sides(c)
    groups = scene.pack()
    if c.v:
        # Match the end of each paint row to the analytic side normal.
        p, n, _, _ = groups["Fascia", "Paint"]
        for j in range(74, len(p), 75):
            x, y, z = p[j]
            h = 0.00025
            dy = (c.x(z, y + h) - c.x(z, y - h)) / (2 * h)
            n[j] = unit([np.sign(x), -dy, 0]) * np.sign(n[j, 0] * x)
        # The original moved the fuel seam down by 131 mm with a constant
        # offset, leaving it proud of the back wing. Fit the new outline below.
        p, n, f, uv = groups["Frame", "Seal"]
        mask = (p[:, 0] > 0.88) & (abs(p[:, 2] + 1.986) < 0.097) & (p[:, 1] > 0.736)
        p[mask, 0] = [c.x(z, y) - 0.004 for x, y, z in p[mask]]
    else:
        final_form(c, groups)
    return scene, groups


def refit(car, c):
    scene, groups = panels(c)
    for node, m, prim in car.parts():
        key = node["name"], m
        if key not in groups or m not in (
            "Body",
            "Paint",
            "Roof",
            "Seal",
            "Chrome",
            "Graphite",
            "Piano",
            "Blade",
            "Rose",
            "Machine",
        ):
            continue
        p, n, f, _ = groups[key]
        a = prim["attributes"]
        pos = car.array(a["POSITION"])
        old = car.array(prim["indices"]).ravel()[: f.size].reshape(-1, 3)
        assert len(p) <= len(pos) and np.array_equal(np.sort(old), np.sort(f)), key
        old[:] = f
        pos[: len(p)] = p - scene.origins[key[0]]
        car.array(a["NORMAL"])[: len(n)] = n


def hardware(c):
    # Slim finger pocket return and a lock barrel, on the correct moving leaf.
    for s, leaf in [(-1, "Door_R"), (1, "Door_L")]:
        rear = c.b - (0.137 if c.v or isinstance(c, Wagon) else 0.589)
        for name, z in [("Frame", rear), (leaf, c.b + 0.149)]:
            part(name)
            y = c.belt(z) - (0.114 if c.v else 0.119)
            if c.v and name == "Frame":
                z -= 0.564
                y += 0.018
            ring = []
            for t in lin(0, 2 * np.pi, 52):
                a, b = z + 0.069 * np.cos(t), y + 0.028 * np.sin(t)
                ring.append([s * (c.x(a, b) + 0.001), b, a])
            pipe("Seal", ring, 0.00165, 6, False)
            if name == leaf:
                o = np.array([s * (c.x(z, y) + 0.045), y, z + 0.05])
                disc("Chrome", o, s * X, 0.007, 0.003, 20)
                disc("Piano", o + s * X * 0.0016, s * X, 0.0044, 0.001, 18)
    part("Frame")
    if not c.v:
        # Roll the side of the white roof past the end of each dark post.
        for s in (-1, 1):
            grid(
                "Roof",
                [
                    [c.upper(s, z, t, d) for z in lin(c.d1, c.a1, 64)]
                    for t, d in [
                        (0.873, 0.006),
                        (0.885, 0.011),
                        (0.93, 0.012),
                        (0.96, 0.014),
                        (0.984, 0.012),
                        (0.993, 0.008),
                        (1, -0.003),
                    ]
                ],
            )

            # The last 15 mm of the post caps sit *above* the side rail.
            # Form a rounded return into the roof, tapering at both screens.
            def crown(z, d, h):
                fall = ease((z - c.d1) / 0.26) * ease((c.a1 - z) / 0.26)
                return np.array(c.upper(s, z, 1, d)) + Y * h * fall

            grid(
                "Roof",
                [
                    [crown(z, d, h) for z in lin(c.d1, c.a1, 58)]
                    for d, h in [
                        (0.011, -0.012),
                        (0.012, 0.008),
                        (0.009, 0.016),
                        (0.004, 0.020),
                        (-0.004, 0.021),
                        (-0.021, 0.019),
                        (-0.042, 0.007),
                    ]
                ],
            )
            # Cover the outer corner of the padded D post.
            grid(
                "Body",
                [
                    [
                        c.upper(s, (1 - t) * c.d0 + t * c.d1 + v, t, d)
                        for v, d in [
                            (0.004, 0),
                            (0.014, 0.008),
                            (0.032, 0.01),
                            (0.092, 0.01),
                            (0.101, 0.007),
                            (0.104, 0.001),
                        ]
                    ]
                    for t in lin(0.002, 0.874, 44)
                ],
            )
    z, y = (-1.986, 0.816) if c.v else (-1.201, 0.779)
    path = rect(0.176, 0.144, 0.027, 6, 4)

    def lip(scale, d):
        return [
            (c.x(z + a * scale, y + b * scale) + d, y + b * scale, z + a * scale) for a, b in path
        ]

    if c.v:
        pipe("Seal", lip(1, 0.0007), 0.0023, 7, False)
    grid("Body", [lip(0.974, 0.0002), lip(0.96, 0.0018), lip(0.945, 0.002), lip(0.917, -0.0004)])
    pipe(
        "Seal",
        [(c.x(z + 0.083, b) + 0.002, b, z + 0.083) for b in lin(y - 0.012, y + 0.012, 6)],
        0.002,
        6,
    )
