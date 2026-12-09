"""身を守るシリーズの3Dの部品（Blender / bpy、Cycles）。参考元の絵の雰囲気：3Dのトゥーン（セル）調、黒い輪郭線、ベタ塗りに近い色、はっきりした影。
- 材質はすべて「トゥーン（明るい面／影の面の2段）＋少しの環境光」に変える（toonify_all）。
- 輪郭線は Freestyle（黒、約1.5px）。
- 駅：地下のホーム（ホームドアなし／あり）、線路、ホームの下の退避スペース、柱、ベンチ、非常停止ボタン、電車。
座標：x＝ホームの長さ方向、y＝ホームの端が 0（+y が線路側、-y が壁側）、z＝上（ホームの床が 0）。人の正面は +y（face=0）。"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "howto"))
import kit as K  # noqa: E402

bpy = K.bpy
W = K.W
from mathutils import Vector  # noqa: E402

D2R = K.D2R
FPS = K.FPS
RES = (540, 960)
fr = K.fr
obj, empty, box_mesh, cyl_mesh, ellip_mesh, capsule_mesh = K.obj, K.empty, K.box_mesh, K.cyl_mesh, K.ellip_mesh, K.capsule_mesh

# ---------- 寸法 ----------
WALL_Y = -5.2          # ホームのうしろの壁
TRACK_Z = -1.1         # 線路の床
SLAB = 0.35            # ホームの床の厚さ（その下が退避スペース）
RECESS = 0.85          # 退避スペースの奥行き
RAIL_Y = (1.02, 2.09)
TUNNEL_Y = 3.9         # 線路の向こうの壁
CEIL = 3.1
LEN = 60.0             # ホームの長さ（x -30〜30）
YEL = (-1.05, -0.75)   # 黄色い点字ブロック（y の範囲）


# ---------- トゥーンの材質 ----------
def toon(name, col, amb=0.45, emit=None, emit_strength=0.0):
    """明るい面／影の面の2段のベタ塗り。amb＝影の面の明るさ（色に対する割合）。"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    rgb = nt.nodes.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = (*col, 1)
    _toon_net(nt, rgb.outputs[0], out, amb, emit, emit_strength)
    return m


def _toon_net(nt, col_out, out, amb, emit=None, emit_strength=0.0):
    tb = nt.nodes.new("ShaderNodeBsdfToon")
    tb.component = 'DIFFUSE'
    tb.inputs["Size"].default_value = 0.45
    tb.inputs["Smooth"].default_value = 0.03
    nt.links.new(col_out, tb.inputs["Color"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(col_out, mul.inputs[6])
    mul.inputs[7].default_value = (amb, amb, amb, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs[2], em.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tb.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    last = add
    if emit:
        e2 = nt.nodes.new("ShaderNodeEmission")
        e2.inputs["Color"].default_value = (*emit, 1)
        e2.inputs["Strength"].default_value = emit_strength
        a2 = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(add.outputs[0], a2.inputs[0])
        nt.links.new(e2.outputs[0], a2.inputs[1])
        last = a2
    nt.links.new(last.outputs[0], out.inputs["Surface"])


def flat(name, col, strength=1.0):
    """光に関係なく同じ色（光るもの・矢印・画面）。"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def toonify_all(amb=0.45):
    """kit の部品（人など）の Principled の材質を、トゥーンに置きかえる（色はそのまま）。"""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if b is None or out is None:
            continue
        ci = b.inputs["Base Color"]
        if ci.is_linked:
            src = ci.links[0].from_socket
        else:
            rgb = nt.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = ci.default_value
            src = rgb.outputs[0]
        es = b.inputs["Emission Strength"].default_value
        emit = tuple(b.inputs["Emission Color"].default_value)[:3] if es > 0 else None
        for l in list(out.inputs["Surface"].links):
            nt.links.remove(l)
        _toon_net(nt, src, out, amb, emit, es)


# ---------- 光・線・書き出し ----------
def lights(sun_dir=(50, 0, 55), sun=2.6, world=0.0):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.5, 0.52, 0.56, 1)
    bg.inputs["Strength"].default_value = world
    ld = bpy.data.lights.new("key", 'SUN')
    ld.energy = sun
    ld.angle = 2 * D2R
    o = bpy.data.objects.new("key", ld)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = tuple(a * D2R for a in sun_dir)
    return o


def ink(thick=1.5):
    """輪郭線（Freestyle）。顔（面マークのある面）には、しわの線（crease）を描かない。"""
    sc = bpy.context.scene
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'
    sc.render.line_thickness = thick
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = 140 * D2R
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    ls.select_material_boundary = True     # 服のさかい目にも線
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = (0.04, 0.035, 0.035)
    ls.linestyle.thickness = thick
    lc = fs.linesets.get("crease") or fs.linesets.new("crease")
    lc.select_by_visibility = True
    lc.select_silhouette = lc.select_border = lc.select_material_boundary = False
    lc.select_crease = True
    lc.select_by_face_marks = True
    lc.face_mark_negation = 'EXCLUSIVE'
    lc.face_mark_condition = 'ONE'
    lc.linestyle = ls.linestyle


def render(out, nf, step=2, first=None, last=None, samples=5, exposure=0.0):
    """場面を書き出す。すでにある画像はとばす（止まっても続きから）。markers.json に目印の画面位置。"""
    from bpy_extras.object_utils import world_to_camera_view
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    W.render_setup(os.path.join(out, "f_####.png"), 1, nf, res=RES, samples=samples)
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure
    sc.cycles.max_bounces = 2
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 0
    sc.cycles.transparent_max_bounces = 8
    sc.render.film_transparent = False
    mks = [o for o in bpy.data.objects if o.name.startswith("mk_")]
    p = os.path.join(out, "markers.json")
    info = json.load(open(p)) if os.path.exists(p) else {}
    first, last = first or 1, last or nf
    frames = list(range(first, last + 1, step))
    if frames[-1] != last and last == nf:
        frames.append(last)
    for f in frames:
        sc.frame_set(f)
        d = {}
        for o in mks:
            v = world_to_camera_view(sc, sc.camera, o.matrix_world.translation)
            d[o.name[3:]] = [round(v.x * RES[0], 1), round((1 - v.y) * RES[1], 1), round(v.z, 2)]
        info[str(f)] = d
        sc.render.filepath = os.path.join(out, f"f_{f:04d}.png")
        if not os.path.exists(sc.render.filepath):
            bpy.ops.render.render(write_still=True)
        json.dump(info, open(p, "w"))


# ---------- 駅 ----------
C_FLOOR = (0.86, 0.76, 0.56)
C_TILE = (0.94, 0.92, 0.86)
C_YEL = (0.95, 0.74, 0.05)
C_EDGE = (0.80, 0.80, 0.78)
C_TRACK = (0.20, 0.19, 0.18)
C_TUNNEL = (0.16, 0.42, 0.52)      # 参考元の青緑の壁
C_COL = (0.90, 0.56, 0.32)
C_STRIPE = (0.10, 0.38, 0.72)      # 壁と柱の青い帯（地下鉄の駅らしさ）


def tiled(name, col, tile=0.3, line=(0.55, 0.55, 0.53), coord="Object", axes="xz"):
    """タイルの目地（線）のついたトゥーンの材質。"""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0 if axes == "grid" else 0.5
    br.inputs["Color1"].default_value = (*col, 1)
    br.inputs["Color2"].default_value = (*col, 1)
    br.inputs["Mortar"].default_value = (*line, 1)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Brick Width"].default_value = tile
    br.inputs["Row Height"].default_value = tile * (0.5 if axes != "grid" else 1.0)
    mp = nt.nodes.new("ShaderNodeMapping")
    if axes == "xz":
        mp.inputs["Rotation"].default_value = (90 * D2R, 0, 0)
    elif axes == "yz":
        mp.inputs["Rotation"].default_value = (90 * D2R, 0, 90 * D2R)
    nt.links.new(tc.outputs[coord], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], br.inputs["Vector"])
    _toon_net(nt, br.outputs["Color"], out, 0.5)
    return m


def boxat(x0, x1, y0, y1, z0, z1, m, name="b", parent=None):
    return obj(box_mesh(x1 - x0, y1 - y0, z1 - z0), m, parent, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), name=name)


def station(doors=False, x0=-LEN / 2, x1=LEN / 2, columns=True, benches=(), button_x=None, seed=1, stripe=None):
    """地下のホーム。doors=True でホームドア（腰の高さの柵と開く扉）。benches＝ベンチの x。"""
    g = {}
    stp = toon(f"stripe_{stripe}", stripe) if stripe else toon("stripe", C_STRIPE)
    # 床（ホーム）：灰色のタイル。端の白い線、黄色い点字ブロック
    boxat(x0, x1, WALL_Y, -0.06, -SLAB, 0, tiled("floor", C_FLOOR, 0.6, (0.50, 0.49, 0.46), axes="grid"), "floor")
    boxat(x0, x1, -0.06, 0.0, -SLAB, 0.0, toon("edge", C_EDGE), "edge")
    ym = toon("yellow", C_YEL, 0.55)
    boxat(x0, x1, YEL[0], YEL[1], 0, 0.012, ym, "tactile")
    # 参考元のように、黄色は太い1本の帯（でこぼこの線は描かない）
    # 退避スペース：床の下の支え壁（奥へ RECESS）
    boxat(x0, x1, -RECESS - 0.3, -RECESS, TRACK_Z, -SLAB, toon("recess_wall", (0.36, 0.36, 0.35)), "recess_wall")
    # 線路：床、まくら木、レール
    boxat(x0, x1, -RECESS, TUNNEL_Y, TRACK_Z - 0.2, TRACK_Z, toon("trackbed", C_TRACK), "trackbed")
    sl = toon("sleeper", (0.34, 0.31, 0.28))
    for k in range(int((x1 - x0) / 0.6)):
        xx = x0 + 0.3 + k * 0.6
        boxat(xx - 0.1, xx + 0.1, 0.55, 2.55, TRACK_Z, TRACK_Z + 0.1, sl, "sleeper")
    rl = toon("rail", (0.55, 0.55, 0.58), 0.4)
    for ry in RAIL_Y:
        boxat(x0, x1, ry - 0.035, ry + 0.035, TRACK_Z + 0.1, TRACK_Z + 0.25, rl, "rail")
    # 線路の向こうの壁（トンネル）と広告の板
    tw = toon("tunnel_flat", C_TUNNEL)          # 参考元：線路の向こうはベタぬりの壁
    boxat(x0, x1, TUNNEL_Y, TUNNEL_Y + 0.3, TRACK_Z - 0.2, CEIL + 1.0, tw, "tunnel")
    rnd = random.Random(seed)
    ad_cols = [(0.85, 0.30, 0.25), (0.20, 0.55, 0.80), (0.95, 0.80, 0.30), (0.35, 0.70, 0.45), (0.92, 0.92, 0.90)]
    for k in range(int((x1 - x0) / 7)):
        xx = x0 + 3.5 + k * 7
        c = ad_cols[rnd.randrange(len(ad_cols))]
        boxat(xx - 1.4, xx + 1.4, TUNNEL_Y - 0.04, TUNNEL_Y, 0.4, 1.9, toon("adframe", (0.75, 0.75, 0.74)), "adframe")
        boxat(xx - 1.3, xx + 1.3, TUNNEL_Y - 0.06, TUNNEL_Y - 0.04, 0.5, 1.8, toon(f"ad{c}", c, 0.6, c, 0.25), "ad")
    # 天井（ホームの上）と蛍光灯
    boxat(x0, x1, WALL_Y, 0.8, CEIL, CEIL + 0.3, toon("ceiling", (0.36, 0.37, 0.39)), "ceiling")
    boxat(x0, x1, 0.8, TUNNEL_Y, CEIL + 0.9, CEIL + 1.1, toon("ceiling2", (0.30, 0.30, 0.30)), "ceiling2")
    lamp = flat("lamp", (1.0, 1.0, 0.97), 1.6)
    for k in range(int((x1 - x0) / 3)):
        xx = x0 + 1.5 + k * 3
        for ly in (-3.6, -0.9):
            boxat(xx - 0.6, xx + 0.6, ly - 0.08, ly + 0.08, CEIL - 0.08, CEIL, lamp, "lamp")
    # 壁：白いタイル、腰の高さに青い帯
    wt = toon("wall_flat", C_TILE)              # 参考元：クリーム色のベタぬりの壁
    boxat(x0, x1, WALL_Y - 0.3, WALL_Y, -SLAB, CEIL, wt, "wall")
    boxat(x0, x1, WALL_Y, WALL_Y + 0.02, 1.0, 1.18, stp, "stripe")
    # 柱：四角い白いタイル、青い帯
    if columns:
        cm = toon("column_flat", C_COL)
        for k in range(int((x1 - x0) / 8)):
            xx = x0 + 4 + k * 8
            boxat(xx - 0.35, xx + 0.35, -3.1, -2.4, 0, CEIL, cm, "column")
            boxat(xx - 0.36, xx + 0.36, -3.11, -2.39, 1.0, 1.18, stp, "colstripe")
    for bx in benches:
        bench(bx)
    for k in range(int((x1 - x0) / 5)):          # 床の青い「＞」（乗車位置の印）を 5m ごとに
        chevrons(x0 + 2.5 + k * 5)
    if button_x is not None:
        g["button"] = emergency_button(button_x)
    if doors:
        g["doors"] = platform_doors(x0, x1)
    return g


def chevrons(x, y0=-2.35, n_rows=3, pitch=0.42, gap=0.55, col=(0.16, 0.42, 0.92)):
    """床の青い「＞」の印（並ぶ向き。ホームの端＝+y を向く）。x を中心に左右2列。"""
    m = toon("chevron", col, 0.75)
    me = bpy.data.meshes.get("chev_mesh")
    if me is None:
        w, L, th = 0.06, 0.26, 0.006       # 線の太さ、腕の長さ
        a = math.radians(40)
        verts, faces = [], []
        for sx in (-1, 1):                  # 「＞」を +y に向けた形：先が +y
            dx, dy = sx * math.sin(a) * L, -math.cos(a) * L
            px, py = -sx * w / 2 * math.cos(a), -w / 2 * math.sin(a)
            base = len(verts)
            for (xx, yy) in ((0 + px, 0 + py), (0 - px, 0 - py), (dx - px, dy - py), (dx + px, dy + py)):
                verts.append((xx, yy, th))
            faces.append((base, base + 1, base + 2, base + 3))
        me = bpy.data.meshes.new("chev_mesh")
        me.from_pydata(verts, [], faces)
        me.materials.append(m)
    for col_ in (-1, 1):
        for k in range(n_rows):
            o = bpy.data.objects.new("chev", me)
            bpy.context.collection.objects.link(o)
            o.location = (x + col_ * gap / 2, y0 + k * pitch, 0.0)
            o.visible_shadow = False


def bench(x, y=WALL_Y + 0.45):
    seat = toon("bench", (0.20, 0.45, 0.72))
    legm = toon("benchleg", (0.55, 0.55, 0.56))
    for k in range(3):
        xx = x - 0.9 + 0.9 * k
        boxat(xx - 0.21, xx + 0.21, y - 0.22, y + 0.2, 0.40, 0.46, seat, "seat")
        boxat(xx - 0.21, xx + 0.21, y - 0.26, y - 0.2, 0.46, 0.85, seat, "back")
    boxat(x - 1.15, x + 1.15, y - 0.05, y + 0.05, 0.0, 0.40, legm, "benchleg")


def emergency_button(x, y=-2.39, z=1.35):
    """柱に付いた非常停止ボタン（黄色い箱に赤い丸ボタン）。y は柱の前の面。"""
    g = empty((x, y, z), name="ebtn")
    obj(box_mesh(0.28, 0.08, 0.34), toon("ebox", (0.98, 0.80, 0.08)), g, (0, 0.04, 0), name="ebox")
    b = obj(cyl_mesh(0.075, 0.075, 0.05, 20), toon("ebutton", (0.90, 0.08, 0.06), 0.5, (1.0, 0.1, 0.05), 0.0), g, (0, 0.105, 0.02),
            rot=(90 * D2R, 0, 0), name="ebutton")
    K.marker("ebtn", (0, 0.12, 0.02), g)
    return g, b


def platform_doors(x0, x1, pitch=20.0 / 4, open_w=1.3):
    """ホームドア：端に立つ腰の高さ（1.3m）の柵。扉の幅 open_w、間に戸袋。"""
    m = toon("pdoor", (0.92, 0.92, 0.90))
    gm = toon("pdoor_glass", (0.55, 0.70, 0.80), 0.7)
    bl = toon("pdoor_band", C_STRIPE)
    leaves = []
    x = x0
    while x < x1:
        boxat(x, x + pitch - open_w, -0.35, -0.05, 0, 1.3, m, "pd_box")
        boxat(x, x + pitch - open_w, -0.36, -0.04, 1.0, 1.1, bl, "pd_band")
        for s in (0, 1):
            lx = x + pitch - open_w + s * open_w / 2
            lf = boxat(lx + 0.02, lx + open_w / 2 - 0.02, -0.25, -0.15, 0.05, 1.25, gm, "pd_leaf")
            leaves.append(lf)
        x += pitch
    return leaves


def train(x, name="train", cars=3, y=1.555):
    """通勤電車（銀色、青い帯）。原点は先頭の床の中心。+x が進む向き（先頭）。"""
    g = empty((x, y, TRACK_Z + 0.25), name=name)
    body = toon("train_body", (0.80, 0.82, 0.84))
    band = toon("train_band", (0.10, 0.36, 0.75))
    band2 = toon("train_band2", (0.92, 0.88, 0.72))
    win = toon("train_win", (0.25, 0.32, 0.40), 0.7)
    dark = toon("train_dark", (0.15, 0.15, 0.16))
    L = 20.0
    for c in range(cars):
        cx = -c * (L + 0.5) - L / 2
        obj(box_mesh(L, 2.9, 3.0), body, g, (cx, 0, 1.0 + 1.5), name="car")
        obj(box_mesh(L + 0.01, 2.92, 0.16), band, g, (cx, 0, 1.0 + 0.9), name="band")
        obj(box_mesh(L + 0.01, 2.92, 0.06), band2, g, (cx, 0, 1.0 + 1.03), name="band2")
        for k in range(4):         # 4つの扉と窓
            dx = cx - L / 2 + 2.5 + k * 5.0
            for sy in (-1, 1):
                obj(box_mesh(1.3, 0.02, 1.9), toon("train_door", (0.72, 0.74, 0.76)), g, (dx, sy * 1.46, 1.0 + 1.05), name="door")
                obj(box_mesh(0.4, 0.03, 0.9), win, g, (dx - 0.32, sy * 1.465, 1.0 + 1.45), name="dwin")
                obj(box_mesh(0.4, 0.03, 0.9), win, g, (dx + 0.32, sy * 1.465, 1.0 + 1.45), name="dwin")
                obj(box_mesh(2.2, 0.03, 0.85), win, g, (dx + 2.5 if k < 3 else dx - 2.5, sy * 1.465, 1.0 + 1.5), name="win") if k < 3 else None
        obj(box_mesh(L, 2.6, 0.9), dark, g, (cx, 0, 0.55), name="under")
    # 先頭の顔：窓と前照灯
    obj(box_mesh(0.03, 2.4, 1.0), win, g, (0.01, 0, 1.0 + 1.6), name="fwin")
    for sy in (-0.95, 0.95):
        obj(cyl_mesh(0.14, 0.14, 0.05, 16), flat("headlight", (1.0, 0.97, 0.85), 6.0), g, (0.03, sy, 1.0 + 0.55), rot=(0, 90 * D2R, 0),
            name="hl")
    obj(box_mesh(0.04, 1.2, 0.3), dark, g, (0.02, 0, 1.0 + 2.75), name="destination")
    return g


# ---------- 人 ----------
import human as HM  # noqa: E402  本物に近い人体（MakeHuman CC0）

WOMAN = HM.ANIME
SHADOW = HM.SHADOW
EXTRAS = HM.EXTRAS


def person(loc=(0, 0, 0), face=0.0, look=None, name="p", scale=1.0, seed=0):
    """本物に近い体つきの人（human.py）。kit.Person と同じ動かし方。"""
    return HM.person(loc, face, look, name, scale, seed)


def phone(P, side="R"):
    ph = empty(name=f"{P.name}_phone")
    obj(box_mesh(0.075, 0.012, 0.15), toon("phone", (0.15, 0.15, 0.17)), ph, (0, 0, 0), name=f"{P.name}_phonebody")
    obj(box_mesh(0.065, 0.004, 0.135), flat("phone_screen", (0.55, 0.75, 0.95), 1.2), ph, (0, 0.008, 0), name=f"{P.name}_screen")
    P.hold(ph, side, (0, 0.035, -0.04), (-20, 0, 0))     # 手のひらの上、画面が顔を向く
    return ph


def look_phone(P, f, side="R"):
    """スマホを胸の前で見る姿勢。"""
    kw = dict(neck=-28, spine=-4)
    kw[f"sh{side}"] = (14, 10, 0)
    kw[f"el{side}"] = 88
    P.stand(f, **kw)
    if hasattr(P, "expr"):
        P.expr(1, f)          # 目線を下に（スマホを見る顔）


def silhouette_mats():
    """真っ黒な人は影の面も光の面も同じ黒（輪郭線だけが見える）。"""
    pass
