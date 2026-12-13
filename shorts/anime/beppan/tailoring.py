"""MakeHuman の素体から採寸する。既存の手首・足首の演技に合わせて服を変形する。"""

from functools import lru_cache
from math import cos, exp, pi, sin, tau

import kit as K
import mh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from portraiture import complexion, tint
from stage import Shader, grid, mat, mesh, rgb


@lru_cache(None)
def mannequin():
    b = mh.base()
    verts = np.asarray(b["vs"]) * [1.75, -1.75, 1.75]
    bones = {k: (Vector(h), Vector(t)) for k, (h, t, _) in b["bones"].items()}
    for pair in bones.values():
        for v in pair:
            v.y *= -1
            v *= 1.75
    return verts, bones, BVHTree.FromPolygons(verts.tolist(), b["faces"])


def cloth(code):
    """色・小紋は元の材質を継承。毛羽と織り目は服専用の材質に加える。"""
    name = "cloth." + code
    if name in K.bpy.data.materials:
        return K.bpy.data.materials[name]
    m = mat(code).copy()
    m.name = name
    sh = Shader(m)
    bs = sh.bs.inputs
    bs["Sheen Weight"].default_value = 0.075 if code != "white" else 0.03
    bs["Sheen Roughness"].default_value = 0.49
    bs["Roughness"].default_value = 0.58
    p = sh.node("TexCoord").outputs["Generated"]
    grain = sh.noise(sh.scale(p, (1, 1, 2.8)), 180, 2)
    bump = sh.node("Bump")
    bump.inputs["Strength"].default_value = 0.34
    bump.inputs["Distance"].default_value = 0.00065
    sh.link(grain, bump.inputs["Height"])
    sh.link(bump.outputs[0], bs["Normal"])
    return m


def gauss(x):
    return exp(-x * x)


@lru_cache(None)
def cut_torso(slim, child):
    _, _, tree = mannequin()
    rows = []
    zs = [0.786, 0.791, *np.linspace(0.8, 1.44, 57), 1.45, 1.46, 1.475, 1.49, 1.5, 1.505]
    for z in zs:
        # 袖ぐりと裾だけ型紙で補間。胸・背中・腰は実際の体の断面にゆとりを持たせる。
        hz = [0.79, 0.93, 1.08, 1.17, 1.28, 1.38, 1.433, 1.45, 1.46, 1.49, 1.505]
        width = np.interp(z, hz, [0.196, 0.184, 0.157, 0.165, 0.191, 0.213, 0.222, 0.21, 0.196, 0.086, 0.056])
        depth = np.interp(
            z, hz, [0.137, 0.129, 0.115, 0.121, 0.138, 0.128, 0.099, 0.092, 0.087, 0.074, 0.054]
        )
        row = []
        for j in range(64):
            t = tau * j / 64
            a, b = sin(t), -cos(t)
            r = ((a / width) ** 2 + (b / depth) ** 2) ** -0.5
            hit = tree.ray_cast((0, -0.013, z), (a, b, 0))[0]
            if hit:
                measured = Vector((hit.x, hit.y + 0.013)).length + 0.021
                r += max(-0.021, min(0.021, measured - r)) * 0.66 * K.smooth((1.47 - z) / 0.06)
            r += 0.0022 * sin(13 * t + z * 5) + 0.0013 * sin(21 * t - z * 9)
            # 腰の引きじわと脇の斜めの折れ
            side = abs(a)
            for h, gradient, amp in [
                (1.04, 0.094, 0.007),
                (1.10, -0.105, 0.005),
                (1.31, -0.11, 0.006),
                (0.912, 0.053, 0.003),
            ]:
                delta = (z - h - gradient * side - 0.014 * sin(4 * t)) / 0.018
                r += amp * (gauss(delta) - 0.8 * gauss(delta - 1.5)) * side
            r *= 1 - 0.11 * gauss((z - 1.1) / 0.135) if slim else 1
            hem = K.smooth((1.054 - z) / 0.16)
            ease = ((a / 0.202) ** 2 + (b / 0.144) ** 2) ** -0.5 + 0.009 * sin(2 * t) ** 2
            r += (ease - r) * hem
            x, y = r * a, r * b
            if slim:
                x *= 1 - 0.05 * gauss((z - 1.39) / 0.18) + 0.06 * gauss((z - 0.91) / 0.14)
                y -= 0.018 * gauss((z - 1.288) / 0.078) * gauss((abs(x) - 0.068) / 0.08) * max(-b, 0)
            if child:
                x *= 1 - 0.105 * gauss((z - 1.38) / 0.13) + 0.09 * gauss((z - 1.1) / 0.19)
            row.append((x, y, z))
        rows.append(row)
    return rows


def bodice(p, kind, code, slim):
    rows = cut_torso(slim, kind == "child")
    grid(p, rows, cloth(code), True, 1)
    n = len(rows[0])
    faces = [(i, i + 1, i + 1 + n, i + n) for i in range(n * (len(rows) - 1)) if i % n != n - 1]
    faces += [(i + n - 1, i, i + n, i + 2 * n - 1) for i in range(0, n * (len(rows) - 1), n)]
    tree = BVHTree.FromPolygons([v for row in rows for v in row], faces)

    def front(x, z):
        hit = tree.ray_cast((x, -0.35, z), (0, 1, 0))[0]
        return hit.y if hit else -0.065

    def panel(coords, color, offset=0.006):
        surface = []
        for k, (z, l, r) in enumerate(coords):
            prev = coords[max(0, k - 1)]
            steps = max(1, int((z - prev[0]) / 0.013))
            for i in range(1, steps + 1):
                h, left, right = K.lerp(prev, (z, l, r), i / steps)
                row = []
                for j in range(13):
                    u = j / 12
                    x = left + (right - left) * u
                    roll = 0.0035 * sin(u * pi) if color not in ("white", "vest") else 0.001
                    row.append((x, front(x, h) - offset - roll, h))
                surface.append(row)
        ob = grid(p, surface, cloth(color))
        seam = ob.modifiers.new("edge", "SOLIDIFY")
        seam.thickness = 0.0018
        seam.offset = 0
        return surface

    return front, panel


@lru_cache(None)
def limb_cut(arm, slim, detail):
    """肩から手首、股から足首まで、各骨に直交する断面を一つの布につなぐ。"""
    _, bones, tree = mannequin()
    base = "arm" if arm else "leg"
    a = bones["upper" + base + "01.R"][0]
    b = bones["lower" + base + "01.R"][0]
    c = bones["wrist.R" if arm else "foot.R"][0]
    guides = [0, 0.25, 0.58, 0.88, 1, 1.22, 1.5, 1.77, 1.94, 2]
    ease = (
        [0.077, 0.075, 0.067, 0.06, 0.058, 0.063, 0.055, 0.048, 0.047, 0.044]
        if arm
        else [0.102, 0.096, 0.085, 0.076, 0.072, 0.073, 0.07, 0.062, 0.064, 0.063]
    )
    steps = 62 if detail else 32
    angles = 30 if detail else 18
    end = 1.94 if arm else 2.03
    stations = [-0.24, -0.22, -0.18, -0.12, -0.06] if arm else [-0.12, -0.06]
    stations += [*np.linspace(0, end - 0.02, steps), end - 0.005, end]
    rows = []
    for u in stations:
        bone = b - a if u <= 1 else c - b
        pivot = a + bone * u if u <= 1 else b + bone * (u - 1)
        orient = Vector((0, 0, -1)).rotation_difference(bone)
        radius = np.interp(u, guides, ease)
        row = []
        for j in range(angles):
            t = tau * j / angles
            x, y = sin(t), -cos(t)
            hit = tree.ray_cast(pivot, orient @ Vector((x, y, 0)))[0]
            r = radius
            if hit:
                fit = (hit - pivot).length + (0.014 if arm else 0.019)
                r += max(-0.014, min(0.014, fit - radius)) * 0.66 * K.smooth(u / 0.22)
            r *= 1 + 0.021 * cos(t * 6 + u * 3) + 0.014 * sin(11 * t - u * 2)
            for h, slope, depth in [
                (0.81, 0.07, 0.004),
                (0.935, -0.06, 0.007),
                (1.04, 0.086, 0.006),
                (1.16, 0.093, 0.004),
                (1.78, -0.061, 0.004),
                (1.91, 0.033, 0.004),
            ]:
                d = (u - h - slope * x - 0.029 * sin(2 * t + h * 7)) / 0.033
                r += depth * (gauss(d) - 0.7 * gauss(d - 1.4)) * (0.75 + 0.25 * y)
            if arm:
                r *= 1 - 0.08 * gauss(u / 0.27)
                if u < 0:
                    r *= max(0.01, 1 - (u / 0.24) ** 2) ** 0.5
                if slim:
                    r *= 0.84
            else:
                r *= 0.79 + 0.21 * K.smooth((u - 0.1) / 0.45)
                r += 0.0038 * gauss(x / 0.112)
                if slim:
                    r *= 0.91 - 0.105 * K.smooth(u)
            row.append((x * r, y * r * (1.1 if arm else 1.14), -u))
        rows.append(row)
    return rows[::-1]


def dress_limb(upper, lower, arm, slim, detail, code, side):
    rows = limb_cut(arm, slim, detail)
    if side < 0:
        rows = [[(-x, y, z) for x, y, z in reversed(row)] for row in rows]
    obj = grid(upper, rows, cloth(code), True)
    # 下半分は次の骨を基準にして曲げる。-1 が曲げ中心で、前後に重みをぼかす。
    group = obj.vertex_groups.new(name="bend")
    n = len(rows[0])
    for j, row in enumerate(rows):
        weight = K.smooth((-row[0][2] - 0.78) / 0.44)
        if weight:
            group.add(list(range(j * n, (j + 1) * n)), weight, "REPLACE")
    hook = obj.modifiers.new("bend", "HOOK")
    hook.object = lower
    hook.vertex_group = group.name
    hook.matrix_inverse = Matrix.Translation((0, 0, 1))
    if detail:
        obj.modifiers.new("finish", "SUBSURF").render_levels = 1


@lru_cache(None)
def hand_shape(grip):
    """手首を原点に、指の付け根から曲げる。MakeHuman の指のウェイトで隣の指と分離。"""
    verts, bones, _ = mannequin()
    b = mh.base()
    wrist = bones["wrist.R"][0]
    knuckles = [bones[f"finger{i}-1.R"][0] for i in range(2, 6)]
    down = (sum(knuckles, Vector()) * 0.25 - wrist).normalized()
    across = (knuckles[3] - knuckles[0]).normalized()
    out = across.cross(-down).normalized()
    basis = np.asarray([out, (-down).cross(out), -down])
    v = (verts - np.asarray(wrist)) @ basis.T
    ids = (v[:, 2] < 0.047) & (v[:, 2] > -0.235) & (abs(v[:, 0]) < 0.086) & (abs(v[:, 1]) < 0.12)
    faces = np.asarray(b["faces"])
    faces = faces[ids[faces].all(axis=1)]
    if grip:
        # 関節ごとの回転を順に合成。握っても指先の太さを保つ。
        bent = v.copy()
        for digit in range(1, 6):
            if digit == 1:
                angles = (0.15, 0.21, 0.33)
            elif grip == "point" and digit == 2:
                angles = (-0.21, -0.18, -0.15)
            else:
                curl = 1.23 if grip == "point" else 1
                angles = (0.55 * curl, 1.04 * curl, 0.54 * curl)
            transform = Matrix.Identity(4)
            for joint, angle in enumerate(angles, 1):
                bone = f"finger{digit}-{joint}.R"
                pivot = Vector(basis @ np.array(bones[bone][0] - wrist))
                rotation = Matrix.Rotation(angle, 4, "X" if digit == 1 else "Y")
                transform = transform @ Matrix.Translation(pivot) @ rotation @ Matrix.Translation(-pivot)
                indices, weights = zip(*b["weights"][bone])
                ids = list(indices)
                delta = v[ids] @ (np.array(transform.to_3x3()) - np.eye(3)).T + np.array(
                    transform.translation
                )
                bent[ids] += np.array(weights)[:, None] * delta
        v = bent
    else:
        # 手を下ろしたときの自然な丸み。
        for digit in range(2, 6):
            weights = np.zeros(len(v))
            for joint in range(1, 4):
                for idx, w in b["weights"][f"finger{digit}-{joint}.R"]:
                    weights[idx] += w
            start = basis @ np.array(knuckles[digit - 2] - wrist)
            u = np.maximum(0, start[2] - v[:, 2])
            angle = 0.33 * np.minimum(1, 0.24 + u / 0.105)
            dx = v[:, 0] - start[0]
            v[:, 0] += weights * ((np.cos(angle) - 1) * dx - u * np.sin(angle) * 0.83)
            v[:, 2] += weights * (u * (1 - np.cos(angle) * 0.93) - dx * np.sin(angle))
    used, ix = np.unique(faces, return_inverse=True)
    return v[used], ix.reshape(-1, 4)


def hand(p, s, tone, grip):
    v, fs = hand_shape(grip)
    o = mesh(p, (v * [s, 1, 1]).tolist(), (fs[:, ::-1] if s > 0 else fs).tolist(), complexion(tone), True, 1)
    tint(
        o,
        np.tile(rgb(tone), (len(v), 1))
        * (1 - 0.15 * np.exp(-(((v[:, 2:3] + 0.097) / 0.024) ** 2)) * [0, 1, 1]),
    )
