"""もしも1日だけ、会社の役職の偉い順が反対になったら？
python3 film.py 場面名 出力フォルダ [step] [最初 最後]
コマは1から。チラ見せは合成時にお茶の場面を使う。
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
        if obj.type in ("EMPTY", "CAMERA"):
            FJ.set_interp(obj, "LINEAR")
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


def main():
    name, out = sys.argv[1:3]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    W.reset()
    shot = TL.shot(name)
    nf = shot["frames"]
    synthetic = shot.get("kind") == "teaser"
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


# 顔はシリーズ共通。服と胸元で、引きの絵でも役を区別する。
BLACK = (0.013, 0.016, 0.024)
NAVY = (0.025, 0.064, 0.177)
PRESIDENT = L(KF.BOSS, top=BLACK, bottom=BLACK, hair=(0.51, 0.52, 0.56), brows=(0.08, 0.06, 0.05))
MANAGER = L(PF.KACHO, top=NAVY, bottom=NAVY, hair=(0.13, 0.12, 0.1))
GOLD = (1, 0.49, 0.012)
RED = (0.54, 0.009, 0.028)
BLUE = (0.008, 0.15, 0.39)


def hira(i):
    if not i:
        return TANAKA
    return L(worker(random.Random(101+i)), top=BF.SHIRTS[i%3])


@lru_cache(None)
def gold():
    m = W.mat("金", GOLD, 0.24, emit=GOLD, emit_strength=0.28)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.67
    return m


@lru_cache(None)
def tie(boss):
    parts = [W.box((0, 0.119, 0), (0.063, 0.016, 0.37), W.mat("絹"+str(boss), RED if boss else BLUE), bevel=0.005),
             W.box((0, 0.13, 0.159), (0.085, 0.02, 0.075), W.mat("結び"+str(boss), RED if boss else BLUE))]
    if boss:
        parts += [W.box((0, 0.112, 0.045), (0.143, 0.009, 0.31), W.mat("襟", (1, 1, 1)), bevel=0),
                  F._cyl(0.054, 0.05, 0.026, (-0.136, 0.122, 0.105), gold(), rot=(pi/2, 0, 0), verts=14),
                  F._ball(0.025, (-0.136, 0.135, 0.105), gold(), sub=1)]
    return F._join(parts, "金バッジと赤いネクタイ" if boss else "青いネクタイ")


def dress(p, boss=False, sit=True):
    link("胸元", tie(boss), p, (0, 0, 0.55 if sit else 1.07))
    return p


@lru_cache(None)
def chair(kind):
    """一脚分をまとめて共有。座面の高さを変え、腰も合わせて動かす。"""
    metal = W.mat("脚の銀", (0.27, 0.34, 0.41), 0.24)
    if kind == "丸":
        parts = [F._cyl(0.26, 0.26, 0.08, (0, 0, 0.34), W.mat("丸いす", (0.91, 0.23, 0.022)), verts=28)]
        for x in (-0.14, 0.14):
            for y in (-0.12, 0.12):
                parts.append(F._cyl(0.023, 0.021, 0.31, (x, y, 0.155), metal))
    elif kind == "事務":
        fabric = W.mat("事務いす", BLUE)
        parts = [W.box((0, 0, 0.44), (0.58, 0.55, 0.1), fabric),
                 W.box((0, 0.232, 0.79), (0.54, 0.1, 0.68), fabric),
                 F._cyl(0.045, 0.05, 0.4, (0, 0, 0.22), metal)]
        for a in (0, pi/2):
            parts.append(W.box((0, 0, 0.045), (0.62, 0.08, 0.073), metal, rot=(0, 0, a)))
    else:
        velvet = W.mat("赤いビロード", RED, 0.47)
        parts = [W.box((0, 0, 0.436), (0.93, 0.76, 0.15), gold()),
                 W.box((0, -0.018, 0.54), (0.86, 0.72, 0.128), velvet, bevel=0.047),
                 W.box((0, 0.31, 1.135), (0.95, 0.17, 1.4), gold(), bevel=0.064),
                 W.box((0, 0.227, 1.15), (0.767, 0.12, 1.21), velvet, bevel=0.05)]
        for s in (-1, 1):
            x = s*0.415
            parts += [W.box((x, 0, 0.717), (0.119, 0.68, 0.36), gold()),
                      W.box((x, -0.04, 0.91), (0.145, 0.75, 0.084), velvet),
                      F._ball(0.074, (x, -0.39, 0.88), gold()),
                      F._ball(0.068, (x, 0.3, 1.85), gold())]
            for y in (-0.28, 0.28):
                parts.append(F._cyl(0.056, 0.085, 0.4, (x*0.88, y, 0.2), gold()))
            for j in range(5):
                parts.append(F._ball(0.026, (s*0.334, 0.16, 1.06+j*0.15), gold(), sub=1))
        for i in (-1, 0, 1):
            parts.append(W.box((0.19*i, 0.3, 1.83-abs(i)*0.05), (0.26, 0.13, 0.26), gold(), rot=(0, pi/4, 0)))
        parts.append(F._ball(0.086, (0, 0.208, 1.847), velvet, sub=1))
    return F._join(parts, kind+"の椅子")


HEIGHT = {"丸": 0.266, "事務": 0.375, "金": 0.489}


def seated(p, pos, kind="金", yaw=0, change=None, parent=None):
    root = link("座席", parent=parent, pos=pos)
    root.rotation_euler.z = yaw
    p.parent = root
    p.location = (0, 0, HEIGHT[kind])
    p.rotation_euler.z = pi
    old = link("元の椅子", parent=root)
    link(kind, chair(kind), old)
    if change:
        hit, after = change
        new = link("変身", parent=root)
        link(after, chair(after), new)
        key(old, hit-1, scale=1)
        key(old, hit+4, scale=0.0001)
        key(new, hit+1, scale=0.0001)
        key(new, hit+6, scale=1.1)
        key(new, hit+11, scale=1)
        for dt, z in [(-1, HEIGHT[kind]), (4, 0.67), (10, HEIGHT[after]), (13, HEIGHT[after]+0.036), (16, HEIGHT[after])]:
            key(p, hit+dt, (0, 0, z))
    return root


def office(height=3):
    _, _, lamps = BF.office(seed=7, people_desks=False)
    if height != 3:
        for obj in bpy.data.objects:
            if obj.active_material and obj.active_material.name == "ceiling_bright":
                obj.location.z += height-3
        for lamp in lamps:
            lamp.location.z = height
        W.box((0, 9, (height+3)/2), (24, 0.2, height-3), bpy.data.materials["office_wall"])
    for j, x in enumerate((-3.6, -2.1, 2.1, 3.6)):
        BF.desk(x, 4.6, "奥の机", random.Random(j))
        BF.chair(x, 4, "空席")
    fill((0, -1.8, 2.77), (0, 1, 1.15), power=165, size=4)


def chart(pos, hit, reverse=False):
    """壁の図だけ半回転。札は同じ角度だけ逆に回し、字を常に上向きに。"""
    x, y, z = pos
    W.box((x, y+0.15, z/2+0.32), (2.47, 0.14, z+0.64), W.mat("掲示板", (0.042, 0.105, 0.164)))
    wheel = link("組織図", pos=pos)
    for i, (word, color) in enumerate(zip(("社長", "部長", "課長", "ヒラ"), (RED, NAVY, BLUE, (0.002, 0.43, 0.29)))):
        row = link(word, parent=wheel, pos=(0, 0, 0.405-i*0.27))
        W.box(ZERO, (0.77+i*0.47, 0.078, 0.254), W.mat("役職"+word, color), bevel=0.016).parent = row
        upright = link("札の向き", parent=row, pos=(0, -0.044, 0))
        label(word, [word], ZERO, 0.57, 0.238, upright, bg=(255, 250, 225), border=None)
        for dt, angle in [(-1, 0), (5, 0.43*pi), (10, pi+0.095), (15, pi)]:
            a = pi-angle if reverse else angle
            if i==0:
                key(wheel, hit+dt, rot=(0, a, 0))
            key(upright, hit+dt, rot=(0, -a, 0))


def g00_open(nf):
    hit = fr(TL.T_RULE)
    for i, x in enumerate((0, -1.06, 1.06)):
        on = hit+(0, 0, 5)[i]
        poses = [("hold", "happy" if not i else "neutral"), ("up", "surprised"),
                 ("cheek", "worried") if not i else ("up", "happy")]
        p = guy(i, PRESIDENT if not i else hira(i-1), poses, lambda f: 0 if f<on else 1 if f<on+14 else 2, nf, pose="sit")
        dress(p, boss=not i)
        seated(p, (x, 1.25, 0), "金" if not i else "事務", -0.13*x, (on, "丸" if not i else "金"))
        if i:
            BF.jump_keys(p, on+18, nf, period=22, h=0.11)
    office(3.75)
    chart((0, 2.69, 2.63), hit)
    dolly(nf, (-0.27, -4.24, 1.86), (0.1, -3.71, 1.58), (0, 1.35, 1.55), 29, to=(0, 1.35, 1.47))
    for s in (-1, 1):
        GF.fast_burst((s*1.06, 1.31, 1.22), hit+(5 if s>0 else 0), nf, seed=5+s, n=77, s=0.74)


def g01_pyramid(nf):
    # 各段の床がすぐ下の人の手に乗る。社長の震えは上へ行くほど小さくなる。
    boss = guy(10, PRESIDENT, [("up", "worried"), ("up", "surprised")],
               lambda f: int(f%42<10), nf)
    dress(boss, True, False)
    drive(boss, lambda f: (0.038*sin(f*1.5), 1, 0), nf, 180, every=1,
          rot_fn=lambda f: (0, 0.018*sin(f*1.6), pi))
    for row, count in enumerate((3, 6, 9)):
        platform = link("段")
        for j in range(count):
            top = row==2
            x = (j-(count-1)/2)*1.055
            look = hira(j%4) if top else L(MANAGER, glasses=not row)
            p = person(ZERO, 180, seed=j%4, pose="sit" if top else "stand", look=L(look, face="happy" if top else "worried"),
                       arms="wave" if top and j%2 else "up")
            dress(p, sit=top)
            if top:
                seated(p, (x, 0, 0), parent=platform)
                BF.jump_keys(p, 4, nf, period=27, h=0.095, phase=j*3)
            else:
                p.parent = platform
                p.location.x = x
        W.box((0, 0, -0.055), (count*1.055, 1.09, 0.11), gold() if top else W.mat("段の板", BLUE)).parent = platform
        for f in range(1, nf+2, 2):
            key(platform, f, (0.027*sin(1.37*f)/(1+row), 1, 1.97*(row+1)+0.014*sin(1.7*f)))
    office(9.7)
    for z in (3.1, 6.37):
        W.box((0, 8.78, z), (24, 0.14, 0.23), W.mat("吹き抜けのはり", NAVY))
        for i in range(-5, 6):
            W.box((2*i, 8.84, z+1.48), (1.86, 0.08, 2.32), bpy.data.materials["city_light"])
    fill((0, -3, 7.9), (0, 1, 5.44), power=980, size=7)
    # まず全景を見せ、最後に一人で重さを受ける手元と顔へ。
    dolly(116, (0.46, -12.35, 4.93), (-0.41, -11.65, 3.73), (0, 1, 3.96), 24)
    dolly(nf, (0, -3.7, 1.62), (0.21, -1.43, 1.18), (0, 1, 1.39), 32, first=117)


@lru_cache(None)
def cup():
    """白磁の湯のみ。藍の二本線、緑のお茶、白いふち。"""
    white = W.mat("白磁", (0.97, 0.97, 0.94), 0.22)
    cobalt = W.mat("藍", (0.008, 0.064, 0.47), 0.24)
    green = W.mat("緑茶", (0.31, 0.61, 0.028), 0.16)
    return F._join([F._cyl(0.058, 0.059, 0.016, (0, 0, 0.008), cobalt, verts=20),
                    F._cyl(0.069, 0.087, 0.14, (0, 0, 0.084), white, verts=20),
                    F._cyl(0.083, 0.085, 0.013, (0, 0, 0.114), cobalt, verts=20),
                    F._cyl(0.086, 0.088, 0.007, (0, 0, 0.135), cobalt, verts=20),
                    F._cyl(0.077, 0.077, 0.003, (0, 0, 0.155), green, verts=20)], "湯のみ")


@lru_cache(None)
def tray():
    return F._join([W.box((0, 0, -0.026), (0.995, 0.995, 0.052), W.mat("朱塗り", RED)),
                    W.box((0, 0, -0.009), (1, 1, 0.012), gold(), bevel=0.005)], "おぼん")


def carrier(look, seed, nf):
    """歩く脚と差し出した両手。おぼんの手前の縁を両手で支える。"""
    p = link("お茶を運ぶ人")
    import bmesh
    for i, stride in enumerate(("walk1", "walk2")):
        step = link("足", parent=p)
        mesh = FJ.person_mesh(seed, stride, "down", look).copy()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x)>0.201 and v.co.z<1.31], context='VERTS')
        bm.to_mesh(mesh)
        bm.free()
        link("運ぶ", mesh, step)
        for f in range(1, nf+2, 7):
            if f>1:
                key(step, f-1, scale=0.0001 if (f//7)%2==i else 1)
            key(step, f, scale=1 if (f//7)%2==i else 0.0001)
    for s, hand in [(-1, (-0.43, 0.38, 0.98)), (1, (-0.12, 0.65, 0.98))]:
        shoulder = Vector((0.27*s, 0, 1.22))
        v = Vector(hand)-shoulder
        W.box(shoulder+v/2, (0.13, 0.13, v.length), W.mat("袖", BLACK),
              rot=v.to_track_quat('Z', 'Y').to_euler(), bevel=0).parent = p
        W.box(hand, (0.14, 0.15, 0.14), W.mat("手"+str(seed), PF.VP.SKIN[seed%3])).parent = p
    dress(p, boss=True, sit=False)
    return p


def g02_tea(nf):
    boss = carrier(L(PRESIDENT, face="worried"), 0, nf)
    for i, side in enumerate((-1, 1)):
        on = (89, 138)[i]
        p = guy(20+i, hira(i), [("hold", "happy"), (("wave", "hold"), "shout"), ("up", "angry")],
                lambda f: 0 if f<on else 1 if f<on+33 else 2, nf, pose="sit")
        seated(dress(p), (side*1.88, 2.75, 0), yaw=-side*0.37)
    crockery, lacquer = cup(), tray()
    office(4.45)
    tower = link("お茶300杯", parent=boss, pos=(-0.55, 0.83, 1.083))
    for f in range(1, nf+4, 2):
        u = (f-1)/(nf-1)
        key(boss, f, (-1.02+0.76*u+0.076*sin(f/6), 1.44-1.71*u, 0.039*abs(sin(pi*(f-1)/7))),
            (0.026*cos(f/9), 0.05*sin(f/6), -2.63+0.043*sin(f/12)))
        key(tower, f, rot=(0.108*sin(f/8), 0.054*cos(f/11), -0.51))
    # カメラはゆっくり後退。91〜135コマは塔の先と社長の顔を一緒に残す。
    dolly(174, (-0.23, -3.94, 2.48), (0.07, -4.93, 2.22), (-0.41, 0.86, 1.83), 29, to=(0.02, 0.09, 1.91))
    dolly(nf, (0.07, -4.93, 2.22), (0.46, -3.64, 1.8), (0.02, 0.09, 1.91), 29, first=175, to=(-0.07, -0.25, 1.46))
    for level in range(12):
        shelf = link("段", parent=tower, pos=(0, 0, level*0.21))
        link("おぼん", lacquer, shelf)
        for j in range(25):
            link("お茶", crockery, shelf, ((j%5-2)*0.194, (j//5-2)*0.194, 0))


def writing(p, nf):
    # 手の下にメモ帳。鉛筆の先が左から右に動き、次の行へ移る。
    paper = W.mat("メモ", (1, 0.9, 0.51))
    W.box((0, 0.416, 0.343), (0.53, 0.41, 0.028), paper, bevel=0.007).parent = p
    pencil = link("走り書き", parent=p)
    W.box((0, 0, 0.17), (0.031, 0.031, 0.29), W.mat("鉛筆", (1, 0.39, 0.01))).parent = pencil
    F._cyl(0.002, 0.022, 0.055, (0, 0, 0.027), W.mat("芯", BLACK)).parent = pencil
    for f in range(1, nf+3, 2):
        key(pencil, f, (0.105+0.07*sin(f/4), 0.47+0.017*sin(f*1.6), 0.359), (0.61, -0.22*sin(f/4), 0))
        key(p, f, rot=(-0.092+0.032*cos(f/3), 0, pi))


def g03_meeting(nf):
    boss = dress(guy(31, PRESIDENT, [("hold", "worried"), ("hold", "surprised")],
                     lambda f: int(90<f<133), nf, pose="sit"), True)
    seated(boss, (0.77, 0.27, 0), "丸", -0.68)
    writing(boss, nf)
    for j in range(3):
        x = (j-1)*1.065
        on = 68+j*5
        p = guy(32+j, hira(j), [("hold", "neutral"), (("up", "hold"), "happy"), ("up", "happy")],
                lambda f: 0 if f<on else 1 if f<91 else 2, nf, pose="sit")
        seated(dress(p), (x, 2.68, 0), yaw=-x*0.11)
        BF.jump_keys(p, 91, 157, period=22, h=0.12, phase=3*j)
    office(4.8)
    wood = W.mat("会議机", (0.42, 0.149, 0.049))
    W.box((0, 1.54, 0.762), (3.37, 1.305, 0.122), wood)
    W.box((0, 1.54, 0.36), (2.94, 0.87, 0.72), wood)
    for x in (-1, 0, 1):
        W.box((x, 1.86, 0.828), (0.51, 0.37, 0.01), W.mat("議案", (0.99, 0.96, 0.89)), bevel=0)
    label("議題", ["ボーナス 10倍"], (0, 3.73, 2.48), 3.11, 0.574, bg=(25, 47, 86), fg=(255, 241, 196))
    dolly(156, (-0.67, -3.55, 3.02), (-0.33, -3.06, 2.43), (0, 1.8, 1.21), 30)
    dolly(nf, (-0.84, -2.17, 1.93), (-0.5, -1.68, 1.61), (0.57, 0.2, 1.03), 31, first=157)
    r = random.Random(33)
    for j in range(135):
        flake = GF.fflake("金の紙", 1, 0.111, 0.061)
        x, y, z = r.uniform(-2, 2), r.uniform(0.88, 3), r.uniform(2.77, 4.39)
        pop(flake, 91+j%6, 157)
        for f in range(91, 161, 3):
            t = (f-91)/FPS
            key(flake, f, (x+0.24*sin(5*t+j), y, z-1.63*t), (4*t+j, 5*t, 3*t))


@lru_cache(None)
def documents():
    paper = W.mat("コピー用紙", (0.95, 0.97, 1))
    edge = W.mat("紙の影", (0.46, 0.58, 0.71))
    ink = W.mat("印刷", NAVY)
    parts = [W.box((0, 0, 0.05), (0.51, 0.368, 0.10), paper, bevel=0.005)]
    for j in range(4):
        parts.append(W.box((0, 0, j*0.024+0.008), (0.515, 0.37, 0.005), edge, bevel=0))
        parts.append(W.box((-0.027, 0.112-j*0.054, 0.101), (0.337-j*0.029, 0.015, 0.002), ink, bevel=0))
    return F._join(parts, "書類の束")


def copier(nf):
    casing = W.mat("複合機", (0.78, 0.826, 0.86))
    dark = W.mat("ふた", (0.023, 0.042, 0.059))
    machine = link("コピー機", pos=(-0.98, 0.93, 0))
    for z, w, h, mat in [(0.39, 0.92, 0.76, casing), (0.89, 0.87, 0.24, dark),
                         (1.09, 0.94, 0.154, casing), (1.206, 0.94, 0.074, dark), (1.29, 0.82, 0.096, casing)]:
        W.box((0, 0, z), (w, 0.81, h), mat).parent = machine
    for j in range(3):
        W.box((0, -0.412, 0.16+0.24*j), (0.86, 0.02, 0.221), casing).parent = machine
        W.box((0, -0.43, 0.2+0.24*j), (0.29, 0.018, 0.06), dark).parent = machine
    screen = W.mat("操作画面", (0.01, 0.09, 0.19), emit=(0.026, 0.32, 0.85), emit_strength=1.7)
    W.box((0.19, -0.425, 1.1), (0.29, 0.031, 0.12), screen).parent = machine
    label("枚数", ["1万枚"], (-0.2, -0.43, 1.1), 0.39, 0.139, machine)
    scan = link("読み取り", parent=machine)
    W.box((0, -0.414, 1.199), (0.09, 0.021, 0.043), screen).parent = scan
    for f in range(1, nf+12, 10):
        key(scan, f, (0.39*(-1)**(f//10), 0, 0))
    # 一枚ずつ排紙口を飛び出す。
    page = F._join([W.box(ZERO, (0.49, 0.34, 0.006), W.mat("紙", (1, 1, 1)), bevel=0),
                    W.box((0, 0.08, 0.004), (0.33, 0.022, 0.003), dark, bevel=0)], "一枚")
    for f in range(1, nf, 10):
        pivot = link("排紙", parent=machine)
        link("印刷ずみ", page, pivot)
        for dt, y, z, a in [(0, -0.23, 0.873, 0), (7, -0.65, 0.898, 0.03), (13, -0.89, 0.694, 0.58),
                            (20, -1.18, 0.235, 0.03)]:
            key(pivot, f+dt, (0, y, z), (a, 0, 0.07*sin(f)))
        key(pivot, f+20, scale=1)
        key(pivot, f+21, scale=0.0001)


def g04_copy(nf):
    boss = guy(40, PRESIDENT, [("hold", "worried"), ("head", "surprised"), ("cheek", "worried")],
               lambda f: 0 if f<65 else 1 if f<113 else 2, nf)
    dress(boss, True, False)
    drive(boss, lambda f: (0, 1, 0.055*abs(sin(f/6))), nf, 180,
          rot_fn=lambda f: (0, 0.051*sin(f/5), pi+0.68*sin(f/23)))
    manager = guy(41, MANAGER, [("down", "neutral"), (("hold", "wave"), "happy"), ("hold", "happy")],
                  lambda f: 0 if f<55 else 1 if f<115 else 2, nf)
    dress(manager, sit=False)
    drive(manager, lambda f: (0.94, 1.16, 0), nf, 221, wob=0.042)
    stack = documents()
    office()
    copier(nf)
    dolly(123, (-0.75, -3.88, 2.38), (0.61, -3.1, 1.92), (0, 1, 1.43), 26)
    dolly(nf, (-0.08, -3.12, 1.94), (0.08, -1.37, 1.71), (0, 1, 1.35), 32, first=124, to=(0, 1, 1.5))
    r = random.Random(47)
    for i, (x, y, n) in enumerate([(-1.4, 1.94, 30), (-0.815, 1.87, 26), (-0.21, 1.94, 30),
                                    (0.41, 1.84, 24), (1.07, 1.91, 28), (1.66, 1.86, 30),
                                    (-1.63, 0.47, 19), (-0.94, -0.26, 2), (-0.35, 0.26, 17),
                                    (0.275, 0.23, 13), (0.89, 0.27, 10), (1.5, 0.61, 16)]):
        for k in range(n):
            root = link("積み上げる", pos=(x+0.031*sin(k), y, k*0.1))
            link("束", stack, root).rotation_euler.z = r.uniform(-0.23, 0.23)
            if 8<=i<=10 and k>=5:
                on = 15+(k-5)*15+(i-8)*5
                for dt, z, size in [(-1, 0.27, 0.001), (0, 0.23, 1), (5, 0, 1)]:
                    key(root, on+dt, (x, y, k*0.1+z), scale=size)


def lighting(prop, attr, initial, final, off):
    for f, value in ((off-8, initial), (off+3, final)):
        setattr(prop, attr, value)
        prop.keyframe_insert(attr, frame=f)


def night_office(off):
    """照明と窓の色を切り替える。窓の外はところどころに灯りが残る。"""
    _, _, lamps = BF.office(seed=7, people_desks=False, city=False)
    for lamp in lamps:
        lamp.location.z += 0.26
    FJ.room((0.09, 0.14, 0.32), 0.31)
    for sun in bpy.data.lights:
        if sun.type=="SUN":
            lighting(sun, "energy", 1.45, 0, off)
    for name, power in [("ceiling_bright", 0.46), ("ceiling_light", 2.3)]:
        strength = bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        lighting(strength, "default_value", power, 0, off)
    fill((0, 0, 2.92), (0, 3, 1.1), power=62, size=5, col=(0.32, 0.51, 1))
    sunset = fill((-2, -2, 2.6), (0, 1.2, 1), power=272, size=4, col=(1, 0.65, 0.39))
    lighting(sunset.data, "energy", 272, 0, off)
    W.box((0, 9.91, 1.8), (25, 0.14, 3), W.mat("夜景", (0.008, 0.024, 0.09)))
    C.multi_box([(i*0.36, 9.81, 0.95+0.31*j, 0.17, 0.045, 0.14, 0)
                 for i in range(-30, 31) for j in range(6) if (i*3+j*j)%7<2],
                W.mat("窓明かり", (0.16, 0.07, 0.01), emit=(1, 0.51, 0.13), emit_strength=1.57), "夜のビル")


def g05_overtime(nf):
    boss = dress(guy(50, PRESIDENT, [("hold", "neutral"), ("hold", "worried")],
                     lambda f: int(f>84), nf, pose="sit"), True)
    seated(boss, (0, 3.21, 0), "丸")
    writing(boss, nf)
    for i in range(6):
        s = 1 if i%2 else -1
        j = i//2
        x = s*(0.49+0.22*j)
        p = actor(51+i, L(hira(i), face="happy"), [(1, x, 0.3+j*0.86), (19, x, 0.3+j*0.86, 180),
                  (53+j*14, s*1.61, -2.02), (79+j*14, s*4.1, -3.72)], nf, arms="up", period=5, bob=0.068)
        dress(p, sit=False)
    night_office(92)
    for i, x in enumerate((-3.08, -1.56, 1.56, 3.08)):
        for y in (3.18, 5.22):
            BF.desk(x, y, "空いた机", random.Random(i))
            BF.chair(x, y-0.65, "空席")
    strength = bpy.data.materials["screen_glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    lighting(strength, "default_value", 0.8, 0, 92)
    W.box((0, 2.48, 0.547), (1.46, 0.81, 0.071), W.mat("小机", (0.44, 0.24, 0.146)))
    for x in (-0.61, 0.61):
        W.box((x, 2.51, 0.269), (0.087, 0.69, 0.53), W.mat("机の脚", NAVY))
    # 左手にスタンド、右手に残りの仕事。
    for j in range(4):
        link("残り", documents(), pos=(0.45, 2.46, 0.59+j*0.1)).rotation_euler.z = 0.09*sin(3*j)
    brass = gold()
    F._cyl(0.16, 0.14, 0.053, (-0.56, 2.48, 0.61), brass, verts=24)
    F._cyl(0.023, 0.023, 0.61, (-0.56, 2.48, 0.925), brass)
    F._cyl(0.19, 0.092, 0.17, (-0.51, 2.48, 1.246), W.mat("かさ", (0.013, 0.19, 0.069)), rot=(0, -0.45, 0), verts=24)
    F._ball(0.072, (-0.47, 2.48, 1.16), W.mat("電球", (0.15, 0.068, 0.014), emit=(1, 0.7, 0.25), emit_strength=2.37))
    C.point_light((-0.33, 2.52, 1.11), 28, (1, 0.61, 0.24), 0.16)
    dolly(89, (0, -3.68, 1.62), (-0.13, -4.87, 1.4), (0, 0.5, 1.33), 25)
    dolly(nf, (0, -3.98, 2.36), (0.36, -0.64, 1.69), (0, 3.01, 1.08), 29, first=90)
    for s in (-1, 1):
        GF.fast_burst((s*0.93, 0.74, 1.22), 22, nf, seed=36+s, n=58, s=0.78)


def teapot():
    clay = W.mat("常滑焼き", (0.57, 0.094, 0.027), 0.33)
    return F._join([F._ball(0.194, ZERO, clay, sub=3, sc=(1, 1, 0.82)),
                    F._cyl(0.136, 0.077, 0.051, (0, 0, 0.142), clay, verts=24),
                    F._ball(0.039, (0, 0, 0.179), gold()),
                    F._cyl(0.086, 0.041, 0.291, (0.215, 0, 0.05), clay, rot=(0, 1, 0), verts=16),
                    F._cyl(0.041, 0.06, 0.23, (-0.187, 0, 0), clay, rot=(0, -pi/2, 0), verts=16)], "急須")


def g06_diet(nf):
    r = random.Random(60)
    people = [FJ.person_mesh(i, "sit", "hold" if i%2 else "wave", PF.crowd_look(r, "happy")) for i in range(6)]
    pot, cups, seats = teapot(), cup(), chair("金")
    for j in range(3):
        look = giin(r)
        arms = "hold" if j else "down"
        p = guy(60+j, look, [(arms, "neutral"), (arms, "happy")],
                lambda f: int(f>133), nf)
        if not j:
            # 手前の袖だけを外し、急須の取っ手に追従させる。
            import bmesh
            for body in p.children:
                bm = bmesh.new()
                bm.from_mesh(body.data)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < -0.201 and v.co.z < 1.31], context='VERTS')
                bm.to_mesh(body.data)
                bm.free()
            sleeve = link("注ぐ腕")
            W.box(ZERO, (0.128, 0.128, 1), W.mat("議員の袖", look["top"]), bevel=0).parent = sleeve
        dress(p, True, False)
        x = -0.535 if j==0 else (-1.98 if j==1 else 1.91)
        y = 4.08 if j==0 else 4.61
        if j:
            hand = link("給仕", parent=p, pos=(0, 0.385, 1.064))
            link("配るおぼん", tray(), hand).scale = (0.65, 0.35, 1)
            for k in (-1, 0, 1):
                link("お茶", cups, hand, (k*0.208, 0, 0))
        for f in range(1, nf+4, 3):
            u = smooth((f-78)/19)*(1-smooth((f-134)/18))
            if j:
                dx = (j*2-3)*0.55*cos(f/24)
                key(p, f, (x+dx, y+0.55*abs(dx), 0.025*abs(sin(f/4))), (-0.23*u, 0, pi-x*0.31))
            else:
                key(p, f, (x, y, 0), (0, 0, -2.43))
    # 注ぎ口を回転の中心にして、湯のみの真上で止める。
    spout = link("注ぐ")
    link("急須", pot, spout, (-0.34, 0, -0.13))
    grip = Vector((-0.581, 0, -0.13))
    W.box(grip, (0.14, 0.14, 0.14), W.mat("手", PF.VP.SKIN[0])).parent = spout
    shoulder = Vector((-0.33, 4.256, 1.22))
    for f in range(1, nf+3, 2):
        tilt = smooth((f-76)/18)*(1-smooth((f-132)/16))
        a = tilt*0.77
        origin = Vector((0.17, 3.652, 1.188-0.065*tilt))
        key(spout, f, origin, (0, a, 0))
        v = origin + Matrix.Rotation(a, 3, 'Y') @ grip - shoulder
        key(sleeve, f, shoulder+v/2, v.to_track_quat('Z', 'Y').to_euler(), (1, 1, v.length))
    stream = link("流れ", pos=(0.17, 3.652, 1.123))
    F._cyl(0.013, 0.018, 0.21, (0, 0, -0.105), W.mat("お茶の流れ", (0.39, 0.65, 0.035))).parent = stream
    pop(stream, 94, 134)
    spots = UF.chamber()
    # 議長席側から撮る。カメラと給仕の間の演台は脇へ寄せる。
    for o in list(bpy.data.objects):
        if o.active_material and o.active_material.name in ("wood_dark", "wood_top", "mic", "chair_red"):
            if o.location.y<10:
                o.location.x += 8.4
    W.box((0, -8.8, 5), (34, 0.15, 10), W.mat("奥の壁", (0.25, 0.085, 0.039)))
    for i in range(-8, 9):
        W.box((i*1.92, -8.65, 5), (0.17, 0.22, 10), gold())
    fill((0, 6.21, 3.65), (0, 3, 1.1), power=243, size=4)
    fill((0, 1, 7), (0, -3, 1.6), power=1035, size=7)
    dolly(66, (0, 9.8, 7.34), (0.74, 8.52, 4.76), (0, 2.32, 1.18), 18)
    dolly(nf, (1.39, 6.73, 2.09), (0.98, 5.77, 1.72), (0, 3.55, 1.17), 28, first=67)
    for i, (x, y, z, row) in enumerate(spots):
        root = link("国民の席", pos=(x, y, z))
        root.rotation_euler.z = pi-math.atan2(-x, 8-y)
        size = min(1, 0.78+row*0.18)
        root.scale = (size,)*3
        link("金の椅子", seats, root)
        citizen = link("国民", people[i%6], root, (0, 0, HEIGHT["金"]))
        citizen.rotation_euler.z = pi
        a = math.atan2(-x, 8-y)
        if row>0 or i!=7:
            link("配ったお茶", cups, pos=(x+0.62*sin(a), y+0.62*cos(a), z+0.76))
    link("注ぐ湯のみ", cups, pos=(0.17, 3.652, 0.76))


def clock(hit):
    face = link("掛け時計", pos=(-1.12, 2.48, 2.25))
    ink = W.mat("文字盤の縁", (0.016, 0.027, 0.08))
    for radius, y, m in [(0.63, 0, ink), (0.58, -0.05, W.mat("文字盤", (1, 0.99, 0.86)))]:
        F._cyl(radius, radius, 0.08, (0, y, 0), m, rot=(pi/2, 0, 0), verts=60).parent = face
    for i in range(12):
        a = i*pi/6
        W.box((0.502*sin(a), -0.1, 0.502*cos(a)), (0.038, 0.008, 0.088), ink, rot=(0, a, 0), bevel=0).parent = face
    for j, height in enumerate((0.28, 0.41, 0.49)):
        hand = link("針", parent=face, pos=(0, -0.119-j*0.02, 0))
        W.box((0, 0, height/2), ((0.079, 0.038, 0.02)[j], 0.009, height),
              ink if j<2 else W.mat("秒針", RED), bevel=0).parent = hand
        for n in range(4, -3, -1):
            a = -pi/30*(n if j==2 else min(1, max(0, n))/(12 if j==0 else 1))
            key(hand, hit-n*FPS, rot=(0, a, 0))
            key(hand, hit-(n-1)*FPS-3, rot=(0, a, 0))
    F._ball(0.043, (0, -0.17, 0), gold()).parent = face


def glints(hit):
    # 組織図から放射状に広がる四つ星。色ごとに一つのメッシュ。
    r = random.Random(710)
    stars = []
    for j, color in enumerate(GF.RAINBOW):
        m = W.mat("虹"+str(j), (0.05, 0.017, 0.001), emit=color, emit_strength=2.26)
        points = [(sin(i*pi/4)*w, 0, cos(i*pi/4)*w*1.45) for i, w in enumerate([1, 0.21]*4)]
        me = bpy.data.meshes.new("光")
        me.from_pydata(points, [], [tuple(range(8))])
        me.materials.append(m)
        stars.append(me)
    for i in range(87):
        star = link("きらめく")
        link("星", stars[i%7], star).visible_shadow = False
        on = hit+i%16
        pop(star, on, on+25, r.uniform(0.034, 0.098))
        a, distance = r.uniform(0, 2*pi), r.uniform(0.85, 2.36)
        for dt in range(0, 28, 3):
            d = distance*(1-(1-dt/27)**2)
            key(star, on+dt, (0.58+d*cos(a), 2.22-d*0.57, 2.31+d*sin(a)-0.00093*dt**2), (0, dt*0.083, 0))


def g07_midnight(nf):
    hit = fr(15*TL.H - TL.e_of(TL.shot("g07_midnight"), 0)[0])
    p = guy(70, PRESIDENT, [("hold", "worried"), ("up", "surprised"), ("hold", "blush")],
            lambda f: 0 if f<hit else 1 if f<hit+21 else 2, nf, pose="sit")
    seated(dress(p, True), (0, 1.26, 0), "丸", change=(hit, "金"))
    for f in range(1, nf+4, 3):
        key(p, f, rot=(0.17*(1-smooth((f-81)/27))-0.09*smooth((f-149)/12), 0, pi+0.15*cos(f/23)))
    night_office(-15)
    # 組織図の回転半径に合わせて天井を上げる。
    for obj in bpy.data.objects:
        if (obj.active_material and obj.active_material.name == "ceiling_bright") or obj.name.startswith("lamp"):
            obj.location.z += 0.65
    W.box((-1.12, 2.64, 1.82), (1.48, 0.16, 3.64), W.mat("時計の壁", NAVY))
    clock(hit)
    chart((0.77, 2.61, 2.34), hit, reverse=True)
    fill((0.18, -1.12, 2.43), (0, 1.45, 1.35), power=102, size=3, col=(1, 0.81, 0.61))
    fill((-1.02, 1.36, 2.83), (0, 2.58, 2.15), power=29, size=2, col=(0.58, 0.71, 1))
    dolly(78, (-1.21, -0.25, 2.28), (-1.09, 0.19, 2.21), (-1.12, 2.35, 2.23), 28)
    dolly(153, (-0.37, -4.1, 1.84), (0.09, -3.6, 1.77), (0.055, 1.61, 1.5), 27, first=79)
    dolly(nf, (0, -1.75, 1.46), (0.09, -1.22, 1.5), (0, 1.23, 1.52), 34, first=154)
    glints(hit)


def home_seat(wife, nf):
    """腰から上をおじぎの支点に。共通の顔と服は残し、腕組みと正座を作る。"""
    import bmesh
    seed, look = (80, L(WIFE, top=(0.79, 0.28, 0.31))) if wife else (81, TANAKA)
    root = link("腕組み" if wife else "正座")
    upper = link("上体", parent=root, pos=(0, 0, 0.19))
    if wife:
        def talking(f):
            return int(any(a <= f < b and (f-a)%7 < 5 for a, b in ((133, 174), (176, 217), (219, 251))))
        body = guy(seed, look, [("down", "angry"), ("down", "shout")], talking, nf, pose="sit")
    else:
        body = guy(seed, look, [("down", "worried"), ("down", "surprised")],
                   lambda f: int(258 <= f < 266), nf, pose="sit")
    body.parent = upper
    body.location.z = -0.29
    for obj in body.children:
        obj.data = obj.data.copy()
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        # 共通の座り姿から両腕と脚だけ外す。元のメッシュには触れない。
        remove = [v for v in bm.verts if abs(v.co.x) > 0.201 and v.co.z < 0.80
                  or any(obj.data.materials[face.material_index].name.startswith(("vbot_", "vshoe"))
                         for face in v.link_faces)]
        bmesh.ops.delete(bm, geom=remove, context='VERTS')
        bm.to_mesh(obj.data)
        bm.free()
    top = W.mat("袖"+str(seed), look["top"])
    skin = W.mat("手"+str(seed), PF.VP.SKIN[seed%3])
    pants = W.mat("ズボン"+str(seed), look["bottom"])
    socks = W.mat("靴下", NAVY)
    if wife:
        hair = W.mat("まとめ髪", look["hair"])
        W.box((0, -0.18, 1.155), (0.235, 0.206, 0.203), hair, bevel=0.044).parent = body
        for s in (-1, 1):
            W.box((s*0.187, -0.017, 0.905), (0.045, 0.265, 0.196), hair, bevel=0.01).parent = body
    else:
        dress(body)
    for s in (-1, 1):
        shoulder = (s*0.27, 0, 0.70)
        if wife:
            elbow = (s*0.29, 0.18, 0.46+0.052*s)
            hand = (-s*0.218, 0.226, 0.54+0.068*s)
            W.box((s*0.105, 0.18, 0.1), (0.195, 0.55, 0.20), pants).parent = root
            W.box((s*0.105, 0.39, -0.175), (0.17, 0.17, 0.47), pants).parent = root
            W.box((s*0.105, 0.435, -0.44), (0.18, 0.26, 0.10), socks).parent = root
        else:
            elbow = (s*0.26, 0.07, 0.45)
            hand = (s*0.12, 0.26, 0.375)
            # 小さな座面の上で、すねを後ろへ折ってかかとの上に腰を下ろす。
            W.box((s*0.095, 0.11, 0.19), (0.175, 0.43, 0.15), pants).parent = root
            W.box((s*0.095, 0.05, 0.067), (0.15, 0.53, 0.134), pants).parent = root
            W.box((s*0.095, -0.205, 0.065), (0.15, 0.17, 0.13), socks).parent = root
        FJ.limb(shoulder, elbow, 0.135, top).parent = body
        FJ.limb(elbow, hand, 0.112, top).parent = body
        W.box(hand, (0.13, 0.13, 0.13), skin, bevel=0.011).parent = body
    return root, upper


def home_crown():
    """山の先に金の玉、正面に赤い石。原点は下のふち。"""
    parts = [F._cyl(0.248, 0.255, 0.087, (0, 0, 0.051), gold(), verts=32),
             F._cyl(0.263, 0.263, 0.032, (0, 0, 0.016), gold(), verts=32),
             F._cyl(0.256, 0.259, 0.028, (0, 0, 0.06), W.mat("王冠の帯", RED), verts=32)]
    for j in range(8):
        a = j*pi/4
        tip = (0.294*sin(a), 0.294*cos(a), 0.26 if j%2==0 else 0.213)
        base = [(0.254*sin(t), 0.254*cos(t), 0.085) for t in (a-pi/8, a+pi/8)]
        parts.append(W.mesh_from("王冠の山", base+[tip, (0, 0, 0.085)],
                                 [(0, 1, 2), (0, 2, 3), (1, 3, 2)], gold()))
        parts.append(F._ball(0.032, tip, gold()))
    parts.append(W.box((0, 0.268, 0.115), (0.092, 0.04, 0.092), W.mat("ルビー", RED),
                       rot=(0, pi/4, 0), bevel=0.012))
    return F._join(parts, "金の王冠")


def home_sofa():
    sofa = link("ソファ", pos=(0.665, 1.12, 0))
    sofa.rotation_euler.z = -0.28
    cloth = W.mat("深緑の布", (0.017, 0.20, 0.19))
    cushion = W.mat("クッション", (0.038, 0.32, 0.29))
    for pos, size, mat, bevel in [
        ((0, 0, 0.23), (1.77, 0.97, 0.26), cloth, 0.06),
        ((0, 0, 0.315), (1.79, 0.99, 0.048), gold(), 0.018),
        ((0, -0.08, 0.46), (1.39, 0.83, 0.2), cushion, 0.065),
        ((0, 0.38, 0.97), (1.73, 0.25, 1.39), gold(), 0.105),
        ((0, 0.30, 0.97), (1.64, 0.26, 1.30), cloth, 0.10)]:
        W.box(pos, size, mat, bevel=bevel).parent = sofa
    stud = F._ball(0.033, ZERO, gold(), sub=1)
    stud.parent = sofa
    stud.location = (0, 0.161, 1.442)
    for s in (-1, 1):
        W.box((s*0.78, -0.02, 0.59), (0.254, 0.995, 0.59), cloth, bevel=0.082).parent = sofa
        W.box((s*0.78, -0.03, 0.829), (0.27, 1.01, 0.132), cushion, bevel=0.057).parent = sofa
        for y in (-0.37, 0.37):
            F._cyl(0.057, 0.082, 0.15, (s*0.74, y, 0.075), gold()).parent = sofa
        for j in range(3):
            link("飾りボタン", stud.data, sofa, (s*0.58, 0.161, 0.99+j*0.226))


def home_room():
    FJ.room((0.62, 0.72, 1), 0.26)
    wall = W.mat("しっくい", (0.79, 0.59, 0.40))
    wood = W.mat("くるみ材", (0.24, 0.089, 0.041))
    W.box((0, 1, -0.08), (12, 14, 0.12), W.mat("床板", (0.48, 0.235, 0.11)))
    for r, z, col in [(2.09, -0.012, RED), (2.01, -0.009, GOLD), (1.97, -0.006, (0.45, 0.093, 0.074))]:
        F._cyl(r, r, 0.012, (0, 0.74, z), W.mat("絨毯"+str(r), col), verts=64, sy=0.72)
    # 左手は廊下へ抜ける引き戸の開口部。右手の窓から夜のビル群。
    for x in (-1.49, -0.05):
        s = -1 if x < -1 else 1
        W.box((x+s*2.5, 2.56, 2.6), (5, 0.16, 5.2), wall, bevel=0)
        W.box((x+s*2.5, 2.45, 0.13), (5, 0.082, 0.29), wood)
        W.box((x, 2.53, 1.23), (0.115, 0.26, 2.46), wood)
    W.box((-0.77, 2.56, 3.8), (1.44, 0.16, 2.8), wall, bevel=0)
    W.box((-0.77, 2.53, 2.46), (1.59, 0.285, 0.145), wood, bevel=0.012)
    W.box((0, 4.81, 2), (12, 0.14, 4.1), W.mat("廊下", (0.24, 0.25, 0.34)))
    W.box((-0.77, 4.66, 1.13), (1.35, 0.12, 2.27), wood)
    W.box((-0.77, 4.58, 1.13), (1.19, 0.07, 2.15), W.mat("玄関ドア", (0.12, 0.052, 0.03)))
    W.box((-1.2, 4.49, 1), (0.055, 0.09, 0.41), gold())
    W.box((1.48, 2.389, 1.87), (2.36, 0.15, 1.86), wood)
    W.box((1.48, 2.292, 1.87), (2.21, 0.065, 1.71), W.mat("夜空", (0.009, 0.028, 0.109)))
    city = W.mat("ビル", (0.008, 0.012, 0.047))
    light = W.mat("窓の灯", (0.54, 0.31, 0.09), emit=(1, 0.52, 0.17), emit_strength=0.63)
    heights = (2.31, 2.06, 2.39, 2.03, 1.74)
    for i, h in enumerate(heights):
        W.box((0.611+i*0.426, 2.23, (h+1)/2), (0.39, 0.05, h-1), city, bevel=0)
    C.multi_box([(0.49+i*0.426+j*0.122, 2.193, h-k*0.16, 0.056, 0.016, 0.077, 0)
                 for i, h in enumerate(heights)
                 for j in range(3) for k in range(1, 5) if (i*3+j+k*k)%5 < 3], light, "街の明かり")
    W.box((1.48, 2.163, 1.87), (0.067, 0.047, 1.8), wood)
    C.point_light((-0.74, 3.35, 2.26), 78, (1, 0.68, 0.4), 0.44)
    fill((-1.45, -1.54, 3.38), (0, 1, 1), power=205, size=3.2, col=(1, 0.84, 0.68))
    fill((1.85, 1.94, 2.74), (0, 0.74, 1.26), power=47, size=1.1, col=(0.53, 0.71, 1))


def g08_home(nf):
    wife, folded = home_seat(True, nf)
    kneel, bow = home_seat(False, nf)
    man = link("ごきげんで帰宅")
    poses = [("walk1", "down", "happy"), ("walk2", "down", "happy"),
             ("stand", ("wave", "down"), "happy"), ("stand", "down", "surprised"),
             ("stand", "cheek", "worried")]
    for i, (pose, arms, face) in enumerate(poses):
        pose_obj = PF._body(81, pose, arms, L(TANAKA, face=face), man)
        for f in [1, *range(9, 73, 8), 73, 117, 142]:
            which = (f-1)//8%2 if f<73 else 2 if f<117 else 3 if f<142 else 4
            key(pose_obj, f, scale=1 if i==which else 0.0001)
        FJ.set_interp(pose_obj, 'CONSTANT')
    dress(man, sit=False)
    wife.location = (0.595, 1.015, 0.56)
    wife.scale = (1.14,)*3
    wife.rotation_euler.z = pi-0.53
    for f in range(1, nf+2, 2):
        emphasis = sum(max(0, 1-abs(f-on-5)/9) for on in (133, 176, 219))
        key(folded, f, rot=(-0.04-0.19*emphasis-0.14*smooth((f-135)/85)+0.017*sin(f/7), 0, 0))

    # 引き戸をくぐって手を上げ、妻に気づいて直立。叱られるたび一回り縮む。
    for f in range(1, 134):
        u = min(1, (f-1)/72)
        step = pi*(f-1)/8 if f<73 else 0
        key(man, f, (-0.77+0.13*u, 3.43-2.75*u, 0.046*abs(sin(step))),
            (0.096*(1-smooth((f-111)/12)), 0.025*sin(step), pi+0.475*smooth((f-85)/32)))
    for f, z, size, pitch in [(133, 0, 1, 0), (140, 0.095, 0.96, 0.09), (149, 0, 0.87, -0.04),
                              (173, 0, 0.81, -0.06), (181, 0.31, 0.74, 0.02), (186, 0.36, 0.71, 0)]:
        key(man, f, (-0.64, 0.68, z), (pitch, 0, pi+0.475), size)
    key(man, 187, scale=0.0001)
    key(kneel, 186, scale=0.0001)
    for f, z, size in [(187, 0.69, 0.71), (195, 0.304, 0.68), (199, 0.34, 0.67),
                       (203, 0.304, 0.66), (218, 0.304, 0.64), (232, 0.304, 0.51), (242, 0.304, 0.50)]:
        key(kneel, f, (-0.64, 0.68, z), (0, 0, pi+0.53), size)
    for f, angle in [(187, 0), (195, -0.23), (204, -0.06), (225, -0.2), (245, -0.045),
                     (257, -0.035), (268, -0.54), (275, -0.48), (290, -0.27), (nf, -0.27)]:
        key(bow, f, rot=(angle, 0, 0))

    # 同じ王冠を頭上から放物線へ引き継ぎ、157、165コマで床に当てる。
    crown = home_crown()
    worn = link("かぶる", parent=man, pos=(0, 0, 1.68))
    link("王冠", crown, worn)
    key(worn, 132, scale=1)
    key(worn, 133, scale=0.0001)
    fall = link("転がる")
    link("落ちた王冠", crown, fall)
    key(fall, 132, scale=0.0001)
    key(fall, 133, scale=1)
    for f in range(133, 166):
        u = min(1, (f-133)/24)
        v = max(0, (f-157)/8)
        key(fall, f, (-0.64+0.574*u+0.061*v, 0.68-0.51*(1-(1-u)**3)-0.042*v,
                      1.68*(1-u)+2.36*u*(1-u)+0.36*v*(1-v)),
            (0, 2*pi*smooth((u-0.21)/0.79)+0.29*sin(pi*v), pi+0.475+1.76*u+0.43*v))
    stool = link("小さな丸いす", pos=(-0.64, 0.68, 0))
    link("丸いす", chair("丸"), stool)
    pop(stool, 180, size=0.8)
    home_sofa()
    home_room()
    # 田中さんを迎えてからゆっくり引き、二人の高さの差を見せる。
    def camera_path(f):
        follow = smooth((f-1)/71)
        reveal = smooth((f-65)/61)
        closer = smooth((f-180)/77)
        return (-0.77+0.13*follow+0.64*reveal-0.052*closer,
                -0.49-1.96*follow-1.72*reveal+0.58*closer, 1.32+0.24*reveal-0.13*closer)

    def dolly_target(f):
        return (camera_path(f)[0], 0.86, 1.31-0.19*smooth((f-140)/17))

    PF.track_cam(camera_path, dolly_target, 1, nf, 36)


if __name__ == "__main__":
    main()
