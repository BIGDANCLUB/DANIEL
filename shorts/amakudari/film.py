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
    return (F._join([F._ball(1, ZERO, white)], "ほこり"),
            F._join([W.box(ZERO, (1, 1, 1), gold, bevel=0)], "粒"),
            F._join([W.box(ZERO, (1, 0.69, 0.22), plaster, bevel=0)], "破片"))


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
            width = size * r.uniform(0.5, 1) * (0.23, 0.059, 0.24)[kind]
            start = hit + (r.randint(-5, -3) if kind == 2 else r.randint(0, 2))
            life = r.randrange(17, 29) if kind == 0 else r.randrange(32, 47)
            key(root, start-1, scale=0.0001)
            for dt in range(0, life+3, 3):
                u, t = min(1, dt/life), dt/FPS
                d = 0.34*size + radius*(1-(1-u)**3)
                z = size*(0.08+0.56*u if kind == 0 else max(0.04, speed*t-5*t*t))
                if kind == 2:
                    z = max(0.06, ceiling-pos[2]-4*t-5*t*t)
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
                lambda f: 0 if f < hit+5 else 1 + (f//6)%2, nf, pose="sit")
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


def main():
    name, out = sys.argv[1:3]
    step, first, last = (list(map(int, sys.argv[3:])) + [None]*3)[:3]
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
        FJ.render(out, nf, step or 1, first, last)
        print("rendered", name, flush=True)


if __name__ == "__main__":
    main()
