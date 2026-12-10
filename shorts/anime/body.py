"""なめらかな人の体（巨人）を一からモデリングして、骨（アーマチュア）で動かす。
作り方：
  1. 骨組みの点（背骨・首・頭・腕・脚・足）を線でつなぎ、点ごとに太さ（横・前後）を決める。
  2. Blender のスキンモディファイアで肉づけ → サブディビジョンでなめらかに → 1枚のメッシュにする。
  3. 胸・おしり・ふくらはぎなどを、点の位置で少しふくらませる（形を整える）。
  4. 目・鼻・耳・髪（短い黒髪）をつける。顔は特定のキャラクターに似せない、ふつうの人の顔。
  5. 骨を作り、頂点ごとに近い骨の重み（なめらかに切りかわる）をつけて動かす。
身長 1.0 で作り、使うときに身長 h 倍にする。正面は +y。
"""
import math

import bpy
import bmesh
from mathutils import Vector, Matrix

D2R = math.pi / 180

# ---------- 1. 骨組みの点：(名前, 位置, 横の半径, 前後の半径) ----------
P = {}


def pt(name, x, y, z, rx, ry=None):
    P[name] = ((x, y, z), rx, ry if ry is not None else rx)


# 胴（股 → 腰 → おなか → 胸 → 首 → 頭）
pt("crotch", 0, -0.002, 0.468, 0.060, 0.058)
pt("pelvis", 0, -0.006, 0.515, 0.100, 0.072)
pt("waist", 0, 0.000, 0.590, 0.086, 0.062)
pt("belly", 0, 0.004, 0.650, 0.094, 0.066)
pt("chest", 0, 0.006, 0.722, 0.112, 0.074)
pt("uchest", 0, 0.000, 0.790, 0.108, 0.062)
pt("neckb", 0, -0.004, 0.828, 0.046, 0.044)
pt("neck", 0, 0.000, 0.858, 0.040, 0.042)
pt("jaw", 0, 0.012, 0.888, 0.046, 0.052)
pt("head", 0, 0.002, 0.932, 0.060, 0.068)
pt("crown", 0, -0.006, 0.975, 0.046, 0.054)
for s, sx in (("L", 1), ("R", -1)):
    # 肩 → 上腕 → ひじ → 前腕 → 手首 → 手
    pt(f"clav{s}", sx * 0.120, -0.004, 0.802, 0.050, 0.046)
    pt(f"sh{s}", sx * 0.180, -0.004, 0.790, 0.048, 0.046)
    pt(f"arm{s}", sx * 0.196, -0.006, 0.715, 0.037, 0.038)
    pt(f"el{s}", sx * 0.210, -0.008, 0.635, 0.029, 0.030)
    pt(f"fa{s}", sx * 0.222, -0.002, 0.570, 0.033, 0.029)
    pt(f"wr{s}", sx * 0.234, 0.004, 0.496, 0.022, 0.015)
    pt(f"hand{s}", sx * 0.238, 0.008, 0.452, 0.028, 0.012)
    pt(f"fing{s}", sx * 0.240, 0.010, 0.400, 0.018, 0.009)
    # 股関節 → ふともも → ひざ → ふくらはぎ → 足首 → かかと・つま先
    pt(f"hip{s}", sx * 0.082, -0.004, 0.470, 0.070, 0.070)
    pt(f"th{s}", sx * 0.086, 0.004, 0.385, 0.058, 0.060)
    pt(f"kn{s}", sx * 0.088, 0.004, 0.282, 0.040, 0.043)
    pt(f"calf{s}", sx * 0.088, -0.010, 0.205, 0.043, 0.048)
    pt(f"ank{s}", sx * 0.088, -0.006, 0.062, 0.024, 0.026)
    pt(f"heel{s}", sx * 0.088, -0.016, 0.022, 0.026, 0.028)
    pt(f"ball{s}", sx * 0.090, 0.060, 0.016, 0.032, 0.014)
    pt(f"toe{s}", sx * 0.090, 0.098, 0.012, 0.026, 0.010)

EDGES = [("crotch", "pelvis"), ("pelvis", "waist"), ("waist", "belly"), ("belly", "chest"), ("chest", "uchest"),
         ("uchest", "neckb"), ("neckb", "neck"), ("neck", "jaw"), ("jaw", "head"), ("head", "crown")]
for s in "LR":
    EDGES += [("uchest", f"clav{s}"), (f"clav{s}", f"sh{s}"), (f"sh{s}", f"arm{s}"), (f"arm{s}", f"el{s}"), (f"el{s}", f"fa{s}"),
              (f"fa{s}", f"wr{s}"), (f"wr{s}", f"hand{s}"), (f"hand{s}", f"fing{s}"),
              ("crotch", f"hip{s}"), (f"hip{s}", f"th{s}"), (f"th{s}", f"kn{s}"), (f"kn{s}", f"calf{s}"), (f"calf{s}", f"ank{s}"),
              (f"ank{s}", f"heel{s}"), (f"heel{s}", f"ball{s}"), (f"ball{s}", f"toe{s}")]

# ---------- 骨：(名前, 根もと, 先, 親) ----------
BONES = [
    ("pelvis", (0, 0, 0.470), (0, 0, 0.560), None),
    ("spine", (0, 0, 0.560), (0, 0, 0.815), "pelvis"),
    ("neck", (0, 0, 0.815), (0, 0, 1.000), "spine"),
]
for s, sx in (("L", 1), ("R", -1)):
    BONES += [(f"sh{s}", (sx * 0.150, -0.004, 0.795), (sx * 0.210, -0.008, 0.635), "spine"),
              (f"el{s}", (sx * 0.210, -0.008, 0.635), (sx * 0.240, 0.010, 0.400), f"sh{s}"),
              (f"hip{s}", (sx * 0.084, 0, 0.475), (sx * 0.088, 0.004, 0.282), "pelvis"),
              (f"knee{s}", (sx * 0.088, 0.004, 0.282), (sx * 0.088, 0.000, 0.040), f"hip{s}")]

# 頂点ごとに、どの骨の仲間か（骨組みの点の名前で決める）
GROUP_OF = {"crotch": "pelvis", "pelvis": "pelvis", "waist": "spine", "belly": "spine", "chest": "spine", "uchest": "spine",
            "neckb": "neck", "neck": "neck", "jaw": "neck", "head": "neck", "crown": "neck"}
for s in "LR":
    GROUP_OF.update({f"clav{s}": "spine", f"sh{s}": f"sh{s}", f"arm{s}": f"sh{s}", f"el{s}": f"el{s}", f"fa{s}": f"el{s}",
                     f"wr{s}": f"el{s}", f"hand{s}": f"el{s}", f"fing{s}": f"el{s}",
                     f"hip{s}": f"hip{s}", f"th{s}": f"hip{s}", f"kn{s}": f"knee{s}", f"calf{s}": f"knee{s}",
                     f"ank{s}": f"knee{s}", f"heel{s}": f"knee{s}", f"ball{s}": f"knee{s}", f"toe{s}": f"knee{s}"})


def _seg_dist(p, a, b):
    a, b = Vector(a), Vector(b)
    ab = b - a
    u = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared)))
    return (p - (a + ab * u)).length


def _shape(v):
    """肉づけのあとの形の調整（胸・肩・おしり・ふくらはぎ・おなか）。v は Vector（身長1の座標）。"""
    x, y, z = v
    ax = abs(x)
    # 胸板：胸の高さで前へ少し出す
    if 0.68 < z < 0.79 and y > 0 and ax < 0.11:
        k = math.sin((z - 0.68) / 0.11 * math.pi) * (1 - ax / 0.11)
        v.y += 0.010 * k
    # 肩の丸み：肩の上を少し持ち上げて外へ
    if 0.76 < z < 0.83 and 0.12 < ax < 0.22:
        v.z += 0.006 * math.sin((ax - 0.12) / 0.10 * math.pi)
    # おしり：腰の高さで後ろへ
    if 0.44 < z < 0.56 and y < 0 and ax < 0.12:
        v.y -= 0.016 * math.sin((z - 0.44) / 0.12 * math.pi)
    # ふくらはぎ：後ろへ
    if 0.14 < z < 0.27 and y < 0 and 0.04 < ax < 0.14:
        v.y -= 0.008 * math.sin((z - 0.14) / 0.13 * math.pi)
    # 背中：肩甲骨のあたりを少し後ろへ
    if 0.70 < z < 0.80 and y < 0 and 0.03 < ax < 0.10:
        v.y -= 0.006 * math.sin((z - 0.70) / 0.10 * math.pi)
    return v


_CACHE = {}


def body_mesh():
    """肉づけしたなめらかな体のメッシュ（1回だけ作って使い回す）と、頂点ごとの重み。"""
    if "mesh" in _CACHE:
        return _CACHE["mesh"], _CACHE["weights"]
    names = list(P)
    me = bpy.data.meshes.new("giant_skel")
    me.from_pydata([P[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    o = bpy.data.objects.new("giant_skel", me)
    bpy.context.collection.objects.link(o)
    sk = o.modifiers.new("skin", 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        me.skin_vertices[0].data[i].radius = (P[n][1], P[n][2])
    me.skin_vertices[0].data[names.index("pelvis")].use_root = True
    sub = o.modifiers.new("sub", 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    body = bpy.data.meshes.new_from_object(oe)
    body.name = "giant_body"
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    for v in body.vertices:
        v.co = _shape(v.co.copy())
    for p in body.polygons:
        p.use_smooth = True
    # 重み：骨組みの点の仲間の骨と、となりの骨をなめらかにまぜる
    bones = {b[0]: (b[1], b[2]) for b in BONES}
    weights = []
    for v in body.vertices:
        p = v.co
        d = sorted(((_seg_dist(p, *bones[n]), n) for n in bones), key=lambda q: q[0])
        # 腕と胴、脚と脚がまざらないように：近い2本までで、左右をまたがない
        best = d[0]
        cand = [best]
        for dd, n in d[1:3]:
            side_ok = not ((n.endswith("L") and best[1].endswith("R")) or (n.endswith("R") and best[1].endswith("L")))
            if side_ok and dd < best[0] * 1.8 + 0.01:
                cand.append((dd, n))
        ws = [(1.0 / max(1e-4, dd) ** 4, n) for dd, n in cand]
        t = sum(w for w, _ in ws)
        weights.append([(n, w / t) for w, n in ws])
    _CACHE["mesh"], _CACHE["weights"] = body, weights
    return body, weights


def _mat(name, col, rough=0.5, sss=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.02, 0.01, 0.006)
    except Exception:
        pass
    return m


def skin_mat(col):
    key = "gskin_%.2f_%.2f_%.2f" % col
    return _mat(key, col, 0.48, 0.08)


class Rig:
    """なめらかな体の巨人を1体つくる。arm＝アーマチュアのオブジェクト（これを動かす・大きさを変える）。"""

    def __init__(self, h=15.0, loc=(0, 0, 0), face=0.0, skin=(0.62, 0.40, 0.30), hair=True, name="g", seed=0):
        body, weights = body_mesh()
        ad = bpy.data.armatures.new(f"{name}_arm")
        arm = bpy.data.objects.new(f"{name}_root", ad)
        bpy.context.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        for bn, a, b, par in BONES:
            eb = ad.edit_bones.new(bn)
            eb.head, eb.tail = Vector(a), Vector(b)
            eb.roll = 0.0
            if par:
                eb.parent = ad.edit_bones[par]
        # 向きをそろえる：どの骨も「x 軸＝体の右→左（+x）」に近くなるよう roll を合わせる
        for eb in ad.edit_bones:
            eb.align_roll(Vector((0, 1, 0)) if abs(eb.vector.normalized().z) > 0.5 else Vector((0, 0, 1)))
        bpy.ops.object.mode_set(mode='OBJECT')
        me = body.copy()
        me.name = f"{name}_body"
        ob = bpy.data.objects.new(f"{name}_body", me)
        bpy.context.collection.objects.link(ob)
        ob.parent = arm
        sm = skin_mat(skin)
        me.materials.clear()
        me.materials.append(sm)
        groups = {bn: ob.vertex_groups.new(name=bn) for bn, *_ in BONES}
        by = {}
        for i, ws in enumerate(weights):
            for bn, w in ws:
                by.setdefault((bn, round(w, 3)), []).append(i)
        for (bn, w), idx in by.items():
            groups[bn].add(idx, w, 'REPLACE')
        mod = ob.modifiers.new("arm", 'ARMATURE')
        mod.object = arm
        self.arm, self.body = arm, ob
        self.pb = arm.pose.bones
        for b in self.pb:
            b.rotation_mode = 'XYZ'
        self._face(name, skin, hair, seed)
        arm.location = loc
        arm.rotation_euler = (0, 0, face * D2R)
        arm.scale = (h, h, h)
        self.h = h
        self.now = {}

    def _child(self, me, m, bone, loc, rot=(0, 0, 0), name="p"):
        """骨にくっつく部品（目・鼻・耳・髪）。loc は身長1の座標（体の座標）。"""
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(m)
        o.parent = self.arm
        o.parent_type = 'BONE'
        o.parent_bone = bone
        bb = self.arm.data.bones[bone]
        # 骨の先が原点になるので、体の座標 → 骨の先からの座標へ
        mw = bb.matrix_local
        tail = mw @ Vector((0, bb.length, 0))
        o.matrix_parent_inverse = Matrix.Identity(4)
        rel = mw.to_3x3().inverted() @ (Vector(loc) - tail)
        o.location = rel
        o.rotation_euler = rot
        return o

    def _face(self, name, skin, hair, seed):
        def ell(rx, ry, rz, seg=20, rings=12):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
            for v in bm.verts:
                v.co = (v.co.x * rx, v.co.y * ry, v.co.z * rz)
            me = bpy.data.meshes.new("ell")
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            return me
        sm = skin_mat(skin)
        white = _mat("g_eyewhite", (0.80, 0.78, 0.74), 0.25)
        iris = _mat("g_iris", (0.05, 0.035, 0.025), 0.15)
        brow = _mat("g_brow", (0.06, 0.045, 0.035), 0.7)
        lip = _mat("g_lip_%.2f" % skin[0], (skin[0] * 0.78, skin[1] * 0.62, skin[2] * 0.62), 0.45)
        for sx in (-1, 1):
            self._child(ell(0.0105, 0.006, 0.0075), white, "neck", (sx * 0.022, 0.058, 0.938), name=f"{name}_eyew")
            self._child(ell(0.0058, 0.004, 0.0058), iris, "neck", (sx * 0.022, 0.0625, 0.938), name=f"{name}_iris")
            self._child(ell(0.016, 0.006, 0.004), brow, "neck", (sx * 0.024, 0.060, 0.953), (0, sx * 0.12, 0), name=f"{name}_brow")
            self._child(ell(0.008, 0.016, 0.019), sm, "neck", (sx * 0.058, 0.002, 0.930), name=f"{name}_ear")
            self._child(ell(0.013, 0.006, 0.007), sm, "neck", (sx * 0.022, 0.056, 0.946), name=f"{name}_lid")
        self._child(ell(0.010, 0.016, 0.020), sm, "neck", (0, 0.064, 0.922), (0.25, 0, 0), name=f"{name}_nose")
        self._child(ell(0.020, 0.006, 0.0045), lip, "neck", (0, 0.060, 0.900), name=f"{name}_lip")
        self._child(ell(0.030, 0.020, 0.018), sm, "neck", (0, 0.046, 0.887), name=f"{name}_chin")
        if hair:
            hm = _mat("g_hair", (0.035, 0.028, 0.022), 0.55)
            self._child(ell(0.064, 0.072, 0.050, 28, 16), hm, "neck", (0, -0.006, 0.952), (-0.15, 0, 0), name=f"{name}_hair")

    # ---- 動き（作り方シリーズの Person と同じ書き方：角度は度、x＝前へ振る） ----
    # 骨の向きによる符号の違いを、ここでそろえる
    SIGN = {"pelvis": (1, 1, 1), "spine": (1, 1, 1), "neck": (1, 1, 1)}
    JOINTS = ("spine", "neck", "shL", "shR", "elL", "elR", "hipL", "hipR", "kneeL", "kneeR")

    def _apply(self, k, v):
        v = (v, 0, 0) if isinstance(v, (int, float)) else tuple(v) + (0,) * (3 - len(v))
        rx, ry, rz = v
        side = -1 if k.endswith("R") else 1
        b = self.pb[k]
        if k in ("spine", "neck"):
            b.rotation_euler = (-rx * D2R * 1.0 * CAL["up_x"], rz * D2R, ry * D2R)
        else:
            # 下向きの骨：x＝前へ振る、外へ開く（ry）は骨の z 軸まわり
            b.rotation_euler = (rx * D2R * CAL["down_x"], rz * D2R * side, ry * D2R * side * CAL["down_z"])
        self.now[k] = v

    def pose(self, f, **kw):
        for k in self.JOINTS:
            self._apply(k, kw.get(k, self.now.get(k, 0)))
            self.pb[k].keyframe_insert("rotation_euler", frame=f)
        if "hz" in kw:
            self.pb["pelvis"].location = (0, kw["hz"] * CAL["hz"], 0)
            self.pb["pelvis"].keyframe_insert("location", frame=f)


# 符号の合わせ（calibrate() で確かめて決めた値）
CAL = {"up_x": 1, "down_x": 1, "down_z": 1, "hz": 1}


def calibrate():
    """骨の向きの符号を実際に動かして確かめる：前へ振ると手先が +y、外へ開くと |x| が増え、背中を曲げると頭が +y、hz で腰が上がる。"""
    r = Rig(1.0, name="cal")
    sc = bpy.context.scene
    arm = r.arm

    def tail(bn):
        bpy.context.view_layer.update()
        pb = arm.pose.bones[bn]
        return arm.matrix_world @ pb.tail

    r.pose(1)
    sc.frame_set(1)
    base = {bn: tail(bn) for bn in ("elL", "kneeL", "neck", "elR")}
    r._apply("shL", (40, 0, 0))
    bpy.context.view_layer.update()
    if tail("elL").y < base["elL"].y:
        CAL["down_x"] = -1
    r._apply("shL", (0, 30, 0))
    if tail("elL").x < base["elL"].x:
        CAL["down_z"] = -1
    r._apply("shL", 0)
    r._apply("spine", -30)          # 前かがみ（マイナス）で頭が前へ
    if tail("neck").y < base["neck"].y:
        CAL["up_x"] = -1
    r._apply("spine", 0)
    bpy.context.view_layer.update()
    r.pb["pelvis"].location = (0, 0.05, 0)
    bpy.context.view_layer.update()
    if tail("neck").z < base["neck"].z:
        CAL["hz"] = -1
    r.pb["pelvis"].location = (0, 0, 0)
    for o in [arm] + list(arm.children):
        bpy.data.objects.remove(o)
    return dict(CAL)
