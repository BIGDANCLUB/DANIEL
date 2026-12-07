"""黒い男だけの形（マスク）と、毎コマの男の位置を書き出す（紙の水無瀬が男のうしろに回ったとき隠すため）。
usage: python3 blender_mask.py s01_open 出力フォルダ"""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hakubacho"))
import film as F  # noqa: E402

name, out = sys.argv[1], sys.argv[2]
t0, nf = F.scene_span(name)
F.SC.update(t0=t0, nf=nf)
F.SCENES[name](nf)
keep = ("m_",)
for o in bpy.data.objects:
    if o.type in ("MESH", "CURVE") and not o.name.startswith(keep):
        o.hide_render = True
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.render.use_freestyle = False
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
os.makedirs(out, exist_ok=True)
pos = []
for f in range(1, nf + 1):
    sc.frame_set(f)
    r = bpy.data.objects.get("m_root")
    pos.append(list(r.matrix_world.translation) if r else [0, 0, 0])
    sc.render.filepath = os.path.join(out, f"mask_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
json.dump(dict(man=pos), open(os.path.join(out, "man.json"), "w"))
