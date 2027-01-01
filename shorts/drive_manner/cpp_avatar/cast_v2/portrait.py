from math import pi

import numpy as np

from model import G, S, chart, mix, rgb, unit


def iris(actor):
    u, v = chart(512, 512)
    x, y = 2 * u - 1, 2 * v - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    hue = {
        "police": 0xAD8365,
        "mob2": 0xB78052,
        "kowamote": 0x8C6042,
        "tokuda": 0xB77542,
    }.get(actor, 0xAC764E)
    glow = S(-0.1, 0.66, y + 0.39 * x * x)
    c = mix(rgb(0x211825), rgb(hue), glow)
    fibre = (
        np.sin(47 * a + 0.62 * np.sin(7 * r))
        + 0.65 * np.cos(83 * a)
        + 0.67 * np.sin(21 * a)
    )
    c += (
        rgb(0x181510)
        * (glow * (G(r - 0.68, 0.23) * fibre + 2.6 * G(r - 0.71, 0.066)))[..., None]
    )
    c = mix(
        c,
        rgb(0x14111E),
        np.maximum(S(0.81, 0.947, r), S(0.45, 0.36, np.hypot(x, 0.82 * y))),
    )
    c += rgb(0x343148) * G(y + 0.21 + 0.38 * x * x, 0.133)[..., None]
    for cx, cy, w, h in [(-0.425, -0.117, 0.17, 0.151), (0.424, -0.045, 0.092, 0.081)]:
        d = np.hypot((x - cx) / w, (y - cy) / h)
        c = mix(c, 255, S(1.16, 0.84, d) + 0.13 * G(d, 1.45))
    return c


def portrait(p, base, shade, age):
    name = p.actor
    u, v = chart(1024, 1024)
    x, y = (u - 0.5) * 116, 40 + 151 * v
    brow, nose, mouth = 108, 147, 160.6
    if name == "kowamote":
        x, y = (u - 0.5) * 120, 41 + 172 * v
        brow, nose, mouth = 115, 145, 164
    if name == "tokuda":
        x, y = (u - 0.5) * 120, (160 + 240 * v - 256) / 1.6 + 117
        brow, nose, mouth = 107, 145, 166
    a = abs(x)
    # Measure the actual contour from the face UV chart, including the chin.
    uv = p.a["TEXCOORD_0"]
    levels, starts = np.unique(uv[:, 1], return_index=True)
    edges = np.maximum.reduceat(uv[:, 0], starts)
    width = np.interp(
        v, levels, (edges - 0.5) * (120 if name in ("tokuda", "kowamote") else 116)
    ).astype("f")
    plane = S(0.79, 0.98, a / np.maximum(width, 1))
    hairline = {
        "police": 94,
        "mob1": 66,
        "mob2": 79,
        "staff": 86,
        "priest": 78,
        "mob3": 64,
        "husband": 86,
        "kowamote": 84,
        "tokuda": 83,
    }[name]
    edge = (
        hairline
        + (0.006 if name == "staff" else 0.004 if name != "police" else 0.001) * a * a
    )
    if name in ("staff", "husband"):
        edge = (
            76
            + 0.005 * a * a
            + 29 * G(x + 5 - 0.26 * (y - 90), 7)
            + 18 * G(x - 8, 4)
            + 10 * G(x + 25, 6)
        )
    bridge = (
        x - (2.2 if name in ("mob1", "priest") else 4.3) - 0.164 * (y - (nose - 12))
    )
    socket = G(a - 22, 15) * G(y - brow + 0.16 * (a - 22), 6.3)
    bag = G(a - 26, 10) * G(y - brow - 18 + 0.023 * (a - 26) ** 2, 2.4)
    crease = G(a - 13 - 0.57 * (y - nose), 1.85) * G(y - nose - 9, 7)
    # A single shadow tint. Intersections take the deepest value only.
    shadow = 0.50 * plane
    for stroke in [
        (0.21 if name == "husband" else 0.33 if name in ("staff", "kowamote") else 0.46)
        * S(edge + 3, edge - 3, y),
        0.44 * socket,
        0.38 * G(a - 8, 4.8) * G(y - brow - 6, 10),
        (0.085 + 0.21 * age) * bag,
        (0.09 if name == "priest" else 0.19) * age * crease,
        (0.49 if name in ("mob1", "priest") else 0.72)
        * S(-1, 0.8, bridge)
        * S(5.6, 0.7, bridge)
        * G(y - nose + 12, 11),
        (0.51 if name in ("mob2", "staff", "husband", "tokuda") else 0.76)
        * S(1.5, 0.48, (x / 6.7) ** 2 + ((y - nose + 0.15 * a) / 1.84) ** 2),
        0.37
        * S(0.66, 0.89, a / np.maximum(width, 1))
        * S(134, 148, y)
        * S(185, 160, y),
        0.57 * G(x - 1, 6.3) * G(y - mouth - 5.7 + 0.079 * x, 1.17),
        (
            0.29 * S(183, 202, y)
            if name in ("kowamote", "tokuda")
            else 0.42 * S(179, 188, y)
        ),
    ]:
        shadow = np.maximum(shadow, stroke)
    c = mix(base, shade, shadow)
    c = mix(
        c,
        rgb(0xFF805B),
        (0.157 if name == "mob3" else 0.115) * G(a - 31, 11.4) * G(y - brow - 25, 6.8)
        + 0.18 * G(x, 7) * G(y - nose + 5, 3.6),
    )
    lipstick = (
        0.49 if name in ("mob2", "tokuda") else 0.35 if name == "police" else 0.26
    )
    c = mix(c, rgb(0xDA695F), lipstick * G(x, 10.1) * G(y - mouth, 1.93))
    light = ((x + 1.5 + 0.13 * (y - nose + 9)) / 1.23) ** 2 + (
        (y - nose + 9) / 3.66
    ) ** 2  # nose
    light = np.minimum(
        light,
        ((a - 31) / 2.65) ** 2
        + ((y - brow - (26 if name == "tokuda" else 22) + 0.105 * (a - 31)) / 0.61)
        ** 2,
    )
    light = np.minimum(
        light, ((x + 1.6) / 3.25) ** 2 + ((y - mouth - 2.75 + 0.12 * x) / 0.51) ** 2
    )
    if name == "tokuda":
        q = y - nose
        c = mix(
            c, rgb(0x89513B), 0.86 * G(x + 1 - 0.018 * q * q, 0.42) * G(q + 1.32, 3.16)
        )
        c = mix(
            c,
            rgb(0x8A4A37),
            0.82 * G(q - 0.38 - 0.49 * (a - 4.3) ** 2, 0.44) * G(x - 4.5, 1.21),
        )
    return mix(c, rgb(0xFFF6E6), 0.94 * S(1.45, 0.21, light))


def skin(p, base, shade, age):
    k = p.id
    if p.mat == "complexion":
        if k == 1 and p.actor == "mob3":
            p.model.g["materials"][p.i]["emissiveFactor"] = [0.884, 0.752, 0.772]
        if k == 1:
            p.model.texture(p.i, portrait(p, base, shade, age))
        p.norm[:] = unit(p.norm * 0.22 + [0, 0, 0.78])
        p.c[:] = 255
    elif "iris" in p.mat or p.mat == "warm chestnut":
        if k in (20, 21):
            p.model.texture(p.i, iris(p.actor))
    elif k == 3 and p.mat == "Sunlit skin":
        bright = p.c[:, 1]
        use = bright > 62
        p.c[use] = mix(shade, base, S(111, 197, bright[use]))
        p.c[use] = mix(p.c[use], rgb(0xF87C62), 0.29 * G(bright[use] - 145, 48))
    elif k == 1 and p.mat == "Sunlit skin":
        p.c[:] = mix(base, shade, 0.48 + 0.21 * S(0, -0.054, p.pos[:, 2]))
    elif (
        "Cheek creases" in p.mesh
        or "Character lines" in p.mesh
        or "SmileLines" in p.mesh
    ) and p.mat not in ("Contour", "Brass and buttons"):
        p.c[:] = mix(
            p.c, base, (0.39 if p.actor == "mob3" else 0.27) * S(70, 136, p.c[:, 0])
        )
    elif k == 2 and p.actor == "kowamote":
        p.c[:] = mix(p.c, base, 0.21)
    elif k == 20 and "Sclera" in p.mesh:
        p.c[:] = mix(p.c, 255, 0.67)
    elif k == 12:
        if p.mat == "Two sided fabric":
            for start in range(0, 840, 84):
                grid = np.arange(start, start + 84)
                r = np.arange(5)[:, None] / 4
                t = np.arange(17) * pi / 8
                u, v = r * np.cos(t), r * np.sin(t)
                c = mix(rgb(0xE39682), rgb(0xFFC7B5), S(-0.8, 0.63, u))
                c = mix(c, rgb(0xFFE7D2), S(0.41, 0.72, u))
                c += rgb(0x193232) * (G(v - 0.29, 0.19) * G(u, 0.6))[..., None]
                p.c[grid] = mix(c, rgb(0xB56955), 0.67 * S(0.72, 1, r)).reshape(-1, 3)[
                    1:
                ]
        if p.mat == "Sunlit skin":
            for grid in p.grids():
                if grid.shape != (20, 13):
                    continue
                t = np.arange(20)[:, None]
                p.c[grid] = mix(
                    p.c[grid],
                    rgb(0xD16E54),
                    0.26 * G(t - 9.6, 1.35)
                    + 0.33 * G(t - 12.65, 0.84)
                    + 0.21 * S(13, 18, t),
                )
                p.c[grid] *= (1 + 0.07 * G(t - 11.5, 0.75))[..., None]
