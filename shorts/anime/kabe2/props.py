"""既存の小道具と効果。"""

import random
import kit as K
from landscape import DC, DR, WH, D2R, bpy, mat, wall_mesh
import math
import bmesh
from mathutils import Vector

PART = {}


def M(k):
    if k == "flash":
        return K.glow("flash", (1.0, 0.69, 0.25), 14)
    if k == "bar":
        return K.glow("ruler", (1, 1, 1), 3)
    return mat({"darkwood": "timber", "steel": "sill", "stakewood": "sap", "rock": "shale"}.get(k, k))


def box(size, loc, m, name="b", parent=None, rot=(0, 0, 0), shadow=True):
    return K.obj(K.box_mesh(*size), m, parent, loc, rot, name=name, shadow=shadow)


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
    K.marker(name, (h * (0.09 if name == "bar60" else -0.09), 0, h * 0.5), root)
    if f_full:
        grow_z(root, f_on, f_full)
    elif f_on > 1:
        K.show(root, f_on)
    return root


# ---------- 小道具 ----------
SOLDIER = dict(top=(0.14, 0.20, 0.33), bottom=(0.24, 0.24, 0.26), sleeves="long", shoes=(0.10, 0.07, 0.05))


def cannon(loc, face, tilt=-55.0, name="cn"):
    """壁の上の大砲：台（車輪つき）と、下を向く砲身。root を返す（砲身は .barrel）。"""
    root = K.empty(loc, None, name)
    root.rotation_euler = (0, 0, face * D2R)
    box((1.8, 2.6, 0.8), (0, 0, 0.6), M("darkwood"), f"{name}_base", root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.obj(
                K.cyl_mesh(0.45, 0.45, 0.2, 14),
                M("darkwood"),
                root,
                (sx * 1.0, sy * 0.8, 0.45),
                (0, 90 * D2R, 0),
                name=f"{name}_wh",
            )
    for sx in (-1, 1):  # 壁の外の面より外へ乗り出す2本の腕。先の軸（耳）で砲身を支え、外向きから真下まで回せる
        box((0.3, 4.4, 0.5), (sx * 0.75, 2.7, 1.2), M("darkwood"), f"{name}_arm", root)
        box((0.3, 0.6, 1.6), (sx * 0.75, 0.9, 0.6), M("darkwood"), f"{name}_post", root)
        K.obj(
            K.cyl_mesh(0.22, 0.22, 0.5, 10),
            M("iron"),
            root,
            (sx * 0.55, 4.6, 1.2),
            (0, 90 * D2R, 0),
            name=f"{name}_pin",
        )
    piv = K.empty((0, 4.6, 1.2), root, f"{name}_piv")
    piv.rotation_euler = (tilt * D2R, 0, 0)
    K.obj(
        K.cyl_mesh(0.45, 0.33, 5.6, 16), M("iron"), piv, (0, -1.0, 0), (-90 * D2R, 0, 0), name=f"{name}_barrel"
    )
    K.obj(K.cyl_mesh(0.40, 0.40, 0.3, 16), M("iron"), piv, (0, 4.3, 0), (-90 * D2R, 0, 0), name=f"{name}_lip")
    K.obj(K.ellip_mesh(0.55, 0.6, 0.55), M("iron"), piv, (0, -1.0, 0), name=f"{name}_breech")
    PART[(root.name, "barrel")] = piv
    return root


def muzzle_flash(cn, f0, name="mf"):
    """撃った瞬間の光と けむり（砲口の先）。"""
    m = PART[(cn.name, "barrel")]
    fl = K.obj(K.ellip_mesh(1.4, 2.2, 1.4), M("flash"), m, (0, 5.4, 0), name=f"{name}_fl", shadow=False)
    K.show(fl, f0, f0 + 4)
    return fl


def smoke(loc, f0, n=10, size=4.0, seed=1, col=(0.62, 0.58, 0.52), life=50, rise=6.0, spread=6.0, name="dust"):
    """砂ぼこり：ふくらみながら薄くなる玉。"""
    return K.smoke_puffs(
        loc, f0, n=n, seed=seed, col=col, size=size, rise=rise, life=life, spread=spread, alpha=0.75, name=name
    )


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
        for c in cuts:  # 平らな割れ面：ある向きより外は切り落とす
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
    tx = bpy.data.textures.new(f"{name}_tx", "VORONOI")
    tx.noise_scale = 0.35
    dm = o.modifiers.new("chips", "DISPLACE")
    dm.texture = tx
    dm.texture_coords = "LOCAL"
    dm.strength = 1.1
    dm.mid_level = 0.6
    return o


# ---------- 空撮の強調線 ----------
PINK = (1.0, 0.42, 0.52)


def outline_arc(c, r, a0, a1, f_on, z=WH + 0.6, width=1.6, name="pink"):
    """壁の上のふちを光るピンクの線でなぞる（参考元の「これが○○です」の強調）。"""
    n = max(12, int(abs(a1 - a0) / 3))
    pts = arc_pts(c, r, a0, a1, z, n)
    o = K.poly_curve(pts, width, K.glow(f"{name}_m", PINK, 4.0), name, cyclic=abs(a1 - a0) >= 359.9)
    K.show(o, f_on)
    return o


def arc_pts(c, r, a0, a1, z, n):
    return [
        (
            c[0] + r * math.cos((a0 + (a1 - a0) * k / n) * D2R),
            c[1] + r * math.sin((a0 + (a1 - a0) * k / n) * D2R),
            z,
        )
        for k in range(n + 1)
    ]


def on_ring(c, r, deg, z=0.0):
    a = deg * D2R
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def face_to(p, q):
    """p から q を向く face（0＝+y）。"""
    return math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))


def cannons_on_wall(f_pop=None, name="cn", f_tilt=None):
    """壁のふちに大砲を並べる。f_tilt があれば、はじめは外へ水平に突き出し、そこから真下へ向ける。"""
    cns = []
    for k, ang in enumerate(range(232, 310, 7)):
        p = on_ring(DC, DR + 1.6, ang, WH + 0.3)
        cn = cannon(
            p, ang - 90, 0 if f_tilt else -90, f"{name}{k}"
        )  # 砲身は壁の外を向く（腕の先の軸は外の面より約1.2m外）
        if f_pop:
            K.show(cn, f_pop + 3 * k, pop=4)
        if f_tilt:
            pv = PART[(cn.name, "barrel")]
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
            K.show(o, f_on)
        out.append(o)
    for k in range(70):
        ang = 200 + 2 * k
        sl = box(
            (0.5, 3.0, 0.2),
            on_ring(DC, DR + 1.6, ang, WH + 0.1),
            M("darkwood"),
            f"sleeper{k}",
            rot=(0, 0, (ang - 90) * D2R),
        )
        if f_on:
            K.show(sl, f_on + k // 6)
    return out


def cage(c, w=26.0, d=30.0, h=30.0, name="cage", f_grow=None):
    """門の外の檻：丸太の柱と横木。奥（門の前）に、おとりの人が入る小さな鉄の部屋。上に落とす槌（四角い大きな重り）。"""
    root = K.empty(c, None, name)
    for sx in (-1, 1):
        for k in range(int(d / 3.0) + 1):
            K.obj(
                K.cyl_mesh(0.55, 0.5, h, 10),
                M("wood"),
                root,
                (sx * w / 2, -d / 2 + 3.0 * k, 0),
                name=f"{name}_ps",
            )
    for z in (h * 0.35, h * 0.7, h):
        for sx in (-1, 1):
            box((1.0, d + 1.2, 1.0), (sx * w / 2, 0, z), M("darkwood"), f"{name}_rs", root)
    for yy in (-d / 2, d / 2 - 2):
        box((w + 1.2, 1.4, 1.4), (0, yy, h), M("darkwood"), f"{name}_beam", root)
    booth = K.empty((0, d / 2 - 4, 0), root, f"{name}_booth")
    box((8.0, 5.0, 0.6), (0, 0, 0.3), M("iron"), f"{name}_bf", booth)
    box((8.0, 5.0, 0.6), (0, 0, 4.6), M("iron"), f"{name}_bt", booth)
    for k in range(9):
        K.obj(K.cyl_mesh(0.12, 0.12, 4.2, 6), M("iron"), booth, (-4 + k, -2.5, 0.5), name=f"{name}_bb")
    for sx in (-1, 1):
        for k in range(5):
            K.obj(
                K.cyl_mesh(0.12, 0.12, 4.2, 6),
                M("iron"),
                booth,
                (sx * 4, -2.5 + 1.25 * k, 0.5),
                name=f"{name}_bs",
            )
    ham = K.empty((0, 2.0, h + 4), root, f"{name}_ham")  # 杭の束（先は鉄のとがり）。上に重り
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
    PART[(root.name, "hammer")] = ham
    PART[(root.name, "booth")] = booth
    if f_grow:
        grow_z(root, f_grow[0], f_grow[1])
    return root


def uv_box(o):
    """箱に UV（メートル）をつけて、石の模様が出るようにする。"""
    me = o.data.copy()
    o.data = me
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
