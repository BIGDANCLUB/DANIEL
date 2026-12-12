"""アニメ設定3D 第3話「後宮の作り方」（薬屋のひとりごと）全場面の3D（Blender / bpy）。第1話（kabe）と同じ部品を使う。
キャラクターは出さない：人物は作り方シリーズの汎用の人形（kit.Person）に、すその長い服（円すい）とまとめ髪を足しただけ。
後宮：朱色の高い壁で四角く囲み、外に堀。南に二重の門と跳ね橋。中に宮殿（四夫人）・建物（中の位）・長屋（下の位）。
座標：z=上（m）。後宮の中心が原点、南（-y）に門。
usage: python3 film.py 場面名 出力フォルダ [step] [最初 最後]"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "howto"))
sys.path.insert(0, os.path.join(HERE, ".."))
import kit as K  # noqa: E402
from atimeline import Timeline  # noqa: E402

bpy = K.bpy
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

D2R = K.D2R
TL = Timeline(HERE)
SC = None
fr = K.fr
K.GRASS = ((0.21, 0.26, 0.08), (0.30, 0.33, 0.12))

WX, WY = 130.0, 100.0          # 壁の半分の大きさ（東西 260m × 南北 200m）
WH, WT = 10.0, 3.0             # 壁の高さ・厚さ
MO, MW = 6.0, 16.0             # 堀：壁からのすき間・はば
GW = 8.0                       # 門のはば
IG = 26.0                      # 内側の門（外の門から北へ）
PH = os.path.join(HERE, "..", "assets", "polyhaven")


def lt(i):
    L = SC["lines"][i]
    return L["t"], L["t_end"]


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
        "redwall": lambda: K.noisy("redwall", (0.42, 0.07, 0.045), 3.0, 0.12, 0.08, 0.85),
        "plaster": lambda: K.noisy("k_plaster", (0.82, 0.78, 0.70), 3.0, 0.1, 0.05, 0.9),
        "pillar": lambda: K.mat("pillar", (0.50, 0.06, 0.04), 0.45),
        "gold": lambda: K.noisy("goldtile", (0.62, 0.42, 0.10), 8.0, 0.15, 0.25, 0.55),
        "tile": lambda: K.noisy("graytile", (0.13, 0.16, 0.15), 8.0, 0.15, 0.25, 0.6),
        "stone": lambda: K.noisy("k_stone", (0.55, 0.54, 0.50), 2.0, 0.12, 0.15, 0.9),
        "pave": lambda: K.noisy("pave", (0.50, 0.48, 0.44), 0.5, 0.1, 0.12, 0.9),
        "water": water_mat,
        "wood": lambda: K.noisy("k_wood", (0.30, 0.18, 0.09), 6.0, 0.25, 0.25, 0.85),
        "door": lambda: K.mat("k_door", (0.35, 0.05, 0.03), 0.5),
        "stud": lambda: K.mat("k_stud", (0.75, 0.55, 0.12), 0.3),
        "dark": lambda: K.mat("k_dark", (0.02, 0.02, 0.02), 0.8),
        "light": lambda: K.glow("k_light", (1.0, 0.8, 0.45), 3.0),
        "pink": lambda: K.glow("pink_line", (1.0, 0.45, 0.75), 4.0),
        "silver": silver_mat,
        "table": lambda: K.mat("k_table", (0.22, 0.08, 0.04), 0.35),
        "food": lambda: K.noisy("food", (0.75, 0.45, 0.15), 10.0, 0.3, 0.2, 0.6),
        "rice": lambda: K.mat("rice", (0.92, 0.9, 0.86), 0.7),
        "poison": lambda: K.glow("poison", (0.55, 0.1, 0.85), 2.0),
        "cap": lambda: K.mat("k_cap", (0.03, 0.03, 0.035), 0.6),
        "box": lambda: K.noisy("k_box", (0.45, 0.3, 0.14), 6.0, 0.2, 0.2, 0.85),
    }
    _M[key] = tab[key]()
    return _M[key]


def water_mat():
    m = bpy.data.materials.new("k_water")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.05, 0.16, 0.16, 1)
    b.inputs["Roughness"].default_value = 0.06
    return m


def silver_mat():
    """銀の食器：毒にふれると黒くなる（色をキーで変える）。"""
    m = bpy.data.materials.new("k_silver")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.86, 0.88, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.15
    return m


def box(size, loc, m, name="b", parent=None, rot=(0, 0, 0), shadow=True):
    return K.obj(K.box_mesh(*size), m, parent, loc, rot, name=name, shadow=shadow)


def mesh_obj(name, verts, faces, m, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(None)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return K.obj(me, m, parent, name=name)


# ---------- 景色 ----------
def sky_hdri(strength=0.9, rot=0.0):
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


def scenery(seed=2):
    sun = K.daylight(elev=42, az=200, strength=4.0, sky_strength=0.3)
    sun.data.angle = 1.0 * D2R
    sky_hdri(0.9, 200 * D2R)
    K.ground(12000)
    rr = random.Random(seed)
    for k in range(90):
        a = rr.uniform(0, 2 * math.pi)
        d = rr.uniform(220, 900)
        K.tree(d * math.cos(a), d * math.sin(a), rr.randrange(4, 8), rr.uniform(2.0, 3.2), rr.uniform(0, 6.28), name=f"tr{k}")


# ---------- 建物 ----------
def roof(w, d, z, rh, over, m, parent=None, name="roof", lift=0.5):
    """入母屋ふうの寄棟の屋根：のき先が外へ張り出し、四すみが少しそり上がる。"""
    W, D = w / 2 + over, d / 2 + over
    r = max(0.0, W - D)
    v = [(-W, -D, z + lift), (W, -D, z + lift), (W, D, z + lift), (-W, D, z + lift),       # すみ（そり上がる）
         (0, -D, z), (0, D, z), (-W, 0, z), (W, 0, z),                                       # のきのまん中（低い）
         (-r, 0, z + rh), (r, 0, z + rh)]                                                    # 棟
    f = [(0, 4, 9, 8), (4, 1, 9), (1, 7, 9), (7, 2, 9), (2, 5, 9), (5, 3, 8, 9), (3, 6, 8), (6, 0, 8)]
    o = mesh_obj(name, v, f, m, parent)
    K.obj(K.box_mesh(2 * r + 0.6, 0.5, 0.5), m, parent, (0, 0, z + rh + 0.1), name=f"{name}_ridge")
    return o


def hall(x, y, w, d, h, rot=0.0, name="hall", roofm="tile", lit=False, base=0.8):
    """宮殿の建物：石の基壇、朱の柱、白い壁、のきの張り出した瓦屋根。root の空オブジェクトを返す。"""
    root = K.empty((x, y, 0), None, name)
    root.rotation_euler = (0, 0, rot * D2R)
    box((w + 2, d + 2, base), (0, 0, base / 2), M("stone"), f"{name}_base", root)
    box((w - 0.6, d - 0.6, h), (0, 0, base + h / 2), M("plaster"), f"{name}_body", root)
    nx = max(2, int(w / 3.2))
    for i in range(nx + 1):
        px = -w / 2 + w * i / nx
        for py in (-d / 2, d / 2):
            K.obj(K.cyl_mesh(0.28, 0.28, h, 10), M("pillar"), root, (px, py, base), name=f"{name}_pl")
    for i in range(nx):                     # 正面の朱の戸（明かりがともる）
        px = -w / 2 + w * (i + 0.5) / nx
        box((w / nx * 0.7, 0.1, h * 0.75), (px, -d / 2 + 0.25, base + h * 0.38), M("light") if lit else M("door"), f"{name}_dr", root)
    box((w + 0.4, d + 0.4, 0.5), (0, 0, base + h + 0.25), M("pillar"), f"{name}_beam", root)
    roof(w, d, base + h + 0.5, min(w, d) * 0.42, 1.8, M(roofm), root, f"{name}_roof")
    return root


def longhouse(x, y, n=8, rot=0.0, name="lh"):
    """下の位の長屋：部屋が横にならぶ（戸がたくさん）。"""
    w = n * 4.0
    root = K.empty((x, y, 0), None, name)
    root.rotation_euler = (0, 0, rot * D2R)
    box((w + 1, 6, 0.5), (0, 0, 0.25), M("stone"), f"{name}_base", root)
    box((w, 5, 3.2), (0, 0, 0.5 + 1.6), M("plaster"), f"{name}_body", root)
    doors = []
    for i in range(n):
        doors.append(box((2.0, 0.12, 2.4), (-w / 2 + 4 * i + 2, -2.55, 0.5 + 1.2), M("door"), f"{name}_d{i}", root))
    roof(w, 5, 3.7, 1.8, 1.2, M("tile"), root, f"{name}_roof", lift=0.25)
    return root, doors


def wall_seg(p0, p1, h=WH, t=WT, name="w", cap=True):
    a, b = Vector(p0), Vector(p1)
    L = (b - a).length
    c = (a + b) / 2
    ang = math.atan2(b.y - a.y, b.x - a.x)
    o = box((L, t, h), (c.x, c.y, h / 2), M("redwall"), name, rot=(0, 0, ang))
    if cap:
        box((L + 0.4, t + 1.6, 0.6), (0, 0, h / 2 + 0.3), M("gold"), f"{name}_cap", o)
    return o


def outer_wall(name="ow"):
    """朱の高い壁（南の門のところはあける）。"""
    ws = [wall_seg((-WX, WY), (WX, WY), name=f"{name}N"), wall_seg((WX, -WY), (WX, WY), name=f"{name}E"),
          wall_seg((-WX, -WY), (-WX, WY), name=f"{name}W"),
          wall_seg((-WX, -WY), (-GW / 2, -WY), name=f"{name}S1"), wall_seg((GW / 2, -WY), (WX, -WY), name=f"{name}S2")]
    return ws


def gatehouse(y, name="gt", big=True):
    """門の上の楼閣と、2枚の扉（開け閉めできる）。扉の root を返す。"""
    w = GW + 6
    box((w, WT + 1, WH - 6.5), (0, y, WH - (WH - 6.5) / 2), M("redwall"), f"{name}_lintel")
    if big:
        hall(0, y, w + 2, 6, 3.2, 0, f"{name}_tower", "gold", base=WH)
    doors = []
    for sx in (-1, 1):
        hinge = K.empty((sx * GW / 2, y - WT / 2 + 0.2, 0), None, f"{name}_hinge{sx}")
        dr = box((GW / 2, 0.3, 6.4), (-sx * GW / 4, 0, 3.2), M("door"), f"{name}_door{sx}", hinge)
        for i in range(3):
            for j in range(4):
                K.obj(K.ellip_mesh(0.09, 0.06, 0.09, 8, 6), M("stud"), dr, (-GW / 8 + GW / 8 * i - GW / 8 * 0, -0.16, -2.2 + 1.4 * j), name=f"{name}_st")
        doors.append((hinge, sx))
    return doors


def set_doors(doors, f, open_=True):
    for hinge, sx in doors:
        hinge.rotation_euler = (0, 0, (sx * 100 * D2R) if open_ else 0)
        K.key_rot(hinge, f)


def moat(fill=None):
    """壁の外の堀（水面）。fill＝(f0,f1) なら水が広がる。"""
    out = []
    a = WX + MO + MW / 2
    b = WY + MO + MW / 2
    for nm, size, loc in (("N", (2 * a + MW, MW, 0.3), (0, b, 0.02)), ("S", (2 * a + MW, MW, 0.3), (0, -b, 0.02)),
                          ("E", (MW, 2 * b, 0.3), (a, 0, 0.02)), ("W", (MW, 2 * b, 0.3), (-a, 0, 0.02))):
        o = box(size, loc, M("water"), f"moat{nm}")
        if fill:
            o.scale = (1, 1, 0.001) if nm in "NS" else (1, 1, 0.001)
            o.scale = (0.001, 1, 1) if nm in "NS" else (1, 0.001, 1)
            K.key_scale(o, fill[0])
            o.scale = (1, 1, 1)
            K.key_scale(o, fill[1])
        out.append(o)
        box((size[0] + (2 if nm in "NS" else 0), size[1] + (0 if nm in "NS" else 2), 0.25), (loc[0], loc[1], 0.0), M("stone"), f"moatbank{nm}")
    return out


def drawbridge(name="db"):
    """跳ね橋：堀の上にかかる板。壁側のはしを軸に上げ下げする（root を回す）。"""
    y0 = -WY - MO + 1.0                    # 壁側（軸）
    hinge = K.empty((0, y0, 0.6), None, name)
    L = MO + MW + 2.0
    box((GW + 1, L, 0.5), (0, -L / 2, 0), M("wood"), f"{name}_deck", hinge)
    for sx in (-1, 1):
        K.poly_curve([(sx * (GW / 2 + 0.3), y0, WH * 0.8), (sx * (GW / 2 + 0.3), y0 - L, 0.9)], 0.06, M("dark"), name=f"{name}_chain{sx}")
    return hinge


def set_bridge(h, f, down=True):
    h.rotation_euler = (0 if down else 88 * D2R, 0, 0)
    K.key_rot(h, f)


def inner_gate(name="ig"):
    """内側の門：外の門の北 IG m に、東西に短い壁と門。外の門との間が小さな庭（二重の門）。"""
    y = -WY + IG
    wall_seg((-30, y), (-GW / 2, y), WH * 0.8, 2.0, f"{name}_w1")
    wall_seg((GW / 2, y), (30, y), WH * 0.8, 2.0, f"{name}_w2")
    wall_seg((-30, -WY), (-30, y), WH * 0.8, 2.0, f"{name}_w3")
    wall_seg((30, -WY), (30, y), WH * 0.8, 2.0, f"{name}_w4")
    box((GW + 4, 2.4, 2.2), (0, y, 7.0), M("redwall"), f"{name}_lintel")
    roof(GW + 4, 3, 8.1, 1.6, 1.0, M("gold"), None, f"{name}_roof", lift=0.2)
    doors = []
    for sx in (-1, 1):
        hinge = K.empty((sx * GW / 2, y - 1.0, 0), None, f"{name}_hinge{sx}")
        box((GW / 2, 0.25, 5.9), (-sx * GW / 4, 0, 2.95), M("door"), f"{name}_door{sx}", hinge)
        doors.append((hinge, sx))
    return doors


PALACES = [(-75, 50), (75, 50), (-75, -35), (75, -35)]     # 四夫人の宮殿（北西・北東・南西・南東）


def palace(cx, cy, name="pal"):
    """上の位の宮殿：小さな壁で囲んだ中に、3つの建物と木。"""
    w, d = 46, 36
    for k, (p0, p1) in enumerate((((-w / 2, -d / 2), (-4, -d / 2)), ((4, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)),
                                  ((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)))):
        wall_seg((cx + p0[0], cy + p0[1]), (cx + p1[0], cy + p1[1]), 4.0, 1.2, f"{name}_w{k}")
    hall(cx, cy + 8, 22, 11, 4.2, 0, f"{name}_main", "gold")
    hall(cx - 14, cy - 6, 9, 7, 3.2, 90, f"{name}_e", "tile")
    hall(cx + 14, cy - 6, 9, 7, 3.2, 90, f"{name}_w", "tile")
    for k in range(4):
        K.tree(cx + (-6 + 4 * k), cy - 10, 5, 1.0, k, name=f"{name}_tree{k}")


def town(houses=True):
    """後宮の中：石だたみ、四夫人の宮殿、中の位の建物、下の位の長屋、まん中の大きな宮殿。"""
    box((2 * WX - 2, 2 * WY - 2, 0.1), (0, 0, 0.05), M("pave"), "pave")
    if not houses:
        return
    for k, (cx, cy) in enumerate(PALACES):
        palace(cx, cy, f"pal{k}")
    hall(0, 62, 40, 18, 6.0, 0, "center", "gold")
    rr = random.Random(5)
    k = 0
    for gx in (-25, 25):                   # 中の位：建物がならぶ
        for gy in (-5, 15, 35):
            hall(gx, gy, 14, 8, 3.4, 0, f"mid{k}", "tile")
            k += 1
    for k, gy in enumerate((-60, -75, -88)):           # 下の位：長屋
        for sx in (-1, 1):
            longhouse(sx * 85, gy + 0 * rr.random(), 8, 0, f"lh{k}{sx}")
    for k in range(30):
        x = rr.uniform(-110, 110)
        y = rr.uniform(-80, 85)
        if abs(x) < 34 and y < -60:
            continue
        K.tree(x, y, rr.randrange(4, 8), rr.uniform(0.8, 1.2), rr.uniform(0, 6), name=f"itree{k}")


def world(walls=True, moat_on=True, houses=True, bridge="down"):
    scenery()
    o = {}
    if walls:
        o["walls"] = outer_wall()
        o["gate"] = gatehouse(-WY)
        o["igate"] = inner_gate()
    if moat_on:
        moat()
        o["bridge"] = drawbridge()
        set_bridge(o["bridge"], 1, bridge == "down")
    town(houses)
    return o


# ---------- 人物（汎用の人形に、すその長い服とまとめ髪） ----------
ROBES = [(0.75, 0.45, 0.55), (0.55, 0.70, 0.80), (0.85, 0.75, 0.45), (0.60, 0.75, 0.55), (0.80, 0.55, 0.40)]


def person(loc, face, kind="lady", name="p", seed=0, col=None):
    rr = random.Random(seed)
    if kind == "lady":
        c = col or ROBES[seed % len(ROBES)]
        look = dict(top=c, bottom=c, sleeves="long", hat=None, shoes=(0.2, 0.1, 0.08))
    elif kind == "eunuch":
        look = dict(top=(0.10, 0.14, 0.26), bottom=(0.10, 0.14, 0.26), sleeves="long", hat=None, shoes=(0.05, 0.05, 0.05))
    elif kind == "emperor":
        look = dict(top=(0.80, 0.58, 0.08), bottom=(0.80, 0.58, 0.08), sleeves="long", hat=None, shoes=(0.05, 0.05, 0.05))
    elif kind == "guard":
        look = dict(top=(0.30, 0.06, 0.04), bottom=(0.15, 0.13, 0.12), sleeves="long", hat=None, shoes=(0.08, 0.06, 0.05),
                    armor=(0.25, 0.22, 0.18))
    elif kind == "man":
        look = dict(top=(0.30, 0.38, 0.30), bottom=(0.20, 0.18, 0.16), sleeves="long", hat=None, shoes=(0.15, 0.1, 0.06))
    else:                                  # thief
        look = dict(K.NINJA)
    p = K.Person(loc, face, look, 1.0, name, seed)
    pel = p.j["pelvis"]
    if kind in ("lady", "emperor", "eunuch"):
        rob = M("robe_%s" % kind) if False else K.noisy(f"robe_{look['top']}", look["top"], 18.0, 0.15, 0.08, 0.9)
        K.obj(K.cyl_mesh(0.15, 0.25, 0.93, 16), rob, pel, (0, 0, -0.92), name=f"{name}_robe")
    H = p.j["neck"]
    if kind == "lady":
        K.obj(K.ellip_mesh(0.08, 0.08, 0.07, 12, 8), M("dark"), H, (0, -0.04, 0.29), name=f"{name}_bun")
    if kind in ("eunuch", "emperor"):
        K.obj(K.cyl_mesh(0.09, 0.09, 0.1, 12), M("cap") if kind == "eunuch" else M("gold"), H, (0, 0, 0.23), name=f"{name}_cap")
    _ = rr
    return p


# ---------- ちょっとした道具 ----------
def outline_rect(cx, cy, w, d, f_on, z=0.6, name="pk", width=1.2):
    """ピンクの光る線で四角くかこむ（強調）。"""
    pts = [(cx - w / 2, cy - d / 2, z), (cx + w / 2, cy - d / 2, z), (cx + w / 2, cy + d / 2, z), (cx - w / 2, cy + d / 2, z)]
    o = K.poly_curve(pts, width, M("pink"), name=name, cyclic=True)
    K.show(o, f_on, pop=6)
    return o


def grow_z(objs, f0, f1):
    for o in objs:
        s1 = tuple(o.scale)
        o.scale = (s1[0], s1[1], 0.001)
        K.key_scale(o, f0)
        o.scale = s1
        K.key_scale(o, f1)


# ---------- 場面 ----------
def s01_house(nf):
    """お妃さまたちが暮らす屋敷：野原にぽつんと立つ宮殿、歩いていく女の人たち。"""
    scenery()
    hall(0, 0, 26, 13, 5.0, 0, "house", "gold")
    for k in range(5):
        p = person((-6 + 3 * k, -40 - 2 * k, 0), 0, "lady", f"ld{k}", k)
        p.walk(1, nf, [(-6 + 3 * k, -40 - 2 * k, 0), (-3 + 1.5 * k, -14, 0)])
    keys = [(0.0, (14, -62, 5), (0, -10, 5), 26), (SC["dur"], (11, -55, 6), (0, -6, 5), 26)]
    K.campath(keys, nf, shake=0.02)


def s02_intruder(nf):
    """だれでも入れる：黒ずくめのどろぼうが あちこちから入りこむ。"""
    scenery()
    hall(0, 0, 26, 13, 5.0, 0, "house", "gold")
    rr = random.Random(2)
    for k in range(6):
        a = rr.uniform(-2.6, -0.6)
        p0 = (60 * math.cos(a), 60 * math.sin(a), 0)
        p = person(p0, 0, "thief", f"th{k}", 20 + k)
        p.walk(1 + 6 * k, nf, [p0, (rr.uniform(-8, 8), -8, 0)], run=True)
    p = person((4, -9, 0), 180, "thief", "thx", 30)
    bx = box((0.6, 0.4, 0.4), (0, 0.3, 0), M("box"), "loot")
    p.hold(bx, "R", (0, 0.25, -0.1))
    p.walk(fr(lt(4)[0]), nf, [(4, -9, 0), (30, -50, 0)], run=True)
    keys = [(0.0, (-16, -44, 8), (0, -8, 2), 26), (SC["dur"], (-13, -38, 7), (2, -10, 2), 26)]
    K.campath(keys, nf, shake=0.03)


def s03_wall(nf):
    """四方を高い壁で囲み、まわりに堀をほる（空から）。"""
    scenery()
    a6, _ = lt(6)
    ws = outer_wall()
    grow_z(ws, fr(0.2), fr(1.4))
    town()
    moat(fill=(fr(a6), fr(a6 + 0.9)))
    keys = [(0.0, (-260, -330, 230), (0, 0, 0), 26), (SC["dur"], (-230, -300, 210), (0, 0, 0), 26)]
    K.campath(keys, nf, shake=0.0)


def s04_gate(nf):
    """門は二重、橋は必要なときだけ下ろす → 上げれば だれも入れない。"""
    o = world(bridge="up")
    a8, _ = lt(8)
    a9, _ = lt(9)
    br = o["bridge"]
    set_bridge(br, 1, False)
    set_bridge(br, fr(a8), False)
    set_bridge(br, fr(a8 + 0.9), True)
    set_bridge(br, fr(a9), True)
    set_bridge(br, fr(a9 + 0.9), False)
    set_doors(o["gate"], 1, False)
    set_doors(o["igate"], 1, False)
    # 二重の門を光る線で
    outline_rect(0, -WY + 0.5, GW + 2, 5, fr(0.3), z=8.0, name="pk1", width=0.35)
    outline_rect(0, -WY + IG, GW + 2, 4, fr(0.6), z=7.0, name="pk2", width=0.35)
    p = person((0, -WY - MO - MW - 8, 0), 0, "eunuch", "eu0", 1)
    p.stand(1)
    keys = [(0.0, (-26, -WY - 60, 7), (0, -WY + 6, 5), 26), (a9 - 0.2, (-20, -WY - 52, 5), (0, -WY - 6, 2), 26),
            (SC["dur"], (-18, -WY - 50, 5), (0, -WY - 6, 2), 26)]
    K.campath(keys, nf, shake=0.02)


def s05_inside(nf):
    """中に入れる男は皇帝と身内だけ。ほかの男は兵士が槍で止める。"""
    o = world()
    a11, _ = lt(12)
    set_doors(o["igate"], 1, True)
    gy = -WY + IG
    em = person((0, gy - 14, 0), 0, "emperor", "em", 3)
    em.walk(1, fr(a11 - 0.2), [(0, gy - 14, 0), (0, gy + 8, 0)])
    mn = person((0, gy - 20, 0), 0, "man", "mn", 4)
    mn.walk(fr(a11 - 0.4), fr(a11 + 0.3), [(0, gy - 16, 0), (0, gy - 5, 0)])
    mn.stand(fr(a11 + 0.4), shL=(20, 0), shR=(20, 0))
    for sx in (-1, 1):
        g = person((sx * 3.0, gy - 2.5, 0), 0 + sx * 0, "guard", f"gd{sx}", 5 + sx)
        sp = K.spear()
        g.hold(sp, "R" if sx < 0 else "L", (0, 0, 0))
        g.stand(1, shL=(20, 0) if sx > 0 else 0, shR=(20, 0) if sx < 0 else 0)
        g.stand(fr(a11), shL=(20, 0) if sx > 0 else 0, shR=(20, 0) if sx < 0 else 0)
        g.stand(fr(a11 + 0.3), shL=(70, -sx * 40) if sx > 0 else 0, shR=(70, -sx * 40) if sx < 0 else 0)
    keys = [(0.0, (7, gy - 19, 3.0), (0, gy - 2, 1.8), 26), (SC["dur"], (6.5, gy - 17, 2.8), (0, gy - 2, 1.6), 28)]
    K.campath(keys, nf, shake=0.02)


def s06_work(nf):
    """力仕事は宦官：荷物や水おけを運ぶ。"""
    world()
    for k in range(6):
        y0 = -40 - 6 * k
        p = person((-30 + 4 * (k % 2), y0, 0), 0, "eunuch", f"eu{k}", 10 + k)
        bx = box((0.7, 0.5, 0.45), (0, 0, 0), M("box"), f"bx{k}")
        p.hold(bx, "R", (0.2, 0.25, 0.2))
        p.walk(1, nf, [(-30 + 4 * (k % 2), y0, 0), (-30 + 4 * (k % 2), y0 + 22, 0)], arms=dict(shL=(70, 10), shR=(70, 10), elL=40, elR=40))
    keys = [(0.0, (-16, -52, 2.5), (-30, -40, 1.5), 26), (SC["dur"], (-15, -45, 2.6), (-30, -32, 1.5), 26)]
    K.campath(keys, nf, shake=0.02)


def s07_town(nf):
    """妃と女官で2000人、宦官を足すと3000人：上から見た、人がいっぱいの町。"""
    world()
    rr = random.Random(7)
    for k in range(140):
        x, y = rr.uniform(-110, 110), rr.uniform(-85, 85)
        kind = "eunuch" if k % 3 == 0 else "lady"
        p = person((x, y, 0), rr.uniform(0, 360), kind, f"tw{k}", 40 + k)
        a = rr.uniform(0, 6.28)
        p.walk(1, nf, [(x, y, 0), (x + 6 * math.cos(a), y + 6 * math.sin(a), 0)], step=3)
    keys = [(0.0, (-40, -190, 120), (0, -10, 0), 26), (SC["dur"], (-30, -170, 105), (0, -5, 0), 26)]
    K.campath(keys, nf, shake=0.0)


def s08_rank(nf):
    """位：下は部屋ひとつ、中は建物ひとつ（光る線でかこむ）。"""
    world()
    a18, _ = lt(18)
    a19, _ = lt(19)
    outline_rect(85 - 16 + 2, -60 - 3.0, 4.0, 2.0, fr(a18), z=0.7, name="pk_room", width=0.3)
    outline_rect(25, 15, 17, 11, fr(a19), z=0.9, name="pk_mid", width=0.45)
    cut = a19 - 0.1
    keys = [(0.0, (75, -68.5, 2.4), (71, -62.5, 1.5), 24), (cut - 0.01, (74.6, -68.2, 2.3), (71, -62.5, 1.5), 26),
            (cut, (52, -22, 22), (25, 15, 2), 26), (SC["dur"], (50, -18, 20), (25, 15, 2), 26)]
    K.campath(keys, nf, shake=0.01, cuts=[cut])


def s09_palace(nf):
    """上の位は宮殿をまるごと。上の4人が四夫人（4つの宮殿を光る線で）。"""
    world()
    a21, _ = lt(21)
    outline_rect(PALACES[0][0], PALACES[0][1], 48, 38, fr(0.2), z=1.0, name="pk0", width=1.0)
    for k, (cx, cy) in enumerate(PALACES[1:]):
        outline_rect(cx, cy, 48, 38, fr(a21 + 0.15 * k), z=1.0, name=f"pk{k + 1}", width=1.0)
    keys = [(0.0, (-110, 0, 45), (-75, 50, 2), 26), (lt(21)[0] - 0.1, (-100, -10, 60), (-70, 45, 2), 26),
            (lt(21)[0], (0, -230, 200), (0, 10, 0), 26), (SC["dur"], (0, -215, 190), (0, 10, 0), 26)]
    K.campath(keys, nf, shake=0.0, cuts=[lt(21)[0]])


def dining(cx, cy, name="tb", silver=False):
    """食卓：赤い机に、ごはん・おかずの器とさじ。"""
    box((2.2, 1.2, 0.08), (cx, cy, 0.75), M("table"), f"{name}_top")
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.08, 0.08, 0.72), (cx + sx * 1.0, cy + sy * 0.5, 0.36), M("table"), f"{name}_leg")
    bowls = []
    for k, (dx, dy, m) in enumerate(((-0.6, 0.1, "rice"), (0.0, 0.15, "food"), (0.6, 0.1, "food"))):
        b = K.obj(K.cyl_mesh(0.14, 0.09, 0.09, 16), M("silver") if silver else M("plaster"), None, (cx + dx, cy + dy, 0.79), name=f"{name}_bowl{k}")
        K.obj(K.ellip_mesh(0.12, 0.12, 0.04, 12, 6), M(m), b, (0, 0, 0.08), name=f"{name}_in{k}")
        bowls.append(b)
    return bowls


def s10_poison(nf):
    """争いが起きると、料理に毒を入れられる。犯人は中にいるかもしれない。"""
    world(houses=False)
    hall(0, 8, 14, 10, 4.0, 0, "room", "gold")
    bowls = dining(0, -8)
    a23, _ = lt(23)
    th = person((0.5, -6.9, 0), 185, "thief", "hand", 9)
    th.stand(1)
    th.stand(fr(a23), shR=(70, 0), elR=20, spine=-15)
    vial = K.obj(K.cyl_mesh(0.03, 0.03, 0.12, 10), M("poison"), None, (0, 0, 0), name="vial")
    th.hold(vial, "R", (0, 0, -0.05))
    for k in range(6):
        d = K.obj(K.ellip_mesh(0.02, 0.02, 0.03, 8, 6), M("poison"), None, (0.0, -7.85, 1.3), name=f"drop{k}", shadow=False)
        f0 = fr(a23 + 0.2 + 0.12 * k)
        K.show(d, f0, f0 + 8)
        K.key_loc(d, f0)
        d.location = (0.0, -7.85, 0.86)
        K.key_loc(d, f0 + 7)
    th.walk(fr(lt(24)[0]), nf, [(0.5, -6.9, 0), (6, -2, 0)])
    keys = [(0.0, (-1.4, -10.4, 1.6), (0.2, -7.5, 1.1), 32), (SC["dur"], (-1.2, -10.1, 1.55), (0.2, -7.5, 1.1), 34)]
    K.campath(keys, nf, shake=0.01)
    _ = bowls


def s11_taster(nf):
    """先に食べて確かめる毒見役：お妃さま（奥）の前で、毒見役が先にひと口。"""
    world(houses=False)
    hall(0, 8, 14, 10, 4.0, 0, "room", "gold")
    dining(0, -8)
    lady = person((0, -6.4, 0), 180, "lady", "kisaki", 2, col=(0.85, 0.75, 0.45))
    lady.stand(1, shL=(10, 10), shR=(10, 10))
    t = person((1.6, -8.0, 0), 90, "lady", "taster", 1, col=(0.55, 0.70, 0.80))
    sp = K.obj(K.cyl_mesh(0.012, 0.012, 0.2, 8), M("silver"), None, (0, 0, 0), name="spoon")
    t.hold(sp, "R", (0, 0, -0.05), (90, 0, 0))
    a = fr(0.4)
    t.stand(1, shR=(20, 0), elR=20, spine=-5)
    t.stand(a, shR=(60, 0), elR=60, spine=-20)
    t.stand(a + 10, shR=(80, 0), elR=120, spine=-5, neck=-5)
    t.stand(a + 22, shR=(60, 0), elR=60, spine=-20)
    t.stand(a + 32, shR=(80, 0), elR=120, spine=-5, neck=-5)
    keys = [(0.0, (3.4, -12.2, 1.8), (0.6, -7.6, 1.2), 30), (SC["dur"], (3.1, -11.8, 1.75), (0.6, -7.6, 1.2), 32)]
    K.campath(keys, nf, shake=0.01)


def s12_silver(nf):
    """食器は銀：ある毒にふれると黒くなる（毒のしずく → 銀のさじが黒く）。"""
    world(houses=False)
    hall(0, 8, 14, 10, 4.0, 0, "room", "gold")
    bowls = dining(0, -8, silver=True)
    a28, _ = lt(28)
    sp = K.obj(K.cyl_mesh(0.02, 0.012, 0.32, 10), M("silver"), None, (0.0, -7.85, 0.95), (0.4, 0, 0), name="spoon")
    m = M("silver")
    b = m.node_tree.nodes["Principled BSDF"]
    f0 = fr(a28 + 0.4)
    b.inputs["Base Color"].default_value = (0.85, 0.86, 0.88, 1)
    b.inputs["Base Color"].keyframe_insert("default_value", frame=f0)
    b.inputs["Roughness"].keyframe_insert("default_value", frame=f0)
    b.inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1)
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Base Color"].keyframe_insert("default_value", frame=f0 + 20)
    b.inputs["Roughness"].keyframe_insert("default_value", frame=f0 + 20)
    for k in range(4):
        d = K.obj(K.ellip_mesh(0.02, 0.02, 0.03, 8, 6), M("poison"), None, (0.0, -7.85, 1.4), name=f"drop{k}", shadow=False)
        f1 = fr(a28 - 0.2 + 0.12 * k)
        K.show(d, f1, f1 + 8)
        K.key_loc(d, f1)
        d.location = (0.0, -7.85, 0.98)
        K.key_loc(d, f1 + 7)
    keys = [(0.0, (0.9, -9.1, 1.35), (0.0, -7.85, 0.9), 40), (SC["dur"], (0.8, -8.9, 1.3), (0.0, -7.85, 0.9), 44)]
    K.campath(keys, nf, shake=0.004)
    _ = (bowls, sp)


def s13_done(nf):
    """完成：空から ぐるっと見わたす。"""
    world()
    rr = random.Random(13)
    for k in range(60):
        x, y = rr.uniform(-110, 110), rr.uniform(-85, 85)
        p = person((x, y, 0), rr.uniform(0, 360), "lady" if k % 3 else "eunuch", f"dn{k}", 90 + k)
        p.stand(1)
    keys = [(0.0, (-300, -260, 170), (0, 0, 0), 26), (SC["dur"] * 0.5, (-180, -330, 150), (0, 0, 0), 26),
            (SC["dur"], (-40, -360, 140), (0, 0, 0), 26)]
    K.campath(keys, nf, shake=0.0)


def s14_out(nf):
    """ただし 中の人も外に出られない：内側の門の前の女の人。門が閉まり、跳ね橋が上がる（動画の頭にもなる）。"""
    o = world()
    a33, _ = lt(33)
    set_doors(o["igate"], 1, True)
    set_doors(o["igate"], fr(a33), True)
    set_doors(o["igate"], fr(a33 + 0.6), False)
    set_doors(o["gate"], 1, True)
    set_bridge(o["bridge"], 1, True)
    set_bridge(o["bridge"], fr(a33 + 0.2), True)
    set_bridge(o["bridge"], fr(a33 + 1.0), False)
    gy = -WY + IG
    p = person((0, gy + 6, 0), 180, "lady", "out", 0)
    p.walk(1, fr(a33), [(0, gy + 8, 0), (0, gy + 2, 0)])
    p.stand(fr(a33) + 2, shL=(40, 10), shR=(40, 10), elL=30, elR=30)
    p.stand(nf, shL=(80, 10), shR=(80, 10), elL=20, elR=20, spine=-5)
    keys = [(0.0, (3, gy + 10, 2.2), (0, gy - 4, 2.0), 28), (SC["dur"], (2.8, gy + 9, 2.1), (0, gy - 4, 2.0), 28)]
    K.campath(keys, nf, shake=0.02)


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
