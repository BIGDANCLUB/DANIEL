import numpy as np
from numpy import cos, pi, sin

from model import G, S, chart, mix, rgb


def cloth(actor):
    # Six swatches. The white gutter is for other parts using the
    # same material (including fingernails and the lining of the hair).
    a = np.full((2 * 512, 3 * 384), 255, np.float32)
    u, v = chart(368, 496)
    for j, (nu, nv) in enumerate(
        [(34, 48), (20, 17), (13, 76), (42, 38), (26, 51), (34, 44)]
    ):
        f = (u * nu * 1.6 + v * nv) * 2 * pi
        grain = 0.027 * (1 + sin(f * 2) * cos(2 * pi * u * nu))
        if j == 2:
            grain = 0.091 * (1 + cos(f)) + 0.057 * (1 + cos(f * 0.32))
        if j == 5:
            diamond = cos(2 * pi * 26 * u) + cos(2 * pi * 13 * v)
            grain = (
                0.014 * (1 + sin(f) * cos(f * 0.88))
                + 0.024 * G(diamond, 0.29)
                + 0.013 * S(-0.42, 0.42, diamond)
            )
        x, y = np.minimum(u, 1 - u), np.minimum(v, 1 - v)
        margin = 0.046 if j == 1 else 0.023
        edge = np.minimum(x, y * nv / nu)
        stitch = G(x - margin, 0.005) * S(-0.73, 0.1, cos(2 * pi * v * nv))
        stitch += G(y - margin * nu / nv, 0.005 * nu / nv) * S(
            -0.73, 0.1, sin(2 * pi * u * nu)
        )
        depth = 0.22 * G(edge, 0.014) + 0.20 * stitch
        if j == 1:
            depth += 0.16 * G(v - 0.103, 0.013) + 0.105 * G(v - 0.145, 0.033)
        if j == 2:
            depth = 0.31 * G(x, 0.067) + 0.16 * G(u - 0.612, 0.062) * G(v, 0.56)
        if j == 3:
            depth = 0.15 * G(x, 0.01) + 0.19 * G(x - 0.025, 0.004) * S(
                -0.7, 0.1, sin(2 * pi * v * nv)
            )
        if j == 4:
            depth = 0.13 * G(y, 0.018)
        if j == 5:
            depth = 0.08 * G(x, 0.018) + 0.08 * stitch
        if actor == "kowamote" and j == 5:
            q = v + 0.026 * sin(6 * u + v * 2)
            grain = (
                0.17 + 0.09 * sin(q * 164) + 0.053 * sin(q * 316) + 0.03 * cos(q * 76)
            )
            depth = 0.06 * cos(q * 65)
        left, top = j % 3 * 384 + 8, j // 3 * 512 + 8
        a[top : top + 496, left : left + 368] = 255 * (1 - grain - depth)
    return a


def swatch(p, grid, j):
    if p.i not in p.model.painted:
        if not hasattr(p.model, "weave"):
            p.model.texture(p.i, cloth(p.actor))
            p.model.weave = p.model.g["materials"][p.i]["pbrMetallicRoughness"][
                "baseColorTexture"
            ]
        else:
            p.model.g["materials"][p.i]["pbrMetallicRoughness"]["baseColorTexture"] = (
                p.model.weave
            )
        p.model.painted.add(p.i)
    uv = p.a["TEXCOORD_0"]
    h, w = grid.shape
    uv[grid, 0] = (j % 3 * 384 + 8.5 + np.linspace(0, 367, w)) / 1152
    uv[grid, 1] = (j // 3 * 512 + 8.5 + np.linspace(0, 495, h)[:, None]) / 1024


def tailor(p):
    mat = p.mat
    name = p.actor
    k = p.id
    if mat in ("Brass and buttons", "Steel"):
        nx, ny, _nz = p.norm.T
        p.c[:] = (
            p.c * (0.82 + 0.29 * S(-0.4, 0.28, ny))[..., None]
            + rgb(0x493F2C) * G(ny + 0.21 * nx - 0.36, 0.107)[..., None]
        )
    if name == "tokuda":
        if mat in ("Tunic folds", "folds"):
            knit(p)
        return
    if mat not in ("Tailoring", "Two sided fabric", "Shrine silk and trim", "twill"):
        return
    if mat != "twill":
        p.a.setdefault("TEXCOORD_0", np.zeros((len(p.pos), 2), "f"))
    x, y, _z = p.pos.T * 1000
    x = abs(x)
    light = np.ones_like(x)
    if k == 11 and mat == "Tailoring":
        if name in ("mob1", "staff"):
            p.c[:] = mix(p.c, 255, 0.052)
        t = p.norm[:, 1]
        light += 0.064 * t - 0.15 * G(t + 0.61, 0.29)
        for at, tilt, amp in [
            (219, 18, 0.16),
            (276, 21, 0.21),
            (336, -34, 0.16),
            (394, 17, 0.24),
            (424, -18, 0.16),
            (508, 15, 0.14),
        ]:
            d = x - at + tilt * t
            light += (
                amp
                * (0.6 * G(d - 10, 6) - G(d, 6.6))
                * (0.32 + 0.68 * S(0.68, -0.3, t))
            )
    if k in (10, 13, 14) and mat != "Two sided fabric":
        light -= 0.18 * G(x - 136, 29) * G(y - 1312, 92)
        light -= 0.12 * G(y - 1402 + 0.26 * x, 19) * S(93, 35, x)
        for at, slope, amp in [
            (1258, 0.49, 0.24),
            (1196, 0.31, 0.17),
            (1184, -0.47, 0.18),
            (1132, -0.22, 0.22),
        ]:
            d = y - at - slope * (x - 117)
            light += amp * (0.62 * G(d + 10, 6) - G(d, 7.8)) * G(x - 122, 42)
    if name == "husband":
        light = 1 + 0.60 * (light - 1)
    if name in ("staff", "mob1") and k in (9, 10, 11):
        light = 1 + 0.64 * (light - 1)
        p.c *= np.array([1.035, 1.05, 1.03])
    p.c *= light[:, None]
    for grid in p.grids():
        h, w = grid.shape
        u, v = np.linspace(0, 1, w), np.linspace(0, 1, h)[:, None]
        if k == 7 and name == "police":
            if w == 85:
                swatch(p, grid, 0)
                f = (
                    1.09
                    + 0.19 * cos(12 * pi * u) * G(v - 0.51, 0.31)
                    - 0.12 * G(v - 0.92, 0.16)
                )
                p.c[grid] *= f[..., None]
                if h == 13:
                    p.c[grid] *= (0.66 + 0.41 * S(0, 0.36, v))[..., None]
                    p.pos[grid[-1], 1] -= 0.009 * S(0.041, 0.09, p.pos[grid[-1], 2])
                    p.model.put(p.p["attributes"]["POSITION"], p.pos)
            if w == 65:
                swatch(p, grid, 0)
                p.c[grid] += rgb(0x252639) * G(u + 0.08 * v - 0.34, 0.075)[..., None]
        if k == 13 and name == "police":
            if w == 28:
                swatch(p, grid, 3)
            if w == 23:
                swatch(p, grid, 1)
                p.c[grid] *= (1 + 0.35 * G(v - 0.12, 0.08) - 0.24 * G(v - 0.28, 0.09))[
                    ..., None
                ]
            if w == 13:
                swatch(p, grid, 2)
            if w in (17, 54):
                swatch(p, grid, 4)
                a = u if w == 17 else v
                silver = S(0.16, 0.29, np.minimum(a, 1 - a))
                p.c[grid] = mix(
                    p.c[grid],
                    rgb(0xFCFFFF),
                    silver * (0.17 + 0.8 * G(v + 0.41 * u - 0.47, 0.11)),
                )
        if k == 9 and w in (49, 30):
            swatch(p, grid, 0)
        if k == 9 and name == "mob1":
            if w == 23 and h == 16:
                swatch(p, grid, 1)
            if (h, w) in [(40, 23), (23, 10), (17, 24)]:
                swatch(p, grid, 2)
        if k == 10 and w == 35:
            swatch(p, grid, 3)
        if k == 11 and h > 40:
            swatch(p, grid, 4)
        if name in ("mob2", "mob3"):
            if k == 9:
                swatch(p, grid, 0)
                p.c[grid] *= (1.06 - 0.27 * G(v - 0.89, 0.12))[..., None]
            if k == 10 and w == 70:
                swatch(p, grid, 3)
                p.c[grid] *= (
                    1
                    + 0.061 * G(u - 0.057, 0.03)
                    - 0.135 * G(u - 0.12, 0.056)
                    - 0.14 * G(v - 0.96, 0.016)
                )[..., None]
            if k == 10 and w in (29, 30):
                swatch(p, grid, 1 if w == 29 else 0)
                p.c[grid] *= (
                    1
                    + 0.07 * G(v - 0.047, 0.038)
                    - 0.13 * G(v - 0.134, 0.066)
                    - 0.19 * G(u - 0.94, 0.072)
                )[..., None]
        if mat == "twill":
            if w == 57:
                p.c[grid] *= (1 + 0.09 * cos(6 * pi * u + 2 * v) * G(v - 0.64, 0.41))[
                    ..., None
                ]
            # Folds radiate from the waistband and strap attachment.
            if w == 57:
                d = np.minimum(u, 1 - u)
                fold = d - 0.04 - 0.225 * (1 - v)
                p.c[grid] *= (
                    1.04
                    + 0.13 * G(d - 0.05, 0.021)
                    - 0.24 * G(v - 0.146, 0.03)
                    + (0.19 * G(fold - 0.043, 0.034) - 0.26 * G(fold, 0.027))
                    * S(0.22, 0.91, v)
                )[..., None]
            if w in (10, 55, 53):
                seam = np.minimum(u, 1 - u) if w == 10 else np.minimum(v, 1 - v)
                p.c[grid] *= (
                    1.07 - 0.24 * G(seam, 0.11) + 0.15 * G(seam - 0.139, 0.052)
                )[..., None]
        if name == "priest" and mat == "Shrine silk and trim":
            a = 2 * pi * u
            if w == 121:
                swatch(p, grid, 5)
                yy = 1084 + 378 * v
                d = yy - 1178 - 38 * abs(sin(a))
                pleat = sin(12 * a + 0.01 * yy) + 0.54 * cos(19 * a - 0.014 * yy)
                tone = 1.048 + 0.039 * pleat - 0.058 * G(pleat + 1, 0.44)
                tone += (
                    0.045 * G(d + 26, 17)
                    - 0.084 * G(d, 15)
                    - 0.13 * G(yy - 1428, 18) * G(u - 0.5, 0.12)
                )
                p.c[grid] *= tone[..., None]
            if w == 55 and h == 71:
                swatch(p, grid, 5)
                crease = v + 0.14 * cos(a) + 0.08 * sin(a)
                tone = (
                    1.057
                    - 0.068 * G(crease - 0.44, 0.026)
                    - 0.065 * G(crease - 0.49, 0.019)
                )
                tone += 0.051 * sin(7 * pi * v + 0.8 * cos(a)) - 0.112 * G(
                    v - 0.958, 0.017
                )
                p.c[grid] *= tone[..., None]
            if w in (59, 81, 193):
                swatch(p, grid, 5)
            if w == 105:
                swatch(p, grid, 4)
                p.c[grid] *= (1 + 0.14 * cos(14 * a) * sin(v * pi))[..., None]
        if name == "mob3" and k == 10 and w == 29:
            p.c[grid] *= (1 - 0.26 * G(v - 0.29 - 0.07 * sin(pi * u), 0.042))[..., None]
        if name == "husband":
            if w == 43 and h == 29:
                swatch(p, grid, 0)
                d = np.minimum(u, 1 - u)
                p.c[grid] *= (
                    1.02
                    - 0.16 * G(d - 0.019, 0.018)
                    + 0.129 * G(d - 0.05, 0.022)
                    - 0.092 * G(v - 0.81 + 0.52 * d, 0.05) * S(0.45, 0.18, d)
                )[..., None]
            if w == 81:
                # Shadow cast by the pouch and compression above the ribbing.
                d = abs(x[grid] - 110)
                p.c[grid] *= (
                    1.08
                    - 0.13 * G(v - 0.873, 0.015)
                    - 0.14 * G(d, 8) * G(v - 0.82, 0.067)
                )[..., None]
            if w == 37:
                swatch(p, grid, 4)
                p.c[grid] *= (
                    1
                    + 0.154 * G(u - 0.94, 0.051)
                    - 0.2 * G(u - 0.847, 0.04)
                    - 0.28 * G(u - 0.45, 0.16)
                )[..., None]
            if w == 65 or w == 73:
                swatch(p, grid, 0)
            if w in (49, 81):
                shoulder = (
                    S(102, 157, x[grid]) * S(207, 174, x[grid]) * S(1371, 1413, y[grid])
                )
                p.c[grid] = mix(p.c[grid], rgb(0x909198), 0.74 * shoulder)
            if w == 81:
                drape = x[grid] - 46 + 4 * sin(y[grid] * 0.032)
                p.c[grid] *= (1 - 0.101 * G(drape, 6) * G(y[grid] - 1324, 71))[
                    ..., None
                ]
        if name == "kowamote" and k == 10:
            if w == 17:
                swatch(p, grid, 0)
                p.c[grid] *= (
                    1
                    + 0.21 * G(u - 0.81, 0.12)
                    - 0.21 * G(u - 0.18, 0.12)
                    - 0.23 * G(v - 0.95, 0.064)
                )[..., None]
            if w == 25:
                swatch(p, grid, 2)
                p.c[grid] *= (
                    1.15 + 0.22 * G(u - 0.32, 0.19) - 0.27 * G(v - 0.154, 0.026)
                )[..., None]
            if w == 99:
                swatch(p, grid, 4)
                p.c[grid] *= (1.12 + 0.084 * cos(32 * pi * u + v * 3))[..., None]
        if name == "kowamote" and k == 7 and w == 47:
            swatch(p, grid, 5)
            p.c[grid] *= 1.17


def knit(p):
    sleeve = p.id == 11
    u, v = chart(512, 384)
    a = u * 2 * pi
    if sleeve:
        x = 102 + 504 * v
        c = 1 + 0.07 * sin(a) + 0.03 * cos(4 * a + v)
        for centre in (
            390 - 37 * sin(a),
            457 + 30 * sin(a),
            493 - 36 * sin(a),
            535 + 12 * cos(3 * a),
        ):
            d = x - centre
            c = c + (0.075 * G(d + 18, 13) - 0.24 * G(d, 11)) * (
                0.33 + 0.67 * S(-0.43, 0.86, cos(a))
            )
        c -= 0.12 * G(x - 222 + 22 * sin(a), 6)
    else:
        x = 179 * abs(sin(a))
        y = 416 + 45 * np.maximum(0, cos(a)) ** 2 + 642 * v
        c = 1 - 0.16 * abs(sin(a)) ** 4 + 0.042 * sin(9 * a + 4 * v)
        for d, span in [
            (y - 788 + 1.04 * x, G(x - 125, 63)),
            (y - 930 + 1.2 * x, G(x - 150, 59)),
            (x - 113 + 0.21 * (y - 908), G(y - 925, 135)),
        ]:
            c += span * (0.092 * G(d - 23, 15) - 0.186 * G(d, 14))
        c -= 0.147 * G(v - 0.02, 0.017) + 0.13 * G(v - 0.978, 0.006) * S(
            -0.68, -0.24, cos(100 * a)
        )
    c += 0.011 * sin(102 * a + v * 64) * cos(173 * v)
    p.model.texture(p.i, c[..., None] * rgb(0x939267))
