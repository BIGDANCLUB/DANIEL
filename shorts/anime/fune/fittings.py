"""進水後の艤装と船倉。"""

import random
from math import cos, pi, sin, tau

import kit as K
import numpy as np
from kit import bpy
from PIL import Image, ImageDraw

from marine import Parts, Shader, animate, ease, instance, light, planks, show, surface
from ship import breadth, hullpoint


def oars(parent, t0):
    for s in (-1, 1):
        for i in range(4):
            b = Parts()
            b.rod((0, -1.12 * s, 0.93), (0, 3 * s, -2.67), 0.067, "sap")
            b.box((0, 3.34 * s, -2.97), (0.46, 1.57, 0.11), "plank", (-0.72 * s, 0, 0))
            o = b.put("櫂", parent, (-3.54 + 2 * i, 3.21 * s, 3.14), 0.012)

            @animate
            def row(t, o=o, s=s):
                o.rotation_euler = (s * (0.153 * sin(t * 7) - 0.09), 0, s * 0.47 * cos(7 * t))
                show(o, 1 - ease(t, t0 - 0.24, 0.38))


def rudder(parent, t0):
    b = Parts()
    for j in range(6):
        h = 4.48 - 0.19 * j
        b.box(
            (-0.125 - 0.34 * j, 0, 2.52 - 0.19 * j - h / 2), (0.354, 0.31, h), "mast" if j % 2 else "stave"
        )
    for j in range(3):
        z = 2.12 - j * 0.79
        length = 1.04 + 0.46 * j
        b.box((-0.5 * length, 0, z), (length, 0.39, 0.146), "iron")
        b.cone((0.04, 0, z - 0.17), 0.246, 0.246, 0.34, "bronze", 16)
        for i in range(3):
            b.rod((-0.24 - 0.33 * i, -0.22, z), (-0.24 - 0.33 * i, 0.22, z), 0.041, "gold")
    b.cone((0, 0, -1.81), 0.189, 0.189, 4.67, "dark", 18)
    o = b.put("舵", parent, (-10.42, 0, 0), 0.024)
    if t0 is not None:

        @animate
        def steer(t):
            v = ease(t, t0 - 0.12, 0.67)
            o.hide_render = v == 0
            o.location.x = -10.42 - 4.15 * (1 - v)
            o.location.z = 1.86 * (1 - v)
            o.rotation_euler.z = 0.8 * ease(t, t0 + 0.57, 0.83)
            parent.rotation_euler.z = -0.33 * ease(t, t0 + 0.65, 1.22)


def anchor(parent, t0):
    b = Parts()
    b.rod((5.67, -1.73, 3.79), (7.02, -3.42, 4.38), 0.145, "oak", n=8)
    b.rod((6.75, -3.33, 4.29), (7.15, -3.33, 4.29), 0.23, "iron", n=16)
    for x in (5.3, 6.58):
        b.box((x, -1.39, 3.75), (0.18, 0.29, 1.31), "mast")
    b.put("錨の吊り梁", parent)
    drum = Parts()
    drum.rod((-0.87, 0, 0), (0.87, 0, 0), 0.25, "oak", n=16)
    for i in range(12):
        x = -0.51 + i * 0.088
        drum.rod((x, 0, 0), (x + 0.085, 0, 0), 0.3, "hemp", n=18)
    for s in (-1, 1):
        drum.rod((s * 0.62, 0, 0), (s * 0.73, 0, 0), 0.41, "iron", n=16)
        for j in range(6):
            a = tau * j / 6
            drum.rod((s * 0.86, 0, 0), (s * 0.86, 0.64 * sin(a), 0.64 * cos(a)), 0.045, "sap")
    wheel = drum.put("巻き上げ機", parent, (5.94, -1.39, 4.02))
    b = Parts()
    b.rod((0, 0, 0), (0, 0, -1.94), 0.094, "iron", 0.14, 12)
    b.rod((-0.82, 0, -0.35), (0.82, 0, -0.35), 0.123, "walnut", n=8)
    for s in (-1, 1):
        b.rod((s * 0.61, 0, -0.35), (s * 0.75, 0, -0.35), 0.135, "bronze")
        b.line(
            [(0, 0, -1.94), (0.34 * s, 0, -1.89), (0.66 * s, 0, -1.72), (0.87 * s, 0, -1.41)],
            0.101,
            "iron",
            10,
        )
        b.loft(
            [
                [(s * x, y, z) for x, z in ((0.58, -1.46), (1.017, -1.59), (1.02, -0.98))]
                for y in (-0.1, 0.1)
            ],
            "iron",
        )
    b.hoop((0, 0, 0.123), 0.168, 0.05, "iron", "y")
    o = b.put("錨", parent, (7, -3.38, 3.96), 0.016)
    rope = Parts()
    rope.rod((0, 0, 0), (0, 0, -1), 0.061, "hemp")
    line = rope.put("錨索", parent, (7, -3.38, 4.29))
    line.scale.z = 0.23
    if t0 is None:
        return
    rng = random.Random(51)
    spray = Parts()
    for j in range(180):
        a = rng.random() * tau
        r = rng.uniform(0.34, 1.1)
        x, y = r * cos(a), r * sin(a)
        z = rng.uniform(0.1, 1.65) * (1.43 - r)
        spray.rod((x, y, z), (x * 1.08, y * 1.08, z + 0.15), rng.uniform(0.014, 0.053), "foam", 0.008)
    drops = spray.put("水しぶき", None, (7, -3.38, 0))

    @animate
    def drop(t):
        v = min(1, max(0, (t - t0 - 0.21) / 0.95))
        wheel.rotation_euler.x = 21 * v * v
        o.location.z = 3.96 - 6.51 * v * v
        o.rotation_euler.y = 0.058 * sin(t * 14)
        line.scale.z = 4.19 - o.location.z
        f = ease(t, t0 + 0.73, 0.74)
        drops.hide_render = f <= 0 or f >= 1
        drops.scale = (0.7 + 1.6 * f, 0.7 + 1.6 * f, max(0.001, sin(pi * f) ** 0.64))


def nest(parent, t0):
    b = Parts()
    b.cone((0, 0, -0.36), 0.53, 1.16, 0.41, "stave", 24)
    b.cone((0, 0, 0), 1.22, 1.22, 0.115, "walnut", 24)
    for j in range(24):
        a = tau * j / 24
        b.box(
            (1.104 * cos(a), 1.104 * sin(a), 0.44),
            (0.103, 0.277, 0.716),
            "mast" if j % 3 else "stave",
            (0, 0.143, a),
        )
        if j % 3 == 0:
            b.rod((1.05 * cos(a), 1.05 * sin(a), 0), (1.19 * cos(a), 1.19 * sin(a), 1.26), 0.057, "dark")
    for z, r, m in (
        (0.16, 1.14, "iron"),
        (0.72, 1.207, "iron"),
        (0.842, 1.2, "sap"),
        (1.26, 1.21, "plank"),
    ):
        b.hoop((0, 0, z), r, 0.056, m)
    o = b.put("見張り台", parent, (-1.4, 0, 17.15), 0.012)
    if t0 is not None:

        @animate
        def mount(t):
            v = ease(t, t0 + 0.08, 0.69)
            show(o, v)
            o.location.z = 15.05 + 2.1 * v


def hold(parent, t0):
    b = Parts()
    rng = random.Random(31)
    b.box((0, 0, -0.21), (18, 6, 0.12), "dark")
    b.box((7.91, 0, 1.45), (0.16, 6, 3.1), "dark")
    for j in range(21):
        b.box((0, j * 0.296 - 2.96, -0.103), (18, 0.289, 0.192), rng.choice(planks))
    for i in range(13):
        z = i * 0.237 + 0.1
        for s in (-1, 1):
            y = s * (3.01 - 0.092 * (z - 1.7) ** 2)
            b.box((0, y, z), (18, 0.23, 0.229), rng.choice(planks))
        b.box((7.7, 0, z), (0.2, 6.1, 0.228), rng.choice(planks))
    for i in range(10):
        x = i * 1.54 - 6.37
        b.box((x, 0, 2.87), (0.246, 6, 0.3), "walnut")
        for s in (-1, 1):
            pts = [(x, s * (2.76 - 0.092 * (z - 1.7) ** 2), z) for z in (0, 0.5, 1, 1.65, 2.27, 2.95)]
            b.line(pts, 0.161, "dark", 8)
            b.rod((x, 2.7 * s, 1.91), (x, 1.68 * s, 2.91), 0.128, "walnut")
    for j in range(21):
        y = j * 0.3 - 3
        if abs(y) < 1.3:
            b.box((-4.81, y, 3.11), (7.37, 0.29, 0.18), "dark")
            b.box((5.1, y, 3.11), (7.8, 0.29, 0.18), "dark")
        else:
            b.box((0, y, 3.11), (18, 0.29, 0.18), "walnut")
    for i in range(9):
        b.box((-1.17 + 0.286 * i, 0, 3.07), (0.092, 3, 0.13), "walnut")
    b.put("船倉の梁と板壁", parent, bev=0.018)
    for x in (-1.4, 4.4):
        for s in (-1, 1):
            b = Parts()
            b.cone((x, s * 1.96, 0), 0.154, 0.131, 2.94, "mast", 12)
            for z in (0.16, 2.45):
                b.cone((x, s * 1.96, z), 0.18, 0.18, 0.118, "iron", 12)
            b.put("船倉の柱", parent)
    light((-0.1, 0, 2.72), 468, (1, 0.71, 0.4), 0.97)
    light((5.4, -1.5, 1.99), 121, (1, 0.44, 0.137), 0.45)
    light((-3, 0.93, 1.9), 101, (1, 0.57, 0.24), 0.8)
    b = Parts()
    for i in range(18):
        rows = []
        for k in range(9):
            z = k / 8 * 1.08
            r = 0.353 + 0.088 * sin(pi * k / 8)
            rows.append(
                [
                    (q * cos(a), q * sin(a), z)
                    for a, q in (
                        (tau * i / 18, r - 0.053),
                        (tau * i / 18, r),
                        (tau * (i + 0.98) / 18, r),
                        (tau * (i + 0.98) / 18, r - 0.053),
                    )
                ]
            )
        b.loft(rows, rng.choice(["mast", "stave", "sap", "stave"]))
    for z in (0.061, 0.238, 0.82, 1.0):
        r = 0.379 + 0.088 * sin(pi * z / 1.08)
        b.cone((0, 0, z - 0.036), r, r, 0.072, "iron", 36)
        for i in range(10):
            a = tau * i / 10
            b.rod(
                (r * cos(a), r * sin(a), z),
                ((r + 0.011) * cos(a), (r + 0.011) * sin(a), z),
                0.016,
                "bronze",
            )
    b.cone((0, 0, 1.01), 0.33, 0.33, 0.032, "oak", 24)
    for i in range(-2, 3):
        b.box((0, 0.113 * i, 1.046), (2 * (0.104 - (0.113 * i) ** 2) ** 0.5, 0.005, 0.004), "dark")
    b.cone((0.19, 0.056, 1.04), 0.041, 0.041, 0.024, "sap", 12)
    barrel = b.mesh("樽")
    for j in range(7):
        for k in range(4):
            x, y = 4.67 - 0.953 * j, (k - 1.5) * 0.969
            if j > 4 and k in (1, 2):
                continue
            for tier in range(2 if j < 3 and k != 2 else 1):
                o = instance(barrel, (x, y, 1.083 * tier), rng.random() * tau, root=parent)

                @animate
                def stack(t, o=o, j=j, k=k, tier=tier):
                    v = ease(t, t0 - 0.21 + j * 0.16 + 0.055 * k + 0.17 * tier, 0.32)
                    o.hide_render = v == 0
                    o.location.z = 1.083 * tier + 1.12 * (1 - v)
                    o.rotation_euler.y = 0.64 * (1 - v)
                    o.scale = (max(v, 0.001) ** 0.49,) * 3


def ports(parent, t0):
    # 舷側の外観だけ。煙は画面に投影した位置で合成する。
    for s in (-1, 1):
        for j in range(7):
            x = -6.7 + 2.08 * j
            point = hullpoint(x, s, 0.674, 0.21)
            angle = np.arctan2(s * (breadth(x + 0.01) - breadth(x - 0.01)), 0.02)
            p = K.empty(point, parent)
            p.rotation_euler.z = angle
            a = Parts()
            a.box((0, 0, 0), (1.26, 0.22, 1.19), "dark")
            a.box((0, s * 0.12, 0), (1.08, 0.08, 1.02), "shadow")
            for side in (-1, 1):
                a.box((side * 0.59, s * 0.122, 0), (0.105, 0.116, 1.17), "walnut")
                a.box((0, s * 0.122, side * 0.554), (1.26, 0.12, 0.086), "bronze")
            a.put("舷窓", p, bev=0.019)
            h = Parts()
            for k in range(4):
                h.box((0, 0, -0.14 - 0.28 * k), (1.21, 0.112, 0.272), "oak")
            for side in (-1, 1):
                h.box((side * 0.39, 0.063 * s, -0.41), (0.089, 0.04, 0.82), "iron")
            lid = h.put("窓蓋", p, (0, 0.233 * s, 0.57), 0.014)
            tube = Parts()
            tube.rod((0, 0, 0), (0, s * 0.98, 0), 0.301, "iron", 0.231, 20)
            tube.rod((0, s * 0.87, 0), (0, s * 1.02, 0), 0.274, "iron", n=20)
            tube.rod((0, s * 1.02, 0), (0, s * 1.027, 0), 0.193, "shadow", n=20)
            o = tube.put("舷側の大砲", p, bev=0.012)
            if t0 is None:
                lid.rotation_euler.x = -s * 1.97
            else:

                @animate
                def open_port(t, p=p, lid=lid, o=o, s=s, j=j):
                    v = t0 - 0.14 + 0.072 * j
                    show(p, ease(t, v - 0.17, 0.18))
                    lid.rotation_euler.x = -s * 1.97 * ease(t, v, 0.33)
                    o.scale.y = 0.05 + 0.95 * ease(t, v + 0.17, 0.36)


def lamp(parent, t0):
    b = Parts()
    b.rod((-10.37, 0, 4.55), (-10.66, 0, 6.16), 0.103, "dark")
    b.rod((-10.66, 0, 6.16), (-11.78, 0, 6.16), 0.094, "iron")
    b.rod((-10.61, 0, 5.5), (-11.47, 0, 6.16), 0.057, "bronze")
    b.put("灯架", parent)
    glass = K.mat("lamp", (0.94, 0.43, 0.091), 0.23, emit=(1, 0.45, 0.097), emit_strength=1.45)
    power = glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    b = Parts()
    b.hoop((0, 0, -0.19), 0.176, 0.042, "bronze", "x")
    b.cone((0, 0, -1.79), 0.41, 0.554, 1.06, glass)
    for i in range(8):
        a = i * tau / 8
        b.rod(
            (0.426 * sin(a), 0.426 * cos(a), -1.82), (0.57 * sin(a), 0.57 * cos(a), -0.68), 0.042, "bronze"
        )
    for z, r in ((-1.87, 0.495), (-1.71, 0.466), (-1.31, 0.52), (-0.733, 0.612), (-0.64, 0.645)):
        b.cone((0, 0, z), r, r, 0.069, "gold")
    b.cone((0, 0, -0.63), 0.66, 0.118, 0.346, "bronze")
    b.cone((0, 0, -2.143), 0.097, 0.475, 0.285, "bronze")
    b.cone((0, 0, -2.23), 0.089, 0.089, 0.16, "gold")
    o = b.put("船尾灯", parent, (-11.69, 0, 6.13), 0.013)
    lit = light((0.76, -0.49, -1.22), 0, (1, 0.36, 0.055), 0.52, o)

    @animate
    def ignite(t):
        f = ease(t, t0 + 0.76, 0.24) if t0 is not None else 0.094
        o.rotation_euler.x = 0.106 * sin(t * 3.25)
        if t0 is not None:
            show(o, ease(t, t0 + 0.07, 0.63))
        power.default_value = f * (8.6 + 0.51 * sin(11 * t))
        lit.energy = f * (857 + 42 * sin(14 * t))


def dolphin(parent, t0):
    # 船首材から海面を蹴って跳ねるイルカ。彫刻の背と腹を別の金属色に。
    a = K.empty((10.19, 0, 2.33), parent)
    b = Parts()
    profile = [
        (-0.25, -0.42, 0.088, 0.094),
        (0.14, -0.21, 0.153, 0.157),
        (0.46, 0.116, 0.21, 0.214),
        (0.88, 0.49, 0.31, 0.307),
        (1.25, 0.76, 0.4, 0.427),
        (1.74, 0.922, 0.453, 0.506),
        (2.16, 0.98, 0.436, 0.46),
        (2.45, 0.923, 0.31, 0.336),
        (2.62, 0.82, 0.197, 0.149),
        (2.97, 0.817, 0.136, 0.104),
        (3.114, 0.866, 0.052, 0.054),
        (3.137, 0.879, 0.02, 0.02),
    ]
    rows = [
        [(x, r * cos(i * tau / 24), z + h * sin(i * tau / 24)) for i in range(24)] for x, z, r, h in profile
    ]
    b.loft(rows, "gold")
    for s in (-1, 1):

        def fin(points, s=s):
            b.loft([[(x, s * y, z + d) for x, y, z in points] for d in (-0.056, 0.056)], "bronze")

        fin(
            [
                (0.21, 0, -0.23),
                (-0.13, 0.23, -0.53),
                (-0.45, 0.73, -0.63),
                (0.15, 0.56, -0.33),
                (0.35, 0.27, -0.21),
            ]
        )
        fin([(1.89, 0.27, 0.77), (1.14, 1.17, 0.045), (1.5, 0.43, 0.38), (1.64, 0.22, 0.74)])
        b.rod((2.34, 0.33 * s, 1.012), (2.34, 0.396 * s, 1.012), 0.086, "dark", 0.064, 16)
        b.line(
            [
                (2.45, s * 0.26, 0.792),
                (2.61, s * 0.194, 0.78),
                (2.92, s * 0.14, 0.8),
                (3.096, s * 0.053, 0.855),
            ],
            0.017,
            "dark",
        )
    b.loft(
        [
            [(x, y, z) for x, z in ((0.94, 0.77), (0.88, 1.52), (0.685, 1.82), (1.18, 1.65), (1.59, 1.24))]
            for y in (-0.065, 0.065)
        ],
        "bronze",
    )
    b.put("イルカの船首像", a, bev=0.029)
    if t0 is not None:

        @animate
        def attach(t):
            v = ease(t, t0, 0.78)
            show(a, ease(t, t0, 0.29))
            a.location.x = 10.19 + 2.45 * (1 - v)
            a.location.z = 2.33 - 0.62 * (1 - v)
            a.rotation_euler.y = 0.52 * (1 - v)


def jolly_roger():
    # 自作の二値図案を布のUVに固定。
    img = Image.new("RGBA", (768, 512), (28, 26, 29, 255))
    d = ImageDraw.Draw(img)
    bone = (250, 243, 222, 255)
    ink = (20, 19, 20, 255)
    for s in (-1, 1):
        d.line((214, 372 - s * 72, 554, 372 + s * 72), bone, 27)
        for q in (-1, 1):
            x, y = 384 + q * 170, 372 + q * s * 72
            for a in (-1, 1):
                u, v = x - 6 * a * s, y + 14 * a
                d.ellipse((u - 19, v - 19, u + 19, v + 19), bone)
    d.ellipse((257, 44, 511, 247), bone)
    d.rounded_rectangle((274, 147, 494, 245), 31, bone)
    d.rounded_rectangle((319, 205, 449, 296), 19, bone)
    for x in range(339, 449, 22):
        d.line((x, 259, x, 302), ink, 6)
    for x in (327, 441):
        d.ellipse((x - 37, 126, x + 37, 200), ink)
    d.polygon([(384, 183), (363, 226), (384, 219), (405, 226)], ink)
    image = bpy.data.images.new("どくろと交差した骨", width=768, height=512)
    image.pixels.foreach_set((np.asarray(img, dtype="f")[::-1] / 255).ravel())
    image.update()
    m = K.mat("black flag", (0.01, 0.009, 0.012))
    s = Shader(m)
    s.link(s.node("TexImage", image=image).outputs[0], s.bs.inputs[0])
    return m


def flag(parent, at):
    b = Parts()
    b.cone((-1.4, 0, 21.5), 0.104, 0.067, 3.54, "mast", 16)
    b.cone((-1.4, 0, 25.04), 0.13, 0.067, 0.165, "gold", 16)
    b.rod((-1.52, 0, 24.88), (-1.52, 0, 17.24), 0.021, "hemp")
    b.put("旗竿", parent)
    u, v = np.meshgrid(np.linspace(0, 1, 61), np.linspace(0, 1, 41))

    def coords(t):
        phase = 10 * u - 6.3 * t - 1.9 * v
        return np.stack(
            (
                -4.36 * u + 0.1 * u * np.cos(phase),
                -1.28 * u + u**0.69 * (0.35 * np.sin(phase) + 0.092 * np.sin(phase * 2 + 3.6 * v)),
                -2.85 * v
                + u * (0.186 * np.cos(phase) + 0.122 * np.sin(16 * u - 7 * t))
                - 0.226 * np.sin(pi * u),
            ),
            axis=-1,
        )

    o = surface(parent, "海賊旗", 61, 41, jolly_roger(), coords)
    uv = o.data.uv_layers.new()
    ids = np.empty(len(o.data.loops), np.int32)
    o.data.loops.foreach_get("vertex_index", ids)
    uv.data.foreach_set("uv", np.stack((1 - u, 1 - v), axis=-1).reshape(-1, 2)[ids].astype("f").ravel())

    @animate
    def raise_flag(t):
        f = ease(t, at(28) + 0.61, 1.27)
        o.location = (-1.53, 0, 19.05 + 5.86 * f)
        o.scale.x = 0.01 + 0.99 * ease(t, at(28) + 0.73, 0.99)
        o.hide_render = f == 0


def fleet(t0=None, position=None):
    """遠景は帆の曲面と甲板の段差を残した軽量な共通メッシュ。"""
    b = Parts()
    for s in (-1, 1):
        for j in range(6):
            b.loft(
                [
                    [hullpoint(x, s, q, r) for q, r in ((lo, -0.15), (lo, 0.08), (hi, 0.08), (hi, -0.15))]
                    for x in np.linspace(-10, 10, 25)
                    for lo, hi in [(j / 6, (j + 1) / 6)]
                ],
                "sap" if j == 4 else "navy",
            )
        for i in range(-7, 7):
            b.box(hullpoint(i, s, 0.76, 0.13), (0.55, 0.17, 0.45), "shadow")
        b.rod((9.5, 0, 3.49), (14.6, 0, 5.2), 0.14, "dark")
    for j, (x, top, w) in enumerate([(-6.9, 17, 7), (-1, 22, 11.6), (5, 19, 9.8)]):
        b.rod((x, 0, 2), (x, 0, top + 0.57), 0.17, "dark")
        for side in (-1, 1):
            b.rod((x, 0, top), (x - 2, 2.66 * side, 3), 0.063)
        for k in range(3):
            z = top - (top - 4) * k / 3 - 0.59
            a = w * (0.345 + 0.096 * k)
            h = (top - 4) * 0.296
            b.rod((x, -a - 0.35, z), (x, a + 0.35, z), 0.115, "dark")
            for row in range(6):
                b.add(
                    [
                        (
                            x + 0.21 + h * 0.219 * sin(pi * v) * (1 - 0.54 * u * u),
                            a * u * (1 + 0.071 * v),
                            z - v * h + 0.14 * v * (1 - u * u),
                        )
                        for v in (row / 6, (row + 1) / 6)
                        for u in np.linspace(-1, 1, 11)
                    ],
                    [(i, i + 1, i + 12, i + 11) for i in range(10)],
                    "white",
                )
        b.add([(x, 0, top + 0.52), (x, 0, top - 0.43), (x - 2.16, 1, top - 0.26)], [(0, 1, 2)], "stripe")
    b.line([(-10, 0, 5), (-6.9, 0, 17), (-1, 0, 22), (5, 0, 19), (14.6, 0, 5.2)], 0.068)
    mesh = b.mesh("白帆の艦隊")
    if position is not None:
        return instance(mesh, position, -0.46)
    for i, (x, y) in enumerate(((0, 0), (-17, 22), (19, 29), (-36, 58), (39, 61), (-9, 86), (11, 107))):
        o = instance(mesh, (x, y, 0), -1.22 if x <= 0 else -1.91)

        @animate
        def approach(t, o=o, x=x, y=y, i=i):
            v = ease(t, t0 - 0.18, 3.41)
            o.location = (
                x * (1.31 - 0.31 * v),
                y + 265 - 185 * v,
                0.23 * sin(3 * t + i) - 22.5 * (1 - ease(t, t0 - 0.45, 0.94 + i * 0.12)),
            )
            o.rotation_euler.x = 0.047 * cos(t * 2 + i)


def smoke(path, sc, root, age):
    """風で流れる薄い煙。影や飛翔物は作らない。"""
    if age <= 0:
        return
    import cv2

    img = cv2.imread(path)
    h, w = img.shape[:2]
    proj = (
        sc.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=w, y=h)
        @ sc.camera.matrix_world.inverted()
        @ root.matrix_world
    )
    rng = np.random.default_rng(72)
    cloud = np.zeros((h, w), np.float32)
    for j in range(7):
        v = max(0, age - j * 0.021)
        if v <= 0:
            continue
        x = -6.7 + 2.08 * j
        a, b, c = hullpoint(x, -1, 0.674, 1.13)
        for i in range(14):
            dx, dy, dz = rng.normal(size=3)
            point = proj @ K.Vector((a + v * (dx - 1.06), b - v * (dy + 2.34), c + v * (dz + 1.12), 1))
            if point.w <= 0:
                continue
            u0 = w * (1 + point.x / point.w) * 0.5
            v0 = h * (1 - point.y / point.w) * 0.5
            r = h * (0.117 + v * rng.uniform(0.42, 1.24)) / point.w
            cv2.circle(cloud, (round(u0), round(v0)), max(1, round(r)), rng.uniform(0.33, 0.88), -1)
    cloud = cv2.GaussianBlur(cloud, (0, 0), h * 0.012)
    noise = cv2.resize(rng.random((25, 15)).astype("f"), (w, h), interpolation=cv2.INTER_CUBIC)
    alpha = np.clip(cloud * (0.61 + noise) * min(1, age * 7) * (1 - ease(age, 0.34, 0.77)), 0, 0.87)[
        :, :, None
    ]
    result = img * (1 - alpha) + np.array([229, 236, 237]) * alpha
    if not cv2.imwrite(path, result.astype("uint8")):
        raise OSError(path)
