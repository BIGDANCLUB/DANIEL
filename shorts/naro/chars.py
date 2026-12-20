"""「なろう系もしも」用の人形。足元原点、正面 -Y、上 +Z。色は sRGB の16進数。"""

import json
import math
from math import cos, pi, radians, sin

import bpy
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

SPECS = {
    "you": {
        "name": "あなた",
        "hair": "2b2b40",
        "haircut": "messy",
        "eyes": "6784a5",
        "outfit": "blazer",
        "coat": "303d65",
        "accent": "a72e4e",
    },
    "madoka": {
        "name": "白雪まどか",
        "hair": "f7b9af",
        "haircut": "long",
        "eyes": "18bcad",
        "outfit": "cardigan",
        "coat": "ffe5af",
        "accent": "e33858",
        "pin": True,
        "skin": "ffe1ce",
        "height": 0.985,
    },
    "daichi": {
        "name": "大地",
        "hair": "a85736",
        "haircut": "crop",
        "eyes": "cf7730",
        "outfit": "open",
        "coat": "34476b",
        "accent": "ba3544",
        "skin": "fac398",
        "height": 0.99,
    },
    "kujo": {
        "name": "九条先輩",
        "hair": "e7b779",
        "haircut": "part",
        "eyes": "8575ad",
        "outfit": "council",
        "coat": "fffaf1",
        "accent": "30446b",
        "height": 1.075,
    },
}
FACES = ("neutral", "smile", "surprised", "blush", "sad", "angry")


def rgb(c):
    return ImageColor.getrgb("#" + c)


def mix(c, d, t):
    return "".join(f"{round(a * (1 - t) + b * t):02x}" for a, b in zip(rgb(c), rgb(d)))


def linear(c):
    return tuple(v / 3294.6 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb(c))


def _arc(a, b, c, steps=32):
    return [
        tuple((1 - t) ** 2 * i + 2 * t * (1 - t) * j + t * t * k for i, j, k in zip(a, b, c))
        for t in (n / steps for n in range(steps + 1))
    ]


def _portrait(s, emotion):
    """1024角の顔。瞳はまぶたの曲線と白目の内側にクリップする。"""
    scale = 2
    size = 1024 * scale
    skin = s["skin"]
    img = Image.new("RGB", (size, size), rgb(skin))
    girl = s["haircut"] == "long"
    narrow = s["haircut"] == "part"
    lively = s["haircut"] == "crop"
    ink = "4a2838" if girl else "282036"
    brow = mix(s["hair"], "421d33", 0.58)
    eye = s["eyes"]
    shy = emotion == "blush"
    shock = emotion == "surprised"
    sad = emotion == "sad"
    angry = emotion == "angry"
    happy = emotion == "smile"
    draw = ImageDraw.Draw(img)

    def pts(path):
        return [(round(x * scale), round(y * scale)) for x, y in path]

    def oval(x, y, w, h, c):
        draw.ellipse(pts([(x - w, y - h), (x + w, y + h)]), fill="#" + c)

    def line(path, c, w):
        draw.line(pts(path), fill="#" + c, width=int(w * scale), joint="curve")
        for x, y in (path[0], path[-1]):
            oval(x, y, w / 2, w / 2, c)

    def poly(path, c):
        draw.polygon(pts(path), fill="#" + c)

    for sign in [-1, 1]:
        cx = 512 + sign * 188
        cy = 586 + (12 if shy else 0)

        def point(x, y, cx=cx, cy=cy, sign=sign):
            return cx + x * sign, cy + y

        def curve(a, b, c):
            return _arc(point(*a), point(*b), point(*c))

        x, y = point(68, 115)
        haze = Image.new("L", img.size)
        w = 132 if shy else 83
        ImageDraw.Draw(haze).ellipse(
            pts([(x - w, y - 39), (x + w, y + 39)]), 175 if shy else 95 if girl else 59
        )
        img.paste("#ff6579", (0, 0, size, size), haze.filter(ImageFilter.GaussianBlur(31 * scale)))
        if shy or girl:
            for k in [-1, 0, 1]:
                line([(x + 20 * k - 6, y + 9), (x + 20 * k + 5, y - 8)], "ef7780" if shy else "f48d8c", 5)
        # 白目、虹彩、反射光
        h = 127 if shock else 72 if narrow else 109 if girl else 98
        slope = 49 if angry else -30 if sad else 22 if narrow else 5
        arch = -h * (1.09 if angry else 1.54 if sad else 1.82)
        top = curve((-107, -18 + slope), (0, arch), (111, -26 - slope))
        bottom = curve((111, -26 - slope), (38, 1.48 * h), (-107, -18 + slope))
        lid = top + bottom
        if happy:
            line(curve((-95, 20), (0, -105), (104, 16)), ink, 23)
            if girl:
                line([point(70, -9), point(112, -21)], ink, 13)
        else:
            old = img.copy()
            poly(lid, "fffaf8")
            ix = cx - sign * 6 + (22 if shy else 0)
            iy = cy + (13 if shy else -6 if sad else -13)
            rx = 58 if shock else 85
            ry = 76 if shock else 90 if narrow else 112
            oval(ix, iy, rx, ry, ink)
            for j in range(-ry + 8, ry - 7):
                span = (rx - 9) * math.sqrt(max(0, 1 - (j / (ry - 7)) ** 2))
                c = mix(mix(eye, "1a1633", 0.79), eye, max(0, (j / ry + 0.53) * 0.66))
                draw.line(pts([(ix - span, iy + j), (ix + span, iy + j)]), fill="#" + c, width=scale + 1)
            oval(ix, iy - 12, rx * 0.48, ry * 0.62, mix(eye, "100d2c", 0.8))
            line(
                _arc((ix - rx * 0.5, iy + ry * 0.57), (ix, iy + ry * 0.96), (ix + rx * 0.51, iy + ry * 0.56)),
                mix(eye, "fffbd8", 0.53),
                10,
            )
            oval(ix - rx * 0.41, iy - ry * 0.36, 24 if girl else 21, 25, "ffffff")
            oval(ix + rx * 0.52, iy + ry * 0.23, 11, 12, "ffffff")
            oval(ix - rx * 0.12, iy + ry * 0.42, 6, 6, "fff8c5")
            mask = Image.new("L", img.size)
            ImageDraw.Draw(mask).polygon(pts(lid), 255)
            img.paste(old, mask=Image.eval(mask, lambda v: 255 - v))
            line(top, ink, 18 if girl else 15)
            poly(top + curve((134, -51 - slope), (23, arch - h * 0.28), (-107, -18 + slope)), ink)
            line(bottom[:9], ink, 8)
            if girl:
                poly([point(73, -61 - slope), point(105, -106 - slope), point(100, -40 - slope)], ink)
            if sad:
                oval(*point(67, 59), 23, 14, "8cceee")
                oval(*point(61, 55), 10, 5, "ffffff")
        off = {"neutral": 0, "blush": -22, "angry": 71, "sad": -44, "smile": -5, "surprised": 0}[emotion]
        yb = -119 if angry else -145 if shock else -121 if not happy else -111
        line(curve((-78, yb + off), (5, yb - 42), (84, yb - off * 0.5 + 12)), brow, 14 if girl else 19)
    oval(512, 677, 9, 5, "f19e88")
    mouth = "763845"
    if shock:
        oval(512, 774, 48, 62, mouth)
        oval(512, 800, 34, 25, "f68c91")
    elif happy or (lively and emotion == "neutral"):
        poly(_arc((424, 726), (512, 748), (600, 726)) + _arc((600, 726), (512, 932), (424, 726)), mouth)
        poly(_arc((465, 792), (512, 756), (559, 792)) + _arc((559, 792), (512, 852), (465, 792)), "ff939d")
        line(_arc((444, 738), (512, 750), (580, 738)), "fffdf5", 16)
    elif shy:
        line(_arc((463, 758), (490, 782), (512, 759)) + _arc((512, 759), (534, 782), (561, 758)), mouth, 11)
    elif angry or sad:
        line(_arc((456, 782), (512, 721 if angry else 741), (568, 782)), mouth, 14)
    else:
        line(_arc((452, 741), (512, 794 if girl else 782), (572, 741)), mouth, 12)
    return img.resize((1024, 1024), Image.Resampling.LANCZOS)


def set_face(root, expression):
    if expression not in FACES:
        raise ValueError(expression)
    spec = json.loads(root["spec"])
    key = "naro." + ".".join([spec[k] for k in ("haircut", "hair", "eyes", "skin")] + [expression])
    tex = bpy.data.images.get(key)
    if tex is None:
        pixels = _portrait(spec, expression).convert("RGBA")
        tex = bpy.data.images.new(key, 1024, 1024)
        tex.pixels.foreach_set((np.asarray(pixels, dtype=np.float32)[::-1] / 255).ravel())
        tex.pack()
    root["face_mesh"].active_material.node_tree.nodes["portrait"].image = tex
    root["expression"] = expression


def material(color):
    key = "naro." + color
    mat = bpy.data.materials.get(key)
    if mat:
        return mat
    mat = bpy.data.materials.new(key)
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*linear(color), 1)
    bs.inputs["Roughness"].default_value = 0.69
    bs.inputs["Specular IOR Level"].default_value = 0.24
    return mat


def link(name, parent, pos, data=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    return obj


def mesh(name, p, pos, col, verts, faces, smooth=False, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    ob = link(name, p, pos, data)
    data.materials.append(material(col) if isinstance(col, str) else col)
    if smooth or bevel:
        data.polygons.foreach_set("use_smooth", [True] * len(faces))
    if bevel:
        mod = ob.modifiers.new("round", "BEVEL")
        mod.width = bevel
        mod.segments = 4
        mod.harden_normals = True
        ob.modifiers.new("normals", "WEIGHTED_NORMAL")
    return ob


def plate(p, name, col, xy, y, depth=0.025, bevel=0.006):
    """正面から見た (x,z) 多角形を厚み付きの部品にする。"""
    if sum(a * d - b * c for (a, b), (c, d) in zip(xy, xy[1:] + xy[:1])) < 0:
        xy = xy[::-1]
    n = len(xy)
    verts = [(x, dy, z) for dy in [-depth / 2, depth / 2] for x, z in xy]
    faces = [list(range(n)), list(reversed(range(n, 2 * n)))] + [
        (i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)
    ]
    return mesh(name, p, (0, y, 0), col, verts, faces, bevel=bevel)


def box(p, name, col, pos, dims, r=0.01, tilt=0):
    w, d, h = [x * 0.5 for x in dims]
    a = plate(p, name, col, [(-w, -h), (w, -h), (w, h), (-w, h)], 0, 2 * d, r)
    a.location = pos
    a.rotation_euler.y = radians(tilt)
    return a


def sp(x, power):
    return math.copysign(abs(x) ** power, x)


def rings(p, name, col, pos, rows):
    n = len(rows[0])
    last = (len(rows) - 1) * n
    faces = [list(reversed(range(n))), list(range(last, last + n))]
    for i in range(0, last, n):
        for j in range(n):
            a = i + j
            b = i + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    return mesh(name, p, pos, col, [v for row in rows for v in row], faces, True)


def puff(p, name, col, pos, dims, power=0.8, tilt=0):
    w, d, h = [x * 0.5 for x in dims]
    rows = []
    for v in np.linspace(-pi / 2 + 0.001, pi / 2 - 0.001, 25):
        k = cos(v) ** power
        rows.append(
            [
                (w * k * sp(cos(t), power), d * k * sp(sin(t), power), h * sp(sin(v), power))
                for t in np.arange(48) * (pi / 24)
            ]
        )
    ob = rings(p, name, col, pos, rows)
    ob.rotation_euler.y = radians(tilt)
    return ob


def _head(root, p, s, soft):
    mat = material(s["skin"]).copy()
    tree = mat.node_tree
    node = tree.nodes.new("ShaderNodeTexImage")
    node.name = "portrait"
    node.extension = "EXTEND"
    tree.links.new(node.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob = puff(p, "cheeks", mat, (0, 0, 0), (1.38, 1.1, 1.16), 0.69 if soft else 0.31)
    root["face_mesh"] = ob
    data = ob.data
    # 裏側は肌色の隅を参照。既定の面ごとのUVは使わない。
    uv = data.uv_layers.new(do_init=False)
    for face in data.polygons:
        if face.center.y < 0:
            for idx in face.loop_indices:
                x, _y, z = data.vertices[data.loops[idx].vertex_index].co
                uv.data[idx].uv = (0.5 + x / 1.38, 0.5 + z / 1.16)
    set_face(root, "neutral")


def _lock(p, name, col, path, width, depth, power):
    # 根元を回転中心にし、断面を曲線に沿って変形する
    base = np.array(path[0][:3])
    nodes = np.array([path[0], *path, path[-1]])
    rows = []
    for i in range(len(path) - 1):
        a, b, c, d = nodes[i : i + 4]
        for t in np.linspace(0, 1, 7, endpoint=i == len(path) - 2):
            x, y, z, k = b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
            x, y, z = np.array([x, y, z]) - base
            rows.append(
                [
                    (
                        x + width * k * 0.5 * sp(cos(u), power),
                        y + depth * math.sqrt(max(0.001, k)) * 0.5 * sp(sin(u), power),
                        z,
                    )
                    for u in np.arange(24) * (pi / 12)
                ]
            )
    return rings(p, name, col, base, rows[::-1])


def _hair(root, p, s, soft):
    h = s["hair"]
    dark = mix(h, "63213d", 0.19)
    light = mix(h, "fff3cc", 0.14 if h != "2b2b40" else 0.075)
    cut = s["haircut"]
    long = cut == "long"
    power = 0.77 if soft else 0.42
    shape = 0.69 if soft else 0.33
    # 頭頂から後頭部まで連続する帽子状の面
    cap = []
    for a in np.linspace(0, pi / 2 - 0.001, 25):
        row = []
        for u in np.arange(64) * pi / 32:
            front = max(0, -sp(sin(u), shape))
            edge = -0.43 + 0.72 * front**3
            z = edge + (0.68 - edge) * sp(sin(a), shape)
            f = (1 - (abs(z) / 0.69) ** (2 / shape)) ** (shape / 2)
            row.append((0.754 * f * sp(cos(u), shape), 0.604 * f * sp(sin(u), shape) + 0.025, z))
        cap.append(row)
    rings(p, "crown", h, (0, 0, 0), cap)
    if long:
        for i in range(-3, 4):
            x = i * 0.207
            y = 0.535 - 0.019 * i * i
            z = -1.53 + 0.025 * i * i
            lock = _lock(
                p,
                "flow",
                mix(dark, h, 0.6) if i % 2 else h,
                [
                    (x * 0.77, y - 0.135, 0.446, 0.5),
                    (x * 0.98, y, 0.13, 1.075),
                    (x, y + 0.024, -0.045, 1.12),
                    (x * 1.03, y + 0.052, -0.73, 1.1),
                    (x * 1.07, y + 0.084, z + 0.13, 1.02),
                    (x * 1.04, y + 0.108, z, 0.66),
                    (x * 0.97, y + 0.105, z - 0.057, 0.065),
                ],
                0.293,
                0.34,
                power,
            )
            root["flow" + str(i)] = lock
    for sign in [-1, 1]:
        # もみあげと頬にかかる左右の毛束
        def X(x, sign=sign):
            return x * sign

        _lock(
            p,
            "temple",
            h,
            [
                (X(0.423), -0.15, 0.48, 0.42),
                (X(0.65), -0.20, 0.29, 1),
                (X(0.68), -0.205, -0.08, 0.89),
                (X(0.63), -0.19, -0.31, 0.04),
            ],
            0.246,
            0.47,
            power,
        )
        if long:
            lock = _lock(
                p,
                "sidelock",
                h,
                [
                    (X(0.39), -0.24, 0.49, 0.43),
                    (X(0.589), -0.435, 0.22, 1.11),
                    (X(0.61), -0.43, -0.27, 1),
                    (X(0.608), -0.365, -0.68, 0.83),
                    (X(0.56), -0.38, -0.9, 0.63),
                    (X(0.48), -0.407, -1.005, 0.045),
                ],
                0.202,
                0.245,
                power,
            )
            root["side" + str(sign)] = lock
        else:
            for i in range(3):
                y = 0.025 + i * 0.18
                _lock(
                    p,
                    "nape",
                    dark if i == 2 else h,
                    [
                        (X(0.64 - i * 0.034), y, 0.33, 0.65),
                        (X(0.68 - i * 0.036), y, 0.0, 1),
                        (X(0.68 - i * 0.042), y + 0.02, -0.25, 0.92),
                        (X(0.63 - i * 0.03), y + 0.065, -0.46 + 0.04 * (i % 2), 0.045),
                    ],
                    0.196,
                    0.27,
                    power,
                )
    # (生え際x, 毛先x, 毛先z, 幅)
    bangs = {
        "long": [
            (-0.4, -0.536, 0.102, 0.25),
            (0.36, 0.504, 0.09, 0.25),
            (-0.24, -0.334, 0.14, 0.236),
            (0.203, 0.3, 0.141, 0.258),
            (-0.095, -0.132, 0.139, 0.225),
            (0.058, 0.087, 0.14, 0.231),
        ],
        "messy": [
            (-0.31, -0.60, -0.086, 0.26),
            (0.32, 0.592, -0.058, 0.26),
            (-0.238, -0.375, 0.08, 0.33),
            (0.2, 0.425, 0.074, 0.35),
            (-0.078, -0.217, 0.071, 0.28),
            (0.082, 0.224, 0.065, 0.274),
            (0.175, -0.023, -0.042, 0.287),
        ],
        "crop": [
            (-0.31, -0.563, 0.082, 0.285),
            (0.31, 0.562, 0.085, 0.28),
            (-0.12, -0.304, 0.216, 0.34),
            (0.202, 0.33, 0.192, 0.286),
            (0.01, 0.069, 0.163, 0.35),
        ],
        "part": [
            (-0.25, -0.587, -0.028, 0.302),
            (0.25, 0.576, 0.029, 0.286),
            (-0.13, -0.425, 0.064, 0.364),
            (-0.148, 0.418, 0.104, 0.39),
            (-0.183, 0.266, 0.137, 0.304),
        ],
    }[cut]
    for i, (start, end, z, w) in enumerate(bangs):
        y = -0.589 + abs(end) ** 4 * (0.94 if soft else 0.45) - i * 0.008
        x = 0.24 * start + 0.76 * end
        mid = (0.62 + z) * 0.5
        path = [
            (start, -0.24, 0.632, 0.26),
            (start * 0.7 + end * 0.3, y + 0.11, 0.528, 0.87),
            (x, y, mid, 1.065),
        ]
        if long:
            path.extend(
                [(end, y - 0.012, z + 0.035, 0.974), (end, y - 0.01, z, 0.72), (end, y, z - 0.012, 0.15)]
            )
        else:
            path.extend(
                [(x * 0.5 + end * 0.5, y - 0.004, z + (mid - z) * 0.42, 0.73), (end, y - 0.006, z, 0.035)]
            )
        _lock(p, "fringe", light if i == 3 else h, path, w, 0.18, power)
    if cut in ("messy", "crop"):
        for i in range(2):
            side = 1 if cut == "messy" else -1
            _lock(
                p,
                "cowlick",
                h,
                [
                    (side * (0.354 - i * 0.22), -0.1, 0.781 - i * 0.043, 0.02),
                    (side * (0.146 - i * 0.166), -0.148, 0.707 - i * 0.025, 0.69),
                    (-side * (0.015 + i * 0.16), -0.152, 0.561, 1),
                ],
                0.25,
                0.28,
                power,
            )
    if s.get("pin"):
        # 二層の星。髪の濃淡に埋もれない蜂蜜色の縁
        pin = link("pin", p, (0.49, -0.687, 0.192))
        pin.rotation_euler = (0, radians(12), radians(13))
        for r, c, y in [(0.165, "bd652c", 0), (0.145, "ffcc39", -0.024), (0.102, "fff097", -0.042)]:
            star = [(sin(i * pi / 5) * r * k, cos(i * pi / 5) * r * k) for i, k in enumerate([1, 0.52] * 5)]
            plate(pin, "star", c, star, y, 0.033, 0.009)
        puff(pin, "spark", "fffce0", (-0.026, -0.062, 0.034), (0.035, 0.014, 0.035))


def _uniform(p, s, soft):
    coat = s["coat"]
    accent = s["accent"]
    kind = s["outfit"]
    girl = kind == "cardigan"
    open_front = kind == "open"
    white = "fffafa"
    trim = (
        "e9ae53" if kind == "council" else mix(coat, "724452" if girl else "ffffff", 0.22 if girl else 0.125)
    )
    gold = "ffc76d"
    box(p, "neck", s["skin"], (0, 0, 1.898), (0.25, 0.249, 0.245), 0.068)
    box(
        p,
        "shirt" if open_front else "jacket",
        white if open_front else coat,
        (0, 0, 1.43),
        (0.794, 0.454, 0.878),
        0.145 if soft else 0.064,
    )
    if not open_front:
        plate(p, "shirt", white, [(-0.235, 1.845), (0.235, 1.845), (0, 1.409)], -0.228)
    for sign in [-1, 1]:

        def shape(name, col, points, y, thickness=0.027, sign=sign):
            return plate(p, name, col, [(x * sign, z) for x, z in points], y, thickness)

        if open_front:
            box(
                p, "open jacket", coat, (0.285 * sign, 0, 1.423), (0.3, 0.501, 0.89), 0.082 if soft else 0.038
            )
        edge = 0.135 if open_front else 0.003
        shape(
            "lapel",
            trim,
            [(0.15, 1.85), (0.3, 1.739), (0.22, 1.708), (0.272, 1.664), (edge, 1.39), (edge, 1.474)],
            -0.26 if open_front else -0.249,
        )
        shape("collar", white, [(0, 1.805), (0.116, 1.88), (0.202, 1.81), (0.108, 1.668)], -0.279)
        if not girl:
            shape(
                "pocket",
                trim,
                [(0.165, 1.231), (0.335, 1.26), (0.335, 1.205), (0.165, 1.18)],
                -0.251 if open_front else -0.228,
            )
        else:
            shape(
                "ribbon tail",
                accent,
                [(0.012, 1.745), (0.094, 1.731), (0.155, 1.51), (0.077, 1.549), (0.042, 1.506)],
                -0.301,
            )
            puff(p, "ribbon", accent, (sign * 0.106, -0.345, 1.707), (0.199, 0.106, 0.171), 0.57, sign * -13)
            puff(
                p,
                "fold",
                mix(accent, "861638", 0.4),
                (sign * 0.09, -0.396, 1.706),
                (0.089, 0.014, 0.032),
                0.81,
            )
    if girl:
        puff(p, "knot", "fe6573", (0, -0.4, 1.71), (0.11, 0.083, 0.116), 0.59)
        box(p, "ribbing", trim, (0, 0, 1.03), (0.796, 0.493, 0.105), 0.035)
        box(p, "placket", trim, (0, -0.218, 1.254), (0.067, 0.026, 0.337))
    else:
        plate(
            p,
            "tie",
            accent,
            [
                (-0.047, 1.713),
                (0.047, 1.713),
                (0.079, 1.29 if open_front else 1.45),
                (0, 1.21 if open_front else 1.403),
                (-0.079, 1.29 if open_front else 1.45),
            ],
            -0.283,
        )
        box(p, "knot", accent, (0, -0.302, 1.755), (0.122, 0.065, 0.098), 0.024)
    if not open_front:
        for z in [1.34, 1.163]:
            puff(p, "button", gold, (0, -0.248, z), (0.062, 0.04, 0.062))
    if girl:
        # ボックスプリーツ
        rows = []
        for z, k in [(0.799, 1.0), (0.815, 1.02), (0.977, 0.809), (1.024, 0.653)]:
            row = []
            for i in range(20):
                for a, r in [(0, 0.946), (0.15, 1), (0.82, 1)]:
                    t = (i + a) * pi / 10
                    row.append((0.501 * k * r * sp(cos(t), 0.78), 0.32 * k * r * sp(sin(t), 0.78), z))
            rows.append(row)
        ob = rings(p, "pleats", s["bottom"], (0, 0, 0), rows)
        for f in ob.data.polygons:
            f.use_smooth = False
    else:
        box(p, "waist", s["bottom"], (0, 0, 1.005), (0.701, 0.398, 0.204), 0.055)


def _limbs(root, s, soft):
    girl = s["outfit"] == "cardigan"
    for sign, suffix in [(-1, "R"), (1, "L")]:
        arm = link("arm." + suffix, root, (sign * 0.493, 0, 1.712))
        root["arm." + suffix] = arm
        leg = link("leg." + suffix, root, (sign * (0.177 if girl else 0.19), 0, 1.015))
        root["leg." + suffix] = leg
        coat = s["coat"]
        cuff = mix(coat, "6c3847" if girl else "ffffff", 0.17)
        if soft:
            puff(arm, "sleeve", coat, (0, 0, -0.245), (0.315, 0.41, 0.806), 0.55)
            puff(arm, "mitten", s["skin"], (0, 0, -0.699), (0.249, 0.29, 0.299))
            puff(arm, "thumb", s["skin"], (-sign * 0.062, -0.125, -0.672), (0.127, 0.118, 0.162))
        else:
            box(arm, "sleeve", coat, (0, 0, -0.246), (0.264, 0.369, 0.772), 0.051)
            box(arm, "hand", s["skin"], (0, 0, -0.7), (0.22, 0.307, 0.241), 0.049)
        box(arm, "cuff", cuff, (0, 0, -0.571), (0.302, 0.401, 0.114), 0.05 if soft else 0.017)
        if s["outfit"] == "council" and sign == 1:
            for z, h, col in [(-0.157, 0.186, "af304b"), (-0.09, 0.014, "ffcd64"), (-0.221, 0.014, "ffcd64")]:
                box(arm, "band", col, (0, 0, z), (0.336, 0.432, h), 0.043 if h > 0.1 else 0.006)
        if girl:
            box(leg, "leg", s["skin"], (0, 0, -0.331), (0.242, 0.264, 0.628), 0.11 if soft else 0.041)
            box(leg, "sock", "fffdf5", (0, 0, -0.638), (0.26, 0.28, 0.437), 0.101 if soft else 0.029)
            box(leg, "sock top", "fbf4ed", (0, 0, -0.448), (0.268, 0.29, 0.079), 0.036)
        else:
            box(leg, "trousers", s["bottom"], (0, 0, -0.4), (0.329, 0.374, 0.838), 0.118 if soft else 0.038)
        shoe = "824542" if girl else "392e41"
        w = 0.33 if girl else 0.367
        if soft:
            puff(leg, "loafer", shoe, (0, -0.072, -0.889), (w, 0.557, 0.25), 0.69)
            puff(leg, "sole", "442c38", (0, -0.071, -0.983), (w * 0.91, 0.501, 0.064), 0.54)
        else:
            box(leg, "loafer", shoe, (0, -0.072, -0.891), (w, 0.52, 0.22), 0.059)
            box(leg, "sole", "442c38", (0, -0.072, -0.986), (w, 0.514, 0.058), 0.021)
        box(leg, "strap", mix(shoe, "ffdad5", 0.19), (0, -0.211, -0.792), (w * 0.89, 0.098, 0.065), 0.028)


def pose(root, name):
    """立ち姿を基準にポーズを上書きする。表情は独立。"""
    if name not in ("stand", "walk", "surprised", "wave"):
        raise ValueError(name)
    root["head"].rotation_euler = (0, 0, 0)
    for side, sg in [("R", -1), ("L", 1)]:
        arm = root["arm." + side]
        leg = root["leg." + side]
        arm.rotation_euler = (0, radians(-sg * 7), 0)
        leg.rotation_euler = (0, 0, 0)
        if name == "walk":
            arm.rotation_euler.x = radians(24 * sg)
            leg.rotation_euler.x = radians(-23 * sg)
        if name == "surprised":
            arm.rotation_euler = (radians(-63), radians(-sg * 24), 0)
            root["head"].rotation_euler.x = radians(-6)
        if name == "wave" and side == "L":
            arm.rotation_euler = (radians(-25), radians(-122), 0)
            root["head"].rotation_euler.y = radians(-6)


def build_character(spec, style="A"):
    if style not in ("A", "B"):
        raise ValueError(style)
    s = {**SPECS["you"], "skin": "ffdbc1", "height": 1, **spec}
    s.setdefault("bottom", "30365d" if s["outfit"] == "cardigan" else "595972")
    soft = style == "B"
    root = link(s["name"], None, (0, 0, 0))
    root["spec"] = json.dumps(s)
    root["style"] = style
    root.scale = (s["height"],) * 3
    _uniform(root, s, soft)
    _limbs(root, s, soft)
    joint = link("neck pivot", root, (0, 0, 1.91))
    root["head"] = joint
    head = link("head", joint, (0, 0, 0.565))
    if soft:
        head.scale = (1.065, 1.06, 1.02)
    _head(root, head, s, soft)
    _hair(root, head, s, soft)
    pose(root, "stand")
    return root
