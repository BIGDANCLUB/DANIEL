"""巨人に破られない壁の作り方。python3 film.py 場面名 出力先 [step [first last]]"""

import json
import os
import random
import sys
from math import hypot, pi, sin
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "howto")]
from atimeline import Timeline
import kit as K
import mh as MH
from mathutils import Vector
from kit import bpy, fr
from landscape import (
    Batch,
    DC,
    DR,
    GATE,
    R,
    R2,
    R3,
    RF,
    WH,
    fence,
    light,
    mat,
    outside,
    pasture,
    road,
    skylight,
    town,
    wall,
)
from props import (
    M,
    PART,
    SOLDIER,
    boulder,
    box,
    cage,
    cannons_on_wall,
    debris,
    face_to,
    grow_z,
    hbar,
    muzzle_flash,
    on_ring,
    outline_arc,
    rails,
    smoke,
    uv_box,
)
from motion import Giant
from bpy_extras.object_utils import world_to_camera_view

TL = Timeline(HERE)
SC = None
Y = GATE[1]


def at(i):
    return SC["lines"][i]["t"]


def camera(start, end, *extra, shake=0):
    """秒、カメラ位置、注視点、焦点距離。隣り合うキーが0.05秒未満ならカット。"""
    keys = [(0, *start), *extra, ((SC["nf"] - 1) / K.FPS, *end)]
    cuts = [b[0] for a, b in zip(keys, keys[1:]) if b[0] - a[0] < 0.05]
    return K.campath(keys, SC["nf"], shake=shake, cuts=cuts)


def build(name):
    global SC
    # preview.py では同一プロセス中に複数の場面を作る。前の bpy オブジェクトは再利用しない。
    K.W.reset()
    for cache in (K._MESH, MH._HY, MH._PROTO, MH._SPH, PART):
        cache.clear()
    SC = TL.scene(name)
    SCENES[name](SC["nf"])
    skylight(name[:3] in ("s06", "s16", "s18", "s26"))


def render(out, step=2, first=None, last=None, checks=False):
    os.makedirs(out, exist_ok=True)
    nf = SC["nf"]
    samples = int(os.getenv("SAMPLES", "2" if checks else "3"))
    sc = bpy.context.scene
    K.W.render_setup(os.path.join(out, "f_####.png"), 1, nf, res=K.RES, samples=samples)
    sc.view_settings.exposure = -0.45
    # 直射に加える拡散光と距離による退色は landscape.skylight が担当。
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    sc.cycles.sample_clamp_direct = 3.2
    sc.cycles.denoising_prefilter = "FAST"
    sc.render.use_persistent_data = True
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 20
    if checks:
        sc.render.resolution_percentage = int(os.getenv("SIZE", "60"))
    marks = [o for o in bpy.data.objects if o.name.startswith("mk_")]
    path = os.path.join(out, "markers.json")
    info = {}
    if not checks and os.path.exists(path):
        with open(path) as file:
            info = json.load(file)
    if checks:
        frames = [1, nf // 2 + 1, nf]
    else:
        frames = list(range(first or 1, (last or nf) + 1, step))
        if (last or nf) == nf and frames[-1] != nf:
            frames.append(nf)
    for i, f in enumerate(frames):
        start = time.monotonic()
        sc.frame_set(f)
        d = {}
        for o in marks:
            v = world_to_camera_view(sc, sc.camera, o.matrix_world.translation)
            d[o.name[3:]] = [round(v.x * K.RES[0], 1), round((1 - v.y) * K.RES[1], 1), round(v.z, 2)]
        info[str(f)] = d
        fn = SC["name"] + "_" + "abc"[i] + ".png" if checks else f"f_{f:04d}.png"
        sc.render.filepath = os.path.abspath(os.path.join(out, fn))
        if checks or not os.path.exists(sc.render.filepath):
            bpy.ops.render.render(write_still=True)
            print("frame", fn, round(time.monotonic() - start, 2), d, flush=True)
    if not checks:
        with open(path + ".tmp", "w") as file:
            json.dump(info, file)
        os.replace(path + ".tmp", path)


ROCK = (0, Y + 8.5, 10.1)


def s01_fence(nf):
    outside(53)
    fence()
    town(RF)
    pasture(0, -RF - 12)
    for i, (x, y, h) in enumerate([(-3, -16, 15), (16, -32, 12), (-24, -40, 13)]):
        g = Giant(h, (x, -RF + y, 0), -11 + i * 10, i + 1)
        if not i:
            g.features()
        g.walk(nf, phase=0.63 * i)
    cut = at(1) - 0.1
    camera(
        ((-4, -RF + 9, 2.1), (-2, -RF - 15, 7.8), 39),
        ((28, -RF - 58, 39), (1, -RF + 11, 4), 34),
        (cut - 0.01, (4, -RF + 6, 3.4), (0, -RF - 9, 8), 30),
        (cut, (-16, -RF - 48, 23), (0, -RF + 12, 5), 35),
        shake=0.072,
    )


def s02_jump(nf):
    outside(118)
    fence()
    town(RF, keep_clear=lambda x, y: abs(x) < 28 and y < -RF + 30)
    pasture(0, -RF - 8)
    # 二歩目で柵を越す。接地位置は柵の両側に振り分ける。
    g = Giant(15, (0, -RF - 9.11, 0), 0)
    g.features()
    g.walk(nf, period=29, phase=0.22, stride=0.326, cross=True)
    smoke((-1.5, -RF + 2.28, 0), fr(1.76), n=5, size=1.05, seed=3, spread=1.6, rise=0.9, life=29)
    camera(
        ((22, -RF + 2.5, 3.5), (0, -RF - 8.9, 7.1), 35),
        ((20, -RF - 3, 3.15), (0, -RF + 5.6, 6.9), 34),
        (1.44, (21, -RF - 1, 4.1), (0, -RF - 1.65, 5.22), 32),
        shake=0.04,
    )


def s03_wall(nf):
    outside()
    town(focus=(0, -R, 155))
    w = wall()
    grow_z(w, 1, fr(1.09))
    pasture(0, -R - 31)
    Giant(15, (-10, -R - 13, 0), -79).walk(nf)
    hbar((10, -R - 7, 0), WH, "bar50", 0, fr(0.14), fr(1.12))
    camera(((-22, -R - 50, 2.2), (-4, -R, 10), 28), ((-27, -R - 61, 2.7), (0, -R, 19.6), 36), shake=0.072)


def s04_thick(nf):
    outside()
    wall()
    town(focus=(0, -R, 254))
    bar = K.empty((0, -R, 52), None, "bar10")
    box((0.17, 10, 0.17), (0, 0, 0), M("bar"), parent=bar, shadow=False)
    for sign in (-1, 1):
        box((0.17, 0.17, 1.55), (0, 5 * sign, 0), M("bar"), parent=bar, shadow=False)
    K.marker("bar10", (0, 0, 1.75), bar)
    K.show(bar, fr(0.21), pop=4)
    camera(((-29, -R - 11, 70), (1, -R, 49), 36), ((-19, -R - 9, 67), (4, -R, 49), 34))


def s05_x3(nf):
    outside()
    wall()
    pasture(0, -R - 34)
    Giant(15, (-2, -R - 8, 0), 0).wait(nf, reach=True)
    hbar((-10, -R - 9, 0), 15, "bar15", 0, fr(0.13), fr(0.45))
    hbar((10, -R - 7, 0), 50, "bar50")
    camera(((19, -R - 71, 3), (0, -R, 21), 38), ((11, -R - 65, 3), (0, -R, 20), 36))


def s06_ring(nf):
    outside()
    wall(detailed=False)
    town()
    camera(((-210, -676, 591), (0, -98, 0), 28), ((-124, -752, 659), (0, -124, 0), 32))


def s07_watch(nf):
    outside()
    wall()
    K.Person((-1, -R - 2, WH), -90, SOLDIER, 1, "watch", 1).walk(1, nf, [(-1, -R - 2, WH), (0.93, -R - 2, WH)])
    for i, x in enumerate([-16, 3, 21]):
        p = (x, -R - 75 - i * 8, 0)
        Giant(13 - i, p, 8 - i * 15, i).walk(nf, phase=i * 0.67)
    camera(
        ((-1.65, -R + 0.52, 55.65), (-1, -R - 4.61, 46), 23),
        ((0.45, -R + 0.15, 55.45), (0.92, -R - 4.61, 46), 23),
    )


def s08_district(nf):
    outside()
    wall()
    district = wall(True)
    grow_z(district, fr(0.1), fr(1.43))
    K.key_loc(district, 1, (0, 0, -0.3))
    K.key_loc(district, fr(0.2), (0, 0, 0))
    road()
    town(focus=(0, -R, 230))
    town(DR, True, fr(at(12)))
    camera(((-48, -474, 295), (0, -323, 0), 31), ((-16, -461, 265), (0, -323, 0), 30))


def approach(nf, count=8):
    for i, (x, y, h) in enumerate(
        [
            (-6, -42, 15),
            (8, -35, 13),
            (-16, -27, 12),
            (0, -22, 11),
            (18, -24, 14),
            (-9, -16, 11),
            (10, -15, 12),
            (-26, -31, 15),
        ][:count]
    ):
        p = (x, Y + y, 0)
        Giant(h, p, face_to(p, GATE), i + 1).walk(nf, period=29 + i % 4, phase=i * 0.653)


def s09_gather(nf):
    outside()
    wall(True)
    road()
    pasture(0, Y - 29, True)
    approach(nf)
    camera(((-10, Y - 66, 4), (-2, Y - 17, 12), 32), ((0, Y - 52, 3), (1, Y - 16, 12), 28), shake=0.054)


def s10_label(nf):
    outside()
    wall()
    wall(True)
    town()
    town(DR, True)
    road()
    approach(nf, 5)
    outline_arc(DC, DR, 180, 360, 1, z=51.45, width=1.27)
    camera(((-26, Y - 139, 254), (0, Y + 49, 3), 28), ((1, Y - 125, 235), (0, Y + 50, 3), 27))


def cling(nf):
    for i, angle in enumerate([247, 254, 261, 267, 273, 281, 287]):
        h = [13, 15, 11, 14, 12, 15, 13][i]
        p = on_ring(DC, DR + 5.15 + h * 0.185, angle)
        Giant(h, p, face_to(p, DC), i).wait(nf, i, True)


def s11_cling(nf):
    outside(144)
    wall(True)
    road()
    pasture(0, Y - 16, True)
    cling(nf)
    camera(((-49, Y - 17, 2.1), (-19, Y - 4, 11), 29), ((-34, Y - 20, 3.1), (-9, Y - 4, 11), 28))


def s12_rail(nf):
    outside()
    wall()
    wall(True)
    town(DR, True)
    road()
    rails(fr(0.23))
    t = at(19)
    cannons_on_wall(fr(t + 0.04), f_tilt=fr(t + 0.43))
    for i, ang in enumerate((250, 257, 270)):
        K.Person(on_ring(DC, DR - 2, ang, WH), ang - 90, SOLDIER, 1, "guard", i).stand(1)
    camera(
        (on_ring(DC, DR - 1, 242, 53.6), on_ring(DC, DR + 1, 249, 50), 28),
        (on_ring(DC, DR + 21, 252, 55), on_ring(DC, DR + 5, 262, 48), 34),
        (t - 0.06, on_ring(DC, DR, 246, 53), on_ring(DC, DR + 1, 253, 50), 29),
        (t - 0.05, on_ring(DC, DR + 15, 244, 57), on_ring(DC, DR + 3, 257, 49), 34),
    )


def s13_fire(nf):
    outside()
    wall(True)
    road()
    rails()
    cns = cannons_on_wall()
    cling(nf)
    muzzle_flash(cns[5], fr(0.25))
    smoke(
        on_ring(DC, DR + 6.4, 267, 46),
        fr(0.25),
        n=7,
        size=2,
        seed=5,
        col=(0.94, 0.92, 0.85),
        spread=2,
        rise=-2,
        life=32,
    )
    camera(
        (on_ring(DC, DR + 13, 264, 61), on_ring(DC, DR + 3, 269, 39), 28),
        (on_ring(DC, DR + 12, 266, 60), on_ring(DC, DR + 4, 269, 39), 26),
        shake=0.06,
    )


def s14_peek(nf):
    outside(115)
    wall(True)
    road()
    cut = at(22) - 0.075
    g = Giant(60, (-6.5, Y - 35, 0), 0, 9, True)
    g.features()
    g.walk(nf, period=34, stride=0.123, phase=0.14)
    hbar((5, Y - 34, 0), 60, "bar60", 90, fr(at(22)), fr(at(22) + 0.34))
    hbar((12, Y - 6, 0), 50, "bar50", 90, fr(at(22) + 0.1), fr(at(22) + 0.43))
    camera(
        ((-12, Y + 16, 51), (-6, Y - 32, 52), 62),
        ((96, Y - 54, 5), (0, Y - 14, 25), 41),
        (cut - 0.01, (-4, Y + 12, 51.5), (-6, Y - 26, 54), 70),
        (cut, (101, Y - 54, 4), (0, Y - 14, 24), 42),
    )


def s15_kick(nf):
    outside(27)
    wall(True)
    road()
    fk = fr(0.25)
    K.show(bpy.data.objects["gate"], 1, fk)
    g = Giant(60, (-6.45, Y - 18, 0), 0, 9, True)
    for f in range(1, nf + 1):
        u = K.smooth((f - 1) / 15)
        g.legs(
            f,
            0.017,
            (-0.048, 0, 0),
            (-0.034 + 0.416 * u, 0.048 + 0.116 * u, 4 + 9 * u),
            spine=3 - 12 * u,
            shL=23,
            shR=-31,
            elL=26,
            elR=17,
        )
    debris((0, Y + 2, 10), fk, n=17, seed=5, v=(0, 21, 5), spread=12, size=(0.49, 1.42))
    debris((0, Y + 2, 11), fk, n=18, seed=6, v=(0, 15, 4), spread=10, m=mat("trim"), size=(0.32, 1.05))
    smoke((0, Y + 6, 3), fk, n=9, size=4.5, seed=7, spread=8, rise=6)
    camera(
        ((5, Y + 35, 3.3), (0, Y, 9.1), 35),
        ((7, Y + 42, 4), (0, Y, 8.8), 39),
        (0.31, (5, Y + 36, 3.52), (0, Y, 10.7), 35),
        shake=0.16,
    )


def capital():
    outside()
    wall(detailed=False)
    wall(True, closed=False)
    town()
    town(DR, True)
    road()
    return [wall(radius=r, detailed=False) for r in (R2, R3)]


def s16_triple(nf):
    rose, sina = capital()
    grow_z(rose, fr(0.05), fr(0.69))
    grow_z(sina, fr(0.42), fr(1.11))
    camera(((-108, -612, 783), (0, -103, 0), 30), ((-28, -483, 904), (0, -87, 0), 32))


def s17_inside(nf):
    outside()
    wall(radius=R2)
    wall()
    town(focus=(0, -R2, 107), keep_clear=lambda x, y: abs(x) < 26 and y < -R2 + 10)
    for i, x in enumerate([-18, -8, 1, 9, 18]):
        p = (x, -R2 - 7.61 + 0.004 * x * x, 0)
        Giant(15 - (i % 3) * 1.54, p, face_to(p, (0, 0)), i).wait(nf, i, True)
    camera(((-12, -R2 - 52, 10), (1, -R2, 11.1), 35), ((-5, -R2 - 39, 4), (1, -R2, 9), 34))


def s18_names(nf):
    capital()
    for r, delay, name in zip((R, R2, R3), (0.35, 0.85, 1.3), ("maria", "rose", "sina")):
        outline_arc((0, 0), r, 0, 360, fr(at(27) + delay), z=51.8, width=2.86, name=name)
        K.marker(name, (0, r - 19, 52))
    camera(((0, -346, 1020), (0, -161, 0), 34), ((0, -311, 987), (0, -151, 0), 33))


def rubble():
    rnd = random.Random(92)
    b = Batch()
    for sign in (-1, 1):
        for k in range(36):
            s = rnd.uniform(0.18, 0.76)
            b.box(
                (sign * rnd.uniform(5, 8.4), Y + rnd.uniform(4, 13), s * 0.23),
                (s * 1.84, s, 0.6 * s),
                rnd.choice(["wood", "timber", "trim"]),
                (0.16, 0.14, rnd.random() * pi),
            )
    b.build("rubble")


def s19_rush(nf):
    outside(34)
    wall(True, closed=False)
    town(DR, True)
    road()
    rubble()
    for i, (x, y, h) in enumerate(
        [(-2.54, 5, 14.7), (3, 1, 13), (-2.65, -6, 11), (2.7, -12, 14), (-1.6, -20, 12)]
    ):
        g = Giant(h, (x, Y + y, 0), 4 if x < 0 else -3, i + 1)
        g.features()
        g.walk(nf, period=26 + i, phase=0.37 + i * 0.52, stride=0.268)
    camera(((4, Y + 32, 2.5), (0, Y + 3, 7.4), 36), ((1, Y + 37, 3.1), (-1, Y + 11, 7.4), 37), shake=0.046)


def s20_rock(nf):
    outside(30)
    wall(True, closed=False)
    town(DR, True, keep_clear=lambda x, y: -31 < x < 34 and y < Y + 63)
    road()
    rubble()
    rk = boulder(ROCK, 13.1)
    end = fr(at(31) + 0.26)
    # 門の横から押し込む。岩の移動量と回転量を足の歩幅に合わせる。
    dx, dy = 0.96, 0.28
    dist = 15 * 0.27 * (end - 1) / 27
    for f in range(1, end + 1):
        d = dist * (end - f) / (end - 1)
        K.key_loc(rk, f, (d * dx, ROCK[1] + d * dy, ROCK[2] + 0.24 * sin(d * 0.4)))
        K.key_rot(rk, f, (-d * dy / 11, d * dx / 11, 0))
    pos = ((dist + 17) * dx, ROCK[1] + (dist + 17) * dy, 0)
    g = Giant(15, pos, face_to(pos, ROCK), 3)
    g.walk(
        end,
        period=27,
        stride=0.27,
        phase=0.53,
        arms=dict(shL=(105, 8), shR=(105, 8), elL=14, elR=14, spine=-24, neck=14),
    )
    smoke((0, Y + 8, 1), end, n=9, size=3.6, seed=9, spread=10, rise=4)
    camera(((-19, Y + 50, 11), (6, Y + 10, 8.3), 26), ((1, Y + 51, 6), (5.5, Y + 8, 8.3), 23), shake=0.055)


def exterior(az=216):
    outside(az)
    wall(True, closed=False)
    road()
    boulder(ROCK, 13.1)
    pasture(0, Y - 21, True)


def s21_trap(nf):
    exterior()
    for i, (x, y) in enumerate([(-11, -22), (5, -26), (-2, -14), (13, -10), (-15, -9), (16, -36), (-6, -38)]):
        p = (x, Y + y, 0)
        Giant(11 + i % 4, p, face_to(p, GATE) + (-17 if i % 2 else 19), i).walk(
            nf, phase=i * 0.47, stride=0.164
        )
    camera(((-22, Y - 52, 24), (0, Y - 10, 9), 34), ((-11, Y - 48, 18), (0, Y - 9, 9), 32))


def bait(nf, start=1):
    sp = K.Person((0.5, Y - 10, 0.6), 180, dict(SOLDIER, top=(0.62, 0.131, 0.04)), 1, "bait", 5)
    sp.stand(1)
    sp.wave(start, nf, "R")
    K.show(sp.root, start)


def enclosure(grow=None):
    exterior(153)
    return cage((0, Y - 21, 0), f_grow=grow)


def s22_cage(nf):
    cg = enclosure((fr(0.1), fr(1.15)))
    K.key_loc(cg, 1, (0, Y - 21, -0.21))
    K.key_loc(cg, fr(0.19), (0, Y - 21, 0))
    t = at(35) - 0.03
    bait(nf, fr(t - 0.04))
    fill_light((0.45, Y - 14, 2.9), (0.5, Y - 10, 1.8), 230, 3.2)
    camera(
        ((-32, Y - 87, 13), (0, Y - 19, 20), 28),
        ((0.52, Y - 16, 1.87), (0.5, Y - 10, 1.43), 48),
        (t - 0.01, (-14, Y - 82, 9), (0, Y - 22, 19), 28),
        (t, (0.69, Y - 18, 2.1), (0.5, Y - 10, 1.43), 47),
    )


def s23_lure(nf):
    enclosure()
    bait(nf)
    g = Giant(14, (0, Y - 30.46, 0), 0, 7)
    g.features()
    fill_light((4, Y - 14, 14), (0, Y - 28, 12), 1480, 8)
    g.walk(nf, phase=0.63)
    camera(((1.4, Y - 13.43, 1.93), (0, Y - 30, 6.52), 27), ((0.75, Y - 13.78, 2.12), (0, Y - 25, 6.85), 23))


def lower(nf, static=False):
    root = enclosure()
    bait(nf)
    hm = PART[(root.name, "hammer")]
    g = Giant(14, (0, Y - 23.8, 0), 0, 7)
    for f in range(1, nf + 1):
        u = 1 if static else min(1, max(0, (f - fr(0.22)) / 17))
        v = 1 if static else K.smooth((f - fr(0.60)) / 13)
        K.key_loc(hm, f, (0, -3, 34 - 13 * u * u))
        g.legs(
            f,
            0.021 + 0.154 * v,
            (-0.068, 0, 0),
            (0.069, 0, 0),
            spine=-7 - 23 * v,
            neck=4 - 12 * v,
            shL=(21 + 23 * v, 15),
            shR=(18 + 29 * v, 15),
            elL=16,
            elR=19,
        )
    if not static:
        smoke((0, Y - 24, 2), fr(0.75), n=7, size=3.4, seed=21, spread=6, rise=3, life=26)


def s24_hammer(nf):
    lower(nf)
    camera(
        ((-12, Y - 61, 24), (0, Y - 23, 23), 27),
        ((-7, Y - 53, 11), (0, Y - 23, 19.1), 24),
        (0.69, (-9, Y - 56, 19), (0, Y - 23, 21), 27),
        shake=0.062,
    )


def s25_label(nf):
    lower(nf, True)
    camera(((26, Y - 83, 16), (0, Y - 24, 24.5), 29), ((17, Y - 76, 12), (0, Y - 24, 24.5), 29))


def s26_final(nf):
    capital()
    rails()
    cannons_on_wall()
    boulder(ROCK, 13.1)
    cage((0, Y - 21, 0))
    camera(((-180, -695, 544), (0, -112, 18), 27), ((63, -554, 817), (0, -72, 15), 31))


def fill_light(pos, target, energy, width):
    bpy.ops.object.light_add(type="AREA", location=pos)
    light = bpy.context.object
    light.data.energy = energy
    light.data.size = width
    K.W.aim(light, target)


def s27_face(nf):
    # ここだけ局所座標で作る。カメラは +y、壁の外面は y=0。
    light(52)
    g = Giant(60, (0, -6, 0), 0, 1)
    g.features()
    for f in range(1, nf + 1, 2):
        u = K.smooth((f - fr(at(43))) / 29)
        g.pose(f, neck=(5 - 6 * u, -7 + 10 * u), shL=(-31, -7), shR=(-31, -7), elL=5, elR=5)
    fill_light((-4, 7, 59), (0, -3, 55), 1240, 7)
    box((41, 1, 38), (0, -9, 54), mat("iron"), "recess")
    rng = random.Random(154)
    # 一枚板を割るかわりに、目地で離れた石が中央から順番に崩れる。
    # ループの先頭 (43行目) で両目が見えるよう、目の高さから先に動かす。
    beat = fr(at(43))
    for j in range(-17, 16):
        z = 55.6 + 1.09 * j
        x = -14 + rng.uniform(-2, 0)
        while x < 14:
            w = rng.uniform(1.38, 2.62)
            cx = x + w * 0.5
            x += w
            dist = hypot(cx / 4.4, (z - 55.6) / 5.15)
            moving = dist < rng.uniform(0.91, 1.13)
            thick = 1.06 if moving else 2.24
            pos = (cx, -thick / 2 + rng.uniform(-0.064, 0.064), z)
            o = K.obj(K.box_mesh(w - 0.024, thick, 1.063, 0.045), mat("stone"), loc=pos, name="ashlar")
            uv_box(o)
            if not moving:
                continue
            release = beat - 12 + round(10 * dist) + rng.randrange(4)
            K.key_loc(o, fr(at(42) + 0.46))
            K.key_loc(o, release, (cx, pos[1] + 0.19, z))
            vx = (1 if cx > 0 else -1) * rng.uniform(3.8, 8.9)
            vy = rng.uniform(2.6, 5.1)
            spin = Vector((rng.uniform(2, 5), rng.uniform(-4, 4), rng.uniform(-1, 1)))
            for f in range(release, nf + 2, 2):
                t = (f - release) / 30
                K.key_loc(o, f, (cx + vx * t, pos[1] + 0.19 + vy * t, z - 2 * t - 13 * t * t))
                K.key_rot(o, f, spin * t)
    smoke((0, 0.5, 51), beat - 7, n=4, size=1.15, seed=32, spread=3, rise=-2, life=19)
    camera(
        ((1.41, 26, 56), (0, 0, 54.91), 37),
        ((-0.49, 14.8, 54.6), (0, -2, 53.9), 40),
        (at(43), (0.3, 19, 55.6), (0, 0, 54.6), 39),
        shake=0.025,
    )


SCENES = {k: v for k, v in globals().items() if k.startswith("s") and k[1:3].isdigit()}

if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    if os.getenv("DRY"):
        print("built", name, len(bpy.data.objects), "objects")
    else:
        render(out, *map(int, args))
        print("rendered", name, flush=True)
