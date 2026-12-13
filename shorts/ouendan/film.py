"""もしも本音を隠すと、背中に本音を叫ぶ応援団が現れたら？
python3 film.py 場面名 出力フォルダ [step] [最初 最後]
コマは1から。チラ見せと最後のカードは compose.py だけで作る。
"""
import importlib.util
import math
import os
import random
import sys
from functools import lru_cache
from math import cos, sin, pi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # ほかの版より先に読む

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("gc_film", os.path.join(HERE, "..", "gacha", "film.py"))
GF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(GF)
KF = GF.KF
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
from mathutils import Vector, Matrix

for mod in (GF, KF, UF, BF, PF, FJ, SG, PF.VP):
    mod.ASSETS = os.path.join(HERE, "assets")

FPS, fr = TL.FPS, C.frame_of
person, actor, L, fill = PF.person, PF.actor, PF.L, PF.fill
guy, drive = UF.guy, UF.drive
worker, giin = BF.worker, BF.giin
TANAKA, WIFE = BF.TANAKA, BF.WIFE
smooth, lerp = PF.smooth, PF.lerp3
ZERO = (0, 0, 0)


def link(name, mesh=None, parent=None, pos=ZERO):
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    return obj


def key(obj, f, pos=None, rot=None, scale=None):
    if scale is not None and isinstance(scale, (float, int)):
        scale = (scale,) * 3
    for prop, value in (("location", pos), ("rotation_euler", rot), ("scale", scale)):
        if value is not None:
            setattr(obj, prop, value)
            obj.keyframe_insert(prop, frame=f)


def parent_animations():
    """既存の人物のポーズ切替のキーも Empty に移す。"""
    for obj in list(bpy.data.objects):
        if obj.type != 'MESH' or not obj.animation_data or not obj.animation_data.action:
            continue
        pivot = link(obj.name + "_動き", parent=obj.parent)
        pivot.matrix_basis = obj.matrix_basis
        anim = pivot.animation_data_create()
        anim.action = obj.animation_data.action
        if hasattr(anim, "action_slot"):
            anim.action_slot = obj.animation_data.action_slot
        obj.animation_data_clear()
        obj.parent = pivot
        obj.matrix_basis = Matrix.Identity(4)


def dolly(nf, start, end, target, lens=25, first=1, to=None):
    def u(f):
        return smooth((f - first) / (nf - first))
    return PF.track_cam(lambda f: lerp(start, end, u(f)),
                        lambda f: lerp(target, to or target, u(f)), first, nf, lens)


def label(name, lines, pos, w, h, parent=None, bg=(255, 246, 215), fg=(48, 26, 14), border=(193, 122, 32)):
    height = int(1000 * h / w)
    text = [(t, int(min(895 / len(t), height * 0.79 / len(lines))), fg) for t in lines]
    path = BF.paper_tex(name + ".png", text, size=(1000, height), bg=bg, border=border)
    sign = PF.sign(pos, w, h, path, name, emit=0.38)
    sign.parent = parent
    return sign


def pop(obj, on, off=None, size=1):
    if on > 1:
        for f, k in ((on-1, 0.0001), (on+3, 1.09), (on+7, 1)):
            key(obj, f, scale=k*size)
    else:
        obj.scale = (size,)*3
    if off:
        for f, k in ((off-5, 1), (off-3, 1.08), (off, 0.0001)):
            key(obj, f, scale=k*size)


@lru_cache(None)
def uniform():
    """元のドット顔を残し、腕は肩を軸に振れるよう別にする。正面は +y。"""
    import bmesh
    black = (0.009, 0.012, 0.023)
    suit = W.mat("詰め襟", black)
    red = W.mat("たすき", (0.82, 0.006, 0.015), emit=(1, 0.002, 0.005), emit_strength=0.25)
    gold = W.mat("金ボタン", (1, 0.54, 0.04), 0.32)
    white = W.mat("結び目", (0.98, 0.98, 0.95))
    look = dict(top=black, bottom=black, band=True, face="shout", hair=(0.026, 0.02, 0.018))
    base = FJ.person_mesh(0, "stand", "down", look).copy()
    bm = bmesh.new()
    bm.from_mesh(base)
    # 直立姿勢の左右の袖と手は、胴から独立した四角い部品。
    arms = [v for v in bm.verts if abs(v.co.x) > 0.2 and v.co.z < 1.31]
    bmesh.ops.delete(bm, geom=arms, context='VERTS')
    bm.to_mesh(base)
    bm.free()
    parts = [link("団員", base),
             W.box((0, 0, 1.3), (0.31, 0.245, 0.093), suit, bevel=0),
             W.box((0, 0.134, 1.052), (0.112, 0.025, 0.651), red, rot=(0, 0.65, 0), bevel=0),
             W.box((0, -0.124, 1.052), (0.112, 0.025, 0.651), red, rot=(0, 0.65, 0), bevel=0)]
    for i in (0, 1, 3, 4):
        parts.append(F._ball(0.025, (0, 0.122, 0.84+i*0.107), gold, sub=1))
    for s in (-1, 1):
        parts.append(W.box((0.16*s, -0.23, 1.57), (0.28, 0.042, 0.063), white, rot=(0, s*0.36, 0), bevel=0))
    body = F._join(parts, "学ランとはちまき")
    sleeve = F._join([W.box((0, 0, 0.22), (0.138, 0.14, 0.57), suit, bevel=0),
                      W.box((0, 0, 0.46), (0.14, 0.142, 0.027), gold, bevel=0),
                      W.box((0, 0, 0.564), (0.145, 0.15, 0.14), W.mat("拳", PF.VP.SKIN[0]), bevel=0.009)], "袖と拳")
    return body, sleeve


@lru_cache(None)
def equipment():
    """うねった布に文字を貼る。旗竿、太鼓、ばちも一つずつ作って共有。"""
    path = BF.paper_tex("大旗.png", [("本音", 420, (201, 5, 22))], (1000, 536),
                        bg=(255, 253, 240), border=(209, 32, 24))
    cloth = C.img_mat("旗の表", path)
    verts, faces = [], []
    for i in range(25):
        u = i/24
        for v in (0, 1):
            verts.append((1.53*u, 0.079*sin(10*u+v*0.65), 1.91+0.82*v+0.065*sin(7*u)*u))
        if i:
            j = i*2
            faces.append((j-2, j, j+1, j-1))
    flag = W.mesh_from("大旗", verts, faces, cloth)
    uv = flag.data.uv_layers.new()
    for loop in flag.data.loops:
        i = loop.vertex_index
        uv.data[loop.index].uv = (i//2 / 24, i%2)
    wood = W.mat("樫の木", (0.31, 0.115, 0.042))
    brass = W.mat("真鍮", (0.96, 0.52, 0.04), 0.25)
    banner = F._join([flag, F._cyl(0.026, 0.023, 2.5, (0, 0, 1.52), wood),
                      F._ball(0.065, (0, 0, 2.8), brass)], "本音の旗")
    lacquer = W.mat("朱塗り", (0.61, 0.022, 0.009), 0.26)
    rim = W.mat("黒いふち", (0.023, 0.012, 0.018))
    skin = W.mat("太鼓の皮", (1, 0.81, 0.49))
    def disk(r, depth, y, mat):
        return F._cyl(r, r, depth, (0, y, 0), mat, rot=(pi/2, 0, 0), verts=32)
    parts = [disk(0.39, 0.46, 0, lacquer), disk(0.42, 0.057, -0.23, rim),
             disk(0.42, 0.05, 0.22, rim), disk(0.37, 0.03, -0.254, skin),
             disk(0.103, 0.015, -0.27, lacquer)]
    for i in range(20):
        a = 2*pi*i/20
        parts.append(F._ball(0.019, (0.393*cos(a), -0.261, 0.393*sin(a)), brass, sub=1))
    drum = F._join(parts, "大太鼓")
    stick = F._join([F._cyl(0.023, 0.031, 0.44, (0, 0, 0.16), wood),
                     F._ball(0.049, (0, 0, 0.376), skin)], "ばち")
    return banner, drum, stick


def cheer(pos, nf, on=1, size=1, phase=0, yaw=0, parent=None, off=None, drum=False):
    """一人ずつ、足元と肩に回転軸。遠くの議席にも同じ形を使う。"""
    body, sleeve = uniform()
    root = link("応援団", parent=parent, pos=pos)
    pop(root, on, off, size)
    link("学ラン", body, root).rotation_euler.z = pi
    shoulders = []
    for s in (-1, 1):
        arm = link("肩", parent=root, pos=(s*0.266, 0, 1.235))
        link("振り上げる腕", sleeve, arm)
        shoulders.append(arm)
        if drum:
            stick = link("太鼓のばち", equipment()[2], arm, (0, 0, 0.56))
            stick.rotation_euler.x = -0.74
    if drum:
        link("大太鼓", equipment()[1], root, (0, -0.54, 0.81)).rotation_euler.x = -0.52
    for f in range(on-phase%16, (off or nf)+9, 4):
        t = (f-on+phase)*pi/8
        u = (1+cos(t))/2
        key(root, f, rot=(0.05-0.17*u if not drum else 0, 0.04*sin(t), yaw))
        for s, arm in zip((-1, 1), shoulders):
            k = (1+s*cos(t))/2 if drum else u
            key(arm, f, rot=(0.71+1.2*k if drum else 1.84-1.75*k, s*(0.06 if drum else 0.25), 0))
    return root


def flag(pos, nf, on, size=1, parent=None, off=None, angle=0):
    pole = link("旗振り", parent=parent, pos=pos)
    link("本音", equipment()[0], pole)
    pop(pole, on, off, size)
    for f in range(on, (off or nf)+6, 5):
        key(pole, f, rot=(0.04*sin(f/8), angle+0.069*sin(f/7), 0.22*cos(f/10)))
    return pole


def react(look, seed, pos, yaw, hit, nf, sit=False, before="happy", after="surprised"):
    g = guy(seed, look, [("hold", before), ("up", "surprised"), ("cheek", after)],
            lambda f: 0 if f<hit else 1 if f<hit+12 else 2, nf, pose="sit" if sit else "stand")
    def motion(f):
        u = smooth((f-hit)/14)
        return (pos[0], pos[1], pos[2]+(0.28 if sit else 0.8)*u*(1-u))
    drive(g, motion, nf, yaw, every=1, rot_fn=lambda f: (0.045*sin(f/7) if f<hit else 0, 0, -math.radians(yaw)))
    return g


def office():
    BF.office(seed=7)
    fill((0, -1.4, 2.52), (0, 1.3, 1.3), power=152, size=4)


def o00_open(nf):
    hit = fr(TL.T_RULE)
    react(KF.BOSS, 2, (-0.68, 1.34, 0), 139, hit+4, nf)
    react(TANAKA, 1, (0.42, 1, 0), 205, hit, nf, after="worried")
    uniform()
    equipment()
    office()
    dolly(hit-1, (0, -2.68, 1.48), (0.09, -2.2, 1.42), (-0.1, 1, 1.36), 30)
    dolly(nf, (0.18, -3.23, 2.22), (-0.14, -2.98, 2.04), (0.12, 1.65, 1.44), 29, first=hit)
    for i in range(10):
        row, col = divmod(i, 5)
        x = (col-2)*0.84 + 0.13 + 0.27*row
        cheer((x, 2+row*0.83, 0), nf, hit, 0.97, i%4, -0.15*x, drum=i==2)
    flag((-0.56, 2.47, 0), nf, hit, 0.97)
    GF.fast_burst((0.38, 1.83, 0.92), hit, nf, seed=55, n=52, s=0.58)


def crossing():
    FJ.sky(lo=(0.68, 0.85, 1), hi=(0.05, 0.27, 0.69), strength=0.88)
    FJ.sun(59, 180, 4.6)
    PF.crossing_set(seed=3)
    # 交差点の中央は進行方向に直角の白線に張り替える。
    stripes = bpy.data.objects["zebra_bars"]
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(stripes.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if max(abs(v.co.x),abs(v.co.y)) < 8.2], context='VERTS')
    bm.to_mesh(stripes.data)
    bm.free()
    C.multi_box([(i*0.68, s*i*0.68, 0.015, 0.43, 2.57, 0.016, s*pi/4)
                 for s in (-1, 1) for i in range(-11, 12) if s>0 or abs(i)>1],
                bpy.data.materials["zebra"], "横断歩道")
    fill((0, -3, 5), (0, 0, 1), power=950, size=6)


def o01_rule(nf):
    r = random.Random(101)
    groups = []
    for i, (x, y, dx, count, on) in enumerate([
            (-1.85, 0, 4.4, 1, 13), (2.25, 1.95, -4.8, 2, 41),
            (-3.1, 3.65, 5.3, 3, 65), (3.4, 5.7, -5.8, 2, 31),
            (4.1, -1.7, -4.75, 3, 93)]):
        p = actor(10+i, worker(r, "worried"), [(1, x, y), (nf, x+dx, y-1)], nf)
        groups.append((p, count, on, 1 if dx > 0 else -1))
    uniform()
    crossing()
    for x in (-1.85, 1.85):
        W.box((x, 7.9, 1.52), (0.22, 0.25, 3.04), W.mat("駅の柱", (0.29, 0.37, 0.49)))
    label("駅", ["駅　東口"], (0, 7.82, 3.27), 4.22, 0.9, bg=(4, 90, 109), fg=(255,255,255))
    dolly(nf, (-0.81, -4.26, 2.07), (0.2, -7.18, 4.67), (-0.74, 0.2, 1.06), 24, to=(0, 1.1, 1.02))
    for p, count, on, s in groups:
        for i in range(count):
            cheer((0, -0.74-i*0.57, 0.01), nf, on+4*i, 0.61, i*3, -0.68*s, p)


def o02_office(nf):
    react(KF.BOSS, 21, (-0.72, 1.44, 0), 155, 62, nf, after="worried")
    react(PF.YOUNG_W, 22, (0.72, 1.44, 0), 207, 137, nf)
    uniform()
    office()
    W.box((0, 0.59, 0.73), (3.7, 0.93, 0.095), W.mat("会議机", (0.55, 0.26, 0.09)))
    for x in (-0.8, 0.8):
        W.box((x, 0.5, 0.784), (0.45, 0.32, 0.012), W.mat("資料", (0.92, 0.92, 0.92)), rot=(0, 0, x*0.24))
        W.box((x, 0.89, 0.878), (0.75, 0.08, 0.2), W.mat("札", (0.1, 0.09, 0.08)))
        label("部長" if x<0 else "若手", ["部長" if x<0 else "若手"], (x, 0.844, 0.88), 0.64, 0.18)
    label("会議", ["新しいお弁当の案"], (0, 4, 2.29), 3.42, 0.63)
    for s, on, end in [(-1, 62, 99), (1, 137, nf)]:
        dolly(end, (s*0.38, -2.68, 1.52), (s*0.64, -2.27, 1.76),
              (s*0.44, 1.57, 1.33), 32, first=1 if s<0 else 100, to=(s*0.76, 1.57, 1.3))
        for i in range(3):
            cheer((s*(0.25+0.55*i), 2.25, 0), nf, on, 0.97, 2*i, -0.15*s)


def food(y, z, drinks=False):
    """二人分のごはんと汁椀。"""
    rice = W.mat("ごはん", (1, 0.97, 0.87))
    bowl = W.mat("青磁", (0.11, 0.52, 0.6))
    for s in (-1, 1):
        x = s*0.38
        F._cyl(0.065, 0.139, 0.112, (x, y, z+0.056), bowl, verts=20)
        F._ball(0.126, (x, y, z+0.106), rice, sc=(1, 1, 0.56))
        F._cyl(0.058, 0.106, 0.109, (x-s*0.235, y-0.042, z+0.055), W.mat("汁椀", (0.37, 0.015, 0.01)), verts=20)
        F._cyl(0.097, 0.097, 0.006, (x-s*0.235, y-0.042, z+0.11), W.mat("みそ汁", (0.62, 0.29, 0.07)), verts=20)
        for j in range(2):
            W.box((x, y+0.21+j*0.031, z+0.012), (0.43, 0.013, 0.016), W.mat("箸", (0.13, 0.04, 0.02)), bevel=0)
        if drinks:
            F._cyl(0.085, 0.09, 0.25, (s*0.72, y, z+0.125), W.mat("飲み物", (0.96, 0.46, 0.008)), verts=16)
            F._cyl(0.092, 0.091, 0.05, (s*0.72, y, z+0.27), rice, verts=16)


def o03_izakaya(nf):
    react(TANAKA, 31, (0.36, 0.29, 0), 200, 77, nf, after="worried")
    react(PF.YOUNG_M, 32, (-0.47, 0.41, 0), 154, 79, nf)
    uniform()
    equipment()
    FJ.sky(lo=(0.06, 0.086, 0.21), hi=(0.004, 0.009, 0.06), strength=0.55)
    dark = W.mat("格子", (0.158, 0.042, 0.016))
    cedar = W.mat("杉板", (0.46, 0.19, 0.056))
    W.box((0, 0, -0.08), (55, 55, 0.15), W.mat("夜道", (0.07, 0.09, 0.15)))
    W.box((0, 1.5, 0), (6, 5, 0.08), cedar)
    W.box((0, 4, 2), (6, 0.2, 4), dark)
    W.box((0, -0.38, 0.69), (1.85, 0.9, 0.13), cedar)
    food(-0.42, 0.755, True)
    for x in (-0.8, 0.8):
        W.box((x, -0.38, 0.34), (0.14, 0.7, 0.67), dark)
    for i, menu in enumerate(("焼き鳥", "枝豆", "からあげ", "おでん", "さしみ", "お茶", "おむすび")):
        label(menu, list(menu), ((i-3)*0.71, 3.87, 1.93), 0.51, 1.51)
    for s in (-1, 1):
        W.box((s*3, 1.5, 1.7), (0.16, 5, 3.4), cedar)
        W.box((s*6, -0.71, 2.6), (6, 0.48, 5.2), dark)
        for i in range(7):
            W.box((s*(2.31+0.11*i), -1, 1.6), (0.055, 0.12, 3.2), dark)
        for y in (-1.15, 1.78):
            x = s*(2.12 if y<0 else 1.32)
            F._ball(0.33, (x, y, 2.23), W.mat("赤ちょうちん", (0.32, 0.005, 0.002),
                    emit=(1, 0.03, 0.002), emit_strength=1.65), sc=(1, 1, 1.5), sub=3)
            for z in (1.76, 2.7):
                F._cyl(0.17, 0.17, 0.09, (x, y, z), dark, verts=16)
            C.point_light((x, y-0.42, 2.21), 40, (1, 0.19, 0.06), 0.38)
    W.box((0, -1, 3.66), (6.6, 0.55, 1.31), dark)
    label("店", ["居酒屋"], (0, -1.29, 3.64), 4.56, 1.12, bg=(125, 9, 11), fg=(255, 245, 201))
    fill((0, -2, 3), (0, 0, 1.33), power=290, size=4, col=(1, 0.72, 0.44))
    fill((0, -6, 4), (0, -2, 1), power=480, size=5)
    dolly(78, (0, -3.3, 1.56), (0.25, -2.82, 1.54), (0, 0.34, 1.28), 29)
    dolly(nf, (0, -8.28, 3.7), (-0.79, -10.56, 5.05), (0, -0.82, 1.56), 25, first=79)
    for i in range(30):
        row, col = divmod(i, 6)
        y = (1.65, 0.33, -1.08, -2.15, -3.22)[row]
        x = (col-2.5)*(0.72 if row!=1 else 0.51)
        if row == 1:
            x += math.copysign(1, x)
        cheer((x, y, 0.04), nf, 77+row*6+col%3, 0.8, col, -0.1*x, drum=row==4 and col in (1, 4))
    flag((-0.56, -2.05, 0), nf, 96, 0.91)


def supper(nf, honest):
    if honest:
        for s, look in [(-1, WIFE), (1, TANAKA)]:
            start = 83 if s<0 else 31
            p = guy(41+s, look, [("hold", "neutral"), ("pray", "happy"), ("hold", "blush")],
                    lambda f: 0 if f<start else 1 if f<114 or s>0 else 2, nf, pose="sit")
            drive(p, lambda f: (s*0.49, 2.42, 0.33), nf, 180+24*s,
                  rot_fn=lambda f: (0.11*sin((f-start)/4) if start<f<start+25 else 0, 0, pi-s*0.47))
    else:
        react(TANAKA, 42, (0.49, 2.42, 0.33), 205, 61, nf, True, after="worried")
        react(WIFE, 40, (-0.49, 2.42, 0.33), 155, 101, nf, True, after="angry")
        uniform()
    UF.home_set()
    food(1.34, 0.44)
    fill((0, -0.5, 2.2), (0, 2, 1.15), power=88, size=3, col=(1, 0.86, 0.72))
    dolly(nf, (0, -1.68, 1.62), (-0.15, -0.92 if honest else -1.38, 1.36),
          (0, 2, 1.12), 31 if honest else 27, to=(0, 2, 1.04))
    if not honest:
        for s, on in [(1, 61), (-1, 101)]:
            for j in range(2):
                cheer((s*(0.23+0.75*j), 3.54, 0), nf, on+j*2, 1.05, j*3, -0.12*s)


def o04_home(nf):
    supper(nf, False)


def o05_diet(nf):
    react(giin(random.Random(105)), 50, (0, 5.42, 0), 0, 73, nf, after="worried")
    uniform()
    equipment()
    UF.chamber()
    # 議席を背にして話せるよう演壇を反転。手前の議長席は奥の壁際へ。
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or not o.active_material:
            continue
        mat = o.active_material.name
        # W.box は位置を頂点に焼き込むので、原点ではなく箱の中心で区別する。
        center = o.matrix_world @ ((Vector(o.bound_box[0])+Vector(o.bound_box[6]))/2)
        if mat in ("wood_dark", "wood_top", "mic", "chair_red") and center.y < 10:
            if center.y < 6:
                o.matrix_world = Matrix.Translation((0, 11.9, 0)) @ Matrix.Rotation(pi, 4, 'Z') @ o.matrix_world
            else:
                o.location.y -= 16
        elif mat == "seat_desk":
            o.scale.z *= 0.57
            o.location.z += (center.z-0.38)*0.43
    walnut = W.mat("腰板", (0.28, 0.108, 0.05))
    W.box((0, -8.5, 5), (33, 0.2, 10), walnut)
    for x in range(-15, 16, 2):
        W.box((x, -8.29, 5), (0.21, 0.27, 10), W.mat("金の柱", (0.8, 0.45, 0.11)))
    for s in (-1, 1):
        W.box((s*4.8, -8.3, 6.8), (3.7, 0.27, 6.4), W.mat("幕", (0.46, 0.009, 0.014)))
    fill((0, 8.6, 4.6), (0, 5.2, 1.31), power=330, size=4)
    fill((0, 2, 8.9), (0, -2, 1), power=1400, size=8)
    # 第1カットは答弁、第2カットで一斉に議席を見せる。91〜135は予告と共用。
    dolly(72, (-0.39, 9.83, 2.17), (0.15, 8.73, 1.68), (0, 5.45, 1.39), 34)
    dolly(136, (0.12, 9.98, 3.86), (-0.27, 10.07, 7.65), (0, 2.45, 1.91), 19,
          first=73, to=(0, 0.55, 2.12))
    dolly(nf, (0.31, 9.95, 2.74), (-0.18, 9.17, 2.22), (0, 4.12, 1.65), 26, first=137)
    hall = link("演壇から見た向き")
    hall.rotation_euler.z = pi
    flag((-1.68, -1.45, 0.35), nf, 77, 2.22, hall)
    for s in (-1, 1):
        flag((s*4.15-1.15, 1.7, 0.96), nf, 83, 1.64, hall, angle=s*0.085)
        cheer((s*1.18, -5.14, 0), nf, 73, 1.08, 0, -0.15*s, hall, drum=True)
    # 最初の4列と太鼓で100人。外側10列にさらに400人。
    counts = [18, 22, 27, 31, 31, 33, 35, 37, 39, 41, 43, 45, 47, 49]
    assert sum(counts)+2 == 500
    for row, count in enumerate(counts):
        tier = row//2
        radius = 4.81+1.5*tier+0.59*(row%2)
        for j in range(count):
            a = math.radians(63-131*(j+0.5)/count)
            p = (radius*sin(a), radius*cos(a)-8, 0.32*tier+0.12*(row%2))
            cheer(p, nf, 73+row, 0.55, row%5+j%3, -a*0.7, hall)
    for i in range(5):
        GF.fast_burst((3.2*(i-2), 2.4, 1.8), 75+2*i, nf, seed=60+i, n=62, s=1.36)


def o06_city(nf):
    uniform()
    equipment()
    crossing()
    # 開いた窓のすき間から上半身を乗り出す。車内とホームの二段構え。
    silver = W.mat("車体", (0.67, 0.74, 0.82), 0.26)
    blue = W.mat("青い帯", (0.01, 0.22, 0.59))
    dark = W.mat("車内", (0.035, 0.054, 0.084))
    W.box((0, 4.44, 1.68), (17, 0.14, 2.97), dark)
    W.box((0, 3.5, 3.28), (17.25, 2.32, 0.48), silver, bevel=0.13)
    W.box((0, 3.5, 0.92), (17, 2.16, 1.2), silver)
    W.box((0, 2.39, 1.17), (17, 0.12, 0.31), blue)
    W.box((0, 2.39, 0.92), (17, 0.12, 0.08), blue)
    for x in range(-8, 9, 2):
        W.box((x, 2.54, 2.27), (0.14, 0.27, 1.55), silver)
        F._cyl(0.356, 0.356, 0.44, (x, 2.86, 0.38), dark, rot=(pi/2, 0, 0), verts=18)
    for x in (-4, 4):
        W.box((x, 2.27, 1.76), (1.83, 0.16, 2.87), silver)
        for s in (-1, 1):
            W.box((x+0.46*s, 2.17, 2.2), (0.66, 0.06, 1.02), dark)
        W.box((x, 2.16, 1.76), (0.041, 0.06, 2.85), dark)
    label("電車", ["各駅停車　満員"], (0, 2.298, 3.24), 2.92, 0.43, bg=(10, 22, 38), fg=(255, 217, 89))
    fill((0, 0.6, 2.9), (0, 2.4, 2.43), power=128, size=4)
    dolly(92, (1.1, -9.8, 5.6), (-0.04, -6.6, 3.11), (0, 1.45, 1.61), 21)
    dolly(nf, (-1.46, -2.36, 2.34), (1.27, -2.38, 2.09), (-0.93, 2.24, 2.37), 29,
          first=93, to=(1.14, 2.24, 2.33))
    for x in (-7, -5, -1, 1, 5, 7):
        for i in (-1, 0, 1):
            p = cheer((x+i*0.58, 2.76, 1.31), nf, 1, 0.82, i*4)
            for f in range(1, nf+5, 4):
                key(p, f, rot=(0.51+0.12*sin(f/6+i), 0.05*cos(f/6), 0))
    for i in range(82):
        row, col = divmod(i, 14)
        x = (col-6.5)*0.85 + (row%2)*0.33
        y = 1.36-row*0.78
        # 近景のカメラに通り道をあける。
        if row>=3 and abs(x)<2.21:
            x += math.copysign(6.2, x)
        cheer((x, y, 0.02), nf, 1, 0.94, i%7, -x*0.043, drum=row==2 and col in (5, 7))
    for x in (-3, 1.66):
        flag((x, 0.36, 0), nf, 1, 1.07)


def saucer(nf):
    ship = link("空飛ぶ円盤")
    silver = W.mat("円盤", (0.27, 0.41, 0.69), 0.26)
    mint = W.mat("宇宙人", (0.16, 0.79, 0.34), emit=(0.04, 0.25, 0.09), emit_strength=0.42)
    black = W.mat("黒いひとみ", (0.006, 0.001, 0.018), 0.17)
    cyan = W.mat("ランプ", (0, 0.024, 0.11), emit=(0.03, 0.77, 1), emit_strength=2.1)
    F._ball(44, ZERO, silver, sc=(1, 1, 0.21), sub=4).parent = ship
    F._cyl(29, 22, 8, (0, 0, 8), silver, verts=48).parent = ship
    for i in range(20):
        a = i*pi/10
        F._ball(2.28, (42*cos(a), 42*sin(a), 0.3), cyan).parent = ship
    alien = link("宇宙人", parent=ship, pos=(-9, -5, 11))
    F._ball(7, (0, 0, 6), mint, sc=(1, 0.86, 1.5)).parent = alien
    F._ball(13, (0, 0, 21), mint, sc=(1, 0.79, 0.85), sub=4).parent = alien
    for s in (-1, 1):
        F._ball(4, (s*5.8, -8.8, 22), black, sc=(0.8, 0.44, 1.22), sub=3).parent = alien
        F._ball(0.86, (s*5.8-0.66, -10.4, 24), cyan).parent = alien
        F._cyl(0.52, 0.42, 10, (s*7, 0, 34), mint, rot=(0, s*0.4, 0)).parent = alien
        F._ball(1.87, (s*9, 0, 38), cyan).parent = alien
    F._ball(1.93, (0, -9.25, 16.7), black, sc=(0.68, 0.68, 1.14)).parent = alien
    for f in range(1, nf+5, 4):
        key(ship, f, (56-44*smooth(f/100), 3, 202+3*sin(f/13)), (0.06, 0.048*sin(f/10), 0))
        key(alien, f, rot=(0.17-0.36*smooth((f-100)/9), -0.16*smooth((f-118)/10), 0.1*sin(f/9)))
    return ship


def o07_space(nf):
    uniform()
    equipment()
    ship = saucer(nf)
    UF.space_set(earth_z=-900)
    # 波の出どころに、日本列島をデフォルメした島を並べる。
    for o in list(bpy.data.objects):
        if o.active_material and o.active_material.name in ("earth_cloud", "earth_land"):
            if abs(o.location.x)<165 and abs(o.location.y)<150:
                bpy.data.objects.remove(o, do_unlink=True)
    grass = W.mat("日本", (0.09, 0.5, 0.14), emit=(0.05, 0.36, 0.035), emit_strength=0.73)
    # 地球の曲面に沿わせる。小さな島と海峡も画面で見分けられる幅に。
    import bmesh
    coasts = [
        [(-104,-55),(-94,-51),(-90,-44),(-74,-48),(-85,-60),(-83,-73),(-94,-85),(-99,-72),(-95,-63)],
        [(-71,-53),(-61,-47),(-40,-44),(-43,-55),(-53,-54),(-66,-64)],
        [(-85,-41),(-70,-29),(-42,-26),(-33,-29),(-21,-16),(-18,-6),(-11,-4),(-12,-14),
         (7,4),(11,16),(10,29),(15,46),(24,44),(24,49),(31,48),(34,28),(29,14),
         (30,-2),(36,-16),(27,-21),(24,-13),(17,-19),(11,-29),(5,-22),(-2,-31),(-14,-31),
         (-23,-27),(-27,-44),(-38,-49),(-37,-37),(-53,-38),(-68,-37)],
        [(15,53),(20,65),(29,66),(28,76),(34,97),(53,79),(78,74),(66,65),(55,65),
         (46,53),(33,61),(26,60),(23,51)]]
    for coast in coasts:
        obj = W.mesh_from("日本列島", [(x, y, 0) for x,y in coast], [tuple(reversed(range(len(coast))))], grass)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=3)
        for v in bm.verts:
            v.co.z = math.sqrt(903**2-v.co.x**2-v.co.y**2)-900
        bm.to_mesh(obj.data)
        bm.free()
    fill((0, -94, 296), (12, 0, 227), power=295000, size=99)
    dolly(105, (0, -258, 298), (67, -375, 219), (0, 0, 18), 25, to=(10, 0, 151))
    dolly(nf, (22, -149, 253), (6, -119, 244), (12, 0, 225), 26, first=106)
    for i, color in enumerate([(1, 0.015, 0.16), (1, 0.49, 0.005), (0.025, 0.6, 1), (0.37, 0.03, 1)]):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.025, major_segments=96, minor_segments=8)
        ring = bpy.context.object
        ring.data.materials.append(W.mat("音波"+str(i), (0.01, 0.01, 0.03), emit=color, emit_strength=2.15))
        ring.visible_shadow = False
        wave = link("響く声")
        ring.parent = wave
        on = 9+i*13
        for f in range(on-1, on+109, 2):
            u = max(0, (f-on)/105)
            key(wave, f, (8, -7, 6+211*u), scale=0.001 if f<on or u>=1 else 10+99*u)
    cheer((13, 5, 12), nf, 122, 15.3, parent=ship)
    flag((9, 8, 11), nf, 125, 12.8, ship)


def o08_honne(nf):
    for i, (x, look, off) in enumerate([(0, TANAKA, 61), (-1.46, PF.YOUNG_M, 109), (1.46, PF.YOUNG_W, 151)]):
        p = guy(80+i, look, [("hold", "worried"), (("wave", "hold"), "happy"), ("up", "happy")],
                lambda f: 0 if f<off-32 else 1 if f<off else 2 if f<off+24 else 1, nf)
        drive(p, lambda f: (x, 0.65+abs(x)*0.54, 0.19*sin(pi*smooth((f-off)/18))), nf, 180+x*9)
    uniform()
    equipment()
    office()
    dolly(70, (-0.16, -2.62, 1.53), (0, -2.88, 1.61), (0, 0.78, 1.24), 30)
    dolly(nf, (-0.38, -4.89, 1.94), (0.36, -4.4, 1.56), (0, 1.45, 1.34), 25, first=71)
    flag((-0.81, 2.33, 0), nf, 1, 0.96, off=61)
    for i, off in enumerate((61, 109, 151)):
        x = (0, -1.46, 1.46)[i]
        for s in (-1, 1):
            cheer((x+s*0.39, 1.9 if not i else 2.41, 0), nf, size=0.97, phase=i, off=off)
    for i, off in enumerate((61, 109, 151)):
        GF.fast_burst(((0, -1.46, 1.46)[i], 1.82, 1.16), off, nf, seed=80+i, n=103, s=0.78)


def o09_home(nf):
    supper(nf, True)


def main():
    name, out = sys.argv[1:3]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    W.reset()
    shot = TL.shot(name)
    nf = shot["frames"]
    synthetic = shot.get("kind") in ("teaser", "end")
    if not synthetic:
        globals()[name](nf)
        parent_animations()
    if os.environ.get("DRY") == "1":
        print("built", name, len(bpy.data.objects), "objects", flush=True)
    elif synthetic:
        print(name, "は合成時に作ります")
    else:
        FJ.render(out, nf, step, first, last)
        print("rendered", name, flush=True)


if __name__ == "__main__":
    main()
