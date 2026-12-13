"""第4話。python3 film.py 場面名 出力先 [step [first last]]"""

import itertools
import os
import sys
import time
from math import cos, pi, radians, sin, tau

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "howto")]
import kit as K
from atimeline import Timeline
from kit import bpy, fr
from mathutils import Vector

import props as P
import sets as L
import stage as S
from motion import Actor
from motion import hand as make_hand
from stage import ball, box, cyl, light, line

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


def portrait(kind, full):
    reset({"name": kind + ("_full" if full else "_face"), "nf": 1})
    a = Actor(kind)
    a.look(1, -7, 2, gaze=0.85)
    box(None, (0, 1.2, 1), (8, 0.1, 6), "26313d")
    box(None, (0, 0, -0.05), (9, 9, 0.1), "concrete")
    light((-1.51, -1.04, 2.56), (0, 0, 1.51), 145, "ffe6d3", 0.78)
    light((0.77, 0.94, 2.07), (0, 0, 1.52), 127, "ff6243", 0.53)
    light((0.6, -1.67, 1.95), (0, 0, 1.38), 19, "bad8ff", 1.2)
    S.fill(0.086)
    v = view(
        (0, -0.07 if not full else 0, (0.91 if full else 1.606) * a.scale),
        (2.07 if full else (0.54 if kind == "child" else 0.443)) * a.scale,
        15 if full else 7,
        2,
        70,
    )
    camera(v, v, stop=9)


def render(out, step=2, first=None, last=None, checks=False):
    os.makedirs(out, exist_ok=True)
    nf = SC["nf"]
    sc = bpy.context.scene
    # 肌や髪の細部があるカットだけサンプルを増やす。
    samples = 4 if any(m.name.startswith("skin.") for m in bpy.data.materials) else 3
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
        S.finish(sc.render.filepath, f)
        os.replace(sc.render.filepath, dest)
        print("frame", fn, round(time.monotonic() - start, 2), flush=True)


def cut(t, a, b):
    return ((t - 0.034, *a), (t, *b))


def s01_goal(nf):
    t = at(1)
    L.town(nf, True)
    # 基地は町の西。距離による霞は空撮に合わせて設定。
    start = set(bpy.data.objects)
    L.barracks()
    cyl(None, (-1.53, 1.11, 0), 0.037, 5.4, "chrome")
    L.flag(K.empty((-0.73, 1.1, 4.14)))
    for i in range(7):
        a = Actor("guard" if i % 2 else "soldier", (i % 3 - 1) * 0.79, 1 - (i // 3) * 1.08, detail=i == 3)
        a.look(fr(t), -16, 4)
        a.look(fr(t + 0.56), 4, -2)
        a.look(nf, 6, 1)
    for o in set(bpy.data.objects) - start:
        if not o.parent:
            o.location.x -= 185
    light((-187, 2, 3.3), (-185, 0, 1.5), 310, "ff6743", 1.65)
    light((-184, -4, 5), (-185, 0, 1.4), 420, "ffdeb8", 3)
    camera(
        view((0, 5, 1), 22, 24, 49, 38),
        view((-185, -0.1, 1.23), 3.85, 16, 2, 47),
        *cut(t, view((0, 4, 1.41), 8.5, -6, 24, 38), view((-185, 0, 1.84), 6.5, 9, 7, 43)),
        stop=11,
    )
    S.fill(0.29, 86)


def s02_found(nf):
    L.town(nf)
    t = at(3)
    a = Actor("guard", 0.26, 0.29)
    a.walk(nf, 2.28)
    a.look(1, -8, 2)
    a.look(fr(t), -4, -3)
    a.look(nf, -50, 2)
    for k in range(2):
        s = -1 if k == 0 else 1
        b = Actor(
            "local" if k == 0 else "masked",
            s * 1.39,
            -0.9 + k * 0.4,
            -s * 42,
            grips={s: "point"},
            coat="slate" if k == 0 else None,
        )
        b.look(1, s * 32, 23)
        b.look(fr(t) - 5, 0, 1)
        b.look(nf, -s * 13, -4)
        b.reach(s, fr(t) - 8, (s * 0.24, -0.13, 0.835))
        b.reach(s, fr(t) + 4, (-s * 0.081, -0.53, 1.465), (s * 0.203, -0.29, 1.3), (-1.71, -s * 0.73, 0))
    light((1.4, -2.4, 2.7), (0, -0.65, 1.55), 95, "ffe2cf", 1.14)
    light((-0.62, 1.2, 2.5), (0, -0.5, 1.34), 138, "ff623a", 1)
    alarm = light((-1.76, -2, 2.18), (0, 0, 1.4), 0, "ff0c03", 1.1)
    for f, p in [(fr(t) - 6, 0), (fr(t), 230), (fr(t) + 9, 58), (nf, 240)]:
        alarm.data.energy = p
        alarm.data.keyframe_insert("energy", frame=f)
    camera(
        view((0.25, 0.19, 1.16), 2.67, -9, 2, 40),
        view((-1.16, -1.11, 1.385), 1.23, 28, 5, 48),
        *cut(t, view((0.28, -0.99, 1.33), 1.7, 6, 0, 44), view((-0.88, -1, 1.19), 2.51, 18, 7, 46)),
    )
    S.fill(0.4, 57)


def s03_ghost(nf):
    L.barracks()
    L.sky()
    light((-1.5, 0.83, 2.9), (0, 3, 1), 95, "d4e5ff", 1.5)
    box(None, (0, 2.949, 1.68), (0.82, 0.044, 0.264), "brass", 0.01)
    for x in (-0.37, 0.37):
        for z in (1.593, 1.767):
            ball(None, (x, 2.919, z), (0.01, 0.006, 0.01), "chrome")
    plaque = K.empty((0, 2.913, 1.68))
    for i in range(6):
        x = (i - 2.5) * 0.102
        for j in range(3):
            box(plaque, (x, 0, (j - 1) * 0.047), (0.074, 0.01, 0.014), "black")
        box(plaque, (x + (-1) ** i * 0.017, 0, 0), (0.014, 0.012, 0.146), "black")
    flag = K.empty((-0.66, 2.867, 1.82))
    flag.scale = (0.42,) * 3
    L.flag(flag)
    for p, delay in [(flag, 0.45), (plaque, 0.83)]:
        K.key_scale(p, fr(at(4) + delay))
        K.key_scale(p, fr(at(4) + delay + 0.46), (0.0001,) * 3)
    camera(
        view((-0.24, 2.91, 1.69), 2.41, -18, 7),
        view((0, 2.91, 1.56), 1.88, 0, 1),
        (at(5) - 0.26, *view((0, 2.91, 1.55), 1.68, 4, 1)),
    )
    S.fill(0.13)


def s04_record(nf):
    box(None, (0, 0, -0.04), (3, 3, 0.08), "walnut", 0.01)
    for c, n, theta in [
        ((-0.12, 0.04, 0), 24, 0.07),
        ((0.121, 0, 0), 32, -0.13),
        ((-0.256, -0.268, 0), 13, 0.08),
        ((0.28, 0.3, 0), 42, 0.11),
    ]:
        P.stack(c, n, theta, c[0] > 0)
    P.pen(None, (0.223, -0.166, 0.008), 0.07)
    spot = light((-0.21, -0.26, 0.79), (0, 0, 0.05), 31, "ffe6ba", 0.033, "SPOT", 44)
    K.key_rot(spot, 1)
    K.W.aim(spot, (0.11, 0, 0.1))
    K.key_rot(spot, nf)
    light((0.4, 0.39, 0.21), (0, 0, 0), 4, "ff6031", 0.35)
    t = at(7)
    camera(
        view((-0.093, 0.001, 0.079), 0.565, -24, 49),
        view((0.117, -0.124, 0.092), 0.415, 8, 67),
        (t, *view((0.013, -0.063, 0.085), 0.855, -4, 54)),
        stop=10,
    )
    S.fill(0.066)


def s05_burn(nf):
    P.shred(nf)
    light((-0.15, -0.49, 0.48), (0, 0, 0.51), 4, "a0bfd1", 0.27)
    light((-0.42, -0.5, 1.5), (0, 0, 0.6), 28, "b7dfff", 0.52)
    light((0.36, 0.31, 0.95), (0, 0, 0.6), 11, "ffdeb7", 0.34)
    camera(
        view((0, -0.04, 0.728), 0.91, -15, 17),
        view((2, 0, 0.636), 0.81, 8, 5),
        *cut(at(8) + 0.773, view((0, -0.062, 0.581), 0.75, 7, 5), view((2, 0, 0.603), 1.132, -16, 16)),
        stop=9,
    )
    S.fill(0.075)


def s06_border(nf):
    p = L.border(nf)
    t = at(10)
    a = Actor("guard", 0.19, -2.23, 180)
    a.walk(fr(t), 1.52, stop=True)
    a.look(1, -7, 1)
    a.look(fr(t), 4, -2)
    a.look(nf, 17, 11)
    b = Actor("local", -0.97, 0.49, -23)
    b.reach(1, 1, (0.26, -0.1, 0.823))
    b.reach(1, fr(t) - 6, (0.24, -0.495, 1.401), (0.25, -0.21, 1.14), (pi, 0, 0))
    for f, r in [(1, -1.35), (fr(t) - 19, -1.26), (fr(t), 0), (fr(t) + 2, -0.054), (fr(t) + 6, 0)]:
        K.key_rot(p, f, (0, r, 0))
    light((1.65, -2.74, 2.94), (0, -1, 1.5), 142, "ff704a", 1.25)
    light((0, 1, 3), (0, -1, 1), 136, "ffd7a2", 1.7)
    camera(
        view((0, -0.29, 1.41), 5.97, 180, 6, 39),
        view((-0.19, -0.26, 1.186), 2.67, 163, 4, 45),
        (t, *view((-0.22, -0.28, 1.29), 4.78, 171, 6, 46)),
        stop=9,
    )
    S.fill(0.32, 54)


def s07_cover(nf):
    p = L.border(nf, True)
    t = at(12) - 0.12
    a = Actor("lead", 0, -1.36, 180, grips={1: True, -1: True})
    a.look(1, -7, 7)
    a.look(28, 5, -1)
    a.look(nf, 2, 0)
    hand = a.reach(1, 1, (0.273, -0.044, 0.812), pose=(0, 0, 0))
    bag, _ = P.case(hand, (0.031, -0.02, -0.298))
    bag.rotation_euler = (-pi / 2, 0, pi / 2)
    left = a.reach(-1, 1, (-0.201, -0.277, 1.373), (-0.248, -0.125, 1.084), (-1.59, 0.26, 0))
    a.reach(-1, fr(0.64), (-0.133, -0.47, 1.351), (-0.209, -0.214, 1.12), (-1.693, -0.38, 0))
    a.reach(-1, fr(1.37), (-0.133, -0.47, 1.351), (-0.209, -0.214, 1.12), (-1.693, -0.38, 0))
    a.reach(-1, fr(2.1), (-0.238, -0.111, 0.828), pose=(-0.52, 0, 0))
    card = K.empty((0.044, -0.04, -0.101), left)
    card.rotation_euler = (1.59, 0, 0.07)
    P.card(card)
    K.show(card, 1, fr(1.94))
    K.key_rot(p, fr(0.74), (0, 0, 0))
    K.key_rot(p, fr(1.337), (0, -1.48, 0))
    # 名刺を見せてから歩き出す。歩行開始前は最初のポーズを維持。
    a.walk(nf, 3.05, free=(), start=fr(1.36))
    light((-1.22, -2.67, 2.44), (0, -1.3, 1.59), 158, "ff693d", 0.8)
    light((-1.74, -1.64, 1.43), (-0.32, -0.84, 0.56), 56, "ffcd97", 1.15)
    light((1, 2, 3), (0, -1, 1), 181, "ffe2ca", 1.82)
    camera(
        view((0, -1.18, 1.39), 1.08, 169, 4, 55),
        view((0, 1.39, 1.31), 5.52, 185, 4, 43),
        *cut(
            0.69, view((0, -1.02, 1.384), 1.01, 184, 3, 53), view((0.104, -0.818, 1.337), 0.329, 183, 6, 64)
        ),
        *cut(
            1.34,
            view((0.104, -0.818, 1.337), 0.351, 177, 6, 64),
            view((-0.308, -1.31, 0.425), 1.29, -84, 9, 31),
        ),
        *cut(
            2.056, view((-0.308, -0.531, 0.415), 1.21, -99, 12, 31), view((0, -0.46, 1.133), 5.32, 174, 3, 42)
        ),
        (t, *view((0, 0.123, 1.243), 5.77, 181, 3, 42)),
        stop=10,
    )
    S.fill(0.34, 59)


def seated(kind, x, y, yaw=0):
    a = Actor(kind, x, y, yaw)
    a.sit()
    L.chair(a)
    return a


def s08_doubt(nf):
    L.room()
    box(None, (0, -2.55, 1.51), (7, 0.12, 3.02), "teal")
    for i in range(13):
        box(None, (-1.6 + 0.24 * i, -2.46, 1.3), (0.065, 0.081, 2.6), "walnut")
    L.desk((0, 0, 0.71), 1.74, 1.29, "walnut")
    P.sheet(None, (0.26, 0.18, 0.749), -0.25)
    P.pen(None, (0.19, -0.053, 0.753), 1)
    a = seated("lead", 0, -0.91, 180)
    a.look(1, 8, 6)
    a.look(12, -15, 21, -6, 6)
    a.look(29, 7, 1, 5, 0, 0.8)
    a.reach(-1, 1, (-0.2, -0.37, 1.12))
    a.reach(-1, 21, (-0.084, -0.207, 1.342), (-0.234, -0.205, 1.059), (-2.82, -0.6, 0.4))
    a.reach(-1, 37, (-0.155, -0.4, 1.127))
    for s in (-1, 1):
        b = seated("senior" if s == 1 else "trader", s * 0.352, 0.813, -s * 16)
        b.look(1, 0, 11)
        b.look(28, s * 39, 6, 0, 0, s * 0.9)
        b.look(nf, -s * 3, 4, s * 5, 5, -s * 0.65)
    light((0.91, -1.93, 1.91), (0, -1, 1.2), 78, "ff6448", 0.72)
    light((-0.92, 0.05, 1.98), (0, -0.86, 1.22), 48, "ffe3ce", 0.72)
    t = at(14)
    camera(
        view((0, -0.83, 1.101), 1.14, 162, 5, 39),
        view((0.034, 0.723, 1.102), 1.77, 16, 4),
        *cut(t, view((0, -0.83, 1.163), 0.812, 196, 4, 47), view((0, 0.726, 1.061), 2.01, 3, 6)),
        stop=4,
    )
    S.fill(0.145)


def s09_years(nf):
    box(None, (0, 0, -0.055), (8, 5, 0.11), "slate")
    box(None, (0, 2, 0.31), (8, 0.13, 0.62), "teal")
    L.desk()
    a = seated("lead", 0.083, 0.61, -7)
    box(None, (0.12, -0.011, 0.773), (0.44, 0.248, 0.023), "steel", 0.007)
    for j in range(5):
        for k in range(13):
            box(None, (-0.073 + k * 0.032, 0.067 + j * 0.023, 0.788), (0.028, 0.019, 0.005), "ink", 0.001)
    box(None, (0.12, -0.14, 0.91), (0.446, 0.024, 0.287), "slate", 0.009, (0.27, 0, 0))
    for f in range(1, nf + 4, 4):
        a.look(f, 4 * sin(f * 0.22), 14 + 5 * cos(f * 0.23), 1, 6 + 0.81 * cos(f * 0.29))
        for s in (-1, 1):
            a.reach(
                s,
                f,
                (s * 0.137 + 0.028 * cos(f * 0.3), -0.371, 1.211 + 0.01 * sin(f * 0.41 + s)),
                (s * 0.229, -0.142, 1.1),
                (-1.33, s * 0.19, 0.2 * s),
            )
    P.stack((0.65, -0.037, 0.757), 24, 0.19, True)
    # 卓上カレンダーはページが反転するごとに休日の列がずれる。
    p = K.empty((-0.314, 0.087, 1.04))
    p.rotation_euler.z = -0.08
    box(p, (0, 0.059, -0.137), (0.285, 0.019, 0.292), "wine", 0.006, (0.38, 0, 0))
    for i in range(7):
        leaf = K.empty((0, -0.001 * i, 0), p)
        box(leaf, (0, 0, -0.129), (0.269, 0.003, 0.258), "paper", 0.001)
        b = S.Batch()
        b.box((0, -0.003, -0.038), (0.265, 0.003, 0.049), "wine" if i % 2 else "teal")
        for j in range(31):
            x, y = (j + i) % 7, (j + i) // 7
            for k in range(2):
                b.box(
                    (-0.109 + x * 0.035 + k * 0.008, -0.003, -0.089 - y * 0.034),
                    (0.005, 0.002, 0.014 if (k + j) % 3 else 0.009),
                    "red" if x == 0 else "ink",
                )
        b.build("calendar", leaf)
        if i:
            f = fr(at(15) + 0.3 + 0.35 * (6 - i))
            K.key_rot(leaf, f - 5, (0, 0, 0))
            K.key_rot(leaf, f, (2.99, 0, 0))
            K.show(leaf, 1, f)
    for x in (-0.084, 0, 0.084):
        r = S.ring(p, (0, 0, 0), 0.022, 0.003, "steel")
        r.location.x = x
        r.rotation_euler.y = pi / 2
    for x in (-1.63, -0.72, 0.81, 1.52):
        box(None, (x, 2, 2), (0.061, 0.067, 5), "steel")
    back = K.mat("time", (0.18, 0.3, 0.5), emit=(0.46, 0.712, 1), emit_strength=1)
    box(None, (0, 8.21, 3), (38, 0.021, 29), back)
    towers = S.Batch()
    for i in range(-6, 7):
        h = 1.5 + 0.53 * sin(9 * i) + 0.29 * cos(13 * i)
        towers.box((i * 0.82, 5.1, h - 1.5), (0.734, 1.3, 3), "slate")
        for j in range(6):
            for k in range(4):
                towers.box(
                    (i * 0.82 - 0.243 + 0.161 * k, 4.438, h - 0.12 - j * 0.177),
                    (0.107, 0.024, 0.088),
                    "lamp" if (i + j * 7 + k * 3) % 8 == 0 else "glass",
                )
    towers.build("office")
    lamp = light((-1, 1.7, 2.28), (0, 0, 1), 150, "c3e3ff", 2)
    light((1.12, 1.28, 1.83), (0, 0.55, 1.27), 47, "ff5b36", 0.63)
    light((0.36, -0.69, 1.64), (0, 0.5, 0.94), 25, "ffd39c", 0.63)
    strength = back.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f in range(1, nf + 2, 3):
        day = (0.5 + 0.5 * cos((f - 1) * tau / 22)) ** 2
        lamp.data.energy = 6 + day * 240
        lamp.data.keyframe_insert("energy", frame=f)
        strength.default_value = 0.013 + day * 2
        strength.keyframe_insert("default_value", frame=f)
    camera(view((-0.031, 0.27, 0.903), 1.76, -19, 8), view((-0.116, 0.224, 0.891), 1.365, -3, 5), stop=12)
    S.fill(0.091)


def dinner():
    L.room(True)
    light((-0.81, 1.54, 1.85), (0, 0.57, 1.25), 42, "ff633d", 0.6)
    L.desk((0, 0, 0.72), 1.32, 0.877)
    P.meal()
    a = seated("home", 0.061, 0.617, -28)
    w = seated("wife", -0.784, -0.028, 100)
    child = seated("child", 0.782, -0.04, -97)
    child.root.location.z += 0.222
    for person in (w, child):
        for side in (-1, 1):
            person.reach(
                side, 1, (side * 0.14, -0.258, 0.98), (side * 0.227, -0.035, 1.05), (-1.1, 0.24 * side, 0)
            )
    return a, w, child


def s10_family(nf):
    a, w, c = dinner()
    for i, b in enumerate((a, w, c)):
        for f in range(1, nf + 5, 4):
            b.expression(1, f, max(0, sin(f * 0.54 + i * 1.3)) * 0.68)
            b.expression(0, f, 0.47 + 0.24 * sin(0.17 * f + i))
    a.look(1, -21, 5)
    a.look(32, 9, 11)
    a.look(nf, 68, 7)
    a.reach(1, 17, (0.157, -0.342, 1.237), (0.249, -0.171, 1.086), (-2.15, 0.24, -0.23))
    a.reach(1, 39, (0.153, -0.418, 1.164), (0.22, -0.166, 1.117), (-1.47, 0.21, 0))
    c.look(1, 10, 3)
    c.look(nf, -36, -12, 6)
    w.look(1, -21, 6)
    w.look(nf, 27, -4, -5)
    camera(
        view((0, 0.096, 1.025), 3.72, -4, 15, 43),
        view((0.398, 0.286, 1.017), 1.997, 13, 8, 48),
        (at(17), *view((0.028, 0.17, 0.999), 3.56, 6, 12, 43)),
    )
    S.fill(0.167)


def s11_secret(nf):
    a, w, c = dinner()
    a.look(1, 17, 1)
    a.look(9, 37, 6, -3)
    a.look(18, 27, 1, 4)
    a.expression(2, 24, 0)
    a.expression(0, 1, 0.05)
    a.expression(0, 15, 1)
    w.look(1, 21, -3)
    c.look(1, -32, -9)
    # 食卓に向いた玄関。戸の縁が画面を横切る。
    door = K.empty((-0.49, -2.37, 0))
    box(door, (0.49, 0, 1.1), (0.98, 0.09, 2.2), "walnut", 0.013)
    for j in range(8):
        box(door, (0.055 + j * 0.12, -0.043, 1.1), (0.104, 0.012, 2.16), "wood", 0.006)
    box(door, (0.841, -0.073, 1.076), (0.117, 0.054, 0.315), "brass", 0.011)
    box(door, (0.772, -0.13, 1.08), (0.243, 0.052, 0.051), "gold", 0.013)
    for s in (-1, 1):
        box(None, (s * 1.018, -2.37, 1.2), (1.06, 0.143, 2.4), "plaster")
    light((0.8, -2.99, 1.83), (0, -2, 1.2), 13, "ffcf9c", 0.54)
    K.key_rot(door, 20, (0, 0, 1.41))
    K.key_rot(door, 35, (0, 0, 0))
    camera(
        view((0.013, 0.528, 1.218), 0.71, 7, 4, 67),
        view((0.236, -2.429, 1.066), 0.982, -13, 4),
        *cut(0.757, view((0.01, 0.538, 1.232), 0.553, -3, 1), view((0, -2.28, 1.063), 2.35, 5, 1)),
    )
    S.fill(0.132)


def night():
    L.city()
    box(None, (0, 0, -0.041), (22, 21, 0.08), "steel")
    for side in (-1, 1):
        for i in range(8):
            x = 3.186 * side
            y = i * 1.5 - 7
            box(None, (x, y, 2.1), (1.39, 1.47, 4.2), "ink")
            box(None, (2.48 * side, y, 1.6), (0.09, 1.25, 2.73), "glass")
            m = ("neon", "lamp", "signal", "ice")[(i + side) % 4]
            box(None, (2.34 * side, y, 2.9), (0.26, 0.31, 1.76), m, 0.024)
            box(None, (2.4 * side, y, 0.231), (0.066, 1.49, 0.041), m)
    for i in range(17):
        x = (i - 8) * 0.306
        for k in range(4):
            box(
                None,
                (x, 3.712, 1.51 + 0.258 * k),
                (0.161, 0.04, 0.069),
                ("lamp", "teal", "neon", "glass", "steel", "wine", "glass")[(i * 5 + k) % 7],
            )
    for i in range(7):
        box(
            None,
            (-2.32 + 0.77 * i, 3.84, 2.9 + 0.44 * cos(i * 3)),
            (0.23, 0.21, 0.217),
            ("neon", "lamp", "signal")[i % 3],
            0.029,
        )
    light((0.56, -1.16, 2.26), (0, 0, 1.52), 24, "ffdfd1", 0.82)
    light((-1.3, -0.9, 2.64), (0, 0, 1.4), 95, "6db0ff", 1.45)
    light((1.4, 1.25, 2.05), (0, 0, 1.2), 136, "ff2516", 1.52)


def s12_contact(nf):
    night()
    a = Actor(grips={1: True})
    t = at(20)
    a.look(1, 8, 21)
    a.look(fr(0.76), 12, 2, 5)
    a.look(fr(t), -11, 6, 6)
    wrist = a.reach(1, 1, (0.163, -0.347, 1.31), (0.235, -0.164, 1.078), (-2.4, 0.11, 0.3))
    a.reach(1, fr(0.74), (0.139, -0.091, 1.49), (0.286, -0.271, 1.265), (-2.81, 0.165, 0.09))
    phone = K.empty((-0.041, -0.009, -0.084), wrist)
    box(phone, (0, 0, 0), (0.015, 0.079, 0.158), "black", 0.007, (0.34, 0, 0))
    box(phone, (-0.008, 0, 0), (0.002, 0.068, 0.147), "neon", 0.001, (0.34, 0, 0))
    for z in (-0.057, -0.033):
        ball(phone, (0.009, -0.007, z), (0.003, 0.009, 0.009), "steel")
    b = Actor("masked", 1.3, 1.61, -17)
    b.look(1, -22, 19)
    b.look(fr(t), -11, 14)
    b.look(nf, -9, 3)
    box(None, (1.21, 1.209, 1.286), (0.621, 0.063, 0.397), "black", 0.023)
    box(None, (1.21, 1.169, 1.286), (0.567, 0.01, 0.344), "teal")
    for i in range(7):
        box(None, (1.22, 1.16, 1.15 + 0.042 * i), (0.508, 0.002, 0.002), "slate")
    trace = line(
        None,
        [
            (0.114, -0.178, 1.61),
            (0.456, -0.279, 1.63),
            (0.579, -0.195, 1.497),
            (0.789, 0.953, 1.395),
            (1.11, 1.145, 1.395),
            (1.23, 1.145, 1.258),
            (1.383, 1.145, 1.258),
        ],
        0.006,
        "signal",
    )
    K.grow_line(trace, fr(t) - 17, fr(t) + 7)
    box(None, (1.21, 1.249, 0.876), (0.055, 0.054, 0.499), "steel")
    box(None, (1.21, 1.249, 0.87), (1.11, 0.519, 0.066), "ink")
    light((1.43, 0.91, 1.25), (1.33, 1.6, 1.66), 32, "ff220e", 0.5)
    camera(
        view((0.03, -0.164, 1.452), 1.15, 38, 7),
        view((1.215, 1.4, 1.362), 1.31, 12, 1),
        (0.78, *view((0.057, -0.124, 1.515), 0.746, 42, 2)),
        (t - 0.337, *view((0.13, -0.129, 1.53), 0.95, 27, 3)),
        (t + 0.07, *view((1.11, 1.27, 1.422), 1.718, -7, 6)),
        stop=4,
    )
    S.fill(0.119)


def s13_signal(nf):
    L.sky()
    box(None, (0, 0, 0), (18, 18, 0.045), "moss")
    box(None, (0, -1, 0.026), (7, 2.7, 0.018), "concrete")
    for i in range(15):
        x = i * 0.65 - 4.5
        cyl(None, (x, 1.6 + 0.41 * cos(i), 0), 0.091, 3, "walnut", 0.06)
        for k in range(3):
            ball(
                None,
                (x + 0.42 * sin(k), 2.473, 2.7 + k * 0.517),
                (0.76, 0.61, 0.66),
                "pine" if k % 2 else "moss",
                n=14,
            )
        for j in range(27):
            ball(
                None,
                (x + 0.41 * sin(j), 1.611 + 0.43 * cos(j), 0.18 + 0.106 * cos(i + j)),
                (0.156, 0.106, 0.15),
                "pine" if j % 2 else "moss",
                n=8,
            )
    for s in (-1, 1):
        box(None, (s * 0.71, 0, 0.24), (0.069, 0.392, 0.42), "steel", 0.021)
        box(None, (s * 0.71, 0.276, 0.74), (0.063, 0.054, 0.612), "ink", 0.01, (-0.1, 0, 0))
    for k in range(5):
        box(None, (0, (k - 2) * 0.112, 0.459), (1.787, 0.102, 0.055), "oak", 0.012)
        if k < 3:
            box(
                None,
                (0, 0.221 + 0.018 * k, 0.649 + k * 0.133),
                (1.787, 0.048, 0.12),
                "wood",
                0.01,
                (-0.1, 0, 0),
            )
    q = P.paper_fold()
    pen = P.pen(q, (0.06, 0.026, 0.017), 0.04)
    # 画面の外からペンを置き、手だけを引く。
    fingers = K.empty(parent=q)
    make_hand(fingers, -1, "c58a68", False)
    fingers.rotation_euler = (0, 1.54, 0)
    cyl(fingers, (0, 0, -0.011), 0.041, 0.05, "white")
    cyl(fingers, (0, 0, 0.013), 0.054, 0.51, "navy", 0.072)
    for f, x, y, z, r in [
        (1, 0.31, 0, 0.016, 1.4),
        (fr(at(21) + 0.4), 0.134, 0.016, 0.026, 0.73),
        (fr(at(21) + 0.7), 0.059, 0.034, 0.016, 0.32),
        (fr(at(21) + 1), 0.073, 0.038, 0.016, 0.03),
    ]:
        K.key_loc(pen, f, (x, y, z))
        K.key_rot(pen, f, (0, 0, r))
        K.key_loc(fingers, f, (x + 0.149, y + 0.012, z + 0.051))
    K.key_loc(fingers, fr(at(21) + 1.29), (0.55, 0.03, 0.169))
    light((-0.4, -1, 2), (0, 0, 0.5), 26, "ffdda2", 1.3)
    camera(
        view((0, 0, 0.341), 2.27, -22, 29, 44),
        view((0.009, -0.078, 0.493), 0.659, 12, 64, 59),
        (at(21) + 0.66, *view((0.082, -0.01, 0.482), 0.88, 0, 54)),
        stop=10,
    )
    S.fill(0.258)


def s13b_face(nf):
    night()
    t = at(23)
    a = Actor()
    a.look(1, -17, 5)
    a.look(fr(t) - 10, 8, -6)
    K.show(a.root, 1, fr(t))
    # 赤い四隅と走査線
    frame = K.empty((0, -0.218, 1.632))
    for x in (-1, 1):
        for z in (-1, 1):
            line(
                frame,
                [(x * 0.069, 0, z * 0.146), (x * 0.114, 0, z * 0.146), (x * 0.114, 0, z * 0.103)],
                0.0031,
                "signal",
            )
    sweep = box(frame, (0, 0, 0), (0.218, 0.003, 0.002), "signal")
    K.key_loc(sweep, 6, (0, 0, 0.139))
    K.key_loc(sweep, 43, (0, 0, -0.139))
    K.key_scale(frame, 1, (1.64, 1, 1.37))
    K.key_scale(frame, 17, 1)
    K.show(frame, 1, fr(t))
    # 切り替え後は私服で奥へ。行き交う人の肩で顔が順に隠れる。
    for j in range(18):
        if j == 0:
            kind, x, y, direction, coat = "plain", 0.058, -0.81, 180, None
        else:
            i = j - 1
            x = (-1.86, -1.239, -0.648, 0.681, 1.28, 1.91)[i % 6]
            direction = 180 if i % 6 in (0, 3, 4) else 0
            y = (i // 6) * 1.61 + (-2.96 if direction == 180 else 1.86)
            kind = ("partner", "junior", "local", "wife", "home")[i % 5]
            coat = ("coal", "olive", "wine", "slate", "khaki", "teal", "midnight")[i % 7]
        b = Actor(kind, x, y, direction, detail=j == 0, coat=coat)
        b.walk(nf, 3.72 if j else 2.68, phase=0.21 * j)
        if j == 0:
            b.look(fr(t), -59, 2)
            b.look(fr(t) + 17, -17, 5)
            b.look(nf, 0, 7)
        # walk の位置キーを保ったまま非表示にする
        K.show(b.root, fr(t))
    light((0, -1.89, 2), (0, 0, 1.4), 35, "e6f1ff", 0.93)
    camera(
        view((0, -0.164, 1.534), 0.967, 0, 3, 64),
        view((0, 1.57, 1.27), 4.48, 0, 14, 46),
        *cut(t, view((0, -0.147, 1.563), 0.563, 0, 4, 64), view((0.048, 0.514, 1.344), 1.935, -3, 6, 45)),
        stop=4.5,
    )
    S.fill(0.118)


def s14_alone(nf):
    L.town(nf)
    light((-1.84, 1.84, 2.53), (0, -0.52, 1.46), 287, "ff6334", 1.22)
    light((1.81, 2.1, 3.17), (0, 0, 1.34), 245, "ffcb85", 1.92)
    a = Actor("lead", -0.21, -1.73, 180)
    a.walk(fr(at(24) + 0.96), 1.196, stop=True)
    a.look(1, 10, 3)
    a.look(nf, -11, -3)
    camera(view((-0.071, 0.02, 1.426), 3.97, -10, 3, 39), view((0.036, 0.209, 1.566), 3.11, 10, 1, 44))
    S.fill(0.28, 63)


def team(nf, distance):
    for i, kind in enumerate(("senior", "lead", "partner", "junior")):
        a = Actor(kind, (i - 1.5) * 0.665, (-0.26, 0.16, -0.03, -0.43)[i] - 1.25, 180, detail=False)
        a.walk(nf, distance, period=34 + i, phase=i * 0.31)
        a.look(1, 13 if i == 0 else -6, 2)
        a.look(nf, -4, 1)


def s15_team(nf):
    L.town(nf)
    light((-1.84, 1.84, 2.53), (0, -0.52, 1.46), 287, "ff6334", 1.22)
    light((1.81, 2.1, 3.17), (0, 0, 1.34), 245, "ffcb85", 1.92)
    team(nf, 2.216)
    camera(view((0, -1.29, 1.18), 5.27, -6, 9, 44), view((0, 0.81, 1.391), 4.94, 3, 3, 47))
    S.fill(0.31, 69)


def s16_money(nf):
    box(None, (0, 0, -0.053), (4, 4, 0.106), "walnut")
    points = [(-0.12, 0.193), (0.12, 0.107), (-0.069, -0.033), (0.122, -0.162)]
    route = []
    for i, (x, y) in enumerate(points):
        cash = P.money(None, (x, y, 0.007))
        cash.rotation_euler.z = 0.17 * (-1) ** i
        K.key_loc(cash, 1, (x - 0.17, y, 0.007))
        K.key_loc(cash, fr(0.55 + 0.18 * i), (x, y, 0.007))
        route.extend([(x - 0.05, y, 0.039), (x + 0.036, y, 0.039)])
    K.grow_line(line(None, route, 0.0028, "signal"), fr(0.61), fr(at(27) + 0.73))
    _bag, lid = P.case(None, (1.1, 0, 0.068), True)
    K.key_rot(lid, fr(at(28)), (0, -0.01, 0))
    K.key_rot(lid, fr(at(28) + 0.58), (-1.918, 0, 0))
    light((-0.41, -0.21, 0.49), (0, 0, 0), 11, "ffcd99", 0.28)
    light((1.54, -0.27, 0.5), (1, 0, 0), 19, "ffda9e", 0.41)
    light((0.75, 0.136, 0.62), (1, 0, 0), 18, "c7dcff", 0.46)
    camera(
        view((-0.156, -0.011, 0), 0.866, -13, 57),
        view((1.1, -0.095, 0.071), 0.985, -8, 63),
        (at(27), *view((0, -0.084, 0), 0.954, 2, 71)),
        *cut(at(28), view((0.042, -0.159, 0), 0.65, 13, 65), view((1.1, 0, 0.081), 1.11, 21, 49)),
        stop=13,
    )
    S.fill(0.083)


def s17_caught(nf):
    box(None, (0, 0, -0.05), (10, 10, 0.1), "concrete")
    box(None, (0, 2.37, 1.7), (9, 0.19, 3.4), "concrete")
    for k in range(14):
        box(None, (-3 + k * 0.48, 2.266, 1.6), (0.009, 0.01, 3.2), "ink")
    L.desk((0, 0, 0.72), 1.48, 0.795, "steel")
    a = seated("lead", 0, 0.6)
    a.look(1, -6, 21, 2, 12)
    a.look(fr(at(30)), 4, 33, -4, 16)
    a.look(nf, 1, 30, 0, 15)
    cyl(None, (0, 0.49, 2.19), 0.008, 1, "black")
    cyl(None, (0, 0.49, 2.003), 0.217, 0.217, "black", 0.064)
    cyl(None, (0, 0.49, 2), 0.202, 0.009, "ice")
    light((0, 0.87, 1.94), (0, 0.14, 0.69), 104, "bce1ec", 0.132, "SPOT", 65)
    light((-0.95, 1.39, 1.48), (0, 0, 1), 18, "7eabbf", 0.42)
    light((0.88, 1.19, 1.54), (0, 0.52, 1.26), 12, "ff3c24", 0.36)
    light((1.44, 1.71, 1.17), (0, 2, 1.5), 14, "ff421e", 1.1)
    for i in range(-3, 4):
        bar = cyl(None, (i * 0.48, -1.37, 0), 0.024, 3.4, "steel")
        K.key_loc(bar, fr(at(29)), (i * 0.48 + 3.5, -1.37, 0))
        K.key_loc(bar, fr(at(29) + 0.6), (i * 0.48 + 0.23, -1.37, 0))
    camera(
        view((0, 0.325, 1.082), 2.78, -9, 4, 45),
        view((0, 0.368, 1.028), 1.37, 0, 6, 62),
        (at(30), *view((0, 0.32, 1.132), 2.56, 0, 7, 46)),
        stop=2.8,
    )
    light((0.69, -0.43, 1.5), (0, 0, 0.7), 4, "769aae", 0.71)
    S.fill(0.036)


def s18_deny(nf):
    L.sky()
    box(None, (0, 2, 3), (19, 4, 6), "plaster")
    box(None, (0, -0.016, 1.75), (3, 0.09, 3.5), "glass")
    for i in (-3, -2, -1, 1, 2, 3):
        x = 1.98 * i
        cyl(None, (x, -1, 0.4), 0.393, 4.9, "pearl", 0.332)
        box(None, (x, -1, 5.21), (0.94, 0.96, 0.28), "plaster", 0.042)
        box(None, (x, -1, 0.55), (0.98, 0.98, 0.36), "plaster", 0.026)
    for i in range(5):
        box(None, (0, -1, 0.056 + i * 0.092), (18 - i * 0.18, 5 - i * 0.61, 0.112), "concrete")
    box(None, (0, -0.98, 5.64), (15, 2.2, 0.68), "pearl")
    box(None, (0, -1, 6.081), (15.6, 2.3, 0.231), "plaster")
    cyl(None, (0, -1, 6.12), 0.042, 3.44, "steel")
    L.flag(K.empty((0.803, -1, 8.41)))
    box(None, (0, 0, -0.18), (110, 12, 0.3), "concrete")
    box(None, (0, -8, -0.057), (3, 3, 0.111), "wood")
    P.stack((0, -8, 0), 9, 0.05)
    seal = P.seal(None, (0.011, -8.038, 0.03), 0.045)
    K.show(seal, fr(0.94))
    stamp = K.empty((0.011, -8.038, 0.28))
    cyl(stamp, (0, 0, 0), 0.051, 0.016, "red")
    cyl(stamp, (0, 0, 0.016), 0.054, 0.031, "brass", 0.032)
    cyl(stamp, (0, 0, 0.047), 0.026, 0.078, "walnut", 0.018)
    ball(stamp, (0, 0, 0.13), (0.036, 0.036, 0.029), "walnut")
    for t, h in [(0.57, 0.284), (0.95, 0.029), (1.053, 0.029), (1.39, 0.45)]:
        K.key_loc(stamp, fr(t), (0.011, -8.038, h))
    light((-0.22, -8.36, 0.39), (0, -8, 0), 7, "ffdeb1", 0.36)
    camera(
        view((0, -1, 4.62), 11.34, 14, 1, 44),
        view((0, -8.063, 0.031), 0.268, 5, 74),
        *cut(0.55, view((0, -1, 4.06), 10.51, 4, 1, 44), view((0, -8.043, 0.059), 0.472, -11, 53)),
        stop=12,
    )
    S.fill(0.214)


def s19_done(nf):
    L.desert(nf, True)
    team(nf, 3.72)
    camera(
        view((0, -1.49, 1.19), 5.31, -4, 1, 45),
        view((0, 2.43, 1.49), 7.28, -5, 2, 49),
        (at(33), *view((0, -0.31, 1.34), 5.66, -4, 1, 45)),
        stop=13,
    )
    S.fill(0.089, 51, True)


def s20_out(nf):
    # 引き出しの上で指を開き、勲章をフェルトの上に残す。
    L.room()
    L.desk((0, -0.653, 0.79), 1.43, 0.69, "walnut")
    a = seated("lead", -0.115, 0.212, 2)
    a.look(1, 26, 18, 1, 6)
    a.look(fr(at(35)), 29, 24, 1, 8)
    a.look(nf, 19, 36, -6, 13)
    a.reach(-1, 1, (-0.25, -0.02, 0.807))
    drawer = K.empty((0.149, -0.176, 0))
    box(drawer, (0, 0, 0.613), (0.445, 0.362, 0.027), "wood", 0.005)
    box(drawer, (0, 0, 0.63), (0.429, 0.351, 0.009), "wine")
    for s in (-1, 1):
        box(drawer, (s * 0.219, 0, 0.68), (0.018, 0.36, 0.15), "walnut", 0.004)
    box(drawer, (0, 0.182, 0.676), (0.464, 0.025, 0.159), "wood", 0.005)
    box(drawer, (0, 0.209, 0.698), (0.127, 0.034, 0.021), "brass", 0.007)
    award = P.medal()
    award.rotation_euler.z = -0.36
    for t, h in [(0, 0.992), (0.74, 0.897), (1.19, 0.695), (1.29, 0.644)]:
        K.key_loc(award, fr(t), (0.132, -0.174, h))
        a.reach(1, fr(t), (0.279, -0.235, h + 0.399), (0.336, -0.124, 1.114), (-1.57, -0.076, 0.08))
    a.reach(1, fr(1.48), (0.418, -0.046, 1.206), (0.33, -0.019, 1.118), (-1.427, 0, 0))
    for t, dy in [(1.91, 0), (2.59, -0.383), (2.84, -0.39)]:
        K.key_loc(drawer, fr(t), (0.149, -0.176 + dy, 0))
        K.key_loc(award, fr(t), (0.132, -0.174 + dy, 0.644))
        a.reach(1, fr(t), (0.253, -0.096 + dy, 1.08), (0.284, -0.012 + dy * 0.55, 1.14), (-1.18, 0, 0))
    cyl(None, (-0.49, -0.56, 0.829), 0.108, 0.026, "steel")
    cyl(None, (-0.49, -0.56, 0.85), 0.013, 0.392, "brass")
    cyl(None, (-0.49, -0.56, 1.18), 0.142, 0.132, "teal", 0.087)
    cyl(None, (-0.49, -0.56, 1.179), 0.134, 0.003, "lamp")
    light((-0.85, 1, 1.77), (-0.1, 0.21, 1.3), 36, "ff6645", 0.58)
    light((0.51, 0.014, 1.27), (0.13, -0.17, 0.66), 6, "ffce82", 0.203)
    light((-0.49, -0.51, 1.143), (-0.1, 0.17, 1), 4, "ffb974", 0.245)
    t = at(35)
    camera(
        view((-0.044, -0.097, 1.014), 2.58, 67, 15, 38),
        view((0.143, -0.235, 0.693), 0.69, 117, 38),
        *cut(
            t,
            view((-0.009, -0.102, 1.023), 2.29, 73, 14, 38),
            view((0.147, -0.197, 0.867), 0.468, 123, 54, 55),
        ),
        (1.46, *view((0.139, -0.161, 0.643), 0.413, 181, 71, 52)),
        (1.93, *view((0.139, -0.181, 0.623), 0.491, 173, 69, 54)),
        stop=10,
    )
    S.fill(0.053)


SCENES = {name: globals()[name] for name in TL.frames()}

if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", name, flush=True)
