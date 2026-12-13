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
