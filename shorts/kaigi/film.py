"""もしも会議でしゃべる人が、聞く人に1秒10円払ったら？
python3 film.py 場面名 出力フォルダ [step] [最初 最後]
最初と最後はどちらも含む。チラ見せの元は朝礼の91〜135コマ。
"""
import importlib.util
import math
import os
import random
import sys
from functools import lru_cache
from math import cos, sin, pi, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL  # 先に今回の時間割を登録する

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("gy_film", HERE.parent / "gyaku" / "film.py")
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
GF, KF = G.GF, G.KF
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
from mathutils import Vector

for mod in (G, GF, KF, UF, BF, PF, FJ, SG, PF.VP):
    mod.ASSETS = str(HERE / "assets")

FPS, fr = TL.FPS, C.frame_of
link, key, pop, dolly, label = G.link, G.key, G.pop, G.dolly, G.label
L, fill, smooth = PF.L, PF.fill, PF.smooth
guy, dress, seated = UF.guy, G.dress, G.seated
MANAGER, PRESIDENT, TANAKA, WIFE = G.MANAGER, G.PRESIDENT, BF.TANAKA, BF.WIFE
ZERO, NAVY, RED = G.ZERO, G.NAVY, G.RED
MOUTH = PF.VP.HC_STAND - 0.105
SIT_MOUTH = PF.VP.HC_SIT - 0.105


def main():
    name, out = sys.argv[1:3]
    step, first, last = (list(map(int, sys.argv[3:])) + [None]*3)[:3]
    shot = TL.shot(name)
    nf = shot["frames"]
    teaser = shot.get("kind") == "teaser"
    W.reset()
    if not teaser:
        globals()[name](nf)
        # guy、actor の内部で作られたポーズの切替も親へ移す。
        G.parent_animations()
        assert not any(o.animation_data for o in bpy.data.objects if o.type == 'MESH')
    if os.environ.get("DRY") == "1":
        print("built", name, len(bpy.data.objects), "objects", flush=True)
    elif teaser:
        print(name, "は合成時に作ります")
    else:
        FJ.render(out, nf, step or 1, first, last)
        print("rendered", name, flush=True)


@lru_cache(None)
def coin_mesh(golden=False):
    """半径1の硬貨。ふちを一段高くし、両面に「10」を刻む。"""
    color = (0.98, 0.49, 0.014) if golden else (0.69, 0.158, 0.037)
    edge = (1, 0.73, 0.085) if golden else (1, 0.43, 0.119)
    name = "金貨" if golden else "十円玉"
    mats = []
    for suffix, rgb, power in [("地", color, 0.35), ("ふち", edge, 0.64), ("字", (0.21, 0.044, 0.007), 0.1)]:
        m = W.mat(name+suffix, rgb, 0.29, emit=rgb, emit_strength=power)
        m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.64
        mats.append(m)
    verts, faces, ids = [], [], []

    def face(indices, mat):
        faces.append(indices)
        ids.append(mat)

    n = 24
    rings = [(0.83, -0.11), (0.87, -0.157), (0.96, -0.157), (1, -0.109),
             (1, 0.109), (0.96, 0.157), (0.87, 0.157), (0.83, 0.11)]
    for i, (r, z) in enumerate(rings):
        for j in range(n):
            a = math.tau*j/n
            verts.append((r*cos(a), r*sin(a), z))
            if i:
                k, l = i*n+j, i*n+(j+1)%n
                face((k-n, l-n, l, k), int(i != 4))
    face(tuple(reversed(range(n))), 0)
    face(tuple(range(7*n, 8*n)), 0)
    for side in (-1, 1):
        for x, y, w, h in [(-0.33, 0, 0.16, 0.92), (-0.465, 0.32, 0.11, 0.16),
                           (0.026, 0, 0.145, 0.92), (0.455, 0, 0.145, 0.92),
                           (0.24, 0.38, 0.284, 0.16), (0.24, -0.38, 0.284, 0.16)]:
            k = len(verts)
            verts.extend((side*(x+dx*w/2), y+dy*h/2, 0.113*side)
                         for dx, dy in [(-1,-1), (1,-1), (1,1), (-1,1)])
            face((k, k+1, k+2, k+3), 2)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    for m in mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set("material_index", ids)
    mesh.update()
    return mesh


@lru_cache(None)
def glint():
    m = W.mat("金の光", (0.09, 0.026, 0.001), emit=(1, 0.61, 0.037), emit_strength=2.42)
    mesh = bpy.data.meshes.new("きらめき")
    mesh.from_pydata([(r*sin(i*pi/4), 0, 1.5*r*cos(i*pi/4)) for i, r in enumerate([1, 0.22]*4)],
                     [], [tuple(range(8))])
    mesh.materials.append(m)
    return mesh


def sparkle(pos, on, size, life=15, parent=None, tilt=0):
    star = link("またたき", parent=parent, pos=pos)
    link("光", glint(), star).visible_shadow = False
    for u, k in [(0, 0.0001), (0.38, 1), (1, 0.0001)]:
        key(star, on+round(life*u), rot=(tilt, u*1.28, 0), scale=size*k)


def toss(r, on, start, end, height, duration, size=0.064, golden=False, bend=0,
         finish="land", shine=False):
    """放物線で飛ばす。机では一度はね、投入口では縦を向いたまま中に落ちる。"""
    root = link("チャリン")
    link("硬貨", coin_mesh(golden), root)
    a, b = Vector(start), Vector(end)
    turn = r.choice([-1, 1])*r.uniform(3.8, 8.2)
    angle = r.uniform(-1, 1)
    key(root, on-1, scale=0.00001)
    key(root, on, scale=size*0.35)
    key(root, on+2, scale=size)
    for dt in [*range(0, duration, 3), duration]:
        u = dt/duration
        v = 4*u*(1-u)
        p = a.lerp(b, u)
        if finish == "slot":
            p.y = a.y+(b.y-a.y)*(1-(1-u)**2)
        p.z += v*height
        p.x += v*bend
        settle = smooth((u-0.66)/0.34) if finish != "fall" else 0
        rx = (1.37+u*turn)*(1-settle) + (pi/2 if finish=="slot" else 0)*settle
        key(root, on+dt, p, (rx, angle*(1-settle), angle*cos(u*5)*(1-settle)))
        if shine and dt == 3*(duration//6):
            sparkle(p+Vector((size, 0, size)), on+dt-4, size*0.99)
    stop = on+duration
    if finish == "land":
        key(root, stop+2, b+Vector((0, 0, size*0.74)), (0.46, 0, 0))
        key(root, stop+5, b, ZERO)
    elif finish == "slot":
        key(root, stop+3, b-Vector((0, 0, size*2.4)))
        key(root, stop+4, scale=size)
        key(root, stop+5, scale=0.00001)
    else:
        key(root, stop-3, scale=size)
        key(root, stop, scale=0.00001)


def meeting_room():
    _, _, lamps = BF.office(people_desks=False)
    wall = bpy.data.materials["office_wall"]
    for o in list(bpy.data.objects):
        if o.active_material and o.active_material.name == "ceiling_bright":
            o.location.z += 5.6
    for lamp in lamps:
        lamp.location.z += 5.6
    W.box((0, 9, 5.8), (24, 0.2, 5.6), wall, bevel=0)
    for s in [-1, 1]:
        W.box((s*12, 4, 5.8), (0.2, 24, 5.6), wall, bevel=0)
        W.box((s*1.39, 5.67, 0.69), (0.055, 0.065, 1.38), G.gold())
    steel = W.mat("ボードの枠", (0.056, 0.109, 0.16))
    W.box((0, 5.68, 1.54), (3.23, 0.098, 1.86), steel)
    W.box((0, 5.618, 1.54), (3.14, 0.034, 1.77), W.mat("ホワイトボード", (0.88, 0.96, 1)))
    label("朝の会議", ["月曜の会議"], (0, 5.59, 2.098), 1.72, 0.394,
          bg=(238, 249, 255), fg=(19, 59, 116), border=None)
    for s in (-1, 1):
        for j in range(4):
            h = (0.17, 0.37, 0.29, 0.58)[j]
            W.box((s*(0.73+j*0.171), 5.58, 1+h/2), (0.12, 0.02, h),
                  W.mat("グラフ"+str(j), G.BLUE if j<3 else RED), bevel=0)
    W.box((0, -0.6, 0.708), (1.78, 9.32, 0.104), W.mat("長机", (0.63, 0.35, 0.15)))
    for y in (3.66, -0.6, -4.84):
        W.box((0, y, 0.335), (1.53, 0.15, 0.67), steel)
    fill((-1.2, 1.54, 3.75), (0, 4.5, 1.33), power=290, size=4)
    fill((1, -1.8, 4), (0, 0, 0.8), power=480, size=5)


def seats():
    for j in range(10):
        for s in (-1, 1):
            yield 2*j+(s+1)//2, s, 3.48-0.91*j


def meeting(nf, short):
    hit = fr(TL.T_RULE)
    if short:
        poses = [("down", "worried"), (("wave", "down"), "shout"), ("down", "neutral")]
        sched = lambda f: 0 if f<11 else 1 if f<27 else 2 if f<105 else 0
    else:
        poses = [("hold", "neutral"), ("hold", "surprised"), ("up", "surprised"), ("cheek", "worried")]
        sched = lambda f: int(f>=51 and f%11<7) if f<hit else 2 if f<hit+20 else 3
    boss = dress(guy(10, MANAGER, poses, sched, nf), sit=False)
    boss.location = (0, 4.77, 0)
    boss.rotation_euler.z = pi
    if short:
        sweat(boss, 107, nf)
    else:
        # 手のひらを口の前で合わせる。
        hands = link("口をおさえる", parent=boss, pos=(0, 0.233, MOUTH))
        W.box(ZERO, (0.21, 0.118, 0.117), W.mat("手の色", PF.VP.SKIN[1])).parent = hands
        pop(hands, hit+20)
    for i, s, y in seats():
        look = G.hira(i%5)
        p = guy(i%5, look, [("hold", "neutral"), ("up", "happy")],
                lambda f: int(f >= (31 if short else hit+9+i)), nf, pose="sit")
        chair = seated(p, (s*1.235, y, 0), "事務", -s*1.66)
        if not short:
            BF.jump_keys(p, hit+15+i, nf, period=21, h=0.065)
        else:
            # 椅子を引いて立ち、列の間を抜けて左右の出口へ。
            key(chair, 32, chair.location)
            key(chair, 42, (s*1.76, y, 0))
            key(p, 33, (0, 0, 0.375))
            key(p, 41, (0, -0.35, 0.522))
            key(p, 41, scale=1)
            key(p, 42, scale=0.00001)
            walker = PF.actor(i%5, L(look, face="happy"),
                              [(42, s*1.41, y), (53, s*1.41, y-0.45), (nf, s*10.6, y-0.45)],
                              nf, period=5, bob=0.044)
            key(walker, 41, scale=0.00001)
            key(walker, 42, scale=1)
            key(chair, 43, (s*1.76, y, 0))
            key(chair, 55, (s*1.37, y, 0))
    meeting_room()
    if short:
        dolly(32, (0.09, 1.88, 1.58), (0, 2.38, 1.55), (0, 4.77, 1.3), 34)
        dolly(115, (0, -7.78, 5.5), (0.45, -8.71, 8.12), (0, 0, 1), 22, first=33)
        dolly(nf, (0, 2.24, 1.61), (0, 2.91, 1.53), (0, 4.77, 1.38), 34, first=116)
    else:
        dolly(41, (0, -8.4, 7.85), (0, -7.4, 6.39), (0, -0.15, 1), 23)
        dolly(114, (0.18, 0.38, 2.11), (0.03, 1.66, 1.86), (0, 4.64, 1.27), 30, first=42)
        dolly(nf, (0.09, -2.2, 4.5), (0, -3.26, 4.6), (0, 3, 1.05), 25, first=115)
    r = random.Random(17)
    for i, s, y in seats():
        if short:
            toss(r, 12+i%11, (0, 4.583, MOUTH), (s*0.59, y, 0.77),
                 0.17, 16+i, 0.055, bend=s*0.32)
        else:
            for j in range(2):
                toss(r, hit+2*(i%5)+9*j, (0, 4.583, MOUTH), (s*(0.49+0.21*j), y, 0.772),
                     r.uniform(0.22, 0.58), 17+i, 0.081, bend=s*r.uniform(0.16, 0.62), shine=i%2==j)
    if not short:
        for j in range(36):
            a = j*2.4
            sparkle((cos(a)*r.uniform(0.26, 1), r.uniform(3.26, 4.5), 1.41+0.71*sin(a)),
                    hit+j%21, r.uniform(0.034, 0.091))


def k00_open(nf):
    meeting(nf, False)


def k01_short(nf):
    meeting(nf, True)


@lru_cache(None)
def purse(full):
    """口金を開いたがま口。受け取る側は硬貨で丸くふくらむ。"""
    leather = W.mat("がま口"+str(full), (0.024, 0.34, 0.19) if full else (0.45, 0.035, 0.026))
    inside = W.mat("空の財布", (0.025, 0.004, 0.008))
    brass = G.gold()
    parts = [F._ball(0.204, (0, 0, 0.131), leather, sub=3, sc=(1.13, 0.88 if full else 0.59, 0.79)),
             F._cyl(0.163, 0.195, 0.075, (0, 0, 0.249), brass, sy=0.63, verts=32),
             F._cyl(0.174, 0.174, 0.006, (0, 0, 0.288), inside, sy=0.61, verts=32)]
    for s in (-1, 1):
        parts.append(F._ball(0.036, (0, s*0.113, 0.304), brass))
    if full:
        for j in range(9):
            parts.append(F._cyl(0.064, 0.064, 0.023, (0.107*cos(j*2.4), 0.057*sin(j*2.4), 0.292+0.009*j),
                                brass, rot=(0.74, j*0.3, 0), verts=16))
    return F._join(parts, "がま口")


def empty_wallet(pos, on, size=1):
    root = link("すっからかん", pos=pos)
    link("がま口", purse(False), root)
    label("空っぽ", ["0円"], (0, -0.132, 0.141), 0.228, 0.122, root,
          bg=(255, 243, 214), fg=(155, 13, 19), border=None)
    pop(root, on, size=size)
    for dt, angle in [(0, 0), (8, 0.62), (13, 0.27), (20, 0.46)]:
        key(root, on+dt, rot=(angle, 0, -0.05))
    return root


def sweat(p, on, nf):
    blue = W.mat("冷や汗", (0.025, 0.43, 0.95), emit=(0.13, 0.67, 1), emit_strength=0.65)
    bead = F._join([F._ball(0.039, ZERO, blue), F._cyl(0.039, 0.002, 0.086, (0, 0, 0.045), blue),
                    F._ball(0.012, (0, 0.034, 0.01), W.mat("汗の反射", (1, 1, 1)))], "汗")
    for i in range(2):
        drop = link("たらり", parent=p)
        link("しずく", bead, drop)
        for f in range(on+12*i, nf, 27):
            for dt, z, size in [(-1, 1.56, 0.0001), (5, 1.542, 0.78), (19, 1.34, 1), (25, 1.17, 0.0001)]:
                key(drop, f+dt, ((1-2*i)*0.161, 0.19, z), scale=size)


def k02_ceo(nf):
    r = random.Random(203)
    # 青ざめる社長。顔と手は同じ肌色で段階的に切り替える。
    boss = link("社長", pos=(0, 1, 1.05))
    boss.rotation_euler.z = pi
    dress(boss, boss=True, sit=False)
    for j, (a, b, skin) in enumerate([(1, 59, PF.VP.SKIN[0]), (59, 91, (0.62, 0.58, 0.48)),
                                     (91, 137, (0.34, 0.61, 0.73)), (137, nf+1, (0.14, 0.44, 0.82))]):
        arms = ("wave", "down") if j<2 else "up" if j==2 else "cheek"
        p = guy(32, L(PRESIDENT, skin=skin), [(arms, "happy" if j==0 else "worried"),
                (arms, "surprised" if j<2 else "shout")], lambda f: int(f%9<7), nf)
        p.parent = boss
        for f, k in [(a-1, 0.00001), (a, 1), (b-1, 1), (b, 0.00001)]:
            key(p, f, scale=k)
    sweat(boss, 82, nf)
    employees = [FJ.person_mesh(i, "stand", "up", L(G.hira(i), face="happy")) for i in range(8)]
    wallet = purse(True)
    FJ.room((0.83, 0.9, 1), 0.63)
    stone = W.mat("朝礼の床", (0.32, 0.39, 0.47))
    W.box((0, -13, -0.1), (29, 44, 0.2), stone)
    W.box((0, 2.5, 0.525), (11, 5.6, 1.05), W.mat("舞台", (0.37, 0.13, 0.045)))
    W.box((0, 2.48, 1.01), (11.12, 5.7, 0.08), G.gold())
    W.box((0, 4.4, 4.5), (12, 0.3, 9), W.mat("紺の幕", NAVY))
    for j in range(-9, 10):
        W.box((j*0.63, 4.17, 4.5), (0.22, 0.23, 9), W.mat("幕のひだ", (0.022, 0.117, 0.295)))
    label("朝礼", ["朝　礼"], (0, 4, 6.85), 4.2, 1.06, bg=(24, 45, 91), fg=(255, 237, 175))
    window = W.mat("大窓", (0.11, 0.27, 0.45), emit=(0.44, 0.74, 1), emit_strength=1.56)
    for y in (-32, 6):
        W.box((0, y, 5.5), (29, 0.25, 11), stone)
        for j in range(-6, 7):
            W.box((2.2*j, y-0.19 if y>0 else y+0.19, 5.4), (2.05, 0.1, 9.5), window)
    fill((-1.4, -2, 4.78), (0, 1, 2.3), power=389, size=4)
    fill((0, 3.24, 4.33), (0, 1, 2), power=243, size=2, col=(1, 0.62, 0.27))
    fill((0, 1.6, 5.6), (0, -4, 1), power=1060, size=8)
    # 全景 → 予告にも使う正面 → 受け取る社員 → 真っ青な社長。
    dolly(58, (0, -27.2, 18.6), (1.2, -22.8, 13.2), (0, -9.6, 0.6), 23)
    dolly(135, (-0.21, -2.24, 2.88), (0.095, -1.49, 2.65), (0, 0.87, 2.52), 31, first=59)
    # 逆向きのカメラは真後ろの角度（±π）をまたがない。
    dolly(173, (-0.42, 0.63, 2.53), (-0.04, 0.31, 2.02), (0, -1.23, 1.32), 19, first=136)
    dolly(nf, (0, -1.24, 2.64), (0, -0.82, 2.58), (0, 1, 2.5), 35, first=174)
    # 20列×15人。左右の社員は演台の方を向く。
    for row in range(20):
        for j in range(15):
            x, y = (j-7)*1.038 + 0.21*(row%2), -1.1-row*1.02
            root = link("朝礼の社員", pos=(x, y, 0))
            root.rotation_euler.z = math.atan2(x, 1-y)*0.78
            link("万歳", employees[r.randrange(8)], root)
            if row<4 or j%4==0:
                bag = link("パンパンの財布", parent=root, pos=(0.43, 0.1, 1.94))
                link("がま口", wallet, bag)
                pop(bag, 72+r.randrange(52), size=0.91)
            BF.jump_keys(root, 47+row, nf, period=r.randrange(18, 26), h=r.uniform(0.12, 0.29), phase=j)
    mouth = (0, 0.815, 1.05+MOUTH)
    # 真ん中に目を残し、両側へ扇状に噴き上げる。
    for j in range(790):
        side = (-1)**j
        on = r.randint(-38, nf)
        x = side*r.uniform(0.3, 6.4)
        toss(r, on, mouth, (x, r.uniform(-9, -1.44), 1.78), r.uniform(0.97, 2.45),
             r.randrange(39, 65), r.uniform(0.044, 0.091), j%3!=0, side*r.uniform(0.83, 1.86),
             "fall", j%5==0)
    for j in range(440):
        x, y = r.uniform(-7, 7), r.uniform(-20.6, -0.76)
        toss(r, r.randint(-50, nf), (x, y, 6.7), (x+0.42, y, 1.7), 0.57,
             45, 0.095, j%2==0, finish="fall", shine=j%4==0)
    for j in range(240):
        x = (-1)**j*r.uniform(0.26, 1.1)
        sparkle((x, r.uniform(-0.33, 0.83), r.uniform(1.89, 3.5)), r.randint(45, nf), r.uniform(0.045, 0.105))
    # 予告の寄りでも水しぶきのように、口から両側へ切れ目なくつなぐ。
    for on in range(58, nf):
        for s in (-1, 1):
            toss(r, on, mouth, (s*r.uniform(1.6, 2.8), -1.75, 1.74), r.uniform(0.34, 0.98),
                 32, r.uniform(0.026, 0.062), on%4!=0, s*0.66, "fall", True)
    for j in range(180):
        x = (-1)**j*r.uniform(0.39, 1.54)
        toss(r, r.randint(25, nf), (x, r.uniform(-0.47, 0.63), 4.18), (x*1.25, -0.52, 1.38),
             0.31, 33, r.uniform(0.041, 0.08), j%3!=0, finish="fall", shine=True)


@lru_cache(None)
def sleeper_props():
    skin = W.mat("まぶた", PF.VP.SKIN[0])
    lash = W.mat("閉じた目", (0.039, 0.019, 0.015))
    lids = [W.box((0, 0.171, 0.954), (0.233, 0.005, 0.062), skin, bevel=0)]
    for side in [-1, 1]:
        lids.append(W.box((side*0.066, 0.175, 0.95), (0.068, 0.004, 0.017), lash, bevel=0))
    bubble = W.mat("鼻ちょうちん", (0.18, 0.65, 0.96), 0.11, alpha=0.58)
    white = W.mat("白い反射", (0.93, 1, 1))
    return F._join(lids, "まぶた"), F._join([
        F._ball(0.108, (0, 0.111, -0.035), bubble, sub=3),
        F._ball(0.023, (0.042, 0.194, 0.011), white),
        F._ball(0.011, (0.073, 0.188, -0.022), white)], "ふくらむ泡")


def k03_sleep(nf):
    r = random.Random(31)
    manager = dress(guy(10, MANAGER, [("hold", "neutral"), ("wave", "surprised")],
                        lambda f: int(f%13<8), nf), sit=False)
    manager.location, manager.rotation_euler.z = (0, 4.77, 0), pi
    lids, bubble = sleeper_props()
    for i, s, y in seats():
        p = PF.person(ZERO, 180, seed=i%4, pose="sit", arms="hold",
                      look=L(G.hira(i%5), glasses=False, skin=PF.VP.SKIN[0], face="neutral"))
        seated(p, (1.235*s, y, 0), "事務", -s*1.52)
        link("すやすや", lids, p)
        breath = link("寝息", parent=p, pos=(0, 0.175, 0.92))
        link("鼻ちょうちん", bubble, breath)
        for f in range(1, nf+4, 3):
            u = (1+sin((f+7*i)*math.tau/53))/2
            key(p, f, rot=(-0.095-0.126*u, 0.05*sin(f/18+i), pi))
            key(breath, f, scale=0.22+0.98*u)
    meeting_room()
    dolly(56, (-0.41, -2.85, 2.81), (-0.12, -1.71, 2.59), (0, 2.7, 1.2), 24)
    dolly(nf, (-0.77, 1.91, 1.76), (-0.47, 2.14, 1.52), (0.87, 2.57, 1.14),
          29, first=57, to=(0.88, 2.57, 1.22))
    # 下から順に層を積む。手前の山は着地するたびに次の段の高さが上がる。
    for i, s, y in seats():
        if i != 3:
            for j in range(9):
                toss(r, 1+2*j+i%4, (0, 4.59, MOUTH), (s*0.54, y, 0.77+j*0.021),
                     0.46, 23+i, 0.072)
    layers = [(dx, dy, z) for z in range(23) for dx, dy in
              ([(0, 0), (-1, 0), (1, 0), (0, 1), (0, -1)] if z<10 else
               [(0, 0), (0, 1), (0, -1)] if z<16 else [(0, 0)])]
    for j, (dx, dy, z) in enumerate(layers):
        end = (0.545+0.163*dx+r.uniform(-0.013, 0.013), 2.57+0.163*dy, 0.772+0.024*z)
        toss(r, 1+2*j, (0, 4.59, MOUTH), end, 0.57, 22, 0.078, shine=j%5==0)


# 寿司版のジョッキ、串焼き、赤ちょうちん。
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


def k04_nomikai(nf):
    r = random.Random(408)
    boss = dress(guy(10, MANAGER, [(("wave", "hold"), "happy"), (("up", "hold"), "surprised"),
                                 (("up", "hold"), "blush")],
                     lambda f: 2 if 78<f<110 else int(f%11<6), nf, pose="sit"))
    seated(boss, (-0.65, 1.12, 0), "事務", 0.29)
    mug, chicken = izakaya_props()
    link("乾杯", mug, boss, (0.12, 0.36, 0.46)).scale = (0.86,)*3
    for j, x in enumerate((0.17, 0.99)):
        p = guy(40+j, G.hira(j+1), [("hold", "happy"), ("up", "happy"), ("pray", "blush")],
                lambda f: 0 if f<42 else 1 if f<96 else 2, nf, pose="sit")
        seated(p, (x, 1.14-0.32*j, 0), "事務", -0.56-0.28*j)
        for s in (-1, 1):
            for start in range(38, nf, 18):
                sparkle((0.065*s, 0.188, 0.954), start, 0.052, 19, p)
        BF.jump_keys(p, 42, 94, period=19, h=0.102, phase=j*6)
    FJ.room((0.86, 0.54, 0.32), 0.37)
    cedar = W.mat("杉の板", (0.49, 0.168, 0.054))
    dark = W.mat("焼き杉", (0.16, 0.042, 0.013))
    W.box((0, 0, -0.064), (9, 9, 0.128), dark)
    W.box((0, 2.81, 1.83), (9, 0.28, 4), cedar)
    W.box((0, 0.03, 0.692), (2.52, 1.17, 0.116), cedar)
    for i in range(-5, 6):
        W.box((i*0.68, 2.65, 1.83), (0.052, 0.12, 3.75), dark)
    for j, word in enumerate(["おでん", "からあげ", "焼き鳥", "枝豆", "さしみ", "お茶"]):
        label("品書き"+word, list(word), ((j-2.5)*0.68, 2.62, 1.78), 0.4, 1.16)
    red = lantern((0.96, 0.028, 0.005))
    for x in (-1.36, 0, 1.36):
        link("赤ちょうちん", red, pos=(x, 1.79, 2.25))
        C.point_light((x, 1.48, 2), 17, (1, 0.22, 0.044), 0.29)
    F._cyl(0.29, 0.33, 0.04, (0.12, 0.033, 0.771), W.mat("取り皿", (0.83, 0.92, 1)), verts=32)
    for i in [-1, 0, 1]:
        link("串焼き", chicken, pos=(-0.126, 0.024+i*0.124, 0.842)).rotation_euler.y = pi/2
    empty_wallet((-0.68, 0.22, 0.79), 129, 0.92)
    fill((-0.5, -1.34, 2.84), (0, 1, 1.2), power=173, size=3, col=(1, 0.81, 0.57))
    dolly(126, (-0.46, -3.32, 1.89), (0.14, -2.77, 1.71), (0, 0.99, 1.18), 27)
    dolly(nf, (-0.23, -1.51, 1.68), (-0.34, -1.16, 1.57), (-0.55, 0.71, 1.18), 29, first=127)
    for j in range(48):
        side = j%2
        toss(r, j*4-12, (-0.598, 0.945, 0.375+SIT_MOUTH),
             (0.41+0.28*side, 0.44-0.22*side, 0.759+0.017*(j//2)), r.uniform(0.09, 0.22),
             18+side*4, 0.057, bend=0.06, shine=j%3==0)


def k05_diet(nf):
    r = random.Random(521)
    speaker = dress(guy(51, BF.giin(r), [("hold", "worried"), (("wave", "hold"), "surprised")],
                        lambda f: int(f%10<7), nf), True, False)
    speaker.location, speaker.rotation_euler.z = (0, 6.17, 0), pi
    sweat(speaker, 25, nf)
    officials = [FJ.person_mesh(j, "sit", "hold", BF.giin(r, "surprised")) for j in range(5)]
    chairs = G.chair("事務")
    empty_wallet((-0.457, 5.34, 1.176), 157, 0.87)
    spots = UF.chamber()
    # 右の壁に窓を開ける。外のカットでは手前に床が張り出さないようにする。
    for obj in list(bpy.data.objects):
        if not obj.active_material:
            continue
        if obj.active_material.name == "wall_side" and obj.bound_box[0][0]>0:
            bpy.data.objects.remove(obj, do_unlink=True)
        elif obj.active_material.name == "carpet_red":
            obj.scale.x = 0.75
    plaster = bpy.data.materials["wall_side"]
    walnut = bpy.data.materials["wood_dark"]
    for y, z, w, h in [(-3.8, 5, 14.4, 10), (11.2, 5, 7.6, 10), (5.4, 0.47, 4, 0.94), (5.4, 7.53, 4, 4.94)]:
        W.box((16.5, y, z), (0.3, w, h), plaster, bevel=0)
    for y in (3.4, 7.4):
        W.box((16.5, y, 3), (0.52, 0.22, 4.36), walnut)
        W.box((16.7, y, 3), (0.51, 0.063, 4.32), G.gold())
    for z in (0.94, 5.06):
        W.box((16.5, 5.4, z), (0.68, 4.45, 0.18), walnut)
    W.box((16.5, 5.4, -3.47), (0.3, 26, 7), plaster)
    for j in range(8):
        W.box((16.7, j*1.4+0.5, -3.6), (0.23, 0.29, 7.2), walnut)
    fill((0.41, 3.1, 3.76), (0, 6, 1.21), power=285, size=4)
    fill((19.1, 4.1, 4.7), (16.5, 5.4, 1.04), power=619, size=5)
    fill((11.7, 5.1, 4.7), (9.36, 5, 1.55), power=439, size=5)
    dolly(48, (-0.61, -6, 7.76), (0, -3.12, 5.78), (0, 5.42, 1.4), 21)
    dolly(103, (-0.17, 2.76, 1.96), (0, 3.76, 1.78), (0, 5.78, 1.24), 28, first=49)
    dolly(155, (22.3, 2.04, 3.83), (21.2, 4.6, 2.1), (16.71, 5.37, 1.49), 24, first=104)
    dolly(nf, (-0.52, 3.64, 1.93), (-0.35, 4.25, 1.71), (-0.15, 5.86, 1.41), 28, first=156)
    for i, (x, y, z, row) in enumerate(spots):
        if abs(x)<1.1:
            continue
        seat = link("議席", pos=(x, y, z))
        seat.rotation_euler.z = pi+math.atan2(x, 8-y)
        seat.scale = (min(1, 0.8+row*0.2),)*3
        link("椅子", chairs, seat)
        link("議員", officials[i%5], seat, (0, 0, 0.375)).rotation_euler.z = pi
    mouth = (0, 5.973, MOUTH)
    # マイクの間を抜けて滝になる短い流れと、窓まで届く長い流れ。
    for j in range(610):
        x = r.uniform(-0.49, 0.71)
        toss(r, r.randrange(-27, nf), mouth, (x, r.uniform(3.96, 4.42), 0.067),
             r.uniform(0.31, 0.45), r.randrange(21, 33), r.uniform(0.044, 0.074),
             bend=x*0.22, finish="fall", shine=j%5==0)
    for j in range(520):
        on = r.randrange(-58, nf)
        y = r.uniform(3.93, 6.93)
        toss(r, on, mouth, (16.62, y, 1.21), r.uniform(1.28, 2.78),
             62, 0.091, finish="fall", shine=j%5==0)
    for j in range(720):
        y = r.uniform(3.76, 7.07)
        toss(r, r.randrange(54, 155), (15.69, y, r.uniform(1.22, 2.38)),
             (r.uniform(17.8, 19.96), y+r.uniform(-0.4, 0.4), -4), 1.14, 40,
             r.uniform(0.075, 0.168), finish="fall", shine=j%4==0)


def k06_space(nf):
    # 広い星空から地球に寄る。日本の輪郭は応援団版の形を使う。
    r = random.Random(606)
    FJ.room((0.012, 0.018, 0.074), 0.39)
    FJ.sun(49, -47, 3.4, (1, 0.93, 0.81))
    radius = 238

    def surface(x, y, height=0):
        return sqrt((radius+height)**2-x*x-y*y)-radius

    for j, rgb in enumerate(((0.52, 0.78, 1), (1, 0.89, 0.59))):
        stars = [(r.uniform(-1100, 1100), r.uniform(-1370, 1650), -694, r.uniform(0.8, 3), (1, 1, 1))
                 for i in range(1040)]
        C.multi_ball(stars, W.mat("星空"+str(j), (0.035, 0.018, 0.05), emit=rgb, emit_strength=2.2), "星")
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=80, radius=radius, location=(0, 0, -radius))
    earth = bpy.context.object
    bpy.ops.object.shade_smooth()
    ocean = W.mat("海", (0.007, 0.105, 0.44), 0.42, emit=(0.044, 0.45, 1), emit_strength=0.3)
    earth.data.materials.append(ocean)
    nodes = ocean.node_tree.nodes
    rim = nodes.new("ShaderNodeLayerWeight")
    edge = nodes.new("ShaderNodeMath")
    edge.operation = 'POWER'
    edge.inputs[1].default_value = 4
    links = ocean.node_tree.links
    links.new(rim.outputs["Facing"], edge.inputs[0])
    strength = nodes.new("ShaderNodeMath")
    strength.operation = 'MULTIPLY'
    strength.inputs[1].default_value = 2.4
    links.new(edge.outputs[0], strength.inputs[0])
    links.new(strength.outputs[0], nodes["Principled BSDF"].inputs["Emission Strength"])
    land = W.mat("銅色の列島", (0.27, 0.048, 0.003), emit=(1, 0.19, 0.004), emit_strength=1.85)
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
        obj = W.mesh_from("日本列島", [(x, y, 0) for x,y in coast], [tuple(reversed(range(len(coast))))], land)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=3)
        for v in bm.verts:
            v.co.z = surface(v.co.x, v.co.y, 0.87)
        bm.to_mesh(obj.data)
        bm.free()
    # 海の上には細長い雲。球面と同じ向きにそろえる。
    cloud = SG.ico_mesh().copy()
    cloud.materials[0] = W.mat("白い雲", (0.73, 0.84, 0.97), alpha=0.81)
    for j in range(123):
        a, d = r.uniform(0, math.tau), r.uniform(128, 230)
        x, y = d*cos(a), d*sin(a)
        p = Vector((x, y, surface(x, y, 1.72)))
        obj = link("雲", cloud, pos=p)
        obj.scale = (r.uniform(9, 26), r.uniform(2.8, 7.4), 1.26)
        obj.rotation_euler = (p+Vector((0, 0, radius))).to_track_quat('Z', 'Y').to_euler()
    dolly(nf, (9, -118, 856), (-16, -98, 294), (0, 0, -176), 26, to=(-10, 0, 1))

    def inside(x, y, coast):
        return sum((b>y)!=(d>y) and x < a+(c-a)*(y-b)/(d-b)
                   for (a,b),(c,d) in zip(coast, coast[1:]+coast[:1]))%2

    for i in range(1300):
        x, y = r.uniform(-104, 78), r.uniform(-85, 97)
        if not any(inside(x, y, island) for island in coasts):
            continue
        for j in range(r.randint(1, 5)):
            p = (x, y, surface(x, y, 1.48+0.92*j))
            disk = link("地上の硬貨", coin_mesh(), pos=p)
            disk.rotation_euler = (r.uniform(-0.32, 0.32), r.uniform(-0.31, 0.31), i)
            disk.visible_shadow = False
            disk.scale = (3.17,)*3
        if i%2:
            sparkle((x, y, p[2]+2), r.randrange(0, nf), r.uniform(3.42, 7.49), 30, tilt=-1.12)
        if i%4==0:
            on = r.randrange(-51, nf)
            root = link("宇宙に舞う")
            link("十円玉", coin_mesh(), root).visible_shadow = False
            key(root, on-1, scale=0.001)
            size, dx, dy = r.uniform(1.75, 4.32), r.uniform(-121, 121), r.uniform(-149, 149)
            for dt in range(0, 97, 6):
                u = dt/96
                key(root, on+dt, (x+dx*u, y+dy*u+13*sin(7*u), p[2]+u*(208-61*u)),
                    (u*8, i+u*4, i-u*5), size*max(0.001, min(1, (1-u)*6)))


def pig_bank(pos):
    pig = link("ブタの貯金箱", pos=pos)
    pink = W.mat("桜色の陶器", (1, 0.24, 0.39), 0.19)
    coral = W.mat("ピンクの鼻", (0.96, 0.076, 0.18), 0.23)
    dark = W.mat("つぶらな目", (0.035, 0.009, 0.021), 0.18)
    F._ball(0.225, (0, 0, 0.251), pink, sub=4, sc=(1.08, 1.19, 1)).parent = pig
    F._ball(0.101, (0, -0.244, 0.23), coral, sub=3, sc=(1, 0.64, 0.7)).parent = pig
    for s in (-1, 1):
        F._ball(0.021, (s*0.04, -0.302, 0.237), dark, sc=(0.79, 0.62, 1.21)).parent = pig
        F._ball(0.022, (s*0.12, -0.213, 0.32), dark).parent = pig
        F._cyl(0.079, 0.014, 0.137, (s*0.147, -0.091, 0.431), pink, rot=(0, s*0.33, 0), verts=3).parent = pig
        for t in (-1, 1):
            F._cyl(0.045, 0.064, 0.119, (s*0.123, t*0.114, 0.06), coral, verts=14).parent = pig
    W.box((0, 0, 0.47), (0.193, 0.042, 0.018), dark, bevel=0.007).parent = pig
    return pig


def daughter(nf):
    kid = L(PF.YOUNG_W, top=(0.94, 0.071, 0.124), kid=True, hair=(0.19, 0.056, 0.017))
    p = guy(68, kid, [("hold", "happy"), ("up", "surprised"), ("pray", "blush"),
                       ("hold", "neutral")], lambda f: 0 if f<133 else 1 if f<166 else 2 if f<254 else 3,
            nf, pose="sit")
    chair = seated(p, (0.756, 1.17, 0), "事務", -0.44)
    W.box((0, 0, 0.576), (0.48, 0.44, 0.173), W.mat("子どもの座布団", RED)).parent = chair
    p.scale = (0.817,)*3
    for f in range(1, nf+3, 2):
        hop = max(0, sin((f-133)*pi/14)) if 133<=f<=174 else 0
        key(p, f, (0, 0, 0.569+0.092*hop), (0, 0.127*smooth((f-255)/12), pi+0.48*smooth((f-249)/17)))
    hair = W.mat("おさげ", kid["hair"])
    for s in (-1, 1):
        W.box((s*0.221, -0.033, 0.95), (0.102, 0.155, 0.217), hair, bevel=0.018).parent = p
        W.box((s*0.21, 0, 1.069), (0.133, 0.135, 0.06), G.gold(), bevel=0.01).parent = p
    # ひとりだけ口角をきゅっと上げ、目が一度光る。
    grin = link("ニヤッ", parent=p, pos=(0, 0.177, SIT_MOUTH))
    ink = W.mat("笑った口", (0.137, 0.016, 0.027))
    W.box(ZERO, (0.127, 0.008, 0.044), ink, bevel=0).parent = grin
    W.box((-0.072, 0, 0.022), (0.02, 0.008, 0.043), ink, bevel=0).parent = grin
    W.box((0, 0.006, 0.008), (0.094, 0.007, 0.018), W.mat("歯", (1, 1, 1)), bevel=0).parent = grin
    pop(grin, 254)
    sparkle((-0.072, 0.19, 0.958), 265, 0.061, 22, p)


def supper():
    wood = W.mat("食卓", (0.57, 0.249, 0.116))
    W.box((0, 0.29, 0.679), (2.69, 1.117, 0.122), wood)
    for s in (-1, 1):
        W.box((s*1.18, 0.29, 0.318), (0.105, 1, 0.636), wood)
    rice = W.mat("白いごはん", (0.99, 0.98, 0.87))
    bowl = W.mat("青磁", (0.051, 0.44, 0.54), 0.28)
    for x in (-0.93, -0.17, 0.987):
        F._cyl(0.068, 0.129, 0.102, (x, 0.601, 0.791), bowl, verts=24)
        F._ball(0.118, (x, 0.601, 0.842), rice, sc=(1, 1, 0.59))
        for j in (0, 1):
            W.box((x, 0.412-0.03*j, 0.75), (0.332, 0.014, 0.016), W.mat("お箸", NAVY), bevel=0)
    F._cyl(0.247, 0.266, 0.043, (0, 0.19, 0.762), rice, verts=32)
    for j in range(5):
        a = j*math.tau/5
        F._ball(0.087, (0.135*sin(a), 0.19+0.135*cos(a), 0.835),
                W.mat("からあげ", (0.64, 0.19, 0.037)), sub=1)
    link("お茶", G.cup(), pos=(0.23, 0.632, 0.74))


def eating(father):
    """箸の先を茶わんから口元まで運び、ひと口ごとにごはんを消す。"""
    hand = Vector((0.12, 0.36, 0.46))
    sticks = link("箸を持つ手", parent=father, pos=hand)
    lacquer = W.mat("塗り箸", (0.33, 0.008, 0.011))
    for s in (-1, 1):
        W.box((s*0.013, 0, 0.407), (0.014, 0.014, 1.18), lacquer,
              rot=(0, -s*0.01, 0), bevel=0).parent = sticks
    bite = link("ひと口", parent=father)
    F._ball(0.048, ZERO, W.mat("ひと口のごはん", (1, 0.98, 0.91))).parent = bite
    for start in (17, 66, 115):
        for dt in range(0, 31, 2):
            u = smooth(1-abs(dt-14)/14)
            tip = Vector((0.405, 0.458, 0.495)).lerp(Vector((0, 0.21, SIT_MOUTH)), u)
            tip.z += 0.16*u*(1-u)
            v = tip-hand
            key(sticks, start+dt, rot=v.to_track_quat('Z', 'Y').to_euler(), scale=(1, 1, v.length))
            key(bite, start+dt, tip, scale=1 if 2<=dt<=14 else 0.0001)
    key(sticks, 163, scale=(1, 1, v.length))
    key(sticks, 164, scale=0.0001)


def k07_home(nf):
    r = random.Random(711)
    daughter(nf)
    wife = PF.person(ZERO, 180, seed=72, pose="sit", arms="hold", look=L(WIFE, face="happy"))
    seated(wife, (0, 1.55, 0), "事務", 0.15)
    for f in range(1, nf+4, 3):
        key(wife, f, rot=(-0.04+0.035*cos(f/9), 0, pi-0.34*smooth((f-135)/32)))
    father = dress(guy(71, TANAKA, [("hold", "neutral"), ("up", "happy"), (("wave", "up"), "surprised"),
                                    ("cheek", "worried")], lambda f: 0 if f<164 else 1+int(f%8<5) if f<244 else 3,
                       nf, pose="sit"))
    seated(father, (-0.733, 1.18, 0), "事務", 0.396)
    eating(father)
    lips = link("ぎゅっ", parent=father, pos=(0, 0.174, 0.876))
    W.box(ZERO, (0.128, 0.007, 0.022), W.mat("結んだ口", (0.21, 0.042, 0.027)), bevel=0).parent = lips
    pop(lips, 1, 164)
    for f in range(1, nf+3, 2):
        nod = sin(f*pi/49)**4 if f<128 else 0
        key(father, f, rot=(-0.116*nod, 0, pi+0.19*smooth((f-121)/36)*(1-smooth((f-158)/6))))
    G.home_room()
    supper()
    slot = (0.456, 0.25, 1.16)
    pig_bank((slot[0], slot[1], 0.74)).scale = (0.88,)*3
    empty_wallet((-0.596, 0.237, 0.77), 246, 0.95)
    # 食卓全体から父娘へ。最後の一枚のあとも財布と貯金箱が左右に残る。
    dolly(132, (-0.24, -3.1, 1.81), (-0.5, -2.84, 1.67), (0, 0.91, 1.17), 30)
    dolly(252, (0.21, -2.84, 1.72), (0.025, -2.46, 1.66), (0, 0.94, 1.19), 30, first=133)
    dolly(nf, (0, -2.5, 1.62), (0.063, -2.21, 1.54), (0, 0.89, 1.19), 29, first=253)
    mouth = (-0.733+0.189*sin(0.396), 1.18-0.189*cos(0.396), 0.375+SIT_MOUTH)
    for j in range(80):
        # 最後の数コマで水平移動を止めて、縦向きのまま投入口へ。
        toss(r, 164+j, mouth, slot, r.uniform(0.139, 0.44), 18,
             r.uniform(0.042, 0.073), bend=0.29, finish="slot", shine=j%4==0)
        if j%3==0:
            sparkle((slot[0]+r.uniform(-0.18, 0.18), slot[1], 1.27+r.uniform(0, 0.1)),
                    179+j, r.uniform(0.024, 0.056))


if __name__ == "__main__":
    main()
