"""第8話。python3 film.py 場面名 出力フォルダ step [first last]"""

import itertools
import os
import sys
import time
from math import cos, pi, radians, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "howto"), str(HERE.parent / "beppan")]
import kit as K
import stage
from atimeline import Timeline
from kit import bpy, empty
from mathutils import Vector

import bench
import parts

TL = Timeline(str(HERE))
SC = None
updates = []


def animate(fn):
    updates.append(fn)
    return fn


def ease(t, a, d):
    return K.smooth((t - a) / d)


def at(i):
    return SC["lines"][i]["t"]


def camera(*keys):
    cam = bpy.data.objects.new("macro", bpy.data.cameras.new("68mm"))
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.lens = 68
    cam.data.clip_start = 0.035
    # 名札と字幕の間（画面高の約47%）を主役の中心にする。
    if not SC.get("portrait"):
        cam.data.shift_y = -0.027 if SC["name"] != "s11_odd" else -0.018
    cam.data.dof.use_dof = True

    @animate
    def track(t):
        for (t0, *left), (t1, *right) in itertools.pairwise(keys):
            if t <= t1:
                break
        x, y, z, h, a, b = K.lerp(left, right, ease(t, t0, t1 - t0))
        a, b = radians(a), radians(b)
        v = Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
        dist = h * cam.data.lens / 36
        cam.location = Vector((x, y, z)) + dist * v
        cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = dist
        cam.data.dof.aperture_fstop = 1.25 / h


def render(out, step=2, first=None, last=None, checks=False, portrait=None):
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    nf = SC["nf"]
    sc = bpy.context.scene
    K.W.render_setup(
        str(out / "f_####.png"), 1, nf, res=K.RES, samples=int(os.getenv("SAMPLES", "3")), fps=TL.FPS
    )
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.cycles.max_bounces = 0
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.sample_clamp_direct = 9
    sc.render.use_persistent_data = True
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 12
    sc.view_settings.exposure = 0
    if checks:
        sc.render.resolution_percentage = int(os.getenv("SIZE", "100"))
        frames = [nf] if portrait else [1, nf // 2 + 1, nf]
    else:
        frames = list(range(first or 1, (last or nf) + 1, step))
        if (last or nf) == nf and frames[-1] != nf:
            frames.append(nf)
    for i, f in enumerate(frames):
        fn = (portrait or SC["name"] + "_" + "abc"[i]) + ".png" if checks else f"f_{f:04d}.png"
        dest = out / fn
        if not checks and dest.is_file():
            continue
        start = time.monotonic()
        sc.frame_set(f)
        t = (f - 1) / TL.FPS
        for update in updates:
            update(t)
        sc.render.filepath = str(dest) + ".part.png"
        bpy.ops.render.render(write_still=True)
        stage.finish(sc.render.filepath, f)
        if SC.get("fx"):
            SC["fx"](sc.render.filepath, sc, t)
        os.replace(sc.render.filepath, dest)
        print("frame", fn, round(time.monotonic() - start, 3), flush=True)


def build(name, portrait=None):
    global SC
    SC = TL.scene(name)
    SC["portrait"] = portrait
    K.W.reset()
    K._MESH.clear()
    updates.clear()
    end = (SC["nf"] - 1) / TL.FPS
    if name in ("s11_odd", "s12_tie", "s13_done"):
        finale(name, end, portrait)
    else:
        workshop(name, end)


def finale(name, end, portrait):
    import tailor

    odd = name == "s11_odd"
    pack = name == "s12_tie" or portrait == "inside"
    if odd:
        bench.studio()
        tailor.shirt()
    else:
        bench.desk()
    pivot = empty()
    case = empty((0, 0, 0.61), pivot)
    board = empty()
    parts.board(board)
    for key, (xy, _, _) in parts.layout.items():
        if key != "mic":
            z = 0.314 if not odd and key in ("switch", "dial") else 0.17
            parts.make(key, empty((*xy, z), board))
    if odd:
        camera((0, 0, -1.92, 1, 24, 2, 84), (at(29), 0, -1.96, 1, 23, -2, 85), (end, 0, -1.61, 1, 18, 5, 78))
        for s in (-1, 1):
            bench.ring(board, (s * 3.54, 1.24, 0.169), 0.236, 0.045, "brass")
            cord = bench.wire(None, [(0, 0, 0)] * 25, 0.083, "abs")

            @animate
            def hang(t, s=s, cord=cord):
                a = 0.147 * sin(t * 3.4 + 0.22) * (0.92 - 0.42 * t / end)
                board.location = (a * 3.2, -1.67 + 0.11 * cos(6.8 * t), 0.72)
                board.rotation_euler = (0.045, 0.039 * cos(3 * t), a)
                start = Vector((s * 3.54, 1.405, 0.18))
                goal = Vector((s * 2.83, 7.52, 0.28))
                tip = board.location + board.rotation_euler.to_matrix() @ start
                for i, pt in enumerate(cord.data.splines[0].points):
                    u = i / 24
                    xyz = tip.lerp(goal, u) + Vector((-0.95 * s * sin(pi * u), 0, 0.32 * sin(pi * u)))
                    pt.co = (*xyz, 1)

        return
    cover = tailor.tie(case)
    board.parent = case

    @animate
    def roll(t):
        incoming = ease(t, at(30) + 0.06, 0.86) if pack else 1
        board.location = (0, 5.2 * (1 - incoming), -0.37 + 2.34 * (1 - incoming))
        closed = ease(t, at(30) + 0.84, 0.32) if pack else 1
        if portrait == "inside":
            closed = 0
        cover.scale = (1, 1, max(0.0001, closed))
        cover.location.z = -0.75 * (1 - closed)
        if portrait:
            a = pi if portrait == "front" else 0
        elif pack:
            a = pi * ease(t, at(30) + 1.06, 0.91)
        else:
            a = pi + pi * ease(t, 0.06, 1.65) + pi * ease(t, 2.05, 1.96)
        pivot.rotation_euler = (a, 0, 0.087 * cos(t * 1.2))
        pivot.location.z = 1.56 + 1.43 * sin(a) ** 2

    if portrait:
        camera((0, 0, 0, 1.85, 21.7, 4, 69), (end, 0, 0, 1.85, 21.7, 4, 69))
    elif pack:
        camera((0, 0, 2.1, 2.3, 24, 9, 65), (1.04, 0, 0, 2, 22, -6, 69), (end, 0, 0, 1.92, 22.2, 2, 71))
    else:
        camera((0, 0, 0, 1.91, 22.7, -9, 69), (1.91, 0, 0, 2.17, 21.7, 9, 71), (end, 0, 0, 2, 22, 0, 76))


# カメラのキーは (秒, 注視点 x,y,z, 縦の写る範囲, 方位角, 仰角)。
def shots(name, end):
    wide = (0, 0, 0.56, 23.4, -9, 61)
    speaker = (3.76, 0.59, 1.09, 10.8, 16, 54)
    arranged = (0, 0, 0.47, 16.4, 5, 66)
    if name == "s01_mic":
        camera((0, -4, 0, 1, 7.9, 18, 41), (at(0) + 1.07, *wide), (end, 3.48, 0.55, 1.1, 14.2, 12, 47))
    elif name == "s02_same":
        camera((0, -0.21, 0.2, 0.8, 22.6, -14, 63), (end, -0.21, 0.2, 0.8, 22, 6, 53))
    elif name == "s03_chip":
        camera(
            (0, *wide),
            (at(3) + 0.93, 0.13, 0.34, 0.64, 18.6, 1, 47),
            (at(4) - 0.54, 0.05, 0.35, 0.55, 22.95, 1, 55),
            (at(4) + 0.13, 0, 0.4, 0.58, 7.7, 14, 59),
            (end, 0, 0.4, 0.59, 7.53, 17, 52),
        )
    elif name == "s04_dial":
        camera(
            (0, *wide),
            (at(6) - 0.22, 0.42, -1.29, 0.74, 19.1, -21, 62),
            (at(6) + 1.37, 0.35, -1.65, 1, 17.9, -18, 61),
            (at(7) + 0.42, -2.17, -2.33, 1.16, 9.65, -8, 67),
            (end, -2.17, -2.33, 1.17, 9.33, 6, 62),
        )
    elif name == "s04b_memory":
        camera(
            (0, *speaker),
            (at(9), 1.56, -0.95, 0.51, 16.7, 5, 68),
            (at(9) + 0.89, 0.71, -2, 0.5, 10.7, -8, 60),
            (at(10), 0.5, -2.34, 0.43, 6.9, -14, 55),
            (end, 0.5, -2.34, 0.46, 6.1, -22, 48),
        )
    elif name == "s05_amp":
        camera(
            (0, *speaker),
            (at(12), 3.6, 0.27, 0.65, 13, -6, 56),
            (at(12) + 0.88, 3.19, -0.82, 0.85, 15, -17, 62),
            (at(13) - 0.26, 3.26, -0.57, 0.77, 17.2, -18, 60),
            (at(13) + 0.09, 2.89, -2.27, 0.67, 7.7, 13, 54),
            (end, 2.89, -2.27, 0.66, 7.31, 19, 49),
        )
    elif name == "s06_battery":
        camera(
            (0, 0, 3, 1, 20.6, 15, 56),
            (at(15), 0, 3.1, 1.2, 19.4, 3, 56),
            (at(16) - 0.4, 0.28, 3.05, 0.57, 9.9, -15, 62),
            (end, 0.28, 3.05, 0.55, 9.7, -2, 54),
        )
    elif name == "s06b_howl":
        camera(
            (0, *wide),
            (at(18), 0, 0.24, 0.6, 22.7, 7, 70),
            (at(18) + 0.8, -1.32, 1.68, 0.54, 18.6, 10, 64),
            (at(19) - 0.13, -2.51, 2.75, 0.56, 7.59, 13, 56),
            (end, -2.51, 2.75, 0.525, 6.91, -8, 49),
        )
    elif name == "s07_noise":
        camera((0, -3.8, 0.25, 0.96, 14, 18, 54), (end, -4, 0.02, 0.94, 8.3, -7, 57))
    elif name == "s08_direct":
        camera(
            (0, -4, 0, 0.77, 10, -12, 57),
            (at(21) + 1.2, -4, 0.17, 0.65, 12.9, 6, 52),
            (end, -4, 0.21, 0.61, 11.7, 21, 43),
        )
    elif name == "s09_board":
        camera(
            (0, 0, 0.23, 0.47, 25, 13, 66),
            (at(24), 0, 0.14, 0.68, 24, -5, 78),
            (at(25) - 0.22, *arranged),
            (end, 0, 0, 0.47, 15.7, 1, 56),
        )
    elif name == "s10_switch":
        camera(
            (0, *arranged),
            (at(27), 0.9, -0.32, 0.44, 12.2, -14, 44),
            (at(27) + 0.77, 1.49, -0.48, 0.61, 5.76, -6, 64),
            (end, 1.49, -0.48, 0.64, 4.16, 12, 56),
        )


def patch_cords(name, keys):
    # 試作中のジャンパ線。一本ごとに異なる弧を描き、基板に集める時は引き抜く。
    links = [
        ("mic", "speaker"),
        ("mic", "chip"),
        ("chip", "speaker"),
        ("dial", "chip"),
        ("memory", "chip"),
        ("amp", "speaker"),
        ("cell", "chip"),
        ("filter", "mic"),
    ]
    for n, (a, b) in enumerate(links):
        if any(part not in keys and part != "mic" for part in (a, b)):
            continue
        if n == 0 and "chip" in keys and name != "s03_chip":
            continue
        for j, m in enumerate(("cord", "abs")):
            x, y = parts.layout[a][1]
            X, Y = parts.layout[b][1]

            def pt(u, n=n, j=j, x=x, y=y, X=X, Y=Y):
                z = 0.071 + 0.103 * (2 * u - 1) ** 12
                dx = 0.43 * sin(pi * u) * (1 if n % 2 else -1)
                dy = (0.48 if n % 2 else -0.56) * sin(tau * u) + 0.49 * sin(pi * u)
                return (x + (X - x) * u + dx + 0.19 * j, y + (Y - y) * u + dy + j * 0.222, z)

            cable = bench.wire(None, [pt(i / 40) for i in range(41)], 0.059, m)

            @animate
            def extend(t, cable=cable, n=n):
                u = 1
                if n == 0:
                    if name == "s01_mic":
                        u = ease(t, at(0) + 0.16, 0.84)
                    if name == "s03_chip":
                        u = 1 - ease(t, at(3) + 0.04, 0.39)
                elif n in (1, 2) and name == "s03_chip":
                    u = ease(t, at(3) + 0.43, 0.47)
                elif n >= 3 and keys[links[n][0]] is not None:
                    u = ease(t, keys[links[n][0]] - 0.47, 0.47)
                if name == "s09_board":
                    u = 1 - ease(t, at(24) - 0.19, 0.45)
                cable.data.bevel_factor_end = u
                cable.hide_render = u <= 0


def workshop(name, end):
    import signals

    bench.desk()
    shots(name, end)
    level = int(name[1:3])
    # 追加する場面と通し行。効果音の時刻に着地。
    events = {
        "chip": ("s03_chip", 3),
        "dial": ("s04_dial", 6),
        "memory": ("s04b_memory", 9),
        "amp": ("s05_amp", 12),
        "cell": ("s06_battery", 15),
        "filter": ("s06b_howl", 18),
        "direct": ("s08_direct", 21),
        "board": ("s09_board", 24),
        "switch": ("s10_switch", 27),
    }
    keys = {"mic": None, "speaker": None}
    for key, (scene, i) in events.items():
        if TL.scene(scene)["f0"] <= SC["f0"]:
            keys[key] = at(i) + 0.9 if scene == name else None
    if level > 8:
        del keys["mic"]
    if level < 10:
        patch_cords(name, keys)
    if name == "s06_battery":
        source = empty()
        parts.power(source)

        @animate
        def replace(t):
            u = ease(t, at(15) - 0.04, 0.65)
            source.location = (-12 * u, 5.93 + 4 * u, 1.6 * sin(pi * u))
            source.scale = (max(0.001, 1 - u),) * 3

    if 3 <= level <= 9:
        proto = empty((-0.04, 0.4, 0.006))
        parts.pcb(proto, 2.64, 2.29, "petrol", 0.126)
        for i in range(6):
            for s in (-1, 1):
                bench.box(proto, (s * 1.035, (i - 2.5) * 0.277, 0.13), (0.42, 0.146, 0.016), "gold", 0.007)

        @animate
        def breakout(t):
            amount = ease(t, at(3) + 0.07, 0.39) if level == 3 else 1
            if level == 9:
                amount = 1 - ease(t, at(24) - 0.17, 0.35)
            proto.scale = (max(0.0001, amount),) * 3

    objects = {}
    for key, drop in keys.items():
        obj = objects[key] = empty(name=key)
        handle = parts.board(obj) if key == "board" else parts.make(key, obj)

        @animate
        def move(t, key=key, obj=obj, handle=handle, drop=drop):
            if key == "board":
                u = ease(t, drop - 0.92, 0.62) if drop else 1
                obj.location = (0, 0, 0.006)
                obj.scale = (max(u, 0.0001),) * 3
                return
            xy, loose, size = parts.layout[key]
            group = ease(t, at(24) + 0.02, 0.88) if level == 9 else float(level > 9)
            x, y = K.lerp(loose, xy, group)
            z = (
                (0.14 if key == "chip" else 0.007) * (1 - group)
                + 0.176 * group
                + (1.35 + {"filter": 2.25, "memory": 0.68, "cell": 1.15, "amp": 0.65}.get(key, 0))
                * sin(pi * group)
            )
            scale = size * (1 - group) + group
            if drop:
                u = ease(t, drop - 0.74, 0.74)
                z += (1 - u) * (2 if key == "switch" else 4.1)
                y += (1 - u) * 1.24
                obj.rotation_euler.z = (1 - u) * 0.45
                scale *= ease(t, drop - 0.74, 0.32)
            if key == "mic" and level == 8:
                u = ease(t, at(21) + 0.01, 0.44)
                x -= 3.8 * u
                scale *= 1 - u
            obj.location = (x, y, z)
            obj.scale = (max(scale, 0.0001),) * 3
            if key == "dial" and drop:
                handle.rotation_euler.z = 1.24 - 0.424 * sum(
                    ease(t, drop + 0.067 + 0.09 * j, 0.063) for j in range(5)
                )
            if key == "switch":
                handle.location.x = 0.232 - 0.464 * ease(t, drop + 0.217, 0.085)

        if drop:
            height = {"dial": 1.63, "chip": 0.8, "memory": 0.62, "amp": 1.1, "switch": 0.97}.get(key, 1)
            lamp = bench.light((0, 0, 0), (0, 0, 0), 0.72, 0, (0.25, 0.91, 1), "POINT")

            @animate
            def flash(t, obj=obj, lamp=lamp, drop=drop, height=height):
                lamp.location = obj.location + Vector((0.12, -0.18, height + 0.43))
                lamp.data.energy = 32 * max(0, 1 - abs(t - drop - 0.078) * 2.5) ** 2

    SC["fx"] = signals.sound(name, objects, keys, at)


if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", flush=True)
