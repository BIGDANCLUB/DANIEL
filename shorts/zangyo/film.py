"""もしも定時を過ぎたら、残業代が1分ごとに倍になったら？
python3 film.py 場面名 出力フォルダ [step] [最初 最後]
コマは1から。両端を含む。チラ見せは合成時に街の91〜135コマを使う。
"""

import importlib.util
import math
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

# 通勤版 → 役職版 → ガチャ版 → 給料版。全員が今回の時間割を参照する。
_spec = importlib.util.spec_from_file_location("tsukin_film", HERE.parent / "tsukin" / "film.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
G, GF, KF = T.G, T.GF, T.KF
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
from mathutils import Vector
import bmesh

FPS, fr = TL.FPS, C.frame_of
link, key, dolly, label, dress = G.link, G.key, G.dolly, G.label, G.dress
guy, actor, L, fill, smooth = UF.guy, PF.actor, PF.L, PF.fill, PF.smooth
TANAKA, WIFE, PRESIDENT, MANAGER = L(BF.TANAKA, skin=PF.VP.SKIN[0]), BF.WIFE, G.PRESIDENT, G.MANAGER
box, ball, cone, beam = T.box, T.ball, T.cone, T.beam
ZERO, INK, NAVY, WHITE, RED, TEAL = T.ZERO, T.INK, T.NAVY, T.WHITE, T.RED, T.TEAL
GOLD = (1, 0.43, 0.004)
COLORS = ((1, 0.005, 0.026), (1, 0.73, 0.002), (0.005, 0.8, 0.22), (0.004, 0.26, 1), (0.53, 0.014, 1), GOLD)
TINY = 0.0001


def main():
    name, out = sys.argv[1:3]
    step, first, last = (list(map(int, sys.argv[3:])) + [None] * 3)[:3]
    shot = TL.shot(name)
    nf = shot["frames"]
    W.reset()
    teaser = shot.get("kind") == "teaser"
    # 顔や看板の一時画像は同時に走る別の場面とも共有しない。
    with tempfile.TemporaryDirectory() as tmp:
        for mod in (T, G, GF, KF, UF, BF, PF, FJ, SG, PF.VP):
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


def glow(name, rgb, power=1.65):
    m = W.mat(name, tuple(0.14 * v for v in rgb), 0.4, emit=rgb, emit_strength=power)
    # 小さな帯や星を一つずつ光源としてサンプリングしない。
    if hasattr(m.cycles, "emission_sampling"):
        m.cycles.emission_sampling = "NONE"
    return m


@lru_cache(None)
def bundle(index):
    """長辺1、短辺0.48。紙の層、金の縁、両面の額面と丸い印、中央の帯を一体にする。"""
    rgb = COLORS[index]
    ink = tuple(v * 0.09 for v in rgb)
    materials = [
        W.mat("小口" + str(index), tuple(0.42 * v + 0.12 for v in rgb), emit=rgb, emit_strength=0.17),
        W.mat("札の地" + str(index), tuple(v * 0.38 for v in rgb), emit=rgb, emit_strength=0.54),
        W.mat("印刷" + str(index), ink),
        glow("金のふち", (1, 0.65, 0.053)),
        glow("帯" + str(index), rgb, 1.87),
        W.mat("帯の紙", (1, 0.94, 0.68)),
    ]
    verts, faces, ids = [], [], []

    def face(points, m):
        k = len(verts)
        verts.extend(points)
        faces.append(tuple(range(k, len(verts))))
        ids.append(m)

    def slab(x, w, d, h, m, top):
        corners = [(x - w, -d), (x + w, -d), (x + w, d), (x - w, d)]
        for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
            face([(a, b, -h), (c, d, -h), (c, d, h), (a, b, h)], m)
        for side in (-1, 1):
            face([(a, b, side * h) for a, b in corners[::side]], top)

    slab(0, 0.5, 0.24, 0.082, 0, 1)
    slab(0, 0.501, 0.241, 0.028, 2, 2)
    slab(0, 0.502, 0.242, 0.021, 0, 0)
    slab(0, 0.105, 0.244, 0.085, 5, 5)
    slab(0, 0.078, 0.247, 0.088, 4, 4)
    for side in (-1, 1):

        def print_face(x, y, w, h, mat=3, side=side):
            face(
                [
                    (side * (x + i * w / 2), y + j * h / 2, side * 0.083)
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
                ],
                mat,
            )

        for s in (-1, 1):
            print_face(s * 0.466, 0, 0.016, 0.42)
            for t in (-1, 1):
                print_face(s * 0.28, t * 0.2, 0.37, 0.017)
        for radius, m, z in ((0.145, 3, 0.083), (0.114, 2, 0.084), (0.09, 5, 0.085)):
            face(
                [
                    (side * (0.284 + radius * cos(a * pi / 8)), radius * sin(a * pi / 8), side * z)
                    for a in range(16)
                ],
                m,
            )
        # 左半分に「円」の角印
        for x in (-0.37, -0.2):
            print_face(x, 0, 0.025, 0.215)
        print_face(-0.285, 0.099, 0.17, 0.023)
        print_face(-0.285, -0.005, 0.17, 0.022)
        print_face(-0.285, 0.044, 0.023, 0.096)
        print_face(-0.22, -0.1, 0.06, 0.02)
    mesh = bpy.data.meshes.new("帯つき札束" + str(index))
    mesh.from_pydata(verts, [], faces)
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", ids)
    mesh.update()
    return mesh


def note(r, pos, size, parent=None, rot=ZERO, color=None):
    i = r.choice((0, 1, 2, 3, 4, 5, 5, 5)) if color is None else color
    o = link("札束", bundle(i), parent, pos)
    o.scale = (size,) * 3
    o.rotation_euler = rot
    return o


@lru_cache(None)
def star():
    me = bpy.data.meshes.new("金の光")
    me.from_pydata(
        [(r * sin(i * pi / 4), 0, 1.45 * r * cos(i * pi / 4)) for i, r in enumerate([1, 0.21] * 4)],
        [],
        [tuple(range(8))],
    )
    me.materials.append(glow("きらめき", (1, 0.76, 0.09), 2.48))
    return me


def glitter(r, n, start, end, bounds, size=0.085, parent=None):
    for _ in range(n):
        p = tuple(r.uniform(a, b) for a, b in bounds)
        root = link("またたき", parent=parent, pos=p)
        link("光", star(), root).visible_shadow = False
        f, w = r.randrange(start, end), size * r.uniform(0.36, 1.15)
        key(root, f - 8, rot=ZERO, scale=TINY)
        key(root, f, rot=(0, 0.45, 0), scale=w)
        key(root, f + 13, rot=(0, 1.55, 0), scale=TINY)


def toss(r, on, a, b, height, size, life=36, coin=False, color=None, parent=None, fan=False):
    """発射点と着地点を結ぶ放物線。硬貨は最初に表をカメラへ向ける。"""
    pivot = link("飛び出す", parent=parent)
    if coin:
        piece = link("一円金貨", T.money(), pivot)
    else:
        piece = note(r, ZERO, 1, pivot, color=color)
    piece.visible_shadow = False
    a, b = Vector(a), Vector(b)
    spin, tilt = r.uniform(-6, 6), r.uniform(-1, 1)
    key(pivot, on - 1, scale=TINY)
    key(pivot, on + 2, scale=size)
    key(pivot, on + life - 4, scale=size)
    key(pivot, on + life, scale=TINY)
    for dt in [*range(0, life, 4), life]:
        u = dt / life
        p = a.lerp(b, u)
        if fan:
            # 手前では細い柱。顔を通り過ぎてから左右へ広げる。
            p.x = a.x + (b.x - a.x) * smooth((u - 0.25) / 0.53)
        p.z += 4 * height * u * (1 - u)
        key(pivot, on + dt, p, (1.32 + spin * u, tilt * sin(u * pi), tilt * (0.45 + 3 * u)))


def desk(pos, parent=None, screen=True):
    root = link("田中さんの机", parent=parent, pos=pos)
    wood = (0.81, 0.59, 0.35)
    if parent is not None:
        # 波乗りの机は右奥が欠けていて、社長がそこから身を乗り出す。
        box((0, -0.249, 0.724), (1.79, 0.342, 0.084), wood, root, 0.012)
        box((-0.411, 0.171, 0.724), (0.968, 0.498, 0.084), wood, root, 0.012)
        box((0, -0.248, 0.667), (1.74, 0.31, 0.041), TEAL, root)
    else:
        box((0, 0, 0.724), (1.79, 0.84, 0.084), wood, root, 0.018)
        box((0, 0, 0.667), (1.74, 0.805, 0.041), TEAL, root)
    for s in (-1, 1):
        box((s * 0.796, 0, 0.33), (0.075, 0.72, 0.66), NAVY, root)
    box((0.565, -0.25, 0.44), (0.43, 0.25, 0.45), WHITE, root, 0.017)
    for z in (0.35, 0.55):
        box((0.565, -0.38, z), (0.4, 0.026, 0.177), T.SILVER, root)
        box((0.565, -0.402, z), (0.14, 0.024, 0.033), INK, root)
    if screen:
        box((-0.61, 0.03, 0.89), (0.048, 0.055, 0.2), INK, root)
        box((-0.61, 0.04, 1.074), (0.47, 0.06, 0.324), INK, root, 0.018)
        box((-0.61, 0.003, 1.074), (0.423, 0.018, 0.277), glow("画面", (0.02, 0.38, 0.73), 0.93), root)
        for i in range(4):
            box((-0.74 + i * 0.082, -0.009, 1.009 + 0.018 * i), (0.049, 0.007, 0.06 + 0.036 * i), WHITE, root)
    box((-0.36, -0.25, 0.785), (0.42, 0.152, 0.031), INK, root, 0.007)
    for j in range(3):
        box((-0.36, -0.29 + 0.04 * j, 0.804), (0.38, 0.024, 0.009), T.SILVER, root)
    return root


def tears(p, nf, start=1):
    m = glow("大粒の涙", (0.009, 0.52, 1), 1.25)
    for s in (-1, 1):
        box((s * 0.071, 0.174, 1.412), (0.039, 0.021, 0.097), m, p, 0.006)
        drop = link("流れる涙", parent=p)
        ball(ZERO, (0.036, 0.029, 0.057), m, drop)
        ball((0, 0.026, 0.019), (0.012, 0.008, 0.013), WHITE, drop)
        for f in range(start, nf + 1, 15):
            for dt, z, w in ((0, 1.45, 0.07), (4, 1.388, 1), (11, 1.19, 1), (14, 1.02, TINY)):
                key(drop, f + dt, (s * (0.069 + 0.004 * dt), 0.183 + 0.004 * dt, z), scale=w)


def replace_arms(p, sides=(-1, 1)):
    """立ち姿の下げた袖と手だけを外し、専用の腕を付けられるようにする。"""
    for obj in p.children:
        if obj.type != "MESH":
            continue
        obj.data = obj.data.copy()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        remove = [v for v in bm.verts if v.co.z < 1.3 and any(v.co.x * s > 0.201 for s in sides)]
        bmesh.ops.delete(bm, geom=remove, context="VERTS")
        bm.to_mesh(obj.data)
        bm.free()


def arm(p, s, elbow, hand, sleeve, skin=PF.VP.SKIN[0]):
    beam((s * 0.27, 0, 1.22), elbow, 0.133, sleeve, p)
    beam(elbow, hand, 0.129, sleeve, p)
    box(hand, (0.14, 0.14, 0.14), skin, p, 0.014)


def dusk():
    FJ.sky((1, 0.25, 0.045), (0.39, 0.028, 0.36), 0.84)
    FJ.sun(32, 210, 2.6, (1, 0.72, 0.43))
    fill((-1, -3, 5), (0, 0, 1.7), power=345, size=5, col=(1, 0.9, 0.84))


def towers(r):
    """街路の両側の夕映え。各階の窓から噴き出す位置を返す。"""
    windows = []
    glass = [
        glow("夕映え" + str(i), c, 0.91)
        for i, c in enumerate(
            (
                (0.18, 0.022, 0.39),
                (0.98, 0.13, 0.042),
                (0.98, 0.37, 0.028),
                (0.013, 0.21, 0.48),
                (0.64, 0.044, 0.26),
            )
        )
    ]
    box((0, 4, -0.09), (32, 55, 0.17), NAVY)
    for x in (-2.8, 2.8):
        for j in range(-4, 10):
            box((x, j * 2, 0.01), (0.18, 1, 0.02), WHITE)
    for side in (-1, 1):
        for k in range(5):
            y = 1.5 + 4.1 * k
            h = r.randrange(6, 12)
            box((side * 5.9, y, h * 0.64), (4, 3.97, h * 1.28), (0.08, 0.017, 0.13))
            for row in range(h):
                z = 0.8 + row * 1.24
                for j in range(3):
                    m = glass[(row // 2 + j + k) % 5]
                    box((side * 3.89, y + (j - 1) * 1.26, z), (0.05, 1.13, 1.012), m)
                    box((side * (4.6 + 1.25 * j), y - 2, z), (1.14, 0.06, 1.012), m)
                    if row < 6 and k < 3:
                        windows.append((side * 3.84, y + (j - 1) * 1.26, z))
    return windows


def wave(r, parent, rows, cols, size, height, y0, travel, nf):
    """一列ごとに親を動かし、奥から手前へ進む波の高さと傾きをつける。"""
    for j in range(rows):
        row = link("波", parent=parent)
        for f in range(1, nf + 6, 5):
            y = y0 + j * size * 0.36 - travel * (f - 1) / nf
            z = height(y, f)
            pitch = math.atan((height(y + 0.08, f) - height(y - 0.08, f)) / 0.16)
            key(row, f, (0.12 * sin(j + f / 11), y, z), (pitch, 0, 0))
        for i in range(cols):
            x = (i - (cols - 1) / 2 + r.uniform(-0.14, 0.14)) * size * 0.78
            note(
                r,
                (x, r.uniform(-0.09, 0.09) * size, r.uniform(-0.13, 0.12) * size),
                size * r.uniform(0.91, 1.22),
                row,
                (r.uniform(-0.48, 0.48), r.uniform(-0.31, 0.31), r.uniform(-0.7, 0.7)),
            )


def z04_tsunami(nf):
    r = random.Random(47)
    raft = link("波乗り")
    man = guy(6, TANAKA, [("down", "happy"), ("down", "blush")], lambda f: int(f % 46 < 16), nf)
    replace_arms(man)
    # 足を開き、両腕を広げてバランスを取る。
    for pose in man.children:
        for v in pose.data.vertices:
            if v.co.z < 0.71:
                v.co.x += math.copysign(0.19 * (0.71 - v.co.z), v.co.x)
    for s in (-1, 1):
        arm(man, s, (s * 0.49, 0.04, 1.24), (s * 0.7, 0.13, 1.32 - 0.18 * s), WHITE)
    dress(man, sit=False)
    man.parent = raft
    boss = guy(12, PRESIDENT, [("down", "worried"), ("down", "shout")], lambda f: int(f % 21 < 8), nf)
    replace_arms(boss)
    dress(boss, True, False)
    boss.parent = raft
    # 机の右端から身を乗り出す。手は天板の手前の縁をつかむ。
    for s in (-1, 1):
        arm(boss, s, (s * 0.27, 0.28, 1.12), (s * 0.244, 0.55, 1.05), G.BLACK)
    tears(boss, nf)
    desk((0, 0, -0.766), raft, False)
    box((-0.71, 0.22, 0.065), (0.32, 0.036, 0.23), INK, raft, 0.009, (0.13, 0, 0))
    box((-0.71, 0.196, 0.065), (0.283, 0.018, 0.196), TEAL, raft)
    for f in range(1, nf + 3, 2):
        key(
            raft,
            f,
            (0.105 * sin(f / 14), 0, 1.29 + 0.13 * sin(f / 9)),
            (0.055 * sin(f / 11), 0.118 * cos(f / 12), 0.12 * sin(f / 19)),
        )
        key(man, f, (-0.235, 0.035, 0), (0.02 * sin(f / 7), 0.099 * sin(f / 9), pi + 0.22 + 0.16 * sin(f / 12)))
        key(boss, f, (0.423, 0.11, -1.014 + 0.026 * sin(f / 3)), (0.02 * sin(f / 4), 0, pi - 0.09))
    dusk()
    fill((2, 1.69, 4), (0, 0, 2), power=335, size=3, col=(1, 0.32, 0.06))
    T.money()
    dolly(68, (1.1, -9.5, 3.8), (-0.88, -6.1, 2.47), (0, 1.38, 2.79), 22, to=(0, 0.38, 2.25))
    # 予告の45コマをひと続きの寄りに収める。
    dolly(145, (-0.18, -3.92, 2.57), (0.23, -3.35, 2.28), (0, 0, 1.96), 32, first=69, to=(0, 0, 1.93))
    dolly(nf, (0.82, -5.35, 2.67), (-0.54, -4.45, 2.38), (0, 0, 2.07), 28, first=146)
    windows = towers(r)
    wave(
        r,
        None,
        101,
        25,
        0.48,
        lambda y, f: (
            0.65 + 0.16 * sin(f / 9 + 2 * y) + 2.35 * math.exp(-(((y - 3.55 - 0.55 * sin(f / 14)) / 1.64) ** 2))
        ),
        -4,
        7,
        nf,
    )
    for x, y, z in windows:
        for j in range(16):
            toss(
                r,
                r.randint(-37, nf),
                (x, y, z),
                (0.4 * x, y - 1, max(0.35, z - 5)),
                r.uniform(0.18, 0.54),
                r.uniform(0.29, 0.51),
                42,
                color=j % 6,
            )
    # 両側の大きな飛沫を色順に並べ、中央の顔は空ける。
    for j in range(1350):
        s = (-1) ** j
        a = (s * r.uniform(0.45, 1.3), r.uniform(0.44, 2.3), r.uniform(0.7, 1.5))
        b = (s * r.uniform(1.36, 2.51), -0.92, 0.47)
        toss(r, r.randint(-44, nf), a, b, r.uniform(0.36, 3.81), r.uniform(0.24, 0.49), 45, color=(j // 34) % 6)
    for j in range(490):
        x = (-1) ** j * r.uniform(0.83, 1.88)
        toss(
            r,
            r.randint(-40, nf),
            (x, 1.2, 5.6),
            (1.1 * x, -0.78, 0.63),
            0.37,
            r.uniform(0.071, 0.16) if j % 3 == 0 else r.uniform(0.35, 0.69),
            39,
            j % 3 == 0,
        )
    glitter(r, 1150, 0, nf, ((-3, 3), (0.2, 3.1), (0.9, 5.64)), 0.127)
    glitter(r, 185, 0, nf, ((-0.98, 0.98), (-0.54, -0.31), (0.75, 1.44)), 0.066)


def clock(hit, minutes):
    root = link("掛け時計", pos=(-0.43, 2.97, 2.28))
    for rad, y, color in ((0.478, 0, INK), (0.45, -0.025, G.gold()), (0.422, -0.051, WHITE)):
        cone((0, y, 0), rad, rad, 0.035, color, root, (pi / 2, 0, 0), 64)
    for i in range(12):
        a = i * pi / 6
        box((0.36 * sin(a), -0.091, 0.36 * cos(a)), (0.028, 0.01, 0.065), INK, root, rot=(0, a, 0))
    for j, length in enumerate((0.231, 0.315, 0.387)):
        pivot = link("針", parent=root, pos=(0, -0.102 - 0.012 * j, 0))
        box((0, 0, length / 2), ((0.042, 0.026, 0.015)[j], 0.011, length), RED if j == 2 else INK, pivot)
        for n in range(-3, 7):
            angle = (pi + (60 * minutes + n) * pi / 21600, (60 * minutes + n) * pi / 1800, n * pi / 30)[j]
            key(pivot, hit + n * FPS, rot=(0, angle, 0))
            if j == 2:
                key(pivot, hit + (n + 1) * FPS - 2, rot=(0, angle, 0))
    ball((0, -0.15, 0), (0.039, 0.02, 0.039), RED, root)


def office(nf, amount):
    BF.office(people_desks=False, city=False)
    ceiling = bpy.data.materials["ceiling_bright"].node_tree.nodes["Principled BSDF"]
    ceiling.inputs["Emission Color"].default_value = (1, 0.49, 0.23, 1)
    bpy.data.materials["carpet"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        0.32,
        0.101,
        0.06,
        1,
    )
    # 夕日の前に低いビル。窓を前後二層にして、寄ると遠景がずれるようにする。
    box((0, 5.97, 1.53), (14, 0.1, 3.12), glow("夕空", (1, 0.19, 0.017), 1.5))
    ball((-1.68, 5.77, 1.95), (0.5, 0.048, 0.5), glow("夕日", (1, 0.72, 0.14), 2.45))
    for i in range(-11, 12):
        h = 1.15 + 0.39 * cos(i * 4)
        box((i * 0.55, 5.55, h / 2), (0.535, 0.17, h), (0.31, 0.081, 0.112))
        for j in range(3):
            box((i * 0.55, 5.46, h - 0.13 - j * 0.2), (0.38, 0.026, 0.058), glow("明かり", GOLD))
    for i in range(-6, 7):
        box((i * 1.39, 4.99, 1.5), (0.06, 0.07, 3), NAVY)
    for z in (0.5, 2.77):
        box((0, 4.99, z), (15, 0.06, 0.08), NAVY)
    box((-0.43, 3.14, 2.42), (1.1, 0.18, 1.16), (0.52, 0.19, 0.07))
    clock(fr(TL.T_RULE) if not amount else 1, amount)
    for s in (-1, 1):
        box((0.88 + s * 0.63, 3.09, 1.25), (0.105, 0.19, 2.5), TEAL)
    box((0.88, 3.09, 2.49), (1.38, 0.19, 0.116), TEAL)
    label("出口", ["出口"], (0.88, 2.985, 2.32), 0.76, 0.26, bg=(0, 107, 85), fg=(255, 255, 255), border=None)
    for s in (-1, 1):
        for j in range(2):
            BF.desk(s * 2.04, 0.47 + 1.82 * j, "同僚の机", random.Random(j))
    fill((-0.82, -1.61, 2.76), (0, 0, 1), power=138, size=3.7, col=(1, 0.81, 0.68))
    fill((-1.42, 2.65, 2.49), (0, 0.31, 1), power=268, size=2.35, col=(1, 0.32, 0.054))
    light = C.point_light((0.12, -0.47, 1.15), 12, GOLD, 0.42)
    for f in range(1, nf + 6, 5):
        light.data.color = COLORS[(f // 10) % 6]
        light.data.energy = (12 if amount or f >= 91 else 4) + 3 * sin(f / 4)
        light.data.keyframe_insert("color", frame=f)
        light.data.keyframe_insert("energy", frame=f)


def counter(p, values):
    box((0, -0.436, 0.544), (1.046, 0.048, 0.244), INK, p, 0.015)
    for i, (f, value) in enumerate(values):
        pivot = link("電光板", parent=p, pos=(0, -0.465, 0.544))
        sign = label(
            "残業代" + value,
            ["残業代 " + value],
            ZERO,
            1,
            0.202,
            pivot,
            bg=(12, 8, 20),
            fg=(255, 187, 25),
            border=(252, 146, 8),
        )
        sign.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.77
        key(pivot, f - 1, scale=TINY)
        key(pivot, f, scale=1)
        if i + 1 < len(values):
            end = values[i + 1][0]
            key(pivot, end - 1, scale=1)
            key(pivot, end, scale=TINY)


def commute(nf, back):
    for j in range(4):
        s = (-1) ** j
        y = 1.1 + 0.84 * (j // 2)
        delay = 10 * j
        x = s * (1.37 + 0.46 * (j // 2))
        if back:
            way = [
                (1, 0.83, 4 + j * 0.27),
                (32 + delay, 0.82, 2.82),
                (62 + delay, x, y),
                (81 + delay, s * 2.05, 0.97 + 1.82 * (j // 2)),
                (nf, s * 2.05, 0.97 + 1.82 * (j // 2), 180),
            ]
        else:
            way = [(1, x, y), (10 + delay, x, y, 180), (48 + delay, 0.86, 2.88), (nf, 0.86, 7.92)]
        p = actor(
            24 + j,
            G.hira(j + 1),
            way,
            nf,
            arms="hold",
            alt="up" if back else None,
            face_at=(74 + delay, "happy") if back else None,
            period=6,
        )
        bag = T.bag(p)
        for f in range(1, nf, 3):
            key(bag, f, (-0.32, 0.15 * sin(f * pi / 6), 0.68), (0.17 * sin(f * pi / 6), 0, 0))
        coat = link("コート", parent=p)
        color = ((0.94, 0.18, 0.014), TEAL, (0.51, 0.032, 0.14), (0.81, 0.48, 0.1))[j]
        box((0, 0, -0.034), (0.465, 0.277, 0.811), color, coat, 0.023)
        for side in (-1, 1):
            box((side * 0.25, 0, 0.222), (0.17, 0.22, 0.26), color, coat, 0.017)
            box((side * 0.103, 0.15, 0.181), (0.103, 0.035, 0.26), NAVY, coat, rot=(0, 0.4 * side, 0))
        for z in (0.05, -0.08, -0.21):
            ball((0, 0.143, z), (0.022, 0.02, 0.022), G.gold(), coat)
        if back:
            on = 62 + delay
            key(coat, on, (0, 0, 0.97))
            key(coat, on + 11, (-s * 0.37, -0.39, 2.34), (1.4, s * 0.45, 1))
            key(coat, on + 26, (-s * 0.81, -0.91, 0.15), (pi / 2, 0, 2.46))
            key(bag, on + 25, scale=1)
            key(bag, on + 35, scale=TINY)
        else:
            key(coat, 1, (0, -0.26, 1.23), (0.42, 0, 0), 0.55)
            key(coat, 11 + delay // 2, (0, 0, 0.97), ZERO, 1)


def fountain(r, start, end, n, pos, height, radius, parent=None, depth=0):
    for j in range(n):
        s = (-1) ** j
        x, y, z = pos
        a = (x + s * r.uniform(0.01, 0.046), y + r.uniform(-0.06, 0.06), z)
        b = (x + s * radius * r.uniform(0.62, 1.31), y + depth + r.uniform(-0.5, 0.4), z - 0.5)
        coin = j % 6 == 0
        toss(
            r,
            r.randrange(start, end),
            a,
            b,
            height * r.uniform(0.69, 1.16),
            r.uniform(0.055, 0.093) if coin else r.uniform(0.18, 0.31),
            r.randint(30, 44),
            coin,
            parent=parent,
            fan=True,
        )


def z00_open(nf):
    r = random.Random(18)
    hit = fr(TL.T_RULE)
    man = dress(
        guy(
            6,
            TANAKA,
            [("down", "happy"), ("hold", "worried"), ("cheek", "surprised"), ("up", "happy"), ("wave", "blush")],
            lambda f: 0 if f < 47 else 1 if f < hit else 2 if f < 100 else 3 + int(f > 129),
            nf,
        ),
        sit=False,
    )
    manager = guy(
        10,
        MANAGER,
        [("down", "neutral"), ("down", "shout"), ("down", "surprised")],
        lambda f: int(43 < f < hit and f % 11 < 7) if f < hit else 2,
        nf,
    )
    replace_arms(manager, (1,))
    dress(manager, sit=False)
    shoulder = link("肩に手を置く", parent=manager, pos=(0.27, 0, 1.22))
    box((0, 0, 0.5), (0.134, 0.134, 1), NAVY, shoulder)
    hand = link("手のひら", parent=manager)
    box(ZERO, (0.14, 0.142, 0.132), PF.VP.SKIN[1], hand, 0.009)
    for f in range(1, nf + 3, 2):
        u = smooth((f - 17) / 28)
        slump = smooth((f - 45) / 13) * (1 - smooth((f - 89) / 7))
        hop = 0.13 * max(0, sin((f - 99) * pi / 12)) if f > 99 else 0
        key(
            man,
            f,
            (-0.35, 0.48, 0.024 * abs(sin(f / 6)) + hop),
            (-0.15 * slump, 0.017 * sin(f / 8), pi + 0.24 * sin(f / 17) + 0.36 * slump),
        )
        key(
            manager,
            f,
            (1.59 - u * 1.12, 1.98 - 1.42 * u, 0.018 * abs(sin(f / 5))),
            (0.012 * sin(f / 3), 0, pi - 0.33 * (1 - u)),
        )
        contact = smooth((f - 33) / 13) * (1 - smooth((f - 92) / 7))
        target = man.location + man.rotation_euler.to_matrix() @ Vector((-0.227, 0, 1.284))
        local = manager.rotation_euler.to_matrix().inverted() @ (target - manager.location)
        palm = Vector((0.29, 0.01, 0.68)).lerp(local, contact)
        v = palm - shoulder.location
        key(hand, f, palm)
        key(shoulder, f, rot=v.to_track_quat("Z", "Y").to_euler(), scale=(1, 1, v.length))
    commute(nf, False)
    office(nf, 0)
    table = desk((0, -0.2, 0))
    counter(table, [(hit + 8 * i, str(2**i) + "円") for i in range(6)])
    T.money()
    dolly(38, (-0.75, -4.48, 1.92), (0.09, -3.89, 1.54), (0, 1.17, 1.31), 26, to=(0, 0.91, 1.45))
    dolly(90, (0.06, -2.67, 1.55), (-0.12, -2.17, 1.46), (0.035, 0.48, 1.38), 30, first=39)
    dolly(nf, (0, -2.8, 1.71), (-0.12, -3.32, 1.95), (0, 0.21, 1.22), 30, first=hit, to=(0, 0.23, 1.41))
    for i in range(4):
        for k in range(2**i):
            x = (k - (2**i - 1) / 2) * 0.237
            toss(r, hit + 8 * i, (0.064, -0.39, 0.82), (2 * x, -0.52, 0.81), 0.53 + 0.095 * i, 0.118, 21, True)
    fountain(r, hit + 28, nf, 180, (0.02, -0.18, 0.84), 1.66, 1.64, depth=4.2)
    glitter(r, 138, hit, nf, ((-0.95, 0.95), (-0.55, 0.26), (0.8, 2.39)), 0.071)


def z01_20min(nf):
    r = random.Random(20)
    man = dress(guy(6, TANAKA, [("up", "happy"), ("wave", "blush")], lambda f: f // 14 % 2, nf), sit=False)
    man.location, man.rotation_euler.z = (-0.466, 0.402, 0), pi + 0.22
    BF.jump_keys(man, 1, nf, period=24, h=0.32)
    commute(nf, True)
    office(nf, 20)
    desk((0, -0.23, 0))
    T.money()
    dolly(60, (0.28, -3.92, 1.82), (-0.3, -3.06, 1.58), (-0.04, 0.19, 1.45), 29)
    dolly(135, (-0.45, -5.12, 2.58), (0.31, -4.66, 2.46), (0, 1.03, 1.14), 22, first=61)
    dolly(nf, (0.22, -3.52, 2.08), (-0.24, -2.97, 1.84), (0, 0.26, 1.48), 30, first=136)
    for j in range(1080):
        a = j * 2.4
        toss(
            r,
            r.randrange(-22, nf),
            (0.34 + 0.14 * cos(a), -0.21 + 0.14 * sin(a), 0.795),
            (0.36 + 0.29 * cos(a + 1), -0.19 + 0.31 * sin(a), 3.43),
            0.42,
            r.uniform(0.22, 0.39),
            24,
            color=(j // 27) % 6,
        )
    fountain(r, -33, nf, 530, (0.37, -0.21, 1.05), 1.95, 2.03, depth=3.42)
    glitter(r, 395, 0, nf, ((-0.84, 1.2), (-0.49, 0.31), (0.81, 2.87)))


def carry(nf, index):
    """机の縁に手を残したまま体が浮き、手が離れたら社長と一緒に出口へ。"""
    start = index * 90 + 1
    worker = guy(
        index + 6,
        TANAKA if not index else G.hira(2),
        [("down", "worried"), ("down", "shout")],
        lambda f: int(f % 16 < 8),
        nf,
    )
    replace_arms(worker)
    dress(worker, sit=False)
    boss = guy(12, PRESIDENT, [("down", "worried"), ("down", "shout")], lambda f: int(f % 15 < 9), nf)
    replace_arms(boss)
    dress(boss, True, False)
    tears(boss, nf)
    team = link("抱えて運ぶ")
    worker.parent = boss.parent = team
    key(team, start - 1, scale=TINY)
    key(team, start, scale=1)
    key(team, start + 89, scale=1)
    key(team, start + 90, scale=TINY)
    for s in (-1, 1):
        arm(boss, s, (0.31 + s * 0.23, 0.25, 1.03), (0.81 + s * 0.16, 0.44, 1.099), G.BLACK)
    grips = [link("しがみつく腕", parent=worker, pos=(s * 0.27, 0, 1.22)) for s in (-1, 1)]
    for grip in grips:
        box((0, 0, 0.5), (0.128, 0.128, 1), T.mat(TANAKA["top"] if not index else G.hira(2)["top"]), grip)
        box((0, 0, 1), (0.146, 0.144, 0.196), PF.VP.SKIN[(index + 6) % 3], grip, 0.01)
    for dt in range(92):
        f = start + dt
        u = smooth((dt - 15) / 29)
        run = smooth((dt - 48) / 41)
        bob = abs(sin(dt * pi / 7)) * 0.067
        key(team, f, (0.777 * run, 3.61 * run, bob))
        key(boss, f, (0.46 + 0.058 * (1 - u), 0.65, 0.21), (0.04 * sin(dt / 5), 0, pi - 0.08))
        key(worker, f, (-0.22, 0.36, 0.13 + 0.41 * u), (-0.044, 0.14 * u + 0.06 * sin(dt / 3), pi))
        for s, grip in zip((-1, 1), grips):
            target = Vector((-0.27 - s * 0.177, -0.004, 1.024 - bob))
            local = worker.rotation_euler.to_matrix().inverted() @ (target - worker.location)
            end = local.lerp(Vector((s * 0.41, 0.14, 1.696 + 0.099 * sin(dt * 0.46 + s))), smooth((dt - 41) / 9))
            v = end - grip.location
            key(grip, f, rot=v.to_track_quat("Z", "Y").to_euler(), scale=(1, 1, v.length))


def z02_boss(nf):
    r = random.Random(30)
    carry(nf, 0)
    carry(nf, 1)
    office(nf, 30)
    desk((-0.3, -0.45, 0.23), screen=False)
    T.money()
    for on in (1, 91):
        dolly(
            on + 48,
            (-0.47, -3.21, 1.86),
            (0.02, -2.53, 1.81),
            (0.01, 0.33, 1.54),
            30,
            first=on,
            to=(0.02, 0.37, 1.774),
        )
        dolly(
            on + 89,
            (-0.46, -3.34, 2.45),
            (-0.24, -2.3, 2.13),
            (0.02, 0.4, 1.54),
            25,
            first=on + 49,
            to=(0.81, 2.81, 1.58),
        )
    wave(r, None, 69, 29, 0.37, lambda y, f: 0.846 + 0.046 * sin(6 * y + f / 6), -3.75, 1, nf)
    for j in range(366):
        s = (-1) ** j
        x = s * r.uniform(0.66, 1.65)
        toss(r, r.randint(-22, nf), (x, 0.18, 0.84), (x * 1.57, -1, 0.81), r.uniform(0.18, 0.78), 0.243, 26)
    glitter(r, 249, 0, nf, ((-1.71, 1.71), (-1.53, 0.21), (0.74, 1.19)))


def z03_toilet(nf):
    r = random.Random(40)
    hit = fr(2.6)
    chief = dress(
        guy(
            16,
            PF.KACHO,
            [("hold", "happy"), ("hold", "surprised"), (("hold", "wave"), "worried")],
            lambda f: 0 if f < hit + 10 else 1 if f < 139 else 2,
            nf,
            pose="sit",
        )
    )
    phone = link("スマホ", parent=chief, pos=(-0.084, 0.412, 0.559))
    box(ZERO, (0.155, 0.034, 0.276), INK, phone, 0.015)
    box((0, -0.019, 0), (0.131, 0.01, 0.238), glow("スマホの光", (0.02, 0.67, 1)), phone)
    ball((0.045, 0.019, 0.1), (0.02, 0.01, 0.02), T.SILVER, phone)
    for f in range(1, nf + 3, 2):
        key(
            chief,
            f,
            (0, 1.28, 0.394 + 0.12 * abs(sin((f - hit) * pi / 21)) * smooth((f - hit) / 8)),
            (-0.14 + 0.16 * smooth((f - hit) / 9), 0, pi + 0.13 * sin(f / 9)),
        )
        key(phone, f, rot=(-0.234 + 0.13 * sin(f / 6), 0, 0))
    FJ.room((0.23, 0.26, 0.55), 0.17)
    tile = (0.17, 0.29, 0.39)
    box((0, 0, -0.075), (11, 15, 0.15), tile)
    box((0, 2.16, 1.72), (10, 0.23, 3.46), NAVY)
    box((0, 1.62, 0.486), (0.53, 0.31, 0.9), WHITE, b=0.054)
    cone((0, 1.125, 0), 0.171, 0.317, 0.433, WHITE, n=32)
    ball((0, 1.11, 0.44), (0.34, 0.45, 0.078), WHITE)
    for j in range(-6, 7):
        box((j * 0.47, -1.29, 0.001), (0.012, 6.42, 0.004), INK)
        box((0, j * 0.47, 0.001), (8, 0.012, 0.004), INK)
    for x in (-2.22, -0.74, 0.74, 2.22):
        box((x, 1.01, 1.25), (0.121, 2.03, 2.5), tile)
        box((x, -0.05, 1.25), (0.132, 0.07, 2.49), T.SILVER)
    box((0, 0, 2.477), (6, 0.19, 0.144), tile)
    label("トイレ", ["トイレ"], (0, -0.132, 2.684), 1.29, 0.38, bg=(8, 59, 111), fg=(255, 255, 255), border=None)
    door = link("吹き飛ぶドア")
    for j in (-1, 0, 1):
        p = door if j == 0 else link("隣の個室", pos=(j * 1.48, 0, 1.246))
        box(ZERO, (1.28, 0.081, 2.155), (0.13, 0.33, 0.43), p, 0.02)
        box((0, -0.048, 0.753), (0.25, 0.049, 0.088), INK, p)
        box((0, -0.075, 0.753), (0.154, 0.012, 0.046), RED if not j else TEAL, p)
        box((0.49, -0.112, -0.13), (0.046, 0.102, 0.39), T.SILVER, p, 0.015)
    for dt in range(0, 35, 2):
        t = dt / FPS
        key(door, hit + dt, (4.91 * t, -4.2 * t, 1.246 + 3.69 * t - 4.5 * t * t), (-3.57 * t, 5 * t, 3.42 * t))
    for f in range(1, hit, 3):
        key(door, f, (0.018 * (f / hit) ** 2 * sin(f * 2), 0, 1.246), (0, 0.013 * sin(f) * f / hit, 0))
    cracks = link("すき間の光", pos=(0, 0.07, 0))
    for s in (-1, 1):
        box((s * 0.667, 0, 1.22), (0.065, 0.051, 2.38), GF.rainbow_mat("たて", strength=2.24), cracks)
    box((0, 0, 0.092), (1.38, 0.07, 0.184), GF.rainbow_mat("よこ", "X", strength=2.28), cracks)
    key(cracks, hit, scale=1)
    key(cracks, hit + 2, scale=TINY)
    for j, c in enumerate(COLORS):
        x = (j - 2.5) * 0.219
        light = C.point_light((x, -0.131, 0.083), 5, c, 0.22)
        for f in range(1, nf + 4, 3):
            light.data.energy = (8 + 6 * sin(f / 4 + j)) * (1 + 1.3 * smooth((f - 36) / 37))
            light.data.keyframe_insert("energy", frame=f)
    lamp = C.point_light((0.11, 0.34, 2.12), 0, (1, 0.63, 0.31), 0.57)
    for f, power in ((1, 7), (hit - 1, 14), (hit + 6, 119), (hit + 16, 61)):
        lamp.data.energy = power
        lamp.data.keyframe_insert("energy", frame=f)
    fill((0, -2.39, 2.89), (0, 0, 1.3), power=85, size=3, col=(0.45, 0.61, 1))
    T.money()
    # 消灯後の手前のフロアから人のいない通路を抜けて、光のもれる扉へ。
    for s in (-1, 1):
        box((s * 1.59, -3.74, 0.72), (1.39, 0.71, 0.058), tile)
        box((s * 1.48, -3.74, 0.93), (0.69, 0.061, 0.396), INK)
        box((s * 1.48, -3.74, 0.393), (0.078, 0.42, 0.72), NAVY)
        link("空席", G.chair("事務"), pos=(s * 1.52, -4.41, 0))
    dolly(hit, (-0.29, -6.65, 1.95), (0.07, -2.32, 0.86), (0, 0, 1.37), 27, to=(0, 0, 0.48))
    dolly(125, (0, -4.36, 1.66), (0.1, -3.49, 1.73), (0, 0.81, 1.27), 28, first=hit + 1)
    dolly(nf, (0.1, -2.08, 1.61), (-0.16, -1.66, 1.48), (0, 1.11, 1.22), 31, first=126)
    river = link("廊下にあふれる")
    key(river, hit - 1, scale=TINY)
    key(river, hit, (0, 4.84, 0), scale=1)
    key(river, hit + 44, (0, 0, 0))
    wave(r, river, 61, 22, 0.31, lambda y, f: 0.22 + 0.088 * sin(5 * y + f / 5), -4.35, 1.5, nf)
    for j in range(980):
        s = (-1) ** j
        x = s * r.uniform(0.34, 0.57)
        toss(
            r,
            r.randrange(hit, nf),
            (x, 1.18, 0.44),
            (s * r.uniform(0.86, 1.79), -1.4, 0.23),
            r.uniform(0.91, 2.05),
            0.068 if j % 4 == 0 else r.uniform(0.16, 0.32),
            41,
            j % 4 == 0,
        )
    glitter(r, 320, hit, nf, ((-1.21, 1.21), (-0.19, 0.79), (0.3, 2.5)), 0.069)


@lru_cache(None)
def lifesaver():
    # 紅白の浮き輪。白い帯を4か所に巻く。
    verts, faces, ids = [], [], []
    for i in range(48):
        a = tau * i / 48
        for j in range(10):
            b = tau * j / 10
            radius = 0.438 + 0.101 * cos(b)
            verts.append((radius * cos(a), radius * sin(a), 0.101 * sin(b)))
            k, l = i * 10 + j, i * 10 + (j + 1) % 10
            faces.append((k, (k + 10) % 480, (l + 10) % 480, l))
            ids.append(int(i % 12 < 4))
    me = bpy.data.meshes.new("浮き輪")
    me.from_pydata(verts, [], faces)
    for color in (RED, WHITE):
        me.materials.append(T.mat(color))
    me.polygons.foreach_set("material_index", ids)
    me.update()
    return me


def z05_diet(nf):
    r = random.Random(50)
    flood = link("札束の水位")
    for j in range(11):
        p = guy(
            30 + j,
            BF.giin(r),
            [(("hold", "up"), "worried"), (("hold", "wave"), "shout")],
            lambda f, j=j: (f // 9 + j) % 2,
            nf,
        )
        dress(p, True, False)
        p.parent = flood
        link("浮き輪", lifesaver(), p, (0, 0, 0.95))
        x, y = (
            ((-0.54, 0.29), (0.68, 0.66))[j] if j < 2 else (((j - 2) % 5 - 2) * 1.52, 2.46 + 1.74 * ((j - 2) // 5))
        )
        for f in range(1, nf + 4, 3):
            key(
                p,
                f,
                (x + 0.15 * sin(f / 13 + j), y + 0.22 * cos(f / 15 + j), -0.856 + 0.132 * sin(f / 6 + j)),
                (0.078 * sin(f / 6), 0.136 * cos(f / 5 + j), pi - 0.22 * x + 0.29 * sin(f / 9)),
            )
    building = link("議事堂")
    before = set(bpy.data.objects)
    BF.diet_building()
    for o in set(bpy.data.objects) - before:
        if o.type == "LIGHT":
            o.data.energy *= 0.36
        elif o.active_material and o.active_material.name.startswith("bld_w"):
            o.hide_render = True
        elif o.parent is None:
            o.parent = building
    building.scale = (0.43,) * 3
    dusk()
    fill((0, -3, 14), (0, 0, 10), power=760, size=6, col=(1, 0.83, 0.71))

    def level(f):
        return 0.94 + 14.76 * smooth((f - 1) / 180)

    for f in range(1, nf + 2, 2):
        key(flood, f, (0, 0, level(f)))

    def follow(first, last, a, b, target, lens):
        def pos(f):
            v = Vector(a).lerp(Vector(b), smooth((f - first) / (last - first)))
            return (v.x, v.y, v.z + level(f))

        PF.track_cam(pos, lambda f: (0, target[0], level(f) + target[1]), first, last, lens)

    follow(1, 52, (1, -17, 6.3), (-0.74, -12, 4.1), (3, 4.4), 23)
    follow(53, 116, (-0.5, -4.2, 1.24), (0.35, -3.17, 1.1), (0.5, 0.41), 29)
    follow(117, nf, (0.18, -7, 2.6), (-0.29, -4.1, 1.53), (1.61, 0.64), 25)
    box((0, 3, -0.245), (38, 31, 0.15), (0.65, 0.25, 0.012), flood)
    wave(r, flood, 94, 48, 0.67, lambda y, f: 0.049 * sin(y * 3.6 + f / 5), -6, 5, nf)
    for j in range(740):
        x, y = r.uniform(-7, 7), r.uniform(1.16, 7)
        toss(
            r,
            r.randrange(-52, nf),
            (x, y, 9.6),
            (x + 1.7, y - 1.21, 0),
            0.45,
            r.uniform(0.3, 0.65),
            54,
            color=5 if j % 3 else None,
            parent=flood,
        )
    glitter(r, 480, 0, nf, ((-3.5, 3.5), (-0.67, 4.9), (0.07, 4.68)), 0.092, flood)


def z06_earth(nf):
    r = random.Random(60)
    T.space()
    planet = T.planet(ZERO, 1.63)
    money = T.money()
    world = link("回る地球")
    planet.parent = world
    key(planet, 67, scale=1.63)
    key(planet, 102, scale=1.31)
    for f in range(1, nf + 3, 2):
        key(
            world,
            f,
            rot=(
                0.08 + 0.17 * smooth((f - 66) / 65),
                0.057 * sin(f / 30),
                -0.19 + 0.0043 * f + 0.81 * smooth((f - 93) / 83),
            ),
        )
    dolly(nf, (-0.15, -8.23, 1.45), (0.67, -11.68, 2.46), ZERO, 32, to=(0, 0, -0.29))
    # 6枚の面の法線を決め、同じ札束を球面から各面の格子点へ移す。
    # 反対の面の目は足すと7。大きな金の目は小口の外に浮き出る。
    dots = [
        ((0, 0),),
        ((-1, 1), (1, -1)),
        ((-1, 1), (0, 0), (1, -1)),
        ((-1, 1), (-1, -1), (1, 1), (1, -1)),
        ((-1, 1), (-1, -1), (0, 0), (1, 1), (1, -1)),
        tuple((x, y) for x in (-1, 1) for y in (-1, 0, 1)),
    ]
    axes = [(0, -1, 0), (1, 0, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0), (0, 1, 0)]
    for i, axis in enumerate(axes):
        panel = link("さいころの面", parent=world)
        panel.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
        core = link("札の中身", parent=panel)
        box((0, 0, 0.76), (3, 3, 1.52), (0.48, 0.21, 0.009), core)
        key(core, 66, scale=0.53)
        key(core, 109, scale=1)
        for j in range(12):
            for k in range(24):
                end = Vector(((j - 5.5) * 0.25, (k - 11.5) * 0.125, 1.55))
                normal = end.normalized()
                start = normal * 1.675
                p = link("球から立方体へ", parent=panel)
                note(r, ZERO, 0.262, p, color=(k // 4 + i) % 6 if j % 4 else 5)
                rot = normal.to_track_quat("Z", "Y").to_euler()
                on = r.randint(18, 56) + int(7 * normal.y)
                key(p, on, start, rot, TINY)
                key(p, on + 11, scale=1)
                key(p, 69 + r.randint(0, 6), start, rot)
                key(p, 102 + r.randint(0, 8), end, ZERO)
        for x, y in dots[i]:
            pip = link("さいころの目", parent=panel, pos=(0.86 * x, 0.86 * y, 1.593))
            radius = 0.49 if not i else 0.294
            cone(ZERO, radius, radius, 0.046, INK, pip, n=36)
            cone((0, 0, 0.049), radius * 0.85, radius * 0.85, 0.025, RED if not i else G.gold(), pip, n=36)
            G.pop(pip, 105 + i * 2)
    orbit = link("金貨の輪")
    orbit.rotation_euler = (0.17, -0.29, 0)
    wheel = link("公転", parent=orbit)
    for f in range(1, nf + 4, 3):
        key(wheel, f, rot=(0, 0, f * 0.031), scale=0.72 + 0.28 * smooth((f - 41) / 37))
    for j in range(165):
        a = tau * j / 55 + 0.033 * (j // 55)
        radius = 2.86 + 0.29 * (j // 55)
        o = link("金貨", money, wheel, (radius * cos(a), radius * sin(a), 0.046 * sin(8 * a)))
        o.rotation_euler = (0.68 * sin(4 * a), 0.56, a)
        o.scale = (0.144,) * 3
    for j in range(6):
        a = tau * j / 6
        pivot = link("虹の光", parent=world)
        beam((0, 0, 0), (4.2 * cos(a), 0, 4.2 * sin(a)), 0.052, glow("光線" + str(j), COLORS[j]), pivot)
        key(pivot, 68, (0, 2.76, 0), scale=TINY)
        key(pivot, 76, scale=1.31)
        key(pivot, 101, scale=TINY)
    glitter(r, 800, 0, nf, ((-3.84, 3.84), (-0.1, 2.76), (-3.64, 3.64)), 0.094)


def wife(nf):
    hair, rose, apron = (0.137, 0.034, 0.019), (0.85, 0.039, 0.152), (1, 0.76, 0.43)
    look = L(WIFE, hair=hair, top=rose, bottom=(0.18, 0.047, 0.134), skin=PF.VP.SKIN[2])
    p = guy(80, look, [("down", "neutral"), ("down", "angry")], lambda f: int(f >= 133), nf)
    replace_arms(p)
    for s in (-1, 1):
        box((s * 0.183, 0.036, 1.479), (0.064, 0.24, 0.346), hair, p, 0.015)
        box((s * 0.186, 0.078, 1.336), (0.063, 0.139, 0.223), hair, p, 0.015)
        ball((s * 0.189, 0.127, 1.359), (0.028, 0.032, 0.039), G.gold(), p)
        box((s * 0.097, 0.17, 1.493), (0.041, 0.005, 0.017), hair, p)
        box((s * 0.109, 0.17, 1.427), (0.049, 0.006, 0.024), (0.99, 0.21, 0.19), p, 0.003)
        box((s * 0.135, 0.12, 1.19), (0.058, 0.034, 0.18), apron, p)
    # 右肩にたらしたポニーテール。口紅はせりふの間だけ開閉。
    ball((-0.186, -0.215, 1.574), (0.139, 0.13, 0.15), hair, p)
    box((-0.294, -0.193, 1.431), (0.16, 0.16, 0.34), hair, p, 0.027, (0, 0.21, 0))
    box((-0.359, -0.19, 1.192), (0.125, 0.138, 0.232), hair, p, 0.017, (0, 0.32, 0))
    box((-0.269, -0.175, 1.536), (0.197, 0.186, 0.072), rose, p, 0.016)
    lips = link("口紅", parent=p, pos=(0, 0.174, 1.387))
    box(ZERO, (0.096, 0.009, 0.033), (0.77, 0.005, 0.054), lips, 0.004)
    box((0, 0.006, 0), (0.065, 0.005, 0.01), (0.26, 0.001, 0.028), lips)
    cone((0, 0, 0.276), 0.363, 0.222, 0.591, rose, p, n=16).scale.y = 0.76
    box((0, 0.132, 1.025), (0.319, 0.037, 0.363), apron, p, 0.014)
    box((0, 0.001, 0.859), (0.482, 0.384, 0.079), TEAL, p, 0.013)
    box((0, 0.218, 0.593), (0.441, 0.04, 0.464), apron, p, 0.019, (-0.19, 0, 0))
    box((0, 0.251, 0.57), (0.252, 0.044, 0.126), rose, p, 0.011, (-0.17, 0, 0))
    folded = link("腕組み", parent=p)
    for s in (-1, 1):
        z = 1.057 + 0.07 * s
        arm(folded, s, (s * 0.296, 0.154, z - 0.067), (-s * 0.192, 0.276, z), rose, look["skin"])
    for f in range(1, nf + 3, 2):
        talk = 133 <= f <= 224
        u = smooth((f - 122) / 15)
        key(lips, f, scale=(1, 1, 1 + 0.73 * (talk and f % 10 < 6)))
        key(folded, f, rot=(0, 0, 0.044 * sin(f / 5)), pos=(0, 0, -0.125 * (1 - u)))
        key(p, f, (0.554, 0.372, 0.014), (-0.058 * u + 0.023 * sin(f / 5) * talk, 0, pi - 0.61 + 0.29 * u))
    return p


def invoice(nf):
    # 紙の下端は床下に隠し、上端の見出しは同じ大きさで送る。
    paper = link("天井まで続く請求書")
    box((0, 0, -1.84), (0.954, 0.042, 3.68), (0.99, 0.93, 0.73), paper, 0.009)
    label(
        "請求書",
        ["請求書"],
        (0, -0.028, -0.174),
        0.914,
        0.297,
        paper,
        bg=(183, 10, 27),
        fg=(255, 255, 255),
        border=None,
    )
    label("家事", ["家事 30年分"], (0, -0.029, -0.456), 0.921, 0.213, paper)
    items = ["ごはん", "洗たく", "そうじ", "お皿洗い", "買い物", "お弁当", "ごみ出し"]
    for j in range(21):
        z = -0.686 - 0.139 * j
        word = items[j % len(items)]
        label("家事" + word, [word], (-0.184, -0.03, z), 0.41, 0.124, paper, border=None)
        box((0.203, -0.027, z), (0.288 - 0.04 * (j % 3), 0.012, 0.022), INK, paper)
        box((0, -0.027, z - 0.067), (0.844, 0.012, 0.006), G.RED, paper)
    for s in (-1, 1):
        for j in range(42):
            box((s * 0.432, -0.026, -0.607 - 0.072 * j), (0.028, 0.012, 0.027), (0.38, 0.23, 0.16), paper)
    for f in range(1, nf + 3, 2):
        u = smooth((f - 132) / 84)
        key(
            paper, f, (0.055 + 0.045 * sin(f / 8), 1.19, -0.02 + 3.65 * u), (0, -0.045 + 0.025 * sin(f / 8), -0.06)
        )


def cart():
    p = link("台車")
    box(ZERO, (0.972, 0.824, 0.124), TEAL, p, 0.031)
    for s in (-1, 1):
        box((s * 0.231, 0.409, 0.394), (0.037, 0.04, 0.81), T.SILVER, p)
        for t in (-1, 1):
            cone((s * 0.38, t * 0.309, -0.113), 0.104, 0.104, 0.094, INK, p, (0, pi / 2, 0))
            cone((s * 0.38, t * 0.309, -0.113), 0.056, 0.056, 0.098, T.SILVER, p, (0, pi / 2, 0))
    box((0, 0.41, 0.776), (0.521, 0.072, 0.066), INK, p, 0.012)
    return p


def z07_home(nf):
    r = random.Random(307)
    wife(nf)
    man = link("ただいま")
    for j, (pose, skin, face, arms) in enumerate(
        [
            ("walk1", TANAKA["skin"], "happy", "hold"),
            ("walk2", TANAKA["skin"], "happy", "hold"),
            ("stand", TANAKA["skin"], "blush", "hold"),
            ("stand", TANAKA["skin"], "surprised", "cheek"),
            ("stand", (0.12, 0.48, 0.87), "worried", "cheek"),
            ("stand", (0.12, 0.48, 0.87), "shout", "up"),
        ]
    ):
        p = link("田中さん", parent=man, pos=(0, 0, -0.88))
        body = FJ.person_mesh(6, pose, arms, L(TANAKA, skin=skin, face=face))
        link("表情", body, p)
        dress(p, sit=False)
        last = None
        for f in range(1, nf + 1):
            active = f // 8 % 2 if f < 105 else 2 if f < 133 else 3 if f < 176 else 4 if f < 226 else 5
            if last != active:
                key(p, f, scale=1 if active == j else TINY)
                last = active
        FJ.set_interp(p, "CONSTANT")
    trolley = cart()
    G.home_room()
    box((0, 1, 3.73), (10, 11, 0.152), (0.93, 0.71, 0.49))
    fill((0.75, -1.391, 2.62), (0.1, 0.31, 1.1), power=99, size=3.1, col=(1, 0.86, 0.69))
    invoice(nf)
    T.money()
    for f in range(1, nf + 1):
        walk = smooth((f - 1) / 108)
        flip = smooth((f - 225) / 34)
        recoil = smooth((f - 133) / 15)
        hop = 4 * flip * (1 - flip)
        bounce = max(0, sin((f - 259) * pi / 14)) * 0.16 if 259 <= f <= 273 else 0
        x, y = -0.77 + 0.14 * walk, 3.47 - 2.95 * walk
        key(
            man,
            f,
            (
                x + 0.185 * flip,
                y - 0.19 * flip,
                0.894 + 0.033 * abs(sin(f * pi / 8)) * (f < 105) + 0.94 * hop + bounce,
            ),
            (0.12 * recoil * (1 - flip), pi * flip, pi + 0.47 * recoil * (1 - flip) + 0.035 * sin(f / 4)),
        )
        key(
            trolley,
            f,
            (x - 0.105 * walk - 0.43 * flip, y - 0.77 + 0.21 * flip, 0.22 + 0.91 * hop + 0.214 * flip + bounce),
            (0, -1.64 * flip, 0.03 * sin(f / 6)),
        )
    dolly(132, (-1.91, -1.37, 1.763), (-1.17, -2.93, 1.66), (-0.74, 2.96, 1.17), 33, to=(-0.596, 0.34, 1.08))
    dolly(216, (-0.18, -3.16, 1.58), (0.17, -2.85, 1.51), (0.01, 0.42, 1.31), 30, first=133)
    dolly(
        nf, (0.12, -4.28, 1.69), (0.02, -3.71, 1.46), (-0.128, 0.22, 1.44), 28, first=217, to=(-0.126, 0.22, 1.19)
    )
    # 整然と積んだ山が、回転する台車から一段ずつ崩れる。
    for j in range(18):
        for k in range(5):
            count = 3 if j < 11 else 2 if j < 16 else 1
            for i in range(count):
                x = (i - (count - 1) * 0.5) * 0.291 + 0.015 * sin(j)
                a = (x, (k - 2) * 0.145, 0.089 + j * 0.049)
                p = link("荷崩れ", parent=trolley)
                note(r, ZERO, 0.288, p, (0, 0, r.uniform(-0.055, 0.055)))
                on = 230 + (18 - j) // 3
                key(p, on, a, ZERO, 1)
                key(p, on + 8, (x - 0.34, a[1], a[2] + 0.32), (0.67, 0.55, 0.27), 1)
                key(p, on + 19, (x - 0.97, a[1], a[2] + 0.69), (1.5, 1.21, 1), TINY)
    for j in range(214):
        x = r.uniform(-1.65, 0.74)
        on, life = r.randint(234, 250), r.randint(18, 32)
        end = (x, r.uniform(-1.12, -0.52), r.uniform(0.04, 0.13))
        toss(r, on, (-0.97, -0.22, 1.08), end, r.uniform(0.13, 1.13), r.uniform(0.18, 0.32), life)
        heap = link("床に落ちる", pos=end)
        note(r, ZERO, 0.292, heap, rot=(0.12, 0.18, j))
        key(heap, on + life - 4, scale=TINY)
        key(heap, on + life, scale=1)
    glitter(r, 183, 0, 133, ((-0.49, 0.49), (-0.412, 0.34), (0.334, 1.12)), 0.061, trolley)


if __name__ == "__main__":
    main()
