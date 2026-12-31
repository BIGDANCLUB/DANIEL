"""Original repeating bolt. Units are points on a 2048 x 1536 pattern."""

import math, random, io
import numpy as np
from PIL import Image, ImageDraw
from math import cos, sin, pi, tau

shade = "#712039"
foil = "#fbb637"
pearl = "#fff4b5"
black = "#220f24"
red = "#b70046"


def print_silk():
    rng = random.Random(24)
    w, h = 2048, 1536
    y, x = np.ogrid[:h, :w]
    wave = y + 160 * np.sin(x * tau / w * 2 - 1.3) - 68 * np.cos(x * tau / w * 3)
    cols = np.array(
        [
            [226, 0, 87],
            [170, 0, 69],
            [39, 16, 40],
            [20, 12, 27],
            [89, 10, 46],
            [233, 0, 85],
        ]
    )
    rgb = cols[np.searchsorted([482, 539, 609, 1110, 1194], wave)]
    rgb = (
        rgb
        * (
            0.945 + 0.066 * np.cos(x * tau / w * 8 + y / 71) + 0.025 * np.sin(wave / 13)
        )[:, :, None]
    )
    im = Image.fromarray(rgb.astype("uint8"))
    dr = ImageDraw.Draw(im)
    for i in [455, 476, 490, 531, 548, 1113, 1125, 1157, 1201, 1214]:
        dr.line(
            [(j, i - wave[0, j]) for j in range(w)],
            foil if i % 2 else pearl,
            6 if i in [490, 1125] else 2,
        )
    for _ in range(1650):
        a, b = rng.randrange(w), rng.randrange(h)
        r = rng.choice([1, 1, 2, 2, 3, 4, 6])
        dr.polygon(
            [(a - r, b), (a, b - r * 1.4), (a + r, b), (a, b + r * 1.4)],
            rng.choice([foil, pearl, "#d78942", "#ea5182"]),
        )

    def motif(x, y, r, a, kind, style=0):
        def pt(i, j):
            return (
                x + r * (cos(a) * i - sin(a) * j),
                y + r * (sin(a) * i + cos(a) * j),
            )

        def shape(pts, c, line=None, width=0.012):
            pts = [pt(*p) for p in pts]
            dr.polygon(pts, c)
            if line:
                dr.line(pts + [pts[0]], line, max(1, round(width * r)), joint="curve")

        def dot(i, j, d, c):
            X, Y = pt(i, j)
            dr.ellipse((X - d * r, Y - d * r, X + d * r, Y + d * r), c)

        if kind == "butterfly":
            for s in (-1, 1):

                def wing(p, c, l=None):
                    shape([(s * i, j) for i, j in p], c, l, 0.025)

                wing(
                    [
                        (0.014, -0.2),
                        (0.36, -0.59),
                        (0.76, -0.78),
                        (1, -0.81),
                        (0.98, -0.43),
                        (0.83, -0.17),
                        (0.68, -0.08),
                        (0.84, 0.13),
                        (0.76, 0.37),
                        (0.63, 0.42),
                        (0.56, 0.58),
                        (0.41, 0.55),
                        (0.35, 0.84),
                        (0.27, 0.88),
                        (0.28, 0.54),
                        (0.1, 0.35),
                        (0.03, 0.18),
                    ],
                    black,
                    pearl,
                )
                for j in range(3):
                    wing(
                        [
                            (0.06, -0.09 + 0.06 * j),
                            (0.37, -0.48 + 0.2 * j),
                            (0.78 - 0.08 * j, -0.67 + 0.23 * j),
                            (0.72 - 0.07 * j, -0.46 + 0.19 * j),
                            (0.38, -0.34 + 0.16 * j),
                        ],
                        [pearl, foil, "#ec3a6b"][j],
                    )
                wing(
                    [
                        (0.07, 0.11),
                        (0.51, -0.018),
                        (0.68, 0.14),
                        (0.52, 0.4),
                        (0.33, 0.4),
                    ],
                    foil,
                )
                dot(s * 0.49, 0.19, 0.143, red)
                dot(s * 0.49, 0.19, 0.089, pearl)
                for i, j in [
                    (0.87, -0.65),
                    (0.84, -0.47),
                    (0.76, -0.3),
                    (0.69, -0.18),
                    (0.722, 0.2),
                    (0.63, 0.31),
                    (0.5, 0.48),
                    (0.37, 0.45),
                ]:
                    dot(s * i, j, 0.034, pearl)
                dr.line(
                    [pt(0, -0.27), pt(s * 0.075, -0.5), pt(s * 0.21, -0.68)], pearl, 3
                )
                dot(s * 0.21, -0.68, 0.035, foil)
            shape(
                [
                    (0, -0.4),
                    (0.066, -0.17),
                    (0.028, 0.27),
                    (0, 0.52),
                    (-0.028, 0.27),
                    (-0.066, -0.17),
                ],
                foil,
                pearl,
            )
            dot(0, -0.32, 0.072, pearl)
            return

        def radial(q, b, l):
            return (b * cos(q) - l * sin(q), b * sin(q) + l * cos(q))

        if kind == "plum":
            for i in range(5):
                q = i * tau / 5
                dot(*radial(q, 0.54, 0), 0.419, pearl if style else foil)
            for i in range(10):
                dr.line([pt(0, 0), pt(*radial(i * tau / 10, 0.46, 0))], red, 2)
                dot(*radial(i * tau / 10, 0.46, 0), 0.056, red)
            dot(0, 0, 0.2, shade)
            return
        for i in range(8):
            q = i * tau / 8
            shape(
                [
                    radial(q, j, k)
                    for j, k in [
                        (0.51, 0),
                        (0.94, -0.14),
                        (1.35, -0.09),
                        (1.15, 0.1),
                        (0.94, 0.17),
                    ]
                ],
                black,
                foil,
            )
            dr.line(
                [pt(*radial(q, 0.73, 0.06)), pt(*radial(q, 1.25, -0.064))], pearl, 3
            )
        for j, (N, sz) in enumerate([(10, 1), (8, 0.75), (7, 0.52), (5, 0.35)]):
            for i in range(N):
                q = i * tau / N + j * 0.51

                def p(l, f):
                    return radial(q, l * sz, f * sz * 7 / N)

                petal = [
                    p(0.1, 0),
                    p(0.58, -0.36),
                    p(0.86, -0.43),
                    p(0.99, -0.31),
                    p(1.03, -0.13),
                    p(0.956, -0.012),
                    p(1, 0.16),
                    p(0.96, 0.36),
                    p(0.81, 0.45),
                    p(0.54, 0.35),
                ]
                c = [
                    [foil, pearl, foil, pearl],
                    ["#fff5df", "#f27e93", red, "#ffb7ba"],
                    [red, "#e50862", shade, red],
                ][style][j]
                shape(petal, c, shade if style != 2 else pearl, 0.022)
                shape(
                    [
                        p(0.3, 0),
                        p(0.83, -0.32),
                        p(0.68, -0.034),
                        p(0.9, 0.11),
                        p(0.62, 0.12),
                        p(0.78, 0.31),
                    ],
                    ["#db731e", "#bb063b", foil][style],
                )
                dr.line(
                    [pt(*p(0.64, -0.29)), pt(*p(0.82, -0.33)), pt(*p(0.93, -0.22))],
                    pearl,
                    3,
                )
        dot(0, 0, 0.23, shade)
        for j in range(19):
            dot(
                *radial(j * 2.4, 0.044 * math.sqrt(j), 0),
                0.041,
                foil if j % 2 else pearl,
            )

    for i in range(45):
        motif(
            rng.randrange(60, w - 60),
            rng.randrange(45, h - 34),
            rng.randrange(16, 46),
            rng.random() * 6,
            "plum",
            i % 2,
        )
    for j in range(2):
        x = j * 1024
        for i, k, r, a, c in [
            (105, 345, 134, 0.3, 1),
            (335, 504, 192, -0.45, 0),
            (734, 982, 241, 0.2, 0),
            (436, 1140, 139, 0.7, 1),
            (195, 1290, 151, -0.52, 0),
            (801, 1320, 106, 0.6, 2),
            (857, 160, 98, 1, 0),
        ]:
            motif(i + x, k, r, a + j, "peony", c)
        for i, k, r, a in [
            (652, 281, 136, -0.55),
            (288, 845, 155, 0.41),
            (891, 591, 85, -0.28),
            (534, 1368, 78, 0.27),
        ]:
            motif(i + x, k, r, a, "butterfly")
    for j, c in enumerate([black, foil, pearl, red, black, foil]):
        dr.rectangle((0, h - (j + 1) * 8, w, h - j * 8), c)
    return im


def kinran():
    im = Image.new("RGB", (1536, 256), "#f2a630")
    d = ImageDraw.Draw(im)
    for x in range(0, 1601, 64):
        for y in range(-64, 321, 128):
            y += 64 * ((x // 64) % 2)
            for r, c in [
                (64, "#af561a"),
                (60, pearl),
                (56, foil),
                (47, "#da7720"),
                (44, "#ffda69"),
                (30, foil),
            ]:
                d.polygon([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], c)
            for i in range(4):
                dx, dy = cos(i * pi / 2) * 16, sin(i * pi / 2) * 16
                d.ellipse([x + dx - 9, y + dy - 9, x + dx + 9, y + dy + 9], pearl)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), shade)
    for y in [0, 8, 248, 255]:
        d.line((0, y, 1536, y), shade if y % 8 else pearl, 5)
    return im


def material(actor, im, name):
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    d = actor.doc
    d["images"].append(
        dict(name=name, mimeType="image/png", bufferView=actor.buffer(buf.getvalue()))
    )
    d["textures"].append(dict(sampler=0, source=len(d["images"]) - 1))
    d["materials"].append(
        dict(
            name=name,
            doubleSided=True,
            pbrMetallicRoughness=dict(
                metallicFactor=0,
                roughnessFactor=1,
                baseColorTexture=dict(index=len(d["textures"]) - 1),
            ),
            extensions={"KHR_materials_unlit": {}},
        )
    )
    return len(d["materials"]) - 1
