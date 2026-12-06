"""アニメの子の試し：正面・横・うしろの全身と、顔のアップ（表情4つ）を白い背景で。
usage: python3 anime_test.py 出力フォルダ"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film as F  # noqa: E402

S, K = F.S, F.K

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    K.W.reset()
    S.lights()
    S.ink(1.5)
    w = S.person((0, 0, 0), 0, S.HM.ANIME, "w")
    sc = bpy.context.scene
    K.W.render_setup(os.path.join(out, "a_####.png"), 1, 1, res=tuple(int(x) for x in os.environ.get("RES", "540x960").split("x")), samples=5)
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.film_transparent = True
    cam_d = bpy.data.cameras.new("c")
    cam = bpy.data.objects.new("c", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    from mathutils import Vector
    shots = [("front", (0, 3.8, 0.85), (0, 0, 0.85), 40, 0), ("side", (-3.8, 0, 0.85), (0, 0, 0.85), 40, 0),
             ("back", (0, -3.8, 0.85), (0, 0, 0.85), 40, 0), ("q34", (2.6, 3.4, 1.2), (0, 0, 0.95), 40, 0)]
    for i in range(4):
        shots.append((f"face{i}", (0, 1.0, 1.45), (0, 0, 1.45), 85, i))
    shots.append(("face34", (0.65, 0.8, 1.46), (0, 0, 1.45), 85, 0))
    for nm, loc, tgt, lens, ex in shots:
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam_d.lens = lens
        w.expr(ex)
        sc.render.filepath = os.path.join(out, f"{nm}.png")
        bpy.ops.render.render(write_still=True)
