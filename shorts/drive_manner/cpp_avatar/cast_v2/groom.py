import numpy as np
from numpy import cos, pi, sin

from model import G, S, chart, mix, rgb, unit


def fibres(q):
    return (
        0.41 * sin(47 * q + sin(7 * q))
        + 0.32 * sin(116 * q)
        + 0.21 * cos(233 * q + sin(56 * q))
        + 0.24 * sin(21 * q)
    )


def texture(p):
    name = p.actor
    u, v = chart(1536, 512)
    if name == "police":
        q = 16 * (u - 0.022 * sin(6.6 * v - 1.06) + 0.004 * sin(47 * u + 13 * v))
        f = fibres(q)
        silver = S(0.57, 0.93, 0.57 * sin(93 * q) + 0.46 * cos(37 * q))
        c = mix(rgb(0x24222F), rgb(0x55525C), G(u - 0.145, 0.155))
        c = c * (0.89 + 0.34 * f + 0.08 * sin(13 * q))[..., None]
        c += (
            rgb(0xB9B7AF)
            * (silver * (0.23 + 0.66 * G(u - 0.14, 0.149)) * G(v - 0.52, 0.38))[
                ..., None
            ]
        )
        c += (
            rgb(0x494659)
            * (G(v - 0.41 - 0.073 * u - 0.016 * sin(19 * q), 0.067) * (0.62 + 0.5 * f))[
                ..., None
            ]
        )
        return c
    bob = name == "mob2"
    dark = {
        "mob1": 0x363441,
        "priest": 0x383746,
        "mob2": 0x6D4539,
    }.get(name, 0x34313B)
    tile = np.floor(u * 16)
    x = u * 16 - tile
    ridge = sin(pi * x)
    q = x + tile * 1.317 + (0.053 * sin(7 * v + tile) + 0.05 * v) * ridge
    f = fibres(q)
    c = (
        rgb(dark)
        * (0.78 + 0.33 * ridge + 0.34 * f + 0.086 * sin(15 * q) - 0.16 * v)[..., None]
    )
    hi = 0.34 if bob else 0.287 if name in ("mob1", "priest") else 0.361
    band = v - hi + 0.018 * sin(6 * q) + 0.009 * sin(29 * q) + 0.006 * f
    c += (
        rgb(0x664537 if bob else 0x484452)
        * ((0.61 * G(band, 0.055) + 0.51 * G(band, 0.017)) * (0.58 + 0.7 * f) * ridge)[
            ..., None
        ]
    )
    c += (
        rgb(0x271F18 if bob else 0x16151E)
        * (G(q % 1 - 0.33, 0.07) * G(v - 0.44, 0.4))[..., None]
    )
    if p.mat == "Grey temples":
        c = mix(c, rgb(0xE5E2DF), 0.22 + 0.55 * S(-0.05, 0.64, f) + 0.13 * sin(17 * q))
    return c


def ribbon(p, grid, u, v, width, lift, tone, tail=0):
    # Interpolate on the original guide. The taper can run a few mm
    # past the last control row, where the short hairs break the outline.
    h, w = grid.shape
    t = np.linspace(0, 1, len(v))
    env = np.maximum(0.012, sin(pi * t)) ** 0.68
    U = np.clip(
        (u[:, None] + width * env[:, None] * np.array([-0.5, 0.5])) * (w - 1), 0, w - 1
    )
    V = np.broadcast_to(v[:, None] * (h - 1), U.shape)
    i, j = np.minimum(U.astype(int), w - 2), np.minimum(V.astype(int), h - 2)
    A, B = grid[j, i], grid[j + 1, i]

    def sample(data):
        return mix(
            mix(data[A], data[A + 1], U - i), mix(data[B], data[B + 1], U - i), V - j
        )

    n = unit(sample(p.norm))
    pos = sample(p.pos) + n * ((lift * env + 0.00012)[:, None, None])
    pos[:, :, 1] -= tail * t[:, None] ** 5
    near = grid[np.rint(V).astype(int), np.rint(U).astype(int)].ravel()
    out = {k: a[near].copy() for k, a in p.a.items()}
    out["POSITION"] = pos.reshape(-1, 3)
    out["NORMAL"] = n.reshape(-1, 3)
    if "TEXCOORD_0" in p.a:
        out["TEXCOORD_0"] = sample(p.a["TEXCOORD_0"]).reshape(-1, 2)
    c = sample(p.c) * tone
    out["COLOR_0"][:, :3] = np.rint(
        np.clip(c.reshape(-1, 3) / 255, 0, 1) ** 2.2 * 65535
    )
    tri = np.arange(len(t) - 1)[:, None] * 2 + np.array([0, 1, 2, 2, 1, 3])
    mid = len(t) // 2
    if (
        np.dot(
            np.cross(pos[mid, 1] - pos[mid, 0], pos[mid + 1, 0] - pos[mid, 0]),
            n[mid, 0],
        )
        < 0
    ):
        tri = tri[:, ::-1]
    p.add.append((out, tri))


def groom(p):
    name = p.actor
    rng = np.random.default_rng(671 + p.id * 17 + p.i)
    if name == "mob3":
        crop(p)
    if p.mat == "Ink and silver":
        silver(p)
    if p.mat == "Chestnut perm":
        perm(p)
    police = name == "police"
    cap = p.mat in ("Hair", "Black silk")
    if not cap and p.mat not in (
        "Crown highlights",
        "Grey temples",
        "black satin",
        "Ink and silver",
        "Chestnut perm",
    ):
        return
    if (
        police or p.mat in ("Crown highlights", "Grey temples", "black satin")
    ) and p.i not in p.model.painted:
        p.model.texture(p.i, texture(p))
        p.model.painted.add(p.i)
    for grid in p.grids():
        h, w = grid.shape
        if h < 10 or w < 5:
            continue
        if name == "tokuda" and p.id == 4:
            continue
        if name == "kowamote" and w == 6:
            continue
        if name in ("staff", "husband") and p.id == 7:
            continue
        if cap:
            if name == "mob2":
                x, y, _z = p.pos.T * 1000
                u, v = chart(512, 384)
                q = 5.2 * (v - 0.16 * sin(2 * u) - 0.22 * u)
                c = 235 + 19 * fibres(q) + 14 * cos(11 * q)
                p.model.texture(p.i, c)
                p.a["TEXCOORD_0"] = np.column_stack(
                    [0.5 + x / 210, (1730 - y + 0.64 * x) / 300 + 0.17]
                ).astype("f")
                p.c *= 1.11
            if name in ("mob1", "priest"):
                p.c[grid] *= (0.9 + 0.113 * np.sin(67 * np.linspace(0, 2 * pi, w)))[
                    ..., None
                ]
            count = 96 if police else 177
            for k in range(count):
                t = np.linspace(0, 1, 11)
                center = (k + 0.5) / count
                if name == "mob2" and abs(center - 0.5) < 0.31:
                    continue
                u = center + 0.007 * sin(pi * t + rng.uniform(-0.8, 0.8)) - 0.004 * t
                start = rng.uniform(0.22, 0.75) if police else rng.uniform(0.69, 0.94)
                v = start + (1 - start) * t
                tail = rng.uniform(0.0006, 0.0044 if police else 0.0023)
                width = (
                    rng.uniform(0.003, 0.013) if police else rng.uniform(0.0009, 0.004)
                )
                tone = rng.uniform(0.44, 1) if police else rng.uniform(0.58, 1.18)
                ribbon(p, grid, u, v, width, rng.uniform(0.0003, 0.0019), tone, tail)
        else:
            t = np.linspace(0, 1, min(h, 20))
            count = 4 if w > 7 else 1
            for k in range(count):
                u = (
                    0.12
                    + 0.76 * (k + 0.5) / count
                    + 0.075 * sin(5 * t + rng.uniform(0, 6))
                )
                v = np.linspace(rng.uniform(0.01, 0.26), rng.uniform(0.76, 1), len(t))
                ribbon(
                    p,
                    grid,
                    u,
                    v,
                    rng.uniform(0.019, 0.089),
                    rng.uniform(0.0006, 0.0033),
                    rng.uniform(0.48, 1),
                )


def crop(p):
    if p.mat == "Hair":
        u, v = chart(1024, 512)
        q = 21 * (u + 0.023 * v + 0.011 * sin(19 * u + 4 * v))
        p.model.texture(p.i, 223 + 34 * fibres(q) + 12 * sin(7 * q))
        grid = next(p.grids())
        uv = np.zeros((len(p.c), 2), "f")
        p.a["TEXCOORD_0"] = uv
        uv[grid, 0] = np.linspace(0, 1, 217)
        uv[grid, 1] = np.linspace(0, 1, 53)[:, None]
    if p.mesh.startswith("07") and p.mat == "Two sided fabric":
        # In the exported bristles the last two tip vertices are welded.
        uv = p.a["TEXCOORD_0"] = np.zeros((len(p.c), 2), "f")
        u, v = chart(368, 496)
        q = u + 0.057 * sin(3.3 * v + 6 * u)
        c = 236 + 31 * fibres(q) + 11 * sin(19 * q) - 26 * G(v, 0.53)
        from tailor import cloth

        atlas = cloth(p.actor)
        atlas[520:1016, 776:1144] = c
        p.model.texture(p.i, atlas)
        p.model.painted.add(p.i)
        # Different areas of this shared material need the same swatches
        # as the jacket, with a local comb chart for the white tufts.
        for start in range(74 * 37, len(p.c), 76):
            grid = np.arange(start, start + 48).reshape(8, 6)
            uv[grid, 0] = (776 + np.linspace(2, 365, 6)) / 1152
            uv[grid, 1] = (521 + np.arange(8)[:, None] * 61) / 1024
            uv[start + 48 : start + 53] = np.array([0.835, 0.979])
            p.c[start + 53 : start + 76] *= 0.91
            for a in [0.22, 0.72]:
                t = np.linspace(0, 1, 8)
                ribbon(p, grid, a + 0.129 * sin(t * 4), t, 0.117, 0.00097, 0.91, 0.0001)


def silver(p):
    if p.id == 6:
        u, v = chart(768, 512)
        q = 2.7 * (u + 0.035 * sin(11 * v + u * 5) + 0.043 * v)
        c = 202 + 45 * fibres(q) + 22 * cos(61 * q)
        p.model.texture(p.i, c)
    uv = p.a["TEXCOORD_0"] = np.zeros((len(p.pos), 2), "f")
    for grid in p.grids():
        h, w = grid.shape
        uv[grid, 0] = np.linspace(0, 1, w)
        uv[grid, 1] = np.linspace(0, 1, h)[:, None]
        if w == 6:
            pos = p.pos[grid]
            avg = pos[:, :-1].mean(1, keepdims=True)
            p.pos[grid] = avg + (pos - avg) * 0.55
            p.c[grid] *= 1.34
        else:
            p.c[grid] *= 1.21
    p.model.put(p.p["attributes"]["POSITION"], p.pos)


def perm(p):
    if p.id == 4:
        u, v = chart(768, 448)
        q = 10 * (u + 0.019 * sin(4 * v + 11 * u) + 0.013 * cos(6 * v + 8 * u))
        f = fibres(q)
        c = rgb(0x634337) * (0.83 + 0.24 * f + 0.11 * cos(16 * q) - 0.09 * v)[..., None]
        c += (
            rgb(0x442E26)
            * (
                G(v - 0.40 + 0.076 * cos(17 * u) + 0.025 * f, 0.075) * (0.54 + 0.62 * f)
            )[..., None]
        )
        c += (
            rgb(0x291D18)
            * (G(v - 0.636 + 0.017 * sin(9 * q), 0.054) * (0.56 + 0.56 * f))[..., None]
        )
        p.model.texture(p.i, c)
    if p.id == 5:
        uv = p.a["TEXCOORD_0"]
        uv[:, 1] *= 1.55
        a, b = uv.T
        p.c *= (0.93 + 0.12 * cos(28 * a + 4 * b) + 0.087 * cos(71 * a - 15 * b))[
            :, None
        ]
    if p.id >= 6:
        for j, grid in enumerate(p.grids()):
            h, w = grid.shape
            u, v = np.linspace(0, 1, w), np.linspace(0, 1, h)[:, None]
            uv = p.a["TEXCOORD_0"]
            uv[grid, 0] = 0.14 + 0.049 * j + 0.44 * u + 0.033 * (v - 0.5) ** 2
            uv[grid, 1] = v
            p.c[grid] *= (
                0.78 + 0.33 * G(u - 0.45, 0.24) + 0.102 * sin(34 * u + 3 * v)
            )[..., None]
