"""壁の町と郊外。寸法はメートル。小物はまとめ、反復する建物はメッシュを共有する。"""

import math
import os
import random
from math import cos, sin, pi, tau, hypot, atan2, radians

import kit as K
import bmesh
from mathutils import Vector, Euler

bpy = K.bpy
PH = os.path.join(os.path.dirname(__file__), "..", "assets", "polyhaven")
R, R2, R3 = 260.0, 185.0, 115.0
WH, WT, RF = 50.0, 10.0, 120.0
DR, DC = 90.0, (0.0, -R)
GATE = (0.0, -R - DR)
GATE_W, GATE_H = 15.0, 20.0


class Shader:
    def __init__(self, material):
        self.tree = material.node_tree
        self.bs = self.tree.nodes.get("Principled BSDF")

    def link(self, value, socket):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def node(self, kind, *args, **params):
        nd = self.tree.nodes.new("ShaderNode" + kind)
        for key, val in params.items():
            setattr(nd, key, val)
        for s, v in zip(nd.inputs, args):
            if v is not None:
                self.link(v, s)
        return nd

    def mix(self, a, b, fac=1.0, mode="MULTIPLY"):
        return self.node("MixRGB", fac, a, b, blend_type=mode).outputs[0]

    def ramp(self, x, stops):
        n = self.node("ValToRGB", x)
        cr = n.color_ramp
        cr.elements.remove(cr.elements[1])
        for i, (p, color) in enumerate(stops):
            e = cr.elements.new(p) if i else cr.elements[0]
            e.position, e.color = p, (*color, 1)
        return n.outputs[0]

    def noise(self, coord, scale, detail=3):
        nd = self.node("TexNoise")
        nd.inputs["Scale"].default_value = scale
        nd.inputs["Detail"].default_value = detail
        self.link(coord, nd.inputs["Vector"])
        return nd.outputs["Fac"]

    def scale(self, coord, xyz):
        return self.node("VectorMath", coord, xyz, operation="MULTIPLY").outputs[0]


# 反射色はリニア RGB。土壁と漆喰、葺き材は集落全体で共通の色域にする。
COLORS = dict(
    wood=(0.32, 0.153, 0.061),
    sap=(0.49, 0.269, 0.11),
    timber=(0.113, 0.054, 0.03),
    door=(0.22, 0.091, 0.032),
    iron=(0.064, 0.072, 0.083),
    brass=(0.57, 0.33, 0.095),
    rockface=(0.345, 0.31, 0.25),
    trim=(0.53, 0.464, 0.365),
    sill=(0.273, 0.24, 0.197),
    pane=(0.046, 0.082, 0.096),
    slate=(0.116, 0.144, 0.162),
    cloth=(0.043, 0.096, 0.122),
    brick=(0.39, 0.112, 0.046),
    tile=(0.49, 0.183, 0.079),
    clay=(0.296, 0.078, 0.042),
    lime=(0.81, 0.696, 0.509),
    ivory=(0.89, 0.812, 0.669),
    ochre=(0.71, 0.483, 0.275),
    canopy=(0.079, 0.151, 0.049),
    oak=(0.128, 0.215, 0.051),
    pine=(0.032, 0.093, 0.064),
    leaf=(0.201, 0.274, 0.079),
    hay=(0.44, 0.383, 0.139),
    reed=(0.251, 0.29, 0.059),
    moss=(0.093, 0.146, 0.031),
    earth=(0.38, 0.268, 0.158),
    flag=(0.076, 0.235, 0.284),
    shale=(0.25, 0.231, 0.202),
    stone=(0.4, 0.36, 0.32),
    meadow=(0.2, 0.27, 0.083),
)


def mat(key):
    if isinstance(key, bpy.types.Material):
        return key
    name = "valley." + key
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = K.mat(name, COLORS[key], 0.45 if key in ("iron", "brass", "pane") else 0.84)
    s = Shader(m)
    p = s.node("TexCoord").outputs["Object"]
    if key == "meadow":
        # 大きな草地、踏み荒らした土、小さな株の三つの縮尺を重ねる
        broad = s.noise(p, 0.027, 5)
        patch = s.noise(p, 0.39, 3)
        grain = s.noise(p, 7.4, 2)
        v = s.mix(s.mix(broad, patch, 0.31, "MIX"), grain, 0.24, "MIX")
        out = s.ramp(
            v,
            [
                (0.31, (0.036, 0.08, 0.023)),
                (0.411, (0.081, 0.152, 0.042)),
                (0.50, (0.173, 0.226, 0.056)),
                (0.563, (0.297, 0.291, 0.096)),
                (0.624, (0.372, 0.276, 0.154)),
                (0.70, (0.203, 0.134, 0.076)),
            ],
        )
    elif key == "stone":
        # UV は壁面に沿う実寸。広い色むらは別の周期にしてタイルの繰返しを消す。
        uv = s.node("TexCoord").outputs["UV"]
        coords = s.scale(uv, (0.197, 0.197, 1))
        tex = s.node("TexImage", coords)
        tex.image = bpy.data.images.load(
            os.path.join(PH, "castle_wall_varriation_diff.jpg"), check_existing=True
        )
        base = s.node("HueSaturation", 0.5, 0.32, 1.13, 1.0, tex.outputs[0]).outputs[0]
        tint = s.ramp(
            s.noise(uv, 0.076, 4),
            [
                (0.24, (0.5, 0.425, 0.363)),
                (0.48, (0.93, 0.831, 0.726)),
                (0.63, (1.04, 1.02, 0.985)),
                (0.81, (0.78, 0.619, 0.487)),
            ],
        )
        out = s.mix(base, tint)
        # 用途の近い凹凸は一枚の法線マップで出す
        nm = s.node("TexImage", coords)
        nm.image = bpy.data.images.load(os.path.join(PH, "castle_wall_varriation_nor.jpg"), check_existing=True)
        nm.image.colorspace_settings.name = "Non-Color"
        s.link(s.node("NormalMap", 0.75, nm.outputs[0]).outputs[0], s.bs.inputs["Normal"])
    elif key in (
        "wood",
        "sap",
        "timber",
        "door",
        "earth",
        "rockface",
        "shale",
        "tile",
        "brick",
        "clay",
        "slate",
        "sill",
        "trim",
    ):
        if key in ("wood", "sap", "door", "timber"):
            p = s.scale(p, (5, 5, 0.53))
        fac = s.noise(p, 0.55 if key == "shale" else 2.3)
        out = s.mix((*COLORS[key], 1), s.ramp(fac, [(0.26, (0.48, 0.44, 0.4)), (0.73, (1.43, 1.39, 1.34))]))
        if key in ("shale", "earth"):
            out = s.mix(out, s.noise(p, 12, 3), 0.47)
    else:
        return m
    s.link(out, s.bs.inputs["Base Color"])
    return m


def light(az=225):
    sun = K.daylight(elev=39, az=az, strength=5.3, col=(1.0, 0.858, 0.684), cam_sky=None)
    sun.data.angle = radians(3.6)
    w = bpy.context.scene.world
    s = Shader(w)
    bg = s.tree.nodes["Background"]
    coord = s.node("TexCoord").outputs["Generated"]
    env = s.node("TexEnvironment", coord)
    env.image = bpy.data.images.load(os.path.join(PH, "sky.hdr"), check_existing=True)
    elev = s.node("SeparateXYZ", coord).outputs[2]
    haze = s.node("MapRange", elev, 0.04, 0.28, 0.93, 0.02).outputs[0]
    s.link(s.mix(env.outputs[0], (0.31, 0.39, 0.5, 1), haze, "MIX"), bg.inputs[0])
    bg.inputs[1].default_value = 2.62
    w.cycles.sampling_method = "NONE"


def skylight(far=False):
    """直射は Cycles。拡散天空光は短距離の遮蔽と法線で近似。霧は視線距離で合成。"""
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        m.cycles.emission_sampling = "NONE"
        s = Shader(m)
        b = s.bs
        if not b or not b.outputs[0].is_linked:
            continue
        color = b.inputs["Base Color"]
        base = color.links[0].from_socket if color.links else tuple(color.default_value)
        n = s.node("NewGeometry").outputs["Normal"]
        z = s.node("SeparateXYZ", n).outputs[2]
        fill = s.node("MapRange", z, -1.0, 1.0, 0.27, 0.65).outputs[0]
        ao = s.node("AmbientOcclusion", samples=1)
        ao.inputs["Distance"].default_value = 2.4
        occ = s.node("MapRange", ao.outputs["AO"], 0.0, 1.0, 0.27, 1.0).outputs[0]
        f = s.node("Math", fill, occ, operation="MULTIPLY").outputs[0]
        d = s.node("CameraData").outputs["View Distance"]
        fade = s.node("MapRange", d, *((780, 3200) if far else (68, 1170)), 0.0, 0.92).outputs[0]
        direct = s.mix(base, (0, 0, 0, 1), fade, "MIX")
        ambient = s.mix(s.mix(base, (0.82, 0.919, 1.08, 1)), f)
        s.link(direct, color)
        s.link(s.mix(ambient, (0.687, 0.814, 0.968, 1), fade, "MIX"), b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
        b.inputs["Specular IOR Level"].default_value = 0.24


class Batch:
    """同じ座標系の部品を一つの mesh に。インスタンスは実寸で生成した後に配置する。"""

    def __init__(self):
        self.v, self.faces, self.ids, self.palette = [], [], [], {}

    def add(self, verts, faces, m):
        i = len(self.v)
        self.v.extend(verts)
        self.faces.extend(tuple(i + k for k in f) for f in faces)
        self.ids.extend([self.palette.setdefault(m, len(self.palette))] * len(faces))

    def box(self, c, dims, m, rot=None):
        x, y, z = c
        w, d, h = (a * 0.5 for a in dims)
        corners = [
            (-w, -d, -h),
            (w, -d, -h),
            (w, d, -h),
            (-w, d, -h),
            (-w, -d, h),
            (w, -d, h),
            (w, d, h),
            (-w, d, h),
        ]
        if rot:
            a = Euler(rot).to_matrix()
            corners = [a @ Vector(q) for q in corners]
        self.add(
            [(x + i, y + j, z + k) for i, j, k in corners],
            ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)),
            m,
        )

    def cone(self, c, r, top, h, m, n=8):
        x, y, z = c
        vs = [
            (x + q * cos(tau * i / n), y + q * sin(tau * i / n), zz)
            for q, zz in ((r, z), (top, z + h))
            for i in range(n)
        ]
        self.add(
            vs,
            [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
            + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
            m,
        )

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.faces)
        for k in self.palette:
            me.materials.append(mat(k))
        me.polygons.foreach_set("material_index", self.ids)
        me.update()
        return me

    def build(self, name, root=None, pos=(0, 0, 0), angle=0):
        return instance(self.mesh(name), pos, angle, root=root)


def instance(me, pos, angle=0, scale=(1, 1, 1), root=None):
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler.z, o.scale, o.parent = pos, angle, scale, root
    return o


def cottage(idx, close):
    name = f"gable_{idx}_{close}"
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    b = Batch()
    rnd = random.Random(idx + 15)
    roof = rnd.choice(["tile", "brick", "clay", "brick", "slate"])
    lime = rnd.choice(["lime", "ivory", "lime", "ochre"])
    h = rnd.uniform(5.6, 7.6)
    rise = rnd.uniform(2.7, 4.5)
    b.box((0, 0, h / 4), (6.62, 7.44, h / 2), lime)
    b.box((0, 0, h * 0.75), (7, 7.8, h / 2), lime)
    b.add(
        [(x, y, z) for y in (-3.9, 3.9) for x, z in ((-3.5, h), (3.5, h), (0, h + rise))],
        [(0, 1, 2), (5, 4, 3)],
        lime,
    )
    a = atan2(rise, 3.5)
    for side in (-1, 1):
        b.box(
            (side * 1.91, 0, h + rise - 1.91 * rise / 3.5 + 0.09),
            (3.96 / cos(a), 8.53, 0.26),
            roof,
            (0, a * side, 0),
        )
    b.box((0, 0, h + rise + 0.22), (0.32, 8.6, 0.32), roof)
    for y in ([rnd.uniform(-2.4, 2.4)] if idx % 5 else [-2.6, 2.6]):
        b.box((1.62, y, h + rise - 1), (0.79, 0.84, 3.75), "sill")
        b.box((1.62, y, h + rise + 0.79), (0.98, 1.04, 0.27), "brick")
    for side in (-1, 1):
        for x in (-2.25, 0, 2.25):
            b.box((x, side * 3.92, h * 0.739), (0.95, 0.12, 1.36), "pane")
            if close:
                b.box(
                    (x, side * 3.73, 1.36 if x else 1.11),
                    (1.03 if x else 1.43, 0.14, 1.3 if x else 2.24),
                    "pane" if x else "door",
                )
                b.box((x, side * 4.0, h * 0.739 - 0.7), (1.23, 0.26, 0.125), "timber")
                b.box((x, side * 4.0, h * 0.739), (0.079, 0.088, 1.39), "timber")
                b.box((x, side * 4.0, h * 0.739 + 0.11), (1.04, 0.088, 0.095), "timber")
        b.box((0, side * 3.95, h + rise * 0.33), (0.83, 0.13, 0.99), "pane")
        for x in (-3.39, -1.11, 1.11, 3.39):
            b.box((x, side * 3.92, 0.75 * h), (0.18, 0.18, 0.51 * h), "timber")
        if close:
            for x in (-3.2, -1.11, 1.11, 3.2):
                b.box((x, side * 3.77, h * 0.25), (0.172, 0.18, h * 0.5), "timber")
            for x in (-1, 1):
                b.box((x * 1.76, side * 3.95, h + 0.22 * rise), (0.17, 0.17, rise * 0.55), "timber")
                b.box((x * 2.36, side * 4.0, h * 0.585), (2.38, 0.15, 0.155), "timber", (0, -x * 0.42, 0))
                b.box((side * 3.55, x * 1.79, 0.75 * h), (0.18, 1.12, 1.4), "pane")
                b.box((side * 3.55, x * 1.79, 1.45), (0.18, 1.12, 1.41), "pane")
            for y in (-3.78, 0, 3.78):
                b.box((side * 3.53, y, 0.75 * h), (0.18, 0.19, h * 0.5), "timber")
            b.box((0, side * 3.94, h), (7, 0.21, 0.24), "timber")
    b.box((0, 0, h / 2), (7.24, 8.04, 0.3), "timber")
    if close:
        b.box((0, 0, 0.27), (6.84, 7.68, 0.54), "sill")
        b.box((0, 0, h * 0.98), (7.16, 8.08, 0.27), "timber")
        if idx % 2:
            b.box((0, -4.26, 2.49), (2.51, 1.58, 0.14), roof, (0.34, 0, 0))
    return b.mesh(name)


def spire(x, y):
    b = Batch()
    b.box((0, 0, 7.6), (7.5, 7.5, 15.2), "trim")
    for z in (9, 14.8):
        b.box((0, 0, z), (8, 8, 0.52), "sill")
    for i in (-1, 1):
        for j in (-1, 1):
            b.box((i * 1.37, j * 3.77, 12), (1.34, 0.1, 3.12), "pane")
            b.box((j * 3.77, i * 1.37, 12), (0.1, 1.34, 3.12), "pane")
    b.cone((0, 0, 15), 6, 0.1, 12, "slate", 8)
    b.cone((0, 0, 26), 0.27, 0.05, 2.6, "brass")
    b.build("belfry", pos=(x, y, 0))


def town(radius=R, district=False, appear=None, focus=None, keep_clear=None):
    """市街地。環状の路地の間に街区を作り、さらに放射状の街道と門の前をあける。"""
    rnd = random.Random(71 if district else 39)
    cy = -R if district else 0
    paving = Batch()
    limit = radius - 12
    rings = [18 + i * 12.1 for i in range(21) if 18 + i * 12.1 <= limit]
    for i, r in enumerate(rings):
        if radius == R and min(abs(r - R2), abs(r - R3)) < 12:
            continue
        a = -pi + rnd.random() * 0.09
        while a < (0 if district else pi):
            w = rnd.uniform(6.4, 8.45)
            arc = (w + rnd.uniform(0.98, 1.82)) / r
            x, y = r * cos(a), cy + r * sin(a)
            rot = a + pi / 2 + rnd.uniform(-0.075, 0.075)
            a += arc
            if district and (y > -R - 11 or abs(x) < 13):
                continue
            if not district and (min(abs(x), abs(y), abs(abs(x) - abs(y)) * 0.707) < 8 or a > pi + 0.01):
                continue
            if focus and hypot(x - focus[0], y - focus[1]) > focus[2]:
                continue
            if keep_clear and keep_clear(x, y):
                continue
            near = district or radius == RF or (focus and hypot(x - focus[0], y - focus[1]) < 85)
            if rnd.random() < 0.19:
                rot += pi / 2
            me = cottage(rnd.randrange(18), bool(near))
            o = instance(me, (x, y, 0), rot, (w / 7, rnd.uniform(0.89, 1.11), rnd.uniform(0.89, 1.21)))
            if appear:
                start = appear + rnd.randint(0, 14)
                K.key_scale(o, start + 7)
                K.key_scale(o, start, (0.001, 0.001, 0.001))
    if not district and not focus:
        spire(0, 0)
    for k in range(1 if district else 4):
        a = k * pi / 4
        length = radius if district else radius * 2
        paving.box(
            (0, cy - radius / 2 if district else 0, -0.052),
            (9 if district else 6, length, 0.14),
            "earth",
            (0, 0, a),
        )
    paving.build("streets")


def road():
    """草地と丘を同じ世界座標で塗り分ける。道端の草、二筋の轍まで地形に沿う。"""
    s = Shader(mat("meadow"))
    p = s.node("NewGeometry").outputs["Position"]
    x, y, _ = s.node("SeparateXYZ", p).outputs

    def calc(op, *args):
        return s.node("Math", *args, operation=op).outputs[0]

    def remap(a, lo, hi, out1=0.0, out2=1.0):
        return s.node("MapRange", a, lo, hi, out1, out2).outputs[0]

    d = calc("SUBTRACT", GATE[1], y)
    bend = calc("MULTIPLY", remap(d, 43, 184, 0, 20), calc("SINE", calc("MULTIPLY", d, 0.016)))
    dx = calc("ABSOLUTE", calc("SUBTRACT", x, bend))
    variation = s.noise(p, 0.92)
    margin = calc("ADD", dx, remap(variation, 0.23, 0.77, -0.97, 0.97))
    mask = calc("MULTIPLY", remap(margin, 4.04, 5.85, 1, 0), remap(d, -14, -6))
    rut = remap(calc("ABSOLUTE", calc("SUBTRACT", dx, 2.41)), 0.19, 0.71, 1.0, 0.0)
    dirt = s.ramp(
        s.noise(p, 3.33),
        [(0.25, (0.235, 0.145, 0.087)), (0.53, (0.419, 0.297, 0.18)), (0.77, (0.59, 0.445, 0.3))],
    )
    dirt = s.mix(dirt, (0.68, 0.656, 0.59, 1), rut)
    color = s.bs.inputs["Base Color"]
    s.link(s.mix(color.links[0].from_socket, dirt, mask, "MIX"), color)

    rng = random.Random(365)
    for _ in range(41):
        x, y = rng.choice((-1, 1)) * rng.uniform(17, 46), GATE[1] - rng.uniform(96, 213)
        if abs(x) > 25:
            tree(x, y, rng.uniform(0.57, 1.4), rng.randrange(9), hill_z(x, y) - 0.47)


def fence():
    rnd = random.Random(35)
    b = Batch()
    n = int(tau * RF / 0.53)
    for i in range(n):
        a = tau * i / n
        x, y = RF * cos(a), RF * sin(a)
        h = rnd.uniform(2.25, 2.48)
        m = rnd.choice(["door", "wood", "wood", "timber"])
        b.cone((x, y, 0), 0.272, 0.254, h, m)
        b.cone((x, y, h), 0.255, 0.042, 0.42, "sap")
        if not i % 4:
            for z in (0.67, 1.98):
                b.box((x * 1.0024, y * 1.0024, z), (2.21, 0.19, 0.234), "timber", (0, 0, a + pi / 2))
    b.build("palisade")


def hill_z(x, y):
    r = hypot(x, y)
    return K.smooth((r - 385) / 580) * (
        68
        + 37 * cos(x * 0.012 + y * 0.007)
        + 21 * sin(y * 0.019 - x * 0.008)
        + 10 * sin(x * 0.041) * cos(y * 0.031)
        + 6 * cos(x * 0.061 + y * 0.054)
    )


def woods():
    b = Batch()
    rnd = random.Random(309)
    # 緩い尾根とその先の山並み
    n = 176
    for j in range(71):
        for i in range(n):
            a = i * tau / n
            r = 360 + j * 22
            x, y = cos(a) * r, sin(a) * r
            b.v.append(
                (
                    x,
                    y,
                    hill_z(x, y) + K.smooth((j - 38) / 27) * (75 + 61 * cos(17 * a) + rnd.random() * 59) - 0.13,
                )
            )
            if j:
                p, q = j * n + i, j * n + (i + 1) % n
                b.faces.append((p - n, q - n, q, p))
                b.ids.append(0)
    b.palette["meadow"] = 0
    b.build("hills")
    for _ in range(128):
        a = rnd.random() * tau
        r = rnd.uniform(351, 1010)
        cx, cy = cos(a) * r, sin(a) * r
        for _ in range(rnd.randrange(7, 30)):
            x, y = cx + rnd.gauss(0, 30), cy + rnd.gauss(0, 30)
            if hypot(x, y) < 301 or hypot(x, y + R) < 127 or abs(x) < 33:
                continue
            tree(x, y, rnd.uniform(0.55, 1.6), rnd.randrange(9), hill_z(x, y) - 0.65)


def tree(x, y, h, k, z=0):
    name = f"tree{k}"
    if name not in bpy.data.meshes:
        b = Batch()
        b.cone((0, 0, 0), 0.33, 0.13, 5, "timber", 6)
        rnd = random.Random(k * 11)
        if k % 3 == 0:
            for j in range(4):
                b.cone((0, 0, 1.8 + j * 1.65), 2.34 - 0.4 * j, 0.07, 4.4, "pine" if j < 3 else "canopy", 8)
        else:
            for j in range(8):
                a = j * 2.4
                r = rnd.uniform(1.32, 2.09)
                u, v, w = cos(a) * 1.74, sin(a) * 1.74, 4.3 + j * 0.47
                m = rnd.choice(["canopy", "oak", "oak", "leaf"] if k % 2 else ["pine", "oak", "canopy"])
                b.cone((u, v, w - 1.52), 0.34, r, 1.23, m, 6)
                b.cone((u, v, w - 0.29), r, r * 0.76, 1.4, m, 6)
                b.cone((u, v, w + 1.11), r * 0.76, 0.23, 0.92, m, 6)
        b.mesh(name)
    instance(bpy.data.meshes[name], (x, y, z), x, (h, h, h))


def pasture(cx, cy, roadway=False, extent=42):
    """低いカメラの近くは穂と草の束まで立体にする。"""
    rnd = random.Random(265)
    b = Batch()
    for _ in range(3650):
        x, y = cx + rnd.uniform(-extent, extent), cy + rnd.uniform(-extent, extent)
        if roadway and abs(x) < 5.5:
            continue
        m = rnd.choice(["reed", "hay", "moss", "reed"])
        h = rnd.uniform(0.095, 0.47)
        for j in range(7):
            u, v = x + rnd.gauss(0, 0.23), y + rnd.gauss(0, 0.19)
            a = rnd.random() * tau
            dx, dy = 0.043 * cos(a), 0.043 * sin(a)
            b.add(
                [
                    (u - dx, v - dy, 0),
                    (u + dx, v + dy, 0),
                    (u + dy * 3 + 0.08, v - dx * 3, h * rnd.uniform(0.43, 1)),
                ],
                [(0, 1, 2)],
                m,
            )
    b.build("tufts")


def outside(az=221, grove=True):
    light(az)
    b = Batch()
    b.box((0, 0, -1), (5000, 5000, 2), "meadow")
    b.build("grassland")
    if grove:
        woods()


D2R = K.D2R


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
        rings.append(
            [
                bm.verts.new((c[0] + rr * ca, c[1] + rr * sa, zz))
                for rr, zz in ((ro, z0), (ro, z1), (ri, z1), (ri, z0))
            ]
        )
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
    o = K.obj(me, mat("stone"), None, (0, 0, 0), name=name)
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


def wall(district=False, radius=R, closed=True, detailed=True):
    c = DC if district else (0, 0)
    r = DR if district else radius
    gaps = [(270, 4.8, GATE_H)] if district else []
    root = ring_wall("bastion", c, r, gaps=gaps, a0=180 if district else 0)
    b = Batch()
    # 持ち送り、胸壁、笠石。歩廊は両側から内へ入れた所に確保する。
    n = 2 * round(pi * r / 3.35)
    width = tau * r / n
    for i in range(n // 2 if district else 0, n):
        a = tau * (i + 0.5) / n

        def run(rad, z, w, d, h, m):
            b.box((c[0] + rad * cos(a), c[1] + rad * sin(a), z), (w, d, h), m, (0, 0, a + pi / 2))

        run(r, 49.45, width * 1.075, 10.88, 0.96, "trim")
        run(r + 4.57, 50.53, width * 0.61, 0.86, 1.08, "rockface")
        if detailed:
            run(r - 4.62, 50.41, width, 0.58, 0.82, "sill")
            run(r + 4.86, 48.31, width * 1.07, 1.09, 0.44, "sill")
            run(r + 5.08, 47.72, 0.92, 0.63, 1.31, "trim")
            run(r + 4.57, 51.11, width * 0.65, 0.97, 0.16, "trim")
            if not gaps or abs(a - pi * 1.5) * r > 11:
                run(r + 4.96, 1.76, width * 1.05, 1.28, 3.52, "sill")
                run(r + 5.21, 3.59, width * 1.046, 1.17, 0.37, "trim")
                if i % 7 == 0 and (not gaps or abs(a - pi * 1.5) * r > 13):
                    run(r + 4.98, 25, 2.14, 1.44, 44, "sill")
                    for z in (6, 19, 33, 46):
                        run(r + 5.43, z, 2.46, 1.11, 0.52, "trim")
                    # 垂れ幕
                    run(r + 5.8, 39.8, 1.84, 0.14, 8.7, "flag")
                    run(r + 5.93, 40.7, 1.04, 0.14, 1.04, "brass")
    b.build("parapet", root)
    if district:
        portal(root, closed)
    return root


def portal(root, closed):
    b = Batch()
    for sign in (1, -1):
        y = sign * 5
        # 半円のアーチと上部の石積み
        for i in range(23):
            a0, a1 = pi * i / 23, pi * (i + 1) / 23
            p, q = [(7.56 * cos(a), 12.45 + 7.56 * sin(a)) for a in (a0, a1)]
            b.add(
                [(p[0], y, p[1]), (q[0], y, q[1]), (q[0], y, 20.05), (p[0], y, 20.05)],
                [(0, 1, 2, 3)],
                "rockface",
            )
            a = (a0 + a1) / 2
            b.box(
                (8.18 * cos(a), y, 12.45 + 8.18 * sin(a)),
                (1.118, 2, 1.64 if i != 11 else 2.4),
                "trim" if i % 3 else "rockface",
                (0, pi / 2 - a, 0),
            )
        for side in (-1, 1):
            for k in range(11):
                b.box((side * 8.07, y, 0.56 + k * 1.13), (1.78, 1.98, 1.094), "rockface" if k % 3 else "trim")
            b.box((side * 8.17, y, 12.33), (2.2, 2.35, 0.62), "trim")
    for i in range(23):
        a = pi * (i + 0.5) / 23
        b.box((8.18 * cos(a), 0, 12.45 + 8.18 * sin(a)), (1.17, 9.2, 1.54), "sill", (0, pi / 2 - a, 0))
    for side in (-1, 1):
        b.box((side * 7.96, 0, 15), (1.29, 10.5, 10.7), "rockface")
    b.build("arch", root, (*GATE, 0))
    if closed:
        b = Batch()
        for i in range(16):
            x = (i - 7.5) * 0.94
            h = 12.52 + (7.56**2 - x * x) ** 0.5
            b.box((x, 0, h / 2), (0.91, 1.14, h), "wood" if i % 3 else "door")
        for s in (-1, 1):
            for x in (-3.68, 3.68):
                for z in (1.15, 6.1, 11.3, 14.2):
                    b.box((x, s * 0.62, z), (7.24, 0.28, 0.56), "iron")
                    for k in (-2.75, 0, 2.75):
                        b.box((x + k, s * 0.78, z), (0.22, 0.19, 0.22), "brass")
                b.box((x, s * 0.61, 3.49), (8.14, 0.23, 0.45), "timber", (0, x * 0.15, 0))
                b.box((x * 0.089, s * 0.68, 9.15), (0.49, 0.25, 18.27), "iron")
        return b.build("gate", root, (*GATE, 0))
