"""「もしも文句を言うと口から火が出たら？」全場面の3D（Blender / bpy）。給料版（KY-001）・嘘版・ボーナス版の部品とブロックの人を使う。
ルール：文句を言うと、口から火が出る。大きな文句ほど大きな火。
流れ：月曜の朝の交差点 → 会社のスプリンクラー → 居酒屋の焼き鳥 → 駅のホーム → 国会のヤジ → 消防車が足りない
→ 増税のニュース → 宇宙から見える炎 → がまんで顔がふくらむ → 全員が爆発 → 文句で発電 → 家。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]"""
import importlib.util
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （ほかの版より先に読み込む＝こちらの時間割を使わせる）

_spec = importlib.util.spec_from_file_location("ky_film", os.path.join(HERE, "..", "kyuryo", "film.py"))
KF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(KF)
UF, BF, PF, FJ, C, W, F, SG, bpy = KF.UF, KF.BF, KF.PF, KF.FJ, KF.C, KF.W, KF.F, KF.SG, KF.bpy
from mathutils import Vector  # noqa: E402

FPS = TL.FPS
fr = C.frame_of
cut, fill = FJ.cut, PF.fill
L, actor, person = PF.L, PF.actor, PF.person
smooth, lerp3, track_cam, shake = PF.smooth, PF.lerp3, PF.track_cam, PF.shake
worker, giin, paper_tex, jump_keys = BF.worker, BF.giin, BF.paper_tex, BF.jump_keys
guy, drive, bubble, face_to, bob, flail = UF.guy, UF.drive, UF.bubble, UF.face_to, UF.bob, UF.flail
ASSETS = os.path.join(HERE, "assets")
for _m in (FJ, BF, PF, UF, KF):
    _m.ASSETS = ASSETS
TANAKA, WIFE, BOSS, ELDER = BF.TANAKA, BF.WIFE, KF.BOSS, UF.ELDER
F_ON = fr(TL.T_RULE)
POP_COLS = UF.POP_COLS
MOUTH_STAND, MOUTH_SIT = 1.42, 0.90     # 口の高さ（立ち・座り、足もとから）


# ============================ 火 ============================
_FIRE = {}
BREATHS = []          # 火は最後にまとめて作る（人を作ったあとにする＝速い）


def _fire_mesh(k):
    if k not in _FIRE:
        cols = [((1.0, 0.62, 0.0), 2.4), ((1.0, 0.30, 0.0), 2.2), ((0.95, 0.10, 0.0), 2.0), ((0.60, 0.03, 0.0), 1.8)]
        c, e = cols[k]
        me = SG.ico_mesh().copy()
        me.materials.clear()
        me.materials.append(W.mat(f"fire{k}", (0.08, 0.02, 0.0), 0.9, emit=c, emit_strength=e))     # 地の色は暗く＝光で白っぽくならない
        _FIRE[k] = me
    return _FIRE[k]


def dir_of(facing, up=0.0):
    a = math.radians(facing)
    v = Vector((math.sin(a), math.cos(a), up))
    return v.normalized()


def mouth_of(loc, facing, z=MOUTH_STAND):
    return Vector(loc) + dir_of(facing) * 0.2 + Vector((0, 0, z))


def breath(p, d, f0, dur, power=1.0, seed=0, rate=4):
    """口から火をふく（あとでまとめて作る）。p は口、d は向き（Vector）。dur は秒。"""
    BREATHS.append((Vector(p), Vector(d).normalized(), f0, dur, power, seed, rate))


def flush_breaths(nf):
    n = 0
    for (p, d, f0, dur, power, seed, rate) in BREATHS:
        r = random.Random(seed)
        f1 = f0 + int(dur * FPS)
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        upv = side.cross(d).normalized()
        for fs in range(f0, min(f1, nf + 1), 2):
            for j in range(rate):
                life = r.randint(12, 20)
                if fs + 2 > nf + 1:
                    continue
                n += 1
                k = min(3, int(r.random() ** 1.3 * 4))
                e = bpy.data.objects.new(f"fb{n}", None)
                bpy.context.collection.objects.link(e)
                o = bpy.data.objects.new(f"fbm{n}", _fire_mesh(k))
                bpy.context.collection.objects.link(o)
                o.parent = e
                o.visible_shadow = False
                sp = (3.0 + 2.0 * r.random()) * power ** 0.6
                spread = Vector(side * r.gauss(0, 0.22) + upv * r.gauss(0, 0.22))
                e.location = (0, 0, -80)
                e.scale = (1e-4,) * 3
                e.keyframe_insert("location", frame=max(1, fs - 1))
                e.keyframe_insert("scale", frame=max(1, fs - 1))
                for f in range(fs, min(nf + 2, fs + life + 1), 2):
                    t = (f - fs) / FPS
                    u = (f - fs) / life
                    q = p + (d + spread * (0.6 + u)) * sp * t * (1 - 0.35 * u) + Vector((0, 0, 0.9 * t * t * power ** 0.5))
                    s = (0.03 + 0.17 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.7) * power ** 0.75 * (1.0 + 0.5 * u)
                    if u >= 0.98:
                        s = 1e-4
                    e.location = q
                    e.scale = (s,) * 3
                    e.keyframe_insert("location", frame=f)
                    e.keyframe_insert("scale", frame=f)
                e.scale = (1e-4,) * 3
                e.keyframe_insert("scale", frame=min(nf + 1, fs + life + 1))
        # 火の明かり
        bpy.ops.object.light_add(type='POINT', location=tuple(p + d * 0.8 * power))
        lt = bpy.context.object
        lt.data.color = (1.0, 0.55, 0.2)
        lt.data.shadow_soft_size = 0.5
        for f, en in ((1, 0), (max(1, f0 - 1), 0), (f0 + 2, 220 * power), (max(f0 + 3, f1 - 2), 220 * power), (f1 + 6, 0)):
            lt.data.energy = en
            lt.data.keyframe_insert("energy", frame=f)
    BREATHS.clear()


def say_fire(loc, facing, text, f_say, f_fire, dur, cam, power=1.0, seed=0, h=0.45, col=None, z=MOUTH_STAND, up=0.0, nf=0,
             f_off=None):
    """文句を言う → 火をふく。"""
    if text:
        bubble(text, lambda f: (loc[0], loc[1], loc[2] + z + 0.85), f_say, f_off or (f_fire + int(dur * FPS) + 10), cam, h=h, nf=nf,
               col=col or POP_COLS[seed % len(POP_COLS)])
    breath(mouth_of(loc, facing, z), dir_of(facing, up), f_fire, dur, power, seed)


def drops(nf, area, top=3.0, n=300, seed=1, f_from=1, sp=(4.0, 6.0), col=(0.55, 0.78, 1.0), size=(0.012, 0.012, 0.09)):
    """水のしずく（スプリンクラー・放水）が降る。"""
    me = bpy.data.meshes.new(f"drop{seed}")
    w, h_, d_ = size
    me.from_pydata([(-w, -h_, -d_), (w, -h_, -d_), (w, h_, -d_), (-w, h_, -d_), (-w, -h_, d_), (w, -h_, d_), (w, h_, d_), (-w, h_, d_)], [],
                   [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(W.mat("water_drop", col, 0.1, emit=col, emit_strength=1.2))
    r = random.Random(seed)
    for k in range(n):
        e = bpy.data.objects.new(f"dr{seed}_{k}", None)
        bpy.context.collection.objects.link(e)
        o = bpy.data.objects.new(f"drm{seed}_{k}", me)
        bpy.context.collection.objects.link(o)
        o.parent = e
        o.visible_shadow = False
        x, y, z0 = r.uniform(*area[0]), r.uniform(*area[1]), r.uniform(0, top)
        v = r.uniform(*sp)
        e.location = (x, y, -60)
        e.keyframe_insert("location", frame=max(1, f_from - 1))
        for f in range(f_from, nf + 2, 2):
            t = (f - f_from) / FPS
            e.location = (x, y, (z0 - v * t) % top)
            e.keyframe_insert("location", frame=f)


def fire_truck(x, y, rz, name):
    root = BF.car(x, y, rz, (0.85, 0.08, 0.08), name)
    W.box((0, 0.3, 1.25), (0.2, 3.4, 0.12), W.mat("ladder", (0.85, 0.85, 0.85), 0.4), bevel=0).parent = root
    W.box((0, 0.3, 1.05), (1.2, 1.0, 0.2), W.mat("ladder_base", (0.7, 0.7, 0.72), 0.4), bevel=0).parent = root
    for k, sx in enumerate((-0.4, 0.4)):
        lb = W.box((sx, -1.2, 1.05), (0.35, 0.2, 0.12), W.mat(f"siren{k}", (1, 0.1, 0.1) if k == 0 else (1, 0.5, 0.1), 0.3,
                                                              emit=(1, 0.1, 0.05), emit_strength=8.0), bevel=0.02)
        lb.parent = root
    return root


# ============================ 冒頭：月曜の朝の交差点 → 文句で火 ============================
GRUMBLES = ["また\n月曜か", "眠い…", "会社\n行きたくない", "電車\nおそい", "給料\n安い", "雨かよ", "部長\nうるさい", "腰が\n痛い",
            "疲れた…", "帰りたい", "やる気\nでない", "満員\nいやだ", "また\n残業か", "休みたい"]


def bright_day():
    FJ.sky(lo=(0.85, 0.93, 1.0), hi=(0.28, 0.56, 1.0), strength=1.1)
    FJ.sun(58, -25, 6.2, (1.0, 0.97, 0.90))
    C.EXPOSURE += 0.45


def h00_open(nf):
    bright_day()
    PF.crossing_set(seed=3)
    r = random.Random(200)
    cam_end = (0.9, -2.4, 1.6)
    # 歩く人たち（不機嫌）
    near = []
    for k in range(60):
        x0, y0 = r.uniform(-8, 8), r.uniform(-4, 14)
        if abs(x0) < 1.3 and y0 < -1:
            x0 += 2.6
        dd = r.choice([-1, 1])
        sp = r.uniform(0.7, 1.1)
        way = [(1, x0, y0), (nf, x0 + r.uniform(-0.6, 0.6), y0 + dd * sp * nf / FPS)]
        a = actor(400 + k, worker(r, r.choice(["worried", "angry", "neutral"])), way, nf, period=8)
        if abs(x0) < 6 and -2 < y0 < 8:
            near.append((a, way))
    # 文句のふきだし（色とりどり）
    for k, (a, way) in enumerate(near[:10]):
        f0 = 3 + k * 7

        def pos(f, way=way):
            u = (f - 1) / (nf - 1)
            return (way[0][1] + (way[1][1] - way[0][1]) * u, way[0][2] + (way[1][2] - way[0][2]) * u, 2.45)
        bubble(GRUMBLES[k % len(GRUMBLES)], pos, f0, min(F_ON - 2, f0 + 26), (0.0, -6.0, 3.0), h=0.7, nf=nf, col=POP_COLS[k % 6])
    # 手前の田中さん：「あーあ、また月曜か」→ 口から大きな火
    tp = (0.0, 0.4, 0.0)
    tg = guy(450, L(TANAKA, face="worried"), [("down", "worried"), ("down", "surprised"), ("up", "surprised")],
             lambda f: 0 if f < F_ON else (1 if f < F_ON + 30 else 2), nf)
    drive(tg, lambda f: tp, nf, 235, every=nf)
    bubble("あーあ\nまた月曜か", lambda f: (tp[0] + 0.3, tp[1], 2.4), fr(1.3), F_ON + 6, cam_end, h=0.45, nf=nf, col=POP_COLS[1])
    breath(mouth_of(tp, 235), dir_of(235, 0.1), F_ON, 1.6, power=3.0, seed=201, rate=6)
    # まわりも次々に
    for k, (a, way) in enumerate(near[:10]):
        fz = F_ON + 10 + k * 5
        u = (fz - 1) / (nf - 1)
        p = (way[0][1] + (way[1][1] - way[0][1]) * u, way[0][2] + (way[1][2] - way[0][2]) * u, 0)
        fc = r.uniform(0, 360)
        breath(mouth_of(p, fc), dir_of(fc, 0.15), fz, 0.8, power=r.uniform(0.7, 1.2), seed=210 + k, rate=2)
    def cam_in(f):
        u = min(1.0, f / F_ON)
        p = lerp3((-5.0, -22.0, 16.0), cam_end, smooth(u) * 0.8 + 0.2 * u)
        return (p[0] + 2.0 * math.sin(2 * math.pi * u) * (1 - u), p[1], p[2])
    c = track_cam(lambda f: cam_in(f) if f <= F_ON else lerp3(cam_end, (2.4, -3.6, 1.5), smooth((f - F_ON) / 40)),
                  lambda f: lerp3((0.0, 10.0, 3.0), (0.0, 0.4, 1.5), smooth(f / F_ON)) if f <= F_ON
                  else lerp3((0.0, 0.4, 1.5), (-1.6, -0.6, 1.6), smooth((f - F_ON) / 30)), 1, nf, 20)
    shake(c, 1, F_ON - 1, 0.8, seed=200)
    shake(c, F_ON, F_ON + 16, 2.4, seed=201)
    fill((0.0, -6.0, 6.0), (0, 2.0, 2.0), power=700, size=8)
    fill((0.0, -18.0, 14.0), (0, 2.0, 0.0), power=2500, size=12)
    return nf


# ============================ 1) 同じ瞬間：小さな文句は小さな火、大きな文句は大きな火 ============================
def h01_rule(nf):
    bright_day()
    PF.crossing_set(seed=3)
    r = random.Random(220)
    cam = (2.2, -4.0, 1.6)
    p1, p2 = (-1.2, 1.5, 0), (1.4, 2.4, 0)
    person(p1, 120, seed=460, look=worker(r, "worried"), arms="down")
    person(p2, 240, seed=461, look=worker(r, "angry"), arms="up")
    say_fire(p1, 120, "電車\nおそいな…", 10, 34, 0.7, cam, power=0.6, seed=221, nf=nf)
    say_fire(p2, 240, "ふざけるな！", 70, 92, 1.4, cam, power=2.0, seed=222, nf=nf, h=0.5, up=0.1)
    for k in range(30):
        x, y = r.uniform(-7, 7), r.uniform(-1, 12)
        if abs(x) < 2.6 and y < 4:
            continue
        person((x, y, 0), face_to((x, y), (0, 2)), seed=470 + k, look=worker(r, r.choice(["surprised", "worried"])),
               arms=r.choice(["down", "head", "cheek"]))
    track_cam(lambda f: lerp3(cam, (1.6, -3.4, 1.5), smooth(f / nf)), lambda f: lerp3((-0.6, 1.5, 1.4), (0.6, 2.2, 1.6), smooth(f / nf)),
              1, nf, 22)
    fill((0.0, -3.0, 4.0), (0, 2.0, 1.5), power=500, size=6)
    return nf


# ============================ 2) 会社：部長の文句 → スプリンクラー ============================
def h02_office(nf):
    BF.office(seed=7)
    BF.boss_desk(0.0, 7.2)
    r = random.Random(230)
    cam = (2.5, -1.5, 1.7)
    bp = (0.0, 7.9, 0)
    person(bp, 180, seed=480, look=BOSS | {"face": "shout"}, arms="up")
    wp = (0.3, 5.9, 0)
    person(wp, 0, seed=481, look=worker(r, "surprised"), arms="hold")
    say_fire(bp, 185, "なんだ\nこの資料は！", 8, 28, 1.5, cam, power=1.6, seed=231, nf=nf, h=0.5, up=-0.15)
    # 書類が舞い上がる
    pm = W.mat("papers", (0.97, 0.97, 0.95), 0.8)
    for k in range(40):
        o = UF._flake(f"pap{k}", (0.21, 0.297, 0.002), pm)
        o.location = (0.3, 6.1, -50)
        o.keyframe_insert("location", frame=33)
        th, v = r.uniform(0, 2 * math.pi), r.uniform(1.0, 2.5)
        for f in range(34, nf + 2, 2):
            t = (f - 34) / FPS
            o.location = (0.3 + math.cos(th) * v * t, 6.1 + math.sin(th) * v * t * 0.5, max(0.01, 1.3 + 1.8 * t - 1.2 * t * t))
            o.rotation_euler = (4 * t + th, 3 * t, th)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    # 机の社員も、ぶつぶつ文句 → 小さな火
    small = ["また\n残業…", "聞いてない", "無理です", "ムカつく"]
    for k, (dx, dy) in enumerate(BF.DESKS[:8]):
        p = (dx, dy - 0.7, 0)
        fc = face_to((dx, dy), cam) + r.uniform(-30, 30)
        person(p, fc, seed=490 + k, look=worker(r, r.choice(["angry", "worried"])), arms="down")
        if k < 4:
            say_fire(p, fc, small[k], 40 + k * 18, 52 + k * 18, 0.6, cam, power=0.6, seed=240 + k, nf=nf, h=0.36)
    # スプリンクラーの水
    drops(nf, ((-8, 8), (0, 9)), top=3.0, n=450, seed=241, f_from=fr(2.0))
    W.camera(cam, (0.0, 6.0, 1.4), lens=22)
    fill((1.0, 1.0, 2.5), (0, 6.0, 1.4), power=200, size=4)
    return nf


# ============================ 3) その夜：居酒屋の焼き鳥 ============================
def izakaya():
    FJ.room((0.98, 0.82, 0.62), 0.7)
    W.box((0, 2, -0.05), (12, 12, 0.1), W.mat("iz_floor", (0.40, 0.28, 0.18), 0.7), bevel=0)
    W.box((0, 4.2, 1.5), (12, 0.2, 3.0), W.mat("iz_wall", (0.72, 0.55, 0.36), 0.8), bevel=0)
    for sx in (-1, 1):
        W.box((sx * 3.6, 2, 1.5), (0.2, 12, 3.0), W.mat("iz_wall", (0.72, 0.55, 0.36), 0.8), bevel=0)
    W.box((0, 2, 2.9), (12, 12, 0.1), W.mat("iz_ceil", (0.35, 0.24, 0.15), 0.8), bevel=0)
    menu = [("焼き鳥", (40, 30, 20)), ("ビール", (180, 30, 30)), ("枝豆", (40, 100, 40)), ("ハイボール", (40, 60, 140)), ("からあげ", (150, 80, 20))]
    for k, (txt, col) in enumerate(menu):
        p = paper_tex(f"menu{k}.png", [(txt, 110, col)], size=(700, 260), bg=(250, 244, 225))
        PF.sign((-2.4 + 1.2 * k, 4.08, 2.25), 1.0, 0.37, p, f"menu{k}")
    lm = W.mat("chochin", (1.0, 0.25, 0.15), 0.5, emit=(1.0, 0.30, 0.15), emit_strength=4.0)
    for k in range(6):
        x = -2.5 + k
        F._cyl(0.17, 0.17, 0.42, (x, 3.4, 2.4), lm, verts=12)
        C.point_light((x, 3.2, 2.3), 25, (1.0, 0.5, 0.3), 0.2)
    wood = W.mat("iz_table", (0.55, 0.36, 0.20), 0.6)
    W.box((0, 1.6, 0.72), (1.6, 1.0, 0.06), wood, bevel=0.01)
    W.box((0, 1.6, 0.35), (1.4, 0.8, 0.68), W.mat("iz_table_leg", (0.40, 0.26, 0.15), 0.7), bevel=0)
    # 焼き台と焼き鳥・ジョッキ
    W.box((0, 1.6, 0.8), (0.7, 0.3, 0.1), W.mat("grill", (0.12, 0.12, 0.12), 0.6), bevel=0.01)
    W.box((0, 1.6, 0.86), (0.6, 0.22, 0.02), W.mat("coal", (0.9, 0.25, 0.05), 0.5, emit=(1.0, 0.3, 0.05), emit_strength=3.0), bevel=0)
    meat = W.mat("yakitori", (0.55, 0.30, 0.12), 0.6)
    for k in range(6):
        x = -0.25 + 0.1 * k
        W.box((x, 1.6, 0.9), (0.012, 0.42, 0.012), W.mat("skewer", (0.85, 0.75, 0.55), 0.7), bevel=0)
        for j in range(3):
            W.box((x, 1.52 + 0.07 * j, 0.91), (0.05, 0.05, 0.04), meat, bevel=0.008)
    for k, (x, y) in enumerate(((-0.55, 1.25), (0.55, 1.25), (-0.55, 1.95), (0.55, 1.95))):
        F._cyl(0.06, 0.06, 0.16, (x, y, 0.83), W.mat("beer", (0.95, 0.70, 0.15), 0.2, emit=(0.9, 0.6, 0.1), emit_strength=0.4), verts=10)
        F._cyl(0.062, 0.062, 0.04, (x, y, 0.93), W.mat("foam", (0.98, 0.98, 0.95), 0.5), verts=10)
    for x, y in ((-0.5, 0.75), (0.5, 0.75), (-0.5, 2.45), (0.5, 2.45)):
        F._cyl(0.18, 0.18, 0.45, (x, y, 0.225), W.mat("stool", (0.30, 0.18, 0.10), 0.6), verts=10)


def h03_izakaya(nf):
    izakaya()
    r = random.Random(250)
    cam = (1.9, -0.6, 1.55)
    seats = [((-0.5, 0.75, 0.27), 0), ((0.5, 0.75, 0.27), 0), ((-0.5, 2.45, 0.27), 180), ((0.5, 2.45, 0.27), 180)]
    lines = ["部長が\nさぁ…", "やって\nられん！", "給料\n安すぎ！", "もう\n辞める！"]
    looks = [L(TANAKA, face="angry"), worker(r, "shout", red=True), worker(r, "angry", red=True), worker(r, "shout", red=True)]
    for k, ((x, y, z), fc) in enumerate(seats):
        person((x, y, z), fc, seed=500 + k, pose="sit", look=looks[k], arms="down")
        f0 = 8 + k * 34
        tgt = Vector((0.0, 1.6, 0.92))
        m = mouth_of((x, y, z), fc, MOUTH_SIT)
        d = (tgt - m).normalized()
        bubble(lines[k], lambda f, x=x, y=y: (x, y, 2.0), f0, f0 + 40, cam, h=0.32, nf=nf, col=POP_COLS[k])
        breath(m, d, f0 + 14, 0.8, power=0.55, seed=251 + k, rate=3)
    W.camera(cam, (0.0, 1.6, 0.95), lens=24)
    c = bpy.context.scene.camera
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (1.9 - 0.4 * u, -0.6 + 0.3 * u, 1.55 - 0.1 * u)
        W.aim(c, Vector((0.0, 1.6, 0.95)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    c["keep"] = 1
    fill((1.2, 0.0, 2.0), (0, 1.6, 1.0), power=60, col=(1.0, 0.8, 0.6))
    return nf


# ============================ 4) 次の日の朝：駅のホームが火の海 ============================
def h04_station(nf):
    FJ.day(elev=30, az=75, strength=5.0)
    SG.station_set()
    r = random.Random(260)
    p = paper_tex("delay.png", [("遅延", 180, (255, 60, 40)), ("約60分", 150, (255, 200, 40))], size=(900, 520), bg=(20, 20, 30))
    PF.sign((-4.5, 9.0, 3.2), 2.4, 1.4, p, "delay_board", rot_z=0, emit=2.0)
    W.box((-4.5, 9.12, 3.2), (2.6, 0.15, 1.6), W.mat("board_frame", (0.1, 0.1, 0.1), 0.4), bevel=0)
    cam = (-1.4, -3.4, 2.9)
    shouts = ["またかよ！", "会社に\n遅れる！", "ふざけるな！", "金かえせ！"]
    spots = []
    for k in range(40):
        x, y = r.uniform(-8.5, -2.6), r.uniform(0, 18)
        spots.append((x, y))
    spots.sort(key=lambda q: q[1])
    for k, (x, y) in enumerate(spots):
        fc = 90 + r.uniform(-25, 25)
        lk = worker(r, r.choice(["angry", "shout"]), red=r.random() < 0.4)
        person((x, y, 1.2), fc, seed=520 + k, look=lk, arms=r.choice(["up", "down"]), alt="up", nf=nf, period=r.choice([7, 9]))
        f0 = 30 + r.randint(0, 50)
        breath(mouth_of((x, y, 1.2), fc), dir_of(fc, 0.05), f0, r.uniform(0.8, 1.4), power=r.uniform(0.8, 1.4), seed=600 + k, rate=2)
        if k < 4:
            bubble(shouts[k], lambda f, x=x, y=y: (x, y, 3.65), 14 + k * 8, f0 + 30, cam, h=0.45, nf=nf, col=POP_COLS[k])
    W.camera(cam, (-4.0, 7.0, 2.4), lens=24)
    fill((-2.0, -2.0, 4.0), (-5.0, 6.0, 2.0), power=300, size=5)
    return nf


# ============================ 5) 国会：ヤジで火の海 → 議員の特大の文句 ============================
def h05_diet(nf):
    spots = UF.chamber()
    r = random.Random(270)
    cam = (2.6, 1.2, 2.4)
    sp = (0.0, 6.05, 0.0)
    f_big = fr(4.5)
    g = guy(540, ELDER, [("down", "worried"), ("up", "angry"), ("up", "shout")],
            lambda f: 0 if f < fr(3.6) else (1 if f < f_big else 2), nf)
    drive(g, lambda f: sp, nf, 180, every=nf)
    bubble("記憶に\nございません", lambda f: (0.5, 6.05, 2.3), 10, 60, cam, h=0.42, nf=nf)
    bubble("国民の文句が\nうるさい！", lambda f: (0.6, 6.05, 2.4), fr(4.0), nf + 1, cam, h=0.5, nf=nf, col=(255, 236, 236))
    chosen = [s for s in spots if s[3] <= 3 and 1.0 < abs(s[0]) < 6.0]
    chosen.sort(key=lambda s: (s[3], abs(s[0])))
    yaji = ["ちゃんと\n答えろ！", "税金\nかえせ！", "うそだ！", "やめろ！"]
    for k, (x, y, z, row) in enumerate(chosen[:30]):
        fc = face_to((x, y), (0, 6.0))
        person((x, y, z), fc, seed=550 + k, look=giin(r, "shout"), arms="up", alt="wave", nf=nf, period=r.choice([6, 7, 8]))
        f0 = 40 + r.randint(0, 40)
        tgt = Vector((0, 6.05, 1.5))
        m = mouth_of((x, y, z), fc)
        breath(m, (tgt - m).normalized(), f0, 0.9, power=0.9, seed=700 + k, rate=2)
        if k < 4:
            bubble(yaji[k], lambda f, x=x, y=y, z=z: (x, y, z + 2.3), 30 + k * 6, f0 + 30, cam, h=0.5, nf=nf, col=POP_COLS[k + 1])
    # 特大の火（議席へ）
    breath(mouth_of(sp, 180), dir_of(180, 0.12), f_big, 2.0, power=4.0, seed=730, rate=5)
    c = track_cam(lambda f: lerp3(cam, (1.8, 2.6, 2.0), smooth(f / f_big)), lambda f: (0.0, 6.0, 1.8), 1, f_big - 1, 22)
    shake(c, 1, f_big - 1, 0.4, seed=271)
    cut(f_big, (5.5, 6.8, 2.8), (-0.5, 3.0, 1.6), lens=22, orbit=4, push=0.1)
    fill((0.5, 3.0, 3.5), (0, 6.0, 1.8), power=180, size=3)
    return nf


# ============================ 6) 消防車が足りない ============================
def h06_fire(nf):
    bright_day()
    PF.crossing_set(seed=3)
    r = random.Random(280)
    cam = (3.0, -7.0, 2.2)
    trucks = [fire_truck(-4.0, 2.0, 15, "ft0"), fire_truck(4.5, 6.0, -30, "ft1"), fire_truck(-6.5, 11.0, 80, "ft2")]
    for k, tr in enumerate(trucks):
        for f in range(1, nf + 2, 4):
            tr.location.z = 0.02 * math.sin(f / 3 + k)
            tr.keyframe_insert("location", frame=f)
    # 消防士（放水）
    for k, (x, y, fc) in enumerate(((-2.5, 3.0, 40), (2.8, 6.5, -60), (-4.8, 9.0, 120))):
        person((x, y, 0), fc, seed=620 + k, look={"top": (0.15, 0.18, 0.25), "bottom": (0.15, 0.18, 0.25), "face": "worried"}, arms="hold")
        d = dir_of(fc, 0.3)
        drops_jet((x, y, 1.1), d, nf, seed=630 + k)
    # 文句を言いながら火をふく人たち
    for k in range(26):
        x, y = r.uniform(-8, 8), r.uniform(-2, 14)
        if abs(x) < 1.5 and y < 1:
            continue
        fc = r.uniform(0, 360)
        lk = worker(r, r.choice(["angry", "shout"]), red=r.random() < 0.4)
        person((x, y, 0), fc, seed=640 + k, look=lk, arms=r.choice(["up", "down"]), alt="up", nf=nf, period=r.choice([7, 9]))
        f0 = r.randint(1, nf - 30)
        breath(mouth_of((x, y, 0), fc), dir_of(fc, 0.1), f0, r.uniform(0.6, 1.2), power=r.uniform(0.7, 1.3), seed=660 + k, rate=2)
    bubble("119番が\n鳴りやまない！", lambda f: (-2.5, 3.0, 2.4), 20, nf + 1, cam, h=0.55, nf=nf, col=POP_COLS[2])
    track_cam(lambda f: lerp3(cam, (1.8, -6.0, 2.0), smooth(f / nf)), lambda f: lerp3((0, 4.0, 1.5), (0, 6.0, 1.8), smooth(f / nf)), 1, nf, 22)
    fill((0.0, -5.0, 5.0), (0, 4.0, 1.5), power=500, size=6)
    return nf


def drops_jet(p, d, nf, seed=1, n=80):
    """ホースの放水（白い水の玉が弧をえがいて飛ぶ）。"""
    me = SG.ico_mesh().copy()
    me.materials.clear()
    me.materials.append(W.mat("jet_water", (0.75, 0.88, 1.0), 0.1, emit=(0.75, 0.88, 1.0), emit_strength=1.5))
    r = random.Random(seed)
    for k in range(n):
        e = bpy.data.objects.new(f"jet{seed}_{k}", None)
        bpy.context.collection.objects.link(e)
        o = bpy.data.objects.new(f"jetm{seed}_{k}", me)
        bpy.context.collection.objects.link(o)
        o.parent = e
        o.visible_shadow = False
        ph = r.uniform(0, 1)
        v = r.uniform(7, 9)
        s = r.uniform(0.05, 0.09)
        e.scale = (s,) * 3
        for f in range(1, nf + 2, 2):
            t = ((f / FPS) + ph) % 1.0
            q = Vector(p) + Vector(d) * v * t + Vector((r.gauss(0, 0.03), r.gauss(0, 0.03), -4.9 * t * t))
            e.location = q
            e.keyframe_insert("location", frame=f)


# ============================ 7) 1か月後：増税のニュース → 日本中が火 ============================
def h07_news(nf):
    bright_day()
    PF.crossing_set(seed=3)
    r = random.Random(290)
    p = paper_tex("tax_news.png", [("速報", 120, (255, 230, 60)), ("消費税", 120, (255, 255, 255)), ("20%に", 170, (255, 90, 80))],
                  size=(1200, 700), bg=(150, 15, 20))
    KF.big_screen(p, "tax_screen")
    for k in range(60):
        x, y = r.uniform(-9, 9), r.uniform(-4, 14)
        fc = 180 + r.uniform(-40, 40)
        lk = worker(r, r.choice(["angry", "shout"]), red=r.random() < 0.5)
        person((x, y, 0), fc, seed=680 + k, look=lk, arms="up", alt=("up", "up"), nf=nf, period=r.choice([7, 8]))
        breath(mouth_of((x, y, 0), fc), dir_of(fc, 1.6), 20 + r.randint(0, 20), 1.6, power=r.uniform(1.0, 1.6), seed=760 + k, rate=2)
    track_cam(lambda f: lerp3((0.0, -9.0, 1.6), (0.0, -12.0, 4.0), smooth(f / nf)),
              lambda f: lerp3((0.0, 20.0, 10.0), (0.0, 10.0, 12.0), smooth(f / nf)), 1, nf, 20)
    fill((0.0, -6.0, 6.0), (0, 4.0, 2.0), power=500, size=6)
    return nf


# ============================ 8) 宇宙から見える炎 ============================
def h08_space(nf):
    UF.space_set(earth_z=-960.0)
    # 地球の表面（日本のあたり）から上へのびる炎の柱
    eloc = Vector((0, 0, -960.0))
    d = Vector((0.06, 0.32, 1.0)).normalized()
    root = eloc + d * 901.0
    cols = [(0.95, 0.12, 0.0), (1.0, 0.45, 0.02), (1.0, 0.85, 0.2)]
    for k, c in enumerate(cols):
        h = 420.0 - 70 * k
        o = F._cyl(38.0 - 11 * k, 6.0, h, tuple(root + d * (h / 2)), W.mat(f"pillar{k}", c, 0.5, emit=c, emit_strength=2.6 - 0.4 * k),
                   rot=d.to_track_quat('Z', 'Y').to_euler(), verts=24)
        for f, s in ((1, 0.05), (int(nf * 0.5), 1.0), (nf, 1.15)):
            o.scale = (1, 1, s)
            o.keyframe_insert("scale", frame=f)
    # 炎のまわりの火の粉
    r = random.Random(300)
    for k in range(80):
        p = root + d * r.uniform(10, 380) + Vector((r.gauss(0, 30), r.gauss(0, 30), 0))
        breath(p, d, r.randint(1, nf - 20), 0.6, power=40.0, seed=800 + k, rate=1)
    C.point_light(tuple(root + d * 120), 3_000_000, (1.0, 0.45, 0.1), 60.0)
    cam = tuple(root + Vector((520.0, -480.0, 330.0)))
    track_cam(lambda f: lerp3(cam, tuple(root + Vector((420.0, -400.0, 300.0))), smooth(f / nf)),
              lambda f: tuple(root + d * (140 + 60 * smooth(f / nf))), 1, nf, 24)
    return nf


# ============================ 9) 1週間後：がまんすると顔がふくらむ ============================
def h09_gaman(nf):
    bright_day()
    PF.crossing_set(seed=3)
    r = random.Random(310)
    cam = (1.5, -5.5, 1.8)
    for k in range(34):
        x, y = r.uniform(-6, 6), r.uniform(-1, 12)
        if abs(x) < 1.2 and y < 1.5:
            continue
        g = guy(820 + k, worker(r, "worried", red=True), [("down", "worried"), ("head", "worried")], lambda f, p=r.choice([20, 30]): (f // p) % 2, nf)
        s0, s1 = 1.0, r.uniform(1.4, 1.9)
        fu = r.randint(10, 80)
        ph = r.uniform(0, 6.3)
        fc = face_to((x, y), cam) + r.uniform(-40, 40)

        def p(f, x=x, y=y, fu=fu, ph=ph):
            u = smooth((f - fu) / 90)
            return (x, y, 3.0 * u * u + bob(f, ph, 0.06) * u)
        drive(g, p, nf, fc, wob=0.1, ph=ph)
        for f in range(1, nf + 2, 4):
            u = smooth((f - fu) / 90)
            s = s0 + (s1 - s0) * u + 0.03 * math.sin(f / 3 + ph) * u
            g.scale = (s, s, s * 0.95)
            g.keyframe_insert("scale", frame=f)
    tp = (0.0, 1.0, 0.0)
    tg = guy(870, L(TANAKA, face="worried", skin=BF.RED_SKIN), [("down", "worried"), ("head", "worried")], lambda f: (f // 25) % 2, nf)
    drive(tg, lambda f: tp, nf, 200, every=nf)
    for f in range(1, nf + 2, 4):
        s = 1.0 + 0.5 * smooth(f / nf) + 0.03 * math.sin(f / 2)
        tg.scale = (s, s, s)
        tg.keyframe_insert("scale", frame=f)
    bubble("…………", lambda f: (0.3, 1.0, 2.3 + 0.9 * smooth(f / nf)), 20, nf + 1, cam, h=0.35, nf=nf, key="gaman_dots")
    track_cam(lambda f: lerp3(cam, (1.2, -4.8, 2.4), smooth(f / nf)), lambda f: lerp3((0, 2.0, 1.6), (0, 4.0, 3.2), smooth(f / nf)), 1, nf, 22)
    fill((0.0, -4.0, 4.0), (0, 2.0, 1.5), power=500, size=6)
    return nf


# ============================ 10) その日の夕方：社長のひとことで全員が爆発 ============================
def h10_boom(nf):
    BF.office(seed=7)
    r = random.Random(320)
    cam = (7.5, 7.5, 2.6)
    bp = (0.0, 8.2, 0)
    person(bp, 180, seed=880, look=BOSS | {"face": "happy"}, arms="wave")
    bubble("今年の\nボーナスは なし", lambda f: (0.3, 8.2, 2.35), 12, 70, (0.0, 0.0, 2.0), h=0.5, nf=nf, col=POP_COLS[0])
    f_boom = 75
    roots = []
    for k, (dx, dy) in enumerate(BF.DESKS):
        p = (dx + r.uniform(-0.3, 0.3), dy - 0.7, 0)
        fc = face_to(p, bp) + r.uniform(-20, 20)
        g = guy(890 + k, worker(r, "angry", red=True), [("down", "angry"), ("up", "shout")], lambda f: 0 if f < f_boom else 1, nf)
        drive(g, lambda f, p=p: (p[0], p[1], 0.0 if f < f_boom else 0.35 * abs(math.sin((f - f_boom) / 6))), nf, fc)
        for f in range(1, nf + 2, 4):
            s = 1.0 + 0.4 * smooth((f - 1) / f_boom) if f < f_boom else 1.0 + 0.4 * math.exp(-(f - f_boom) / 8)
            g.scale = (s,) * 3
            g.keyframe_insert("scale", frame=f)
        roots.append((p, fc))
    for k, (p, fc) in enumerate(roots):
        breath(mouth_of(p, fc), dir_of(fc, 0.6), f_boom + r.randint(0, 4), 2.2, power=1.6, seed=910 + k, rate=3)
    # 大きな火の玉
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0, 4.5, 1.5))
    fb = bpy.context.object
    fb.data.materials.append(W.mat("fireball", (1.0, 0.6, 0.15), 0.5, emit=(1.0, 0.55, 0.12), emit_strength=8.0))
    for f, s in ((1, 1e-4), (f_boom + 2, 1e-4), (f_boom + 10, 3.0), (f_boom + 24, 1e-4)):
        fb.scale = (s, s, s * 0.6)
        fb.keyframe_insert("scale", frame=f)
    c = track_cam(lambda f: lerp3(cam, (8.5, 6.0, 3.0), smooth(f / nf)), lambda f: lerp3((0.0, 6.0, 1.6), (0.0, 4.5, 2.0), smooth(f / nf)), 1, nf, 20)
    shake(c, f_boom, f_boom + 30, 3.0, seed=321)
    fill((0.0, 8.0, 2.5), (0, 3.0, 1.4), power=200, size=4)
    return nf


# ============================ 11) 3か月後：文句で発電 ============================
def h11_power(nf):
    FJ.room((0.92, 0.94, 0.98), 1.0)
    W.box((0, 4, -0.05), (30, 30, 0.1), W.mat("plant_floor", (0.55, 0.58, 0.62), 0.6), bevel=0)
    W.box((0, 14, 5), (30, 0.3, 10), W.mat("plant_wall", (0.80, 0.84, 0.88), 0.8), bevel=0)
    p = paper_tex("hatsuden.png", [("文句発電所", 150, (255, 255, 255)), ("電気代 0円", 130, (255, 230, 60))], size=(1300, 520), bg=(30, 120, 60))
    PF.sign((0, 13.8, 6.5), 9.0, 3.6, p, "hatsuden_sign", emit=1.4)
    # 大きなタービン（回る）
    hub = KF.place_root("turbine", (0, 12.5, 3.2))
    bm = W.mat("blade", (0.85, 0.87, 0.90), 0.3)
    for k in range(6):
        a = k * math.pi / 3
        b = W.box((1.4 * math.cos(a), 0, 1.4 * math.sin(a)), (2.4, 0.1, 0.5), bm, rot=(0, -a, 0), bevel=0.05)
        b.parent = hub
    F._cyl(0.5, 0.5, 0.4, (0, 12.5, 3.2), W.mat("hub", (0.3, 0.3, 0.32), 0.4), rot=(math.radians(90), 0, 0), verts=16)
    for f in range(1, nf + 2, 2):
        hub.rotation_euler = (0, 0.35 * f, 0)
        hub.keyframe_insert("rotation_euler", frame=f)
    FJ.set_interp(hub, 'LINEAR')
    # 文句ブース（人がラッパに向かって文句 → 火）
    r = random.Random(330)
    cam = (4.5, -2.0, 2.4)
    lines = ["上司が\nムカつく！", "物価\n高すぎ！", "税金\n高い！", "休みが\nない！", "腰が\n痛い！", "電車\n混みすぎ！"]
    funnel = W.mat("funnel_b", (0.95, 0.75, 0.10), 0.3)
    pipe = W.mat("pipe", (0.55, 0.58, 0.62), 0.3)
    for k in range(6):
        x = -6.0 + 2.4 * k
        y = 5.0
        W.box((x, y + 0.9, 1.0), (1.6, 0.1, 2.0), W.mat("booth", (0.20, 0.45, 0.80), 0.5), bevel=0.02)
        F._cyl(0.08, 0.4, 0.6, (x, y + 0.45, 1.42), funnel, rot=(math.radians(-90), 0, 0), verts=14)
        W.box((x, y + 4.0, 0.3), (0.2, 6.0, 0.2), pipe, bevel=0)
        pp = (x, y - 0.3, 0)
        person(pp, 0, seed=940 + k, look=worker(r, r.choice(["angry", "shout"]), red=r.random() < 0.5), arms="up")
        f0 = 10 + k * 22
        bubble(lines[k], lambda f, x=x, y=y: (x, y - 0.3, 2.4), f0, f0 + 40, cam, h=0.36, nf=nf, col=POP_COLS[k])
        breath(mouth_of(pp, 0), dir_of(0, 0.0), f0 + 8, 1.0, power=0.6, seed=950 + k, rate=2)
        # ゲージ（緑のランプが順に光る）
        lm = W.mat(f"gauge{k}", (0.2, 1.0, 0.3), 0.3, emit=(0.2, 1.0, 0.3), emit_strength=0.0)
        W.box((x, y + 0.84, 1.9), (0.5, 0.05, 0.2), lm, bevel=0)
        nd = lm.node_tree.nodes["Principled BSDF"]
        for f, e in ((1, 0.0), (f0 + 8, 0.0), (f0 + 12, 6.0), (nf, 6.0)):
            nd.inputs["Emission Strength"].default_value = e
            nd.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    track_cam(lambda f: lerp3(cam, (3.0, -1.0, 2.6), smooth(f / nf)), lambda f: lerp3((0, 6.0, 1.6), (0, 9.0, 3.0), smooth(f / nf)), 1, nf, 20)
    fill((2.0, 0.0, 4.0), (0, 6.0, 1.6), power=300, size=6)
    return nf


# ============================ 12) その夜：家（妻の文句と消火器） ============================
def h12_home(nf):
    UF.home_set(2.6)
    cam = (0.3, -1.6, 1.5)
    wpos, tp = (-0.55, 1.45, 0), (0.45, 1.65, 0)
    wf = guy(980, WIFE, [("down", "angry"), ("up", "shout")], lambda f: 0 if f < 30 else 1, nf)
    drive(wf, lambda f: wpos, nf, 110, every=nf)
    tg = guy(981, TANAKA, [("hold", "surprised"), ("hold", "worried")], lambda f: 0 if f < 80 else 1, nf)
    drive(tg, lambda f: tp, nf, 250, every=nf)
    ext = W.box((0.0, 0.3, 1.0), (0.14, 0.14, 0.45), W.mat("extinguisher", (0.85, 0.08, 0.08), 0.3), bevel=0.03)
    ext.parent = tg
    bubble("また\n飲んできたの！", lambda f: (wpos[0] - 0.2, wpos[1], 2.25), 10, 90, cam, h=0.36, nf=nf, col=POP_COLS[2])
    bubble("…すみません", lambda f: (tp[0] + 0.2, tp[1], 2.15), 70, nf + 1, cam, h=0.3, nf=nf)
    breath(mouth_of(wpos, 110), dir_of(110, 0.0), 30, 1.2, power=0.7, seed=982, rate=3)
    # 消火器の白い煙（田中さんから妻のほうへ）
    me = SG.ico_mesh().copy()
    me.materials.clear()
    me.materials.append(W.mat("ext_fog", (0.95, 0.95, 0.97), 0.8, emit=(0.9, 0.9, 0.92), emit_strength=0.6))
    r = random.Random(983)
    src = Vector((0.25, 1.6, 1.0))
    d = (Vector((-0.4, 1.45, 1.3)) - src).normalized()
    for k in range(70):
        e = bpy.data.objects.new(f"fog{k}", None)
        bpy.context.collection.objects.link(e)
        o = bpy.data.objects.new(f"fogm{k}", me)
        bpy.context.collection.objects.link(o)
        o.parent = e
        f0 = 60 + int(k * 1.3)
        e.location = (0, 0, -60)
        e.scale = (1e-4,) * 3
        e.keyframe_insert("location", frame=f0 - 1)
        e.keyframe_insert("scale", frame=f0 - 1)
        sp = Vector((r.gauss(0, 0.2), r.gauss(0, 0.2), r.gauss(0, 0.2)))
        for f in range(f0, min(nf + 2, f0 + 30), 2):
            t = (f - f0) / FPS
            e.location = src + (d + sp) * 2.0 * t
            e.scale = (0.05 + 0.25 * t,) * 3
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert("scale", frame=f)
    c = W.camera(cam, (0.0, 1.6, 1.4), lens=24)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (0.3 - 0.1 * u, -1.6 + 0.4 * u, 1.5)
        W.aim(c, Vector((0.0, 1.6, 1.4)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    fill((0.4, -0.6, 2.2), (0, 1.6, 1.4), power=80, col=(1.0, 0.88, 0.72))
    return nf


SCENES = {k: v for k, v in globals().items() if callable(v) and k[:1] == "h" and k[1:3].isdigit() and "_" in k}

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    W.reset()
    nf = TL.shot(name)["frames"]
    SCENES[name](nf)
    flush_breaths(nf)
    for cam in FJ.cams():
        cam["orbit"] = min(cam.get("orbit", 13.0) * 0.55, 8.0)
        cam["push"] = min(cam.get("push", 0.3), 0.18)
    if os.environ.get("DRY"):
        print("built", name, len(bpy.data.objects), "objects", flush=True)
        sys.exit(0)
    FJ.render(out, nf, step, first, last)
    print("rendered", name, flush=True)
