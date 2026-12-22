"""第7章用 UV。従来のまぶた、瞳と頬の色を使い、涙や青のりも顔に追従させる。"""

import bpy
import numpy as np
from PIL import ImageDraw

from festival_faces import base, portrait
from keepsake_faces import artwork6
from parts import BOY, GIRL
from school import B, Y


def apply(a, key, mood, opened, blink):
    node = a["face_mesh"].active_material.node_tree.nodes["portrait"]
    name = f"finale.{key}.{mood}.{opened}.{blink}"
    tex = bpy.data.images.get(name)
    if tex is None:
        if key == B:
            im = base(
                key,
                "blink"
                if blink
                else (
                    "surprised"
                    if mood == "spit"
                    else "smile_open"
                    if opened
                    else "neutral"
                    if mood == "dry"
                    else "smile"
                ),
            ).copy()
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
