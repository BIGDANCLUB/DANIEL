"""アニメ設定3D 第2話「速く滑れるスキー板の作り方」全場面の3D（Blender / bpy）。第1話（kabe）と同じ部品（howto/kit.py・../mh.py）を使う。
参考（スキー場のニュース映像）と同じく、霧のかかった白い雪の斜面・赤いコーンとロープ。
登場人物：黒い大きなマントに、模様のない白いお面の汎用の人物（目と口は黒い穴だけ。特定のキャラクターの模様・配色はまねしない）。
座標：z=上（m）。斜面は -y へ下る（高さ z = y * SLOPE）。人物は -y へ滑る。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "howto"))
sys.path.insert(0, os.path.join(HERE, ".."))
import kit as K  # noqa: E402
import mh as MH  # noqa: E402
from atimeline import Timeline  # noqa: E402

bpy = K.bpy
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

D2R = K.D2R
TL = Timeline(HERE)
SC = None
fr = K.fr
ANG = 13.0                       # 斜面の角度（度）
SLOPE = math.tan(ANG * D2R)
H = 1.78                         # 人物の身長


def lt(i):
    L = SC["lines"][i]
    return L["t"], L["t_end"]


def gz(y):
    """斜面の高さ。"""
    return y * SLOPE


def gp(x, y, up=0.0):
    return (x, y, gz(y) + up)


# ---------- 材質 ----------
_M = {}


def M(key):
    if key in _M:
        try:
            _M[key].name
            return _M[key]
        except ReferenceError:
            _M.clear()
    tab = {
        "snow": snow_mat,
        "wood": lambda: K.noisy("ski_wood", (0.42, 0.27, 0.13), 14.0, 0.35, 0.35, 0.8),
        "sole": lambda: K.mat("ski_sole", (0.012, 0.012, 0.014), 0.12),
        "top": lambda: K.mat("ski_top", (0.04, 0.16, 0.55), 0.3),
        "top2": lambda: K.mat("ski_top2", (0.92, 0.92, 0.94), 0.3),
        "steel": lambda: metal("ski_steel", (0.75, 0.76, 0.78), 0.18),
        "cloak": lambda: K.noisy("cloak", (0.012, 0.011, 0.012), 30.0, 0.15, 0.25, 0.9),
        "mask": lambda: K.mat("mask", (0.86, 0.85, 0.82), 0.35),
        "hole": lambda: K.mat("hole", (0.0, 0.0, 0.0), 0.9),
        "boot": lambda: K.mat("boot", (0.55, 0.62, 0.08), 0.35),
        "cone": lambda: K.mat("cone", (0.85, 0.06, 0.03), 0.45),
        "rope": lambda: K.mat("rope", (0.9, 0.9, 0.9), 0.6),
        "pine": lambda: K.noisy("pine", (0.03, 0.09, 0.05), 2.0, 0.3, 0.3, 0.9),
        "trunk": lambda: K.mat("trunk", (0.12, 0.08, 0.05), 0.9),
        "water": water_mat,
        "wax": lambda: K.mat("wax", (0.10, 0.35, 0.85), 0.15),
        "iron": lambda: K.mat("iron_body", (0.75, 0.08, 0.06), 0.3),
        "ironplate": lambda: metal("ironplate", (0.7, 0.7, 0.72), 0.2),
        "groove": lambda: K.mat("groove", (0.0, 0.0, 0.0), 0.6),
        "air": lambda: K.glow("air", (0.75, 0.88, 1.0), 2.0, 0.55),
        "bar": lambda: K.glow("bar_white", (1, 1, 1), 2.5),
        "pink": lambda: K.glow("pink_line", (1.0, 0.45, 0.75), 4.0),
        "spray": lambda: K.smoke_mat("spray", (0.95, 0.97, 1.0), 0.8),
    }
    _M[key] = tab[key]()
    return _M[key]


def metal(name, col, rough):
    m = K.mat(name, col, rough)
    try:
        m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    except Exception:
        pass
    return m


def fog_mat(d):
    m = bpy.data.materials.new("fog")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    v = nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Density"].default_value = d
    v.inputs["Color"].default_value = (0.95, 0.96, 0.98, 1)
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    return m


def snow_mat():
    """雪：白にうすい青のむら、細かいでこぼこ、ほんの少しのつや。"""
    m = K.noisy("snow", (0.86, 0.89, 0.94), 0.6, 0.08, 0.25, 0.55)
    return m


def water_mat():
    m = bpy.data.materials.new("water")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.35, 0.6, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.05
    try:
        b.inputs["Transmission Weight"].default_value = 0.6
        b.inputs["Alpha"].default_value = 0.8
    except Exception:
        pass
    return m


def box(size, loc, m, name="b", parent=None, rot=(0, 0, 0), shadow=True):
    return K.obj(K.box_mesh(*size), m, parent, loc, rot, name=name, shadow=shadow)


# ---------- 景色：霧の雪の斜面 ----------
def world(seed=1, cones=True, trees=True, fog=0.005):
    sun = K.daylight(elev=35, az=200, strength=2.2, sky_strength=0.6, haze=4.0,
                     cam_sky=((0.70, 0.74, 0.80), (0.92, 0.93, 0.95)))
    sun.data.angle = 3.0 * D2R
    # 斜面（-y へ下る大きな板）
    L = 4000.0
    me = bpy.data.meshes.new("slope")
    me.from_pydata([(-L, -L, gz(-L)), (L, -L, gz(-L)), (L, L, gz(L)), (-L, L, gz(L))], [], [(0, 1, 2, 3)])
    me.materials.append(None)
    K.obj(me, M("snow"), name="slope")
    # 霧：斜面にそった低い霧の層（高さ 35m の箱の中だけ。上から来る日の光は ほとんど弱まらない）
    if fog:
        fb = K.obj(K.box_mesh(900, 1800, 35), fog_mat(fog), None, (0, 0, 0), name="fog", shadow=False)
        fb.rotation_euler = (ANG * D2R, 0, 0)
        fb.location = (0, 0, 17.0 / math.cos(ANG * D2R) - 0.5)
    rr = random.Random(seed)
    if trees:
        for k in range(120):
            x = rr.choice((-1, 1)) * rr.uniform(28, 160)
            y = rr.uniform(-600, 200)
            pine((x, y), rr.uniform(6, 12), f"pn{k}")
    if cones:
        for side in (-1, 1):
            for k in range(40):
                y = 60 - k * 12
                x = side * 14
                cone((x, y), f"cn{side}_{k}")
            rope(side * 14, 60, 60 - 39 * 12, f"rp{side}")


def pine(p, h, name):
    x, y = p
    z = gz(y)
    K.obj(K.cyl_mesh(0.25, 0.2, h * 0.3, 8), M("trunk"), None, (x, y, z), name=f"{name}_t")
    for i, (r, z0, hh) in enumerate(((h * 0.28, 0.25, 0.45), (h * 0.22, 0.45, 0.38), (h * 0.15, 0.65, 0.32))):
        K.obj(K.cyl_mesh(r, 0.02, h * hh, 10), M("pine"), None, (x, y, z + h * z0), name=f"{name}_{i}")


def cone(p, name, s=1.0):
    x, y = p
    o = K.obj(K.cyl_mesh(0.18 * s, 0.03 * s, 0.7 * s, 12), M("cone"), None, (x, y, gz(y)), name=name)
    return o


def rope(x, y0, y1, name):
    pts = [(x, y, gz(y) + 0.55) for y in (y0, y1)]
    return K.poly_curve(pts, 0.025, M("rope"), name=name)


# ---------- スキー板 ----------
def ski_mesh(L=1.75, W=0.095, T=0.022, tip=0.22, waist=0.07, grooves=False):
    """スキー板（身長でなくメートル）：先がそり上がり、まん中がくびれる。材質 0＝上面、1＝ソール（底）、2＝エッジ（ふち）。中心が原点、+y が先。"""
    bm = bmesh.new()
    n = 40
    rows = []
    for i in range(n + 1):
        u = i / n                                   # 0＝うしろ、1＝先
        y = (u - 0.5) * L
        w = W - (W - waist) * math.sin(math.pi * min(1, max(0, (u - 0.12) / 0.76))) if 0.12 < u < 0.88 else W
        z = 0.0
        if u > 1 - tip / L * 1.0:
            k = (u - (1 - tip / L)) / (tip / L)
            z = 0.09 * k * k
        if u < 0.06:
            z = 0.02 * ((0.06 - u) / 0.06) ** 2
        hw = w / 2
        rows.append([bm.verts.new((sx * hw, y, z + sz)) for sx, sz in ((-1, 0), (1, 0), (1, T), (-1, T))])
    faces = []
    for i in range(n):
        a, b = rows[i], rows[i + 1]
        faces.append((bm.faces.new((a[0], a[1], b[1], b[0])), 1))        # 底
        faces.append((bm.faces.new((a[3], b[3], b[2], a[2])), 0))        # 上
        faces.append((bm.faces.new((a[1], a[2], b[2], b[1])), 2))        # ふち
        faces.append((bm.faces.new((a[0], b[0], b[3], a[3])), 2))
    faces.append((bm.faces.new(tuple(reversed(rows[0]))), 0))
    faces.append((bm.faces.new(tuple(rows[-1])), 0))
    for f, mi in faces:
        f.material_index = mi
    me = bpy.data.meshes.new("ski")
    bm.to_mesh(me)
    bm.free()
    return me


def ski(loc=(0, 0, 0), parent=None, kind="race", name="ski", L=1.75, rot=(0, 0, 0)):
    """kind: wood（木の板）／sole（黒いソール）／race（上面は青、ソール、鉄のエッジ）。"""
    me = ski_mesh(L)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for _ in range(3):
        o.data.materials.append(None)
    for i in range(3):
        o.material_slots[i].link = 'OBJECT'
    mats = {"wood": ("wood", "wood", "wood"), "sole": ("wood", "sole", "wood"), "race": ("top", "sole", "steel")}[kind]
    for i, k in enumerate(mats):
        o.material_slots[i].material = M(k)
    if parent is not None:
        o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def set_ski_kind(o, kind):
    mats = {"wood": ("wood", "wood", "wood"), "sole": ("wood", "sole", "wood"), "race": ("top", "sole", "steel")}[kind]
    for i, k in enumerate(mats):
        o.material_slots[i].material = M(k)


# ---------- 人物（黒マント＋模様のない白いお面） ----------
HEAD_C = Vector((0.0, 0.004, 0.935))


class Masked(MH.HYGiant):
    """体はふつうの人（Hunyuan3D の体）を黒い服に。頭の骨に白いお面（目と口は黒い穴だけ）、背骨に大きな黒いマント。
    スキー板は root（足もと）にくっつける（板はいつも斜面にそう）。"""

    def __init__(self, loc=(0, 0, 0), face=180.0, name="kn", ski_kind="race", ski_len=1.75):
        super().__init__(H, loc, face, (0.02, 0.02, 0.02), name, 7)
        self.body.material_slots[0].material = M("cloak")
        self.body.material_slots[1].material = M("cloak")
        arm = self.root
        hb = arm.data.bones["head"]
        R = hb.matrix_local.to_3x3().inverted()
        tail = hb.matrix_local @ Vector((0, hb.length, 0))

        def on_head(me, m, p, nm, scale=(1, 1, 1)):
            o = bpy.data.objects.new(f"{name}_{nm}", me)
            bpy.context.collection.objects.link(o)
            o.data.materials.clear()
            o.data.materials.append(m)
            o.parent = arm
            o.parent_type = 'BONE'
            o.parent_bone = "head"
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.location = R @ (Vector(p) - tail)
            o.rotation_euler = R.to_euler()
            o.scale = scale
            return o
        c = HEAD_C
        self.mask = on_head(K.ellip_mesh(0.068, 0.036, 0.095, 24, 14), M("mask"), (c.x, c.y + 0.047, c.z - 0.012), "mask")
        for sx in (-1, 1):
            on_head(K.ellip_mesh(0.011, 0.006, 0.007, 12, 8), M("hole"), (c.x + sx * 0.024, c.y + 0.079, c.z + 0.012), f"eye{sx}")
        on_head(K.ellip_mesh(0.013, 0.006, 0.005, 12, 8), M("hole"), (c.x, c.y + 0.078, c.z - 0.045), "mouth")
        on_head(K.ellip_mesh(0.075, 0.075, 0.085, 20, 12), M("cloak"), (c.x, c.y - 0.012, c.z + 0.004), "hood")
        # マント：肩から ひざ下まで、すそが広がる（背骨の骨にくっつける）
        sb = arm.data.bones["spine03"]
        Rs = sb.matrix_local.to_3x3().inverted()
        ts = sb.matrix_local @ Vector((0, sb.length, 0))
        bmc = bmesh.new()
        rings = []
        nz, na = 10, 28
        for i in range(nz + 1):
            u = i / nz
            z = 0.85 - 0.45 * u
            r = 0.11 + 0.13 * u ** 0.9
            ring = []
            for j in range(na):
                a = 2 * math.pi * j / na
                wav = 1 + 0.06 * math.sin(a * 7 + u * 3) * u
                ring.append(bmc.verts.new((math.sin(a) * r * wav * 1.15, math.cos(a) * r * wav * 0.85 - 0.01, z)))
            rings.append(ring)
        for i in range(nz):
            for j in range(na):
                bmc.faces.new((rings[i][j], rings[i][(j + 1) % na], rings[i + 1][(j + 1) % na], rings[i + 1][j]))
        bmc.faces.new(rings[0])
        mec = bpy.data.meshes.new("cloak")
        bmc.to_mesh(mec)
        bmc.free()
        for v in mec.vertices:
            v.co = Rs @ (v.co - ts)
        for p in mec.polygons:
            p.use_smooth = True
        cl = bpy.data.objects.new(f"{name}_cloak", mec)
        bpy.context.collection.objects.link(cl)
        mec.materials.append(M("cloak"))
        cl.parent = arm
        cl.parent_type = 'BONE'
        cl.parent_bone = "spine03"
        cl.matrix_parent_inverse = Matrix.Identity(4)
        self.cloak = cl
        sm = cl.modifiers.new("solid", 'SOLIDIFY')
        sm.thickness = 0.006
        # くつ（黄緑のスキーブーツ）と板：root にくっつける（root は H 倍なので、身長1の単位で置く）
        self.skis = []
        for sx in (-1, 1):
            K.obj(K.box_mesh(0.07, 0.17, 0.09), M("boot"), arm, (sx * 0.055, 0.01, 0.025), name=f"{name}_boot{sx}")
            s = ski((sx * 0.055, 0.0, 0.0), arm, ski_kind, f"{name}_ski{sx}", ski_len)
            s.scale = (1 / H, 1 / H, 1 / H)
            self.skis.append(s)

    # 姿勢
    # 足が板（root）の真上に来るよう、ひざ＝股の2倍まげ、腰はその分だけ下げる（hz＝0.46×(1-cos 股)）
    GLIDE = dict(spine=-16, neck=12, shL=(18, 38), shR=(18, 38), elL=25, elR=25, hipL=22, hipR=22, kneeL=-44, kneeR=-44, hz=-0.033)
    TUCK = dict(spine=-55, neck=45, shL=(70, 8), shR=(70, 8), elL=95, elR=95, hipL=50, hipR=50, kneeL=-100, kneeR=-100, hz=-0.164)
    STAND = dict(spine=-4, neck=4, shL=(6, 14), shR=(6, 14), elL=12, elR=12, hipL=6, hipR=6, kneeL=-12, kneeR=-12, hz=-0.003)

    def at(self, f, loc, face, pose=None, roll=0.0, **kw):
        """斜面の上に置く（板が斜面にそうように前後に傾ける）。face＝向き（180＝斜面の下）。"""
        p = dict(pose or self.GLIDE)
        p.update(kw)
        self.pose(f, **p)
        # 進む向きの斜面の傾き：-y へ下る。向き face の前（local +y）は (-sin, cos)
        fwd_y = math.cos(face * D2R)
        pitch = ANG * fwd_y                      # 下り向き（fwd_y<0）は前が下がる
        self.place(f, (loc[0], loc[1], gz(loc[1])), face, (pitch, roll))

    def run(self, f0, f1, pts, pose=None, step=1, sway=0.0, roll=0.0, ease=False, wob=0.0, poses=None):
        """pts（地面の x,y）を f0〜f1 で滑る。sway＝左右のゆれ（m）。wob＝ガタガタ（度）。poses＝f→姿勢の関数。"""
        pts = [Vector((p[0], p[1], 0)) for p in pts]
        seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
        tot = sum(seg) or 1e-6
        rr = random.Random(f0)
        for f in list(range(f0, f1 + 1, step)) + [f1]:
            u = (f - f0) / max(1, f1 - f0)
            if ease:
                u = K.smooth(u)
            d = u * tot
            i = 0
            while i < len(seg) - 1 and d > seg[i]:
                d -= seg[i]
                i += 1
            p = pts[i] + (pts[i + 1] - pts[i]) * (d / max(1e-6, seg[i]))
            dv = pts[i + 1] - pts[i]
            face = math.degrees(math.atan2(-dv.x, dv.y))
            p = p + Vector((sway * math.sin(f * 0.15), 0, 0))
            ps = poses(f) if poses else (pose or self.GLIDE)
            w = rr.uniform(-wob, wob) if wob else 0.0
            self.at(f, p, face + w * 0.4, ps, roll + w)


def hbar(loc, h, name="hbar", f_on=1, f_full=None, axis="y"):
    """長さをはかる白い線（はしに短い横線）。axis＝のばす向き。"""
    root = K.empty(loc, None, name)
    m = M("bar")
    if axis == "y":
        K.obj(K.box_mesh(0.025, h, 0.025), m, root, (0, h / 2, 0), name=f"{name}_v")
        for y in (0.0, h):
            K.obj(K.box_mesh(0.2, 0.025, 0.025), m, root, (0, y, 0), name=f"{name}_e")
        K.marker(name, (0.3, h / 2, 0.1), root)
    if f_full:
        root.scale = (1, 0.001, 1)
        K.key_scale(root, f_on)
        root.scale = (1, 1, 1)
        K.key_scale(root, f_full)
    return root


def spray(loc, f0, n=10, seed=1, size=0.5, spread=1.5, life=30, name="spray"):
    return K.smoke_puffs(loc, f0, n=n, seed=seed, col=(0.95, 0.97, 1.0), size=size, rise=0.8, life=life, spread=spread, alpha=0.8, name=name)


PY = 20.0                                   # 製品を見せる場所（斜面の y）


def studio_ski(kind, loc=None, rot=None, name="ps", L=1.75, dx=0.0):
    """製品の見せ方：板を縦に立てて（先が上）、底をカメラ（+y）へ向ける。"""
    o = ski((dx, PY, gz(PY) + 0.12 + L / 2), None, kind, name, L, (math.pi / 2, 0, 0))
    return o


def studio_cam(t0, t1, dist=2.6, z=1.0, lens=30, dx=0.0, dist1=None, z1=None, lens1=None):
    """製品を正面（+y 側）から見るカメラのキー。"""
    zc = gz(PY) + 0.12
    return [(t0, (dx + 0.15, PY + dist, zc + z + 0.1), (dx, PY, zc + z), lens),
            (t1, (dx + 0.1, PY + (dist1 or dist) * 0.97, zc + (z1 or z) + 0.1), (dx, PY, zc + (z1 or z)), lens1 or lens)]


def follow(p0, p1, dur, off, look=(0, 0, 0.8), lens=26, n=8, at_end=None):
    """まっすぐ等速で動く人物（p0→p1）を、同じ速さでついていくカメラのキー（off＝人物からのずれ）。"""
    keys = []
    for i in range(n + 1):
        u = i / n
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        keys.append((dur * u, gp(x + off[0], y + off[1], off[2]), gp(x + look[0], y + look[1], look[2]), lens))
    return keys


# ---------- 場面 ----------
def s01_wood(nf):
    """木の板で滑ると、雪がくっついて進まない。"""
    world()
    p = Masked((0, 0, 0), 180, "kn", "wood")
    a1, _ = lt(1)
    # 少し進んで、止まる（前のめり）
    p.run(1, fr(a1), [(0, 2), (0, -1.2)], ease=True)
    p.at(fr(a1) + 1, (0, -1.2), 180, Masked.STAND, spine=-30, shL=(40, 30), shR=(40, 30))
    p.at(nf, (0, -1.25), 180, Masked.STAND, spine=-34, shL=(55, 40), shR=(55, 40), elL=30, elR=30)
    # 板の上にくっついた雪のかたまり
    rr = random.Random(3)
    for sx in (-1, 1):
        for k in range(6):
            y = rr.uniform(-0.8, 0.8)
            o = K.obj(K.ellip_mesh(0.07, 0.09, 0.05, 10, 6), M("snow"), p.root, (sx * 0.055, y / H, 0.02 / H), name=f"clump{sx}{k}")
            o.scale = (1 / H, 1 / H, 1 / H)
            K.show(o, fr(a1 * 0.5 + k * 0.2), pop=4)
    keys = [(0.0, gp(2.6, -3.2, 1.0), gp(0, 0.4, 0.7), 30), (SC["dur"], gp(2.2, -3.6, 0.6), gp(0, -1.0, 0.4), 30)]
    K.campath(keys, nf, shake=0.01)


def s02_sole(nf):
    """板の底を つるつるのプラスチックに → すいすい滑る。"""
    world()
    a3, _ = lt(4)
    a4, _ = lt(5)
    # 前半：宙に浮かべた板の底が、木から黒いプラスチックに変わる
    ps = studio_ski("wood", name="ps")
    f_sw = fr(a3 + 0.3)
    sweep = K.obj(K.box_mesh(0.14, 0.03, 0.06), M("bar"), ps, (0, -0.9, -0.01), name="sweep", shadow=False)
    sweep.location = (0, -0.95, 0.0)
    K.key_loc(sweep, f_sw)
    sweep.location = (0, 0.95, 0.0)
    K.key_loc(sweep, f_sw + 12)
    K.show(sweep, f_sw, f_sw + 13)
    # 材質の切りかえ（底の色を一瞬で）：2つめの板を重ねて出す
    ps2 = studio_ski("sole", name="ps2")
    K.show(ps, 1, f_sw + 12)
    K.show(ps2, f_sw + 12)
    # 後半：すいすい滑る
    p = Masked((0, 40, 0), 180, "kn", "sole")
    p.run(fr(a4) - 2, nf, [(0, 40), (2, 22)], sway=0.15)
    cut = a4 - 0.1
    keys = studio_cam(0.0, cut - 0.01, 2.3, 0.9) + [(cut, gp(5, 18, 1.2), gp(1, 34, 1.0), 26), (SC["dur"], gp(5.5, 14, 1.2), gp(2, 24, 0.9), 26)]
    K.campath(keys, nf, shake=0.02, cuts=[cut])


def s03_sole_label(nf):
    """これがソール：板の底を大きく。"""
    world(cones=False)
    studio_ski("sole", name="ps")
    keys = studio_cam(0.0, SC["dur"], 1.3, 0.95, 30, dist1=1.15)
    K.campath(keys, nf, shake=0.005)


def melt_layer(parent, f0, f1, name="film"):
    """板の底にできる水の膜（青い薄い板がのびる）と、水のつぶ。"""
    o = K.obj(K.box_mesh(0.095, 1.6, 0.006), M("water"), parent, (0, 0, -0.004), name=name, shadow=False)
    o.scale = (1, 0.01, 1)
    K.key_scale(o, f0)
    o.scale = (1, 1, 1)
    K.key_scale(o, f1)
    return o


def s04_melt(nf):
    """速く滑ると、とけた水が板に吸いついて、ブレーキになる。"""
    world()
    a7, _ = lt(8)
    a8, _ = lt(9)
    p = Masked((0, 60, 0), 180, "kn", "sole")
    # 速く → 最後は急にゆっくり（つんのめる）
    f_slow = fr(a8 + 0.4)
    p.run(1, f_slow, [(0, 60), (0, 16)])
    p.run(f_slow, nf, [(0, 16), (0, 12)], ease=True, poses=lambda f: dict(Masked.GLIDE, spine=-36, shL=(60, 40), shR=(60, 40)))
    for s in p.skis:
        melt_layer(s, fr(a7), fr(a7 + 0.8), name=f"film_{s.name}")
    # 雪がとけて水のつぶ
    for k in range(10):
        d = K.obj(K.ellip_mesh(0.03, 0.03, 0.025, 10, 6), M("water"), None, gp(0.3 * random.Random(k).uniform(-1, 1), 16 - k * 0.3, 0.02), name=f"drop{k}")
        K.show(d, fr(a7 + 0.1 * k), pop=3)
    # カメラ：板の横、雪すれすれ（後半は板に近づく）
    keys = [(0.0, gp(1.8, 9, 0.5), gp(0, 24, 0.5), 26),
            (a7 - 0.05, gp(1.6, 10, 0.4), gp(0, 16, 0.3), 28),
            (SC["dur"], gp(1.0, 11, 0.3), gp(0, 13, 0.05), 32)]
    K.campath(keys, nf, shake=0.01)


def grooves(parent, f0, f1, n=13, name="gr"):
    """底の細かいみぞ（黒い細い線を何本も）：うしろから先へ彫られていく。"""
    out = []
    for k in range(n):
        x = (k - (n - 1) / 2) * 0.0062
        o = K.obj(K.box_mesh(0.0026, 1.55, 0.002), M("groove"), parent, (x, 0, -0.0012), name=f"{name}{k}", shadow=False)
        o.scale = (1, 0.01, 1)
        K.key_scale(o, f0 + k // 3)
        o.scale = (1, 1, 1)
        K.key_scale(o, f1 + k // 3)
        out.append(o)
    return out


def s05_structure(nf):
    """底に細かいみぞを彫って、水を逃がす。"""
    world(cones=False)
    a10, _ = lt(12)
    ps = studio_ski("sole", name="ps")
    grooves(ps, fr(0.3), fr(1.4))
    # 水のつぶが、みぞにそって外へ流れ出る
    for k in range(8):
        d = K.obj(K.ellip_mesh(0.012, 0.03, 0.01, 10, 6), M("water"), ps, (0.03 * ((k % 5) - 2) / 2, -0.4 + 0.1 * k, -0.01), name=f"wd{k}")
        f0 = fr(a10 + 0.05 * k)
        K.show(d, f0, pop=2)
        K.key_loc(d, f0)
        d.location = (d.location.x, 0.95, -0.01)
        K.key_loc(d, f0 + 25)
    keys = studio_cam(0.0, SC["dur"], 0.9, 1.0, 32, dist1=0.75)
    K.campath(keys, nf, shake=0.004)


def s06_structure_label(nf):
    world(cones=False)
    ps = studio_ski("sole", name="ps")
    grooves(ps, 1, 2)
    keys = studio_cam(0.0, SC["dur"], 0.45, 1.0, 40, dist1=0.4)
    K.campath(keys, nf, shake=0.003)


def s07_wax(nf):
    """ワックスをアイロンでとかして底にしみこませる → 水をはじいて滑る。"""
    world(cones=False)
    a13, _ = lt(15)
    a15, _ = lt(17)
    ps = studio_ski("sole", name="ps")
    grooves(ps, 1, 2)
    # アイロン（赤い本体＋銀の底）とワックスの棒
    ir = K.empty((0, 0, 0), ps, "iron")
    box((0.12, 0.22, 0.07), (0, 0, -0.07), M("iron"), "iron_b", ir)
    box((0.12, 0.22, 0.012), (0, 0, -0.03), M("ironplate"), "iron_p", ir)
    box((0.03, 0.12, 0.05), (0, -0.04, -0.13), M("iron"), "iron_h", ir)
    f0, f1 = fr(a13), fr(a15 - 0.1)
    ir.location = (0, -0.75, 0)
    K.key_loc(ir, 1)
    K.key_loc(ir, f0)
    ir.location = (0, 0.75, 0)
    K.key_loc(ir, f1)
    K.show(ir, 1, f1 + 2)
    # 青いワックスの層：アイロンのうしろにのびる
    wx = K.obj(K.box_mesh(0.093, 1.6, 0.003), M("wax"), ps, (0, -0.8, -0.0015), name="waxlayer", shadow=False)
    wx.scale = (1, 0.001, 1)
    K.key_scale(wx, f0)
    wx.scale = (1, 1, 1)
    K.key_scale(wx, f1)
    wx.location = (0, -0.8, -0.0015)
    me = wx.data
    for v in me.vertices:          # 原点をうしろのはしに
        v.co.y += 0.8
    # 後半：水のつぶがはじかれて転がる → 人物がすいすい
    p = Masked((0, 80, 0), 180, "kn", "sole")
    f_cut = fr(a15 - 0.05)
    p.run(f_cut, nf, [(0, 50), (0, 30)], sway=0.1)
    p.at(1, (0, 50), 180)
    p.at(f_cut - 1, (0, 50), 180)
    for k in range(6):
        d = K.obj(K.ellip_mesh(0.02, 0.02, 0.018, 10, 6), M("water"), ps, (0.03 * (k - 2.5) / 2.5, 0.2 * k - 0.5, -0.02), name=f"bd{k}")
        K.show(d, fr(a15 - 0.6), pop=3)
    keys = studio_cam(0.0, a15 - 0.06, 1.7, 0.9, 30) + [(a15 - 0.05, gp(4, 26, 1.0), gp(0, 44, 0.8), 26), (SC["dur"], gp(4, 24, 0.9), gp(0, 34, 0.6), 26)]
    K.campath(keys, nf, shake=0.01, cuts=[a15 - 0.05])


def s08_skid(nf):
    """曲がるとき、板が横にすべって、スピードが落ちる（雪けむり）。"""
    world()
    p = Masked((0, 40, 0), 180, "kn", "sole")
    a17, _ = lt(19)
    f_t = fr(a17 - 0.4)
    p.run(1, f_t, [(-3, 40), (0, 26)])
    # 横向きにずれていく（顔は横、進むのは下）
    for f in range(f_t, nf + 1):
        u = (f - f_t) / max(1, nf - f_t)
        y = 26 - 9 * (1 - (1 - u) ** 2)
        x = 0.0 + 4.0 * u
        p.at(f, (x, y), 180 - 70 * min(1, u * 2.5), Masked.GLIDE, roll=-8 * min(1, u * 3), spine=-20, shL=(30, 55), shR=(10, 55))
    for k in range(8):
        spray(gp(0.5 * k, 25 - k, 0.2), f_t + 4 * k, n=4, seed=k, size=0.5, spread=1.2, life=28, name=f"sp{k}")
    keys = [(0.0, gp(-6, 18, 1.4), gp(-1, 32, 0.8), 26), (SC["dur"], gp(-5, 12, 1.3), gp(2, 20, 0.8), 26)]
    K.campath(keys, nf, shake=0.02)


def s09_edge(nf):
    """ふちに鉄の刃（エッジ）→ かたい雪でも、きれいに曲がる。"""
    world()
    a19, _ = lt(22)
    a20, _ = lt(23)
    ps = studio_ski("sole", name="ps")
    ps2 = studio_ski("race", name="ps2")
    f_e = fr(0.6)
    K.show(ps, 1, f_e)
    K.show(ps2, f_e)
    shine = K.obj(K.box_mesh(0.11, 0.06, 0.03), M("bar"), ps2, (0, -0.9, -0.005), name="shine", shadow=False)
    K.key_loc(shine, f_e)
    shine.location = (0, 0.9, -0.005)
    K.key_loc(shine, f_e + 15)
    K.show(shine, f_e, f_e + 16)
    # 後半：きれいなカーブで曲がる（雪に細い線）
    p = Masked((0, 30, 0), 180, "kn", "race")
    f_c = fr(a20 - 0.1)
    p.at(1, (-4, 30), 180)
    p.at(f_c - 1, (-4, 30), 180)
    pts = [(-4 + 4 * math.sin(k * 0.5), 30 - k * 1.6) for k in range(14)]
    p.run(f_c, nf, pts, roll=0)
    for k in range(len(pts) - 1):
        a, b = pts[k], pts[k + 1]
        K.poly_curve([gp(a[0], a[1], 0.01), gp(b[0], b[1], 0.01)], 0.03, M("groove"), name=f"trk{k}")
    zc = gz(PY) + 0.12
    keys = [(0.0, (0.9, PY + 1.1, zc + 1.0), (0, PY, zc + 0.95), 30), (a20 - 0.11, (0.8, PY + 1.0, zc + 1.0), (0, PY, zc + 0.95), 30),
            (a20 - 0.1, gp(6, 16, 2.0), gp(-2, 28, 0.6), 24), (SC["dur"], gp(6, 12, 2.0), gp(0, 22, 0.6), 24)]
    K.campath(keys, nf, shake=0.015, cuts=[a20 - 0.1])


def s10_chatter(nf):
    """もっと速くなると、板がガタガタゆれて、まっすぐ進めない。"""
    world()
    p = Masked((0, 120, 0), 180, "kn", "race")
    p.run(1, nf, [(0, 120), (0.5, 40)], wob=6.0)
    for s in p.skis:          # 板の先がガタガタ
        for f in range(1, nf + 1, 2):
            s.rotation_euler = (random.Random(f).uniform(-0.12, 0.12), random.Random(f + 7).uniform(-0.06, 0.06), 0)
            s.keyframe_insert("rotation_euler", frame=f)
    keys = follow((0, 120), (0.5, 40), SC["dur"], (2.0, -4.5, 0.9), (0, 0, 0.6), 26)
    K.campath(keys, nf, shake=0.03)


def s11_long(nf):
    """板を長く重く。大会用は2m以上。"""
    world(cones=False)
    a24, _ = lt(28)
    zc = gz(PY) + 0.12
    studio_ski("race", name="ps", L=1.6, dx=-0.22)
    ps2 = studio_ski("race", name="ps2", L=1.6, dx=0.22)
    # ps2 が 2.2m（長く）、少し太く（重く）なる。下のはしは雪の上のまま
    f0 = fr(0.4)
    K.key_scale(ps2, f0)
    K.key_loc(ps2, f0)
    ps2.scale = (1.15, 2.2 / 1.6, 1.3)
    ps2.location = (0.22, PY, zc + 1.1)
    K.key_scale(ps2, f0 + 18)
    K.key_loc(ps2, f0 + 18)
    bar = hbar((0.42, PY, zc), 2.2, "bar2", fr(a24), fr(a24 + 0.4))
    bar.rotation_euler = (math.pi / 2, 0, 0)
    keys = [(0.0, (0.25, PY + 2.6, zc + 1.15), (0.05, PY, zc + 1.1), 30), (SC["dur"], (0.22, PY + 2.45, zc + 1.15), (0.05, PY, zc + 1.1), 30)]
    K.campath(keys, nf, shake=0.006)


def air_lines(center, f0, f1, n=14, seed=1, spread=0.9, length=3.0, name="air", tuck=False):
    """前から来る空気の流れ（光る細い線）：体にぶつかって乱れる／丸めると すっと流れる。"""
    rr = random.Random(seed)
    out = []
    for k in range(n):
        x = rr.uniform(-spread, spread)
        z = rr.uniform(0.2, 1.8)
        o = K.obj(K.box_mesh(0.012, length, 0.012), M("air"), None, (0, 0, 0), name=f"{name}{k}", shadow=False)
        ph = rr.uniform(0, 1)
        for f in range(f0, f1 + 1, 2):
            u = ((f - f0) / 22.0 + ph) % 1.0
            y = center[1] - 6 + 12 * u          # 体の前（下）から上へ流れる（人物から見ると前から）
            yy = center[1] + 6 - 12 * u
            xx = x
            zz = z
            if not tuck and abs(yy - center[1]) < 1.0 and abs(x) < 0.5 and z < 1.7:
                xx = x + (0.6 if x >= 0 else -0.6) * (1 - abs(yy - center[1]))
                zz = z + 0.3 * rr.uniform(-1, 1)
            o.location = (center[0] + xx, yy, gz(yy) + zz * (0.55 if tuck else 1.0))
            o.keyframe_insert("location", frame=f)
            _ = y
        out.append(o)
    return out


def s12_air(nf):
    """空気のじゃま：速いほど、空気が壁になる（光る線がぶつかって、マントがばたつく）。"""
    world()
    p = Masked((0, 200, 0), 180, "kn", "race")
    yA, yB = 200, 140
    p.run(1, nf, [(0, yA), (0, yB)], poses=lambda f: dict(Masked.STAND, spine=-8, shL=(10, 70), shR=(10, 70), elL=10, elR=10))
    for f in range(1, nf + 1, 2):           # マントがばたつく
        p.cloak.scale = (1 + 0.05 * math.sin(f * 1.7), 1 + 0.08 * math.sin(f * 2.3), 1)
        p.cloak.keyframe_insert("scale", frame=f)
    rr = random.Random(5)
    for k in range(16):                    # 空気の線（人物といっしょに動く）
        x = rr.uniform(-1.0, 1.0)
        z = rr.uniform(0.2, 1.9)
        o = K.obj(K.box_mesh(0.012, 2.2, 0.012), M("air"), None, (0, 0, 0), name=f"air{k}", shadow=False)
        ph = rr.uniform(0, 1)
        for f in range(1, nf + 1, 2):
            yc = yA + (yB - yA) * (f - 1) / (nf - 1)
            u = ((f - 1) / 14.0 + ph) % 1.0
            dy = -5 + 9 * u                    # 前（-y）から うしろへ
            yy = yc - (-dy)
            xx = x
            if -0.6 < dy < 0.8 and abs(x) < 0.55:
                xx = x + (0.7 if x >= 0 else -0.7)
            o.location = (xx, yy, gz(yy) + z)
            o.keyframe_insert("location", frame=f)
    keys = follow((0, yA), (0, yB), SC["dur"], (-1.4, -5.5, 1.3), (0, 0, 1.0), 26)
    K.campath(keys, nf, shake=0.02)


def s13_tuck(nf):
    """体を小さく丸める（クローチング）→ 空気が すっと流れる。"""
    world()
    yA, yB = 300, 200
    p = Masked((0, yA, 0), 180, "kn", "race")
    f_t = fr(0.5)

    def ps(f):
        u = min(1.0, max(0.0, (f - f_t) / 14.0))
        return {k: (tuple(a + (b - a) * u for a, b in zip(v, Masked.TUCK[k])) if isinstance(v, tuple) else v + (Masked.TUCK[k] - v) * u)
                for k, v in Masked.STAND.items()}
    p.run(1, nf, [(0, yA), (0, yB)], poses=ps)
    rr = random.Random(6)
    for k in range(16):
        x = rr.uniform(-1.0, 1.0)
        z = rr.uniform(0.15, 1.9)
        o = K.obj(K.box_mesh(0.012, 2.2, 0.012), M("air"), None, (0, 0, 0), name=f"air{k}", shadow=False)
        ph = rr.uniform(0, 1)
        for f in range(1, nf + 1, 2):
            yc = yA + (yB - yA) * (f - 1) / (nf - 1)
            u = ((f - 1) / 10.0 + ph) % 1.0
            dy = -5 + 9 * u
            yy = yc + dy
            zz = z
            if f > f_t + 10 and z < 1.1 and abs(x) < 0.5 and -0.8 < dy < 0.8:
                zz = 1.1 + (z - 0.5) * 0.2       # 背中の上をなめらかに越える
            o.location = (x, yy, gz(yy) + zz)
            o.keyframe_insert("location", frame=f)
    keys = follow((0, yA), (0, yB), SC["dur"], (-3.2, -1.2, 0.9), (0, 0, 0.6), 26)
    K.campath(keys, nf, shake=0.02)


def s14_fast(nf):
    """完成：クローチングで、ものすごい速さで滑り下りる（時速150km）。"""
    world()
    yA = 500
    yB = yA - 41.7 * SC["dur"]          # 時速150km ＝ 秒速約42m
    p = Masked((0, yA, 0), 180, "kn", "race")
    p.run(1, nf, [(0, yA), (0, yB)], pose=Masked.TUCK)
    for k in range(int(SC["dur"] * 5)):
        f = 1 + k * 6
        u = (f - 1) / max(1, nf - 1)
        spray(gp(0, yA + (yB - yA) * u + 1.0, 0.1), f, n=3, seed=k, size=0.4, spread=0.6, life=20, name=f"sp{k}")
    # カメラ：前半は横を並走、後半は前からとらえる
    keys = follow((0, yA), (0, yB), SC["dur"], (-2.6, -2.2, 0.8), (0, 0, 0.5), 24)
    K.campath(keys, nf, shake=0.04)


def s15_stop(nf):
    """ただし 止まれません：コーンとロープをつきやぶって、雪の山につっこむ（ここが動画の頭にもなる）。"""
    world(cones=False)
    a32, _ = lt(36)
    y_wall = 0.0
    # ゴールのロープとコーン、その先の雪の山
    for k in range(9):
        cone((-4 + k, y_wall + 3), f"gc{k}")
    rope(-4, y_wall + 3, y_wall + 3, "grope")
    K.poly_curve([gp(-4, y_wall + 3, 0.55), gp(4, y_wall + 3, 0.55)], 0.025, M("rope"), name="grope2")
    K.obj(K.ellip_mesh(6, 3, 2.2, 24, 12), M("snow"), None, gp(0, y_wall - 2, 0), name="bank")
    p = Masked((0, 80, 0), 180, "kn", "race")
    f_hit = fr(a32 + 0.25)
    p.run(1, f_hit, [(0, 80), (0, y_wall - 0.5)], pose=Masked.TUCK)
    # つっこむ：雪の山にうまる（前へ倒れて止まる）
    p.at(f_hit + 3, (0, y_wall - 1.3), 180, Masked.GLIDE, spine=-70, shL=(150, 30), shR=(150, 30))
    p.at(nf, (0, y_wall - 1.5), 180, Masked.GLIDE, spine=-75, shL=(160, 30), shR=(160, 30))
    # コーンが飛ぶ
    for k in (3, 4, 5):
        o = bpy.data.objects[f"gc{k}"]
        K.key_loc(o, f_hit - 6)
        K.key_rot(o, f_hit - 6)
        o.location = gp(-4 + k + (k - 4) * 2.5, y_wall - 3, 1.6)
        o.rotation_euler = (2.5, 1.0, 0)
        K.key_loc(o, f_hit + 6)
        K.key_rot(o, f_hit + 6)
    for k in range(5):
        spray(gp(0, y_wall - 1.0, 0.6), f_hit + k, n=8, seed=20 + k, size=1.0, spread=2.5, life=40, name=f"boom{k}")
    keys = [(0.0, gp(6, y_wall + 7, 1.4), gp(0, y_wall + 20, 0.8), 26), (SC["dur"], gp(6.5, y_wall + 5, 1.6), gp(0, y_wall + 0.5, 0.8), 26)]
    K.campath(keys, nf, shake=0.03)


SCENES = {k: v for k, v in globals().items() if callable(v) and k[:1] == "s" and k[1:3].isdigit()}

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    first = int(sys.argv[4]) if len(sys.argv) > 4 else None
    last = int(sys.argv[5]) if len(sys.argv) > 5 else None
    samples = int(os.environ.get("SAMPLES", "10"))
    K.W.reset()
    SC = TL.scene(name)
    SCENES[name](SC["nf"])
    if os.environ.get("DRY"):
        print("built", name, len(bpy.data.objects), "objects", flush=True)
        sys.exit(0)
    K.render(out, SC["nf"], step, first, last, samples=samples, exposure=-0.8)
    print("rendered", name, flush=True)
