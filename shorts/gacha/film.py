"""「もしも給料がガチャになったら？」全場面の3D（Blender / bpy）。給料版・嘘版・ボーナス版の部品とブロックの人を使う。
ルール：給料日に、会社のガチャを1回まわす。虹＝給料10倍、金＝2倍、銀＝いつも通り、白（はずれ）＝1000円。
流れ：給料日の会社で虹確定 → ルール → 予兆で金 → 先バレで虹 → 田中さんははずれ → 引き直しでドパドパ → 街中にガチャ
→ 議員だけ虹確定 → 社長の頭もドパる → 日本ガチャ → 宇宙まで虹の柱 → 結果ははずれ → 家。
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
RAINBOW = [(1.0, 0.10, 0.15), (1.0, 0.50, 0.0), (1.0, 0.90, 0.05), (0.15, 0.85, 0.25), (0.05, 0.55, 1.0), (0.35, 0.20, 1.0),
           (0.85, 0.20, 0.95)]
GOLD = (1.0, 0.72, 0.10)


# ============================ 虹・金の材料 ============================
_M = {}


def rainbow_mat(name="rainbow", axis="Z", scale=1.0, strength=3.0, offset=0.0):
    """虹のグラデーションで光る材料（axis の向きに色が並ぶ）。"""
    key = (name, axis, scale, strength, offset)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY_ADD'
    mul.inputs[1].default_value = scale
    mul.inputs[2].default_value = offset
    frc = nt.nodes.new("ShaderNodeMath")
    frc.operation = 'FRACT'
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    while len(cr.elements) < len(RAINBOW) + 1:
        cr.elements.new(0.5)
    for i, c in enumerate(RAINBOW + [RAINBOW[0]]):
        cr.elements[i].position = i / len(RAINBOW)
        cr.elements[i].color = (*c, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], frc.inputs[0])
    nt.links.new(frc.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    _M[key] = m
    return m


def glass_mat():
    if "glass" in _M:
        return _M["glass"]
    m = bpy.data.materials.new("gacha_glass")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.92, 0.96, 1.0, 1)
    bs.inputs["Roughness"].default_value = 0.05
    bs.inputs["Transmission Weight"].default_value = 1.0
    bs.inputs["IOR"].default_value = 1.2
    _M["glass"] = m
    return m


def kind_mat(kind):
    if kind == "rainbow":
        return rainbow_mat("cap_rainbow", "X", 1.0, 2.5)
    col = {"gold": GOLD, "silver": (0.80, 0.82, 0.86), "white": (0.95, 0.95, 0.95)}[kind]
    return W.mat(f"cap_{kind}", col, 0.25, emit=col, emit_strength=1.2 if kind == "gold" else 0.25)


# ============================ 速い紙ふぶき（形を使い回す＝たくさん作っても遅くならない） ============================
_CONF = {}
CONF_COLS = [(0.98, 0.20, 0.35), (1.0, 0.80, 0.10), (0.15, 0.55, 1.0), (0.25, 0.85, 0.40), (0.95, 0.35, 0.85), (1.0, 0.50, 0.10)]


def conf_mesh(ci, w=0.16, h=0.1):
    key = (ci, w, h)
    if key not in _CONF:
        me = bpy.data.meshes.new(f"conf{ci}_{w}")
        me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
        c = CONF_COLS[ci]
        me.materials.append(W.mat(f"rb_conf{ci}", c, 0.45, emit=c, emit_strength=0.8))
        _CONF[key] = me
    return _CONF[key]


def fflake(name, ci, w=0.16, h=0.1):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    o = bpy.data.objects.new(name + "m", conf_mesh(ci, w, h))
    bpy.context.collection.objects.link(o)
    o.parent = e
    o.visible_shadow = False
    return e


def fast_burst(p, f0, nf, seed=1, n=150, s=1.0):
    r = random.Random(seed)
    for k in range(n):
        o = fflake(f"fb{seed}_{k}", k % 6, 0.16 * s, 0.1 * s)
        o.location = (0, 0, -50)
        o.keyframe_insert("location", frame=max(1, f0 - 1))
        th, ph = r.uniform(0, 2 * math.pi), r.uniform(0.5, 1.45)
        v = r.uniform(2.5, 5.0) * s
        d = (math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph) * 0.7, math.sin(ph))
        rot0 = r.uniform(0, 6.3)
        for f in range(f0, min(nf + 2, f0 + 75), 2):
            t_ = (f - f0) / FPS
            dr = (1 - math.exp(-2.2 * t_)) / 2.2
            o.location = (p[0] + d[0] * v * dr, p[1] + d[1] * v * dr, max(0.05, p[2] + d[2] * v * dr - 0.45 * s * t_ * t_))
            o.rotation_euler = (rot0 + 7 * t_, 5 * t_, rot0)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def fast_rain(nf, area, top=4.0, n=260, seed=2, s=1.0):
    r = random.Random(seed)
    for k in range(n):
        o = fflake(f"fr{seed}_{k}", k % 6, 0.2 * s, 0.13 * s)
        x0, y0, z0 = r.uniform(*area[0]), r.uniform(*area[1]), r.uniform(0, top)
        sp, ph = r.uniform(0.4, 0.75) * s, r.uniform(0, 6.3)
        for f in range(1, nf + 1, 3):
            t_ = f / FPS
            o.location = (x0 + 0.25 * s * math.sin(2.1 * t_ + ph), y0 + 0.15 * s * math.cos(1.7 * t_ + ph), (z0 - sp * t_) % top)
            o.rotation_euler = (3.1 * t_ + ph, 2.3 * t_, ph)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


# ============================ ガチャの機械 ============================
def gacha_machine(x, y, s=1.0, name="gm", label="給料ガチャ", body=(0.88, 0.10, 0.16), rot=0.0, nf=0, seed=0):
    """大きなガチャの機械。root（Empty）と取っ手（handle）を返す。正面は -y。"""
    root = KF.place_root(name, (x, y, 0), rot)
    root.scale = (s, s, s)
    bm = W.mat(f"{name}_body", body, 0.35)
    wht = W.mat("gm_white", (0.97, 0.97, 0.95), 0.4)
    parts = [W.box((0, 0, 0.6), (1.4, 1.2, 1.2), bm, bevel=0.06),
             W.box((0, -0.61, 0.62), (1.1, 0.04, 0.9), wht, bevel=0.02),
             W.box((0, -0.64, 0.3), (0.4, 0.06, 0.28), W.mat("gm_hole", (0.03, 0.03, 0.03), 0.8), bevel=0.02),
             F._cyl(0.62, 0.62, 0.12, (0, 0, 1.26), bm, verts=32),
             F._cyl(0.35, 0.25, 0.3, (0, 0, 2.6), bm, verts=24)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.72, location=(0, 0, 1.95))
    dome = bpy.context.object
    bpy.ops.object.shade_smooth()
    dome.data.materials.append(glass_mat())
    parts.append(dome)
    # 中のカプセル（色とりどり）
    r = random.Random(seed + 7)
    cols = [(0.95, 0.20, 0.30), (1.0, 0.80, 0.10), (0.20, 0.55, 1.0), (0.30, 0.85, 0.40), (0.95, 0.40, 0.90), (1.0, 0.55, 0.10)]
    for ci, c in enumerate(cols):
        pts = []
        for _ in range(14):
            for _try in range(20):
                v = Vector((r.uniform(-0.55, 0.55), r.uniform(-0.55, 0.55), r.uniform(-0.6, 0.1)))
                if v.length < 0.55:
                    break
            pts.append((v.x, v.y, 1.95 + v.z, 0.12, (1, 1, 1)))
        parts.append(C.multi_ball(pts, W.mat(f"gm_cap{ci}", c, 0.3, emit=c, emit_strength=0.4), f"{name}_caps{ci}", sub=2))
    # 虹の輪（台のまわり）
    bpy.ops.mesh.primitive_torus_add(major_radius=0.66, minor_radius=0.06, major_segments=48, minor_segments=8, location=(0, 0, 1.33))
    ring = bpy.context.object
    ring.data.materials.append(rainbow_mat("gm_ring", "X", 1.0, 4.0))
    parts.append(ring)
    for o in parts:
        o.parent = root
    # 看板
    p = paper_tex(f"{name}_label.png", [(label, 150, (255, 255, 255))], size=(900, 240), bg=(230, 30, 60))
    sg = PF.sign((0, -0.66, 1.0), 0.95, 0.25, p, f"{name}_label", emit=1.0)
    sg.parent = root
    # 取っ手
    hd = KF.place_root(f"{name}_handle", (0.0, -0.68, 0.72))
    hd.parent = root
    hd.location = (0.0, -0.68, 0.72)
    F._cyl(0.17, 0.17, 0.08, (0, 0, 0), W.mat("gm_knob", (0.96, 0.82, 0.15), 0.3), rot=(math.radians(90), 0, 0), verts=20).parent = hd
    W.box((0, -0.06, 0), (0.42, 0.06, 0.09), W.mat("gm_bar", (0.98, 0.98, 0.98), 0.3), bevel=0.02).parent = hd
    # ゆっくり回る虹の輪
    for f in range(1, nf + 2, 3):
        ring.rotation_euler = (0, 0, 0.12 * f)
        ring.keyframe_insert("rotation_euler", frame=f)
    return root, hd


def turn(hd, f0, f1, turns=1.0):
    """取っ手をまわす。"""
    for f in range(max(1, f0 - 1), f1 + 2, 2):
        u = smooth((f - f0) / max(1, f1 - f0))
        hd.rotation_euler = (0, -2 * math.pi * turns * u, 0)
        hd.keyframe_insert("rotation_euler", frame=f)


def wobble(root, f0, f1, amp=0.04, seed=0):
    """機械がガタガタゆれる（予兆）。"""
    r = random.Random(seed)
    base = root.location.copy()
    root.keyframe_insert("location", frame=max(1, f0 - 1))
    for f in range(f0, f1 + 1):
        root.location = base + Vector((r.uniform(-amp, amp), r.uniform(-amp, amp), r.uniform(0, amp)))
        root.keyframe_insert("location", frame=f)
    root.location = base
    root.keyframe_insert("location", frame=f1 + 1)


def capsule(kind, name, s=1.0):
    """カプセル（下は白、上が色）。root と上のふた（lid）を返す。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    import bmesh
    for half, mat in (("lo", W.mat("cap_base", (0.97, 0.97, 0.97), 0.3)), ("hi", kind_mat(kind))):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.16 * s)
        kill = [v for v in bm.verts if (v.co.z > 0.0001 if half == "lo" else v.co.z < -0.0001)]
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        me = bpy.data.meshes.new(f"{name}_{half}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f"{name}_{half}", me)
        bpy.context.collection.objects.link(o)
        me.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = True
        if half == "lo":
            o.parent = root
        else:
            lid = bpy.data.objects.new(f"{name}_lidp", None)
            bpy.context.collection.objects.link(lid)
            lid.parent = root
            o.parent = lid
    return root, lid


def pull(machine_xy, s, kind, f_turn, f_drop, f_open, nf, name, hd, rot=0.0, beam=True, beam_h=8.0):
    """取っ手をまわす → カプセルが出る → 開く（虹や金の柱が立つ）。"""
    turn(hd, f_turn, f_turn + 14)
    a = math.radians(rot)
    fwd = Vector((math.sin(a), -math.cos(a), 0))
    x, y = machine_xy
    p0 = Vector((x, y, 0)) + fwd * 0.62 * s + Vector((0, 0, 0.3 * s))
    p1 = Vector((x, y, 0)) + fwd * 1.15 * s + Vector((0, 0, 0.16 * s))
    root, lid = capsule(kind, name, s)
    root.location = (0, 0, -60)
    root.keyframe_insert("location", frame=max(1, f_drop - 1))
    for f in range(f_drop, nf + 2):
        u = min(1.0, (f - f_drop) / 10)
        q = p0.lerp(p1, u) + Vector((0, 0, 0.25 * s * math.sin(math.pi * u)))
        root.location = q
        root.rotation_euler = (-8 * u, 0, a)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        if f > f_drop + 12:
            break
    for f in range(f_open, min(nf + 2, f_open + 30), 2):
        u = (f - f_open) / 30
        lid.location = (0, 0, 0.6 * s * smooth(u * 2))
        lid.rotation_euler = (2.5 * smooth(u * 2), 0.5 * u, 0)
        lid.keyframe_insert("location", frame=f)
        lid.keyframe_insert("rotation_euler", frame=f)
    lid.keyframe_insert("location", frame=max(1, f_open - 1))
    if kind in ("rainbow", "gold") and f_open <= nf:
        if beam:
            light_beam(tuple(p1), f_open, nf, kind, h=beam_h * s / max(1.0, s) if s < 2 else beam_h * s, r_=0.35 * s)
        burst_fx(tuple(p1 + Vector((0, 0, 0.3 * s))), f_open, nf, kind, s=s, seed=hash(name) % 1000)
    return root


def light_beam(p, f0, nf, kind="rainbow", h=8.0, r_=0.4, dur=None, name=None):
    """カプセルから立ちのぼる光の柱。"""
    m = rainbow_mat("beam_rb", "Z", 2.0 / max(1.0, h / 4), 4.0) if kind == "rainbow" else W.mat("beam_gold", GOLD, 0.3, emit=GOLD,
                                                                                                    emit_strength=5.0)
    o = F._cyl(r_, r_ * 1.6, h, (p[0], p[1], p[2] + h / 2), m, verts=24)
    o.name = name or f"beam{f0}_{int(p[0] * 10)}"
    o.visible_shadow = False
    dur = dur or 70
    keys = [(1, (1e-4, 1e-4, 1e-4)), (max(1, f0 - 1), (1e-4, 1e-4, 1e-4)), (f0 + 4, (1.3, 1.3, 1.0)), (f0 + 10, (1.0, 1.0, 1.0)),
            (f0 + dur, (0.8, 0.8, 1.0)), (f0 + dur + 10, (1e-4, 1e-4, 1.0))]
    for f, sc in keys:
        o.scale = sc
        o.keyframe_insert("scale", frame=f)
    # 柱は下から上へのびる
    o.location = (p[0], p[1], p[2])
    o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, h / 2)))
    for f, sz in ((max(1, f0 - 1), 1e-4), (f0 + 6, 1.0)):
        o.scale = (o.scale[0], o.scale[1], sz)
        o.keyframe_insert("scale", index=2, frame=f)
    bpy.ops.object.light_add(type='POINT', location=(p[0], p[1], p[2] + 1.0))
    lt = bpy.context.object
    lt.data.color = (1.0, 0.85, 0.5) if kind == "gold" else (1.0, 0.95, 1.0)
    lt.data.shadow_soft_size = 1.0
    for f, en in ((1, 0), (max(1, f0 - 1), 0), (f0 + 3, 2500 * r_), (f0 + dur, 1200 * r_), (f0 + dur + 10, 0)):
        lt.data.energy = en
        lt.data.keyframe_insert("energy", frame=f)
    return o


DEFER = []        # 紙ふぶきは最後にまとめて作る（人を作ったあとにする＝速い）


def burst_fx(p, f0, nf, kind="rainbow", s=1.0, seed=1):
    DEFER.append((p, f0, nf, kind, s, seed))


def _burst_fx(p, f0, nf, kind="rainbow", s=1.0, seed=1):
    """開いた瞬間：色とりどりの紙ふぶき＋金の粒。"""
    if f0 > nf:
        return
    fast_burst(p, f0, nf, seed=seed, n=int(110 * min(2.0, s)), s=min(3.0, s))
    rr = random.Random(seed)
    pts = [Vector((p[0] + rr.uniform(-0.3, 0.3) * s, p[1] + rr.uniform(-0.3, 0.3) * s, p[2] + rr.uniform(0, 0.4) * s)) for _ in range(28)]
    FJ.sparkle_points(pts, f0, 0.05 * s, 1.2 * s, seed=seed, life=(0.6, 1.2), name=f"gs{seed}_", center=(p[0], p[1]), burst=1.5 * s,
                      gold_ratio=1.0 if kind == "gold" else 0.5)


def rainbow_lights(nf, center=(0.0, 3.0), rad=(3.5, 2.5), z=2.9, power=9000, f_on=1, f_off=None, speed=1.8, cols=None, name="rl"):
    """天井をまわる色つきライト（虹の7色）。"""
    cols = cols or RAINBOW
    for k, c in enumerate(cols):
        bpy.ops.object.light_add(type='SPOT', location=(0, 0, z))
        L_ = bpy.context.object
        L_.name = f"{name}{k}"
        L_.data.color = c
        L_.data.spot_size = math.radians(34)
        L_.data.spot_blend = 0.4
        L_.data.shadow_soft_size = 0.3
        L_.rotation_euler = (math.radians(14), 0, math.radians(360 * k / len(cols)))
        for f in range(1, nf + 1, 2):
            a = speed * f / FPS + k * 2 * math.pi / len(cols)
            L_.location = (center[0] + rad[0] * math.cos(a), center[1] + rad[1] * math.sin(a), z)
            L_.keyframe_insert("location", frame=f)
            L_.data.energy = power if (f >= f_on and (f_off is None or f < f_off)) else 0
            L_.data.keyframe_insert("energy", frame=f)


def halo(parent, z=2.05, name="halo"):
    """頭の上の虹の輪（ドパドパ）。"""
    bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.035, major_segments=32, minor_segments=6, location=(0, 0, z))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(rainbow_mat("halo_rb", "X", 1.5, 5.0))
    o.parent = parent
    o.location = (0, 0, z)
    return o


def capsule_pile(cx, cy, R, n, seed, z=0.0, name="cpile"):
    """床にころがるカプセルの山。"""
    r = random.Random(seed)
    cols = [(0.95, 0.20, 0.30), (1.0, 0.80, 0.10), (0.20, 0.55, 1.0), (0.30, 0.85, 0.40), (0.95, 0.40, 0.90), (0.97, 0.97, 0.97)]
    for ci, c in enumerate(cols):
        pts = []
        for _ in range(n // len(cols)):
            a, d = r.uniform(0, 2 * math.pi), R * math.sqrt(r.random())
            h = max(0.0, (1 - d / R)) * R * 0.35
            pts.append((cx + d * math.cos(a), cy + d * math.sin(a), z + 0.14 + r.uniform(0, h), 0.15, (1, 1, 1)))
        C.multi_ball(pts, W.mat(f"pile_cap{ci}", c, 0.3, emit=c, emit_strength=0.3), f"{name}{ci}", sub=2)


def office_party(nf, seed=0, balloons=True):
    BF.office(seed=7)
    if balloons:
        rb = random.Random(seed + 61)
        UF.balloons([(sx * rb.uniform(2.0, 6.0), rb.uniform(0.5, 7.5), rb.uniform(1.6, 2.6)) for sx in (-1, 1) for _ in range(8)],
                    seed=seed + 61, r_=0.26)


# ============================ 冒頭：給料日の会社、虹確定！ ============================
def g00_open(nf):
    office_party(nf, seed=1)
    r = random.Random(1000)
    mx, my = 0.0, 1.4
    root, hd = gacha_machine(mx, my, 1.25, "gm0", nf=nf, seed=1)
    # 田中さん：取っ手をまわす → 虹！ → ばんざい
    tp = (0.0, -0.55, 0.0)
    tg = guy(1001, L(TANAKA, face="happy"), [("hold", "happy"), ("up", "surprised"), ("up", "happy")],
             lambda f: 0 if f < F_ON else (1 if f < F_ON + 20 else 2), nf)
    drive(tg, lambda f: (tp[0], tp[1], 0.0 if f < F_ON + 18 else 0.3 * abs(math.sin((f - F_ON) / 5))), nf, 0)
    wobble(root, fr(2.3), F_ON - 8, 0.035, seed=2)
    pull((mx, my), 1.25, "rainbow", fr(1.6), F_ON - 6, F_ON, nf, "cap0", hd, beam_h=3.0)
    # 行列の人たち：跳ねて手をふる
    for k in range(18):
        side = -1 if k % 2 == 0 else 1
        x = side * (1.1 + 0.55 * (k // 2) * 0.5) + r.uniform(-0.2, 0.2)
        y = -1.4 - 0.55 * (k // 2) + r.uniform(-0.2, 0.2)
        a = person((x, y, 0), face_to((x, y), (mx, my)), seed=1010 + k, look=worker(r, r.choice(["happy", "surprised"])),
                   arms=r.choice(["up", "wave"]), alt="up", nf=nf, period=r.choice([6, 7, 8]))
        jump_keys(a, 1, nf, period=r.choice([14, 16]), h=r.uniform(0.2, 0.4), phase=r.randint(0, 15))
    rainbow_lights(nf, center=(0.0, 1.0), rad=(3.0, 2.2), z=2.9, power=9000)
    fast_rain(nf, area=((-5, 5), (-3, 5)), top=3.0, n=300, seed=1002)
    def cam_in(f):
        u = min(1.0, f / F_ON)
        p = lerp3((-3.5, -8.0, 2.8), (1.2, -2.6, 1.6), smooth(u) * 0.8 + 0.2 * u)
        return (p[0] + 0.8 * math.sin(2 * math.pi * u) * (1 - u), p[1], p[2])
    c = track_cam(lambda f: cam_in(f) if f <= F_ON else lerp3((1.2, -2.6, 1.6), (1.6, -3.4, 1.3), smooth((f - F_ON) / 30)),
                  lambda f: lerp3((0.0, 3.0, 1.4), (mx, my, 1.4), smooth(f / F_ON)) if f <= F_ON
                  else lerp3((mx, my, 1.4), (mx, my, 2.6), smooth((f - F_ON) / 20)), 1, nf, 22)
    shake(c, 1, F_ON - 1, 0.6, seed=1003)
    shake(c, F_ON, F_ON + 16, 2.4, seed=1004)
    fill((1.0, -2.0, 2.6), (0, 1.4, 1.4), power=250, size=4)
    return nf


# ============================ 1) ルール（レアの表） ============================
def g01_rule(nf):
    office_party(nf, seed=2, balloons=False)
    r = random.Random(1100)
    rows = [("虹", "給料 10倍", (250, 250, 250), None), ("金", "給料 2倍", (120, 70, 0), (255, 200, 40)),
            ("銀", "いつも通り", (40, 40, 50), (210, 214, 222)), ("白", "1000円", (60, 60, 60), (245, 245, 245))]
    for k, (a, b, fg, bg) in enumerate(rows):
        p = paper_tex(f"rare{k}.png", [(f"{a}　{b}", 150, fg)], size=(1400, 300), bg=bg or (255, 255, 255))
        z = 2.45 - 0.55 * k
        sg = PF.sign((0.0, 8.82, z), 4.2, 0.48, p, f"rare{k}", emit=0.8)
        if bg is None:
            sg.data.materials.clear()
            sg.data.materials.append(rainbow_mat("rare_rb", "X", 1.0, 2.2))
            p2 = paper_tex("rare0_txt.png", [("虹　給料 10倍", 150, (255, 255, 255))], size=(1400, 300), bg=(40, 30, 60))
            sg2 = PF.sign((0.0, 8.78, z), 3.0, 0.42, p2, "rare0t", emit=1.0)
            _ = sg2
    for k, kind in enumerate(("rainbow", "gold", "silver", "white")):
        cp, lid = capsule(kind, f"show{k}", 1.4)
        cp.location = (-1.8 + 1.2 * k, 8.2, 0.95)
        W.box((-1.8 + 1.2 * k, 8.2, 0.4), (0.5, 0.5, 0.8), W.mat("pedestal", (0.95, 0.95, 0.95), 0.4), bevel=0.02)
        for f in range(1, nf + 2, 3):
            cp.rotation_euler = (0.3, 0, 0.08 * f)
            cp.keyframe_insert("rotation_euler", frame=f)
    for k in range(10):
        x, y = r.uniform(-4, 4), r.uniform(4.0, 6.5)
        person((x, y, 0), face_to((x, y), (0, 9)) + r.uniform(-20, 20), seed=1110 + k, look=worker(r, r.choice(["surprised", "happy"])),
               arms=r.choice(["down", "cheek", "up"]))
    rainbow_lights(nf, center=(0.0, 6.5), rad=(3.0, 1.5), z=2.9, power=5000)
    track_cam(lambda f: lerp3((1.6, 3.2, 1.7), (0.6, 4.2, 1.6), smooth(f / nf)), lambda f: (0.0, 8.8, 1.6), 1, nf, 22)
    fill((0.0, 5.0, 2.5), (0, 8.8, 1.6), power=200, size=4)
    return nf


# ============================ 2) 予兆：機械がゆれる → 金 ============================
def g02_yocho(nf):
    office_party(nf, seed=3)
    r = random.Random(1200)
    mx, my = 0.0, 1.4
    root, hd = gacha_machine(mx, my, 1.25, "gm2", nf=nf, seed=3)
    f_turn, f_yocho, f_gold, f_drop, f_open = 12, fr(1.4), fr(2.4), fr(3.4), fr(3.7)
    wp = (0.25, -0.55, 0.0)
    g = guy(1201, worker(r, "worried"), [("hold", "worried"), ("hold", "surprised"), ("up", "happy")],
            lambda f: 0 if f < f_yocho else (1 if f < f_open else 2), nf)
    drive(g, lambda f: (wp[0], wp[1], 0.0 if f < f_open + 4 else 0.35 * abs(math.sin((f - f_open) / 5))), nf, 0)
    wobble(root, f_yocho, f_drop - 2, 0.05, seed=4)
    pull((mx, my), 1.25, "gold", f_turn, f_drop, f_open, nf, "cap2", hd, beam_h=3.0)
    # 予兆：赤いライト → 金のライト
    rainbow_lights(nf, center=(0.0, 1.0), rad=(2.8, 2.0), z=2.9, power=6000, f_off=f_yocho, name="rl_n")
    rainbow_lights(nf, center=(0.0, 1.0), rad=(2.0, 1.4), z=2.9, power=14000, f_on=f_yocho, f_off=f_gold, speed=6.0,
                   cols=[(1.0, 0.05, 0.05)] * 4, name="rl_r")
    rainbow_lights(nf, center=(0.0, 1.0), rad=(2.4, 1.8), z=2.9, power=14000, f_on=f_gold, speed=3.0, cols=[GOLD] * 5, name="rl_g")
    for k in range(12):
        side = -1 if k % 2 == 0 else 1
        x, y = side * (1.2 + 0.4 * (k // 2)), -1.2 - 0.5 * (k // 2)
        a = person((x, y, 0), face_to((x, y), (mx, my)), seed=1210 + k, look=worker(r, r.choice(["surprised", "happy"])),
                   arms=r.choice(["cheek", "up"]), alt="up", nf=nf, period=8)
        jump_keys(a, f_open, nf, period=14, h=0.3, phase=r.randint(0, 13))
    fast_rain(nf, area=((-5, 5), (-3, 5)), top=3.0, n=160, seed=1202)
    c = track_cam(lambda f: lerp3((1.5, -2.8, 1.5), (0.9, -2.0, 1.4), smooth(f / f_open)) if f <= f_open
                  else lerp3((0.9, -2.0, 1.4), (1.6, -3.2, 1.4), smooth((f - f_open) / 30)),
                  lambda f: (mx, my, 1.4) if f <= f_open else lerp3((mx, my, 1.4), (mx, my, 2.4), smooth((f - f_open) / 20)), 1, nf, 22)
    shake(c, f_yocho, f_drop, 1.6, seed=1203)
    shake(c, f_open, f_open + 14, 2.2, seed=1204)
    fill((1.0, -2.0, 2.6), (0, 1.4, 1.4), power=220, size=4)
    return nf


# ============================ 3) 先バレ：虹が光って会社中が絶叫 ============================
def g03_sakibare(nf):
    office_party(nf, seed=4)
    r = random.Random(1300)
    mx, my = 0.0, 1.4
    root, hd = gacha_machine(mx, my, 1.25, "gm3", nf=nf, seed=4)
    f_saki, f_drop, f_open = fr(0.85), fr(2.7), fr(3.0)
    wp = (-0.2, -0.55, 0.0)
    g = guy(1301, worker(r, "neutral"), [("hold", "neutral"), ("up", "surprised"), ("up", "happy")],
            lambda f: 0 if f < f_saki else (1 if f < f_open else 2), nf)
    drive(g, lambda f: (wp[0], wp[1], 0.0 if f < f_saki + 4 else 0.4 * abs(math.sin((f - f_saki) / 5))), nf, 0)
    pull((mx, my), 1.25, "rainbow", 6, f_drop, f_open, nf, "cap3", hd, beam_h=3.0)
    # 先バレ：機械の中が虹に光る
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.7, location=(mx, my, 1.95 * 1.25))
    glow = bpy.context.object
    glow.data.materials.append(rainbow_mat("saki_glow", "Z", 2.0, 6.0))
    for f, s in ((1, 1e-4), (f_saki - 1, 1e-4), (f_saki + 3, 1.2), (f_saki + 8, 1.0)):
        glow.scale = (s,) * 3
        glow.keyframe_insert("scale", frame=f)
    rainbow_lights(nf, center=(0.0, 3.0), rad=(4.0, 3.0), z=2.9, power=12000, f_on=f_saki, speed=4.0)
    # 会社中が絶叫して跳ねる
    for k in range(24):
        x, y = r.uniform(-6, 6), r.uniform(-3.5, 7)
        if abs(x) < 1.2 and -1.5 < y < 2.6:
            continue
        a = person((x, y, 0), face_to((x, y), (mx, my)), seed=1310 + k, look=worker(r, r.choice(["shout", "surprised", "happy"])),
                   arms="up", alt="wave", nf=nf, period=6)
        jump_keys(a, f_saki, nf, period=r.choice([12, 14]), h=r.uniform(0.3, 0.5), phase=r.randint(0, 11))
    fast_rain(nf, area=((-6, 6), (-4, 7)), top=3.0, n=260, seed=1302)
    c = track_cam(lambda f: lerp3((-1.8, -3.2, 1.7), (-1.0, -2.4, 1.6), smooth(f / nf)),
                  lambda f: (mx, my, 1.5) if f <= f_open else lerp3((mx, my, 1.5), (mx, my, 2.5), smooth((f - f_open) / 20)), 1, nf, 20)
    shake(c, f_saki, f_saki + 12, 2.0, seed=1303)
    shake(c, f_open, f_open + 14, 2.2, seed=1304)
    fill((-1.0, -2.0, 2.6), (0, 1.4, 1.4), power=220, size=4)
    return nf


# ============================ 4) 田中さんははずれ ============================
def g04_hazure(nf):
    BF.office(seed=7)
    r = random.Random(1400)
    mx, my = 0.0, 1.4
    root, hd = gacha_machine(mx, my, 1.25, "gm4", nf=nf, seed=5)
    f_drop, f_open = fr(1.8), fr(2.5)
    tp = (0.0, -0.55, 0.0)
    tg = guy(1401, L(TANAKA, face="neutral"), [("hold", "happy"), ("down", "worried"), ("head", "worried")],
             lambda f: 0 if f < f_open else (1 if f < f_open + 25 else 2), nf)
    drive(tg, lambda f: tp, nf, 0, every=nf)
    pull((mx, my), 1.25, "white", 8, f_drop, f_open, nf, "cap4", hd)
    p = paper_tex("sen_en.png", [("1000円", 160, (60, 60, 60))], size=(700, 300), bg=(250, 250, 246), border=(150, 150, 150))
    sg = PF.sign((0.0, -0.1, 1.2), 0.5, 0.22, p, "sen_en", rot_z=0)
    for f, s in ((1, 1e-4), (f_open + 6, 1e-4), (f_open + 12, 1.0)):
        sg.scale = (s,) * 3
        sg.keyframe_insert("scale", frame=f)
    bubble("…え", lambda f: (0.35, -0.55, 2.2), f_open + 18, nf + 1, (1.4, -3.0, 1.5), h=0.3, nf=nf)
    for k in range(8):
        side = -1 if k % 2 == 0 else 1
        x, y = side * (1.3 + 0.4 * (k // 2)), -1.0 - 0.5 * (k // 2)
        person((x, y, 0), face_to((x, y), (mx, my)) + 160 * (k % 3 == 0), seed=1410 + k, look=worker(r, r.choice(["worried", "neutral"])),
               arms=r.choice(["down", "cheek"]))
    track_cam(lambda f: lerp3((1.4, -3.0, 1.5), (0.7, -2.0, 1.45), smooth(f / nf)), lambda f: (0.0, 0.2, 1.3), 1, nf, 24)
    fill((1.0, -2.0, 2.6), (0, 0.5, 1.4), power=120, size=4)
    return nf


# ============================ 5) 引き直し1回1万円 → ドパドパ ============================
def g05_dopa(nf):
    office_party(nf, seed=5)
    r = random.Random(1500)
    mx, my = 0.0, 1.4
    root, hd = gacha_machine(mx, my, 1.25, "gm5", nf=nf, seed=6)
    kinds = ["gold", "rainbow", "silver", "gold", "white", "rainbow", "gold"]
    for k in range(7):
        f0 = 8 + k * 24
        pull((mx, my), 1.25, kinds[k], f0, f0 + 10, f0 + 14, nf, f"cap5_{k}", hd, beam_h=3.0)
    capsule_pile(mx, my - 1.0, 1.4, 180, seed=1501)
    # 行列：頭の上に虹の輪、1万円札を持って跳ねる
    for k in range(20):
        y = -1.2 - 0.6 * k
        x = 0.4 * math.sin(k * 0.8)
        if k > 7:
            x, y = -1.8 - 0.6 * (k - 8), -1.2 - 0.6 * 7 + 0.3 * math.sin(k)
        a = person((x, y, 0), face_to((x, y), (mx, my)), seed=1510 + k, look=worker(r, "happy"), arms="up", alt="wave", nf=nf, period=6)
        jump_keys(a, 1, nf, period=14, h=r.uniform(0.15, 0.3), phase=r.randint(0, 13))
        hl = halo(a, 2.05, f"halo{k}")
        for f in range(1, nf + 2, 3):
            hl.rotation_euler = (0.2, 0, 0.3 * f)
            hl.keyframe_insert("rotation_euler", frame=f)
        b = KF.bill_obj(f"hb{k}", 1.0)
        b.parent = a
        b.location = (0.3, 0.1, 2.1)
        b.rotation_euler = (math.radians(80), 0, 0)
    rainbow_lights(nf, center=(0.0, 0.0), rad=(3.0, 3.0), z=2.9, power=10000, speed=3.0)
    fast_rain(nf, area=((-5, 5), (-8, 4)), top=3.0, n=240, seed=1502)
    track_cam(lambda f: lerp3((3.6, -6.5, 2.4), (2.4, -4.2, 2.0), smooth(f / nf)), lambda f: lerp3((0, -2.0, 1.4), (0, 0.6, 1.6), smooth(f / nf)),
              1, nf, 20)
    fill((2.0, -3.0, 2.6), (0, -1.0, 1.4), power=250, size=5)
    return nf


# ============================ 6) 街中にガチャ ============================
def g06_city(nf):
    KF.FJ.sky(lo=(0.85, 0.93, 1.0), hi=(0.28, 0.56, 1.0), strength=1.1)
    FJ.sun(58, -25, 6.2, (1.0, 0.97, 0.90))
    C.EXPOSURE += 0.45
    PF.crossing_set(seed=3)
    r = random.Random(1600)
    p = paper_tex("gacha_screen.png", [("給料ガチャ", 200, (255, 230, 60)), ("きょう開催！", 130, (255, 255, 255))], size=(1200, 700),
                  bg=(200, 30, 120))
    KF.big_screen(p, "gacha_screen")
    spots = [(-7.0, 7.0, 30), (7.0, 7.5, -30), (-7.5, -3.0, 60), (7.5, -2.5, -60), (0.0, 13.0, 0)]
    kinds = ["rainbow", "gold", "rainbow", "gold", "rainbow"]
    later = []
    for k, (x, y, rz) in enumerate(spots):
        root, hd = gacha_machine(x, y, 2.6, f"cgm{k}", rot=rz, nf=nf, seed=10 + k)
        for j in range(3):
            f0 = 10 + 40 * j + 9 * k
            if f0 + 14 <= nf:
                later.append(((x, y), kinds[(k + j) % 5], f0, f"ccap{k}_{j}", hd, rz))
        # 行列
        a = math.radians(rz)
        fwd = Vector((math.sin(a), -math.cos(a), 0))
        for q in range(9):
            pos = Vector((x, y, 0)) + fwd * (3.2 + 0.65 * q) + Vector((0.3 * math.sin(q), 0.3 * math.cos(q), 0))
            pa = person(tuple(pos), face_to(tuple(pos), (x, y)), seed=1610 + k * 10 + q, look=worker(r, r.choice(["happy", "surprised"])),
                        arms=r.choice(["up", "wave", "down"]), alt="up", nf=nf, period=r.choice([7, 9]))
            jump_keys(pa, 1, nf, period=16, h=r.uniform(0.1, 0.3), phase=r.randint(0, 15))
    for (xy, kind, f0, nm, hd, rz) in later:              # 人を作ったあとで（速い）
        pull(xy, 2.6, kind, f0, f0 + 10, f0 + 14, nf, nm, hd, rot=rz, beam_h=25.0)
    fast_rain(nf, area=((-10, 10), (-5, 14)), top=8.0, n=320, seed=1602)
    track_cam(lambda f: lerp3((2.0, -14.0, 3.0), (1.0, -10.0, 6.5), smooth(f / nf)), lambda f: lerp3((0, 6.0, 3.0), (0, 6.0, 8.0), smooth(f / nf)),
              1, nf, 20)
    fill((0.0, -8.0, 8.0), (0, 4.0, 2.0), power=1500, size=10)
    return nf


# ============================ 7) 国会議員の給料もガチャ → FEVER の議員がドパる ============================
def g07_diet(nf):
    BF.diet_building()
    r = random.Random(1700)
    mx, my = 0.0, 9.2
    root, hd = gacha_machine(mx, my, 1.6, "dgm", label="議員ガチャ", body=(0.20, 0.30, 0.75), nf=nf, seed=20)
    f_open = fr(1.2)
    pull((mx, my), 1.6, "rainbow", 8, f_open - 6, f_open, nf, "dcap0", hd, beam_h=14.0)
    # FEVER を当てた議員：腕をふり回し、体を左右にゆらしてドパる
    gp = (0.9, 7.1, 1.0)
    poses = [("hold", "neutral"), ("up", "happy"), ("wave", "happy"), ("up", "shout")]
    g = guy(1701, ELDER | {"face": "happy"}, poses, lambda f: 0 if f < f_open else 1 + ((f // 4) % 3), nf)

    def gpos(f):
        if f < f_open:
            return gp
        t_ = (f - f_open) / FPS
        return (gp[0] + 0.12 * math.sin(2 * math.pi * 1.6 * t_), gp[1], gp[2] + 0.18 * abs(math.sin(2 * math.pi * 1.6 * t_)))
    drive(g, gpos, nf, 200, every=1,
          rot_fn=lambda f: (0.0, 0.35 * math.sin(2 * math.pi * 1.6 * (f - f_open) / FPS) * (f >= f_open),
                            math.radians(-200 + 25 * math.sin(2 * math.pi * 0.8 * (f - f_open) / FPS) * (f >= f_open))))
    hl = halo(g, 2.1, "giin_halo")
    hl.scale = (1.6, 1.6, 1.6)
    for f in range(1, nf + 2, 2):
        hl.rotation_euler = (0.3 * math.sin(f / 4), 0, 0.5 * f)
        hl.scale = (1e-4,) * 3 if f < f_open else (1.6,) * 3
        hl.keyframe_insert("rotation_euler", frame=f)
        hl.keyframe_insert("scale", frame=f)
    bubble("フィーバー\nきたーっ！", lambda f: Vector(gpos(f)) + Vector((0.7, 0, 2.5)), f_open + 10, nf + 1, (3.2, 2.6, 2.6), h=0.55, nf=nf,
           col=POP_COLS[1])
    # まわりの議員も、つられて跳ねる
    for k in range(8):
        x = -4.0 + 1.1 * k
        if abs(x - gp[0]) < 0.8:
            continue
        a = person((x, 7.6 + 0.3 * (k % 2), 1.0), 180 + r.uniform(-25, 25), seed=1710 + k, look=giin(r, r.choice(["surprised", "happy"])),
                   arms=r.choice(["up", "wave"]), alt="up", nf=nf, period=r.choice([6, 8]))
        jump_keys(a, f_open, nf, period=14, h=0.25, phase=r.randint(0, 13))
    rainbow_lights(nf, center=(0.0, 7.0), rad=(3.0, 1.5), z=5.0, power=30000, f_on=f_open, speed=4.0)
    fast_rain(nf, area=((-4, 4), (5.5, 9)), top=4.5, n=220, seed=1702)
    c = track_cam(lambda f: lerp3((3.6, 1.8, 2.4), (2.6, 3.4, 2.2), smooth(f / nf)),
                  lambda f: lerp3((0.3, 8.0, 2.2), (0.8, 7.1, 2.0), smooth(f / f_open)), 1, nf, 24)
    shake(c, f_open, f_open + 14, 2.2, seed=1703)
    fill((2.0, 3.0, 4.0), (0.8, 7.1, 2.0), power=400, size=5)
    return nf


# ============================ 8) 社長の頭もドパってしまった ============================
def g08_boss(nf):
    BF.office(seed=7)
    r = random.Random(1800)
    mx, my = 0.0, 1.4
    root, hd = gacha_machine(mx, my, 1.25, "gm8", nf=nf, seed=8)
    kinds = ["rainbow", "gold", "white", "rainbow", "gold", "silver", "rainbow", "gold", "rainbow"]
    for k in range(9):
        f0 = 6 + k * 22
        if f0 + 14 <= nf:
            pull((mx, my), 1.25, kinds[k], f0, f0 + 8, f0 + 12, nf, f"cap8_{k}", hd, beam_h=3.0)
    capsule_pile(mx, my - 1.2, 2.6, 420, seed=1801)
    # 社長：頭の上に大きな虹の輪、跳ねながらまわし続ける
    bp = (0.25, -0.6, 0.0)
    g = guy(1802, BOSS | {"face": "happy"}, [("hold", "happy"), ("up", "shout"), ("wave", "happy")], lambda f: (f // 11) % 3, nf)
    drive(g, lambda f: (bp[0], bp[1], 0.32 + 0.25 * abs(math.sin(f / 6))), nf, 0)
    hl = halo(g, 2.1, "boss_halo")
    hl.scale = (1.8, 1.8, 1.8)
    for f in range(1, nf + 2, 2):
        hl.rotation_euler = (0.25, 0, 0.45 * f)
        hl.keyframe_insert("rotation_euler", frame=f)
    bubble("あと1回！\nあと1回だけ！", lambda f: (0.9, -0.6, 2.7), fr(4.0), nf + 1, (2.0, -3.6, 1.8), h=0.45, nf=nf, col=POP_COLS[0])
    # 空っぽの金庫（会社のお金）
    W.box((-2.4, 0.4, 0.55), (0.9, 0.8, 1.1), W.mat("safe", (0.25, 0.27, 0.30), 0.4), bevel=0.04)
    W.box((-2.4, -0.02, 0.55), (0.75, 0.05, 0.95), W.mat("safe_in", (0.05, 0.05, 0.05), 0.8), bevel=0)
    p = paper_tex("safe0.png", [("会社のお金", 90, (255, 255, 255)), ("0円", 160, (255, 80, 60))], size=(700, 420), bg=(40, 40, 40))
    PF.sign((-2.4, -0.06, 1.35), 0.8, 0.48, p, "safe_sign", emit=1.0)
    rainbow_lights(nf, center=(0.0, 0.5), rad=(3.0, 2.5), z=2.9, power=11000, speed=4.0)
    fast_rain(nf, area=((-4, 4), (-3, 4)), top=3.0, n=220, seed=1803)
    c = track_cam(lambda f: lerp3((2.0, -3.6, 1.8), (1.2, -2.6, 2.1), smooth(f / nf)), lambda f: lerp3((0, 0.4, 1.6), (0, 0.6, 2.0), smooth(f / nf)),
                  1, nf, 20)
    shake(c, 1, nf, 0.8, seed=1804)
    fill((1.0, -2.0, 2.6), (0, 0.6, 1.6), power=200, size=4)
    return nf


# ============================ 9) 日本ガチャ（東京湾の巨大ガチャ） ============================
def g09_mega(nf):
    FJ.sky(lo=(1.0, 0.82, 0.62), hi=(0.35, 0.45, 0.85), strength=1.0)
    FJ.sun(14, -10, 5.0, (1.0, 0.78, 0.55))
    W.box((0, 300, -0.5), (3000, 3000, 1.0), W.mat("bay_sea", (0.10, 0.28, 0.45), 0.15), bevel=0)
    W.box((0, -20, 0.5), (400, 40, 2.0), W.mat("bay_shore", (0.55, 0.55, 0.52), 0.9), bevel=0)
    C.skyline(seed=21, y_from=-140, y_to=-50, x=(-300, 300), n=40, hmin=20, hmax=80)
    mx, my = 0.0, 160.0
    root, hd = gacha_machine(mx, my, 60.0, "mega", label="日本ガチャ", nf=nf, seed=30)
    f_open = fr(4.6)
    # 岸の人たち：取っ手につながる長い綱をみんなで引く
    rope = W.mat("mega_rope", (0.85, 0.75, 0.45), 0.8)
    a0, a1 = Vector((0, -5, 1.5)), Vector((0, my - 0.68 * 60, 0.72 * 60))
    W.box(tuple((a0 + a1) / 2), (1.2, (a1 - a0).length, 1.2), rope, rot=(math.atan2(a1.z - a0.z, a1.y - a0.y), 0, 0), bevel=0)
    r = random.Random(1900)
    for k in range(70):
        x, y = r.uniform(-14, 14), r.uniform(-12, -1)
        a = person((x, y, 1.5), 0 + r.uniform(-20, 20), seed=1910 + k, look=worker(r, r.choice(["shout", "happy"])), arms="up", alt="hold",
                   nf=nf, period=r.choice([10, 12]))
        jump_keys(a, 1, nf, period=20, h=0.15, phase=r.randint(0, 19))
    turn(hd, 20, f_open - 20, 1.0)
    wobble(root, fr(2.6), f_open - 4, 1.2, seed=31)
    light_beam((mx, my - 70, 30), f_open, nf, "rainbow", h=900.0, r_=18.0, dur=200)
    burst_fx((mx, my - 70, 40), f_open, nf, "rainbow", s=3.0, seed=1901)
    rainbow_lights(nf, center=(0.0, 0.0), rad=(10.0, 6.0), z=20.0, power=200000, f_on=fr(2.6), speed=2.0)
    c = track_cam(lambda f: lerp3((6.0, -24.0, 6.0), (4.0, -30.0, 10.0), smooth(f / nf)),
                  lambda f: lerp3((0, 60, 30), (0, 120, 120), smooth((f - f_open + 30) / 60)), 1, nf, 22)
    shake(c, fr(2.6), f_open, 1.2, seed=1902)
    shake(c, f_open, f_open + 20, 3.0, seed=1903)
    fill((0.0, -18.0, 8.0), (0, -6.0, 2.0), power=1500, size=10)
    return nf


# ============================ 10) 宇宙まで虹の柱 → 結果ははずれ ============================
def g10_space(nf):
    UF.space_set(earth_z=-960.0)
    eloc = Vector((0, 0, -960.0))
    d = Vector((0.06, 0.32, 1.0)).normalized()
    root = eloc + d * 901.0
    f_off = fr(2.4)
    o = F._cyl(36.0, 60.0, 520.0, tuple(root + d * 260.0), rainbow_mat("space_rb", "Z", 6.0, 3.5), rot=d.to_track_quat('Z', 'Y').to_euler(),
               verts=32)
    o.visible_shadow = False
    for f, s in ((1, 1.0), (f_off - 4, 1.05), (f_off + 6, 1e-4)):
        o.scale = (s, s, 1.0)
        o.keyframe_insert("scale", frame=f)
    # はずれ：白いカプセルがぽとり
    cp, lid = capsule("white", "space_white", 200.0)
    top = root + d * 420.0
    cp.location = (0, 0, -3000)
    cp.keyframe_insert("location", frame=f_off - 1)
    for f in range(f_off, nf + 2, 2):
        u = smooth((f - f_off) / 40)
        cp.location = top.lerp(root + d * 80.0, u)
        cp.rotation_euler = (0.4, 0.2 * f / FPS, 0)
        cp.keyframe_insert("location", frame=f)
        cp.keyframe_insert("rotation_euler", frame=f)
    C.point_light(tuple(root + d * 150), 3_000_000, (1.0, 0.95, 1.0), 60.0)
    cam = tuple(root + Vector((560.0, -520.0, 340.0)))
    track_cam(lambda f: lerp3(cam, tuple(root + Vector((460.0, -430.0, 300.0))), smooth(f / nf)),
              lambda f: tuple(root + d * (200 - 80 * smooth((f - f_off) / 40))), 1, nf, 24)
    return nf


# ============================ 11) その夜：家 ============================
def g11_home(nf):
    UF.home_set(2.6)
    cam = (0.3, -1.6, 1.5)
    wpos, tp = (-0.55, 1.45, 0), (0.45, 1.65, 0)
    wf = guy(2001, WIFE, [("up", "happy"), ("wave", "happy")], lambda f: (f // 12) % 2, nf)
    drive(wf, lambda f: wpos, nf, 150, every=nf)
    hl = halo(wf, 2.0, "wife_halo")
    for f in range(1, nf + 2, 3):
        hl.rotation_euler = (0.2, 0, 0.3 * f)
        hl.keyframe_insert("rotation_euler", frame=f)
    tg = guy(2002, TANAKA, [("down", "worried"), ("head", "worried")], lambda f: 0 if f < 70 else 1, nf)
    drive(tg, lambda f: tp, nf, 215, every=nf)
    bubble("来月こそ\n虹よ！", lambda f: (wpos[0] - 0.2, wpos[1], 2.3), 12, nf + 1, cam, h=0.36, nf=nf, col=POP_COLS[4])
    bubble("…ふつうの給料が\nいいな", lambda f: (tp[0] + 0.25, tp[1], 2.15), 62, nf + 1, cam, h=0.32, nf=nf)
    for k, kind in enumerate(("rainbow", "gold", "white", "silver", "white")):
        cp, lid = capsule(kind, f"home_cap{k}", 1.0)
        cp.location = (-0.4 + 0.22 * k, 0.6, 0.45)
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


SCENES = {k: v for k, v in globals().items() if callable(v) and k[:1] == "g" and k[1:3].isdigit() and "_" in k}

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    W.reset()
    nf = TL.shot(name)["frames"]
    SCENES[name](nf)
    for args in DEFER:
        _burst_fx(*args)
    for cam in FJ.cams():
        cam["orbit"] = min(cam.get("orbit", 13.0) * 0.55, 8.0)
        cam["push"] = min(cam.get("push", 0.3), 0.18)
    if os.environ.get("DRY"):
        print("built", name, len(bpy.data.objects), "objects", flush=True)
        sys.exit(0)
    FJ.render(out, nf, step, first, last)
    print("rendered", name, flush=True)
