"""星の映り込み、涙と口形を人形の顔の UV に描く。"""

from math import cos, pi, sin

import bpy
import numpy as np
from chars import _arc
from PIL import ImageDraw

from committee_faces import MOUTH, SKIN, artwork
from festival_faces import M, Y, base, portrait
from parts import GIRL
from parts.p06 import LAD, LASS


def express(face, who, mood, opened, blink):
    name = f"keepsake.{who}.{mood}.{opened}.{blink}"
    node = face.active_material.node_tree.nodes["portrait"]
    tex = bpy.data.images.get(name)
    if tex is None:
        im = artwork6(who, mood, opened, blink).convert("RGBA")
        tex = bpy.data.images.new(name, *im.size)
        tex.pixels.foreach_set((np.asarray(im, dtype=np.float32)[::-1] / 255).ravel())
    if node.image != tex:
        node.image = tex


def artwork6(who, mood, opened, blink):
    girl = who in (GIRL, LASS)
    if girl:
        style = {
            "wistful": "tears",
            "memory": "tears",
            "wet": "tears",
            "stars": "tears",
            "softest": "tears",
            "flush": "touched",
            "laugh": "beam",
            "crumbs": "beam",
            "avert": "shy",
            "awe": "wonder",
            "crooked": "strain",
        }.get(mood, mood)
        if style in ("tears", "touched", "panic"):
            im = portrait(M, style, opened, blink, "")
        else:
            im = artwork(style, "", opened, blink)
    else:
        style = {
            "surprise": "surprised_closed",
            "awe": "surprised_closed",
            "laugh": "blink",
            "sleep": "blink",
            "shy": "blush",
        }.get(mood, "neutral")
        if who == LAD and mood != "laugh":
            style = "m_soft" if mood != "awe" else "m_wonder"
        im = base(Y, "blink" if blink else style).copy()

    d = ImageDraw.Draw(im)

    def xy(x, y):
        return round(800 + 1143 * x), round(800 + 1143 * y)

    def dot(x, y, r, c):
        d.ellipse((xy(x - r, y - r), xy(x + r, y + r)), c)

    if mood in ("wistful", "memory", "softest") and not blink:
        # Lift the tear line for the two dry-eyed smiles.
        face = artwork("bloom")
        im.paste(face.crop((350, 981, 1250, 1250)), (350, 981))
    if mood == "crumbs":
        for x, y in ((0.26, 0.371), (0.321, 0.334), (0.288, 0.39), (0.315, 0.374)):
            d.line([xy(x, y), xy(x + 0.015, y + 0.012)], "#9b756b", 7)
    if mood in ("stars", "awe") and not blink:
        for side in (-1, 1):
            x = side * 0.21 + 0.008
            y = 0.263 if girl else 0.241
            if mood == "stars":
                d.polygon(
                    [
                        xy(x + r * sin(i * pi / 5), y - r * cos(i * pi / 5))
                        for i, r in enumerate([0.039, 0.017] * 5)
                    ],
                    "#ffe986",
                )
            else:
                for j in range(9):
                    dot(
                        x + 0.029 * cos(2 * pi * j / 9),
                        y + 0.029 * sin(2 * pi * j / 9),
                        0.005,
                        ["#fff9c5", "#ffabb0", "#87eaff"][j % 3],
                    )
    if who in (LAD, LASS):
        for side in (-1, 1):
            x, y = xy(side * 0.22, 0.24)
            im.paste(
                im.crop((x - 172, y - 146, x + 172, y + 146)).resize((380, 317)),
                (x - 190, y - 155),
            )
    if mood not in ("dots", "crooked") or opened:
        d.rectangle((xy(-0.132, 0.383), xy(0.132, 0.53)), SKIN if girl else "#ffdbc1")
        smile = mood in (
            "soft",
            "bloom",
            "memory",
            "laugh",
            "relief",
            "shy",
            "softest",
            "wistful",
            "avert",
            "beam",
            "call",
            "smile",
            "flush",
        )
        if opened or mood in ("awe", "surprise", "wide", "call"):
            w = (
                0.095
                if mood in ("panic", "laugh", "call")
                else 0.066
                if smile
                else 0.041
            )
            h = 0.093 if w > 0.08 else 0.063 if opened else 0.032
            curve = _arc(
                (-w, 0.409), (0, 0.428 if smile else 0.361), (w, 0.409)
            ) + _arc((w, 0.409), (0, 0.432 + 1.5 * h), (-w, 0.409))
            d.polygon([xy(*p) for p in curve], MOUTH)
            if opened:
                d.ellipse(
                    (xy(-w * 0.55, 0.417 + 0.39 * h), xy(w * 0.55, 0.417 + 0.66 * h)),
                    "#fc9b93",
                )
        else:
            w = 0.074 if smile else 0.047
            bend = {
                "wistful": 0.455,
                "softest": 0.49,
                "wet": 0.398,
                "stars": 0.401,
                "worried": 0.4,
                "panic": 0.393,
            }.get(mood, 0.475 if smile else 0.429)
            d.line(
                [xy(*p) for p in _arc((-w, 0.419), (0, bend), (w, 0.416))], MOUTH, 11
            )
    return im
