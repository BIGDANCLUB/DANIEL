"""本物に近い体つきの人（MakeHuman の CC0 の人体データから作る）。
参考元の絵柄：大人の体つき（約7.5頭身）、体にそった服（ニット・ジーンズ・ブーツ）、長い髪、細い黒い線。
データ：tools/mh_fetch.sh で /home/user/mh/mh/makehuman/data に取ってくる（CC0）。

kit.Person と同じ使い方（pose / stand / walk / fall / hold、j["neck"] などの関節）で動く。
関節の空オブジェクト（j）を動かすと、骨（Child Of）がついていき、体がなめらかに曲がる。"""
import json
import math
import os
import sys

import numpy as np

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "howto"))
import kit as K  # noqa: E402

MH = os.environ.get("MH_DATA", "/home/user/mh/mh/makehuman/data")
CACHE = os.environ.get("MH_CACHE", "/home/user/mh/cache")
D2R = math.pi / 180

# 体つき（MakeHuman の target とその重み）
RECIPES = {
    "woman": [("macrodetails/universal-female-young-averagemuscle-averageweight", 0.55),
              ("macrodetails/universal-female-young-averagemuscle-minweight", 0.45),
              ("macrodetails/asian-female-young", 0.6), ("macrodetails/caucasian-female-young", 0.4),
              ("macrodetails/height/female-young-averagemuscle-averageweight-maxheight", 0.25),
              ("macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions", 1.0)],
    "man": [("macrodetails/universal-male-young-averagemuscle-averageweight", 1.0),
            ("macrodetails/asian-male-young", 0.5), ("macrodetails/caucasian-male-young", 0.5),
            ("macrodetails/height/male-young-averagemuscle-averageweight-maxheight", 0.45),
            ("macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions", 1.0)],
    "oldman": [("macrodetails/universal-male-old-averagemuscle-averageweight", 1.0),
               ("macrodetails/asian-male-old", 1.0),
               ("macrodetails/proportions/male-old-averagemuscle-averageweight-idealproportions", 1.0)],
    "lady": [("macrodetails/universal-female-old-averagemuscle-averageweight", 0.6),
             ("macrodetails/universal-female-young-averagemuscle-averageweight", 0.4),
             ("macrodetails/asian-female-old", 1.0)],
}


# ---------- データの読み込み（numpy だけ） ----------
def _base():
    os.makedirs(CACHE, exist_ok=True)
    cp = os.path.join(CACHE, "base.npz")
    if os.path.exists(cp):
        z = np.load(cp, allow_pickle=True)
        return {k: z[k] for k in z.files}
    vs, faces, groups = [], [], []
    g = ""
    for ln in open(os.path.join(MH, "3dobjs/base.obj")):
        if ln.startswith("v "):
            vs.append([float(a) for a in ln.split()[1:4]])
        elif ln.startswith("g "):
            g = ln.split()[1]
        elif ln.startswith("f "):
            idx = [int(a.split("/")[0]) - 1 for a in ln.split()[1:]]
            if len(idx) == 3:
                idx.append(idx[2])
            faces.append(idx[:4])
            groups.append(g)
    d = dict(v=np.array(vs), f=np.array(faces), g=np.array(groups))
    np.savez(cp, **d)
    return d


def _target(name):
    cp = os.path.join(CACHE, name.replace("/", "__") + ".npy")
    if os.path.exists(cp):
        return np.load(cp)
    rows = []
    for ln in open(os.path.join(MH, "targets", name + ".target")):
        if ln[:1].isdigit():
            a = ln.split()
            rows.append((int(a[0]), float(a[1]), float(a[2]), float(a[3])))
    arr = np.array(rows).reshape(-1, 4)
    np.save(cp, arr)
    return arr


def _to_blender(v):
    """MakeHuman（Y が上、+Z が前、デシメートル）→ Blender（Z が上、+Y が前、メートル）。人の左が -x。"""
    return np.stack([-v[:, 0], v[:, 2], v[:, 1]], 1) * 0.1


_SKEL = None
_W = None


def _skel():
    global _SKEL, _W
    if _SKEL is None:
        _SKEL = json.load(open(os.path.join(MH, "rigs/default.mhskel")))
        _W = json.load(open(os.path.join(MH, "rigs/default_weights.mhw")))["weights"]
    return _SKEL, _W


def shape(kind):
    """体の形（全頂点、Blender 座標、足のうらが z=0）と、骨の頭・しっぽの位置。"""
    B = _base()
    v = B["v"].copy()
    for name, w in RECIPES[kind]:
        t = _target(name)
        v[t[:, 0].astype(int)] += w * t[:, 1:]
    v = _to_blender(v)
    body = B["f"][B["g"] == "body"]
    v[:, 2] -= v[np.unique(body)][:, 2].min()
    S, _ = _skel()
    J = {k: v[np.array(ix)].mean(0) for k, ix in S["joints"].items()}
    bones = {k: (J[b["head"]], J[b["tail"]], b.get("parent")) for k, b in S["bones"].items()}
    return v, B, bones


# ---------- 見た目 ----------
WOMAN = dict(kind="woman", top=(0.86, 0.40, 0.30), bottom=(0.20, 0.29, 0.50), shoes=(0.33, 0.18, 0.10), hair=(0.07, 0.05, 0.045),
             skin=(0.96, 0.80, 0.70), long_hair=True, sleeves="long", boots=True, bracelet=(0.85, 0.15, 0.12), lips=(0.86, 0.55, 0.52))
# アニメ風の女の子（ref/anime の三面図・表情の絵から。顔は絵をそのまま貼る）
ANIME = dict(kind="woman", anime=True, top=(0.70, 0.16, 0.19), bottom=(0.17, 0.19, 0.30), shoes=(0.36, 0.24, 0.20),
             hair=(0.085, 0.085, 0.10), skin=(0.984, 0.835, 0.769), trim=(0.16, 0.18, 0.32), long_hair=True,
             sleeves="none", boots=True, boot_h=0.11, earrings=(0.15, 0.45, 0.92))
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "anime")
FACE_EYE = (322, 240)       # 表情の絵（1こま 627px）の中の、両目のまん中
FACE_CROP = (162, 110, 482, 430)
FACE_CHEEK = 200            # 頬のはば（px）


HEAD_BONES = ("head", "jaw", "special", "oris", "risorius", "levator", "oculi", "orbicularis", "temporalis", "eye",
              "tongue", "neck")
# 頭の形（表情の絵の px 単位。たて＝絵の py、0 が首の付け根で 430）
HEAD_W = [(14, 3), (30, 45), (60, 75), (100, 95), (150, 103), (200, 102), (240, 100), (275, 97), (300, 90), (325, 76),
          (350, 54), (362, 35), (372, 4)]                       # 正面から見た半分のはば（顔の輪郭は絵のとおり）
HEAD_F = [(14, 21), (25, 74), (50, 122), (74, 147), (123, 168), (172, 172), (220, 164), (245, 155), (281, 153), (306, 143),
          (323, 137), (342, 130), (362, 122), (372, 105)]       # 横から見た顔の前（三面図の横顔から）
HEAD_B = [(14, 21), (25, -42), (50, -80), (74, -105), (123, -126), (172, -130), (220, -122), (245, -113), (281, -88),
          (306, -63), (323, -42), (342, -17), (362, 4), (372, 21)]  # 頭のうしろ


def _interp(tab, x):
    xs, ys = zip(*tab)
    return float(np.interp(x, xs, ys))


def _anime_faces():
    """表情の絵（2×2）から、顔のパーツだけを切り出した透明PNGを4枚作る。"""
    from PIL import Image, ImageDraw, ImageFilter
    out = []
    src = None
    for i, (ox, oy) in enumerate(((0, 0), (627, 0), (0, 627), (627, 627))):
        p = os.path.join(CACHE, f"anime_face{i}.png")
        out.append(p)
        if os.path.exists(p):
            continue
        if src is None:
            src = Image.open(os.path.join(REF, "faces.webp")).convert("RGB")
        x0, y0, x1, y1 = FACE_CROP
        im = src.crop((ox + x0, oy + y0, ox + x1, oy + y1)).convert("RGBA")
        mk = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(mk)
        cx = FACE_EYE[0] - x0
        d.ellipse((cx - 104, 232 - 50 - y0, cx + 104, 232 + 46 - y0), fill=255)      # 目とまゆ
        d.ellipse((cx - 58, 300 - 52 - y0, cx + 58, 300 + 44 - y0), fill=255)        # 鼻と口
        mk = mk.filter(ImageFilter.GaussianBlur(9))
        im.putalpha(mk)
        im.save(p)
    return out


def _face_mat(name, skin, paths):
    """顔：絵（表情4つ）を肌の上に重ね、体と同じ2〜3段の影をかける。表情は 'expr' の数字で切りかえ。"""
    m = bpy.data.materials.new(name)
    col = tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in skin)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (*col, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "LINEAR"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.50, 0.50, 0.50, 1)
    cr.elements[1].position = 0.30
    cr.elements[1].color = (1, 1, 1, 1)
    cr.elements.new(0.12).color = (0.62, 0.62, 0.62, 1)
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    L(dif.outputs[0], s2r.inputs[0])
    L(s2r.outputs["Color"], bw.inputs[0])
    L(bw.outputs[0], ramp.inputs[0])
    ex = nt.nodes.new("ShaderNodeValue")
    ex.name = ex.label = "expr"
    ex.outputs[0].default_value = 0
    uv = nt.nodes.new("ShaderNodeUVMap")
    cur_c, cur_a = None, None
    for i, p in enumerate(paths):
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(p, check_existing=True)
        tx.extension = "CLIP"
        L(uv.outputs[0], tx.inputs[0])
        if cur_c is None:
            cur_c, cur_a = tx.outputs["Color"], tx.outputs["Alpha"]
            continue
        cmp = nt.nodes.new("ShaderNodeMath")
        cmp.operation = "COMPARE"
        cmp.inputs[1].default_value = i
        cmp.inputs[2].default_value = 0.5
        L(ex.outputs[0], cmp.inputs[0])
        mc = nt.nodes.new("ShaderNodeMix")
        mc.data_type = "RGBA"
        L(cmp.outputs[0], mc.inputs["Factor"])
        L(cur_c, mc.inputs[6])
        L(tx.outputs["Color"], mc.inputs[7])
        ma = nt.nodes.new("ShaderNodeMix")
        ma.data_type = "FLOAT"
        L(cmp.outputs[0], ma.inputs["Factor"])
        L(cur_a, ma.inputs[2])
        L(tx.outputs["Alpha"], ma.inputs[3])
        cur_c, cur_a = mc.outputs[2], ma.outputs[0]
    over = nt.nodes.new("ShaderNodeMix")
    over.data_type = "RGBA"
    over.inputs[6].default_value = (*col, 1)
    L(cur_a, over.inputs["Factor"])
    L(cur_c, over.inputs[7])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    L(over.outputs[2], mul.inputs[6])
    L(ramp.outputs["Color"], mul.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission")
    L(mul.outputs[2], em.inputs[0])
    L(em.outputs[0], out.inputs[0])
    return m


SHADOW = dict(kind="man", top=(0.035, 0.035, 0.04), bottom=(0.03, 0.03, 0.035), shoes=(0.025, 0.025, 0.03), hair=(0.02, 0.02, 0.02),
              skin=(0.035, 0.035, 0.04), cap=True, silhouette=True, hood=True, sleeves="long")
EXTRAS = [dict(kind="man", top=(0.30, 0.45, 0.33), bottom=(0.45, 0.40, 0.30), shoes=(0.12, 0.08, 0.06), hair=(0.06, 0.05, 0.05),
               skin=(0.93, 0.78, 0.66), sleeves="long"),
          dict(kind="lady", top=(0.20, 0.20, 0.30), bottom=(0.16, 0.16, 0.22), shoes=(0.08, 0.06, 0.05), hair=(0.12, 0.08, 0.06),
               skin=(0.95, 0.80, 0.70), sleeves="long", long_hair=True),
          dict(kind="man", top=(0.85, 0.85, 0.82), bottom=(0.18, 0.18, 0.22), shoes=(0.06, 0.05, 0.05), hair=(0.05, 0.04, 0.04),
               skin=(0.93, 0.78, 0.66), sleeves="long", jacket=(0.15, 0.17, 0.25)),
          dict(kind="woman", top=(0.30, 0.45, 0.65), bottom=(0.12, 0.12, 0.15), shoes=(0.06, 0.05, 0.05), hair=(0.20, 0.12, 0.07),
               skin=(0.96, 0.80, 0.70), sleeves="long", long_hair=True),
          dict(kind="oldman", top=(0.45, 0.45, 0.42), bottom=(0.25, 0.25, 0.28), shoes=(0.08, 0.06, 0.05), hair=(0.55, 0.55, 0.55),
               skin=(0.92, 0.76, 0.64), sleeves="long"),
          dict(kind="man", top=(0.75, 0.55, 0.20), bottom=(0.20, 0.25, 0.42), shoes=(0.85, 0.85, 0.85), hair=(0.04, 0.03, 0.03),
               skin=(0.93, 0.78, 0.66), sleeves="long")]

SKIN_BONES = ("head", "neck", "jaw", "eye", "levator", "oculi", "orbicularis", "oris", "special", "temporalis", "risorius",
              "tongue", "platysma", "wrist", "finger", "metacarpal")
LEG_BONES = ("upperleg", "lowerleg", "pelvis.", "root")
FOOT_BONES = ("foot", "toe")


def _normals(v, f):
    n = np.zeros_like(v)
    a, b, c, d = (v[f[:, i]] for i in range(4))
    fn = np.cross(c - a, d - b)
    for i in range(4):
        np.add.at(n, f[:, i], fn)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


def _mat(name, col, ink=None):
    """やわらかい影のイラスト調（明るい面と影の面を2〜3段で、境目は少しぼかす）。"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    col = tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in col)   # 画面の色（sRGB）→ Blender の色
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (*col, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "LINEAR"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.50, 0.50, 0.50, 1)
    cr.elements[1].position = 0.30
    cr.elements[1].color = (1, 1, 1, 1)
    e = cr.elements.new(0.12)
    e.color = (0.62, 0.62, 0.62, 1)
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = (*col, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    nt.links.new(s2r.outputs["Color"], bw.inputs[0])
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _region(kind_bone, z, look, waist, ankle):
    if kind_bone.startswith(FOOT_BONES):
        return "shoes"
    if look.get("boots") and z < ankle + look.get("boot_h", 0.07):
        return "shoes"
    if z < ankle - 0.005:
        return "shoes"
    if kind_bone.startswith(("wrist", "finger", "metacarpal")):
        return "skin"
    if kind_bone.startswith(SKIN_BONES):
        return "skin"
    if kind_bone.startswith(("lowerarm",)):
        return "top" if look.get("sleeves") == "long" else "skin"
    if kind_bone.startswith(LEG_BONES) or z < waist:
        return "bottom"
    return "top"


class MHPerson(K.Person):
    """kit.Person と同じ関節名・同じ動かし方。体は MakeHuman の人体。"""

    def __init__(self, loc=(0, 0, 0), face=0.0, look=None, scale=1.0, name="p", seed=0):
        look = dict(look or EXTRAS[0])
        self.look = look
        self.name = name
        v, B, bones = shape(look.get("kind", "man"))
        self._bones = bones
        _, W = _skel()
        H = lambda b: Vector(bones[b][0])  # noqa: E731
        T = lambda b: Vector(bones[b][1])  # noqa: E731

        # ---- 関節（空オブジェクト）：ぶら下がった腕・脚を基準に、kit.Person と同じ向き ----
        self.root = K.empty(loc, name=f"{name}_root")
        self.root.rotation_euler = (0, 0, face * D2R)
        self.root.scale = (scale, scale, scale)
        J = self.j = {}
        pel = H("root")
        self.hip0 = pel.z
        J["pelvis"] = K.empty((0, 0, pel.z), self.root, f"{name}_pelvis")
        spn = H("spine04")
        J["spine"] = K.empty(tuple(spn - pel), J["pelvis"], f"{name}_spine")
        nk = H("neck01")
        J["neck"] = K.empty(tuple(nk - spn), J["spine"], f"{name}_neck")
        setup = {}      # 関節ごとの「基準の形のときの」ワールド行列（骨の Child Of の逆行列に使う）
        down = Vector((0, 0, -1))
        setup["pelvis"] = Matrix.Translation(pel)
        setup["spine"] = Matrix.Translation(spn)
        setup["neck"] = Matrix.Translation(nk)
        for side in ("L", "R"):
            sh, el, wr = H(f"upperarm01.{side}"), H(f"lowerarm01.{side}"), H(f"wrist.{side}")
            J[f"sh{side}"] = K.empty(tuple(sh - spn), J["spine"], f"{name}_sh{side}")
            J[f"el{side}"] = K.empty((0, 0, -(el - sh).length), J[f"sh{side}"], f"{name}_el{side}")
            J[f"hand{side}"] = K.empty((0, 0.0, -(wr - el).length - 0.06), J[f"el{side}"], f"{name}_hand{side}")
            setup[f"sh{side}"] = Matrix.Translation(sh) @ down.rotation_difference((el - sh).normalized()).to_matrix().to_4x4()
            setup[f"el{side}"] = Matrix.Translation(el) @ down.rotation_difference((wr - el).normalized()).to_matrix().to_4x4()
            hp, kn, an = H(f"upperleg01.{side}"), H(f"lowerleg01.{side}"), H(f"foot.{side}")
            J[f"hip{side}"] = K.empty(tuple(hp - pel), J["pelvis"], f"{name}_hip{side}")
            J[f"knee{side}"] = K.empty((0, 0, -(kn - hp).length), J[f"hip{side}"], f"{name}_knee{side}")
            setup[f"hip{side}"] = Matrix.Translation(hp) @ down.rotation_difference((kn - hp).normalized()).to_matrix().to_4x4()
            setup[f"knee{side}"] = Matrix.Translation(kn) @ down.rotation_difference((an - kn).normalized()).to_matrix().to_4x4()
        self.head_c = (H("head") + T("head")) * 0.5 - nk          # 頭の中心（neck 関節から見た位置）

        # ---- 骨 ----
        arm = bpy.data.armatures.new(f"{name}_arm")
        ao = bpy.data.objects.new(f"{name}_rig", arm)
        bpy.context.scene.collection.objects.link(ao)
        bpy.context.view_layer.objects.active = ao
        bpy.ops.object.mode_set(mode="EDIT")
        MAP = {"root": "pelvis", "spine04": "spine", "neck01": "neck"}
        for side in ("L", "R"):
            MAP.update({f"upperarm01.{side}": f"sh{side}", f"lowerarm01.{side}": f"el{side}",
                        f"upperleg01.{side}": f"hip{side}", f"lowerleg01.{side}": f"knee{side}"})
        eb = {}
        for bn, (h, t, _) in bones.items():
            b = arm.edit_bones.new(bn)
            b.head, b.tail = Vector(h), Vector(t)
            if (b.tail - b.head).length < 1e-4:
                b.tail = b.head + Vector((0, 0, 0.01))
            eb[bn] = b
        for bn, (_, _, par) in bones.items():
            if par and bn not in MAP:
                eb[bn].parent = eb[par]
        bpy.ops.object.mode_set(mode="OBJECT")
        for bn, jn in MAP.items():
            c = ao.pose.bones[bn].constraints.new("CHILD_OF")
            c.target = J[jn]
            c.inverse_matrix = setup[jn].inverted()
            c.set_inverse_pending = False
        ao.hide_render = True
        ao.hide_viewport = True
        self.rig = ao

        # ---- 体のメッシュ（服は色分け、髪・まゆ・目は別に） ----
        body = B["f"][B["g"] == "body"]
        used = np.unique(body)
        remap = -np.ones(len(v), int)
        remap[used] = np.arange(len(used))
        bv = v[used].copy()
        bf = remap[body]
        dom = np.array([""] * len(v), dtype=object)
        domw = np.zeros(len(v))
        for bn, lst in W.items():
            for vi, w in lst:
                if w > domw[vi]:
                    domw[vi], dom[vi] = w, bn
        bdom = dom[used]
        if look.get("long_hair"):         # 耳を頭にそわせる（髪から耳がつき出ないように）
            e0 = (H("eye.L") + H("eye.R")) * 0.5
            hx = H("head").x
            for i in range(len(bv)):
                if str(bdom[i]).startswith(("head", "special", "temporalis")) and e0.z - 0.07 < bv[i, 2] < e0.z + 0.02 \
                        and bv[i, 1] < e0.y - 0.045 and abs(bv[i, 0] - hx) > 0.064:
                    bv[i, 0] = hx + math.copysign(0.064, bv[i, 0] - hx)
            v = v.copy()
            v[used] = bv
        waist = pel.z + 0.10 * (1 if look.get("kind") != "lady" else 0.8)
        ankle = H("foot.L").z
        anime = bool(look.get("anime"))
        nb = [[] for _ in range(len(bv))]
        for f in bf:
            for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)):
                if f[a_] != f[b_]:
                    nb[f[a_]].append(f[b_])
                    nb[f[b_]].append(f[a_])
        ey = (H("eye.L") + H("eye.R")) * 0.5
        if anime:
            zarm = H("upperarm01.L").z - 0.07
            zc = nk.z - 0.004
            spy = H("spine04").y

            def halter(c, bs):      # ホルターネック：首から脇へななめの切りこみ、肩・背中の上は肌
                if bs.startswith(("upperarm", "lowerarm")):
                    return "skin"
                if c[2] < zarm - 0.02:
                    return "top"
                if c[2] > zc or c[1] < spy:
                    return "skin"
                hw = hwz(c[2])
                dx = abs(c[0] - nk.x)
                return "skin" if dx > hw else "top"

            def hwz(z):
                t = min(1.0, max(0.0, (zc - z) / (zc - zarm + 0.02)))
                return 0.045 + 0.09 * t ** 0.75
            self._halter = (zc, zarm, spy, hwz)
        reg = np.array([_region(str(bdom[i]), bv[i, 2], look, waist, ankle) for i in range(len(bv))])
        # 服の下の体の細かい形（胸・へそ・ひざ）をならして、服らしい面にする
        clothed = np.isin(reg, ("top", "bottom"))
        if anime:
            clothed = np.array([reg[i] == "top" and halter(bv[i], str(bdom[i])) != "skin" for i in range(len(bv))])
        ci = np.where(clothed)[0]
        nbi = [np.array(nb[i]) for i in ci]
        for _ in range(12):
            avg = np.array([bv[n].mean(0) for n in nbi])
            bv[ci] += 0.5 * (avg - bv[ci])
        nrm = _normals(bv, bf)
        bv += nrm * np.where(clothed, 0.006, 0.0)[:, None]
        if look.get("hood"):           # パーカーとズボンの厚み（体の線をそのまま見せない）
            thick = np.where(reg == "top", 0.012, np.where(reg == "bottom", 0.012, np.where(reg == "shoes", 0.012, 0.0)))
            bv += nrm * thick[:, None]
        elif look.get("jacket"):
            bv += nrm * np.where(reg == "top", 0.012, 0.0)[:, None]
        if anime:     # ホルターの切りこみの線にそって点をそろえる（ぎざぎざにしない）
            for i in range(len(bv)):
                c = bv[i]
                if c[1] > spy and zarm - 0.02 < c[2] < zc and not str(bdom[i]).startswith(("upperarm", "lowerarm")):
                    hw = hwz(c[2])
                    d = abs(c[0] - nk.x) - hw
                    if abs(d) < 0.014:
                        bv[i, 0] = nk.x + math.copysign(hw, c[0] - nk.x)
        mats = {"skin": _mat(f"mh_skin_{look['skin']}", look["skin"]),
                "top": _mat(f"mh_top_{look.get('jacket', look['top'])}", look.get("jacket", look["top"])),
                "bottom": _mat(f"mh_bot_{look['bottom']}", look["bottom"]),
                "shoes": _mat(f"mh_shoe_{look['shoes']}", look["shoes"]),
                "lips": _mat(f"mh_lips_{look.get('lips', look['skin'])}", look.get("lips", look["skin"])),
                "brow": _mat(f"mh_brow_{look['hair']}", tuple(min(1, c * 1.6 + 0.12) for c in look["hair"]))}
        order = ["skin", "top", "bottom", "shoes", "lips", "brow"]
        if anime:
            mats["face"] = _face_mat(f"{name}_face", look["skin"], _anime_faces())
            mats["trim"] = _mat(f"mh_trim_{look['trim']}", look["trim"])
            order += ["face", "trim"]
        if anime:     # MakeHuman の頭と首は使わない（絵に合わせて作った頭と首に入れかえる）
            fc0 = bv[bf].mean(1)
            hd = np.array([str(b).startswith(HEAD_BONES) for b in bdom])
            cut = np.array([hd[f].all() for f in bf])
            bf = bf[~cut]
        fr_ = []
        fcz = bv[bf].mean(1)[:, 2]
        for k, f in enumerate(bf):        # 面ごと：いちばん多い骨＋面のまん中の高さで決める（すそ・ウエストがまっすぐになる）
            bs = [str(bdom[i]) for i in f]
            fr_.append(_region(max(set(bs), key=bs.count), fcz[k], look, waist, ankle))
        fr_ = np.array(fr_, dtype="<U8")
        fcc = bv[bf].mean(1)
        if anime:
            for k, f in enumerate(bf):
                if fr_[k] == "bottom":
                    fr_[k] = "skin"          # 脚は素足（スカートは別の形）
                elif fr_[k] == "top":
                    bs = [str(bdom[i]) for i in f]
                    fr_[k] = halter(fcc[k], max(set(bs), key=bs.count))
        for k, f in enumerate(bf):        # えり（クルーネック）：首のまわりは高さで切る（ぎざぎざにならない）
            if anime or fr_[k] not in ("skin", "top"):
                continue
            bs = str(bdom[f[0]])
            if not bs.startswith(("neck", "spine01", "spine02", "clavicle", "shoulder", "breast")):
                continue
            th_ = math.atan2(fcc[k, 0] - nk.x, fcc[k, 1] - nk.y)
            zc = nk.z - 0.012 - 0.032 * max(0.0, math.cos(th_)) ** 1.5
            rr = math.hypot(fcc[k, 0] - nk.x, (fcc[k, 1] - nk.y) * 0.9)
            fr_[k] = "skin" if (fcc[k, 2] > zc and rr < 0.072) or bs.startswith("neck") and fcc[k, 2] > zc + 0.01 else "top"
        if not look.get("silhouette") and not anime:
            # 口びる・まゆげ（顔の前の小さな範囲）
            eyeL, eyeR = H("eye.L"), H("eye.R")
            fc = bv[bf].mean(1)
            ey = (eyeL + eyeR) * 0.5
            fmark = []
            for k, c in enumerate(fc):
                dz = c[2] - ey.z
                dx = c[0] - ey.x
                if c[1] > ey.y - 0.03 and -0.12 < dz < 0.07 and abs(dx) < 0.075:
                    fmark.append(k)       # 顔：しわの線は描かない（Freestyle の面マーク）
                if fr_[k] != "skin" or c[1] < ey.y - 0.01:
                    continue
                dxm = min(abs(c[0] - eyeL.x), abs(c[0] - eyeR.x))
                arch = 0.004 * max(0.0, 1 - (dxm / 0.02) ** 2)          # まゆげ：細い弓なり
                if 0.019 < dz - arch < 0.0225 and dxm < 0.02 and abs(dx) > 0.012:
                    fr_[k] = "brow"
                q = (dz + 0.063) / 0.0095                                 # 口びる：口の角まで、うすいピンク
                if abs(q) < 1 and abs(dx) < 0.016 * math.sqrt(1 - q * q) and c[1] > ey.y + 0.018:
                    fr_[k] = "lips" if look.get("lips") else "skin"
            self._fmark = fmark
        self._bf = bf
        self.body = self._mesh(f"{name}_body", bv, bf, [order.index(r) for r in fr_], [mats[k] for k in order],
                               W, used, ao)
        if not look.get("silhouette") and look.get("sleeves") == "long":
            self._collar(bv, nk, ao, mats["top"])
        self.face_node = None
        if anime:
            self._anime_head(nk, mats, float(bv[:, 2].max()))
            self._anime_wear(bv, bdom, nk, pel, ao, H, mats)
        if getattr(self, "_fmark", None):
            me = self.body.data
            at = me.attributes.get("freestyle_face") or me.attributes.new("freestyle_face", "BOOLEAN", "FACE")
            vals = [False] * len(me.polygons)
            for k in self._fmark:
                vals[k] = True
            at.data.foreach_set("value", vals)
        # 目（MakeHuman の目の形）
        if not look.get("silhouette") and not anime:
            for side in ("l", "r"):
                ef = B["f"][B["g"] == f"helper-{side}-eye"]
                ev = np.unique(ef)
                rm = -np.ones(len(v), int)
                rm[ev] = np.arange(len(ev))
                cen = v[ev].mean(0)
                vv = cen + (v[ev] - cen) * 0.92
                o = self._mesh(f"{name}_eye{side}", vv, rm[ef], [0] * len(ef), [_mat("mh_eye", (0.06, 0.045, 0.04))],
                               {f"eye.{side.upper()}": [[int(i), 1.0] for i in ev]}, ev, ao, smooth=True)
                _ = o
        # 髪
        if look.get("silhouette"):
            pass
        else:
            self._hair(v, B, getattr(self, "_hbones", bones), look, ao, dom, getattr(self, "_headPN", None))
        # 小物（関節にくっつける）
        self._props(look, H, T, nk)
        self.rest = {"shL": (0, 6, 0), "shR": (0, -6, 0), "elL": (10, 0, 0), "elR": (10, 0, 0)}
        self.pose_now = {}
        for k_ in self.JOINTS:
            self._apply(k_, (0, 0, 0))

    # ---- メッシュを作り、骨の重みをつける ----
    def _mesh(self, nm, vv, ff, mi, mats, W, used, ao, smooth=True):
        me = bpy.data.meshes.new(nm)
        faces = []
        for f in ff:
            f = list(f)
            if f[3] == f[2]:
                f = f[:3]
            faces.append(f)
        me.from_pydata([tuple(p) for p in vv], [], faces)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", mi)
        me.polygons.foreach_set("use_smooth", [smooth] * len(faces))
        me.update()
        o = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(o)
        idx = {int(g): i for i, g in enumerate(used)}
        for bn, lst in W.items():
            vg = None
            for vi, w in lst:
                j = idx.get(int(vi))
                if j is None:
                    continue
                if vg is None:
                    vg = o.vertex_groups.new(name=bn)
                vg.add([j], float(w), "REPLACE")
        md = o.modifiers.new("arm", "ARMATURE")
        md.object = ao
        return o

    # ---- 絵に合わせて作った頭と首（顔の輪郭＝表情の絵、横顔＝三面図） ----
    def _anime_head(self, nk, mats, height):
        sp = 0.1477 * height / 359.0           # 絵の1px が何メートルか（頭の高さ＝身長の 0.148）
        J = self.j
        NV, NU = 46, 56
        pys = 14 + (372 - 14) * (np.linspace(0, 1, NV) ** 1.0)
        pts, info = [], []
        for py in pys:
            w, yf, yb = _interp(HEAD_W, py), _interp(HEAD_F, py), _interp(HEAD_B, py)
            ym = min(max(-10.0, yb + 2), yf - 2)
            for j in range(NU):
                ph = 2 * math.pi * j / NU
                s_, c_ = math.sin(ph), math.cos(ph)
                n = 2.5 if c_ >= 0 else 2.0
                x = w * math.copysign(abs(s_) ** (2 / n), s_)
                if c_ >= 0:
                    y = ym + (yf - ym) * abs(c_) ** (2 / n)
                    if 266 < py < 294 and abs(x) < 12:        # 小さな鼻
                        y += 6 * math.sin((py - 266) / 28 * math.pi) * (1 - abs(x) / 12)
                else:
                    y = ym - (ym - yb) * abs(c_)
                pts.append((x, y, py))
        top = (0.0, 21.0, 10.0)
        bot = (0.0, (_interp(HEAD_F, 372) + _interp(HEAD_B, 372)) / 2, 374.0)
        pts += [top, bot]
        it, ib = len(pts) - 2, len(pts) - 1
        faces = []
        for i in range(NV - 1):
            for j in range(NU):
                faces.append([i * NU + j, i * NU + (j + 1) % NU, (i + 1) * NU + (j + 1) % NU, (i + 1) * NU + j])
        for j in range(NU):
            faces.append([it, (j + 1) % NU, j])
            faces.append([ib, (NV - 1) * NU + j, (NV - 1) * NU + (j + 1) % NU])
        P = np.array(pts)
        co = np.stack([nk.x + P[:, 0] * sp, nk.y + P[:, 1] * sp, nk.z + (430 - P[:, 2]) * sp], 1)
        me = bpy.data.meshes.new(f"{self.name}_head")
        me.from_pydata([tuple(c) for c in co], [], faces)
        me.materials.append(mats["face"])
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        me.update()
        uvl = me.uv_layers.new(name="UVMap")
        x0, y0, x1, _ = FACE_CROP
        uv = []
        for poly in me.polygons:
            back = P[list(poly.vertices), 1].mean() < -20
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                if back:
                    uv += [-1.0, -1.0]
                else:
                    px, py = FACE_EYE[0] - P[vi, 0], P[vi, 2]
                    uv += [(px - x0) / (x1 - x0), 1 - (py - y0) / (x1 - x0)]
        uvl.data.foreach_set("uv", uv)
        at = me.attributes.new("freestyle_face", "BOOLEAN", "FACE")
        at.data.foreach_set("value", [True] * len(me.polygons))
        o = bpy.data.objects.new(f"{self.name}_head", me)
        bpy.context.scene.collection.objects.link(o)
        g = o.vertex_groups.new(name="head")
        g.add(list(range(len(pts))), 1.0, "REPLACE")
        md = o.modifiers.new("arm", "ARMATURE")
        md.object = self.rig
        self.face_node = mats["face"].node_tree.nodes["expr"]
        # 首（細いアニメの首）
        nrx, nry, ncy = 46 * sp, 55 * sp, 4 * sp
        rows, grp = [], []
        NUn = 28
        for py in np.linspace(452, 318, 10):
            t = (452 - py) / 134
            rows.append([(nk.x + nrx * math.sin(2 * math.pi * j / NUn), nk.y + ncy + nry * math.cos(2 * math.pi * j / NUn),
                          nk.z + (430 - py) * sp) for j in range(NUn)])
            grp += [{"neck01": 1.0 - 0.5 * max(0.0, 0.3 - t), "spine01": 0.5 * max(0.0, 0.3 - t)}] * NUn
        self._ring_mesh(f"{self.name}_neck", rows, [mats["skin"]], lambda i, j: 0, grp, 0)
        self._neck = (nk.x, nk.y + ncy, nrx, nry)
        # 髪の位置合わせ用：頭の点と向き、目の高さ、頭の中心とてっぺん
        me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
        N = np.array([v.normal[:] for v in me.vertices])
        self._headPN = (co, N)
        eye = Vector((nk.x, nk.y + (155 - 18) * sp, nk.z + (430 - 240) * sp))
        hcen = Vector((nk.x, nk.y - 10 * sp, nk.z + (430 - 300) * sp))
        htop = Vector((nk.x, nk.y + 21 * sp, nk.z + (430 - 14) * sp))
        hb = dict(self._bones)
        hb["eye.L"] = hb["eye.R"] = (eye, eye, None)
        hb["head"] = (hcen, htop, None)
        self._hbones = hb
        self.head_c = (hcen + htop) * 0.5 - nk
        # イヤリング（青いひし形、耳たぶの下）
        em = _mat("mh_earring", self.look["earrings"])
        gm = _mat("mh_gold", (0.88, 0.68, 0.28))
        for sx in (-1, 1):
            K.obj(K.ellip_mesh(0.007, 0.0035, 0.013, seg=4, rings=2), em, J["neck"],
                  (sx * 124 * sp, -8 * sp, (430 - 318) * sp), name=f"{self.name}_earring{sx}")
            K.obj(K.ellip_mesh(0.003, 0.003, 0.003, seg=8, rings=4), gm, J["neck"],
                  (sx * 122 * sp, -8 * sp, (430 - 292) * sp), name=f"{self.name}_earstud{sx}")

    # ---- 表情：0 ふつう、1 下を見る（スマホ）、2 おどろき、3 こわがる ----
    def expr(self, i, frame=None):
        if self.face_node is None:
            return
        s = self.face_node.outputs[0]
        s.default_value = float(i)
        if frame is not None:
            s.keyframe_insert("default_value", frame=frame)
            ad = self.face_node.id_data.animation_data
            for fc in (ad.action.fcurves if ad and ad.action and hasattr(ad.action, "fcurves") else []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

    def _ring_mesh(self, nm, rows, mats, mi, groups, sol=0.004):
        """rows：上から下への輪（点のリスト）。groups：点ごとの {骨: 重み}。"""
        NU = len(rows[0])
        pts = [p for r in rows for p in r]
        faces = [[i * NU + j, i * NU + (j + 1) % NU, (i + 1) * NU + (j + 1) % NU, (i + 1) * NU + j]
                 for i in range(len(rows) - 1) for j in range(NU)]
        me = bpy.data.meshes.new(nm)
        me.from_pydata(pts, [], faces)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", [mi(i, j) for i in range(len(rows) - 1) for j in range(NU)])
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        me.update()
        o = bpy.data.objects.new(nm, me)
        bpy.context.scene.collection.objects.link(o)
        vg = {}
        for k, g in enumerate(groups):
            for bn, w in g.items():
                if bn not in vg:
                    vg[bn] = o.vertex_groups.new(name=bn)
                vg[bn].add([k], float(w), "REPLACE")
        md = o.modifiers.new("arm", "ARMATURE")
        md.object = self.rig
        if sol:
            s = o.modifiers.new("sol", "SOLIDIFY")
            s.thickness = sol
            s.offset = 1.0
        return o

    # ---- アニメの子の服：ハイネックのえり、広がるスカート、ベルトと金のバックル、イヤリング ----
    def _anime_wear(self, bv, bdom, nk, pel, ao, H, mats):
        look = self.look
        nm = self.name
        J = self.j
        bs = np.array([str(b) for b in bdom])
        NU = 64
        ths = [2 * math.pi * j / NU for j in range(NU)]      # 0＝前（+y）

        def radius(sel, cx, cy, z, band, pad):
            th_v = np.arctan2(bv[sel, 0] - cx, bv[sel, 1] - cy)
            rad = np.hypot(bv[sel, 0] - cx, bv[sel, 1] - cy)
            zz = bv[sel, 2]
            out = []
            for th in ths:
                dth = np.abs(np.angle(np.exp(1j * (th_v - th))))
                ok = (dth < 0.2) & (np.abs(zz - z) < band)
                out.append((rad[ok].max() if ok.any() else 0.05) + pad)
            return np.array(out)

        # ハイネック（紺・赤・紺の帯）
        ncx, ncy, nrx, nry = self._neck
        kept = np.zeros(len(bv), bool)
        kept[np.unique(self._bf)] = True
        kept &= ~np.array([b.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal")) for b in bs])
        cx, cy = nk.x, nk.y
        rows, grp = [], []
        zs = [nk.z + 0.032, nk.z + 0.027, nk.z + 0.017, nk.z + 0.008, nk.z + 0.0, nk.z - 0.008]
        rnk = np.array([math.hypot(nrx * math.sin(t), nry * math.cos(t)) for t in ths])
        for i, z in enumerate(zs):
            if i <= 2:
                rr = rnk + 0.004
            else:
                rb = radius(kept, cx, cy, z, 0.006, 0.004)
                rb = np.convolve(np.r_[rb[-3:], rb, rb[:3]], np.ones(7) / 7, "valid")
                rr = np.maximum(rb, rnk + 0.006)
            rows.append([(ncx + r * math.sin(t), ncy + r * math.cos(t), z) for r, t in zip(rr, ths)])
            w2 = min(1.0, i / 5)
            grp += [{"neck01": 1 - w2 * 0.6, "spine01": w2 * 0.6}] * NU
        front = lambda j: math.cos(ths[j]) > 0.80      # noqa: E731  前だけ（ホルターの上）
        self._ring_mesh(f"{nm}_hineck", rows, [mats["top"], mats["trim"], mats["skin"]],
                        lambda i, j: 1 if i in (0, 2) else (0 if i < 2 or front(j) else 2), grp, 0.004)

        # スカート（ハイウエストから、ひざ下まで広がる。ひだつき）
        legs = ~np.array([b.startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "shoulder", "clavicle")) for b in bs])
        cx, cy = pel.x, pel.y
        ztop = pel.z + 0.13
        zhem = H("lowerleg01.L").z - 0.06
        NV = 16
        zbelt = ztop
        rbl = radius(legs, cx, cy, zbelt - 0.015, 0.02, 0.009)
        ztop = zbelt - 0.022
        rt = radius(legs, cx, cy, ztop, 0.012, 0.005)
        rows, grp = [], []
        for i in range(NV + 1):
            t = i / NV
            z = ztop - t * (ztop - zhem)
            rb = radius(legs, cx, cy, z, 0.015, 0.018) if t < 0.6 else np.zeros(NU)
            row = []
            for j, th in enumerate(ths):
                prof = math.hypot(0.265 * math.sin(th), 0.215 * math.cos(th))
                r = rt[j] + (prof - rt[j]) * t ** 0.7
                r = max(r, rb[j]) * (1 + 0.03 * t * math.cos(18 * th))
                x, y = cx + r * math.sin(th), cy + r * math.cos(th)
                row.append((x, y, z))
                wl = 0.6 * min(1.0, max(0.0, (t - 0.1) / 0.9)) ** 1.5
                sL = min(1.0, max(0.0, 0.5 - (x - cx) / 0.10))
                grp.append({"root": 1 - wl, "upperleg01.L": wl * sL, "upperleg01.R": wl * (1 - sL)})
            rows.append(row)
        sk = self._ring_mesh(f"{nm}_skirt", rows, [mats["bottom"]], lambda i, j: 0, grp, 0.005)
        _ = sk
        # ホルターのふちどり（紺のパイピング）
        zc, zarm, spy, hwz = self._halter
        fr = (bv[:, 1] > spy) & ~np.array([b.startswith(("upperarm", "lowerarm")) for b in bs])
        tm = mats["trim"]
        for sx in (-1, 1):
            n = 22
            pts, grp2 = [], []
            for i in range(n + 1):
                z = zc - (zc - (zarm - 0.02)) * i / n
                x = nk.x + sx * hwz(z)
                ok = fr & (np.abs(bv[:, 0] - x) < 0.012) & (np.abs(bv[:, 2] - z) < 0.012)
                y = (bv[ok, 1].max() if ok.any() else nk.y + 0.05) + 0.008
                z2 = z - 0.002
                dz = 0.004
                hw2 = hwz(z - dz) - hwz(z + dz)
                tx, tz = sx * hw2, -2 * dz
                ln = math.hypot(tx, tz)
                nx, nz = -tz / ln * sx, tx / ln * sx
                for o in (-0.007, 0.007):
                    pts.append((x + nx * o * sx, y, z2 + nz * o * sx))
            P_ = np.array(pts)
            for _ in range(4):           # 奥行きをならして、なめらかな線に
                yy = P_[:, 1].reshape(-1, 2).mean(1)
                yy[1:-1] = np.maximum(yy[1:-1], (yy[:-2] + yy[2:]) / 2)
                P_[:, 1] = np.repeat(yy, 2)
            pts = [tuple(p_) for p_ in P_]
            faces = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)]
            me = bpy.data.meshes.new(f"{nm}_pipe{sx}")
            me.from_pydata(pts, [], faces)
            me.materials.append(tm)
            o = bpy.data.objects.new(f"{nm}_pipe{sx}", me)
            bpy.context.scene.collection.objects.link(o)
            g = o.vertex_groups.new(name="spine01")
            g.add(list(range(len(pts))), 1.0, "REPLACE")
            s = o.modifiers.new("sol", "SOLIDIFY")
            s.thickness = 0.003
            md = o.modifiers.new("arm", "ARMATURE")
            md.object = self.rig
        # ベルト
        bm = _mat(f"mh_belt_{look['bottom']}", tuple(c * 0.8 for c in look["bottom"]))
        rbl = np.maximum(rbl, rt + 0.004)
        rows = [[(cx + r * math.sin(t), cy + r * math.cos(t), zbelt - dz) for r, t in zip(rbl, ths)]
                for dz in (0.0, 0.032)]
        self._ring_mesh(f"{nm}_belt", rows, [bm], lambda i, j: 0, [{"root": 1.0}] * (2 * NU), 0.004)
        gold = _mat("mh_gold", (0.88, 0.68, 0.28))
        K.obj(K.box_mesh(0.032, 0.008, 0.026), gold, J["pelvis"], (cx, cy + rbl[0] + 0.004, zbelt - 0.016 - pel.z),
              name=f"{nm}_buckle")

    # ---- えりの帯（クルーネックのリブ）：服と首のさかい目をなめらかに ----
    def _collar(self, bv, nk, ao, m):
        th_v = np.arctan2(bv[:, 0] - nk.x, bv[:, 1] - nk.y)
        rad = np.hypot(bv[:, 0] - nk.x, bv[:, 1] - nk.y)
        NU = 48
        pts = []
        for zoff in (0.013, -0.013):
            for j in range(NU):
                th = -math.pi + 2 * math.pi * j / NU
                z = nk.z - 0.012 - 0.032 * max(0.0, math.cos(th)) ** 1.5 + zoff
                dth = np.abs(np.angle(np.exp(1j * (th_v - th))))
                ok = (dth < 0.12) & (np.abs(bv[:, 2] - z) < 0.012) & (rad < 0.11)
                r = rad[ok].max() if ok.any() else 0.06
                pts.append((nk.x + (r + 0.005) * math.sin(th), nk.y + (r + 0.005) * math.cos(th), z))
        faces = [[j, (j + 1) % NU, NU + (j + 1) % NU, NU + j] for j in range(NU)]
        me = bpy.data.meshes.new(f"{self.name}_collar")
        me.from_pydata(pts, [], faces)
        me.materials.append(m)
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        o = bpy.data.objects.new(f"{self.name}_collar", me)
        bpy.context.scene.collection.objects.link(o)
        sol = o.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.006
        g1 = o.vertex_groups.new(name="spine01")
        g2 = o.vertex_groups.new(name="neck01")
        g1.add(list(range(len(pts))), 0.7, "REPLACE")
        g2.add(list(range(len(pts))), 0.3, "REPLACE")
        md = o.modifiers.new("arm", "ARMATURE")
        md.object = ao

    # ---- 長い髪：頭の上の殻＋うしろに流れる髪 ----
    def _hair(self, v, B, bones, look, ao, dom, PN=None):
        hm = _mat(f"mh_hair_{look['hair']}", look["hair"])
        hc = Vector(bones["head"][0])
        ht = Vector(bones["head"][1])
        eye = (Vector(bones["eye.L"][0]) + Vector(bones["eye.R"][0])) * 0.5
        body = B["f"][B["g"] == "body"]
        nrm_all = np.zeros_like(v)
        a, b, c, d = (v[body[:, i]] for i in range(4))
        fn = np.cross(c - a, d - b)
        for i in range(4):
            np.add.at(nrm_all, body[:, i], fn)
        nrm_all /= (np.linalg.norm(nrm_all, axis=1, keepdims=True) + 1e-9)
        if PN is not None:
            P, N = PN
        else:
            hv = np.unique(body[np.array([str(dom[f[0]]).startswith(("head", "special", "temporalis", "oculi", "levator"))
                                          for f in body])])
            P = v[hv]
            N = nrm_all[hv]
        cx, cy = hc.x, eye.y - 0.085
        th_v = np.arctan2(P[:, 0] - cx, P[:, 1] - cy)          # 0＝前、±π＝うしろ
        rad = np.hypot(P[:, 0] - cx, P[:, 1] - cy)
        ztop = P[:, 2].max()

        anime = bool(look.get("anime"))

        def zt(th):            # 生えぎわの高さ：前はおでこの上（まん中分け）、横は耳の下、うしろはえり足
            a_ = abs(th) / math.pi
            if a_ < 0.5:
                z = eye.z + 0.062 - 0.012 * math.cos(th * 6) ** 2 * (a_ < 0.08) - 0.13 * (a_ / 0.5) ** 1.6
                if anime and a_ < 0.32:     # 前髪：まゆの下まで、毛先がとがった束
                    bang = eye.z + 0.016 + 0.018 * abs(math.sin(th * 11)) ** 0.6 + 0.012 * math.exp(-(th / 0.07) ** 2) \
                        + 0.03 * max(0.0, (a_ - 0.2) / 0.12)
                    z = min(z, bang)
                return z
            return eye.z - 0.068 - 0.03 * (a_ - 0.5) / 0.5

        NU, NV = (160 if anime else 72), 20
        pts = []
        for i in range(NV + 1):
            s_ = (i / NV) ** 0.9
            for j in range(NU):
                th = -math.pi + 2 * math.pi * j / NU
                z = ztop - s_ * (ztop - zt(th))
                dth = np.angle(np.exp(1j * (th_v - th)))
                d2 = (dth * np.maximum(rad, 0.02)) ** 2 + (P[:, 2] - z) ** 2
                k = np.argpartition(d2, 6)[:6]
                w = 1 / (np.sqrt(d2[k]) + 1e-4)
                p = (P[k] * w[:, None]).sum(0) / w.sum()
                n = (N[k] * w[:, None]).sum(0)
                n /= np.linalg.norm(n) + 1e-9
                pts.append(tuple(p + n * (0.013 + 0.004 * (1 - s_))))
        faces = []
        for i in range(NV):
            for j in range(NU):
                a0, a1 = i * NU + j, i * NU + (j + 1) % NU
                faces.append([a0, a1, a1 + NU, a0 + NU])
        me = bpy.data.meshes.new(f"{self.name}_hairtop")
        me.from_pydata(pts, [], faces)
        me.materials.append(hm)
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        o = bpy.data.objects.new(f"{self.name}_hairtop", me)
        bpy.context.scene.collection.objects.link(o)
        sol = o.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.006
        g = o.vertex_groups.new(name="head")
        g.add(list(range(len(pts))), 1.0, "REPLACE")
        md = o.modifiers.new("arm", "ARMATURE")
        md.object = ao
        if not look.get("long_hair"):
            return
        # うしろに流れる髪（上は頭、下は胸の骨についていく）
        top = hc.z + (ht.z - hc.z) * 0.55
        r0 = max(abs(P[P[:, 2] > eye.z - 0.03][:, 0] - cx).max(), 0.06) + 0.02
        cy = hc.y - 0.012
        L = 0.54 if anime else (0.40 if look.get("kind") == "woman" else 0.30)
        NV, NU = 18, 26
        pts, faces, wts = [], [], []
        z_top = ztop - (0.075 if anime else 0.03)     # 頭のてっぺんの帽子（hairtop）の内側から始める（板のふちが見えない）
        z_bot = top - L
        for i in range(NV + 1):
            s_ = i / NV
            z = z_top - s_ * (z_top - z_bot)
            u = max(0.0, (top - z) / L)     # 頭の中ほどから下の割合（0〜1）
            k_ = min(1.0, s_ / 0.3)
            shrink = (0.62 if anime else 0.70) + (0.38 if anime else 0.30) * (3 * k_ * k_ - 2 * k_ ** 3)       # 上は頭の内側、耳の高さで外へ
            span = (100 - 35 * u ** 1.5) * D2R           # 下へ行くほど、うしろだけに
            rx = (r0 + 0.018 * u ** 0.8) * shrink
            ry = (r0 * 1.1 + 0.02 * u - 0.015 * max(0, u - 0.4)) * shrink
            yc = cy - 0.035 * u ** 1.2
            for j in range(NU + 1):
                a_ = -span + 2 * span * j / NU
                e_ = abs(a_) / span
                tuck = 1 - 0.22 * e_ ** 5                 # 顔の横の毛先は内へまるく入る
                x = hc.x + rx * tuck * math.sin(a_)
                y = yc - ry * tuck * math.cos(a_)
                pts.append((x, y, z - (0.05 * (1 - abs(2 * j / NU - 1)) if i == NV else 0)))   # 毛先：まん中が少し長い
                wts.append(u)
        for i in range(NV):
            for j in range(NU):
                a0 = i * (NU + 1) + j
                faces.append([a0, a0 + 1, a0 + NU + 2, a0 + NU + 1])
        me = bpy.data.meshes.new(f"{self.name}_hairlong")
        me.from_pydata(pts, [], faces)
        me.materials.append(hm)
        me.polygons.foreach_set("use_smooth", [True] * len(faces))
        o = bpy.data.objects.new(f"{self.name}_hairlong", me)
        bpy.context.scene.collection.objects.link(o)
        sol = o.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.018
        g1 = o.vertex_groups.new(name="head")
        g2 = o.vertex_groups.new(name="spine02")
        for k, u in enumerate(wts):
            w2 = min(1.0, max(0.0, (u - 0.25) / 0.6))
            g1.add([k], 1 - w2, "REPLACE")
            g2.add([k], w2, "REPLACE")
        md = o.modifiers.new("arm", "ARMATURE")
        md.object = ao
        bpy.context.view_layer.objects.active = o
        o.modifiers.move(o.modifiers.find("arm"), 0)

    # ---- 帽子・ヘッドホン・ブレスレットなど ----
    def _props(self, look, H, T, nk):
        J = self.j
        hc = self.head_c
        if look.get("cap"):
            cpm = _mat("mh_cap", (0.03, 0.03, 0.035))
            K.obj(K.ellip_mesh(0.108, 0.118, 0.08), cpm, J["neck"], (hc.x, hc.y - 0.005, hc.z + 0.04), name=f"{self.name}_cap")
            K.obj(K.box_mesh(0.16, 0.11, 0.014), cpm, J["neck"], (hc.x, hc.y + 0.12, hc.z + 0.035), rot=(-0.15, 0, 0),
                  name=f"{self.name}_brim")
            for sx in (-1, 1):
                K.obj(K.cyl_mesh(0.042, 0.042, 0.035, 16), cpm, J["neck"], (hc.x + sx * 0.085, hc.y - 0.005, hc.z - 0.01),
                      rot=(0, 90 * D2R, 0), name=f"{self.name}_hp")
            K.obj(K.cyl_mesh(0.012, 0.012, 0.19, 8), cpm, J["neck"], (hc.x, hc.y - 0.005, hc.z + 0.085), rot=(0, 90 * D2R, 0),
                  name=f"{self.name}_hpband")
        if look.get("hood"):
            hdm = _mat(f"mh_top_{look['top']}", look["top"])
            K.obj(K.ellip_mesh(0.13, 0.07, 0.07), hdm, J["spine"], (0, -0.10, (nk - H("spine04")).z - 0.03),
                  name=f"{self.name}_hood")
        if look.get("bracelet"):
            bm = _mat("mh_bracelet", look["bracelet"])
            K.obj(K.cyl_mesh(0.025, 0.025, 0.010, 14), bm, J["elR"], (0, 0, -(H("wrist.R") - H("lowerarm01.R")).length + 0.015),
                  name=f"{self.name}_bracelet")
        if look.get("earbuds"):
            eb = _mat("mh_earbud", (0.97, 0.97, 0.97))
            self.earbuds = []
            for sx in (-1, 1):
                self.earbuds.append(K.obj(K.ellip_mesh(0.012, 0.011, 0.014), eb, J["neck"], (hc.x + sx * 0.075, hc.y + 0.005, hc.z - 0.02),
                                          name=f"{self.name}_earbud{sx}"))


def person(loc=(0, 0, 0), face=0.0, look=None, name="p", scale=1.0, seed=0):
    return MHPerson(loc, face, look, scale, name, seed)
