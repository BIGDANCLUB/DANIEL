"""アニメ設定3D 第1話「巨人に破られない壁の作り方」全場面の3D（Blender / bpy）。作り方シリーズの部品（howto/kit.py）を使う。
参考元と同じく、晴れた空・芝生の地面・遠くの砂の丘。カメラは低い位置から見上げる画と、空からの画を切りかえる。
キャラクターは出さない。巨人は四角いブロック体の汎用の巨人（顔は点の目と線の口だけ、短パン）。兵士は作り方シリーズの汎用の人。
座標：z=上（m）。町の中心が原点。外壁（マリア）は半径 R。突出区は南（-y）に張り出す。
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
from mathutils import Vector  # noqa: E402

D2R = K.D2R
K.GRASS = ((0.21, 0.24, 0.07), (0.31, 0.31, 0.11))   # 参考元の芝生（くすんだオリーブ）
TL = Timeline(HERE)
SC = None
fr = K.fr


def campath(keys, nf, **kw):
    """作り方シリーズのカメラの道すじ＋カメラの通り道の近く（20m以内）の家を消す（カメラが家の中に入って真っ黒になるのを防ぐ）。"""
    c = K.campath(keys, nf, **kw)
    sc = bpy.context.scene
    pts = []
    for f in range(1, nf + 1, 3):
        sc.frame_set(f)
        pts.append(c.matrix_world.translation.copy())
    for o in [o for o in bpy.data.objects if o.parent is None and o.name[:1] == "h" and o.type == 'EMPTY' and o.name[1:2] in "0123456789d"]:
        p = o.location
        if any((p.x - q.x) ** 2 + (p.y - q.y) ** 2 < 400 and q.z < 16 for q in pts):
            for ch in list(o.children):
                bpy.data.objects.remove(ch)
            bpy.data.objects.remove(o)
    sc.frame_set(1)
    return c

R = 260.0            # 外壁（マリア）の半径
R2, R3 = 185.0, 115.0   # ローゼ、シーナ
WH, WT = 50.0, 10.0  # 壁の高さ・厚さ
DC = (0.0, -R)       # 突出区の中心
DR = 90.0            # 突出区の壁の半径
GATE = (0.0, -R - DR)      # 突出区の門（外の面の真ん中）
GATE_W, GATE_H = 15.0, 20.0
PART = {}
VWALK, VRUN = 0.3, 0.8   # 巨人の速さ（身長/秒）
KICK_X = float(os.environ.get('KICK_X', '-6.9'))   # 門を蹴る60mの巨人の位置（右足が門の真ん中に来る）
RF = 120.0           # 木の柵の半径


def lt(i):
    L = SC["lines"][i]
    return L["t"], L["t_end"]


# ---------- 材質 ----------
PH = os.path.join(HERE, "..", "assets", "polyhaven")
PH_FILES = {"sky.hdr": ("kloofendal_48d_partly_cloudy_puresky", "hdri", "4k", "hdr"),
            "castle_wall_varriation_diff.jpg": ("castle_wall_varriation", "Diffuse", "1k", "jpg"),
            "castle_wall_varriation_nor.jpg": ("castle_wall_varriation", "nor_gl", "1k", "jpg"),
            "castle_wall_varriation_rough.jpg": ("castle_wall_varriation", "Rough", "1k", "jpg")}


def ph_fetch():
    """Poly Haven（CC0）の空の写真と石壁の写真テクスチャ。無ければ取りに行く。"""
    import json
    import subprocess
    os.makedirs(PH, exist_ok=True)
    for fn, (asset, kind, res, fmt) in PH_FILES.items():
        p = os.path.join(PH, fn)
        if os.path.exists(p):
            continue
        f = json.loads(subprocess.run(["curl", "-sSL", "-m", "60", f"https://api.polyhaven.com/files/{asset}"], capture_output=True, text=True).stdout)
        subprocess.run(["curl", "-sSL", "-m", "600", "-o", p, f[kind][res][fmt]["url"]], check=True)


def stone_mat(name="stone", tile=2.2):
    """石を積んだ壁：Poly Haven の写真テクスチャ（castle_wall_varriation、CC0）。UV はメートル、tile m で1枚。"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    ph_fetch()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def img(fn, non_color=False):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(PH, fn), check_existing=True)
        if non_color:
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs["Vector"])
        return t
    d = img("castle_wall_varriation_diff.jpg")
    hs = nt.nodes.new("ShaderNodeHueSaturation")      # 緑がかりを消して、灰色と茶色の石に
    hs.inputs["Saturation"].default_value = 0.45
    hs.inputs["Value"].default_value = 1.15
    nt.links.new(d.outputs["Color"], hs.inputs["Color"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = 'RGBA'
    tint.blend_type = 'MULTIPLY'
    tint.inputs["Factor"].default_value = 1.0
    tint.inputs[7].default_value = (1.0, 0.93, 0.84, 1)
    nt.links.new(hs.outputs["Color"], tint.inputs[6])
    nt.links.new(tint.outputs[2], b.inputs["Base Color"])
    r = img("castle_wall_varriation_rough.jpg", True)
    nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    n = img("castle_wall_varriation_nor.jpg", True)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 1.0
    nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def sky_hdri(strength=0.9, rot=0.0):
    """空：Poly Haven の写真の空（kloofendal_48d_partly_cloudy_puresky、CC0）。"""
    ph_fetch()
    w = bpy.context.scene.world
    nt = w.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_WORLD':
            nt.nodes.remove(nd)
    out = next(nd for nd in nt.nodes if nd.type == 'OUTPUT_WORLD')
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(os.path.join(PH, "sky.hdr"), check_existing=True)
    nt.links.new(mp.outputs[0], env.inputs["Vector"])
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])


def M(key):
    tab = {
        "wood": lambda: K.noisy("wood", (0.33, 0.22, 0.12), 6.0, 0.3, 0.3, 0.9),
        "darkwood": lambda: K.noisy("darkwood", (0.16, 0.10, 0.06), 6.0, 0.3, 0.3, 0.9),
        "plaster": lambda: K.noisy("plaster", (0.80, 0.74, 0.62), 3.0, 0.15, 0.1, 0.9),
        "roof": lambda: K.noisy("roof", (0.55, 0.14, 0.07), 4.0, 0.25, 0.15, 0.8),
        "roof2": lambda: K.noisy("roof2", (0.45, 0.18, 0.09), 4.0, 0.25, 0.15, 0.8),
        "roof3": lambda: K.noisy("roof3", (0.36, 0.13, 0.08), 4.0, 0.25, 0.15, 0.8),
        "plaster2": lambda: K.noisy("plaster2", (0.86, 0.84, 0.78), 3.0, 0.12, 0.1, 0.9),
        "plaster3": lambda: K.noisy("plaster3", (0.78, 0.66, 0.48), 3.0, 0.15, 0.1, 0.9),
        "window": lambda: K.mat("window", (0.05, 0.06, 0.07), 0.25),
        "steel": lambda: K.mat("steel", (0.32, 0.32, 0.34), 0.3),
        "stakewood": lambda: K.noisy("stakewood", (0.52, 0.38, 0.22), 6.0, 0.3, 0.3, 0.9),
        "giant": lambda: K.noisy("giant_skin", (0.60, 0.36, 0.25), 3.0, 0.12, 0.05, 0.6),
        "giant2": lambda: K.noisy("giant_skin2", (0.50, 0.31, 0.22), 3.0, 0.12, 0.05, 0.6),
        "giant_big": lambda: K.noisy("giant_big", (0.46, 0.24, 0.17), 3.0, 0.12, 0.05, 0.6),
        "shorts": lambda: K.noisy("giant_shorts", (0.30, 0.26, 0.20), 6.0, 0.2, 0.1, 0.9),
        "hair": lambda: K.mat("giant_hair", (0.06, 0.045, 0.035), 0.7),
        "ink": lambda: K.mat("giant_ink", (0.02, 0.015, 0.012), 0.5),
        "rock": lambda: K.noisy("rock", (0.40, 0.38, 0.35), 0.4, 0.35, 0.6, 0.95),
        "iron": lambda: K.mat("iron", (0.05, 0.05, 0.055), 0.35, metallic=0.8) if False else K.mat("iron", (0.05, 0.05, 0.055), 0.35),
        "sand": lambda: K.noisy("sand", (0.62, 0.48, 0.30), 0.02, 0.2, 0.1, 0.95),
        "dirt": lambda: K.noisy("dirt", (0.42, 0.34, 0.22), 0.3, 0.25, 0.2, 0.95),
        "bar": lambda: K.glow("bar_white", (1, 1, 1), 2.5),
        "cave": lambda: K.mat("cave", (0.02, 0.018, 0.016), 0.9),
        "flash": lambda: K.glow("flash", (1.0, 0.75, 0.3), 30.0),
        "stone": stone_mat,
    }
    return tab[key]()


def box(size, loc, m, name="b", parent=None, rot=(0, 0, 0), shadow=True):
    return K.obj(K.box_mesh(*size), m, parent, loc, rot, name=name, shadow=shadow)


# ---------- 壁（輪の一部。UV はメートル） ----------
def wall_mesh(name, c, r, t, z0, z1, a0, a1, n=None):
    """中心 c、半径 r（厚さ t）の輪のうち、角度 a0〜a1（度、+x から左回り）、高さ z0〜z1。"""
    n = n or max(4, int(abs(a1 - a0) * r * D2R / 6.0))
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    ri, ro = r - t / 2, r + t / 2
    rings = []
    for k in range(n + 1):
        a = (a0 + (a1 - a0) * k / n) * D2R
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((c[0] + rr * ca, c[1] + rr * sa, zz)) for rr, zz in ((ro, z0), (ro, z1), (ri, z1), (ri, z0))])
    L = lambda k: (a0 + (a1 - a0) * k / n) * D2R * r  # noqa: E731
    for k in range(n):
        A, B = rings[k], rings[k + 1]
        for j, (p, q) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
            f = bm.faces.new((A[p], B[p], B[q], A[q]))
            for lp in f.loops:
                kk = k if lp.vert in A else k + 1
                idx = (A if lp.vert in A else B).index(lp.vert)
                vv = (z0, z1, z1, z0)[idx] if j != 1 else (0.0, 0.0, t, t)[idx] * 2
                lp[uv].uv = (L(kk), vv)
    for ring_, rev in ((rings[0], True), (rings[-1], False)):
        f = bm.faces.new(ring_[::-1] if rev else ring_)
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 0.7 + lp.vert.co.y * 0.7, lp.vert.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(None)
    o = K.obj(me, M("stone"), None, (0, 0, 0), name=name)
    return o


def ring_wall(name, c, r, h=WH, t=WT, gaps=(), a0=0.0, a1=360.0):
    """輪の壁。gaps = [(角度, 半分の幅の角度, すき間の上の高さ)]。すき間の上には まぐさ（上の石）を置く。"""
    parts = []
    cuts = sorted(gaps)
    a = a0
    for ga, hw, top in cuts:
        parts.append(wall_mesh(f"{name}_{len(parts)}", c, r, t, 0, h, a, ga - hw))
        if top < h:
            parts.append(wall_mesh(f"{name}_l{len(parts)}", c, r, t, top, h, ga - hw, ga + hw, 3))
        a = ga + hw
    parts.append(wall_mesh(f"{name}_{len(parts)}", c, r, t, 0, h, a, a1))
    root = K.empty((0, 0, 0), None, name)
    for p in parts:
        p.parent = root
    return root


def grow_z(o, f0, f1):
    """下から せり上がる（z の大きさ 0 → 1）。"""
    o.scale = (1, 1, 0.001)
    o.keyframe_insert("scale", frame=max(0, f0))
    for k in range(1, 9):
        u = k / 8
        o.scale = (1, 1, max(0.001, K.smooth(u)))
        o.keyframe_insert("scale", frame=f0 + (f1 - f0) * u)


def hbar(loc, h, name="hbar", face=0.0, f_on=1, f_full=None):
    """白い高さの物差し（縦の線と、上下の横線）。印 mk_<name> を真ん中の少し横に置く。"""
    root = K.empty(loc, None, name)
    root.rotation_euler = (0, 0, face * D2R)
    w = max(0.25, h * 0.012)
    box((w, w, h), (0, 0, h / 2), M("bar"), f"{name}_v", root, shadow=False)
    for z in (0.0, h):
        box((h * 0.12, w, w), (0, 0, z), M("bar"), f"{name}_h", root, shadow=False)
    K.marker(name, (-h * 0.09, 0, h * 0.5), root)
    if f_full:
        grow_z(root, f_on, f_full)
    elif f_on > 1:
        K.show(root, f_on)
    return root


# ---------- 町・柵・景色 ----------
def house_meshes():
    """家の形（1×1×1）：壁（窓と戸を少し出したもの）と、三角の屋根。窓は材料2番。"""
    if "house_body" in bpy.data.meshes:
        return bpy.data.meshes["house_body"], bpy.data.meshes["house_roof"], bpy.data.meshes["house_chim"]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)

    def quad(c, ax, w, h, mi):
        # 面 ax（'x' か 'y'）の外側に、幅 w・高さ h の四角（窓・戸）
        x, y, z = c
        if ax == 'y':
            q = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
        else:
            q = [(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]
        f = bm.faces.new([bm.verts.new(v) for v in q])
        f.material_index = mi
    e = 0.503
    for sy in (-1, 1):
        for zx in (-0.06, 0.24):
            for xx in (-0.3, 0.0, 0.3):
                if sy < 0 and zx < 0 and xx == 0.0:
                    quad((xx, sy * e, -0.18), 'y', 0.14, 0.42, 2)      # 戸
                    continue
                quad((xx, sy * e, zx), 'y', 0.1, 0.16, 1)
        for zx in (-0.06, 0.24):
            quad((0, sy * e, zx + 0.115), 'y', 0.92, 0.025, 2) if False else None
    for sx in (-1, 1):
        for zx in (-0.06, 0.24):
            for yy in (-0.2, 0.2):
                quad((sx * e, yy, zx), 'x', 0.14, 0.16, 1)
    for sy in (-1, 1):                                               # 2階の床の梁（木）
        quad((0, sy * 0.504, 0.10), 'y', 1.0, 0.035, 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:                                               # 外向きに（窓の四角は面の法線を外へ）
        c = f.calc_center_median()
        if f.normal.dot(c) < 0:
            f.normal_flip()
    body = bpy.data.meshes.new("house_body")
    bm.to_mesh(body)
    bm.free()
    for _ in range(3):
        body.materials.append(None)
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-0.58, -0.58, 0), (0.58, -0.58, 0), (0.58, 0.58, 0), (-0.58, 0.58, 0), (0, -0.58, 0.62), (0, 0.58, 0.62))]
    for f in ((0, 1, 4), (2, 3, 5), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    roof = bpy.data.meshes.new("house_roof")
    bm.to_mesh(roof)
    bm.free()
    roof.materials.append(None)
    chim = K.box_mesh(1.0, 1.0, 1.0).copy()
    chim.name = "house_chim"
    return body, roof, chim


PLASTERS = ("plaster", "plaster", "plaster2", "plaster3")
ROOFS = ("roof", "roof", "roof2", "roof3")


def house(x, y, rot, s=(8, 6, 6), name="h", roofm=None, f_on=None, wallm=None, chimney=False):
    body, roof, chim = house_meshes()
    root = K.empty((x, y, 0), None, name)
    root.rotation_euler = (0, 0, rot)
    b = K.obj(body, M(wallm or "plaster"), root, (0, 0, s[2] / 2), scale=(s[0], s[1], s[2]), name=f"{name}_b")
    b.material_slots[1].link = 'OBJECT'
    b.material_slots[1].material = M("window")
    b.material_slots[2].link = 'OBJECT'
    b.material_slots[2].material = M("darkwood")
    K.obj(roof, roofm or M("roof"), root, (0, 0, s[2]), scale=(s[0], s[1], s[1] * 0.9), name=f"{name}_r")
    if chimney:
        K.obj(chim, M("plaster2"), root, (s[0] * 0.25, s[1] * 0.18, s[2] + s[1] * 0.45), scale=(0.9, 0.9, 2.2), name=f"{name}_c")
    if f_on:
        K.show(root, f_on, pop=5)
    return root


def town(r_max, seed=1, n=420, r_min=0.0, keep=(), cond=None, c=(0.0, 0.0), full=False, step=14.0, avenues=True):
    """円の町：輪の通り（14m おき）に沿って家を並べ、放射状の大通り（8本）はあけておく。keep＝避ける半径（内側の壁）。"""
    rr = random.Random(seed)
    hs = []
    r = max(r_min, 14.0)
    i = 0
    while r < r_max and len(hs) < n:
        if not any(abs(r - k) < 11 for k in keep):
            circ = 2 * math.pi * r
            a = rr.uniform(0, 2 * math.pi)
            a_end = a + 2 * math.pi if full else 2 * math.pi      # full＝輪を一周ぜんぶ
            while a < a_end and len(hs) < n:
                w = rr.uniform(7, 10.5)
                da = (w + rr.uniform(1.2, 3.0)) / r
                ad = math.degrees(a) % 45
                if not avenues or min(ad, 45 - ad) * D2R * r > 7.0:          # 大通りの上はあける
                    x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
                    if not cond or cond(x, y):
                        s = (w, rr.uniform(6.0, 7.5), rr.uniform(5.5, 9.5))
                        hs.append(house(x, y, a + math.pi / 2, s, f"h{seed}_{i}", M(rr.choice(ROOFS)),
                                        wallm=rr.choice(PLASTERS), chimney=rr.random() < 0.35))
                        i += 1
                a += da
                _ = circ
        r += step
    return hs


def fence_ring(r=RF, h=6.0, name="fence"):
    """丸太を立て並べた木の柵。"""
    root = K.empty((0, 0, 0), None, name)
    n = int(2 * math.pi * r / 0.55)
    rr = random.Random(5)
    for k in range(n):
        a = 2 * math.pi * k / n
        hh = h + rr.uniform(-0.4, 0.3)
        o = K.obj(K.cyl_mesh(0.28, 0.24, 1.0, 8), M("wood"), root, (r * math.cos(a), r * math.sin(a), 0), name=f"{name}{k}")
        o.scale = (1, 1, hh)
    for z in (1.5, h - 1.2):                 # 横木（輪。円盤にするとカメラが中に入って真っ黒になる）
        o = wall_mesh(f"{name}_rail", (0, 0), r + 0.35, 0.3, z, z + 0.25, 0, 360, 240)
        o.material_slots[0].material = M("darkwood")
        o.parent = root
    return root


def scenery(seed=2):
    """地面・空・雲・遠くの砂の丘と木。"""
    sun = K.daylight(elev=48, az=205, strength=5.0, sky_strength=0.30, cam_sky=((0.06, 0.22, 0.62), (0.50, 0.66, 0.88)))
    sun.data.angle = 0.6 * D2R      # くっきりした影
    sun.data.energy = 4.0
    sky_hdri(0.9, 205 * D2R)
    K.ground(12000)
    rr = random.Random(seed)
    for k in range(9):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(1800, 3200)
        K.obj(K.ellip_mesh(rr.uniform(400, 800), rr.uniform(300, 600), rr.uniform(90, 200), 24, 12), M("sand"), None,
              (d * math.cos(a), d * math.sin(a), -20), (0, 0, a), name="dune")
    kinds = K.tree_kinds()
    _ = kinds
    for k in range(70):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(420, 1400)
        K.tree(d * math.cos(a), d * math.sin(a), rr.randrange(4, 8), rr.uniform(2.0, 3.2), rr.uniform(0, 6.28), name=f"tr{k}")


def world(district=False, inner=0, gate="closed", fence=False, wall=True, houses=True, seed=2):
    """場面に共通の景色。inner＝内側の壁の数（0〜2）。gate＝closed／broken／open（すき間のまま）。"""
    scenery(seed)
    o = {}
    if fence:
        o["fence"] = fence_ring()
        if houses:
            town(RF - 8, seed=1, n=200)
    if wall:
        o["wall"] = ring_wall("maria", (0, 0), R)
        if houses:
            town(R - 12, seed=3, n=1400, keep=(R2, R3))
    if inner >= 1:
        o["rose"] = ring_wall("rose", (0, 0), R2)
    if inner >= 2:
        o["sina"] = ring_wall("sina", (0, 0), R3)
    if district:
        hw = math.degrees(math.asin(GATE_W / 2 / DR))
        o["district"] = ring_wall("district", DC, DR, gaps=[(270.0, hw, GATE_H)], a0=180.0, a1=360.0)
        if houses:
            town(DR - 10, seed=7, n=60, cond=lambda x, y: y < -R - 10 and (x ** 2 + (y + R) ** 2) < (DR - 10) ** 2,
                 r_min=0) if False else district_town()
        if gate == "closed":
            o["door"] = box((GATE_W + 0.4, 2.0, GATE_H), (GATE[0], GATE[1] + 1.5, GATE_H / 2), M("darkwood"), "door")
    return o


def district_town(seed=7, n=160):
    """突出区の町：門からの大通り（|x|<34）はあける。"""
    return town(DR - 9, seed=seed, n=n, c=DC, full=True, step=11.0, avenues=False,
                cond=lambda x, y: y < -R - 9 and abs(x) >= 14 and (x ** 2 + (y + R) ** 2) < (DR - 9) ** 2)


# ---------- 巨人（四角いブロック体の汎用の巨人） ----------
class Giant(MH.HYGiant):
    """筋肉質の巨人（Gemini で描いた汎用の巨人の画像から、Colab の Hunyuan3D-2 で作った体。骨と重みは MakeHuman からうつす。../mh.py）。
    顔はふつうの人の顔、短い黒髪（特定のキャラクターに似せない）。動きは作り方シリーズの Person と同じ書き方。"""
    SKIN = {"giant": (0.56, 0.34, 0.25), "giant2": (0.47, 0.29, 0.21), "giant_big": (0.53, 0.32, 0.23)}   # 日焼けした肌（Gemini の分析値）

    def __init__(self, h=15.0, loc=(0, 0, 0), face=0.0, skin="giant", name="g", seed=0):
        super().__init__(h, loc, face, self.SKIN.get(skin, self.SKIN["giant"]), name, seed)
        if skin == "muscle":      # 60mの巨人：皮のない、筋肉がむき出しの体（人体模型ふう）。髪もなし
            self.body.material_slots[0].material = MH.muscle_mat(2.0)
            self.body.material_slots[1].material = MH.muscle_mat(2.0)

    def stand(self, f, **kw):
        base = dict(spine=0, neck=0, shL=0, shR=0, elL=8, elR=8, hipL=0, hipR=0, kneeL=0, kneeR=0, hz=0)
        base.update(kw)
        self.pose(f, **base)

    def walk(self, f0, f1, pts, run=False, step=2, phase=0.0, arms=None, face=None, keep="end"):
        """pts（地面の点）を f0〜f1 でたどる。歩幅は身長に合わせる。"""
        pts = [Vector(p) for p in pts]
        seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
        total = sum(seg) or 1e-6
        # 巨人はゆっくり：歩き 0.3 身長/秒（1歩 約1秒）、走り 0.8 身長/秒。速すぎる道は、終わりの点を残して手前を短くする。
        vmax = self.h * (VRUN if run else VWALK) * max(1, f1 - f0) / K.FPS
        if total > vmax:
            print(f"SLOW {self.h:.0f}m {'run' if run else 'walk'} {total:.1f}->{vmax:.1f}")
            cut = total - vmax
            if keep == "start":
                pts.reverse(); seg.reverse()
            while len(seg) > 1 and cut >= seg[0]:
                cut -= seg.pop(0)
                pts.pop(0)
            pts[0] = pts[0] + (pts[1] - pts[0]) * (cut / max(1e-6, seg[0]))
            seg[0] -= cut
            if keep == "start":
                pts.reverse(); seg.reverse()
            total = sum(seg)
        stride = self.h * (1.05 if run else 0.62)
        A = 30 if run else 18
        for f in list(range(f0, f1 + 1, step)) + [f1]:
            u = (f - f0) / max(1, f1 - f0)
            d = u * total
            i = 0
            while i < len(seg) - 1 and d > seg[i]:
                d -= seg[i]
                i += 1
            p = pts[i] + (pts[i + 1] - pts[i]) * (d / max(1e-6, seg[i]))
            dv = pts[i + 1] - pts[i]
            ph = 2 * math.pi * (u * total / stride) + phase
            s, c = math.sin(ph), math.cos(ph)
            kw = dict(hipL=A * s, hipR=-A * s, kneeL=-(6 + (60 if run else 30) * max(0, c)), kneeR=-(6 + (60 if run else 30) * max(0, -c)),
                      spine=-14 if run else -9, neck=10 if run else 6, hz=-0.015 * abs(s) - (0.02 if run else 0))   # 前かがみで、腰がドスンと上下
            if arms is None:
                kw.update(shL=-A * 0.9 * s, shR=A * 0.9 * s, elL=(55 if run else 20), elR=(55 if run else 20))
            else:
                kw.update(arms)
            self.pose(f, **kw)
            fc = face if face is not None else (math.degrees(math.atan2(-dv.x, dv.y)) if dv.length > 1e-6 else None)
            bounce = abs(s) * self.h * (0.015 if run else 0.006)
            self.place(f, (p.x, p.y, p.z + bounce), fc)

    def idle(self, f0, f1, loc, face, step=3, arms_up=False, seed=0):
        """その場でゆらゆら（ぼんやり立つ／壁に手をつく）。"""
        rr = random.Random(seed)
        ph = rr.uniform(0, 6.28)
        for f in list(range(f0, f1 + 1, step)) + [f1]:
            t = f / K.FPS + ph
            w = math.sin(t * 1.3)
            if arms_up:
                self.pose(f, shL=(150 + 12 * w, 10), shR=(150 - 12 * w, 10), elL=20, elR=20, spine=-6, neck=-20, hipL=6, hipR=-4,
                          kneeL=-6, kneeR=-4, hz=0)
            else:
                self.pose(f, shL=(6 * w, 6), shR=(-6 * w, 6), elL=12, elR=12, spine=-3 + 2 * w, neck=8 * math.sin(t * 0.7), hipL=0, hipR=0,
                          kneeL=0, kneeR=0, hz=0)
            self.place(f, loc, face + 6 * math.sin(t * 0.5))


def giants_around(n, center, r0, r1, seed=1, h=(8, 15), toward=None, name="ga"):
    rr = random.Random(seed)
    out = []
    for i in range(n):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(r0, r1)
        p = (center[0] + d * math.cos(a), center[1] + d * math.sin(a), 0)
        g = Giant(rr.uniform(*h), p, 0, "giant" if i % 2 else "giant2", f"{name}{i}", seed * 10 + i)
        out.append(g)
    return out


# ---------- 兵士・大砲・岩・檻 ----------
SOLDIER = dict(top=(0.14, 0.20, 0.33), bottom=(0.24, 0.24, 0.26), sleeves="long", shoes=(0.10, 0.07, 0.05))


def cannon(loc, face, tilt=-55.0, name="cn"):
    """壁の上の大砲：台（車輪つき）と、下を向く砲身。root を返す（砲身は .barrel）。"""
    root = K.empty(loc, None, name)
    root.rotation_euler = (0, 0, face * D2R)
    box((1.8, 2.6, 0.8), (0, 0, 0.6), M("darkwood"), f"{name}_base", root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.obj(K.cyl_mesh(0.45, 0.45, 0.2, 14), M("darkwood"), root, (sx * 1.0, sy * 0.8, 0.45), (0, 90 * D2R, 0), name=f"{name}_wh")
    for sx in (-1, 1):   # 壁の外の面より外へ乗り出す2本の腕。先の軸（耳）で砲身を支え、外向きから真下まで回せる
        box((0.3, 4.4, 0.5), (sx * 0.75, 2.7, 1.2), M("darkwood"), f"{name}_arm", root)
        box((0.3, 0.6, 1.6), (sx * 0.75, 0.9, 0.6), M("darkwood"), f"{name}_post", root)
        K.obj(K.cyl_mesh(0.22, 0.22, 0.5, 10), M("iron"), root, (sx * 0.55, 4.6, 1.2), (0, 90 * D2R, 0), name=f"{name}_pin")
    piv = K.empty((0, 4.6, 1.2), root, f"{name}_piv")
    piv.rotation_euler = (tilt * D2R, 0, 0)
    K.obj(K.cyl_mesh(0.45, 0.33, 5.6, 16), M("iron"), piv, (0, -1.0, 0), (-90 * D2R, 0, 0), name=f"{name}_barrel")
    K.obj(K.cyl_mesh(0.40, 0.40, 0.3, 16), M("iron"), piv, (0, 4.3, 0), (-90 * D2R, 0, 0), name=f"{name}_lip")
    K.obj(K.ellip_mesh(0.55, 0.6, 0.55), M("iron"), piv, (0, -1.0, 0), name=f"{name}_breech")
    K.marker(name, (0, 4.6, 0.0), piv)
    PART[(root.name, 'barrel')] = piv
    return root


def muzzle_flash(cn, f0, name="mf"):
    """撃った瞬間の光と けむり（砲口の先）。"""
    m = PART[(cn.name, 'barrel')]
    fl = K.obj(K.ellip_mesh(1.4, 2.2, 1.4), M("flash"), m, (0, 5.4, 0), name=f"{name}_fl", shadow=False)
    K.show(fl, f0, f0 + 4)
    wp = m.matrix_world.to_translation()
    _ = wp
    K.smoke_puffs((0, 0, 0), f0, n=6, seed=f0, col=(0.85, 0.85, 0.82), size=1.8, rise=2.0, life=40, spread=1.6, alpha=0.7,
                  name=f"{name}_sm") if False else None
    return fl


def smoke(loc, f0, n=10, size=4.0, seed=1, col=(0.62, 0.58, 0.52), life=50, rise=6.0, spread=6.0, name="dust"):
    """砂ぼこり：ふくらみながら薄くなる玉。"""
    return K.smoke_puffs(loc, f0, n=n, seed=seed, col=col, size=size, rise=rise, life=life, spread=spread, alpha=0.75, name=name)


def debris(loc, f0, n=26, seed=1, v=(0, 25, 12), spread=12.0, size=(1.2, 3.0), name="deb", m=None, ground=0.0):
    """飛び散る破片（板や石）。重さで落ちて地面で止まる。"""
    rr = random.Random(seed)
    for k in range(n):
        s = rr.uniform(*size)
        o = box((s, s * rr.uniform(0.3, 1.0), s * rr.uniform(0.3, 1.0)), loc, m or M("darkwood"), f"{name}{k}")
        vx = v[0] + rr.uniform(-spread, spread)
        vy = v[1] + rr.uniform(-spread * 0.4, spread * 0.6)
        vz = v[2] + rr.uniform(-spread * 0.3, spread * 0.8)
        p0 = (loc[0] + rr.uniform(-6, 6), loc[1] + rr.uniform(-1, 1), loc[2] + rr.uniform(-8, 8))
        wx, wy = rr.uniform(-8, 8), rr.uniform(-8, 8)
        K.show(o, f0)
        landed = None
        for f in range(f0, f0 + 90, 2):
            t = (f - f0) / K.FPS
            p = (p0[0] + vx * t, p0[1] + vy * t, p0[2] + vz * t - 9.8 * t * t)
            if p[2] < ground + s * 0.3:
                landed = landed or (p[0], p[1], ground + s * 0.3)
                p = landed
            else:
                o.rotation_euler = (wx * t, wy * t, 0)
            o.location = p
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)


def boulder(loc, r=11.0, name="rock"):
    """ゴツゴツした大岩：ゆがめた球に、大きな面の欠け（ボロノイ）と細かいでこぼこ。面は平らに（岩の割れ面）。"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    rr = random.Random(name)
    cuts = [Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized() for _ in range(16)]
    for v in bm.verts:
        d = v.co.normalized()
        k = 1.0
        for c in cuts:                      # 平らな割れ面：ある向きより外は切り落とす
            t = d.dot(c)
            if t > 0.8:
                k = min(k, 0.86 / t)
        k *= 1.0 + 0.05 * math.sin(d.x * 9.1 + 1.3) * math.sin(d.y * 7.7) * math.sin(d.z * 8.3 + 0.5)
        v.co = Vector((d.x * r * k, d.y * r * 0.95 * k, d.z * r * 0.85 * k))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(None)
    o = K.obj(me, M("rock"), None, loc, name=name)
    for pl in me.polygons:
        pl.use_smooth = False
    tx = bpy.data.textures.new(f"{name}_tx", 'VORONOI')
    tx.noise_scale = 0.35
    dm = o.modifiers.new("chips", 'DISPLACE')
    dm.texture = tx
    dm.texture_coords = 'LOCAL'
    dm.strength = 1.1
    dm.mid_level = 0.6
    return o


# ---------- 場面 ----------
# 参考元のカット割り（約27カット）に合わせる。lt(i) は台本 i 行目の、この場面の頭からの秒。
PINK = (1.0, 0.42, 0.52)


def outline_arc(c, r, a0, a1, f_on, z=WH + 0.6, width=1.6, name="pink"):
    """壁の上のふちを光るピンクの線でなぞる（参考元の「これが○○です」の強調）。"""
    n = max(12, int(abs(a1 - a0) / 3))
    pts = arc_pts(c, r, a0, a1, z, n)
    o = K.poly_curve(pts, width, K.glow(f"{name}_m", PINK, 4.0), name, cyclic=abs(a1 - a0) >= 359.9)
    K.show(o, f_on)
    return o


def arc_pts(c, r, a0, a1, z, n):
    return [(c[0] + r * math.cos((a0 + (a1 - a0) * k / n) * D2R), c[1] + r * math.sin((a0 + (a1 - a0) * k / n) * D2R), z) for k in range(n + 1)]


def on_ring(c, r, deg, z=0.0):
    a = deg * D2R
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def face_to(p, q):
    """p から q を向く face（0＝+y）。"""
    return math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))


def road(p0, p1, w=7.0, name="road"):
    """門へ向かう土の道。"""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = box((w, d.length, 0.1), tuple((p0 + p1) / 2 + Vector((0, 0, 0.05))), M("dirt"), name, rot=(0, 0, math.atan2(-d.x, d.y)))
    return o


def cling_giants(n, a0, a1, seed=11, h=(11, 15), name="gc"):
    rr = random.Random(seed)
    for i in range(n):
        ang = a0 + (a1 - a0) * (i + 0.5) / n + rr.uniform(-1.5, 1.5)
        p = on_ring(DC, DR + WT / 2 + 2.2, ang)
        g = Giant(rr.uniform(*h), p, face_to(p, DC), "giant" if i % 2 else "giant2", f"{name}{i}", seed * 10 + i)
        g.idle(1, SC["nf"], p, face_to(p, DC), arms_up=True, seed=i)


def s01_fence(nf):
    """木の柵で町を囲む：柵の内側の低い位置から、柵の向こうを歩く巨人 → 空から、柵に囲まれた町。"""
    world(fence=True, wall=False)
    a1, _ = lt(1)
    g = Giant(15.0, (6, -RF - 14, 0), 0, "giant", "g1", 1)
    g.walk(1, fr(a1), [(12, -RF - 16, 0), (-10, -RF - 10, 0)])
    rr = random.Random(3)
    for i in range(4):
        p0 = (rr.uniform(-200, 200), -RF - rr.uniform(120, 300), 0)
        q = (p0[0] * 0.6, -RF - 30, 0)
        gg = Giant(rr.uniform(9, 14), p0, 0, "giant2", f"g0{i}", 10 + i)
        gg.walk(1, nf, [p0, q])
    for o in [o for o in bpy.data.objects if o.parent is None and o.name.startswith("h1_")]:   # 柵までの見通しをあける
        if abs(o.location.x) < 30 and o.location.y < -RF + 45:
            for ch in list(o.children):
                bpy.data.objects.remove(ch)
            bpy.data.objects.remove(o)
    keys = [(0.0, (-3.0, -RF + 30, 3.0), (2, -RF - 14, 8.0), 24),
            (a1 - 0.15, (-1.5, -RF + 27, 3.4), (0, -RF - 14, 8.5), 24),
            (a1 - 0.1, (-120, -225, 22), (10, -95, 0), 26),
            (SC["dur"], (-110, -218, 21), (12, -92, 0), 26)]
    campath(keys, nf, shake=0.15, cuts=[a1 - 0.1])


def s02_jump(nf):
    """15mの巨人が歩いてきて、柵を一歩でまたぐ（横から追いかけるカメラ）。"""
    world(fence=True, wall=False)
    a3, _ = lt(3)
    H = 15.0
    g = Giant(H, (2, -RF - 30, 0), 0, "giant", "g1", 1)
    fa = max(20, fr(a3 - 0.7))            # 柵の前に着く
    fb = min(nf - 8, fa + 54)             # またぎ終わる（約1.8秒かけて ゆっくり）
    ya, yb = -RF - 4.5, -RF + 5.5
    y0 = ya - H * VWALK * (fa - 1) / K.FPS
    g.walk(1, fa, [(2, y0, 0), (2, ya, 0)])
    # またぐ：右足を高く上げて柵をこえ、体を前へ。つぎに左足を引き上げてこえる
    P = [(0.00, dict(hipL=-8, hipR=10, kneeL=-6, kneeR=-8, shL=(10, 8), shR=(-10, 8)), 0.0),
         (0.25, dict(hipL=-6, hipR=72, kneeL=-8, kneeR=-95, shL=(22, 10), shR=(-18, 10)), 0.15),
         (0.50, dict(hipL=-28, hipR=38, kneeL=-10, kneeR=-12, shL=(10, 10), shR=(-6, 10)), 0.50),
         (0.75, dict(hipL=62, hipR=-18, kneeL=-100, kneeR=-6, shL=(-18, 10), shR=(20, 10)), 0.80),
         (1.00, dict(hipL=14, hipR=-10, kneeL=-10, kneeR=-6, shL=(-8, 8), shR=(8, 8)), 1.0)]
    for u, kw, w in P:
        f = int(round(fa + (fb - fa) * u))
        g.pose(f, spine=-10, neck=6, elL=18, elR=18, hz=-0.01 if 0 < u < 1 else 0, **kw)
        g.place(f, (2, ya + (yb - ya) * w, 0), 0)
    g.walk(fb, nf, [(2, yb, 0), (2, yb + 40, 0)], keep="start")
    smoke((2, yb + 2, 0), fr(a3 + 0.4), n=6, size=3.0, seed=3, spread=8, rise=2)
    for o in [o for o in bpy.data.objects if o.parent is None and o.name.startswith("h1_")]:   # またぐあたりとカメラの間の家をどける
        if -45 < o.location.x < 14 and -RF - 5 < o.location.y < yb + 30:
            for ch in list(o.children):
                bpy.data.objects.remove(ch)
            bpy.data.objects.remove(o)
    T = SC["dur"]
    # カメラは柵の外（x=-40 で柵は y≈-113）。少し高め（足が柵をこえるのが見える）
    keys = [(0.0, (-38, y0 + 2, 8.5), (2, y0 + 8, 7), 26),
            ((fa - 1) / K.FPS, (-40, ya - 10, 9.0), (2, ya + 1, 6.5), 26),
            (T, (-40, -RF - 6, 9.5), (2, yb + 3, 6.5), 26)]
    campath(keys, nf, shake=0.08)


def s03_wall(nf):
    """高さ50mの石の壁が せり上がる。前を巨人が歩く。物差し 50m。"""
    world(wall=True)
    w = bpy.data.objects["maria"]
    grow_z(w, 1, fr(1.1))
    p0, p1 = (-40, -R - 22, 0), (-10, -R - 16, 0)
    g = Giant(15.0, p0, 0, "giant", "g1", 1)
    g.walk(1, nf, [p0, p1])
    hbar(on_ring((0, 0), R + WT / 2 + 1, 278), WH, "bar50", 0, fr(0.2), fr(1.2))
    keys = [(0.0, (-70, -R - 75, 2.0), (-10, -R, 14), 22), (SC["dur"], (-62, -R - 72, 2.5), (-4, -R, 20), 22)]
    campath(keys, nf, shake=0.08)


def s04_thick(nf):
    """壁の上を空からなめる：厚さ10mの物差しを壁の上に。内側に町。"""
    world(wall=True)
    p = on_ring((0, 0), R, 250, WH + 0.6)
    bar = K.empty(p, None, "bar10")
    bar.rotation_euler = (0, 0, 250 * D2R)
    box((WT, 0.35, 0.35), (0, 0, 0), M("bar"), "bar10_h", bar, shadow=False)
    for sx in (-1, 1):
        box((0.35, 0.35, 3.0), (sx * WT / 2, 0, 0), M("bar"), "bar10_v", bar, shadow=False)
    K.marker("bar10", (0, 0, 2.5), bar)
    K.show(bar, fr(0.2), pop=4)
    c0 = on_ring((0, 0), R + 40, 232, WH + 40)
    c1 = on_ring((0, 0), R + 34, 238, WH + 36)
    keys = [(0.0, c0, on_ring((0, 0), R - 20, 258, WH - 10), 24), (SC["dur"], c1, on_ring((0, 0), R - 20, 262, WH - 10), 24)]
    campath(keys, nf, shake=0.05)


def s05_x3(nf):
    """壁に手をつく巨人。物差し 15m と 50m（巨人の3倍以上）。"""
    world(wall=True)
    p = on_ring((0, 0), R + WT / 2 + 2.0, 270)
    g = Giant(15.0, p, face_to(p, (0, 0)), "giant", "g1", 1)
    g.idle(1, nf, p, face_to(p, (0, 0)), arms_up=True, seed=1)
    hbar((p[0] - 14, p[1] - 6, 0), 15.0, "bar15", 0, fr(0.15), fr(0.5))
    hbar((p[0] + 12, p[1] + 0.5, 0), WH, "bar50", 0)
    keys = [(0.0, (8, -R - 95, 3.0), (4, -R, 22), 24), (SC["dur"], (6, -R - 90, 3.3), (4, -R, 23), 24)]
    campath(keys, nf, shake=0.05)


def s06_ring(nf):
    """町をぐるりと囲む壁を空から。「1周 3200km」。"""
    world(wall=True)
    keys = [(0.0, (-200, -640, 380), (0, -60, 0), 24), (SC["dur"], (-230, -720, 440), (0, -40, 0), 24)]
    campath(keys, nf, shake=0.0)


def s07_watch(nf):
    """真上近くから：壁の上を歩く見張りの兵と、遠くの巨人（全部は見張れない）。"""
    world(wall=True)
    a = 270
    p0 = on_ring((0, 0), R - 1.5, a - 1.2, WH)
    p1 = on_ring((0, 0), R - 1.5, a + 0.3, WH)
    sd = K.Person(p0, 0, SOLDIER, 1.0, "watch", 1)
    sd.walk(1, nf, [p0, p1])
    gp = on_ring((0, 0), R + 60, a + 4)
    g = Giant(12.0, gp, 60, "giant2", "gw", 3)
    g.walk(1, nf, [gp, on_ring((0, 0), R + 60, a + 6)])
    keys = [(0.0, on_ring((0, 0), R - 14, a - 1.0, WH + 14), on_ring((0, 0), R + 30, a + 1.0, 0), 24),
            (SC["dur"], on_ring((0, 0), R - 14, a - 0.6, WH + 14), on_ring((0, 0), R + 30, a + 1.4, 0), 24)]
    campath(keys, nf, shake=0.03)


def s08_district(nf):
    """門のところを外へ張り出す（突出区の壁がせり上がり、家が建つ）。"""
    o = world(wall=True, district=True)
    a12, _ = lt(12)
    grow_z(o["district"], fr(0.25), fr(1.5))
    if o.get("door"):
        K.show(o["door"], fr(1.5))
    for ob in [x for x in bpy.data.objects if x.name.startswith("h7_") and x.parent is None]:
        K.show(ob, fr(a12 + random.Random(ob.name).uniform(0, 0.5)), pop=5)
    keys = [(0.0, (-95, -470, 330), (0, -R - 52, 0), 26), (SC["dur"], (-85, -460, 318), (0, -R - 54, 0), 26)]   # 上から：突出区の中の町が見える
    campath(keys, nf, shake=0.0)


def s09_gather(nf):
    """巨人は人の多いほうへ来る：低い位置から、門のある突出区へ歩いていく巨人たち（うしろ姿）。"""
    world(wall=True, district=True)
    road((0, GATE[1] - 400, 0), (0, GATE[1], 0))
    rr = random.Random(9)
    for i in range(14):
        x = rr.uniform(-60, 60)
        y = GATE[1] - rr.uniform(25, 120)
        p0 = (x, y, 0)
        q = (x * 0.4, GATE[1] - 22 - rr.uniform(0, 10), 0)
        g = Giant(rr.uniform(9, 15), p0, 0, "giant" if i % 2 else "giant2", f"gg{i}", 60 + i)
        g.walk(1, nf, [p0, q], phase=rr.uniform(0, 6), keep="start")   # 野原に散らばって、ゆっくり門へ
    keys = [(0.0, (-14, GATE[1] - 150, 3.0), (0, GATE[1], 16), 24), (SC["dur"], (-12, GATE[1] - 140, 3.4), (0, GATE[1], 16), 24)]
    campath(keys, nf, shake=0.08)


def s10_label(nf):
    """これが突出区：少し上から、ピンクの線で突出区の壁のふちをなぞる。"""
    world(wall=True, district=True)
    road((0, GATE[1] - 400, 0), (0, GATE[1], 0))
    outline_arc(DC, DR, 180, 360, 1)
    rr = random.Random(10)
    for i in range(6):
        p0 = (rr.uniform(-60, 60), GATE[1] - rr.uniform(30, 120), 0)
        g = Giant(rr.uniform(9, 14), p0, 0, "giant" if i % 2 else "giant2", f"gl{i}", 70 + i)
        g.walk(1, nf, [p0, (p0[0] * 0.5, p0[1] + 12, 0)])
    keys = [(0.0, (-30, GATE[1] - 115, 235), (0, -R - 58, 0), 24), (SC["dur"], (-27, GATE[1] - 110, 230), (0, -R - 58, 0), 24)]   # 外から見おろす：壁の中の家並みも映す
    campath(keys, nf, shake=0.03)


def s11_cling(nf):
    """集まった巨人が壁の真下にはりつく（壁ぞいに低く見上げる）。"""
    world(wall=True, district=True)
    cling_giants(7, 236, 290)
    c = on_ring(DC, DR + 48, 230, 2.0)
    keys = [(0.0, c, on_ring(DC, DR, 268, 26), 20), (SC["dur"], on_ring(DC, DR + 46, 232, 2.4), on_ring(DC, DR, 270, 28), 20)]
    campath(keys, nf, shake=0.06)


def cannons_on_wall(f_pop=None, name="cn", f_tilt=None):
    """壁のふちに大砲を並べる。f_tilt があれば、はじめは外へ水平に突き出し、そこから真下へ向ける。"""
    cns = []
    for k, ang in enumerate(range(232, 310, 7)):
        p = on_ring(DC, DR + 1.6, ang, WH + 0.3)
        cn = cannon(p, ang - 90, 0 if f_tilt else -90, f"{name}{k}")   # 砲身は壁の外を向く（腕の先の軸は外の面より約1.2m外）
        if f_pop:
            K.show(cn, f_pop + 3 * k, pop=4)
        if f_tilt:
            pv = PART[(cn.name, 'barrel')]
            pv.keyframe_insert("rotation_euler", frame=f_tilt + 2 * k)
            pv.rotation_euler = (-90 * D2R, 0, 0)
            pv.keyframe_insert("rotation_euler", frame=f_tilt + 2 * k + 18)
        cns.append(cn)
    return cns


def rails(f_on=None):
    out = []
    for dr in (DR + 0.8, DR + 2.4):
        o = wall_mesh(f"rail{dr}", DC, dr, 0.35, WH, WH + 0.35, 200, 340)
        o.material_slots[0].material = M("iron")
        if f_on:
            grow_arc = o
            K.show(grow_arc, f_on)
        out.append(o)
    for k in range(70):
        ang = 200 + 2 * k
        sl = box((0.5, 3.0, 0.2), on_ring(DC, DR + 1.6, ang, WH + 0.1), M("darkwood"), f"sleeper{k}", rot=(0, 0, (ang - 90) * D2R + math.pi / 2))
        if f_on:
            K.show(sl, f_on + k // 6)
    return out


def s12_rail(nf):
    """壁の上にレールをしき、真下を向く大砲を並べる。"""
    world(wall=True, district=True)
    a19, _ = lt(19)
    rails(fr(0.3))
    cannons_on_wall(fr(a19 + 0.1), f_tilt=fr(a19 + 0.6))
    cling_giants(6, 240, 290, seed=12)
    for k in range(3):
        p = on_ring(DC, DR - 2.5, 248 + 10 * k, WH)
        sp = K.Person(p, 248 + 10 * k - 90, SOLDIER, 1.0, f"sd{k}", k)
        sp.stand(1)
    c0 = on_ring(DC, DR + 1.5, 226, WH + 4)
    c1 = on_ring(DC, DR + 18, 226, WH + 18)
    keys = [(0.0, c0, on_ring(DC, DR + 2, 250, WH + 1), 22),
            (a19 - 0.2, c0, on_ring(DC, DR + 2, 252, WH + 1), 22),
            (a19 - 0.15, c1, on_ring(DC, DR + 6, 262, WH - 20), 24),
            (SC["dur"], on_ring(DC, DR + 19, 227, WH + 19), on_ring(DC, DR + 6, 263, WH - 20), 24)]
    campath(keys, nf, shake=0.05, cuts=[a19 - 0.15])


def s13_fire(nf):
    """真上から：大砲が真下の巨人へ撃つ（光と白いけむり）。"""
    world(wall=True, district=True)
    rails()
    cns = cannons_on_wall()
    cling_giants(6, 240, 290, seed=13)
    fire = cns[5]
    muzzle_flash(fire, fr(0.25))
    tip = on_ring(DC, DR + 6.4, 267, WH - 6.5)
    smoke(tip, fr(0.25), n=8, size=2.5, seed=5, col=(0.92, 0.92, 0.9), spread=3, rise=-1.0, life=40)
    smoke(on_ring(DC, DR + 7, 267, 14), fr(0.5), n=6, size=3.0, seed=6, col=(0.85, 0.85, 0.82), spread=3, rise=2, life=30)
    c = on_ring(DC, DR + 1, 265, WH + 14)
    keys = [(0.0, c, on_ring(DC, DR + 10, 267, 0), 22), (SC["dur"], on_ring(DC, DR + 1, 265.5, WH + 13.5), on_ring(DC, DR + 10, 267.3, 0), 22)]
    campath(keys, nf, shake=0.05)


def s14_peek(nf):
    """壁より大きい：壁のむこうから頭がのぞく → 外から 60m と 50m の物差しでくらべる。"""
    world(wall=True, district=True)
    a22, _ = lt(22)
    gp = (-50, -260 - math.sqrt(112 ** 2 - 50 ** 2), 0)   # 壁の外 約12m
    fc = face_to(gp, DC)
    g = Giant(60.0, gp, fc, "muscle", "gb", 9)
    g.idle(1, fr(lt(22)[0] - 0.1), gp, fc, seed=2)
    g.walk(fr(lt(22)[0] - 0.08), nf, [(gp[0] - 30, gp[1] - 10, 0), (gp[0] - 18, gp[1] - 4, 0)])
    hbar((gp[0] - 24, gp[1] - 6, 0), 60.0, "bar60", 0, fr(a22), fr(a22 + 0.4))
    hbar((34, GATE[1] + 6, 0), WH, "bar50", 0, fr(a22 + 0.15), fr(a22 + 0.5))
    cut = a22 - 0.08
    keys = [(0.0, (-30, -272, 38), (-48, gp[1], 52), 26),
            (cut - 0.01, (-30, -274, 38.5), (-48, gp[1], 53), 26),
            (cut, (-120, GATE[1] - 230, 3), (-6, GATE[1], 30), 24),
            (SC["dur"], (-112, GATE[1] - 222, 3.5), (-6, GATE[1], 30), 24)]
    campath(keys, nf, shake=0.08, cuts=[cut])


def s15_kick(nf):
    """門の内側から：60mの巨人の足が門を蹴り破り、石と板が飛んでくる。"""
    o = world(wall=True, district=True)
    g = Giant(60.0, (KICK_X, GATE[1] - 25, 0), 0, "muscle", "gb", 9)
    fk = fr(0.25)
    g.pose(1, hipR=-25, kneeR=-35, hipL=0, kneeL=-4, spine=4)
    g.pose(fk, hipR=46, kneeR=-4, hipL=-4, kneeL=-8, spine=-8)
    g.pose(nf, hipR=48, kneeR=-2, hipL=-5, kneeL=-8, spine=-10)
    gx = KICK_X
    g.place(1, (gx, GATE[1] - 25, 0), 0)        # 足先だけが門に入る（すねが門の上の壁にめりこまない）
    g.place(fk, (gx, GATE[1] - 20, 0), 0)
    g.place(nf, (gx, GATE[1] - 19.5, 0), 0)
    K.show(o["door"], 1, fk)
    debris((GATE[0], GATE[1] + 1, GATE_H / 2), fk, n=14, seed=5, v=(0, 26, 6), spread=16)     # 板は左右へ散る（足が見えるように少なめ）
    debris((GATE[0], GATE[1] + 1, GATE_H + 3), fk, n=6, seed=6, v=(0, 20, 3), spread=14, m=M("stone"), size=(1.2, 2.5))
    smoke((GATE[0], GATE[1] + 5, 4), fk, n=10, size=7.0, seed=7, spread=12, rise=6)
    keys = [(0.0, (8, GATE[1] + 55, 6), (0, GATE[1], 12), 22), (SC["dur"], (9, GATE[1] + 62, 6.5), (0, GATE[1], 13), 22)]
    campath(keys, nf, shake=0.3)


def topdown(nf, k0=(0, -430, 960), k1=(0, -380, 990)):
    keys = [(0.0, k0, (0, -60, 0), 30), (SC["dur"], k1, (0, -50, 0), 30)]
    campath(keys, nf, shake=0.0)
    bpy.context.scene.camera.data.clip_start = 2.0


def s16_triple(nf):
    """真上から：壁を3重に（ローゼ、シーナがせり上がる）。"""
    o = world(wall=True, district=True, inner=2, gate="broken")
    grow_z(o["rose"], fr(0.05), fr(0.6))
    grow_z(o["sina"], fr(0.45), fr(1.0))
    topdown(nf)


def s17_inside(nf):
    """1枚破られても次の壁で止める：町の家ごしに、ローゼの壁の前で止まる巨人たち。"""
    world(wall=True, district=True, inner=2, gate="broken")
    rr = random.Random(17)
    for i in range(6):
        ang = 262 + 3.5 * i + rr.uniform(-1, 1)
        p = on_ring((0, 0), R2 + WT / 2 + 3 + rr.uniform(0, 6), ang)
        g = Giant(rr.uniform(10, 14), p, face_to(p, (0, 0)) + rr.uniform(-30, 30), "giant" if i % 2 else "giant2", f"gi{i}", 120 + i)
        g.idle(1, nf, p, face_to(p, (0, 0)) + rr.uniform(-30, 30), seed=i)
    c = on_ring((0, 0), R2 + 70, 266, 14)
    keys = [(0.0, c, on_ring((0, 0), R2, 272, 22), 24), (SC["dur"], on_ring((0, 0), R2 + 66, 267, 15), on_ring((0, 0), R2, 272, 23), 24)]
    campath(keys, nf, shake=0.05)


def s18_names(nf):
    """真上から：外からマリア、ローゼ、シーナ（ピンクの線で順に強調）。"""
    world(wall=True, district=True, inner=2, gate="broken")
    a27, _ = lt(27)
    outline_arc((0, 0), R, 0, 360, fr(a27 + 0.35), z=WH + 1, width=3.0, name="pm")
    outline_arc((0, 0), R2, 0, 360, fr(a27 + 0.85), z=WH + 1, width=3.0, name="pr")
    outline_arc((0, 0), R3, 0, 360, fr(a27 + 1.3), z=WH + 1, width=3.0, name="ps")
    K.marker("maria", (0, -R - 22, WH), None)
    K.marker("rose", (0, -R2 - 20, WH), None)
    K.marker("sina", (0, -R3 - 20, WH), None)
    topdown(nf, (0, -380, 990), (0, -350, 1010))


def s19_rush(nf):
    """破られた門から、巨人が次々と入ってくる（突出区の中から門を見る）。"""
    world(wall=True, district=True, gate="broken")
    rr = random.Random(13)
    for i in range(5):
        x0 = rr.uniform(-3, 3)
        p0 = (x0, GATE[1] - 6 - 13 * i, 0)          # ゆっくりなので、門のすぐ外から順に入ってくる
        p1 = (x0 + rr.uniform(-25, 25), GATE[1] + 80 - 8 * i, 0)
        g = Giant(rr.uniform(9, 13), p0, 0, "giant" if i % 2 else "giant2", f"gr{i}", 90 + i)
        g.walk(1, nf, [p0, (x0, GATE[1] + 2, 0), p1], run=(i % 2 == 0), keep="start")
    debris((GATE[0], GATE[1] + 4, 1.0), 1, n=18, seed=8, v=(0, 0.1, 0), spread=0.1, size=(1.5, 3.5))
    cam = (22, GATE[1] + 60, 5)
    keys = [(0.0, cam, (0, GATE[1], 11), 22), (SC["dur"], (24, GATE[1] + 66, 6), (0, GATE[1], 11), 22)]
    campath(keys, nf, shake=0.1)


def s20_rock(nf):
    """大岩を運んで門の穴をふさぐ（内側から ごろごろ転がして はめこむ）。"""
    world(wall=True, district=True, gate="broken")
    a31, _ = lt(31)
    r = 10.5
    P0, P1 = Vector((10, GATE[1] + 26, r * 0.9)), Vector((0, GATE[1] + 3.5, r * 0.9))
    rk = boulder(tuple(P0))
    f1 = fr(a31 + 0.6)
    # 15m の巨人がうしろから両手で押して、門の穴へはめこむ（前かがみ、腕を前へのばして ふんばる）
    dv = (P1 - P0).normalized()
    back = r + 4.0
    g0 = (P0.x - dv.x * back, P0.y - dv.y * back, 0)
    g1 = (P1.x - dv.x * back, P1.y - dv.y * back, 0)
    gp = Giant(15.0, g0, face_to(g0, g1), "giant", "gpush", 31)
    MH.add_long_hair(gp, 3)      # 押す巨人は肩までの長い黒髪
    gp.walk(1, f1, [g0, g1], run=True, arms=dict(shL=(78, 12), shR=(78, 12), elL=28, elR=28))
    for f in range(1, f1 + 1, 2):   # 押す前かがみ（walk の上から背中と首だけ深く）
        gp.pose(f, spine=-28, neck=22)
    gp.stand(f1 + 3, shL=(70, 14), shR=(70, 14), elL=35, elR=35, spine=-22, neck=18, hipL=-12, hipR=20, kneeL=-20, kneeR=-8)
    gp.place(f1 + 3, g1, face_to(g0, g1))
    gp.stand(nf, shL=(68, 14), shR=(68, 14), elL=38, elR=38, spine=-20, neck=16, hipL=-12, hipR=20, kneeL=-20, kneeR=-8)
    for f in range(1, f1 + 1, 2):
        u = K.smooth((f - 1) / (f1 - 1))
        u = (f - 1) / (f1 - 1)
        p = P0.lerp(P1, u)
        rk.location = p
        rk.rotation_euler = (-(p.y - GATE[1]) / r * 0.5, (p.x / r) * 0.8, 0)
        rk.keyframe_insert("location", frame=f)
        rk.keyframe_insert("rotation_euler", frame=f)
    smoke((0, GATE[1] + 8, 2), f1, n=12, size=6.0, seed=9, spread=14, rise=4)
    debris((GATE[0], GATE[1] + 4, 1.0), 1, n=12, seed=8, v=(0, 0.1, 0), spread=0.1, size=(1.5, 3.5))
    for ob in [x for x in bpy.data.objects if x.name.startswith("h7_") and x.parent is None]:   # 押す巨人が見えるよう手前の家をどける
        if -20 < ob.location.x < 60 and ob.location.y < GATE[1] + 60:
            bpy.data.objects.remove(ob, do_unlink=True)
    keys = [(0.0, (44, GATE[1] + 44, 7), (6, GATE[1] + 20, 10), 24),
            (a31, (38, GATE[1] + 36, 7.5), (2, GATE[1] + 9, 10), 24),
            (SC["dur"], (36, GATE[1] + 34, 7.5), (1, GATE[1] + 8, 10), 24)]
    campath(keys, nf, shake=0.08)


def s21_trap(nf):
    """門の上から見下ろす：門へ続く道と、うろつく巨人たち（門は開けられない）。"""
    world(wall=True, district=True, gate="broken")
    boulder((0, GATE[1] + 3.5, 10.5 * 0.9))
    road((0, GATE[1] - 400, 0), (0, GATE[1], 0))
    rr = random.Random(17)
    for i in range(9):
        p = (rr.uniform(-45, 45), GATE[1] - rr.uniform(20, 150), 0)
        q = (p[0] + rr.uniform(-15, 15), p[1] + rr.uniform(-15, 25), 0)
        g = Giant(rr.uniform(7, 13), p, 0, "giant" if i % 2 else "giant2", f"gt{i}", 100 + i)
        g.walk(1, nf, [p, q])
    keys = [(0.0, (6, GATE[1] + 2, WH + 14), (0, GATE[1] - 110, 0), 22), (SC["dur"], (4, GATE[1], WH + 16), (0, GATE[1] - 115, 0), 22)]
    campath(keys, nf, shake=0.04)


def cage(c, w=26.0, d=30.0, h=30.0, name="cage", f_grow=None):
    """門の外の檻：丸太の柱と横木。奥（門の前）に、おとりの人が入る小さな鉄の部屋。上に落とす槌（四角い大きな重り）。"""
    root = K.empty(c, None, name)
    parts = []
    for sx in (-1, 1):
        for k in range(int(d / 3.0) + 1):
            parts.append(K.obj(K.cyl_mesh(0.55, 0.5, h, 10), M("wood"), root, (sx * w / 2, -d / 2 + 3.0 * k, 0), name=f"{name}_ps"))
    for z in (h * 0.35, h * 0.7, h):
        for sx in (-1, 1):
            parts.append(box((1.0, d + 1.2, 1.0), (sx * w / 2, 0, z), M("darkwood"), f"{name}_rs", root))
    for yy in (-d / 2, d / 2 - 2):
        parts.append(box((w + 1.2, 1.4, 1.4), (0, yy, h), M("darkwood"), f"{name}_beam", root))
    booth = K.empty((0, d / 2 - 4, 0), root, f"{name}_booth")
    box((8.0, 5.0, 0.6), (0, 0, 0.3), M("iron"), f"{name}_bf", booth)
    box((8.0, 5.0, 0.6), (0, 0, 4.6), M("iron"), f"{name}_bt", booth)
    for k in range(9):
        K.obj(K.cyl_mesh(0.12, 0.12, 4.2, 6), M("iron"), booth, (-4 + k, -2.5, 0.5), name=f"{name}_bb")
    for sx in (-1, 1):
        for k in range(5):
            K.obj(K.cyl_mesh(0.12, 0.12, 4.2, 6), M("iron"), booth, (sx * 4, -2.5 + 1.25 * k, 0.5), name=f"{name}_bs")
    ham = K.empty((0, 2.0, h + 4), root, f"{name}_ham")      # 杭の束（先は鉄のとがり）。上に重り
    for k, (sx, sy) in enumerate(((0, 0), (-2.8, 1.3), (2.8, 1.3), (-1.5, -2.5), (1.5, -2.5))):
        L = 15.0 if k == 0 else 12.5
        z0 = 8.0 - L
        K.obj(K.cyl_mesh(1.3, 1.3, L, 16), M("stakewood"), ham, (sx, sy, z0), name=f"{name}_stake")
        K.obj(K.cyl_mesh(0.03, 1.32, 4.5, 16), M("steel"), ham, (sx, sy, z0 - 4.5), name=f"{name}_tip")
    for z in (1.0, 5.0):
        K.obj(K.cyl_mesh(4.5, 4.5, 0.7, 28), M("iron"), ham, (0, 0, z), name=f"{name}_band")
    box((10.0, 10.0, 3.0), (0, 0, 9.5), M("iron"), f"{name}_weight", ham)
    for sx in (-1, 1):
        K.obj(K.cyl_mesh(0.18, 0.18, 9.0, 6), M("iron"), ham, (sx * 3.5, 0, 11), name=f"{name}_rope")
    PART[(root.name, 'hammer')] = ham
    PART[(root.name, 'booth')] = booth
    if f_grow:
        grow_z(root, f_grow[0], f_grow[1])
    return root


def s22_cage(nf):
    """門の外に檻を作り（下から組み上がる）、人をおとりにする（奥の鉄の部屋に人）。"""
    world(wall=True, district=True, gate="broken")
    boulder((0, GATE[1] + 3.5, 10.5 * 0.9))
    road((0, GATE[1] - 400, 0), (0, GATE[1], 0))
    a35, _ = lt(35)
    cg = cage((0, GATE[1] - 17, 0), f_grow=(fr(0.2), fr(1.1)))
    sp = K.Person((0, GATE[1] - 17 + 11, 0.6), 180, SOLDIER, 1.0, "bait", 5)
    sp.stand(1)
    sp.wave(fr(a35), nf, "R")
    K.show(sp.root, fr(a35))
    _ = cg
    keys = [(0.0, (-80, GATE[1] - 95, 18), (0, GATE[1] - 15, 14), 24),
            (a35 - 0.1, (-70, GATE[1] - 88, 16), (0, GATE[1] - 12, 12), 24),
            (a35, (-5, GATE[1] - 24, 3.0), (0, GATE[1] - 6, 1.8), 26),
            (SC["dur"], (-4.5, GATE[1] - 22, 2.8), (0, GATE[1] - 6, 1.8), 26)]
    campath(keys, nf, shake=0.05, cuts=[a35])


def s23_lure(nf):
    """おとりの部屋の中から、格子ごしに：巨人が檻に入ってくる。"""
    world(wall=True, district=True, gate="broken")
    boulder((0, GATE[1] + 3.5, 10.5 * 0.9))
    cage((0, GATE[1] - 17, 0))
    g = Giant(14.0, (3, GATE[1] - 60, 0), 0, "giant2", "gz", 7)
    g.walk(1, nf, [(3, GATE[1] - 58, 0), (1, GATE[1] - 30, 0)])
    keys = [(0.0, (0.5, GATE[1] - 4.2, 2.2), (2, GATE[1] - 40, 10), 20), (SC["dur"], (0.4, GATE[1] - 4.4, 2.3), (1, GATE[1] - 40, 11), 20)]
    campath(keys, nf, shake=0.04)


def s24_hammer(nf):
    """真上から巨大な槌（重り）を落とす：檻の外、横から。巨人はひざをつく。"""
    world(wall=True, district=True, gate="broken")
    boulder((0, GATE[1] + 3.5, 10.5 * 0.9))
    cg = cage((0, GATE[1] - 17, 0))
    a38, _ = lt(38)
    gp = (1, GATE[1] - 20, 0)
    g = Giant(14.0, gp, 0, "giant2", "gz", 7)
    g.idle(1, fr(a38 + 0.25), gp, 0, seed=3)
    hm = PART[(cg.name, 'hammer')]
    f0, f1 = fr(a38), fr(a38 + 0.3)
    hm.keyframe_insert("location", frame=f0)
    hm.location = (0, -3.0, 19.5)   # 杭の先がひざをついた巨人のうなじ（約8m）に届く
    hm.keyframe_insert("location", frame=f1)
    g.pose(f1 + 4, hipL=80, hipR=80, kneeL=-110, kneeR=-110, spine=-35, neck=-25, shL=(20, 30), shR=(20, 30), elL=40, elR=40, hz=-0.17)
    smoke((0, GATE[1] - 20, 1), f1, n=10, size=5.0, seed=21, spread=10, rise=3)
    keys = [(0.0, (-30, GATE[1] - 44, 40), (0, GATE[1] - 17, 22), 28), (SC["dur"], (-31, GATE[1] - 45, 34), (0, GATE[1] - 18, 12), 28)]   # 檻の上から：杭の束が落ちるのが見える
    campath(keys, nf, shake=0.08)


def s25_label(nf):
    """これが巨人駆逐装置：檻の全体を斜めから。"""
    world(wall=True, district=True, gate="broken")
    boulder((0, GATE[1] + 3.5, 10.5 * 0.9))
    road((0, GATE[1] - 400, 0), (0, GATE[1], 0))
    cg = cage((0, GATE[1] - 17, 0))
    PART[(cg.name, 'hammer')].location = (0, -3.0, 11.0)
    g = Giant(14.0, (1, GATE[1] - 20, 0), 0, "giant2", "gz", 7)
    g.stand(1, hipL=80, hipR=80, kneeL=-110, kneeR=-110, spine=-35, neck=-25, shL=(20, 30), shR=(20, 30), elL=40, elR=40, hz=-0.17)
    keys = [(0.0, (-70, GATE[1] - 85, 20), (0, GATE[1] - 15, 16), 24), (SC["dur"], (-66, GATE[1] - 82, 19), (0, GATE[1] - 15, 16), 24)]
    campath(keys, nf, shake=0.03)


def s26_final(nf):
    """真上から：完成した3重の壁（突出区・大砲・檻つき）。"""
    world(wall=True, district=True, inner=2, gate="broken")
    boulder((0, GATE[1] + 3.5, 10.5 * 0.9))
    cannons_on_wall()
    cage((0, GATE[1] - 17, 0))
    topdown(nf, (0, -420, 980), (0, -380, 1000))


def s27_face(nf):
    """壁の表面を正面から：ひびが入り、石の板が はがれ落ちて、中に巨人の顔。"""
    world(wall=False, district=False, houses=False)
    ring_wall("maria", (0, 0), R, gaps=[(20.0, math.degrees(math.asin(29.5 / R)), WH)])   # 顔の面をはめる所だけ あける
    a42, _ = lt(42)
    a43, _ = lt(43)
    ang = 20 * D2R
    n = Vector((math.cos(ang), math.sin(ang), 0))
    tng = Vector((-math.sin(ang), math.cos(ang), 0))
    base = n * (R + WT / 2 + 0.05)
    zc = 26.0
    fw = K.empty(tuple(base + Vector((0, 0, zc))), None, "facewall")
    fw.rotation_euler = (0, 0, ang - 90 * D2R)   # +y が外向き
    hw, hh = 8.0, 6.0
    st = M("stone")
    box((60, 1.0, zc - hh), (0, 0.5, -(zc - hh) / 2 - hh), st, "fw_b", fw)
    box((60, 1.0, WH - zc - hh), (0, 0.5, hh + (WH - zc - hh) / 2), st, "fw_t", fw)
    for sx in (-1, 1):
        box((30 - hw, 1.0, 2 * hh), (sx * (hw + (30 - hw) / 2), 0.5, 0), st, "fw_s", fw)
    box((2 * hw, 2.0, 2 * hh), (0, -16.0, 0), M("cave"), "fw_cave", fw)        # 穴の奥（暗い）
    for sx in (-1, 1):                                                           # 穴の内側の側面
        box((1.0, 15.0, 2 * hh), (sx * (hw + 0.5), -7.5, 0), M("cave"), "fw_in", fw)
    for sz in (-1, 1):
        box((2 * hw + 2, 15.0, 1.0), (0, -7.5, sz * (hh + 0.5)), M("cave"), "fw_in", fw)
    # 壁の中の巨人（なめらかな体の 60m 級）：顔が穴の中にくるように置く
    hd = 0.934 * 60.0
    gpos = base + Vector((0, 0, zc - hd)) - n * 8.0
    g = Giant(60.0, tuple(gpos), math.degrees(ang) - 90, "giant_big", "gw", 5)
    g.pose(1, neck=4, shL=(-35, -8), shR=(-35, -8), elL=-5, elR=-5)   # 手を体のうしろへ（壁の前に出ないように）
    bpy.ops.object.light_add(type='AREA', location=tuple(base + n * 14 + Vector((0, 0, zc + 4))))
    fl = bpy.context.object
    fl.data.energy = 12000
    fl.data.size = 14
    K.W.aim(fl, tuple(base + Vector((0, 0, zc))))
    for o_ in [o for o in bpy.data.objects if o.name.startswith("fw_") and o.name[:6] not in ("fw_cav", "fw_in")]:
        _uv_box(o_)
    # はがれる石の板：小さな石のかけら（6×5）に分けて、ひびから順に落ちる
    rr = random.Random(5)
    fc0, fc1 = fr(a42 + 0.5), fr(a43 - 0.1)
    for i in range(8):
        for j in range(6):
            x = -hw + (i + 0.5) * (2 * hw / 8)
            z = -hh + (j + 0.5) * (2 * hh / 6)
            pc = box((2 * hw / 8 - 0.06, 1.0, 2 * hh / 6 - 0.06), (x, 0.5, z), st, f"pc{i}_{j}", fw)
            _uv_box(pc)
            fs = fc1 + int(rr.uniform(0, 8)) + int((hh - z) * 0.6)
            pc.keyframe_insert("location", frame=fc0)
            pc.location = (x, 0.5 + rr.uniform(0.05, 0.2), z)
            pc.keyframe_insert("location", frame=fs)
            vx, vy = rr.uniform(-3, 3), rr.uniform(4, 9)
            for f in range(fs, min(nf, fs + 40) + 1, 2):
                tt = (f - fs) / K.FPS
                pc.location = (x + vx * tt, 0.6 + vy * tt, z - 9.8 * tt * tt)
                pc.rotation_euler = (rr.uniform(2, 6) * tt, rr.uniform(-3, 3) * tt, 0)
                pc.keyframe_insert("location", frame=f)
                pc.keyframe_insert("rotation_euler", frame=f)
    smoke(tuple(base + n * 2 + Vector((0, 0, zc - 9))), fc1, n=5, size=2.2, seed=32, spread=5, rise=-1, life=16)   # ほこりはすぐ消える（頭の一言で顔が見える）
    cp = base + n * 45 + Vector((0, 0, zc + 1))
    keys = [(0.0, tuple(cp + tng * 2), tuple(base + Vector((0, 0, zc + 1))), 24),
            (SC["dur"], tuple(base + n * 32 + Vector((0, 0, zc))), tuple(base + Vector((0, 0, zc))), 24)]
    campath(keys, nf, shake=0.03)


def _uv_box(o):
    """箱に UV（メートル）をつけて、石の模様が出るようにする。"""
    me = o.data.copy()
    o.data = me
    sx, sy, sz = o.dimensions
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0]
    for p in me.polygons:
        nx, ny, nz = p.normal
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if abs(ny) > 0.5:
                uv.data[li].uv = (v.x + o.location.x, v.z + o.location.z)
            elif abs(nx) > 0.5:
                uv.data[li].uv = (v.y, v.z + o.location.z)
            else:
                uv.data[li].uv = (v.x + o.location.x, v.y)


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
