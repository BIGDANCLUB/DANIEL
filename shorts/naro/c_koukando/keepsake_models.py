"""第6章の人形と小道具。関節ごとに Blender のオブジェクトを動かす。"""

from math import cos, pi, radians, sin, tau

import bpy
import numpy as np
from chars import SPECS, _tailor, box, build_character, link, plate, puff, rings
from mathutils import Matrix, Vector

from madoka import M
from parts import BOY, GIRL
from parts.p06 import LAD, LASS
from school import Y


def pos(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def rot(angle, axis="Z"):
    return Matrix.Rotation(radians(angle), 4, axis)


def scale(x, y=None, z=None):
    return Matrix.Diagonal((x, y if y is not None else x, z if z is not None else x, 1))


def clothes(root, girl):
    cloth = "ffd2d9" if girl else "273665"
    puff(root, "首", "ffe1ce", (0, 0, 1.39), (0.21, 0.22, 0.26))
    _tailor(
        root,
        "浴衣" if girl else "甚平",
        cloth,
        [
            (0.24 if girl else 0.64, 0.335, 0.23),
            (0.69, 0.32, 0.21),
            (1, 0.27, 0.17),
            (1.26, 0.317, 0.19),
            (1.38, 0.18, 0.13),
        ],
    )
    for k in (-1, 1):
        plate(
            root,
            "衿",
            "fff4eb" if girl else "61769a",
            [
                (k * x, z)
                for x, z in (
                    (0.114, 1.42),
                    (0.194, 1.37),
                    (-0.026, 1.01),
                    (-0.078, 1.06),
                )
            ],
            -0.19 - 0.015 * k,
        )
        leg = link("脚", root, (k * 0.153, 0, 0.68))
        root["leg." + ("R" if k < 0 else "L")] = leg
        puff(leg, "すね", "ffdbc1", (0, 0, -0.32), (0.166, 0.18, 0.55))
        if not girl:
            puff(leg, "裾", cloth, (0, 0, -0.12), (0.31, 0.34, 0.4), 0.36)
        puff(leg, "足", "ffdbc1", (0, -0.04, -0.576), (0.2, 0.346, 0.13))
        puff(leg, "下駄", "975544", (0, -0.044, -0.653), (0.236, 0.38, 0.062), 0.36)
        box(
            leg,
            "鼻緒",
            "c54263" if girl else "4860af",
            (0, -0.114, -0.531),
            (0.196, 0.056, 0.043),
        )
    if girl:
        puff(root, "帯", "da4868", (0, 0, 0.938), (0.66, 0.464, 0.249), 0.32)
        puff(root, "帯締め", "ffc556", (0, 0, 0.94), (0.68, 0.48, 0.046), 0.3)
        for sign in (-1, 1):
            puff(
                root,
                "結び",
                "f06074",
                (0.15 * sign, 0.252, 0.97),
                (0.386, 0.23, 0.29),
                0.61,
                -18 * sign,
            )
        for x, z in (
            (-0.18, 0.43),
            (0.14, 0.68),
            (0.216, 1.21),
            (-0.12, 0.767),
            (0.216, 0.37),
        ):
            for j in range(5):
                puff(
                    root,
                    "花",
                    "ef889b",
                    (
                        x + 0.044 * sin(j * tau / 5),
                        -0.222 if z < 1 else -0.174,
                        z + 0.044 * cos(j * tau / 5),
                    ),
                    (0.05, 0.02, 0.058),
                )
            puff(
                root,
                "花芯",
                "fffadc",
                (x, -0.234 if z < 1 else -0.181, z),
                (0.041, 0.019, 0.041),
            )
    else:
        box(
            root,
            "ポケット",
            "354779",
            (0.167, -0.208, 0.804),
            (0.233, 0.031, 0.216),
            0.023,
        )
        for k in (-1, 1):
            box(
                root,
                "紐",
                "b0c1dd",
                (0.186 + k * 0.03, -0.215, 1.13),
                (0.11, 0.034, 0.022),
                0.008,
                45 * k,
            )


def child_head(head, face, girl):
    """UVと材質を維持し、頭の座標系で頬を丸くし、毛先を短くする。"""
    bpy.context.view_layer.update()
    inv = head.matrix_world.inverted()
    for ob in head.children_recursive:
        if ob.type != "MESH":
            continue
        # 短い髪は肩にかからない。制服の胴体を参照する長髪用の拘束を外す。
        hook = ob.modifiers.get("shoulders")
        if hook:
            ob.modifiers.remove(hook)
        local = inv @ ob.matrix_world
        mesh = ob.data
        mesh.transform(local)
        xyz = np.empty((len(mesh.vertices), 3), np.float32)
        mesh.vertices.foreach_get("co", xyz.ravel())
        z = xyz[:, 2]
        if ob == face:
            xyz[:, 0] *= 1 + 0.082 * np.clip(-z / 0.53, 0, 1) ** 2
        else:
            limit, ratio = (-0.39, 0.31) if girl else (0.04, 0.73)
            z[:] = np.maximum(z, limit) + np.minimum(0, z - limit) * ratio
        mesh.vertices.foreach_set("co", xyz.ravel())
        mesh.transform(local.inverted())
        mesh.update()


def doll(who, night):
    kid = who in (LAD, LASS)
    girl = who in (GIRL, LASS)
    spec = SPECS[M if girl else Y].copy()
    if kid:
        spec["pin"] = False
    root = build_character(spec, style="C")
    face = root["face_mesh"]
    head = face.parent
    head.parent = None
    # 腕は手の到達点から作る。子供の胴体と脚は浴衣・甚平に差し替える。
    for part in [root] if kid or night else [root["arm.L"], root["arm.R"]]:
        for ob in part.children_recursive:
            ob.hide_render = True
    if kid:
        child_head(head, face, girl)
        root = link("七歳", None, (0, 0, 0))
        clothes(root, girl)
    return head, face, root


class Props:
    """同じカットの中では各小道具、左右の手や袖を再利用する。"""

    def __init__(self):
        self.objects = {}
        self.counts = {}

    def place(self, name, transform):
        i = self.counts.get(name, 0)
        self.counts[name] = i + 1
        if (name, i) not in self.objects:
            self.objects[name, i] = prop(name)
        self.objects[name, i].matrix_world = transform


def ring(p, x, z, r, c):
    rows = []
    for i in range(41):
        a = i * tau / 40
        rows.append(
            [
                (
                    x + (r + 0.008 * cos(b)) * sin(a),
                    0.008 * sin(b),
                    z + (r + 0.008 * cos(b)) * cos(a),
                )
                for b in [j * tau / 10 for j in range(10)]
            ]
        )
    rings(p, "輪", c, (0, 0, 0), rows)


def pendant(root, old):
    metal = "bc8858" if old else "ec9621"
    ring(root, 0, 0.223, 0.065, metal)
    ring(root, 0, 0.144, 0.026, metal)
    for radius, y, c in (
        (0.145, 0, metal),
        (0.124, -0.022, "efc982" if old else "ffdd49"),
        (0.103, -0.03, "e4b062" if old else "ffbf28"),
    ):
        points = [
            Vector((radius * r * sin(i * pi / 5), radius * r * cos(i * pi / 5)))
            for i, r in enumerate([1, 0.53] * 5)
        ]
        pts = []
        for i, b in enumerate(points):
            k = 0.205 if old else 0.076
            a = b.lerp(points[i - 1], k)
            end = b.lerp(points[(i + 1) % 10], k)
            pts.extend(
                [
                    tuple(a.lerp(b, t).lerp(b.lerp(end, t), t))
                    for t in (0, 0.33, 0.67, 1)
                ]
            )
        plate(root, "星", c, pts, y, 0.014 if y else 0.036, 0.004)
    puff(root, "ガラス", "fff8d7", (0, -0.043, 0), (0.048, 0.022, 0.048), 1)
    if old:
        for x, z, w in (
            (-0.085, 0.027, 0.034),
            (-0.067, 0.018, 0.012),
            (0.042, -0.059, 0.027),
            (0.027, -0.046, 0.009),
            (0.006, 0.078, 0.018),
        ):
            puff(
                root, "剥げ", "b57e54", (x, -0.039, z), (w, 0.006, w * 0.53), 0.68, -32
            )
    ring(root, 0.071, 0.178, 0.019, metal)
    puff(root, "鈴", "ffcf65", (0.092, 0, 0.124), (0.084, 0.081, 0.087), 1)
    puff(root, "溝", "93512d", (0.092, 0, 0.118), (0.085, 0.083, 0.007))
    puff(root, "口", "5e3229", (0.092, -0.041, 0.11), (0.017, 0.008, 0.018))
    puff(root, "反射", "fffbe9", (0.08, -0.036, 0.14), (0.019, 0.012, 0.014))


def prop(name):
    root = link(name, None, (0, 0, 0))
    if name in ("worn", "shiny"):
        pendant(root, name == "worn")
    elif name == "bag":
        box(root, "鞄", "553444", (0, 0, 0), (1.16, 0.52, 0.81), 0.1)
        box(
            root,
            "ポケット",
            "855567",
            (0, -0.256, -0.074),
            (0.962, 0.095, 0.473),
            0.047,
        )
        box(root, "口", "321e32", (0, 0, 0.401), (0.987, 0.306, 0.028))
        for k in [-1, 1]:
            for j in [-1, 1]:
                box(
                    root,
                    "持ち手",
                    "9e6c56",
                    (0.26 * j, k * 0.164, 0.537),
                    (0.057, 0.069, 0.421),
                    0.022,
                )
            box(
                root,
                "持ち手",
                "9e6c56",
                (0, k * 0.164, 0.729),
                (0.562, 0.067, 0.067),
                0.026,
            )
    elif name == "brush":
        puff(root, "軸", "aa5239", (0, 0, 0), (0.051, 0.051, 0.71))
        puff(root, "金具", "b4c9d7", (0, 0, 0.281), (0.085, 0.085, 0.18), 0.35)
        puff(root, "筆", "3262b4", (0, 0, 0.428), (0.086, 0.084, 0.16))
    elif name == "table":
        from committee import table

        table(root, 0, 0)
    elif name == "hand":
        puff(root, "手", "ffdbc1", (0, 0, 0), (0.233, 0.217, 0.245), 0.65)
        puff(root, "親指", "ffe2c4", (-0.082, -0.05, 0.036), (0.116, 0.122, 0.148))
    elif name in (BOY, GIRL, LAD, LASS):
        c = {
            BOY: SPECS[Y]["coat"],
            GIRL: SPECS[M]["coat"],
            LAD: "273665",
            LASS: "ffd2d9",
        }[name]
        puff(root, "袖", c, (0, 0, 0), (0.315, 0.326, 1), 0.61)
    elif name == "book":
        box(root, "ページ", "ffecc5", (0, 0, 0), (0.81, 0.54, 0.09))
        for j in (-1, 1):
            box(root, "表紙", "387877", (0, 0, j * 0.053), (0.85, 0.564, 0.022))
        box(root, "背", "265d60", (-0.412, 0, 0), (0.048, 0.557, 0.119))
    elif name == "desk":
        box(root, "天板", "ca875e", (0, 0, 0), (3.4, 1.19, 0.119), 0.044)
        for j in range(3):
            box(
                root,
                "参考書",
                ["a7495d", "449c97", "ffd671"][j],
                (0.99, -0.05, 0.14 + 0.13 * j),
                (0.65, 0.6, 0.127),
            )
        box(root, "ノート", "fff6e3", (0, -0.25, 0.095), (1.22, 0.58, 0.05))
        box(root, "鉛筆", "ef9b30", (-0.29, -0.527, 0.144), (0.61, 0.052, 0.052))
        box(root, "消しゴム", "e8edfb", (0.45, -0.453, 0.153), (0.22, 0.119, 0.065))
    elif name == "sleeper":
        puff(root, "首", "ffdbc1", (-0.315, 0, 1.81), (0.44, 0.46, 0.39))
        puff(root, "パジャマ", "87a8dc", (0.33, 0.03, 1.76), (1.51, 1, 1.04))
        puff(root, "肩", "a2bde8", (0.044, -0.32, 1.854), (0.74, 0.59, 0.746))
        puff(root, "袖", "87a8dc", (0.015, -0.49, 1.605), (0.88, 0.57, 0.54))
        puff(root, "掛け布団", "8699cf", (1.96, -0.07, 1.61), (3.27, 1.71, 1.54), 0.56)
        puff(
            root, "襟元", "c3d5ff", (0.55, -0.127, 1.67), (0.46, 1.68, 1.49), 0.63
        ).rotation_euler.y = 0.19
    elif name in ("bed", "sleeping"):
        puff(root, "布団", "8292c3", (0, -0.91, -0.58), (5, 1.19, 1.37), 0.42)
        puff(root, "毛布", "becbf9", (0, -0.98, -0.013), (5, 1.23, 0.296), 0.6)
        if name == "sleeping":
            puff(root, "枕", "d8dcff", (-1.139, 0.358, 0.424), (2.34, 0.72, 1.4), 0.57)
        else:
            puff(root, "枕", "cfd5ff", (0, 0.44, 0.33), (3.8, 0.767, 1.5), 0.51)
        box(
            root, "端末", "343559", (0.627, -1.136, 0.245), (0.413, 0.767, 0.074), 0.031
        ).rotation_euler.x = 0.188
        box(
            root, "液晶", "505778", (0.627, -1.148, 0.284), (0.358, 0.674, 0.012)
        ).rotation_euler.x = 0.188
    else:
        raise KeyError(name)
    return root
