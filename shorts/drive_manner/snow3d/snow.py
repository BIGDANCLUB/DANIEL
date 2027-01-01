"""DM-025. Local car coordinates, +Z forward. Read the source GLBs without importing materials."""

from common_snow import *
from fit import height_map, panels


def roof(van, H):
    # A single closed mesh with a rolled lower edge, shared vertices across all six faces.
    raw, _, f, _ = cube((48, 10, 84), False)
    q, idx = np.unique(raw.round(6), axis=0, return_inverse=True)
    f = idx.reshape(-1)[f]
    r = V([0.19, 0.87, 0.11])
    center = np.clip(q, r - 1, 1 - r)
    u, t, v = (center + r * unit((q - center) / r)).T
    t = 0.5 * t + 0.5
    b = ripple(u * 0.86, v * 1.44, 14)
    l = ripple(v * 1.5, u * 0.77, 28)
    edge = np.maximum(abs(u), abs(v)) ** 7

    def shape(start, end, depth, spread, slide=0, thin=False):
        z = (start + end) / 2 + v * (end - start) / 2
        if van:
            # Concentrate rows on both windscreen seams. The lower skin then
            # follows the two sharp turns even between the sampled poses.
            grid = np.linspace(-2.65, 2.68, 2001)
            arc = (
                grid
                + 0.21 * np.tanh((grid - 0.777) / 0.096)
                + 0.215 * np.tanh((grid - 1.677) / 0.084)
                + 0.157 * np.tanh((grid - 1.177) / 0.253)
            )
            i, j = np.interp([start, end], grid, arc)
            bend = np.interp(i + (j - i) * (0.5 + 0.5 * v), arc, grid)
            z = z + (bend - z) * (1 - 0.69 * t)
        z += 0.025 * b * edge
        # Widen along the A-pillars. Roll the front edge in over the lights.
        z -= u**4 * (0.065 * v + slide * 0.115)
        x = u * (spread + 0.086 * np.clip((z - 0.64) / 0.86, 0, 1) - 0.025 * v**4) + 0.029 * l * edge
        if thin:
            x += 0.054 * b
            z += 0.09 * l
        if van:
            limit = np.interp(
                z,
                [-2.3, -1.94, 0.48, 0.8, 1.5, 1.94, 2.46],
                [0.68, 0.752, 0.752, 0.74, 0.82, 0.863, 0.72],
            )
            a = H(np.minimum(abs(x), limit), z.clip(-2.20, 2.36))
            # Keep the roof aerial under the moving blanket.
            top = H(np.minimum(abs(x) * 0.82, limit - 0.045), z.clip(-2.15, 2.31))
            a = np.where(a < 0.94, top - 0.055, a)
            top = np.where(top < 0.94, 1.06, top)
            a = np.where((abs(x) < 0.13) & (z < -1.78), np.minimum(a, 1.895), a)
            top = np.where((abs(x) < 0.15) & (z < -1.78), np.minimum(top, 1.894), top)
        else:
            a = H(np.minimum(abs(x), 0.58), z.clip(-1.33, 0.42))
            a = np.clip(a, 1.455, 1.52)
            top = 1.522 - 0.042 * u**2 - 0.029 * v**4
        s = ripple(u * 1.05, v * 1.56, 3)
        a -= 0.004
        if 0 < slide < 1:
            a += 0.014 * np.exp(-(((z - 1.016) / 0.375) ** 4))
        # Deepening ridge where the slab folds at the foot of the glass.
        h = depth * (
            1
            + 0.052 * b
            + 0.028 * l
            - 0.10 * edge
            + slide * (0.22 * np.exp(-(((z - 1.67) / 0.32) ** 2)) + 0.062 * s)
        )
        if thin:
            h *= 0.65 + 0.54 * s
        y = (
            a
            + (top - a + h) * t
            + 0.011 * edge * np.sin(13 * b + 5 * l + 7 * t) * t
            - edge
            * (0.028 + 0.024 * (1 + b) ** 2)
            * (1 - t) ** 2
            * np.clip((np.maximum(abs(u), abs(v)) - 0.78) / 0.18, 0, 1)
        )
        return np.stack([x, y, z], 1)

    dims = (-2.235, 0.827, 0.376, 0.846) if van else (-1.412, 0.494, 0.252, 0.688)
    p = shape(*dims)
    with node("RoofSnow"):
        mat("Roof powder", diff="Powder", rough=0.88, both=True, em="deedff", glow=0)
        add(
            "Roof powder",
            p,
            Y,
            f,
            p[:, [0, 2]] + np.stack([u**5, v**5], 1) * (0.38 * (1 - t))[:, None],
            shade(t - 0.08 * edge + 0.05 * l),
        )
        targets = keys[S.name] = {}
        if van:
            # Intermediate support samples for the three segments, especially at the
            # header and cowl where a straight line would cut through the glass.
            targets["creepContact"] = shape(-1.8725, 1.1455, 0.379, 0.843, 0.10)
            targets["creep"] = shape(-1.51, 1.464, 0.378, 0.84, 0.2)
            targets["foldContact"] = shape(-1.02, 1.754, 0.384, 0.841, 0.39)
            targets["fold"] = shape(-0.53, 2.043, 0.39, 0.842, 0.58)
            targets["slideContact"] = shape(0.027, 2.26, 0.422, 0.85, 0.79)
            targets["slide"] = shape(0.584, 2.478, 0.454, 0.858, 1)
        targets["thin"] = shape(
            dims[0] + 0.08, dims[1] - 0.07, 0.083 if van else 0.037, dims[3] - 0.067, thin=True
        )


def frost():
    # Sample the two original 49 x 25 glass grids. Outer border -> ragged hole.
    left, right = [p.reshape(49, 25, 3) for n, m, p, f in panels(True) if m == "Windshield"]
    pane = np.concatenate([left[:, ::-1], right[:, 1:]], axis=1)

    def sample(u, v):
        i = np.clip(np.floor(u).astype(int), 0, 47)
        j = np.clip(np.floor(v).astype(int), 0, 47)

        def row(k):
            return pane[k, i] + (pane[k, i + 1] - pane[k, i]) * (u - i)[..., None]

        return row(j) + (row(j + 1) - row(j)) * (v - j)[..., None]

    with node("GlassFrost"):
        # Parameterise the pane by arc length instead of the tightly sampled seal rows.
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pane[:, 24], axis=0), axis=1))]
        a = np.linspace(0, 1, 48, endpoint=False)
        u = np.r_[a, 1 + 0 * a, 1 - a, 0 * a, 0.0]
        v = np.r_[0 * a, a, 1 + 0 * a, 1 - a, 0.0]
        theta = np.arctan2(v - 0.495, (u - 0.221) * 1.57)
        r = 0.167 * (
            1 + 0.054 * np.sin(11 * theta) + 0.032 * np.cos(24 * theta) + 0.056 * np.sin(6 * theta)
        )
        u0 = 0.221 + r * np.cos(theta) / 1.57
        v0 = 0.495 + r * np.sin(theta)
        t = np.linspace(0, 1, 42)[:, None]
        x = u0 + t * (u * 1.035 - 0.0175 - u0)
        z = v0 + t * (v * 1.059 - 0.026 - v0)
        idx = (
            np.interp(z.clip(0, 1) * arc[-1], arc, np.arange(49))
            + np.minimum(0, z) * 91
            + np.maximum(0, z - 1) * 111
        )
        p = sample(x * 48, idx)
        k = ripple(p[..., 0] * 2, p[..., 2] * 2.3, 3)
        h = 0.025 + 0.008 * k + 0.014 * np.exp(-t * 36) + 0.033 * np.exp(-np.maximum(z, 0) * 12)
        n = unit(np.cross(np.gradient(pane, axis=1), np.gradient(pane, axis=0)))
        normal = n[idx.round().astype(int).clip(0, 48), (x * 48).round().astype(int).clip(0, 48)]
        outer = p + normal * h[..., None]
        inner = p - normal * 0.002
        surface("Powder", outer, rev=True, c=shade(0.82 + 0.16 * k - 0.24 * np.exp(-t * 25)), loop=True)
        surface("Powder", inner, c=shade(0.68 + 0.18 * k), loop=True)
        for j in [0, -1]:
            surface(
                "Powder",
                [inner[j], (inner[j] + outer[j]) * 0.5 + normal[j] * 0.004, outer[j]],
                c="c0d4ed",
                loop=True,
                rev=j < 0,
            )


def sides(H):
    with node("SideSnow"):

        def bonnet(x, z):
            return (
                H(np.clip(x, -0.815, 0.815), np.minimum(2.344 - 0.175 * (x / 0.86) ** 4, 1.988 + z))
                - 0.008
            )

        cap(0, 0, 1.988, 1.706, 0.121, 0.731, (38, 3, 22), 4, bonnet)
        for s in (-1, 1):
            with node("DoorSnowR" if s < 0 else "DoorSnowL"):
                with pose((s * 1.045, 1.319, 0.981), ry(-s * 0.19)):
                    cap(0, 0, 0, 0.25, 0.084, 0.16, (8, 2, 5), s)
                    lump(0.075 * s, 0.016, -0.014, 0.066, 0.046, 0.073, 2)
                with pose((s * 0.902, 1.164, 0.43), rx(0.034)):
                    cap(0, 0, 0, 0.095, 0.055, 1.19, (2, 2, 17), 0.43)
            for z, d, y in [(-1.812, 0.584, 1.246), (-0.86, 1.159, 1.203), (1.239, 0.388, 1.146)]:
                with pose((s * 0.902, y, z), rx(0.034)):
                    cap(0, 0, 0, 0.095, 0.055, d, (2, 2, 17), z)
            lump(0.742 * s, 1.178, 1.704, 0.126, 0.078, 0.103, s)
        cap(0, 1.217, -2.36, 1.26, 0.054, 0.103, (21, 1, 2))
    with node("RoofLeft"):
        for x, z, w, d in [
            (-0.42, -1.68, 0.62, 0.81),
            (0.39, -1.48, 0.72, 1.24),
            (-0.635, -0.485, 0.187, 1.57),
            (0.62, 0.017, 0.2, 0.62),
            (-0.18, -1.92, 0.95, 0.32),
        ]:
            cap(
                x,
                0,
                z,
                w,
                0.051,
                d,
                (11, 1, 15),
                z,
                lambda u, v: H((u + x).clip(-0.72, 0.72), v + z) - 0.011,
            )


def wiper():
    with node("SnowWiper", (-0.66, 1.199, 1.508)):
        p = [
            (0, 0, 0),
            (0.048, 0.393, 0.313),
            (0.118, 0.566, 0.291),
            (0.295, 0.733, 0.136),
            (0.474, 0.855, -0.006),
        ]
        tube("Graphite", p, [0.034, 0.028, 0.022, 0.017, 0.016], 9)
        beam("Steel", p[2], p[3], 0.009, 0.032, 0.002)
        disc("Rubber", *p[4], 0.044, 0.046)
        disc("Steel", p[4][0], p[4][1], p[4][2] + 0.028, 0.017, 0.012)
        with node("WiperTip", p[4]):
            for i in [-1, 1]:
                beam("Graphite", (0, 0, 0), (0.173 * i, -0.047, -0.042), 0.028, 0.022, 0.005)
            for h, m in [(0, "Graphite"), (-0.021, "Rubber")]:
                tube(
                    m,
                    [
                        (x, h - 0.051 - 0.16 * x * x, -0.041 - 0.23 * x * x)
                        for x in np.linspace(-0.349, 0.349, 18)
                    ],
                    0.013,
                    8,
                )
            for i in [-1, 1]:
                box("Graphite", 0.342 * i, -0.08, -0.073, 0.036, 0.041, 0.044, 0.006)


def head():
    with node("HeadSnow"):
        lump(0, 0.312, 0.002, 0.151, 0.097, 0.174, 1, 40)
        lump(-0.037, 0.294, 0.122, 0.093, 0.055, 0.065, 11, 24)
        for s in [-1, 1]:
            lump(0.112 * s, 0.24, -0.055, 0.051, 0.094, 0.096, s, 22)
            lump(0.173 * s, 0.009, 0.012, 0.153, 0.081, 0.141, 15 + s, 26)
            lump(0.227 * s, -0.032, 0.077, 0.088, 0.081, 0.081, s, 24)
        lump(0, 0.05, -0.105, 0.18, 0.118, 0.064, 2, 18)


def props():
    with node("Brush"):
        cyl("Steel", 0, 0.393, 0, 0.014, 0.99, 20)
        for y, l in [(0, 0.246), (0.477, 0.22)]:
            cyl("Rubber", 0, y, 0, 0.023, l, 24, b=0.006)
            for i in [-1, 1]:
                cyl("Enamel", 0, y + i * l * 0.448, 0, 0.024, 0.017, 24, "ff8b28", 0.004)
            for i in range(-6, 7):
                cyl("Graphite", 0, y + i * 0.013, 0, 0.024, 0.005, 16)
        cyl("Graphite", 0, 0.729, 0, 0.022, 0.074, 20, b=0.004)
        for y in [0.702, 0.742, 0.755]:
            cyl("Enamel", 0, y, 0, 0.0225, 0.005, 20, "f0761c")
        box("Enamel", 0, 0.907, 0, 0.412, 0.063, 0.063, 0.018, "f6611c")
        box("Graphite", 0, 0.926, 0.025, 0.382, 0.049, 0.032, 0.009)
        disc("Graphite", 0, 0.876, 0, 0.053, 0.083)
        disc("Nickel", 0, 0.876, 0.046, 0.026, 0.011)
        box("Rubber", 0, 0.928, -0.061, 0.397, 0.013, 0.071, 0.004)
        R = Random(322)
        for j in range(5):
            for i in range(-23, 24):
                x = 0.008 * i
                z = 0.012 * j - 0.016
                tube(
                    "Enamel",
                    [
                        (x, 0.935, z),
                        (x * 1.052, 0.984, z + 0.009),
                        (x * 1.116, 1.026 + R.random() * 0.011, z + 0.016),
                    ],
                    [0.0046, 0.004, 0.0035],
                    5,
                    R.choice(["2c425b", "416380", "233450", "74a3b7"]),
                )
    for i, (w, h, d) in enumerate([(0.085, 0.075, 0.083), (0.137, 0.091, 0.128), (0.16, 0.139, 0.132)]):
        with node("Clump" + "ABC"[i]):
            lump(0, 0, 0, w, h, d, i + 2, 24)
            for j in range(2 + i):
                lump(
                    0.78 * w * cos(2.4 * j),
                    0.48 * h * sin(4 * j),
                    0.69 * d * sin(2.4 * j),
                    w * 0.44,
                    h * 0.6,
                    d * 0.46,
                    j + 1,
                    14,
                )
    with node("Pile"):
        R = Random(913)
        lump(0, 0.02, 0, 0.913, 0.357, 0.651, 8, 36)
        for i in range(57):
            a = i * 2.4
            r = R.uniform(0.11, 1.36)
            w = R.uniform(0.111, 0.27) if r < 0.93 else R.uniform(0.03, 0.118)
            lump(r * cos(a), 0.308 * max(0, 1 - r**2), r * 0.71 * sin(a), w, 0.86 * w, w * 0.866, i, 14)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["vansnow", "compactsnow", "props"]:
        palette()
        if name == "props":
            props()
        else:
            van = name == "vansnow"
            H = height_map(van)
            roof(van, H)
            if van:
                frost()
                sides(H)
                wiper()
                head()
        scene(name)
