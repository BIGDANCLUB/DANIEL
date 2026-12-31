"""サムネ用の素材を透過で書き出す。python3 thumb/render.py {girl|girl_neon|boy|mob|extras|room|room_day} 出力先 [samples]"""
import sys
from math import radians as rad
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[1] / "design")]
import bpy
import film  # noqa: F401  (パスの設定)
from chars import linear
from make_sheet import camera, lamp, setup

import epilogue
from epilogue import M, Y, roof_face, startled
from madoka import reach
from school import costume

what, dest = sys.argv[1], Path(sys.argv[2])
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 6


def scene_for(w, h, scale, z, x=0, exposure=-0.3):
    sc = setup("CYCLES", True)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.cycles.samples = samples
    sc.cycles.denoising_quality = "HIGH"
    sc.view_settings.exposure = exposure
    sc.render.threads = 2
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (*linear("fff0f4"), 1)
    camera((x, -16, z), (x, 0, z), scale)
    return sc


def rims(l, r):
    lamp((-4, 2.4, 5), 1500, 2.4, l, (0, 0, 2.6))
    lamp((4, 2.4, 5), 1500, 2.4, r, (0, 0, 2.6))
    lamp((2, -6, 5), 480, 5, "fff3ec", (0, 0, 2.6))


def save(sc, name):
    sc.render.filepath = str(dest / f"{name}.png")
    bpy.ops.render.render(write_still=True)


if what in ("girl", "girl_neon"):
    sc = scene_for(1500, 1500, 3.0, 2.62)
    rims(*(("35c4ff", "ff4fd8") if what == "girl_neon" else ("ff9fdc", "ffd58a")))
    a = costume(M)
    epilogue.ready(sc, sc.camera, {M: a}, None)
    a.rotation_euler.z = rad(14)
    a["head"].rotation_euler = (rad(3), rad(11), rad(3))
    roof_face(a, M, "bloom", True, False, "rosy", 0.33)
    save(sc, what)
elif what == "boy":
    sc = scene_for(1500, 1500, 3.0, 2.72)
    rims("ff8fd0", "8fb4ff")
    a = costume(Y)
    a.rotation_euler.z = rad(-38)
    a["head"].rotation_euler = (rad(-4), rad(-7), rad(2))
    reach(a, "R", (-0.62, -0.78, 2.42))
    startled(a, Y, True)
    save(sc, "boy")
elif what == "mob":
    sc = scene_for(1500, 1500, 3.0, 2.62)
    rims("9fd0ff", "cfe6ff")
    a = costume("mate3")
    a.rotation_euler.z = rad(16)
    save(sc, "mob")
elif what == "extras":
    for i, (k, yaw) in enumerate((("mate2", 22), ("mate3", -14), ("mate4", 18), ("mate5", -24))):
        sc = scene_for(600, 700, 4.6, 2.05)
        rims("ffd2ea", "ffe2b0")
        a = costume(k)
        a.rotation_euler.z = rad(yaw)
        save(sc, f"extra{i}")
elif what == "room_day":
    # 空と建物は透過にして、compose.py で青空を入れる
    from sets import build_classroom

    sc = scene_for(1920, 1080, 11.6, 3.0, -1.7, -0.25)
    lamp((-4, 1.6, 6.5), 900, 3.5, "fff0d0")
    lamp((0, -8, 5), 1050, 8, "eaf2ff")
    room = build_classroom()
    for o in room.children_recursive:
        if o.name.startswith(("sky", "town", "glass")):
            o.hide_render = True
    sc.camera.location.z = 2.85 + 2.2
    sc.camera.rotation_euler.x = rad(82)
    save(sc, "room_day")
else:
    from sets import build_classroom

    sc = scene_for(1920, 1080, 13, 3.0)
    lamp((-4, 1.6, 6.5), 948, 3.5, "ffdeaa")
    lamp((0, -8, 5), 1120, 8, "fff5ee")
    build_classroom()
    sc.camera.location.z = 3.0 + 2.2
    sc.camera.rotation_euler.x = rad(82)
    save(sc, "room")
