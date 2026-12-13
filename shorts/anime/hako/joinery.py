"""背負い箱。底の中心が原点、扉は -Y 側。寸法は m。"""

from math import cos, sin, pi, tau
import kit as K
from kit import bpy, fr
from mathutils import Vector
from stage import Shader, rgb, ball, box, cyl, line, grid, mesh

HALF = pi / 2
VENTS = (-0.072, 0, 0.072)
H = 0.404


def keys(obj, prop, *pairs):
    for t, value in pairs:
        setattr(obj, prop, value)
        obj.keyframe_insert(prop, frame=fr(t))


def move(o, *pairs):
    keys(o, "location", *pairs)


def turn(o, *pairs):
    keys(o, "rotation_euler", *pairs)


def size(o, *pairs):
    keys(o, "scale", *((t, (s, s, s) if isinstance(s, (float, int)) else s) for t, s in pairs))


def bump(s, v, height):
    bp = s.node("Bump")
    bp.inputs["Strength"].default_value = 0.3
    bp.inputs["Distance"].default_value = height
    s.link(v, bp.inputs["Height"])
    s.link(bp.outputs[0], s.bs.inputs["Normal"])


# 板目。髄からの距離に木の曲がりを足し、年輪と繊維を別々の縮尺で重ねる。
WOODS = {
    "lining": ("492113", "86482a", "bb7341"),
    "pine": ("66331a", "a66539", "d99858"),
    "cedar": ("ba7243", "e9ac67", "ffdc98"),
    "lacquer": ("350b08", "842212", "d45425"),
    "bench": ("311811", "603722", "a86a3a"),
    "dark": ("1b0b09", "381711", "74331c"),
}


def wood(kind, axis="z", seed=0, brush=None):
    name = f"board.{kind}.{axis}.{seed}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = K.mat(name, (0.2, 0.1, 0.05), 0.57)
    s = Shader(m)
    coord = s.node("TexCoord").outputs["Object"]
    p = s.node("VectorMath", coord, (0.21 * seed, 0.33 * seed, 0.078 * seed), operation="ADD").outputs[0]
    along = {"x": (0.7, 8, 8), "y": (8, 0.7, 8), "z": (8, 8, 0.7)}[axis]
    noise = s.noise(s.scale(p, along), 1.9, 3)
    # 柾目と山形の板目が混じるよう、板ごとに髄の位置を変える。
    delta = [
        (0.034 * sin(seed * 3.79), 0.06 * cos(seed * 3.21), 0.12 * sin(seed * 5.5))[i] for i in range(3)
    ]
    q = s.node("VectorMath", coord, delta, operation="ADD").outputs[0]
    radius = s.node(
        "VectorMath", s.scale(q, [a if a == 8 else 1.32 for a in along]), operation="LENGTH"
    ).outputs[1]

    def math(op, a, b=None):
        return s.node("Math", a, b, operation=op).outputs[0]

    rings = math("SINE", math("ADD", math("MULTIPLY", radius, 62), math("MULTIPLY", noise, 9)))
    grain = s.noise(s.scale(p, along), 21, 2)
    v = math("ADD", math("MULTIPLY", rings, 0.093), s.mix(noise, grain, 0.37, "MIX"))

    def tint(k):
        a, b, c = map(rgb, WOODS[k])
        return s.ramp(v, [(0.246, a), (0.43, b), (0.56, c), (0.68, b), (0.74, a)])

    bs = s.bs.inputs
    if brush:
        # はけの毛先を基準に、塗り境を木の繊維に沿ってわずかに乱す。
        z = s.node("SeparateXYZ", s.node("TexCoord", object=brush).outputs["Object"]).outputs[2]
        wet = s.node(
            "MapRange", math("ADD", z, math("MULTIPLY", grain, 0.017)), 0.005, 0.009, 0.0, 1.0
        ).outputs[0]
        s.link(s.mix(tint("cedar"), tint("lacquer"), wet, "MIX"), bs[0])
        s.link(s.node("MapRange", wet, 0.0, 1.0, 0.54, 0.245).outputs[0], bs["Roughness"])
        s.link(wet, bs["Coat Weight"])
    else:
        s.link(tint(kind), bs[0])
        if kind == "lacquer":
            bs["Roughness"].default_value = 0.255
            bs["Coat Weight"].default_value = 0.78
    bs["Coat Roughness"].default_value = 0.17
    bump(s, grain, 0.00048 if kind != "bench" else 0.0015)
    return m


def surface(kind):
    name = "finish." + kind
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    a, b, rough, metal = {
        "iron": ("0a0d13", "393635", 0.345, 0.74),
        "bronze": ("66321a", "f2bd5c", 0.28, 0.68),
        "flax": ("79492a", "ecc788", 0.81, 0),
        "thread": ("d79951", "fff0ba", 0.78, 0),
        "indigo": ("081728", "2b5360", 0.91, 0),
        "pad": ("84341d", "e88f48", 0.86, 0),
        "linen": ("916d4e", "ffeecc", 0.84, 0),
        "rock": ("25242a", "928470", 0.82, 0),
        "moss": ("1c260c", "829036", 0.94, 0),
    }[kind]
    m = K.mat(name, rgb(b), rough)
    s = Shader(m)
    s.bs.inputs["Metallic"].default_value = metal
    p = s.node("TexCoord").outputs["Object"]
    if metal or kind in ("rock", "moss"):
        g = s.noise(p, 42 if metal else 15, 5)
        fine = s.noise(p, 380 if metal else 113, 2)
        if not metal:
            g = s.mix(g, fine, 0.49, "MIX")
        bump(s, fine, 0.00062 if metal else 0.027)
    else:
        warp = s.noise(s.scale(p, (1, 1, 0.11)), 570, 1)
        weft = s.noise(s.scale(p, (0.14, 1, 1)), 470, 1)
        g = s.mix(warp, weft, 0.45, "MIX")
        bump(s, g, 0.0019)
        s.bs.inputs["Sheen Weight"].default_value = 0.18
    s.link(s.ramp(g, [(0.29, rgb(a)), (0.69, rgb(b))]), s.bs.inputs[0])
    return m


def stud(p, x, y, z, side=0, r=0.0045):
    ball(p, (x, y, z), (r, r * 0.56, r), surface("bronze"), (0, 0, side * HALF), n=12)


def arc(p, c, r, w, m, axis=1):
    pts = []
    for i in range(48):
        a = tau * i / 48
        d = [r * cos(a), r * sin(a)]
        d.insert(axis, 0)
        pts.append(Vector(c) + Vector(d))
    return line(p, pts, w, m, True)


def braid(p, points, r, animated=None):
    # 沿線の法線と従法線を平行移動して麻の三つ撚りを作る。
    pts = list(map(Vector, points))
    laces = [[] for _ in range(3)]
    u = Vector((1, 0, 0))
    dist = 0.0
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        length = (b - a).length
        n = max(2, int(1 + length / r * 3))
        v = (b - a).normalized()
        if abs(u.dot(v)) > 0.99:
            u = Vector((0, 1, 0))
        w = v.cross(u).normalized()
        u = w.cross(v)
        for j in range(n):
            for k, path in enumerate(laces):
                t = (dist + length * j / n) / r * 1.33 + tau * k / 3
                path.append(a.lerp(b, j / n) + r * 0.46 * (cos(t) * u + sin(t) * w))
        dist += length
    for k, path in enumerate(laces):
        o = line(p, path, 0.59 * r, surface("flax" if k != 1 else "linen"))
        o.data.bevel_resolution = 0
        if animated:
            keys(o.data, "bevel_factor_end", (animated[0], 0.0), (animated[1], 1.0))


def pillow(p, c, d, m):
    # 丸い隅、ふくらみと縫い代。ローカル Z が厚み。
    root = K.empty(c, p)
    a, b, h = [v * 0.5 for v in d]

    def power(x):
        return (1 if x > 0 else -1) * abs(x) ** 0.34

    def row(z, q):
        pts = []
        for i in range(80):
            t = tau * i / 80
            f = q * (1 + 0.009 * sin(13 * t) + 0.007 * cos(21 * t))
            pts.append((a * f * power(cos(t)), b * f * power(sin(t)), h * (z + 0.027 * sin(11 * t))))
        return pts

    rows = [
        row(z, q)
        for z, q in [
            (-1, 0),
            (-0.94, 0.78),
            (-0.7, 0.95),
            (-0.22, 1),
            (0, 0.99),
            (0.22, 1),
            (0.7, 0.95),
            (0.94, 0.78),
            (1, 0),
        ]
    ]
    grid(root, rows, surface(m), True, 1)
    line(root, row(0, 1.005), 0.0021, surface("flax"), True)
    return root


def straps(root, wide=False, tie=None):
    indigo = surface("indigo")
    flax = surface("flax")
    if wide:
        pad = pillow(root, (0, 0.17, 0.29), (0.29, 0.41, 0.044), "indigo")
        pad.rotation_euler.x = -HALF
        for i in (-1, 0, 1):
            for j in (-1, 1):
                ball(pad, (i * 0.075, j * 0.085, 0.021), (0.008, 0.008, 0.003), flax)
    for j, s in enumerate((-1, 1)):
        x = s * 0.113
        for z in (0.084, 0.503):
            box(root, (x, 0.155, z), (0.071, 0.025, 0.029), wood("dark", "x"), 0.005)
            for k in (-1, 1):
                stud(root, x + k * 0.027, 0.168, z)
        if not wide:
            pts = [(x, 0.163, 0.503)]
            for i in range(49):
                a = pi * i / 48
                pts.append(
                    (x + s * 0.023 * sin(a), 0.17 + 0.152 * sin(a) ** 0.84, 0.2935 + 0.2095 * cos(a))
                )
            pts.append((x, 0.156, 0.084))
            t = tie + 0.25 * j if tie is not None else None
            braid(root, pts, 0.0075, (t, t + 0.64) if t is not None else None)
            for z in (0.084, 0.503):
                knot = K.empty((x, 0.173, z), root)
                for k in (-1, 0, 1):
                    arc(knot, (0, 0.008 * k, 0), 0.011, 0.0047, flax)
                braid(knot, [(0, 0, 0), (-s * 0.012, 0.013, -0.017), (-s * 0.017, 0.021, -0.047)], 0.006)
                if t is not None:
                    K.show(knot, fr(t + (0.61 if z < 0.3 else 0)), pop=4)
        else:
            # 帯の幅に沿って縁取りと左右の運針を通す。
            rows = []
            for i in range(65):
                a = i * pi / 64

                def edge(dx, b=0):
                    return (
                        x + dx + s * 0.055 * sin(a),
                        0.17 + (0.247 + b) * sin(a),
                        0.2935 + (0.2095 + b) * cos(a) + 0.047 * sin(2 * a),
                    )

                rows.append([edge(-0.031), edge(-0.022, 0.005), edge(0.022, 0.005), edge(0.031)])
            sheet = grid(root, rows, indigo)
            sheet.modifiers.new("帯芯", "SOLIDIFY").thickness = 0.008
            for k in (0, 3):
                line(root, [row[k] for row in rows], 0.0033, flax)
                for i in range(1, 63, 2):

                    def stitch(r):
                        return Vector(r[k]).lerp(Vector(r[3 - k]), 0.11) + Vector(
                            (0, 0.004 * sin(i * pi / 64), 0.004 * cos(i * pi / 64))
                        )

                    line(root, [stitch(r) for r in rows[i : i + 2]], 0.00085, surface("thread"))
            for i in (15, 18):
                line(
                    root, [Vector(v) + Vector((0, 0.005, 0.006)) for v in rows[i]], 0.004, surface("bronze")
                )


def vent_wall(root, m, holes, cloth):
    # 右側の一枚板に実際に貫通する丸穴をあける。内外の輪郭を筒で結ぶ。
    for node in m.node_tree.nodes:
        if node.type == "TEX_COORD":
            node.object = root
    for a, b in [(0.022, H - 0.036), (H + 0.036, 0.558)]:
        box(root, (0.178, 0, (a + b) / 2), (0.019, 0.25, b - a), m)
    for side in (-1, 1):
        box(root, (0.178, side * 0.1165, H), (0.019, 0.017, 0.072), m)
    for i, y in enumerate(VENTS):
        rings = []
        for x, rad in [
            (0.1685, None),
            (0.1685, 0.016),
            (0.170, 0.014),
            (0.186, 0.014),
            (0.1875, 0.016),
            (0.1875, None),
        ]:
            row = []
            for j in range(40):
                a = tau * j / 40
                r = rad or 0.036 / max(abs(cos(a)), abs(sin(a)))
                row.append((x, y + r * cos(a), H + r * sin(a)))
            rings.append(row)
        wall = grid(root, list(reversed(rings)), m, True)
        # 穴の面取りが平面の反射を歪めないよう板面を平滑化から外す。
        for face in wall.data.polygons:
            if abs(face.normal.x) > 0.999:
                face.use_smooth = False
        if holes is not None:
            plug = cyl(root, (0.1684, y, H), 0.0161, 0.0192, m, r=(0, HALF, 0))
            t = holes + i * 0.21
            size(plug, (t, 1), (t + 0.14, (0.001, 0.001, 1)))
        if cloth:
            arc(root, (0.1875, y, H), 0.0165, 0.0023, surface("iron"), 0)
    if cloth:
        panel = K.empty((0.165, 0, H), root)
        box(panel, (0, 0, 0), (0.005, 0.233, 0.081), surface("indigo"), 0.002)
        for k in (-1, 1):
            box(panel, (-0.003, 0, 0.035 * k), (0.004, 0.23, 0.006), surface("flax"), 0.001)
            for j in (-1, 1):
                stud(panel, -0.007, 0.106 * j, 0.035 * k, 1)
        return panel


def ironwork(root):
    iron = surface("iron")
    for s in (-1, 1):
        for z, h in [(0.106, 0.036), (0.479, 0.024)]:
            box(root, (s * 0.191, 0, z), (0.008, 0.296, h), iron, 0.002)
            for y in (-0.126, 0, 0.126):
                stud(root, s * 0.195, y, z, s)
        for k in (-1, 1):
            for z, d in [(0.003, 1), (0.577, -1)]:
                for w, h in [(0.055, 0.023), (0.023, 0.053)]:
                    box(root, (s * (0.194 - w / 2), k * 0.151, z + d * h / 2), (w, 0.007, h), iron, 0.0017)
                    box(root, (s * 0.192, k * (0.15 - w / 2), z + d * h / 2), (0.007, w, h), iron, 0.0017)
                stud(root, s * 0.182, k * 0.155, z + d * 0.042)
                stud(root, s * 0.196, k * 0.112, z + d * 0.012, s)


def door(root, attach=None):
    # 回転軸は左の縦框。板の縁を内側に一段落として引手をつける。
    hinge = K.empty((-0.164, -0.154, 0), root)
    p = K.empty((0.164, 0, 0), hinge)
    iron = surface("iron")
    box(p, (0, 0.014, 0.29), (0.32, 0.027, 0.522), wood("lacquer", "z", 2), 0.004)
    for s in (-1, 1):
        box(p, (s * 0.148, -0.002, 0.29), (0.024, 0.012, 0.52), wood("lacquer", "z", 4), 0.003)
        box(p, (0, -0.002, 0.29 + s * 0.246), (0.282, 0.012, 0.028), wood("lacquer", "x", 2), 0.003)
        for z in (0.106, 0.479):
            end = -0.054 if s < 0 else 0.121
            start = -0.158 if s < 0 else 0.158
            box(p, ((start + end) / 2, -0.011, z), (abs(start - end), 0.01, 0.031), iron, 0.004)
            for x in (start * 0.91, end):
                cyl(p, (x, -0.015, z), 0.019, 0.004, iron, r=(HALF, 0, 0), n=8)
                stud(p, x, -0.019, z, r=0.005)
            if s < 0:
                cyl(p, (-0.164, -0.008, z - 0.035), 0.008, 0.07, iron)
                for k in (-1, 1):
                    cyl(p, (-0.164, -0.008, z + k * 0.02), 0.009, 0.004, surface("bronze"))
    grip = K.empty((0.074, 0, 0.31), p)
    for y, r, material in [(-0.002, 0.049, iron), (-0.008, 0.037, surface("bronze")), (-0.01, 0.033, iron)]:
        cyl(grip, (0, y, 0), r, 0.006, material, r=(HALF, 0, 0), n=12)
    for i in range(4):
        stud(grip, 0.041 * sin(i * HALF), -0.009, 0.041 * cos(i * HALF), r=0.003)
    ball(grip, (0, -0.022, 0), (0.012, 0.018, 0.012), surface("bronze"))
    arc(grip, (0, -0.034, -0.034), 0.036, 0.006, iron)
    if attach is not None:
        move(grip, (attach, (0.074, -0.48, 0.31)), (attach + 0.39, (0.074, 0, 0.31)))
    return hinge


def latch(root, hinge):
    iron = surface("iron")
    keeper = K.empty((0.164, 0.154, 0), hinge)
    for x in (0.137, 0.177):
        base = keeper if x < 0.15 else root
        box(base, (x, -0.168, 0.384), (0.033, 0.013, 0.066), iron, 0.004)
        for k in (-1, 1):
            stud(base, x, -0.175, 0.384 + k * 0.024)
    bolt = K.empty((0.177, -0.183, 0.384), root)
    box(bolt, (-0.029, 0, 0), (0.084, 0.014, 0.019), surface("bronze"), 0.004)
    cyl(bolt, (0, -0.007, 0), 0.012, 0.006, iron, r=(HALF, 0, 0))
    stud(bolt, 0, -0.014, 0)
    box(keeper, (0.134, -0.184, 0.368), (0.022, 0.027, 0.013), iron, 0.003)
    return bolt, keeper


def roof(p):
    cap = K.empty((0, 0, 0.58), p)
    iron = surface("iron")
    slope = 0.26
    # 妻板で屋根の下の三角を塞ぐ。
    for y in (-0.145, 0.145):
        mesh(cap, [(-0.191, y, 0), (0.191, y, 0), (0, y, 0.058)], [(0, 1, 2)], wood("dark", "x"), False)
    for s in (-1, 1):
        wing = K.empty((s * 0.112, 0, 0.036), cap)
        wing.rotation_euler.y = s * slope
        for i in range(5):
            box(wing, (0, (i - 2) * 0.079, 0), (0.238, 0.079, 0.018), wood("dark", "x", i), 0.002)
        for y in (-0.199, 0.199):
            box(wing, (0, y, 0), (0.239, 0.009, 0.026), iron, 0.003)
            for x in (-0.089, 0.089):
                stud(wing, x, y * 1.024, 0)
        box(wing, (s * 0.115, 0, -0.004), (0.013, 0.41, 0.03), iron, 0.002)
        for y in (-0.135, 0.135):
            box(wing, (-s * 0.016, y, -0.017), (0.193, 0.026, 0.022), wood("dark", "x"), 0.002)
    cyl(cap, (0, 0.212, 0.069), 0.014, 0.424, iron, r=(HALF, 0, 0))
    for y in (-0.213, 0.213):
        stud(cap, 0, y, 0.069, r=0.009)
    return cap


class Chest:
    """stage は加工済みの話中の手順。演技が必要な部品は親を返す。"""

    def __init__(self, stage, *, cutaway=False, tie=None, holes=None, attach=None, brush=None, rig=True):
        p = self.root = K.empty(name="背負い箱")
        k = "lacquer" if stage >= 9 else "cedar" if stage >= 7 else "pine"

        # 断面撮影では内側の素地を見せる。漆を引くのは外側だけ。
        if cutaway and stage >= 9:
            k = "lining"

        def board(axis="z", j=0):
            return wood(k, axis, j, brush)

        self.boards = []
        for s in (-1, 1):
            z = 0.29 + s * 0.278
            box(p, (0, 0, z), (0.388, 0.30, 0.024), board("x", s), 0.004)
            for f in (-1, 1):
                box(p, (s * 0.176, f * 0.135, 0.29), (0.027, 0.026, 0.536), board("z", s + f), 0.003)
            if s == 1 and stage >= 12:
                self.mesh = vent_wall(p, board("z", 12), holes, stage >= 13)
            else:
                for i in range(3):
                    box(p, (s * 0.178, (i - 1) * 0.082, 0.29), (0.019, 0.082, 0.534), board("z", i), 0.0016)
        for i in range(5):
            x = 0.065 * (i - 2)
            box(p, (x, 0.133, 0.29), (0.0649 if stage >= 3 else 0.056, 0.022, 0.534), board("z", i), 0.0015)
            if not cutaway and stage < 10:
                self.boards.append(
                    box(
                        p,
                        (x, -0.133, 0.29),
                        (0.06495 if stage >= 3 else 0.056, 0.023, 0.534),
                        board("z", i),
                        0.0015,
                    )
                )
        if stage >= 3:
            # 接ぎ目の奥に羽目板を重ね、木口からの日差しを止める。
            box(
                p,
                (0, 0.118, 0.29),
                (0.334, 0.008, 0.534),
                wood("lining", "z", 1) if stage >= 9 else board("z", 1),
                0.001,
            )
            if stage < 10 and not cutaway:
                box(p, (0, -0.118, 0.29), (0.334, 0.008, 0.534), board("z", 2), 0.001)
        if stage >= 9:
            ironwork(p)
        if stage >= 10 and not cutaway:
            self.hinge = door(p, attach)
            if stage >= 11:
                existing = set(p.children)
                self.bolt, keeper = latch(p, self.hinge)
                self.latch_parts = (set(p.children) - existing) | {keeper}
        if stage >= 14:
            self.futon = pillow(p, (0, -0.005, 0.06), (0.318, 0.228, 0.072), "pad")
            for y in (-0.07, 0.07):
                line(
                    self.futon,
                    [(x, y, 0.035 - 0.006 * (x / 0.14) ** 6) for x in (-0.148, -0.125, 0, 0.125, 0.148)],
                    0.002,
                    surface("thread"),
                )
        if rig:
            self.ropes = K.empty(parent=p)
            straps(self.ropes, stage >= 15, tie)
        if stage >= 16:
            self.cap = roof(p)
