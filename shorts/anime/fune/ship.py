"""船台から進水まで。外板・肋材・甲板縁は共通の船型から採寸する。"""

import random
from math import pi, sin

import kit as K
import numpy as np

from marine import Parts, animate, ease, mat, planks, show, surface


def breadth(x):
    p = x / 10
    return 3.24 * (1 - 0.46 * max(-p, 0) ** 3 - max(p, 0) ** 2.65) ** 0.78 + 0.085


def sheer(x):
    return 1.56 * max(-x / 10, 0) ** 3 + 0.78 * max(x / 10, 0) ** 4


def hullpoint(x, s, q, offset=0):
    # q は竜骨から舷縁までの高さの比率
    w = (1 - (1 - q) ** 3) ** 0.54 * (1 - 0.084 * q**5)
    return (
        x + max(x / 10, 0) ** 5 * (q * 2.12 - 1.26) - max(-x / 10, 0) ** 6 * (q - 0.46),
        s * (breadth(x) * w + offset),
        -2.05 + q * 5.16 + sheer(x) * (0.26 + 0.74 * q),
    )


def dock():
    b = Parts()
    rng = random.Random(7)
    for j in range(-18, 19):
        b.box((0, j * 0.5, -3.45), (31, 0.49, 0.28), rng.choice(planks))
    for i in range(-6, 7):
        x = i * 1.55
        b.box((x, 0, -3.13), (0.58, 8.9, 0.41), "walnut")
        b.box((x, 0, -2.85), (0.72, 2.1, 0.27), "plank")
    for side in (-1, 1):
        for i in range(-5, 6):
            x = i * 2.9
            y = 8.68 * side
            b.cone((x, y, -5), 0.23, 0.21, 3, "mast", 14)
            for j in range(4):
                b.hoop((x, y, -2.37 + j * 0.063), 0.21, 0.035, "hemp", n=16)
            if i < 5:
                b.line([(x + 2.9 * k / 8, y, -2.21 - 0.33 * sin(k * pi / 8)) for k in range(9)], 0.042)
        for i in range(8):
            for j in range(4 - i // 2):
                b.box(
                    (-5 + side * 3 + j * 0.18, side * (5 + j * 0.45), -3.21 + 0.21 * i),
                    (9, 0.42, 0.201),
                    rng.choice(planks),
                )
        for x in (-11, 11):
            for i in range(10):
                b.hoop((x, side * 4, -3.23 + 0.056 * i), 0.54 + 0.03 * sin(i), 0.048, "hemp")
    for x in (-12,):
        for y in (6.8, -6.8):
            b.rod((x, y, -3.4), (x, y, 5), 0.21, "mast")
            b.rod((x, y, -0.12), (x + (-3 if x > 0 else 3), y, -3.3), 0.14, "oak")
        b.box((x, 0, 4.78), (0.47, 15, 0.51), "walnut")
        for y in (-2, 2):
            b.rod((x, y, 4.6), (x, y, 1), 0.048)
            b.hoop((x, y, 1), 0.19, 0.043, axis="y")
    b.put("船台", bev=0.025)


def keel(parent, drop=None):
    b = Parts()
    b.box((0, 0, -2.32), (19.8, 0.82, 0.78), "plank")
    b.box((0, 0, -1.94), (19.77, 0.48, 0.085), "sap")
    for i in (-8.65, -5.25, -1.85, 1.55, 4.95, 8.35):
        b.box((i, 0, -2.32), (0.21, 0.854, 0.81), "iron")
        for s in (-1, 1):
            for h in (-2.08, -2.56):
                b.rod((i, 0, h), (i, s * 0.46, h), 0.056, "bronze")
    o = b.put("竜骨", parent, bev=0.036)
    if drop is not None:

        @animate
        def land(t):
            o.location.z = 3.35 * (1 - ease(t, drop - 0.78, 0.78)) + 0.085 * sin(pi * ease(t, drop, 0.16))


def ribs(parent, start):
    for j in range(21):
        x = -9.65 + j * 0.955
        b = Parts()
        for s in (-1, 1):
            rows = []
            for i in range(19):
                q = (i / 18) ** 1.45
                rows.append(
                    [
                        hullpoint(x + dx, s, q, d)
                        for dx, d in ((-0.125, -0.25), (0.125, -0.25), (0.125, 0), (-0.125, 0))
                    ]
                )
            b.loft(rows, "sap" if j % 3 else "plank")
        o = b.put("肋材", parent, bev=0.023)

        @animate
        def rise(t, o=o, j=j):
            v = ease(t, start + 0.037 * j, 0.52)
            o.scale.z = max(0.001, v)
            o.location.z = -2.02 * (1 - v)
            o.hide_render = v == 0


def strip(b, s, lo, hi, d, outer, m):
    rows = []
    for i in range(49):
        x = i * 20 / 48 - 10
        rows.append([hullpoint(x, s, q, f) for q, f in ((lo, d), (lo, outer), (hi, outer), (hi, d))])
    b.loft(rows, m)


def skin(parent, times=None):
    fixed = Parts()
    for j in range(16):
        b = Parts() if times else fixed
        for s in (-1, 1):
            strip(b, s, j / 16 + 0.002, (j + 1) / 16 - 0.002, 0, 0.145, planks[(j * 3) % 7])
            for x in range(-9, 10, 2):
                a = hullpoint(x, s, (j + 0.5) / 16, 0.13)
                b.rod(a, hullpoint(x, s, (j + 0.5) / 16, 0.174), 0.032, "iron", n=6)
        if times:
            o = b.put("外板", parent, bev=0.012)

            @animate
            def lay(t, j=j, o=o):
                v = ease(t, times[0] + 0.078 * j, 0.24)
                o.hide_render = v == 0
                o.scale.y = 1 + 0.43 * (1 - v)
                o.location.z = 0.42 * (1 - v)

        tar = Parts() if times else fixed
        if j:
            for s in (-1, 1):
                strip(tar, s, j / 16 - 0.005, j / 16 + 0.005, 0.08, 0.157, "tar")
            if times:
                o = tar.put("タール", parent)

                @animate
                def seal(t, j=j, o=o):
                    v = ease(t, times[1] + 0.038 * j, 0.34)
                    o.hide_render = v == 0
                    o.scale.z = 0.68 + 0.32 * v
                    o.location.z = (1 - v) * (-2.05 + j / 16 * 5.16)
                    o.scale.y = 0.91 + 0.09 * v

    for j in range(16):
        rows = []
        for q in (j / 16, (j + 1) / 16):
            x, w, z = hullpoint(-10, 1, q, 0.14)
            rows.append([(x, -w, z), (x, w, z), (x + 0.19, w, z), (x + 0.19, -w, z)])
        fixed.loft(rows, planks[j % 7])
    fixed.line(
        [(hullpoint(10, 1, q)[0], 0, hullpoint(10, 1, q)[2]) for q in (0, 0.4, 0.8, 1.06)], 0.26, "walnut"
    )
    if not times:
        for s in (-1, 1):
            for q, r, d, m in (
                (0.48, 0.034, 0.2, "dark"),
                (0.539, 0.008, 0.21, "bronze"),
                (0.806, 0.024, 0.22, "walnut"),
                (0.834, 0.007, 0.24, "gold"),
                (0.946, 0.042, 0.22, "navy"),
                (0.997, 0.012, 0.246, "gold"),
            ):
                strip(fixed, s, q - r, q + r, 0.126, d, m)
    o = fixed.put("船殻", parent, bev=0.012)
    if times:

        @animate
        def ends(t):
            show(o, ease(t, times[0] + 0.85, 0.45))


def deck(parent):
    b = Parts()
    for j in range(46):
        rows = []
        for i in (j, j + 1):
            x, y, z = hullpoint(i * 20 / 46 - 10, 1, 0.955)
            rows.append([(x, -y, z - 0.18), (x, y, z - 0.18), (x, y, z), (x, -y, z)])
        b.loft(rows, "sap" if j % 3 else "plank")
    for s in (-1, 1):
        for i in range(27):
            x = i * 20 / 26 - 10
            a = hullpoint(x, s, 1)
            b.rod(a, (*a[:2], a[2] + 0.64), 0.062, "mast")
        for h in (0.35, 0.66):
            pts = [hullpoint(i * 20 / 48 - 10, s, 1) for i in range(49)]
            b.line([(x, y, z + h) for x, y, z in pts], 0.063 if h < 0.6 else 0.083, "walnut", 8)
        b.rod((-10.5, 0, 5.29), (-10.5, s * 1.69, 5.29), 0.102, "walnut")
        for i in range(6):
            b.rod((-10.5, s * i * 0.31, 4.57), (-10.5, s * i * 0.31, 5.3), 0.058, "mast")
        b.line([(8, s * 1.31, 3.3), (10.8, s * 0.45, 4), (14.8, 0, 5.12)], 0.046)
    # 船尾楼の格子窓と彫縁
    for j in range(5):
        y = (j - 2) * 0.65
        b.box((-10.52, y, 3.48), (0.17, 0.615, 1.08), "dark")
        for a in (-1, 0, 1):
            for c in (-1, 0, 1, 2):
                b.box((-10.61, y + a * 0.17, 3.37 + 0.218 * c), (0.024, 0.14, 0.19), "navy")
        for a in (-1, 1):
            b.box((-10.65, y + a * 0.283, 3.48), (0.092, 0.057, 1.11), "gold")
    for z in (2.91, 4.05, 4.53):
        b.box((-10.57, 0, z), (0.35, 3.77, 0.12), "bronze")
        b.box((-10.77, 0, z), (0.065, 3.81, 0.049), "gold")
    b.rod((8.2, 0, 3.24), (15, 0, 5.2), 0.22, "mast", 0.102, 16)
    for x in (10.5, 10.63, 10.76, 12.4, 12.52, 14.85):
        z = 3.24 + (x - 8.2) * 1.96 / 6.8
        b.rod((x, 0, z), (x + 0.087, 0, z + 0.026), 0.226 if x < 11 else 0.18, "rope")
    b.rod((10.5, 0, 2), (14.9, 0, 5.17), 0.047)
    b.put("甲板・手すり・船尾楼", parent, bev=0.013)


def cloth(parent, w, h, deploy, flutter, phase=0, tri=False):
    # 縫い目を布に沿わせ、裾と中央でふくらみを変える。
    u, v = np.meshgrid(np.linspace(-1, 1, 97), np.linspace(0, 1, 25))

    def coords(t):
        flap = flutter(t)
        fullness = 0.97 - 0.69 * flap + 0.05 * sin(t * 3 + phase)
        free = np.sin(11 * u + v * 5 - t * 14) * flap * v
        bulge = fullness * (1 - u * u) * np.sin(v * pi * 0.87)
        a = w * u * (0.5 + 0.035 * v - 0.04 * np.sin(pi * v))
        if tri:
            a = w * (u + 1) * 0.5 * v
        return np.stack(
            (
                h * (0.26 * bulge + 0.027 * free + 0.008 * np.sin(u * 40 + 3 * v) * v),
                a,
                -v * h + h * (0.081 * v * (1 - u * u) + 0.056 * free),
            ),
            axis=-1,
        )

    o = surface(parent, "帆布", 97, 25, "canvas", coords)
    o.data.materials.append(mat("seam"))
    ids = np.zeros((24, 96), np.int32)
    ids[:, ::8] = 1
    ids[:, -1] = 1
    ids[-1, :] = 1
    o.data.polygons.foreach_set("material_index", ids.ravel())

    @animate
    def spread(t):
        v = deploy(t)
        o.hide_render = v < 0.002
        o.scale.z = max(0.002, v)
        o.scale.x = 0.16 + 0.84 * v

    return o


MASTS = [(-1.4, 21.8, 10.6, 3.13), (5.13, 18.45, 8.47, 3.26), (-7.29, 15.54, 6.27, 3.83)]


def rig(parent, level, at):
    b = Parts()
    for j, (x, top, w, z) in enumerate(MASTS):
        p = K.empty((x, 0, z), parent)
        a = Parts()
        a.cone((0, 0, -0.39), 0.266, 0.104, top - z + 0.39, "mast", 16)
        for i in range(12):
            q = i / 12
            r = 0.302 - 0.16 * q
            a.cone((0, 0, (top - z) * q), r, r, 0.098, "iron", 14)
        a.cone((0, 0, top - z), 0.18, 0.16, 0.124, "gold", 16)
        a.put("マスト", p)
        if level == 5:

            @animate
            def step(t, p=p, j=j):
                p.scale.z = 0.0001 + 0.9999 * ease(t, at(9) - 0.09 + 0.14 * j, 0.68)

        for k in range(3 if j < 2 else 2):
            frac = [0.452, 0.753, 0.944][k] if j < 2 else [0.547, 0.91][k]
            if j == 0:
                frac = [0.452, 0.709, 0.977][k]
            height = (top - z) * frac
            h = (top - z) * ([0.358, 0.29, 0.184][k] if j < 2 else [0.42, 0.348][k])
            if j == 0:
                h = (top - z) * [0.358, 0.245, 0.142][k]
            width = w * (1 - 0.211 * k)
            yard = K.empty((0.22, 0, height), p)

            @animate
            def trim(t, yard=yard, j=j):
                angle = 0.39 - 0.052 * j
                if level == 6:
                    angle = (
                        0.07
                        - 0.53 * ease(t, 0.04, 0.57)
                        + 0.132 * sin(9 * t) * (1 - ease(t, at(11), 0.3))
                        + (angle + 0.46) * ease(t, at(11) + 0.51, 1.28)
                    )
                if level == 5:
                    angle = 0.07
                yard.rotation_euler.z = -angle

            cloth(
                yard,
                width,
                h,
                lambda t, j=j, k=k: (
                    ease(t, at(9) + 0.81 + j * 0.102 + k * 0.113, 0.68) if level == 5 else 1
                ),
                lambda t: ease(t, 0.08, 0.46) * (1 - ease(t, at(11) + 0.48, 1.1)) if level == 6 else 0,
                j + k,
            )
            if level < 6:
                continue
            y = Parts()
            y.rod((0, -width * 0.561, 0), (0, width * 0.561, 0), 0.113, "oak", n=12)
            for side in (-1, 1):
                for i in range(3):
                    d = side * (width * 0.5 + 0.068 * i)
                    y.rod((0, d, 0), (0, d + 0.063 * side, 0), 0.137, "hemp")
                y.rod((0, side * width * 0.53, 0), (-0.22, 0, min(top - z - height, 0.31 * width)), 0.028)
                y.rod((0, side * 0.535 * width, -h), (0, side * 0.53 * width, 0), 0.026)
                y.rod((0, side * 0.535 * width, -h), (-0.22, 0, -h - 0.53), 0.026)
            cross = y.put("帆桁", yard)
            if level == 6:

                @animate
                def stretch(t, cross=cross):
                    v = ease(t, at(11), 0.47)
                    cross.hide_render = v == 0
                    cross.scale.y = max(0.001, v)

        if level < 6:
            continue
        for s in (-1, 1):
            high = z + 0.636 * (top - z)
            for i in range(5):
                xx = x - 0.5 * i + 0.18
                yy = s * (breadth(xx) + 0.12)
                b.rod((xx, yy, 3 + sheer(xx)), (x, s * 0.15, high), 0.043)
                b.rod((xx, yy, 3 + sheer(xx)), (xx, yy, 3.34 + sheer(xx)), 0.093, "walnut")
            for i in range(1, 23):
                q = i / 25
                b.rod(
                    (
                        x - 1.82 * (1 - q),
                        s * ((breadth(x - 1.82) + 0.12) * (1 - q) + 0.15 * q),
                        high * q + (3 + sheer(x - 1.82)) * (1 - q),
                    ),
                    (
                        x + 0.18 * (1 - q),
                        s * ((breadth(x + 0.18) + 0.12) * (1 - q) + 0.15 * q),
                        high * q + (3 + sheer(x + 0.18)) * (1 - q),
                    ),
                    0.017,
                    "hemp",
                    n=4,
                )
            b.rod((x, 0, top - 0.47), (x - 2.43, s * breadth(x - 2.43), 3.37 + sheer(x - 2.43)), 0.032)
    if level >= 6:
        for dz in (0, 1.44):
            b.line(
                [
                    (-10.3, 0, 5.12),
                    (-7.29, 0, 15.35 - dz),
                    (-1.4, 0, 21.35 - dz),
                    (5.13, 0, 18.32 - dz),
                    (14.9, 0, 5.22),
                ],
                0.039,
            )
        standing = b.put("静索・縄ばしご", parent)
        if level == 6:

            @animate
            def tie(t):
                show(standing, ease(t, at(11) + 0.11, 0.58))

        # 船首三角帆
        p = K.empty((5.29, 0, 17.7), parent)
        p.rotation_euler.z = -pi / 2
        cloth(
            p,
            8.96,
            12.27,
            lambda t: ease(t, at(11) + 0.62, 0.79) if level == 6 else 1,
            lambda t: 0,
            tri=True,
        )


def skiff(parent, deploy):
    b = Parts()
    for s in (-1, 1):
        for j in range(6):
            rows = []
            for i in range(33):
                x = i / 16 - 1
                w = 0.73 * (1 - abs(x) ** 2.48) + 0.026
                rows.append(
                    [
                        (2.04 * x, s * (w * (0.34 + 0.66 * q**0.58) + r), -0.3 + 0.69 * q + 0.228 * x * x)
                        for q, r in ((j / 6, 0), (j / 6, 0.046), ((j + 1) / 6, 0.046), ((j + 1) / 6, 0))
                    ]
                )
            b.loft(rows, "walnut" if j == 5 else planks[j])
        b.rod((s * 2.04, 0, -0.11), (s * 2.04, 0, 0.69), 0.073, "walnut")
        b.rod((-0.12, s * 0.28, 0.47), (-0.55, s * 1.65, 0.018), 0.032, "sap")
        b.rod((-0.55, s * 1.65, 0.018), (-0.75, s * 2, -0.05), 0.077, "oak", 0.048)
    for x in (-1.1, -0.27, 0.65, 1.33):
        b.box((x, 0, 0.234), (0.32, 1.3 * (1 - abs(x / 2.04) ** 2.48), 0.078), "sap")
    # 水面より上に床板を渡し、波を受ける前は舟の中を乾いた状態に保つ。
    for j in range(24):
        rows = []
        for x in (j / 12 - 1, (j + 1) / 12 - 1):
            w = 0.73 * (1 - abs(x) ** 2.48) + 0.026
            q = (0.45 - 0.228 * x * x) / 0.69
            y = w * (0.34 + 0.66 * q**0.58) + 0.009
            rows.append([(2.04 * x, s * y, z) for s, z in ((-1, 0.1), (1, 0.1), (1, 0.15), (-1, 0.15))])
        b.loft(rows, "oak" if j % 2 else "walnut")
    b.box((0, 0, -0.15), (3.23, 0.59, 0.09), "dark")
    b.put("手こぎ舟", parent, bev=0.009)
    p = K.empty((0.46, 0, 0.18), parent)
    a = Parts()
    a.rod((0, 0, 0), (0, 0, 3.04), 0.056, "mast", 0.031)
    a.rod((0, 0, 2.88), (-1.68, 0, 0.46), 0.033, "mast")
    a.rod((0, 0, 2.88), (1.46, 0, 0.38), 0.016)
    a.put("小舟のマスト", p)
    canvas = K.empty((0, 0, 2.87), p)
    canvas.rotation_euler.z = pi / 2
    cloth(canvas, 1.68, 2.4, deploy, lambda t: 0, tri=True)

    @animate
    def hoist(t):
        p.scale.z = 0.0001 + 0.9999 * ease(t, 0.54, 0.48) if deploy(0) == 0 else 1
        canvas.scale.y = max(0.0001, deploy(t))
