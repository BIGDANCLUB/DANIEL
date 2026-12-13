"""もしも定時になると、回転寿司のレーンで帰宅したら？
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
_spec = importlib.util.spec_from_file_location("ky_film", os.path.join(HERE, "..", "kyuryo", "film.py"))
KF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(KF)
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
from mathutils import Vector, Matrix

for mod in (KF, UF, BF, PF, FJ, SG, PF.VP):
    mod.ASSETS = os.path.join(HERE, "assets")

FPS, fr = TL.FPS, C.frame_of
person, actor, L, fill = PF.person, PF.actor, PF.L, PF.fill
guy = UF.guy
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
        # Blender 5 では設定が LINEAR でもキー間で加減速することがある。
        # 人物の切り替え用の CONSTANT は、この後そのまま親へ移す。
        if obj.type in ('EMPTY', 'CAMERA'):
            FJ.set_interp(obj, 'LINEAR')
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


COLORS = {"赤": (0.82, 0.008, 0.024), "青": (0.009, 0.17, 0.84), "黄": (1, 0.62, 0.002),
          "緑": (0.012, 0.58, 0.21), "金": (1, 0.49, 0.022), "白": (0.98, 0.98, 0.98)}
NORMAL = ("青", "黄", "緑", "赤")
TOPPINGS = ("まぐろ", "えび", "たまご")


def metal(name, color, shine=0.55):
    m = W.mat(name, color, 0.25, emit=color, emit_strength=0.14)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = shine
    return m


def mesh(name, verts, faces, mats, indices):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", indices)
    me.update()
    return me


@lru_cache(None)
def dish(color):
    """高台から見込みまで断面を一周させる。上面の中央は 10cm、ふちは 19cm。"""
    gold = metal("金箔", COLORS["金"], 0.66)
    glaze = gold if color=="金" else W.mat(color+"の釉薬", COLORS[color], 0.23)
    trim = W.mat("白磁", (1, 0.97, 0.85), 0.29) if color!="白" else W.mat("藍", (0.008, 0.11, 0.47))
    # 半径、高さ、次の点までの色
    profile = [(0, 0.028, 0), (0.38, 0.028, 0), (0.39, 0, 1), (0.45, 0, 0),
               (0.46, 0.044, 0), (0.70, 0.067, 0), (0.84, 0.114, 1),
               (0.858, 0.132, 0), (0.87, 0.17, 2), (0.85, 0.19, 0),
               (0.767, 0.18, 1), (0.74, 0.17, 0), (0.65, 0.124, 2),
               (0.62, 0.112, 1 if color in NORMAL else 0), (0.55, 0.10, 1 if color in NORMAL else 0), (0, 0.10, 0)]
    verts, faces, ids = [], [], []
    n = 64
    for i, (r, z, mat) in enumerate(profile):
        for j in range(n):
            a = 2*pi*j/n
            verts.append((r*cos(a), r*sin(a), z))
            if i:
                k, l = i*n+j, i*n+(j+1)%n
                faces.append((k-n, l-n, l, k))
                ids.append(profile[i-1][2])
    return mesh(color+"の寿司皿", verts, faces, [glaze, trim, gold if color!="白" else trim], ids)


@lru_cache(None)
def sushi(kind):
    """一貫ずつ作って全員で共有。まぐろの筋、えびの尾、のりの帯。"""
    rice = W.mat("しゃり", (1, 0.97, 0.88))
    seaweed = W.mat("のり", (0.009, 0.026, 0.018), 0.37)
    if kind == "かっぱ巻き":
        pieces = []
        for x, y in [(-0.14, 0), (0.14, 0)]:
            pieces += [F._cyl(0.132, 0.132, 0.22, (x, y, 0.11), seaweed, verts=20),
                       F._cyl(0.117, 0.117, 0.223, (x, y, 0.112), rice, verts=20),
                       W.box((x, y, 0.211), (0.108, 0.092, 0.044), W.mat("きゅうり", (0.18, 0.76, 0.045)), bevel=0.008)]
        return F._join(pieces, kind)
    pieces = [W.box((0, 0, 0.089), (0.53, 0.28, 0.18), rice, bevel=0.065)]
    rng = random.Random(4)
    grains = [(rng.uniform(-0.19, 0.19), s*0.132, rng.uniform(0.055, 0.125), 0.025, (1.45, 0.7, 1))
              for s in (-1, 1) for _ in range(19)]
    pieces.append(C.multi_ball(grains, rice, "米粒"))
    if kind == "たまご":
        pieces += [W.box((0, 0, 0.232), (0.65, 0.324, 0.147), W.mat("玉子焼き", (1, 0.56, 0.003)), bevel=0.03),
                   W.box((0, 0, 0.16), (0.127, 0.336, 0.313), seaweed, bevel=0.024)]
    elif kind == "えび":
        shrimp = W.mat("えびの背", (0.99, 0.116, 0.021))
        for i in range(6):
            pieces.append(F._ball(0.115, (-0.24+i*0.096, 0, 0.173+0.034*sin(i*0.7)),
                                  shrimp if i%2==0 else rice, sc=(0.85, 1.52-i*0.087, 0.82), sub=2))
        for s in (-1, 1):
            pieces.append(W.box((0.322, s*0.053, 0.223), (0.21, 0.111, 0.044), shrimp,
                                rot=(0, -0.64, s*0.42), bevel=0.02))
    else:
        fat = kind=="大トロ"
        fish = W.mat(kind, (1, 0.145, 0.18) if fat else (0.84, 0.012, 0.032), 0.28)
        streak = W.mat("霜降り" if fat else "筋", (1, 0.63, 0.51) if fat else (1, 0.195, 0.16))
        pieces.append(W.box((0, 0, 0.206), (0.665, 0.332, 0.12), fish, bevel=0.041))
        for i in range(-2, 3):
            pieces.append(W.box((i*0.098, 0, 0.265), (0.028 if fat else 0.014, 0.294, 0.006),
                                streak, rot=(0, 0, -0.38), bevel=0))
        for s in (-1, 1):
            pieces.append(W.box((s*0.303, 0, 0.167), (0.119, 0.316, 0.117), fish,
                                rot=(0, 0.66*s, 0), bevel=0.032))
    return F._join(pieces, kind)


def bar(a, b, width, mat):
    v = Vector(b)-Vector(a)
    return W.box(Vector(a)+v/2, (width, width, v.length), mat,
                 rot=v.to_track_quat('Z', 'Y').to_euler(), bevel=0)


@lru_cache(None)
def kneel(outfit, arms):
    """顔と上着はシリーズ共通。腰を落とし、すねをももの下に折り、つま先を後ろへ。正面は +y。"""
    import bmesh
    look = dict(outfit)
    grip = arms=="ふち"
    body = FJ.person_mesh(0, "stand", "down" if grip else arms, look).copy()
    bm = bmesh.new()
    bm.from_mesh(body)
    remove = [v for v in bm.verts if v.co.z < 0.68 and abs(v.co.x)<0.20
              or grip and abs(v.co.x)>0.21 and v.co.z<1.32]
    bmesh.ops.delete(bm, geom=remove, context='VERTS')
    for v in bm.verts:
        v.co.z -= 0.475
        if grip:
            v.co.y += 0.23*max(0, min(0.6, v.co.z-0.22))
    bm.to_mesh(body)
    bm.free()
    parts = [link("上半身", body)]
    pants = W.mat("ズボン"+str(look["bottom"]), look["bottom"])
    for s in (-1, 1):
        x = 0.098*s
        parts.extend([W.box((x, 0.112, 0.208), (0.185, 0.463, 0.171), pants, rot=(-0.16, 0, 0), bevel=0.014),
                      W.box((x, 0.064, 0.077), (0.173, 0.544, 0.145), pants, bevel=0.015),
                      W.box((x, -0.245, 0.065), (0.17, 0.21, 0.119), W.mat("靴", (0.04, 0.021, 0.015)), bevel=0.012)])
        if grip:
            hand = (s*0.426, 0.634, 0.146)
            parts += [bar((s*0.25, 0.11, 0.75), hand, 0.135, W.mat("紺の袖", look["top"])),
                      W.box(hand, (0.15, 0.164, 0.156), W.mat("手のひら", PF.VP.SKIN[0]), bevel=0.01)]
    if not look.get("long"):
        y = 0.236 if grip else 0.12
        parts += [W.box((0, y, 0.606), (0.124, 0.019, 0.343), W.mat("白襟", (1, 0.98, 0.95)), bevel=0),
                  W.box((0, y+0.017, 0.595), (0.064, 0.021, 0.356), W.mat("ネクタイ", (0.78, 0.007, 0.019)), bevel=0.004)]
    return F._join(parts, "正座")


def body(look, arms="hold"):
    return kneel(tuple(sorted(look.items())), arms)


def crowd():
    r = random.Random(13)
    bodies = [body(worker(r, face), arms) for arms, face in
              [("hold", "happy"), ("cheek", "worried"), ("wave", "happy"), ("up", "surprised"), ("hold", "neutral")]]
    for kind in TOPPINGS:
        sushi(kind)
    return bodies


def ride(color, passenger=None, kind=None, yaw=0, size=1, parent=None, pos=ZERO):
    root = link("帰宅中", parent=parent, pos=pos)
    root.rotation_euler.z = yaw
    root.scale = (size,)*3
    link("お皿", dish(color), root)
    if passenger:
        link("会社員", passenger, root, (0, 0 if kind is None else 0.114, 0.104)).rotation_euler.z = pi
    if kind:
        link(kind, sushi(kind), root, (0, -0.474, 0.112)).rotation_euler.z = 0.095
    return root


def lane(path, sections, parent=None, express=False, width=1):
    """中心線から両側へ断面を広げる。板の継ぎ目、金属のガイド、側面の帯も一つのメッシュ。"""
    belt = W.mat("赤いベルト", (0.72, 0.008, 0.02), 0.38)
    seam = W.mat("継ぎ目", (0.17, 0.004, 0.009))
    steel = metal("銀のガイド", (0.37, 0.47, 0.56))
    edge = W.mat("目印", (0.95, 0.61, 0.16), emit=(1, 0.36, 0.018), emit_strength=1.65)
    if express:
        belt, seam = metal("金のベルト", (1, 0.54, 0.008)), W.mat("金の継ぎ目", (0.49, 0.15, 0.001))
        steel = metal("金の枠", (1, 0.35, 0.001))
    profile = [(-0.91, 0, 0), (0.91, 0, 2), (0.91, 0.065, 2), (0.97, 0.065, 3),
               (0.987, 0.045, 0), (0.987, -0.087, 3), (0.987, -0.11, 0), (0.987, -0.227, 2),
               (0.93, -0.286, 2), (-0.93, -0.286, 2), (-0.987, -0.227, 0), (-0.987, -0.11, 3),
               (-0.987, -0.087, 0), (-0.987, 0.045, 3), (-0.97, 0.065, 2), (-0.91, 0.065, 2)]
    verts, faces, ids = [], [], []
    n = len(profile)
    for i in range(sections*2+1):
        u = (i//2+(0.94 if i%2 else 0))/sections
        p = Vector(path(u))
        d = Vector(path(min(u+0.0001, 1)))-Vector(path(max(0, u-0.0001)))
        across = Vector((-d.y, d.x, 0)).normalized()
        for j, (w, z, mat) in enumerate(profile):
            verts.append(p+width*(w*across+Vector((0, 0, z))))
            if i:
                k, l = i*n+j, i*n+(j+1)%n
                faces.append((k-n, k, l, l-n))
                ids.append(1 if not i%2 and j==0 else mat)
    return link("特急" if express else "レーン", mesh("ベルト", verts, faces, [belt, seam, steel, edge], ids), parent)


def straight(y, z, span=16, parent=None, express=False):
    lane(lambda u: ((2*u-1)*span, y, z), span*5, parent, express)


def bag():
    leather = W.mat("通勤かばん", (0.095, 0.036, 0.015), 0.38)
    parts = [W.box((0, 0, -0.232), (0.39, 0.134, 0.282), leather, bevel=0.027),
             W.box((0, 0, -0.177), (0.397, 0.143, 0.118), leather, bevel=0.016),
             W.box((0, -0.08, -0.23), (0.061, 0.019, 0.052), metal("留め具", COLORS["金"]))]
    for s in (-1, 1):
        parts.append(W.box((s*0.072, 0, -0.048), (0.023, 0.04, 0.115), leather))
    parts.append(W.box(ZERO, (0.16, 0.042, 0.026), leather))
    return F._join(parts, "かばん")


def clock(hit):
    wall = W.mat("時計の壁", (0.25, 0.44, 0.49))
    W.box((0, 3.67, 1.5), (1.66, 0.16, 3), wall)
    ink = W.mat("文字盤の縁", (0.014, 0.032, 0.065))
    for r, y, m in [(0.57, 3.54, ink), (0.516, 3.49, W.mat("文字盤", (1, 0.99, 0.94)))]:
        F._cyl(r, r, 0.088, (0, y, 2.26), m, rot=(pi/2, 0, 0), verts=60)
    C.multi_box([(0.46*sin(i*pi/6), 3.436, 2.26+0.46*cos(i*pi/6), 0.04, 0.026, 0.045, 0)
                 for i in range(12)], ink, "目盛り")
    for j, (length, angle) in enumerate([(0.295, pi), (0.399, 2*pi), (0.43, 2*pi)]):
        hand = link("針", pos=(0, 3.409-j*0.012, 2.26))
        W.box((0, 0, length/2), ((0.067, 0.037, 0.017)[j], 0.011, length),
              ink if j<2 else W.mat("秒針", COLORS["赤"]), bevel=0).parent = hand
        for n in range(4):
            key(hand, hit-30*n, rot=(0, angle-(pi/30)*(n if j==2 else min(n, 1)/(12 if j==0 else 1)), 0))
    for i, text in enumerate(("夕方 5時59分", "夕方 6時00分")):
        panel = link("時刻", pos=(0, 3.54, 1.39))
        label(text, [text], ZERO, 1.53, 0.39, panel)
        key(panel, hit-1, scale=0.0001 if i else 1)
        key(panel, hit, scale=1 if i else 0.0001)


def office():
    _, _, lamps = BF.office(seed=7, people_desks=False, city=False)
    for lamp in lamps:
        if lamp.location.x > 4:
            for obj in list(lamp.children)+[lamp]:
                bpy.data.objects.remove(obj, do_unlink=True)
    # 窓の向こうに、自分の階より低い屋上も見える。
    for i, h in enumerate((19, 25, 21, 31, 16)):
        W.box((8+i*5, 12, h/2-24), (4.3, 5, h), C.windows_mat("隣のビル"+str(i), (0.46, 0.63, 0.77)), bevel=0)
    W.box((0, 0, -24), (200, 200, 0.2), W.mat("地上", (0.16, 0.22, 0.26)), bevel=0)
    # 右手の外壁に大きな窓を開け、そこから先は空中。
    for obj in list(bpy.data.objects):
        if not obj.active_material or obj.active_material.name not in ("carpet", "ceiling_bright", "office_wall"):
            continue
        if min(v.co.x for v in obj.data.vertices)>4.3:
            bpy.data.objects.remove(obj, do_unlink=True)
        else:
            for v in obj.data.vertices:
                v.co.x = min(v.co.x, 4.3)
    wall = bpy.data.materials["office_wall"]
    for y in (-4.45, 7.45):
        W.box((4.28, y, 1.5), (0.14, 8.7, 3), wall)
    for z, h in [(0.138, 0.276), (2.74, 0.52)]:
        W.box((4.28, 1.5, z), (0.15, 3.2, h), wall)
    for y in (0.21, 2.79):
        W.box((4.28, y, 1.44), (0.21, 0.115, 2.48), metal("窓枠", (0.12, 0.21, 0.29)))
    r = random.Random(7)
    for i, x in enumerate((-3.44, -1.77, 1.77, 3.44)):
        BF.desk(x, 3.89, "机"+str(i), r)
        BF.chair(x, 3.28, "いす"+str(i))
    for j in range(6):
        BF.desk((j-3)*1.53, 6.26, "奥の机"+str(j), r)
    fill((0, -1, 2.57), (0, 1.5, 1), power=148, size=4, col=(1, 0.88, 0.74))
    fill((3.42, 1.6, 2.45), (1.7, 1.6, 0.8), power=102, size=2.7, col=(1, 0.72, 0.42))


def s00_open(nf):
    hit = fr(TL.T_RULE)
    looks = [PF.YOUNG_W, TANAKA, PF.KACHO]
    # 定時を待つ三人。フラッシュの間に立ち姿から正座へ切り替える。
    standing = [guy(i, look, [("down", "worried"), (("down", "brow"), "worried")],
                    lambda f: int(28<f<56), hit+6) for i, look in enumerate(looks)]
    sitting = [body(L(look, face="surprised"), "up" if i!=1 else "hold") for i, look in enumerate(looks)]
    briefcase = bag()
    for k in TOPPINGS:
        sushi(k)
    office()
    clock(hit)
    rail = link("せり上がるレーン")
    straight(1.5, 0, parent=rail)
    key(rail, hit-1, (0, 0, -0.18))
    key(rail, hit+6, (0, 0, 0.43))
    for i, p in enumerate(standing):
        x = (i-1)*1.91
        link("かばん", briefcase, p, (-0.307, 0.05, 0.72))
        for f in range(1, hit+7, 2):
            u = smooth((f-hit+1)/6)
            key(p, f, (x, 1.5, 0.68*u), (-0.075*sin(f/10+i), 0, pi+0.23*sin(f/14+i)-0.19*x))
        key(p, hit+5, scale=1)
        key(p, hit+6, scale=0.0001)
        tray = ride(("赤", "青", "緑")[i], sitting[i], TOPPINGS[i], pos=(x, 1.5, 0.43))
        link("かばん", briefcase, tray, (0.484, 0.11, 0.487)).rotation_euler.z = 1.25
        for child in list(tray.children):
            if child.name.startswith(("会社員", "かばん")):
                pivot = link("乗る", parent=tray)
                child.parent = pivot
                key(pivot, hit+5, scale=0.0001)
                key(pivot, hit+6, scale=1)
        for f in range(hit-1, nf+1):
            enter = smooth((f-hit+1)/7)
            u = max(0, (f-hit-13)/(nf-hit-13))
            key(tray, f, (x+10.8*u*u, 1.5+1.82*(1-enter), 0.43-1.27*(1-enter)),
                (0, 0, 0.66*smooth(u*2)))
    dolly(29, (0, 1.54, 2.23), (0, 1.23, 2.24), (0, 3.52, 2.14), 25, to=(0, 3.52, 2.06))
    dolly(hit-1, (-0.33, -2.96, 1.24), (0.09, -1.27, 1.27), (0, 1.5, 1.18), 28, first=30)
    dolly(117, (-0.42, -2.07, 2.56), (0.83, -2.7, 2.24), (0, 1.5, 1.09), 26, first=hit, to=(0.91, 1.5, 1.12))
    dolly(nf, (6.44, -1.45, 2.48), (8.43, -2.42, 2.45), (3.71, 1.5, 1.02), 22,
          first=118, to=(8, 1.5, 1.08))


def towers():
    """空中の通り道を挟んで、屋上と窓の列が見える街。"""
    r = random.Random(56)
    blocks, roof, glass, lights = [], [], [], []
    for row in range(-4, 8):
        for col in range(-5, 6):
            x, y = 5.8*col, 6*row
            h = r.uniform(6, 16) if abs(col)<2 else r.uniform(9, 24)
            if abs(col)==2 and -1<=row<=3:
                h = 24
            blocks.append((x, y, h/2-20, 4.43, 4.5, h, 0))
            roof.append((x-0.52, y-0.71, h-19.6, 2, 1.41, 0.8, 0))
            for i in range(1, int(h)):
                windows = lights if r.random()<0.16 else glass
                windows.append((x, y, h-i-20, 4.48, 4.54, 0.56, 0))
    C.multi_box(blocks, W.mat("壁", (0.61, 0.68, 0.76)), "ビル")
    C.multi_box(roof, W.mat("屋上", (0.47, 0.56, 0.65)), "屋上")
    C.multi_box(glass, W.mat("青いガラス", (0.041, 0.12, 0.21), 0.29), "窓")
    C.multi_box(lights, W.mat("窓明かり", (0.24, 0.12, 0.02), emit=(1, 0.47, 0.14), emit_strength=1.57), "明かり")
    W.box((0, 0, -20.02), (300, 300, 0.04), W.mat("通り", (0.08, 0.1, 0.13)), bevel=0)
    C.skyline(seed=4, y_from=56, y_to=190, x=(-130, 130), n=29, hmin=4, hmax=31)


def sunset():
    FJ.sky(lo=(1, 0.56, 0.31), hi=(0.18, 0.36, 0.79), strength=0.83)
    FJ.sun(24, 127, 4.3, (1, 0.74, 0.49))
    fill((0, -5, 9), (0, 1, 1), power=990, size=10)
    towers()


def s01_rule(nf):
    riders = crowd()
    sunset()
    dolly(nf, (1, -4.7, 4.45), (0.7, -9.7, 18.7), (0, 0.5, 0.39), 21,
          to=(0, 3.3, 0.22))
    for j in range(-2, 5):
        direction = (-1)**j
        def path(t):
            return (direction*(20*t-10), 5.8*j+1.79*sin(2*pi*t+j*0.72), 0.18+0.51*sin(2*pi*t+j))
        # ビルから空中へ順にせり出し、後ろから皿が追いかける。
        pivot = link("のびる道", pos=path(0))
        lane(lambda t: Vector(path(t))-Vector(path(0)), 60, pivot)
        on = 1 if j==0 else 6+6*abs(j)
        if j:
            key(pivot, on, scale=(0.001, 1, 1))
            key(pivot, on+32, scale=1)
        for i in range(15):
            start = on+15*i-(70 if j==0 else 0)
            if start>=nf:
                break
            tray = ride(NORMAL[(i+j)%4], riders[(i+j)%5], TOPPINGS[i%3])
            for f in range(start, start+152, 3):
                u = min(1, (f-start)/150)
                a = math.atan(0.56*cos(2*pi*u+j*0.72)*direction)
                key(tray, f, path(u), (0, -0.16*direction*cos(2*pi*u+j), 0.61*direction+a))
            key(tray, start-1, scale=0.0001)
            key(tray, start, scale=1)
            key(tray, start+150, scale=1)
            key(tray, start+151, scale=0.0001)


def s02_city(nf):
    riders = crowd()
    manager = body(L(PF.KACHO, face="shout"), "ふち")
    r = random.Random(15)
    for i in range(5):
        x = 2.1*i-4.2
        actor(i+9, worker(r), [(1, x, 5.7), (37, x+0.6, 5.4), (nf, x+0.6, 5.4, 180)], nf,
              face_at=(34, "surprised", "cheek"))
    FJ.sky(lo=(0.72, 0.85, 1), hi=(0.08, 0.32, 0.86), strength=0.87)
    FJ.sun(51, 134, 4.5)
    PF.crossing_set(seed=3)
    # スクランブル交差点の中央は、進行方向と直角に白線を引く。
    import bmesh
    stripes = bpy.data.objects["zebra_bars"].data
    bm = bmesh.new()
    bm.from_mesh(stripes)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if max(abs(v.co.x), abs(v.co.y))<8.2], context='VERTS')
    bm.to_mesh(stripes)
    bm.free()
    C.multi_box([(i*0.68, s*i*0.68, 0.015, 0.43, 2.57, 0.016, s*pi/4)
                 for s in (-1, 1) for i in range(-11, 12) if s>0 or abs(i)>1], bpy.data.materials["zebra"], "横断歩道")
    for x in range(-10, 11, 5):
        W.box((x, 8.34, 1.84), (0.27, 0.37, 3.68), W.mat("駅の柱", (0.4, 0.55, 0.62)))
    W.box((0, 8.44, 3.73), (21, 1.2, 0.34), W.mat("駅の屋根", (0.06, 0.15, 0.21)))
    label("駅前", ["駅　中央口"], (0, 7.76, 3.61), 4.29, 1.04, bg=(1, 87, 100), fg=(255, 255, 255))
    fill((0, -3.4, 4), (0, 0, 1.2), power=490, size=6)
    straight(0, 0.58)
    straight(3, 0.72)
    # 61〜105は課長と同じ速さで横移動。背景の逆走する列とネクタイで風を見せる。
    tray = ride("青", manager, yaw=0.67)
    fish = link("まぐろ", sushi("まぐろ"), tray, (-0.522, 0.055, 0.119))
    fish.rotation_euler.z = pi/2
    tie = link("風になびく", parent=tray, pos=(0, -0.26, 0.811))
    W.box((-0.296, -0.045, 0), (0.634, 0.044, 0.071), W.mat("ネクタイ", COLORS["赤"])).parent = tie
    for f in range(1, nf+5, 3):
        key(tie, f, rot=(0, 0.21+0.16*sin(f*0.69), -0.38))
    for f, x in [(43, -14), (59, -4.15), (107, 4.15), (122, 14)]:
        key(tray, f, (x, 0, 0.58))
    for j, passes in enumerate(((6, 20, 33, 45, 128, 141, 156, 172), range(1, nf+9, 13))):
        for i, center in enumerate(passes):
            p = ride(NORMAL[i%4], riders[i%5], TOPPINGS[i%3], yaw=-0.61 if j else 0.65)
            for sign in (-1, 1):
                key(p, center+sign*18, (sign*(-12 if j else 13), j*3, 0.72 if j else 0.58))
            key(p, center-19, scale=0.0001)
            key(p, center-18, scale=1)
            key(p, center+18, scale=1)
            key(p, center+19, scale=0.0001)
    dolly(58, (3.3, -6.8, 3.9), (1.86, -4.09, 2.62), (0, 0.57, 1.2), 24)
    def x_at(f):
        return (f-83)*8.3/48
    PF.track_cam(lambda f: (x_at(f)+1.32, -2.59, 2.12),
                 lambda f: (x_at(f), 0, 1.19), 59, 107, 28)
    dolly(nf, (1.74, -3.83, 2.29), (4.82, -6.42, 3.58), (0, 0.37, 1.29), 24, first=108)


def s03_plates(nf):
    boss = body(L(KF.BOSS, face="happy"), ("wave", "hold"))
    rookie = body(L(PF.YOUNG_M, face="worried"), "cheek")
    r = random.Random(25)
    for i in range(6):
        x = (i-2.5)*0.74
        p = person((x, 2.74, 0), 180+14*x, seed=i+40, look=worker(r, "surprised"), arms="cheek", alt="hold", nf=nf)
        for f in range(1, nf+6, 5):
            key(p, f, rot=(0, 0.065*sin(f/8+i), pi-0.25*x+0.24*sin(f/11+i)))
    sushi("大トロ")
    sushi("かっぱ巻き")
    office()
    straight(0.93, 0.47)
    for j, (color, who, kind, name) in enumerate([("金", boss, "大トロ", "部長"), ("白", rookie, "かっぱ巻き", "新人　100円")]):
        p = ride(color, who, kind)
        label(name, [name], (0, -0.868, 0.124), 0.61 if not j else 1.03, 0.228, p,
              bg=(255, 203, 39) if not j else (255, 255, 255), fg=(88, 23, 1) if not j else (15, 48, 103))
        x = 1.02*(2*j-1)
        for f, dx in [(1, -3.3), (31, 0), (149, 0), (nf, 1.12)]:
            key(p, f, (x+dx, 0.93, 0.47))
    dolly(62, (0.18, -4.8, 2.32), (-0.83, -2.15, 1.96), (0, 1, 1.17), 25, to=(-1, 0.92, 1.07))
    dolly(112, (0.62, -2.33, 2.17), (1.23, -1.72, 1.87), (1.02, 0.93, 1.06), 27, first=63)
    dolly(nf, (0, -4.82, 2.4), (1.14, -4.31, 2.11), (0, 1, 1.18), 25, first=113, to=(1.07, 1, 1.18))


def s04_diet(nf):
    r = random.Random(22)
    reps = [body(giin(r), ("up", "wave")), body(giin(r), ("hold", "wave"))]
    riders = [body(worker(r, "shout"), "up") for _ in range(3)]
    sushi("大トロ")
    for k in TOPPINGS:
        sushi(k)
    BF.diet_building()
    straight(0, 0.49)
    straight(2.35, 2.04, express=True)
    label("特急", ["議員だけ　特急"], (0, 3.5, 4.16), 3.44, 0.62, bg=(123, 13, 4), fg=(255, 220, 84))
    for i in range(7):
        p = ride(NORMAL[i%4], riders[i%3], TOPPINGS[i%3], yaw=0.26)
        key(p, 1, (i*2.09-8.36, 0, 0.49))
        key(p, nf, (i*2.09-4.18, 0, 0.49))
    for i in range(7):
        p = ride("金", reps[i%2], "大トロ", yaw=0.31)
        start = 56+13*i
        if i==0:
            for f, x in [(1, -14), (27, -0.52), (60, 1.86), (84, 14)]:
                key(p, f, (x, 2.35, 2.04))
        else:
            for sign in (-1, 1):
                key(p, start+sign*29, (sign*14, 2.35, 2.04))
    fill((0, -3, 6), (0, 2, 1.2), power=620, size=6)
    dolly(26, (1, -11, 2.39), (0, -6, 2.81), (0, 2.9, 4.57), 19, to=(0, 2, 2.1))
    dolly(60, (0, -1.34, 3.35), (1.85, -1.32, 3.34), (-0.52, 2.35, 2.68), 28,
          first=27, to=(1.86, 2.35, 2.68))
    dolly(nf, (-1.28, -5.4, 2.46), (1.14, -4.63, 2.01), (0, 1.1, 1.89), 23, first=61, to=(0, 1.1, 1.78))


