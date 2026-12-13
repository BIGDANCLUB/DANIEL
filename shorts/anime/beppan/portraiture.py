"""MakeHuman の頭部。目の高さを基準にした mm 座標で造形し、表情も同じ頂点で動かす。"""

import random
from functools import lru_cache
from math import cos, exp, pi, sin, sqrt, tau

import kit as K
import mh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from stage import Shader, ball, grid, line, mesh, rgb

# 眼間の半幅、目の横・縦倍率、目尻、頬骨、下顔面の伸び、眉の高さ・傾き・山・太さ、鼻幅
FEATURES = {
    "lead": (31.5, 1.03, 1.00, 0.5, 2, 5, 54, 3, 3, 3.2, 0.97),
    "senior": (33, 0.94, 0.81, -2, 1, 6, 53, 5, 4, 3.5, 1.11),
    "junior": (30, 1.04, 1.12, 2, 1, 3, 57, -2, 3, 2.8, 0.89),
    "partner": (32, 1.08, 1.23, 1.8, 3, 1, 59, 2, 6, 2.1, 0.85),
    "wife": (30, 1.04, 1.29, -2, 1, -1, 60, -3, 5, 2.4, 0.9),
    "child": (32, 1.09, 1.44, -0.5, 4, -10, 57, -2, 2, 2, 0.88),
    "soldier": (29, 0.98, 0.92, 2, 4, 1, 53, 3, 2, 3.1, 1.12),
    "masked": (33, 1, 1.06, 1, 1, 3, 53, 5, 3, 3.6, 1),
    "local": (30, 1, 1.22, -2, 4, 8, 56, -3, 6, 3.8, 0.93),
    "trader": (33, 0.97, 0.9, -1, 0, 2, 52, 4, 6, 3.9, 1.18),
}


@lru_cache(None)
def head_source():
    body = mh.base()
    v = np.array(body["vs"]) * [1750, -1750, 1750] + [0, 48, -1600]
    # -Y 正面へ反転したので巻き順も戻す。
    faces = [f[::-1] for f in body["faces"] if min(v[i, 2] for i in f) > -122]
    ids, ix = np.unique(faces, return_inverse=True)
    return v[ids], ix.reshape(-1, 4).tolist()


def complexion(tone):
    name = "skin." + tone
    if name in K.bpy.data.materials:
        return K.bpy.data.materials[name]
    material = K.mat(name, rgb(tone), 0.46)
    sh = Shader(material)
    bs = sh.bs.inputs
    bs["Subsurface Weight"].default_value = 0.09
    bs["Subsurface Radius"].default_value = (1, 0.42, 0.23)
    bs["Subsurface Scale"].default_value = 0.0018
    bs["Coat Weight"].default_value = 0.13
    bs["Coat Roughness"].default_value = 0.34
    base = sh.node("Attribute", attribute_name="tone").outputs["Color"]
    pt = sh.node("TexCoord").outputs["Object"]
    blush = sh.ramp(sh.noise(pt, 0.19, 3), [(0.26, (0.9, 0.84, 0.82)), (0.74, (1.09, 1.08, 1.04))])
    sh.link(sh.mix(base, blush), bs[0])
    sh.link(sh.node("MapRange", sh.noise(pt, 0.055, 2), 0.2, 0.8, 0.34, 0.54).outputs[0], bs["Roughness"])
    pores = sh.noise(pt, 1.95, 2)
    bp = sh.node("Bump")
    bp.inputs["Strength"].default_value = 0.23
    bp.inputs["Distance"].default_value = 0.00017
    sh.link(pores, bp.inputs["Height"])
    sh.link(bp.outputs[0], bs["Normal"])
    return material


def tint(obj, colors):
    attr = obj.data.color_attributes.new("tone", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", np.column_stack((colors, np.ones(len(colors)))).astype("f").ravel())


def eyeball(p, side, center, size, detail):
    eye = K.empty((side * center, -79.2, 38), p)
    r = 16 * size
    white = K.mat("sclera", rgb("b2a398"), 0.24)
    ball(eye, (0, 0, 0), (r,) * 3, white, n=40 if detail else 20)
    # 虹彩・瞳孔は球面に沿った同心環。角膜の中央だけ少し盛り上げる。
    iris = K.mat("iris", rgb("33231c"), 0.21)
    rings = [
        (0.01, "090704"),
        (2.75, "0b0705"),
        (3.05, "493021"),
        (4.5, "62402b"),
        (5.55, "42271a"),
        (5.95, "1f1510"),
        (6.4, "160e0b"),
    ]
    n = 64 if detail else 24
    rows, colors = [], []
    for rad, code in rings:
        row = []
        for j in range(n):
            a = tau * j / n
            x = rad * cos(a) - side * 0.42
            z = rad * sin(a) + 0.3
            row.append((x, -sqrt(r * r - x * x - z * z) - 0.12 - 0.48 * (1 - (rad / 6.4) ** 2), z))
            colors.append(np.array(rgb(code)) * (1 + 0.25 * sin(21 * a) + 0.13 * cos(11 * a) - 0.23 * sin(a)))
        rows.append(row)
    iris_obj = grid(eye, rows[::-1], iris, True)
    tint(iris_obj, np.array(colors).reshape(-1, n, 3)[::-1].reshape(-1, 3))
    sh = Shader(iris)
    if not sh.bs.inputs[0].is_linked:
        sh.link(sh.node("Attribute", attribute_name="tone").outputs["Color"], sh.bs.inputs[0])
    ball(eye, (-2.4, -r - 0.22, 2.5), (0.82, 0.36, 0.68), "ice", n=12)
    if detail:
        ball(eye, (-1, -r - 0.29, 2.55), (0.29, 0.19, 0.28), "white", n=8)
    return eye


def brow(p, tree, side, feat, hair, detail):
    center, _, _, _, _, _, height, tilt, arch, thickness, _ = feat

    def point(u, v, offset):
        x = side * (center - 20 + 44 * u)
        z = height + tilt * (u - 0.5) + arch * sin(pi * u**1.33) - 1.7 * u**5
        z += thickness * v * min(1, u * 8 + 0.36, (1 - u) * 5) * (1 - 0.43 * u)
        hit = tree.ray_cast((x, -200, z), (0, 1, 0))[0]
        return (x, hit.y - offset, z)

    rows = [[point(i / 32, v * 0.82, 0.3 - 0.31 * v * v) for v in (-1, 0, 1)] for i in range(33)]
    grid(p, rows, hair)
    if detail:
        rng = random.Random(108 + side)
        vs, fs = [], []
        for _ in range(125):
            t = rng.uniform(0, 0.94)
            h = rng.uniform(-1.1, 0.5)
            for j in range(5):
                u = t + (0.045 + 0.105 * t) * j / 4
                v = h + (1.65 - t) * sin(j * 0.51)
                k = len(vs)
                for sign in (-1, 1):
                    vs.append(point(min(0.999, u), v + sign * (0.085 - 0.018 * j), 0.46))
                if j:
                    fs.append((k - 2, k - 1, k + 1, k))
        mesh(p, vs, fs, hair)


def face(p, kind, detail, cast):
    _, _, width, jaw, nose, tone, hair = cast
    feat = FEATURES[kind]
    center, size, opening, slope, cheek, chin, *_, nostril = feat
    soft = kind in ("partner", "wife", "child")
    old = kind in ("senior", "trader", "local")
    v, fs = head_source()
    X, Y, Z = v.T
    A = abs(X)

    def spot(u, w, a, b):
        return np.exp(-(((A - u) / a) ** 2) - ((Z - w) / b) ** 2) * np.clip((-Y - 30) / 41, 0, 1)

    # 鼻筋、眼窩、頬骨、下顎を別々に動かす。眼窩の中だけ眼球と同じ比率に保つ。
    x, y, z = v.T.copy()
    jaw_w = np.exp(-(((Z + 53) / 36) ** 2))
    x *= width * (1 + (jaw - 1) * jaw_w)
    x += np.sign(X) * cheek * spot(54, 10, 18, 24)
    x += X * (nostril - 1) * spot(9, -2, 12, 14)
    y -= (6 + 18 * (nose - 1)) * spot(0, 6, 13, 26)
    y -= (3 + 10 * (nose - 1)) * spot(0, 26, 9, 24)
    y -= cheek * spot(44, 11, 20, 17)
    y += (1 if soft else 5) * spot(43, -24, 16, 26)
    if kind == "child":
        x += np.sign(X) * 5 * spot(42, -24, 27, 34)
        y -= 6 * spot(32, -15, 22, 31)
        z += 3 * spot(0, -53, 43, 26)
    y -= 2.6 * spot(10, -3, 6, 5)
    y += 1.7 * spot(8, -8, 4, 3)
    y -= 1.35 * spot(0, -38, 18, 4)
    y += 1.4 * spot(0, -20, 3, 6)
    z += 1.45 * spot(7, -25, 5, 5)
    z += 0.93 * spot(8, -33, 6, 3)
    z -= 0.8 * spot(22, -33, 8, 6)
    y -= 1.1 * spot(34, 31, 13, 2)
    y += 1.2 * spot(31, 47, 14, 1.45)
    y -= (1 if soft else 4) * spot(23, 55, 26, 8)
    y += (4 if soft else -2) * spot(8, -61, 35, 23)
    y += (1 if soft else 3) * spot(4, -28, 26, 18)
    z -= chin * spot(0, -68, 60, 38)
    x *= 1 + (0.07 if not soft else -0.03) * spot(16, -32, 19, 14)
    orbit = np.clip(2.1 - ((A - 31) / 20) ** 2 - ((Z - 38) / 15) ** 2, 0, 1) * np.clip((-Y - 49) / 19, 0, 1)
    x += (np.sign(X) * (center + (A - 31) * size) - x) * orbit
    z += ((Z - 38) * (opening - 1) + slope * (A - 31) / 22) * orbit
    y += (-80.35 + (Y + 80.35) * size - y) * orbit
    # 眼瞼の縁を球面の前に残す。裏側は厚みの分だけ奥へ折り返す。
    dist = (abs(x) - center) ** 2 + (z - 38) ** 2
    surface = -80.35 - np.sqrt(np.maximum(0, (16 * size) ** 2 - dist))
    edge = np.clip((-Y - 82) / 5, 0, 1) * (dist <= (16 * size) ** 2)
    y -= np.maximum(0, y - surface + 1.12) * edge
    # 襟の内側に収め、首の回転でシャツを突き抜けないようにする。
    taper = np.clip((-Z - 78) / 30, 0, 1)
    x *= 1 - 0.32 * taper
    y += (35 - y) * 0.6 * taper

    col = np.tile(rgb(tone), (len(v), 1))
    for mask, amount in [
        (spot(42, 9, 23, 17), (-0.13, 0.26, 0.19)),
        (spot(0, 0, 17, 13), (-0.12, 0.24, 0.16)),
        (spot(14, 80, 33, 18), (-0.05, 0.09, 0.07)),
        (spot(32, 39, 21, 12), (0.39, 0.55, 0.55)),
        (spot(30, 29, 16, 3), (0.33, 0.39, 0.33) if old else (0.13, 0.22, 0.19)),
        (spot(10, -7, 5, 3), (0.91, 0.92, 0.91)),
        (spot(0, -32, 23, 10), (0.12, 0.86, 0.77) if soft else (0.16, 0.68, 0.56)),
        (spot(0, -32, 22, 2.1), (0.8, 0.89, 0.87)),
        (spot(30, 46, 14, 1.45), (0.52, 0.65, 0.6)),
        (spot(12, -2, 2, 7), (0.2, 0.22, 0.21)),
        (spot(20, -33, 6, 4), (0.45, 0.49, 0.46)),
    ]:
        col *= 1 - mask[:, None] * amount
    if not soft:
        fold = spot(22, -24, 17, 17) * np.exp(-(((A - 21 + (Z + 23) * 0.46) / 3) ** 2))
        col *= 1 - (0.36 if old else 0.15) * fold[:, None]
        y += fold * (2.7 if old else 1.3) + (1.5 if old else 0.6) * spot(34, 25, 15, 2)
    # 口幅、口角と唇の厚み。年齢の高い人物には眉間と目の下に浅い溝を作る。
    if old:
        x *= 1 + 0.09 * spot(20, -33, 14, 13)
        z -= 0.23 * (Z + 32) * spot(0, -32, 29, 13) + 1.3 * spot(24, -33, 9, 11)
        y += 1.6 * spot(0, -38, 22, 6)
        for crease in (spot(6, 55, 2.6, 8), spot(32, 25, 15, 2.4), spot(46, 34, 7, 2)):
            col *= 1 - 0.25 * crease[:, None]
            y += 1.2 * crease
        if kind == "senior":
            y += 3 * spot(38, -29, 13, 22)
            z -= 3 * spot(0, -4, 12, 18)
            col *= 1 - 0.13 * spot(36, 20, 15, 4)[:, None]
    if kind == "partner":
        x *= 1 + 0.145 * spot(19, -33, 18, 13)
        z += 2.75 * spot(20, -32, 12, 11)
    elif kind == "wife":
        x *= 1 + 0.08 * spot(14, -32, 15, 14)
        z += 3.4 * spot(23, -32, 12, 11)
        x += np.sign(X) * 4 * spot(39, -35, 20, 27)
    elif kind == "junior":
        z += 1.95 * spot(17, -33, 13, 12)
        y += 1.6 * spot(0, -23, 13, 6)
    coords = np.column_stack((x, y, z))
    # 上まぶたの生え際にも色を置き、まばたき時は目と一緒に閉じる。
    lash = np.exp(-(((Z - 42.3 + 0.024 * (A - 31) ** 2) / 0.89) ** 2)) * spot(31, 41, 16, 7)
    col *= 1 - 0.96 * lash[:, None]
    o = mesh(p, coords.tolist(), fs, complexion(tone), True, int(detail))
    tint(o, col)
    keys = []
    if detail:
        o.shape_key_add(name="Basis")
        for name in ("smile", "talk", "blink"):
            key = o.shape_key_add(name=name)
            co = coords.copy()
            if name == "smile":
                co[:, 2] += 7 * spot(25, -33, 14, 19) - 0.95 * spot(8, -33, 6, 4) + 2 * spot(36, 14, 18, 19)
                co[:, 0] += np.sign(X) * spot(20, -33, 15, 18) * 4
            elif name == "talk":
                co[:, 2] -= np.clip((-Z - 31.8) / 2, 0, 1) * spot(0, -53, 35, 34) * 9
            else:
                shut = np.clip(2 - ((Z - 38) / 8) ** 2 - ((A - 31) / 16) ** 2, 0, 1) * orbit
                co[:, 2] += (36 + (A - 31) * 0.08 - z) * shut
                co[:, 1] -= 1.35 * shut
            key.data.foreach_set("co", co.astype("f").ravel())
            if name == "blink":
                closed = co
            key.value = 0
            keys.append(key)
        # MakeHuman の上眼瞼の縁。表情キーの座標を共用して、閉じた時も睫毛を追従させる。
        rim = [66, 63, 60, 57, 54, 1, 0, 6, 9, 12, 15, 18, 21]

        def lashes(vertices):
            out = []
            for side in (-1, 1):
                for i, idx in enumerate(rim):
                    x, y, z = vertices[idx]
                    t = i / (len(rim) - 1)
                    w = (0.94 if soft else 0.67) * sin(pi * t) ** 0.5
                    for offset, depth in [(-0.15, 0), (0.48, 0.83), (1.18, 0.24)]:
                        out.append((side * x, y - depth * w - 0.29, z + w * offset))
            return np.array(out)

        strips = [
            (i, i + 1, i + 4, i + 3)
            for k in (0, len(rim) * 3)
            for i in range(k, k + 3 * (len(rim) - 1))
            if i % 3 != 2
        ]
        lids = mesh(p, lashes(coords).tolist(), strips, "231811", True, 1)
        lids.shape_key_add(name="Basis")
        blink = lids.shape_key_add(name="blink")
        blink.data.foreach_set("co", lashes(closed).astype("f").ravel())
        blink.value = 0
        keys.append(blink)
    tree = BVHTree.FromPolygons(coords.tolist(), fs)
    gaze = []
    for s in (-1, 1):
        gaze.append(eyeball(p, s, center, size, detail))
        brow(p, tree, s, feat, hair, detail)
    if kind == "senior":
        for s in (-1, 1):
            line(
                p,
                [
                    (s * (34 + 26 * cos(t)), -114 + 6 * cos(t), 38 + 16 * sin(t))
                    for t in np.arange(0, tau, 0.14)
                ],
                1.2,
                "steel",
                True,
            )
            line(p, [(s * 60, -108, 42), (s * 79, -62, 44), (s * 79, -3, 42)], 1.45, "steel")
        line(p, [(-8, -120, 41), (0, -122, 45), (8, -120, 41)], 1.3, "steel")
    return keys, gaze, tree


def hair_style(p, kind, color, tree, detail):
    """頭皮までの距離を測り、生え際から分け目に向かって広がる房と細い後れ毛を重ねる。"""
    bob = kind in ("wife", "partner")
    part, lift, fringe = {
        "lead": (0.62, 15, 3),
        "senior": (-0.52, 8, -4),
        "junior": (-0.44, 19, 32),
        "wife": (-0.32, 14, 27),
        "partner": (0.35, 17, 5),
        "child": (0.12, 12, 33),
        "local": (-0.65, 8, 4),
        "trader": (0.68, 10, -3),
    }[kind]
    rng = random.Random(91 + int(part * 100))
    hair = K.mat("locks." + color, rgb(color), 0.34)
    sh = Shader(hair)
    if not sh.bs.inputs[0].is_linked:
        sh.link(sh.node("Attribute", attribute_name="tone").outputs["Color"], sh.bs.inputs[0])
        sh.bs.inputs["Anisotropic"].default_value = 0.64
        sh.link(sh.node("Attribute", attribute_name="flow").outputs["Vector"], sh.bs.inputs["Tangent"])

    # 頭の形に沿って外側へ。耳と襟足では耳の膨らみを拾わない。
    def scalp(t, a, h):
        d = (76 * sin(t) * cos(a), -104 * cos(t) * cos(a), 102 * sin(a))
        pt = tree.ray_cast((0, 0, 50), d)[0]
        scale = (pt.length_squared - 100 * pt.z + 2500) ** 0.5 / sum(i * i for i in d) ** 0.5 if pt else 1
        scale = min(1.055, max(0.91, scale)) + h * 0.01
        if not bob and a < 0.42:
            scale -= 0.12 * gauss_ear(t) * K.smooth((0.42 - a) / 0.35)
        return (d[0] * scale, d[1] * scale, 50 + d[2] * scale)

    def gauss_ear(t):
        return exp(-(((cos(t) + 0.03) / 0.29) ** 2))

    def border(t):
        front = K.smooth((cos(t) - 0.25) / 0.48)
        temple = K.smooth((cos(t) + 0.6) / 0.85)
        return (
            -0.89
            + 0.77 * temple
            + (0.19 * gauss_ear(t) if not bob else 0)
            + 0.69 * front
            + 0.037 * sin(7 * t)
            - 0.09 * cos(3 * t)
            - 0.004 * fringe * front
        )

    n = 104 if detail else 52
    cap = []
    for i in range(20):
        u = max(0, (i - 1) / 18)
        row = []
        for j in range(n):
            t = tau * j / n
            a = border(t) + 0.079
            row.append(scalp(t, a + (pi / 2 - a) * u, -7 if i == 0 else 2.4 + lift * 0.33 * sin(pi * u)))
        cap.append(row)
    grid(p, cap, color, True)
    # 襟足の下層。後ろ姿でも細い毛の隙間を通して首が透けないようにする。
    lower = []
    for i in range(13):
        u = i / 12
        row = []
        start = 1.13 if bob else 1.81
        for t in np.linspace(start, tau - start, 68):
            if bob:
                x, y, z = scalp(t, 0.23, 4)
                wave = (8 + 1.8 * sin(15 * t + u * 4)) * sin(pi * u)
                length = 194 if kind == "partner" else 244
                row.append(
                    (x + wave * sin(t), y - wave * cos(t) + 14 * u, z - u * (length + 6 * sin(11 * t)))
                )
            else:
                # 均一な直線で切らず、首筋に沿って耳の後ろから中央へ下げる。
                a = -0.18 - 0.24 * u
                x, y, z = scalp(t, a, 2.8)
                length = 52 * K.smooth((-cos(t) - 0.15) / 0.7)
                row.append((x * (1 - 0.27 * u), y * (1 - 0.35 * u), z - u * (length + 2 * sin(19 * t))))
        lower.append(row)
    grid(p, lower[::-1], color, sub=1)
    paths = []
    steps = 19 if detail else 12
    # 毛先から根元へ。分け目の両側で巻き上がる方向を反転。
    for side in (-1, 1):
        for i in range(170 if detail else 46):
            q = rng.random()
            end = part + side * q * (1.46 - part * side) - 0.058 * side
            depth = rng.uniform(0, 1)
            fine = i % 3 != 0
            base = border(end)
            drop = (0.12 + fringe * 0.01) * sin(q * pi) ** 1.5
            base += rng.uniform(-0.075, 0.075) - drop * (0.83 if fine else 0.52)
            if side * part > 0 and kind != "child":
                base += drop * 0.52
            start = part * 1.27 + side * rng.uniform(0.02, 0.20)
            curl = rng.uniform(-0.08, 0.085)
            wave = rng.uniform(0, tau)
            path = []
            for j in range(steps):
                u = j / (steps - 1)
                t = end + (start - end) * u**0.89 + side * curl * sin(u * pi)
                a = base + (1.05 + q * 0.45 - base) * u + (0.04 + 0.12 * q) * sin(pi * u)
                h = (5 + lift * (0.42 + 0.56 * depth) * sin(pi * u) ** 0.65 + 1.2 * sin(8 * u + wave)) * (
                    0.7 + 0.3 * min(1, u * 10)
                )
                a += 0.036 * sin(5 * u + wave)
                path.append(scalp(t, a, h))
            paths.append((path, fine))
    for i in range(385 if detail else 135):
        t = rng.uniform(1.02, tau - 1.02)
        side = 1 if t < pi else -1
        fine = i % 3 != 0
        offset = rng.uniform(0, 5)
        low = border(t) + rng.uniform(-0.11, 0.07)
        wave = rng.uniform(0, tau)
        path = []
        for j in range(steps):
            u = j / (steps - 1)
            a = (0.18 if bob else low) * (1 - u) + 1.54 * u
            angle = t - side * (0.22 * sin(pi * u) + 0.1 * u) + 0.02 * sin(wave + 9 * u)
            path.append(scalp(angle, a, 2 + offset + lift * 0.38 * sin(pi * u) + (6 if bob else 0)))
        if bob:
            x, y, z = path[0]
            length = (207 if kind == "partner" else 258) + rng.uniform(-13, 14) + 9 * sin(t * 7)
            tail = []
            for j in range(13):
                u = 1 - j / 13
                flare = (10 + offset) * sin(u * pi) + 4 * sin(u * 5 + wave) * u
                tail.append(
                    (x + flare * sin(t) - side * 5 * u**3, y - flare * cos(t) + 16 * u, z - length * u)
                )
            path = tail + path
        paths.append((path, fine))
    vs, fs, colors, flow = [], [], [], []
    base = np.array(rgb(color))

    if detail:
        # 少しだけ浮かせた細い髪で、房の輪郭をほぐす。
        for path, fine in paths[::2]:
            offset = rng.uniform(0.018, 0.049)
            paths.append(
                (
                    [(x * (1 + offset), y * (1 + offset), z + offset * max(0, z - 50)) for x, y, z in path],
                    True,
                )
            )
    for points, fine in paths:
        path = list(map(Vector, points))
        w = rng.uniform(0.13, 0.46) if fine else rng.uniform(1.65, 3.65)
        shade = rng.uniform(0.46, 2.15)
        if kind == "senior" and fine and rng.random() < 0.17:
            shade *= 3.6
        last = None
        for j, v in enumerate(path):
            u = j / (len(path) - 1)
            tangent = (path[min(j + 1, len(path) - 1)] - path[max(0, j - 1)]).normalized()
            normal = Vector((v.x * 1.34, v.y, max(0, v.z - 50))).normalized()
            cross = tangent.cross(normal).normalized()
            if last is not None and last.dot(cross) < 0:
                cross.negate()
            last = cross
            radius = w * min(1, 0.028 + u * 5, 0.2 + (1 - u) * 6)
            k = len(vs)
            for sign in (-1, 0, 1):
                vs.append(v + cross * radius * sign + normal * radius * 0.29 * (1 - abs(sign)))
                colors.append(base * shade * (1 - 0.23 * abs(sign)))
                flow.append(tangent)
            if j:
                fs.extend([(k - 3, k - 2, k + 1, k), (k - 2, k - 1, k + 2, k + 1)])
    locks = mesh(p, vs, fs, hair)
    tint(locks, colors)
    attr = locks.data.attributes.new("flow", "FLOAT_VECTOR", "POINT")
    attr.data.foreach_set("vector", np.asarray(flow, dtype="f").ravel())
