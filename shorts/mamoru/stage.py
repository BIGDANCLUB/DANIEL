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
    tb.inputs["Size"].default_value = 0.62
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
def lights(sun_dir=(35, 0, 20), sun=2.6, world=0.0):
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
    ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = (0.04, 0.035, 0.035)
    ls.linestyle.thickness = thick


def render(out, nf, step=2, first=None, last=None, samples=8, exposure=0.0):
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
C_FLOOR = (0.70, 0.64, 0.55)
C_TILE = (0.84, 0.82, 0.76)
C_YEL = (0.95, 0.74, 0.05)
C_EDGE = (0.80, 0.80, 0.78)
C_TRACK = (0.20, 0.19, 0.18)
C_TUNNEL = (0.36, 0.37, 0.40)
C_COL = (0.88, 0.88, 0.86)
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


def station(doors=False, x0=-LEN / 2, x1=LEN / 2, columns=True, benches=(), button_x=None, seed=1):
    """地下のホーム。doors=True でホームドア（腰の高さの柵と開く扉）。benches＝ベンチの x。"""
    g = {}
    # 床（ホーム）：灰色のタイル。端の白い線、黄色い点字ブロック
    boxat(x0, x1, WALL_Y, -0.06, -SLAB, 0, tiled("floor", C_FLOOR, 0.6, (0.50, 0.49, 0.46), axes="grid"), "floor")
    boxat(x0, x1, -0.06, 0.0, -SLAB, 0.0, toon("edge", C_EDGE), "edge")
    ym = toon("yellow", C_YEL, 0.55)
    boxat(x0, x1, YEL[0], YEL[1], 0, 0.012, ym, "tactile")
    dot = toon("yellow_dot", (1.0, 0.86, 0.30), 0.55)
    for yy in (YEL[0] + 0.08, YEL[0] + 0.15, YEL[0] + 0.22):     # 線状のでこぼこ（3本の長い線）
        boxat(x0, x1, yy - 0.012, yy + 0.012, 0.012, 0.02, dot, "tline")
    # 退避スペースの奥行き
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
    tb.inputs["Size"].default_value = 0.62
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
def lights(sun_dir=(35, 0, 20), sun=2.6, world=0.0):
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
    ls.select_crease = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = (0.04, 0.035, 0.035)
    ls.linestyle.thickness = thick


def render(out, nf, step=2, first=None, last=None, samples=8, exposure=0.0):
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
C_FLOOR = (0.70, 0.64, 0.55)
C_TILE = (0.84, 0.82, 0.76)
C_YEL = (0.95, 0.74, 0.05)
C_EDGE = (0.80, 0.80, 0.78)
C_TRACK = (0.20, 0.19, 0.18)
C_TUNNEL = (0.36, 0.37, 0.40)
C_COL = (0.88, 0.88, 0.86)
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


def station(doors=False, x0=-LEN / 2, x1=LEN / 2, columns=True, benches=(), button_x=None, seed=1):
    """地下のホーム。doors=True でホームドア（腰の高さの柵と開く扉）。benches＝ベンチの x。"""
    g = {}
    # 床（ホーム）：灰色のタイル。端の白い線、黄色い点字ブロック
    boxat(x0, x1, WALL_Y, -0.06, -SLAB, 0, tiled("floor", C_FLOOR, 0.6, (0.50, 0.49, 0.46), axes="grid"), "floor")
    boxat(x0, x1, -0.06, 0.0, -SLAB, 0.0, toon("edge", C_EDGE), "edge")
    ym = toon("yellow", C_YEL, 0.55)
    boxat(x0, x1, YEL[0], YEL[1], 0, 0.012, ym, "tactile")
    dot = toon("yellow_dot", (1.0, 0.82, 0.18), 0.55)
    # 点字ブロックの線（参考元の矢印のような模様のかわりに、線状のでこぼこ）
    for k in range(int((x1 - x0) / 0.3)):
        xx = x0 + 0.15 + k * 0.3
        for yy in (YEL[0] + 0.07, YEL[0] + 0.15, YEL[0] + 0.23):
            boxat(xx - 0.11, xx + 0.11, yy - 0.012, yy + 0.012, 0.012, 0.022, dot, "tdot") if k % 1 == 0 else None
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
    tw = tiled("tunnel", C_TUNNEL, 1.2, (0.34, 0.34, 0.34))
    boxat(x0, x1, TUNNEL_Y, TUNNEL_Y + 0.3, TRACK_Z - 0.2, CEIL + 1.0, tw, "tunnel")
    rnd = random.Random(seed)
    ad_cols = [(0.85, 0.30, 0.25), (0.20, 0.55, 0.80), (0.95, 0.80, 0.30), (0.35, 0.70, 0.45), (0.92, 0.92, 0.90)]
    for k in range(int((x1 - x0) / 7)):
        xx = x0 + 3.5 + k * 7
        c = ad_cols[rnd.randrange(len(ad_cols))]
        boxat(xx - 1.4, xx + 1.4, TUNNEL_Y - 0.04, TUNNEL_Y, 0.4, 1.9, toon("adframe", (0.75, 0.75, 0.74)), "adframe")
        boxat(xx - 1.3, xx + 1.3, TUNNEL_Y - 0.06, TUNNEL_Y - 0.04, 0.5, 1.8, toon(f"ad{c}", c, 0.6, c, 0.25), "ad")
    # 天井（ホームの上）と蛍光灯
    boxat(x0, x1, WALL_Y, 0.8, CEIL, CEIL + 0.3, toon("ceiling", (0.72, 0.72, 0.70)), "ceiling")
    boxat(x0, x1, 0.8, TUNNEL_Y, CEIL + 0.9, CEIL + 1.1, toon("ceiling2", (0.30, 0.30, 0.30)), "ceiling2")
    lamp = flat("lamp", (1.0, 1.0, 0.97), 1.6)
    for k in range(int((x1 - x0) / 3)):
        xx = x0 + 1.5 + k * 3
        for ly in (-3.6, -0.9):
            boxat(xx - 0.6, xx + 0.6, ly - 0.08, ly + 0.08, CEIL - 0.08, CEIL, lamp, "lamp")
    # 壁：白いタイル、腰の高さに青い帯
    wt = tiled("wall", C_TILE, 0.3, (0.66, 0.66, 0.64))
    boxat(x0, x1, WALL_Y - 0.3, WALL_Y, -SLAB, CEIL, wt, "wall")
    boxat(x0, x1, WALL_Y, WALL_Y + 0.02, 1.0, 1.18, toon("stripe", C_STRIPE), "stripe")
    # 柱：四角い白いタイル、青い帯
    if columns:
        cm = tiled("column", C_COL, 0.25, (0.66, 0.66, 0.64), axes="xz")
        for k in range(int((x1 - x0) / 8)):
            xx = x0 + 4 + k * 8
            boxat(xx - 0.35, xx + 0.35, -3.1, -2.4, 0, CEIL, cm, "column")
            boxat(xx - 0.36, xx + 0.36, -3.11, -2.39, 1.0, 1.18, toon("stripe", C_STRIPE), "colstripe")
    for bx in benches:
        bench(bx)
    if button_x is not None:
        g["button"] = emergency_button(button_x)
    if doors:
        g["doors"] = platform_doors(x0, x1)
    return g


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
WOMAN = dict(top=(0.72, 0.55, 0.38), bottom=(0.12, 0.12, 0.16), sleeves="long", shoes=(0.10, 0.08, 0.07),
             hair=(0.05, 0.035, 0.03), skin=(0.98, 0.80, 0.68), coat=(0.72, 0.55, 0.38), scarf=(0.80, 0.16, 0.14),
             bag=(0.10, 0.09, 0.09), long_hair=True)
SHADOW = dict(top=(0.02, 0.02, 0.025), bottom=(0.02, 0.02, 0.025), sleeves="long", shoes=(0.02, 0.02, 0.02), hair=(0.02, 0.02, 0.025),
              skin=(0.02, 0.02, 0.025), cap=True, silhouette=True)
EXTRAS = [dict(top=(0.30, 0.32, 0.38), bottom=(0.20, 0.20, 0.24), sleeves="long", shoes=(0.08, 0.07, 0.06), coat=(0.30, 0.32, 0.38)),
          dict(top=(0.45, 0.42, 0.36), bottom=(0.15, 0.15, 0.18), sleeves="long", shoes=(0.1, 0.08, 0.06), coat=(0.45, 0.42, 0.36)),
          dict(top=(0.20, 0.30, 0.25), bottom=(0.25, 0.24, 0.22), sleeves="long", shoes=(0.1, 0.08, 0.06)),
          dict(top=(0.55, 0.20, 0.22), bottom=(0.16, 0.16, 0.20), sleeves="long", shoes=(0.1, 0.08, 0.06), long_hair=True,
               hair=(0.12, 0.07, 0.04), coat=(0.55, 0.20, 0.22)),
          dict(top=(0.18, 0.18, 0.22), bottom=(0.18, 0.18, 0.22), sleeves="long", shoes=(0.05, 0.05, 0.05), coat=(0.18, 0.18, 0.22),
               hair=(0.45, 0.45, 0.45)),
          dict(top=(0.75, 0.75, 0.72), bottom=(0.22, 0.25, 0.40), sleeves="long", shoes=(0.9, 0.9, 0.9))]


def person(loc=(0, 0, 0), face=0.0, look=None, name="p", scale=1.0, seed=0):
    """kit の Person に、コート・マフラー・長い髪・かばん・キャップを足す。silhouette=True は真っ黒な人（顔なし）。"""
    look = dict(look or EXTRAS[0])
    P = K.Person(loc, face, look, scale, name, seed)
    J = P.j
    if look.get("coat"):     # コートのすそ（腰からひざ上まで）
        cm = toon(f"coat_{look['coat']}", look["coat"])
        obj(cyl_mesh(0.215, 0.17, 0.42, 18), cm, J["pelvis"], (0, 0, -0.46), scale=(1.0, 0.72, 1.0), name=f"{name}_coat")
    if look.get("scarf"):
        sm = toon(f"scarf_{look['scarf']}", look["scarf"])
        obj(cyl_mesh(0.085, 0.09, 0.075, 18), sm, J["spine"], (0, 0.0, 0.51), name=f"{name}_scarf")
        obj(box_mesh(0.06, 0.03, 0.14), sm, J["spine"], (0.05, 0.10, 0.42), rot=(0.08, 0, 0.1), name=f"{name}_scarftail")
    if look.get("long_hair"):
        hm = toon(f"hair_{look.get('hair')}", look.get("hair", (0.05, 0.04, 0.03)))
        obj(ellip_mesh(0.115, 0.07, 0.17), hm, J["neck"], (0, -0.05, 0.08), name=f"{name}_longhair")
        for sx in (-1, 1):
            obj(ellip_mesh(0.035, 0.05, 0.12), hm, J["neck"], (sx * 0.085, 0.01, 0.10), name=f"{name}_sidehair")
    if look.get("bag"):
        bm = toon(f"bag_{look['bag']}", look["bag"])
        obj(box_mesh(0.07, 0.26, 0.22), bm, J["spine"], (-0.21, -0.02, -0.02), name=f"{name}_bag")
    if look.get("cap"):
        cpm = toon("cap_black", (0.02, 0.02, 0.025))
        obj(ellip_mesh(0.112, 0.12, 0.08), cpm, J["neck"], (0, -0.005, 0.215), name=f"{name}_cap")
        obj(box_mesh(0.17, 0.12, 0.015), cpm, J["neck"], (0, 0.13, 0.205), rot=(-0.12, 0, 0), name=f"{name}_brim")
        for sx in (-1, 1):   # ヘッドホン
            obj(cyl_mesh(0.045, 0.045, 0.04, 14), cpm, J["neck"], (sx * 0.11, -0.005, 0.15), rot=(0, 90 * D2R, 0), name=f"{name}_hp")
    if look.get("silhouette"):   # 顔の部品を消して真っ黒に
        for o in bpy.data.objects:
            if o.name.startswith(f"{name}_") and any(k in o.name for k in ("_eye", "_brow", "_mouth", "_nose")):
                o.hide_render = True
    return P


def phone(P, side="R"):
    ph = empty(name=f"{P.name}_phone")
    obj(box_mesh(0.075, 0.012, 0.15), toon("phone", (0.15, 0.15, 0.17)), ph, (0, 0, 0), name=f"{P.name}_phonebody")
    obj(box_mesh(0.065, 0.004, 0.135), flat("phone_screen", (0.55, 0.75, 0.95), 1.2), ph, (0, 0.008, 0), name=f"{P.name}_screen")
    P.hold(ph, side, (0, 0.06, -0.02), (70, 0, 0))
    return ph


def look_phone(P, f, side="R"):
    """スマホを胸の前で見る姿勢。"""
    kw = dict(neck=-28, spine=-4)
    kw[f"sh{side}"] = (38, 8, 0)
    kw[f"el{side}"] = 95
    P.stand(f, **kw)


def silhouette_mats():
    """真っ黒な人は影の面も光の面も同じ黒（輪郭線だけが見える）。"""
    pass
