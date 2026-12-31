"""Draw the three textile repeats directly in fabric coordinates (no external assets)."""

from PIL import Image, ImageDraw
from math import sin, cos, tau
import io
import random
from fabric import np, vec


def paint(kind):
    rng = random.Random(2401)
    obi = kind == "Nishiki"
    sleeve = kind == "Sode"
    w, h = (1920, 400) if obi else (2048, 1024) if sleeve else (2048, 2048)
    im = Image.new("RGB", (w, h), "#243650" if obi else "#ffffff")
    d = ImageDraw.Draw(im)
    gold = "#d3a55c"
    pale = "#ffe2a2"

    def dot(x, y, r, c, edge=None):
        d.ellipse((x - r, y - r, x + r, y + r), c, edge, 2)

    def polar(x, y, r, a):
        return x + r * cos(a), y + r * sin(a)

    def blossom(x, y, r, k):
        c = ("#c95164", "#fffcf4", "#f6b6ad", "#fffbef")[k % 4]
        b = rng.random() * tau
        for edge in [True, False]:
            for j in range(5):
                X, Y = polar(x, y, 0.59 * r, b + j * tau / 5)
                dot(X, Y, r * 0.434 + (2 if edge else 0), gold if edge else c)
        for j in range(10):
            a = b + j * tau / 10
            p = polar(x, y, r * (0.44 if j % 2 else 0.33), a)
            d.line([(x, y), p], pale if k % 4 == 0 else gold, 2)
            dot(*p, 2.2, "#fff5bf" if k % 4 == 0 else "#b87438")
        dot(x, y, 0.14 * r, gold)

    def pine(x, y, r, tilt):
        for j in range(3):
            X, Y = polar(x, y, r * 0.53, tilt - 2.5 + j * 0.94)
            d.line([(x, y), (X, Y)], "#976440", 4)
            b = tilt - 2.23 + j * 0.66
            for i in range(19):
                a = b + (i - 9) * 0.119
                p = polar(X, Y, r * (0.65 + 0.052 * cos(i * 2.09)), a)
                d.line([(X, Y), p], ("#40666c", "#58958a", "#87ac9a")[j], 5)
                if not i % 3:
                    d.line([(X, Y), p], pale, 1)
                    dot(*p, 1.7, gold)

    if obi:
        # Alternating nested arcs and fine gold couched borders.
        for row in range(12):
            for i in range(-1, 17):
                x = i * 120 + (row % 2) * 60
                y = 18 + row * 38
                for j in range(6):
                    r = 78 - 11 * j
                    d.ellipse(
                        (x - r, y - r, x + r, y + r),
                        "#263c59",
                        (
                            "#b6925e",
                            "#857055",
                            "#eed49a",
                            "#a48657",
                            "#56627b",
                            "#c9a676",
                        )[j],
                        2 if j != 2 else 4,
                    )
        for y in [0, h - 28]:
            d.rectangle((0, y, w, y + 28), "#1d304b")
            for j in (4, 9, 24):
                d.line((0, y + j, w, y + j), gold if j != 9 else pale, 3)
            for x in range(0, w, 16):
                dot(x, y + 16, 2, gold)
    else:

        def stream(x):
            u = x / w
            return (
                (785 + 78 * sin(tau * u + 1.7) + 55 * cos(2 * tau * u))
                if sleeve
                else (410 + 151 * sin(tau * u - 1.65) + 75 * cos(tau * 3 * u + 0.35))
            )

        if not sleeve:
            # Thin ripples below the branches, over a graded blue wash.
            for i in range(9):
                d.line(
                    [
                        (x, 109 + 48 * sin(tau * x / w * 2 + i * 0.13) + i * 7)
                        for x in range(0, w + 1, 2)
                    ],
                    ("#a5d4e7", "#fff7db", "#f1d090")[i % 3],
                    3,
                )
            for i in range(32):
                x = rng.randrange(30, w - 30)
                y = stream(x) + rng.choice([-1, 1]) * rng.uniform(110, 235)
                if y > 45:
                    blossom(x, y, rng.uniform(10, 24), i)
            for y in [9, 17, 26]:
                d.line([(0, y), (w, y)], gold if y == 17 else "#ffffff", 4)
        for i in range(14):
            line = [
                (x, stream(x) + (i - 7) * 6 * cos(tau * x / w + 1) + i * 3)
                for x in range(0, w + 1, 3)
            ]
            d.line(
                line,
                ("#e9c586", "#fffcf1", "#90c4d1", "#fffcf1")[i % 4],
                2 if i % 3 else 4,
            )
        for i in range(200 if sleeve else 480):
            x = rng.randrange(24, w - 24)
            y = stream(x) + rng.gauss(0, 80)
            if sleeve and (x < 235 or x > 1810):
                continue
            k = rng.uniform(1, 4)
            d.polygon(
                [(x - k, y), (x, y + 1.5 * k), (x + k, y), (x, y - 1.5 * k)],
                gold if i % 3 else "#fff8d8",
            )
        groups = (
            [
                (699, 773, 0.89),
                (1378, 699, 0.95),
                (1630, 825, 0.76),
                (415, 835, 0.91),
                (836, 595, 0.60),
                (1170, 803, 0.65),
            ]
            if sleeve
            else [
                (123, 392, 0.83),
                (426, 211, 0.88),
                (702, 364, 0.83),
                (998, 452, 0.98),
                (1228, 584, 1.25),
                (1501, 316, 0.87),
                (1779, 277, 0.98),
                (1936, 454, 0.6),
                (1197, 832, 0.79),
                (1093, 699, 0.66),
                (832, 301, 0.64),
                (597, 244, 0.6),
                (1727, 533, 0.8),
                (215, 601, 0.68),
            ]
        )
        for i, (x, y, r) in enumerate(groups):
            s = 1 if i % 2 else -1
            pts = [
                (x + s * r * dx, y + r * dy)
                for dx, dy in [(-130, -92), (-73, -63), (-6, 5), (46, 24), (92, 96)]
            ]
            d.line(pts, "#906552", max(2, int(5 * r)), joint="curve")
            d.line(
                [pts[2], (x + s * 9, y + r * 73), (x - s * r * 42, y + 114 * r)],
                gold,
                3,
            )
            pine(x - s * r * 73, y - 28 * r, 62 * r, -0.44 * s)
            pine(x + s * r * 72, y + 84 * r, 47 * r, 0.27 * s)
            for j, (dx, dy, R) in enumerate(
                [
                    (3, 3, 38),
                    (44, 37, 24),
                    (-30, 96, 25),
                    (-109, -92, 19),
                    (-17, -60, 13),
                    (-42, -16, 15),
                ]
            ):
                blossom(x + s * dx * r, y + dy * r, R * r, i + j)
            for dx, dy in [(59, -12), (93, 96), (-36, 56)]:
                dot(x + s * r * dx, y + r * dy, r * 9, "#d6656d", gold)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def textile(m, uv, name):
    a = m.actor
    start = len(a.doc["meshes"])
    m.finish()
    pr = a.doc["meshes"][start]["primitives"][0]
    if not hasattr(a, "dyes"):
        a.dyes = {}
    if name not in a.dyes:
        d = a.doc
        d["images"].append(
            dict(name=name, mimeType="image/png", bufferView=a.buffer(paint(name)))
        )
        d["textures"].append(dict(source=len(d["images"]) - 1))
        a.dyes[name] = len(d["materials"])
        d["materials"].append(
            dict(
                name=name,
                doubleSided=True,
                pbrMetallicRoughness=dict(
                    metallicFactor=0,
                    baseColorTexture=dict(index=len(d["textures"]) - 1),
                ),
                extensions=dict(KHR_materials_unlit={}),
            )
        )
    pr["material"] = a.dyes[name]
    q = np.concatenate([vec(*v).reshape(-1, 2) for v in uv])
    assert len(q) <= m.count
    pr["attributes"]["TEXCOORD_0"] = a.attribute(
        np.pad(q, ((0, m.count - len(q)), (0, 0)))
    )
