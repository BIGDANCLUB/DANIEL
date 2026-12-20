"""「なろう系もしも」用の人形。足元原点、正面 -Y、上 +Z。色は sRGB の16進数。"""

import itertools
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
CAST = tuple(SPECS)
for variant, colors in {
    "m1": {
        "hair": "f7baae",
        "tip": "ed92a0",
        "eyes": "16bcae",
        "glow": "baffdd",
        "coat": "ffe3b4",
        "accent": "dc335c",
    },
    "m2": {
        "hair": "c9e1fc",
        "tip": "9ac7ee",
        "eyes": "637bf5",
        "glow": "8ef7ff",
        "coat": "486586",
        "accent": "41b9c7",
    },
    "m3": {
        "hair": "edc293",
        "tip": "ff839f",
        "eyes": "15aeaa",
        "glow": "ffcc55",
        "coat": "fff0df",
        "accent": "b73664",
    },
}.items():
    SPECS["madoka_" + variant] = {**SPECS["madoka"], "variant": variant, **colors}

FACES = ("neutral", "smile", "surprised", "blush", "sad", "angry", "wink", "teary")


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
    beauty = root.get("v2", False) or expression in ("wink", "teary")
    key = ".".join(
        [
            "naro2" if beauty else "naro",
            *(spec.get(k, "") for k in ("haircut", "hair", "eyes", "skin", "glow")),
            expression,
        ]
    )
    tex = bpy.data.images.get(key)
    if tex is None:
        pixels = (_beauty_portrait if beauty else _portrait)(spec, expression).convert("RGBA")
        tex = bpy.data.images.new(key, *pixels.size)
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
        arm.rotation_euler = (0, radians(-sg * (12 if root.get("v2", False) else 7)), 0)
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


def build_character(spec, style="A", *, legacy=False):
    """B は改訂版。初版のシート再現時のみ legacy=True。"""
    if style not in ("A", "B"):
        raise ValueError(style)
    s = {**SPECS["you"], "skin": "ffdbc1", "height": 1, **spec}
    s.setdefault("bottom", "30365d" if s["outfit"] == "cardigan" else "595972")
    soft = style == "B"
    root = link(s["name"], None, (0, 0, 0))
    root["spec"] = json.dumps(s)
    root["style"] = style
    root.scale = (s["height"],) * 3
    if soft and not legacy:
        root["v2"] = True
        _doll(root, s)
        pose(root, "stand")
        return root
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


def _beauty_portrait(s, emotion):
    """正面投影。4096で描き、縮小した2048角を全ポーズで共有する。"""
    scale = 4
    size = 1024 * scale
    img = Image.new("RGB", (size, size), "#" + s["skin"])
    draw = ImageDraw.Draw(img)
    girl = s["haircut"] == "long"
    kujo = s["haircut"] == "part"
    ink = "422038" if girl else "251b30"
    brow = mix(s["hair"], "4d2039", 0.63)
    eye = s["eyes"]
    glow = s.get("glow", mix(eye, "fff7be", 0.64))
    shy, shock, sad, angry, happy, wink, wet = [
        emotion == e for e in ("blush", "surprised", "sad", "angry", "smile", "wink", "teary")
    ]

    def points(path):
        return [(round(x * scale), round(y * scale)) for x, y in path]

    def oval(x, y, a, b, col):
        draw.ellipse(points([(x - a, y - b), (x + a, y + b)]), "#" + col)

    def polygon(path, col):
        draw.polygon(points(path), "#" + col)

    def stroke(path, c, width):
        draw.line(points(path), "#" + c, width=round(width * scale), joint="curve")
        for x, y in (path[0], path[-1]):
            oval(x, y, width / 2, width / 2, c)

    def blush(x, y, a, b, col, alpha):
        mask = Image.new("L", (4 * a * scale, 4 * b * scale))
        ImageDraw.Draw(mask).ellipse((a * scale, b * scale, 3 * a * scale, 3 * b * scale), alpha)
        img.paste(
            "#" + col,
            ((x - 2*a)*scale, (y - 2*b)*scale, (x + 2*a)*scale, (y + 2*b)*scale),
            mask.filter(ImageFilter.GaussianBlur(0.63 * b * scale)),
        )

    if shy:
        blush(512, 690, 179, 45, "ff6679", 97)
    for side in (-1, 1):
        cx = 512 + side * (166 if girl else 171)
        cy = 591 + (9 if shy else 0)

        def pt(x, y, cx=cx, cy=cy, side=side):
            return cx + side * x * (1 if girl else 0.92), cy + y * (1 if girl else 0.70 if kujo else 0.84)

        def arc(a, b, c):
            return _arc(pt(*a), pt(*b), pt(*c))

        x = 512 + side * 242
        blush(
            x,
            697,
            102 if shy else 79,
            39,
            "ff5a74",
            198 if shy else 130 if girl else 65,
        )
        if girl or shy:
            for j in (-1, 0, 1):
                stroke([(x + j * 18 - 5, 705), (x + j * 18 + 4, 690)], "ed7982", 3)
            oval(x - 39, 690, 6, 3, "fff7e6")
        closed = happy or (wink and side == 1)
        slope = 45 if angry else -29 if sad or wet else 18 if kujo else -9 if girl else 6
        high = -111 if shock else -63 if angry else -81 if sad else -94
        outer = (119, -13 - slope)
        inner = (-113, -5 + slope * 0.6)
        if closed:
            lid = arc((-103, 19), (1, -98), (123, 13))
            polygon(lid + arc((138, 13), (7, -148), (-103, 19)), ink)
            stroke(lid, ink, 6)
            if girl:
                polygon([pt(82, -24), pt(141, -28), pt(109, 2)], ink)
        else:
            peak = (3, high)
            top = arc(inner, (-77, high), peak) + arc(peak, (83, high), outer)
            bottom = arc(outer, (103, 99), (5, 99)) + arc((5, 99), (-99, 98), inner)
            bounds = (
                int((cx - 150) * scale),
                int((cy - 160) * scale),
                int((cx + 150) * scale),
                int((cy + 150) * scale),
            )
            old = img.crop(bounds)
            polygon(top + bottom, "fffeff")
            polygon(top + [(x, y + 35) for x, y in top[::-1]], "e3daed")
            ix = cx - side * 10 + (23 if shy else 0)
            iy = cy + (7 if shy else -5)
            rx = (71 if shock else 94) * (1 if girl else 0.88)
            ry = (94 if shock else 114) * (1 if girl else 0.76 if kujo else 0.89)
            oval(ix, iy, rx, ry, ink)
            stops = [
                (0, "231731"),
                (0.34, mix(eye, "211239", 0.71)),
                (0.62, eye),
                (0.87, glow),
                (1, eye),
            ]
            palette = []
            for (v, c), (w, d) in itertools.pairwise(stops):
                palette.extend(mix(c, d, j / 100) for j in np.linspace(0, 100, round((w - v) * 500)))
            for j, col in enumerate(palette):
                t = 2 * j / len(palette) - 1
                span = (rx - 8) * math.sqrt(1 - t * t)
                y = iy + (ry - 8) * t
                draw.line(points([(ix - span, y), (ix + span, y)]), "#" + col, width=3)

            def iris(x, y, ix=ix, iy=iy, rx=rx, ry=ry):
                return ix + rx * x, iy + ry * y

            for k in range(-7, 8):
                t = 0.16 * k
                a = 0.59 + 0.10 * cos(13 * t)
                stroke(
                    [iris(a * sin(t), a * cos(t)), iris(0.82 * sin(t), 0.82 * cos(t))],
                    mix(eye, glow, 0.52),
                    3,
                )
            oval(ix, iy - 0.15 * ry, 0.49 * rx, 0.63 * ry, mix(eye, "211732", 0.85))
            oval(ix, iy - 0.17 * ry, 0.35 * rx, 0.47 * ry, "21172f")
            stroke(
                _arc(iris(-0.47, 0.51), iris(-0.05, 0.84), iris(0.39, 0.55)),
                mix(glow, "fffbd9", 0.64),
                7,
            )
            oval(*iris(-0.41, -0.41), 23, 22, "ffffff")
            oval(*iris(-0.12, -0.56), 7, 7, "ffffff")
            oval(*iris(0.54, 0.20), 11, 11, "ffffff")
            oval(*iris(0.38, 0.36), 4, 4, "fffce3")
            if girl:
                polygon(
                    [
                        iris(
                            -0.43 + 0.15 * r * sin(k * pi / 4),
                            0.29 + 0.17 * r * cos(k * pi / 4),
                        )
                        for k, r in enumerate([1, 0.28] * 4)
                    ],
                    "fffac7",
                )
                oval(*iris(0.49, -0.34), 9, 6, mix(eye, "ffffff", 0.46))
            mask = Image.new("L", old.size, 255)
            ImageDraw.Draw(mask).polygon([(x - bounds[0], y - bounds[1]) for x, y in points(top + bottom)], 0)
            img.paste(old, bounds, mask)
            thickness = 22 if girl else 17
            high -= thickness
            wing = (151 if girl else 135, outer[1] - 41)
            polygon(
                top + arc(wing, (87, high), (3, high)) + arc((3, high), (-74, high), inner),
                ink,
            )
            stroke(top, ink, 5)
            stroke(bottom[:20], ink, 5)
            stroke(arc((-82, high + 23), (-22, high - 32), (50, high - 7)), brow, 4)
            if girl:
                for a, b, c in [
                    ((85, high + 40), (121, high + 9), (106, high + 63)),
                    ((113, outer[1] - 25), (149, outer[1] - 16), (115, outer[1] + 6)),
                    ((95, 46), (121, 54), (85, 53)),
                    ((80, 60), (95, 71), (72, 65)),
                ]:
                    polygon([pt(*a), pt(*b), pt(*c)], ink)
            if wet:
                for j in (0, 1):
                    x, y = pt(72 + j * 21, 75 - j * 5)
                    oval(x, y, 28 - j * 10, 15, "86c9f3")
                    oval(x, y - 3, 24 - j * 10, 11, "daffff")
                    oval(x - 6, y - 6, 11, 6, "ffffff")
                stroke(bottom[15:45], "e0ffff", 6)
                oval(*pt(96, 102), 10, 13, "a4dbf5")
                oval(*pt(94, 98), 6, 6, "ffffff")
        by = -157 if shock else -151 if girl else -166
        off = 55 if angry else -38 if sad or wet else -18 if shy else 0
        path = arc((-90, by + off), (-18, by - 42), (80, by - off * 0.56 + 7))
        polygon(
            path + arc((80, by - off * 0.56 + 7), (-10, by - 60), (-90, by + off - 8)),
            brow,
        )
        stroke(path, brow, 3 if girl else 9)
    oval(512, 686, 7, 3.2, "e99282")
    oval(510, 679, 5, 2, "fff7eb")
    lip = "8f364e" if girl else "663047"
    if shock:
        oval(512, 761, 30, 38, lip)
        oval(512, 776, 22, 16, "ff909d")
    elif happy or wink or (s["haircut"] == "crop" and emotion == "neutral"):
        polygon(
            _arc((446, 730), (512, 758), (578, 730)) + _arc((578, 730), (512, 887), (446, 730)),
            lip,
        )
        polygon(
            _arc((473, 777), (512, 750), (551, 777)) + _arc((551, 777), (512, 829), (473, 777)),
            "ff8597",
        )
        stroke(_arc((460, 739), (512, 757), (564, 739)), "fffdf9", 9)
    elif shy:
        stroke(
            _arc((468, 748), (490, 773), (512, 752)) + _arc((512, 752), (534, 773), (556, 748)),
            lip,
            8,
        )
    elif sad or angry or wet:
        stroke(_arc((474, 768), (512, 735), (550, 768)), lip, 9)
    else:
        if girl:
            blush(512, 765, 38, 12, "ff6884", 148)
        stroke(_arc((456, 740), (512, 784 if girl else 772), (568, 740)), lip, 9)
        if girl:
            oval(505, 773, 11, 3, "fff9e4")
    return img.resize((2048, 2048), Image.Resampling.LANCZOS)


def _soft_material(color, shine=0.34, rough=0.37, fill=0.07):
    mat = material(color).copy()
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = shine
    bs.inputs["Emission Color"].default_value = (*linear(color), 1)
    bs.inputs["Emission Strength"].default_value = fill
    return mat


def _sculpt(root, p, s):
    girl = s["haircut"] == "long"
    mat = _soft_material(s["skin"], 0.16, 0.58, 0.28)
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.name = "portrait"
    tex.extension = "EXTEND"
    for key in ("Base Color", "Emission Color"):
        tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs[key])
    rows = []
    for v in np.linspace(-pi / 2 + 0.001, pi / 2 - 0.001, 81):
        z = 0.02 + 0.602 * sin(v)
        k = cos(v) ** (0.89 if girl else 0.78)
        jaw = 1 - (0.18 if girl else 0.085) * max(-z / 0.58, 0) ** 1.7
        row = []
        for t in np.arange(128) * pi / 64:
            x = 0.70 * k * jaw * sin(t)
            y = -0.572 * k * sp(cos(t), 0.66) + 0.18 * min(z, 0)
            if y < 0:
                nose = 0.033 * math.exp(-(((z + 0.226) / 0.047) ** 2) - (x / 0.053) ** 2)
                cheek = 0.018 * math.exp(-(((z + 0.25) / 0.115) ** 2) - ((abs(x) - 0.345) / 0.15) ** 2)
                y -= nose + cheek
            row.append((x, y, z))
        rows.append(row)
    ob = rings(p, "porcelain", mat, (0, 0, 0), rows)
    root["face_mesh"] = ob
    data = ob.data
    uv = data.uv_layers.new(do_init=False)
    for f in data.polygons:
        if f.center.y < -0.10:
            for i in f.loop_indices:
                x, _, z = data.vertices[data.loops[i].vertex_index].co
                uv.data[i].uv = (0.5 + x / 1.4, 0.5 + z / 1.4)
    set_face(root, "neutral")
    for sign in (-1, 1):
        puff(p, "ear", s["skin"], (sign * 0.63, -0.04, -0.21), (0.17, 0.16, 0.235), 1)


def _spline(path, count=6):
    nodes = np.array([path[0], *path, path[-1]])
    for i in range(len(path) - 1):
        a, b, c, d = nodes[i : i + 4]
        for t in np.linspace(0, 1, count, endpoint=i == len(path) - 2):
            yield b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))


def _strand(p, name, mat, path, depth=0.52, axis=(0, -1, 0)):
    """曲線に直交する楕円断面。4列目は半幅。根元を回転中心にする。"""
    curve = np.array(list(_spline(path)))
    base = curve[0, :3]
    coords = curve[:, :3] - base
    tangent = np.gradient(coords, axis=0)
    # 急に横へ流れる前髪は幅方向を固定し、先端の断面の裏返りを防ぐ
    if name in ("fringe", "wisp"):
        tangent[:, 0] = 0
    across = np.cross(tangent, axis)
    across /= np.linalg.norm(across, axis=1)[:, None]
    normal = np.cross(tangent, across)
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    angle = np.arange(16) * pi / 8
    rows = coords[:, None, :] + np.maximum(0.001, curve[:, 3, None, None]) * (
        across[:, None, :] * np.cos(angle)[None, :, None]
        + depth * normal[:, None, :] * np.sin(angle)[None, :, None]
    )
    return rings(p, name, mat, base, rows)


def _silk(p, s, tone):
    """頭を基準にした色帯。束を回転させても同じ高さに光がつながる。"""
    color = s["hair"]
    light = mix(color, "fff9dd", 0.54 if s["haircut"] == "long" else 0.13)
    dark = mix(color, "792745" if s["haircut"] == "long" else "20172b", 0.17)
    mat = _soft_material(color, 0.31, 0.36, 0.085)
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    coord = tree.nodes.new("ShaderNodeTexCoord")
    coord.object = p
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(coord.outputs["Object"], split.inputs[0])
    mapping = tree.nodes.new("ShaderNodeMapRange")
    mapping.inputs[1].default_value = -1.9
    mapping.inputs[2].default_value = 0.9
    tree.links.new(split.outputs["Z"], mapping.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(mapping.outputs[0], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements.remove(cr.elements[1])
    h = 0.386 + 0.021 * sin(tone * 4)
    for i, (z, c) in enumerate(
        [
            (-1.135 if s.get("variant") == "m3" else -1.9, s.get("tip", dark)),
            (-0.43, dark),
            (0.06, color),
            (h - 0.055, color),
            (h, light),
            (h + 0.054, color),
            (0.78, mix(color, dark, 0.44)),
        ]
    ):
        elem = cr.elements.new((z + 1.9) / 2.8) if i else cr.elements[0]
        if not i:
            elem.position = (z + 1.9) / 2.8
        elem.color = (*linear(mix(c, dark, tone * 0.105)), 1)
    for key in ("Base Color", "Emission Color"):
        tree.links.new(ramp.outputs[0], bs.inputs[key])
    return mat


def _locks(root, p, s):
    girl = s["haircut"] == "long"
    variant = s.get("variant", "m1")
    wave = variant == "m2"
    twin = variant == "m3"
    mats = [_silk(p, s, i) for i in range(4)]

    def lock(name, path, i=0, depth=0.52, axis=(0, -1, 0), parent=p):
        return _strand(parent, name, mats[i % 4], path, depth, axis)

    # 頭蓋に沿う内側の面
    rows = []
    for v in np.linspace(0, 1, 32):
        row = []
        for t in np.arange(96) * pi / 48:
            edge = -0.405 + 0.745 * max(cos(t), 0) ** 2.7
            a = math.asin(edge / 0.713)
            a += (pi / 2 - 0.001 - a) * v
            row.append(
                (
                    0.765 * cos(a) ** 0.91 * sin(t),
                    0.042 - 0.665 * cos(a) ** 0.91 * sp(cos(t), 0.85),
                    0.713 * sin(a),
                )
            )
        rows.append(row)
    rings(p, "crown", mats[1], (0, 0, 0), rows)

    # 放射状の毛束を後頭部の丸みに沿わせ、毛先を交互にずらす
    for j in range(-8, 9):
        a = j * 0.211
        sx, sy = sin(a), cos(a)
        f = abs(sx)
        axis = (sx, sy, 0)

        def radial(r, z, w, shift=0, sx=sx, sy=sy):
            return (sx * r + shift * sy, 0.045 + sy * r * 0.9 - shift * sx, z, w)

        path = [
            radial(0.04, 0.68, 0.025),
            radial(0.34, 0.607, 0.105),
            radial(0.625, 0.413, 0.131),
            radial(0.751, 0.102, 0.138),
        ]
        if girl:
            z = -1.80 + 0.33 * f + 0.127 * sin(j * 4)
            k = 0.093 if wave else 0.035
            path.extend(
                [
                    radial(0.74, -0.32, 0.137),
                    radial(0.74 + k, -0.72, 0.135, k),
                    radial(0.80 - k, -1.045, 0.127, -k + 0.042 * sin(j)),
                    radial(0.84 + k, z + 0.22, 0.095, k),
                    radial(0.80 + k, z + 0.081, 0.055, k + 0.052 * sy),
                    radial(0.735, z, 0.001, k + 0.118 * sy),
                ]
            )
        else:
            path.extend(
                [
                    radial(0.718, -0.213, 0.135),
                    radial(0.652, -0.383, 0.09),
                    radial(0.57, -0.48 + 0.047 * sin(j * 3), 0.002, 0.055),
                ]
            )
        strand = lock("cascade", path, j, 0.69, axis)
        if girl:
            index = round(j * 3 / 8)
            if j == round(index * 8 / 3):
                root["flow" + str(index)] = strand
            # 追従する細束。回転中心を主束に合わせる
            path = [
                radial(0.32, 0.62, 0.01),
                radial(0.67, 0.40, 0.058, 0.035),
                radial(0.812, 0.05, 0.072, 0.044),
                radial(0.814, -0.42, 0.063, -0.016),
                radial(0.816 + k, -0.81, 0.048, 0.06),
                radial(0.865, -0.98 + 0.14 * sin(j), 0.031, 0.14),
                radial(0.88, -1.149 + 0.16 * sin(j), 0.001, 0.224),
            ]
            fly = lock("feather", path, j + 2, 0.48, axis)
            fly.parent = strand
            fly.location -= strand.location
            if j != round(index * 8 / 3):
                strand["follow"] = index
    if girl:
        for ob in list(p.children):
            if "follow" in ob:
                ob.parent = root["flow" + str(ob["follow"])]
                ob.location -= ob.parent.location
    for sign in (-1, 1):

        def mirror(path, sign=sign):
            return [(sign * x, y, z, w) for x, y, z, w in path]

        for j in range(3):
            drift = 0.108 * j
            path = mirror(
                [
                    (0.10, -0.064, 0.679, 0.03),
                    (0.416, -0.18 + drift * 0.5, 0.552, 0.124),
                    (0.665, -0.26 + drift, 0.334, 0.143),
                    (0.753, -0.29 + drift, 0.012, 0.132),
                    (0.718, -0.255 + drift, -0.254, 0.087),
                    (0.659, -0.29 + drift, -0.421 + 0.055 * j, 0.002),
                ]
            )
            lock("temple", path, j, 0.76, (sign * 0.8, -0.6, 0))
        if girl:
            path = mirror(
                [
                    (0.165, -0.114, 0.666, 0.013),
                    (0.415, -0.34, 0.52, 0.10),
                    (0.598, -0.45, 0.26, 0.116),
                    (0.635, -0.401, -0.12, 0.098),
                    (0.624, -0.384, -0.46, 0.083),
                    (0.69 if wave else 0.614, -0.46, -0.754, 0.066),
                    (0.55, -0.49, -0.978, 0.036),
                    (0.45, -0.461, -1.03, 0.001),
                ]
            )
            side = lock("silhouette", path, 0, 0.79)
            root["side" + str(sign)] = side
            for j in (0, 1):
                d = 0.139 * j
                strand = lock(
                    "tendril",
                    mirror(
                        [
                            (0.343, -0.281, 0.54, 0.012),
                            (0.513 + d, -0.496, 0.213, 0.044),
                            (0.547 + d, -0.467, -0.05, 0.03),
                            (0.54 + d, -0.423, -0.314, 0.021),
                            (0.556 + d, -0.452, -0.54 - 0.21 * j, 0.014),
                            (0.49 + 0.25 * j, -0.454, -0.665 - 0.16 * j, 0.001),
                        ]
                    ),
                    j + 1,
                    0.79,
                )
                strand.parent = side
                strand.location -= side.location
    if girl:
        ends = [
            -0.566,
            -0.456,
            -0.34,
            -0.209,
            -0.093,
            0.052,
            0.193,
            0.321,
            0.449,
            0.552,
        ]
        bangs = [
            (
                x * 0.22,
                x,
                0.143 + 0.018 * cos(5 * i) - 0.057 * (abs(x) > 0.49),
                0.116 if i % 3 else 0.092,
            )
            for i, x in enumerate(ends)
        ]
        if wave:
            bangs = [(-0.23, x, 0.075 + 0.13 * math.exp(-(((x + 0.21) / 0.15) ** 2)), 0.127) for x in ends]
        if twin:
            bangs = [(0.08, x, z - 0.063 * (i == 5), w) for i, (_, x, z, w) in enumerate(bangs)]
    else:
        bangs = {
            "messy": [
                (-0.19, -0.57, -0.09, 0.163),
                (-0.22, -0.406, 0.073, 0.17),
                (-0.11, -0.26, 0.106, 0.139),
                (0.05, -0.113, 0.023, 0.13),
                (0.20, 0.034, -0.041, 0.166),
                (0.244, 0.252, 0.105, 0.158),
                (0.15, 0.411, 0.053, 0.159),
                (0.2, 0.58, -0.064, 0.137),
            ],
            "crop": [
                (-0.21, -0.56, 0.016, 0.172),
                (-0.12, -0.43, 0.117, 0.151),
                (-0.19, -0.24, 0.234, 0.15),
                (-0.1, -0.046, 0.142, 0.162),
                (0.02, 0.14, 0.178, 0.137),
                (0.025, 0.32, 0.136, 0.151),
                (0.13, 0.535, 0.06, 0.176),
            ],
            "part": [
                (-0.15, -0.59, -0.089, 0.165),
                (-0.18, -0.45, 0.054, 0.17),
                (-0.22, -0.34, 0.155, 0.132),
                (-0.24, 0.134, 0.194, 0.156),
                (-0.20, 0.32, 0.121, 0.18),
                (-0.16, 0.464, 0.074, 0.166),
                (-0.061, 0.581, -0.066, 0.166),
            ],
        }[s["haircut"]]
    for i, (a, x, z, w) in enumerate(bangs):
        q = (x / 0.6) ** 2
        y = -0.647 + 0.197 * q
        lean = (0.033 if i % 2 else -0.027) if girl else 0.077
        path = [
            (a, -0.08, 0.685, 0.028),
            (0.63 * a + 0.37 * x, -0.349 + 0.04 * q, 0.593, w * 0.81),
            (x * 0.77 + a * 0.23, -0.566 + 0.12 * q, 0.409, w * 1.08),
            (x - lean, y, (0.355 + z) * 0.5, w * 0.96),
        ]
        if girl:
            path.extend(
                [
                    (x - lean * 0.56, y - 0.009, z + 0.049, w * 0.74),
                    (x, y + 0.001, z, w * 0.43),
                    (x + lean * 0.66, y + 0.015, z - 0.027 - 0.017 * (i % 3), 0.002),
                ]
            )
        else:
            path.extend([(x - 0.032, y - 0.012, z + 0.064, w * 0.51), (x, y + 0.024, z, 0.002)])
        if s["haircut"] in ("crop", "part"):
            # 短い前髪も断面が逆転しないよう、毛先までの残りの長さで補間する。
            path[3:] = [
                (x - lean * .8, y + .025, z + .57 * (.409 - z), w * .87),
                (x - lean * .3, y + .01, z + .24 * (.409 - z), w * .44),
                (x, y + .019, z, .002),
            ]
        lock("fringe", path, i, 0.68)
        if girl and i in (1, 3, 5, 8):
            lock(
                "wisp",
                [
                    (a, -0.21, 0.62, 0.01),
                    (x * 0.7, -0.578 + 0.118 * q, 0.409, 0.036),
                    (x - 0.064, y - 0.073, 0.286, 0.028),
                    (x - 0.042, y - 0.066, z + 0.027, 0.016),
                    (x + 0.002, y - 0.046, z - 0.058, 0.001),
                ],
                i + 1,
                0.63,
            )
    if girl or s["haircut"] != "part":
        sign = -1 if s["haircut"] == "crop" else 1
        lock(
            "sprout",
            [
                (0, -0.021, 0.68, 0.044),
                (0.079 * sign, -0.02, 0.779, 0.029),
                (0.204 * sign, -0.013, 0.814, 0.021),
                (0.27 * sign, -0.025, 0.78, 0.012),
                (0.29 * sign, -0.047, 0.732, 0.001),
            ],
            1,
            0.69,
        )
    if wave:
        # 左側の編み込み
        for j in range(3):
            path = []
            for t in np.linspace(0, 1, 22):
                a = t * 4.2 * pi + j * 2 * pi / 3
                path.append(
                    (
                        -0.238 - 0.523 * sin(t * 1.65) + 0.053 * cos(a) * t,
                        -0.462 - 0.047 * sin(a) - 0.168 * sin(t * pi) + 0.031 * t * t,
                        0.49 - 0.714 * t + 0.049 * cos(a) * (1 - t),
                        0.048,
                    )
                )
            lock("plait", path, j, 0.95)
        _bow(link("braid tie", p, (-0.735, -0.536, -0.193)), s["accent"], 0.57)
    if twin:
        for sign in (-1, 1):
            for j in range(5):
                d = (j - 2) * 0.048
                lock(
                    "ponytail",
                    [
                        (sign * 0.684, 0.057, 0.283, 0.061),
                        (sign * (0.833 + d), 0.102 + d, 0.303, 0.083),
                        (sign * (0.95 + d), 0.159 + d * 1.7, 0.027, 0.096),
                        (sign * (0.956 + d), 0.147 + d * 2, -0.38, 0.082),
                        (sign * (0.89 + d), 0.202 + d, -0.782, 0.067),
                        (sign * (0.96 + d), 0.232 + d, -1.008 + d, 0.04),
                        (sign * (1.067 + d), 0.22, -1.056 + d, 0.001),
                    ],
                    j,
                    0.81,
                )
            bow = link("bow", p, (sign * 0.825, -0.295, 0.335))
            bow.rotation_euler.y = radians(sign * 33)
            _bow(bow, s["accent"], 0.91)
    if s.get("pin"):
        pin = link("pin", p, (0.499, -0.601, 0.187))
        pin.rotation_euler = (radians(-12), radians(13), radians(32))
        for r, c, y in [
            (0.151, "a85b2b", 0),
            (0.14, "ffb92c", -0.024),
            (0.109, "fff279", -0.042),
        ]:
            xy = [(sin(i * pi / 5) * r * k, cos(i * pi / 5) * r * k) for i, k in enumerate([1, 0.54] * 5)]
            plate(pin, "star", _soft_material(c, 0.5, 0.23, 0.21), xy, y, 0.031, 0.009)
        puff(
            pin,
            "pearl",
            _soft_material("fff7d5", 0.6, 0.20),
            (-0.012, -0.065, 0.009),
            (0.076, 0.041, 0.076),
            1,
        )


def _bow(parent, accent, scale):
    parent.scale = (scale,) * 3
    silk = _soft_material(accent)
    for sg in (-1, 1):
        plate(
            parent,
            "tail",
            accent,
            [
                (sg * x, z)
                for x, z in [
                    (0.025, 0.02),
                    (0.117, 0.004),
                    (0.192, -0.221),
                    (0.116, -0.186),
                    (0.072, -0.23),
                ]
            ],
            0.026,
            0.041,
            0.013,
        )
        puff(
            parent,
            "loop",
            silk,
            (sg * 0.119, 0, 0.01),
            (0.223, 0.106, 0.18),
            0.56,
            -sg * 16,
        )
        puff(
            parent,
            "crease",
            mix(accent, "79133a", 0.5),
            (sg * 0.118, -0.052, 0.008),
            (0.119, 0.021, 0.032),
            0.94,
            -sg * 13,
        )
    puff(parent, "knot", silk, (0, -0.054, 0), (0.128, 0.099, 0.14), 0.58)
    puff(
        parent,
        "brooch",
        _soft_material("ffcf69"),
        (0, -0.109, 0),
        (0.071, 0.027, 0.084),
        0.81,
    )


def _doll(root, s):
    joint = link("neck pivot", root, (0, 0, 2.252))
    root["head"] = joint
    p = link("head", joint, (0, 0, 0.597))
    _sculpt(root, p, s)
    _locks(root, p, s)
    _body(root, s)


def add_beauty_lights(target=(0, 0, 2.5)):
    """キー、フィル、金色のリム、青い輪郭光。ワールドとカメラは変えない。"""
    from mathutils import Vector

    result = []
    for name, offset, power, size, color in [
        ("key", (-3, -4, 3.4), 350, 4, "fff1e4"),
        ("fill", (3, -4, 0.2), 164, 4, "ffe7f4"),
        ("rim", (2.6, 2, 1.9), 805, 2.3, "ffdda5"),
        ("edge", (-3, 1, 0.6), 419, 2.5, "c2eaff"),
    ]:
        light = bpy.data.lights.new(name, "AREA")
        light.energy = power
        light.shape = "DISK"
        light.size = size
        light.color = linear(color)
        obj = link(name, None, Vector(target) + Vector(offset), light)
        obj.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
        result.append(obj)
    return result


def _tailor(p, name, c, profile, power=0.76):
    rows = []
    for z, w, d in _spline(profile, 4):
        rows.append([(w * sp(cos(t), power), d * sp(sin(t), power), z) for t in np.arange(32) * pi / 16])
    return rings(p, name, c, (0, 0, 0), rows)


def _body(root, s):
    coat = s["coat"]
    accent = s["accent"]
    kind = s["outfit"]
    girl = kind == "cardigan"
    council = kind == "council"
    white = "fff9f4"
    trim = "f0b558" if council else mix(coat, "ac6149" if girl else "ffffff", 0.24 if girl else 0.13)
    skin = _soft_material(s["skin"], 0.18, 0.59, 0.14)
    puff(root, "neck", skin, (0, 0, 2.292), (0.224, 0.231, 0.354), 0.42)
    _tailor(
        root,
        "cardigan" if girl else "jacket",
        coat,
        [
            (1.385 if girl else 1.201, 0.339, 0.212),
            (1.48 if girl else 1.285, 0.356, 0.225),
            (1.65, 0.305 if girl else 0.34, 0.191),
            (1.93, 0.341 if girl else 0.386, 0.223),
            (2.077, 0.323 if girl else 0.374, 0.179),
            (2.164, 0.209, 0.149),
            (2.184, 0.104, 0.101),
        ],
    )
    if kind == "open":
        box(root, "shirt", white, (0, -0.208, 1.67), (0.31, 0.049, 0.937), 0.022)
    else:
        plate(
            root,
            "shirt",
            white,
            [(-0.174, 2.13), (0.174, 2.13), (0, 1.717)],
            -0.217,
            0.028,
        )
    if girl:
        box(root, "rib knit", trim, (0, 0, 1.407), (0.697, 0.441, 0.097), 0.042)
        box(root, "placket", trim, (0, -0.212, 1.608), (0.071, 0.038, 0.33), 0.011)
        _bow(link("satin", root, (0, -0.312, 1.994)), accent, 1.04)
        # プリーツの稜線を縁取りまで連続させる
        rows = []
        for z, k in [
            (1.025, 1),
            (1.04, 1.004),
            (1.061, 0.991),
            (1.077, 0.984),
            (1.26, 0.855),
            (1.405, 0.524),
        ]:
            row = []
            for j in range(16):
                for a, r in [(0, 0.89), (0.16, 1), (0.8, 1), (0.91, 0.929)]:
                    t = (j + a) * pi / 8
                    row.append(
                        (
                            0.526 * k * r * sp(cos(t), 0.87),
                            0.369 * k * r * sp(sin(t), 0.87),
                            z,
                        )
                    )
            rows.append(row)
        skirt = rings(root, "pleats", s["bottom"], (0, 0, 0), rows)
        skirt.data.materials.append(material("a490a6"))
        for f in skirt.data.polygons:
            f.use_smooth = False
            if 130 <= f.index < 194:
                f.material_index = 1
    else:
        box(root, "waist", s["bottom"], (0, 0, 1.19), (0.591, 0.346, 0.182), 0.069)
        plate(
            root,
            "tie",
            accent,
            [
                (-0.046, 2.01),
                (0.046, 2.01),
                (0.078, 1.553),
                (0, 1.469),
                (-0.078, 1.553),
            ],
            -0.266,
        )
        box(root, "knot", accent, (0, -0.29, 2.047), (0.127, 0.058, 0.117), 0.024)
    if kind != "open":
        for z in [1.671, 1.508] if girl else [1.422, 1.285]:
            puff(
                root,
                "brass",
                _soft_material("ffc568"),
                (0, -0.244, z),
                (0.054, 0.032, 0.054),
            )
    for sg, suffix in [(-1, "R"), (1, "L")]:

        def detail(name, c, points, y, sg=sg):
            return plate(root, name, c, [(sg * x, z) for x, z in points], y, 0.035, 0.009)

        if girl:
            detail(
                "edging",
                trim,
                [(0.229, 2.112), (0.194, 2.167), (0, 1.775), (0, 1.662)],
                -0.232,
            )
        else:
            end = 0.149 if kind == "open" else 0.046
            detail(
                "lapel",
                trim,
                [
                    (0.172, 2.131),
                    (0.315, 2.035),
                    (0.246, 1.991),
                    (0.295, 1.937),
                    (end, 1.621),
                    (end, 1.764),
                ],
                -0.235,
            )
            detail(
                "pocket",
                trim,
                [(0.179, 1.416), (0.312, 1.437), (0.312, 1.397), (0.179, 1.372)],
                -0.21,
            )
        detail(
            "collar",
            white,
            [(0, 2.098), (0.117, 2.204), (0.224, 2.111), (0.12, 1.972)],
            -0.254,
        )
        arm = link("arm." + suffix, root, (sg * (0.361 if girl else 0.397), 0, 2.019))
        root["arm." + suffix] = arm
        _tailor(
            arm,
            "sleeve",
            coat,
            [
                (-0.719, 0.114, 0.128),
                (-0.649, 0.154, 0.169),
                (-0.475, 0.139, 0.16),
                (-0.113, 0.126, 0.145),
                (0.039, 0.105, 0.117),
                (0.084, 0.044, 0.058),
            ],
        )
        cuff = mix(coat, "a7594e" if girl else "ffffff", 0.21)
        puff(arm, "cuff", cuff, (0, 0, -0.723), (0.258, 0.304, 0.139), 0.42)
        if girl:
            puff(arm, "wool", coat, (0, 0, -0.744), (0.263, 0.31, 0.022), 0.48)
        if council and sg == 1:
            for z, h, c in [
                (-0.19, 0.192, "ad2848"),
                (-0.12, 0.016, "ffcf72"),
                (-0.26, 0.016, "ffcf72"),
            ]:
                puff(arm, "band", c, (0, 0, z), (0.29, 0.34, h), 0.52)
        hand = -0.817 if girl else -0.867
        puff(arm, "mitten", skin, (0, 0, hand), (0.207, 0.23, 0.249))
        puff(
            arm,
            "thumb",
            skin,
            (-sg * 0.053, -0.101, hand + 0.013),
            (0.113, 0.096, 0.138),
        )
        leg = link("leg." + suffix, root, (sg * 0.161, 0, 1.245))
        root["leg." + suffix] = leg
        if girl:
            puff(leg, "leg", skin, (0, 0, -0.228), (0.225, 0.245, 0.403), 0.53)
            _tailor(
                leg,
                "knee sock",
                "fff6ed",
                [
                    (-1.117, 0.093, 0.101),
                    (-0.901, 0.094, 0.11),
                    (-0.617, 0.113, 0.122),
                    (-0.421, 0.109, 0.115),
                ],
            )
            puff(leg, "rib", white, (0, 0, -0.422), (0.24, 0.254, 0.089), 0.51)
            puff(leg, "stripe", "e2b3ae", (0, 0, -0.44), (0.242, 0.257, 0.016), 0.55)
        else:
            _tailor(
                leg,
                "trousers",
                s["bottom"],
                [
                    (-1.086, 0.145, 0.165),
                    (-0.996, 0.149, 0.168),
                    (-0.585, 0.136, 0.152),
                    (0, 0.16, 0.184),
                ],
                0.52,
            )
        shoe = "7b4048" if girl else "392b41"
        w = 0.303 if girl else 0.328
        puff(
            leg,
            "loafer",
            _soft_material(shoe, 0.41, 0.30),
            (0, -0.069, -1.116),
            (w, 0.493, 0.214),
            0.66,
        )
        puff(leg, "sole", "372231", (0, -0.066, -1.21), (w, 0.488, 0.07), 0.49)
        box(
            leg,
            "strap",
            mix(shoe, "ffdad5", 0.15),
            (0, -0.17, -1.028),
            (w * 0.9, 0.098, 0.067),
            0.028,
        )
        if girl:
            box(
                leg,
                "buckle",
                "f1b459",
                (0, -0.204, -0.998),
                (0.103, 0.042, 0.031),
                0.01,
            )
