"""サムネ用の素材を透過で書き出す。python3 thumb/render.py {girl|girl_neon|boy|girl_ref|boy_ref|mob|extras|room|room_day|class3d} 出力先 [samples]"""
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
elif what == "girl_ref":
    # 相手のほうを向き、口もとに手を当ててウインク
    from PIL import Image, ImageDraw, ImageFilter

    from keepsake_faces import artwork6
    from parts import GIRL

    sc = scene_for(1500, 1500, 3.4, 2.5)
    rims("35c4ff", "ff4fd8")
    a = costume(M)
    epilogue.ready(sc, sc.camera, {M: a}, None)
    a.rotation_euler.z = rad(20)
    a["head"].rotation_euler = (rad(5), rad(-9), rad(4))

    def wink():
        im = artwork6(GIRL, "bloom", True, False).convert("RGB")
        shut = artwork6(GIRL, "bloom", True, True).convert("RGB")
        im.paste(shut.crop((830, 780, 1330, 1225)), (830, 780))
        m = Image.new("L", im.size)
        for x in (484, 1116):
            ImageDraw.Draw(m).ellipse((x - 200, 1175, x + 200, 1335), 120)
        im.paste("#ff3c70", mask=m.filter(ImageFilter.GaussianBlur(55)))
        return im

    epilogue.texture(a, "wink", wink)
    reach(a, "R", (-0.1, -0.82, 2.12))
    save(sc, "girl_ref")
elif what == "boy_ref":
    # 右から向き合う横顔。赤面と汗
    from PIL import Image, ImageDraw, ImageFilter

    sc = scene_for(1500, 1500, 3.4, 2.6)
    rims("ff8fd0", "8fb4ff")
    a = costume(Y)
    a.rotation_euler.z = rad(-58)
    a["head"].rotation_euler = (rad(-3), rad(-3), rad(4))
    plain = epilogue.texture

    def flushed(actor, name, draw):
        def more():
            im = draw().convert("RGB")
            m = Image.new("L", im.size)
            for x in (470, 1130):
                ImageDraw.Draw(m).ellipse((x - 190, 1175, x + 190, 1330), 170)
            im.paste("#ff4a5a", mask=m.filter(ImageFilter.GaussianBlur(48)))
            d = ImageDraw.Draw(im)
            for x, y, r in ((330, 1010, 44),):
                d.polygon([(x, y - r * 2.3), (x - r, y), (x + r, y)], "#d8f4ff")
                d.ellipse((x - r, y - r, x + r, y + r), "#d8f4ff")
                d.ellipse((x - r * 0.5, y - r * 0.2, x, y + r * 0.5), "white")
            return im

        plain(actor, name + ".flush", more)

    epilogue.texture = flushed
    startled(a, Y, False)
    save(sc, "boy_ref")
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
elif what == "class3d":
    # 奥行きのある教室。左奥に黒板、右に大きな窓、天井に蛍光灯、席に生徒。窓の外は透過。
    import json
    import random

    from bpy_extras.object_utils import world_to_camera_view
    from chars import box, link
    from mathutils import Vector
    from sets import _daylight, _desk

    import finale_faces

    sc = scene_for(1920, 1080, 10, 3, 0, -0.32)
    cam = sc.camera
    cam.data.type = "PERSP"
    cam.data.lens = 27
    cam.location = (-0.6, -8.2, 3.5)
    cam.rotation_euler = (Vector((0.5, 9, 3.25)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    room = link("room", None, (0, 0, 0))
    rng = random.Random(4)

    def part(name, c, pos, dims, r=0):
        return box(room, name, c, pos, dims, r)

    L, R, BACK, TOP = -8.4, 4.7, 9.5, 6.9
    for j in range(26):
        for k in range(6):
            part("板", rng.choice(["b97c4e", "c58a59", "b8774a", "ad6f45", "cc9463"]), (L + 0.3 + j * 0.56, -7 + k * 3 + (j % 2) * 1.4, -0.05), (0.545, 2.98, 0.1), 0.006)
    part("床下", "8a5a38", ((L + R) / 2, 0, -0.12), (R - L, 22, 0.1))
    part("奥の壁", "f3e6d2", ((L + R) / 2, BACK, TOP / 2), (R - L, 0.2, TOP))
    part("左の壁", "eadcc8", (L, 0, TOP / 2), (0.2, 22, TOP))
    part("天井", "f1ece6", ((L + R) / 2, 0, TOP), (R - L, 22, 0.16))
    for i in range(-4, 5):
        part("天井の目地", "d8d0c8", ((L + R) / 2, i * 2.1, TOP - 0.09), (R - L, 0.035, 0.02))
    for x in (-5.4, -1.8, 1.9):
        for y in (-1.5, 2.4, 6.3):
            part("灯具", "d9d9de", (x, y, TOP - 0.17), (0.75, 2.5, 0.16), 0.03)
            part("蛍光灯", _daylight("ffffff", 3.4), (x, y, TOP - 0.27), (0.5, 2.3, 0.07), 0.02)
    # 黒板まわり
    part("黒板のわく", "a8743f", (-2.5, BACK - 0.16, 3.95), (9.3, 0.16, 3.96), 0.04)
    part("黒板", "24705a", (-2.5, BACK - 0.27, 3.95), (8.95, 0.08, 3.62))
    part("チョーク受け", "c89a63", (-2.5, BACK - 0.42, 1.98), (9.3, 0.4, 0.1), 0.02)
    for i, c in enumerate(("ffffff", "ffb0c0", "fff08a", "a8dcff")):
        part("チョーク", c, (-0.4 + i * 0.36, BACK - 0.45, 2.07), (0.24, 0.06, 0.06), 0.02)
    part("教卓", "b57b47", (-2.3, 7.0, 1.0), (2.5, 1.0, 2.0), 0.05)
    part("教卓の板", "d49a5e", (-2.3, 7.0, 2.03), (2.8, 1.25, 0.12), 0.04)
    for i, c in enumerate(("fffaf0", "ffd9d9", "e2f3ff", "fff2b8")):
        part("掲示", c, (2.45 + (i % 2) * 1.05, BACK - 0.14, 4.45 - (i // 2) * 1.35), (0.86, 0.04, 1.14), 0.01)
    part("時計", "49405a", (3.0, BACK - 0.14, 5.85), (0.98, 0.1, 0.98), 0.46)
    part("時計の白", "ffffff", (3.0, BACK - 0.21, 5.85), (0.8, 0.06, 0.8), 0.38)
    part("長針", "2a2436", (3.0, BACK - 0.26, 5.98), (0.05, 0.02, 0.32))
    part("短針", "2a2436", (3.11, BACK - 0.26, 5.85), (0.24, 0.02, 0.06))
    # 右の窓
    part("腰壁", "efe0ca", (R, 0, 0.95), (0.3, 22, 1.9))
    part("窓台", "d8b489", (R - 0.18, 0, 1.93), (0.6, 22, 0.12), 0.03)
    part("上の壁", "efe0ca", (R, 0, 6.5), (0.3, 22, 0.8))
    part("中のさん", "fbf6ee", (R, 0, 5.05), (0.17, 22, 0.13))
    for i in range(-4, 6):
        y = i * 2.0 - 0.4
        part("柱" if i % 2 else "さん", "f4e8d8" if i % 2 else "fbf6ee", (R, y, 4.0), (0.42, 0.62, 4.3) if i % 2 else (0.18, 0.15, 4.3))
    for i in range(14):
        y = -4 + i * 1.2
        ob = part("木", _daylight(rng.choice(["62b34f", "7cc95a", "4fa352"]), 0.75), (R + 5, y + rng.uniform(-0.4, 0.4), 1.25 + rng.uniform(-0.3, 0.5)), (2.2, 2.0, 2.0), 0.9)
    # 机と生徒
    seats = {"mate2": (-4.62, 0.35), "mate3": (-3.12, 0.35), "mate4": (-1.62, 0.35), "mate5": (3.0, 4.3), "mate6": (4.02, 5.1)}
    for x in (-6.4, -4.4, -2.4, -0.4, 1.3):
        _desk(room, x, 4.1, rng.uniform(-0.04, 0.04))
    heads = {}
    for k, (x, y) in seats.items():
        a = costume(k)
        a.scale = (0.8,) * 3 if y < 2 else (0.95,) * 3
        a.location = (x, y, -0.56 if y < 2 else -0.7)
        a.rotation_euler.z = rad(-6 if x > 0 else 14)
        a["head"].rotation_euler.y = rad(rng.uniform(-5, 5))
        finale_faces.apply(a, k, "laugh" if x > 0 else "soft", x > 0, False)
        before = set(room.children)
        _desk(room, x, y - 0.95, 0)
        if y < 2:
            desk = next(o for o in room.children if o not in before)
            desk.scale = (0.94, 0.94, 0.74)
        heads[k] = a
    lamp((R + 3.5, 1, 6.2), 4200, 3, "fff0cc", (-2, 3, 1))
    lamp((R - 0.7, 2, 3.4), 420, 3, "d6ecff", (-3, 4, 1.2))
    lamp((-2, -7, 6), 1500, 8, "fff4ea", (-1, 3, 2))
    bpy.context.view_layer.update()
    spots = {}
    for k, a in heads.items():
        p = world_to_camera_view(sc, cam, a["head"].matrix_world @ Vector((0, 0, 1.3)))
        spots[k] = (p.x * 1920, (1 - p.y) * 1080)
    (dest / "class3d.json").write_text(json.dumps(spots))
    print(spots)
    save(sc, "class3d")
else:
    from sets import build_classroom

    sc = scene_for(1920, 1080, 13, 3.0)
    lamp((-4, 1.6, 6.5), 948, 3.5, "ffdeaa")
    lamp((0, -8, 5), 1120, 8, "fff5ee")
    build_classroom()
    sc.camera.location.z = 3.0 + 2.2
    sc.camera.rotation_euler.x = rad(82)
    save(sc, "room")
