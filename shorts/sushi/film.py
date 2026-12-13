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
    # 時刻の札は寄りだけ。引いたときには人物の顔の後ろに文字を残さない。
    panel = link("時刻", pos=(0, 3.54, 1.48))
    label("夕方", ["夕方 5時59分"], ZERO, 1.53, 0.39, panel)
    key(panel, 29, scale=1)
    key(panel, 30, scale=0.0001)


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
    key(rail, hit+13, (0, 0, 0.43))
    for f in range(hit+14, nf+1):
        key(rail, f, (10.8*((f-hit-13)/(nf-hit-13))**2, 0, 0.43))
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
    far = [(x, r.uniform(48, 80), -3, 11, 12, r.uniform(34, 56), 0) for x in range(-96, 97, 12)]
    C.multi_box(far, C.windows_mat("遠くの窓", (0.61, 0.61, 0.74)), "遠くのビル")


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
    for y, z, sign in [(0, 0.58, 1), (3, 0.72, -1)]:
        belt = link("走るベルト")
        straight(y, z, span=32, parent=belt)
        key(belt, 1, (-sign*15, 0, 0))
        key(belt, nf, (sign*15, 0, 0))
    # 61〜105は課長と同じ速さで横移動。背景の逆走する列とネクタイで風を見せる。
    tray = ride("青", manager, yaw=0.67)
    fill((0.6, -2, 2.8), (0, 0, 1), power=65, size=2.5).parent = tray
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
    dolly(112, (0.62, -2.33, 2.17), (1.23, -2.08, 1.87), (1.02, 0.93, 1.06), 27, first=63)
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
    express = link("上のベルト")
    straight(2.35, 2.04, span=32, parent=express, express=True)
    key(express, 1, (-15, 0, 0))
    key(express, nf, (15, 0, 0))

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
    dolly(26, (1, -14, 2.39), (0, -9, 2.81), (0, 2.9, 8.57), 18, to=(0, 2, 5.4))
    dolly(60, (0, -1.34, 3.35), (1.85, -1.32, 3.34), (-0.52, 2.35, 2.78), 28,
          first=27, to=(1.86, 2.35, 2.78))
    dolly(nf, (-1.28, -5.4, 2.46), (1.14, -4.63, 2.01), (0, 1.1, 1.89), 23, first=61, to=(0, 1.1, 1.78))


def s05_jam(nf):
    riders = crowd()
    top = body(L(TANAKA, face="shout"), "up")
    sunset()
    straight(0, 0.68)
    for j in (1, 2):
        y, z = 3*j, 1.1+0.42*j
        straight(y, z)
        for i in range(11):
            p = ride(NORMAL[(i+j)%4], riders[i%5], TOPPINGS[i%3], yaw=0.38)
            for f, dx in [(1, -2.7), (42+j*3, 0.15), (49+j*3, 0), (nf, 0.28)]:
                key(p, f, ((i-5)*1.81+dx, y, z))
    # 次の皿が下にすべりこむたび、山全体が一段上がる。上ほど揺れ幅が大きい。
    stack = link("皿の山", pos=(0, 0, 0.68))
    for f in range(1, nf+3, 2):
        k = smooth((f-38)/112)
        key(stack, f, rot=(0.043*k*sin(f/9), 0.176*k*sin(f/6), 0))
    step = 0.151
    count = 27
    for i in range(count+1):
        p = ride(NORMAL[i%4], top if not i else None, "まぐろ" if not i else None, parent=stack)
        t = 19+5*i
        if i:
            key(p, t-4, (-1.89, 0, 0))
            key(p, t, (0, 0, 0))
        for j in range(i+1, count+1):
            z = (j-i)*step
            key(p, 19+5*j-4, (0, 0, z-step))
            key(p, 19+5*j-1, (0, 0, z+0.036))
            key(p, 19+5*j, (0, 0, z))
        if i:
            key(p, t-26, (-12, 0, 0))
            key(p, t-27, scale=0.0001)
            key(p, t-26, scale=1)
    for i in range(1, 6):
        p = ride(NORMAL[i%4], riders[i%5], TOPPINGS[i%3])
        key(p, 1, (i*1.83-0.5, 0, 0.68))
        key(p, 25, (i*1.83, 0, 0.68))
    dolly(108, (1.48, -3.95, 2.41), (-1.49, -6.8, 4.44), (0, 0, 1.41), 24, to=(0, 0, 2.53))
    dolly(nf, (-1.49, -6.8, 4.44), (1.67, -8.79, 4.21), (0, 0, 2.53), 24, first=109, to=(0, 0, 3.22))


def izakaya_props():
    # 取っ手の中心を原点にして、持つ手に合わせて左右を反転する。
    glass = W.mat("厚いガラス", (0.68, 0.88, 1), 0.19)
    beer = W.mat("生ビール", (1, 0.43, 0.008), 0.21, emit=(1, 0.31, 0.01), emit_strength=0.24)
    foam = W.mat("泡", (1, 0.98, 0.88))
    parts = [F._cyl(0.136, 0.142, 0.325, (0.205, 0, 0), beer, verts=24),
             F._cyl(0.143, 0.143, 0.04, (0.205, 0, -0.17), glass, verts=24),
             F._cyl(0.149, 0.15, 0.078, (0.205, 0, 0.18), foam, verts=24),
             W.box(ZERO, (0.039, 0.058, 0.245), glass, bevel=0.013)]
    for s in (-1, 1):
        parts.append(W.box((0.056, 0, s*0.112), (0.125, 0.058, 0.04), glass, bevel=0.01))
        parts.append(W.box((0.126, s*0.116, 0), (0.018, 0.018, 0.253), foam, bevel=0.005))
    parts.append(C.multi_ball([(0.205+0.093*cos(i), 0.093*sin(i), 0.212+0.012*sin(4*i),
                                0.062, (1, 1, 0.84)) for i in range(7)], foam, "泡立ち", sub=2))
    mug = F._join(parts, "ジョッキ")
    sauce = W.mat("たれ", (0.67, 0.142, 0.021), 0.23)
    leek = W.mat("ねぎ", (0.53, 0.81, 0.17))
    char = W.mat("焼き目", (0.21, 0.047, 0.008))
    parts = [F._cyl(0.014, 0.012, 0.76, (0, 0, 0.245), W.mat("竹串", (0.94, 0.61, 0.26)))]
    for i in range(3):
        z = 0.197+0.167*i
        parts.append(W.box((0, 0, z), (0.168, 0.146, 0.137), sauce, rot=(0, 0, i*0.32), bevel=0.033))
        parts.append(W.box((0, 0, z+0.018), (0.157, 0.155, 0.019), char, rot=(0, 0.19, i*0.32)))
        if i<2:
            parts.append(F._cyl(0.056, 0.056, 0.147, (0, 0, z+0.083), leek, rot=(0, pi/2, 0)))
    return mug, F._join(parts, "ねぎま")


def lantern(color):
    paper = W.mat("提灯"+str(color), color, emit=color, emit_strength=0.93)
    black = W.mat("提灯の口", (0.027, 0.013, 0.019))
    rib = W.mat("竹ひご"+str(color), tuple(0.42*c for c in color))
    parts = [F._ball(0.255, ZERO, paper, sub=3, sc=(1, 1, 1.42))]
    for i in range(-5, 6):
        z = i*0.054
        r = 0.258*math.sqrt(1-(z/0.36)**2)
        parts.append(F._cyl(r, r, 0.009, (0, 0, z), rib, verts=24))
    for s in (-1, 1):
        parts.append(F._cyl(0.159, 0.159, 0.071, (0, 0, s*0.322), black, verts=24))
    parts.append(F._cyl(0.012, 0.012, 0.32, (0, 0, 0.51), black))
    return F._join(parts, "提灯")


def izakaya_set(nf):
    FJ.sky(lo=(1, 0.37, 0.19), hi=(0.12, 0.16, 0.52), strength=0.51)
    FJ.sun(18, 134, 2.3, (1, 0.56, 0.33))
    red, gold = [lantern(c) for c in ((1, 0.022, 0.009), (1, 0.54, 0.055))]
    wood = W.mat("飴色の木", (0.57, 0.218, 0.055), 0.42)
    beam = W.mat("焼き杉", (0.15, 0.039, 0.019))
    tile = W.mat("いぶし瓦", (0.04, 0.057, 0.112))
    plaster = W.mat("土壁", (0.94, 0.58, 0.29))
    # レーンの両端に入口と出口。手前は開け、カウンター越しに奥の棚まで見せる。
    W.box((0.32, 0.64, -0.11), (8.55, 4.81, 0.22), wood)
    W.box((0.32, 0.64, -8.21), (8.42, 4.69, 16), tile)
    W.box((0.32, 0.64, 3.32), (9.36, 5.45, 0.3), tile)
    W.box((0.32, 2.87, 1.6), (8.52, 0.22, 3.2), plaster)
    for x in (-3.84, 4.48):
        W.box((x, 2.17, 1.58), (0.19, 1.36, 3.16), beam)
        W.box((x, 0, 3.04), (0.31, 3.55, 0.27), beam)
        for s in (-1, 1):
            W.box((x, 1.54*s, 1.51), (0.19, 0.19, 3.02), beam)
            link("軒の赤提灯", red, pos=(x+math.copysign(0.27, x), 1.47*s, 2.54))
    for i, char in enumerate("居酒屋"):
        cloth = link("のれん", pos=(-3.88, (1-i)*0.91, 2.93))
        panel = label("のれん"+char, [char], (0, 0, -0.454), 0.88, 0.91, cloth,
                      bg=(18, 37, 85), fg=(255, 242, 202), border=None)
        panel.rotation_euler.z = -pi/2
        for f in range(1, nf+5, 3):
            key(cloth, f, rot=(0, -0.13-0.115*sin(2*pi*f/30+i), 0))
    W.box((0.32, 1.129, 0.51), (7.84, 0.26, 1.02), beam)
    W.box((0.32, 1.12, 1.04), (8.08, 0.42, 0.104), wood)
    W.box((0.32, 2.54, 1.145), (8.03, 0.45, 0.11), beam)
    for i in range(-5, 7):
        x = i*0.685
        link("店内の提灯", gold if i%3==0 else red, pos=(x, 1.76, 2.64))
    for i, word in enumerate(("枝豆", "刺身", "焼鳥", "冷奴", "串焼", "地酒", "塩焼", "煮物", "唐揚", "麦酒")):
        x = (i-5 if i<5 else i-4)*0.68
        label("短冊"+word, list(word), (x, 2.74, 2.075), 0.425, 0.849,
              border=(168, 49, 20) if i%2 else None)
    for i, rgb in enumerate(((0.034, 0.21, 0.093), (0.32, 0.075, 0.013), (0.024, 0.055, 0.19))):
        bottle = W.mat("酒びん"+str(i), rgb, 0.24)
        parts = [F._cyl(0.082, 0.082, 0.281, (0, 0, 0.14), bottle, verts=12),
                 F._cyl(0.082, 0.032, 0.072, (0, 0, 0.316), bottle, verts=12),
                 F._cyl(0.032, 0.032, 0.084, (0, 0, 0.386), bottle, verts=12),
                 F._cyl(0.083, 0.083, 0.112, (0, 0, 0.136), W.mat("和紙", (1, 0.83, 0.56)), verts=12)]
        bottle_mesh = F._join(parts, "一升びん")
        for j in range(-5, 6):
            link("酒", bottle_mesh, pos=(0.683*j+0.198*(i-1), 2.51, 1.2))
    # 窓の明かりが灯り始めた夕景。
    blocks, windows = [], []
    for i in range(-8, 9):
        x, y, z = 3.8*i, 9+abs(i%5-2)*1.6, 0.7+0.71*(i%4)
        blocks.append((x, y, z-8, 3.48, 3.5, 16, 0))
        for j in range(8):
            for k in range(-2, 3):
                if (j*7+i+k*3)%5<2:
                    windows.append((x+0.6*k, y-1.76, z-0.56-j, 0.39, 0.04, 0.49, 0))
    C.multi_box(blocks, W.mat("夕景", (0.072, 0.11, 0.23)), "街並み")
    W.box((0, 0, -14), (180, 180, 0.2), W.mat("夕方の街路", (0.07, 0.085, 0.17)), bevel=0)
    C.multi_box(windows, W.mat("夕窓", (1, 0.62, 0.21), emit=(1, 0.51, 0.08), emit_strength=1.1), "窓")
    fill((0, -2.7, 3.04), (0, 1, 1.4), power=295, size=5, col=(1, 0.83, 0.66))
    for x in (-2.43, 2.43):
        fill((x, 0.6, 3.06), (x, 1.12, 1.09), power=96, size=2.4, col=(1, 0.62, 0.24))
    for x in (-6, 7):
        fill((x, -2, 3.31), (x, 0, 1.25), power=169, size=4)


def izakaya_body(look, chef=False):
    """この場面だけ、下ろした腕を肩から動かせる袖と手に差し替える。"""
    import bmesh
    torso = (FJ.person_mesh(0, "stand", "down", look) if chef else body(look, "down")).copy()
    bm = bmesh.new()
    bm.from_mesh(torso)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x)>0.201 and v.co.z<(1.31 if chef else 0.83)],
                     context='VERTS')
    bm.to_mesh(torso)
    bm.free()
    sleeve = F._join([W.box((0, 0, -0.05), (0.131, 0.131, 0.90), W.mat("袖"+str(look["top"]), look["top"]), bevel=0),
                      W.box((0, 0, 0.45), (0.137, 0.137, 0.10), W.mat("袖口", (1, 0.94, 0.84)), bevel=0)], "袖")
    return torso, sleeve


def izakaya_arm(parent, sleeve, hand, shoulder):
    arm = link("肩から手首", parent=parent)
    link("袖", sleeve, arm)
    palm = link("手元", parent=parent)
    link("手", hand, palm)
    def reach(f, pos):
        d = Vector(pos)-Vector(shoulder)
        key(arm, f, Vector(shoulder)+d/2, d.to_track_quat('Z', 'Y').to_euler(), (1, 1, d.length))
        key(palm, f, pos)
    return palm, reach


def s05b_izakaya(nf):
    cook = dict(top=(0.035, 0.068, 0.16), band=True, face="happy", hair=(0.028, 0.018, 0.011))
    chef, uniform = izakaya_body(cook, True)
    looks = [TANAKA, PF.YOUNG_W, PF.KACHO, PF.YOUNG_M]
    riders = [izakaya_body(L(look, face="happy")) for look in looks]
    hand = W.box(ZERO, (0.145, 0.145, 0.145), W.mat("手のひら", PF.VP.SKIN[0]), bevel=0)
    fist = hand.data
    bpy.data.objects.remove(hand, do_unlink=True)
    mug, skewer = izakaya_props()
    izakaya_set(nf)
    master = link("大将", pos=(0, 1.44, 0.44))
    link("はちまきの大将", chef, master).rotation_euler.z = pi
    W.box((0, -0.12, 0.925), (0.361, 0.028, 0.645), W.mat("前掛け", (1, 0.93, 0.77))).parent = master
    hands = {s: izakaya_arm(master, uniform, fist, (s*0.261, 0, 1.22)) for s in (-1, 1)}

    # 田中さんが108コマ目に大将の正面へ。30コマごとに次の一人が同じ位置を通る。
    def x_at(f):
        return (f-108)*0.064
    belt = link("店を貫くベルト")
    straight(0, 0.55, span=32, parent=belt)
    for f in (1, nf):
        key(belt, f, (x_at(f), 0, 0))
    for i in range(-4, 7):
        take = 108+30*i
        toast = 161+60*max(0, i//2)
        tray = ride(NORMAL[i%4], parent=belt, pos=(-1.92*i, 0, 0.55))
        torso, sleeve = riders[i%len(riders)]
        rider = link("カウンターを向く", parent=tray, pos=(0, 0, 0.104))
        link("正座の会社員", torso, rider).rotation_euler.z = pi
        for f, a in [(take-23, 0.14), (take-10, 1.67), (take-2, pi), (take+1, pi),
                     (take+7, 1.47), (take+13, 0), (toast+9, 0), (toast+32, 0.49),
                     (toast+47, 0.49), (toast+58, 0), (toast+63, 0), (toast+78, 0.49)]:
            key(rider, f, rot=(0, 0, a))
        for s in (-1, 1):
            # 隣り合う二人は持ち手を逆に。大将の手の上から同じ位置で受け取る。
            beer = s == (-1 if i%2==0 else 1)
            item = mug if beer else skewer
            name = "生ビール" if beer else "焼き鳥"
            palm, reach = izakaya_arm(rider, sleeve, fist, (0.26*s, 0, 0.745))
            serve, offer = hands[-s]
            # 大将は底を支え、客は取っ手を握る。このとき客は後ろ向きなので左右が逆。
            grip = 0.335 if beer else 0.56
            handle = 0.205 if beer else 0
            for dt, y, z in [(-23, -0.28, 0.74), (-17, -0.34, 0.8), (-9, -0.83, 0.83),
                             (0, -0.87, 0.77), (5, -0.38, 0.76)]:
                offer(take+dt, (-s*(grip+handle), y, z))
            serving = link("差し出す", parent=serve, pos=(s*handle, 0, 0.21))
            serving.rotation_euler.z = pi
            link(name, item, serving).scale.x = s
            key(serving, take-23, scale=0.001)
            key(serving, take-18, scale=1)
            key(serving, take-1, scale=1)
            key(serving, take, scale=0.001)
            held = link("受け取る", parent=palm)
            link(name, item, held).scale.x = s
            key(held, take-1, scale=0.001)
            key(held, take, scale=1)
            for dt, x, y, z in [(-13, 0.26, -0.28, 0.36), (-6, 0.37, -0.32, 0.58),
                                (0, grip, -0.57, 0.766),
                                (5, 0.39, -0.21, 0.68), (12, 0.29, -0.24, 0.65)]:
                reach(take+dt, (s*x, y, z))
            if beer:
                for dt, x, z in [(-11, 0.29, 0.65), (-8, 0.33, 0.57), (-3, 0.515, 1.13),
                                 (0, 0.611, 1.159), (2, 0.611, 1.159), (7, 0.37, 1.26),
                                 (15, 0.36, 1.135), (28, 0.382, 1.234), (44, 0.35, 1.11),
                                 (60, 0.611, 1.159), (62, 0.611, 1.159), (71, 0.35, 1.22)]:
                    reach(toast+dt, (s*x, -0.24, z))
            else:
                key(held, take, rot=ZERO)
                key(held, take+14, rot=(0, s*0.22, 0))
                reach(toast, (s*0.29, -0.21, 0.84))
                reach(toast+13, (s*0.31, -0.24, 0.61))

    # のれん越しの入口 → 大将の手元 → 二人の乾杯 → 店の反対側の夕空。
    dolly(66, (-8.63, -2.79, 2.32), (-7.45, -2.43, 1.94), (-4.17, 0, 1.66), 26, to=(-3.73, 0, 1.69))
    dolly(144, (1.7, -3.55, 2.65), (0.99, -2.87, 2.34), (-0.17, 0.54, 1.46), 27,
          first=67, to=(0.37, 0.55, 1.36))
    PF.track_cam(lambda f: (x_at(f)-0.96, -3.96, 1.94),
                 lambda f: (x_at(f)-0.96, 0, 1.37), 145, 173, 24)
    dolly(nf, (8.09, -2.76, 2.24), (11.76, -4.73, 2.84), (4.44, 0, 1.48), 26,
          first=174, to=(7.84, 0, 1.27))


def s06_space(nf):
    riders = crowd()
    FJ.room((0.013, 0.019, 0.081), 0.35)
    FJ.sun(32, 147, 4.5, (1, 0.94, 0.84))
    fill((-4, -11, 9), ZERO, power=1580, size=10, col=(0.72, 0.85, 1))
    r = random.Random(65)
    for j, rgb in enumerate(((0.5, 0.74, 1), (1, 0.84, 0.58))):
        stars = [(r.uniform(-65, 65), 58, r.uniform(-100, 69), r.uniform(0.043, 0.167), (1, 1, 1))
                 for i in range(810)]
        C.multi_ball(stars, W.mat("星"+str(j), (0.04, 0.03, 0.05), emit=rgb, emit_strength=2.35), "星空")
    # 縞模様と輪の傾きをそろえる。内外の細い輪に挟まれた赤い輪が本線。
    planet = link("土星の傾き")
    planet.rotation_euler = (0.17, -0.21, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=4.27)
    ball = bpy.context.object
    ball.scale.z = 0.91
    ball.parent = planet
    for j, col in enumerate(((0.85, 0.43, 0.14), (0.97, 0.68, 0.36), (0.6, 0.26, 0.095), (1, 0.79, 0.47))):
        ball.data.materials.append(W.mat("土星のしま"+str(j), col, emit=col, emit_strength=0.17))
    for poly in ball.data.polygons:
        poly.material_index = (0, 0, 1, 1, 3, 1, 1, 2, 0, 1, 0, 2, 0, 0, 3)[int(poly.center.z*4)%15]
        poly.use_smooth = True
    for radius, thickness in [(5.21, 0.11), (5.57, 0.18), (8.41, 0.108), (8.71, 0.1)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=thickness, major_segments=128, minor_segments=8)
        o = bpy.context.object
        o.parent = planet
        o.scale.z = 0.17
        o.data.materials.append(metal("輪の氷", (0.97, 0.68, 0.29), 0.24))
    def orbit(a):
        return (7*sin(a), -7*cos(a), 0)
    lane(lambda t: orbit(2*pi*t), 128, planet)
    fleet = link("大回転", parent=planet)
    for i in range(21):
        a = 2*pi*i/21
        ride(NORMAL[i%4], riders[i%5], TOPPINGS[i%3], yaw=a+0.43, parent=fleet, pos=orbit(a))
    for f in range(1, nf+3, 2):
        key(fleet, f, rot=(0, 0, 0.047*(f-1)+0.00011*(f-1)**2))
    def up(t):
        return (-10*(1-t), -7, -12*(1-t)**1.65-0.31)
    lane(up, 46, planet)
    for i in range(12):
        start = i*13-51
        p = ride(NORMAL[i%4], riders[i%5], TOPPINGS[i%3], parent=planet)
        for k in range(61):
            t = k/60
            key(p, start+k, up(t), rot=(0, -math.atan(1.98*(1-t)**0.65), 0), scale=max(0.001, 0.82*smooth((1-t)*7)))
        key(p, start-1, scale=0.0001)
    dolly(105, (-10.6, -16.5, 0.8), (0, -23.6, 6.13), (-6.15, -7, -6.7), 23,
          to=(0, 0, -0.66))
    dolly(160, (0, -24, 6.13), (-3.6, -12.35, 3.72), ZERO, 23, first=106, to=(-0.4, -6.82, 0.25))
    dolly(nf, (-3.6, -12.35, 3.72), (0.33, -20.95, 9.2), (-0.4, -6.82, 0.25), 23, first=161, to=ZERO)


def entrance():
    FJ.sky(lo=(0.048, 0.071, 0.23), hi=(0.009, 0.013, 0.064), strength=0.73)
    FJ.sun(42, -106, 0.73, (0.46, 0.58, 1))
    wall = W.mat("家の壁", (0.88, 0.67, 0.43))
    cedar = W.mat("玄関の木", (0.29, 0.085, 0.031))
    slate = W.mat("瓦", (0.039, 0.077, 0.15))
    light = W.mat("家の明かり", (0.24, 0.1, 0.036), emit=(1, 0.57, 0.22), emit_strength=2.18)
    W.box((0, 6, -0.09), (110, 110, 0.18), W.mat("夜道", (0.08, 0.097, 0.16)))
    W.box((-2.16, 4.35, 1.9), (5.92, 4, 3.8), wall)
    W.box((-2.16, 4.35, 3.85), (6.44, 4.8, 0.28), slate)
    W.box((-1.03, 2.24, 1.18), (1.32, 0.27, 2.36), cedar)
    W.box((-1.03, 2.26, 2.54), (2.84, 1.54, 0.14), slate)
    W.box((-1.03, 1.8, 0.074), (2.32, 1.32, 0.148), W.mat("石の段", (0.39, 0.39, 0.4)))
    for i in range(4):
        W.box((-1.42+i*0.26, 2.08, 1.79), (0.163, 0.05, 0.75), light)
    W.box((-3.19, 2.29, 1.48), (2.11, 0.155, 1.24), light)
    for i in range(5):
        W.box((-4.24+i*0.525, 2.19, 1.48), (0.05, 0.064, 1.29), cedar)
    label("表札", ["田中"], (0.124, 2.26, 1.79), 0.69, 0.34)
    W.box((0.12, 2.16, 2.21), (0.38, 0.26, 0.19), light)
    C.point_light((0.11, 1.77, 2.22), 52, (1, 0.58, 0.25), 0.27)
    fill((0, -2, 3.7), (0, 1, 1.1), power=232, size=4, col=(1, 0.82, 0.72))
    fill((4, 8, 5), (3, 4, 0), power=540, size=6, col=(0.42, 0.56, 1))
    for i in range(6):
        for x in (0, 7):
            y = 9+4.61*i
            W.box((x, y, 2.06), (4, 4.16, 4.12), wall)
            W.box((x, y, 4.21), (4.46, 4.36, 0.24), slate)
            W.box((x, y-2.1, 2.8), (1.88, 0.1, 1.1), light)
            W.box((1.986 if x==0 else 5.014, y, 1.91), (0.11, 1.86, 1.2), light)
    for x in (-2.58, 0.58):
        F._cyl(0.17, 0.26, 0.42, (x, 1.61, 0.21), W.mat("植木鉢", (0.63, 0.14, 0.056)), verts=12)
        for j in range(3):
            F._ball(0.25, (x+0.16*(j-1), 1.61, 0.77-0.15*abs(j-1)), W.mat("葉", (0.062, 0.32, 0.07)))


def s07_home(nf):
    wife = guy(77, WIFE, [("wave", "happy"), ("down", "happy"), ("down", "surprised"),
                            ("cheek", "surprised")],
               lambda f: 0 if f<14 else 1 if f<26 else 2 if f<40 else 3 if f<122 else 0, nf)
    # 玄関で手を伸ばす二つの表情だけ、肩を軸に両腕を前へ。元の人物は変えない。
    for pose in wife.children[1:3]:
        pose.data = pose.data.copy()
        shoulder = Vector((0, 0, 1.22))
        for v in pose.data.vertices:
            if abs(v.co.x)>0.2 and v.co.z<1.31:
                v.co = shoulder+Matrix.Rotation(1.43, 3, 'X') @ (v.co-shoulder)
    husband = body(L(TANAKA, face="worried"), ("up", "wave"))
    sushi("えび")
    entrance()
    # 玄関の前を直進し、角を曲がって奥の道へ。距離を共通にして皿とレーンをそろえる。
    def route(d):
        a = min(pi/2, max(0, (d-1.1)/2.4))
        return (min(1.1, d)+2.4*sin(a), 2.4*(1-cos(a))+max(0, d-1.1-1.2*pi), 0.77)
    lane(lambda u: route(u*42-10), 108)
    p = ride("青", husband, "えび")
    for f in range(1, nf+1):
        u = smooth((f-17)/17)*(1-smooth((f-35)/10))
        key(wife, f, (-1.03, 1.31, 0.15), (0.42*u, 0, pi+0.16+0.67*smooth((f-18)/25)))
        d = -1.03+0.11*(f-24) if f<=24 else -1.03+0.082*(f-24)+0.00047*(f-24)**2
        key(p, f, route(d), (0, 0, -0.39-0.41*smooth((f-17)/27)+0.51*smooth((f-55)/35)))
    dolly(51, (-2.42, -4.4, 2.28), (-1.11, -4.37, 2.71), (-1.46, 0.45, 1.33), 24, to=(0.21, 0.4, 1.37))
    dolly(110, (0.82, -6.15, 2.39), (1.78, -5.96, 2.83), (1.11, 1.56, 1.09), 23,
          first=52, to=(1.18, 2.52, 1.11))
    dolly(nf, (1.78, -5.96, 2.83), (2.43, -5.43, 2.54), (1.18, 2.52, 1.11), 23,
          first=111, to=(1.29, 2.52, 1.18))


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
