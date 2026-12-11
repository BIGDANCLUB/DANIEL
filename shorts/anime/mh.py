"""なめらかな人の体の巨人（MakeHuman の基本の体＝CC0 素材）を Blender で組み立てて、骨で動かす。
素材：makehumancommunity/makehuman の data/3dobjs/base.obj・data/rigs/default.mhskel・default_weights.mhw
（ファイルの頭に「2020年9月に CC0 として公開」と明記。assets/makehuman/ に置く。無ければ取りに行く）。
顔はふつうの人の顔（特定のキャラクターに似せない）。髪は頭の上の面を黒くぬった短髪。目は白目と黒目の玉を足す。
身長 1.0・足もと z=0・正面 +y に直してから、身長 h 倍で使う。
動かし方は作り方シリーズの Person と同じ：角度は度、(前へ振る, 外へ開く, ねじる)。"""
import json
import math
import os
import urllib.request

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

D2R = math.pi / 180
HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "assets", "makehuman")
SRC = "https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/"
FILES = {"base.obj": "3dobjs/base.obj", "default.mhskel": "rigs/default.mhskel", "default_weights.mhw": "rigs/default_weights.mhw",
         "caucasian-male-young.target": "targets/macrodetails/caucasian-male-young.target",
         "african-male-young.target": "targets/macrodetails/african-male-young.target",
         "asian-male-young.target": "targets/macrodetails/asian-male-young.target",
         "universal-male-young-maxmuscle-minweight.target": "targets/macrodetails/universal-male-young-maxmuscle-minweight.target"}
# 体つき：男性（3つの人種の平均＝特定の人に寄せない）＋ 筋肉を少し多め
SHAPE = [("caucasian-male-young.target", 1 / 3), ("african-male-young.target", 1 / 3), ("asian-male-young.target", 1 / 3),
         ("universal-male-young-maxmuscle-minweight.target", 1.0)]   # 筋肉が多く脂肪が少ない（胸・腹・肩の形が出る）


def fetch():
    os.makedirs(ASSET, exist_ok=True)
    for fn, rel in FILES.items():
        p = os.path.join(ASSET, fn)
        if not os.path.exists(p):
            urllib.request.urlretrieve(SRC + rel, p)
    return ASSET


_BASE = {}


def _conv(v):
    """MakeHuman（y が上、正面 +z）→ Blender（z が上、正面 +y）。180度回すだけ（左右は入れかわらない向きに）。"""
    return Vector((-v[0], v[2], v[1]))


def base():
    """体のメッシュ（身長1）、骨の位置、重みを1回だけ読む。"""
    if _BASE:
        return _BASE
    fetch()
    vs, faces, cur = [], [], None
    raw = []
    for ln in open(os.path.join(ASSET, "base.obj")):
        if ln.startswith("v "):
            raw.append([float(a) for a in ln.split()[1:4]])
        elif ln.startswith("g "):
            cur = ln.split()[1]
        elif ln.startswith("f ") and cur == "body":
            faces.append([int(a.split("/")[0]) - 1 for a in ln.split()[1:]])
    for fn, wt in SHAPE:                     # 形の調整（MakeHuman の target：頂点番号と動かす量）
        for ln in open(os.path.join(ASSET, fn)):
            if ln[:1].isdigit():
                a = ln.split()
                i = int(a[0])
                raw[i][0] += wt * float(a[1])
                raw[i][1] += wt * float(a[2])
                raw[i][2] += wt * float(a[3])
    vs = [_conv(v) for v in raw]
    used = sorted({i for f in faces for i in f})
    zmin = min(vs[i].z for i in used)
    zmax = max(vs[i].z for i in used)
    s = 1.0 / (zmax - zmin)
    vs = [Vector((v.x * s, v.y * s, (v.z - zmin) * s)) for v in vs]
    sk = json.load(open(os.path.join(ASSET, "default.mhskel")))
    jp = {n: sum((vs[i] for i in idx), Vector()) / len(idx) for n, idx in sk["joints"].items()}
    bones = {}
    for bn, b in sk["bones"].items():
        bones[bn] = (jp[b["head"]], jp[b["tail"]], b["parent"])
    w = json.load(open(os.path.join(ASSET, "default_weights.mhw")))["weights"]
    _BASE.update(vs=vs, faces=faces, bones=bones, weights=w, eyes=(jp["eye.L____head"], jp["eye.R____head"]))
    return _BASE


def skin_mat(col, ao_dist=0.6):
    """写実寄りの肌：くぼみ（筋肉のみぞ・わき・ひじ）を暗く（AO）、赤み・日焼けの大きなむら、毛穴の細かいでこぼこ、
    ほどよいつやとサブサーフェス（大きさは巨人の身長に合わせる）。"""
    name = "mh_skin2_%.2f_%.2f_%.2f_%.1f" % (*col, ao_dist)
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = _mat(name, col, 0.48, 0.18)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    try:
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.18)
        b.inputs["Subsurface Scale"].default_value = 0.06 * ao_dist / 0.6
        b.inputs["Specular IOR Level"].default_value = 0.45
        b.inputs["Coat Weight"].default_value = 0.08
        b.inputs["Coat Roughness"].default_value = 0.35
    except Exception:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")

    def noise(scale, detail):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        return n
    big = noise(4.0, 3.0)        # 赤み・日焼けのむら
    pores = noise(700.0, 2.0)    # 毛穴
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (col[0] * 0.92, col[1] * 0.95, col[2] * 0.98, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (min(1, col[0] * 1.12), col[1] * 0.98, col[2] * 0.92, 1)
    nt.links.new(big.outputs["Fac"], ramp.inputs[0])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = ao_dist
    ao.samples = 8
    aor = nt.nodes.new("ShaderNodeMapRange")
    aor.inputs["To Min"].default_value = 0.5
    aor.inputs["To Max"].default_value = 1.0
    nt.links.new(ao.outputs["AO"], aor.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs[0], mix.inputs[6])
    nt.links.new(aor.outputs[0], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    nt.links.new(pores.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def muscle_mat(ao_dist=2.0):
    """皮のない、筋肉がむき出しの体（医学の人体模型のような汎用の見た目）：濃い赤に、細い筋のすじ（たて長にのばした細かいノイズ）、
    筋肉のかたまりのさかい目のみぞ（たて長のボロノイのふち＋AO）、しめったつや。特定のキャラクターの模様（帯・顔の形）は入れない。"""
    name = "mh_muscle3_%.1f" % ao_dist
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = _mat(name, (0.36, 0.05, 0.04), 0.42, 0.06)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    try:
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.2, 0.1)
        b.inputs["Subsurface Scale"].default_value = 0.1
        b.inputs["Specular IOR Level"].default_value = 0.55
        b.inputs["Coat Weight"].default_value = 0.18
        b.inputs["Coat Roughness"].default_value = 0.3
    except Exception:
        pass
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")

    def mapped(scale):
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        L(tc.outputs["Object"], mp.inputs["Vector"])
        return mp
    fib = nt.nodes.new("ShaderNodeTexNoise")            # 細い筋のすじ（たて長）
    fib.inputs["Scale"].default_value = 1.0
    fib.inputs["Detail"].default_value = 3.0
    L(mapped((420.0, 420.0, 14.0)).outputs[0], fib.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")          # 筋肉のかたまりのさかい目
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 1.0
    L(mapped((15.0, 15.0, 4.5)).outputs[0], vor.inputs["Vector"])
    edge = nt.nodes.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = 0.0
    edge.inputs["From Max"].default_value = 0.06
    edge.inputs["To Min"].default_value = 0.55
    edge.inputs["To Max"].default_value = 1.0
    L(vor.outputs["Distance"], edge.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.17, 0.015, 0.018, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.46, 0.05, 0.05, 1)
    L(fib.outputs["Fac"], ramp.inputs[0])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = ao_dist
    ao.samples = 8
    aor = nt.nodes.new("ShaderNodeMapRange")
    aor.inputs["To Min"].default_value = 0.3
    aor.inputs["To Max"].default_value = 1.0
    L(ao.outputs["AO"], aor.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY'
    L(aor.outputs[0], mul.inputs[0])
    L(edge.outputs[0], mul.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0
    L(ramp.outputs[0], mix.inputs[6])
    L(mul.outputs[0], mix.inputs[7])
    L(mix.outputs[2], b.inputs["Base Color"])
    h = nt.nodes.new("ShaderNodeMath")                  # でこぼこ：かたまりのふくらみ＋すじ
    h.operation = 'MULTIPLY_ADD'
    h.inputs[1].default_value = 0.15
    L(fib.outputs["Fac"], h.inputs[0])
    L(edge.outputs[0], h.inputs[2])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.004
    L(h.outputs[0], bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def hair_mat():
    """短い黒髪：細かいでこぼこ（毛の向きのすじ）で、ぬった色ではなく髪に見せる。"""
    m = bpy.data.materials.get("mh_hair2")
    if m:
        return m
    m = _mat("mh_hair2", (0.022, 0.017, 0.013), 0.75)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (900.0, 900.0, 60.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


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


_PROTO = {}
ARM_DOWN = -40.0


def proto():
    """ひな形：体のメッシュ（重みつき）とアーマチュア。巨人ごとにコピーして使う。"""
    if _PROTO:
        return _PROTO
    B = base()
    me = bpy.data.meshes.new("mh_body")
    me.from_pydata(B["vs"], [], B["faces"])
    me.validate()
    for p in me.polygons:
        p.use_smooth = True
    # 髪：頭のてっぺんから後ろの面（おでこより上・耳より上）を髪の材質に
    me.materials.append(None)
    me.materials.append(None)
    eye_z = B["eyes"][0].z
    for p in me.polygons:
        c = p.center
        if c.z > eye_z + 0.028 or (c.z > eye_z - 0.02 and c.y < B["eyes"][0].y - 0.075 and c.z > 0.86):
            p.material_index = 1
    # 髪の殻：髪の面だけを残したコピーを、外へ少しふくらませる（頭にのった短髪の厚み）
    hme = me.copy()
    hme.name = "mh_hair"
    bm = bmesh.new()
    bm.from_mesh(hme)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != 1], context='FACES_ONLY')
    bm.normal_update()
    for v in bm.verts:
        if v.link_faces:
            v.co += v.normal * 0.0032
    bm.to_mesh(hme)
    bm.free()
    for p in hme.polygons:
        p.material_index = 0
    ad = bpy.data.armatures.new("mh_arm")
    arm = bpy.data.objects.new("mh_proto", ad)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for bn, (h, t, par) in B["bones"].items():
        eb = ad.edit_bones.new(bn)
        eb.head, eb.tail = h, t
        if (t - h).length < 1e-5:
            eb.tail = h + Vector((0, 0, 0.005))
    for bn, (h, t, par) in B["bones"].items():
        if par:
            ad.edit_bones[bn].parent = ad.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    body = bpy.data.objects.new("mh_proto_body", me)
    bpy.context.collection.objects.link(body)
    for bn, lst in B["weights"].items():
        g = body.vertex_groups.new(name=bn)
        by = {}
        for i, wv in lst:
            by.setdefault(round(wv, 4), []).append(i)
        for wv, idx in by.items():
            g.add(idx, wv, 'REPLACE')
    hair = bpy.data.objects.new("mh_proto_hair", hme)
    bpy.context.collection.objects.link(hair)
    for g in body.vertex_groups:
        hair.vertex_groups.new(name=g.name)
    for bn, lst in B["weights"].items():
        g = hair.vertex_groups[bn]
        for i, wv in lst:
            g.add([i], wv, 'REPLACE')
    arm.hide_render = True
    body.hide_render = True
    hair.hide_render = True
    arm.location = body.location = hair.location = (0, 0, -1000)
    _PROTO.update(arm=arm, body=body, hair=hair)
    return _PROTO


# 動かす関節 → 骨（いくつかの骨に分けて回すものは割合つき）
MAP = {
    "spine": [("spine02", 0.5), ("spine03", 0.5)],
    "neck": [("neck01", 0.5), ("head", 0.5)],
    "shL": [("upperarm01.L", 1.0)], "shR": [("upperarm01.R", 1.0)],
    "elL": [("lowerarm01.L", 1.0)], "elR": [("lowerarm01.R", 1.0)],
    "hipL": [("upperleg01.L", 1.0)], "hipR": [("upperleg01.R", 1.0)],
    "kneeL": [("lowerleg01.L", 1.0)], "kneeR": [("lowerleg01.R", 1.0)],
}


class MHGiant:
    """なめらかな体の巨人。root＝アーマチュアのオブジェクト（場所・向き・大きさ）。"""
    JOINTS = ("spine", "neck", "shL", "shR", "elL", "elR", "hipL", "hipR", "kneeL", "kneeR")

    def __init__(self, h=15.0, loc=(0, 0, 0), face=0.0, skin=(0.60, 0.40, 0.30), name="g", seed=0, subsurf=1):
        P = proto()
        arm = P["arm"].copy()
        arm.data = P["arm"].data
        arm.name = f"{name}_root"
        bpy.context.collection.objects.link(arm)
        arm.hide_render = False
        body = P["body"].copy()
        body.name = f"{name}_body"
        bpy.context.collection.objects.link(body)
        body.hide_render = False
        body.parent = arm
        body.location = (0, 0, 0)
        body.material_slots[0].link = 'OBJECT'
        body.material_slots[1].link = 'OBJECT'
        body.material_slots[0].material = skin_mat(tuple(skin), round(min(2.0, 0.04 * h), 1))
        body.material_slots[1].material = hair_mat()
        mod = body.modifiers.new("arm", 'ARMATURE')
        mod.object = arm
        hair = P["hair"].copy()
        hair.name = f"{name}_hair"
        bpy.context.collection.objects.link(hair)
        hair.hide_render = False
        hair.parent = arm
        hair.location = (0, 0, 0)
        hair.material_slots[0].link = 'OBJECT'
        hair.material_slots[0].material = hair_mat()
        hm = hair.modifiers.new("arm", 'ARMATURE')
        hm.object = arm
        if subsurf:
            sm = body.modifiers.new("sub", 'SUBSURF')
            sm.levels = 0
            sm.render_levels = subsurf
        self.root, self.body, self.h = arm, body, h
        self.pb = arm.pose.bones
        for b in self.pb:
            b.rotation_mode = 'QUATERNION'
        # 目（白目と黒目の玉）：頭の骨にくっつける
        B = base()
        white = _mat("mh_eyewhite", (0.78, 0.76, 0.72), 0.2)
        iris = _mat("mh_iris", (0.04, 0.03, 0.025), 0.15)
        hb = arm.data.bones["head"]
        for k, e in enumerate(B["eyes"]):
            for r, m, dy in ((0.0118, white, 0.0), (0.0062, iris, 0.0085)):
                me = _sphere(r)
                o = bpy.data.objects.new(f"{name}_eye{k}", me)
                bpy.context.collection.objects.link(o)
                o.data.materials.clear()
                o.data.materials.append(m)
                o.parent = arm
                o.parent_type = 'BONE'
                o.parent_bone = "head"
                tail = hb.matrix_local @ Vector((0, hb.length, 0))
                o.matrix_parent_inverse = Matrix.Identity(4)
                o.location = hb.matrix_local.to_3x3().inverted() @ (e + Vector((0, dy - 0.004, 0)) - tail)
        # 眉（うすい黒い板）
        brow = _mat("mh_brow", (0.025, 0.02, 0.016), 0.7)
        for k, e in enumerate(B["eyes"]):
            me = _sphere(0.0125)
            o = bpy.data.objects.new(f"{name}_brow{k}", me)
            bpy.context.collection.objects.link(o)
            o.data.materials.clear()
            o.data.materials.append(brow)
            o.parent = arm
            o.parent_type = 'BONE'
            o.parent_bone = "head"
            tail = hb.matrix_local @ Vector((0, hb.length, 0))
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.location = hb.matrix_local.to_3x3().inverted() @ (e + Vector((0, 0.0075, 0.0165)) - tail)
            o.scale = (1.25, 0.3, 0.28)
        for side in ("L", "R"):                    # 手を少し大きく（巨人らしく）
            if f"wrist.{side}" in self.pb:
                self.pb[f"wrist.{side}"].scale = (1.15, 1.15, 1.15)
        arm.location = loc
        arm.rotation_euler = (0, 0, face * D2R)
        arm.scale = (h, h, h)
        self.now = {}
        self.hip_rest = self.pb["root"].bone.head_local.copy() if "root" in self.pb else None

    def _rot(self, k, v):
        v = (v, 0, 0) if isinstance(v, (int, float)) else tuple(v) + (0,) * (3 - len(v))
        rx, ry, rz = v
        side = 1 if k.endswith("L") else -1 if k.endswith("R") else 0
        # 体の座標での回転：x＝前へ振る（下向きの手足は +、胴は − で前かがみ）、y＝外へ開く、z＝ねじる
        if side:
            e = Euler((rx * D2R, ry * D2R * side, rz * D2R * side), 'XYZ')
        else:
            e = Euler((rx * D2R, rz * D2R, ry * D2R), 'XYZ')
        return e.to_quaternion(), v

    def _apply(self, k, v):
        q, _ = self._rot(k, v)
        if k in ("shL", "shR"):                  # 素の体は腕を斜め下に開いている → まず下へたらしてから、指定の向きへ
            q = q @ self._rot(k, (0, ARM_DOWN, 0))[0]
        for bn, frac in MAP[k]:
            b = self.pb[bn]
            rest = b.bone.matrix_local.to_quaternion()
            qq = Vector((0, 0, 0)).to_track_quat('Y', 'Z') if False else None
            _ = qq
            qf = q.copy()
            ang = qf.angle * frac
            axis = qf.axis
            from mathutils import Quaternion
            part = Quaternion(axis, ang)
            b.rotation_quaternion = rest.inverted() @ part @ rest
        self.now[k] = v

    def pose(self, f, **kw):
        for k in self.JOINTS:
            self._apply(k, kw.get(k, self.now.get(k, 0)))
            for bn, _ in MAP[k]:
                self.pb[bn].keyframe_insert("rotation_quaternion", frame=f)
        if "hz" in kw:
            r = self.pb["root"]
            r.location = r.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, kw["hz"]))
            r.keyframe_insert("location", frame=f)

    def place(self, f, loc=None, face=None, tilt=None):
        if loc is not None:
            self.root.location = loc
            self.root.keyframe_insert("location", frame=f)
        if face is not None or tilt is not None:
            rx, ry, rz = self.root.rotation_euler
            if face is not None:
                rz = face * D2R
            if tilt is not None:
                rx, ry = tilt[0] * D2R, tilt[1] * D2R
            self.root.rotation_euler = (rx, ry, rz)
            self.root.keyframe_insert("rotation_euler", frame=f)


_SPH = {}


def _sphere(r):
    if r in _SPH:
        return _SPH[r]
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)
    me = bpy.data.meshes.new("eye")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    _SPH[r] = me
    return me


# ---------- Colab（Hunyuan3D-2）で画像から作った体を使う ----------
HY_GLB = os.path.join(HERE, "assets", "giant", "giant_shape.glb")
HY_ARM_DROP = 9.0          # Hunyuan の体は MakeHuman より腕が 9度 下がっている（測定値）
_HY = {}


def _rot_about(p, c, ang):
    """点 p を、点 c を通る y 軸のまわりに ang 度回す（+x 側では + で腕が下がる）。"""
    a = ang * D2R
    d = p - c
    return c + Vector((d.x * math.cos(a) + d.z * math.sin(a), d.y, -d.x * math.sin(a) + d.z * math.cos(a)))


def _ken_doll(me):
    """股間を人形のように平らにする：下腹（z=0.53）から股（z=0.43）まで、前へのふくらみを なだらかな面まで押しもどす。"""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    reg = []
    for v in bm.verts:
        x, y, z = v.co
        if 0.40 < z < 0.535 and abs(x) < 0.075 and y > 0:
            u = max(0.0, min(1.0, (z - 0.43) / 0.10))
            ymax = 0.026 + 0.037 * u ** 0.6                 # なだらかな曲面（股の点 → 下腹）
            w = max(0.0, min(1.0, (0.068 - abs(x)) / 0.02))  # 太ももの内側へは なめらかに つなぐ
            if y > ymax:
                v.co.y = y + (ymax - y) * w
            reg.append(v)
    for _ in range(12):
        bmesh.ops.smooth_vert(bm, verts=reg, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me)
    bm.free()


def hy_proto():
    """Hunyuan3D-2 で作った体（身長1・足もと z=0・正面 +y にそろえる）に、MakeHuman の骨と重みをうつす。"""
    if _HY:
        return _HY
    from mathutils import kdtree
    P = proto()
    B = base()
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=HY_GLB)
    imp = [o for o in bpy.data.objects if o not in before]
    src = [o for o in imp if o.type == 'MESH'][0]
    vs = [src.matrix_world @ v.co for v in src.data.vertices]
    z0 = min(v.z for v in vs)
    h = max(v.z for v in vs) - z0
    vs = [Vector((-v.x / h, -v.y / h, (v.z - z0) / h)) for v in vs]        # 180度回して正面を +y に
    me = bpy.data.meshes.new("hy_body")
    me.from_pydata(vs, [], [tuple(p.vertices) for p in src.data.polygons])
    for o in imp:
        bpy.data.objects.remove(o)
    _ken_doll(me)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(None)
    me.materials.append(None)
    for p in me.polygons:                                                   # 髪：頭のてっぺんと後ろ
        c = p.center
        if c.z > 0.952 or (c.z > 0.915 and c.y < -0.005):
            p.material_index = 1
    # 骨：MakeHuman の骨の腕だけ 9度 下げる
    arm = P["arm"].copy()
    arm.data = P["arm"].data.copy()
    arm.name = "hy_proto"
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.data.edit_bones
    sh = {s: eb[f"upperarm01.{s}"].head.copy() for s in "LR"}
    side_of = {}
    for b in eb:
        for s in "LR":
            n = b.name
            if n.endswith("." + s) and any(n.startswith(k) for k in ("upperarm", "lowerarm", "wrist", "finger", "metacarpal")):
                sgn = 1 if sh[s].x > 0 else -1
                b.head = _rot_about(b.head, sh[s], HY_ARM_DROP * sgn)
                b.tail = _rot_about(b.tail, sh[s], HY_ARM_DROP * sgn)
                side_of[n] = s
    bpy.ops.object.mode_set(mode='OBJECT')
    # 重み：Hunyuan の点を MakeHuman の姿勢へもどして（腕を 9度 上げて）、近い MakeHuman の点の重みをまぜる
    mv = P["body"].data.vertices
    used = sorted({i for f in B["faces"] for i in f})
    kd = kdtree.KDTree(len(used))
    for i in used:
        kd.insert(mv[i].co, i)
    kd.balance()
    wtab = {}
    for bn, lst in B["weights"].items():
        for i, wv in lst:
            wtab.setdefault(i, []).append((bn, wv))
    body = bpy.data.objects.new("hy_proto_body", me)
    bpy.context.collection.objects.link(body)
    groups = {bn: body.vertex_groups.new(name=bn) for bn in B["weights"]}
    acc = {}
    for vi, v in enumerate(me.vertices):
        p = v.co.copy()
        for s in "LR":
            c = sh[s]
            sgn = 1 if c.x > 0 else -1
            if p.x * sgn > abs(c.x) - 0.03 and p.z > 0.42:
                k = min(1.0, max(0.0, (p.x * sgn - (abs(c.x) - 0.03)) / 0.04))
                q = _rot_about(p, c, -HY_ARM_DROP * sgn)
                p = p.lerp(q, k)
        near = kd.find_n(p, 4)
        ws = {}
        tot = 0.0
        for co, idx, d in near:
            f = 1.0 / max(1e-4, d) ** 2
            tot += f
            for bn, wv in wtab.get(idx, []):
                ws[bn] = ws.get(bn, 0.0) + wv * f
        for bn, wv in ws.items():
            acc.setdefault((bn, round(wv / tot, 3)), []).append(vi)
    for (bn, wv), idx in acc.items():
        if wv > 0.002:
            groups[bn].add(idx, wv, 'REPLACE')
    arm.hide_render = body.hide_render = True
    arm.location = body.location = (0, 0, -1000)
    # 目の位置：顔の前から光線を当てて、顔の表面に置く
    eyes = []
    for e in B["eyes"]:
        hit, loc, nrm, fi = body.ray_cast(Vector((e.x, 1.0, e.z)) - body.location, Vector((0, -1, 0))) if False else (False, None, None, None)
        eyes.append(e)
    _HY.update(arm=arm, body=body, eyes=eyes)
    return _HY


class HYGiant(MHGiant):
    """Colab（Hunyuan3D-2）で作った体の巨人。骨と動かし方は MHGiant と同じ（腕のもとの角度だけちがう）。"""

    def __init__(self, h=15.0, loc=(0, 0, 0), face=0.0, skin=(0.55, 0.27, 0.17), name="g", seed=0, subsurf=0):
        H = hy_proto()
        arm = H["arm"].copy()
        arm.data = H["arm"].data
        arm.name = f"{name}_root"
        bpy.context.collection.objects.link(arm)
        arm.hide_render = False
        body = H["body"].copy()
        body.name = f"{name}_body"
        bpy.context.collection.objects.link(body)
        body.hide_render = False
        body.parent = arm
        body.location = (0, 0, 0)
        body.material_slots[0].link = 'OBJECT'
        body.material_slots[1].link = 'OBJECT'
        body.material_slots[0].material = skin_mat(tuple(skin), round(min(2.0, 0.04 * h), 1))
        body.material_slots[1].material = hair_mat()
        mod = body.modifiers.new("arm", 'ARMATURE')
        mod.object = arm
        if subsurf:
            sm = body.modifiers.new("sub", 'SUBSURF')
            sm.levels = 0
            sm.render_levels = subsurf
        self.root, self.body, self.h = arm, body, h
        self.pb = arm.pose.bones
        for b in self.pb:
            b.rotation_mode = 'QUATERNION'
        arm.location = loc
        arm.rotation_euler = (0, 0, face * D2R)
        arm.scale = (h, h, h)
        self.now = {}
        self.arm_down = ARM_DOWN + HY_ARM_DROP

    def _apply(self, k, v):
        global ARM_DOWN
        keep = ARM_DOWN
        ARM_DOWN = self.arm_down
        try:
            MHGiant._apply(self, k, v)
        finally:
            ARM_DOWN = keep


def _long_hair_mesh(seed=0, n=150):
    """肩までの長い髪（身長1の体の頭に合わせた、細い房の束）。頭のてっぺんから頭の丸みにそって下り、耳の高さから肩へたれる。顔の前はあける。"""
    import random as _r
    rr = _r.Random(seed)
    c = Vector((0.0, 0.004, 0.935))
    rad = Vector((0.060, 0.066, 0.068))
    bm = bmesh.new()
    for k in range(n):
        phi = math.radians(rr.uniform(38, 322))           # 0＝顔の正面（+y）。顔の前（±38度）はあける
        el0 = math.radians(rr.uniform(55, 85))
        el1 = math.radians(rr.uniform(-25, -5))
        z_end = rr.uniform(0.80, 0.85) if abs(math.degrees(phi) - 180) > 70 else rr.uniform(0.79, 0.83)
        pts = []
        for i in range(8):                                 # 頭の丸みにそって
            el = el0 + (el1 - el0) * i / 7
            d = Vector((math.sin(phi) * math.cos(el), math.cos(phi) * math.cos(el), math.sin(el)))
            pts.append(c + Vector((d.x * rad.x, d.y * rad.y, d.z * rad.z)) * 1.07)
        last = pts[-1]
        out = Vector((last.x - c.x, last.y - c.y, 0)).normalized()
        steps = 8
        for i in range(1, steps + 1):                      # 肩へたれる（少し外へふくらみ、ゆるくうねる）
            u = i / steps
            z = last.z + (z_end - last.z) * u
            w = 0.006 * math.sin(u * 5 + k)
            pts.append(Vector((last.x, last.y, z)) + out * (0.012 * math.sin(u * math.pi * 0.8) + 0.004 * u) +
                       Vector((w, 0, 0)))
        rings = []
        for i, p in enumerate(pts):
            t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            t.normalize()
            a = t.orthogonal().normalized()
            b = t.cross(a).normalized()
            r = 0.0075 * (1 - 0.8 * i / (len(pts) - 1)) + 0.0012
            rings.append([bm.verts.new(p + (a * math.cos(j * 2 * math.pi / 5) + b * math.sin(j * 2 * math.pi / 5)) * r) for j in range(5)])
        for i in range(len(rings) - 1):
            for j in range(5):
                bm.faces.new((rings[i][j], rings[i][(j + 1) % 5], rings[i + 1][(j + 1) % 5], rings[i + 1][j]))
    me = bpy.data.meshes.new("long_hair")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def add_long_hair(g, seed=0):
    """巨人 g（HYGiant）に長い髪をつける（頭の骨にくっつける）。"""
    arm = g.root
    hb = arm.data.bones["head"]
    R = hb.matrix_local.to_3x3().inverted()
    tail = hb.matrix_local @ Vector((0, hb.length, 0))
    me = _long_hair_mesh(seed)
    for v in me.vertices:
        v.co = R @ (v.co - tail)
    me.materials.append(hair_mat())
    o = bpy.data.objects.new(f"{arm.name}_hair", me)
    bpy.context.collection.objects.link(o)
    o.parent = arm
    o.parent_type = 'BONE'
    o.parent_bone = "head"
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.location = (0, 0, 0)
    return o
