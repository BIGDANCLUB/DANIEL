"""もしも街中にアイテムボックスがあったら？
python3 film.py 場面名 出力フォルダ [step] [最初 最後]
コマは1から、両端を含む。チラ見せの元は朝の空の91〜135コマ。
"""

import importlib.util
import os
import random
import sys
import tempfile
from functools import lru_cache
from math import cos, sin, pi, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import timeline as TL

# 残業版 → 通勤版 → 役職版 → ガチャ版 → 給料版。時間割は全員が今回のものを参照。
_spec = importlib.util.spec_from_file_location("zangyo_film", HERE.parent / "zangyo" / "film.py")
Z = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Z)
T, G, GF, KF = Z.T, Z.G, Z.GF, Z.KF
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
from mathutils import Vector

link, key, dolly, label, dress = G.link, G.key, G.dolly, G.label, G.dress
guy, L, fill, smooth = UF.guy, PF.L, PF.fill, PF.smooth
box, ball, cone, beam = T.box, T.ball, T.cone, T.beam
TANAKA, MANAGER = Z.TANAKA, Z.MANAGER
ZERO, INK, NAVY, WHITE, RED, TEAL = T.ZERO, T.INK, T.NAVY, T.WHITE, T.RED, T.TEAL
glow, TINY = Z.glow, Z.TINY
HUES = (
    (1, 0.003, 0.046),
    (1, 0.21, 0.001),
    (1, 0.75, 0.004),
    (0.002, 0.87, 0.13),
    (0.002, 0.46, 1),
    (0.09, 0.008, 1),
    (0.86, 0.004, 0.57),
)
GOLD = (1, 0.48, 0.009)


def main():
    name, out = sys.argv[1:3]
    step, first, last = (list(map(int, sys.argv[3:])) + [None] * 3)[:3]
    shot = TL.shot(name)
    nf = shot["frames"]
    W.reset()
    teaser = shot.get("kind") == "teaser"
    with tempfile.TemporaryDirectory() as tmp:
        for mod in (Z, T, G, GF, KF, UF, BF, PF, FJ, SG, PF.VP):
            mod.ASSETS = tmp
        if not teaser:
            globals()[name](nf)
            T.parent_animations()
            assert all(not o.animation_data for o in bpy.data.objects if o.type == "MESH")
        if os.environ.get("DRY") == "1":
            print("built", name, len(bpy.data.objects), "objects", flush=True)
        elif teaser:
            print("チラ見せは合成時に作ります")
        else:
            FJ.render(out, nf, step or 1, first, last)
            print("rendered", name, flush=True)


def appear(p, on, off=None, size=1):
    if on > 1:
        key(p, on - 1, scale=TINY)
        key(p, on + 3, scale=1.12 * size)
    key(p, on + 6 if on > 1 else 1, scale=size)
    if off:
        key(p, off - 3, scale=size)
        key(p, off, scale=TINY)
    return p


def merged(name, parts):
    """小物の原型だけを一度組み、材質を残して一つの共有メッシュにする。"""
    verts, faces, indices, mats = [], [], [], []
    for o in parts:
        if o.active_material not in mats:
            mats.append(o.active_material)
        n = len(verts)
        transform = o.matrix_basis
        verts.extend(transform @ v.co for v in o.data.vertices)
        faces.extend(tuple(n + i for i in f.vertices) for f in o.data.polygons)
        indices.extend([mats.index(o.active_material)] * len(o.data.polygons))
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", indices)
    me.update()
    return me


@lru_cache(None)
def rainbow_glass():
    m = bpy.data.materials.new("七色の薄ガラス")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    nodes, wire = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.014, 0.007, 0.035, 1)
    bs.inputs["Roughness"].default_value = 0.18
    bs.inputs["Alpha"].default_value = 0.59
    bs.inputs["Emission Strength"].default_value = 1.55
    tc = nodes.new("ShaderNodeTexCoord")
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (0.52, 0.26, 0.73)
    fract = nodes.new("ShaderNodeMath")
    fract.operation = "FRACT"
    ramp = nodes.new("ShaderNodeValToRGB")
    stops = ramp.color_ramp.elements
    stops[0].color = stops[1].color = (*HUES[0], 1)
    for j, c in enumerate(HUES[1:], 1):
        stops.new(j / 7).color = (*c, 1)
    wire(tc.outputs["Generated"], dot.inputs[0])
    wire(dot.outputs["Value"], fract.inputs[0])
    wire(fract.outputs[0], ramp.inputs[0])
    wire(ramp.outputs[0], bs.inputs["Emission Color"])
    m.cycles.emission_sampling = "NONE"
    return m


@lru_cache(None)
def shell():
    parts = [box(ZERO, (0.985,) * 3, rainbow_glass(), b=0.047)]
    for s in (-0.48, 0.48):
        for t in (-0.48, 0.48):
            for i in range(3):
                p = [s, t]
                p.insert(i, 0)
                dims = [0.047] * 3
                dims[i] = 0.96
                parts.append(box(p, dims, G.gold(), b=0.01))
            for z in (-0.48, 0.48):
                parts.append(box((s, t, z), (0.099,) * 3, glow("金の角", GOLD), b=0.024))
    return merged("金縁の虹の箱", parts)


@lru_cache(None)
def mark():
    # 奥の色に埋もれないよう白い「！」の後ろに紺の浮き出し。
    parts = []
    for z, h in ((0.112, 0.404), (-0.225, 0.147)):
        parts.append(box((0, 0, z), (0.226, 0.065, h + 0.07), NAVY, b=0.021))
        parts.append(box((0, -0.043, z), (0.148, 0.043, h), glow("白い印", (1, 1, 1), 2.45), b=0.017))
    return merged("びっくり印", parts)


def cube(pos, size, nf, on=1, off=None, phase=0, parent=None, speed=0.016):
    root = appear(link("アイテムボックス", parent=parent, pos=pos), on, off, size)
    spin = link("回転", parent=root)
    link("虹の箱", shell(), spin).visible_shadow = False
    # 箱の中の印は正面を保つ。外殻だけが回転する。
    link("！", mark(), root, (0, -0.39, 0)).visible_shadow = False
    for f in range(on, (off or nf) + 12, 10):
        t = f / 19 + phase
        key(spin, f, (0, 0, 0.044 * sin(t)), (0.13 * cos(t), 0.105 * sin(t), phase + speed * f))
    return root


@lru_cache(None)
def ribbon(bend):
    """幅を変えながら曲がる七色の帯。始点は噴射口、長さ方向は下。"""
    mesh = bpy.data.meshes.new("光の尾")
    verts, faces = [], []
    for i in range(25):
        u = i / 24
        for j in range(8):
            x = (j / 7 - 0.5) * (0.42 + 1.28 * u) * (1 - u**5) + bend * u * u + 0.13 * sin(u * 10)
            verts.append((x, 0.28 * u, -u))
        if i:
            for j in range(7):
                n = 8 * i + j
                faces.append((n - 8, n - 7, n + 1, n))
    mesh.from_pydata(verts, [], faces)
    for j, c in enumerate(HUES):
        mesh.materials.append(glow("光の帯" + str(j), c, 1.72))
    for j, p in enumerate(mesh.polygons):
        p.material_index = j % 7
    return mesh


def trail(parent, pos, width=0.6, length=6, angle=0, bend=1, on=1, off=None):
    root = link("噴射", parent=parent, pos=pos)
    root.rotation_euler.y = angle
    strip = link("虹の煙", ribbon(bend), root)
    strip.visible_shadow = False
    strip.scale = (width, 1, length)
    if on > 1 or off:
        appear(root, on, off)
    return root


def flames(p, x, y, z, r):
    fire = glow("炎", (1, 0.16, 0.001), 2)
    cone((x, y, z - r * 3.7), 0.004, r, r * 3.7, fire, p)
    cone((x, y, z - r * 2.3), 0.003, r * 1.12, r * 2.3, glow("炎の芯", (1, 0.78, 0.08), 2.4), p)


@lru_cache(None)
def equipment(kind):
    parts = []
    for s in (-1, 1):
        if kind == "靴":
            x = 0.118 * s
            parts.extend(
                [
                    box((x, 0.037, 0.092), (0.224, 0.38, 0.23), RED, b=0.038),
                    box((x, 0.04, -0.018), (0.23, 0.389, 0.065), G.gold(), b=0.015),
                    box((x, 0.225, 0.095), (0.165, 0.024, 0.066), WHITE, b=0.01),
                    cone((x, 0.004, -0.123), 0.095, 0.059, 0.093, INK),
                ]
            )
        elif kind == "背中":
            x = 0.36 * s
            parts.extend(
                [
                    cone((x, -0.26, 0.61), 0.152, 0.152, 0.84, WHITE),
                    cone((x, -0.26, 1.45), 0.155, 0.014, 0.33, RED),
                    cone((x, -0.26, 0.49), 0.16, 0.102, 0.16, INK),
                    cone((x, -0.26, 0.72), 0.158, 0.158, 0.13, G.gold()),
                    box((x, -0.2, 1.17), (0.19, 0.24, 0.19), TEAL, b=0.04),
                ]
            )
    return merged(kind, parts)


def equip(p, kind, on=1, off=None):
    root = appear(link(kind, parent=p), on, off)
    if kind == "イス":
        link("事務イス", G.chair("事務"), root).rotation_euler.z = pi
        for s in (-1, 1):
            cone((0.23 * s, 0, 0.16), 0.108, 0.069, 0.24, G.gold(), root)
            flames(root, 0.23 * s, 0, 0.16, 0.097)
    else:
        link(kind, equipment(kind), root)
        for s in (-1, 1):
            if kind == "靴":
                flames(root, 0.118 * s, 0, -0.12, 0.088)
            else:
                flames(root, 0.36 * s, -0.26, 0.49, 0.14)
    return root


def tissue(p, pos, size=1):
    pack = link("ティッシュ１枚", parent=p, pos=pos)
    pack.scale = (size,) * 3
    box(ZERO, (0.4, 0.09, 0.19), (0.017, 0.46, 0.86), pack, 0.023)
    box((0, 0, 0.096), (0.32, 0.061, 0.015), NAVY, pack)
    for j in range(5):
        box(
            ((j - 2) * 0.057, 0, 0.205 + 0.014 * sin(j * 2)),
            (0.075, 0.021, 0.225),
            WHITE,
            pack,
            0.006,
            (0.12 * sin(j), 0.17 * (j - 2), 0),
        )
    return pack


def icon(p, kind):
    """窓の中で切り替える小さな立体の絵。"""
    if kind == "ティッシュ":
        tissue(p, (0, 0, -0.105), 1.19)
    elif kind == "扉":
        box(ZERO, (0.33, 0.075, 0.49), GF.rainbow_mat("小窓", "X", strength=1.7), p)
        box((0, -0.046, 0), (0.259, 0.05, 0.414), WHITE, p)
        ball((-0.08, -0.09, 0), (0.036,) * 3, G.gold(), p)
    elif kind == "妻":
        ball((0, 0, 0.03), (0.186, 0.08, 0.219), (0.13, 0.028, 0.019), p)
        box((0, -0.083, 0.032), (0.198, 0.02, 0.186), TANAKA["skin"], p, 0.009)
        for s in (-1, 1):
            box((s * 0.044, -0.1, 0.056), (0.049, 0.01, 0.023), INK, p, rot=(0, -s * 0.4, 0))
        box((0, -0.06, -0.14), (0.254, 0.086, 0.159), RED, p, 0.018)
    elif kind in ("イス", "玉座"):
        o = link(kind, G.chair("事務" if kind == "イス" else "金"), p, (0, 0, -0.252))
        o.scale = (0.43 if kind == "イス" else 0.25,) * 3
        o.rotation_euler.z = 0.55
    elif kind == "靴":
        box((0.059, 0, -0.048), (0.369, 0.14, 0.163), RED, p, 0.034)
        box((-0.06, 0, 0.077), (0.159, 0.14, 0.23), RED, p, 0.02)
        box((0.058, 0, -0.124), (0.384, 0.15, 0.056), G.gold(), p)
        flames(p, -0.06, 0, -0.139, 0.04)
    else:
        cone((0, 0, -0.112), 0.085, 0.085, 0.226, WHITE, p)
        cone((0, 0, 0.114), 0.091, 0.003, 0.143, RED, p)
        flames(p, 0, 0, -0.104, 0.048)


def roulette(pos, on, stop, win, parent=None, size=1, hold=10):
    panel = appear(link("ルーレット", parent=parent, pos=pos), on, stop + hold, size)
    box((0, 0.13, 0), (0.69, 0.08, 0.69), G.gold(), panel, 0.036)
    box((0, 0.075, 0), (0.618, 0.05, 0.618), NAVY, panel, 0.018)
    choices = ["靴", "背中", "扉", "イス", "ティッシュ"]
    for i, k in enumerate(dict.fromkeys(choices + [win])):
        tile = link("絵 " + k, parent=panel)
        icon(tile, k)
        for f in [*range(on, stop, 3), stop]:
            chosen = win if f == stop else choices[((f - on) // 3 + 1) % 5]
            key(tile, f, scale=1 if chosen == k else TINY)
        FJ.set_interp(tile, "CONSTANT")
    return panel


def glitter(seed, n, a, b, bounds, size=0.07, parent=None):
    r = random.Random(seed)
    for j in range(n):
        p = link("光の粒", parent=parent, pos=tuple(r.uniform(lo, hi) for lo, hi in bounds))
        c = HUES[j % 7] if j % 3 == 0 else GOLD
        ball(ZERO, (1, 1, 1), glow("光" + str(c), c, 2.3), p).visible_shadow = False
        t = r.randint(a, b)
        key(p, t - 11, scale=TINY)
        key(p, t, scale=(size * 0.47, size * 0.47, size * r.uniform(0.65, 1.65)))
        key(p, t + 11, scale=TINY)


def sprint(tile):
    """田中さんだけは、肩・ひじと股関節・ひざを別々に回す。"""
    import bmesh

    me = FJ.person_mesh(6, "stand", "down", L(TANAKA, face="worried")).copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    # 胴体と顔は共通。もとの手足をつながっている部品ごと外す。
    remove = {v for v in bm.verts if v.co.z < 0.66 or (v.co.z < 1.3 and abs(v.co.x) > 0.201)}
    todo = list(remove)
    while todo:
        v = todo.pop()
        for e in v.link_edges:
            end = e.other_vert(v)
            if end not in remove:
                remove.add(end)
                todo.append(end)
    bmesh.ops.delete(bm, geom=list(remove), context="VERTS")
    bm.to_mesh(me)
    bm.free()
    link("全力疾走", me, tile)
    for side in (-1, 1):
        hip = link("股関節", parent=tile, pos=(side * 0.103, 0, 0.72))
        knee = link("ひざ", parent=hip, pos=(0, 0, -0.33))
        ankle = link("足首", parent=knee, pos=(0, 0, -0.307))
        shoulder = link("肩", parent=tile, pos=(side * 0.278, 0, 1.221))
        elbow = link("ひじ", parent=shoulder, pos=(0, 0, -0.286))
        for joint in (hip, knee):
            box((0, 0, -0.157), (0.166, 0.169, 0.351), TANAKA["bottom"], joint, 0.008)
        box((0, 0.052, -0.026), (0.18, 0.273, 0.102), INK, ankle, 0.012)
        for joint in (shoulder, elbow):
            box((0, 0, -0.134), (0.135, 0.135, 0.305), TANAKA["top"], joint, 0.008)
        box((0, 0, -0.314), (0.143,) * 3, TANAKA["skin"], elbow, 0.011)
        for f in range(1, 102):
            phase = pi * f / 5
            stride = side * sin(phase)
            lift = side * cos(phase)
            thigh = 0.55 + 0.73 * stride
            bend = 0.91 + 0.75 * lift
            key(hip, f, rot=(thigh, 0, 0))
            key(knee, f, rot=(-bend, 0, 0))
            key(ankle, f, rot=(0.13 + 0.5 * bend - thigh, 0, 0))
            key(shoulder, f, rot=(-0.38 - 0.92 * stride, -side * 0.11, 0))
            key(elbow, f, rot=(1.33 - 0.16 * stride, side * 0.21, 0))


def poses(seed, look, states, select, nf):
    p = link("会社員")
    for j, (pose, arms, face) in enumerate(states):
        tile = link("姿勢", parent=p)
        if pose == "run":
            sprint(tile)
        else:
            link("表情", FJ.person_mesh(seed, pose, arms, L(look, face=face)), tile)
        previous = None
        for f in range(1, nf + 1):
            active = select(f) == j
            if previous != active:
                key(tile, f, scale=1 if active else TINY)
                previous = active
        FJ.set_interp(tile, "CONSTANT")
    return p


def bedhead(p):
    for j in range(3):
        box(
            (-0.098 + j * 0.073, 0, 1.756),
            (0.065, 0.105, 0.15 + 0.065 * (j % 2)),
            TANAKA["hair"],
            p,
            rot=(0, 0.74 - 0.2 * j, 0),
        )


def morning():
    FJ.sky((1, 0.41, 0.118), (0.014, 0.32, 1), 0.95)
    FJ.sun(34, 212, 3.35, (1, 0.71, 0.43))
    fill((1, -4, 5), (0, 1, 1.3), power=505, size=6, col=(1, 0.9, 0.79))


def skyline(seed, side=4, base=0):
    """朝日に染まったガラス街。階ごとに窓の反射が変わる。"""
    r = random.Random(seed)
    glass = [
        glow("朝日" + str(i), col, 0.88)
        for i, col in enumerate(
            (
                (0.015, 0.14, 0.47),
                (0.04, 0.5, 0.78),
                (0.52, 0.048, 0.22),
                (1, 0.21, 0.021),
                (1, 0.48, 0.08),
                (0.19, 0.032, 0.39),
            )
        )
    ]
    for s in (-1, 1):
        for k in range(7):
            x = s * (side + 2 + r.uniform(0, 1))
            y = 2 + 4.5 * k
            h = r.randint(6, 14)
            z0 = base - 4
            box((x, y, z0 + h * 0.6), (4, 4.3, h * 1.2), NAVY)
            for j in range(h):
                z = z0 + 0.6 + j * 1.2
                m = glass[(k + j // 3 + s) % 6]
                box((x, y - 2.16, z), (3.84, 0.045, 1.06), m)
                box((x - 2 * s, y, z), (0.045, 4.16, 1.06), glass[(k + j // 3 + s + 1) % 6])
            for dx in (-1.3, 0, 1.3):
                box((x + dx, y - 2.2, z0 + h * 0.6), (0.057, 0.061, h * 1.2), NAVY)
            box((x, y, z0 + h * 1.2), (4.09, 4.4, 0.15), G.gold())


def display(name, text, pos, width, height, parent=None, bg=(22, 32, 60)):
    return label(name, [text], pos, width, height, parent, bg, (255, 250, 215), (255, 174, 46))


def station():
    # 白線、信号機、駅ビルの時計。時計の秒も田中さんと一緒に進む。
    for j, txt in enumerate(
        ("８時４９分５７秒", "８時４９分５８秒", "８時４９分５９秒", "８時５０分００秒", "８時５０分０１秒")
    ):
        page = link("駅の時計", pos=(0, 9.81, 3.52))
        display("時計" + str(j), txt, ZERO, 4.55, 0.87, page)
        for f, k in ((1, TINY), (1 + 30 * j, 1), (31 + 30 * j, TINY)):
            key(page, f, scale=k)
        FJ.set_interp(page, "CONSTANT")
    for j, (x, txt, col) in enumerate(
        [(-3.73, "本　屋", (181, 22, 55)), (3.73, "朝ごはん", (8, 115, 159)), (0, "中央駅", (8, 115, 86))]
    ):
        display("看板" + str(j), txt, (x, 9.83, 2.56 if j == 2 else 3.47), 2.47, 0.76, bg=col)
    box((0, 10, 2), (11, 0.25, 4.1), (0.85, 0.32, 0.077))
    box((0, 9.84, 2.066), (10.7, 0.07, 0.24), TEAL)
    for x in range(-5, 6):
        box((x, 9.84, 0.94), (0.94, 0.1, 1.84), T.GLASS)
    for s in (-1, 1):
        box((s * 2.65, 5, 1.64), (0.084, 0.09, 3.28), NAVY)
        box((s * 2.24, 5, 3.2), (1.11, 0.24, 0.42), INK, b=0.052)
        for j in range(3):
            ball(
                (s * 2.24 + 0.33 * (j - 1), 4.875, 3.2),
                (0.148, 0.05, 0.148),
                glow("青信号", HUES[3]) if j == 0 else NAVY,
            )
    box((0, 5, -0.12), (55, 60, 0.21), (0.19, 0.097, 0.137))
    for j in range(15):
        box((0, -3 + 0.81 * j, 0), (4.2, 0.4, 0.018), WHITE)
        for s in (-1, 1):
            box((s * (2.9 + j * 0.81), 2, 0), (0.4, 4, 0.018), WHITE)
    skyline(18, 3.7)


def i00_open(nf):
    hit = C.frame_of(TL.T_RULE)
    man = poses(
        6,
        TANAKA,
        [
            ("run", "down", "worried"),
            ("stand", "hold", "surprised"),
            ("stand", "up", "happy"),
        ],
        lambda f: 0 if f < 101 else 1 if f < 115 else 2,
        nf,
    )
    bedhead(man)
    tie = link("曲がったネクタイ", parent=man, pos=(0, 0.026, 1.225))
    link("青いネクタイ", G.tie(False), tie, (0, 0, -0.159))
    for f in range(1, nf + 1, 2):
        key(tie, f, rot=(0.09 + 0.072 * cos(f / 2), -0.31 + 0.14 * sin(f / 3), 0))
    for j in range(14):
        s = (-1) ** j
        p = poses(
            j % 3,
            L(T.clerk(j % 3), top=(TEAL, NAVY, WHITE, (0.95, 0.38, 0.08))[j % 4]),
            [("walk1", "down", "neutral"), ("walk2", "down", "neutral")],
            lambda f: (f // 6 + j) % 2,
            nf,
        )
        dress(p, sit=False)
        T.bag(p)
        for f in range(1, nf + 4, 4):
            key(
                p,
                f,
                (s * (0.8 + 0.65 * (j // 2 % 3)), 6.37 + j * 0.39 - 0.042 * f, 0.039 * abs(sin(f * pi / 6))),
                (0.065, 0, pi + 0.12 * s),
            )
    for f in range(1, nf + 1):
        run = min(f, 101)
        u = smooth((f - 116) / 37)
        key(
            man,
            f,
            (
                -0.33 + 0.002 * run + 0.5 * u,
                5.68 - 0.055 * run - 0.48 * u,
                0.099 * abs(sin(f * pi / 5)) * (f < 101) + 3.9 * u,
            ),
            (
                -0.132 + 0.122 * smooth((f - 98) / 5),
                0.044 * sin(f * pi / 5) * (f < 101) - 0.22 * u,
                pi + 0.24 * cos(f / 18) + 0.14 * sin(f * pi / 5) * (f < 101),
            ),
        )

    def aim(f):
        return (0, 5.68 - 0.055 * min(101, f), 1.25 + 0.12 * smooth((f - 88) / 16) + 3.59 * smooth((f - 116) / 37))

    PF.track_cam(
        lambda f: (
            -0.63 + 0.7 * f / 100,
            aim(f)[1] - 4.47 + 1.83 * smooth(f / 84) - 0.76 * smooth((f - 86) / 17),
            1.23 + 0.26 * cos(f / 23) + 2.74 * smooth((f - 117) / 37),
        ),
        aim,
        1,
        nf,
        30,
    )
    morning()
    G.chair("事務")
    station()
    equip(man, "靴", 114)
    trail(man, (0, -0.08, -0.18), 0.82, 6, -0.11, 1, 117)
    cube((0.102, 0.012, 1.01), 0.84, nf, hit, 103)
    roulette((-0.15, 0.07, 2.235), 101, 114, "靴", hold=11)
    for j in range(22):
        s = (-1) ** j
        cube(
            (s * (0.98 + (j // 2 % 3) * 0.67), 0.82 + (j // 6) * 2.2, 1.07 + 0.89 * (j % 4)),
            0.61 + 0.21 * (j % 3),
            nf,
            hit + j % 8,
            phase=j,
        )
    for j in range(20):
        s = (-1) ** j
        p = link("飛び散る汗", parent=man)
        ball(ZERO, (0.034, 0.03, 0.069), glow("汗", (0.04, 0.63, 1), 1.46), p)
        f = j * 5
        key(p, f, (s * 0.165, 0.16, 1.61), scale=TINY)
        key(p, f + 3, (s * 0.237, 0.192, 1.68), scale=1)
        key(p, f + 11, (s * 0.574, -0.08, 1.43), (0, -s * 0.76, 0), TINY)
    GF.fast_burst((0.102, 0.012, 1.01), 102, nf, 8, 83, 0.48)
    glitter(33, 160, hit, nf, ((-1.63, 1.63), (-0.24, 2), (0.19, 4)))


def pilot_look(i):
    return (
        TANAKA
        if i == 0
        else L(
            BF.worker(random.Random(i + 9)),
            top=(NAVY, TEAL, (0.82, 0.28, 0.026), WHITE, (0.41, 0.052, 0.27))[i % 5],
        )
    )


def pilot_mesh(i, kind):
    sitting = kind == "イス"
    look = pilot_look(i)
    return FJ.person_mesh(
        i,
        "sit" if sitting else "stand",
        "hold" if sitting else ("up", "wave") if i % 2 == 0 else ("wave", "hold"),
        L(look, face="surprised" if i % 3 == 0 else "happy"),
    )


def pilot(mesh, kind, direction, near=True):
    # 尾は胴体とは別に傾け、上昇時も顔をカメラに向ける。
    root = link("飛ぶ会社員")
    body = link("飛行姿勢", parent=root)
    body.rotation_euler = (0.08, 0.34 * direction, pi + 0.48 * direction)
    rider = link("乗り手", mesh, body, (0, 0, G.HEIGHT["事務"] if kind == "イス" else 0))
    if near:
        dress(rider, sit=kind == "イス")
        equip(body, kind)
    elif kind == "イス":
        link("事務イス", G.chair("事務"), body).rotation_euler.z = pi
    else:
        link(kind, equipment(kind), body)
    trail(
        root,
        (0.105 * direction, 0.21, 0.32) if kind == "背中" else (0, 0.04, -0.065),
        0.92 if near else 0.47,
        7 if near else 3.9,
        direction * (0.94 if near else 1.38),
        -direction,
    )
    return root


def i04_sky(nf):
    r = random.Random(841)
    kinds = ["靴", "イス", "背中", "背中", "靴", "イス"]
    bodies = [pilot_mesh(i, k) for i, k in enumerate(kinds)]
    G.tie(False)
    G.chair("事務")
    morning()
    # 前半は遠景から渋滞へ。91〜135は至近の田中さんを追い、最後に俯瞰へ。
    dolly(90, (-1.6, -9.5, 3.8), (-0.21, -4.8, 1.6), (0, 2, 1), 30, to=(0, 0.68, 1))
    dolly(145, (-0.12, -3.7, 1.15), (0.21, -3.32, 0.69), (0, 0, 0.83), 32, first=91, to=(0.19, 0, 1.07))
    dolly(nf, (1.13, -5.3, 1.79), (-2.8, -8.2, 6.3), (0, 3, 1.31), 30, first=146, to=(0, 6, 0.27))
    skyline(84, 4.6, -5)
    # 近景は上下にすれ違い、中央の顔の前は通らない。
    for i, (x, y, z, v, s) in enumerate(
        [
            (-0.04, 0, -0.04, 0.005, 1.03),
            (0.97, 0.67, -0.9, -0.014, 0.82),
            (-1.11, 0.91, 0.12, 0.009, 0.75),
            (0.44, 1.76, 1.59, -0.013, 0.76),
            (-1.04, 2.14, 1.61, 0.016, 0.67),
            (-0.54, 1.59, -1.41, 0.016, 0.68),
            (2.27, 2.73, 0.42, -0.021, 0.86),
            (-2.86, 3.45, 1.03, 0.027, 0.91),
        ]
    ):
        p = pilot(bodies[i % 6], kinds[i % 6], 1 if v > 0 else -1)
        p.scale = (s,) * 3
        for f in range(1, nf + 6, 5):
            t = f - 91
            key(
                p,
                f,
                (x + v * t, y - 0.22 * sin(t / 24 + i), z + 0.14 * sin(t / 13 + i) + 0.005 * t),
                (0, 0.091 * sin(t / 17 + i), 0.14 * cos(t / 24 + i)),
            )
    for j, (x, y, z, size) in enumerate(
        [
            (0.91, 1.42, 1.43, 0.89),
            (-1.39, 1.87, -0.85, 0.98),
            (-1.84, 2.72, 1.78, 1.12),
            (2.9, 6, -0.61, 2.15),
            (-4.2, 10, 4.7, 3.7),
            (4.25, 15, 5.08, 5.2),
            (-1.7, 17, -3.5, 4),
        ]
    ):
        cube((x, y, z), size, nf, phase=j * 0.63)
    for j in range(224):
        i = j % 6
        d = 1 if j // 7 % 2 else -1
        y = r.uniform(4.5, 26)
        x = r.uniform(-8, 8)
        z = r.uniform(-6.4, 8.6)
        p = pilot(bodies[i], kinds[i], d, False)
        p.scale = (r.uniform(0.58, 1.03),) * 3
        speed = r.uniform(0.034, 0.095)
        for f in range(1, nf + 17, 16):
            key(
                p,
                f,
                (x + d * speed * (f - 110), y, z + 0.38 * sin(f / 20 + j)),
                (0, 0.15 * sin(j + f / 25), 0.19 * cos(f / 17 + j)),
            )
        FJ.set_interp(p, "LINEAR")
    glitter(88, 480, 1, nf, ((-2.6, 2.6), (-0.36, 3), (-2.3, 3.5)), 0.055)


def i01_buchou(nf):
    boss = dress(
        guy(10, MANAGER, [(("hold", "down"), "happy"), ("hold", "surprised")], lambda f: int(f >= 66), nf),
        True,
        False,
    )
    flyer = pilot(pilot_mesh(0, "靴"), "靴", 1)
    for f in range(1, nf + 2, 2):
        u = smooth((f - 14) / 25)
        blink = smooth((f - 64) / 6)
        key(
            boss,
            f,
            (-0.48 + 0.42 * u, 0.35 - 0.23 * u, 0.024 * abs(sin(f / 7))),
            (
                -0.06 + 0.17 * blink + 0.17 * smooth((f - 114) / 18),
                0,
                pi + 0.56 - 0.53 * u + 0.31 * sin((f - 138) / 12) * smooth((f - 116) / 8),
            ),
        )
        t = (f - 133) / 25
        key(flyer, f, (t * 2 - 0.46, 0.56, 2.18 + 0.19 * t + 0.12 * sin(3 * t)), (0, 0.67, 0))
    # 杯と紙を左右の手に。湯気が上がる間、部長だけはのんびり。
    cup = link("コーヒー", parent=boss, pos=(-0.19, 0.385, 1.044))
    cone((0, 0, -0.074), 0.067, 0.093, 0.207, WHITE, cup)
    cone((0, 0, 0.132), 0.085, 0.085, 0.009, (0.11, 0.038, 0.014), cup)
    cone((0, 0, -0.014), 0.086, 0.09, 0.08, TEAL, cup)
    for j in range(3):
        p = link("湯気", parent=cup)
        ball(ZERO, (0.021, 0.021, 0.048), W.mat("湯気", WHITE, alpha=0.36), p)
        for f in range(1, nf + 3, 3):
            u = ((f + j * 9) % 27) / 27
            key(p, f, (0.037 * sin(f / 6), 0, 0.16 + 0.29 * u), scale=sin(u * pi))
    appear(tissue(boss, (0.24, 0.42, 0.977)), 67, size=0.98)
    morning()
    dolly(107, (0.3, -3.69, 1.67), (-0.19, -2.82, 1.37), (0, 0.19, 1.31), 29, to=(-0.045, 0.27, 1.24))
    dolly(nf, (-0.34, -4.36, 1.07), (0.28, -4.05, 1.51), (0, 0.35, 1.89), 28, first=108, to=(0, 0.35, 1.64))
    display("会社", "本　社", (0, 3.825, 2.96), 2.55, 0.65, bg=(5, 93, 132))
    box((0, 4.1, 3), (14, 0.29, 6), (0.95, 0.54, 0.19))
    for x in range(-5, 6):
        box((x, 3.92, 1.22), (0.94, 0.09, 2.38), T.GLASS)
        box((x, 3.91, 4.68), (0.94, 0.11, 2.6), glow("朝の窓", HUES[(x + 1) % 7], 0.77))
        box((x, 3.81, 1.31), (0.98, 0.09, 0.064), G.gold())
        box((x, 0, -0.065), (0.986, 14, 0.13), (0.64, 0.36, 0.22))
    for s in (-1, 1):
        cone((s * 1.49, 2.58, 0), 0.26, 0.34, 0.52, TEAL)
        for j in range(3):
            ball((s * 1.49 + 0.17 * sin(2 * j), 2.58, 0.78 + j * 0.29), (0.292, 0.3, 0.409), T.GREEN)
    cube((0.326, 0.033, 1.136), 0.72, nf, off=43)
    roulette((-0.04, 0.16, 2.184), 42, 67, "ティッシュ", hold=17)
    glitter(17, 87, 1, 53, ((-0.12, 0.86), (-0.11, 0.41), (0.7, 1.72)), 0.033)
    glitter(22, 130, 114, 157, ((-2.5, 2.5), (0.34, 1.8), (1.92, 3.63)), 0.061)


def i02_late(nf):
    kinds = ["背中", "イス", "靴", "イス", "背中"]
    starts = [49, 64, 77, 90, 101]
    bodies = [pilot_mesh(j + 1, k) for j, k in enumerate(kinds)]
    runs = [
        [FJ.person_mesh(j + 1, w, "down", L(pilot_look(j + 1), face="worried")) for w in ("walk1", "walk2")]
        for j in range(5)
    ]
    G.chair("事務")
    G.tie(False)
    morning()

    def height(f):
        return max(0, f - 49) * 0.071

    PF.track_cam(
        lambda f: (0.45 * cos(f / 27), -4.49 + 0.41 * cos(f / 13), 1.47 + height(f) * 0.96),
        lambda f: (0, 0.38, 1.36 + height(f)),
        1,
        nf,
        29,
    )
    display("始業前", "８時５９分", (0, 6.91, 3.17), 3.95, 0.97)
    box((0, 7, 3.19), (6, 0.14, 1.1), NAVY)
    for s in (-1, 1):
        box((s * 2.86, 7, 1.41), (0.14, 0.16, 2.82), NAVY)
    for j, (kind, stop) in enumerate(zip(kinds, starts)):
        x = [0, -1.24, 1.25, -1.95, 1.91][j]
        y = [0, 0.94, 1.26, 2.56, 3.03][j]
        d = 1 if j % 2 == 0 else -1
        p = pilot(bodies[j], kind, d)
        # 別々の通りから、同じ高さの空の道に合流。
        tail = next(o for o in p.children if o.name.startswith("噴射"))
        tail.rotation_euler.y = d * 0.18
        appear(p, stop)
        walker = appear(link("駆け込み"), 1, stop + 1)
        for h, me in enumerate(runs[j]):
            pose = link("足踏み", parent=walker)
            link("走る人", me, pose)
            for f in range(1, stop + 6, 5):
                key(pose, f, scale=1 if f // 5 % 2 == h else TINY)
            FJ.set_interp(pose, "CONSTANT")
        dress(walker, sit=False)
        for f in range(1, nf + 3, 3):
            t = max(0, f - stop)
            key(walker, f, (x, y + max(0, stop - 14 - f) * 0.068, 0.058 * abs(sin(f * pi / 5))), (-0.1, 0, pi))
            rise = height(f) * smooth(t / 22) + (0.82 if j in (1, 4) else -0.62 if j in (2, 3) else 0) * smooth(
                t / 18
            )
            key(
                p,
                f,
                (x + 0.29 * sin(t / 13 + j), y + 0.35 * cos(f / 17), rise + 0.31 * sin(t / 11 + j)),
                (0, 0.22 * d + 0.11 * sin(f / 11), 0.34 * sin(f / 19)),
            )
        cube((x, y - 0.17, 1.02), 0.74, nf, off=stop - 13, phase=j)
        roulette((x, y, 2.22), stop - 15, stop, kind, hold=9)
    skyline(45, 3.3)
    box((0, 4, -0.08), (23, 55, 0.146), (0.17, 0.07, 0.15))
    for j in range(-4, 16):
        box((0, j * 1.62, 0.006), (0.159, 0.98, 0.02), WHITE)
    for j, t in enumerate(starts):
        GF.fast_burst(((0, -1.24, 1.25, -1.95, 1.91)[j], j * 0.73, 1), t, nf, 31 + j, 52, 0.58)
    glitter(41, 370, 28, nf, ((-2, 2), (-0.1, 2.1), (0.41, 11)), 0.083)


def i03_bed(nf):
    pj = (0.051, 0.42, 0.83)
    man = guy(
        6,
        L(TANAKA, top=pj, bottom=pj),
        [("down", "neutral"), ("up", "surprised"), ("hold", "worried"), ("wave", "happy")],
        lambda f: 0 if f < 26 else 1 if f < 54 else 2 if f < 88 else 3,
        nf,
    )
    bedhead(man)
    for j in range(3):
        box((0, 0.115, 0.91 + j * 0.14), (0.034, 0.023, 0.034), WHITE, man)
    for s in (-1, 1):
        box((s * 0.114, 0.118, 1.21), (0.064, 0.02, 0.231), WHITE, man, rot=(0, s * 0.66, 0))
        box((s * 0.1, 0.038, 0.064), (0.187, 0.274, 0.132), pj, man, 0.019)
    # 支点を腰に置き、横になった状態から起きて扉へ飛ぶ。
    pivot = link("飛び起きる")
    man.parent = pivot
    man.location.z = -0.73
    for f in range(1, nf + 2, 2):
        up = smooth((f - 25) / 17)
        reach = smooth((f - 49) / 12)
        fly = smooth((f - 127) / 43)
        turn = smooth((f - 113) / 24)
        hop = 4 * fly * (1 - fly)
        key(
            pivot,
            f,
            (
                -0.59 + 0.22 * reach + 1.02 * fly,
                -0.34 + 0.12 * reach + 2.41 * fly,
                0.75 + 0.546 * up + 0.29 * sin(up * pi) + 0.234 * hop - 0.52 * fly,
            ),
            (1.57 * (1 - up) - 0.29 * hop, 0.07 * sin(f / 6) * up, pi + 0.55 * reach + (pi - 0.55) * turn),
        )
    FJ.room((1, 0.8, 0.64), 0.53)
    fill((-1, -2, 3.3), (0, 0.43, 1.25), power=256, size=3.4, col=(1, 0.81, 0.65))
    fill((1, 2.2, 3.3), (0.51, 3, 1), power=146, size=2.6)
    dolly(31, (-1.94, -2.39, 1.61), (-1.33, -2.96, 2.37), (-1.23, 0.11, 0.93), 32, to=(-0.71, -0.15, 0.86))
    dolly(93, (0.12, -4.41, 2.04), (-0.15, -3.98, 1.94), (-0.21, 0.11, 1.62), 30, first=32, to=(0.08, 0.21, 1.61))
    dolly(nf, (-0.42, -4.21, 1.82), (0.59, -1.98, 1.6), (0.16, 0.33, 1.56), 30, first=94, to=(0.62, 1.79, 1.41))
    wood = (0.46, 0.156, 0.058)
    display("目覚まし", "８時５９分", (-1.38, -0.023, 1.056), 0.668, 0.189)
    box((-1.38, 0.12, 1.055), (0.741, 0.25, 0.267), RED, b=0.049)
    for s in (-1, 1):
        ball((-1.38 + s * 0.259, 0.104, 1.207), (0.09, 0.085, 0.059), G.gold())
    box((-1.38, 0.155, 0.456), (0.83, 0.67, 0.913), wood, b=0.026)
    box((0, 1, -0.06), (15, 14, 0.12), wood)
    box((-0.53, -0.22, 0.223), (1.51, 2.41, 0.437), wood, b=0.05)
    box((-0.53, -0.22, 0.467), (1.53, 2.35, 0.178), WHITE, b=0.08)
    box((-0.54, 0.497, 0.596), (0.94, 0.485, 0.131), (0.91, 0.64, 0.22), b=0.054)
    blanket = link("めくれるふとん")
    box(ZERO, (1.58, 1.21, 0.185), TEAL, blanket, 0.075)
    for j in range(5):
        box((0, 0.225 * j - 0.45, 0.089), (1.48, 0.052, 0.015), WHITE, blanket)
    for f, y, z, angle in [
        (1, -0.77, 0.89, 0),
        (26, -0.77, 0.89, 0),
        (38, -1.43, 1.16, 0.79),
        (54, -1.61, 0.48, 1.1),
        (64, -1.6, 0.53, 1.31),
    ]:
        key(blanket, f, (-0.53, y, z), (angle, 0, 0))
    # 単なる絵の切り替えにならないよう壁をくり抜き、奥にもう一部屋置く。
    x, y = 0.65, 1.24
    for s in (-1, 1):
        box((x + s * 3.22, y, 2.4), (5, 0.13, 4.8), (0.9, 0.55, 0.3))
    box((x, y, 3.85), (1.45, 0.13, 2.7), (0.9, 0.55, 0.3))
    wall = link("消える壁")
    box((x, y, 1.25), (1.45, 0.13, 2.5), (0.9, 0.55, 0.3), wall)
    key(wall, 88, scale=1)
    key(wall, 89, scale=TINY)
    box((-1.54, 1.145, 2.05), (2.14, 0.05, 1.42), glow("青空", (0.043, 0.52, 1), 1.27))
    for i in range(7):
        h = 0.37 + 0.18 * sin(11 * i)
        box((-2.4 + i * 0.284, 1.101, 1.35 + h / 2), (0.259, 0.061, h), NAVY)
    for i in range(3):
        box((-2.54 + i * 1.02, 1.05, 2.07), (0.067, 0.107, 1.52), wood)
    door = appear(link("ワープ扉", pos=(x, y - 0.1, 0)), 85)
    for s in (-1, 1):
        box((s * 0.751, 0, 1.25), (0.16, 0.204, 2.62), GF.rainbow_mat("扉の縦", "Z", 1.34, 1.8), door, 0.021)
        box((0, 0, 1.25 + s * 1.253), (1.59, 0.21, 0.148), GF.rainbow_mat("扉の横", "X", 1.0, 1.8), door, 0.018)
    hinge = link("ちょうつがい", parent=door, pos=(0.681, 0, 0))
    box((-0.68, 0, 1.25), (1.36, 0.115, 2.39), WHITE, hinge, 0.021)
    for z in (0.69, 1.84):
        box((-0.68, -0.062, z), (1.06, 0.046, 0.88), (0.68, 0.81, 0.91), hinge, 0.021)
        box((-0.68, -0.087, z), (0.976, 0.021, 0.8), WHITE, hinge, 0.01)
    ball((-1.194, -0.157, 1.17), (0.105, 0.105, 0.105), G.gold(), hinge)
    key(hinge, 99, rot=ZERO)
    key(hinge, 123, rot=(0, 0, 1.91))
    Z.desk((0.826, 3.05, 0))
    display("席札", "田中", (0.59, 2.589, 0.613), 0.59, 0.22)
    link("事務イス", G.chair("事務"), pos=(0.92, 3.73, 0))
    box((0, 4.51, 1.94), (10, 0.14, 4), (0.68, 0.84, 0.92))
    for i in range(5):
        box((i - 1.61, 4.42, 1.99), (0.91, 0.06, 1.48), glow("会社の窓", (0.032, 0.52, 0.87), 1.19))
    cube((0.035, -0.29, 1.54), 0.669, nf, 39, 64)
    roulette((-0.34, -0.16, 2.86), 62, 83, "扉", size=0.93, hold=9)
    GF.fast_burst((0.73, 0.91, 1.21), 85, nf, 39, 108, 0.58)
    glitter(56, 178, 81, nf, ((-0.17, 1.51), (0.67, 1.29), (0.07, 2.67)), 0.051)


def i07_home(nf):
    wife = Z.wife(nf)
    # 残業版の腕組み、髪、エプロン、口の動きをそのまま親ごと飛び出させる。
    spring = link("びっくり箱")
    wife.parent = spring
    for f in range(1, nf + 2, 2):
        u = smooth((f - 132) / 11)
        key(
            spring,
            f,
            (
                0.037 * u + 0.55 * (1 - u),
                -0.039 * u,
                0.87 * (1 - u) + 0.73 * sin(pi * u) + 0.12 * max(0, sin(pi * (f - 143) / 13)) * (143 < f < 156),
            ),
            scale=TINY + (1 - TINY) * u,
        )
    man = poses(
        6,
        TANAKA,
        [
            ("walk1", "down", "blush"),
            ("walk2", "down", "blush"),
            ("stand", "hold", "happy"),
            ("stand", "up", "surprised"),
            ("stand", "cheek", "worried"),
        ],
        lambda f: f // 8 % 2 if f < 64 else 2 if f < 133 else 3 if f < 167 else 4,
        nf,
    )
    dress(man, sit=False)
    equip(man, "靴", 79, 230)
    trail(man, (0, 0, -0.17), 0.4, 0.83, 0, 0, 85, 221)
    # 落ちる瞬間に両脚を前へ投げ出す。腰を支点にして床に着地。
    seat = link("しりもち")
    sitting = L(TANAKA, face="surprised", skin=(0.21, 0.57, 0.93))
    me = FJ.person_mesh(6, "sit", "up", sitting).copy()
    for v in me.vertices:
        if v.co.z < 0.109 and v.co.y > 0.3:
            v.co.y, v.co.z = 0.48 + 0.123 - v.co.z, v.co.y - 0.34
    link("青ざめる", me, seat)
    dress(seat)
    for f in range(1, nf + 1):
        walk = smooth(f / 71)
        reach = smooth((f - 65) / 18)
        awe = smooth((f - 133) / 13)
        drop = smooth((f - 219) / 13)
        z = (0.26 + 0.057 * sin(f / 8)) * smooth((f - 86) / 17) + 0.39 * sin(awe * pi)
        key(
            man,
            f,
            (
                -0.77 + 0.305 * walk + 0.31 * reach - 0.34 * awe,
                3.53 - 3.21 * walk,
                z + 0.041 * abs(sin(f * pi / 8)) * (f < 64),
            ),
            (
                0.082 * sin(f / 6) + 0.17 * awe - 0.16 * (1 - walk),
                0.07 * sin(f / 5) * (1 - walk),
                pi + 0.64 * walk - 0.32 * awe,
            ),
            TINY if f >= 223 else 1,
        )
        bounce = 0.117 * sin(pi * (f - 232) / 13) if 232 < f < 245 else 0
        key(
            seat,
            f,
            (-0.49 - 0.111 * drop, 0.31, 0.811 * (1 - drop) + 0.08 + bounce),
            (0.25 * (1 - drop) + 0.056 * sin(f / 5), 0, pi + 0.45),
            1 if f >= 223 else TINY,
        )
    G.chair("事務")
    G.home_room()
    fill((0.72, -1.62, 2.8), (0, 0.27, 1.18), power=116, size=3.1, col=(1, 0.85, 0.69))
    display("夜の時計", "夜１１時", (0.91, 2.104, 1.97), 1.051, 0.342)
    dolly(72, (-1.33, -1.42, 1.67), (-0.25, -3.64, 1.61), (-0.55, 2.89, 1.17), 31, to=(0, 0.31, 1.32))
    dolly(132, (0.067, -3.91, 1.67), (-0.17, -3.24, 1.48), (0.08, 0.23, 1.41), 30, first=73, to=(0.055, 0.21, 1.54))
    dolly(
        222, (-0.12, -3.46, 1.69), (0.14, -2.96, 1.32), (0.042, 0.27, 1.36), 30, first=133, to=(0.039, 0.27, 1.25)
    )
    dolly(
        nf,
        (0.136, -3.78, 1.36),
        (-0.094, -3.196, 1.18),
        (-0.015, 0.28, 1.06),
        31,
        first=223,
        to=(0.035, 0.27, 1.032),
    )
    cube((0.537, 0.16, 1.026), 0.888, nf, off=134)
    roulette((-0.223, 0.239, 2.465), 86, 133, "妻", hold=11)
    # 両側と手前に箱の面を開き、妻の足元まで落とす。
    for j in range(4):
        root = link("箱の底", pos=(0.537, 0.16, 0.59))
        root.rotation_euler.z = j * pi / 2
        hinge = link("開く面", parent=root, pos=(0, -0.425, 0))
        box((0, 0, 0.43), (0.86, 0.043, 0.86), rainbow_glass(), hinge, 0.018)
        for s in (-1, 1):
            box((s * 0.418, 0, 0.43), (0.032, 0.06, 0.862), G.gold(), hinge)
            box((0, 0, 0.43 + s * 0.42), (0.86, 0.06, 0.032), G.gold(), hinge)
        key(hinge, 131, scale=TINY)
        key(hinge, 133, rot=ZERO, scale=1)
        key(hinge, 145, rot=(1.67, 0, 0), scale=0.84)
        key(hinge, 158, rot=(2.23, 0, 0), scale=TINY)
    glitter(78, 145, 21, 132, ((-0.067, 1.19), (-0.24, 0.51), (0.57, 1.74)), 0.042)
    GF.fast_burst((0.57, 0.42, 0.69), 133, nf, 60, 86, 0.59)


def i05_diet(nf):
    r = random.Random(59)
    look = L(BF.giin(r), hair=(0.58, 0.55, 0.54), glasses=True, beard=False)
    late = dress(
        guy(23, look, [("hold", "worried"), ("wave", "surprised")], lambda f: int(f >= 24), nf), True, False
    )
    late.rotation_euler.z = pi + 0.32
    late.location.x = -0.33
    appear(late, 1, 51)
    rider = dress(
        guy(23, look, [("down", "happy"), (("wave", "down"), "happy")], lambda f: int(f // 14 % 2), nf, pose="sit"),
        True,
    )
    throne = G.seated(rider, ZERO)
    appear(throne, 49)
    for j in range(6):
        staff = dress(
            guy(
                30 + j,
                L(BF.worker(r), top=NAVY),
                [("hold", "neutral"), ("hold", "surprised")],
                lambda f: int(f >= 48 + j * 3),
                nf,
            ),
            sit=False,
        )
        s = (-1) ** j
        tissue(staff, (0, 0.398, 0.941), 1.15)
        for f in range(1, nf + 4, 4):
            key(
                staff,
                f,
                (s * (0.93 + 0.19 * (j // 2)), 0.68 + 1.23 * (j // 2), 0.015),
                (0.22 * smooth((f - 44) / 19) + 0.043 * cos(j + f / 6), 0, pi - 0.49 * s),
            )
    # 望遠の背景として議事堂を奥へ。前景の玉座と塔の頂上が重なる高さまで上昇する。
    before = set(bpy.data.objects)
    BF.diet_building()
    for obj in set(bpy.data.objects) - before:
        if obj.type == "MESH" and not obj.parent:
            obj.location.y += 38
    FJ.sky((1, 0.45, 0.153), (0.025, 0.34, 1), 0.89)
    lamp = fill((0.2, -3, 4), (0, 0, 1), power=495, size=5, col=(1, 0.83, 0.57))
    light = link("玉座を照らす光")
    lamp.parent = light

    def altitude(f):
        return 0.15 + 31.72 * smooth((f - 51) / 49) - 30.46 * smooth((f - 110) / 40)

    def center(f):
        return (-0.22 + 0.46 * sin(f / 16), 0.13, altitude(f) + 0.19 * sin(f / 6))

    for f in range(1, nf + 2, 2):
        key(light, f, (0, 0, altitude(f)))
        key(throne, f, center(f), (0, 0.069 * cos(f / 8), -0.37 * cos(f / 14)))
    dolly(48, (-0.38, -4.9, 1.12), (0.12, -3.72, 1.39), (0, 0, 1.41), 29)
    PF.track_cam(
        lambda f: (
            1.22 * sin(f / 21),
            -4.51 - 0.75 * sin(f / 11),
            altitude(f) + 1.62 + 1.69 * sin((f - 48) * pi / 103),
        ),
        lambda f: (0, 0.54, altitude(f) + 0.97),
        49,
        150,
        33,
    )
    dolly(nf, (0.22, -5.24, 1.51), (-0.11, -4.53, 1.14), (0, 0.44, 1.86), 29, first=151, to=(0, 0.32, 1.58))
    cube((0.19, -0.03, 1.08), 0.923, nf, off=26)
    roulette((-0.21, 0.01, 2.26), 25, 49, "玉座", hold=8)
    for s in (-1, 1):
        for j in range(6):
            # 扇状の金の翼
            beam(
                (s * 0.43, 0.14, 0.81 + j * 0.075),
                (s * (1.36 - 0.104 * j), 0.19, 1.27 + 0.109 * j),
                0.088,
                G.gold(),
                throne,
            )
        cone((s * 0.302, 0, 0.01), 0.166, 0.096, 0.35, G.gold(), throne)
        flames(throne, s * 0.302, 0, 0.02, 0.142)
    # 光は玉座を離れた地点に残して落とす。
    for j in range(440):
        f = r.randrange(50, nf)
        p = link("金のしずく")
        ball(ZERO, (0.043, 0.043, 0.094), glow("玉座の金", (1, 0.58, 0.005), 2.27), p)
        a = Vector(center(f)) + Vector((r.uniform(-1, 1), 0.12, r.random()))
        v = Vector((r.uniform(-1.17, 1.17), r.random(), r.uniform(-1.64, -0.31)))
        key(p, f - 1, a, scale=TINY)
        key(p, f + 2, a + v * 0.11, scale=1)
        key(p, f + 19, a + v, scale=TINY)
    glitter(52, 235, 1, nf, ((-1.35, 1.35), (-0.32, 0.41), (0.14, 2.15)), 0.05, throne)


def archipelago():
    # 会議版の海岸線を、厚みのある四つの島にする。南西側に噴射口を付ける。
    coasts = [
        [
            (-104, -55),
            (-94, -51),
            (-90, -44),
            (-74, -48),
            (-85, -60),
            (-83, -73),
            (-94, -85),
            (-99, -72),
            (-95, -63),
        ],
        [(-71, -53), (-61, -47), (-40, -44), (-43, -55), (-53, -54), (-66, -64)],
        [
            (-85, -41),
            (-70, -29),
            (-42, -26),
            (-33, -29),
            (-21, -16),
            (-18, -6),
            (-11, -4),
            (-12, -14),
            (7, 4),
            (11, 16),
            (10, 29),
            (15, 46),
            (24, 44),
            (24, 49),
            (31, 48),
            (34, 28),
            (29, 14),
            (30, -2),
            (36, -16),
            (27, -21),
            (24, -13),
            (17, -19),
            (11, -29),
            (5, -22),
            (-2, -31),
            (-14, -31),
            (-23, -27),
            (-27, -44),
            (-38, -49),
            (-37, -37),
            (-53, -38),
            (-68, -37),
        ],
        [
            (15, 53),
            (20, 65),
            (29, 66),
            (28, 76),
            (34, 97),
            (53, 79),
            (78, 74),
            (66, 65),
            (55, 65),
            (46, 53),
            (33, 61),
            (26, 60),
            (23, 51),
        ],
    ]
    root = link("日本列島ロケット")
    land = W.mat("森", (0.036, 0.52, 0.095), 0.48, (0.14, 0.85, 0.048), 0.65)
    for shore in coasts:
        n = len(shore)
        verts = [((x + 13) * 0.012, y, (z - 6) * 0.012) for y in (0, 0.159) for x, z in shore]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        faces.extend((j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n))
        mesh = bpy.data.meshes.new("海岸線")
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(land)
        mesh.materials.append(G.gold())
        for face in list(mesh.polygons)[2:]:
            face.material_index = 1
        link("島", mesh, root)
        for j in range(n):
            beam(verts[j], verts[(j + 1) % n], 0.019, glow("海岸", GOLD), root)
    for x, z in [(-0.956, -0.79), (-0.658, -0.66), (-0.265, -0.44)]:
        p = link("列島の噴射口", parent=root, pos=(x, 0.09, z))
        p.rotation_euler.y = 0.58
        cone((0, 0, -0.132), 0.134, 0.08, 0.23, INK, p)
        cone((0, 0, -0.136), 0.146, 0.14, 0.056, G.gold(), p)
        flames(p, 0, 0, -0.133, 0.135)
        trail(p, (0, 0, -0.18), 0.65, 5, 0.18, 1)
    return root


def i06_moon(nf):
    T.space()
    T.planet((-3.28, 5.35, -1.32), 2.65)
    dolly(73, (0, -6.36, 2.6), (-0.63, -5.12, 2.41), (0, 0, 2.29), 30)
    ferry = archipelago()
    moon = link("月", pos=(0, 0, 2.28))
    ball(ZERO, (1.245,) * 3, (0.93, 0.78, 0.48), moon)
    for x, z, r in [
        (-0.66, 0.45, 0.23),
        (0.51, -0.73, 0.193),
        (0.41, 0.41, 0.149),
        (0.03, -0.39, 0.086),
        (-0.77, 0.071, 0.119),
        (0.13, 0.86, 0.102),
    ]:
        y = -((1.245**2 - x * x - z * z) ** 0.5)
        ball((x, y, z), (r, 0.053, r), (0.49, 0.332, 0.15), moon).rotation_euler = (
            Vector((x, y, z)).to_track_quat("Y", "Z").to_euler()
        )
    key(moon, 24, scale=1)
    key(moon, 39, scale=TINY)
    cube((0, 0, 2.28), 2.05, nf, 26, 88, speed=0.072)

    def path(f):
        u = max(0, (f - 73) / 107)
        return (3.6 * u * u, -1.36 - 2.5 * u, 2.32 + 3.42 * u * u)

    for f in range(73, nf + 3, 2):
        u = smooth((f - 73) / 22)
        key(ferry, f, path(f), (0.06 * sin(f / 11), 0.06 * cos(f / 14), 0.33 * sin(f / 17)), max(TINY, u))
    PF.track_cam(
        lambda f: Vector(path(f)) + Vector((0.82 * cos(f / 26), -5.34 - 0.32 * sin(f / 16), 0.27)),
        lambda f: Vector(path(f)) + Vector((0, 0, -0.21)),
        74,
        nf,
        31,
    )
    GF.fast_burst((0, 0.47, 2.21), 73, nf, 28, 137, 1.57)
    glitter(85, 306, 18, nf, ((-2.04, 2.04), (-0.7, 1.45), (0.11, 4.7)), 0.081)
    # カメラが列島を追うあいだ、手前の光が逆向きに流れる。
    rng = random.Random(320)
    for j in range(93):
        p = link("流れる光")
        c = GOLD if j % 2 else HUES[j % 7]
        beam(ZERO, (0.24, 0, 0.27), 0.012, glow("流星" + str(c), c, 1.75), p)
        t = rng.randint(82, nf)
        a = Vector(path(t)) + Vector((rng.uniform(-1, 2.7), rng.uniform(0.5, 2), rng.uniform(-0.25, 3.5)))
        key(p, t, a, scale=TINY)
        key(p, t + 3, a - Vector((0.45, 0, 0.45)), scale=1)
        key(p, t + 20, a - Vector((3.6, 0, 3.6)), scale=TINY)
    glitter(48, 155, 73, nf, ((-1.85, 1.35), (-0.032, 0.51), (-2.7, 1.48)), 0.045, ferry)


if __name__ == "__main__":
    main()
