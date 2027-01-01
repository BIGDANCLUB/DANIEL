"""Re-evaluate exterior patches only. Keep the source vertex order for baked occlusion."""

import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cars3d"))
import body
import cars
from finish import final_form
from mesh import curve, ease


class Press(cars.Car):
    def x(self, z, y):
        h = self.belt(z)
        k = (y - self.sill) / (h - self.sill)
        # A long convex panel with a short reverse curve below the shoulder.
        profile = [
            (0, 0.05),
            (0.042, 0.021),
            (0.091, 0.015),
            (0.136, 0.018),
            (0.184, 0.039),
            (0.225, 0.045),
            (0.32, 0.039),
            (0.55, 0.019),
            (0.705, 0.011),
            (0.770, 0.010),
            (0.804, 0.012),
            (0.839, 0.006),
            (0.879, 0.0045),
            (0.917, 0.008),
            (0.957, 0.02),
            (1, 0.047),
        ]
        inset = curve(profile, k)
        r = min(np.hypot(z - w, max(0, y - self.R)) for w in (self.fw, self.rw))
        flare = np.exp(-((max(0, r - self.R - 0.048) / 0.117) ** 2)) * ease(
            (0.91 - k) / 0.26
        )
        blend = (
            ease((z - self.tail) / 0.26)
            * ease((self.nose - z) / 0.23)
            * ease((1 - k) / 0.08)
        )
        pressed = (
            self.W
            - inset * (1 - flare)
            - (0.0015 + 0.005 * ease((0.39 - k) / 0.2)) * flare
        )
        return (1 - blend) * super().x(z, y) + blend * pressed


def refinish(car):
    c = Press("van")
    scene = cars.init()
    cars.textures(scene)
    cars.palette(c)
    cars.part("Car")
    pipe, grid, bow = body.pipe, body.grid, body.bow

    def trim(m, points, r, *args, **kw):
        if np.isscalar(r):
            if m == "Seal" and min(p[1] for p in points) > 1:
                r *= 0.67
            if m == "Roof":
                r *= 0.70
        pipe(m, points, r, *args, **kw)

    def rails(m, rows, *args, **kw):
        p = np.asarray(rows)
        if m == "Chrome" and p.shape == (4, 27, 3):
            # Keep the outer ends buried in the surround as the rail narrows.
            p[:, :, 1] = p[:, :, 1] * 0.68 + p[:, :, 1].mean(0) * 0.32
        grid(m, p, *args, **kw)

    def hood(c, s, u, t):
        x, y, z = bow(c, s, u, t)
        ridge = u - 0.544 - 0.232 * t
        y -= np.sin(np.pi * t) * (
            0.013 * np.exp(-(((ridge - 0.062) / 0.093) ** 2))
            - 0.006 * np.exp(-(((ridge + 0.02) / 0.089) ** 2))
        )
        return x, y, z

    body.pipe, body.grid, body.bow = trim, rails, hood
    try:
        cars.exterior(c)
    finally:
        body.pipe, body.grid, body.bow = pipe, grid, bow
    groups = scene.pack()
    final_form(c, groups)
    for node, m, prim in car.parts():
        part = node["name"]
        if (part, m) not in groups or m not in (
            "Body",
            "Seal",
            "Chrome",
            "Roof",
            "Piano",
            "Graphite",
        ):
            continue
        p, n, f, _ = groups[part, m]
        attrs = prim["attributes"]
        pos, norm = car.array(attrs["POSITION"]), car.array(attrs["NORMAL"])
        # Interior door trim follows the exterior prefix in the production file.
        assert len(p) <= len(pos)
        ids = car.array(prim["indices"]).ravel()[: f.size].reshape(-1, 3)
        assert np.array_equal(np.sort(ids), np.sort(f))
        ids[:] = f
        pos[: len(p)] = p - scene.origins[part]
        norm[: len(p)] = n
