"""もしも天下りが本当に空から降ってきたら？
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
guy, drive, bubble = UF.guy, UF.drive, UF.bubble
worker, giin, jump_keys = BF.worker, BF.giin, BF.jump_keys
TANAKA, WIFE = BF.TANAKA, BF.WIFE
RETIRED = L(TANAKA, hair=(0.48, 0.46, 0.44))
ADVISER = L(UF.ELDER, top=(0.23, 0.25, 0.29), bottom=(0.18, 0.20, 0.23), face="happy")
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
    """既存の人物のポーズ切替・ふきだし・噴射炎のキーも Empty に移す。"""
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


def say(name, lines, pos, on, off, cam, h, nf, col=None):
    bubble(lines, lambda f: pos, on, off, cam, h=h, nf=nf, key=name, col=col)


@lru_cache(None)
def throne():
    """えんじの革と金のびょう。正面は -y。飾りまで一脚分を一つのメッシュにする。"""
    leather = W.mat("革", (0.25, 0.014, 0.025), 0.37)
    leather.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.23
    gold = W.mat("金具", (0.83, 0.39, 0.035), 0.24, emit=(0.95, 0.43, 0.02), emit_strength=0.32)
    gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.72
    wood = W.mat("脚", (0.085, 0.031, 0.022), 0.32)
    parts = [W.box((0, 0, 0.43), (0.88, 0.72, 0.18), leather, bevel=0.06),
             W.box((0, 0, 0.345), (0.9, 0.73, 0.055), gold, bevel=0.02),
             W.box((0, 0.31, 1.08), (0.94, 0.18, 1.32), gold, bevel=0.07),
             W.box((0, 0.25, 1.08), (0.86, 0.19, 1.25), leather, bevel=0.075),
             F._ball(0.13, (0, 0.31, 1.73), gold, sc=(2.2, 0.64, 0.72))]
    for s in (-1, 1):
        x = s * 0.405
        parts += [W.box((x, 0, 0.62), (0.12, 0.67, 0.35), gold),
                  W.box((x, -0.03, 0.8), (0.17, 0.78, 0.14), leather, bevel=0.05),
                  F._ball(0.075, (x, -0.405, 0.8), gold),
                  F._ball(0.065, (x, 0.30, 1.76), gold)]
        for y in (-0.28, 0.28):
            parts += [F._cyl(0.046, 0.073, 0.31, (s * 0.35, y, 0.18), wood),
                      F._cyl(0.066, 0.055, 0.07, (s * 0.35, y, 0.035), gold)]
        for i in range(5):
            parts.append(F._ball(0.025, (s * 0.33, 0.153, 0.94 + 0.16 * i), gold, sub=1))
    # 襟とネクタイ
    parts += [W.box((0, -0.116, 1.069), (0.127, 0.02, 0.235), W.mat("襟", (0.97, 0.96, 0.9)), bevel=0),
              W.box((0, -0.13, 1.055), (0.055, 0.02, 0.26), leather, bevel=0.005)]
    return F._join(parts, "顧問の椅子")


@lru_cache(None)
def rider_mesh():
    return FJ.person_mesh(0, "sit", "hold", ADVISER)


def seat(pos, size=1, yaw=0, parent=None, rider=True):
    root = link("天下り", parent=parent, pos=pos)
    root.scale = (size,) * 3
    root.rotation_euler.z = yaw
    link("革張り", throne(), root)
    if rider:
        link("顧問", rider_mesh(), root, (0, 0, 0.405)).rotation_euler.z = pi
    return root


def land(root, hit, height=6, duration=20, bounce=0.11):
    target = root.location.copy()
    for f in range(hit - duration, hit + 1):
        u = (f - hit + duration) / duration
        key(root, f, target + Vector((0, 0, height * (1 - u * u))))
    for dt, z in ((3, bounce), (6, 0), (8, bounce / 4), (10, 0)):
        key(root, hit + dt, target + Vector((0, 0, z)))


def break_ceiling(pos, height, hit, home=False):
    """天井板を四方に残し、椅子の通り道だけ抜ける。"""
    x, y, z = pos
    mat = bpy.data.materials["home_ceiling" if home else "ceiling_bright"]
    panel = next(o for o in bpy.data.objects if o.active_material == mat)
    bpy.data.objects.remove(panel, do_unlink=True)
    if home:
        next(o for o in bpy.data.objects if o.active_material == bpy.data.materials["ceil_lamp"]).location.x = 1.6
    for s in (-1, 1):
        W.box((x + 6.7*s, y, height+0.05), (12, 26, 0.1), mat, bevel=0)
        W.box((x, y + 6.7*s, height+0.05), (1.4, 12, 0.1), mat, bevel=0)
    lid = link("天井板", pos=(x, y, height + 0.05))
    W.box(ZERO, (1.4, 1.4, 0.1), mat, bevel=0).parent = lid
    key(lid, hit-8 if not home else hit-6, scale=1)
    key(lid, hit-7 if not home else hit-5, scale=0.0001)
    W.box((x, y, height+3.5), (8, 8, 0.1), W.mat("天井裏", (0.04, 0.035, 0.03)), bevel=0)


@lru_cache(None)
def bits():
    white = W.mat("白いほこり", (0.91, 0.89, 0.83), alpha=0.67)
    gold = W.mat("金の粒", (0.12, 0.04, 0.001), emit=(1, 0.49, 0.01), emit_strength=2.35)
    plaster = W.mat("石こう", (0.63, 0.61, 0.56))
    meshes = []
    for obj in (F._ball(1, ZERO, white), W.box(ZERO, (1, 1, 1), gold, bevel=0),
                W.box(ZERO, (1, 0.69, 0.22), plaster, bevel=0)):
        meshes.append(obj.data)
        bpy.data.objects.remove(obj, do_unlink=True)
    return meshes


def impact(pos, hit, ceiling=None, size=1):
    r = random.Random(hit)
    for kind, mesh in enumerate(bits()):
        count = (24, 58, 23 if ceiling else 0)[kind]
        for i in range(count):
            root = link("飛び散る")
            link("粒子", mesh, root).visible_shadow = kind == 2
            a = 2*pi*(i+r.random())/count
            radius = size * r.uniform(0.65, 1.6)
            speed = r.uniform(3, 6.8)
            width = size * r.uniform(0.5, 1) * (0.23, 0.059, 0.17)[kind]
            start = hit + (r.randint(-5, -3) if kind == 2 else r.randint(0, 2))
            life = r.randrange(17, 29) if kind == 0 else r.randrange(32, 47)
            key(root, start-1, scale=0.0001)
            for dt in range(0, life+3, 3):
                u, t = min(1, dt/life), dt/FPS
                d = 0.34*size + radius*(1-(1-u)**3)
                z = size*(0.08+0.56*u if kind == 0 else max(0.04, speed*t-5*t*t))
                if kind == 2:
                    z = max(0.06, ceiling-pos[2]-4*t-5*t*t)
                    if sin(a) < 0 and abs(d*cos(a)) < 0.5:
                        a = -a
                p = (pos[0]+d*cos(a), pos[1]+d*sin(a), pos[2]+z)
                key(root, start+dt, p, (a+8*t, 5*t, a), max(0.0001, width * min(1, (1-u)*2)))


def startled(look, x, y, hit, nf, seed):
    root = guy(seed, look, [("hold", "neutral"), ("up", "surprised"), ("cheek", "surprised")],
               lambda f: 0 if f < hit-5 else 1 if f < hit+13 else 2, nf)
    sign = 1 if x > 0 else -1
    def pose(f):
        u = smooth((f-hit+5)/14)
        return (x + sign*0.15*u, y, 1.15*u*(1-u))
    drive(root, pose, nf, 180+sign*43, every=1)


def a00_open(nf):
    hit = fr(TL.T_RULE)
    pos = (0, 1.35, 0)
    r = random.Random(70)
    for i, (x, y) in enumerate([(-0.93, 1.65), (0.93, 1.65), (-1.6, 3.2), (1.6, 3.2)]):
        startled(TANAKA if i == 0 else worker(r), x, y, hit, nf, i)
    actor(8, worker(r), [(1, 1.5, 3.5), (74, -0.65, 3.5), (nf, -0.65, 3.5, 150)], nf,
          face_at=(hit, "surprised", "up"))
    elder = guy(9, ADVISER, [("hold", "happy"), (("hold", "wave"), "happy"), (("hold", "up"), "happy")],
                lambda f: 0 if f < hit+4 else 1 + (f//6)%2, nf, pose="sit")
    elder.location, elder.rotation_euler.z = (0, 0, 0.405), pi
    root = seat(pos, 1.1, -0.09, rider=False)
    elder.parent = root
    land(root, hit)
    BF.office(seed=7)
    break_ceiling(pos, 3, hit)
    fill((0.6, -1.6, 2.45), (0, 1.3, 1.3), power=165, size=4)
    PF.track_cam(lambda f: lerp((-0.78, -3.55, 1.7), (0.22, -2.05, 1.25), smooth(f/130)),
                 lambda f: (0, 1.35, 1.42+0.45*smooth((f-55)/24)-0.66*smooth((f-80)/16)), 1, nf, 23)
    impact(pos, hit, 3)


def crossing(night=False):
    if night:
        FJ.sky(lo=(0.055, 0.077, 0.19), hi=(0.003, 0.006, 0.04), strength=0.64)
        FJ.sun(40, -30, 0.26, (0.48, 0.61, 1))
    else:
        FJ.sky(lo=(0.67, 0.84, 1), hi=(0.045, 0.25, 0.65), strength=0.84)
        FJ.sun(50, 145, 4.5)
    PF.crossing_set(seed=3)


@lru_cache(None)
def parachute():
    """赤白の布を交互に張り、ふちからひじ掛けにひもを渡す。"""
    red = W.mat("赤い布", (0.85, 0.025, 0.043))
    white = W.mat("白い布", (0.96, 0.91, 0.76))
    cord = W.mat("ひも", (0.12, 0.08, 0.04))
    parts, verts, faces = [], [], []
    for i in range(24):
        a = i*pi/12
        for d, z in ((1.42, 3.3), (1.24, 3.69), (0.79, 3.97), (0.06, 4.09)):
            verts.append((d*cos(a), d*sin(a), z + 0.065*(i%2)))
        for j in range(3):
            k = 4*i+j
            faces.append((k, (k+4)%96, (k+5)%96, k+1))
        if i%3 == 0:
            p, q = Vector(verts[-4]), Vector((0.4 if cos(a)>0 else -0.4, 0.28*sin(a), 0.8))
            parts.append(F._cyl(0.01, 0.01, (p-q).length, (p+q)/2, cord,
                                rot=(p-q).to_track_quat('Z', 'Y').to_euler(), verts=5))
    cloth = W.mesh_from("落下傘", verts, faces, red)
    cloth.data.materials.append(white)
    for poly in cloth.data.polygons:
        poly.material_index = poly.index//6 % 2
    return F._join([cloth]+parts, "落下傘とひも")


def a01_rule(nf):
    crossing()
    fill((0, -3, 2), (0, 1, 5), power=490, size=6)
    dolly(nf, (0.6, -5.7, 1), (-0.45, -3.7, 1.2), (0, 0, 6.3), 25, to=(0, 0, 2.7))
    r = random.Random(101)
    places = [(0, 0, 5.4), (-2.6, 3, 7), (2.8, 4, 8.2)]
    for row in range(6):
        for col in range(-3, 4):
            places.append((col*3.6+r.uniform(-0.5, 0.5), 8+row*5, r.uniform(6, 18)+row*2))
    for i, (x, y, z) in enumerate(places):
        root = seat((x, y, z), 1.15 if i == 0 else 1)
        link("赤白のかさ", parachute(), root)
        for f in range(1, nf+4, 4):
            t = (f-1)/FPS
            key(root, f, (x+0.29*sin(t+i), y, z-0.91*t), (0.12, 0.08*sin(t+i), 0.24*cos(t+i)))


def newspaper(parent, nf):
    from PIL import Image, ImageDraw
    path = os.path.join(BF.ASSETS, "夕刊.png")
    im = Image.new("RGB", (960, 480), (246, 242, 224))
    d = ImageDraw.Draw(im)
    d.text((480, 80), "朝の新聞", font=BF.font(120), anchor="mm", fill="#25242b")
    d.line((20, 156, 940, 156), fill="black", width=9)
    d.text((710, 240), "晴れのち椅子", font=BF.font(66), anchor="mm", fill="#772010")
    for x in range(30, 938, 46):
        for y in range(184 if x<480 else 320, 450, 23):
            d.rectangle((x, y, x+28, y+14), fill="#605d59")
    im.save(path)
    page = link("新聞", parent=parent)
    PF.sign(ZERO, 0.78, 0.38, path, "新聞紙").parent = page
    for f in range(1, nf+3, 3):
        key(page, f, (0, -0.42, 0.99+0.025*sin(f/11)), (-0.32+0.05*sin(f/8), 0, 0))


def a02_office(nf):
    r = random.Random(102)
    for s in (-1, 1):
        emp = person((1.31*s, 1.58, 0), -90*s, look=worker(r), seed=20+s)
        for f, tilt in ((1, 0), (40, 0), (64, -0.38), (91, -0.38), (110, 0), (145, -0.38), (173, 0)):
            key(emp, f, rot=(tilt, 0, s*pi/2))
    boss = seat((0, 1.8, 0), 1.12)
    newspaper(boss, nf)
    BF.office(seed=7)
    BF.boss_desk(0, 0.83)
    W.box((0, 0.83, 0.75), (2.1, 0.94, 0.09), W.mat("大机", (0.24, 0.095, 0.04)))
    W.box((0, 0.48, 0.93), (0.64, 0.095, 0.27), W.mat("台座", (0.14, 0.055, 0.02)), bevel=0.012)
    label("顧問", ["顧問"], (0, 0.43, 0.93), 0.61, 0.25, bg=(255, 197, 58))
    cam = (0.16, -1.87, 1.44)
    say("席", "わしの席は\nここかね", (0, 1.25, 2.27), 45, 147, cam, 0.72, nf)
    dolly(nf, (-0.34, -3.1, 1.82), cam, (0, 1.48, 1.31), 26, to=(0, 1.48, 1.49))
    fill((0, -1, 2.5), (0, 1.5, 1.1), power=105, size=3)


def street_props():
    blue = W.mat("バスの屋根", (0.03, 0.3, 0.51))
    steel = W.mat("支柱", (0.14, 0.18, 0.23))
    for x in (1.45, 2.85):
        W.box((x, 2.85, 1.14), (0.095, 0.095, 2.28), steel)
    W.box((2.15, 2.3, 2.26), (1.92, 1.46, 0.14), blue)
    W.box((2.15, 2.55, 0.42), (1.55, 0.5, 0.1), blue)
    label("バス停", ["バス停"], (2.15, 1.55, 2.12), 1.43, 0.47, bg=(16, 92, 153), fg=(255, 255, 255))
    paint = W.mat("黄色の車", (0.93, 0.44, 0.016), 0.26)
    W.box((-2, 2, 0.63), (1.8, 3.75, 0.76), paint, bevel=0.16)
    W.box((-2, 2.14, 1.22), (1.61, 2.17, 0.66), W.mat("窓", (0.035, 0.092, 0.146), 0.2), bevel=0.12)
    W.box((-2, 2.14, 1.56), (1.6, 2.12, 0.085), paint)
    W.box((-2, 0.11, 0.53), (0.89, 0.05, 0.28), steel)
    for s in (-1, 1):
        W.box((-2+0.6*s, 0.12, 0.74), (0.37, 0.06, 0.21), W.mat("前灯", (1, 0.95, 0.7)))
        for y in (0.81, 3.18):
            F._cyl(0.37, 0.37, 0.24, (-2+0.82*s, y, 0.37), W.mat("タイヤ", (0.025, 0.02, 0.02)),
                   rot=(0, pi/2, 0), verts=16)


def a03_city(nf):
    r = random.Random(103)
    for i in range(10):
        s = (-1)**i
        y = -1.18 - 0.42*i if i < 6 else 4.65 + (i-6)*0.54
        x = -s*(6.2 + i%6)
        actor(30+i, worker(r, "surprised"), [(1, x, y), (nf, x+s*18, y-0.25)], nf, period=4, bob=0.065)
    crossing()
    street_props()
    cam = (0, -5.25, 2.15)
    say("交差点", "どこに座れば\nいいのかね", (0, -0.45, 3.04), 111, nf+1, cam, 1.05, nf)
    PF.track_cam(lambda f: lerp((0.2, -7.6, 2.65), cam, smooth((f-82)/92)),
                 lambda f: (0, 1, 3.75-1.94*smooth((f-63)/62)), 1, nf, 23)
    fill((0, -4, 5), (0, 1, 1), power=470, size=6)
    drops = [((-2, 2.14, 1.603), 73, 1.16), ((2.15, 2.3, 2.33), 87, 1.12), ((0, -0.1, 0.02), 101, 1.31)]
    for pos, hit, size in drops:
        land(seat(pos, size, -pos[0]*0.12), hit, 10, 34)
    for i in range(32):
        x, y = (i%7-3)*2.1, 7.5 + (i//7)*2.6
        land(seat((x, y, 0.02), 1.12, r.uniform(-0.6, 0.6)), 35+i*5, 15, 67)
    for pos, hit, size in drops:
        impact(pos, hit, size=0.7*size)


def a04_home(nf):
    hit, pos = 49, (0, 2.48, 0.44)
    startled(WIFE, -0.93, 1.74, hit, nf, 41)
    startled(TANAKA, 0.93, 1.74, hit, nf, 42)
    land(seat(pos, 0.96), hit, 5, 20, 0.19)
    UF.home_set()
    break_ceiling(pos, 2.6, hit, home=True)
    cam = (0.12, -1.92, 1.21)
    say("家の顧問", "今日から\nここの顧問だ", (0, 1.37, 2.28), 65, nf+1, cam, 0.68, nf)
    dolly(nf, (-0.12, -2.34, 1.59), cam, (0, 2, 1.56), 24, to=(0, 2, 1.4))
    fill((0.4, -0.66, 2.25), (0, 2, 1.2), power=105, size=3)
    impact(pos, hit, 2.6, 0.85)


def a05_diet(nf):
    r = random.Random(105)
    speaker = guy(50, giin(r), [("hold", "neutral"), ("up", "happy"), ("wave", "happy")],
                  lambda f: 0 if f < 56 else 1+(f//13)%2, nf)
    drive(speaker, lambda f: (0, 6.22, 0), nf, 180, every=nf)
    for i in range(6):
        x = (i-2.5)*1.22
        person((x, 8.02, 1.2), 180, seed=51+i, pose="sit", look=giin(r, "surprised"), arms="cheek")
    spots = UF.chamber()
    for i, (x, y, z, row) in enumerate(spots[:30]):
        if abs(x) > 1.7:
            person((x, y, z+0.37), UF.face_to((x, y), (0, 6)), seed=60+i%4, pose="sit",
                   look=L(UF.ELDER, face="neutral"), arms="hold")
    sign = link("議員の札")
    label("新設", ["新しい団体", "1000個"], ZERO, 1.92, 0.81, sign, fg=(160, 19, 17))
    for f, z, scale in ((1, 0.5, 0.0001), (54, 0.5, 0.0001), (61, 0.99, 1.08), (66, 0.9, 1)):
        key(sign, f, (0, 5.12, z), scale=scale)
    cam = (0.26, 1.45, 1.84)
    say("答弁", "天下り先を\n増やします", (0, 5.7, 2.34), 40, nf+1, cam, 0.85, nf)
    dolly(40, (-1, -3, 4.9), (0, -0.65, 3.45), (0, 5.8, 1.55), 25)
    dolly(nf, cam, (-0.22, 1.05, 1.6), (0, 5.8, 1.54), 26, first=41)
    fill((0, 3, 4), (0, 6, 1.5), power=305, size=4)
    for i, x in enumerate((-1.48, 1.48, -2.68, 2.68)):
        land(seat((x, 6.15, 0), yaw=-x*0.15), 123+i*14, 8, 43)


def a06_anger(nf):
    r = random.Random(106)
    signs = [("降らせるな！",), ("税金で椅子を", "買うな"), ("顧問は", "いらない")]
    for i, lines in enumerate(signs):
        x = (i-1)*1.82
        p = person((x, 0.62 if x else 0, 0.02), 180+6*x, seed=70+i, look=worker(r, "shout", True, True), arms="up")
        jump_keys(p, 1, nf, 19+i, 0.24, 5*i)
        for side in (-1, 1):
            W.box((0.42*side, -0.07, 2.04), (0.045, 0.054, 0.59), W.mat("棒", (0.45, 0.21, 0.08))).parent = p
        sg = label("抗議"+str(i), lines, (0, -0.12, 2.63), 1.76, 0.85, p, (255, 251, 237), (163, 8, 18), (193, 22, 18))
        sg.rotation_euler.z += math.pi          # 人が180度向いているので、看板を裏返さない
    for i in range(18):
        x = (i%9-4)*1.02
        p = person((x, 2.5+1.5*(i//9), 0.02), 180+r.uniform(-24, 24), seed=80+i,
                   look=worker(r, "angry", band=i%2==0), arms="wave", alt="up", nf=nf)
        jump_keys(p, 1, nf, 17+i%5, 0.36, 3*i)
    crossing()
    dolly(nf, (0.1, -7.52, 1.25), (-0.2, -6.55, 1.5), (0, 0, 2.36), 25, to=(0, 0, 2.15))
    fill((0, -3, 4), (0, 0, 2), power=365, size=5)
    for i in range(21):
        land(seat(((i%5-2)*1.95, 6+i//5*2, 0.02), 1.24, r.uniform(-0.4, 0.4)), 62+i*8, 17, 68)


def a07_space(nf):
    rocket = KF.rocket("火星行き", (0.85, 0.035, 0.04), ADVISER, nf, seed=100)
    # 元の立ち乗りの人を、座った顧問と荷台に置き換える。
    for pilot in list(rocket.children):
        if pilot.type == 'EMPTY':
            for body in list(pilot.children):
                bpy.data.objects.remove(body, do_unlink=True)
            bpy.data.objects.remove(pilot, do_unlink=True)
    # 機首を右上に、積み荷は手前側に向ける。
    for f in range(1, nf+2, 2):
        t = (f-1)/FPS
        key(rocket, f, (-22+42*t, 0, 30+67*t-3.4*t*t), (pi/2, 0.53+0.09*t, 0), 5.3)
    flame = bpy.data.materials["rk_flame"].node_tree.nodes["Principled BSDF"]
    flame.inputs["Base Color"].default_value = (0.16, 0.025, 0.003, 1)
    flame.inputs["Emission Strength"].default_value = 2.3
    for y in (-3.45, 0.27):
        W.box((0, y-0.1, 1.5), (2.16, 0.2, 1.7), W.mat("荷台", (0.22, 0.24, 0.33))).parent = rocket
        seat((0, y, 1.94), 1.96, parent=rocket).rotation_euler.x = -pi/2
    UF.space_set(earth_z=-900)
    FJ.sun(26, 165, 1.6, (0.86, 0.91, 1.0))
    mars = (165, 26, 110)
    red = W.mat("火星", (0.72, 0.089, 0.026), emit=(0.57, 0.052, 0.016), emit_strength=0.28)
    F._ball(53, mars, red, sub=4)
    r = random.Random(107)
    spots = []
    for i in range(26):
        d = Vector((r.uniform(-1, 1), -1, r.uniform(-1.2, 1.2))).normalized()
        spots.append((*tuple(Vector(mars)+48*d), r.uniform(6, 10), (1, 1, 1)))
    C.multi_ball(spots, W.mat("赤土", (0.47, 0.052, 0.019)), "岩山", sub=2)
    white = W.mat("白い基地", (0.85, 0.88, 0.94), emit=(0.6, 0.78, 1), emit_strength=0.25)
    for x in (-26, 0, 26):
        z = 159 if not x else 152
        F._ball(17 if not x else 12, (165+x, 26, z), white, sub=3)
        F._cyl(12, 12, 3, (165+x, 26, z+2), W.mat("基地の窓", (0.02, 0.09, 0.24)), verts=32)
    for x in (153, 177):
        W.box((x, 8, 173), (1, 1, 34), white)
    label("火星", ["火星", "天下り機構"], (165, 7, 195), 76, 32, bg=(19, 54, 116), fg=(255, 247, 200))
    # 土星のしまは緯度ごとに色を変える。
    sat = (530, 0, 126)
    planet = F._ball(52, sat, W.mat("土星", (0.85, 0.54, 0.24)), sub=5)
    for i, col in enumerate(((0.66, 0.32, 0.13), (0.99, 0.74, 0.43))):
        planet.data.materials.append(W.mat("しま"+str(i), col))
    for poly in planet.data.polygons:
        poly.material_index = (0, 0, 1, 0, 2, 2, 0, 1)[int(poly.center.z/6)%8]
    fill((390, -140, 230), sat, power=460000, size=95)
    fill((35, -99, 155), mars, power=390000, size=80)
    PF.track_cam(lambda f: lerp((-10, -88, 50), (147, -157, 163), smooth(f/88)),
                 lambda f: lerp((-10, 0, 50), (147, 0, 156), smooth(f/88)), 1, 105, 24)
    dolly(152, (535, -310, 177), (510, -265, 162), sat, 22, first=106)
    dolly(nf, (492, -169, 119), (561, -149, 119), (530, -83, 108), 28, first=153)
    plane = link("輪の傾き", pos=sat)
    plane.rotation_euler = (0.23, -0.17, 0)
    ring = link("回る輪", parent=plane)
    key(ring, 1, rot=ZERO)
    key(ring, nf, rot=(0, 0, 2.8))
    for i in range(32):
        a = 2*pi*i/32
        seat((82*cos(a), 82*sin(a), 0), 12, a+pi/2, ring)


def a08_return(nf):
    r = random.Random(108)
    for i, x in enumerate((-1.93, -0.99, 1.01, 1.98)):
        p = person((x, 0.5, 0), -x*10, seed=110+i, look=worker(r, "surprised"), arms="brow", alt="up", nf=nf)
        p.rotation_euler.x = 0.39
    crossing(night=True)
    C.point_light((0, 2, 4), 440, (1, 0.45, 0.17), 2)
    fill((0, -4, 4), (0, 2, 3), power=470, col=(0.4, 0.54, 1), size=6)
    dolly(nf, (0, -7, 0.44), (0, -5.35, 0.72), (0, 2, 4.42), 23, to=(0, 2, 4.95))
    stars = [(r.uniform(-70, 70), 75, r.uniform(19, 125), r.uniform(0.06, 0.22), (1, 1, 1)) for _ in range(350)]
    C.multi_ball(stars, W.mat("星", (0.1, 0.12, 0.25), emit=(0.7, 0.83, 1), emit_strength=2.1), "星空")
    parts = []
    for i, x in enumerate((-0.32, 0, 0.32)):
        length = (4.3, 7.5, 3.8)[i]
        col = (1, 0.55, 0.04) if i==1 else (1, 0.095, 0.009)
        mat = W.mat("尾"+str(i), (0.13, 0.014, 0.002), emit=col, emit_strength=2.3)
        parts.append(F._cyl(0.38, 0.008, length, (x, 0.32, 0.94+length/2), mat, verts=9))
        for j in range(9):
            parts.append(F._ball(r.uniform(0.02, 0.09), (x+r.uniform(-0.55, 0.55), 0.24, r.uniform(2.2, 7.8)), mat, sub=1))
    tail = F._join(parts, "火の尾")
    for i in range(27):
        near = i in (0, 1, 2)
        x = (-1, 1.2, 0)[i] if near else r.uniform(-11, 11)
        y = 3 if near else r.uniform(10, 27)
        f0 = (41, 105, 151)[i] if near else r.randrange(4, 204)
        root = seat(ZERO, 1.56 if near else 1.17)
        fire = link("消える炎", parent=root)
        link("流れ星", tail, fire)
        height = 6 if near else 13
        for f in range(1, nf+3, 3):
            z = max(0.02, height+(f0-f)*0.22)
            tilt = smooth(z/2.5)
            key(fire, f, scale=max(0.0001, smooth((z-1.2)/3)))
            key(root, f, (x+0.43*(z-height), y, z), (0.05*tilt, 0.41*tilt, 0.13*sin(i+f/17)*tilt))


def a09_tanaka(nf):
    r = random.Random(109)
    hit = 79
    for i in range(6):
        s = (-1)**i
        x, y = s*(1.08+0.28*(i//2)), 1.5+1.03*(i//2)
        p = guy(120+i, worker(r), [("pray", "happy"), ("hold", "happy"), ("cheek", "surprised")],
                lambda f: (f//4)%2 if f<hit else 2, nf)
        drive(p, lambda f: (x, y, 0), nf, 180, rot_fn=lambda f: (0.2*smooth(f/48)*(1-smooth((f-hit)/13)), 0, pi-s*0.9))
    tanaka = guy(130, RETIRED, [("wave", "happy"), ("hold", "surprised"), ("head", "worried")],
                 lambda f: 0 if f<57 else 1 if f<92 else 2, nf, pose="sit")
    chair = BF.chair(0, 1.48, "事務いす")
    chair.rotation_euler.z = pi-0.58
    tanaka.parent = chair
    tanaka.location.z = 0.385
    for f, z in ((1, 0), (45, 0), (57, 0.07), (69, 0.26), (72, 0.26), (76, 0.18), (79, 0), (81, 0.035), (84, 0)):
        key(chair, f, (0, 1.48, z))
    BF.office(seed=7)
    banner = link("お祝い", pos=(0, 4.05, 2.43))
    label("定年", ["おつかれさまでした"], ZERO, 3.3, 0.5, banner, fg=(176, 31, 30))
    key(banner, 70, scale=1)
    key(banner, hit, scale=0.0001)
    cam = (0.23, -1.85, 1.23)
    say("あれ", "あれ？", (0.70, 1.40, 1.79), 92, nf+1, cam, 0.5, nf)
    dolly(nf, (-0.45, -3.26, 1.38), cam, (0, 1.55, 1.07), 24, to=(0, 1.47, 1.02))
    fill((0, -1, 2.3), (0, 1.5, 1.2), power=130, size=4)
    impact((0, 1.48, 0), hit, size=0.39)


def a10_home(nf):
    wife = guy(140, WIFE, [("hold", "happy"), ("wave", "happy"), ("cheek", "surprised")],
               lambda f: 0 if f<29 else 1 if f<93 else 2, nf)
    drive(wife, lambda f: (-0.58, 1.93, 0), nf, 141, every=nf)
    t = guy(141, RETIRED, [("hold", "worried"), ("head", "worried"), ("hold", "happy")],
            lambda f: 0 if f<93 else 1 if f<151 else 2, nf, pose="sit")
    drive(t, lambda f: (0.49, 2.55, 0.325), nf, 207, every=nf)
    UF.home_set()
    cam = (0.02, -1.38, 1.41)
    say("妻", "あなたも どこか\n降りてきなさいよ", (-0.27, 1.69, 2.09), 31, 92, cam, 0.64, nf, (255, 239, 230))
    say("雨", "…空から降るのは\n雨だけでいい", (0.31, 2.04, 2.02), 96, nf-2, cam, 0.71, nf)
    dolly(nf, (-0.18, -1.66, 1.55), cam, (0, 2, 1.47), 28, to=(0.09, 2, 1.37))
    fill((0, -0.5, 2.2), (0, 2, 1.4), power=80, size=3, col=(1, 0.86, 0.7))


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
