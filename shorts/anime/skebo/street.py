"""舗装面、沿道の植え込み、足元だけの人物。道路を移動して車体を追撮。"""

import random
from math import cos, pi, sin, tau

import bench
import stage as S
from bench import ball, box, cyl, ring, wire
from kit import bpy, empty

from skateboard import SIDES, group


def street(length, rough=None, night=False):
    bench.palette()
    world = bpy.data.worlds.new("evening" if night else "morning")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*S.rgb("253c70" if night else "c3ddff"), 1)
    bg.inputs[1].default_value = 0.35 if night else 0.83
    bpy.context.scene.world = world
    if night:
        bench.light((-4, 6, 8), (0, 0, 0), 8, 1150, (0.22, 0.51, 1))
        bench.light((5, -7, 6), (0, 0, 0), 4, 390, (0.43, 0.62, 1))
        bench.light((-9, 0, 7), (-4, 0, 0), 5, 430, (1, 0.4, 0.1))
    else:
        S.light((-7, 5, 9), (0, 0, 0), 5.7, "ffe1b0", 4, "SUN")
        bench.light((4, -8, 9), (0, 0, 0), 9, 2020, (0.86, 0.925, 1))
        bench.light((-6, -7, 2.46), (0, 0, 1), 6, 930, (1, 0.94, 0.87))
    p = empty()
    rand = random.Random(529)
    if rough:
        # 路面と車輪に共通の高さ関数
        S.grid(
            p,
            [
                [(x, y, rough(x)) for y in (45, -64)]
                for x in (i * 0.08 for i in range(-500, int((length + 55) / 0.08)))
            ],
            "stone",
        )
    else:
        box(p, (length / 2, 0, -0.52), (length + 260, 64, 1.04), "pave")
    detail = S.Batch()
    for i in range(-9, int(length // 9) + 12):
        x = i * 9
        for side in SIDES:
            if not rough:
                detail.box((x, side * 4.14, 0.006), (5.61, 0.23, 0.012), "cotton")
                detail.box((x, side * 7.5, 0.004), (9, 0.126, 0.008), "cream")
            if side < 0:
                continue
            # 花壇の縁石と反射板
            for j in range(3):
                detail.box((x + 3 * j, side * 8.1, 0.24), (2.955, 1.06, 0.77), "concrete")
            detail.box((x, side * 8.1, 0.67), (1.2, 0.28, 0.11), "orange" if not night else "lamp")
            detail.box((x, side * 12.96, 0.07), (9, 9, 0.93), "ash")
            detail.box((x, side * 11.24, 1.71), (9, 2.4, 2.47), "pine")
            for j in range(5):
                center = (x + j * 1.87, side * 11, rand.uniform(1.8, 2.44))
                ball(
                    p,
                    center,
                    (1.6, 1.52, rand.uniform(1.03, 1.83)),
                    rand.choice(["pine", "495a30", "moss", "5a7335"]),
                    n=12,
                )
                for _ in range(26):
                    cx, cy, cz = center
                    detail.cone(
                        (
                            cx + rand.uniform(-0.96, 0.96),
                            cy + rand.uniform(-1.76, -1.33),
                            cz + rand.uniform(-1.36, 1.23),
                        ),
                        0.24,
                        0.15,
                        rand.uniform(0.23, 0.55),
                        rand.choice(["pine", "495a30", "637837", "5a7335"]),
                        6,
                    )
            if not i % 3:
                detail.cone((x, side * 9.36, 0), 0.19, 0.116, 12, "graphite")
                detail.box((x, side * 9.36, 12), (1.03, 0.87, 1.67), "lamp" if night else "cotton")
                detail.box((x, side * 9.36, 12.91), (1.29, 1.21, 0.18), "graphite")
            # 街路樹と窓明かり
            detail.cone((x + 3, side * 13, 0), 0.78, 0.39, 13, "walnut")
            ball(p, (x + 3, side * 13, 14), (6, 6, 7), rand.choice(["pine", "496232", "moss"]), n=10)
            detail.box((x, side * 22, 11), (9, 7, rand.uniform(17, 37)), "navy" if night else "plaster")
            for j in range(8):
                detail.box(
                    (x + j % 2 * 4, side * 18.37, 4 + j // 2 * 5),
                    (2.55, 0.14, 2.87),
                    "lamp" if night and rand.random() < 0.6 else "glass",
                )
            for j in range(14):
                px, py = x + rand.random() * 9, side * rand.uniform(2.22, 7.8)
                z = rough(px) if rough else 0.0
                detail.box(
                    (px, py, z + 0.016),
                    (0.174, 0.063, 0.023),
                    rand.choice(["oak", "sand", "moss", "ash"]),
                    (0, 0.14, rand.uniform(0, pi)),
                )
        if rough:
            for j in range(16):
                px, py = x + rand.random() * 9, rand.uniform(-5, 5)
                ball(p, (px, py, rough(px)), (0.224, 0.13, 0.127), rand.choice(["ash", "clay", "sand"]), n=10)
    detail.build("avenue", p)
    return p


def sneaker(standing=False):
    """靴の原点は足首の真下。靴底から布のアッパーまで、つま先を +X に。"""
    p = empty()
    # 断面の幅と甲の高さをかかとからつま先に沿って変える
    profile = [
        (-1.03, 0.03, 0.72),
        (-0.97, 0.39, 1.14),
        (-0.77, 0.52, 1.33),
        (-0.33, 0.565, 1.22),
        (0.06, 0.551, 1.19),
        (0.62, 0.566, 1.03),
        (1.23, 0.65, 0.764),
        (1.7, 0.638, 0.627),
        (1.99, 0.512, 0.572),
        (2.19, 0.317, 0.538),
        (2.26, 0.018, 0.45),
    ]
    for z, h, f, m in [
        (0, 0.125, 1.06, "leather"),
        (0.095, 0.249, 1.09, "cotton"),
        (0.276, 0.045, 1.095, "orange"),
        (0.32, 0.08, 1.066, "cotton"),
        (0.378, None, 1, "navy"),
    ]:
        rows = []
        for x, w, t in profile:
            row = []
            for j in range(24):
                a = tau * j / 24
                height = h if h else t - z
                zz = z + height * (
                    0.5 + 0.5 * sin(a) ** 3
                    if not h
                    else 0.5 + 0.5 * pow(abs(sin(a)), 0.33) * (1 if j < 12 else -1)
                )
                row.append((x, f * w * cos(a), zz + 0.134 * max(0, x - 1.39) ** 2))
            rows.append(row)
        S.grid(p, rows, m, True, 1)
    for side in SIDES:
        wire(
            p,
            [
                (-0.86, 0.4 * side, 0.75),
                (-0.44, 0.554 * side, 0.59),
                (0.27, 0.564 * side, 0.543),
                (0.79, 0.593 * side, 0.76),
            ],
            0.079,
            "orange",
        )
        wire(
            p,
            [(-0.86, 0.42 * side, 0.83), (-0.44, 0.535 * side, 0.721), (0.27, 0.54 * side, 0.65)],
            0.014,
            "cream",
        )
    for i in range(5):
        x = 0.226 + i * 0.223
        z = 1.129 - i * 0.088
        wire(
            p,
            [
                (x - 0.1, -0.38, z - 0.131),
                (x, -0.25, z - 0.031),
                (x + 0.063, 0.09, z + 0.008),
                (x + 0.132, 0.386, z - 0.124),
            ],
            0.048,
            "cotton",
        )
    cyl(p, (-0.205, 0, 1), 0.429, 1.96, "cotton")
    ring(p, (-0.205, 0, 1.99), 0.437, 0.058, "orange")
    ring(p, (-0.205, 0, 2.17), 0.437, 0.042, "navy")
    S.loft(
        p,
        [
            (2.38, 0.52, 0.53, -0.2, 0),
            (2.45, 0.56, 0.56, -0.2, 0),
            (2.58, 0.59, 0.58, -0.19, 0),
            (2.87, 0.64, 0.67, -0.2, 0),
            (3.12, 0.79, 0.713, -0.246, 0),
            (3.26, 0.68, 0.7, -0.18, 0),
            (3.74, 0.78, 0.767, -0.15, 0),
            (6, 0.89, 0.913, -0.1, 0),
            (10, 1.06, 1, 0, 0),
            (12.4 if standing else 18, 1.22, 1, 0, 0),
        ],
        "vest",
        0.027,
    )
    for z in (2.51, 2.61):
        ring(p, (-0.2, 0, z), 0.56, 0.023, "thread")
    return p


def carrying(root):
    # 板を脇に下げる。斜めに曲げた四指がデッキの縁をつかむ。
    for x in SIDES:
        shoe = sneaker(standing=True)
        shoe.location = (1.62 * x + 0.43, 2.42 + 0.245 * x, 0.0)
        shoe.rotation_euler.z = -1.42 + x * 0.31
    # 腰から下が画面上端にかかる。奥の脚と同じ布でつなぐ。
    S.loft(
        None,
        [
            (10.83, 2.36, 1.67, 0.59, 2.52),
            (11.37, 2.94, 1.99, 0.59, 2.52),
            (13.13, 2.99, 1.61, 0.59, 2.52),
            (20, 3.24, 1.72, 0.55, 2.52),
        ],
        "vest",
        0.021,
    )
    S.loft(
        None,
        [
            (11.84, 3.21, 2.23, 0.6, 2.47),
            (12.13, 3.25, 2.26, 0.6, 2.47),
            (12.78, 3.14, 2.13, 0.6, 2.47),
            (14.28, 3.47, 2.07, 0.63, 2.42),
            (17, 3.27, 1.94, 0.57, 2.32),
            (24, 3.46, 2.14, 0.59, 2.28),
        ],
        "orange",
        0.015,
    )
    hand = group(root, (0.81, -1.48, 0), (pi / 2, 0, 0))
    skin = "d39064"
    ball(hand, (0, 0.28, 0.473), (1.03, 0.42, 0.843), skin)
    for i in range(4):
        x = (i - 1.5) * 0.437
        finger = group(hand, (x, 0, 0), (0, 0.05 * x, 0))
        length = [0.56, 0.731, 0.665, 0.485][i]
        S.loft(
            finger,
            [
                (-length, 0.03, 0.03, 0, -0.173),
                (-length + 0.073, 0.159, 0.148, 0, -0.17),
                (-0.18, 0.192, 0.176, 0, -0.21),
                (0.138, 0.21, 0.24, 0, -0.18),
                (0.38, 0.218, 0.226, 0, -0.049),
                (0.574, 0.224, 0.226, 0, 0.226),
            ],
            skin,
        )
    ball(hand, (-0.89, 0.456, 0.029), (0.25, 0.27, 0.73), skin, (0, 0.41, 0))
    S.loft(
        hand,
        [
            (0.77, 0.67, 0.54, 0, 0.34),
            (0.82, 0.736, 0.58, 0, 0.35),
            (1.38, 0.76, 0.63, 0, 0.36),
            (1.47, 0.952, 0.8, 0, 0.39),
            (1.83, 1.07, 0.93, 0.037, 0.52),
            (2.28, 0.93, 0.91, 0.17, 0.52),
            (6.4, 1.36, 1.12, 0.34, 0.88),
            (15, 1.6, 1.22, 0.44, 1.82),
        ],
        "orange",
        0.023,
    )
