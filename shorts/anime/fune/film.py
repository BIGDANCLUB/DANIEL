"""第7話「海賊船の作り方」。python3 film.py 場面名 出力フォルダ step [first last]"""

import itertools
import os
import sys
import time
from math import cos, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "howto"), str(HERE.parent / "beppan")]

import kit as K
import stage
from atimeline import Timeline
from kit import bpy
from mathutils import Vector

import fittings as F
import marine as M
import ship as S
from marine import animate, ease

TL = Timeline(str(HERE))
SC = None


def at(i):
    return SC["lines"][i]["t"]


def view(target, h, angle=0, pitch=6, lens=53):
    a, b = radians(angle), radians(pitch)
    return (
        Vector(target) + h * lens / 36 * Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b))),
        Vector(target),
        lens,
    )


def camera(*keys):
    cam = bpy.data.objects.new("カメラ", bpy.data.cameras.new("レンズ"))
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.clip_end = 4000

    @animate
    def track(t):
        for (t0, left), (t1, right) in itertools.pairwise(keys):
            if t <= t1:
                break
        f = 1.0 if t1 - t0 < 0.05 else max(0, min(1, (t - t0) / (t1 - t0)))
        pos, aim, lens = [a + (b - a) * f for a, b in zip(left, right)]
        cam.data.clip_start = 0.65 if SC["name"] == "s09_nest" and t > at(19) + 1.22 else 0.1
        cam.location = pos
        cam.rotation_euler = (aim - pos).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens


def build(name, portrait=None):
    global SC
    SC = TL.scene(name)
    K.W.reset()
    K._MESH.clear()
    M.updates.clear()
    end = (SC["nf"] - 1) / TL.FPS
    level = int(name[1:3])
    if name == "s11b_lamp":
        level = 11.5
    mode = {11.5: "night", 13: "dusk", 10: "hold"}.get(level, "day") if not portrait else "day"
    M.sky(mode, az={7: 222, 11.5: 232, 13: 126, 3: 222, 4: 213}.get(level, 141))
    root = K.empty()
    if level in (1, 2):
        M.sea(small=True, breaker=level == 2)
        S.skiff(root, lambda t: ease(t, at(0) + 0.7, 0.55) if level == 1 else 1)

        @animate
        def boat(t):
            roll = ease(t, 1.16, 0.86) if level == 2 else 0
            root.location.z = 0.046 * sin(t * 4) + (
                2.18 * ease(t, 0.93, 0.82) - 0.48 * ease(t, 1.81, 0.32) if level == 2 else 0
            )
            root.rotation_euler = (
                0.056 * cos(4 * t) + (0.31 * ease(t, 0.87, 0.53) if level == 2 else 0) - 1.73 * roll,
                0.038 * sin(3 * t) + 0.37 * roll,
                0.094 * sin(1.52 * t),
            )

        if level == 1:
            camera(
                (0, view((0, 0, 0.21), 7.76, 45, 23)),
                (1.48, view((0, 0, 1.18), 7.65, 29, 11)),
                (end, view((0, 0, 1.22), 7.95, 23, 8)),
            )
        else:
            camera((0, view((0, 0, 1.27), 8.7, 26, 8)), (end, view((0, -0.75, 1.57), 9.8, 39, 26)))
    elif level in (3, 4):
        M.sea().location.z = -4.82
        S.dock()
        S.keel(root, at(3) + 0.8 if level == 3 else None)
        if level == 3:
            camera((0, view((0, 0, -1), 24, 67, 26)), (end, view((0, 0, -2.45), 22.3, 73, 23)))
        else:
            S.ribs(root, at(5) - 0.17)
            S.skin(root, (at(7) - 0.09, at(8) - 0.08))
            camera(
                (0, view((0, 0, 0.25), 29, 65, 24)),
                (at(7), view((0, 0, 0.45), 29, 55, 22)),
                (at(8) - 0.18, view((1, 0, 0.32), 31, 42, 12)),
                (at(8) - 0.15, view((2, -3, 0.77), 4.71, 35, 4)),
                (end, view((3, -3, 0.28), 4.24, 47, 6)),
            )
    elif level == 15:
        M.sea(speed=-2)
        F.fleet(at(38))

        def lookout(lens, tilt):
            return Vector((0, -11, 6.5)), Vector((0, 40, tilt)), lens

        camera(
            (0, lookout(58, 5.42)),
            (at(38), lookout(66, 6.96)),
            (at(38) + 1.94, lookout(83, 8.05)),
            (end, lookout(70, 9.3)),
        )
    elif level == 10:
        F.hold(root, at(22))
        camera((0, view((1, 0, 1.13), 4.89, -81, 4, 36)), (end, view((0.8, 0, 1.08), 5.61, -92, 8, 32)))
    else:
        M.sea(
            mode,
            speed=3 if level > 6 else 0.26,
            wake=level in (7, 11, 12, 13),
            splash=at(17) + 0.74 if level == 8 else None,
        )
        S.keel(root)
        S.skin(root)
        S.deck(root)
        S.rig(root, level, at)

        @animate
        def rock(t):
            root.location.z = 0.086 * sin(t * 2.55)
            root.rotation_euler = (0.026 * sin(1.8 * t), 0.016 * cos(2.06 * t), 0)

        if level == 5:
            F.oars(root, at(10))
        if level >= 7:
            F.rudder(root, at(15) if level == 7 else None)
        if level >= 8:
            F.anchor(root, at(17) if level == 8 else None)
        if level >= 9:
            F.nest(root, at(19) if level == 9 else None)
        if level >= 11:
            F.ports(root, at(25) if level == 11 else None)
            if level == 11:
                SC["smoke"] = root
        if level >= 11.5:
            F.lamp(root, at(28) if level == 11.5 else None)
        if level >= 12:
            F.dolphin(root, at(30) if level == 12 else None)
        if level == 14:
            F.flag(root, at)
        if portrait:
            camera((0, portrait), (end, portrait))
        elif level == 5:
            camera(
                (0, view((1, -1, 2), 22, 54, 18)),
                (at(10), view((1, 0, 2), 27, 61, 16)),
                (at(10) + 0.75, view((1, 0, 9.65), 36, 56, 7)),
                (end, view((1, 0, 9), 36, 59, 5)),
            )
        elif level == 6:
            camera(
                (0, view((0.8, 0, 11), 22, 60, 8)),
                (at(12), view((0.4, 0, 12), 22, 54, 11)),
                (end, view((1, 0, 11), 30, 45, 13)),
            )
        elif level == 7:
            camera(
                (0, view((-9, 0, 2.65), 16, -48, 12)),
                (at(15), view((-10.7, 0, 1.6), 10.7, -38, 6)),
                (at(15) + 1, view((-11.1, 0, 1.22), 8.32, -31, 5)),
                (end, view((-9.52, 2.54, 1.82), 15.6, -48, 12)),
            )
        elif level == 8:
            camera(
                (0, view((6.26, -2.25, 3.17), 10.46, 42, 25)),
                (at(17), view((6.79, -3, 2.91), 7.01, 19, 10)),
                (end, view((7, -3.49, 0.74), 7.5, 19, 13)),
            )
        elif level == 9:
            camera(
                (0, view((-1.4, 0, 8.9), 23, -69, -7)),
                (at(19), view((-1.4, 0, 17.6), 9.3, -78, 2)),
                (at(19) + 1.22, view((-1.4, 0, 17.59), 6.9, -98, 12)),
                (at(19) + 1.25, (Vector((-1.68, 0.18, 18.92)), Vector((-3.75, 9, 17.4)), 25)),
                (end, (Vector((-1.68, 0.18, 18.95)), Vector((-4.1, 9, 17.73)), 28)),
            )
        elif level == 11:
            F.fleet(position=(0, -217, 0))
            camera(
                (0, (Vector((1, -6, 4)), Vector((1, -72, 7)), 73)),
                (at(25) - 0.42, (Vector((1, -8, 4)), Vector((1, -83, 8)), 95)),
                (at(25) - 0.39, view((0, -3.2, 1.87), 15.4, 58, 5)),
                (end, view((0.42, -3.1, 1.76), 12.83, 62, 3)),
            )
        elif level == 11.5:
            F.fleet(position=(22, 63, 0))
            camera(
                (0, view((-9.7, 0, 4.47), 18, -35, 5)),
                (at(28), view((-10.7, 0, 4.21), 12.7, -47, 4)),
                (end, view((-11.53, 0, 4.65), 5.89, -63, 2)),
            )
        elif level == 12:
            camera(
                (0, view((9.25, 0, 3.1), 18.45, 44, 5)),
                (at(30), view((11.38, 0, 2.67), 12.46, 32, 3)),
                (end, view((11.69, 0, 2.73), 7.74, 34, 4)),
            )
        elif level == 13:
            camera((0, view((2.04, 0, 9.7), 45.4, 43, 5)), (end, view((2.22, 0, 9.55), 39.65, 51, 3)))
        elif level == 14:
            camera(
                (0, view((-2.1, 0, 19.52), 14.21, -13, -8)),
                (at(35), view((-3.27, 0, 23.26), 13.14, -9, -5)),
                (end, view((-3.46, 0, 23.46), 12.92, -6, -4)),
            )
    M.fill(mode)


def render(out, step=2, first=None, last=None, checks=False, portrait=None):
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    nf = SC["nf"]
    sc = bpy.context.scene
    K.W.render_setup(str(out / "f_####.png"), 1, nf, res=K.RES, samples=int(os.getenv("SAMPLES", "3")))
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.cycles.max_bounces = 0
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.sample_clamp_direct = 8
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
        for update in M.updates:
            update((f - 1) / TL.FPS)
        sc.render.filepath = str(dest) + ".part.png"
        bpy.ops.render.render(write_still=True)
        if "smoke" in SC:
            F.smoke(sc.render.filepath, sc, SC["smoke"], (f - 1) / TL.FPS - at(25) - 1)
        stage.finish(sc.render.filepath, f)
        os.replace(sc.render.filepath, dest)
        print("frame", fn, round(time.monotonic() - start, 3), flush=True)


if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", flush=True)
