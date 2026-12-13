"""第5話。python3 film.py 場面名 出力先 [step [first last]]"""

import itertools
import os
import sys
import time
from math import cos, radians, sin

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "howto")]
sys.path.append(os.path.join(HERE, "..", "beppan"))
import kit as K
from atimeline import Timeline
from kit import bpy, fr
from mathutils import Vector

import scenery as L
import optics
import joinery as J
import stage as S
from joinery import Chest, move, turn, size, wood
from stage import ball, box, light

TL = Timeline(HERE)
SC = None


def at(i):
    return SC["lines"][i]["t"]


def view(target, height, angle=0, pitch=4, lens=55):
    a, b = map(radians, (angle, pitch))
    return (
        tuple(Vector(target) + height * lens / 36 * Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))),
        target,
        lens,
    )


def camera(start, end, *keys, stop=5.6):
    path = [(0, *start), *keys, ((SC["nf"] - 1) / 30, *end)]
    cuts = [b[0] for a, b in itertools.pairwise(path) if b[0] - a[0] < 0.05]
    cam = K.campath(path, SC["nf"], cuts=cuts)
    if stop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = stop
        for t, pos, target, lens in path:
            cam.data.dof.focus_distance = (Vector(pos) - Vector(target)).length
            cam.data.dof.keyframe_insert("focus_distance", frame=fr(t))
    return cam


def reset(info):
    global SC
    K.W.reset()
    K._MESH.clear()
    SC = info


def build(name):
    reset(TL.scene(name))
    SCENES[name](SC["nf"])


def render(out, step=2, first=None, last=None, checks=False):
    os.makedirs(out, exist_ok=True)
    nf = SC["nf"]
    sc = bpy.context.scene
    samples = 3
    K.W.render_setup(
        os.path.join(out, "f_####.png"), 1, nf, res=K.RES, samples=int(os.getenv("SAMPLES", samples))
    )
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.render.compositor_device = "CPU"
    sc.cycles.max_bounces = 0
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.sample_clamp_direct = 7
    sc.render.use_persistent_data = True
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 20
    sc.view_settings.exposure = 0
    if checks:
        sc.render.resolution_percentage = int(os.getenv("SIZE", "100"))
        frames = [1, nf // 2 + 1, nf] if nf > 1 else [1]
    else:
        frames = list(range(first or 1, (last or nf) + 1, step))
        if (last or nf) == nf and frames[-1] != nf:
            frames.append(nf)
    for i, f in enumerate(frames):
        fn = SC["name"] + "_" + "abc"[i] + ".png" if checks else f"f_{f:04d}.png"
        dest = os.path.abspath(os.path.join(out, fn))
        if not checks and os.path.isfile(dest):
            continue
        start = time.monotonic()
        sc.frame_set(f)
        sc.render.filepath = dest + ".part.png"
        bpy.ops.render.render(write_still=True)
        optics.finish(sc.render.filepath, f, SC.get("beams", []), SC.get("rain"))
        os.replace(sc.render.filepath, dest)
        print("frame", fn, round(time.monotonic() - start, 2), flush=True)


def cut(t, a, b):
    return ((t - 0.034, *a), (t, *b))


def portrait(angle):
    reset(dict(name="box_" + str(angle), nf=1))
    Chest(16)
    L.atelier()
    v = view((0, 0.093 if angle == 90 else 0.014, 0.32), 1.42 if angle == 90 else 1.18, angle, 10, 66)
    camera(v, v, stop=12)


def beam(p, a, b, width, intensity):
    SC.setdefault("beams", []).append((p, a, b, width, intensity))


def s01_box(nf):
    t = at(1)
    c = Chest(1, tie=at(0) + 0.79)
    move(c.root, (0, (0, 0, 0.155)), (at(0) + 0.58, (0, 0, 0)), (0.85, (0, 0, 0.012)), (0.96, (0, 0, 0)))
    L.atelier()
    camera(
        view((0, 0.07, 0.37), 1.22, 138, 21),
        view((0, 0.072, 0.29), 1.12, 214, 8),
        (1.12, *view((0, 0.16, 0.32), 0.9, 154, 15)),
        (t, *view((0, 0.161, 0.292), 0.87, 184, 10)),
        stop=8,
    )


def slits(seal):
    c = Chest(1, cutaway=True, rig=False)
    p = c.root
    L.backlight(p, 0.44)
    who = L.shade(p)
    L.flicker(
        who,
        [(0, 0.265), (0.56, 0.18), (1.39, -0.55)]
        if seal
        else [(at(3) + 0.31, -0.55), (at(3) + 0.77, 0.039), (at(3) + 1.12, -0.025), (at(3) + 1.93, 0.265)],
    )
    sun = K.glow("day", S.rgb("ffda89"), 6.5)
    for i in range(4):
        x = (i - 1.5) * 0.065
        box(p, (x, 0.146, 0.29), (0.012, 0.001, 0.527), sun)
        t = at(4) + 0.3 + 0.3 * i

        def strength(s, t=t):
            return 1 - K.smooth((s - t + 0.07) / 0.1) if seal else K.smooth((s - at(3) - 0.075) / 0.46)

        beam(p, (x, 0.121, 0.455), (x - 0.09, -0.098, 0.063), 0.013, strength)
        if seal:
            plank = box(p, (x, 0.111, 0.29), (0.0648, 0.018, 0.534), wood("pine", "z", i), 0.0016)
            move(plank, (t - 0.42, (x, 0.109, 0.86)), (t, (x, 0.111, 0.29)))
    if not seal:
        t = at(3)
        size(who, (t + 0.41, 1), (t + 0.9, 0.92), (t + 1.26, 0.97), (t + 1.73, 0.72), (t + 1.96, 0.6))
        move(who, (t, (0, 0, 0.024)), (t + 1.17, (-0.024, 0.008, 0.024)))
        # 光の当たる側から、金色の小さな火の粉を立ち上らせる。
        import random

        rng = random.Random(170)
        for i in range(60):
            x, z = rng.uniform(-0.065, 0.044), rng.uniform(0.031, 0.114)
            dot = ball(p, (0, 0, 0), (0.0016,) * 3, K.glow("spark", S.rgb("ffb552"), 6), n=8)
            a = t + rng.uniform(0.44, 1.85)
            move(dot, (a, (x, -0.068, z)), (a + 0.56, (x - 0.083, -0.05, z + 0.104)))
            size(dot, (a, 0), (a + 0.13, 1.3), (a + 0.56, 0))
    else:
        size(who, (0, 0.6), (1.34, 0.67), (at(5) + 0.51, 1))
    # すき間の外だけ明るくし、内壁は暗く残す。
    S.fill(0.103)
    return c


def s02_sun(nf):
    slits(False)
    camera(view((0, 0, 0.24), 0.723, 1, 4), view((-0.023, 0, 0.163), 0.43, 6, 7), stop=12)


def s03_seal(nf):
    slits(True)
    camera(
        view((0, 0.035, 0.238), 0.648, 1, 3),
        view((0, 0.016, 0.233), 0.736, -3, 6),
        (at(5), *view((0, 0.035, 0.266), 0.66, 0, 3)),
        stop=14,
    )


def s04_heavy(nf):
    c = Chest(4)
    c.root.scale = (2.55,) * 3
    t = at(7)
    # 大箱を持つための桟。指が掛かる下面を残す。
    for side in (-1, 1):
        box(None, (side * 0.501, -0.267, 0.137), (0.056, 0.198, 0.048), wood("pine", "y"), 0.006)
    L.hands(None, t)
    L.atelier(False)
    camera(
        view((0, 0, 0.751), 2.83, 17, 5),
        view((0.522, -0.354, 0.073), 0.637, 21, 17),
        (t - 0.42, *view((0, -0.31, 0.258), 2.22, 5, 11)),
        (t, *view((0, -0.32, 0.243), 2.19, 2, 12)),
        *cut(t + 0.09, view((0, -0.32, 0.221), 2.19, 2, 12), view((0.507, -0.327, 0.078), 0.719, 25, 14)),
        stop=8,
    )


def s05_small(nf):
    c = Chest(5, cutaway=True)
    p = c.root
    who = L.shade(p)
    L.backlight(p)
    t = at(8) + 0.36
    size(who, (t, 1), (t + 0.47, 0.316), (t + 0.59, 0.405))
    # 先に中身を縮め、断面を閉じながら箱を同じ比率まで縮める。
    size(p, (t + 0.72, 2.55), (t + 1.38, 0.94), (t + 1.51, 1))
    size(who, (t + 0.72, 0.405), (t + 1.38, 1), (t + 1.51, 0.94))
    cover = K.empty(parent=p)
    for i in range(5):
        box(cover, ((i - 2) * 0.065, -0.134, 0.29), (0.0649, 0.022, 0.534), wood("pine", "z", i), 0.002)
    move(cover, (t + 0.67, (0, 0, 0.62)), (t + 0.94, (0, 0, 0)))
    K.show(cover, fr(t + 0.67))
    L.atelier(False)
    camera(
        view((0, 0, 0.626), 1.79, 0, 4),
        view((0, 0.022, 0.313), 1.19, 26, 15),
        (t + 0.6, *view((0, 0, 0.568), 2.62, 6, 5)),
        (t + 1.22, *view((0, 0, 0.48), 2.53, 15, 12)),
        stop=10,
    )


def weigh(cedar):
    pivot, tray = L.balance()
    c = Chest(7 if cedar else 6)
    c.root.parent = tray
    heavy = 1.96
    table = K.empty((0, 0, -0.357))
    before = set(bpy.data.objects)
    L.atelier()
    for o in set(bpy.data.objects) - before:
        if not o.parent and o.type != "LIGHT":
            o.parent = table
    if cedar:
        t = at(10)
        # 古い板が抜けたところから新しい杉の木目が現れる。
        for i in range(5):
            x = (i - 2) * 0.065
            old = box(c.root, (x, -0.15, 0.29), (0.06496, 0.013, 0.534), wood("pine", "z", i), 0.002)
            a = t + 0.12 + i * 0.186
            move(old, (a, (x, -0.15, 0.29)), (a + 0.18, (x, -0.203, 0.43)), (a + 0.45, (x, -0.23, 1.42)))
            K.show(old, 1, fr(a + 0.46))
        path = [(0, heavy), (0.43, heavy), (1.41, -1.64), (1.58, -0.99), (1.72, -1.33), (1.87, -1.23)]
        move(tray, (0, (0, 0, -0.032)), (1.49, (0, 0, 0)))
        camera(
            view((0, 0, 0.09), 1.31, -12, 7),
            view((0, 0, 0.455), 1.36, -18, 5),
            (1.53, *view((0, -0.12, 0.015), 1.115, 0, 5)),
            (at(11) - 0.1, *view((0, 0, 0.455), 1.36, -12, 6)),
            stop=11,
        )
    else:
        t = at(9) + 0.67
        move(tray, (t, (0, 0, 0)), (t + 0.12, (0, 0, -0.037)), (t + 0.28, (0, 0, -0.032)))
        move(c.root, (0, (0, 0, 0.128)), (t, (0, 0, 0)))
        path = [(t, -2.27), (t + 0.34, 2.35), (t + 0.51, 1.64), (t + 0.71, 2.12), (t + 0.87, heavy)]
        camera(
            view((0, 0, 0.122), 1.34, 19, 9),
            view((0, -0.188, -0.146), 0.616, 0, 3),
            (t, *view((0, -0.066, 0.031), 1.096, 7, 7)),
            stop=11,
        )
    turn(pivot, *[(s, (0, a, 0)) for s, a in path])


def s06_wood(nf):
    weigh(False)


def s07_sugi(nf):
    weigh(True)


def s08_crack(nf):
    c = Chest(8)
    t = at(12) + 0.54
    L.split(c.root, t)
    L.atelier()
    camera(
        view((0, -0.121, 0.349), 0.727, 16, 10),
        view((-0.012, -0.145, 0.375), 0.426, -8, 3),
        (t, *view((0, -0.145, 0.396), 0.52, 4, 6)),
        stop=9,
    )


def s09_urushi(nf):
    b = L.brush()
    c = Chest(9, brush=b)
    t = at(13) + 0.27
    L.split(c.root, t, True)
    move(
        b,
        (0, (0, -0.11, 0.79)),
        (t, (0, 0, 0.585)),
        (t + 1.42, (0, 0, 0.014)),
        (t + 1.54, (0, -0.42, -0.04)),
        (t + 1.71, (0, -1.12, -0.092)),
    )
    L.atelier()
    # 窓に映る細長いハイライト
    key = light((0.57, -1, 0.93), (0, 0, 0.36), 16, "ffefd5", 0.19)
    key.data.shape = "RECTANGLE"
    key.data.size_y = 1.35
    camera(
        view((0, -0.14, 0.49), 0.735, 28, 11),
        view((0, -0.078, 0.475), 1.22, -24, 7),
        (t + 0.76, *view((0, -0.148, 0.293), 0.637, 18, 9)),
        (t + 1.22, *view((0, -0.132, 0.187), 0.771, 8, 12)),
        (at(14) - 0.11, *view((0, -0.068, 0.475), 1.22, -13, 7)),
        stop=10,
    )


def s10_door(nf):
    t = at(16)
    c = Chest(10, attach=t - 0.05)
    L.shade(c.root)
    h = c.hinge
    # まず隙間のない面を軽く叩く。引手と蝶番が付き、左の軸で開く。
    front = K.empty(parent=c.root)
    for i in range(5):
        box(front, ((i - 2) * 0.065, -0.134, 0.29), (0.06498, 0.023, 0.533), wood("lacquer", "z", i), 0.002)
    K.show(front, 1, fr(t))
    K.show(h, fr(t))
    move(
        front,
        (0.52, (0, 0, 0)),
        (0.58, (0, -0.006, 0)),
        (0.67, (0, 0, 0)),
        (0.81, (0, 0, 0)),
        (0.89, (0, -0.009, 0)),
        (1, (0, 0, 0)),
    )
    turn(
        h,
        (t + 0.46, (0, 0, 0)),
        (t + 1.13, (0, 0, -1.39)),
        (t + 1.42, (0, 0, -1.39)),
        (t + 2.05, (0, 0, 0)),
    )
    L.atelier()
    camera(
        view((0, -0.08, 0.3), 1.089, 31, 12),
        view((0, -0.111, 0.286), 1.02, 18, 9),
        (t, *view((0.014, -0.14, 0.31), 0.818, 4, 6)),
        (t + 1.13, *view((-0.054, -0.155, 0.29), 1.285, 19, 14)),
        stop=10,
    )


def s11_latch(nf):
    c = Chest(11)
    L.shade(c.root)
    t = at(18)
    turn(
        c.hinge,
        (at(17) + 0.23, (0, 0, 0)),
        (1.48, (0, 0, -0.7)),
        (t - 0.26, (0, 0, -0.69)),
        (t + 0.24, (0, 0, 0)),
    )
    for part in c.latch_parts:
        K.show(part, fr(t + 0.25), pop=4)
    turn(
        c.bolt,
        (t + 0.49, (0, 0, -1.56)),
        (t + 0.8, (0, 0, 0)),
        (t + 0.88, (0, 0, -0.09)),
        (t + 0.96, (0, 0, 0)),
    )

    def brightness(s):
        return K.smooth((s - 0.5) / 0.67) * K.smooth((t + 0.22 - s) / 0.32)

    beam(c.root, (0.142, -0.154, 0.49), (-0.08, 0.021, 0.11), 0.035, brightness)
    light((0.55, -0.73, 0.8), (0.06, 0.096, 0.24), 33, "ffe293", 0.12, "SPOT", 25)
    L.atelier()
    camera(
        view((0.016, -0.097, 0.32), 1.024, 23, 9),
        view((0.116, -0.173, 0.377), 0.382, 11, 7),
        (t - 0.3, *view((0.04, -0.158, 0.316), 1.035, 33, 8)),
        (t + 0.53, *view((0.105, -0.168, 0.368), 0.538, 16, 6)),
        stop=12,
    )


def inside(mesh):
    t = at(22) if mesh else at(20)
    c = Chest(13 if mesh else 12, cutaway=True, holes=None if mesh else t + 0.38, rig=False)
    p = c.root
    who = L.shade(p)
    size(who, *[(i * 0.29, (0.86, 0.86, 0.84 + 0.044 * (i % 2))) for i in range(16)])
    move(who, (0, (-0.044, 0, 0.024)))
    L.backlight(p, 0.56)
    box(p, (0.205, 0, J.H), (0.002, 0.23, 0.081), K.glow("sunlight", S.rgb("ffe295"), 7))
    if mesh:
        move(
            c.mesh,
            (t + 0.15, (0.163, 0, 0.584)),
            (t + 0.79, (0.164, 0, J.H)),
            (t + 0.86, (0.164, 0, J.H + 0.006)),
            (t + 0.94, (0.164, 0, J.H)),
        )
        K.show(c.mesh, fr(t + 0.15))
    for i, y in enumerate(J.VENTS):

        def strength(s, i=i):
            if mesh:
                return 1 - K.smooth((s - t - 0.605) / 0.16)
            return K.smooth((s - t - 0.38 - i * 0.21) / 0.14)

        beam(p, (0.168, y, J.H), (-0.145, y - 0.012, 0.138), 0.012, strength)
    # 側板の手前までカメラを入れ、穴の並びを斜めから映す。
    light((-0.09, -0.084, 0.427), (0.166, 0, 0.397), 0.55, "9eb9ed", 0.122).data.specular_factor = 0
    S.fill(0.125)
    if mesh:
        camera(
            view((0.09, 0, 0.342), 0.563, -19, 6, 39),
            view((0.124, 0, 0.379), 0.464, -27, 5, 39),
            (t + 0.31, *view((0.109, 0, 0.38), 0.501, -22, 9, 38)),
            stop=18,
        )
    else:
        camera(
            view((0, 0, 0.21), 0.593, 0, 4, 48),
            view((0.09, 0, 0.342), 0.563, -19, 6, 39),
            (t, *view((0, 0, 0.238), 0.516, 0, 3, 46)),
            (t + 0.48, *view((0.111, 0, 0.365), 0.5, -19, 4, 38)),
            stop=18,
        )


def s12_air(nf):
    inside(False)


def s13_mesh(nf):
    inside(True)


def s14_cushion(nf):
    t = at(24)
    c = Chest(14, cutaway=True, rig=False)
    p = c.root
    L.backlight(p, 0.42)
    who = L.shade(p)
    size(who, (0, 0.79))
    beat = at(23) + 0.90
    for idx, (a, x, z, rot) in enumerate(
        [
            (0, 0, 0.024, 0),
            (0.34, -0.046, 0.073, -0.09),
            (0.51, 0.009, 0.024, 0.11),
            (0.78, 0.04, 0.09, 0.09),
            (beat, 0.082, 0.024, -0.1),
            (beat + 0.063, 0.057, 0.031, 0.018),
            (1.39, -0.045, 0.051, -0.08),
            (1.67, 0, 0.024, 0),
            (t + 0.1, 0, 0.024, 0),
            (t + 0.43, 0, 0.188, 0),
            (t + 0.77, 0, 0.084, 0),
            (t + 0.96, 0, 0.111, 0),
            (t + 1.14, 0, 0.095, 0),
        ]
    ):
        K.key_loc(who, fr(a), (x, 0, z))
        K.key_rot(who, fr(a), (0, rot, 0))
        K.key_rot(p, fr(a), (0, rot * 0.6, 0))
        K.key_loc(p, fr(a), (-x * 0.49, 0, 0.012 * (idx % 2) if a < t else 0))
    K.show(c.futon, fr(t + 0.18))
    move(c.futon, (t + 0.18, (0, -0.54, 0.091)), (t + 0.59, (0, -0.005, 0.06)))
    size(c.futon, (t + 0.6, 1), (t + 0.76, (1, 1, 0.67)), (t + 0.96, 1))
    light((0, -0.39, 0.296), (0, 0, 0.056), 2.4, "ffd7a3", 0.27).data.specular_factor = 0
    box(None, (0, 0.47, 0.2), (1.2, 0.01, 1.2), "1a100c")
    S.fill(0.19)
    camera(
        view((0, 0, 0.243), 0.754, 1, 7),
        view((0, -0.032, 0.215), 0.631, -4, 18),
        (t, *view((0, 0, 0.233), 0.713, 0, 8)),
        stop=14,
    )


def s15_strap(nf):
    t = at(26)
    c = Chest(14)
    shoulder = L.shoulder()
    broad = K.empty(parent=c.root)
    J.straps(broad, True)
    K.show(shoulder, 1, fr(t))
    K.show(c.ropes, 1, fr(t + 0.22))
    size(broad, (t + 0.16, 0.001), (t + 0.67, 1.037), (t + 0.78, 1))
    move(broad, (t + 0.16, (0, 0.31, 0.233)), (t + 0.67, (0, 0, 0)))
    for i in range(8):
        K.key_loc(c.root, fr(0.22 * i), (0, 0, 0.009 * (i % 2)))
        K.key_loc(shoulder, fr(0.22 * i), (0, 0, 0.016 * (i % 2)))
    L.atelier()
    camera(
        view((0.133, 0.224, 0.461), 0.326, 114, 34, 64),
        view((0, 0.139, 0.313), 1.255, 153, 15),
        *cut(t, view((0.139, 0.242, 0.466), 0.222, 102, 36, 56), view((0, 0.157, 0.307), 1.083, 181, 9)),
        stop=11,
    )


def s16_rain(nf):
    import passroad

    t = at(28)
    c = Chest(16)
    passroad.rain(c, t)
    move(
        c.cap,
        (t + 0.12, (0, 0, 1.42)),
        (t + 0.7, (0, 0, 0.58)),
        (t + 0.78, (0, 0, 0.595)),
        (t + 0.88, (0, 0, 0.58)),
    )
    K.show(c.cap, fr(t + 0.12))
    passroad.pass_light("rain")
    SC["rain"] = True
    camera(
        view((0, -0.033, 0.351), 1.125, 22, 11),
        view((0, -0.023, 0.52), 1.124, 26, 13),
        (t - 0.09, *view((0.018, -0.098, 0.509), 0.752, 12, 18)),
        (t + 0.7, *view((0, -0.039, 0.518), 1.2, 18, 15)),
        stop=7,
    )


def s17_done(nf):
    import passroad

    Chest(17)
    passroad.pass_light("dusk")
    camera(
        view((0, 0.041, 0.341), 1.56, 31, 3, 56),
        view((0, 0.022, 0.337), 1.293, 22, 3, 59),
        (at(30), *view((0, 0.031, 0.351), 1.342, 24, 2, 58)),
        stop=7,
    )


def door_hand(hinge, t):
    # 扉の右端を基準に、手の寸法だけ mm。手の甲は奥の暗がりに消す。
    hand = K.empty(parent=hinge)
    hand.scale = (0.001,) * 3
    move(
        hand,
        (t + 0.38, (0.302, 0.097, 0.315)),
        (t + 0.57, (0.323, 0.049, 0.319)),
        (t + 0.73, (0.324, 0.001, 0.323)),
        (t + 1.04, (0.324, 0, 0.321)),
    )
    skin = K.mat("小さな手", S.rgb("ffbc92"), 0.58)
    s = S.Shader(skin)
    pos = s.node("TexCoord", object=hand).outputs["Object"]
    depth = s.node("SeparateXYZ", pos).outputs["Y"]
    shade = s.node("MapRange", depth, 0, 46, 0, 1).outputs[0]
    tone = s.ramp(shade, [(0, S.rgb("ffab78")), (0.6, S.rgb("713133")), (1, (0, 0, 0))])
    s.link(tone, s.bs.inputs["Base Color"])
    s.link(tone, s.bs.inputs["Emission Color"])
    s.bs.inputs["Emission Strength"].default_value = 0.19
    nail = K.mat("指先", S.rgb("ffb5a0"), 0.35, emit=S.rgb("ffb5a0"), emit_strength=0.24)

    angles = [J.tau * i / 16 for i in range(16)]
    palm = [
        (10, 3, 0, 0),
        (10, 7, 7, 24),
        (9, 17, 11, 33),
        (6, 33, 12, 31),
        (-9, 57, 9, 19),
        (-15, 66, 0, 0),
    ]
    S.grid(
        hand,
        [[(x + w * cos(a), y, h * sin(a)) for a in reversed(angles)] for x, y, w, h in palm],
        skin,
        True,
        2,
    )

    def rings(z, length, radius, tilt, curled):
        # 各断面の中心、曲げ角、太さ、指先までの高低差の割合。
        rows = []
        for x, y, angle, r, dz in [
            (9, 24, 0, 0, 0),
            (10, 17, 0, 1.15, 0),
            (9, 6, 0, 1.04, 0),
            (9, -6, 0, 1, 0),
            (7, -13, 0.75, 1.06, 0),
            (1, -16, 1.45, 0.96, 0.2),
            (-length * 0.46, -16.3, 1.57, 1.02, 0.48),
            (-length * 0.72, -15, 1.72, 0.88, 0.8),
            (-length, -14, 1.72, 0.88, 1),
            (-length - 4, -14, 1.57, 0.64, 1),
            (-length - 6, -14, 1.57, 0, 1),
        ]:
            if not curled and angle:
                x, y, angle = 9 + (9 - x) * 0.08, y - (9 - x), -0.08
            rows.append(
                [
                    (
                        x + r * radius * cos(a) * cos(angle),
                        y - r * radius * cos(a) * sin(angle),
                        z + dz * tilt + r * radius * sin(a),
                    )
                    for a in angles
                ]
            )
        return rows

    # 4本の指を順に伸ばし、框の角を越えてから指先を手前の面に巻きつける。
    for i, (z, length, radius, tilt) in enumerate(
        [(21, 16, 6.8, 3), (6.5, 21, 7.1, 1), (-8, 17, 6.7, -1), (-21, 9, 5.7, -3)]
    ):
        finger = S.grid(hand, rings(z, length, radius, tilt, False), skin, True, 2)
        finger.shape_key_add(name="伸ばす")
        grip = finger.shape_key_add(name="握る")
        bent = rings(z, length, radius, tilt, True)
        for v, co in zip(grip.data, itertools.chain.from_iterable(bent)):
            v.co = co
        start = t + 0.62 + i / 30
        end = start + 0.29
        J.keys(grip, "value", (start, 0), (end, 1))
        tip = ball(hand, (0, 0, 0), (radius * 0.66, 1.7, radius * 0.52), nail)
        move(
            tip,
            (start, (9 + (9 + length) * 0.08 + radius * 0.73, -23 - length, z + tilt)),
            (end, (1.8 - length, -14 - radius * 0.86, z + tilt)),
        )
        turn(tip, (start, (0, 0, 1.65)), (end, (0, 0, -0.13)))


def s18_out(nf):
    import passroad

    c = Chest(18)
    t = at(32)
    # 暗幕のすぐ手前に両目だけを置く。
    box(c.root, (0, -0.117, 0.29), (0.335, 0.01, 0.54), K.glow("闇", (0.0003, 0.0002, 0.0006), 1))
    eyes = K.empty((0.119, -0.13, 0.435), c.root)
    amber = K.glow("琥珀", S.rgb("ff9c2e"), 3.6)
    s = S.Shader(amber)
    uv = s.node("TexCoord").outputs["Generated"]
    radius = s.node("VectorMath", s.scale(uv, (1, 0, 1)), (0.5, 0, 0.5), operation="DISTANCE").outputs[1]
    color = s.ramp(radius, [(0.2, S.rgb("ffbe48")), (0.4, S.rgb("ff8714")), (0.5, S.rgb("9e3908"))])
    s.link(color, s.tree.nodes["Emission"].inputs["Color"])
    pupil = K.glow("瞳孔", S.rgb("421905"), 1)
    glint = K.glow("瞳の光", S.rgb("fff2c1"), 4)
    for side in (-1, 1):
        eye = K.empty((side * 0.019, 0, 0), eyes)
        eye.rotation_euler.z = radians(34)
        ball(eye, (0, 0, 0), (0.008, 0.002, 0.0067), amber)
        ball(eye, (0, -0.002, 0), (0.0032, 0.0005, 0.0044), pupil)
        ball(eye, (-0.002, -0.0026, 0.0024), (0.0015,) * 3, glint)
    # 閉じたときは奥行きもなくし、斜めから光が残らないようにする。
    size(
        eyes,
        (t + 0.67, (1, 0, 0)),
        (t + 0.83, 1),
        (t + 1.18, 1),
        (t + 1.26, (1, 0, 0)),
        (t + 1.33, (1, 0, 0)),
        (t + 1.44, 1),
    )
    door_hand(c.hinge, t)
    turn(c.bolt, (t, (0, 0, 0)), (t + 0.26, (0, 0, -1.48)))
    turn(
        c.hinge,
        (t + 0.26, (0, 0, 0)),
        (t + 0.65, (0, 0, -0.30)),
        (t + 1.27, (0, 0, -0.336)),
        (t + 1.59, (0, 0, -0.33)),
    )
    passroad.pass_light("night")
    camera(
        view((0, 0.016, 0.351), 1.351, 22, 2, 54),
        view((0.139, -0.176, 0.312), 0.455, 34, 3, 58),
        (t - 0.03, *view((0.01, 0, 0.351), 1.21, 24, 2, 56)),
        (t + 0.89, *view((0.129, -0.165, 0.321), 0.659, 34, 3, 57)),
        stop=12,
    )


SCENES = {name: globals()[name] for name in TL.frames()}

if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", name, flush=True)
