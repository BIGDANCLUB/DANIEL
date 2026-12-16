"""第9話。python3 film.py 場面名 出力フォルダ step [first last]"""

import itertools
import os
import shutil
import sys
import time
from math import cos, pi, radians, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE),
    str(HERE.parent),
    str(HERE.parents[1] / "howto"),
    str(HERE.parent / "beppan"),
    str(HERE.parent / "choneku"),
]
import bench
import kit as K
import stage
from atimeline import Timeline
from bench import box, cyl, wire
from kit import bpy, empty
from mathutils import Vector

import highlights
import skateboard as B
from skateboard import AXLE, DROP, HEIGHT, SIDES, TRACK, R, group

TL = Timeline(str(HERE))
RIDE_START = 56.6
BOOST = 1.06  # 道路に切り替わってからの秒数
SC = None
updates = []


def animate(fn):
    updates.append(fn)
    return fn


def ease(t, a, d):
    return K.smooth((t - a) / d)


def at(i):
    return SC["lines"][i]["t"]


def make_camera(lens=68):
    cam = bpy.data.objects.new("macro", bpy.data.cameras.new(f"{lens}mm"))
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.data.lens = lens
    cam.data.clip_start = 0.035
    return cam


def camera(*keys):
    cam = make_camera()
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
        cam.data.dof.aperture_fstop = (1.15 if h > 10 else 2.2) / h


def render_setup(out, checks):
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
    return sc


def render(out, step=2, first=None, last=None, checks=False, portrait=None, times=()):
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    nf = SC["nf"]
    if checks:
        frames = [nf] if portrait else [1, nf // 2 + 1, nf]
        names = {f: [portrait or SC["name"] + "_" + "abc"[i]] for i, f in enumerate(frames)}
        for sec in times:
            f = round(sec * TL.FPS) - SC["f0"] + 1
            names.setdefault(f, []).append(SC["name"] + f"_{sec:.1f}")
        frames = sorted(names)
    else:
        frames = list(range(first or 1, (last or nf) + 1, step))
        if (last or nf) == nf and frames[-1] != nf:
            frames.append(nf)
    sc = None
    for f in frames:
        fn = names[f][0] + ".png" if checks else f"f_{f:04d}.png"
        dest = out / fn
        if not checks and dest.is_file():
            continue
        t = (f - 1) / TL.FPS
        # 同じ場面番号・連番のまま、カット位置で背景と照明ごと切り替える。
        if SC["name"] == "s13_done" and not portrait:
            riding = SC["f0"] + f - 1 >= round(RIDE_START * TL.FPS)
            if riding != SC["riding"]:
                build("s13_done", riding=riding)
                sc = None
        if sc is None:
            sc = render_setup(out, checks)
        start = time.monotonic()
        sc.frame_set(f)
        for update in updates:
            update(t)
        sc.render.filepath = str(dest) + ".part.png"
        bpy.ops.render.render(write_still=True)
        stage.finish(sc.render.filepath, f)
        if SC.get("fx"):
            SC["fx"](sc.render.filepath, sc, t)
        os.replace(sc.render.filepath, dest)
        if checks:
            for alias in names[f][1:]:
                shutil.copyfile(dest, out / (alias + ".png"))
        print("frame", fn, round(time.monotonic() - start, 3), flush=True)


# 通しの行番号（0始まり）に対応する、部品をはめる音。
def has(i):
    return TL.frames()[TL.lines[i]["scene"]][0] <= SC["f0"]


def fit(i, t, duration=0.79, delay=0):
    return ease(t, at(i) + 0.9 - duration + delay, duration)


def folded(t):
    return ease(t, at(34) + 0.18, 0.79)


def scale(obj, v):
    obj.scale = (max(0.00001, v),) * 3


def attach(parent, i, xyz, offset, hide=False, delay=0):
    obj = empty(xyz, parent, TL.lines[i]["scene"])
    if TL.lines[i]["scene"] == SC["name"]:
        lamp = bench.light((0, 0, 0), (0, 0, 0), 0.39, 0, (0.25, 0.91, 1), "POINT")
        lamp.parent = parent
        lamp.location = Vector(xyz) + Vector(offset).normalized() * 0.67
    else:
        lamp = None

    @animate
    def seat(t):
        u = fit(i, t, delay=delay)
        v = folded(t) if hide else 0
        obj.location = Vector((xyz[0], xyz[1], xyz[2] * (1 - v))) + Vector(offset) * (1 - u)
        scale(obj, K.smooth(u * 3) * (1 - v))
        if lamp:
            lamp.data.energy = (8 if i in (0, 6, 9, 21, 24) else 27) * max(
                0, 1 - abs(t - at(i) - 0.94 - delay) * 3.8
            ) ** 2

    return obj


def distance(t):
    name = SC["name"]
    if SC["riding"]:
        # 一蹴りの間に等加速し、両足が揃ってからターボを入れる。
        age = max(0, t - (RIDE_START - SC["t0"]))
        push = min(age, 0.52)
        return 16 * (0.5 * push**2 / 0.52 + age - push) + 69 * max(0, age - BOOST) ** 2
    if name == "s02_kick":
        return 5.7 * ease(t, at(2) + 0.08, 1.03)
    if name == "s06_turbo":
        return 11 * t + 10 * max(0, t - at(18) - 0.9) ** 2
    if name == "s07_brake":
        stop = at(21) + 1.4
        return 44 * (min(t, stop) - max(0, min(t, stop) - stop + 0.52) ** 2 / 1.04)
    if name == "s08_susp":
        return 13 * t
    if name == "s10_light":
        return 9 * t
    return 0


def mound(x):
    return 0.124 * (1 + cos(tau * (x - 13 * (at(23) + 0.40) - AXLE) / (13 * 0.22)))


def chassis(root):
    # root は車体の平均位置。デッキと左右の車軸を別々に動かす。
    rough = SC["name"] == "s08_susp"
    steer = SC["name"] == "s03b_truck"
    body = empty(parent=root)
    B.deck(body, not has(3))
    build_parts(body)

    def tilt(t):
        return 0.24 * sin(5.36 * (t - at(6) - 0.75)) * fit(6, t) if steer else 0

    def bump(x, t):
        return mound(distance(t) + x * AXLE) if rough else 0

    def airborne(t):
        return 0.204 * (1 + cos(tau * (t - at(23) - 0.474) / 0.22)) * (1 - fit(24, t)) if rough else 0

    def rise(t):
        if not rough:
            return 0
        # 装着前は板に衝撃が伝わり、装着後は独立して車軸が上下する
        level = (bump(-1, t) + bump(1, t)) * 0.5
        return airborne(t) + level * (1 - fit(24, t)) + 0.136 * fit(24, t)

    @animate
    def bounce(t):
        body.location.z = rise(t)
        body.rotation_euler.x = tilt(t)
        body.rotation_euler.y = (bump(-1, t) - bump(1, t)) * (1 - fit(24, t)) / (2 * AXLE)

    for x in SIDES:
        axle = group(root, (x * AXLE, 0, -DROP))
        if has(6):
            hanger = attach(axle, 6, (0, 0, 0), (0, 0, -2.27), delay=0.074 * (x - 1))
            B.truck(hanger)
            if rough:

                @animate
                def slide(t, hanger=hanger, x=x):
                    hanger.scale.z = 1 + (0.136 - bump(x, t)) * fit(24, t) / DROP

        # 取り付け初期のシンプルな軸受け
        if not has(6) or steer:
            post = group(axle)
            box(post, (0, 0, 0.446), (0.37, 0.62, 1), "graphite", 0.056)

            @animate
            def remove(t, post=post):
                scale(post, fit(0, t, delay=-0.23) * (1 - fit(6, t)))

        @animate
        def steer_axle(t, axle=axle, x=x):
            axle.rotation_euler.z = -x * tilt(t) * 1.61
            axle.location.z = -DROP + bump(x, t) + airborne(t)

        for y in SIDES:
            base = group(axle, (0, y * TRACK, 0), (-y * pi / 2, 0, 0))
            pair = attach(base, 0, (0, 0, 0), (0, 0, 1.93), delay=(x - 1) * 0.086 + (y - 1) * 0.047)
            cyl(pair, (0, 0, -TRACK), 0.078, TRACK + 0.234, "tin")
            cyl(pair, (0, 0, 0.227), 0.081, 0.046, "graphite", n=6)
            cyl(pair, (0, 0, 0.272), 0.046, 0.009, "nickel", n=6)
            tyre = group(pair)
            section = SC["name"] == "s03c_bearing" and (x, y) == (-1, -1)
            B.wheel(tyre, section)
            race = None
            if has(9):
                race = B.bearing(attach(pair, 9, (0, 0, 0), (0, 0, 0.74)))
            disc = clamp = None
            if x < 0 and has(21) and not has(35):
                disc, clamp = B.brake(attach(pair, 21, (0, 0, 0.284), (0, 0, 1.7), True))

            @animate
            def spin(t, tyre=tyre, race=race, y=y, section=section, disc=disc, clamp=clamp):
                a = y * distance(t) / R
                if section:
                    a = -0.3 - 5.6 * max(0, t - at(9) - 0.9) ** 1.32
                tyre.rotation_euler.z = a
                if race:
                    race.rotation_euler.z = 0.44 * a
                if disc:
                    disc.rotation_euler.z = a
                    clamp.location.x = 0.306 + 0.12 * (1 - ease(t, at(21) + 0.96, 0.37))

            if has(24) and not has(35):
                foot = attach(axle, 24, (-x * 0.44, y * 1.12, 0.289), (0, y * 1.63, 0.32), True)
                shock = group(foot)
                B.spring(shock)
                box(foot, (x * 0.12, 0, -0.053), (0.55, 0.252, 0.116), "tin", 0.035)

                @animate
                def compress(t, shock=shock, x=x):
                    shock.scale.z = DROP - 0.289 + rise(t) - bump(x, t) - airborne(t)


def charge(t):
    return 1 - ease(t, at(14) + 0.09, 1.13) + ease(t, at(15) + 0.95, 1.44)


def build_parts(body):
    if has(3) and not has(35):
        B.motor(attach(body, 3, (-2.97, 0, -0.592), (-0.64, 0.46, -2.78), True))
    if has(12) and not has(35):
        leds = B.battery(attach(body, 12, (0, 0, 0), (0, 1.73, -3.34), True))

        @animate
        def power(t):
            for i, o in enumerate(leds):
                o.hide_render = i >= round(charge(t) * 8)

    if has(15):
        panel = attach(body, 15, (0, 0, B.BAND_TOP), (0, 0.62, 2.76))
        B.solar(panel)

        @animate
        def flush(t):
            panel.location.z -= B.SOLAR_INSET * folded(t)

    if has(18) and not has(35):
        jet = attach(body, 18, (-5.011, 0, -0.414), (-3.54, 0, 0.7), True)
        glow = B.turbine(jet)
        if SC["name"] == "s06_turbo":
            SC["fx"] = highlights.exhaust(jet, at(18) + 0.9)
        lamp = bench.light((-0.817, 0, 0), (0, 0, 0), 0.31, 0, (1, 0.145, 0.011), "POINT")
        lamp.parent = jet

        @animate
        def ignite(t, lamp=lamp):
            u = ease(t, at(18) + 0.89, 0.29) * (1 - ease(t, at(21) + 0.44, 0.43))
            scale(glow, u)
            lamp.data.energy = u * (23 + 5 * sin(35 * t))

    if has(27) and not has(35):
        slot = attach(body, 27, (-3.79, 0, 0.257), (0.2, -0.31, 2.42), True)
        pad = B.pedal(slot)

        @animate
        def press(t):
            slot.location.z -= folded(t) * 0.092
            pad.location.z = 0.109 - 0.039 * ease(t, at(27) + 1.02, 0.14) + 0.032 * ease(t, at(27) + 1.24, 0.12)

    if has(29) and not has(35):
        panel_leds = B.meter(attach(body, 29, (3.77, 0, 0.248), (-0.42, 0.35, 2.2), True))

        @animate
        def indicate(t):
            for j, led in enumerate(panel_leds):
                led.hide_render = j >= round(5 * ease(t, at(29) + 0.85, 0.37))

    if has(31) and not has(35):
        lamp = attach(body, 31, (5.822, 0, 0.394), (1.89, 0, 0.64), True, delay=-0.1)
        beam = B.headlight(lamp)
        if SC["name"] == "s10_light":
            SC["fx"] = highlights.headlight(lamp, at(31) + 0.8)
        spot = bench.light((0.247, 0, -0.083), (4.7, 0, -2.25), 0.096, 0, (0.81, 0.921, 1), "SPOT")
        spot.data.spot_size = radians(49)
        spot.data.spot_blend = 0.64
        spot.parent = lamp

        @animate
        def illuminate(t):
            u = ease(t, at(31) + 0.74, 0.097) * (1 - ease(t, at(32) - 0.1, 0.1))
            spot.data.energy = 2800 * u
            scale(beam, u)
            lamp.scale.y *= 1 - 0.28 * folded(t)

    if has(12) and not has(35):
        cables(body)


def cables(body):
    # モーター・噴射口・ブレーキ・スイッチ・ライトの順。
    # 車輪をまたぐ線はトレッドを避け、ライトの線だけを外に回す。
    routes = [
        (12, -2.93, 0.51, -0.52, 0.42, 0.29, "yellow"),
        (18, -5.0, 0.23, -0.48, 0.27, 0.18, "yellow"),
        (21, -3.50, 1.606, -0.731, 0.71, 0.065, "abs"),
        (27, -3.81, 0.5, 0, 1.15, 0.49, "cobalt"),
        (31, 5.56, 0.33, 0.15, 1.47, 0.76, "cream"),
    ]
    for side in SIDES:
        for idx, (line, target, end_y, end_z, loop, sag, color) in enumerate(routes):
            if not has(line):
                continue
            start = 2 if target > 0 else -2
            points = []
            for i in range(41):
                u = i / 40
                q = sin(pi * u)
                x = start + (target - start) * u + 0.23 * sin(tau * u)
                y = 0.63 + (end_y - 0.63) * u + loop * q
                z = -0.24 + (end_z + 0.24) * u - sag * q
                if line == 31:
                    y += 0.34 * sin(tau * u + idx) * q
                if line == 27:
                    # 配線をタイヤの上でデッキに戻す
                    z += 0.28 * ease(u, 0.48, 0.23) * (1 - ease(u, 0.68, 0.32))
                points.append((x, side * y, z))
            cord = wire(body, points, 0.041 if line == 12 else 0.032, color)

            @animate
            def plug(t, cord=cord, line=line):
                u = fit(line, t) * (1 - folded(t))
                cord.data.bevel_factor_end = u
                cord.hide_render = u <= 0
                cord.scale.z = max(0.0001, 1 - folded(t))


def workshop(name, end, root, view):
    bench.desk()
    upside = name in ("s01_board", "s03_motor", "s03b_truck", "s04_battery", "s05_solar", "s12_hide")
    if name == "s05_solar":
        SC["fx"] = highlights.solar(root, at(15), charge)
        sun = bench.light((1, -3, 9), (0, 0, 1), 3, 0, (1, 0.85, 0.58))

        @animate
        def sunshine(t):
            sun.data.energy = 1450 * ease(t, at(15) + 0.83, 0.63)
            sun.location.x = K.lerp((-6,), (6,), ease(t, at(15) + 0.64, 2.83))[0]

    @animate
    def turn(t):
        angle = -pi if upside else 0
        z = 0.754 if upside else HEIGHT
        if view:
            angle = {"top": 0, "side": -pi / 2, "bottom": -pi}[view]
            z = 2.23
        elif name in ("s01_board", "s05_solar", "s12_hide"):
            u = {
                "s01_board": ease(t, at(0) + 1.1, 1.31),
                "s05_solar": ease(t, at(15) - 0.3, 0.69),
                "s12_hide": ease(t, at(34) + 0.97, 0.91),
            }[name]
            angle = -pi * (1 - u)
            z = 0.754 + (HEIGHT - 0.754) * u + 1.56 * sin(pi * u)
        elif name == "s13_done":
            u = ease(t, 0.03, end - 0.34)
            angle = -0.175 + 0.41 * u
            root.rotation_euler.z = -0.48 + 0.92 * u
            z = 2.28 + 0.24 * sin(pi * u)
        root.rotation_euler.x = angle
        root.location.z = z

    wide = (0, 0, 1.31, 23.5, -11, 58)
    if view:
        focus = (0, 0, 2.56 if view == "side" else 2.2, 23.63, 0, 89.96)
        camera((0, *focus), (end, *focus))
    elif name == "s01_board":
        camera(
            (0, 0, 0, 0.78, 23, 12, 65),
            (1.22, *wide),
            (2.18, 0, 0, 2.1, 23, -16, 30),
            (end, 0, 0, 1.13, 22.71, -14, 19),
        )
    elif name == "s03_motor":
        camera(
            (0, *wide),
            (0.8, -2.85, 0, 2.1, 11, -26, 56),
            (at(4) - 0.11, -2.98, 0, 1.37, 6.43, 26, 55),
            (end, -2.99, 0, 1.36, 6.16, 38, 49),
        )
    elif name == "s03b_truck":
        camera(
            (0, *wide),
            (at(6) + 0.6, 3.5, 0, 1.82, 12, 58, 32),
            (at(7) - 0.14, AXLE, 0, 1.58, 8.38, 78, 39),
            (end, AXLE, 0, 1.56, 8.12, 94, 44),
        )
    elif name == "s03c_bearing":
        camera(
            (0, -3.4, -1, 0.8, 8.47, -33, 16),
            (at(9), -AXLE, -1.42, R, 2.88, -13, 6),
            (at(9) + 0.9, -AXLE, -1.42, R, 2.22, -16, 7),
            (at(10) - 0.19, -AXLE, -1.399, R, 2.07, 9, 5),
            (end, -AXLE, -1.399, R, 2.02, 14, 1),
        )
    elif name == "s04_battery":
        camera(
            (0, -3.7, 0, 1.53, 10, -32, 45),
            (at(12), *wide),
            (at(12) + 0.58, 0, 0, 1.97, 17, 19, 63),
            (at(13) - 0.18, 0, 0, 1.34, 10.62, 6, 64),
            (end, 0, 0, 1.34, 10.17, -6, 72),
        )
    elif name == "s05_solar":
        camera(
            (0, 0, 0, 1.38, 6.12, 4, 77),
            (at(15) - 0.34, 0, 0, 1.38, 6.48, 0, 80),
            (at(15) + 0.22, 0, 0, 2, 23, 8, 40),
            (at(15) + 1.2, 0, 0, 1.74, 16, -17, 56),
            (at(16), 0, 0, 1.74, 14.46, 8, 68),
            (end, 0, 0, 1.74, 14.1, 13, 64),
        )
    elif name == "s09_switch":
        camera(
            (0, *wide),
            (at(27), -3.66, 0, 1.76, 9.35, -26, 36),
            (at(27) + 0.68, -3.72, 0, 2.06, 6.16, -8, 53),
            (end, -3.79, 0, 1.77, 4.04, 15, 61),
        )
    elif name == "s09b_meter":
        camera(
            (0, -3.8, 0, 1.78, 6.25, 9, 52),
            (at(29), 3.7, 0, 1.87, 9.22, -18, 53),
            (at(29) + 0.72, 3.72, 0, 1.86, 5.83, -6, 58),
            (end, 3.77, 0, 1.76, 3.26, 7, 68),
        )
    elif name == "s12_hide":
        camera(
            (0, 0, 0, 1.48, 22.81, 9, 47),
            (0.99, 0, 0, 1, 23.18, -6, 54),
            (1.57, 0, 0, 2.09, 23.64, -11, 38),
            (end, 0, 0, 1.42, 23, 4, 34),
        )
    elif name == "s13_done":
        camera((0, 0, 0, 2.12, 23.84, -11, 44), (end, 0, 0, 2.44, 23.33, 14, 49))


def outdoors(name, end, root):
    import street

    ground = street.street(distance(end), mound if name == "s08_susp" else None, name == "s10_light")
    root.location.z = HEIGHT

    @animate
    def travel(t):
        ground.location.x = -distance(t)

    if name == "s02_kick":
        front = street.sneaker()
        front.location = (1.58, 0.29, HEIGHT + B.BAND_TOP)
        front.rotation_euler.z = -1.07
        rear = street.sneaker()

        @animate
        def push(t):
            plant = ease(t, at(2) + 0.51, 0.63)
            lift = sin(pi * plant)
            down = 1 - ease(t, 0, 0.27)
            rear.location = (0.23 - distance(t) + 3.32 * plant, -2.49, 0.74 * down + 1.13 * lift)
            rear.rotation_euler.y = -0.19 * down + 0.31 * lift
            rear.rotation_euler.z = -0.21

        camera(
            (0, 0, -1, 2, 23, 15, 21),
            (at(2) + 0.58, -1, -1.12, 1.39, 20, -5, 14),
            (end, 0, -0.28, 1.58, 24.42, -21, 19),
        )
    elif name == "s06_turbo":
        camera(
            (0, 0, 0, 1.22, 22.8, -18, 20),
            (at(18), -3, 0, 1.12, 15.65, -49, 13),
            (at(18) + 0.73, -5.39, 0, 1.07, 9.62, -68, 16),
            (at(19) - 0.23, -5.41, 0, 1.05, 6.67, -62, 9),
            (end, -5.44, 0, 1.05, 5.31, -75, 12),
        )
    elif name == "s07_brake":
        camera(
            (0, 0, 0, 1.1, 23.62, 19, 17),
            (at(21), -3.59, -1, 1, 10.63, -35, 8),
            (at(21) + 0.9, -AXLE, -1.57, R, 4.72, -21, 9),
            (at(22) - 0.3, -AXLE, -1.53, R, 3.94, -15, 8),
            (end, -AXLE, -1.54, R, 3.88, 11, 6),
        )
    elif name == "s08_susp":
        camera(
            (0, 0, 0, 1.24, 23.72, -10, 11),
            (at(24), 2.91, -0.93, 1.14, 12.68, 11, 9),
            (at(24) + 0.91, 3.41, -1.16, 1.23, 6.35, -19, 5),
            (at(25), 3.36, -1.1, 1.24, 4.95, -13, 3),
            (end, 3.36, -1.13, 1.24, 4.58, -3, 5),
        )
    elif name == "s10_light":
        camera(
            (0, 1.86, 0, 1.24, 21, 48, 21),
            (at(31), 5.1, 0, 1.54, 10.8, 47, 16),
            (at(31) + 0.71, 5.79, 0, 1.77, 8.92, 61, 14),
            (end, 7.54, 0, 1.02, 14.5, 39, 29),
        )
    elif name == "s11_odd":
        street.carrying(root)

        @animate
        def hang(t):
            root.rotation_euler = (-pi / 2 + 0.18 + 0.092 * sin(3 * t), 0.147 * sin(3.04 * t + 0.82), -0.11)
            root.location = (0.27 * sin(3.04 * t), -0.7, 5.52 + 0.15 * cos(6.08 * t))

        camera(
            (0, 0, -0.78, 4.6, 25.72, -14, 16),
            (at(33), 0, -0.75, 4.65, 24.54, 8, 12),
            (end, 0, -0.83, 5.14, 22.96, 14, 9),
        )


def ride(root, end):
    import street

    start = RIDE_START - SC["t0"]
    ground = street.street(distance(end) + 198, both_sides=True)
    root.location.z = HEIGHT
    pose = street.rider(root)

    # 隠したエンジンの出口だけをテールの下に見せる。
    nozzle = group(root, (-5.72, 0, -0.09), (0, -pi / 2, 0))
    cyl(nozzle, (0, 0, -0.42), 0.323, 0.52, "emerald")
    B.washer(nozzle, 0.07, 0.228, 0.301, 0.07, "yellow")
    core = cyl(nozzle, (0, 0, 0.105), 0.228, 0.043, "arc")
    lamp = bench.light((0, 0, 0.34), (0, 0, 0), 0.38, 0, (1, 0.27, 0.025), "POINT")
    lamp.parent = nozzle
    SC["fx"] = highlights.boost(nozzle, start + BOOST)

    cam = make_camera(18)
    cam.data.shift_y = -0.041
    cam.data.dof.use_dof = False

    @animate
    def follow(t):
        age = t - start
        d = distance(t)
        ground.location.x = -d
        pose(age, d)
        fire = ease(age, BOOST, 0.13)
        scale(core, fire)
        lamp.data.energy = fire * (63 + 9 * sin(40 * age))

        # 路上の定点から進行方向にパン。車体を原点に置く分だけカメラも戻す。
        cam.location = (-29 - d, -25, 3.6)
        focus = Vector((1.7, 0, 9.8))
        cam.rotation_euler = (focus - cam.location).to_track_quat("-Z", "Y").to_euler()


def build(name, portrait=None, riding=False):
    global SC
    SC = TL.scene(name)
    SC["portrait"] = portrait
    SC["riding"] = riding
    K.W.reset()
    K._MESH.clear()
    updates.clear()
    end = (SC["nf"] - 1) / TL.FPS
    root = empty(name="skateboard")
    B.finishes()
    if riding:
        ride(root, end)
    elif name in ("s02_kick", "s06_turbo", "s07_brake", "s08_susp", "s10_light", "s11_odd"):
        outdoors(name, end, root)
    else:
        if name == "s13_done" and not portrait:
            end = RIDE_START - SC["t0"]
        workshop(name, end, root, portrait)
    chassis(root)


if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", flush=True)
