"""第7章用 UV。従来のまぶた、瞳と頬の色を使い、涙や青のりも顔に追従させる。"""

import bpy
import numpy as np
from chars import SPECS, _arc
from PIL import ImageDraw

from festival_faces import base, portrait
from keepsake_faces import artwork6
from parts import BOY, GIRL
from school import B, Y


def grin(opened, blink):
    # 口を閉じるコマでも、両端を上げた歯の白い帯を残す。
    im = base(B, "m_blink" if blink else "m_soft").copy()
    d = ImageDraw.Draw(im)
    d.rectangle((682, 1249, 918, 1332), "#" + SPECS[B]["skin"])
    left, right = (657, 1250), (943, 1241)
    top = _arc(left, (800, 1300), right)
    d.polygon(top + _arc(right, (800, 1481 if opened else 1410), left), "#79363c")
    d.polygon(
        _arc((678, 1260), (800, 1302), (922, 1253))
        + _arc((922, 1253), (800, 1340 if opened else 1381), (678, 1260)),
        "#fffdf4",
    )
    if opened:
        d.ellipse((748, 1321, 852, 1354), "#ff9994")
    return im


def apply(a, key, mood, opened, blink):
    node = a["face_mesh"].active_material.node_tree.nodes["portrait"]
    name = f"finale.{key}.{mood}.{opened}.{blink}"
    tex = bpy.data.images.get(name)
    if tex is None:
        if key.startswith("mate"):
            eyes = {"laugh": "beam", "wonder": "wonder"}.get(mood, "soft")
            style = "m_blink" if blink else "m_" + eyes
            im = base(key, style + ("_open" if opened else ""))
        elif key == B:
            if mood == "toothy":
                im = grin(opened, blink)
            else:
                style = "neutral" if mood == "dry" else "smile"
                if opened:
                    style = "smile_open"
                if mood == "spit":
                    style = "surprised"
                im = base(key, "blink" if blink else style).copy()
            d = ImageDraw.Draw(im)
            for i, (x, y) in enumerate(
                ((645, 1281), (619, 1315), (943, 1285), (960, 1257), (906, 1325))
            ):
                d.line((x, y, x + 20, y + (-1) ** i * 14), "#406235", 13)
        elif key == Y:
            im = artwork6(BOY, "neutral" if mood == "confess" else mood, opened, blink)
            if not blink:
                eyes = base(Y, "m_wonder" if mood == "surprise" else "m_soft")
                im.paste(eyes.crop((300, 810, 1300, 1220)), (300, 810))
        else:
            im = artwork6(
                GIRL, "wide" if mood in ("well", "wide") else "softest", opened, blink
            )
            if not blink and mood != "wide":
                eyes = portrait(key, "tears", False, False, "")
                im.paste(eyes.crop((334, 800, 1266, 1220)), (334, 800))
                d = ImageDraw.Draw(im)
                for sg in (-1, 1):
                    x = 800 + sg * 347
                    y = 1196 + (51 if mood == "fall" and sg == 1 else 0)
                    d.line((x, 1184, x + sg * 8, y), "#bceaff", 17)
                    d.ellipse((x - 21, y - 16, x + 21, y + 33), "#9bd3ed")
                    d.ellipse((x - 13, y - 11, x + 11, y + 12), "white")
                    d.ellipse((x - 7, y + 21, x + 8, y + 27), "#f1ffff")
        tex = bpy.data.images.new(name, *im.size)
        tex.pixels.foreach_set(
            (np.asarray(im.convert("RGBA"), dtype=np.float32)[::-1] / 255).ravel()
        )
    if node.image != tex:
        node.image = tex
