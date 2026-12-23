"""Vector annotations, in the same portrait coordinates as the common caption pass."""

from script import when
import math, random
from math import sin, cos, pi


def ease(t, a, b):
    q = max(0, min(1, (t - a) / (b - a)))
    return q * q * (3 - 2 * q)


def arrow(d, p, q, col, w=19):
    x, y = p
    a, b = q
    l = math.hypot(x - a, y - b)
    if l < 0.01:
        return
    dx, dy = (a - x) / l, (b - y) / l
    for scale, c in ((1.42, "#101a28"), (1, col)):
        r = scale * w
        m, n = (a + dx * (scale - 1) * w, b + dy * (scale - 1) * w)
        d.line([p, (a - 2 * w * dx, b - 2 * w * dy)], fill=c, width=int(r))
        d.polygon(
            [
                (m, n),
                (a - 2.96 * r * dx + 1.55 * r * dy, b - 2.96 * r * dy - 1.55 * r * dx),
                (a - 2.96 * r * dx - 1.55 * r * dy, b - 2.96 * r * dy + 1.55 * r * dx),
            ],
            fill=c,
        )


def notes(d, txt, n, t, u):
    gold = "#ffda3d"
    coral = "#ff493b"
    if n in ("load", "signal") and when(14, "eighty") <= t < when(14, "so"):
        # Carry the number onto the two-shot; only nine frames of the
        # diagram remain after the spoken cue.
        txt("85 lb", 999 if n == "load" else 1270, 145 if n == "load" else 106, gold, 11)
        txt("(about 39 kg) · one NTSB investigation", 1483, 47, "white", 6, 863)
    if n == "load":
        v = ease(u, 0.15, 0.75)
        a = 1.23 * v
        x = 352 + 305 * cos(a)
        y = 595 - 305 * sin(a)
        arrow(d, (x + 72, y - 174), (x + 72, y - 8), coral, 26)
        arrow(d, (x + 13, y + 274), (x + 13, y + 63), gold, 27)
        return
    if n not in ("panes", "laminate") or t >= when(13, "so"):
        return
    bonded = ease(t, when(13, "some") - 0.255, when(13, "some") - 0.012)
    air = bonded < 0.52
    # Axonometric cutaway: the clear interlayer is continuous even at impact.
    for j in range(0, 1920, 4):
        brightness = round(43 * math.exp(-(((j - 950) / 661) ** 2)))
        d.rectangle((0, j, 1080, j + 4), (14 + brightness, 30 + brightness, 55 + brightness))
    for j in range(-20, 28):
        d.line([(0, j * 84), (1080, 200 + j * 84)], "#354b64", 1)
        d.line([(0, j * 84), (1080, -200 + j * 84)], "#354b64", 1)
    txt("TEMPERED GLASS" if air else "LAMINATED GLASS", 305, 81, gold, 9)

    def top(x, y, h):
        return 540 + x + 128 * y, h + 0.137 * x - 163 * y

    def slab(h, thick, colors):
        a, b, c, e = [top(x, y, h) for x, y in [(-402, 0), (294, 0), (294, 1), (-402, 1)]]
        down = lambda p: (p[0], p[1] + thick)
        for poly, color in [
            ([a, b, down(b), down(a)], colors[1]),
            ([b, c, down(c), down(b)], colors[2]),
            ([a, b, c, e], colors[0]),
        ]:
            d.polygon(poly, fill=color, outline="#d7f8ff", width=5)
        for x in [-321, -296, 161, 223]:
            d.line([top(x, 0, h), top(x + 41, 1, h)], "#a5e2ed", 5)

    upper = 865 + 68 * bonded
    lower = 1241 - 214 * bonded
    slab(lower, 67, ("#468aad", "#246489", "#1a4567"))
    if bonded > 0.25:
        slab((upper + 68 + lower) * 0.5, 24, ("#ffe18a", "#ffb832", "#e97432"))
    slab(upper, 66, ("#6ebbcf", "#32759a", "#235475"))
    if air:
        txt("AIR GAP", 1022, 65, "white", 7)
        strike = ease(u, 0, 0.155)
        spread = ease(u, 0.13, 0.49)
        x = 536
        y = round(477 + 85 * strike - 66 * spread)
        d.rounded_rectangle(
            (x - 57, y - 94, x + 59, y + 32), 26, fill="#cf8051", outline="#352833", width=6
        )
        d.rounded_rectangle(
            (x - 106, y - 28, x + 93, y + 103), 35, fill="#e69862", outline="#352833", width=6
        )
        for i in range(4):
            xx = x - 103 + 47 * i
            d.rounded_rectangle(
                (xx, y + 37, xx + 46, y + 117 - i * 4),
                17,
                fill="#ffbd83",
                outline="#633832",
                width=5,
            )
        d.rounded_rectangle(
            (x + 22, y + 9, x + 112, y + 62), 21, fill="#f2ac76", outline="#633832", width=6
        )
        arrow(d, (541, y + 132), (541, 803), coral, 20)
        if spread > 0.04:
            for i in [-1, 1]:
                arrow(
                    d,
                    (540 + 32 * i, 799),
                    (540 + i * (69 + 255 * spread), 799 + i * 43 * spread),
                    coral,
                    22,
                )
                arrow(
                    d,
                    (540 + 25 * i, 778),
                    (540 + i * (31 + 174 * spread), 774 - 83 * spread + 21 * i),
                    coral,
                    12,
                )
        txt("TWO PANES", 1464, 76, gold, 8)
    else:
        txt("CLEAR INTERLAYER", 1241, 56, "white", 6)
        arrow(d, (523, 1198), (581, 1020), gold, 13)
        h = when(13, "tests")
        hit = ease(t, h - 0.33, h) - ease(t, h, h + 0.32) * 0.79
        if t > h - 0.04:
            rng = random.Random(55)
            lengths = [0.05, 0.21, 0.36, 0.61, 0.98]
            center = top(-34, 0.493, upper)
            r = ease(t, h - 0.05, h + 0.24)
            rays = []
            for j in range(19):
                a = (j + rng.uniform(-0.25, 0.25)) * 2 * pi / 19
                size = r * rng.uniform(0.73, 1.0)
                ray = [center] + [
                    top(
                        -34 + size * 331 * v * cos(a + rng.uniform(-0.12, 0.12)),
                        0.493 + 0.46 * v * size * sin(a),
                        upper,
                    )
                    for v in lengths
                ]
                rays.append(ray)
                d.line(ray, "#133853", 7)
                d.line(ray, "#f2fcff", 3)
            for j, ray in enumerate(rays):
                for i in (1, 2, 3, 4):
                    if rng.random() < 0.66:
                        d.line([ray[i], rays[j - 1][i]], "#e5faff", 3)
        x = 565
        y = round(604 + 242 * hit)
        d.line([(x + 27, y - 112), (x + 266, y - 209)], "#191e30", 64)
        d.line([(x + 27, y - 112), (x + 266, y - 209)], "#eaa838", 41)
        d.polygon(
            [(x, y), (x - 125, y - 150), (x - 76, y - 163), (x + 103, y - 134)],
            "#263343",
            outline="#dce9ed",
            width=7,
        )
        d.polygon([(x, y), (x - 37, y - 45), (x + 34, y - 44)], "#eaf9ff")
        if t >= when(13, "car"):
            txt("0 of 6", 1381, 141, gold, 10)
            txt("tools got through laminated glass", 1497, 52, "white", 6)
            txt("· AAA car window tests, 2019", 1560, 48, "white", 6)
