"""「もしも給料が空から降ってきたら？」全場面の3D（Blender / bpy）。嘘版（US-001）・ボーナス版（BN-001）の部品とブロックの人を使う。
ルール：25日の正午、日本中の給料が1万円札で空から降ってくる。降った札は拾った人のもの。
流れ：交差点で正午を待つ → 札の雨 → 争奪戦 → 天引き（空の掃除機）→ 国会の巨大な網と怒り → 雲の上で待ちぶせ
→ 宇宙の札の雲にロケットが突っこむ → 100年分が一度に → 札の海 → おにぎり100万円 → 札で雪合戦 → 家。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]"""
import importlib.util
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （嘘版・ボーナス版より先に読み込む＝こちらの時間割を使わせる）

_spec = importlib.util.spec_from_file_location("us_film", os.path.join(HERE, "..", "uso", "film.py"))
UF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(UF)
BF, PF, FJ, C, W, F, SG, bpy = UF.BF, UF.PF, UF.FJ, UF.C, UF.W, UF.F, UF.SG, UF.bpy
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

FPS = TL.FPS
fr = C.frame_of
cut, fill = FJ.cut, PF.fill
L, actor, person = PF.L, PF.actor, PF.person
smooth, lerp3, track_cam, shake = PF.smooth, PF.lerp3, PF.track_cam, PF.shake
worker, giin, paper_tex, jump_keys = BF.worker, BF.giin, BF.paper_tex, BF.jump_keys
guy, drive, bubble, face_to, bob, poof, flail = UF.guy, UF.drive, UF.bubble, UF.face_to, UF.bob, UF.poof, UF.flail
ASSETS = os.path.join(HERE, "assets")
for _m in (FJ, BF, PF, UF):
    _m.ASSETS = ASSETS
TANAKA, WIFE = BF.TANAKA, BF.WIFE
BOSS = {"top": (0.12, 0.12, 0.14), "bottom": (0.12, 0.12, 0.14), "hair": (0.55, 0.55, 0.55), "glasses": True}
F_ON = fr(TL.T_RULE)
POP_COLS = UF.POP_COLS
BW, BH = 0.32, 0.15            # 札の大きさ（本物の2倍。遠くからでも見えるように）


# ============================ 札 ============================
def bill_tex():
    """1万円札ふう（まんがの札。本物の図柄はまねない）。"""
    p = os.path.join(ASSETS, "bill10000.png")
    if os.path.exists(p):
        return p
    os.makedirs(ASSETS, exist_ok=True)
    w, h = 640, 300
    im = Image.new("RGB", (w, h), (222, 204, 166))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, w - 11, h - 11), outline=(120, 86, 52), width=10)
    d.rectangle((28, 28, w - 29, h - 29), outline=(170, 132, 90), width=4)
    d.ellipse((410, 70, 580, 240), fill=(236, 224, 196), outline=(170, 132, 90), width=5)
    d.text((300, 150), "壱万円", font=BF.font(110), fill=(110, 70, 40), anchor="mm")
    d.text((60, 62), "10000", font=BF.font(46), fill=(120, 80, 45), anchor="lm")
    d.text((w - 60, h - 58), "10000", font=BF.font(46), fill=(120, 80, 45), anchor="rm")
    im.save(p)
    return p


_BILL = {}


def bill_mat(emit=0.9):
    key = ("m", emit)
    if key not in _BILL:
        m = bpy.data.materials.new(f"bill_m{len(_BILL)}")
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(bill_tex())
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.7
        nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emit
        _BILL[key] = m
    return _BILL[key]


def bill_mesh(s=1.0):
    key = ("me", s)
    if key not in _BILL:
        me = bpy.data.meshes.new(f"bill_me{len(_BILL)}")
        w, h = BW * s / 2, BH * s / 2
        me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for li, (u, v) in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[li].uv = (u, v)
        me.materials.append(bill_mat())
        _BILL[key] = me
    return _BILL[key]


def bill_obj(name, s=1.0):
    """動かす札。動かすのは見えない親（Empty）のほう（紙ふぶきと同じしくみ）。"""
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    o = bpy.data.objects.new(name + "m", bill_mesh(s))
    bpy.context.collection.objects.link(o)
    o.parent = e
    o.visible_shadow = False
    return e


_RAIN = [0]


def bill_rain(nf, area, top=12.0, bottom=0.03, n=300, seed=1, s=1.0, sp=(1.0, 1.8), f_from=1, every=2, sway=0.5):
    """札がひらひら降り続ける。f_from より前は空の上（見えない）。"""
    _RAIN[0] += 1
    r = random.Random(seed)
    span = top - bottom
    for k in range(n):
        o = bill_obj(f"br{_RAIN[0]}_{k}", s * r.uniform(0.85, 1.15))
        x0, y0 = r.uniform(*area[0]), r.uniform(*area[1])
        z0 = top + r.uniform(0, span) if f_from > 1 else bottom + r.uniform(0, span)
        v, ph = r.uniform(*sp), r.uniform(0, 6.3)
        rx, ry = r.uniform(2, 5), r.uniform(1.5, 4)
        if f_from > 1:
            o.location = (x0, y0, -60)
            o.keyframe_insert("location", frame=max(1, f_from - 1))
        for f in range(f_from, nf + 2, every):
            t = (f - f_from) / FPS
            zz = z0 - v * t
            if zz < bottom:
                zz = bottom + (zz - bottom) % span
            o.location = (x0 + sway * math.sin(1.7 * t + ph), y0 + 0.6 * sway * math.cos(1.3 * t + ph), zz)
            o.rotation_euler = (rx * t + ph, ry * t, ph + 0.8 * t)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def bill_carpet(area, n, seed=1, z=0.02, s=1.0, tilt=0.25, zr=0.0, name="carpet"):
    """地面に散らばった札（たくさんの札を1つのメッシュに。動かない）。"""
    r = random.Random(seed)
    verts, faces, uvs = [], [], []
    w, h = BW * s / 2, BH * s / 2
    for k in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        zz = z + r.uniform(0, zr)
        a = r.uniform(0, 2 * math.pi)
        tx, ty = r.uniform(-tilt, tilt), r.uniform(-tilt, tilt)
        ca, sa = math.cos(a), math.sin(a)
        i0 = len(verts)
        for (px, py), uv in zip(((-w, -h), (w, -h), (w, h), (-w, h)), ((0, 0), (1, 0), (1, 1), (0, 1))):
            verts.append((x + px * ca - py * sa, y + px * sa + py * ca, zz + px * tx + py * ty + 0.001 * k % 0.02))
            uvs.append(uv)
        faces.append((i0, i0 + 1, i0 + 2, i0 + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for li in range(len(uvs)):
        uv.data[li].uv = uvs[li]
    me.materials.append(bill_mat())
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.visible_shadow = False
    return o


def bill_ball(n, R, seed=1, s=1.0, name="bball", flat=1.0):
    """札が丸く集まったかたまり（札の雲・雪玉・網の中の山）。原点中心。"""
    r = random.Random(seed)
    verts, faces, uvs = [], [], []
    w, h = BW * s / 2, BH * s / 2
    for k in range(n):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        c = d * R * r.uniform(0.75, 1.0) ** 0.5
        c.z *= flat
        q = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized().to_track_quat('Z', 'Y')
        i0 = len(verts)
        for (px, py), uv in zip(((-w, -h), (w, -h), (w, h), (-w, h)), ((0, 0), (1, 0), (1, 1), (0, 1))):
            v = c + q @ Vector((px, py, 0))
            verts.append(tuple(v))
            uvs.append(uv)
        faces.append((i0, i0 + 1, i0 + 2, i0 + 3))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for li in range(len(uvs)):
        uv.data[li].uv = uvs[li]
    me.materials.append(bill_mat())
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.visible_shadow = False
    return o


def bill_burst(p, f0, nf, seed=1, n=200, v=(2.0, 5.0), s=1.0, grav=0.6, up=(0.2, 1.4), life=None):
    """札がドッと飛び散る。"""
    r = random.Random(seed)
    life = life or (nf + 2 - f0)
    for k in range(n):
        o = bill_obj(f"bb{seed}_{k}", s * r.uniform(0.85, 1.15))
        o.location = (0, 0, -60)
        o.keyframe_insert("location", frame=max(1, f0 - 1))
        th, ph = r.uniform(0, 2 * math.pi), r.uniform(*up)
        vv = r.uniform(*v)
        d = (math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph))
        rot0 = r.uniform(0, 6.3)
        for f in range(f0, min(nf + 2, f0 + life), 2):
            t = (f - f0) / FPS
            dr = (1 - math.exp(-1.6 * t)) / 1.6
            o.location = (p[0] + d[0] * vv * dr, p[1] + d[1] * vv * dr, p[2] + d[2] * vv * dr - grav * t * t)
            o.rotation_euler = (rot0 + 5 * t, 4 * t, rot0)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def sea_mat(scale=40.0):
    """札がぎっしりの面（札の海）。"""
    if "sea" in _BILL:
        return _BILL["sea"]
    m = bpy.data.materials.new("bill_sea")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale * BW / BH, 1)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(bill_tex())
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.35
    bs.inputs["Roughness"].default_value = 0.8
    _BILL["sea"] = m
    return m


def stack_pile(x, y, z, cols, rows, layers, name, rot=0.0):
    """札束を積んだ山（帯つき）。"""
    m = W.mat("bundle", (0.82, 0.74, 0.56), 0.7)
    band = W.mat("bundle_band", (0.96, 0.96, 0.93), 0.6)
    boxes, bands = [], []
    for i in range(cols):
        for j in range(rows):
            for k in range(layers):
                bx, by = (i - (cols - 1) / 2) * 0.17, (j - (rows - 1) / 2) * 0.085
                c, s = math.cos(rot), math.sin(rot)
                boxes.append((x + bx * c - by * s, y + bx * s + by * c, z + 0.012 + 0.024 * k, 0.16, 0.076, 0.022, rot))
                bands.append((x + bx * c - by * s, y + bx * s + by * c, z + 0.012 + 0.024 * k, 0.03, 0.078, 0.023, rot))
    C.multi_box(boxes, m, name)
    C.multi_box(bands, band, name + "_b")


# ============================ 小物 ============================
def big_balloon(x, y, z, col, name, R=4.0, people=(), nf=0, seed=0, drift=(0, 0, 0)):
    """熱気球（かごに人が乗り、網をかまえる）。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=R, location=(0, 0, R * 1.25 + 1.6))
    o = bpy.context.object
    o.scale = (1, 1, 1.15)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(W.mat(f"hab_{name}", col, 0.45, emit=col, emit_strength=0.15))
    o.parent = root
    stripe = W.mat("hab_stripe", (0.98, 0.96, 0.90), 0.5)
    for k in range(6):
        a = k * math.pi / 3
        s = W.box((R * 1.005 * math.cos(a), R * 1.005 * math.sin(a), R * 1.25 + 1.6), (0.3, 0.3, R * 1.9), stripe,
                  rot=(0, 0, a), bevel=0)
        s.parent = root
    bk = W.box((0, 0, 0.45), (1.6, 1.6, 0.9), W.mat("basket", (0.55, 0.38, 0.20), 0.8), bevel=0.04)
    bk.parent = root
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.box((sx * 0.7, sy * 0.7, 1.4), (0.03, 0.03, 1.2), W.mat("rope", (0.3, 0.25, 0.2), 0.8), bevel=0).parent = root
    r = random.Random(seed)
    for k, (lk, dx, fc) in enumerate(people):
        p = person((dx, 0.1 * k - 0.1, 0.1), fc, seed=seed * 10 + k, look=lk, arms="up", alt="wave", nf=nf, period=r.choice([7, 9]))
        p.parent = root
        net = catch_net(f"{name}_net{k}")
        net.parent = p
        net.location = (0.25, 0.1, 2.1)
    ph = r.uniform(0, 6.3)
    for f in range(1, nf + 2, 3):
        t = f / FPS
        root.location = (x + drift[0] * t, y + drift[1] * t, z + drift[2] * t + 0.4 * math.sin(0.9 * t + ph))
        root.rotation_euler = (0, 0, 0.05 * math.sin(0.5 * t + ph))
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    return root


def catch_net(name):
    """虫とり網（柄と輪と網）。原点が持つところ。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    pole = F._cyl(0.02, 0.02, 1.3, (0, 0, 0.55), W.mat("net_pole", (0.85, 0.75, 0.40), 0.6), verts=6)
    pole.parent = root
    bpy.ops.mesh.primitive_torus_add(major_radius=0.28, minor_radius=0.02, location=(0, 0, 1.25))
    ring = bpy.context.object
    ring.data.materials.append(W.mat("net_ring", (0.2, 0.2, 0.2), 0.5))
    ring.parent = root
    bag = F._cyl(0.27, 0.05, 0.45, (0, 0, 1.0), W.mat("net_bag", (0.95, 0.95, 0.95), 0.8, emit=(0.9, 0.9, 0.9), emit_strength=0.2),
                 verts=12)
    bag.parent = root
    return root


def blimp(name="blimp", sign_path=None):
    """飛行船（下に巨大な吸いこみ口）。原点が中心。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(0, 0, 0))
    b = bpy.context.object
    b.scale = (14, 5.0, 5.0)
    bpy.ops.object.shade_smooth()
    b.data.materials.append(W.mat("blimp_body", (0.55, 0.58, 0.64), 0.4))
    b.parent = root
    red = W.mat("blimp_red", (0.80, 0.12, 0.12), 0.5)
    for sy, rz in ((1, 0), (-1, 0)):
        W.box((-12.5, sy * 2.6, 0), (3.5, 0.3, 4.0), red, rot=(math.radians(90 * (sy < 0) * 0), 0, 0), bevel=0.1).parent = root
    W.box((-12.5, 0, 3.0), (3.5, 0.3, 3.5), red, bevel=0.1).parent = root
    W.box((0, 0, -5.4), (5.0, 2.0, 1.2), W.mat("gondola", (0.25, 0.25, 0.28), 0.5), bevel=0.2).parent = root
    # 吸いこみ口（下向きのラッパ）とホース
    F._cyl(0.8, 0.8, 4.0, (0, 0, -7.6), W.mat("hose", (0.15, 0.15, 0.17), 0.6), verts=16).parent = root
    F._cyl(5.0, 0.9, 3.0, (0, 0, -11.0), W.mat("funnel", (0.70, 0.12, 0.12), 0.4), verts=24).parent = root
    F._cyl(4.6, 4.6, 0.1, (0, 0, -12.45), W.mat("funnel_in", (0.03, 0.03, 0.03), 0.9), verts=24).parent = root
    if sign_path:
        for sy in (-1, 1):
            s = PF.sign((1.0, sy * 5.02, 0.4), 13.0, 4.0, sign_path, f"{name}_sign{sy}", rot_z=0 if sy < 0 else 180, emit=0.8)
            s.parent = root
    return root


def rocket(name, col, rider_look, nf, seed=0):
    """ロケット（上に人がまたがる）。原点がロケットの中心、+y が先頭。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    wht = W.mat("rk_white", (0.93, 0.93, 0.95), 0.35)
    cm = W.mat(f"rk_{name}", col, 0.4)
    rx = (math.radians(-90), 0, 0)
    for o in (F._cyl(1.0, 1.0, 7.0, (0, 0, 0), wht, rot=rx, verts=20),
              F._cyl(1.0, 0.05, 3.0, (0, 5.0, 0), cm, rot=rx, verts=20),
              F._cyl(0.75, 1.0, 1.2, (0, -4.1, 0), W.mat("rk_nozzle", (0.25, 0.25, 0.28), 0.4), rot=rx, verts=20)):
        o.parent = root
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        W.box((1.2 * math.cos(a), -2.6, 1.2 * math.sin(a)), (0.15, 2.0, 1.5), cm, rot=(0, -a + math.pi / 2, 0), bevel=0.05).parent = root
    W.box((0, 0.5, 0), (2.05, 1.2, 2.05), cm, bevel=0.02).parent = root      # 帯
    flame = F._cyl(0.85, 0.0, 4.0, (0, -6.6, 0), W.mat("rk_flame", (1.0, 0.6, 0.1), 0.5, emit=(1.0, 0.55, 0.12), emit_strength=12.0),
                   rot=(math.radians(90), 0, 0), verts=16)
    flame.parent = root
    for f in range(1, nf + 2, 2):
        s = 1.0 + 0.25 * math.sin(f * 1.7 + seed)
        flame.scale = (1, 1, s)
        flame.keyframe_insert("scale", frame=f)
    p = person((0, -0.6, 0.95), 0, seed=seed, look=rider_look, arms="up", alt="wave", nf=nf, period=7)
    p.parent = root
    return root


def place_root(name, loc, rz=0.0):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (0, 0, math.radians(rz))
    return o


def inv_umbrella(p, col, name):
    """さかさまの傘（札を受ける）。"""
    m = W.mat(f"umb_{name}", col, 0.5, emit=col, emit_strength=0.15)
    top = F._cyl(0.0, 0.6, 0.32, (0.18, 0.12, 2.25), m, verts=10)
    stick = F._cyl(0.012, 0.012, 0.6, (0.18, 0.12, 1.85), W.mat("umb_stick", (0.2, 0.2, 0.2), 0.5), verts=5)
    for o in (top, stick):
        o.parent = p
    bill_carpet(((-0.25, 0.25), (-0.25, 0.25)), 10, seed=hash(name) % 1000, z=0.0, tilt=0.4, zr=0.12, name=f"ub_{name}").parent = top


def big_screen(path, name, loc=(0, 44.8, 13.0), w=13.0, h=7.6):
    W.box((loc[0], loc[1] + 5.2, loc[2] + 5), (28, 10, 36), C.windows_mat("bld_x1", (0.80, 0.80, 0.82)), bevel=0)
    PF.sign(loc, w, h, path, name, emit=2.0)
    W.box((loc[0], loc[1] + 0.15, loc[2]), (w + 0.8, 0.2, h + 0.7), W.mat("screen_frame", (0.1, 0.1, 0.1), 0.4), bevel=0)


def crowd_up(r, nf, n, area, seed0, f_switch=None, jump=True, faces=("happy", "surprised"), avoid=None, look_fn=None):
    """上を見て、手をのばして跳ねる人たち。"""
    out = []
    for k in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1])
        if avoid and avoid(x, y):
            continue
        lk = look_fn(r) if look_fn else worker(r, r.choice(faces))
        a = person((x, y, 0), r.uniform(0, 360), seed=seed0 + k, look=lk, arms=r.choice(["up", "wave"]), alt="up", nf=nf,
                   period=r.choice([6, 7, 8, 9]))
        if jump:
            jump_keys(a, 1, nf, period=r.choice([14, 16, 18]), h=r.uniform(0.2, 0.42), phase=r.randint(0, 15))
        out.append(a)
    return out


# ============================ 冒頭：25日、正午を待つ交差点 → 札がドッと降る ============================
def k00_open(nf):
    FJ.sky(lo=(0.92, 0.95, 1.0), hi=(0.45, 0.68, 0.98), strength=1.1)      # 冒頭は明るい昼の空
    FJ.sun(58, -25, 6.2, (1.0, 0.97, 0.90))
    C.EXPOSURE += 0.55
    PF.crossing_set(seed=3)
    r = random.Random(60)
    pth = paper_tex("pay_screen.png", [("きょうは", 110, (255, 255, 255)), ("給料日", 230, (255, 230, 60)), ("正午に 空から", 100, (255, 255, 255))],
                    size=(1200, 700), bg=(200, 30, 60))
    big_screen(pth, "pay_screen")
    # 交差点いっぱいの人：跳ねて空に手をのばす
    crowd_up(r, nf, 70, ((-8, 8), (-6, 12)), 100, avoid=lambda x, y: abs(x) < 1.2 and -6 < y < -1)
    # 色とりどりのアドバルーン・風船・紙ふぶき（お祭り）
    rb = random.Random(61)
    UF.balloons([(sx * rb.uniform(2.0, 9.0), rb.uniform(-2, 14), rb.uniform(3.0, 6.5)) for sx in (-1, 1) for _ in range(12)], seed=61, r_=0.45)
    for k, (x, y, col) in enumerate([(-16, 22, (0.95, 0.2, 0.3)), (16, 24, (1.0, 0.8, 0.1)), (-20, 40, (0.2, 0.55, 1.0)),
                                     (22, 38, (0.3, 0.85, 0.4))]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=2.2, location=(x, y, 30 + 3 * k))
        bpy.ops.object.shade_smooth()
        bpy.context.object.data.materials.append(W.mat(f"adb{k}", col, 0.4, emit=col, emit_strength=0.3))
        W.box((x, y, 15 + 1.5 * k), (0.03, 0.03, 30 + 3 * k - 2), W.mat("bstring", (0.95, 0.95, 0.95), 0.8), bevel=0)
    UF.confetti_rain(nf, area=((-9, 9), (-4, 12)), top=7.0, n=320, seed=62)
    # 正午：空から札が、ドッと
    bill_rain(nf, ((-14, 14), (-6, 30)), top=26.0, bottom=0.03, n=520, seed=63, s=1.4, sp=(4.0, 6.5), f_from=F_ON, sway=0.4)
    bill_burst((0, 4, 14), F_ON, nf, seed=64, n=200, v=(6, 12), s=1.4, grav=2.0, up=(-0.6, 0.6))
    # カメラ：高いところから交差点へ急降下 → 正午に空を見上げる
    def cam_in(f):
        u = min(1.0, f / F_ON)
        p = lerp3((-6.0, -26.0, 22.0), (0.6, -6.5, 1.5), smooth(u) * 0.8 + 0.2 * u)
        return (p[0] + 2.5 * math.sin(2 * math.pi * u) * (1 - u), p[1], p[2])
    c = track_cam(lambda f: cam_in(f) if f <= F_ON else lerp3((0.6, -6.5, 1.5), (0.4, -7.2, 1.2), smooth((f - F_ON) / 30)),
                  lambda f: lerp3((0.0, 12.0, 6.0), (0.0, 4.0, 1.8), smooth(f / F_ON)) if f <= F_ON
                  else lerp3((0.0, 4.0, 1.8), (0.0, 6.0, 12.0), smooth((f - F_ON) / 24)), 1, nf, 20)
    shake(c, 1, F_ON - 1, 1.0, seed=60)
    shake(c, F_ON, F_ON + 14, 2.2, seed=61)
    fill((0.0, -6.0, 6.0), (0, 4.0, 2.0), power=700, size=8)
    fill((0.0, -18.0, 14.0), (0, 2.0, 0.0), power=2500, size=12)
    return nf


# ============================ 1) 同じ瞬間：札の雨・さかさまの傘 ============================
def k01_rain(nf):
    FJ.morning()
    PF.crossing_set(seed=3)
    r = random.Random(70)
    cols = [(0.95, 0.20, 0.30), (1.0, 0.78, 0.10), (0.15, 0.50, 1.0), (0.25, 0.80, 0.40), (0.90, 0.35, 0.85), (1.0, 0.50, 0.10)]
    k = 0
    for gx in range(-4, 5):
        for gy in range(0, 7):
            x, y = gx * 1.5 + r.uniform(-0.4, 0.4), gy * 1.6 + r.uniform(-0.4, 0.4)
            if abs(x) < 1.4 and y < 1.5:
                continue
            p = person((x, y, 0), 180 + r.uniform(-50, 50), seed=200 + k, look=worker(r, r.choice(["happy", "surprised"])),
                       arms="hold", alt="up", nf=nf, period=r.choice([8, 10, 12]))
            if r.random() < 0.6:
                inv_umbrella(p, cols[k % len(cols)], f"u{k}")
            else:
                jump_keys(p, 1, nf, period=16, h=r.uniform(0.15, 0.35), phase=r.randint(0, 15))
            k += 1
    bill_rain(nf, ((-9, 9), (-3, 14)), top=9.0, n=650, seed=71, s=1.2, sp=(1.2, 2.0), sway=0.6)
    bill_carpet(((-10, 10), (-4, 14)), 900, seed=72, z=0.02, s=1.2)
    c = track_cam(lambda f: lerp3((1.4, -3.2, 0.6), (0.6, -2.0, 1.0), smooth(f / nf)),
                  lambda f: lerp3((0.0, 4.0, 3.2), (0.0, 5.0, 2.0), smooth(f / nf)), 1, nf, 18)
    _ = c
    fill((0.0, -2.0, 3.0), (0, 4.0, 2.0), power=200, size=4)
    return nf


# ============================ 2) 1分後：拾った人のもの → 争奪戦 ============================
def k02_grab(nf):
    FJ.morning()
    PF.crossing_set(seed=3)
    r = random.Random(80)
    cam = (2.0, -6.0, 1.7)
    # 走りまわる人（あちこちへ）
    for k in range(40):
        x0, y0 = r.uniform(-8, 8), r.uniform(-3, 14)
        pts = [(1, x0, y0)]
        for j in range(1, 4):
            pts.append((int(nf * j / 3), x0 + r.uniform(-4, 4), y0 + r.uniform(-4, 4)))
        actor(300 + k, worker(r, r.choice(["shout", "angry", "surprised"])), pts, nf, period=5)
    # 飛びこむ人（腹ばいで札に飛びつく）
    for k in range(6):
        x, y = r.uniform(-5, 5), r.uniform(0, 10)
        a = person((x, y, 0.25), r.uniform(0, 360), seed=360 + k, look=worker(r, "shout"), arms="up")
        a.rotation_euler = (math.radians(-85), 0, math.radians(r.uniform(0, 360)))
    # 網をふりまわす人・肩車
    for k in range(5):
        x, y = r.uniform(-4, 4), r.uniform(0, 8)
        a = person((x, y, 0), r.uniform(120, 240), seed=380 + k, look=worker(r, "shout"), arms="up", alt="wave", nf=nf, period=6)
        n_ = catch_net(f"gnet{k}")
        n_.parent = a
        n_.location = (0.22, 0.1, 1.9)
        for f in range(1, nf + 2, 2):
            n_.rotation_euler = (0.9 * math.sin(f / 4 + k), 0.6 * math.cos(f / 5 + k), 0)
            n_.keyframe_insert("rotation_euler", frame=f)
    for k in range(3):
        x, y = -3 + 3 * k, 3 + 2 * k
        person((x, y, 0), 190, seed=390 + k, look=worker(r, "angry"), arms="up")
        top_ = person((x, y, 1.15), 190, seed=395 + k, look=worker(r, "shout"), arms="up", alt="wave", nf=nf, period=6)
        _ = top_
    # 手前の2人：同じ札を引っぱり合う
    pa = person((-0.45, 0.6, 0), 90, seed=400, look=L(TANAKA, face="shout"), arms="hold")
    pb = person((0.45, 0.6, 0), -90, seed=401, look=worker(r, "angry"), arms="hold")
    _ = (pa, pb)
    tug = bill_obj("tug", 1.4)
    for f in range(1, nf + 2, 2):
        tug.location = (0.08 * math.sin(f / 3), 0.6, 1.15)
        tug.rotation_euler = (math.radians(90), 0, 0)
        tug.keyframe_insert("location", frame=f)
        tug.keyframe_insert("rotation_euler", frame=f)
    bubble("それ\n私の！", lambda f: (-0.6, 0.6, 2.3), 12, 80, cam, h=0.45, nf=nf, col=POP_COLS[0])
    bubble("早い者\n勝ち！", lambda f: (0.6, 0.6, 2.3), 50, 130, cam, h=0.45, nf=nf, col=POP_COLS[1])
    bill_rain(nf, ((-10, 10), (-3, 14)), top=9.0, n=420, seed=81, s=1.2, sp=(1.2, 2.0), sway=0.6)
    bill_carpet(((-10, 10), (-4, 14)), 700, seed=82, z=0.02, s=1.2)
    c = track_cam(lambda f: lerp3(cam, (-1.5, -4.0, 2.4), smooth(f / nf)), lambda f: lerp3((0, 1.0, 1.4), (0, 3.0, 1.2), smooth(f / nf)),
                  1, nf, 20)
    shake(c, 1, nf, 0.6, seed=82)
    fill((0.0, -3.0, 3.0), (0, 2.0, 1.5), power=200, size=4)
    return nf


# ============================ 3) 10分後：天引き（空の巨大な掃除機） ============================
def k03_tax(nf):
    FJ.morning()
    PF.crossing_set(seed=3)
    r = random.Random(90)
    pth = paper_tex("tenbiki.png", [("天引き", 260, (255, 255, 255))], size=(1300, 400), bg=(180, 20, 30))
    bp = blimp("blimp", pth)
    cen = (0.0, 26.0, 34.0)
    for f in range(1, nf + 2, 3):
        t = f / FPS
        bp.location = (cen[0] - 4 + 1.1 * t, cen[1], cen[2] + 0.4 * math.sin(t))
        bp.keyframe_insert("location", frame=f)
    # 吸いこまれていく札（うずを巻いて口へ）
    mouth = Vector((cen[0], cen[1], cen[2] - 12.5))
    for k in range(380):
        o = bill_obj(f"vac{k}", 1.6)
        a0, r0 = r.uniform(0, 2 * math.pi), r.uniform(6, 22)
        z0 = r.uniform(4, 18)
        sp_ = r.uniform(0.18, 0.32)
        ph = r.uniform(0, 1)
        for f in range(1, nf + 2, 2):
            t = f / FPS
            u = (ph + sp_ * t) % 1.0
            rr = r0 * (1 - u) ** 1.3 + 0.5
            a = a0 + 9.0 * u
            dx = -4 + 1.1 * t
            o.location = (mouth.x + dx + rr * math.cos(a), mouth.y + rr * math.sin(a) * 0.8, z0 + (mouth.z - z0) * u ** 0.8)
            o.rotation_euler = (5 * t + a0, 3 * t, a)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    # 下で見上げて怒る人（手前）
    cam = (1.6, -6.0, 1.3)
    crowd_up(r, nf, 40, ((-8, 8), (-3, 10)), 500, faces=("angry", "shout"), jump=True,
             look_fn=lambda rr: worker(rr, rr.choice(["angry", "shout"]), red=rr.random() < 0.4))
    bubble("返せ！", lambda f: (-1.4, 2.0, 2.4), 20, 120, cam, h=0.5, nf=nf, col=POP_COLS[2])
    bubble("吸うな！", lambda f: (1.8, 3.4, 2.4), 70, nf + 1, cam, h=0.5, nf=nf, col=POP_COLS[3])
    bill_rain(nf, ((-14, 14), (-3, 30)), top=14.0, n=260, seed=91, s=1.3, sp=(1.5, 2.4))
    bill_carpet(((-10, 10), (-4, 14)), 500, seed=92, z=0.02, s=1.2)
    c = track_cam(lambda f: lerp3(cam, (0.8, -8.0, 1.1), smooth(f / nf)),
                  lambda f: lerp3((0.0, 18.0, 16.0), (0.0, 24.0, 24.0), smooth(f / nf)), 1, nf, 18)
    _ = c
    fill((0.0, -4.0, 4.0), (0, 4.0, 2.0), power=200, size=4)
    return nf


# ============================ 4) 1時間後：国会の巨大な網 → 怒り ============================
def k04_diet(nf):
    BF.diet_building()
    r = random.Random(100)
    # 塔の上の巨大な網（おわん形）と、その中の札の山
    cx, cy, cz = 0.0, 20.0, 36.0
    rope = W.mat("bignet", (0.92, 0.92, 0.90), 0.7, emit=(0.9, 0.9, 0.88), emit_strength=0.2)
    import bmesh
    from mathutils import Matrix
    R0, D = 20.0, 9.0
    bm = bmesh.new()

    def seg(p0, p1, th=0.12):
        v = Vector(p1) - Vector(p0)
        q = v.to_track_quat('Z', 'Y')
        mtx = Matrix.Translation((Vector(p0) + Vector(p1)) / 2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((th, th, v.length, 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mtx)

    def pt(a, u):
        return (cx + R0 * u * math.cos(a), cy + R0 * u * math.sin(a), cz - D * (1 - u * u))
    for k in range(36):
        a = k * 2 * math.pi / 36
        for j in range(12):
            seg(pt(a, j / 12), pt(a, (j + 1) / 12))
    for j in range(1, 13):
        for k in range(48):
            seg(pt(k * 2 * math.pi / 48, j / 12), pt((k + 1) * 2 * math.pi / 48, j / 12), 0.1)
    me = bpy.data.meshes.new("bignet")
    bm.to_mesh(me)
    bm.free()
    no = bpy.data.objects.new("bignet", me)
    bpy.context.collection.objects.link(no)
    me.materials.append(rope)
    for k in range(6):                                                # 網をささえる柱
        a = k * math.pi / 3
        W.box((cx + 13 * math.cos(a), cy + 13 * math.sin(a), 18), (0.6, 0.6, 36), W.mat("net_post", (0.4, 0.4, 0.42), 0.5), bevel=0)
    pile = bill_ball(5000, 10.0, seed=101, s=4.0, name="net_pile", flat=0.45)
    pile.location = (cx, cy, cz - 5.5)
    # 階段の上の議員たち：「あとで配ります」
    f_cut = fr(4.2)
    for k in range(7):
        x = -4.5 + 1.5 * k
        a = person((x, 11.6, 1.8), 180 + r.uniform(-15, 15), seed=600 + k, look=giin(r, "happy"), arms="wave", alt="up", nf=nf,
                   period=r.choice([8, 10]))
        jump_keys(a, 1, f_cut, period=18, h=0.18, phase=r.randint(0, 17))
    cam = (-4.0, -8.0, 2.0)
    bubble("集めて\nあとで配ります", lambda f: (0.0, 11.6, 4.4), 20, f_cut, cam, h=1.3, nf=nf, col=POP_COLS[0])
    # 怒る人たち（広場、プラカード）
    boards = ["配れ！", "ずるいぞ！", "返せ！", "給料ドロボー", "私の給料！", "網をはずせ"]
    for k in range(60):
        x, y = r.uniform(-9, 9), r.uniform(-6, 7)
        lk = worker(r, r.choice(["shout", "angry", "shout"]), red=r.random() < 0.5, band=r.random() < 0.6)
        a = person((x, y, 0), 180 + 180 + r.uniform(-30, 30), seed=650 + k, look=lk, arms=("down", "up"), alt=("up", "up"), nf=nf,
                   period=r.choice([7, 8, 9]))
        jump_keys(a, 1, nf, period=16, h=r.uniform(0.2, 0.4), phase=r.randint(0, 15))
        if k % 3 == 0:
            txt = boards[(k // 3) % len(boards)]
            p2 = paper_tex(f"kboard{k % 18}.png", [(txt, 96 if len(txt) <= 5 else 74, (200, 20, 20))], size=(640, 320), border=(40, 40, 40))
            s = PF.sign((0.0, -0.05, 2.35), 0.62, 0.31, p2, f"kboard{k}")
            s.rotation_euler = (math.radians(90), 0, math.radians(180))
            s.parent = a
    cam2 = (2.0, 11.0, 2.0)
    bubble("配れ！", lambda f: (-1.5, 3.0, 2.5), f_cut + 6, nf + 1, cam2, h=0.5, nf=nf, col=POP_COLS[2])
    bubble("ずるいぞ！", lambda f: (1.8, 1.5, 2.5), f_cut + 30, nf + 1, cam2, h=0.5, nf=nf, col=POP_COLS[3])
    c = track_cam(lambda f: lerp3(cam, (-2.5, -6.0, 2.6), smooth(f / f_cut)),
                  lambda f: lerp3((0.0, 14.0, 14.0), (0.0, 18.0, 30.0), smooth(f / f_cut)), 1, f_cut - 1, 20)
    _ = c
    cut(f_cut, cam2, (0.0, 0.0, 1.6), lens=22, orbit=4, push=0.1)
    bill_rain(nf, ((-24, 24), (4, 36)), top=70.0, bottom=cz - 6, n=380, seed=102, s=3.0, sp=(4.0, 7.0), sway=1.0)
    fill((0.0, 4.0, 5.0), (0, 0.0, 2.0), power=250, size=5)
    return nf


# ============================ 5) 次の給料日：雲の上で待ちぶせ ============================
def k05_sky(nf):
    UF.sky_set(cloud_z=-30.0)
    r = random.Random(110)
    cols = [(0.95, 0.20, 0.30), (1.0, 0.75, 0.10), (0.15, 0.50, 1.0), (0.25, 0.80, 0.40), (0.90, 0.35, 0.85), (1.0, 0.50, 0.10)]
    spots = [(-7, 14, -2), (6, 18, 1), (-14, 30, 3), (14, 34, -1), (0, 42, 4), (-24, 50, 0), (22, 52, 2), (-6, 64, 6), (10, 70, -2),
             (-30, 80, 5), (30, 84, 3)]
    for k, (x, y, z) in enumerate(spots):
        ppl = [(worker(r, r.choice(["happy", "shout"])), -0.4, 180 + r.uniform(-30, 30)),
               (worker(r, r.choice(["happy", "surprised"])), 0.4, 180 + r.uniform(-30, 30))]
        big_balloon(x, y, z, cols[k % len(cols)], f"hab{k}", R=4.0, people=ppl, nf=nf, seed=700 + k, drift=(r.uniform(-0.3, 0.3), 0, 0))
    pl = UF.airliner("plane")
    for f in range(1, nf + 2, 3):
        t = f / FPS
        pl.location = (60 - 9 * t, 110, 12)
        pl.rotation_euler = (0, 0, math.radians(180))
        pl.keyframe_insert("location", frame=f)
        pl.keyframe_insert("rotation_euler", frame=f)
    for k in range(8):                                     # 翼の上で網をかまえる人
        a = person((-8 + 2.2 * k, -1.0, 1.0), 0, seed=760 + k, look=worker(r, "shout"), arms="up", alt="wave", nf=nf, period=7)
        a.parent = pl
        n_ = catch_net(f"pnet{k}")
        n_.parent = a
        n_.location = (0.25, 0.1, 2.1)
    bill_rain(nf, ((-30, 30), (0, 90)), top=26.0, bottom=-12.0, n=520, seed=111, s=2.0, sp=(2.5, 4.0), sway=0.8)
    cam = (2.0, -6.0, 4.0)
    bubble("来た来た\n来たぞ！", lambda f: Vector((-7, 14, -2 + 0.4 * math.sin(0.9 * f / FPS))) + Vector((0, 0, 4.0)), 15, 110, cam, h=1.1,
           nf=nf, col=POP_COLS[1])
    c = track_cam(lambda f: lerp3(cam, (-3.0, 6.0, 6.5), smooth(f / nf)), lambda f: lerp3((-2, 20, 2), (2, 44, 6), smooth(f / nf)),
                  1, nf, 22)
    _ = c
    return nf


# ============================ 6) 3か月後：宇宙の札の雲・ロケット ============================
def money_cloud(loc, R=18.0, seed=120, n=9000):
    root = place_root("mcloud", loc)
    for k, (rr, nn, sd) in enumerate(((R, n, seed), (R * 0.6, n // 3, seed + 1))):
        b = bill_ball(nn, rr, seed=sd, s=3.0, name=f"mcloud{k}", flat=0.6)
        b.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=R * 0.55, location=loc)
    g = bpy.context.object
    g.scale = (1, 1, 0.6)
    g.data.materials.append(W.mat("mcloud_glow", (1.0, 0.85, 0.4), 0.5, emit=(1.0, 0.82, 0.35), emit_strength=3.0))
    C.point_light(loc, 60000, (1.0, 0.85, 0.5), 6.0)
    return root


def k06_space(nf):
    UF.space_set(earth_z=-960.0)
    cl = money_cloud((0, 90, 18))
    for f in range(1, nf + 2, 4):
        cl.rotation_euler = (0, 0, 0.02 * f / FPS)
        cl.keyframe_insert("rotation_euler", frame=f)
    r = random.Random(121)
    # 札の雲から、地球へ流れ落ちる札の帯
    bill_rain(nf, ((-14, 14), (80, 100)), top=10.0, bottom=-120.0, n=420, seed=122, s=3.0, sp=(6, 10), sway=1.5)
    f_cut = fr(4.2)
    rk1 = rocket("rk_boss", (0.85, 0.65, 0.10), BOSS | {"face": "shout"}, nf, seed=800)
    rk2 = rocket("rk_giin", (0.15, 0.30, 0.75), giin(r, "shout"), nf, seed=801)
    for k, (rk, x0, zph) in enumerate(((rk1, -3.5, 0.0), (rk2, 3.5, 1.7))):
        for f in range(1, nf + 2, 2):
            t = f / FPS
            y = -10 + 4.0 * t + 6.0 * max(0.0, (f - f_cut) / FPS) ** 2
            rk.location = (x0 * (1 - 0.35 * smooth(f / nf)) + 0.6 * math.sin(2.4 * t + zph), y, 4.0 + 0.5 * math.sin(1.9 * t + zph))
            rk.rotation_euler = (math.radians(8), 0.25 * math.sin(2.4 * t + zph), 0)
            rk.keyframe_insert("location", frame=f)
            rk.keyframe_insert("rotation_euler", frame=f)
    cam = (13.0, -20.0, 9.0)
    bubble("ぜんぶ\n私のものだ！", lambda f: rk1.matrix_world.translation + Vector((0, 0, 4.0)), f_cut, nf + 1, cam, h=1.6, nf=nf,
           col=POP_COLS[0])
    bubble("いや\n国のものだ！", lambda f: rk2.matrix_world.translation + Vector((0, 0, 4.0)), f_cut + 24, nf + 1, cam, h=1.6, nf=nf,
           col=POP_COLS[1])
    def mid(f):
        return (rk1.matrix_world.translation + rk2.matrix_world.translation) / 2

    def rpos(f):
        t = f / FPS
        y = -10 + 4.0 * t + 6.0 * max(0.0, (f - f_cut) / FPS) ** 2
        return Vector((0.0, y, 4.0))
    c = track_cam(lambda f: tuple(rpos(min(f, f_cut + 20)) + Vector((13.0 - 3.0 * smooth(f / nf), -15.0, 5.0))),
                  lambda f: tuple(rpos(min(f, f_cut + 20)) + Vector((0.0, 10.0 + 25.0 * smooth((f - f_cut) / 60), 3.0))), 1, nf, 24)
    _ = c
    return nf


# ============================ 7) 札の雲がはじける → 100年分が一度に ============================
def k07_burst(nf):
    UF.space_set(earth_z=-960.0)
    loc = Vector((0, 90, 18))
    cl = money_cloud(tuple(loc))
    f_pop = 24
    for f, s in ((1, 1.0), (f_pop - 6, 1.08), (f_pop - 1, 1.15), (f_pop + 2, 1e-4)):
        cl.scale = (s,) * 3
        cl.keyframe_insert("scale", frame=f)
    glow = [o for o in bpy.data.objects if o.name.startswith("Sphere") or o.name.startswith("mcloud_glow")]
    for o in glow:
        for f, s in ((1, 1.0), (f_pop - 1, 1.2), (f_pop + 2, 1e-4)):
            o.scale = (s, s, s * 0.6)
            o.keyframe_insert("scale", frame=f)
    # 光の玉（パッと光って消える）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=tuple(loc))
    fl = bpy.context.object
    fl.data.materials.append(W.mat("flash", (1, 0.95, 0.8), 0.5, emit=(1.0, 0.92, 0.7), emit_strength=25.0))
    for f, s in ((1, 1e-4), (f_pop - 1, 1e-4), (f_pop + 3, 40.0), (f_pop + 14, 1e-4)):
        fl.scale = (s,) * 3
        fl.keyframe_insert("scale", frame=f)
    bill_burst(tuple(loc), f_pop, nf, seed=130, n=900, v=(20, 60), s=3.0, grav=6.0, up=(-0.9, 0.9))
    bill_rain(nf, ((-60, 60), (40, 160)), top=40.0, bottom=-200.0, n=500, seed=131, s=3.0, sp=(14, 24), f_from=f_pop + 6, sway=2.0)
    # 吹き飛ばされる社長と議員
    r = random.Random(132)
    for k, (lk, d) in enumerate(((BOSS | {"face": "surprised"}, (-1, -0.4, 0.5)), (giin(r, "surprised"), (1, -0.5, 0.3)))):
        g = guy(820 + k, lk, [("up", "surprised"), ("wave", "surprised")], flail(0, 1, 4), nf)
        drive(g, lambda f, d=d: tuple(loc + Vector(d) * 22 * max(0.0, (f - f_pop) / FPS) ** 0.7) if f > f_pop else (0, 0, -80), nf, 0,
              rot_fn=lambda f, k=k: (2.5 * f / FPS + k, 1.8 * f / FPS, 0))
    cam = (14.0, 10.0, 14.0)
    c = track_cam(lambda f: lerp3(cam, (18.0, 0.0, 22.0), smooth(f / nf)),
                  lambda f: lerp3(tuple(loc), (0, 70, -40), smooth((f - f_pop) / 90)), 1, nf, 22)
    shake(c, f_pop, f_pop + 20, 3.0, seed=133)
    return nf


# ============================ 8) その日の午後：駅前は札の海 ============================
def k08_flood(nf):
    FJ.morning()
    PF.crossing_set(seed=3)
    r = random.Random(140)
    lvl = 1.9
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, lvl))
    sea = bpy.context.object
    sea.data.materials.append(sea_mat(400))
    sea.visible_shadow = False
    for f, z in ((1, lvl), (nf, lvl + 0.5)):
        sea.location = (0, 0, z)
        sea.keyframe_insert("location", frame=f)
    rise = lambda f: lvl + 0.5 * (f - 1) / (nf - 1)  # noqa: E731
    bumps = bill_carpet(((-22, 22), (-14, 40)), 4200, seed=141, z=0.0, s=1.4, tilt=0.6, zr=0.18, name="sea_bumps")
    for f, z in ((1, lvl), (nf, lvl + 0.5)):
        bumps.location = (0, 0, z)
        bumps.keyframe_insert("location", frame=f)
    # 札の海から出ている車の屋根・信号
    for k, (x, y, rz, col) in enumerate([(-5.5, 5.0, 10, (0.85, 0.85, 0.85)), (4.8, 9.0, -20, (0.65, 0.12, 0.12)),
                                        (-3.0, 16.0, 80, (0.15, 0.20, 0.35)), (7.0, 2.0, 95, (0.95, 0.80, 0.2))]):
        cr = BF.car(x, y, rz, col, f"fcar{k}")
        cr.location.z = 0.1
    # 札の海で泳ぐ・浮かぶ人（胸から上だけ出ている）
    cam = (1.2, -5.0, lvl + 0.9)
    for k in range(30):
        x, y = r.uniform(-7, 7), r.uniform(-1.5, 18)
        if abs(x) < 1.0 and y < 1.5:
            continue
        face = r.choice(["happy", "surprised", "worried"])
        g = guy(900 + k, worker(r, face), [("up", face), ("wave", face)], flail(0, 1, r.choice([6, 8, 10])), nf)
        ph = r.uniform(0, 6.3)
        vx, vy = r.uniform(-0.25, 0.25), r.uniform(-0.25, 0.25)
        drive(g, lambda f, x=x, y=y, ph=ph, vx=vx, vy=vy: (x + vx * f / FPS, y + vy * f / FPS, rise(f) - 1.15 + 0.08 * math.sin(f / 9 + ph)),
              nf, face_to((x, y), cam) + r.uniform(-40, 40), wob=0.12, ph=ph)
    # 手前：札の上に寝ころぶ田中さん（札をばらまく）
    tg = guy(950, L(TANAKA, face="happy"), [("up", "happy"), ("wave", "happy")], flail(0, 1, 8), nf)
    drive(tg, lambda f: (0.3, 1.6, rise(f) - 0.75 + 0.05 * math.sin(f / 10)), nf, 200, rot_fn=lambda f: (math.radians(-60), 0, math.radians(200)))
    bubble("拾っても\n拾っても…", lambda f: (0.9, 1.6, rise(f) + 1.0), 30, nf + 1, cam, h=0.45, nf=nf, col=POP_COLS[4])
    bill_rain(nf, ((-12, 12), (-2, 24)), top=lvl + 9, bottom=lvl, n=380, seed=142, s=1.4, sp=(1.0, 1.8), sway=0.6)
    c = track_cam(lambda f: (cam[0] - 0.8 * smooth(f / nf), cam[1] + 1.2 * smooth(f / nf), rise(f) + 0.9 + 0.05 * math.sin(f / 12)),
                  lambda f: (0, 8.0, rise(f) + 1.2), 1, nf, 20)
    _ = c
    fill((0.0, -3.0, 5.0), (0, 4.0, 2.0), power=220, size=5)
    return nf


# ============================ 9) 次の日：おにぎり1個 100万円 ============================
def k09_value(nf):
    FJ.room((0.97, 0.97, 0.95), 1.1)
    W.box((0, 3, -0.05), (16, 16, 0.1), W.mat("store_floor", (0.86, 0.86, 0.84), 0.4), bevel=0)
    W.box((0, 3, 3.05), (16, 16, 0.1), W.mat("store_ceil", (0.98, 0.98, 0.98), 0.8, emit=(1, 1, 1), emit_strength=1.2), bevel=0)
    W.box((0, 8.0, 1.5), (16, 0.2, 3.0), W.mat("store_wall", (0.95, 0.95, 0.93), 0.8), bevel=0)
    for sx in (-1, 1):
        W.box((sx * 6.0, 3, 1.5), (0.2, 16, 3.0), W.mat("store_wall", (0.95, 0.95, 0.93), 0.8), bevel=0)
    stripe = [(0.20, 0.55, 0.30), (0.95, 0.55, 0.15), (0.15, 0.40, 0.80)]
    for k, c in enumerate(stripe):
        W.box((0, 7.88, 2.55 - 0.12 * k), (16, 0.05, 0.1), W.mat(f"store_str{k}", c, 0.5), bevel=0)
    r = random.Random(150)
    item_cols = [(0.95, 0.30, 0.30), (0.98, 0.85, 0.30), (0.30, 0.60, 0.95), (0.40, 0.80, 0.45), (0.98, 0.98, 0.96), (0.95, 0.55, 0.20)]
    for j, x in enumerate((-3.6, -1.2, 1.2, 3.6)):                          # 商品だな
        W.box((x, 5.4, 0.9), (1.8, 0.6, 1.8), W.mat("shelf", (0.85, 0.86, 0.88), 0.5), bevel=0.01)
        items = []
        for lv in range(4):
            for i in range(9):
                items.append((x - 0.8 + 0.2 * i, 5.15, 0.22 + 0.45 * lv, 0.15, 0.12, 0.2, 0.0))
        for ci in range(len(item_cols)):
            C.multi_box(items[ci::len(item_cols)], W.mat(f"item{ci}", item_cols[ci], 0.5), f"items{j}_{ci}")
    # 値札（大きく）
    for k, (txt, x) in enumerate((("おにぎり 1,000,000円", -2.4), ("からあげ 3,000,000円", 2.4))):
        p = paper_tex(f"price{k}.png", [(txt.split()[0], 110, (30, 30, 30)), (txt.split()[1], 130, (220, 20, 20))], size=(900, 420),
                      bg=(255, 240, 80), border=(220, 20, 20))
        PF.sign((x, 5.05, 2.25), 1.9, 0.9, p, f"price{k}", emit=0.6)
    # レジ台：店員と、札束を台車で運んできた田中さん
    W.box((0, 2.2, 0.5), (3.6, 0.8, 1.0), W.mat("counter", (0.92, 0.92, 0.90), 0.4), bevel=0.02)
    W.box((-1.0, 2.2, 1.15), (0.5, 0.4, 0.3), W.mat("register", (0.2, 0.2, 0.22), 0.4), bevel=0.02)
    clerk_look = worker(r, "surprised") | {"top": (0.25, 0.55, 0.85)}
    person((-0.6, 3.0, 0), 180, seed=960, look=clerk_look, arms="hold")
    W.box((0.0, 2.2, 1.01), (0.5, 0.3, 0.12), W.mat("onigiri_pack", (0.98, 0.98, 0.96), 0.4), bevel=0.02)
    W.box((0.0, 2.2, 1.06), (0.3, 0.2, 0.1), W.mat("nori", (0.08, 0.12, 0.08), 0.6), bevel=0.02)
    stack_pile(0.9, 2.2, 1.0, 5, 3, 6, "cnt_pile")
    tp = person((0.75, 1.0, 0), -25, seed=961, look=L(TANAKA, face="worried"), arms="hold")
    _ = tp
    cart = place_root("cart", (2.3, 1.6, 0), 60)
    W.box((0, 0, 0.55), (0.9, 1.3, 0.5), W.mat("cart", (0.30, 0.45, 0.80), 0.4), bevel=0.03).parent = cart
    for sx in (-1, 1):
        F._cyl(0.15, 0.15, 0.08, (sx * 0.45, -0.5, 0.15), W.mat("tire", (0.05, 0.05, 0.05), 0.8), rot=(0, math.radians(90), 0),
               verts=10).parent = cart
    pile = bill_ball(900, 0.45, seed=151, s=1.0, name="cart_pile", flat=0.6)
    pile.parent = cart
    pile.location = (0, 0, 1.0)
    cam = (0.9, -2.2, 1.75)
    bubble("100万円に\nなります", lambda f: (-0.75, 3.0, 2.3), 20, nf + 1, cam, h=0.6, nf=nf, col=POP_COLS[1])
    bubble("…足りない", lambda f: (1.0, 1.0, 2.05), 90, nf + 1, cam, h=0.32, nf=nf, col=POP_COLS[5])
    W.camera(cam, (-0.2, 3.2, 1.3), lens=22)
    c = bpy.context.scene.camera
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (0.9 - 0.4 * u, -2.2 + 0.6 * u, 1.75)
        W.aim(c, Vector((0.3 + 0.1 * u, 2.6, 1.35 + 0.15 * u)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    c["keep"] = 1
    fill((0.5, -0.5, 2.6), (0, 2.5, 1.2), power=120, size=3)
    return nf


# ============================ 10) 1週間後：公園で札の雪合戦 ============================
def k10_park(nf):
    FJ.day(elev=40, az=150)
    PF.park_set()
    r = random.Random(160)
    bill_carpet(((-14, 14), (-6, 16)), 6000, seed=161, z=0.03, s=1.2, tilt=0.4, zr=0.08, name="park_bills")
    # 札の雪だるま
    for k, (x, y) in enumerate(((-2.6, 6.0), (3.2, 8.0))):
        lo = bill_ball(1200, 0.62, seed=162 + k, s=1.0, name=f"sm_lo{k}")
        lo.location = (x, y, 0.55)
        hi = bill_ball(700, 0.42, seed=164 + k, s=0.9, name=f"sm_hi{k}")
        hi.location = (x, y, 1.35)
        for sx in (-1, 1):
            F._ball(0.05, (x + sx * 0.14, y - 0.38, 1.45), W.mat("coal", (0.05, 0.05, 0.05), 0.6), sub=2)
        W.box((x, y - 0.42, 1.36), (0.06, 0.16, 0.06), W.mat("carrot", (0.95, 0.45, 0.1), 0.6), rot=(math.radians(90), 0, 0), bevel=0.01)
    # 子どもたち（2組に分かれて投げ合う）
    kids = []
    for side, y0 in ((-1, 1.5), (1, 9.5)):
        for k in range(6):
            x = r.uniform(-4, 4)
            y = y0 + r.uniform(-1.0, 1.0)
            face = r.choice(["happy", "shout"])
            p = person((x, y, 0), 0 if side < 0 else 180, seed=980 + len(kids), look=worker(r, face), arms="up", alt="wave", nf=nf,
                       period=r.choice([6, 8]), scale=0.7)
            jump_keys(p, 1, nf, period=14, h=0.15, phase=r.randint(0, 13))
            kids.append((x, y, side))
    bm = bill_ball(80, 0.13, seed=170, s=0.45, name="snowball_src")
    bm.location = (0, 0, -60)
    for k in range(26):
        o = bpy.data.objects.new(f"sball{k}", None)
        bpy.context.collection.objects.link(o)
        ch = bpy.data.objects.new(f"sballm{k}", bm.data)
        bpy.context.collection.objects.link(ch)
        ch.parent = o
        a = kids[r.randrange(len(kids))]
        b = [q for q in kids if q[2] != a[2]][r.randrange(6)]
        f0 = r.randint(1, nf - 30)
        d = r.randint(22, 32)
        o.location = (0, 0, -60)
        o.keyframe_insert("location", frame=max(1, f0 - 1))
        for f in range(f0, min(nf + 2, f0 + d + 1)):
            u = (f - f0) / d
            o.location = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 1.3 + 2.2 * 4 * u * (1 - u))
            o.keyframe_insert("location", frame=f)
        o.location = (0, 0, -60)
        o.keyframe_insert("location", frame=min(nf + 1, f0 + d + 1))
        if f0 + d < nf:
            bill_burst((b[0], b[1], 1.3), f0 + d, nf, seed=1700 + k, n=14, v=(1.0, 2.0), s=0.8, grav=1.2, up=(0.0, 1.2), life=40)
    # 落ち葉のように舞う札
    bill_rain(nf, ((-10, 10), (-2, 14)), top=6.0, n=160, seed=171, s=1.0, sp=(0.4, 0.8), sway=0.8)
    cam = (5.5, -3.0, 2.0)
    c = track_cam(lambda f: lerp3(cam, (4.0, -2.0, 1.6), smooth(f / nf)), lambda f: lerp3((0, 5.0, 1.0), (0, 6.0, 1.2), smooth(f / nf)),
                  1, nf, 22)
    _ = c
    fill((3.0, -2.0, 3.0), (0, 5.0, 1.0), power=160, size=4)
    return nf


# ============================ 11) その夜：家（…やっぱり振込がいい） ============================
def k11_home(nf):
    UF.home_set(2.6)
    r = random.Random(180)
    bill_carpet(((-3, 3), (-0.5, 4)), 900, seed=181, z=0.02, s=1.0, tilt=0.3, zr=0.05, name="home_bills")
    stack_pile(1.6, 2.8, 0.0, 4, 4, 10, "home_pile0", rot=0.3)
    stack_pile(-1.8, 3.0, 0.0, 3, 3, 14, "home_pile1", rot=-0.2)
    cam = (0.3, -1.6, 1.5)
    wpos = (-0.55, 1.45, 0)
    wf = guy(990, WIFE, [("down", "worried"), ("hold", "neutral")], lambda f: 0 if f < 60 else 1, nf)
    drive(wf, lambda f: wpos, nf, 150, every=nf)
    tp = (0.45, 1.65, 0)
    tg = guy(991, TANAKA, [("down", "worried"), ("head", "worried")], lambda f: 0 if f < 70 else 1, nf)
    drive(tg, lambda f: tp, nf, 215, every=nf)
    bubble("…やっぱり\n振込がいい", lambda f: (wpos[0] - 0.2, wpos[1], 2.2), 14, nf + 1, cam, h=0.36, nf=nf)
    bubble("…だな", lambda f: (tp[0] + 0.2, tp[1], 2.15), 62, nf + 1, cam, h=0.3, nf=nf)
    c = W.camera(cam, (0.0, 1.6, 1.4), lens=24)
    c["keep"] = 1
    for f in range(1, nf + 1, 2):
        u = smooth(f / nf)
        c.location = (0.3 - 0.1 * u, -1.6 + 0.4 * u, 1.5)
        W.aim(c, Vector((0.0, 1.6, 1.35)))
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
    fill((0.4, -0.6, 2.2), (0, 1.6, 1.4), power=80, col=(1.0, 0.88, 0.72))
    _ = r
    return nf


SCENES = {k: v for k, v in globals().items() if callable(v) and k[:1] == "k" and k[1:3].isdigit() and "_" in k}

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
