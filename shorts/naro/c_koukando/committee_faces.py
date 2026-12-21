"""まどかの演技。第3章の虹彩とまつげをそのまま使い、顔のUV上で描き分ける。"""

from functools import lru_cache
from math import exp

import bpy
import numpy as np
from chars import SPECS, _chic_portrait, mix
from PIL import Image, ImageDraw, ImageFilter

from madoka import M
from parts import FPS, GIRL

SKIN = "#" + SPECS[M]["skin"]
INK = "#30212a"
MOUTH = "#733c40"
BROW = "#" + mix(SPECS[M]["hair"], "30212a", 0.55)


@lru_cache(maxsize=8)
def portrait(name):
    return _chic_portrait(SPECS[M], "m_" + name)


def artwork(mood, paint="", opened=False, blink=False, smile=1):
    wonder = mood in ("wonder", "shy", "wide", "dots", "down", "worried")
    base = (
        "blink"
        if blink
        else "beam"
        if mood == "beam"
        else "wonder"
        if wonder
        else "soft"
    )
    custom_eyes = mood in ("dots", "relief", "strain")
    im = (
        Image.new("RGB", (1600, 1600), SKIN)
        if custom_eyes
        else portrait(base + ("_open" if opened else "")).copy()
    )
    d = ImageDraw.Draw(im)
    k = im.width / 1.4

    def point(x, y):
        return round(800 + k * x), round(800 + k * y)

    def oval(x, y, w, h, c, pen=d):
        pen.ellipse((point(x - w, y - h), point(x + w, y + h)), c)

    def arc(x, y, b, c, x1, y1, w, color):
        path = []
        for i in range(33):
            t = i / 32
            path.append(
                point(
                    x * (1 - t) ** 2 + 2 * t * (1 - t) * b + x1 * t * t,
                    y * (1 - t) ** 2 + 2 * t * (1 - t) * c + y1 * t * t,
                )
            )
        d.line(path, color, round(k * w), joint="curve")

    if mood in ("shy", "pout", "relief", "bloom", "strain", "down", "dots"):
        alpha = Image.new("L", im.size)
        for sg in [-1, 1]:
            oval(
                sg * 0.29,
                0.364,
                0.13,
                0.033,
                194 if mood in ("shy", "strain") else 142 if mood == "relief" else 95,
                ImageDraw.Draw(alpha),
            )
        im.paste("#ff6669", mask=alpha.filter(ImageFilter.GaussianBlur(33)))
    for sg in (-1, 1):
        if mood in ("shy", "strain", "bloom", "relief"):
            for j in range(3):
                x = sg * (0.258 + 0.026 * j)
                arc(x, 0.379, x + 0.006, 0.365, x + 0.011, 0.354, 0.004, "#e78878")
        if mood in ("down", "dots", "relief", "pout", "strain", "worried"):
            d.rectangle(
                (point(sg * 0.22 - 0.16, 0.04), point(sg * 0.22 + 0.16, 0.15)), SKIN
            )
        if mood in ("shy", "wide", "down", "worried") and not blink:
            # Move the iris independently of the eye outline, retaining the highlights.
            x = sg * 0.218
            rect = (*point(x - 0.115, 0.15), *point(x + 0.115, 0.34))
            eye = np.array(im.crop(rect))
            yy, xx = np.indices(eye.shape[:2])
            dx = (xx + rect[0] - 800) / k - (sg * 0.209 - 0.01)
            dy = (yy + rect[1] - 800) / k - 0.251
            h = 0.084
            iris = (dx / 0.075) ** 2 + (dy / h) ** 2 <= 1.015
            dx1 = (dx - (0.035 if mood == "shy" else 0)) * (
                1.11 if mood == "wide" else 1
            )
            dy1 = (dy - (0.038 if mood in ("down", "worried") else 0.006)) * (
                1.12 if mood == "wide" else 1
            )
            mask = (dx1 / 0.075) ** 2 + (dy1 / h) ** 2 < 1
            src = eye.copy()
            inside = iris | ((eye[:, :, 1] > 220) & (eye[:, :, 2] > 201))
            eye[iris] = (255, 251, 243)
            ys = np.clip(np.rint(yy + (dy1 - dy) * k).astype(int), 0, len(eye) - 1)
            xs = np.clip(np.rint(xx + (dx1 - dx) * k).astype(int), 0, eye.shape[1] - 1)
            eye[mask & inside] = src[ys, xs][mask & inside]
            im.paste(Image.fromarray(eye), rect[:2])
        if custom_eyes:
            if mood == "dots":
                oval(sg * 0.20, 0.253, 0.025, 0.033, INK)
            elif mood == "strain":
                arc(sg * 0.32, 0.205, sg * 0.23, 0.242, sg * 0.141, 0.268, 0.014, INK)
                arc(sg * 0.141, 0.268, sg * 0.23, 0.27, sg * 0.315, 0.296, 0.014, INK)
            else:
                arc(sg * 0.113, 0.275, sg * 0.214, 0.199, sg * 0.331, 0.264, 0.016, INK)
                arc(sg * 0.287, 0.251, sg * 0.329, 0.266, sg * 0.349, 0.241, 0.009, INK)
        if mood == "down" and not blink:
            # The lowered lids are reserved for the hurt reaction.
            d.rectangle(
                (point(sg * 0.218 - 0.15, 0.144), point(sg * 0.218 + 0.15, 0.245)), SKIN
            )
            arc(sg * 0.103, 0.238, sg * 0.215, 0.254, sg * 0.333, 0.244, 0.019, INK)
            arc(sg * 0.294, 0.247, sg * 0.33, 0.26, sg * 0.352, 0.235, 0.009, INK)
        if mood in ("down", "dots", "relief", "pout", "strain", "worried"):
            y = 0.095 if mood in ("worried", "dots", "down") else 0.126
            drop = 0.061 if mood in ("down", "worried") else 0.025
            arc(sg * 0.132, y, sg * 0.211, y - 0.019, sg * 0.307, y + drop, 0.009, BROW)
        if (sg == 1 and paint in ("dot", "right", "both", "left")) or (
            sg == -1 and paint in ("right", "both")
        ):
            if sg == 1 and paint in ("dot", "right"):
                oval(0.301, 0.383, 0.035, 0.033, "#1964cd")
                oval(0.309, 0.371, 0.011, 0.007, "#84dfff")
            else:
                for j in range(3):
                    x = sg * (0.272 + j * 0.033)
                    arc(
                        x - sg * 0.07,
                        0.414 - j * 0.022,
                        x,
                        0.392 - j * 0.016,
                        x + sg * 0.05,
                        0.371 - j * 0.011,
                        0.029,
                        "#1060cf",
                    )
                oval(sg * 0.247, 0.396, 0.029, 0.024, "#1769da")
                oval(sg * 0.32, 0.419, 0.013, 0.011, "#195fd3")
                oval(sg * 0.271, 0.369, 0.021, 0.005, "#69d5ff")
    if mood in (
        "down",
        "worried",
        "shy",
        "pout",
        "wide",
        "dots",
        "strain",
        "bloom",
        "relief",
    ):
        d.rectangle((point(-0.114, 0.385), point(0.114, 0.52)), SKIN)
        if opened or mood == "wide":
            if mood in ("bloom", "relief"):
                arc(-0.069, 0.407, 0, 0.49, 0.069, 0.407, 0.023, MOUTH)
                oval(0, 0.438, 0.055, 0.023, "#aa4c58")
                oval(0, 0.448, 0.04, 0.01, "#ff9390")
            else:
                oval(0, 0.429, 0.035, 0.03, MOUTH)
                oval(0, 0.442, 0.019, 0.009, "#f2918b")
        elif mood in ("pout", "strain"):
            for sg in (-1, 1):
                arc(0, 0.417, sg * 0.023, 0.454, sg * 0.053, 0.417, 0.011, MOUTH)
                arc(
                    sg * 0.421,
                    0.34,
                    sg * 0.471,
                    0.38,
                    sg * 0.421,
                    0.422,
                    0.005,
                    "#d77e71",
                )
        elif mood in ("shy", "down", "worried"):
            arc(-0.052, 0.435, 0, 0.409, 0.052, 0.435, 0.008, MOUTH)
        elif mood == "dots":
            oval(0, 0.421, 0.019, 0.01, MOUTH)
        else:
            w = 0.046 + 0.05 * smile
            arc(
                -w,
                0.424 - 0.02 * smile,
                0,
                0.43 + 0.052 * smile,
                w,
                0.424 - 0.02 * smile,
                0.01,
                MOUTH,
            )
    return im


def cheeks(a):
    face = a["face_mesh"]
    face.shape_key_add(name="rest")
    key = face.shape_key_add(name="pout")
    for v in key.data:
        x, y, z = v.co
        if y < 0:
            weight = exp(
                -(((abs(x) - 0.437) / 0.171) ** 2) - ((z + 0.344) / 0.145) ** 2
            )
            v.co.x += 0.069 * weight * (1 if x > 0 else -1)
            v.co.y -= 0.073 * weight


def express(a, s, t, mood, paint="", smile=1, puff=0):
    opened = any(
        who == GIRL and start <= t < end and int((t - start) * FPS / 3) % 2 == 0
        for start, end, who, _ in s.captions
    )
    blink = mood in ("soft", "shy", "wonder", "bloom", "down", "worried") and any(
        0 <= t - b < 0.115 for b in s.blinks
    )
    if s.fx == "bloom":
        blink = 1.16 < t < 1.31
    key = f"p04.{mood}.{paint}.{opened}.{blink}.{smile}"
    if s.fx in ("pout", "dont"):
        a["face_mesh"].data.shape_keys.key_blocks["pout"].value = puff
    if a["expression"] == key:
        return
    tex = bpy.data.images.get(key)
    if not tex:
        im = artwork(mood, paint, opened, blink, smile)
        tex = bpy.data.images.new(key, *im.size)
        tex.pixels.foreach_set(
            (np.asarray(im.convert("RGBA"), dtype=np.float32)[::-1] / 255).ravel()
        )
    a["face_mesh"].active_material.node_tree.nodes["portrait"].image = tex
    a["expression"] = key
