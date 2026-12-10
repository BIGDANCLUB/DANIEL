"""「もしも冬のボーナスがなかったら？」全場面の3D（Blender / bpy）。フェロモン版（PH-001）の部品とブロックの人を使う。
流れ：支給日の朝 → 0円 → とまどい → 家に請求 → 怒りで室温が上がる → 社長だけ出ていた → 怒りの声で窓がふるえる
→ ストライキ → 会社が止まる → 社内で大暴れ（書類の吹雪・床がゆれる）
→ 国会議員のボーナスも出ていた → 街中で大暴動 → 記者会見「もうダメだ！」 → 倍額支給 → 商店街で爆買い。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]"""
import importlib.util
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （フェロモン版より先に読み込む＝こちらの時間割を使わせる）

_spec = importlib.util.spec_from_file_location("ph_film", os.path.join(HERE, "..", "pheromone", "film.py"))
PF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PF)
FJ, C, W, F, SG, bpy = PF.FJ, PF.C, PF.W, PF.F, PF.SG, PF.bpy
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

FPS = TL.FPS
fr = C.frame_of
cut, fill = FJ.cut, PF.fill
L, actor, person, crowd_look, vis = PF.L, PF.actor, PF.person, PF.crowd_look, PF.vis
smooth, lerp3, track_cam, shake = PF.smooth, PF.lerp3, PF.track_cam, PF.shake
ASSETS = os.path.join(HERE, "assets")
FJ.ASSETS = ASSETS
FONT = FJ.FONT

TANAKA = {"hair": (0.20, 0.19, 0.18), "top": (0.90, 0.91, 0.93), "bottom": (0.14, 0.17, 0.28), "glasses": True}   # 田中さん 52歳・係長
SHACHO = {"hair": (0.78, 0.78, 0.76), "top": (0.12, 0.10, 0.10), "bottom": (0.12, 0.10, 0.10), "beard": True}      # 社長
WIFE = {"hair": (0.30, 0.24, 0.20), "top": (0.80, 0.55, 0.50), "bottom": (0.35, 0.32, 0.40), "long": True}
SHIRTS = [(0.90, 0.91, 0.93), (0.72, 0.80, 0.92), (0.95, 0.92, 0.86), (0.20, 0.22, 0.30), (0.55, 0.60, 0.68), (0.85, 0.70, 0.72),
          (0.35, 0.38, 0.45), (0.92, 0.85, 0.60)]
PANTS = [(0.14, 0.17, 0.28), (0.20, 0.20, 0.22), (0.30, 0.28, 0.26), (0.12, 0.12, 0.14)]
RED_SKIN = (0.86, 0.36, 0.30)        # 怒って真っ赤な顔


def worker(r, face="neutral", red=False, band=False):
    lk = {"top": r.choice(SHIRTS), "bottom": r.choice(PANTS), "hair": r.choice(PF.HAIRS), "long": r.random() < 0.4, "face": face}
    if red:
        lk["skin"] = RED_SKIN
    if band:
        lk["band"] = True
    return lk


# ---------- 画像（紙・看板） ----------
def font(px, w=900):
    f = ImageFont.truetype(FONT, px)
    try:
        f.set_variation_by_axes([w])
    except Exception:
        pass
    return f


def paper_tex(fname, lines, size=(600, 420), bg=(250, 250, 246), border=None):
    """lines = [(文字, 大きさ, 色)]。紙や看板の絵。"""
    p = os.path.join(ASSETS, fname)
    if os.path.exists(p):
        return p
    os.makedirs(ASSETS, exist_ok=True)
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle((8, 8, size[0] - 9, size[1] - 9), outline=border, width=10)
    n = len(lines)
    for i, (txt, px, col) in enumerate(lines):
        d.text((size[0] / 2, size[1] * (i + 0.5) / n), txt, font=font(px), fill=col, anchor="mm")
    im.save(p)
    return p


def meisai_tex():
    """賞与明細（0円）。"""
    p = os.path.join(ASSETS, "meisai0.png")
    if os.path.exists(p):
        return p
    os.makedirs(ASSETS, exist_ok=True)
    im = Image.new("RGB", (640, 440), (250, 250, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 629, 429), outline=(60, 90, 150), width=6)
    d.text((320, 52), "冬季賞与 支給明細書", font=font(40), fill=(40, 50, 80), anchor="mm")
    d.line((40, 92, 600, 92), fill=(60, 90, 150), width=3)
    d.text((70, 150), "支給額", font=font(42), fill=(40, 40, 40), anchor="lm")
    d.text((590, 250), "0円", font=font(190), fill=(220, 30, 30), anchor="rm")
    d.line((40, 360, 600, 360), fill=(60, 90, 150), width=3)
    d.text((320, 395), "（前年 412,000円）", font=font(32, 600), fill=(90, 90, 90), anchor="mm")
    im.save(p)
    return p


def crack_tex():
    """窓ガラスのひび（白い線、まわりは透明）。"""
    p = os.path.join(ASSETS, "crack.png")
    if os.path.exists(p):
        return p
    os.makedirs(ASSETS, exist_ok=True)
    r = random.Random(4)
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = 520, 560
    for k in range(16):
        a = 2 * math.pi * k / 16 + r.uniform(-0.15, 0.15)
        x, y = cx, cy
        for s in range(9):
            nx = x + math.cos(a) * r.uniform(40, 90)
            ny = y + math.sin(a) * r.uniform(40, 90)
            d.line((x, y, nx, ny), fill=(255, 255, 255, 235), width=r.choice([3, 4, 5]))
            if r.random() < 0.3:
                b = a + r.uniform(-1.0, 1.0)
                d.line((nx, ny, nx + math.cos(b) * 60, ny + math.sin(b) * 60), fill=(255, 255, 255, 200), width=3)
            x, y = nx, ny
            a += r.uniform(-0.3, 0.3)
    for rr in (60, 140, 250):
        pts = [(cx + rr * math.cos(t / 20 * 2 * math.pi) * r.uniform(0.85, 1.15), cy + rr * math.sin(t / 20 * 2 * math.pi) * r.uniform(0.85, 1.15))
               for t in range(21)]
        d.line(pts, fill=(255, 255, 255, 180), width=3)
    im.save(p)
    return p


def alpha_img_mat(name, path, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = max(emit, 1.0)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(tx.outputs["Alpha"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def qmark(loc, size=0.32, name="q", col=(1.0, 0.82, 0.15), text="?"):
    """頭の上の「？」（立体の文字）。"""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.size = size
    cu.extrude = 0.04
    cu.bevel_depth = 0.008
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(W.mat(f"qm_{col}", col, 0.4, emit=col, emit_strength=2.5))
    o.visible_shadow = False
    return o


def hide_until(o, f_on, f_off=None):
    s1 = tuple(o.scale)
    if f_on > 1:
        o.scale = (1e-4,) * 3
        o.keyframe_insert("scale", frame=1)
        o.keyframe_insert("scale", frame=f_on - 1)
    o.scale = s1
    o.keyframe_insert("scale", frame=f_on)
    if f_off:
        o.keyframe_insert("scale", frame=f_off - 1)
        o.scale = (1e-4,) * 3
        o.keyframe_insert("scale", frame=f_off)
    FJ.set_interp(o, 'CONSTANT')


# ---------- 会社（机・いす・照明は動かせるように1つずつ） ----------
DESKS = [(-6 + col * 3.0, 2.5 + row * 2.2) for row in range(3) for col in range(5) if not (row == 0 and col == 2)]


def desk(x, y, name, r):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, 0)
    top = W.mat("desk_white", (0.88, 0.88, 0.86), 0.5)
    leg = W.mat("desk_leg", (0.55, 0.56, 0.58), 0.4)
    mon = W.mat("monitor", (0.06, 0.06, 0.07), 0.3)
    scr = W.mat("screen_glow", (0.6, 0.75, 0.9), 0.3, emit=(0.55, 0.70, 0.90), emit_strength=1.2)
    paper = W.mat("papers", (0.97, 0.97, 0.95), 0.8)
    parts = [W.box((0, 0, 0.72), (1.4, 0.75, 0.04), top, bevel=0.01),
             W.box((0, 0.2, 0.95), (0.55, 0.04, 0.35), mon, bevel=0.01),
             W.box((0, 0.175, 0.95), (0.5, 0.01, 0.3), scr, bevel=0),
             W.box((0, 0.2, 0.76), (0.06, 0.06, 0.08), mon, bevel=0),
             W.box((-0.05, -0.12, 0.75), (0.42, 0.14, 0.02), mon, bevel=0.005),
             W.box((0.45, -0.05, 0.76 + 0.03 * r.randint(0, 3)), (0.24, 0.3, 0.04 + 0.03 * r.randint(0, 3)), paper, bevel=0)]
    for sx in (-1, 1):
        parts.append(W.box((sx * 0.66, 0, 0.36), (0.05, 0.7, 0.7), leg, bevel=0))
    for o in parts:
        o.parent = root
    return root


def chair(x, y, name):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, 0)
    m = W.mat("chair", (0.12, 0.12, 0.14), 0.7)
    for o in (W.box((0, 0, 0.45), (0.5, 0.5, 0.1), m, bevel=0.03), W.box((0, -0.24, 0.8), (0.5, 0.08, 0.6), m, bevel=0.03),
              W.box((0, 0, 0.22), (0.06, 0.06, 0.4), W.mat("desk_leg", (0.55, 0.56, 0.58), 0.4), bevel=0),
              W.box((0, 0, 0.04), (0.55, 0.08, 0.04), m, bevel=0), W.box((0, 0, 0.04), (0.08, 0.55, 0.04), m, bevel=0)):
        o.parent = root
    return root


def office(seed=6, people_desks=True, city=True):
    """会社のフロア。机・いす・天井の照明を返す（暴れる場面で動かす）。"""
    FJ.room((0.95, 0.93, 0.90), 1.0)
    FJ.window_sun(30, 200, 2.6)
    W.box((0, 4, -0.05), (24, 24, 0.1), W.mat("carpet", (0.36, 0.40, 0.46), 1.0), bevel=0)
    wall = W.mat("office_wall", (0.90, 0.89, 0.86), 0.9)
    W.box((0, 9.0, 0.5), (24, 0.2, 1.0), wall, bevel=0)
    W.box((0, 9.0, 2.85), (24, 0.2, 0.3), wall, bevel=0)
    W.box((0, 4, 3.05), (24, 24, 0.1), W.mat("ceiling_bright", (0.95, 0.95, 0.93), 0.9, emit=(0.95, 0.94, 0.90), emit_strength=0.7),
          bevel=0)
    if city:
        W.box((0, 9.35, 1.9), (40, 0.05, 2.0), W.mat("city_light", (0.70, 0.82, 0.95), 0.3, emit=(0.70, 0.82, 0.95), emit_strength=1.6),
              bevel=0)
    C.skyline(seed=seed, y_from=60, y_to=140, x=(-120, 120), n=30, hmin=20, hmax=70)
    for x in range(-11, 12, 2):
        W.box((x, 9.0, 1.9), (0.12, 0.22, 2.0), wall, bevel=0)
    W.box((-12.0, 4, 1.5), (0.2, 24, 3.0), wall, bevel=0)
    W.box((12.0, 4, 1.5), (0.2, 24, 3.0), wall, bevel=0)
    r = random.Random(seed)
    desks, chairs = [], []
    if people_desks:
        for k, (x, y) in enumerate(DESKS):
            desks.append(desk(x, y, f"desk{k}", r))
            chairs.append(chair(x, y - 0.6, f"chair{k}"))
    lights = []
    lm = W.mat("ceiling_light", (1, 1, 1), 0.3, emit=(1, 0.98, 0.94), emit_strength=3.0)
    for k in range(6):
        for j in range(2):
            o = W.box((0, 0, -0.3), (2.0, 0.4, 0.03), lm, bevel=0)
            piv = bpy.data.objects.new(f"lamp{k}{j}", None)
            bpy.context.collection.objects.link(piv)
            piv.location = (-9 + k * 3.6, 2.5 + 4.0 * j, 3.0)
            o.parent = piv
            for sx in (-1, 1):
                W.box((sx * 0.8, 0, -0.15), (0.01, 0.01, 0.3), W.mat("wire", (0.2, 0.2, 0.2), 0.5), bevel=0).parent = piv
            lights.append(piv)
    return desks, chairs, lights


def boss_desk(x=0.0, y=1.6):
    desk_m = W.mat("desk_white", (0.88, 0.88, 0.86), 0.5)
    W.box((x, y, 0.72), (1.8, 0.8, 0.04), desk_m, bevel=0.01)
    W.box((x, y, 0.36), (1.7, 0.7, 0.7), W.mat("desk_side", (0.78, 0.78, 0.76), 0.6), bevel=0.01)


def envelope(parent, loc, name):
    o = W.box(loc, (0.34, 0.015, 0.2), W.mat("envelope", (0.97, 0.96, 0.92), 0.7), bevel=0.003, name=name)
    o.parent = parent
    s = W.box((loc[0] + 0.09, loc[1] + 0.01, loc[2] + 0.04), (0.06, 0.005, 0.06), W.mat("stamp_red", (0.85, 0.1, 0.1), 0.6), bevel=0,
              name=f"{name}_s")
    s.parent = parent
    return [o, s]


def world_of(o, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    p = o.matrix_world.translation.copy()
    sc.frame_set(1)
    return p


def jump_keys(root, f0, f1, period=16, h=0.28, phase=0, every=2):
    """その場でぴょんぴょん跳ぶ（放物線）。"""
    base = root.location.copy()
    for f in range(max(1, f0 - 1), f1 + 1, every):
        if f < f0:
            z = 0.0
        else:
            u = ((f - f0 + phase) % period) / period
            z = h * 4 * u * (1 - u)
        root.location = (base.x, base.y, base.z + z)
        root.keyframe_insert("location", frame=f)
    root.location = base
    root.keyframe_insert("location", frame=f1 + 1)


def snow(nf, area, n=260, seed=3, z=(0.5, 9.0)):
    r = random.Random(seed)
    m = W.mat("snowflake", (1, 1, 1), 0.6, emit=(1, 1, 1), emit_strength=0.6)
    me = SG.ico_mesh()
    for k in range(n):
        o = bpy.data.objects.new(f"snow{k}", me)
        bpy.context.collection.objects.link(o)
        o.material_slots[0].link = 'OBJECT'
        o.material_slots[0].material = m
        o.visible_shadow = False
        s = r.uniform(0.018, 0.035)
        o.scale = (s, s, s)
        x0, y0 = r.uniform(*area[0]), r.uniform(*area[1])
        z0 = r.uniform(*z)
        v = r.uniform(0.5, 0.9)
        ph = r.uniform(0, 6.3)
        for f in range(1, nf + 1, 6):
            t = f / FPS
            zz = (z0 - v * t) % (z[1] - z[0]) + z[0]
            o.location = (x0 + 0.2 * math.sin(1.3 * t + ph), y0, zz)
            o.keyframe_insert("location", frame=f)


def money_stack(x, y, z, n, name):
    m = W.mat("bill", (0.80, 0.74, 0.58), 0.7)
    band = W.mat("bill_band", (0.95, 0.95, 0.92), 0.6)
    for k in range(n):
        W.box((x, y, z + 0.012 + 0.024 * k), (0.16, 0.076, 0.022), m, bevel=0.002, name=f"{name}{k}")
        W.box((x, y, z + 0.012 + 0.024 * k), (0.03, 0.078, 0.023), band, bevel=0, name=f"{name}b{k}")


# ============================ 冒頭：支給日の朝、全員が明細を掲げて喜ぶ → 0円に ============================
F_ON = fr(TL.T_VANISH)


def party(r, nf):
    """冒頭のお祝い：色とりどりの風船・三角の旗・まわる色つきライト（0円になった瞬間に消える）。"""
    cols = [(0.95, 0.15, 0.25), (1.0, 0.75, 0.05), (0.10, 0.50, 1.0), (0.20, 0.80, 0.35), (0.90, 0.30, 0.85), (1.0, 0.45, 0.05)]
    for k in range(30):
        x, y = r.uniform(-5.5, 5.5), r.uniform(1.0, 8.0)
        z = r.uniform(2.25, 2.7)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.2, location=(x, y, z))
        o = bpy.context.object
        o.scale = (1, 1, 1.2)
        bpy.ops.object.shade_smooth()
        c = cols[k % len(cols)]
        o.data.materials.append(W.mat(f"balloon{k % len(cols)}", c, 0.25, emit=c, emit_strength=0.25))
        W.box((x, y, (z + 3.05) / 2 - 0.12), (0.006, 0.006, 3.05 - z), W.mat("string", (0.9, 0.9, 0.9), 0.8), bevel=0, name=f"bs{k}")
        ph = r.uniform(0, 6.3)
        for f in range(1, nf + 1, 4):
            t = f / FPS
            o.location = (x + 0.05 * math.sin(1.4 * t + ph), y, z + 0.06 * math.sin(2.0 * t + ph))
            o.keyframe_insert("location", frame=f)
    # 三角の旗（天井の近くに3列）
    for row, y in enumerate((1.0, 3.6, 6.2)):
        for k in range(26):
            x = -6.5 + 0.5 * k
            c = cols[(k + row) % len(cols)]
            W.box((x, y, 2.78 - 0.04 * math.sin(math.pi * k / 25)), (0.24, 0.01, 0.24), W.mat(f"flag{(k + row) % len(cols)}", c, 0.5,
                  emit=c, emit_strength=0.4), rot=(0, math.radians(45), 0), bevel=0, name=f"fl{row}_{k}")
    # まわる色つきライト（赤・黄・青・緑）：0円の瞬間に消える
    for k, c in enumerate([(1.0, 0.2, 0.3), (1.0, 0.8, 0.2), (0.2, 0.5, 1.0), (0.3, 1.0, 0.4)]):
        bpy.ops.object.light_add(type='POINT', location=(0, 0, 2.6))
        L_ = bpy.context.object
        L_.data.color = c
        L_.data.shadow_soft_size = 0.6
        for f in range(1, nf + 1, 2):
            t = f / FPS
            a = 1.7 * t + k * math.pi / 2
            L_.location = (3.2 * math.cos(a), 2.5 + 2.4 * math.sin(a), 2.5)
            L_.keyframe_insert("location", frame=f)
            L_.data.energy = 450 if f < F_ON else 0
            L_.data.keyframe_insert("energy", frame=f)


def open_cam(f):
    if f <= F_ON:
        u = (f - 1) / (F_ON - 1)
        p = lerp3((-3.2, -10.5, 3.6), (0.15, -2.2, 1.62), smooth(u) * 0.75 + 0.25 * u)
        return (p[0] + 0.9 * math.sin(2.2 * u * math.pi) * (1 - u), p[1], p[2])      # 上から急降下しつつ、左右にうねる
    return lerp3((0.15, -2.2, 1.62), (0.35, -2.6, 1.7), smooth((f - F_ON) / 40))


def open_aim(f):
    if f <= F_ON:
        return lerp3((0.6, 3.0, 0.9), (0.0, 0.2, 1.62), smooth((f - 1) / (F_ON - 1)))
    return (0.0, 0.2, 1.62)


def b00_open(nf):
    desks, chairs, lights = office()
    boss_desk()
    r = random.Random(10)
    # 田中さん（まん中、カメラ向き）：明細の封筒を高くかかげて跳ぶ → 消えて、おどろく
    t1 = person((0.0, 0.2, 0), 180, seed=1, look=L(TANAKA, face="happy"), arms=("down", "up"), alt=("up", "up"), nf=nf, period=8)
    t2 = person((0.0, 0.2, 0), 180, seed=1, look=L(TANAKA, face="surprised"), arms=("down", "up"))
    vis(t1, [(1, True), (F_ON, False)])
    vis(t2, [(1, False), (F_ON, True)])
    jump_keys(t1, 1, F_ON - 1, period=14, h=0.5)
    envs = envelope(t1, (0.42, 0.05, 1.95), "env_t")
    envs_t2 = envelope(t2, (0.42, 0.05, 1.95), "env_t2")
    for o in envs_t2:
        o.scale = (1e-4,) * 3
    roots = []
    spots = [(-2.0, 0.8), (2.1, 0.6), (-3.6, 1.4), (3.4, 1.5), (-1.2, 3.5), (1.4, 3.6), (-4.5, 3.5), (4.4, 3.5), (-0.2, 5.6),
             (-2.9, 5.7), (2.8, 5.6), (-5.6, 5.8), (5.5, 5.7), (0.4, 7.8), (-3.2, 7.8), (3.3, 7.9), (-1.6, -0.9), (1.8, -1.0),
             (-6.5, 1.0), (6.4, 1.2), (-7.4, 3.6), (7.3, 3.4)]
    for k, (x, y) in enumerate(spots):
        fc = 180 + r.uniform(-35, 35)
        lk = worker(r, "happy")
        a1 = person((x, y, 0), fc, seed=20 + k, look=lk, arms=("down", "up"), alt=("up", "up") if k % 2 else ("wave", "up"), nf=nf,
                    period=r.choice([7, 8, 9]))
        a2 = person((x, y, 0), fc + r.uniform(-30, 30), seed=20 + k, look=dict(lk, face="surprised"), arms=r.choice(["down", "head", "cheek"]))
        vis(a1, [(1, True), (F_ON + r.randint(0, 3), False)])
        vis(a2, [(1, False), (F_ON + r.randint(0, 3), True)])
        jump_keys(a1, 1, F_ON + 3, period=r.choice([12, 14, 16]), h=r.uniform(0.35, 0.6), phase=r.randint(0, 12))
        envelope(a1, (0.42, 0.05, 1.95), f"env{k}")
        roots.append(a1)
    # 紙ふぶき（お祝いの気分）：大きめ・あざやか・ずっと降り続ける
    cols = [(0.98, 0.20, 0.35), (1.0, 0.78, 0.10), (0.15, 0.55, 1.0), (0.25, 0.85, 0.40), (0.95, 0.35, 0.85), (1.0, 0.50, 0.10),
            (0.20, 0.85, 0.90)]
    for k in range(380):
        ci = k % len(cols)
        o = W.box((0, 0, -5), (0.09, 0.06, 0.002), W.mat(f"confettiB{ci}", cols[ci], 0.45, emit=cols[ci], emit_strength=0.35),
                  bevel=0, name=f"cf{k}")
        o.visible_shadow = False
        x0, y0 = r.uniform(-5, 5), r.uniform(-1.0, 7)       # カメラの通り道（y<-1）には降らせない（レンズの前をふさぐ）
        z0 = r.uniform(0.0, 3.0)
        sp = r.uniform(0.45, 0.8)
        ph = r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            t = f / FPS
            o.location = (x0 + 0.25 * math.sin(2.1 * t + ph), y0 + 0.15 * math.cos(1.7 * t + ph), (z0 - sp * t) % 3.0)
            o.rotation_euler = (3.1 * t + ph, 2.3 * t, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    party(r, nf)
    # 消える瞬間：封筒が金色の粒になって飛び散る
    pts = []
    for k, a in enumerate(roots + [t1]):
        e = envs[0] if a is t1 else [c for c in a.children if c.name.startswith("env")][0]
        p = world_of(e, F_ON)
        for _ in range(8 if a is t1 else 5):
            pts.append(Vector((p.x + r.uniform(-0.12, 0.12), p.y + r.uniform(-0.03, 0.03), p.z + r.uniform(-0.07, 0.07))))
    for a in roots + [t1]:
        for c in a.children:
            if c.name.startswith("env"):
                c.keyframe_insert("scale", frame=F_ON - 1)
                c.scale = (1e-4,) * 3
                c.keyframe_insert("scale", frame=F_ON)
    FJ.sparkle_points(pts, F_ON, 0.035, 0.9, mode="out", seed=5, burst=0.9, center=(0.0, 0.2), gold_ratio=0.85)
    c = track_cam(open_cam, open_aim, 1, nf, 24)
    shake(c, 1, F_ON + 8, 1.6, seed=5)
    fill((0.8, -2.2, 2.4), (0, 0.2, 1.5), power=80)
    return nf


# ============================ 1) 同じ瞬間：明細は 0円 ============================
def b01_zero(nf):
    office()
    boss_desk()
    r = random.Random(11)
    person((0.0, 0.2, 0), 180, seed=1, look=L(TANAKA, face="surprised"), arms="pray")
    pap = PF.sign((0.0, -0.13, 1.22), 0.46, 0.32, meisai_tex(), "meisai", rot_x=72)
    _ = pap
    for k, (x, y, fc) in enumerate([(-1.7, 1.3, 160), (1.8, 1.4, 200), (-0.9, 3.4, 175), (1.2, 3.5, 185), (-3.0, 3.6, 150)]):
        lk = worker(r, "surprised")
        person((x, y, 0), fc, seed=30 + k, look=lk, arms=r.choice(["pray", "head", "cheek"]))
    W.camera((0.25, -2.1, 1.15), (0.0, 0.0, 1.02), lens=30)
    cut(fr(1.6), (-0.15, -1.75, 1.1), (0.0, 0.0, 1.05), lens=32, orbit=4, push=0.12)
    fill((0.4, -1.6, 2.0), (0, 0, 1.4), power=70)
    return nf


# ============================ 2) 10分後：？が止まらない ============================
def b02_confuse(nf):
    office()
    boss_desk()
    r = random.Random(12)
    qs = []
    t = person((0.0, 0.0, 0), 185, seed=1, look=L(TANAKA, face="worried"), arms="head")
    qs.append((t, (0.0, 0.0), 2.05))
    spots = [(-1.8, 0.9), (1.9, 0.8), (-3.4, 1.5), (3.3, 1.6), (-1.0, 3.5), (1.3, 3.6), (-4.4, 3.6), (4.3, 3.5), (-0.1, 5.6),
             (-2.8, 5.7), (2.9, 5.6), (-5.5, 5.8), (5.4, 5.7), (0.6, 7.8), (-3.0, 7.9), (3.4, 7.8)]
    for k, (x, y) in enumerate(spots):
        lk = worker(r, r.choice(["surprised", "worried", "neutral"]))
        way = PF.look_around(r, (x, y), r.randint(5, 25), nf, 180 + r.uniform(-60, 60), n=3)
        a = actor(40 + k, lk, way, nf, arms=r.choice(["down", "head", "cheek", "down"]))
        qs.append((a, (x, y), 2.0))
    for k, (a, (x, y), z) in enumerate(qs):
        q = qmark((x, y, z + 0.1), 0.5 if k else 0.6, f"q{k}")
        f0 = 8 + k * 3
        hide_until(q, f0)
        ph = r.uniform(0, 6.3)
        for f in range(f0, nf + 1, 2):
            tt = f / FPS
            q.location = (x, y, z + 0.18 + 0.06 * math.sin(4.0 * tt + ph))
            q.rotation_euler = (math.radians(90), 0, 0.35 * math.sin(2.5 * tt + ph))
            q.keyframe_insert("location", frame=f)
            q.keyframe_insert("rotation_euler", frame=f)
    W.camera((1.3, -3.4, 2.0), (0.0, 2.2, 1.45), lens=24)
    fill((0.5, -3.0, 2.6), (0, 1.5, 1.4), power=90)
    return nf


# ============================ 3) その夜：家にボーナス払いの請求 ============================
def living_room():
    FJ.room((0.95, 0.82, 0.62), 0.5)
    W.box((0, 2, -0.05), (10, 10, 0.1), W.mat("living_floor", (0.50, 0.36, 0.22), 0.6), bevel=0)
    W.box((0, 4.6, 1.4), (10, 0.15, 2.8), W.mat("living_wall", (0.90, 0.86, 0.76), 0.9), bevel=0)
    W.box((-3.5, 2, 1.4), (0.15, 10, 2.8), W.mat("living_wall", (0.90, 0.86, 0.76), 0.9), bevel=0)
    W.box((2.2, 4.5, 1.6), (1.4, 0.05, 1.1), W.mat("window_night", (0.3, 0.45, 0.65), 0.3, emit=(0.5, 0.65, 0.85), emit_strength=0.8),
          bevel=0)
    sofa = W.mat("sofa", (0.55, 0.42, 0.36), 0.9)
    W.box((0, 2.6, 0.22), (2.2, 0.85, 0.44), sofa, bevel=0.05)
    W.box((0, 3.0, 0.62), (2.2, 0.25, 0.75), sofa, bevel=0.05)
    for sx in (-1, 1):
        W.box((sx * 1.15, 2.6, 0.45), (0.2, 0.85, 0.5), sofa, bevel=0.05)
    W.box((0, 1.3, 0.22), (1.3, 0.7, 0.44), W.mat("low_table", (0.42, 0.30, 0.20), 0.6), bevel=0.02)
    C.point_light((-2.4, 3.6, 1.8), 60, (1.0, 0.80, 0.55), 0.3)
    W.box((-2.4, 3.6, 0.8), (0.08, 0.08, 1.6), W.mat("lamp_pole", (0.3, 0.3, 0.3), 0.4), bevel=0)
    W.box((-2.4, 3.6, 1.75), (0.45, 0.45, 0.35), W.mat("lamp_shade", (1.0, 0.9, 0.7), 0.6, emit=(1.0, 0.85, 0.6), emit_strength=2.0),
          bevel=0)


def b03_home(nf):
    living_room()
    r = random.Random(13)
    person((0.25, 2.55, 0.3), 180, seed=1, pose="sit", look=L(TANAKA, face="worried"), arms="head")
    person((-0.95, 1.9, 0), 150, seed=3, look=L(WIFE, face="worried"), arms="cheek")
    # 請求書が1枚ずつ机に落ちてくる
    texts = [("住宅ローン", "ボーナス払い", "182,000円"), ("自動車ローン", "ボーナス払い", "65,000円"), ("冷蔵庫", "分割 ボーナス払い", "38,000円")]
    for k, (a, b, c) in enumerate(texts):
        path = paper_tex(f"bill{k}.png", [(a, 64, (30, 30, 30)), (b, 50, (80, 80, 80)), (c, 96, (210, 30, 30))], size=(520, 380),
                         border=(200, 60, 60))
        s = PF.sign((0, 0, -5), 0.42, 0.31, path, f"bill{k}", rot_x=0)
        x, y = -0.32 + 0.33 * k, 1.2 + 0.05 * (k % 2)
        f0 = 20 + 28 * k
        for f in range(1, nf + 1, 1):
            u = min(1.0, max(0.0, (f - f0) / 10))
            z = 0.445 + 0.004 * k + (1 - u * u) * 1.2
            s.location = (x, y, z if f >= f0 else -5)
            s.rotation_euler = (math.radians(18 * (1 - u)), 0, math.radians(-12 + 12 * k + 40 * (1 - u)))
            s.keyframe_insert("location", frame=f)
            s.keyframe_insert("rotation_euler", frame=f)
    for k in range(6):
        W.box((-0.38 + 0.03 * k, 1.42 - 0.02 * k, 0.446 + 0.002 * k), (0.21, 0.297, 0.002), W.mat("papers", (0.97, 0.97, 0.95), 0.8),
              rot=(0, 0, math.radians(r.uniform(-20, 20))), bevel=0)
    W.camera((0.35, -0.85, 1.95), (0.0, 1.75, 0.3), lens=26)
    fill((0.8, 0.0, 2.0), (0, 2.0, 0.9), power=60, col=(1.0, 0.85, 0.7))
    return nf


# ============================ 4) 次の日：怒りで室温が上がる（頭から湯気） ============================
def thermometer(x, y, z, f0, f1, t0=22, t1=31):
    """壁の温度計：赤い柱がのびる。"""
    path = paper_tex("thermo_scale.png", [("35℃", 46, (30, 30, 30)), ("30℃", 46, (30, 30, 30)), ("25℃", 46, (30, 30, 30)),
                                          ("20℃", 46, (30, 30, 30))], size=(220, 720))
    PF.sign((x - 0.12, y, z), 0.22, 0.72, path, "thermo_scale")
    W.box((x + 0.06, y - 0.01, z), (0.06, 0.02, 0.74), W.mat("thermo_tube", (0.95, 0.95, 0.95), 0.3), bevel=0.01)
    W.box((x + 0.06, y - 0.03, z - 0.39), (0.1, 0.04, 0.1), W.mat("thermo_red", (0.9, 0.1, 0.1), 0.4, emit=(0.9, 0.1, 0.1),
                                                                  emit_strength=1.0), bevel=0.02)
    bar = W.box((0, 0, 0.5), (0.035, 0.02, 1.0), W.mat("thermo_red", (0.9, 0.1, 0.1), 0.4), bevel=0)
    piv = bpy.data.objects.new("thermo_piv", None)
    bpy.context.collection.objects.link(piv)
    piv.location = (x + 0.06, y - 0.035, z - 0.37)
    bar.parent = piv

    def h(t):          # 20℃ が下、35℃ が上（目盛り 0.72m）
        return max(0.02, (t - 18.0) / 18.0 * 0.72)
    for f in range(1, f1 + 2, 2):
        u = smooth((f - f0) / max(1, f1 - f0))
        piv.scale = (1, 1, h(t0 + (t1 - t0) * u))
        piv.keyframe_insert("scale", frame=f)


def steam(src, f0, nf, seed, z=1.85, every=5, size=(0.07, 0.12)):
    m = PF.pink_mat(0.35, (1.0, 1.0, 1.0), "steam", glow=0.6)
    return PF.body_plume(src, f0, nf, nf, every=every, rise=0.55, life=45, mat=m, seed=seed, name=f"st{seed}_", size=size,
                         z_lo=z, z_hi=z + 0.08, spread=0.08, swirl=0.1)


def b04_heat(nf):
    office()
    boss_desk()
    r = random.Random(14)
    t = person((0.0, 0.1, 0), 180, seed=1, look=L(TANAKA, face="angry", skin=RED_SKIN), arms="down", alt=("down", "up"), nf=nf,
               period=24)
    _ = t
    steam((0.0, 0.1), 10, nf, seed=1, every=3, size=(0.09, 0.15))
    spots = [(-1.8, 0.9), (1.9, 0.8), (-3.4, 1.5), (3.3, 1.6), (-1.0, 3.5), (1.3, 3.6), (-4.4, 3.6), (4.3, 3.5), (-0.1, 5.6),
             (-2.8, 5.7), (2.9, 5.6), (-5.5, 5.8), (5.4, 5.7), (0.6, 7.8), (-3.0, 7.9), (3.4, 7.8)]
    for k, (x, y) in enumerate(spots):
        lk = worker(r, "angry", red=r.random() < 0.7)
        person((x, y, 0), 180 + r.uniform(-30, 30), seed=40 + k, look=lk, arms=r.choice(["down", ("down", "up"), "down"]))
        steam((x, y), 6 + r.randint(0, 30), nf, seed=10 + k)
    # 壁の温度計（右の柱）
    W.box((2.6, -0.6, 1.5), (0.5, 0.5, 3.0), W.mat("office_wall", (0.90, 0.89, 0.86), 0.9), bevel=0)
    thermometer(2.6, -0.87, 1.55, 20, nf - 20)
    W.camera((0.9, -3.6, 1.75), (0.6, 0.6, 1.5), lens=26)
    cut(fr(2.6), (2.0, -2.3, 1.62), (2.55, -0.85, 1.5), lens=34, orbit=2, push=0.12)
    fill((0.6, -3.0, 2.5), (0, 0.5, 1.5), power=90)
    return nf


# ============================ 5) 3日後：社長のボーナスは出ていた ============================
def b05_reveal(nf):
    FJ.room((0.96, 0.88, 0.76), 0.9)
    FJ.window_sun(25, 200, 2.4)
    W.box((0, 2, -0.05), (12, 12, 0.1), W.mat("boss_carpet", (0.45, 0.12, 0.12), 1.0), bevel=0)
    wood = W.mat("boss_wood", (0.35, 0.20, 0.10), 0.45)
    W.box((0, 4.3, 1.5), (8, 0.15, 3.0), W.mat("boss_wall", (0.82, 0.74, 0.62), 0.9), bevel=0)
    W.box((-3.0, 2, 1.5), (0.15, 8, 3.0), W.mat("boss_wall", (0.82, 0.74, 0.62), 0.9), bevel=0)
    W.box((1.2, 4.2, 1.7), (2.8, 0.05, 1.6), W.mat("boss_window", (0.65, 0.80, 0.95), 0.3, emit=(0.65, 0.80, 0.95), emit_strength=1.5),
          bevel=0)
    W.box((0, 2.2, 0.75), (2.4, 1.0, 0.06), wood, bevel=0.02)
    W.box((0, 2.2, 0.37), (2.3, 0.9, 0.74), wood, bevel=0.02)
    s = person((0.0, 3.0, 0.3), 180, seed=5, pose="sit", look=L(SHACHO, face="happy"), arms="hold", alt=("hold", "up"), nf=nf, period=26)
    _ = s
    W.box((0, 3.35, 0.9), (0.7, 0.12, 1.2), W.mat("boss_chair", (0.10, 0.08, 0.07), 0.5), bevel=0.04)
    for k, (x, y, n) in enumerate([(-0.75, 2.05, 9), (-0.5, 2.25, 7), (-0.95, 2.35, 11), (0.55, 2.1, 8), (0.8, 2.3, 12), (0.6, 1.9, 6),
                                   (-0.2, 1.95, 5), (0.2, 1.95, 4)]):
        money_stack(x, y, 0.78, n, f"ms{k}")
    path = paper_tex("yakuin.png", [("役員賞与", 80, (120, 20, 20)), ("支給済", 110, (210, 30, 30))], size=(520, 380), border=(210, 30, 30))
    PF.sign((0.0, 1.66, 0.95), 0.36, 0.26, path, "yakuin", rot_x=75)
    r = random.Random(15)
    pts = [Vector((r.uniform(-1.0, 1.0), r.uniform(1.9, 2.4), r.uniform(0.85, 1.3))) for _ in range(60)]
    FJ.sparkle_points(pts, 10, 0.02, 0.3, seed=7, life=(1.0, 2.0), gold_ratio=0.9)
    FJ.sparkle_points(pts[:30], 70, 0.02, 0.3, seed=8, life=(1.0, 2.0), gold_ratio=0.9)
    # ドアのすきまから田中さんがのぞく（怒り）
    W.box((-2.95, 0.4, 1.1), (0.12, 1.0, 2.2), W.mat("boss_door", (0.30, 0.18, 0.09), 0.5), rot=(0, 0, math.radians(-40)), bevel=0.01)
    person((-2.55, 0.9, 0), 120, seed=1, look=L(TANAKA, face="angry", skin=RED_SKIN), arms="down")
    steam((-2.55, 0.9), fr(2.6), nf, seed=3, every=3)
    W.camera((1.1, -0.6, 1.5), (0.0, 2.4, 1.05), lens=26)
    cut(fr(2.6), (0.3, -0.6, 1.6), (-2.5, 0.95, 1.5), lens=34, orbit=2, push=0.1)
    fill((1.0, -0.2, 2.0), (0, 2.6, 1.1), power=70, col=(1.0, 0.88, 0.7))
    return nf


# ============================ 6) 怒りの声で窓がふるえる（外から窓ごしに） ============================
def b06_shout(nf):
    office(city=False)
    boss_desk()
    r = random.Random(16)
    shouters = [(0.0, 7.4, "T")] + [(r.uniform(-4.5, 4.5), r.uniform(1.0, 6.6), None) for _ in range(34)]
    for k, (x, y, tag) in enumerate(shouters):
        if tag == "T":
            lk = L(TANAKA, face="shout", skin=RED_SKIN)
        else:
            if abs(x) < 0.6 and y > 6.0:
                continue
            lk = worker(r, "shout", red=r.random() < 0.6)
        fc = math.degrees(math.atan2(0.3 - x, 11.0 - y)) + r.uniform(-8, 8)
        a = person((x, y, 0), fc, seed=50 + k, look=lk, arms=("down", "up"), alt=("up", "down") if k % 2 else ("up", "up"), nf=nf,
                   period=r.choice([10, 12, 14]))
        jump_keys(a, 1, nf, period=r.choice([20, 24]), h=0.06, phase=r.randint(0, 20))
    # 窓ガラス（ふるえて、ひびが入る）
    f_crack = fr(3.4)
    gl = W.box((0, 0, 0), (1.86, 0.02, 1.7), W.mat("window_glass", (0.85, 0.92, 0.98), 0.3, alpha=0.04), bevel=0)
    gl.location = (0.0, 9.12, 1.85)
    for f in range(1, nf + 1):
        amp = 0.004 + 0.02 * smooth(f / f_crack) if f < f_crack + 20 else 0.004
        gl.location = (0.0, 9.12 + amp * math.sin(f * 2.1), 1.85)
        gl.keyframe_insert("location", frame=f)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 9.1, 1.85), rotation=(math.radians(90), 0, 0))
    ck = bpy.context.object
    ck.scale = (1.86, 1.7, 1)
    ck.data.materials.append(alpha_img_mat("crack_m", crack_tex(), emit=1.2))
    ck.visible_shadow = False
    hide_until(ck, f_crack)
    # 声の波（光る輪が窓へ向かって広がる）
    rm = W.mat("voice_ring", (1.0, 0.55, 0.35), 0.5, emit=(1.0, 0.45, 0.25), emit_strength=3.0, alpha=0.55)
    for k in range(7):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.025, major_segments=48, minor_segments=6,
                                         location=(0, 4.5, 1.7), rotation=(math.radians(90), 0, 0))
        o = bpy.context.object
        o.data.materials.append(rm)
        o.visible_shadow = False
        f0 = 6 + k * 18
        for f in range(1, nf + 1, 2):
            u = (f - f0) / 26.0
            if u < 0 or u > 1:
                o.scale = (1e-4,) * 3
            else:
                o.scale = (0.3 + 1.2 * u,) * 3
                o.location = (0, 4.5 + 4.4 * u, 1.7)
                o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
    # ガラスのかけら（ひびが入った瞬間に少し飛ぶ）
    pts = [Vector((r.uniform(-0.8, 0.8), 9.15, r.uniform(1.1, 2.6))) for _ in range(40)]
    FJ.sparkle_points(pts, f_crack, 0.02, 0.6, seed=9, white=True, burst=0.4, center=(0.0, 8.0))
    c = W.camera((0.15, 11.2, 1.75), (0.0, 4.0, 1.55), lens=24)
    c["focus"] = (0.0, 7.4, 1.6)
    shake(c, f_crack - 2, f_crack + 14, 1.6, seed=3)
    c["keep"] = 1
    fill((0.0, 8.7, 2.6), (0, 6.0, 1.5), power=90, size=3)
    return nf


# ============================ 7) 1週間後：ストライキ（会社の前、雪） ============================
def b07_strike(nf):
    FJ.morning()
    W.box((0, 10, -0.05), (200, 200, 0.1), W.mat("asphalt_x", (0.30, 0.30, 0.32), 0.9), bevel=0)
    W.box((0, 4, 0.01), (40, 14, 0.04), W.mat("platform_sidewalk", (0.62, 0.61, 0.58), 0.9), bevel=0)
    bld = C.windows_mat("bld_x1", (0.80, 0.80, 0.82))
    W.box((0, 18, 20), (30, 12, 40), bld, bevel=0)
    W.box((0, 11.95, 1.6), (6.0, 0.1, 3.2), W.mat("entrance_glass", (0.20, 0.26, 0.32), 0.1), bevel=0)
    path = paper_tex("company.png", [("マルマル商事 本社", 110, (250, 250, 250))], size=(1400, 220), bg=(30, 50, 90))
    PF.sign((0, 11.85, 4.0), 6.0, 0.95, path, "company_sign")
    C.skyline(seed=3, y_from=60, y_to=160, x=(-160, 160), n=40, hmin=25, hmax=80)
    r = random.Random(17)
    boards = ["ボーナスを返せ！", "冬を返せ", "社長だけズルい", "団結", "スト決行中", "0円 反対", "家族を守れ", "ローンが払えない"]
    rows = [(x, y) for y in (6.2, 7.4, 8.6, 9.8) for x in (-5.2, -3.9, -2.6, -1.3, 0.0, 1.3, 2.6, 3.9, 5.2)]
    for k, (x0, y0) in enumerate(rows):
        x, y = x0 + r.uniform(-0.3, 0.3), y0 + r.uniform(-0.25, 0.25)
        lk = worker(r, r.choice(["shout", "angry", "shout"]), red=r.random() < 0.4, band=True)
        hold = k % 3 == 0
        a = person((x, y, 0), 180 + r.uniform(-12, 12), seed=60 + k, look=lk, arms=("down", "up"),
                   alt=("down", "up") if hold else ("up", "down"), nf=nf, period=r.choice([12, 14, 16]))
        _ = a
        if hold:
            txt = boards[(k // 3) % len(boards)]
            p = paper_tex(f"board{k}.png", [(txt, 92 if len(txt) <= 6 else 72, (200, 20, 20))], size=(640, 320), border=(40, 40, 40))
            PF.sign((x - 0.42, y - 0.08, 2.25), 0.62, 0.31, p, f"board{k}")
            W.box((x - 0.42, y - 0.06, 1.95), (0.03, 0.03, 0.62), W.mat("stick", (0.6, 0.45, 0.3), 0.7), bevel=0)
    # 先頭の田中さん（はちまき、こぶし）
    person((0.0, 4.6, 0), 180, seed=1, look=L(TANAKA, face="shout", skin=RED_SKIN, band=True), arms=("down", "up"), alt=("up", "up"),
           nf=nf, period=14)
    # 横断幕
    p = paper_tex("banner.png", [("冬のボーナス0円 断固反対", 120, (200, 20, 20))], size=(1800, 260), border=(200, 20, 20))
    PF.sign((0, 5.4, 1.35), 4.4, 0.62, p, "banner")
    for sx in (-1, 1):
        W.box((sx * 2.25, 5.42, 0.9), (0.04, 0.04, 1.8), W.mat("stick", (0.6, 0.45, 0.3), 0.7), bevel=0)
    snow(nf, ((-8, 8), (0, 12)), n=300)
    W.camera((-1.4, -0.6, 2.1), (0.0, 6.5, 1.7), lens=24)
    cut(fr(3.0), (1.2, 1.6, 1.4), (0.0, 4.6, 1.6), lens=30, orbit=3, push=0.12)
    fill((-1.0, -2.0, 3.0), (0, 6.0, 1.6), power=150, size=4)
    return nf


# ============================ 8) 同じ日：会社が止まった（電話が鳴りっぱなし） ============================
def b08_empty(nf):
    desks, chairs, lights = office()
    boss_desk()
    r = random.Random(18)
    person((0.0, 1.0, 0), 175, seed=5, look=L(SHACHO, face="worried"), arms="head", alt="cheek", nf=nf, period=30)
    red = W.mat("phone_lamp", (1.0, 0.1, 0.1), 0.3, emit=(1.0, 0.1, 0.1), emit_strength=6.0)
    for k, (x, y) in enumerate(DESKS):
        W.box((x - 0.45, y - 0.15, 0.78), (0.2, 0.16, 0.06), W.mat("phone", (0.15, 0.15, 0.16), 0.5), bevel=0.01)
        lamp = W.box((x - 0.45, y - 0.24, 0.82), (0.04, 0.02, 0.025), red, bevel=0)
        ph = r.randint(0, 12)
        for f in range(1, nf + 1, 3):
            lamp.scale = (1.0,) * 3 if ((f + ph) // 9) % 2 == 0 else (1e-4,) * 3
            lamp.keyframe_insert("scale", frame=f)
        FJ.set_interp(lamp, 'CONSTANT')
        for j in range(r.randint(4, 10)):           # 書類の山
            W.box((x + 0.1 + r.uniform(-0.1, 0.1), y - 0.1, 0.76 + 0.03 * j), (0.21, 0.297, 0.028), W.mat("papers", (0.97, 0.97, 0.95), 0.8),
                  rot=(0, 0, math.radians(r.uniform(-15, 15))), bevel=0)
    W.camera((-1.5, -2.2, 1.85), (0.0, 1.4, 1.2), lens=28)
    fill((-1.5, -3.0, 2.6), (0, 1.0, 1.5), power=70)
    return nf


# ============================ 9) 2週間後：社内で大暴れ（書類の吹雪・跳ねて床がゆれる） ============================
def riot(nf, t_off=0, seed=19):
    desks, chairs, lights = office()
    boss_desk()
    r = random.Random(seed)
    # 跳ねる人たち（着地のたびに床がゆれる）
    land = []
    P = 16
    crowd = [(0.0, 0.3, "T")] + [(x + r.uniform(-0.4, 0.4), y + r.uniform(-0.3, 0.3), None)
                                 for x in (-5.2, -3.6, -2.0, -0.6, 1.0, 2.4, 3.9, 5.4) for y in (1.4, 3.6, 5.8, 7.9)]
    for k, (x, y, tag) in enumerate(crowd):
        if any(abs(x - dx) < 0.75 and abs(y - dy) < 0.45 for dx, dy in DESKS):
            y += 0.9
        lk = L(TANAKA, face="shout", skin=RED_SKIN, band=True) if tag else worker(r, r.choice(["shout", "angry", "shout"]),
                                                                                    red=r.random() < 0.5, band=r.random() < 0.6)
        a = person((x, y, 0), 180 + r.uniform(-40, 40), seed=70 + k, look=lk, arms=("up", "up"), alt=("down", "up"), nf=nf,
                   period=P // 2)
        jump_keys(a, 1, nf, period=P, h=0.42 if tag else r.uniform(0.3, 0.45), phase=(t_off + (0 if r.random() < 0.8 else P // 2)) % P)
    land = [f for f in range(1, nf + 1) if (f + t_off) % P == 0]
    # 机がひっくり返る・いすが回って転がる
    flips = r.sample(range(len(desks)), 7)
    for j, k in enumerate(flips):
        d = desks[k]
        f0 = 10 + j * 26 - t_off
        x, y = d.location.x, d.location.y
        for f, rx, z, dx in ((max(1, f0 - 1), 0, 0, 0), (f0 + 4, -50, 0.45, 0.1), (f0 + 9, -95, 0.38, 0.25), (f0 + 12, -90, 0.38, 0.28)):
            d.location = (x + dx * (1 if j % 2 else -1), y - dx, z)
            d.rotation_euler = (math.radians(rx), 0, 0)
            d.keyframe_insert("location", frame=f)
            d.keyframe_insert("rotation_euler", frame=f)
    for k, ch in enumerate(chairs):
        x0, y0 = ch.location.x, ch.location.y
        ang = r.uniform(0, 6.3)
        sp = r.uniform(0.4, 0.9)
        for f in range(1, nf + 1, 2):
            t = (f + t_off) / FPS
            ch.location = (x0 + sp * t * math.cos(ang) * 0.6, y0 + sp * t * math.sin(ang) * 0.6, 0)
            ch.rotation_euler = (0, 0, r.uniform(0, 0.1) + 4.0 * t * (1 if k % 2 else -1))
            ch.keyframe_insert("location", frame=f)
            ch.keyframe_insert("rotation_euler", frame=f)
    # 天井の照明がゆれる（床がゆれるので）
    for k, lp in enumerate(lights):
        ph = r.uniform(0, 6.3)
        for f in range(1, nf + 1, 2):
            t = (f + t_off) / FPS
            amp = 7 + 5 * math.sin(0.5 * t)
            lp.rotation_euler = (math.radians(amp * math.sin(3.2 * t + ph)), math.radians(0.5 * amp * math.sin(2.3 * t + ph)), 0)
            lp.keyframe_insert("rotation_euler", frame=f)
    # 書類の吹雪（うずを巻いて舞う）
    pm = W.mat("papers", (0.97, 0.97, 0.95), 0.8)
    for k in range(260):
        o = W.box((0, 0, 0), (0.21, 0.297, 0.002), pm, bevel=0, name=f"pp{k}")
        o.visible_shadow = False
        R0 = r.uniform(0.6, 6.5)
        a0 = r.uniform(0, 6.3)
        w = r.uniform(0.5, 1.1) / max(1.0, R0 * 0.35)
        z0 = r.uniform(0.3, 2.9)
        zs = r.uniform(0.2, 0.6)
        cx, cy = 0.0, 4.0
        for f in range(1, nf + 1, 2):
            t = (f + t_off) / FPS
            a = a0 + w * t
            rr = R0 * (1 + 0.15 * math.sin(0.7 * t + a0))
            z = 0.2 + (z0 + zs * math.sin(1.3 * t + a0) * 2.0) % 2.8
            o.location = (cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8, z)
            o.rotation_euler = (2.7 * t + a0, 1.9 * t, a)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    # 着地のたびに、ほこりが床から舞う
    for j, f in enumerate(land[::2]):
        PF.pink_burst([(r.uniform(-5, 5), r.uniform(0.5, 8), 0.05) for _ in range(10)], f, size=0.03, rise=0.4, seed=300 + j, spread=0.4)
    return land


def b09_riot(nf):
    land = riot(nf, 0)
    c = W.camera((-1.6, -3.4, 2.1), (0.0, 2.5, 1.3), lens=22)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = f / nf
        c.location = (-1.6 + 2.6 * u, -3.4 + 1.0 * u, 2.1 - 0.3 * u)
        W.aim(c, Vector((0.0 + 0.6 * u, 2.5, 1.3)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    for f in land:                       # 着地のたびにカメラがゆれる（床がゆれる）
        if f > 3:
            shake(c, f - 1, min(nf, f + 5), 0.9, seed=f)
    fill((0.0, -2.8, 2.6), (0, 2.0, 1.5), power=110, size=3)
    return nf


def b10_peak(nf):
    land = riot(nf, 270)
    c = W.camera((-6.5, -2.0, 2.9), (0.5, 4.0, 1.0), lens=20)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (-6.5 + 2.0 * u, -2.0 - 0.6 * u, 2.9 - 0.1 * u)
        W.aim(c, Vector((0.5, 4.0, 1.0)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    for f in land:
        if f > 3:
            shake(c, f - 1, min(nf, f + 5), 0.7, seed=f)
    fill((-4.0, -1.0, 2.8), (0, 4.0, 1.2), power=140, size=4)
    return nf


# ============================ 11) 15日後：国会議員のボーナスは出ていた ============================
GIIN_HAIR = [(0.75, 0.75, 0.73), (0.55, 0.55, 0.54), (0.12, 0.11, 0.10), (0.85, 0.85, 0.83)]


def giin(r, face="happy"):
    """国会議員（紺のスーツ、白髪まじり）。"""
    suit = r.choice([(0.10, 0.12, 0.22), (0.14, 0.14, 0.16), (0.18, 0.20, 0.26)])
    return {"top": suit, "bottom": suit, "hair": r.choice(GIIN_HAIR), "glasses": r.random() < 0.4, "beard": r.random() < 0.15,
            "face": face}


def fat_envelope(parent, loc, name):
    """分厚い封筒（議員の賞与）。"""
    o = W.box(loc, (0.36, 0.09, 0.24), W.mat("envelope_fat", (0.93, 0.86, 0.62), 0.6), bevel=0.01, name=name)
    o.parent = parent
    s = W.box((loc[0], loc[1] + 0.05, loc[2] + 0.03), (0.2, 0.005, 0.06), W.mat("stamp_red", (0.85, 0.1, 0.1), 0.6), bevel=0,
              name=f"{name}_s")
    s.parent = parent
    return o


def diet_building():
    """国会のような建物（左右対称、まん中に段々の塔）。"""
    FJ.morning()
    W.box((0, 20, -0.05), (300, 300, 0.1), W.mat("plaza", (0.62, 0.60, 0.56), 0.9), bevel=0)
    stone = W.mat("diet_stone", (0.86, 0.82, 0.74), 0.8)
    dark = W.mat("diet_win", (0.28, 0.30, 0.34), 0.4)
    W.box((0, 22, 7), (56, 14, 14), stone, bevel=0)                    # 本体
    for k in range(-13, 14):                                           # 窓の列
        for z in (3.0, 6.5, 10.0):
            W.box((k * 2.0, 14.95, z), (0.8, 0.1, 1.8), dark, bevel=0)
    W.box((0, 14.2, 6), (14, 1.8, 12), stone, bevel=0)                 # まん中の玄関
    for k in range(-3, 4):                                             # 柱
        F._cyl(0.38, 0.38, 9.0, (k * 1.9, 11.9, 4.5), stone)
    W.box((0, 11.9, 9.4), (14.5, 1.4, 0.8), stone, bevel=0)
    W.box((0, 13.25, 3.8), (3.0, 0.1, 4.0), dark, bevel=0)             # とびら
    for k, (w, h, z) in enumerate([(10, 6, 17), (8, 4, 22), (6, 3, 25.5), (4, 2.5, 28.2), (2.2, 2.2, 30.5)]):   # 段々の塔
        W.box((0, 20, z), (w, w, h), stone, bevel=0)
    W.box((0, 20, 32.5), (0.6, 0.6, 2.0), stone, bevel=0)
    for k in range(10):                                                # 正面の階段（奥ほど高い）
        W.box((0, 10.6 - k * 0.38, 0.09 * (10 - k)), (16, 0.38, 0.18 * (10 - k)), stone, bevel=0)
    W.box((0, 12.3, 0.9), (16, 3.0, 1.8), stone, bevel=0)
    tree = W.mat("tree_green", (0.20, 0.38, 0.18), 0.9)
    for sx in (-1, 1):
        for k in range(5):
            x = sx * (11 + k * 4.0)
            F._cyl(0.15, 0.15, 2.0, (x, 4.0, 1.0), W.mat("trunk", (0.35, 0.25, 0.15), 0.9))
            W.box((x, 4.0, 3.0), (2.4, 2.4, 2.4), tree, bevel=0.3)
    C.skyline(seed=8, y_from=90, y_to=180, x=(-200, 200), n=30, hmin=20, hmax=60)


def b11_diet(nf):
    diet_building()
    r = random.Random(21)
    roots = []
    def stair_z(y):
        k = min(9, max(0, round((10.6 - y) / 0.38)))
        return 0.18 * (10 - k)
    spots = [(0.0, 7.94)] + [(x + r.uniform(-0.2, 0.2), y) for x, y in
                             [(-1.5, 7.56), (1.5, 7.56), (-3.0, 8.32), (3.0, 8.32), (-0.8, 9.08), (0.8, 9.08), (-4.4, 7.94),
                              (4.4, 7.94), (-2.2, 9.46), (2.2, 9.46), (-5.6, 8.7), (5.6, 8.7), (-3.6, 10.22), (0.0, 10.22), (3.6, 10.22)]]
    spots = [(x, y, stair_z(y)) for x, y in spots]
    z0 = spots[0][2]
    for k, (x, y, z) in enumerate(spots):
        lk = giin(r)
        a = person((x, y, z), 180 + r.uniform(-15, 15), seed=80 + k, look=lk, arms=("down", "up"), alt=("up", "up") if k % 2 else ("wave", "up"),
                   nf=nf, period=r.choice([8, 9, 10]))
        jump_keys(a, 1, nf, period=r.choice([14, 16, 18]), h=r.uniform(0.12, 0.22), phase=r.randint(0, 12))
        fat_envelope(a, (0.42, 0.05, 1.95), f"fenv{k}")
        roots.append(a)
    pts = []
    for a in roots:
        p = a.location
        for _ in range(6):
            pts.append(Vector((p.x + 0.4 + r.uniform(-0.25, 0.25), p.y + r.uniform(-0.1, 0.1), p.z + 1.95 + r.uniform(-0.2, 0.3))))
    FJ.sparkle_points(pts, 8, 0.03, 0.5, seed=21, life=(1.0, 2.0), gold_ratio=0.9)
    FJ.sparkle_points(pts[::2], 60, 0.03, 0.5, seed=22, life=(1.0, 2.0), gold_ratio=0.9)
    FJ.sparkle_points(pts[1::2], 100, 0.03, 0.5, seed=23, life=(1.0, 2.0), gold_ratio=0.9)
    # 札束が舞う
    m = W.mat("bill", (0.80, 0.74, 0.58), 0.7)
    for k in range(70):
        o = W.box((0, 0, -5), (0.16, 0.076, 0.002), m, bevel=0, name=f"bf{k}")
        o.visible_shadow = False
        bx, by, bz = r.uniform(-6, 6), r.uniform(6.5, 9.5), r.uniform(3.0, 6.0)
        sp, ph = r.uniform(0.35, 0.6), r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            tt = f / FPS
            o.location = (bx + 0.3 * math.sin(1.9 * tt + ph), by - 0.3 * tt, max(0.05, bz - sp * tt))
            o.rotation_euler = (2.9 * tt + ph, 2.1 * tt, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    c = track_cam(lambda f: lerp3((-2.5, -16.0, 1.6), (-0.6, -4.0, 2.6), smooth(f / fr(2.6))),
                  lambda f: lerp3((0.0, 15.0, 9.0), (0.0, 8.0, 3.2), smooth(f / fr(2.6))), 1, fr(2.6) - 1, 24)
    _ = c
    cut(fr(2.6), (0.7, 5.3, z0 + 1.65), (0.15, 7.94, z0 + 1.6), lens=30, orbit=3, push=0.12)
    fill((0.0, 3.0, 4.0), (0, 8.0, 2.8), power=160, size=4)
    return nf


# ============================ 12) 16日後：街中で大暴動（交差点・車がゆれる） ============================
def car(x, y, rz, col, name):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, math.radians(rz))
    m = W.mat(f"{name}_body", col, 0.35)
    glass = W.mat("car_glass", (0.08, 0.10, 0.12), 0.2)
    tire = W.mat("tire", (0.05, 0.05, 0.05), 0.8)
    parts = [W.box((0, 0, 0.62), (1.8, 4.4, 0.75), m, bevel=0.12), W.box((0, -0.3, 1.25), (1.6, 2.2, 0.6), glass, bevel=0.1)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(W.box((sx * 0.85, sy * 1.4, 0.33), (0.25, 0.66, 0.66), tire, bevel=0.08))
    for o in parts:
        o.parent = root
    return root


def news_tex():
    return paper_tex("news.png", [("速報", 120, (255, 230, 60)), ("国会議員のボーナス", 96, (255, 255, 255)), ("1人 約300万円", 120, (255, 90, 80))],
                     size=(1200, 700), bg=(150, 15, 20))


def b12_city(nf):
    FJ.morning()
    PF.crossing_set(seed=3)
    r = random.Random(22)
    # ビルの大きな画面にニュース
    W.box((0, 50, 18), (28, 10, 36), C.windows_mat("bld_x1", (0.80, 0.80, 0.82)), bevel=0)
    PF.sign((0, 44.8, 13.0), 13.0, 7.6, news_tex(), "news_screen", emit=2.0)
    W.box((0, 44.95, 13.0), (13.8, 0.2, 8.3), W.mat("screen_frame", (0.1, 0.1, 0.1), 0.4), bevel=0)
    # ゆれる車（まわりで人が押す）
    cars = [car(-5.5, 0.5, 8, (0.85, 0.85, 0.85), "rcar0"), car(5.5, 2.0, -12, (0.65, 0.12, 0.12), "rcar1"),
            car(-6.8, 8.0, 95, (0.15, 0.20, 0.35), "rcar2")]
    for k, cr in enumerate(cars):
        ph = k * 5
        base = cr.rotation_euler.copy()
        for f in range(1, nf + 1, 2):
            amp = 4 + 7 * smooth((f - 20) / 100)
            cr.rotation_euler = (math.radians(0.3 * amp * math.sin(2 * math.pi * (f + ph) / 22)),
                                 math.radians(amp * math.sin(2 * math.pi * (f + ph) / 22)), base.z)
            cr.keyframe_insert("rotation_euler", frame=f)
        a = cr.rotation_euler.z
        for j in range(8):                          # 車を囲んで押す人
            sgn = 1 if j < 4 else -1
            ly = -1.6 + 1.05 * (j % 4)
            lx = sgn * 1.45
            wx = cr.location.x + lx * math.cos(a) - ly * math.sin(a)
            wy = cr.location.y + lx * math.sin(a) + ly * math.cos(a)
            fc = math.degrees(math.atan2(cr.location.x - wx, cr.location.y - wy))
            lk = worker(r, r.choice(["shout", "angry"]), red=r.random() < 0.5, band=r.random() < 0.6)
            pp = person((wx, wy, 0), fc, seed=100 + k * 8 + j, look=lk, arms="hold", alt="up", nf=nf, period=11 + j % 3)
            _ = pp
    # 行進する人たち（プラカード、こちらへ）
    boards = ["議員だけズルい", "ボーナスを返せ！", "冬を返せ", "国も同罪", "0円 反対", "家族を守れ"]
    for k in range(46):
        x0 = r.uniform(-3.6, 2.2)
        y0 = r.uniform(11.0, 24.0)
        lk = worker(r, r.choice(["shout", "angry", "shout"]), red=r.random() < 0.45, band=r.random() < 0.7)
        sp = r.uniform(0.55, 0.85)
        way = [(1, x0, y0), (nf, x0 + r.uniform(-0.5, 0.5), y0 - sp * nf / FPS)]
        a = actor(130 + k, lk, way, nf, period=8)
        if k % 3 == 0:
            txt = boards[(k // 3) % len(boards)]
            pth = paper_tex(f"cboard{k % 18}.png", [(txt, 92 if len(txt) <= 6 else 72, (200, 20, 20))], size=(640, 320), border=(40, 40, 40))
            s = PF.sign((0.0, 0.05, 2.35), 0.62, 0.31, pth, f"cboard{k}")
            s.rotation_euler = (math.radians(90), 0, 0)
            s.parent = a
            st = W.box((0.0, 0.07, 2.0), (0.03, 0.03, 0.62), W.mat("stick", (0.6, 0.45, 0.3), 0.7), bevel=0)
            st.parent = a
    # その場で跳ねて叫ぶ人たち（手前）
    for k in range(16):
        x, y = r.uniform(0.5, 3.6), r.uniform(-2.0, 1.5)
        lk = worker(r, "shout", red=r.random() < 0.5, band=r.random() < 0.7)
        a = person((x, y, 0), 180 + math.degrees(math.atan2(-x, 6)) * 0.3, seed=200 + k, look=lk, arms=("down", "up"), alt=("up", "up"),
                   nf=nf, period=r.choice([7, 8, 9]))
        jump_keys(a, 1, nf, period=16, h=r.uniform(0.25, 0.4), phase=r.randint(0, 15))
    # ごみ箱がころがる・ビラが舞う
    bin_m = W.mat("trash_bin", (0.25, 0.45, 0.30), 0.6)
    for k in range(5):
        o = F._cyl(0.25, 0.25, 0.7, (0, 0, 0), bin_m, verts=12)
        x0, y0 = r.uniform(-3, 2), r.uniform(-1, 6)
        d = r.choice([-1, 1])
        for f in range(1, nf + 1, 2):
            tt = f / FPS
            o.location = (x0 + d * 0.9 * tt, y0 - 0.3 * tt, 0.25)
            o.rotation_euler = (math.radians(90), d * 3.6 * tt, 0)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    cols = [(0.97, 0.97, 0.95), (0.98, 0.90, 0.40), (0.95, 0.55, 0.55)]
    for k in range(180):
        o = W.box((0, 0, -5), (0.21, 0.297, 0.002), W.mat(f"flyer{k % 3}", cols[k % 3], 0.8), bevel=0, name=f"fl{k}")
        o.visible_shadow = False
        x0, y0, z0 = r.uniform(-9, 9), r.uniform(-2, 18), r.uniform(0.5, 7.0)
        w, ph = r.uniform(0.6, 1.4), r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            tt = f / FPS
            o.location = (x0 + 1.2 * math.sin(w * tt + ph) + 0.6 * tt, y0 + 0.8 * math.cos(0.7 * w * tt + ph),
                          0.15 + (z0 + 0.8 * math.sin(1.1 * tt + ph)) % 7.0)
            o.rotation_euler = (2.5 * tt + ph, 1.7 * tt, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    f_cut = fr(4.2)
    c = track_cam(lambda f: lerp3((1.5, -9.0, 2.4), (0.6, -6.5, 2.0), smooth(f / f_cut)),
                  lambda f: lerp3((-2.0, 12.0, 3.2), (-1.0, 8.0, 1.8), smooth(f / f_cut)), 1, f_cut - 1, 22)
    shake(c, 1, f_cut - 1, 0.6, seed=12)
    c2 = cut(f_cut, (-1.2, -4.2, 2.4), (-5.5, 0.5, 1.0), lens=24, orbit=3, push=0.12)
    _ = c2
    fill((0.0, -6.0, 4.0), (0, 6.0, 1.5), power=200, size=5)
    return nf


# ============================ 13) その夜：記者会見「もうダメだ！」 ============================
def b13_giveup(nf):
    FJ.room((0.80, 0.84, 0.95), 0.6)
    W.box((0, 2, -0.05), (16, 16, 0.1), W.mat("press_floor", (0.30, 0.28, 0.30), 0.9), bevel=0)
    W.box((0, 3.4, 1.8), (10, 0.15, 3.6), W.mat("press_back", (0.12, 0.22, 0.48), 0.7), bevel=0)
    pth = paper_tex("kaiken.png", [("緊急記者会見", 150, (255, 255, 255))], size=(1600, 260), bg=(20, 40, 95))
    PF.sign((0, 3.3, 2.75), 3.6, 0.58, pth, "kaiken")
    # 台と（議員と社長）
    W.box((0, 1.95, 0.5), (0.8, 0.5, 1.0), W.mat("podium", (0.45, 0.30, 0.18), 0.5), bevel=0.02)
    for k, x in enumerate((-0.25, 0.0, 0.25)):
        W.box((x * 0.8, 2.15, 1.12), (0.04, 0.04, 0.26), W.mat("mic", (0.08, 0.08, 0.08), 0.4), rot=(math.radians(25), 0, 0), bevel=0.01)
    r = random.Random(23)
    f_bow = fr(2.2)
    folks = [((0.0, 2.6), dict(giin(r, "surprised"), hair=(0.85, 0.85, 0.83), glasses=True)), ((-1.3, 2.6), L(SHACHO, face="surprised"))]
    for k, ((x, y), lk) in enumerate(folks):
        a = person((x, y, 0), 180, seed=300 + k, look=lk, arms="head", alt="up", nf=f_bow, period=9)
        b = person((x, y, 0), 180, seed=300 + k, look=dict(lk, face="worried"), arms="down")
        vis(a, [(1, True), (f_bow, False)])
        vis(b, [(1, False), (f_bow, True)])
        for f, ang in ((f_bow, 0), (f_bow + 8, 33), (nf, 35)):          # 深く頭を下げる
            b.rotation_euler = (math.radians(-ang), 0, math.radians(180))
            b.keyframe_insert("rotation_euler", frame=f)
        b.location = (x, y + 0.0, 0)
    # 記者（手前の後ろ姿）とカメラのフラッシュ
    flashes = []
    for k in range(12):
        sx = -1 if k < 6 else 1
        x = sx * (1.9 + 0.75 * (k % 3)) + r.uniform(-0.1, 0.1)
        y = -0.9 + 0.9 * ((k % 6) // 3) + r.uniform(-0.1, 0.1)
        fc = math.degrees(math.atan2(-0.6 - x, 2.6 - y))
        lk = worker(r, "neutral")
        a = person((x, y, 0), fc, seed=320 + k, look=lk, arms="hold")
        cm = W.box((0, 0.45, 1.05), (0.25, 0.2, 0.2), W.mat("press_cam", (0.06, 0.06, 0.06), 0.4), bevel=0.02)
        cm.parent = a
        fo = W.box((0, 0.56, 1.25), (0.14, 0.02, 0.08), W.mat("flash", (1, 1, 1), 0.3, emit=(1, 1, 1), emit_strength=30.0), bevel=0)
        fo.parent = a
        flashes.append(fo)
    all_t = []
    for k, o in enumerate(flashes):
        times = sorted(r.sample(range(4, nf - 3), 6) + [f_bow + r.randint(0, 6)])
        all_t += times
        o.scale = (1e-4,) * 3
        o.keyframe_insert("scale", frame=1)
        for f in times:
            o.scale = (1e-4,) * 3
            o.keyframe_insert("scale", frame=f - 1)
            o.scale = (1.0,) * 3
            o.keyframe_insert("scale", frame=f)
            o.scale = (1e-4,) * 3
            o.keyframe_insert("scale", frame=f + 2)
        FJ.set_interp(o, 'CONSTANT')
    # フラッシュの光（ステージ全体がぱっと明るくなる）
    fl = C.point_light((0.0, 0.6, 2.2), 0.0, (1.0, 1.0, 1.0), 0.3)
    fl.data.energy = 0.0
    fl.data.keyframe_insert("energy", frame=1)
    for f in sorted(set(all_t)):
        fl.data.energy = 0.0
        fl.data.keyframe_insert("energy", frame=f - 1)
        fl.data.energy = 900.0
        fl.data.keyframe_insert("energy", frame=f)
        fl.data.energy = 0.0
        fl.data.keyframe_insert("energy", frame=f + 2)
    FJ.set_interp(fl.data, 'CONSTANT')
    c = W.camera((0.1, -2.0, 1.9), (-0.45, 2.6, 1.5), lens=28)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (0.1 - 0.1 * u, -2.0 + 0.7 * u, 1.9 - 0.05 * u)
        W.aim(c, Vector((-0.45, 2.6, 1.5 - 0.25 * smooth((f - f_bow) / 12))))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    shake(c, f_bow, f_bow + 10, 1.2, seed=13)
    fill((0.0, -1.0, 3.0), (-0.6, 2.2, 1.4), power=120, size=3)
    return nf


# ============================ 14) 3週間後：ボーナス倍額支給 ============================
def meisai2_tex():
    p = os.path.join(ASSETS, "meisai2.png")
    if os.path.exists(p):
        return p
    os.makedirs(ASSETS, exist_ok=True)
    im = Image.new("RGB", (640, 440), (250, 250, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 629, 429), outline=(60, 90, 150), width=6)
    d.text((320, 52), "冬季賞与 支給明細書", font=font(40), fill=(40, 50, 80), anchor="mm")
    d.line((40, 92, 600, 92), fill=(60, 90, 150), width=3)
    d.text((70, 150), "支給額", font=font(42), fill=(40, 40, 40), anchor="lm")
    d.text((600, 280), "824,000円", font=font(104), fill=(30, 30, 30), anchor="rm")
    d.line((40, 360, 600, 360), fill=(60, 90, 150), width=3)
    d.text((320, 395), "（前年 412,000円 の 2倍）", font=font(32, 600), fill=(90, 90, 90), anchor="mm")
    d.ellipse((440, 104, 590, 214), outline=(220, 30, 30), width=8)
    d.text((515, 159), "倍額", font=font(58), fill=(220, 30, 30), anchor="mm")
    im.save(p)
    return p


def b14_double(nf):
    office()
    boss_desk()
    r = random.Random(24)
    f_cut = fr(1.8)
    t1 = person((0.0, 0.2, 0), 180, seed=1, look=L(TANAKA, face="happy"), arms="pray")
    t2 = person((0.0, 0.2, 0), 180, seed=1, look=L(TANAKA, face="happy"), arms=("up", "up"), alt=("wave", "up"), nf=nf, period=8)
    vis(t1, [(1, True), (f_cut, False)])
    vis(t2, [(1, False), (f_cut, True)])
    jump_keys(t2, f_cut, nf, period=14, h=0.3)
    sl = PF.sign((0.0, -0.13, 1.22), 0.46, 0.32, meisai2_tex(), "meisai2", rot_x=72)
    hide_until(sl, 1, f_cut)
    spots = [(-1.8, 0.9), (1.9, 0.8), (-3.4, 1.5), (3.3, 1.6), (-1.0, 3.5), (1.3, 3.6), (-4.4, 3.6), (4.3, 3.5), (-0.1, 5.6),
             (-2.8, 5.7), (2.9, 5.6), (-5.5, 5.8), (5.4, 5.7), (0.6, 7.8), (-3.0, 7.9), (3.4, 7.8)]
    for k, (x, y) in enumerate(spots):
        a = person((x, y, 0), 180 + r.uniform(-30, 30), seed=40 + k, look=worker(r, "happy"), arms=("down", "up"),
                   alt=("up", "up") if k % 2 else ("wave", "up"), nf=nf, period=r.choice([7, 8, 9]))
        jump_keys(a, f_cut, nf, period=r.choice([12, 14, 16]), h=r.uniform(0.15, 0.32), phase=r.randint(0, 12))
        envelope(a, (0.42, 0.05, 1.95), f"denv{k}")
    cols = [(0.95, 0.30, 0.35), (0.98, 0.80, 0.20), (0.30, 0.60, 0.95), (0.40, 0.85, 0.50), (0.98, 0.98, 0.95)]
    for k in range(160):
        o = W.box((0, 0, -5), (0.05, 0.035, 0.002), W.mat(f"confetti{k % 5}", cols[k % 5], 0.5), bevel=0, name=f"dcf{k}")
        o.visible_shadow = False
        x0, y0 = r.uniform(-4, 4), r.uniform(-0.6, 6)
        z0 = r.uniform(2.6, 4.2)
        sp, ph = r.uniform(0.5, 0.8), r.uniform(0, 6.3)
        for f in range(f_cut - 1, nf + 1, 3):
            t = (f - f_cut) / FPS
            o.location = (x0 + 0.25 * math.sin(2.1 * t + ph), y0, max(0.01, z0 - sp * max(0, t))) if f >= f_cut else (0, 0, -5)
            o.rotation_euler = (3.1 * t + ph, 2.3 * t, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    pts = [Vector((r.choice([-1, 1]) * r.uniform(0.3, 0.5), r.uniform(-0.2, 0.0), r.uniform(0.95, 1.5))) for _ in range(40)]
    FJ.sparkle_points(pts, 14, 0.025, 0.8, mode="out", seed=24, burst=0.9, center=(0.0, 0.2), gold_ratio=0.9)
    W.camera((0.25, -2.1, 1.15), (0.0, 0.0, 1.02), lens=30)
    cut(f_cut, (1.3, -3.4, 2.0), (0.0, 2.2, 1.45), lens=24, orbit=3, push=0.15)
    fill((0.5, -3.0, 2.6), (0, 1.5, 1.4), power=90)
    return nf


# ============================ 15) その週末：みんなで爆買い（商店街） ============================
def shop_street(seed=25):
    FJ.morning()
    W.box((0, 20, -0.05), (300, 300, 0.1), W.mat("street_tile", (0.66, 0.60, 0.52), 0.9), bevel=0)
    r = random.Random(seed)
    shops = [("家電", (0.20, 0.45, 0.85)), ("おすし", (0.85, 0.25, 0.20)), ("おもちゃ", (0.95, 0.70, 0.15)), ("くつ", (0.35, 0.65, 0.40)),
             ("ケーキ", (0.95, 0.55, 0.70)), ("時計", (0.40, 0.35, 0.60)), ("SALE", (0.90, 0.15, 0.15)), ("旅行", (0.20, 0.65, 0.75))]
    k = 0
    for sx in (-1, 1):
        for j in range(8):
            name, col = shops[(j * 3 + (sx > 0) * 5) % len(shops)]
            y = -2 + j * 4.2
            x = sx * 5.2
            W.box((x + sx * 1.0, y, 3.0), (2.0, 4.0, 6.0), W.mat(f"shop_wall{k % 3}", [(0.92, 0.90, 0.86), (0.85, 0.82, 0.78), (0.88, 0.86, 0.90)][k % 3],
                                                                     0.8), bevel=0)
            W.box((x - sx * 0.02, y, 1.3), (0.05, 3.2, 2.2), W.mat("shop_glass", (0.95, 0.90, 0.75), 0.3, emit=(1.0, 0.92, 0.75), emit_strength=1.5),
                  bevel=0)
            W.box((x - sx * 0.55, y, 2.65), (1.1, 3.8, 0.12), W.mat(f"awn{k}", col, 0.6), rot=(0, math.radians(sx * 18), 0), bevel=0)
            pth = paper_tex(f"shop{k}.png", [(name, 150, (255, 255, 255))], size=(800, 260), bg=tuple(int(c * 255) for c in col))
            PF.sign((x - sx * 0.04, y, 3.4), 3.2, 1.0, pth, f"shopsign{k}", rot_z=-90 * sx)
            k += 1
    # ちょうちん（アーケードの飾り）
    lm = W.mat("lantern", (1.0, 0.4, 0.3), 0.5, emit=(1.0, 0.45, 0.3), emit_strength=3.0)
    for j in range(16):
        for x in (-2.0, 2.0):
            W.box((x, -2 + j * 2.1, 4.3), (0.35, 0.35, 0.5), lm, bevel=0.1)
    W.box((0, 14, 5.2), (10.6, 34, 0.1), W.mat("arcade_roof", (0.90, 0.92, 0.95), 0.4, alpha=0.25), bevel=0)


def bag(parent, side, col, name, z=0.45):
    o = W.box((side * 0.36, 0.0, z), (0.12, 0.34, 0.38), W.mat(f"bag{col}", col, 0.7), bevel=0.01, name=name)
    o.parent = parent
    return o


def b15_shop(nf):
    shop_street()
    r = random.Random(25)
    bag_cols = [(0.90, 0.20, 0.25), (0.95, 0.85, 0.30), (0.25, 0.50, 0.90), (0.98, 0.98, 0.96), (0.40, 0.75, 0.45)]
    for k in range(44):
        x = r.choice([-1, 1]) * r.uniform(0.6, 3.6)
        y0 = r.uniform(-1.0, 30.0)
        d = r.choice([-1, 1])
        sp = r.uniform(0.7, 1.1)
        way = [(1, x, y0), (nf, x + r.uniform(-0.4, 0.4), y0 + d * sp * nf / FPS)]
        a = actor(400 + k, worker(r, "happy"), way, nf, period=8)
        for s in (-1, 1):
            if r.random() < 0.8:
                bag(a, s, r.choice(bag_cols), f"bg{k}{s}")
    # 田中さんと奥さん：大きなテレビの箱と紙ぶくろ（こちらへ歩く）
    pth = paper_tex("tvbox.png", [("4K テレビ", 120, (30, 30, 30)), ("65型", 90, (200, 30, 30))], size=(700, 480), bg=(235, 225, 205))
    for k, (lk, x, arms) in enumerate(((L(TANAKA, face="happy"), 0.45, "hold"), (L(WIFE, face="happy"), -0.55, "down"))):
        root = bpy.data.objects.new(f"walker{k}", None)
        bpy.context.collection.objects.link(root)
        bodies = [PF._body(500 + k, "walk1", arms, lk, root), PF._body(500 + k, "walk2", arms, lk, root)]
        for f in range(1, nf + 1):
            root.location = (x, 7.0 - 0.75 * f / FPS, 0.025 * abs(math.sin(math.pi * f / 8)))
            root.rotation_euler = (0, 0, math.radians(180))
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
            for j, b in enumerate(bodies):
                b.scale = (1.0,) * 3 if (f // 8) % 2 == j else (1e-4,) * 3
                b.keyframe_insert("scale", frame=f)
        for b in bodies:
            FJ.set_interp(b, 'CONSTANT')
        if k == 0:
            bx = W.box((0, 0.42, 1.12), (0.72, 0.22, 0.5), W.mat("tvbox", (0.92, 0.88, 0.80), 0.7), bevel=0.01)
            bx.parent = root
            s = PF.sign((0, 0.535, 1.12), 0.66, 0.45, pth, "tvlabel")
            s.parent = root
        else:
            for s in (-1, 1):
                bag(root, s, bag_cols[(s + 1) // 2 * 2], f"wbag{s}")
            bag(root, 1, bag_cols[4], "wbag3", z=0.75)
    # 紙ふぶきと金の粒（お祝い）
    cols = [(0.95, 0.30, 0.35), (0.98, 0.80, 0.20), (0.30, 0.60, 0.95), (0.40, 0.85, 0.50), (0.98, 0.98, 0.95)]
    for k in range(150):
        o = W.box((0, 0, -5), (0.05, 0.035, 0.002), W.mat(f"confetti{k % 5}", cols[k % 5], 0.5), bevel=0, name=f"scf{k}")
        o.visible_shadow = False
        x0, y0, z0 = r.uniform(-4, 4), r.uniform(-1, 16), r.uniform(2.5, 5.0)
        sp, ph = r.uniform(0.3, 0.5), r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            t = f / FPS
            o.location = (x0 + 0.25 * math.sin(2.1 * t + ph), y0, 0.02 + (z0 - sp * t) % 5.0)
            o.rotation_euler = (3.1 * t + ph, 2.3 * t, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    f_cut = fr(4.4)
    track_cam(lambda f: lerp3((0.2, -3.5, 1.6), (0.1, -1.4, 1.5), smooth(f / f_cut)),
              lambda f: lerp3((0.0, 6.0, 1.2), (0.0, 3.5, 1.2), smooth(f / f_cut)), 1, f_cut - 1, 26)
    cut(f_cut, (-2.8, -3.8, 3.6), (0.0, 8.0, 1.0), lens=22, orbit=3, push=0.15)
    fill((0.0, -2.0, 3.5), (0, 4.0, 1.4), power=120, size=4)
    return nf


SCENES = {k: v for k, v in globals().items() if callable(v) and k[:1] == "b" and k[1:3].isdigit() and "_" in k}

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
