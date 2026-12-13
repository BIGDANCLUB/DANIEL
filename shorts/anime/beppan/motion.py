"""人物。MakeHuman の CC0 の頭部を基に、顔形・表情、髪、服と歩行を組み立てる。"""

import random
from math import pi, sin, cos, tau, radians, sqrt
import numpy as np
import mh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit as K
from stage import box, ball, cyl, loft, line, grid, mesh, rgb, Shader

# 身長比、上着、顔幅、顎、鼻、肌、髪
CAST = dict(
    lead=(1, "navy", 1.02, 1.06, 1.03, "c58a68", "hair"),
    senior=(1.02, "jet", 1.07, 1.13, 1.22, "b97c59", "474142"),
    junior=(1.05, "midnight", 0.96, 0.94, 1.08, "cf926e", "100f12"),
    partner=(0.94, "crimson", 0.96, 0.83, 0.87, "e4ad88", "241916"),
    wife=(0.93, "ab6747", 0.989, 0.77, 0.92, "dda17b", "32201c"),
    child=(0.73, "c79038", 1.01, 0.80, 0.65, "e8af87", "201919"),
    guard=(1, "camo", 1.02, 1.06, 1.03, "c58a68", "hair"),
    soldier=(1.04, "camo", 0.96, 1, 0.92, "bc825d", "hair"),
    masked=(1.03, "coal", 1, 1, 1, "986044", "hair"),
    local=(0.97, "khaki", 0.99, 0.96, 1.29, "9d623d", "hair"),
    trader=(1.01, "353b40", 1.06, 1.08, 1.38, "aa6c48", "352721"),
    plain=(1, "514f47", 1.02, 1.06, 1.03, "c58a68", "hair"),
    home=(1, "c5ccca", 1.02, 1.06, 1.03, "c58a68", "hair"),
)
WOMEN = ("wife", "partner")
SUITS = ("lead", "partner", "junior", "senior", "trader")


def head_source():
    if not hasattr(head_source, "data"):
        old = mh.SHAPE
        try:
            mh.SHAPE = [("asian-male-young.target", 1)]
            mh._BASE.clear()
            b = mh.base().copy()
        finally:
            mh.SHAPE = old
            mh._BASE.clear()
        v = np.asarray(b["vs"]) * [1750, -1750, 1750] + [0, 40, -1600]
        fs = [f for f in b["faces"] if min(v[i, 2] for i in f) > -126]
        ids, ix = np.unique([i for f in fs for i in f], return_inverse=True)
        head_source.data = v[ids], ix.reshape(-1, 4).tolist()
    return head_source.data


def face(p, kind, detail):
    _, _, width, jaw, nose, tone, hair = CAST[kind]
    soft = kind in (*WOMEN, "child")
    v, fs = head_source()
    x, y, z = v.T.copy()

    jaw_w = np.exp(-(((z + 62) / 45) ** 2))
    x *= width * (1 + (jaw - 1) * jaw_w)
    y -= ((nose - 1) * 16 + 4) * np.exp(-((x / 16) ** 2) - ((z + 5) / 25) ** 2)
    y += np.maximum(0, -z - 30) * (0.11 if soft else 0.018)
    if soft:
        z += 7 * jaw_w
    if kind == "child":
        z += 4 * jaw_w
    if kind == "home":
        # 首を傾けたアップでも、首の付け根がシャツの襟を突き抜けないようにする。
        taper = np.clip((-z - 85) / 31, 0, 1)
        x *= 1 - 0.34 * taper
        y += (28 - y) * 0.49 * taper
    coords = np.column_stack((x, y, z))
    import bpy

    name = "face." + kind
    skin = bpy.data.materials.get(name)
    if not skin:
        skin = K.mat(name, rgb(tone), 0.51)
        sh = Shader(skin)
        attr = sh.node("Attribute", attribute_name="tone").outputs["Color"]
        sh.link(attr, sh.bs.inputs[0])
        noise = sh.noise(sh.node("TexCoord").outputs["Object"], 2.8, 2)
        bump = sh.node("Bump")
        bump.inputs["Strength"].default_value = 0.15
        bump.inputs["Distance"].default_value = 0.045
        sh.link(noise, bump.inputs["Height"])
        sh.link(bump.outputs[0], sh.bs.inputs["Normal"])
    o = mesh(p, coords.tolist(), fs, skin, True, int(detail))
    # 唇、髭の陰、目元と頬の血色。頂点色は顔の変形に追従。
    X, Y, Z = v.T

    def spot(u, w, a, b):
        return np.exp(-(((abs(X) - u) / a) ** 2) - ((Z - w) / b) ** 2) * (Y < -56)

    col = np.tile(rgb(tone), (len(v), 1))
    col *= 1 - spot(32, 34, 22, 11)[:, None] * 0.52
    col *= 1 - spot(40, 7, 26, 19)[:, None] * [0, 0.23, 0.17]
    if not soft:
        col *= 1 - spot(7, -60, 45, 33)[:, None] * [0.34, 0.23, 0.14]
    col *= 1 - spot(0, -44, 22, 10)[:, None] * ([0.31, 0.78, 0.67] if soft else [0.19, 0.59, 0.53])
    col *= 1 - spot(10, -19, 6, 3)[:, None] * 0.54
    col *= 1 - spot(0, -44, 23, 3)[:, None] * 0.72
    if not soft:
        col *= 1 - spot(32, 22, 16, 3)[:, None] * (0.32 if kind == "senior" else 0.2)
        col *= (
            1
            - np.exp(-(((abs(X) - 21 + (Z + 29) * 0.46) / 2.5) ** 2) - ((Z + 34) / 13) ** 2)[:, None]
            * (Y < -75)[:, None]
            * 0.19
        )
    col *= 1 - spot(0, -36, 16, 5)[:, None] * [0.08, 0.23, 0.19]
    col *= 1 - spot(31, 37, 18, 2.5)[:, None] * 0.94
    col *= 1 - spot(31, 29, 16, 1.9)[:, None] * 0.42
    if not soft:
        col *= 1 - spot(34, 28, 19, 5)[:, None] * 0.19
        col *= 1 - spot(12, -9, 4, 9)[:, None] * 0.24
        col *= 1 - spot(9, -21, 5, 4)[:, None] * 0.54
        if kind not in ("junior", "soldier"):
            col *= 1 - spot(33, 19, 15, 2.5)[:, None] * 0.19
            col *= 1 - spot(0, -64, 32, 23)[:, None] * [0.21, 0.12, 0.07]
    attr = o.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.column_stack((col, np.ones(len(v)))).astype("f").ravel())
    keys = []
    if detail:
        o.shape_key_add(name="Basis")
        for name in ("smile", "talk", "blink"):
            key = o.shape_key_add(name=name)
            co = coords.copy()
            if name == "smile":
                co[:, 2] += 6 * spot(21, -43, 15, 18) + 3 * spot(36, 14, 18, 19)
                co[:, 0] += np.sign(X) * spot(20, -43, 15, 18) * 4
            elif name == "talk":
                co[:, 2] -= np.clip((-Z - 42) / 4, 0, 1) * spot(0, -61, 35, 33) * 8
            else:
                co[:, 2] += (33 - Z) * spot(31, 34, 21, 8) * 1.25
                co[:, 1] -= spot(31, 34, 20, 8) * 2
            key.data.foreach_set("co", co.astype("f").ravel())
            key.value = 0
            keys.append(key)
    gaze = []
    tree = BVHTree.FromPolygons(coords.tolist(), fs)
    for s in (-1, 1):
        eye = K.empty((s * 31.6 * width, -88.4, 33.5), p)
        ball(eye, (0, 0, 0), (19.3, 17.3, 17.5), "a9988b", n=32)
        ball(eye, (-s * 0.64, -16.92, 0), (6.78, 1.05, 6.71), "271a16", n=32)
        ball(eye, (-s * 0.64, -17.8, 0), (3, 0.55, 3), "090808")
        ball(eye, (-2, -18.12, 2), (0.81, 0.46, 0.81), "ice")
        gaze.append(eye)
        rows = []
        for i in range(25):
            u = i / 24
            Xb = s * (12 + 44 * u) * width
            zb = 49 + 4 * sin(u * 2.9) - u * 2 + (3 if soft else -1)
            if kind in ("senior", "trader"):
                zb += u * 5 - 4
            row = []
            for j in range(5):
                zz = zb + (j - 2) * (0.82 if soft else 1.13) * (1.35 - u**3) * min(1, (1 - u) * 8, 0.32 + u * 4)
                pt = tree.ray_cast((Xb, -200, zz), (0, 1, 0))[0]
                row.append((Xb, pt.y - 0.8 if pt else -100, zz))
            rows.append(row)
        grid(p, rows, hair)
    if detail:
        # 髪のように先を細くした上まぶたの縁
        for side in (-1, 1):
            pts = []
            for i in range(23):
                u = i / 22
                a = side * (18 + 29 * u) * width
                b = 32.1 + 4.9 * sin(u * pi) + 2 * u
                pt = tree.ray_cast((a, -200, b), (0, 1, 0))[0]
                if pt:
                    pts.append((a, min(pt.y, -102) - 0.43, b))
            line(p, pts, 0.56 if not soft else 0.78, hair)
    if kind == "senior":
        for s in (-1, 1):
            line(
                p,
                [(s * (33 + 26 * cos(t)), -119 + 6 * cos(t), 33 + 16 * sin(t)) for t in np.arange(0, tau, 0.14)],
                1.35,
                "steel",
                True,
            )
            line(p, [(s * 59, -113, 37), (s * 79, -62, 39), (s * 79, -3, 37)], 1.6, "steel")
        line(p, [(-8, -124, 36), (0, -126, 40), (8, -124, 36)], 1.4, "steel")
    return keys, gaze


def haircut(p, kind, detail):
    color = CAST[kind][-1]
    if kind in ("guard", "soldier", "masked"):
        m = "camo" if kind != "masked" else "coal"
        loft(
            p,
            [
                (51, 105, 129),
                (59, 111, 139),
                (70, 108, 138),
                (95, 100, 128),
                (145, 77, 95),
                (173, 45, 58),
                (180, 0, 0),
            ],
            m,
            0.008,
        )
        loft(
            p,
            [(53, 106, 131), (54, 114, 140), (61, 113, 141), (64, 109, 137)],
            "olive" if m == "camo" else "black",
        )
        if kind == "masked":
            loft(
                p,
                [(-130, 100, 101), (-90, 110, 124), (-32, 102, 150), (16, 95, 133), (25, 90, 129)],
                "coal",
                0.032,
            )
            for k in range(4):
                ball(p, (0, 0, -55 - k * 18), (106, 148, 24), "18191c", (0.12, k % 2 * 0.23 - 0.11, 0))
        else:
            for s in (-1, 1):
                line(p, [(s * 91, -65, 61), (s * 76, -76, -15), (s * 53, -77, -72), (0, -79, -98)], 6, "olive")
        return
    long = kind in WOMEN
    lift = 2 if kind == "senior" else 18 if kind == "junior" or long else 10

    def point(t, u, offset=0):
        # こめかみから襟足へ下がる生え際。分け目から左右に流す。
        front = cos(t)
        low = -0.48 + 1.04 * K.smooth((front + 0.11) / 0.91) + 0.03 * sin(6 * t)
        low += 0.13 if kind == "senior" else -0.11 if kind == "child" else 0
        if kind == "junior":
            low -= max(front, 0) ** 4 * (0.167 + 0.122 * sin(4 * t) + 0.039 * cos(21 * t))
        if kind == "child":
            low -= max(front, 0) ** 3 * (0.172 + 0.041 * sin(18 * t))
        if kind == "wife":
            low -= max(front, 0) ** 3 * (0.205 - 0.091 * sin(6 * t) + 0.04 * cos(17 * t))
        a = low + (pi / 2 - low) * u
        height = lift * (0.72 + 0.3 * sin(t * 2 + 1)) * sin(pi * u)
        radius = offset + height * 0.56 + 2 * sin(t * 12 + u * 3)
        return (
            (89 + radius) * sin(t) * cos(a) - 11 * u,
            -(124 + radius) * front * cos(a) + u * 8,
            44 + (116 + lift * 0.32 + height * 0.41 + offset) * sin(a),
        )

    rows = []
    for i in range(22):
        row = []
        for j in range(96):
            t = tau * j / 96
            row.append(point(t, max(0, (i - 1) / 20), -21 if i == 0 else 0))
        rows.append(row)
    grid(p, rows, color, True)
    rr = random.Random(11)
    if detail:
        rows = []
        for i in range(510):
            t = rr.uniform(-pi, pi)
            depth = rr.uniform(0, 3)
            rows.append([point(t + (0.83 if t < 0.38 else -0.56) * u, u, depth) for u in np.linspace(0, 0.93, 15)])
        strands(p, rows, 0.64, color)
    if long:
        rows = []
        for i in range(25):
            u = i / 24
            rows.append(
                [
                    (
                        (82 + 17 * sin(u * pi) + 4 * sin(t * 14 + u * 2)) * sin(t) * (1 - 0.065 * u),
                        -118 * cos(t) + u * 33,
                        97 - (226 if kind == "partner" else 278) * u + 7 * sin(t * 7) * u,
                    )
                    for t in np.linspace(1.01, 5.27, 76)
                ]
            )
        grid(p, rows, color)
        if detail:
            strands(p, list(zip(*rows)), 2.1, color)


def strands(p, paths, r, m):
    vs, fs = [], []
    for path in paths:
        for i, pt in enumerate(path):
            direction = Vector(path[min(len(path) - 1, i + 1)]) - Vector(path[max(0, i - 1)])
            a = direction.orthogonal().normalized()
            b = direction.normalized().cross(a)
            k = len(vs)
            for j in range(4):
                vs.append(
                    Vector(pt)
                    + r
                    * (a * cos(j * pi / 2) + b * sin(j * pi / 2))
                    * min(1, (i + 0.2) * 0.4, (len(path) - i) * 0.32)
                )
                if i:
                    fs.append((k + j - 4, k + (j + 1) % 4 - 4, k + (j + 1) % 4, k + j))
    mesh(p, vs, fs, m)


def jacket(p, kind, m):
    suit = kind in SUITS
    w = 0.94 if kind in WOMEN else 1.06 if kind == "senior" else 1
    top = K.empty(parent=p)
    top.scale.x = w
    profile = [
        (0.785, 0.202, 0.142),
        (0.79, 0.207, 0.148),
        (0.853, 0.204, 0.142),
        (0.97, 0.196, 0.137),
        (1.02, 0.165, 0.118),
        (1.09, 0.162, 0.116),
        (1.18, 0.174, 0.128),
        (1.28, 0.193, 0.139),
        (1.37, 0.207, 0.132),
        (1.422, 0.217, 0.109),
        (1.446, 0.21, 0.092),
        (1.475, 0.123, 0.083),
        (1.495, 0.075, 0.07),
        (1.498, 0.05, 0.048),
    ]
    loft(top, profile, m, 0.013 if suit else 0.027, n=56)
    loft(
        p, [(1.428, 0.082, 0.07), (1.51, 0.058, 0.059), (1.569, 0.056, 0.06), (1.64, 0.071, 0.061)], CAST[kind][-2]
    )

    heights, widths, depths = np.asarray(profile).T

    def panel(coords, color, offset=0.006):
        rows = []
        for z, l, r in coords:
            a, b = np.interp(z, heights, widths), np.interp(z, heights, depths)
            rows.append([(x, -b * sqrt(max(0, 1 - (x / a) ** 2)) - offset, z) for x in np.linspace(l, r, 13)])
        grid(top, rows, color)

    if suit or kind == "home":
        collar = "white" if suit else m
        loft(
            top,
            [(1.448, 0.082, 0.092), (1.483, 0.077, 0.077), (1.526, 0.066, 0.067), (1.529, 0.066, 0.066)],
            collar,
        )
        if suit:
            vested = kind == "lead"
            accent = {"lead": "lapel", "junior": "23314a", "trader": "4b4f54"}.get(kind, "24262c")
            if m == "crimson":
                accent = "9e0d1c"
            panel(
                [
                    (1.111, 0, 0),
                    (1.21, -0.034, 0.034),
                    (1.37, -0.071, 0.071),
                    (1.42, -0.079, 0.079),
                    (1.476, -0.068, 0.068),
                    (1.493, -0.057, 0.057),
                ],
                "white",
            )
            if kind != "partner":
                tie = {
                    "lead": "burgundy",
                    "senior": "dotted_wine",
                    "junior": "dotted_blue" if m == "midnight" else "192d51",
                    "trader": "wine",
                }[kind]
                panel(
                    [(1.11, 0, 0), (1.17, -0.019, 0.019), (1.375, -0.016, 0.016), (1.438, -0.012, 0.012)],
                    tie,
                    0.013,
                )
                panel([(1.41, -0.011, 0.011), (1.465, -0.025, 0.025), (1.49, -0.015, 0.015)], tie, 0.019)
            if vested:
                # 上着の前を開き、ネクタイの下端をベストのVゾーンに収める。
                for s in (-1, 1):
                    panel(
                        [
                            (z, s * a, s * b)
                            for z, a, b in [
                                (0.921, 0.04, 0.04),
                                (0.956, 0, 0.062),
                                (0.97, 0, 0.063),
                                (1.02, 0, 0.062),
                                (1.09, 0, 0.06),
                                (1.18, 0, 0.064),
                                (1.215, 0, 0.066),
                                (1.28, 0.024, 0.069),
                                (1.37, 0.052, 0.074),
                                (1.42, 0.073, 0.078),
                            ]
                        ],
                        "vest",
                        0.017,
                    )
                panel([(z, -0.002, 0.001) for z in (0.956, 0.97, 1.02, 1.09, 1.18, 1.215)], "navy", 0.018)
                for z in (1.183, 1.124, 1.065, 1.006):
                    depth = np.interp(z, heights, depths)
                    ball(top, (0, -depth - 0.02, z), (0.008, 0.004, 0.008), "black_leather")
            for s in (-1, 1):
                panel(
                    [
                        (z, s * a, s * b)
                        for z, a, b in [
                            (1.075, 0.055, 0.062) if vested else (1.075, 0.003, 0.01),
                            (1.2, 0.058, 0.082) if vested else (1.2, 0.026, 0.067),
                            (1.3, 0.062, 0.098) if vested else (1.3, 0.05, 0.105),
                            (1.38, 0.067, 0.143),
                            (1.397, 0.07, 0.106),
                            (1.412, 0.073, 0.137),
                            (1.457, 0.069, 0.101),
                            (1.489, 0.062, 0.069),
                        ]
                    ],
                    accent,
                    0.021 if vested else 0.011,
                )
                box(
                    top,
                    (s * 0.119, -0.111, 0.969),
                    (0.102, 0.008, 0.032),
                    accent,
                    0.003,
                    (0, -s * 0.04, -s * 0.57),
                )
            pocket = K.empty((0.128, -0.115, 1.287) if vested else (0.119, -0.12, 1.297), top)
            pocket.rotation_euler = (0, -0.1, 0.56 if vested else 0.5)
            box(pocket, (0, 0, 0), (0.086, 0.006, 0.014), accent, 0.002)
            if vested:
                box(pocket, (0, 0.003, 0.013), (0.074, 0.004, 0.019), "white", 0.001)
                box(pocket, (0.008, 0.006, 0.016), (0.052, 0.003, 0.021), "white", 0.001, (0, -0.12, 0))
            else:
                line(
                    top,
                    [(0, -0.124, 1.083), (0.004, -0.142, 0.95), (0.009, -0.15, 0.835), (0.043, -0.145, 0.79)],
                    0.002,
                    "black",
                )
        for s in (-1, 1):
            panel(
                [
                    (z, s * a, s * b)
                    for z, a, b in [
                        (1.407, 0.05, 0.051),
                        (1.45, 0.018, 0.063),
                        (1.49, 0.006, 0.066),
                        (1.519, 0.01, 0.058),
                    ]
                ],
                collar,
                0.022,
            )
        if kind == "lead":
            return
        for i in range(2 if suit else 7):
            z = 1.079 - i * 0.094 if suit else 1.39 - i * 0.087
            ball(
                top,
                (0, -0.126 if suit else -0.14, z),
                (0.01, 0.005, 0.01) if suit else (0.006, 0.004, 0.006),
                "ox" if suit else "white",
            )
    elif kind in ("guard", "soldier", "masked"):
        loft(top, [(1.435, 0.1, 0.112), (1.53, 0.083, 0.084)], m)
        box(top, (0, 0, 0.997), (0.365, 0.257, 0.067), "olive", 0.03)
        box(top, (0, -0.139, 0.997), (0.085, 0.02, 0.052), "steel", 0.006)
        for s in (-1, 1):
            box(top, (s * 0.101, -0.127, 1.26), (0.127, 0.04, 0.145), m, 0.01, (0, 0, s * 0.4))
            box(top, (s * 0.101, -0.144, 1.31), (0.13, 0.028, 0.044), "olive", 0.005, (0, 0, s * 0.4))
    else:
        loft(top, [(1.44, 0.105, 0.099), (1.49, 0.08, 0.077), (1.516, 0.067, 0.067)], m)
        if kind in ("plain", "local"):
            line(
                top,
                [(0, -0.132, 0.8), (0, -0.131, 1.0), (0, -0.142, 1.29), (0, -0.113, 1.44), (0, -0.079, 1.51)],
                0.004,
                "steel",
            )


def hand(p, s, tone, grip):
    ball(p, (0, 0, -0.039), (0.024, 0.045, 0.061), tone)
    for i in range(4):
        root = K.empty((0, (i - 1.5) * 0.019, -0.074), p)
        curl = (0.04 if i == 0 else 1.93) if grip == "point" else 1.46 if grip else 0.4
        root.rotation_euler.y = s * curl * (0.68 if grip == "point" else 0.45)
        d = (0.047, 0.054, 0.05, 0.041)[i]
        ball(root, (0, 0, -d * 0.41), (0.011, 0.0103, d * 0.63), tone)
        joint = K.empty((0, 0, -d * 0.87), root)
        joint.rotation_euler.y = s * curl
        ball(joint, (0, 0, -0.021), (0.009, 0.009, 0.031), tone)
    ball(p, (-s * 0.018, -0.039, -0.036), (0.016, 0.017, 0.041), tone, (-0.56, s * 0.42, 0))
    ball(p, (-s * 0.034, -0.059, -0.063), (0.012, 0.013, 0.027), tone, (0.24, s * 0.53, 0))


def orient(ob, f, start, end):
    a, b = map(Vector, (start, end))
    delta = b - a
    q = Vector((0, 0, -1)).rotation_difference(delta)
    ob.rotation_mode = "QUATERNION"
    if ob.rotation_quaternion.dot(q) < 0:
        q.negate()
    ob.rotation_quaternion = q
    ob.keyframe_insert("rotation_quaternion", frame=f)
    K.key_loc(ob, f, a)
    K.key_scale(ob, f, (1, 1, delta.length))


class Actor:
    def __init__(self, kind="lead", x=0, y=0, yaw=0, z=0, grips=None, detail=True, coat=None):
        self.kind = kind
        self.scale, m, *_, tone, hair = CAST[kind]
        m = coat or m
        self.root = K.empty((x, y, z), name=kind)
        self.root.rotation_euler.z = radians(yaw)
        self.root.scale = (self.scale,) * 3
        self.body = K.empty((0, 0, 0.94), self.root)
        self.chest = p = K.empty((0, 0, -0.94), self.body)
        self.head = K.empty((0, -0.035, 1.6), p)
        self.head.scale = (0.00119 if kind == "child" else 0.001,) * 3
        self.keys, self.eyes = face(self.head, kind, detail)
        haircut(self.head, kind, detail)
        jacket(p, kind, m)
        self.arms = {}
        self.last_arm = {}
        self.legs = {}
        pants = m if kind in SUITS or m == "camo" else "coal"
        shoes = "black_leather" if kind == "lead" else "ox"
        for s in (-1, 1):
            upper, lower, wrist = [K.empty(parent=p) for _ in range(3)]
            self.arms[s] = upper, lower, wrist
            loft(
                upper,
                [
                    (-1.12, 0.018, 0.017),
                    (-1, 0.059, 0.065),
                    (-0.9, 0.065, 0.064),
                    (-0.71, 0.063, 0.07),
                    (-0.45, 0.076, 0.082),
                    (-0.14, 0.078, 0.092),
                    (0, 0.073, 0.083),
                    (0.16, 0.052, 0.059),
                    (0.23, 0, 0),
                ],
                m,
                0.024,
            )
            loft(
                lower,
                [
                    (-1, 0.032, 0.033),
                    (-0.953, 0.041, 0.044),
                    (-0.944, 0.049, 0.053),
                    (-0.89, 0.048, 0.05),
                    (-0.62, 0.052, 0.054),
                    (-0.35, 0.062, 0.067),
                    (-0.19, 0.067, 0.065),
                    (-0.1, 0.061, 0.067),
                    (0, 0.06, 0.064),
                    (0.12, 0.04, 0.041),
                    (0.15, 0, 0),
                ],
                m,
                0.031,
            )
            if kind in SUITS:
                cyl(lower, (0, 0, -1.017), 0.042, 0.083, "white")
                for k in range(3):
                    ball(lower, (s * 0.048, 0.009, -0.89 + 0.071 * k), (0.004, 0.007, 0.027), "ox", n=10)
            hand(wrist, s, tone, (grips or {}).get(s))
            self.reach(s, 1, (s * 0.249, -0.053, 0.802))
            thigh, shin, foot = [K.empty(parent=self.root) for _ in range(3)]
            self.legs[s] = thigh, shin, foot
            loft(
                thigh,
                [
                    (-1.09, 0, 0),
                    (-1, 0.07, 0.074),
                    (-0.92, 0.075, 0.081),
                    (-0.64, 0.081, 0.091),
                    (-0.35, 0.085, 0.1),
                    (0, 0.081, 0.092),
                    (0.04, 0.084, 0.098),
                    (0.095, 0, 0),
                ],
                pants,
                0.021,
            )
            loft(
                shin,
                [
                    (-1, 0.066, 0.074),
                    (-0.98, 0.074, 0.081),
                    (-0.94, 0.068, 0.075),
                    (-0.88, 0.075, 0.081),
                    (-0.77, 0.062, 0.071),
                    (-0.44, 0.069, 0.081),
                    (-0.21, 0.073, 0.082),
                    (-0.12, 0.068, 0.078),
                    (0, 0.077, 0.076),
                    (0.15, 0.05, 0.052),
                    (0.19, 0, 0),
                ],
                pants,
                0.031,
            )
            ball(foot, (0, -0.06, 0.048), (0.057, 0.144, 0.046), shoes)
            ball(foot, (0, -0.007, 0.079), (0.055, 0.09, 0.065), shoes)
            box(foot, (0, -0.059, 0.017), (0.11, 0.267, 0.028), "black", 0.013)
            self.step(s, 1, 0, 0)
        if self.keys:
            for f, a in [(21, 0), (24, 1), (27, 0), (82, 0), (85, 1), (88, 0)]:
                self.expression(2, f, a)

    def expression(self, i, f, value):
        if self.keys:
            k = self.keys[i]
            k.value = value
            k.keyframe_insert("value", frame=f)

    def look(self, f, yaw=0, nod=0, tilt=0, bend=0, gaze=0):
        K.key_rot(self.head, f, tuple(map(radians, (nod, tilt, yaw))))
        K.key_rot(self.body, f, (radians(bend), 0, 0))
        for e in self.eyes:
            K.key_rot(e, f, (0, 0, gaze * 0.19))

    def reach(self, s, f, target, elbow=None, pose=None):
        upper, lower, wrist = self.arms[s]
        shoulder = (s * (0.181 if self.kind in WOMEN else 0.202), 0, 1.371)
        if elbow is None:
            elbow = (s * 0.251, 0.023, 1.062)
        # 手を大きく振り上げても袖口が離れないよう、位置を補間してから回転を求める。
        last, old_e, old_w = self.last_arm.get(s, (0, elbow, target))
        for i in range(min(f, last + 1), f + 1):
            u = (i - last) / (f - last) if last != f else 1
            mid = K.lerp(old_e, elbow, u)
            orient(upper, i, shoulder, mid)
            end = K.lerp(old_w, target, u)
            orient(lower, i, mid, end)
            K.key_loc(wrist, i, end)
        self.last_arm[s] = (f, elbow, target)
        r = pose or Vector((0, 0, -1)).rotation_difference(Vector(target) - Vector(elbow)).to_euler(
            "XYZ", wrist.rotation_euler
        )
        K.key_rot(wrist, f, r)
        return wrist

    def step(self, s, f, y, lift, bob=0):
        thigh, shin, foot = self.legs[s]
        hip = Vector((s * 0.093, 0, 0.907 - bob))
        ankle = Vector((s * 0.104, y, 0.092 + lift))
        d = ankle - hip
        forward = Vector((0, d.z, -d.y)).normalized()
        knee = (ankle + hip) / 2 + forward * sqrt(max(0.0001, 0.418**2 - d.length_squared * 0.25))
        orient(thigh, f, hip, knee)
        orient(shin, f, knee, ankle)
        K.key_loc(foot, f, (s * 0.104, y, lift))
        K.key_rot(foot, f, (-lift * 2, 0, s * 0.09))

    def walk(self, nf, distance, period=34, phase=0, free=(-1, 1), stop=False, start=1):
        origin = self.root.location.copy()
        speed = distance / (nf - start)
        for f in range(start, nf + 1):
            t = (f - start) / period + phase
            weight = K.smooth((nf - f) / 12) if stop else 1
            loc = origin + self.root.rotation_euler.to_matrix() @ Vector(
                (0.012 * sin(tau * t) * weight, -speed * (f - start), 0)
            )
            K.key_loc(self.root, f, loc)
            bob = 0.027 * cos(t * tau) ** 2 * weight
            K.key_loc(self.body, f, (0, 0, 0.94 - bob))
            K.key_rot(self.body, f, (0.034, 0.014 * sin(t * tau), 0.068 * cos(t * tau) * weight))
            for s in (-1, 1):
                u = (t + (0.5 if s > 0 else 0)) % 1
                y = speed * period / self.scale * (u - 0.25 - K.smooth(2 * u - 1)) * weight
                lift = 0.101 * sin(pi * max(0, 2 * u - 1)) ** 2 * weight
                self.step(s, f, y, lift, bob)
                if s in free:
                    self.reach(
                        s,
                        f,
                        (s * 0.25, -0.075 - y * 0.78, 0.807 + y * y * 0.57),
                        (s * 0.25, 0.016 - y * 0.37, 1.061 + y * y * 0.11),
                    )

    def sit(self):
        self.root.location.z -= 0.35
        for s, (thigh, shin, foot) in self.legs.items():
            knee = (s * 0.144, -0.406, 0.877)
            orient(thigh, 1, (s * 0.09, 0, 0.915), knee)
            orient(shin, 1, knee, (s * 0.137, -0.43, 0.445))
            K.key_loc(foot, 1, (s * 0.137, -0.43, 0.35))
            self.reach(s, 1, (s * 0.159, -0.4, 1.127), (s * 0.235, -0.133, 1.072), (-1.53, s * 0.33, 0))
