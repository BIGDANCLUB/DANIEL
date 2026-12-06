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
             skin=(0.96, 0.80, 0.70), long_hair=True, sleeves="long", boots=True, bracelet=(0.85, 0.15, 0.12))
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
    if look.get("boots") and z < ankle + 0.07:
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
        waist = pel.z + 0.10 * (1 if look.get("kind") != "lady" else 0.8)
        ankle = H("foot.L").z
        reg = np.array([_region(str(bdom[i]), bv[i, 2], look, waist, ankle) for i in range(len(bv))])
        # 服の下の体の細かい形（胸・へそ・ひざ）をならして、服らしい面にする
        clothed = np.isin(reg, ("top", "bottom"))
        nb = [[] for _ in range(len(bv))]
        for f in bf:
            for a_, b_ in ((0, 1), (1, 2), (2, 3), (3, 0)):
                if f[a_] != f[b_]:
                    nb[f[a_]].append(f[b_])
                    nb[f[b_]].append(f[a_])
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
        mats = {"skin": _mat(f"mh_skin_{look['skin']}", look["skin"]),
                "top": _mat(f"mh_top_{look.get('jacket', look['top'])}", look.get("jacket", look["top"])),
                "bottom": _mat(f"mh_bot_{look['bottom']}", look["bottom"]),
                "shoes": _mat(f"mh_shoe_{look['shoes']}", look["shoes"]),
                "lips": _mat(f"mh_lips_{look.get('lips', look['skin'])}", look.get("lips", look["skin"])),
                "brow": _mat(f"mh_brow_{look['hair']}", look["hair"])}
        order = ["skin", "top", "bottom", "shoes", "lips", "brow"]
        fr_ = []
        fcz = bv[bf].mean(1)[:, 2]
        for k, f in enumerate(bf):        # 面ごと：いちばん多い骨＋面のまん中の高さで決める（すそ・ウエストがまっすぐになる）
            bs = [str(bdom[i]) for i in f]
            fr_.append(_region(max(set(bs), key=bs.count), fcz[k], look, waist, ankle))
        fr_ = np.array(fr_)
        if not look.get("silhouette"):
            # 口びる・まゆげ（顔の前の小さな範囲）
            eyeL, eyeR = H("eye.L"), H("eye.R")
            fc = bv[bf].mean(1)
            ey = (eyeL + eyeR) * 0.5
            for k, c in enumerate(fc):
                if fr_[k] != "skin" or c[1] < ey.y - 0.01:
                    continue
                dz = c[2] - ey.z
                dxm = min(abs(c[0] - eyeL.x), abs(c[0] - eyeR.x))
                if 0.018 < dz < 0.024 and dxm < 0.018:
                    fr_[k] = "brow"
                if -0.072 < dz < -0.058 and abs(c[0] - ey.x) < 0.022 and c[1] > ey.y + 0.004:
                    fr_[k] = "lips" if look.get("lips") else "skin"
        self.body = self._mesh(f"{name}_body", bv, bf, [order.index(r) for r in fr_], [mats[k] for k in order],
                               W, used, ao)
        # 目（MakeHuman の目の形）
        if not look.get("silhouette"):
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
            self._hair(v, B, bones, look, ao, dom)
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

    # ---- 長い髪：頭の上の殻＋うしろに流れる髪 ----
    def _hair(self, v, B, bones, look, ao, dom):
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
        fc = v[body].mean(1)
        hd = np.array([str(dom[f[0]]).startswith(("head", "special", "temporalis", "oculi", "levator")) for f in body])
        # 頭の上・うしろ・横（顔とおでこの下半分はのぞく）
        sel = hd & ((fc[:, 2] > eye.z + 0.05) | ((fc[:, 1] < eye.y - 0.075) & (fc[:, 2] > eye.z - 0.06)))
        sf = body[sel]
        used = np.unique(sf)
        rm = -np.ones(len(v), int)
        rm[used] = np.arange(len(used))
        sv = v[used] + nrm_all[used] * 0.011
        Wh = {"head": [[int(i), 1.0] for i in used]}
        self._mesh(f"{self.name}_hairtop", sv, rm[sf], [0] * len(sf), [hm], Wh, used, ao)
        if not look.get("long_hair"):
            return
        # うしろに流れる髪（上は頭、下は胸の骨についていく）
        top = hc.z + (ht.z - hc.z) * 0.55
        r0 = max(abs(v[used][:, 0] - hc.x).max(), 0.06) + 0.012
        cy = hc.y - 0.012
        L = 0.40 if look.get("kind") == "woman" else 0.30
        NV, NU = 12, 22
        pts, faces, wts = [], [], []
        for i in range(NV + 1):
            u = i / NV
            z = top - u * L
            span = (100 - 35 * u ** 1.5) * D2R           # 下へ行くほど、うしろだけに
            rx = r0 + 0.018 * u ** 0.8
            ry = r0 * 1.1 + 0.02 * u - 0.015 * max(0, u - 0.4)
            yc = cy - 0.035 * u ** 1.2
            for j in range(NU + 1):
                a_ = -span + 2 * span * j / NU
                x = hc.x + rx * math.sin(a_)
                y = yc - ry * math.cos(a_)
                # 毛先をぎざぎざに
                if i == NV:
                    z += 0.0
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
