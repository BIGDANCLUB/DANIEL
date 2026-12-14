"""第6話。python3 film.py 場面名 出力先 [step [first last]]"""

import itertools
import os
import sys
import time
from math import cos, radians, sin

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "..", "howto")]
sys.path.append(os.path.join(HERE, "..", "beppan"))
sys.path.append(os.path.join(HERE, "..", "hako"))
import kit as K
import optics
import stage as S
from atimeline import Timeline
from joinery import keys, move, size, turn
from kit import bpy, fr
from mathutils import Vector
from stage import ball, light

import players
import tavern
import vault
from coffer import Chest, pop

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
    globals()[name]()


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
        optics.finish(sc.render.filepath, f, SC.get("beams", []), False)
        os.replace(sc.render.filepath, dest)
        print("frame", fn, round(time.monotonic() - start, 2), flush=True)


def cut(t, a, b):
    return ((t - 0.034, *a), (t, *b))


def portrait(opened):
    reset({"name": "open" if opened else "closed", "nf": 1})
    c = Chest()
    if opened:
        c.open((0, 1.09))
        c.tongue.scale = (1, 1, 1)
    vault.room(treasure=True)
    S.fill(0.115)
    v = view((0, -0.07, 0.443 if opened else 0.34), 2.39, 23, 12, 60)
    camera(v, v, stop=8)


def row(stage, side=1.19):
    for x in [-side, side]:
        Chest(16, (x, 0.0, 0), real=True)
    return Chest(stage)


def setup(treasure=True, hall=False):
    vault.room(hall, treasure, SC["name"] == "s12_magic")
    if SC["name"] in {"s05_line", "s10_rumor", "s12_magic"}:
        vault.foreground()
    S.fill(0.065 if hall else 0.106)
    SC["beams"] = [
        (K.empty(), (-0.36, 0.06, 3.47), (0.06, -0.1, 0.12), 0.04, lambda t: 0.27 if hall else 0.078)
    ]


def s01_teeth():
    c = Chest(1)
    t = at(0) + 0.8
    c.open(
        (0, 0),
        (t - 0.28, 0),
        (t, 0.53),
        (t + 0.14, 0.34),
        (at(1), 0.4),
        (at(1) + 0.27, 0.73),
        (at(1) + 0.54, 0.43),
        (2.9, 0.49),
    )
    c.expose((0, 1))
    for jaw in (c.top, c.bottom):
        size(jaw, (t - 0.2, 0), (t - 0.13, (1, 0.72, 0.01)), (t, (1, 1, 1.21)), (t + 0.13, 1))
    setup(False)
    camera(view((0, 0, 0.315), 2.54, 32, 17), view((0, -0.13, 0.443), 1.95, 7, 6))


def s02_scary():
    c = Chest(2)
    c.open((0, 0.37), (0.77, 0.39), (1, 0.63), (1.28, 0.4), (2, 0.44))
    c.expose((0, 1))
    for i in range(2):
        p = players.boot()
        players.trousers(p)
        y = -0.76 - 0.26 * i
        # 片足を接地したままもう一方を踏み出し、爪先を返して逃げる。
        x = -0.58 + 0.45 * i
        step = 0.34 * i
        move(
            p,
            (step, (-1.17 + 0.28 * i, y, 0.003)),
            (step + 0.18, (x - 0.31, y, 0.089)),
            (step + 0.34, (x, y, 0)),
            (1.03 + 0.08 * i, (x, y, 0)),
            (1.24 + 0.08 * i, (x, y, 0.091)),
            (1.39 + 0.08 * i, (x - 0.063, y, 0)),
            (1.42 + 0.19 * (1 - i), (x - 0.063, y, 0)),
            (1.67 + 0.19 * (1 - i), (-0.99, y, 0.117)),
            (1.97 + 0.12 * (1 - i), (-1.66, y, 0)),
        )
        turn(
            p,
            (step, (-0.26, 0, -1.44)),
            (step + 0.34, (0, 0, -1.44)),
            (1.03 + 0.08 * i, (0, 0, -1.44)),
            (1.26 + 0.08 * i, (0, 0, -0.12)),
            (1.39 + 0.08 * i, (0, 0, 1.56)),
            (2.1, (0.46, 0, 1.56)),
        )
    setup(False)
    camera(
        view((-0.21, -0.35, 0.213), 3.09, 18, 7, 44), view((-0.06, -0.31, 0.202), 2.61, 15, 6, 44), stop=11
    )


def s03_hide():
    c = Chest(3)
    c.expose((0, 1), (0.45, 1), (1.09, 0))
    c.open((0, 0.52), (0.4, 0.64), (1.08, 0.45), (1.46, 0), (1.54, 0.026), (1.64, 0))
    setup(False)
    camera(
        view((0, -0.202, 0.512), 1.48, 31, 9),
        view((0, 0, 0.423), 2.59, 15, 9),
        (at(5) - 0.14, *view((0, 0, 0.423), 2.67, 18, 10)),
    )


def s04_alone():
    Chest(4)
    setup(False, True)
    camera(view((0, 0, 0.309), 3.45, 0, 11, 34), view((0, 0.5, 0.527), 6.71, 0, 7, 32), stop=12)


def s05_line():
    c = row(5)
    t = at(8) + 0.6
    move(
        c.root,
        (0, (0, 0.6, 2.9)),
        (t - 0.32, (0, 0.22, 1.52)),
        (t, (0, 0, 0)),
        (t + 0.1, (0, 0, 0.055)),
        (t + 0.22, (0, 0, 0)),
    )
    setup()
    camera(view((0, 0, 0.48), 6.82, 4, 15, 46), view((0, 0, 0.34), 4.94, -25, 14, 49))


def s06_lock():
    c = row(6)
    t = at(10) + 0.7
    pop(c.lock, t - 0.46, 0.46)
    move(c.lock, (t - 0.48, (0, -0.79, 0.298)), (t, (0, -0.314, 0.298)))
    turn(c.lock, (t - 0.44, (0, -0.8, 0)), (t, (0, 0, 0)))
    setup()
    camera(view((0, -0.11, 0.357), 2.29, -24, 14), view((0, -0.313, 0.312), 0.871, 6, 4, 61), stop=9)


def s07_still():
    c = row(7)
    t = at(12) + 0.3
    c.bottom.location.z = 0.334
    c.top.location.y = -0.146
    c.open(*[(i / 15, 0.049 * (1 - cos(i * 0.355))) for i in range(39)], (t, 0))
    # 落ち着いた後だけ天板に埃が溜まり、端から順に糸が延びる。
    # 上向きの板だけが灰色にくすむ。細かな凹凸で薄い粉の濃淡を出す。
    for m in bpy.data.materials:
        if not m.name.startswith("board.pine.x"):
            continue
        shader = S.Shader(m)
        geo = shader.node("NewGeometry").outputs
        up = shader.node("SeparateXYZ", geo["Normal"]).outputs[2]
        grit = shader.noise(geo["Position"], 116, 3)
        layer = shader.node("Math", up, grit, operation="MULTIPLY").outputs[0]
        amount = shader.node("MapRange", layer, 0.176, 0.546, 0.0, 0.0)
        keys(amount.inputs[4], "default_value", (t, 0), (t + 1.5, 0.94))
        color = shader.bs.inputs[0]
        shader.link(
            shader.mix(color.links[0].from_socket, (*S.rgb("aba395"), 1), amount.outputs[0], "MIX"), color
        )
    center = Vector((0.56, -0.308, 0.214))
    spokes = [
        Vector(p) - center
        for p in [
            (0.34, -0.33, 0.428),
            (0.457, -0.33, 0.612),
            (0.79, -0.32, 0.651),
            (1, -0.327, 0.42),
            (0.742, -0.32, 0.06),
            (0.64, -0.37, 0.011),
            (0.45, -0.48, 0.004),
            (0.39, -0.33, 0.203),
        ]
    ]

    def thread(pts, delay):
        o = S.line(None, pts, 0.00113, "pearl")
        keys(o.data, "bevel_factor_end", (t + delay, 0), (t + delay + 0.6, 1))

    for i, v in enumerate(spokes):
        thread([center, center + v], i * 0.068)
        w = spokes[(i + 1) % len(spokes)]
        for j in range(1, 7):
            a = j * 0.131
            thread([center + a * v, center + 0.42 * a * (v + w), center + a * w], 0.49 + j * 0.106)
    setup()
    camera(view((0, -0.05, 0.394), 2.26, 38, 10), view((0.216, -0.14, 0.392), 1.87, 14, 18))


def s08_kick():
    c = Chest(8)
    t = at(13) + 1.2
    pop(c.base, at(14) + 0.21)
    p = players.boot()
    players.trousers(p)
    move(
        p,
        (0, (0, -1.24, 0)),
        (0.54, (0, -0.873, 0.01)),
        (t - 0.21, (0, -1.05, 0.15)),
        (t, (0, -0.546, 0.194)),
        (t + 0.11, (0, -0.664, 0.164)),
        (t + 0.48, (0, -0.885, 0)),
        (3.52, (0, -0.99, 0.101)),
        (3.72, (0, -0.55, 0.203)),
        (3.89, (0, -0.69, 0.11)),
        (4.4, (0, -1.31, 0)),
    )
    turn(
        p,
        (0, (0, 0, 0)),
        (t - 0.25, (-0.18, 0, 0)),
        (t, (0.33, 0, 0)),
        (t + 0.41, (0, 0, 0)),
        (3.5, (0, 0, 0)),
        (3.72, (0.35, 0, 0)),
        (4, (0, 0, 0)),
    )
    setup()
    camera(
        view((0, -0.31, 0.281), 2.76, 64, 5, 43),
        view((0, -0.22, 0.174), 2.19, 49, 5),
        (t, *view((0, -0.293, 0.269), 2.32, 65, 5)),
        stop=9,
    )


def s09_iron():
    c = row(9)
    t = at(15)
    tip = K.empty()
    S.mesh(
        tip,
        [
            (0, 0, 0),
            (-0.055, -0.18, 0),
            (0, -0.18, 0.022),
            (0.055, -0.18, 0),
            (0, -0.18, -0.022),
            (-0.05, -1, 0),
            (0, -1, 0.024),
            (0.05, -1, 0),
            (0, -1, -0.024),
        ],
        [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 8, 4), (4, 8, 5, 1)],
        "chrome",
        False,
    )
    tip.rotation_euler = (-0.41, 0.25, -0.92)
    move(
        tip,
        *[
            (t + dt, (-0.122 - d, -0.30 - d * 0.74, 0.489 + d * 0.54))
            for dt, d in [(0, 0.61), (0.34, 0.22), (0.5, 0), (0.66, 0.15), (0.8, 0), (1, 0.321), (1.34, 1.37)]
        ],
    )
    c.open(
        *[
            (t + dt, a)
            for dt, a in [
                (0.5, 0),
                (0.57, 0.155),
                (0.72, 0),
                (0.8, 0),
                (0.87, 0.239),
                (1.04, 0),
                (1.12, 0.068),
                (1.22, 0),
            ]
        ]
    )
    for i, part in enumerate([*c.corners, c.rim, c.cap]):
        pop(part, at(16) + 0.19 + 0.133 * i)
    setup()
    camera(view((-0.119, -0.255, 0.451), 1.48, -32, 16), view((0, 0, 0.345), 2.39, -23, 14), stop=10)


def s10_rumor():
    t = at(19)
    row(10)
    tavern.square(t + 0.295)
    setup()
    camera(
        view((0, 0, 0.319), 4.1, 24, 17, 45),
        view((19.97, 0, 1.831), 2.81, 4, 5, 44),
        *cut(t, view((0, 0, 0.503), 7.37, -3, 10, 41), view((20.469, 0, 1.702), 4.86, -10, 2, 38)),
        stop=8,
    )


def s11_book():
    t = at(21)
    tavern.square(t, True)
    hip, body, hood, _skirt, _feet = players.wizard((19.625, -0.913, 0.89))
    stick = players.staff()
    stick.location = (19.977, -0.45, 0.01)
    turn(
        hood,
        (0, (0, 0, 0.21)),
        (t - 0.26, (0.07, 0, 0.38)),
        (t + 0.46, (0.36, 0, -0.47)),
        (t + 0.69, (0.22, 0, -0.62)),
        (t + 1.24, (0.33, 0, -0.57)),
    )
    turn(body, (0, (0, 0, 0.11)), (t, (0, 0, 0.15)), (t + 0.67, (-0.081, 0, -0.207)))
    move(
        hip,
        (t, (19.625, -0.913, 0.89)),
        (t + 0.61, (19.665, -0.851, 0.953)),
        (t + 0.88, (19.696, -0.862, 0.89)),
    )
    S.fill(0.12)
    camera(view((19.946, -0.38, 1.49), 3.62, 7, 4, 46), view((20.068, -0.21, 1.813), 1.97, 2, 4, 54), stop=12)


def spell(x, t, uncertain=False):
    from math import tau

    p = K.empty((x, 0, 0.66))
    mint = S.rgb("23ff76")
    amber = S.rgb("ffac35")
    power = light((x, -0.466, 0.836), (x, 0, 0.39), 1, kind="POINT")
    power.data.shadow_soft_size = 0.34
    mat = K.glow("doubt" if uncertain else "truth", mint, 4)
    emission = mat.node_tree.nodes["Emission"].inputs[0]
    for j in range(26):
        u = t + j * 0.182
        tint = amber if uncertain and (j % 4 in [1, 2] or j > 19) else mint
        power.data.color = tint
        power.data.keyframe_insert("color", frame=fr(u))
        emission.default_value = (*tint, 1)
        emission.keyframe_insert("default_value", frame=fr(u))
        power.data.energy = (24 + 12 * sin(j * 2) if uncertain else 108 + 13 * cos(j)) if j else 0
        power.data.keyframe_insert("energy", frame=fr(u))
    for r in [0.574, 0.642]:
        S.ring(p, (0, 0, 0), r, 0.005, mat)
    for i in range(32):
        a = tau * i / 32
        S.line(
            p,
            [(r * cos(a + b), r * sin(a + b), 0) for r, b in [(0.578, -0.052), (0.641, 0), (0.578, 0.052)]],
            0.0038,
            mat,
        )
        if i % 2 == 0:
            ball(p, (0.53 * cos(a), 0.53 * sin(a), 0.11 * sin(i * 7)), (0.009,) * 3, mat, n=8)
    size(p, (t, 0), (t + 0.38, 1.1), (t + 0.58, 1))
    move(
        p,
        *[
            (
                t + 0.19 * j,
                (
                    x,
                    0,
                    (
                        0.82 - 0.597 * min(1, j / 5) + 0.105 * sin(j * 1.97)
                        if uncertain
                        else 0.81 - 0.694 * min(1, j / 6)
                    ),
                ),
            )
            for j in range(26)
        ],
    )
    turn(
        p,
        *[
            (
                t + 0.19 * j,
                (0.17 * sin(j * 2) if uncertain else 0, 0.18 * cos(j) if uncertain else 0, j * 0.25),
            )
            for j in range(26)
        ],
    )
    if not uncertain:
        floor_ring = S.ring(None, (x, 0, 0.027), 0.59, 0.009, mat)
        size(floor_ring, (t, 0), (t + 0.45, 1))
        disc = light((x, 0.28, 1.25), (x, 0, 0.25), 0, "39ff85", 0.4)
        keys(disc.data, "energy", (t, 0), (t + 0.71, 112))
    return mat


def s12_magic():
    row(12)
    t = at(22) + 0.8
    hip, body, _hood, _skirt, _feet = players.wizard((-0.995, -1.41, 0.893))
    hip.rotation_euler.z = -0.267
    stick = players.staff()
    move(
        stick, (0, (-0.616, -1.134, 0.018)), (t, (-0.653, -1.347, 0.478)), (t + 0.43, (-0.674, -1.503, 0.328))
    )
    turn(stick, (0, (0, 0.055, 0)), (t, (-0.453, 0.203, 0)), (t + 0.5, (-0.85, 0.12, 0)))
    turn(body, (0, (0, 0, 0)), (t, (-0.129, 0, 0.147)), (t + 0.5, (-0.238, 0, 0)))
    for i, x in enumerate([-1.19, 1.19, 0]):
        spell(x, t + 0.341 * i, i == 2)
    move(hip, (t + 0.35, (-0.995, -1.41, 0.893)), (t + 1.9, (-1.48, -1.51, 0.893)))
    move(stick, (t + 0.5, (-0.674, -1.503, 0.328)), (t + 2.05, (-1.159, -1.603, 0.328)))
    setup()
    camera(
        view((-0.128, -0.495, 0.768), 5.57, 11, 18, 46),
        view((0, 0, 0.436), 6.76, 9, 23, 48),
        (t + 1.14, *view((0, -0.31, 0.57), 6.95, 8, 23, 46)),
        stop=11,
    )


def s13_bet():
    row(13)
    t = at(24) + 0.4
    spell(0, -0.986, True)
    data = bpy.data.curves.new("one", "FONT")
    data.body = "1%"
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = 0.18
    data.extrude = 0.003
    data.bevel_depth = 0.002
    data.materials.append(K.glow("chance", S.rgb("ffdc72"), 4))
    text = bpy.data.objects.new("chance", data)
    bpy.context.collection.objects.link(text)
    turn(text, *[(0.12 * i, (1.38, 0.079 * sin(2 * i), 0.18)) for i in range(18)])
    move(text, *[(0.12 * i, (0, 0, 0.89 + 0.019 * cos(i))) for i in range(18)])
    pop(text, t - 0.19, 0.19)
    setup()
    camera(view((0, 0, 0.481), 2.83, 19, 15), view((0, 0, 0.492), 2.14, 4, 9))


def s14_grab():
    c = Chest(14)
    t = at(25)
    u = at(26) + 0.8
    c.open(
        (0, 1.31),
        (t + 0.54, 1.31),
        (t + 0.706, 0.28),
        (t + 1, 0.36),
        (t + 1.31, 0.59),
        (t + 1.52, 0.201),
        (t + 1.82, 0.41),
        (u - 0.277, 0.59),
        (u, 1.16),
        (u + 0.3, 0.96),
        (u + 1.1, 1.06),
    )
    hat = K.empty()
    S.loft(
        hat,
        [
            (0, 0, 0),
            (0.01, 0.257, 0.245),
            (0.034, 0.248, 0.246),
            (0.028, 0.152, 0.156),
            (0.187, 0.152, 0.148),
            (0.252, 0.123, 0.124),
            (0.25, 0, 0),
        ],
        "olive",
        0.053,
    )
    S.cyl(hat, (0, 0, 0.046), 0.155, 0.053, "leather")
    S.ring(hat, (0, 0, 0.089), 0.156, 0.006, "brass")
    S.line(hat, [(0.14, 0, 0.061), (0.191, -0.019, 0.198), (0.236, -0.072, 0.31)], 0.005, "gold")
    ball(hat, (0.207, -0.043, 0.243), (0.031, 0.014, 0.108), "d67632", (0.307, 0.351, 0))
    hand = players.glove(hat)
    hand.location = (0.185, -0.145, 0.035)
    hand.rotation_euler.z = 0.43
    S.cyl(hat, (0.192, -0.188, 0.036), 0.049, 2.23, "walnut", 0.098, (1.55, 0, 0.089))
    S.cyl(hat, (0.195, -0.219, 0.038), 0.058, 0.065, "leather", 0.062, (1.55, 0, 0.089))
    turn(
        hat,
        (0, (-0.95, 0, 0.024)),
        (t + 0.5, (-0.36, -0.12, 0)),
        (t + 1.02, (-0.46, -0.21, 0)),
        (t + 1.5, (-1.05, 0.27, -0.25)),
    )
    move(
        hat,
        (0, (-0.11, -0.876, 0.782)),
        (t + 0.531, (0, -0.166, 0.452)),
        (t + 0.776, (0, -0.166, 0.386)),
        (t + 1.051, (0, -0.206, 0.411)),
        (t + 1.383, (-0.07, -0.692, 0.731)),
        (t + 1.715, (-0.32, -1.7, 1.47)),
    )
    size(
        c.tongue,
        (u - 0.43, 0),
        (u - 0.214, (0.84, 0.325, 0.47)),
        (u, (1, 1.14, 1)),
        (u + 0.24, 1),
        (u + 0.67, (1, 0.92, 1)),
        (u + 1.1, (1, 1, 1)),
    )
    turn(c.tongue, *[(u + 0.13 * j, (0.081 * sin(j * 1.21), 0, 0.145 * sin(j * 1.24))) for j in range(10)])
    setup()
    camera(view((0, -0.235, 0.584), 2.77, 54, 14, 47), view((-0.065, -0.147, 0.413), 2.56, 23, 11), stop=9)


def s15_done():
    c = row(15)
    c.open((0, 0.91), (at(28) - 0.084, 0.92), (at(28) + 0.19, 0), (at(28) + 0.25, 0.042), (at(28) + 0.35, 0))
    size(c.tongue, (0, 1), (at(28) - 0.04, (0.87, 0.229, 0.62)), (at(28) + 0.11, (0.78, 0.044, 0.069)))
    setup()
    camera(view((-0.04, -0.139, 0.413), 2.48, 24, 14), view((0, 0, 0.414), 3.51, -25, 9))


def s16_out():
    c = Chest(16)
    t = at(30) + 0.3
    hip, body, hood, skirt, feet = players.wizard((0, -0.781, 0.89))
    # 腰を支点におじぎ → 胴が箱に隠れるところで膝から下を跳ね上げる。
    move(
        hip,
        (0, (0, -0.781, 0.89)),
        (0.19, (0, -0.781, 0.957)),
        (0.34, (0, -0.771, 0.899)),
        (t - 0.23, (0, -0.694, 0.837)),
        (t, (0, -0.51, 0.768)),
        (t + 0.25, (0, -0.248, 0.628)),
        (t + 0.46, (0, -0.172, 0.634)),
    )
    turn(
        body,
        (0, (-0.49, 0, 0)),
        (0.18, (-0.361, 0, 0.159)),
        (0.31, (-0.586, 0, -0.051)),
        (t - 0.24, (-1.46, 0, 0)),
        (t, (-2.05, 0, 0)),
        (t + 0.31, (-2.79, 0, 0)),
    )
    turn(hood, (0, (-0.48, 0, 0)), (0.18, (-0.16, 0, 0)), (0.36, (-0.54, 0, 0)), (t, (-0.11, 0, 0)))
    size(body, (t, 1), (t + 0.21, (0.82, 0.8, 0.6)), (t + 0.41, (0.69, 0.65, 0.426)))
    for sleeve in body.children:
        if sleeve.name.startswith("sleeve"):
            turn(
                sleeve,
                (t - 0.315, tuple(sleeve.rotation_euler)),
                (t - 0.08, (1.51, 0, 0)),
                (t + 0.156, (2.85, 0, 0)),
            )
    c.open(
        (0, 0),
        (0.17, 0.019),
        (t - 0.24, 1.33),
        (t - 0.11, 1.35),
        (t, 0.46),
        (t + 0.09, 0.75),
        (t + 0.21, 0.514),
        (t + 0.41, 0.61),
    )
    size(
        c.tongue,
        (0, (0.7, 0.045, 0.075)),
        (t - 0.34, (0.7, 0.19, 0.41)),
        (t - 0.12, (1, 0.647, 1)),
        (t + 0.14, (1, 0.28, 0.28)),
        (t + 0.26, (1, 0.05, 0.08)),
    )
    turn(
        skirt,
        (0, (0, 0, 0)),
        (t - 0.25, (-0.145, 0, 0)),
        (t, (-0.68, 0, 0)),
        (t + 0.24, (-1.94, 0, 0)),
        *[
            (t + 0.433 + 0.1 * i, (-2.35 + 0.126 * sin(1.83 * i), 0.106 * cos(1.67 * i), 0.093 * sin(i)))
            for i in range(35)
        ],
    )
    for i, knee in enumerate(feet):
        s = 1 - 2 * i
        turn(
            knee,
            (0, (0, 0, 0)),
            (t - 0.12, (0, 0, 0)),
            (t, (0.361 * s, 0, 0)),
            (t + 0.267, (-0.53 * s, 0, 0)),
            *[
                (
                    t + 0.43 + j * 0.09,
                    (-0.16 + 0.686 * s * cos(1.573 * j), s * (0.21 + 0.123 * sin(j)), s * 0.161),
                )
                for j in range(40)
            ],
        )
    stick = players.staff()
    move(
        stick,
        (0, (0.304, -0.53, 0.004)),
        (t, (0.329, -0.55, 0.014)),
        (t + 0.526, (0.548, -1.358, 0.047)),
        (t + 0.68, (0.58, -1.37, 0.084)),
        (t + 0.862, (0.61, -1.387, 0.052)),
        (t + 1.75, (0.672, -1.441, 0.028)),
        (t + 2.57, (0.693, -1.48, 0.026)),
    )
    turn(
        stick,
        (0, (0, 0.05, 0)),
        (t, (-0.237, 0.138, 0)),
        (t + 0.29, (-0.63, 0.106, 0)),
        (t + 0.536, (-1.551, 0.041, 0)),
        (t + 0.688, (-1.446, 0.096, 0)),
        (t + 0.869, (-1.541, 0.014, 0)),
        (t + 1.75, (-1.562, 1.44, 0)),
        (t + 2.57, (-1.60, 2.9, 0)),
    )
    setup()
    camera(
        view((0, -0.306, 0.756), 3.46, 59, 12, 44),
        view((0, -0.323, 1.012), 3.88, 42, 9, 43),
        (t + 0.37, *view((0, -0.366, 0.698), 3.26, 52, 12, 46)),
        (2.51, *view((0, -0.315, 0.932), 3.78, 44, 11, 43)),
        stop=10,
    )


if __name__ == "__main__":
    name, out, *args = sys.argv[1:]
    build(name)
    render(out, *map(int, args))
    print("rendered", flush=True)
