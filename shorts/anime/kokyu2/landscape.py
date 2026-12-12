"""朱塗りの宮城。静物の一括メッシュ、材質と光。基準は m、南 (-Y) が正面。"""

import random
from functools import wraps
from math import cos, pi, radians, sin, tau

import kit as K
from mathutils import Euler, Vector

bpy = K.bpy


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

    def ramp(self, x, stops, interpolation="LINEAR"):
        n = self.node("ValToRGB", x)
        cr = n.color_ramp
        cr.interpolation = interpolation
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


# 色指定は sRGB。空からの拡散光と遠景の退色は kabe2 と同じく材質側で処理。
PALETTE = {
    "gold": "f2b240",
    "light": "ffdc88",
    "red": "b72e20",
    "lacquer": "891e1b",
    "ink": "231626",
    "wood": "582324",
    "dark": "312436",
    "rose": "db4853",
    "jade": "2a998c",
    "teal": "147476",
    "blue": "17485a",
    "sea": "368e94",
    "cream": "fff1cd",
    "stone": "e6d4b2",
    "paper": "ffe6ab",
    "white": "fff7eb",
    "lamp": "ff4721",
    "sky": "d5eceb",
    "moss": "69824a",
    "pearl": "fff8de",
    "silver": "d6e4f1",
    "violet": "c53bff",
    "glint": "fffbee",
    "sun": "ffcb45",
    "black": "100b1b",
    "mist": "abc6c5",
    "leaf": "548944",
    "cedar": "265b4c",
    "apricot": "e8822a",
}


def rgb(key):
    s = PALETTE.get(key, key)
    return tuple((i / 255) ** 2.2 for i in bytes.fromhex(s))


# 前景の材質は背景の同色のものと分離。入れ子の道具も同じ配色にする。
_cel = False


def cel(fn):
    @wraps(fn)
    def draw(*args, **kwargs):
        global _cel
        previous, _cel = _cel, True
        try:
            return fn(*args, **kwargs)
        finally:
            _cel = previous

    return draw


def paint(s, color):
    out = s.tree.nodes.get("Material Output")
    s.link(s.node("Emission", color).outputs[0], out.inputs["Surface"])


def toon(m, key, c):
    """Cycles では Shader to RGB の代わりに N・L を直接 Constant ランプへ渡す。"""
    s = Shader(m)
    normal = s.node("NewGeometry").outputs["Normal"]
    dot = s.node("VectorMath", normal, (-0.54, -0.71, 0.45), operation="DOT_PRODUCT").outputs["Value"]
    base = (*c, 1)
    if key in ("skin", "iris", "flush"):
        tint = s.node("VertexColor", layer_name="tint").outputs
        base = tint["Color"]
        if key == "flush":
            # 頬の範囲は頂点のα、赤みの強さは人物ごとにアニメーションする。
            strength = s.node("Math", tint["Alpha"], s.node("ObjectInfo").outputs["Alpha"], operation="MULTIPLY")
            base = s.mix(base, (*rgb("ff465b"), 1), strength.outputs[0], "MIX")
            key = "skin"
    if key.startswith("locks."):
        # 房ごとの傾きに合わせて補間した帯の座標を、画素ごとに二値化する。
        coord = s.node("VertexColor", layer_name="tint").outputs[0]
        value = s.node("SeparateXYZ", coord).outputs[0]
        band = s.ramp(value, [(0, (0,) * 3), (0.4, (0.54,) * 3), (0.6, (0,) * 3)], "CONSTANT")
        shine = "cf7554" if key == "locks.462029" else "667297" if key == "locks.191923" else "935877"
        base = s.mix(base, (*rgb(shine), 1), band, "MIX")
    # RGB の色差は線の強さ。目鼻の描線や金糸の内側には輪郭を重ねない。
    tag = (0.48, 0.24, 0.18, 1)
    if key in ("skin", "iris", "glint") or key.startswith("pen."):
        tag = (0.48, 0, 0, 1)
    elif key in ("ffdabd", "fac49f", "d88d66"):
        tag = (0.48, 0.22, 0, 1)
    elif key.startswith("locks."):
        tag = (0.48, 0.48, 0, 1)
    elif key.startswith("silk."):
        tag = (0.48, 0.06, 0.36, 1)
    elif key.startswith("dish.") or key == "silver":
        tag = (0.48, 0.36, 0.34, 1)
    aov = s.node("OutputAOV")
    aov.aov_name = "Outline"
    s.link(tag, aov.inputs["Color"])

    if key == "iris" or key.startswith("pen.") or key == "glint":
        color = base
    elif key == "silver":
        # 鏡面に映る白い空、水平線と青い影。
        ref = s.node("TexCoord").outputs["Reflection"]
        x = s.node("VectorMath", ref, (0.64, -0.59, 0.49), operation="DOT_PRODUCT").outputs["Value"]
        u = s.node("MapRange", x, -1, 1, 0, 1).outputs[0]
        color = s.ramp(
            u,
            [
                (t, rgb(k))
                for t, k in (
                    (0, "637b98"),
                    (0.18, "e6f3ff"),
                    (0.32, "ffffff"),
                    (0.33, "7088a4"),
                    (0.54, "ecfaff"),
                    (0.62, "ffffff"),
                    (0.63, "344769"),
                    (0.73, "7f99b2"),
                    (0.82, "f6ffff"),
                    (0.94, "ffffff"),
                    (1, "a2bada"),
                )
            ],
        )
    else:
        if key in ("skin", "ffdabd", "fac49f", "d88d66"):
            stops = [(0, (0.78, 0.47, 0.50)), (0.16 if key == "skin" else 0.39, (1, 1, 1))]
        elif key.startswith("locks."):
            stops = [(0, (0.44, 0.39, 0.62)), (0.28, (1, 1, 1)), (0.84, (1.32, 1.27, 1.23))]
        else:
            stops = [(0, (0.48, 0.43, 0.59)), (0.24, (0.83, 0.78, 0.87)), (0.61, (1.15, 1.08, 1))]
        color = s.mix(base, s.ramp(dot, stops, "CONSTANT"))
        if key in ("gold", "jade", "pearl", "light", "violet") or key.startswith("dish."):
            ref = s.node("TexCoord").outputs["Reflection"]
            flash = s.node("VectorMath", ref, (-0.59, -0.49, 0.64), operation="DOT_PRODUCT").outputs["Value"]
            k = s.node("Math", flash, 0.92, operation="GREATER_THAN").outputs[0]
            color = s.mix(color, (0.55, 0.48, 0.36, 1), k, "ADD")
    paint(s, color)


def outlines(sc):
    """輪郭用の色分けパスだけに Sobel を掛ける。遠近を問わず線幅は約2画素。"""
    if not any(m.name.startswith("cel.") for m in bpy.data.materials):
        return
    aov = sc.view_layers[0].aovs.add()
    aov.name = "Outline"
    tree = bpy.data.node_groups.new("Ink", "CompositorNodeTree")
    sc.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = tree.nodes.new("CompositorNodeRLayers")
    edge = tree.nodes.new("CompositorNodeFilter")
    edge.inputs["Type"].default_value = "Sobel"
    tree.links.new(layers.outputs["Outline"], edge.inputs["Image"])
    strength = tree.nodes.new("ShaderNodeVectorMath")
    strength.operation = "LENGTH"
    tree.links.new(edge.outputs[0], strength.inputs[0])
    mix = tree.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (*rgb("291625"), 1)
    tree.links.new(strength.outputs["Value"], mix.inputs[0])
    tree.links.new(layers.outputs["Image"], mix.inputs[6])
    tree.links.new(mix.outputs[2], tree.nodes.new("NodeGroupOutput").inputs[0])


def mat(key):
    if isinstance(key, bpy.types.Material):
        return key
    name = ("cel." if _cel else "court.") + key
    m = bpy.data.materials.get(name)
    if m:
        return m
    c = rgb(key.split(".")[-1])
    shiny = key in ("gold", "silver", "light", "pearl", "sea", "jade")
    m = K.mat(name, c, 0.29 if shiny else 0.58)
    m.cycles.emission_sampling = "NONE"
    if _cel:
        toon(m, key, c)
        return m
    sh = Shader(m)
    bs = sh.bs.inputs
    bs["Specular IOR Level"].default_value = 0.36 if shiny else 0.15
    bs["Metallic"].default_value = 0.48 if key in ("gold", "silver", "light") else 0
    if key in ("lamp", "sun", "glint", "violet", "paper"):
        bs["Emission Color"].default_value = (*c, 1)
        bs["Emission Strength"].default_value = {"lamp": 0.65, "sun": 4, "glint": 2, "violet": 0.68, "paper": 0.23}[key]
    return m


PALETTE.update(skin="ffddc9", flush="ffddc9", iris="402028")


def light(wide=False, evening=False):
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("霞")
    sc.world.use_nodes = True
    sc.world.cycles.sampling_method = "NONE"
    s = Shader(sc.world)
    z = s.node("SeparateXYZ", s.node("TexCoord").outputs["Generated"]).outputs[2]
    sky = s.ramp(z, [(0, (1.5, 1.18, 0.93)), (0.32, (0.54, 0.91, 1.32)), (0.85, (0.16, 0.44, 0.85))])
    s.link(sky, s.tree.nodes["Background"].inputs[0])
    data = bpy.data.lights.new("sun", "SUN")
    o = bpy.data.objects.new("sun", data)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = Vector((0.76, 0.54, -(0.42 if evening else 0.84))).to_track_quat("-Z", "Y").to_euler()
    data.angle = radians(1.6 if wide else 2.5)
    data.energy = 2.12 if wide else 2.2
    data.color = (1, 0.59, 0.30) if evening else (1, 0.84, 0.69)
    for m in bpy.data.materials:
        if not m.name.startswith("court."):
            continue
        s = Shader(m)
        b = s.bs.inputs
        if b["Emission Strength"].default_value:
            continue
        c = b["Base Color"]
        base = c.links[0].from_socket if c.links else tuple(c.default_value)
        normal = s.node("NewGeometry").outputs["Normal"]
        z = s.node("SeparateXYZ", normal).outputs[2]
        fill = s.node("MapRange", z, -1, 1, 0.39, 0.65).outputs[0]
        d = s.node("CameraData").outputs["View Distance"]
        fade = s.node("MapRange", d, *((240, 1050) if wide else (2, 95)), 0, 0.94).outputs[0]
        if m.name in ("court.637f72", "court.97aaa0", "court.586e74"):
            fade = s.node("MapRange", d, 0, 430, 0.25, 0.78).outputs[0]
        ambient = s.mix(s.mix(base, (0.85, 0.95, 1.16, 1)), fill)
        if m.name in ("court.gold", "court.silver", "court.light", "court.sea"):
            # 波と金属に空・地面の反射帯を置く
            refl = s.node("SeparateXYZ", s.node("TexCoord").outputs["Reflection"]).outputs[2]
            shade = s.ramp(
                refl,
                [
                    (0, (0.05, 0.035, 0.06)),
                    (0.09, (2, 1.9, 1.75)),
                    (0.22, (0.15, 0.21, 0.28)),
                    (0.9, (1, 1.25, 1.5)),
                ],
            )
            ambient = s.mix(ambient, s.mix(base, shade), 0.36, "ADD")
        haze = (1, 0.67, 0.49, 1) if evening else (0.78, 0.91, 1, 1)
        diffuse = s.node("BsdfDiffuse", s.mix(base, (0, 0, 0, 1), fade, "MIX"))
        sky_fill = s.node("Emission", s.mix(ambient, haze, fade, "MIX"))
        s.link(
            s.node("AddShader", diffuse.outputs[0], sky_fill.outputs[0]).outputs[0],
            s.tree.nodes["Material Output"].inputs["Surface"],
        )


def ball(parent, c, r, m, rot=(0, 0, 0)):
    return K.obj(K.ellip_mesh(1, 1, 1, 24, 16), mat(m), parent, c, rot, r)


def box(parent, c, d, m, bev=0, rot=(0, 0, 0)):
    return K.obj(K.box_mesh(*d, bev), mat(m), parent, c, rot)


def cyl(parent, c, r, h, m, top=None):
    return K.obj(K.cyl_mesh(r, top if top is not None else r, h, 36), mat(m), parent, c)


def grid(parent, rows, m, loop=False, colors=None):
    n = len(rows[0])
    me = bpy.data.meshes.new("silk")
    faces = [
        (i + j, i + k, i + k + n, i + j + n)
        for i in range(0, n * (len(rows) - 1), n)
        for j in range(n if loop else n - 1)
        for k in [(j + 1) % n]
    ]
    me.from_pydata([p for row in rows for p in row], [], faces)
    me.materials.append(mat(m))
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    if colors:
        attr = me.color_attributes.new(name="tint", type="FLOAT_COLOR", domain="POINT")
        attr.data.foreach_set("color", [a for col in colors for a in (col if len(col) == 4 else (*col, 1))])
    me.update()
    return instance(me, (0, 0, 0), root=parent)


def lathe(parent, profile, m, n=48, folds=0):
    # 各断面は高さ、半径、奥行き、ひだの深さ、中心x,y
    rows = []
    for p in profile:
        z, w, d, a, x, y = (list(p) + [p[1]] * (len(p) == 2) + [0] * 4)[:6]
        row = []
        for i in range(n):
            t = tau * i / n
            q = a * (sin(folds * t + 0.33 * z) + 0.24 * sin(2 * folds * t))
            row.append((x + (w + q) * sin(t), y - (d + q) * cos(t), z))
        rows.append(row)
    return grid(parent, rows, m, True)


def line(parent, pts, r, m, loop=False):
    o = K.poly_curve(pts, r, mat(m), cyclic=loop)
    o.parent = parent
    return o


def ring(parent, c, r, w, m, sy=1):
    o = line(parent, [(r * cos(tau * i / 48), sy * r * sin(tau * i / 48), 0) for i in range(48)], w, m, True)
    o.location = c
    return o


def stroke(parent, controls, m, depth=1, n=10, steps=5):
    """半径を変えた滑らかな房・筆線。経路に直交する楕円を送る。"""
    path = []
    P = [Vector(p) for p in controls]
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(steps):
            t = j / steps
            path.append(b + 0.5 * t * ((c - a) + t * ((2 * a - 5 * b + 4 * c - d) + t * (3 * (b - c) + d - a))))
    path.append(P[-1])
    rows = []
    v = Vector((0, 1, 0))
    for i, p in enumerate(path):
        tangent = (path[min(i + 1, len(path) - 1)] - path[max(0, i - 1)]).xyz.normalized()
        u = v.cross(tangent).normalized()
        if u.length < 0.01:
            u = Vector((1, 0, 0))
        v = tangent.cross(u).normalized()
        rows.append(
            [p.xyz + max(0.00008, p.w) * (u * cos(tau * j / n) + v * depth * sin(tau * j / n)) for j in range(n)]
        )
    return grid(parent, rows, m, True)


class Court(Batch):
    def beam(self, a, b, r, m):
        v = Vector(b) - Vector(a)
        self.box((Vector(a) + Vector(b)) * 0.5, (r, r, v.length + 0.01), m, v.to_track_quat("Z", "Y").to_euler())

    def lantern(self, x, y, z, r):
        for k, (a, b, c) in enumerate(((0.45, 1, "lamp"), (1, 1.09, "lamp"), (1.09, 1, "lamp"), (1, 0.45, "lamp"))):
            self.cone((x, y, z + r * (k - 2) * 0.56), a * r, b * r, 0.56 * r, c, 16)
        for a in (-1, 1):
            self.cone((x, y, z + (a * 1.15 - 0.1) * r), r * 0.57, r * 0.57, 0.24 * r, "gold", 16)
        self.cone((x, y, z - 2.08 * r), r * 0.19, r * 0.11, 0.88 * r, "apricot")
        self.cone((x, y, z + 1.16 * r), 0.014, 0.014, r * 1.6, "wood")

    def roof(self, w, d, z, h, tile, detail=True):
        # 四隅の反りと、棟から軒へ落ちる傾斜は別々に計算。縦の丸瓦を屋根面に沿わせる。
        a, b = w / 2, d / 2
        ridge = a - 0.78 * b
        for side in (-1, 1):
            for end in (False, True):

                def point(u, v, end=end, side=side):
                    x, y = (ridge + v * (a - ridge), u * b * v) if end else (u * (ridge + v * (a - ridge)), b * v)
                    return (
                        x * side if end else x,
                        y if end else y * side,
                        z + h * ((1 - v) ** 1.55 + 0.27 * u**6 * v**3),
                    )

                cols = round((d if end else w) / (0.22 if detail else 0.61))
                n = 8 if detail else 4
                pts = [point(2 * i / cols - 1, j / n) for j in range(n + 1) for i in range(cols + 1)]
                self.add(
                    pts,
                    [
                        (k, k + 1, k + cols + 2, k + cols + 1)
                        for j in range(n)
                        for i in range(cols)
                        for k in [j * (cols + 1) + i]
                    ],
                    tile,
                )
                for i in range(cols):
                    u = i * 2 / cols - 1
                    p = point(u, 1)
                    q = point(u + 2 / cols, 1)
                    self.beam(p, q, 0.135, "gold" if tile != "gold" else "light")
                    self.beam((p[0], p[1], p[2] - 0.127), (q[0], q[1], q[2] - 0.127), 0.153, "lacquer")
                    if detail or not i % 2:
                        for j in range(n):
                            self.beam(
                                point(u, j / n),
                                point(u, (j + 1) / n),
                                0.055 if detail else 0.088,
                                "light" if tile == "gold" else "teal",
                            )
                if not end:
                    for u in (-1, 1):
                        for j in range(n):
                            self.beam(point(u, j / n), point(u, (j + 1) / n), 0.159, "gold")
                        x, y, t = point(u, 1)
                        self.beam((x, y, t), (x + 0.16 * u, y + 0.19 * side, t + 0.37), 0.12, "gold")
                        self.cone((x, y, t), 0.11, 0.02, 0.54, "light")
        self.box((0, 0, z + h + 0.09), (2 * ridge, 0.24, 0.23), "gold")
        for side in (-1, 1):
            for j in range(3):
                self.cone((side * (ridge - j * 0.26), 0, z + h + 0.15), 0.156, 0.038, 0.68 - j * 0.18, "gold")
        self.box((0, 0, z - 0.13), (w - 0.75, d - 0.78, 0.18), "wood")

    def rail(self, x1, x2, y, z, n):
        for i in range(n + 1):
            x = x1 + (x2 - x1) * i / n
            self.box((x, y, z + 0.39), (0.162, 0.162, 0.78), "white")
            self.cone((x, y, z + 0.78), 0.145, 0.048, 0.2, "stone")
        for h in (0.21, 0.64):
            self.box(((x1 + x2) / 2, y, z + h), (x2 - x1, 0.12, 0.128), "white")

    def hall(self, tile="gold", detail=True, tower=False):
        for z, w, d, h, m in (
            (0.39, 14, 9, 0.78, "stone"),
            (0.12, 14.25, 9.29, 0.24, "white"),
            (0.82, 14.27, 9.28, 0.16, "white"),
            (2.4, 11, 5.5, 3, "lacquer"),
            (3.96, 12.7, 6.92, 0.35, "teal"),
            (4.19, 13.2, 7.5, 0.16, "gold"),
        ):
            self.box((0, 0, z), (w, d, h), m)
        for i in range(0 if tower else 6):
            self.box((0, -4.6 - 0.31 * i, 0.075 * (6 - i)), (3.81, 0.34, 0.15 * (6 - i)), "white")
        for s in (-1, 1):
            self.rail(1.99 if s > 0 else -6.87, 6.87 if s > 0 else -1.99, -4.39, 0.9, 6)
            if not tower:
                self.beam((2.04 * s, -4.43, 0.92), (2.04 * s, -6.48, 0.17), 0.32, "stone")
            for i in range(-3, 4):
                x = i * 1.94
                self.cone((x, s * 3.19, 0.9), 0.16, 0.144, 3.05, "red", 16)
                for h, r, m in (
                    (0.91, 0.26, "stone"),
                    (1.06, 0.198, "gold"),
                    (3.51, 0.198, "gold"),
                    (3.65, 0.29, "teal"),
                ):
                    self.cone((x, s * 3.19, h), r, r, 0.143, m, 16)
                for j in (-1, 1):
                    self.beam((x, s * 3.19, 3.55), (x + j * 0.42, s * 3.19, 3.935), 0.17, "red")
                if abs(i) < 3:
                    self.box((x, s * 2.76, 2.58), (1.58, 0.05, 2.14), "paper" if i else "wood")
                    for j in range(-3, 4):
                        self.box((x + j * 0.237, s * 2.81, 2.58), (0.063, 0.076, 2.16), "wood")
                    for h in (1.6, 1.81, 2.55, 3.27, 3.49):
                        self.box((x, s * 2.815, h), (1.62, 0.071, 0.078), "wood")
            for x in (-4.84, -0.96, 0.96, 4.84):
                self.lantern(x, s * 3.66, 3.13, 0.277)
        self.roof(14.6, 8.6, 4.34, 1.95, tile, detail)
        if detail:
            self.box((0, 0, 5.44), (10.73, 4.5, 1.24), "red")
            self.box((0, 0, 5.88), (11, 4.78, 0.23), "teal")
            self.roof(12.93, 6.6, 6.14, 2.17, tile, True)


def hall(x, y, tile="gold", scale=1, angle=0, detail=True, z=0):
    name = f"hall_{tile}_{detail}"
    me = bpy.data.meshes.get(name)
    if me is None:
        q = Court()
        q.hall(tile, detail)
        me = q.mesh(name)
    return instance(me, (x, y, z), radians(angle), (scale,) * 3)


def tree(x, y, h=3, kind=0, angle=0):
    name = "bough" + str(kind)
    me = bpy.data.meshes.get(name)
    if me is None:
        q = Court()
        rng = random.Random(81 + kind)
        cols = [("td", "leaf", "moss"), ("e87980", "ffb4aa", "ffe1cb"), ("8c2721", "d54825", "f19339")][kind]
        PALETTE["td"] = "234f40"
        q.beam((0, 0, 0), (0.04, 0, 0.65), 0.064, "wood")
        for j in range(10):
            a = 2.4 * j
            r = 0.322 * (1 - j / 12)
            x0, y0, z0 = cos(a) * r, sin(a) * r, 0.48 + 0.05 * j
            q.beam((0.03, 0, z0 * 0.6), (x0, y0, z0), 0.029, "wood")
            for k in range(11):
                x1 = x0 + rng.uniform(-0.16, 0.16)
                y1 = y0 + rng.uniform(-0.16, 0.16)
                z1 = z0 + rng.uniform(-0.058, 0.068)
                size = rng.uniform(0.06, 0.16)
                q.cone((x1, y1, z1 - size * 0.42), 0.28 * size, size, size * 0.36, cols[0], 6)
                q.cone((x1, y1, z1 - size * 0.06), size, 0.26 * size, size * 0.57, rng.choice(cols), 6)
                for t in range(3):
                    rr = size * 0.42
                    px = x1 + size * 0.68 * cos(2 * t + j)
                    py = y1 + size * 0.68 * sin(2 * t + j)
                    q.cone((px, py, z1), rr, rr * 0.21, rr * 0.96, rng.choice(cols), 5)
        me = q.mesh(name)
    return instance(me, (x, y, 0), angle, (h,) * 3)


def stones(w, d, x=0, y=0):
    q = Court()
    rng = random.Random(29)
    q.box((x, y, -0.077), (w + 2, d + 2, 0.113), "867565")
    for j in range(2 * d):
        for i in range(w + 1):
            q.box(
                (x + i - w / 2 + 0.5 * (j % 2), y + j * 0.5 - d / 2 + 0.25, -0.034),
                (0.993, 0.493, 0.068),
                rng.choice(("dfcdb7", "d8c8b3", "decdbb", "e6d7c8")),
            )
    return q.build("court")


def garden():
    stones(16, 17, 0, 0)
    hall(0, 10, "teal")
    for s in (-1, 1):
        tree(s * 2.85, 3, 3.5, 1 if s < 0 else 0, s)
        tree(s * 4.1, 4.6, 5.2, 0, s * 3)
        hall(s * 10.4, 1, "gold", 0.76, -s * 90)
    q = Court()
    for s in (-1, 1):
        q.rail(1 if s > 0 else -5, 5 if s > 0 else -1, 2.6, 0, 5)
        x = s * 1.82
        q.cone((x, 2, 0), 0.095, 0.073, 3, "red", 16)
        q.box((x - s * 0.26, 2, 2.72), (0.86, 0.093, 0.11), "wood")
        q.lantern(x - s * 0.49, 2, 2.14, 0.232)
    q.build("garden")


def chamber():
    """宮殿の一間。軒の手前は y=0.30、扉は一枚だけ。"""
    stones(12, 14)
    q = Court()
    q.box((0, 1.08, 1.04), (5, 0.16, 2.08), "lacquer")
    q.box((0, 0.98, 0.96), (1.12, 0.08, 1.92), "wood")
    q.box((0, 0.93, 0.96), (0.998, 0.056, 1.84), "red")
    for i in range(-2, 3):
        x = 0.19 * i
        q.box((x, 0.9, 0.96), (0.186, 0.019, 1.79), "b83522")
        for z in (0.2, 0.49, 0.78, 1.55, 1.72):
            ball(None, (x, 0.885, z), 0.022, "gold")
    for s in (-1, 1):
        q.box((s * 0.49, 0.88, 0.96), (0.025, 0.04, 1.83), "gold")
        q.box((0, 0.88, 0.96 + s * 0.91), (1, 0.04, 0.025), "gold")
        x = s * 0.655
        q.cone((x, 0.68, 0), 0.088, 0.082, 1.94, "red", 24)
        for z, r, h, m in (
            (0, 0.14, 0.15, "stone"),
            (0.15, 0.1, 0.064, "gold"),
            (1.71, 0.1, 0.07, "gold"),
            (1.78, 0.12, 0.1, "teal"),
        ):
            q.cone((x, 0.68, z), r, r, h, m, 24)
        q.box((s * 1.52, 0.975, 1.17), (1.51, 0.06, 1.27), "paper")
        for j in range(11):
            q.box((s * (0.77 + j * 0.15), 0.934, 1.17), (0.036, 0.06, 1.27), "wood")
        for z in (0.54, 0.74, 1.16, 1.6, 1.8):
            q.box((s * 1.52, 0.916, z), (1.54, 0.05, 0.041), "wood")
        q.lantern(s * 1.04, 0.53, 1.49, 0.156)
    q.box((0, 0.7, 1.91), (5, 0.24, 0.14), "red")
    eaves = Court()
    eaves.roof(5.4, 2.8, 2.08, 0.87, "teal")
    eaves.build("軒", pos=(0, 1.7, 0))
    q.build("寝殿")
    # 花形の座金と扉の環
    box(None, (0, 0.881, 1.232), (0.32, 0.027, 0.32), "gold", 0.012, (0, pi / 4, 0))
    box(None, (0, 0.86, 1.232), (0.286, 0.024, 0.286), "lacquer", 0.01, (0, pi / 4, 0))
    for j in range(8):
        t = j * tau / 8
        ball(None, (0.069 * sin(t), 0.844, 1.232 + 0.069 * cos(t)), (0.032, 0.021, 0.063), "gold", (0, t, 0))
    ball(None, (0, 0.803, 1.232), 0.055, "light")
    ring(None, (0, 0.773, 1.144), 0.096, 0.017, "gold").rotation_euler.x = pi / 2


def estate():
    hills(24)
    stones(29, 29, 0, 4)
    hall(0, 8)
    for s in (-1, 1):
        rise(hall(s * 11, 2, "blue", 0.71, -s * 90), 57 + (s + 1) * 4, 86 + (s + 1) * 4)
        for j, y in enumerate((-6.4, -0.38, 2.6, 5.5)):
            tree(s * (4.83 + j % 2 * 2), y, 3.4 + 0.33 * j, j % 2, j)
        box(None, (s * 5.49, -3, 0.004), (7.8, 4.7, 0.012), "sea")
        for j in range(16):
            cyl(None, (s * (2.2 + 0.12 * j), -4 + 1.2 * sin(j * 2), 0.013), 0.173, 0.012, "leaf")
    q = Court()
    for s in (-1, 1):
        q.rail(1.46 if s > 0 else -6, 6 if s > 0 else -1.46, -1, 0, 6)
    q.build("pond")
    for i in range(22):
        tree(-21 + i * 2, 16 + sin(i) * 2, 4 + cos(i) * 1.3, i % 2, i)


def portal(y, closing=False, build=False):
    # 南門の内開きの扉。原点は左右の蝶番。
    q = Court()
    for s in (-1, 1):
        q.box((s * 5.3, 0, 3.25), (5, 3.1, 6.5), "red")
        q.box((s * 5.42, 0, 0.42), (5.23, 3.31, 0.84), "stone")
        q.cone((s * 2.98, -1.6, 0), 0.26, 0.26, 5.95, "lacquer", 20)
        q.lantern(s * 3.7, -2, 4.45, 0.55)
        q.box((s * 3.65, -1.86, 5.7), (1.3, 1.4, 0.28), "gold")
    q.box((0, 0, 5.97), (6, 3.1, 1.06), "red")
    q.box((0, 0, 6.39), (15.7, 3.4, 0.28), "gold")
    q.box((0, -1.56, 5.921), (3, 0.16, 0.77), "blue")
    for x in (-1, 0, 1):
        q.box((x, -1.68, 5.921), (0.34, 0.12, 0.34), "gold", (0, 0.785, 0))
    root = K.empty((0, y, 0))
    q.build("portal", root)
    q = Court()
    q.hall("gold", True, True)
    q.rail(-1.99, 1.99, -4.39, 0.9, 5)
    q.build("tower", root, (0, 0, 6.5)).scale = (0.83,) * 3
    for s in (-1, 1):
        q = Court()
        q.box((-s * 1.393, 0, 2.7), (2.78, 0.227, 5.39), "lacquer")
        for x in (0.14, 2.65):
            q.box((-s * x, -0.124, 2.7), (0.16, 0.09, 5.32), "red")
        for j in range(8):
            for i in range(5):
                q.box((-s * (i * 0.513 + 0.37), -0.136, 0.43 + 0.63 * j), (0.113, 0.125, 0.12), "gold")
        q.box((-s * 2.229, -0.169, 2.72), (0.468, 0.09, 0.468), "gold", (0, 0.785, 0))
        door = q.build("door", root, (s * 2.8, -1.27, 0), -s * 1.54)
        ring(door, (-s * 2.229, -0.28, 2.54), 0.195, 0.047, "gold").rotation_euler.x = pi / 2
        if closing:
            K.key_rot(door, 12)
            K.key_rot(door, 31, (0, 0, -s * 0.73))
            K.key_rot(door, 43, (0, 0, 0))
    if build:
        rise(root, 29, 54, hide=True)
    return root


def rise(o, a, b, hide=False):
    x, y, z = o.scale
    if hide:
        K.key_scale(o, a - 1, 0.0001)
    for j in range(9):
        K.key_scale(o, a + (b - a) * j / 8, (x, y, z * max(0.0001, K.smooth(j / 8))))


def hills(dist):
    rng = random.Random(44)
    box(None, (0, 0, -1.41), (1200, 1200, 0.8), "moss")
    # 陵線は画面奥にだけ置く。空撮で手前の山頂がフレームを塞がないようにする。
    for layer, m in enumerate(("637f72", "586e74", "97aaa0")):
        rows = []
        for j in range(19):
            row = []
            v = j / 18
            for i in range(-80, 81):
                u = i / 10
                wave = (
                    sin(1.97 * u + layer * 7)
                    + 0.61 * sin(4.6 * u + layer * 3)
                    + 0.31 * cos(8 * u + layer)
                    + 0.07 * sin(14 * u)
                )
                z = dist * (v * (0.41 + 0.137 * wave + 0.21 * layer) - 0.048)
                y = dist * (1.12 + layer * 0.52 + v * 0.82 + 0.035 * wave)
                row.append((dist * u, y, z))
            rows.append(row)
        grid(None, rows, m).visible_shadow = False
    # 林と田畑。城壁の直線を、周囲の不規則な植生で浮かび上がらせる
    if dist > 40:
        q = Court()
        for i in range(-9, 10):
            for j in range(-8, 9):
                x, y = i * 12, j * 15
                if abs(x) < 61 and abs(y) < 71:
                    continue
                if y < 0 and abs(x) < 8:
                    continue
                q.box(
                    (x, y, -0.132),
                    (11.5, 14.56, 0.23),
                    rng.choice(("879355", "758a4a", "64834c", "a9a654", "90a373")),
                )
        q.build("fields")
        for j in range(180):
            x = rng.uniform(-106, 106)
            y = rng.uniform(94, 110)
            tree(x, y, rng.uniform(5, 11), rng.choice((0, 0, 0, 1, 2)), j)
        for j in range(372):
            x = rng.uniform(-107, 107)
            y = rng.uniform(-114, 126)
            if (abs(x) < 57 and abs(y) < 66) or (abs(x) < 7 and y < 0):
                continue
            tree(x, y, rng.uniform(3, 9), rng.choice((0, 0, 0, 1, 2)), j)
        for i in range(8):
            for s in (-1, 1):
                tree(7.5 * s, -66 - i * 5.7, 4.4 + 0.7 * sin(i), i % 2, i)
                tree((-50 + i * 14) * s, 68 + 3 * s, 5 + i % 3, i % 2, i)
        for i in range(-4, 5):
            hall(19 * i, 86 + 3 * cos(i), "blue", 0.68, detail=False)


def stream(x, y, w, d, z=-0.39):
    box(None, (x, y, z - 0.1), (w, d, 0.2), "sea")
    q = Court()
    rng = random.Random(27)
    for i in range(round(w * d * 0.21)):
        q.box(
            (x + rng.uniform(-0.49, 0.49) * w, y + rng.uniform(-0.49, 0.49) * d, z + 0.002),
            (min(w * 0.11, rng.uniform(0.36, 1.48)), 0.061, 0.004),
            rng.choice(("88c1bb", "5fa4a4")),
        )
    q.build("ripples")


def bridge(closing):
    hub = K.empty((0, -55, 0))
    q = Court()
    for i in range(26):
        q.box((0, -0.16 - i * 0.308, -0.108), (5.51, 0.3, 0.216), "a85627" if i % 2 else "954623")
    for x in (-2.64, 2.64):
        q.box((x, -4, -0.04), (0.209, 8, 0.42), "red")
        for i in range(11):
            q.box((x, -0.38 - 0.726 * i, 0.186), (0.139, 0.139, 0.085), "gold")
    q.build("bridge", hub)
    if closing:
        for j in range(16):
            K.key_rot(hub, 35 + 3 * j, (-1.417 * K.smooth(j / 15), 0, 0))
    return hub


def wall(x, y, w, angle, start):
    q = Court()
    for z, h, d, m in (
        (2.89, 5.78, 2.34, "red"),
        (0.47, 0.94, 2.63, "stone"),
        (5.69, 0.18, 2.63, "gold"),
        (5.91, 0.32, 2.96, "blue"),
    ):
        q.box((0, 0, z), (w, d, h), m)
    for s in (-1, 1):
        q.box((0, 0.721 * s, 6.23), (w, 1.66, 0.21), "teal", (-s * 0.35, 0, 0))
        for j in range(int(w / 5)):
            q.box((j * 5 + 0.45 - w / 2, 1.163 * s, 3.29), (0.29, 0.238, 4.66), "lacquer")
    o = q.build("wall", None, (x, y, 0), angle)
    if start:
        rise(o, start, start + 18, hide=True)


def crowd(x, y, nx, ny, spacing=1.06):
    q = Court()
    rng = random.Random(44)
    for i in range(nx):
        for j in range(ny):
            a = x + (i - (nx - 1) / 2 + rng.uniform(-0.18, 0.18)) * spacing
            b = y + j * spacing + rng.uniform(-0.18, 0.18)
            col = rng.choice(("red", "sky", "jade", "rose", "paper", "8b5e94", "blue"))
            q.cone((a, b, 0), 0.343, 0.19, 1.27, col)
            q.cone((a, b, 1.27), 0.151, 0.133, 0.282, "ffcb9c")
            q.cone((a, b, 1.48), 0.174, 0.084, 0.212, "ink")
            q.box((a, b, 0.926), (0.477, 0.477, 0.084), "gold")
    return q.build("people")


def city(mode):
    building = mode == "build"
    close = mode == "close"
    hills(97)
    box(None, (0, 0, -0.55), (92, 110, 1.08), "cfb792")
    box(None, (0, -100, -0.54), (8.1, 74, 1.071), "stone")
    for s in (-1, 1):
        box(None, (0, s * 104, -0.57), (211, 82, 1.09), "moss")
        box(None, (s * 81, 0, -0.58), (54, 126, 1.09), "moss")
        stream(0, s * 59, 108, 8)
        stream(s * 50, 0, 8, 110)
        if building:
            for x, y, w, d in ((0, s * 59, 108, 8), (s * 50, 0, 8, 110)):
                lid = box(None, (x, y, -0.17), (w, d, 0.277), "moss")
                K.key_loc(lid, 19)
                K.key_loc(lid, 44, (x, y, -0.69))
        wall(s * 44, 0, 106, pi / 2, 12 if building else None)
        wall(s * 25.85, -53, 36.3, 0, 23 if building else None)
        for t in (-1, 1):
            base = box(None, (44 * s, 53 * t, 2.95), (8.34, 5.36, 5.9), "red")
            o = hall(44 * s, 53 * t, "blue", 0.624, z=5.9)
            if building:
                K.show(base, 34, pop=9)
                K.show(o, 34, pop=9)
    wall(0, 53, 90, 0, 3 if building else None)
    portal(-53, close, building)
    span = bridge(close)
    if building:
        K.key_scale(span, 42, (1, 0.001, 1))
        K.key_scale(span, 61, 1)
    if close:
        hall(0, -28, "teal")
        for x in (-4, 4):
            tree(x, -45, 4, 1)
        for x, kind in ((-0.66, "lady"), (0.48, "maid")):
            from motion import Actor

            a = Actor(kind, x, -50.2, z=-0.01)
            a.look(1, x * 17)
            a.look(43, 0, 10)
        return
    rich = not building
    box(None, (0, 0, -0.019), (7.6, 105, 0.038), "white")
    for y in (-31, -3, 26):
        box(None, (0, y, -0.016), (86, 5, 0.034), "stone")
    hall(0, 37, "gold", 1.58)
    hall(0, 9, "gold", 1.23)
    stream(0, -18, 25, 16, 0.013)
    q = Court()
    for i in range(25):
        y = -26 + 0.666 * i
        z = 0.052 + 1.63 * sin(pi * i / 24)
        q.box((0, y, z - 0.138), (4.9, 0.716, 0.33), "white")
        for s in (-1, 1):
            q.box((s * 2.33, y, z + 0.32), (0.172, 0.17, 0.71), "red")
            q.box((s * 2.33, y, z + 0.72), (0.185, 0.757, 0.135), "gold")
    q.build("arched")
    # 御道の石の縁と朱の灯柱
    q = Court()
    for s in (-1, 1):
        for y in (-44, -37, -8, 21):
            q.box((s * 3.76, y, 0.008), (0.23, 6, 0.05), "gold")
            for j in (-1, 1):
                q.cone((s * 4.1, y + 2 * j, 0), 0.109, 0.09, 2.76, "red")
                q.lantern(s * 4.1, y + 2 * j, 2.584, 0.339)
        for y in (-31, -3, 26):
            for dy in (-2.6, 2.6):
                q.box((22 * s, y + dy, 0.036), (36, 0.173, 0.15), "white")
        for j, y in enumerate((-41, -21, 10, 38)):
            if rich or 0 < j < 3:
                hall(20 * s, y, "gold" if j in (1, 2) else "teal", 1.01, detail=j in (1, 2))
            if rich:
                for k in (-1, 1):
                    hall(34 * s, y + k * 5, "blue" if j % 2 else "teal", 0.755, detail=False)
                hall(19 * s, y + 7, "teal", 0.56, detail=False)
        for j in range(22):
            tree((9 + 3 * sin(j)) * s, -49 + j * 4.51, 3.52 + cos(j * 2.34), j % 3, j)
            tree((28 + 1.6 * cos(j)) * s, -46 + j * 4.37, 4.3 + sin(j * 4), j % 2, j)
        if rich:
            for y in (-32, -4, 24):
                crowd(21 * s, y, 32, 3)
            crowd(s * 2, -48, 2, 17)
            crowd(s * 2, 17, 2, 7)
            crowd(s * 24, -13, 8, 6)
            crowd(s * 34, 16, 10, 6)
    q.build("avenue")


def ranks(x, start, beat):
    box(None, (x, 0, -0.3), (144, 134, 0.56), "a7a47a")
    for j in range(3):
        o = K.empty((x, 0, 0))
        h = 1.15 + j * 1.72
        y = -15 + 10 * j
        w = 39 - 2 * j
        box(o, (0, y, (h - 0.24) / 2), (w, 10, h - 0.24), "red")
        box(o, (0, y, h - 0.23), (w + 0.16, 10.16, 0.46), "white")
        box(o, (0, y, h - 0.57), (w + 0.06, 10.06, 0.17), "gold")
        if j < 2:
            group = crowd(0, y - 2.1, 26 - j * 8, 5 - j * 2)
            group.parent = o
            group.location.z = h
        else:
            podium = o
        rise(o, start + 5 * j, start + 18 + 5 * j)
    # 四つの屋根を同じ場所で発光材に切り替える
    for s in (-1, 1):
        for j in range(2):
            cx = s * (4.16 + 8.54 * j)
            roof = hall(cx, 5, "blue", 0.55, z=h)
            glow = hall(cx, 5, "sun", 0.55, z=h)
            roof.parent = glow.parent = podium
            f = beat + 4 * ((2 if s > 0 else 1) + j * s)
            K.show(roof, 1, f)
            K.show(glow, f)
            halo = ring(podium, (cx, 5, h + 0.33), 4.04, 0.094, "sun", 0.82)
            K.show(halo, f, pop=5)
        for j in range(13):
            tree(x + s * (20 + j % 2 * 2), -18 + 4 * j, 3.7 + j % 2, j % 3, j)
        for y in (-29, 20, 31):
            hall(x + s * 9, y, "teal", 0.99, detail=False)
