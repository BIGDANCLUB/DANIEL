"""第5章だけの顔。UV上の座標は chars._chic_portrait と同じ。"""

from functools import lru_cache

import bpy
import numpy as np
from chars import SPECS, _arc, _chic_portrait, set_face
from PIL import Image, ImageDraw, ImageFilter

from committee_faces import BROW, artwork
from madoka import M
from parts import FPS
from school import Y

KUJO = "kujo_c"


@lru_cache(maxsize=24)
def base(key, mood):
    return _chic_portrait({"skin": "ffdbc1", **SPECS[key]}, mood)


def portrait(key, mood, opened, blink, paint):
    if key == M:
        style = {
            "forced": "soft",
            "stiff": "wide",
            "pale": "worried",
            "panic": "wide",
            "tears": "bloom",
            "touched": "wonder",
            "half": "worried",
        }.get(mood, mood)
        im = artwork(style, paint, opened, blink, 0.52 if mood == "tears" else 1)
    else:
        style = {
            "freeze": "surprised_closed",
            "doubt": "sad",
            "firm": "neutral",
            "cry": "neutral",
            "shy": "blush",
            "stung": "sad",
        }.get(mood, "smile")
        im = base(key, "blink" if blink else style).copy()
    k = im.width / 1.4
    d = ImageDraw.Draw(im)
    skin = "#" + SPECS[key].get("skin", "ffdbc1")

    def p(x, y):
        return round(800 + k * x), round(800 + k * y)

    def curve(a, b, c, color, w):
        d.line([p(*pt) for pt in _arc(a, b, c)], color, round(k * w), joint="curve")

    def dot(x, y, w, h, c):
        d.ellipse((p(x - w, y - h), p(x + w, y + h)), c)

    if mood in ("pale", "cold", "panic", "touched"):
        mask = Image.new("L", im.size)
        pen = ImageDraw.Draw(mask)
        flush = mood in ("panic", "touched")
        if flush:
            for side in (-1, 1):
                x = 0.29 * side
                pen.ellipse((p(x - 0.16, 0.32), p(x + 0.16, 0.429)), 212)
        else:
            pen.rectangle((p(-0.7, -0.7), p(0.7, 0.235)), 142 if mood == "pale" else 68)
        im.paste(
            "#ff525c" if flush else "#7291ba",
            mask=mask.filter(ImageFilter.GaussianBlur(44 if flush else 88)),
        )
    for sg in (-1, 1):
        if mood in ("forced", "half", "tears", "firm", "cry", "cold"):
            d.rectangle(
                (p(sg * 0.214 - 0.14, 0.041), p(sg * 0.214 + 0.14, 0.147)),
                skin if mood != "cold" else "#e0c9bf",
            )
            if key == M:
                curve(
                    (sg * 0.118, 0.092),
                    (sg * 0.184, 0.086),
                    (sg * 0.308, 0.154),
                    BROW,
                    0.012,
                )
            else:
                curve(
                    (sg * 0.105, 0.152),
                    (sg * 0.223, 0.105),
                    (sg * 0.315, 0.10),
                    "#483539",
                    0.016,
                )
        if mood == "tears" and not blink:
            for col, w in [("#91cbeb", 0.019), ("#fffdf7", 0.009)]:
                curve(
                    (sg * 0.163, 0.332), (sg * 0.245, 0.35), (sg * 0.314, 0.303), col, w
                )
            dot(sg * 0.302, 0.335, 0.019, 0.024, "#a8e0f7")
            dot(sg * 0.298, 0.329, 0.011, 0.013, "white")
        if mood in ("panic", "touched"):
            for i in range(4):
                x = sg * (0.241 + i * 0.031)
                curve((x, 0.39), (x + 0.006, 0.37), (x + 0.014, 0.35), "#d6635f", 0.005)
        if mood == "cold" and not blink:
            d.rectangle(
                (p(0.22 * sg - 0.145, 0.164), p(0.22 * sg + 0.145, 0.222)), "#e0c9bf"
            )
            curve(
                (0.11 * sg, 0.23),
                (0.21 * sg, 0.212),
                (0.341 * sg, 0.211),
                "#342c34",
                0.018,
            )
    if key != M or mood in ("forced", "half", "panic", "pale", "stiff", "touched"):
        d.rectangle((p(-0.145, 0.38), p(0.145, 0.53)), skin)
        lip = "#70353f"
        if mood in ("idol", "freeze", "forced", "half"):
            w = {"idol": 0.119, "freeze": 0.091, "forced": 0.08, "half": 0.058}[mood]
            y = 0.396 if mood == "idol" else 0.413
            if mood in ("idol", "freeze") or opened:
                a, b = (-w, y), (w, y)
                outer = _arc(a, (0, 0.435), b) + _arc(
                    b, (0, 0.571 if opened else 0.51), a
                )
                d.polygon([p(*pt) for pt in outer], lip)
                if key == KUJO:
                    teeth = _arc(a, (0, 0.447), b) + _arc(b, (0, 0.485), a)
                    d.polygon([p(*pt) for pt in teeth], "white")
                if opened:
                    dot(0, 0.471, 0.047, 0.012, "#ffa19a")
            else:
                curve(
                    (-w, y),
                    (0, 0.472 if mood == "forced" else 0.432),
                    (w, y),
                    lip,
                    0.011,
                )
        elif opened:
            w = 0.084 if mood in ("cry", "panic") else 0.042
            h = 0.065 if mood == "cry" else 0.044 if mood == "panic" else 0.032
            dot(0, 0.431, w, h, lip)
            dot(0, 0.431 + h * 0.55, w * 0.65, h * 0.29, "#f88c89")
        elif mood in ("stiff", "panic"):
            dot(0, 0.43, 0.023, 0.014, lip)
        elif mood in ("cold", "shy"):
            curve((-0.068, 0.422), (0, 0.46), (0.065, 0.412), lip, 0.009)
        else:
            curve((-0.06, 0.437), (0, 0.413), (0.06, 0.434), lip, 0.009)
    return im


def express(actor, key, mood, who, s, t, phase=0, paint=""):
    if mood == "cry" and not any(a <= t < b for a, b, *_ in s.captions):
        mood = "firm"
    opened = any(
        role == who and start <= t < end and int((t - start) * FPS / 3) % 2 == 0
        for start, end, role, _ in s.captions
    )
    blink = mood not in (
        "stiff",
        "panic",
        "tears",
        "freeze",
        "cry",
        "cold",
        "wide",
    ) and any(0 <= t - b - phase < 0.105 for b in s.blinks)
    if key not in (M, KUJO) and (key != Y or mood in ("neutral", "surprised", "smile")):
        face = (
            "blink"
            if blink
            else ("smile_open" if mood == "smile" else "surprised")
            if opened
            else mood
        )
        if actor["expression"] != face:
            set_face(actor, face)
        return
    name = f"festival.{key}.{mood}.{paint}.{opened}.{blink}"
    if actor["expression"] == name:
        return
    tex = bpy.data.images.get(name)
    if tex is None:
        im = portrait(key, mood, opened, blink, paint)
        tex = bpy.data.images.new(name, *im.size)
        tex.pixels.foreach_set(
            (np.asarray(im.convert("RGBA"), dtype=np.float32)[::-1] / 255).ravel()
        )
    actor["face_mesh"].active_material.node_tree.nodes["portrait"].image = tex
    actor["expression"] = name
