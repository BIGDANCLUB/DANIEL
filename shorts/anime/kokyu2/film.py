"""後宮の作り方。python3 film.py 場面名 出力先 [step [first last]]"""

import itertools
import os
import sys
import time
from math import ceil, cos, pi, radians, sin

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "howto")]
import kit as K
from atimeline import Timeline
from kit import bpy, fr
from mathutils import Vector

import landscape as L
import props as P
from motion import Actor

TL = Timeline(HERE)
SC = None


def at(i):
    return SC["lines"][i]["t"]


def view(target, height, angle=0, pitch=4, lens=55):
    """注視面の縦の写る範囲を指定。"""
    a, b = map(radians, (angle, pitch))
    dist = height * lens / 36
    return tuple(Vector(target) + dist * Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))), target, lens


def camera(start, end, *keys, focus=None, stop=3.5):
    path = [(0, *start), *keys, ((SC["nf"] - 1) / 30, *end)]
    cuts = [b[0] for a, b in itertools.pairwise(path) if b[0] - a[0] < 0.05]
    return K.campath(path, SC["nf"], cuts=cuts, dof=(focus, stop) if focus else None)


def build(name):
    global SC
    K.W.reset()
    K._MESH.clear()
    SC = TL.scene(name)
    SCENES[name](SC["nf"])
    L.light(name[:3] in ("s01", "s03", "s09", "s10", "s16", "s17"), name[:3] in ("s16", "s17"))


def render(out, step=2, first=None, last=None, checks=False, inserts=()):
    os.makedirs(out, exist_ok=True)
    nf = SC["nf"]
    samples = int(os.getenv("SAMPLES", "4"))
    sc = bpy.context.scene
    K.W.render_setup(os.path.join(out, "f_####.png"), 1, nf, res=K.RES, samples=samples)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.render.compositor_device = "CPU"
    if not sc.view_layers[0].aovs.get("Outline"):
        L.outlines(sc)
    sc.cycles.max_bounces = 0
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.sample_clamp_direct = 4
    sc.cycles.filter_width = 1.25
    sc.render.use_persistent_data = True
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 20
    if checks:
        sc.render.resolution_percentage = int(os.getenv("SIZE", "100"))
        frames = [1, nf // 2 + 1, nf, *inserts] if nf > 2 else [1]
    else:
        frames = list(range(first or 1, (last or nf) + 1, step))
        if (last or nf) == nf and frames[-1] != nf:
            frames.append(nf)
    for i, f in enumerate(frames):
        tag = "abc"[i] if i < 3 else str(f)
        fn = f"{SC['name']}_{tag}.png" if checks else f"f_{f:04d}.png"
        dest = os.path.abspath(os.path.join(out, fn))
        if not checks and os.path.isfile(dest):
            continue
        start = time.monotonic()
        sc.frame_set(f)
        sc.render.filepath = dest
        bpy.ops.render.render(write_still=True)
        print("frame", fn, round(time.monotonic() - start, 2), flush=True)


def chief_pose(actor, offering=False):
    """襟に片手を添え、玉札を持たないときはもう片手を背に回す。"""
    actor.reach(1, 1, (0.046, -0.19, 1.235), (0.244, -0.082, 1.015), pose=(pi / 2, pi - 1.03, 0.06))
    if not offering:
        actor.reach(-1, 1, (-0.034, 0.18, 0.961), (-0.226, 0.096, 0.978), pose=(0.12, -1.32, 1.87))


def portrait(kind, full):
    global SC
    K.W.reset()
    K._MESH.clear()
    SC = {"nf": 1, "name": kind + ("_full" if full else "_face")}
    a = Actor(kind, yaw=-12)
    if kind == "chief":
        chief_pose(a)
        a.look(1, 9, -5, 1, gaze=0.32)
    else:
        a.look(1, 7, 1, 3)
    L.box(None, (0, 1, 1), (9, 0.1, 7), "417175")
    L.box(None, (0, 0, -0.04), (9, 9, 0.08), "stone")
    loc, at, lens = view((0, 0, (0.89 if full else 1.522) * a.scale), (2.03 if full else 0.63) * a.scale, 6, 5, 65)
    K.W.camera(loc, at, lens)
    L.light()


def s01_house(nf):
    L.estate()
    a = Actor("lady", -0.16, -1, 11)
    b = Actor("rival", 0.31, -0.71, -22)
    a.look(1, -13, 1)
    a.look(fr(1.48), 14, 7, 6)
    b.look(1, -18)
    b.look(46, -8, 6)
    for x in (-0.85, 0.99):
        Actor("maid", x, 0.07, 20 if x < 0 else -23)
    cut = at(1) - 0.22
    camera(
        view((-0.065, -1, 1.304), 1.36, -9),
        view((0, 3.7, 2.13), 32, 16, 29, 47),
        (cut - 0.01, *view((0.025, -1, 1.22), 1.83, 6)),
        (cut, *view((0, 5, 2.77), 25, -9, 18, 44)),
    )


def s02_intruder(nf):
    L.garden()
    a = Actor("thief", -0.41, 1.35, 16, "angry", grips=(1,))
    P.bundle(a)
    a.walk(nf, 2.72, 23)
    for t, yaw in ((0, -42), (0.61, -27), (1.1, 26), (1.67, -12), (2.54, -23)):
        a.look(fr(t), yaw, 0, 1, 16)
        a.reach(-1, fr(t), (-0.28, -0.32, 0.97 + 0.099 * cos(6 * t)))
    camera(view((-0.36, 1.26, 1.085), 2.38, 9, 11), view((0.29, -1.24, 1.057), 2.09, -9, 8))


def s03_wall(nf):
    L.city("build")
    cut = at(5) - 0.11
    camera(
        view((0, -5, 0), 244, -12, 50, 50),
        view((0, -54, 3), 26, 5, 16, 48),
        (cut - 0.01, *view((0, -11, 0), 222, 3, 56, 51)),
        (cut, *view((0, -54, 2.9), 47, -9, 26, 48)),
    )


def s04_labor(nf):
    L.garden()
    a = Actor("maid", -0.21, 0.35, 0, "worry", grips=(-1, 1))
    b = Actor("maid", 0.64, 1.37, -4, "worry")
    for s in (-1, 1):
        bucket = P.bucket(a, s)
        for f in range(1, nf + 1, 5):
            K.key_rot(bucket, f, (0.13 * sin(f * 0.173) - 0.114, 0.065 * s * sin(f * 0.106), 0))
    P.parcel(b)
    a.walk(nf, 1.065, 45)
    b.walk(nf, 1.45, 42)
    for f in range(1, nf + 1, 4):
        a.look(f, 4, 8 + 9 * sin(f * 0.113), 5 * cos(f * 0.08), 8)
        b.look(f, -6, 5 + 5 * cos(f * 0.1), 0, 6)
    camera(
        view((-0.172, 0.02, 0.658), 2.27, 23, 28),
        view((0.073, -0.614, 0.719), 2.77, 5, 13),
        (at(7), *view((0.055, -0.13, 0.683), 2.93, 11, 17)),
    )


def entry():
    L.stones(14, 19)
    gate = L.portal(2.85)
    gate.scale = (0.51, 0.51, 0.51)
    L.hall(0, 12, "teal")


def s05_men(nf):
    entry()
    for i, x in enumerate((-0.285, 0.408)):
        a = Actor("porter", x, 2 + i * 0.96, grips=(-1, 1) if i else ())
        if i:
            for s in (-1, 1):
                P.bucket(a, s)
        else:
            P.parcel(a)
        a.walk(nf, 2.45, 29)
        a.look(1, 9 if i else -6, 4)
        a.look(nf, -6 if i else 11)
    camera(view((0, 2, 0.99), 4.99, 2, 9), view((0, -0.38, 1.02), 2.32, -7, 7))


def s06_affair(nf):
    L.garden()
    a = Actor("lady", -0.284, 0, 30)
    b = Actor("porter", 0.312, 0.08, -33)
    for i, (f, turn) in enumerate(((1, -18), (24, 14), (49, 20), (62, -4), (nf, 0))):
        a.look(f, turn, 4 + i % 2 * 7, 5)
        b.look(f, -turn, 9 - i % 2 * 6, -3)
        b.reach(-1, f, (-0.203, -0.311, 1.01 + 0.148 * (i % 2)))
    P.cradle(fr(at(10) - 0.05))
    cut = at(10) - 0.05
    camera(
        view((0, -0.02, 1.252), 1.922, -6),
        view((0, -0.82, 0.885), 1.22, -1, 63),
        (cut - 0.01, *view((0, -0.02, 1.293), 1.729, 3)),
        (cut, *view((0, -0.82, 0.887), 1.43, 6, 54)),
    )


def s07_eunuch(nf):
    entry()
    for i, x in enumerate((0, -0.651, 0.651)):
        a = Actor("guard", x, 1.8 + (0.86 if i else 0))
        a.walk(nf, 2.25, 37)
        a.look(1, (-1) ** i * 11)
        a.look(fr(at(12)), 0, 6)
    camera(
        view((0, 1.78, 1.15), 3.34, -12, 8),
        view((0, -0.5, 1.513), 2.48, 4, 7),
        (at(12) - 0.12, *view((0, 0.323, 1.53), 2.73, -1, 8)),
    )


def admiring_maid(side, start):
    """左右で目を留める時刻と手の仕草を変える。"""
    a = Actor("maid", 1.22 + side * 0.462, 0.245, -side * 13, admire_at=start)
    a.look(start, side * 12, 4)
    a.look(start + 18, -side * 25, -15, -side * 4)
    a.look(start + 31, -side * 23, -13, -side * 3)
    a.reach(side, start + 3, a.arms[side][2].location, rest=True)
    if side < 0:
        a.reach(-1, start + 13, (-0.069, -0.261, 1.217), (-0.182, -0.141, 1.017), pose=(1.24, -2.38, 0.2))
        a.reach(-1, start + 25, (0.016, -0.155, 1.374), (-0.135, -0.16, 1.077), pose=(1.56, -2.81, 0.32))
    else:
        a.reach(1, start + 20, (0.058, -0.161, 1.22), (0.195, -0.108, 0.994), pose=(1.54, 2.41, -0.08))


def s08_chief(nf):
    L.garden()
    for x in (-0.41, 0.424):
        a = Actor("guard", x, 0.563, -x * 43)
        a.look(1, x * 14, 3)
        a.look(fr(at(14)), x * 63, 12, 0, 12)
    cut = at(14) - 0.32
    c = Actor("chief", 1.22, -0.29, -16)
    chief_pose(c)
    c.look(fr(cut), -16, -3, gaze=-0.46)
    c.look(fr(at(14) + 0.44), -3, -5, -1, gaze=0.78)
    c.look(nf, 21, -5, -2, gaze=0.16)
    admiring_maid(-1, fr(at(14)))
    admiring_maid(1, fr(at(14) + 0.17))
    camera(
        view((0, 0.5, 1.12), 2.039, -11),
        view((1.22, -0.29, 1.124), 1.78, 0, 7),
        (cut - 0.01, *view((0.025, 0.5, 1.118), 1.97, 2)),
        (cut, *view((1.212, -0.29, 1.094), 1.942, -2, 6)),
    )


def s09_town(nf):
    L.city("town")
    camera(view((0, 22, 0), 178, 17, 47, 51), view((0, 29, 0), 222, 6, 54, 51))


def s09b_fire(nf):
    L.chamber()
    cut = at(17) - 0.03
    P.eave_fire(fr(cut) - 1)
    a = Actor("maid", -0.33, -0.397, 19, "startled")
    a.look(1, 6, -5)
    a.look(fr(at(16) + 0.37), 31, -30, -6, -4)
    a.look(fr(cut) - 1, 37, -25, 4, -2)
    a.reach(-1, 9, (-0.146, -0.232, 1.19), pose=(1.13, -2.56, 0.3))
    a.reach(-1, 18, (-0.004, -0.143, 1.397), (-0.169, -0.18, 1.108), pose=(1.56, -2.61, 0.24))
    a.reach(1, 15, (0.083, -0.159, 1.218), pose=(1.65, 2.22, 0.21))
    for i, x in enumerate((-1.06, 0, 1.06)):
        land = fr(at(17) + 0.4 + 0.35 * i)
        P.water_jar(x, land, fr(at(17) + 1.4) + 2 * (i - 1))
        a.look(land - 7, -54 + 41 * i, 8, 0, 2)
        a.look(land, -54 + 41 * i, 14, 0, 3)
    a.reach(-1, nf - 7, (-0.055, -0.203, 1.165), pose=(1.24, -2.13, 0.32))
    a.look(nf, -17, 6)
    camera(
        view((-0.046, -0.16, 1.437), 2.536, -5, -5),
        view((0, -1.29, 0.054), 5.795, -23, 26),
        (cut - 0.01, *view((-0.033, -0.129, 1.444), 2.484, 6, -7)),
        (cut, *view((-0.75, -1.29, 0.428), 3.025, -8, 23)),
        (at(17) + 0.47, *view((-0.623, -1.29, 0.211), 3.754, -12, 24)),
        (at(17) + 1.13, *view((-0.009, -1.29, 0.073), 5.88, -16, 26)),
    )


def s10_rank(nf):
    L.garden()
    for s, kind in ((-1, "lady"), (1, "rival")):
        a = Actor(kind, s * 0.346, 0, -s * 38, "angry")
        for i in range(6):
            f = 1 + i * 10
            a.look(f, -s * (12 + 10 * sin(i * 2)), i % 2 * 7, -s * 4, 5)
            a.reach(-s, f, (-s * 0.156, -0.262, 1.174 + 0.117 * (-1) ** i * s), (-s * 0.199, -0.084, 1.045))
    # 別セットへカット。四宮の前には階段状に女官が並ぶ
    L.ranks(120, fr(at(19)), fr(at(20)))
    cut = at(19) - 0.06
    camera(
        view((0, 0, 1.225), 1.975, 4),
        view((120, 3.4, 1.54), 67, 0, 52, 60),
        (cut - 0.01, *view((0, 0, 1.203), 1.725, -4)),
        (cut, *view((120, -2, 1), 53, -9, 36, 55)),
        (at(20) - 0.14, *view((120, 3.7, 1.38), 65, -1, 50, 60)),
    )


def s10b_lot(nf):
    L.chamber()
    cut = at(22) - 0.154
    beat = fr(cut)
    for s, kind in ((-1, "lady"), (1, "rival")):
        a = Actor(kind, s * 0.254, 0, -s * 29, "angry")
        # 手のひらを合わせたまま、交互に一歩分の勢いをつける。
        yaw = radians(-s * 29)
        for f, push in ((1, 0), (11, 1), (16, 0.68), (27, -1), (32, -0.65), (42, 0.89), (52, -0.86), (beat - 1, 0)):
            x = s * 0.254 + 0.048 * push
            y = 0.045 * s * push
            K.key_loc(a.root, f, (x, y, 0))
            a.look(f, -s * (25 - 7 * s * push), 3 - 8 * s * push, 5 * push)
            # 接点を左右それぞれの胸の座標系へ戻す。
            dx, dy = 0.116 * push + 0.021 * s - x, -0.307 - y
            palm = (dx * cos(yaw) + dy * sin(yaw), dy * cos(yaw) - dx * sin(yaw), (1.203 + 0.041 * abs(push)) / a.scale)
            a.reach(-s, f, palm, (-s * 0.154, -0.115, 1.04), pose=(-pi / 2, 0, -s * pi / 2 - yaw))
            a.reach(
                s,
                f,
                (s * 0.098, -0.217, 1.135 - s * 0.057 * push),
                (s * 0.249, -0.075, 0.995),
                pose=(-0.56, s * 1.37, -s * 1.02),
            )
        K.key_loc(a.root, beat, (s * 0.228, 0, 0))
        for side in (-1, 1):
            a.reach(side, beat, (side * 0.028, -0.189, 1.04 + 0.026 * side), rest=True)
        a.look(beat, s * 6, 12, s * 5, 5)
        a.look(fr(at(22) + 0.41), s * 12, 21, -s * 4, 10)
        a.look(fr(at(22) + 1.2), s * 7, 14, 0, 7)
    table = P.dining()
    K.show(table, beat)
    P.lot_tray(table, fr(at(22) + 1.2))
    camera(
        view((0, -0.102, 1.267), 1.974, -6, 3),
        view((0, -0.688, 0.838), 1.031, -5, 53, 62),
        (cut - 0.01, *view((0, -0.136, 1.301), 1.675, 4, 6)),
        (cut, *view((0, -0.59, 0.889), 2.477, 1, 17)),
        (at(22) + 0.24, *view((0, -0.61, 0.867), 2.335, 2, 19)),
        (at(22) + 0.81, *view((0, -0.683, 0.834), 1.166, 7, 57, 62)),
    )


def s16_done(nf):
    L.city("done")
    camera(view((0, -21, 3), 119, -28, 35, 44), view((0, -5, 0), 224, -8, 53, 48))


def s17_out(nf):
    L.city("close")
    camera(
        view((0, -54, 1.59), 12, -3, 6, 47),
        view((0, -56, 2.64), 25.4, 29, 24, 46),
        (1.31, *view((0, -54, 2.04), 17.8, 8, 12, 47)),
    )


def dining(uncover=None):
    L.garden()
    P.dining()
    return P.meal(uncover=uncover)


def s11_poison(nf):
    cut = at(24) - 0.115
    dining(ceil(cut * 30) + 1)
    a = Actor("thief", expression="poison", grips=(1,))
    a.reach(-1, 1, (-0.192, -0.146, 0.91), pose=(1.2, 0.25, 0.17))
    a.look(1, -23)
    a.look(32, 17, 7)
    a.look(nf, -8, 21)
    P.vial(a, fr(at(24) + 0.42))
    camera(
        view((0, -0.20, 1.303), 1.27, 7, 14),
        view((0, -0.578, 0.997), 1.39, 3, 61, 62),
        (cut - 0.01, *view((0.023, -0.21, 1.309), 1.07, -6, 9)),
        (cut, *view((0.037, -0.488, 1.045), 0.847, -11, 27, 62)),
        (at(24) + 1.07, *view((0.037, -0.48, 1.034), 0.777, -6, 31, 62)),
    )


def s12_taster(nf):
    dining()
    a = Actor("herbal", y=-0.046, grips=(-1,))
    beat = fr(at(25) + 1.096)
    P.spoon(a, beat)
    for f, nod in ((1, 14), (beat - 7, 4), (beat + 1, 10), (beat + 13, 8), (nf, 2)):
        a.look(f, 0, nod)
    for f, amount in ((beat - 9, 0), (beat, 1), (beat + 7, 1), (beat + 15, 0)):
        K.key_loc(a.head, f, (0, -0.014 - 0.028 * amount, 1.525 - 0.015 * amount))
    camera(
        view((0, -0.51, 1.079), 1.443, -5, 44, 59),
        view((0.018, -0.074, 1.347), 1.342, 5, 10),
        (0.43, *view((-0.038, -0.45, 1.084), 0.995, -12, 36, 60)),
        (at(25) + 1.10, *view((-0.022, -0.152, 1.303), 0.727, 16, 9, 63)),
        (at(25) + 1.38, *view((-0.022, -0.152, 1.303), 0.732, 17, 9, 63)),
        (at(26) - 0.06, *view((0, -0.076, 1.362), 1.29, 9, 11)),
    )


def s13_miss(nf):
    dining()
    a = Actor("maid")
    b = Actor("herbal", 0.44, 0.28, -26)
    b.look(1, -15, 9)
    b.look(nf, -8, 21, -4)
    a.look(1, -14, 12)
    a.look(nf, 15, -1, 3)
    P.spill(-17, True)
    camera(
        view((0, -0.48, 0.992), 0.614, 4, 59),
        view((0.201, -0.12, 1.232), 1.56, 9, 9),
        (0.95, *view((0, -0.48, 1.022), 0.773, -6, 48)),
        (1.62, *view((0.19, -0.13, 1.222), 1.67, 5, 11)),
    )


def s14_apothecary(nf):
    L.garden()
    P.dining()
    a = Actor("herbal", grips=(-1,))
    b = Actor("chief", 0.661, 0.348, -36, grips=(-1,))
    chief_pose(b, offering=True)
    b.look(fr(at(29) - 0.24), 21, -5, gaze=0.18)
    b.look(fr(at(29) + 0.44), 11, -4, gaze=-0.87)
    b.look(nf, -5, -2, -1, gaze=-0.62)
    wheel = P.herbs()
    for f in range(1, nf + 2, 3):
        x = 0.104 * sin(min(f, fr(at(29) - 0.35)) * 0.14)
        z = 0.171 + x * x * 1.92
        K.key_loc(wheel, f, (x, 0, z))
        K.key_rot(wheel, f, (0, x / 0.11, 0))
        a.reach(-1, f, (x / 0.921, -0.468, (z + 0.923) / 0.921), (-0.24, -0.243, 1.136), pose=(0, 0, 1.5))
    cut = at(29) - 0.24
    a.look(1, 0, 18)
    a.look(fr(cut) - 18, 0, 11)
    a.look(fr(cut) + 9, 35, 0)
    a.look(nf, 27, 12, 4, 4)
    # 画角が広がる直前に玉札を持ち上げ、字幕の上で差し出す。
    hand = K.empty(parent=b.chest)
    for f, point in (
        (1, (-0.099, -0.25, 1.134)),
        (fr(cut - 0.38), (-0.099, -0.25, 1.134)),
        (fr(cut + 0.13), (-0.127, -0.27, 1.307)),
        (fr(at(29) + 0.45), (-0.23, -0.394, 1.217)),
        (nf, (-0.25, -0.403, 1.173)),
    ):
        b.reach(-1, f, point, (-0.268, -0.154, 1.02), pose=(0.09, -0.46, 0.38))
        K.key_loc(hand, f, point)
        K.key_rot(hand, f, (0, 0, 1.18))
    L.line(hand, [(0, 0, 0), (0, -0.065, -0.076)], 0.005, "gold")
    L.box(hand, (0, -0.065, -0.14), (0.092, 0.034, 0.143), "gold", 0.015)
    L.box(hand, (0, -0.086, -0.14), (0.074, 0.014, 0.127), "jade", 0.009)
    L.ring(hand, (0, -0.095, -0.137), 0.022, 0.005, "light").rotation_euler.x = pi / 2
    camera(
        view((0, -0.55, 1.026), 1.162, -27, 32),
        view((0.291, 0.068, 1.192), 2.103, 9, 7),
        (1.05, *view((0, -0.447, 1.081), 1.161, -17, 23)),
        (1.84, *view((0, -0.058, 1.31), 0.928, -7, 7)),
        (cut, *view((0.004, -0.045, 1.302), 0.972, -4, 5)),
        (cut + 0.49, *view((0.276, 0.057, 1.244), 2.27, 7, 6)),
    )


def s15_silver(nf):
    porcelain = dining()
    a = Actor("herbal", expression="worry", grips=(-1,))
    a.look(1, -9, 9)
    a.look(46, 6, 18, 6)
    P.spoon(a, 36, True)
    cut = at(31) - 0.048
    beat = fr(at(32) + 0.263)
    K.show(a.root, 1, fr(cut))
    K.show(porcelain, 1, fr(cut))
    silver = P.meal(beat + 8)
    K.show(silver, fr(cut))
    P.spill(beat)
    camera(
        view((0, -0.177, 1.197), 1.18, -7, 11),
        view((0, -0.48, 0.978), 0.562, 9, 20, 64),
        (cut - 0.01, *view((0, -0.095, 1.255), 0.98, 6, 9)),
        (cut, *view((0, -0.645, 0.857), 1.45, -3, 49, 62)),
        (at(32) - 0.52, *view((0, -0.641, 0.861), 1.38, -2, 40, 62)),
        (at(32) + 0.19, *view((0, -0.48, 1.011), 0.65, -5, 29, 63)),
        (at(32) + 0.74, *view((0, -0.48, 0.969), 0.592, 1, 23, 63)),
    )


SCENES = {name: globals()[name] for name in TL.frames()}

if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", name, flush=True)
