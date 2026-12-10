"""「もしも嘘をつくと体が浮いたら？」全場面の3D（Blender / bpy）。ボーナス版（BN-001）の部品とブロックの人を使う。
ルール：嘘を1回つくと体が1m浮く。本当のことを言うと1m下がる。
流れ：国会の答弁「記憶にございません」→ 浮く → 家（似合うよ）→ 会社の天井 → 街の空 → 国会から議員が上昇
→ 上空1万m（−50℃・ポテチの袋）→ 上空100km（大気圏スレスレ）→ 舌戦 → 地上の怒り → 白状すると下がる → 降りてくる → 着地 → 家。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]"""
import importlib.util
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （ボーナス版より先に読み込む＝こちらの時間割を使わせる）

_spec = importlib.util.spec_from_file_location("bn_film", os.path.join(HERE, "..", "bonus", "film.py"))
BF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(BF)
PF, FJ, C, W, F, SG, bpy = BF.PF, BF.FJ, BF.C, BF.W, BF.F, BF.SG, BF.bpy
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

FPS = TL.FPS
fr = C.frame_of
cut, fill = FJ.cut, PF.fill
L, actor, person, vis = PF.L, PF.actor, PF.person, PF.vis
smooth, lerp3, track_cam, shake = PF.smooth, PF.lerp3, PF.track_cam, PF.shake
worker, giin, paper_tex, hide_until, jump_keys = BF.worker, BF.giin, BF.paper_tex, BF.hide_until, BF.jump_keys
ASSETS = os.path.join(HERE, "assets")
FJ.ASSETS = ASSETS
BF.ASSETS = ASSETS
PF.ASSETS = ASSETS
FONT = FJ.FONT

TANAKA, WIFE = BF.TANAKA, BF.WIFE
ELDER = {"top": (0.10, 0.12, 0.22), "bottom": (0.10, 0.12, 0.22), "hair": (0.90, 0.90, 0.88), "glasses": True}   # 答弁する大物議員
FROST_SKIN = (0.80, 0.86, 0.96)     # 上空で冷えて青白い顔
FROST_HAIR = (0.96, 0.97, 1.0)      # 霜がついて白い髪


def ease_back(u):
    """少し行きすぎてから戻る（ふわっと浮く感じ）。"""
    u = min(max(u, 0.0), 1.0)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


def lift(f, events, step=10):
    """events = [(コマ, 上下の量m)]。嘘で +1、白状で -1。"""
    return sum(dz * ease_back((f - fe) / step) for fe, dz in events if f >= fe)


# ---------- 人（表情・腕を切りかえられる） ----------
def guy(seed, look, poses, sched, nf, pose="stand"):
    """poses = [(腕, 表情)]。sched(f) が何番目のポーズかを返す。root（空）を返す。"""
    root = bpy.data.objects.new(f"guy{seed}", None)
    bpy.context.collection.objects.link(root)
    bodies = [PF._body(seed, pose, arms, L(look, face=face), root) for arms, face in poses]
    last = None
    for f in range(1, nf + 2):
        k = sched(f)
        if k != last:
            for j, b in enumerate(bodies):
                b.scale = (1.0,) * 3 if j == k else (1e-4,) * 3
                b.keyframe_insert("scale", frame=f)
            last = k
    for b in bodies:
        FJ.set_interp(b, 'CONSTANT')
    return root


def flail(i0, f_from=1, period=5):
    """f_from から、i0 と i0+1 の腕を交互に（じたばた）。"""
    return lambda f: i0 + ((f // period) % 2) if f >= f_from else i0 - 1 if i0 > 0 else 0


def drive(root, pos_fn, nf, facing, wob=0.0, ph=0.0, every=2, rot_fn=None):
    """pos_fn(f) の位置へ。浮いている人は少しゆらゆら傾く。"""
    for f in list(range(1, nf + 2, every)):
        t = f / FPS
        root.location = pos_fn(f)
        if rot_fn:
            root.rotation_euler = rot_fn(f)
        else:
            root.rotation_euler = (wob * math.sin(1.3 * t + ph), wob * math.cos(1.1 * t + ph * 0.7), math.radians(-facing))
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)


def bob(f, ph=0.0, amp=0.05):
    return amp * math.sin(2 * math.pi * f / FPS / 2.2 + ph)


def face_to(p, q):
    """p から q を向く facing（0 = +y）。"""
    return math.degrees(math.atan2(q[0] - p[0], q[1] - p[1]))


# ---------- ふきだし ----------
def bubble_tex(text, key, col=(255, 255, 255), fg=(20, 20, 20), border=(20, 20, 20), tail=0.5):
    p = os.path.join(ASSETS, f"bub_{key}.png")
    if os.path.exists(p):
        im = Image.open(p)
        return p, im.size
    os.makedirs(ASSETS, exist_ok=True)
    lines = text.split("\n")
    fnt = BF.font(110)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = max(tmp.textbbox((0, 0), ln, font=fnt)[2] for ln in lines)
    lh = 132
    pad = 64
    w, h = tw + pad * 2, lh * len(lines) + pad * 2 - 20
    th = 70                                      # しっぽ
    im = Image.new("RGBA", (w + 24, h + th + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 12, 12, 12 + w, 12 + h
    tx = x0 + w * tail
    d.rounded_rectangle((x0, y0, x1, y1), radius=min(90, h // 2), fill=(*col, 255), outline=(*border, 255), width=10)
    d.polygon([(tx - 40, y1 - 8), (tx + 40, y1 - 8), (tx - 10, y1 + th)], fill=(*col, 255))
    d.line([(tx - 40, y1 - 3), (tx - 10, y1 + th), (tx + 40, y1 - 3)], fill=(*border, 255), width=10, joint="curve")
    for i, ln in enumerate(lines):
        d.text(((x0 + x1) / 2, y0 + pad - 10 + lh * (i + 0.5)), ln, font=fnt, fill=(*fg, 255), anchor="mm")
    im.save(p)
    return p, im.size


_BUB = [0]


def bubble(text, pos_fn, f_on, f_off, cam, h=0.5, nf=None, key=None, red=False, col=None):
    """pos_fn(f) の上に浮かぶふきだし（cam の方を向く）。ポンと出て、f_off で消える。col でふきだしの色を変える。"""
    _BUB[0] += 1
    key = key or f"{abs(hash(text)) % 10**8}{'r' if red else ''}{'c%d%d%d' % col if col else ''}"
    col = col or ((255, 236, 236) if red else (255, 255, 255))
    path, (pw, ph) = bubble_tex(text, key, col=col, fg=(200, 20, 20) if red else (20, 20, 20))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -50))
    o = bpy.context.object
    o.name = f"bub{_BUB[0]}"
    w = h * pw / ph
    o.data.transform(__import__("mathutils").Matrix.Diagonal((w, h, 1, 1)))
    o.data.materials.append(BF.alpha_img_mat(f"bubm{_BUB[0]}", path, emit=1.6))
    o.visible_shadow = False
    nf = nf or f_off
    f_end = min(f_off, nf + 1)
    for f in range(max(1, f_on - 1), f_end + 1, 2):
        p = Vector(pos_fn(f))
        o.location = p
        o.rotation_euler = (Vector(cam) - p).to_track_quat('Z', 'Y').to_euler()
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    keys = [(1, 1e-4), (f_on - 1, 1e-4), (f_on, 0.55), (f_on + 2, 1.15), (f_on + 4, 1.0)]
    if f_off <= (nf or f_off):
        keys += [(f_off - 2, 1.0), (f_off, 1e-4)]
    for f, s in keys:
        if f >= 1:
            o.scale = (s,) * 3
            o.keyframe_insert("scale", frame=f)
    return o


def poof(p, f0, seed=1, n=10, white=True):
    """浮いた瞬間の「ぼふっ」（足もとに白い粒）。"""
    r = random.Random(seed)
    pts = [Vector((p[0] + r.uniform(-0.25, 0.25), p[1] + r.uniform(-0.25, 0.25), p[2] + r.uniform(0.0, 0.15))) for _ in range(n)]
    FJ.sparkle_points(pts, f0, 0.03, 0.6, seed=seed, life=(0.4, 0.8), name=f"pf{seed}_", center=(p[0], p[1]), burst=0.8,
                      white=white, gold_ratio=0.0)


def stars_burst(p, f0, seed=1):
    """頭をぶつけたときの星（黄色の粒）。"""
    r = random.Random(seed)
    pts = [Vector((p[0] + r.uniform(-0.2, 0.2), p[1] + r.uniform(-0.2, 0.2), p[2])) for _ in range(12)]
    FJ.sparkle_points(pts, f0, 0.04, 0.4, seed=seed, life=(0.5, 0.9), name=f"st{seed}_", center=(p[0], p[1]), burst=1.2, gold_ratio=1.0)


# ============================ 舞台 ============================
def chamber():
    """国会の本会議場のような部屋（扇形の議席、正面に演壇）。中心は (0, 8)。"""
    FJ.room((0.96, 0.88, 0.74), 0.7)
    W.box((0, 4, -0.05), (44, 44, 0.1), W.mat("carpet_red", (0.40, 0.10, 0.10), 1.0), bevel=0)
    wood = W.mat("wood_dark", (0.36, 0.22, 0.12), 0.5)
    desk_m = W.mat("seat_desk", (0.45, 0.28, 0.15), 0.45)
    cx, cy = 0.0, 8.0
    spots = []
    for k in range(7):
        rk = 4.4 + 1.5 * k
        zk = 0.32 * k
        for a in range(205, 340, 9):
            ar = math.radians(a + 4.5)
            x, y = cx + rk * math.cos(ar), cy + rk * math.sin(ar)
            seg = 2 * rk * math.sin(math.radians(4.5)) + 0.04
            if zk > 0:
                W.box((cx + (rk + 0.35) * math.cos(ar), cy + (rk + 0.35) * math.sin(ar), zk / 2), (seg + 0.15, 1.5, zk),
                      W.mat("tier", (0.34, 0.09, 0.09), 1.0), rot=(0, 0, ar + math.pi / 2), bevel=0)
            W.box((x, y, zk + 0.38), (seg, 0.42, 0.76), desk_m, rot=(0, 0, ar + math.pi / 2), bevel=0.01)
            spots.append((cx + (rk + 0.62) * math.cos(ar), cy + (rk + 0.62) * math.sin(ar), zk, k))
    # 演壇と議長席
    W.box((0, 5.6, 0.55), (1.4, 0.7, 1.1), wood, bevel=0.02)
    W.box((0, 5.6, 1.12), (1.5, 0.8, 0.05), W.mat("wood_top", (0.50, 0.32, 0.18), 0.4), bevel=0)
    for k, x in enumerate((-0.25, 0.25)):
        W.box((x, 5.35, 1.3), (0.04, 0.04, 0.32), W.mat("mic", (0.08, 0.08, 0.08), 0.4), rot=(math.radians(20), 0, 0), bevel=0.01)
    W.box((0, 7.6, 0.6), (9, 1.6, 1.2), wood, bevel=0.02)
    W.box((0, 8.9, 1.2), (6, 1.4, 2.4), wood, bevel=0.02)
    W.box((0, 9.4, 2.9), (1.2, 0.6, 1.2), W.mat("chair_red", (0.55, 0.12, 0.12), 0.7), bevel=0.05)
    # 正面の壁（木の板）・天井の明かり
    W.box((0, 10.6, 5.0), (34, 0.3, 10), W.mat("wall_wood", (0.55, 0.38, 0.22), 0.6), bevel=0)
    for x in range(-15, 16, 3):
        W.box((x, 10.4, 5.0), (0.3, 0.2, 10), wood, bevel=0)
    W.box((0, 10.4, 7.6), (7, 0.1, 2.6), W.mat("emblem", (0.80, 0.65, 0.30), 0.3, emit=(0.9, 0.75, 0.4), emit_strength=0.6), bevel=0)
    for sx in (-1, 1):
        W.box((sx * 16.5, 2, 5.0), (0.3, 26, 10), W.mat("wall_side", (0.82, 0.74, 0.60), 0.8), bevel=0)
    W.box((0, 2, 10.5), (34, 26, 0.2), W.mat("ceiling_c", (0.85, 0.78, 0.62), 0.8), bevel=0)
    W.box((0, 2, 10.35), (14, 10, 0.1), W.mat("skylight", (1, 0.95, 0.8), 0.3, emit=(1.0, 0.93, 0.78), emit_strength=2.5), bevel=0)
    C.point_light((0, 3, 9.0), 2500, (1.0, 0.92, 0.80), 3.0)
    return spots


def home_set(ceiling=2.6):
    BF.living_room()
    W.box((0, 2, ceiling + 0.05), (10, 10, 0.1), W.mat("home_ceiling", (0.92, 0.90, 0.85), 0.9), bevel=0)
    W.box((0.6, 2.0, ceiling - 0.04), (0.6, 0.6, 0.06), W.mat("ceil_lamp", (1, 1, 1), 0.3, emit=(1.0, 0.92, 0.78), emit_strength=4.0),
          bevel=0)
    C.point_light((0.6, 1.4, ceiling - 0.3), 120, (1.0, 0.88, 0.70), 0.4)


def dress(parent, name, col=(0.86, 0.32, 0.45)):
    """妻が体の前に当てている新しい服。"""
    m = W.mat(f"dress_{name}", col, 0.8)
    parts = [W.box((0, 0.24, 1.18), (0.42, 0.03, 0.42), m, bevel=0.01), W.box((0, 0.24, 0.82), (0.58, 0.03, 0.40), m, bevel=0.01)]
    for o in parts:
        o.parent = parent
    return parts


def sky_set(hi=(0.10, 0.25, 0.62), lo=(0.70, 0.82, 0.97), cloud_z=-40.0, n=420, seed=9, spread=420, sun_e=28):
    FJ.sky(lo=lo, hi=hi, strength=0.7)
    FJ.sun(sun_e, -50, 5.0, (1.0, 0.96, 0.90))
    r = random.Random(seed)
    pts = []
    for _ in range(n):
        x, y = r.uniform(-spread, spread), r.uniform(-60, spread * 1.6)
        rr = r.uniform(8, 22)
        pts.append((x, y, cloud_z + r.uniform(-4, 3), rr, (1.0, r.uniform(0.7, 1.2), r.uniform(0.25, 0.4))))
    C.multi_ball(pts, W.mat("cloud_sea", (1.0, 1.0, 1.0), 1.0), "cloud_sea")


def airliner(name="plane"):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    wht = W.mat("plane_white", (0.93, 0.94, 0.95), 0.35)
    blue = W.mat("plane_blue", (0.12, 0.28, 0.65), 0.4)
    dark = W.mat("plane_win", (0.08, 0.10, 0.14), 0.2)
    gray = W.mat("plane_gray", (0.60, 0.62, 0.66), 0.4)
    rx = (0, math.radians(90), 0)
    parts = [F._cyl(2.0, 2.0, 38, (0, 0, 0), wht, rot=rx, verts=20),
             F._cyl(2.0, 0.4, 6, (22, 0, 0), wht, rot=rx, verts=20),
             F._cyl(2.0, 0.6, 8, (-23, 0, 0.5), wht, rot=(0, math.radians(-90), 0), verts=20),
             W.box((2, 0, -0.9), (7, 36, 0.5), gray, rot=(0, 0, 0), bevel=0.1),
             W.box((-23, 0, 4.0), (5, 0.4, 6.5), blue, bevel=0.1),
             W.box((-24, 0, 1.0), (3.5, 13, 0.3), gray, bevel=0.05),
             W.box((0, 0, -0.5), (38.2, 4.08, 0.45), blue, bevel=0)]
    for sy in (-1, 1):
        parts.append(F._cyl(1.1, 1.1, 4.5, (4.5, sy * 7.5, -2.0), gray, rot=rx, verts=14))
    for k in range(28):
        parts.append(W.box((-16 + k * 1.2, -1.98, 0.55), (0.35, 0.08, 0.45), dark, bevel=0))
    parts.append(W.box((19.5, -1.5, 0.9), (1.4, 0.6, 0.6), dark, bevel=0.05))
    for o in parts:
        o.parent = root
    return root


def space_set(seed=11, earth_z=-920.0, R=900.0):
    """上空100km：黒い空・星・青い地球（丸く見える）・うすい青の大気。"""
    FJ.room((0.01, 0.015, 0.03), 0.25)
    FJ.sun(22, -40, 5.5, (1.0, 0.98, 0.95))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=80, radius=R, location=(0, 0, earth_z))
    e = bpy.context.object
    bpy.ops.object.shade_smooth()
    e.data.materials.append(W.mat("earth_sea", (0.02, 0.08, 0.26), 0.5, emit=(0.03, 0.10, 0.30), emit_strength=0.12))
    # 大気（ふちが青く光る）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=80, radius=R + 4, location=(0, 0, earth_z))
    a = bpy.context.object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("atmo")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 8.0
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.35, 0.62, 1.0, 1)
    em.inputs["Strength"].default_value = 4.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    a.data.materials.append(m)
    a.visible_shadow = False
    # 雲と陸（地球の表面に平たい玉）
    r = random.Random(seed)
    cl, ld = [], []
    for _ in range(260):
        th, ph = r.uniform(-0.5, 0.5), r.uniform(-0.15, 0.75)
        d = Vector((math.sin(th) * math.cos(ph), math.sin(ph), math.cos(th) * math.cos(ph)))
        p = Vector((0, 0, earth_z)) + d * (R + 1.0)
        (cl if r.random() < 0.7 else ld).append((p, d, r.uniform(6, 22)))
    for lst, nm, col in ((cl, "earth_cloud", (1, 1, 1)), (ld, "earth_land", (0.20, 0.34, 0.16))):
        for k, (p, d, s) in enumerate(lst):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0, location=p)
            o = bpy.context.object
            o.scale = (s, s * r.uniform(0.5, 1.2), 0.4)
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            o.data.materials.append(W.mat(nm, col, 0.9, emit=col, emit_strength=0.15))
            o.visible_shadow = False
    # 星
    pts = []
    for _ in range(500):
        v = Vector((r.uniform(-1, 1), r.uniform(-0.3, 1), r.uniform(-0.2, 1))).normalized() * 2500
        pts.append((v.x, v.y, v.z, r.uniform(2.5, 5.5), (1, 1, 1)))
    C.multi_ball(pts, W.mat("star", (1, 1, 1), 0.5, emit=(1, 1, 1), emit_strength=6.0), "stars")


def diet_crowd_floaters(r, nf, cam, n, area, z_rng, seed0, rise=(0.6, 1.2), lies=(), bubble_h=0.55, face="surprised"):
    """国会の議員がのぼっていく（または浮いている）。"""
    out = []
    for k in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        z0 = r.uniform(*z_rng)
        v = r.uniform(*rise)
        fc = face_to((x, y), cam) + r.uniform(-30, 30)
        ph = r.uniform(0, 6.3)
        lk = giin(r, face)
        g = guy(seed0 + k, lk, [("up", face), ("wave", face)], flail(0, 1, r.choice([5, 6, 7])), nf)
        ev = [(r.randint(1, nf), 1.0) for _ in range(r.randint(0, 2))]

        def pos(f, x=x, y=y, z0=z0, v=v, ph=ph, ev=ev):
            return (x + 0.15 * math.sin(f / 25 + ph), y, z0 + v * f / FPS + lift(f, ev) + bob(f, ph))
        drive(g, pos, nf, fc, wob=0.12, ph=ph)
        out.append((g, pos))
    return out


# ============================ 冒頭：国会の答弁 → 「記憶にございません」→ 浮く ============================
F_ON = fr(TL.T_RULE)


POP_COLS = [(255, 236, 90), (120, 220, 255), (255, 160, 210), (160, 240, 140), (255, 190, 90), (200, 170, 255)]


def party_lights(nf, f_off=None, center=(0.0, 4.5), rad=(3.0, 2.2), z=3.6, power=14000):
    """テレビの生放送のような、まわる色つきライト（赤・黄・青・緑）。"""
    for k, c in enumerate([(1.0, 0.25, 0.35), (1.0, 0.85, 0.25), (0.25, 0.55, 1.0), (0.35, 1.0, 0.45)]):
        bpy.ops.object.light_add(type='SPOT', location=(0, 0, z))
        L_ = bpy.context.object
        L_.data.color = c
        L_.data.spot_size = math.radians(30)
        L_.data.spot_blend = 0.35
        L_.data.shadow_soft_size = 0.3
        L_.rotation_euler = (math.radians(12), 0, math.radians(90 * k))
        for f in range(1, nf + 1, 2):
            a = 1.8 * f / FPS + k * math.pi / 2
            L_.location = (center[0] + rad[0] * math.cos(a), center[1] + rad[1] * math.sin(a), z)
            L_.keyframe_insert("location", frame=f)
            L_.data.energy = power if (f_off is None or f < f_off) else 0
            L_.data.keyframe_insert("energy", frame=f)


def _flake(name, size, m):
    """紙ふぶき1枚。動かすのは見えない親（Empty）のほう（人と同じしくみ）。"""
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    o = W.box((0, 0, 0), size, m, bevel=0, name=name + "m")
    o.parent = e
    o.visible_shadow = False
    return e


def confetti_rain(nf, area=((-4.5, 4.5), (3.4, 9)), top=4.0, n=260, seed=2):
    """色とりどりの紙ふぶきが、ずっと降り続ける。"""
    r = random.Random(seed)
    cols = [(0.98, 0.20, 0.35), (1.0, 0.80, 0.10), (0.15, 0.55, 1.0), (0.25, 0.85, 0.40), (0.95, 0.35, 0.85), (1.0, 0.50, 0.10)]
    for k in range(n):
        ci = k % len(cols)
        o = _flake(f"cr{seed}_{k}", (0.2, 0.13, 0.003), W.mat(f"rb_conf{ci}", cols[ci], 0.45, emit=cols[ci], emit_strength=0.8))
        x0, y0, z0 = r.uniform(*area[0]), r.uniform(*area[1]), r.uniform(0, top)
        sp, ph = r.uniform(0.4, 0.75), r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            s = f / FPS
            o.location = (x0 + 0.25 * math.sin(2.1 * s + ph), y0 + 0.15 * math.cos(1.7 * s + ph), (z0 - sp * s) % top)
            o.rotation_euler = (3.1 * s + ph, 2.3 * s, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def rainbow_burst(p, f0, seed=1, n=150):
    """浮いた瞬間に、色とりどりの紙ふぶきがドッと飛び散る。"""
    r = random.Random(seed)
    cols = [(0.98, 0.20, 0.35), (1.0, 0.80, 0.10), (0.15, 0.55, 1.0), (0.25, 0.85, 0.40), (0.95, 0.35, 0.85), (1.0, 0.50, 0.10)]
    for k in range(n):
        ci = k % len(cols)
        o = _flake(f"rb{seed}_{k}", (0.16, 0.1, 0.003), W.mat(f"rb_conf{ci}", cols[ci], 0.45, emit=cols[ci], emit_strength=0.5))
        o.location = (0, 0, -50)
        th, ph = r.uniform(0, 2 * math.pi), r.uniform(0.5, 1.45)
        v = r.uniform(2.5, 5.0)
        d = (math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph) * 0.7, math.sin(ph))
        rot0 = r.uniform(0, 6.3)
        o.keyframe_insert("location", frame=f0 - 1)
        for f in range(f0, f0 + 75, 2):
            s = (f - f0) / FPS
            dr = (1 - math.exp(-2.2 * s)) / 2.2          # 空気でゆっくりになる
            o.location = (p[0] + d[0] * v * dr, p[1] + d[1] * v * dr, max(0.05, p[2] + d[2] * v * dr - 0.45 * s * s))
            o.rotation_euler = (rot0 + 7 * s, 5 * s, rot0)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def balloons(spots, seed=3, r_=0.28):
    """色とりどりの風船（ひもつき、ゆらゆら）。spots = [(x, y, z)]。"""
    r = random.Random(seed)
    cols = [(0.95, 0.15, 0.25), (1.0, 0.75, 0.05), (0.10, 0.50, 1.0), (0.20, 0.80, 0.35), (0.90, 0.30, 0.85), (1.0, 0.45, 0.05)]
    for k, (x, y, z) in enumerate(spots):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r_, location=(x, y, z))
        o = bpy.context.object
        o.scale = (1, 1, 1.2)
        bpy.ops.object.shade_smooth()
        c = cols[k % len(cols)]
        o.data.materials.append(W.mat(f"balloon{k % len(cols)}", c, 0.25, emit=c, emit_strength=0.35))
        W.box((x, y, z / 2 - 0.15), (0.008, 0.008, z - 0.3), W.mat("bstring", (0.95, 0.95, 0.95), 0.8), bevel=0, name=f"bs{seed}_{k}")
        ph = r.uniform(0, 6.3)
        o.keyframe_insert("location", frame=1)
        for f in range(1, 400, 4):
            s = f / FPS
            o.location = (x + 0.06 * math.sin(1.4 * s + ph), y, z + 0.08 * math.sin(2.0 * s + ph))
            o.keyframe_insert("location", frame=f)


def u00_open(nf):
    spots = chamber()
    r = random.Random(30)
    cam_end = (0.5, 3.4, 2.0)
    # 答弁する大物議員
    sp = (0.0, 6.05, 0.0)
    f_say = fr(3.7)
    ev = [(F_ON, 1.0)]
    g = guy(1, ELDER, [("down", "worried"), ("brow", "worried"), ("up", "surprised"), ("wave", "surprised")],
            lambda f: 1 if f < f_say else (0 if f < F_ON else 2 + ((f // 5) % 2)), nf)

    def spos(f):
        return (sp[0], sp[1], sp[2] + lift(f, ev, step=12) + (bob(f, 0.0, 0.06) if f > F_ON + 12 else 0))
    drive(g, spos, nf, 180, rot_fn=lambda f: (0.1 * math.sin(f / 5) * (f > F_ON), 0.08 * math.cos(f / 6) * (f > F_ON), math.radians(-180)))
    bubble("記憶に\nございません", lambda f: Vector(spos(f)) + Vector((0.8, 0, 1.75)), f_say, nf + 1, (0.3, 2.0, 2.3), h=0.5, nf=nf)
    poof((0, 6.05, 0.1), F_ON, seed=31)
    # ヤジを飛ばす議員たち（立って腕をふり、跳ねる）→ 浮いた瞬間にびっくり
    yaji = ["ちゃんと\n答えろ！", "説明\nしろ！", "うそだ！", "逃げるな！", "おかしい\nだろ！", "答えに\nなってない！"]
    chosen = [s for s in spots if s[3] <= 3 and 1.0 < abs(s[0]) < 5.5]
    chosen.sort(key=lambda s: (s[3], abs(s[0])))
    for k, (x, y, z, row) in enumerate(chosen[:34]):
        lk = giin(r, "shout")
        fc = face_to((x, y), (0, 6.0))
        g2 = guy(10 + k, lk, [("up", "shout"), ("wave", "shout"), ("down", "surprised"), ("up", "surprised")],
                 lambda f, p=r.choice([6, 7, 8]), sw=F_ON + r.randint(2, 8), u=r.random() < 0.4:
                 ((f // p) % 2) if f < sw else (3 if u else 2), nf)
        jph, jh = r.randint(0, 14), r.uniform(0.25, 0.45)

        def ypos(f, x=x, y=y, z=z, jph=jph, jh=jh):
            if f >= F_ON + 4:
                return (x, y, z)
            u = ((f + jph) % 15) / 15
            return (x, y, z + jh * 4 * u * (1 - u))
        drive(g2, ypos, nf, fc)
        if k < 14:
            f0 = 8 + k * 7
            bubble(yaji[k % len(yaji)], lambda f, x=x, y=y, z=z: (x, y, z + 2.35), f0, f0 + 30, (0.0, -2.0, 3.5), h=0.78, nf=nf,
                   col=POP_COLS[k % len(POP_COLS)])
    party_lights(nf)
    confetti_rain(nf)
    rb = random.Random(35)
    balloons([(sx * rb.uniform(1.3, 3.8), rb.uniform(6.6, 7.8), rb.uniform(1.8, 3.6)) for sx in (-1, 1) for _ in range(9)], seed=35)
    rainbow_burst((0.0, 6.05, 1.6), F_ON, seed=34, n=240)
    # カメラ：高いところから議席のあいだを左右にうねりながら演壇へ急降下 → 浮いた議員を見上げる
    def cam_in(f):
        u = f / F_ON
        p = lerp3((-1.8, -4.5, 6.2), (0.3, 2.6, 2.3), smooth(u) * 0.8 + 0.2 * u)
        return (p[0] + 1.1 * math.sin(2.0 * math.pi * u) * (1 - u), p[1], p[2])
    c = track_cam(lambda f: cam_in(f) if f <= F_ON
                  else lerp3((0.3, 2.6, 2.3), cam_end, smooth((f - F_ON) / 40)),
                  lambda f: lerp3((0.0, 8.0, 2.4), (0.0, 6.0, 1.9), smooth(f / F_ON)) if f <= F_ON
                  else lerp3((0.0, 6.0, 1.9), (0.0, 6.0, 2.7), smooth((f - F_ON) / 30)), 1, nf, 24)
    shake(c, 1, F_ON - 1, 1.2, seed=30)
    shake(c, F_ON, F_ON + 12, 2.2, seed=31)
    fill((0.5, 2.5, 3.5), (0, 6.0, 1.8), power=180, size=3)
    return nf


# ============================ 1) 同じ瞬間：嘘1回で1m ============================
def u01_rule(nf):
    spots = chamber()
    r = random.Random(32)
    cam = (0.9, 3.4, 1.5)
    g = guy(1, ELDER, [("up", "surprised"), ("wave", "surprised")], flail(0, 1, 5), nf)
    ev = [(fr(2.4), 1.0)]

    def spos(f):
        return (0.0, 6.05, 1.0 + lift(f, ev, step=12) + bob(f, 0.0, 0.07))
    drive(g, spos, nf, 180 + 10, wob=0.15)
    # 1m のものさし（演壇の横）
    rule_m = W.mat("ruler", (0.98, 0.85, 0.20), 0.5, emit=(0.98, 0.85, 0.2), emit_strength=0.6)
    W.box((0.75, 6.05, 0.5), (0.05, 0.05, 1.0), rule_m, bevel=0)
    for z in (0.0, 1.0):
        W.box((0.75, 6.05, z), (0.25, 0.05, 0.04), rule_m, bevel=0)
    pth = PF.text_texture("one_m.png", [("1m", 200)], size=(512, 300), bg=(250, 215, 50), fg=(30, 30, 30))
    PF.sign((1.05, 6.0, 0.55), 0.34, 0.2, pth, "onem")
    # もう1人：「私は知らなかった！」→ 浮く
    x2, y2, z2, _ = [s for s in spots if s[3] == 1 and s[0] < -1.5][0]
    f_say = fr(1.2)
    g2 = guy(2, giin(r, "shout"), [("wave", "shout"), ("up", "surprised"), ("wave", "surprised")],
             lambda f: 0 if f < fr(2.4) else 1 + ((f // 5) % 2), nf)
    ev2 = [(fr(2.4), 1.0)]

    def p2(f):
        return (x2, y2, z2 + lift(f, ev2, step=12) + (bob(f, 1.0, 0.06) if f > fr(2.4) else 0))
    drive(g2, p2, nf, face_to((x2, y2), (0, 6)), wob=0.1)
    bubble("私は\n知らなかった！", lambda f: Vector(p2(f)) + Vector((0.4, 0, 2.3)), f_say, nf + 1, cam, h=0.48, nf=nf)
    poof((x2, y2, z2 + 0.1), fr(2.4), seed=33)
    # まわりはびっくりして見上げる
    for k, (x, y, z, row) in enumerate([s for s in spots if s[3] <= 2 and -4 < s[0] < 4][:22]):
        if (abs(x - x2) < 0.5 and abs(y - y2) < 0.5) or (x > -0.5 and y < 4.5) or (x2 - 0.2 < x < x2 + 3.0 and y < y2 + 0.5 and abs(y - y2) < 2.5):
            continue
        person((x, y, z), face_to((x, y), (0, 6)), seed=40 + k, look=giin(r, "surprised"), arms=r.choice(["down", "head", "cheek"]))
    c = W.camera(cam, (0.2, 6.0, 2.0), lens=26)
    _ = c
    cut(fr(2.0), (x2 + 2.4, y2 - 0.3, z2 + 1.9), (x2, y2, z2 + 2.3), lens=26, orbit=4, push=0.1)
    fill((0.6, 3.6, 3.0), (0, 6.0, 2.0), power=150, size=2)
    return nf


# ============================ 2) その夜：「似合うよ」→ 天井に頭をぶつける ============================
def u02_home(nf):
    home_set(2.6)
    f_q, f_a, f_up = fr(0.4), fr(1.5), fr(2.2)
    f_bonk = f_up + 7
    cam = (0.3, -1.6, 1.5)
    # 妻：新しい服を体に当てる → 嘘だと気づいて怒る
    wpos = (-0.55, 1.45, 0)
    wf = guy(3, WIFE, [("hold", "happy"), ("hold", "angry")], lambda f: 0 if f < f_bonk + 12 else 1, nf)
    drive(wf, lambda f: wpos, nf, 120, every=nf)
    dress(wf, "w")
    bubble("この服\nどう？", lambda f: (wpos[0] - 0.1, wpos[1], 2.2), f_q, f_a + 8, cam, h=0.36, nf=nf)
    bubble("…", lambda f: (wpos[0] - 0.2, wpos[1], 2.2), f_bonk + 16, nf + 1, cam, h=0.3, nf=nf, key="dots")
    # 田中さん：「…似合うよ」→ 浮いて天井にゴン
    tp = (0.45, 1.65)
    tg = guy(4, TANAKA, [("down", "happy"), ("up", "surprised"), ("head", "worried")],
             lambda f: 0 if f < f_up else (1 if f < f_bonk + 3 else 2), nf)
    top = 2.6 - 1.76

    def tpos(f):
        if f < f_up:
            z = 0.0
        else:
            u = min(1.0, (f - f_up) / (f_bonk - f_up))
            z = top * u * u
            if f > f_bonk:
                z = top - 0.08 * math.exp(-(f - f_bonk) / 4) * abs(math.sin((f - f_bonk) * 0.9)) + bob(f, 0, 0.015)
        return (tp[0], tp[1], z)
    drive(tg, tpos, nf, 230)
    bubble("…似合うよ", lambda f: (tp[0] + 0.25, tp[1], tpos(f)[2] + 2.05), f_a, f_up + 4, cam, h=0.34, nf=nf)
    poof((tp[0], tp[1], 0.05), f_up, seed=34)
    stars_burst((tp[0], tp[1], 2.55), f_bonk, seed=35)
    c = W.camera(cam, (0.0, 1.6, 1.45), lens=24)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (0.3 - 0.1 * u, -1.6 + 0.5 * u, 1.5 + 0.15 * smooth((f - f_up) / 20))
        W.aim(c, Vector((0.0, 1.6, 1.45 + 0.45 * smooth((f - f_up) / 15))))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    shake(c, f_bonk, f_bonk + 10, 1.6, seed=36)
    fill((0.4, -0.6, 2.2), (0, 1.6, 1.5), power=80, col=(1.0, 0.88, 0.72))
    return nf


# ============================ 3) 次の日：会社の天井は人でいっぱい ============================
def u03_office(nf):
    desks, chairs, lights = BF.office(seed=7)
    for piv in lights:                      # 天井の照明は外す（浮いた人とぶつかるので）
        for ch in list(piv.children):
            bpy.data.objects.remove(ch)
        bpy.data.objects.remove(piv)
    r = random.Random(37)
    cam = (0.6, -3.0, 0.9)
    ceil = 3.0 - 1.80
    # すでに天井にはりついている人
    for k in range(16):
        x, y = r.uniform(-6.5, 6.5), r.uniform(1.0, 8.0)
        fc = face_to((x, y), cam) + r.uniform(-40, 40)
        ph = r.uniform(0, 6.3)
        g = guy(50 + k, worker(r, r.choice(["worried", "surprised", "neutral"])), [("up", "worried"), ("wave", "worried")],
                flail(0, 1, r.choice([6, 8, 10])), nf)
        drive(g, lambda f, x=x, y=y, ph=ph: (x + 0.1 * math.sin(f / 30 + ph), y, ceil + bob(f, ph, 0.02)), nf, fc, wob=0.1, ph=ph)
    # 机の前の人：言った瞬間に浮く
    lines = ["すぐ\nやります！", "いま\n出ました！", "前向きに\n検討します", "ぜんぜん\n大丈夫です！"]
    who = [(-1.2, 1.2), (1.6, 1.4), (-3.4, 3.2), (3.0, 3.4)]
    for k, ((x, y), txt) in enumerate(zip(who, lines)):
        f_say = 10 + k * 26
        f_up = f_say + 12
        fc = face_to((x, y), cam) + r.uniform(-15, 15)
        g = guy(70 + k, worker(r, "happy"), [("wave", "happy"), ("up", "surprised"), ("wave", "surprised")],
                lambda f, f_up=f_up: 0 if f < f_up else 1 + ((f // 5) % 2), nf)

        def p(f, x=x, y=y, f_up=f_up):
            u = min(1.0, max(0.0, (f - f_up) / 16))
            return (x, y, ceil * (u * u * (3 - 2 * u)) * (1.0 if f > f_up else 0))
        drive(g, p, nf, fc, wob=0.08)
        bubble(txt, lambda f, x=x, y=y, p=p: (x + 0.3, y, p(f)[2] + 2.15), f_say, f_say + 34, cam, h=0.42, nf=nf)
        poof((x, y, 0.05), f_up, seed=38 + k)
    # 書類がひらひら落ちる
    pm = W.mat("papers", (0.97, 0.97, 0.95), 0.8)
    for k in range(50):
        o = W.box((0, 0, -5), (0.21, 0.297, 0.002), pm, bevel=0, name=f"pp{k}")
        o.visible_shadow = False
        x0, y0, z0 = r.uniform(-5, 5), r.uniform(0.5, 7), r.uniform(1.0, 2.9)
        ph = r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            t = f / FPS
            o.location = (x0 + 0.3 * math.sin(2 * t + ph), y0, max(0.01, z0 - 0.35 * t))
            o.rotation_euler = (0.5 * math.sin(3 * t + ph), 0.4 * math.cos(2.5 * t), ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    W.camera(cam, (0.0, 4.0, 2.2), lens=20)
    fill((0.5, -2.0, 1.5), (0, 3.0, 2.2), power=140, size=3)
    return nf


# ============================ 4) 1週間後：空は嘘つきでいっぱい ============================
def u04_city(nf):
    FJ.morning()
    PF.crossing_set(seed=4)
    r = random.Random(40)
    cam0 = (1.2, -8.0, 1.6)
    # 地面を歩く正直者（少しだけ）
    for k in range(18):
        x0, y0 = r.uniform(-7, 7), r.uniform(-2, 14)
        d = r.uniform(0, 2 * math.pi)
        sp = r.uniform(0.9, 1.3)
        way = [(1, x0, y0), (nf, x0 + math.cos(d) * sp * nf / FPS, y0 + math.sin(d) * sp * nf / FPS)]
        actor(300 + k, PF.crowd_look(r, "neutral"), way, nf, period=8)
    # 空に浮く人たち（いろいろな高さ）
    near = []
    for k in range(70):
        x, y = r.uniform(-16, 16), r.uniform(-2, 45)
        z = r.uniform(2.5, 8) if k < 18 else r.uniform(8, 48)
        fc = face_to((x, y), cam0) + r.uniform(-50, 50)
        ph = r.uniform(0, 6.3)
        face = r.choice(["worried", "surprised", "neutral", "happy"])
        g = guy(320 + k, PF.crowd_look(r, face), [("up", face), ("wave", face)], flail(0, 1, r.choice([7, 9, 11])), nf)
        vx = r.uniform(-0.3, 0.3)

        def p(f, x=x, y=y, z=z, ph=ph, vx=vx):
            return (x + vx * f / FPS, y, z + bob(f, ph, 0.1))
        drive(g, p, nf, fc, wob=0.15, ph=ph)
        if k < 18:
            near.append(p)
    lines = ["いま\n向かってます！", "安く\nしときます", "怒って\nないよ", "ダイエット\n中です"]
    for k, txt in enumerate(lines):
        p = near[k]
        f0 = 14 + 22 * k
        bubble(txt, lambda f, p=p: Vector(p(f)) + Vector((0.3, 0, 2.15)), f0, f0 + 40, cam0, h=0.5, nf=nf)
    f_cut = fr(3.8)
    c = track_cam(lambda f: lerp3(cam0, (1.0, -7.0, 2.2), smooth(f / f_cut)),
                  lambda f: lerp3((0.0, 10.0, 3.0), (0.0, 12.0, 9.0), smooth(f / f_cut)), 1, f_cut - 1, 22)
    _ = c
    cut(f_cut, (-14.0, -18.0, 30.0), (0.0, 18.0, 14.0), lens=26, orbit=4, push=0.08)
    fill((0.0, -6.0, 5.0), (0, 8.0, 4.0), power=200, size=5)
    return nf


# ============================ 5) 10日後：国会の答弁 → 議員がのぼっていく ============================
def u05_diet(nf):
    BF.diet_building()
    r = random.Random(41)
    cam = (-3.0, -6.0, 1.6)
    fl = diet_crowd_floaters(r, nf, cam, 26, ((-8, 8), (9.0, 12.5)), (2.0, 36.0), 500, rise=(1.6, 3.0), face="surprised")
    # 階段の上から、言いながら浮きあがる
    lines = ["記憶に\nございません", "適切に\n対処します", "秘書が\nやりました", "遺憾に\n思います"]
    for k, txt in enumerate(lines):
        x = -4.5 + 3.0 * k
        f_say = 6 + k * 24
        f_up = f_say + 10
        g = guy(540 + k, giin(r, "worried"), [("down", "worried"), ("up", "surprised"), ("wave", "surprised")],
                lambda f, f_up=f_up: 0 if f < f_up else 1 + ((f // 5) % 2), nf)

        def p(f, x=x, f_up=f_up):
            t = max(0.0, (f - f_up) / FPS)
            return (x, 11.0, 1.8 + 2.2 * t * t / (1 + 0.3 * t) + lift(f, [(f_up, 1.0)]))
        drive(g, p, nf, 180 + r.uniform(-15, 15), wob=0.1)
        bubble(txt, lambda f, p=p: Vector(p(f)) + Vector((0.6, 0, 2.6)), f_say, f_say + 46, cam, h=1.2, nf=nf)
        poof((x, 11.0, 1.9), f_up, seed=42 + k)
    _ = fl
    f_cut = fr(3.2)
    c = track_cam(lambda f: lerp3(cam, (-2.0, -2.0, 2.0), smooth(f / f_cut)),
                  lambda f: lerp3((0.0, 11.0, 3.5), (0.0, 14.0, 14.0), smooth(f / f_cut)), 1, f_cut - 1, 22)
    _ = c
    cut(f_cut, (6.0, -24.0, 3.0), (0.0, 18.0, 24.0), lens=24, orbit=4, push=0.08)
    fill((0.0, 2.0, 5.0), (0, 11.0, 3.0), power=220, size=5)
    return nf


# ============================ 6) 上空1万m：−50℃・飛行機・ポテチの袋 ============================
def chips_bag(parent, f0, f1, name="chips"):
    """ポテチの袋（空気がうすいとパンパンにふくらむ）。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.parent = parent
    root.location = (0, 0.48, 1.02)
    bag = W.box((0, 0, 0), (0.34, 0.10, 0.44), W.mat("chips_bag", (0.95, 0.75, 0.10), 0.3), bevel=0.04)
    bag.parent = root
    pth = PF.text_texture("chips.png", [("ポテチ", 150), ("うすしお", 90)], size=(600, 760), bg=(240, 190, 20), fg=(200, 30, 20))
    lb = PF.sign((0, 0, 0), 0.30, 0.38, pth, f"{name}_lb")
    lb.parent = root
    lb.location = (0, 0.065, 0.0)
    lb.rotation_euler = (math.radians(90), 0, math.radians(180))
    for f, sx, sy in ((1, 1.0, 1.0), (f0, 1.0, 1.0), (f1, 1.15, 2.3), (f1 + 400, 1.17, 2.4)):
        root.scale = (sx, sy, 1.0 + 0.1 * (sy - 1))
        root.keyframe_insert("scale", frame=f)
        lb.location = (0, 0.065 * sy, 0.0)
        lb.keyframe_insert("location", frame=f)
    return root


def u06_plane(nf):
    sky_set(cloud_z=-45.0)
    r = random.Random(43)
    f_cut = fr(3.8)
    cam = (0.0, -9.0, 0.6)
    rise = 0.35
    # 霜がついて白い議員たち（ふるえながら、さらに上へ）
    pp = []
    for k in range(9):
        x, y = r.uniform(-4.5, 4.5), r.uniform(-1.5, 5)
        z0 = r.uniform(-2.2, 3.5)
        ph = r.uniform(0, 6.3)
        lk = dict(giin(r, "worried"), skin=FROST_SKIN, hair=FROST_HAIR)
        g = guy(600 + k, lk, [("pray", "worried"), ("head", "worried")], lambda f, p=r.choice([9, 12]): (f // p) % 2, nf)

        def p(f, x=x, y=y, z0=z0, ph=ph):
            return (x + 0.015 * math.sin(f * 2.3 + ph), y, z0 + rise * f / FPS + bob(f, ph, 0.08))
        drive(g, p, nf, face_to((x, y), cam) + r.uniform(-30, 30), wob=0.12, ph=ph)
        pp.append(p)
        for j in range(6):                      # 白い息
            f0 = r.randint(1, nf)
            q = Vector(p(f0)) + Vector((0, -0.2, 1.42))
            FJ.sparkle_points([q], f0, 0.035, 0.25, seed=640 + k * 10 + j, life=(0.6, 1.0), name=f"br{k}_{j}_", white=True, gold_ratio=0.0)
    # ポテチを持つ議員（アップ用）
    hp = (0.0, -5.6, 0.0)
    hg = guy(620, dict(giin(r, "surprised"), skin=FROST_SKIN, hair=FROST_HAIR, glasses=True), [("hold", "surprised")],
             lambda f: 0, nf)

    def hpos(f):
        return (hp[0], hp[1], hp[2] + rise * f / FPS + bob(f, 0.5, 0.05))
    drive(hg, hpos, nf, 180 + 15, wob=0.06)
    chips_bag(hg, f_cut + 6, f_cut + 60)
    # 旅客機（うしろを横切る）と飛行機雲
    pl = airliner()
    y_pl, z_pl = 70.0, 2.0
    for f in range(1, nf + 2, 2):
        pl.location = (-150 + 70 * f / FPS, y_pl, z_pl + rise * f / FPS * 0.0)
        pl.keyframe_insert("location", frame=f)
    cm = W.mat("contrail", (1, 1, 1), 1.0, emit=(1, 1, 1), emit_strength=0.4)
    for sy in (-1, 1):
        tr = F._cyl(0.7, 0.9, 1.0, (0, 0, 0), cm, rot=(0, math.radians(90), 0), verts=10)
        tr.visible_shadow = False
        for f in range(1, nf + 2, 2):
            x_eng = -150 + 70 * f / FPS + 2.0
            ln = min(240.0, 70 * f / FPS + 30)
            tr.location = (x_eng - ln / 2 - 2.0, y_pl + sy * 7.5, z_pl - 2.0)
            tr.scale = (1, 1, ln)
            tr.keyframe_insert("location", frame=f)
            tr.keyframe_insert("scale", frame=f)
    # 寒さの霜（キラキラ）
    FJ.sparkle_points([Vector((r.uniform(-5, 5), r.uniform(-3, 5), r.uniform(-1, 4))) for _ in range(60)], 4, 0.02, 0.2, seed=650,
                      life=(1.5, 3.0), name="frost", white=True, gold_ratio=0.0)
    c = track_cam(lambda f: (cam[0] + 0.3 * smooth(f / f_cut), cam[1] + 0.8 * smooth(f / f_cut), cam[2] + rise * f / FPS),
                  lambda f: (0.0, 20.0, 1.0 + rise * f / FPS), 1, f_cut - 1, 22)
    _ = c
    c2 = track_cam(lambda f: (-0.5, -8.3, 1.6 + rise * f / FPS), lambda f: (0.0, -5.6, 1.3 + rise * f / FPS), f_cut, nf, 30)
    _ = c2
    fill((0.0, -8.0, 3.0), (0, -5.6, 1.4), power=60, size=2)
    return nf


# ============================ 7) 上空100km：大気圏スレスレ ============================
def space_floaters(r, nf, cam, n, seed0, area=((-5, 5), (-1, 6)), z=(-1.5, 3.5), rise=0.05, face="surprised", poses=None):
    out = []
    for k in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        z0 = r.uniform(*z)
        ph = r.uniform(0, 6.3)
        lk = giin(r, face)
        g = guy(seed0 + k, lk, poses or [("up", face), ("wave", face)], flail(0, 1, r.choice([8, 10, 12])), nf)
        spin = r.uniform(-12, 12)
        fc0 = face_to((x, y), cam) + r.uniform(-30, 30)

        def p(f, x=x, y=y, z0=z0, ph=ph):
            return (x + 0.1 * math.sin(f / 40 + ph), y, z0 + rise * f / FPS + bob(f, ph, 0.08))
        drive(g, p, nf, 0, rot_fn=lambda f, ph=ph, spin=spin, fc0=fc0: (0.25 * math.sin(f / 35 + ph), 0.2 * math.cos(f / 40 + ph),
                                                                         math.radians(-fc0 - spin * f / FPS)))
        out.append(p)
    return out


def u07_edge(nf):
    space_set()
    r = random.Random(44)
    cam = (0.0, -9.5, 1.2)
    space_floaters(r, nf, cam, 12, 700, face="surprised")
    c = W.camera(cam, (0.0, 10.0, -2.5), lens=22)
    _ = c
    c["orbit"] = 8
    fill((0.0, -6.0, 3.0), (0, 2.0, 1.0), power=120, size=4, col=(0.9, 0.95, 1.0))
    return nf


# ============================ 8) 上空100km：議員どうしの舌戦 ============================
def u08_debate(nf):
    space_set(seed=12)
    r = random.Random(45)
    cam = (0.0, -4.0, 1.8)
    # 左右の陣営（向かい合って言い合う）
    sides = {-1: [], 1: []}
    for side in (-1, 1):
        for k in range(5):
            x = side * (0.8 + 0.5 * (k % 3)) + r.uniform(-0.1, 0.1)
            y = 0.6 + 1.3 * (k // 3) + r.uniform(-0.2, 0.2) + 0.5 * (k % 3)
            z0 = r.uniform(-0.6, 0.8) + (0.0 if k else 0.3)
            sides[side].append([x, y, z0, []])
    # せりふ：(陣営, 何番目, 言葉, 嘘か)
    script = [(-1, 0, "あなたこそ\n嘘つきだ！", False), (1, 0, "私は嘘など\nついていない！", True), (-1, 1, "証拠は\nあるんだ！", False),
              (1, 1, "記憶に\nございません！", True), (-1, 0, "私は一度も\n嘘をついたことがない！", True),
              (1, 2, "あなたこそ！", False), (-1, 2, "国民のために\nやっている！", True), (1, 0, "私も\nです！", True)]
    t0 = 0.5
    cues = []
    for j, (side, k, txt, lie) in enumerate(script):
        f_say = fr(t0 + j * 1.15)
        cues.append((side, k, txt, lie, f_say))
        if lie:
            sides[side][k][3].append((f_say + 12, 1.0))
    for side in (-1, 1):
        for k, (x, y, z0, ev) in enumerate(sides[side]):
            lk = giin(r, "shout")
            says = [f for (s2, k2, _, _, f) in cues if s2 == side and k2 == k]
            lies = [f for f, _ in ev]

            def sch(f, says=says, lies=lies):
                if any(fl <= f < fl + 14 for fl in lies):
                    return 2
                if any(fs <= f < fs + 30 for fs in says):
                    return (f // 4) % 2
                return 3
            g = guy(720 + (side + 1) * 10 + k, lk, [("wave", "shout"), ("up", "shout"), ("up", "surprised"), ("down", "angry")], sch, nf)
            ph = r.uniform(0, 6.3)

            def p(f, x=x, y=y, z0=z0, ev=ev, ph=ph):
                return (x, y, z0 + lift(f, ev, step=12) + bob(f, ph, 0.06))
            sides[side][k].append(p)
            drive(g, p, nf, 135 if side < 0 else 225, wob=0.06, ph=ph)
    for side, k, txt, lie, f_say in cues:
        p = sides[side][k][4]
        bubble(txt, lambda f, p=p, side=side: Vector(p(f)) + Vector((side * -0.2, -0.3, 2.25)), f_say, f_say + 32, cam, h=0.6, nf=nf,
               red=lie)
        if lie:
            q = p(f_say + 12)
            poof((q[0], q[1], q[2] + 0.05), f_say + 12, seed=760 + f_say)
    c = W.camera(cam, (0.0, 1.3, 1.7), lens=18)
    _ = c
    c["orbit"] = 6
    cut(fr(5.0), (0.4, -4.6, 2.6), (0.0, 1.5, 2.1), lens=18, orbit=6, push=0.08)
    fill((0.0, -5.0, 3.0), (0, 1.0, 1.4), power=140, size=4, col=(0.95, 0.97, 1.0))
    return nf


# ============================ 9) 地上：「降りてこい！」 ============================
def news2_tex():
    return paper_tex("news_uso.png", [("速報", 120, (255, 230, 60)), ("議員 全員", 110, (255, 255, 255)), ("上空100kmに", 120, (255, 90, 80))],
                     size=(1200, 700), bg=(150, 15, 20))


def u09_ground(nf):
    FJ.morning()
    PF.crossing_set(seed=3)
    r = random.Random(46)
    W.box((0, 50, 18), (28, 10, 36), C.windows_mat("bld_x1", (0.80, 0.80, 0.82)), bevel=0)
    PF.sign((0, 44.8, 13.0), 13.0, 7.6, news2_tex(), "news_screen", emit=2.0)
    W.box((0, 44.95, 13.0), (13.8, 0.2, 8.3), W.mat("screen_frame", (0.1, 0.1, 0.1), 0.4), bevel=0)
    boards = ["降りてこい！", "本当のことを言え", "国会に帰れ", "嘘つき反対", "空より国民", "説明しろ"]
    for k in range(60):
        x, y = r.uniform(-7, 7), r.uniform(-1.5, 14)
        lk = BF.worker(r, r.choice(["shout", "angry", "shout"]), red=r.random() < 0.4, band=r.random() < 0.5)
        fc = face_to((x, y), (0, 44)) + r.uniform(-25, 25)
        a = person((x, y, 0), fc, seed=800 + k, look=lk, arms=("down", "up"), alt=("up", "up"), nf=nf, period=r.choice([7, 8, 9]))
        if r.random() < 0.5:
            jump_keys(a, 1, nf, period=16, h=r.uniform(0.15, 0.3), phase=r.randint(0, 15))
        if k % 3 == 0:
            txt = boards[(k // 3) % len(boards)]
            pth = paper_tex(f"uboard{(k // 3) % len(boards)}.png", [(txt, 92 if len(txt) <= 6 else 72, (200, 20, 20))], size=(640, 320),
                            border=(40, 40, 40))
            s = PF.sign((0.0, 0.05, 2.35), 0.62, 0.31, pth, f"ub{k}")
            s.parent = a
            s2 = PF.sign((0.0, 0.07, 2.35), 0.62, 0.31, pth, f"ubb{k}", rot_z=180)
            s2.parent = a
            st = W.box((0.0, 0.07, 2.0), (0.03, 0.03, 0.62), W.mat("stick", (0.6, 0.45, 0.3), 0.7), bevel=0)
            st.parent = a
    # 望遠鏡で空を見る人
    W.box((2.2, -2.6, 0.7), (0.06, 0.06, 1.4), W.mat("tripod", (0.2, 0.2, 0.2), 0.4), bevel=0)
    F._cyl(0.09, 0.12, 0.9, (2.2, -2.35, 1.55), W.mat("scope", (0.9, 0.9, 0.92), 0.3), rot=(math.radians(-55), 0, 0), verts=12)
    person((2.2, -3.1, 0), 0, seed=870, look=L(TANAKA, face="angry"), arms="hold")
    f_cut = fr(3.0)
    c = track_cam(lambda f: lerp3((-1.5, -10.0, 1.3), (-0.6, -7.0, 1.6), smooth(f / f_cut)),
                  lambda f: lerp3((0.0, 10.0, 2.5), (0.0, 44.0, 13.0), smooth(f / f_cut)), 1, f_cut - 1, 22)
    shake(c, 1, f_cut - 1, 0.5, seed=46)
    cut(f_cut, (1.5, 17.5, 1.7), (0.0, 6.0, 2.6), lens=24, orbit=4, push=0.1)
    fill((0.0, -6.0, 4.0), (0, 6.0, 1.5), power=200, size=5)
    fill((0.0, 15.0, 5.0), (0, 5.0, 1.5), power=450, size=6)
    return nf


# ============================ 10) 上空100km：本当のことを言うと 1m下がる ============================
def u10_truth(nf):
    space_set(seed=13)
    r = random.Random(47)
    cam = (0.6, -4.2, 1.9)
    space_floaters(r, nf, cam, 8, 900, area=((-4.5, 4.5), (2.0, 7.0)), z=(-0.5, 3.0), face="surprised")
    f_a, f_b, f_down = fr(0.8), fr(1.9), fr(2.6)
    ev = [(f_down, -1.0)]
    g = guy(880, ELDER, [("down", "worried"), ("pray", "worried"), ("down", "neutral")],
            lambda f: 0 if f < f_b else (1 if f < f_down + 20 else 2), nf)

    def p(f):
        return (0.0, 1.2, 0.3 + lift(f, ev, step=14) + bob(f, 0.3, 0.05))
    drive(g, p, nf, 190, wob=0.05)
    bubble("…本当は", lambda f: Vector(p(f)) + Vector((0.45, 0, 2.25)), f_a, f_b, cam, h=0.4, nf=nf)
    bubble("覚えて\nいます", lambda f: Vector(p(f)) + Vector((0.45, 0, 2.25)), f_b, f_down + 40, cam, h=0.46, nf=nf, key="oboete")
    FJ.sparkle_points([Vector((r.uniform(-0.4, 0.4), 1.2 + r.uniform(-0.2, 0.2), r.uniform(0.6, 2.0))) for _ in range(30)], f_down, 0.03, 0.5,
                      seed=881, life=(0.6, 1.2), name="truth", gold_ratio=1.0)
    # 2人目：「本当は 寝ていました」→ 下がる
    f_c = fr(3.6)
    ev2 = [(f_c + 16, -1.0)]
    g2 = guy(882, giin(r, "worried"), [("head", "worried"), ("down", "neutral")], lambda f: 0 if f < f_c + 16 else 1, nf)

    def p2(f):
        return (-1.6, 2.4, 1.2 + lift(f, ev2, step=14) + bob(f, 1.3, 0.05))
    drive(g2, p2, nf, 160, wob=0.05)
    bubble("本当は\n寝ていました", lambda f: Vector(p2(f)) + Vector((-0.3, 0, 2.25)), f_c, nf + 1, cam, h=0.44, nf=nf)
    W.camera(cam, (-0.3, 1.5, 1.4), lens=24)
    fill((0.0, -3.0, 3.0), (0, 1.2, 1.4), power=110, size=3, col=(0.95, 0.97, 1.0))
    return nf


# ============================ 11) 半月後：白状しながら降りてくる（雲を抜ける） ============================
def u11_down(nf):
    sky_set(hi=(0.22, 0.45, 0.85), lo=(0.80, 0.88, 0.98), cloud_z=-30.0, n=380, seed=10, sun_e=35)
    r = random.Random(48)
    fall = 1.2
    cam = (0.0, -6.5, 1.4)
    lines = ["本当は\n寝ていました", "本当は\n読んでいません", "本当は\n知っていました", "ごめん\nなさい", "本当は\nわかりません"]
    for k in range(12):
        x, y = r.uniform(-4.5, 4.5), r.uniform(-1.0, 6.0)
        z0 = r.uniform(-1.5, 4.0)
        ph = r.uniform(0, 6.3)
        talk = k < len(lines)
        f_say = 8 + k * 24 if talk else 10**6
        ev = [(f_say + 10, -1.0)] if talk else []
        g = guy(900 + k, giin(r, "worried"), [("pray", "worried"), ("down", "neutral"), ("head", "worried")],
                lambda f, f_say=f_say, ph=ph: 0 if f < f_say else 1 if f < f_say + 40 else 2 * ((f // 12) % 2), nf)

        def p(f, x=x, y=y, z0=z0, ph=ph, ev=ev):
            return (x, y, z0 - fall * f / FPS + lift(f, ev, step=12) + bob(f, ph, 0.06))
        drive(g, p, nf, face_to((x, y), cam) + r.uniform(-25, 25), wob=0.08, ph=ph)
        if talk:
            bubble(lines[k], lambda f, p=p: Vector(p(f)) + Vector((0.4, 0, 2.3)), f_say, f_say + 40, cam, h=0.9, nf=nf)
    # まわりを流れていく雲（上へ）
    cm = W.mat("cloud_puff", (1, 1, 1), 1.0)
    me = SG.ico_mesh()
    for k in range(40):
        o = bpy.data.objects.new(f"cp{k}", me)
        bpy.context.collection.objects.link(o)
        o.material_slots[0].link = 'OBJECT'
        o.material_slots[0].material = cm
        s = r.uniform(1.5, 4.0)
        o.scale = (s * 1.5, s, s * 0.6)
        x0, y0, z0 = r.uniform(-14, 14), r.uniform(4, 30), r.uniform(-14, 2)
        for f in range(1, nf + 2, 3):
            o.location = (x0, y0, z0 + 2.4 * fall * f / FPS - fall * f / FPS)
            o.keyframe_insert("location", frame=f)
    c = track_cam(lambda f: (cam[0], cam[1], cam[2] - fall * f / FPS), lambda f: (0.0, 6.0, 1.5 - fall * f / FPS), 1, nf, 24)
    _ = c
    fill((0.0, -6.0, 3.0), (0, 2.0, 1.4), power=60, size=4)
    return nf


# ============================ 12) 2か月後：国会に帰ってきた ============================
def u12_land(nf):
    BF.diet_building()
    r = random.Random(49)
    cam = (-1.5, -4.0, 1.7)
    # 降りてくる議員 → 階段に着地 → 深く頭を下げる
    landers = []
    for k in range(12):
        x = -5.0 + (k % 6) * 2.0 + r.uniform(-0.2, 0.2)
        y = 9.08 + (k // 6) * 0.76
        kk = min(9, max(0, round((10.6 - y) / 0.38)))
        zst = 0.18 * (10 - kk)
        f_land = 20 + k * 7
        g = guy(950 + k, giin(r, "worried"), [("up", "worried"), ("down", "worried"), ("down", "neutral")],
                lambda f, f_land=f_land: 0 if f < f_land else 1 if f < f_land + 30 else 2, nf)

        def p(f, x=x, y=y, zst=zst, f_land=f_land):
            if f >= f_land:
                return (x, y, zst)
            t = (f_land - f) / FPS
            return (x, y, zst + 3.0 * t + 0.6 * t * t)

        def rt(f, f_land=f_land):
            ang = 0 if f < f_land + 30 else 32 * smooth((f - f_land - 30) / 10)
            return (math.radians(-ang), 0, math.radians(-180))
        drive(g, p, nf, 180, rot_fn=rt)
        poof((x, y, zst + 0.05), f_land, seed=960 + k)
        landers.append((x, y, zst))
    # 下で待つ人たちと記者（フラッシュ）
    for k in range(28):
        x, y = r.uniform(-7, 7), r.uniform(1.5, 5.5)
        lk = BF.worker(r, r.choice(["angry", "shout", "neutral"]), band=r.random() < 0.3)
        a = person((x, y, 0), face_to((x, y), (0, 9)) + r.uniform(-20, 20), seed=980 + k, look=lk,
                   arms=r.choice(["hold", "down", "up"]))
        _ = a
    W.camera(cam, (0.0, 9.5, 2.6), lens=22)
    cut(fr(3.0), (2.4, 4.2, 1.4), (-0.5, 9.0, 1.9), lens=26, orbit=4, push=0.1)
    fill((0.0, 2.0, 5.0), (0, 9.0, 2.0), power=220, size=5)
    return nf


# ============================ 13) その夜：「…正直、前のほうがいい」 ============================
def u13_home(nf):
    home_set(2.6)
    cam = (0.3, -1.6, 1.5)
    f_q, f_a, f_angry = fr(0.4), fr(1.6), fr(3.0)
    wpos = (-0.55, 1.45, 0)
    wf = guy(5, WIFE, [("hold", "happy"), ("hold", "angry")], lambda f: 0 if f < f_angry else 1, nf)
    drive(wf, lambda f: wpos, nf, 120, every=nf)
    dress(wf, "w2", col=(0.30, 0.55, 0.75))
    bubble("この服\nどう？", lambda f: (wpos[0] - 0.1, wpos[1], 2.2), f_q, f_a + 6, cam, h=0.36, nf=nf, key="dou2")
    bubble("……", lambda f: (wpos[0] - 0.2, wpos[1], 2.2), f_angry + 4, nf + 1, cam, h=0.3, nf=nf, key="dots2")
    tp = (0.45, 1.65)
    tg = guy(6, TANAKA, [("down", "neutral"), ("head", "worried")], lambda f: 0 if f < f_angry else 1, nf)
    drive(tg, lambda f: (tp[0], tp[1], 0.0), nf, 230, every=nf)
    bubble("…正直、\n前のほうがいい", lambda f: (tp[0] + 0.3, tp[1], 2.12), f_a, nf + 1, cam, h=0.36, nf=nf)
    # 汗（青いしずく）
    sw = W.mat("sweat", (0.55, 0.80, 1.0), 0.1, emit=(0.5, 0.75, 1.0), emit_strength=1.0)
    for k in range(3):
        o = W.box((0, 0, -5), (0.05, 0.05, 0.08), sw, bevel=0.02, name=f"sw{k}")
        f0 = f_angry + 4 + k * 9
        for f in range(1, nf + 2, 2):
            u = ((f - f0) % 27) / 27 if f >= f0 else -1
            o.location = (tp[0] + 0.22 - 0.06 * k, tp[1] - 0.1, 1.75 - 0.35 * u) if u >= 0 else (0, 0, -5)
            o.keyframe_insert("location", frame=f)
    c = W.camera(cam, (0.0, 1.6, 1.45), lens=24)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (0.3 - 0.15 * u, -1.6 + 0.7 * u, 1.5)
        W.aim(c, Vector((0.0, 1.6, 1.45)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    fill((0.4, -0.6, 2.2), (0, 1.6, 1.5), power=80, col=(1.0, 0.88, 0.72))
    return nf


SCENES = {k: v for k, v in globals().items() if callable(v) and k[:1] == "u" and k[1:3].isdigit() and "_" in k}

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    W.reset()
    nf = TL.shot(name)["frames"]
    SCENES[name](nf)
    for cam in FJ.cams():
        cam["orbit"] = min(cam.get("orbit", 13.0) * 0.55, 8.0)
        cam["push"] = min(cam.get("push", 0.3), 0.18)
    if os.environ.get("DRY"):
        print("built", name, len(bpy.data.objects), "objects", flush=True)
        sys.exit(0)
    FJ.render(out, nf, step, first, last)
    print("rendered", name, flush=True)
