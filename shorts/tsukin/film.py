"""もしも通勤手当が1メートル1円だったら？
python3 film.py 場面名 出力フォルダ [step] [最初 最後]
コマは1から。月の91〜135コマは合成時にも使う。
"""
import importlib.util
import math
import os
import random
import sys
from functools import lru_cache
from math import cos, sin, pi, tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL

sys.dont_write_bytecode = True


def load(folder, module):
    spec = importlib.util.spec_from_file_location(folder+"_"+module, HERE.parent/folder/(module+".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# 役職版からガチャ版、給料版の順に読み込む。車両と共有メッシュは駅の部品から。
G = load("gyaku", "film")
GF, KF = G.GF, G.KF
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
for mod in (G, GF, KF, UF, BF, PF, FJ, SG, PF.VP):
    mod.ASSETS = str(HERE/"assets")
sys.path.insert(0, str(HERE.parent/"mamoru"))
station = load("mamoru", "stage")
K = station.K
from mathutils import Vector, Matrix

link, key, dolly, label, dress = G.link, G.key, G.dolly, G.label, G.dress
TANAKA, WIFE, L, guy, actor, person = G.TANAKA, G.WIFE, G.L, G.guy, G.actor, G.person
fill, smooth, fr, FPS = PF.fill, PF.smooth, C.frame_of, TL.FPS
ZERO = (0, 0, 0)
NAVY, WHITE = (0.018, 0.044, 0.12), (0.85, 0.89, 0.94)
GREEN, RED, INK = (0.012, 0.51, 0.17), (0.78, 0.021, 0.025), (0.017, 0.026, 0.045)
SILVER, GLASS = (0.52, 0.61, 0.7), (0.016, 0.098, 0.18)
YELLOW, TEAL = (1, 0.51, 0.009), (0.006, 0.31, 0.35)


def mat(col):
    return W.mat(str(col), col, 0.48) if isinstance(col, tuple) else col


def box(p, size, col, parent=None, b=0, rot=ZERO):
    return K.obj(K.box_mesh(*size, b), mat(col), parent, p, rot, name="箱")


def ball(p, size, col, parent=None):
    return K.obj(K.ellip_mesh(*size), mat(col), parent, p, name="玉")


def cone(p, r, top, h, col, parent=None, rot=ZERO, n=24):
    # 底の中心を指定する
    return K.obj(K.cyl_mesh(r, top, h, n), mat(col), parent, p, rot, name="筒")


def beam(a, b, w, col, parent=None):
    d = Vector(b)-Vector(a)
    return box(Vector(a)+d/2, (w, w, d.length), col, parent, rot=d.to_track_quat('Z', 'Y').to_euler())


def day():
    FJ.sky((0.55, 0.82, 1), (0.023, 0.23, 0.74), 0.88)
    FJ.sun(49, 212, 3.6)
    fill((2, -5, 5), (0, 1, 1), power=460, size=6)


def clerk(i, face="happy"):
    return L(TANAKA if not i else BF.worker(random.Random(i+24)), face=face,
             top=BF.SHIRTS[i%3], bottom=NAVY)


def bag(p):
    # 手の振りに合わせるため支点を持ち手に置く
    handle = link("かばん", parent=p, pos=(-0.31, 0.01, 0.68))
    box((0, 0, -0.243), (0.147, 0.48, 0.316), INK, handle, 0.02)
    for y in (-0.084, 0.084):
        box((0, y, -0.05), (0.032, 0.027, 0.106), (0.23, 0.09, 0.034), handle)
    box((0, 0, 0), (0.033, 0.196, 0.032), INK, handle)
    box((-0.079, 0, -0.21), (0.016, 0.068, 0.054), G.gold(), handle)
    return handle


@lru_cache(None)
def money():
    """両面に浮き出る「1」と金の縁。全車共通の一枚を作る。"""
    gold = W.mat("金貨の縁", (1, 0.61, 0.017), 0.24, (1, 0.48, 0.005), 1.55)
    gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.67
    face = W.mat("金貨の地", (0.45, 0.12, 0.002), 0.34, (1, 0.28, 0.003), 0.42)
    parts = [F._cyl(1, 1, 0.22, ZERO, gold, verts=24)]
    for s in (-1, 1):
        parts.append(F._cyl(0.81, 0.81, 0.028, (0, 0, s*0.115), face, verts=24))
        for x, y, w, h in [(0, 0, 0.21, 0.98), (0, -0.46, 0.59, 0.15), (-0.125, 0.36, 0.24, 0.19)]:
            parts.append(W.box((s*x, y, s*0.15), (w, h, 0.05), gold, bevel=0))
    return F._join(parts, "一円金貨")


def spray(origin, start, end, count, radius, velocity, seed, gravity=8, life=31, spread=1, paper=False):
    """発射時の位置から飛ぶ。乗り物が進んでも空中の金貨を引きずらない。"""
    rng = random.Random(seed)
    mesh = GF.conf_mesh(1, 1.7, 0.85) if paper else money()
    for j in range(count):
        f = start+(end-start)*j//count
        p = Vector(origin(f, j))
        v = Vector(velocity)+Vector([rng.uniform(-spread, spread) for _ in range(3)])
        pivot = link("紙ふぶき" if paper else "飛ぶ金貨")
        link("金", mesh, pivot).visible_shadow = False
        size = radius*rng.uniform(0.72, 1.24)
        spin = rng.uniform(-9, 9)
        duration = life+rng.randint(-4, 4)
        key(pivot, f-1, scale=0.0001)
        for age in range(0, duration+3, 3):
            u, t = age/duration, age/FPS
            pos = p+v*t
            pos.z -= gravity*t*t/2
            key(pivot, f+age, pos, (pi/2+spin*t, 0.5*sin(j+7*t), 0.45*cos(j)+3*t),
                size*max(0.0001, min(1, (1-u)*4)))


def wheels(root, x, y, r, nf, speed):
    wheel = link("車輪", parent=root, pos=(x, y, r))
    for f in (1, nf):
        key(wheel, f, rot=(0, speed*(f-1)/r, 0))
    cone((0, 0.1, 0), r, r, 0.19, INK, wheel, (pi/2, 0, 0))
    cone((0, -0.09, 0), r*0.57, r*0.57, 0.03, SILVER, wheel, (pi/2, 0, 0))
    box((0, -0.126, 0), (r*0.86, 0.016, r*0.22), GLASS, wheel)


def t00_open(nf):
    hit = fr(TL.T_RULE)
    for i, (x, y) in enumerate([(0, -1.34), (-1.39, -0.66), (1.42, -0.54), (-2.47, 0.41), (2.49, 0.26)]):
        p = actor(i, clerk(i, "neutral"), [(1, x*1.17-0.18, y+1.72), (hit, x, y),
                  (nf, x, y, 180+14*x)], nf, arms=("down", "up"), face_at=(hit, "surprised"))
        dress(p, sit=False)
        handle = bag(p)
        for f in range(1, hit+1, 2):
            key(handle, f, (-0.32, 0.16*(-1)**(f//7), 0.69))
        key(handle, hit+1, (-0.32, 0.01, 0.68))
        lean = link("見上げる", parent=p)
        for child in list(p.children):
            if child != lean:
                child.parent = lean
        for f, a in [(hit, 0), (hit+7, 0.24), (hit+13, 0.13), (nf, 0.19)]:
            key(lean, f, rot=(a, 0, 0))
    day()
    PF.crossing_set(seed=3)
    bpy.data.objects["zebra_bars"].hide_render = True
    C.multi_box([(0, i*0.88, 0.012, 5.5, 0.42, 0.014, 0) for i in range(-9, 3)],
                mat(WHITE), "横断歩道")
    label("駅の入口", ["駅　東口"], (2.81, 5.37, 5.94), 2.45, 0.7, bg=(0, 73, 91), fg=(255, 255, 255))
    dolly(nf, (-0.43, -7.65, 2.67), (0, -6.65, 2.14), (0, 0, 1.67), 26)
    box((0, 6.7, 2.67), (38, 2.35, 0.34), SILVER)
    for x in (-4.25, 4.25):
        box((x, 6.7, 1.26), (0.52, 2, 2.52), SILVER)
        box((2.81+x*0.223, 5.44, 4.44), (0.08, 0.1, 3.25), GLASS)
    # 高架を走る電車。既存車両の色と足回りを通勤版に合わせる。
    train = station.train(0, cars=2)
    train.scale = (0.68,)*3
    for o in train.children:
        if o.name.startswith(("win", "dwin", "fwin")):
            o.active_material = mat(GLASS)
        elif o.name.split(".")[0] == "band":
            o.active_material = mat(GREEN)
    def train_x(f):
        return 2.04+0.129*(f-hit)
    for f in (1, nf):
        key(train, f, (train_x(f), 6.7, 2.84))
    for x in (-2, -6, -14, -18):
        wheels(train, x, -1.42, 0.51, nf, 0.129/0.68)

    bus = link("駅前バス")
    def bus_x(f):
        return 0.93-0.079*(f-hit)
    for f in (1, nf):
        key(bus, f, (bus_x(f), 3.27, 0))
    box((0, 0, 1.39), (5.9, 1.8, 2.07), WHITE, bus, 0.095)
    box((0, 0, 0.93), (5.92, 1.82, 0.28), (0.99, 0.16, 0.016), bus)
    box((-2.95, 0, 1.71), (0.04, 1.62, 1.06), GLASS, bus)
    for i in range(6):
        box((i*0.96-2.4, -0.91, 1.74), (0.85, 0.05, 0.98), GLASS, bus, 0.021)
    label("バスの行先", ["駅前"], (0, -0.95, 1.74), 1.42, 0.58, bus, bg=(19, 30, 53), fg=(255, 225, 99))
    for x in (-1.85, 1.85):
        wheels(bus, x, -0.89, 0.46, nf, -0.079)
    spray(lambda f,j: (train_x(f)-0.68*(2 if j%2 else 6), 5.59, 3.2), hit, nf, 124,
          0.17, (-0.7, -2.8, 1.1), 4, spread=1.85)
    spray(lambda f,j: (bus_x(f)+(-1)**j*1.85, 2.25, 0.47), hit, nf, 143,
          0.135, (0.5, -1.16, 4.8), 6, gravity=10, spread=1.33)
    spray(lambda f,j: ((-1)**j*1.4, 1.55, 2.54), hit, hit+14, 105,
          0.079, (0, -0.83, 2.01), 13, gravity=3.7, life=57, spread=2.35, paper=True)


def sack(p):
    sack = link("金貨袋", parent=p, pos=(-0.45, -0.064, 1.35))
    ball(ZERO, (0.292, 0.26, 0.355), (0.84, 0.36, 0.04), sack)
    cone((0, 0, 0.21), 0.14, 0.24, 0.18, YELLOW, sack)
    cone((0, 0, 0.24), 0.15, 0.16, 0.061, RED, sack)
    for j in range(6):
        coin = link("山盛り", money(), sack, (0.128*cos(j*1.26), 0.128*sin(j*1.26), 0.41+0.058*(j%2)))
        coin.rotation_euler = (1.1, 0.3*j, j)
        coin.scale = (0.106,)*3
    coin = link("袋の印", money(), sack, (0, 0.252, 0))
    coin.rotation_euler.x = -pi/2
    coin.scale = (0.158,)*3


def t01_far(nf):
    train = link("長距離電車")
    # 左右に開く戸の奥から、交互に左右へ列が分かれる。
    for i in range(5):
        start = 48+i*25
        p = link("降りる人", parent=train)
        for j in range(2):
            part = link("歩幅", parent=p)
            PF._body(i, "walk"+str(j+1), ("cheek", "down"), clerk(i), part)
            for f in range(start, nf+1, 7):
                key(part, f, scale=1 if (f-start)//7%2 == j else 0.0001)
            FJ.set_interp(part, "CONSTANT")
        dress(p, sit=False)
        s = (-1)**i
        for f in range(1, nf+1):
            t = (f-start)/FPS
            x = s*max(0, t-0.57)**1.38*1.23
            y = 0.46-1.32*t
            key(p, f, (x, y, 0.043*abs(sin((f-start)*pi/7)) if t>0 else 0),
                (0, 0, pi+s*0.99*smooth((t-0.53)/1.04)))
    for i in range(14):
        x = (1 if i%2 else -1)*(1.52+i//2%4*0.69+(i//8)*0.28)
        p = person((x, 0.34+i//8*0.55, 0), 180, seed=i%4, look=clerk(i%4), arms="hold")
        p.parent = train
        dress(p, sit=False)
    day()
    label("到着", ["遠くの町から"], (0, -0.12, 2.29), 2.7, 0.46, train,
          bg=(8, 41, 52), fg=(255, 231, 127))
    dolly(nf, (2.42, -9.63, 1.84), (-0.52, -6.54, 1.56), (0, 0, 1.29), 29)
    for p in list(train.children):
        if p.name.startswith("降りる人"):
            sack(p)
    for f in range(1, 34):
        key(train, f, (-9*((33-f)/32)**2, 0, 0))
    box((0, 2.7, -0.12), (34, 5.4, 0.24), GLASS, train)
    box((0, 5.22, 1.26), (34, 0.16, 2.53), GLASS, train)
    box((0, 1.6, 2.59), (34, 3.26, 0.18), SILVER, train)
    box((0, 0.04, 2.26), (34, 0.2, 0.52), SILVER, train)
    for s in (-1, 1):
        box((s*8.54, 0.04, 0.465), (15.14, 0.2, 0.93), SILVER, train)
        box((s*8.54, -0.07, 0.65), (15.14, 0.025, 0.25), GREEN, train)
        for j in range(9):
            box((s*(1.04+j*1.7), 0.04, 1.47), (0.14, 0.2, 1.14), SILVER, train)
        door = link("引き戸", parent=train)
        for f in (34, 49):
            key(door, f, (s*(0.5+(f-34)/15), -0.146, 1))
        box(ZERO, (0.99, 0.055, 2), SILVER, door, 0.02)
        box((0, -0.034, 0.43), (0.73, 0.027, 0.84), GLASS, door)
        box((0, -0.034, -0.35), (0.99, 0.027, 0.25), GREEN, door)
    box((0, -5.04, -0.16), (40, 10, 0.32), (0.44, 0.46, 0.5))
    box((0, -0.71, 0.009), (40, 0.36, 0.018), YELLOW)
    for i in range(-35, 36):
        box((i*0.136, -0.71, 0.022), (0.04, 0.31, 0.02), (1, 0.74, 0.09))
    for j in range(-4, 5):
        box((j*1.12, -5, 0.002), (0.012, 10, 0.003), INK)
        box((0, -1.36-j*1.12, 0.002), (14, 0.012, 0.003), INK)
    for x in (-4, 4):
        box((x, -1.8, 1.91), (0.42, 0.42, 3.82), WHITE)
    box((0, -2, 3.86), (30, 8, 0.16), SILVER)
    fill((0, -1, 2.66), (0, 0.8, 1), power=79, size=4)


def t02_loop(nf):
    orbit = link("環状線")
    # 途中で窓に並走。そこでだけ速度を落とす。
    def angle(f):
        return tau*((min(f, 70)-70)/47+min(max(f-70, 0), 40)/260+max(0, f-110)/44)-0.43
    for f in range(1, nf+1):
        key(orbit, f, rot=(0, 0, angle(f)))
    radius = 6.4
    cars = []
    for i in range(3):
        a = -0.67*i
        car = link("環状線の車両", parent=orbit, pos=(radius*sin(a), -radius*cos(a), 0.11))
        car.rotation_euler.z = a
        cars.append(car)
        for j in range(3):
            p = person(((j-1)*1.04, -0.61, 0.58), 180, seed=j, look=clerk(j),
                       arms=("wave", "down"), alt=("up", "down"), nf=nf, period=6+j)
            p.parent = car
            dress(p, sit=False)
    day()
    dolly(70, (1.1, -12, 20), (0, -13.5, 16.5), (0, 0, 0.16), 25)
    def along(f, dist, z, car=0):
        a = angle(f)-0.67*car
        return (dist*sin(a), -dist*cos(a), z)
    PF.track_cam(lambda f: along(f, 11.3, 2.59), lambda f: along(f, radius, 1.61), 71, 110, 26)
    dolly(nf, (0, -13, 17), (-2, -9, 21), (0, 0, 0.25), 25, first=111)
    label("ぐるぐる", ["環状線"], (0, -0.1, 0.89), 4.6, 1.72,
          bg=(5, 87, 74), fg=(255, 255, 255)).rotation_euler.x = 0.62
    for car in cars:
        box((0, 0, 0.39), (3.61, 1.51, 0.28), INK, car)
        box((0, 0, 0.99), (3.77, 1.72, 0.92), SILVER, car, 0.06)
        box((0, 0, 1.19), (3.78, 1.75, 0.29), GREEN, car)
        box((0, 0, 2.59), (3.77, 1.73, 0.27), SILVER, car, 0.06)
        box((0, 0, 2.74), (2.7, 0.82, 0.14), GREEN, car, 0.04)
        for x in (-1.78, 1.78):
            box((x, 0, 1.94), (0.18, 1.67, 1.08), GLASS, car)
            wheels(car, x*0.68, -0.72, 0.31, nf, 0.78)
        box((0, 0.82, 1.92), (3.6, 0.08, 1.02), GLASS, car)
    box((0, 0, -0.23), (160, 160, 0.38), (0.15, 0.44, 0.26))
    for i in range(94):
        a = tau*i/94
        box((radius*sin(a), -radius*cos(a), 0), (0.24, 2.1, 0.08), (0.22, 0.12, 0.06), rot=(0, 0, a))
        for r in (radius-0.64, radius+0.64):
            box((r*sin(a), -r*cos(a), 0.085), (0.49, 0.099, 0.1), SILVER, rot=(0, 0, a))
    for i in range(18):
        a = tau*i/18
        x, y = 3.91*cos(a), 3.91*sin(a)
        box((x, y, 0.4), (0.14, 0.14, 0.8), (0.22, 0.11, 0.05))
        ball((x, y, 0.93), (0.48, 0.48, 0.69), GREEN if i%2 else TEAL)
    for j in range(3):
        spray(lambda f,k: along(f, 7.26, 0.6, j),
              1, nf, 186, 0.215, (0, 0, 3.6), 37+j, gravity=10, life=24, spread=1.28)


def space():
    FJ.room((0.011, 0.023, 0.076), 0.4)
    FJ.sun(34, 227, 3.24, (0.91, 0.93, 1))
    fill((2, -4, 6), (0, 0, 2), power=555, size=5, col=(0.74, 0.87, 1))
    rng = random.Random(82)
    points = [(rng.uniform(-30, 30), 60, rng.uniform(-44, 57), rng.uniform(0.018, 0.069), (1, 1, 1))
              for _ in range(1300)]
    C.multi_ball(points, W.mat("星", WHITE, emit=(0.73, 0.9, 1), emit_strength=2.4), "星空")


def planet(p, r, mars=False):
    """球面に沿って大陸や赤い岩地を描く。雲は少し高い層に置く。"""
    root = link("火星" if mars else "地球", pos=p)
    root.scale = (r,)*3
    base = (0.72, 0.067, 0.012) if mars else (0.004, 0.103, 0.63)
    land = (0.38, 0.025, 0.011) if mars else (0.057, 0.48, 0.16)
    sea = W.mat("海と大地"+str(mars), base, 0.65, base, 0.64)
    rock = W.mat("陸地"+str(mars), land, 0.74, land, 0.54)
    globe = K.ellip_mesh(1, 1, 1, 128, 64).copy()
    globe.materials[0] = sea
    globe.materials.append(rock)
    link("惑星", globe, root)
    # アジア、島々、オーストラリア。輪郭には小さな凹凸をつける。
    patches = [(-0.48, 0.63, 0.78, 0.34), (-0.61, 0.36, 0.59, 0.27),
               (-0.65, 0.04, 0.14, 0.27), (-0.34, 0.08, 0.14, 0.22),
               (0.09, 0.48, 0.13, 0.17), (0.28, 0.6, 0.18, 0.1),
               (-0.14, -0.19, 0.12, 0.09), (0.12, -0.26, 0.16, 0.046),
               (0.02, 0.24, 0.044, 0.073), (0.09, 0.32, 0.047, 0.065),
               (0.042, -0.58, 0.26, 0.19), (0.23, -0.55, 0.066, 0.18)]
    rng = random.Random(315)
    if mars:
        patches = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.06, 0.29), rng.uniform(0.02, 0.15))
                   for _ in range(26)]
    for poly in globe.polygons:
        x, y, z = poly.center
        if y < 0 and any(((x-a)/w)**2+((z-b)/h)**2 < 1+0.18*sin(42*x)*cos(35*z)
                         for a,b,w,h in patches):
            poly.material_index = 1
    if not mars:
        cloud = W.mat("筋雲", WHITE, emit=WHITE, emit_strength=0.52)
        for _ in range(39):
            x, z = rng.uniform(-0.96, 0.96), rng.uniform(-0.93, 0.93)
            if x*x+z*z > 0.92:
                continue
            d = Vector((x, -math.sqrt(1-x*x-z*z), z))
            w = rng.uniform(0.048, 0.195)
            o = ball(d*1.012, (w, rng.uniform(0.015, 0.047), 0.016), cloud, root)
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        rim = W.mat("大気", (0, 0.04, 0.23), emit=(0.04, 0.45, 1), emit_strength=2)
        ball((0, 0.08, 0), (1.026, 0.96, 1.026), rim, root).visible_shadow = False
    return root


def rocket(i, nf, diet=False):
    suit = L(BF.giin(random.Random(i+7)) if diet else clerk(i), top=NAVY, bottom=NAVY)
    root = link("通勤ロケット")
    ship = KF.rocket("通勤"+str(i), (RED, TEAL, YELLOW)[i%3], suit, nf, seed=i)
    # 元の機体は +y が機首。噴射口を原点にして、正面の窓に乗客を置く。
    pilot = next(o for o in ship.children if o.type=="EMPTY")
    flame = next(o for o in ship.children if o.active_material and o.active_material.name=="rk_flame")
    bpy.data.objects.remove(flame, do_unlink=True)
    ship.parent = root
    ship.location.z = 1.692
    ship.scale = (0.36,)*3
    ship.rotation_euler.x = pi/2
    pilot.parent = root
    pilot.location = (0, -0.367, 0.57)
    pilot.rotation_euler.z = pi
    pilot.scale = (1.14,)*3
    dress(pilot, boss=diet, sit=False)
    return root


def launch(root, nf, path, on, size, tilt, count, seed, arrive=False):
    # 圧力が上がると炎が伸び、金貨が機体と反対向きに広がる。
    for f in range(1, nf+1):
        k = 1-0.9999*smooth((f-nf+35)/35) if arrive else 1
        key(root, f, path(f), (0, tilt(f), 0), size*k)
    cone((0, -0.335, 2.05), 0.604, 0.604, 0.051, G.gold(), root, (pi/2, 0, 0), 40)
    cone((0, -0.39, 2.05), 0.543, 0.543, 0.037, GLASS, root, (pi/2, 0, 0), 40)
    # 乗客は窓の手前、脚は腰の高さまで白い胴に隠す。
    box((0, -0.46, 1.01), (0.75, 0.24, 0.95), WHITE, root, 0.1)
    box((0, -0.46, 1.45), (0.77, 0.26, 0.13), RED, root, 0.04)
    crest = link("金の印", money(), root, (0, -0.598, 1.04))
    crest.rotation_euler.x = pi/2
    crest.scale = (0.24,)*3
    flame = link("噴射炎", parent=root)
    hot = W.mat("炎", (0.39, 0.06, 0.001), emit=(1, 0.21, 0.007), emit_strength=2.36)
    cone(ZERO, 0.27, 0.01, 0.94, hot, flame, (pi, 0, 0))
    key(flame, on-1, scale=0.0001)
    for f in range(on, nf+3, 2):
        key(flame, f, scale=(1, 1, 0.87+0.24*sin(f*1.77)))
    a = tilt(on)
    spray(lambda f,j: path(f), on, nf-19 if arrive else nf, count, 0.172*size,
          (-4.7*size*sin(a), -0.45*size, -4.7*size*cos(a)), seed,
          gravity=0, life=32, spread=1.55*size)


def t05_moon(nf):
    ships = [rocket(i, nf) for i in range(3)]
    space()
    label("月の家", ["月の家"], (-2.12, 1.12, 2.51), 1.76, 0.52, bg=(14, 54, 108), fg=(255, 248, 198))
    # 正面の一台と地球を同時に収める。チラ見せの範囲では切り替えもしない。
    def focus(f):
        return 2.29+1.72*smooth((f-65)/70)+3.84*smooth((f-132)/93)
    PF.track_cam(lambda f: (-0.6+0.6*smooth(f/82)+1.9*smooth((f-135)/80),
                            -10.3+1.9*smooth(f/95)-3*smooth((f-135)/74), focus(f)+0.14),
                 lambda f: (1.95*smooth((f-129)/78), 0, focus(f)), 1, nf, 28)
    planet((4.62, 14, 9.84), 5.21)
    box((0, -1, -0.19), (60, 19, 0.36), W.mat("rock月面", (0.32, 0.32, 0.4)))
    rng = random.Random(128)
    for j in range(57):
        x, y = rng.uniform(-12, 12), rng.uniform(-6, 8)
        if y > 4:
            ball((x, y, 0), (1.32, 1.1, rng.uniform(0.35, 1.4)), (0.23, 0.23, 0.31))
        else:
            r = rng.uniform(0.05, 0.51)
            cone((x, y, -0.012), r, 0.81*r, 0.097*r, SILVER, n=9)
            cone((x, y, 0.098*r-0.011), r*0.69, r*0.69, 0.004, (0.11, 0.12, 0.19), n=9)
    ball((-2.1, 2.93, 0), (2.17, 1.98, 2.83), WHITE)
    cone((-2.12, 1.03, 1.21), 0.58, 0.58, 0.51, TEAL, rot=(-pi/2, 0, 0))
    box((-2.12, 1.05, 0.72), (1.14, 0.26, 1.48), TEAL, b=0.11)
    box((-2.12, 0.89, 0.72), (0.91, 0.14, 1.32), GLASS, b=0.059)
    cone((-2.6, 3, 2.36), 0.038, 0.038, 1.25, SILVER)
    ball((-2.6, 3, 3.61), (0.12,)*3, RED)
    for x, y in [(-0.66, -0.35), (1.63, 1.7), (-2.05, 0)]:
        cone((x, y, 0), 0.8, 0.76, 0.127, GLASS)
        cone((x, y, 0.129), 0.72, 0.72, 0.04, YELLOW)
    money()
    for i, (on, x, y, size) in enumerate([(70, -0.66, -0.35, 0.92), (42, 1.63, 1.7, 0.59), (117, -2.05, 0, 0.52)]):
        def path(f):
            t = max(0, (f-on)/FPS)
            return (x+(0.183+0.235*i)*t*t, y+0.058*t**3, 0.21+1.37*t+0.205*t*t)
        launch(ships[i], nf, path, on, size, lambda f: 0.1+0.29*smooth((f-on)/45), 361 if not i else 112, i+4)
        if not i:
            for side in (-1, 1):
                spray(lambda f,j: path(f), 79, 122, 58, 0.161,
                      (side*2.94, -1.68, -1.94), 15+side, gravity=2.64, life=28, spread=1.48)


def parliament():
    # 遠景でも中央の段々の塔と柱が読めるようにした国会のミニチュア
    hall = link("国会", pos=(2.54, 2.48, 5.02))
    label("国会の札", ["国会"], (0, -0.49, 0.73), 1.41, 0.53, hall,
          bg=(19, 35, 69), fg=(255, 246, 200))
    box((0, 0, 0.43), (3.44, 0.74, 0.86), WHITE, hall)
    box((0, 0, 0.035), (3.69, 1.1, 0.11), SILVER, hall)
    for j in range(5):
        w = 0.99-0.17*j
        box((0, 0, 0.93+0.158*j), (w, w, 0.172), WHITE, hall)
    for s in (-1, 1):
        for j in range(4):
            box((s*(0.85+0.246*j), -0.39, 0.51), (0.123, 0.052, 0.39), GLASS, hall)
            cone((s*(0.08+0.18*j), -0.47, 0), 0.048, 0.048, 0.51, WHITE, hall)


def t06_mars(nf):
    ships = [rocket(i, nf, True) for i in range(5)]
    space()
    label("火星の札", ["火星"], (-2.25, 1.16, 1.27), 1.68, 0.68,
          bg=(153, 21, 4), fg=(255, 255, 235))
    dolly(38, (-1.74, -9.32, 2.96), (-0.85, -9.6, 3.2), (-1.28, 0, 2.49), 27, to=(-0.83, 0, 2.94))
    # 途中だけ先頭の議員に並び、金バッジの見える胸元まで寄る。
    def close(f, distance):
        t = (f+12)/123
        return (-2.39+5.44*t, -0.96+2.41*t*t-distance, 0.24+5.55*t)
    PF.track_cam(lambda f: close(f, 3.93), lambda f: close(f, 0), 39, 74, 30)
    dolly(nf, (0, -10, 3.7), (1.51, -10.42, 4.68), (-0.1, 0, 3.4), 27,
          first=75, to=(1.1, 0, 4.27))
    parliament()
    planet((-3.2, 4.2, 0.38), 2.89, True)
    planet((3.46, 6.22, 6.23), 3.28)
    money()
    for i, (on, offset, size) in enumerate([(-12, 0, 0.74), (5, 1.69, 0.45),
                                            (37, -1.59, 0.53), (82, 0.81, 0.56), (111, -0.69, 0.48)]):
        def path(f):
            t = (f-on)/123
            travel = (-3.36+5.44*t+offset, -0.96+2.41*t*t+0.42*i, -0.86+5.55*t-0.56*offset)
            return PF.lerp3(travel, (2.54, 1.82, 5.15), smooth((t-0.69)/0.31))
        launch(ships[i], on+123, path, max(1, on), size, lambda f: 0.76, 154, i+23, arrive=True)


def cottage():
    box((-1.47, 2.53, 1.33), (3.46, 3.16, 2.66), (0.83, 0.61, 0.38), b=0.035)
    roof = (0.45, 0.052, 0.021)
    for s in (-1, 1):
        box((-1.47+s*0.94, 2.46, 3.05), (2.23, 3.87, 0.21), roof, rot=(0, s*0.49, 0))
    W.mesh_from("屋根裏", [(-3.2, 0.95, 2.55), (0.26, 0.95, 2.55), (-1.47, 0.95, 3.53)], [(0,1,2)], mat(WHITE))
    box((-0.53, 0.91, 1.041), (0.85, 0.12, 2.08), (0.17, 0.09, 0.053))
    ball((-0.83, 0.824, 1.03), (0.062,)*3, YELLOW)
    box((-2.12, 0.91, 1.46), (1.42, 0.11, 1.15), GLASS)
    for i in (0, 1):
        box((-2.12, 0.831, 1.46), (1.62, 0.079, 0.14), (0.45, 0.24, 0.11), rot=(0, 0.48*(-1)**i, 0))
    box((2.83, 3.61, 7), (4.47, 5.66, 14), SILVER)
    for i in range(7):
        for j in range(3):
            box((1.41+j*1.37, 0.75, 3.91+i*1.49), (1.18, 0.09, 1.22), GLASS)
    box((2.64, 0.73, 1.114), (3.74, 0.09, 2.22), GLASS)
    box((2.64, 0.57, 1.114), (0.064, 0.1, 2.22), WHITE)


def t03_house(nf):
    movers = []
    for i in range(6):
        x = 1.88-1.77*i
        p = actor(i, clerk(i), [(1, x, -0.75), (nf, x+9.76, -1.91)], nf)
        movers.append(dress(p, sit=False))
    day()
    label("会社の入口", ["会社"], (2.38, 0.612, 2.79), 2.66, 0.79,
          bg=(2, 50, 76), fg=(255, 255, 255))
    label("空き家", ["売れません"], (-1.37, 0.094, 2.78), 3.07, 0.69,
          bg=(191, 16, 28), fg=(255,255,255))
    label("家の値段", ["0円"], (-1.37, 0.093, 1.99), 3.07, 0.92, fg=(206, 15, 10))
    dolly(nf, (0.18, -10.44, 3.5), (-0.21, -7.36, 2.89), (0.09, 0.4, 1.66), 26,
          to=(-0.44, 0.4, 1.59))
    cottage()
    box((0, 1, -0.16), (100, 100, 0.31), (0.38, 0.38, 0.39))
    for s in (-1, 1):
        box((-1.37+1.18*s, 0.23, 1.5), (0.12, 0.12, 3), (0.25, 0.093, 0.028))
    for i, p in enumerate(movers):
        fabric = (TEAL, RED, (0.48, 0.17, 0.012))[i%3]
        box((0, -0.42, 1.12), (0.72, 0.57, 1.06), fabric, p, 0.101)
        box((0, -0.75, 0.99), (0.58, 0.17, 0.52), NAVY, p, 0.05)
        cone((-0.48, -0.45, 1.77), 0.17, 0.17, 0.96, YELLOW, p, (0, pi/2, 0))
        for s in (-1, 1):
            box((s*0.17, -0.31, 1.37), (0.075, 0.92, 0.064), INK, p)
            box((s*0.372, -0.42, 1.19), (0.038, 0.57, 0.074), NAVY, p)


def palm(x, y, h):
    for j in range(9):
        a = j/9
        cone((x+0.47*a*a, y, a*h), 0.18-0.075*a, 0.134-0.062*a, h/8,
             (0.38, 0.157, 0.036), rot=(0, 0.16*a, 0), n=8)
    crown = Vector((x+0.43, y, h))
    for j in range(11):
        a = tau*j/11
        u = Vector((cos(a), sin(a), 0))
        v = Vector((-sin(a), cos(a), 0))
        b = crown+u*(0.9+0.13*sin(a))+Vector((0, 0, 0.36+0.31*cos(j*3)))
        tip = crown+u*1.89+Vector((0, 0, -0.48+0.51*sin(j*2)))
        W.mesh_from("ヤシの葉", [crown, b+0.32*v, b+Vector((0,0,0.21)), b-0.32*v, tip],
                    [(0,2,1),(0,3,2),(2,4,1),(3,4,2)], mat((0.03, 0.33+0.23*(j%2), 0.048)))
    for j in range(3):
        ball(crown+Vector((0.2*cos(2*j), 0.2*sin(2*j), -0.17)), (0.18,)*3, (0.4, 0.16, 0.022))


def t04_hawaii(nf):
    people = []
    for i in range(7):
        look = L(clerk(i), top=(RED, TEAL, (1, 0.39, 0.006), (0.022, 0.24, 0.83))[i%4])
        p = link("搭乗")
        for j in range(2):
            stride = link("歩く", parent=p)
            PF._body(i, "walk"+str(j+1), "down", look, stride)
            for f in range(1, nf+1, 7):
                key(stride, f, scale=1 if (f//7)%2==j else 0.0001)
            FJ.set_interp(stride, "CONSTANT")
        dress(p, sit=False)
        handle = bag(p)
        for f in range(1, nf+1):
            d = (f-1)*0.05+2.43-i*1.51
            x, y = min(1.12, d-2.08), -0.85+min(d, 3.2)*0.23+max(0, d-3.2)
            z = max(0, min(1.6, d*0.5))
            key(p, f, (x, y, z+0.068*abs(sin(pi*f/7))), (0, 0, -1.34+1.34*smooth((d-3)/0.44)),
                0.0001 if y>1.23 else 1)
            key(handle, f, (-0.32, 0.16*(-1)**(f//7), 0.698))
        people.append(p)
    day()
    dolly(82, (0.34, -11.41, 4.79), (3.26, -8.89, 3.74), (0, 0.38, 2.05), 25,
          to=(0.04, 0.29, 1.94))
    dolly(141, (1.97, -4.52, 2.37), (2.23, -4.29, 2.56), (-0.9, -0.5, 1.68), 30,
          first=83, to=(-0.43, -0.26, 1.91))
    dolly(nf, (2.3, -9.28, 3.82), (2.78, -10, 3.99), (0, 0.33, 1.89), 25, first=142)
    label("搭乗口", ["東京 行き"], (1.12, 0.882, 3.81), 1.69, 0.45, bg=(6, 47, 112), fg=(255,255,255))
    for p in people:
        for s in (-1, 1):
            for z in (0.91, 1.16):
                for a in (0, pi/3, -pi/3):
                    box((0.121*s, 0.114, z), (0.036, 0.009, 0.119), WHITE, p, rot=(0, a, 0))
                    box((0.34*s, 0, z), (0.012, 0.043, 0.127), WHITE, p, rot=(a, 0, 0))
                ball((0.121*s, 0.129, z), (0.022,)*3, YELLOW, p)
    box((0, -5, -0.191), (40, 14, 0.37), (0.39, 0.45, 0.54))
    box((0, -5, -0.234), (45, 20, 0.29), (0.92, 0.67, 0.33))
    box((0, 70, -0.41), (500, 143, 0.39), (0, 0.44, 0.72))
    rng = random.Random(207)
    for _ in range(102):
        box((rng.uniform(-25, 25), rng.uniform(5, 46), -0.21), (rng.uniform(0.4, 2), 0.107, 0.01),
            (0.36, 0.9, 1))
    palm(-4.34, 1.08, 4.69)
    palm(-6.13, 3.9, 3.83)
    for x in (-9, -6, -3):
        ball((x, 26, 0), (3.9, 3.46, 1.52+0.58*cos(x)), GREEN)
        ball((x+1, 24, 6.38+cos(x)), (2.78, 1, 0.68), WHITE)
    # 旅客機の鼻、操縦席のガラス、客席の窓、翼の下のエンジン。
    ball((1.08, 2.69, 2.29), (3.29, 1.69, 1.72), WHITE)
    cone((1.09, 2.69, 2.29), 1.7, 1.7, 12, WHITE, rot=(0, pi/2, 0), n=48)
    ball((-1.11, 2.58, 2.93), (0.92, 1.22, 0.55), GLASS)
    box((0.02, 1.046, 2), (2.16, 0.066, 0.22), TEAL)
    box((6.41, 1.01, 2), (9.28, 0.08, 0.22), TEAL)
    for j in range(9):
        box((2.23+j*0.6, 1.031, 2.81), (0.33, 0.096, 0.43), GLASS, b=0.047)
    box((1.12, 0.973, 2.604), (1.34, 0.23, 2.07), NAVY, b=0.094)
    box((1.12, 0.84, 2.597), (1.19, 0.063, 1.99), INK)
    box((5.4, -1.64, 1.79), (2.37, 7.44, 0.27), WHITE, rot=(0, 0, 0.31))
    cone((2.97, -0.13, 1.04), 0.73, 0.6, 2.86, TEAL, rot=(0, pi/2, 0))
    cone((2.94, -0.13, 1.04), 0.56, 0.56, 0.06, INK, rot=(0, pi/2, 0))
    box((-0.61, 2.34, 0.55), (0.136, 0.16, 1.06), SILVER)
    wheels(link("前輪", pos=(-0.61, 2.34, 0)), 0, -0.1, 0.355, nf, 0)
    for j in range(10):
        h = (j+1)*0.16
        box((-1.92+0.32*j, -0.85+0.074*j, h/2), (0.32, 1.09, h), WHITE)
        box((-1.92+0.32*j, -0.85+0.074*j, h), (0.32, 1.09, 0.026), NAVY)
    box((1.34, 0.272, 1.548), (0.84, 1.66, 0.104), SILVER)
    for j in range(5):
        box((-2.06+0.8*j, -0.37+0.184*j, 0.39+0.4*j), (0.049, 0.049, 0.87), WHITE)
    beam((-2.06, -0.37, 0.81), (1.14, 0.366, 2.41), 0.068, TEAL)


def t07_home(nf):
    wife = guy(80, L(WIFE, top=(0.96, 0.26, 0.29)), [("hold", "happy"), (("hold", "wave"), "blush"), ("hold", "blush")],
               lambda f: int(f>=133)+int(f>=217), nf)
    man = guy(81, TANAKA, [("down", "neutral"), ("cheek", "surprised"), ("hold", "worried"),
                           ("up", "surprised"), ("down", "worried")],
              lambda f: sum(f>=on for on in (75, 94, 135, 173)), nf)
    # 靴と脚を静止させたまま、胴から上だけが折れるポーズを作る。
    import bmesh
    bent = man.children[-1]
    bent.data = bent.data.copy()
    bm = bmesh.new()
    bm.from_mesh(bent.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if any(
        bent.data.materials[f.material_index].name.startswith(("vbot_", "vshoe")) for f in v.link_faces)],
        context='VERTS')
    bm.to_mesh(bent.data)
    bm.free()
    legs = link("踏ん張る", pos=(-0.55, 0.57, 0))
    key(legs, 172, scale=0.0001)
    key(legs, 173, scale=1)
    for s in (-1, 1):
        box((s*0.1, 0, 0.39), (0.17, 0.18, 0.7), TANAKA["bottom"], legs)
        box((s*0.1, -0.03, 0.04), (0.18, 0.26, 0.08), INK, legs)
    box((0, 0, 0.75), (0.38, 0.21, 0.12), TANAKA["bottom"], legs)
    dress(man, sit=False)
    # 腰を支点にする。
    waist = link("がっくり", pos=(-0.55, 0.57, 0.73))
    man.parent = waist
    man.location.z = -0.73
    for f in range(1, nf+1):
        nod = 0.034*sin(f*0.47) if 19<f<71 or 133<f<188 else 0
        key(wife, f, (0.525, 0.55, 0.013+0.061*abs(nod*25)), (nod, 0, pi-0.34+0.28*smooth((f-124)/12)))
        jolt = max(0, sin(pi*min(1, max(0, (f-134)/19))))
        slump = smooth((f-172)/21)
        pitch = 0.16*smooth((f-74)/8)-0.15*smooth((f-90)/8)+0.17*jolt-0.41*slump
        key(waist, f, (-0.55, 0.57, 0.73+0.22*jolt-0.024*slump),
            (pitch+0.014*sin(f/7), 0, pi+0.47-0.44*smooth((f-133)/16)))
    UF.home_set(2.8)
    fill((-1, -1.41, 2.4), (0, 0.56, 1.2), power=107, size=3.2, col=(1, 0.84, 0.7))
    dolly(nf, (0, -3.16, 1.46), (-0.16, -2.72, 1.36), (0, 0.55, 1.29), 31, to=(-0.045, 0.59, 1.19))
    flyer = link("物件のチラシ", parent=wife, pos=(0.085, 0.406, 0.99))
    box(ZERO, (0.56, 0.026, 0.65), WHITE, flyer, 0.009)
    # 紙は妻と同じ +y 向き。
    label("火星の物件", ["火星の家"], (0, 0.017, 0.224), 0.53, 0.163, flyer,
          bg=(162, 15, 6), fg=(255, 255, 255)).rotation_euler.z = pi
    ball((0, 0.021, -0.055), (0.191, 0.012, 0.191), RED, flyer)
    for x, z in [(-0.11, 0), (0.08, 0.04), (-0.064, -0.12), (0.051, -0.074)]:
        ball((x, 0.033, z), (0.041, 0.005, 0.026), (0.37, 0.027, 0.004), flyer)
    for f, h in [(1, 0.76), (19, 1), (32, 1.014), (84, 0.98), (133, 0.98), (149, 1.034), (nf, 0.96)]:
        key(flyer, f, (0.083, 0.407, h), (0.037, 0.054, 0.24 if f<133 else 0.048))
    box((-0.2, 4.46, 1.85), (3.33, 0.061, 1.61), (0.94, 0.245, 0.084))
    for x in (-1.24, 0, 1.15):
        box((x, 4.39, 1.85), (0.053, 0.053, 1.61), (0.24, 0.087, 0.04))
    for j in range(10):
        h = 0.49+0.28*sin(j*1.48)
        box((-1.69+j*0.33, 4.368, 1.05+h/2), (0.33, 0.04, h), NAVY)
    ball((-0.24, 4.39, 1.91), (0.17, 0.03, 0.17), YELLOW)
    box((0, -0.11, 0.013), (2.86, 2.04, 0.02), TEAL)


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


if __name__ == "__main__":
    main()
