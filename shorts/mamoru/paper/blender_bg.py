"""Blender の駅の場面を、水無瀬（3Dの人形）なしで書き出し、毎コマのカメラと立ち位置を JSON に保存する。
usage: python3 blender_bg.py s01_open 出力フォルダ [first last]"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hakubacho"))
import film as F  # noqa: E402

name, out = sys.argv[1], sys.argv[2]
t0, nf = F.scene_span(name)
F.SC.update(t0=t0, nf=nf)
F.SCENES[name](nf)
F.S.toonify_all(0.3)
for o in bpy.data.objects:          # 3D の水無瀬（名前が w_ ではじまるもの）は描かない
    if o.name.startswith("w_"):
        o.hide_render = True
sc = bpy.context.scene
os.makedirs(out, exist_ok=True)
cams = []
dg = bpy.context.evaluated_depsgraph_get()
for f in range(1, nf + 1):
    sc.frame_set(f)
    cam = sc.camera
    M = cam.matrix_world
    P = cam.calc_matrix_camera(dg, x=540, y=960)
    fovy = 2 * math.degrees(math.atan(1 / P[1][1]))
    pos = M.translation
    fwd = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
    up = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    r = bpy.data.objects.get("w_root")
    rp = r.matrix_world.translation if r else Vector()
    ryaw = r.matrix_world.to_euler().z if r else 0.0
    cams.append(dict(f=f, pos=list(pos), fwd=list(fwd), up=list(up), fovy=fovy, root=list(rp), yaw=ryaw))
json.dump(dict(scene=name, nf=nf, fps=F.FPS, t0=t0, cams=cams), open(os.path.join(out, "cam.json"), "w"))
first = int(sys.argv[3]) if len(sys.argv) > 3 else None
last = int(sys.argv[4]) if len(sys.argv) > 4 else None
F.S.render(out, nf, 1, first, last)
