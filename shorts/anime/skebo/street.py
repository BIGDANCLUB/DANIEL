"""舗装面、沿道の植え込み、歩行・滑走する子ども。"""

import random
from math import cos, pi, sin, tau

import bench
import stage as S
from bench import ball, box, cyl, ring, wire
from kit import bpy, empty, smooth
from mathutils import Vector

from skateboard import HEIGHT, SIDES, SOLAR_TOP, group


def street(length, rough=None, night=False, both_sides=False):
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
    roadside = group(p) if both_sides else p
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
                    roadside,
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
            ball(roadside, (x + 3, side * 13, 14), (6, 6, 7), rand.choice(["pine", "496232", "moss"]), n=10)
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
    detail.build("avenue", roadside)
    if both_sides:
        # 奥まで映るカットだけ、同じ植え込み・建物・路面標示を対向側にも並べる。
        opposite = group(p, (4.5, -21, 0))
        opposite.scale.y = -1
        for obj in roadside.children:
            other = obj.copy()
            bpy.context.collection.objects.link(other)
            other.parent = opposite
    return p


def sneaker(standing=False, shoe_only=False):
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
    if shoe_only:
        return p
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


def jacket(parent):
    """腰を原点にして前傾させる。フードは背中に下ろし、頭は進行方向を向く。"""
    body = group(parent)
    S.loft(
        body,
        [
            (-0.48, 1.69, 1.96),
            (-0.44, 1.72, 1.99),
            (0.2, 1.7, 2.01),
            (0.45, 1.55, 2.06),
            (1.1, 1.56, 2.09),
            (2.7, 1.37, 1.92),
            (4.6, 1.36, 2.13),
            (5.08, 1.17, 2.06),
            (5.52, 0.91, 1.31),
            (5.56, 0.8, 0.84),
        ],
        "orange",
        0.018,
    )
    S.loft(body, [(-0.51, 1.67, 1.92), (-0.4, 1.75, 2.03), (0.02, 1.74, 2.04)], "cd4e17")
    ball(body, (-1.23, 0, 4.38), (0.79, 1.65, 1.52), "e95b1b", (0, 0.36, 0))
    ball(body, (-0.75, 0, 5.33), (1.28, 1.69, 0.77), "orange")
    wire(body, [(-1.91, 0, 4.91), (-2.03, 0, 4.42), (-1.96, 0, 3.87), (-1.69, 0, 3.27)], 0.035, "cd4e17")
    cyl(body, (0, 0, 5.16), 0.77, 1.65, "d39064")
    head = group(body, (0.08, 0, 6.09))
    ball(head, (0.05, 0, 1.2), (1.64, 1.58, 1.65), "hair")
    for side in SIDES:
        ball(head, (0.08, side * 1.51, 0.77), (0.32, 0.24, 0.44), "d39064")
    # 無地のスケート用ヘルメット。後頭部側に通気孔と縁ゴム。
    S.loft(
        head,
        [
            (0.98, 1.82, 1.72),
            (1.07, 1.94, 1.83),
            (1.76, 2, 1.88),
            (2.59, 1.83, 1.74),
            (3.26, 1.32, 1.27),
            (3.55, 0.61, 0.59),
            (3.59, 0, 0),
        ],
        "cotton",
    )
    S.loft(head, [(0.89, 1.79, 1.69), (0.95, 1.88, 1.78), (1.11, 1.92, 1.82)], "navy")
    for a in (-0.81, -0.32, 0.32, 0.81):
        ball(head, (-1.93 * cos(a), 1.84 * sin(a), 1.88), (0.075, 0.17, 0.38), "navy", (0, 0.09, -a))
    return body, head


def limb(parent, profile, material):
    # ローカル +Z に布地を作り、毎コマ両端を関節につなぐ。
    bone = group(parent)
    S.loft(bone, [(z, r, r) for z, r in profile], material, 0.019, n=16)
    return bone


def connect(bone, a, b):
    bone.location = a
    bone.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    bone.scale.z = (b - a).length


def rider(root):
    # 足は板の座標系で固定し、足首と股関節から膝の曲げ位置を逆算する。
    front = sneaker(shoe_only=True)
    rear = sneaker(shoe_only=True)
    front.parent = rear.parent = root
    front.location = (2.53, 0.33, SOLAR_TOP)
    front.rotation_euler.z = -0.74

    hips = group(root)
    ball(hips, (0, 0, 0), (1.13, 1.81, 1.04), "vest")
    body, head = jacket(hips)
    legs, arms = {}, {}
    for side in SIDES:
        thigh = limb(root, [(-0.11, 0.54), (0.04, 0.79), (0.31, 0.91), (0.86, 0.73), (1.1, 0.68)], "vest")
        shin = limb(
            root,
            [(-0.11, 0.69), (0.14, 0.77), (0.57, 0.69), (0.64, 0.76), (0.69, 0.59), (0.75, 0.61)],
            "vest",
        )
        ball(shin, (0, 0, 0), (0.73, 0.73, 0.17), "vest")
        cyl(shin, (0, 0, 0.69), 0.435, 0.34, "cotton")
        ring(shin, (0, 0, 0.82), 0.433, 0.047, "orange")
        legs[side] = thigh, shin

        sleeve = limb(body, [(-0.15, 0.42), (-0.06, 0.82), (0.3, 0.87), (0.86, 0.68), (1.1, 0.65)], "orange")
        forearm = limb(
            body,
            [(-0.12, 0.61), (0.03, 0.7), (0.22, 0.72), (0.73, 0.66), (0.86, 0.67), (0.89, 0.48), (1.0, 0.46)],
            "orange",
        )
        ball(forearm, (0, 0, 1.11), (0.31, 0.49, 0.19), "d39064")
        for j in range(4):
            ball(forearm, (0, (j - 1.5) * 0.216, 1.28), (0.15, 0.126, 0.136 - abs(j - 1) * 0.013), "d39064")
        ball(forearm, (0.26, side * 0.32, 1.16), (0.16, 0.17, 0.119), "d39064")
        arms[side] = sleeve, forearm

    def pose(t, d):
        push = smooth(t / 0.52)
        lift = smooth((t - 0.52) / 0.49)
        land = smooth((t - 0.68) / 0.33)
        tuck = smooth((t - 1.04) / 0.38)
        # 接地中は地面と同じだけ後退。離地後は先に上へ抜き、板を越えて着地。
        kick = sin(pi * lift)
        rear.location = (
            (1.53 - d) * (1 - lift) - 2.49 * lift,
            -2.67 + 3.22 * land,
            -HEIGHT + (HEIGHT + SOLAR_TOP) * lift + 1.99 * kick,
        )
        rear.rotation_euler = (0, 0.58 * kick, -0.07 - 1.71 * land)
        sway = 0.13 * sin(5.8 * t)
        hips.location = (
            0.12 - 0.78 * land,
            -0.88 + 0.97 * lift + sway,
            7.13 + 1.86 * lift - 0.39 * sin(pi * push) - 0.43 * tuck,
        )
        hips.rotation_euler.z = -0.23 - 0.73 * land
        body.rotation_euler = (sway, 0.21 + 0.23 * push - 0.27 * lift + 0.28 * tuck, 0.78 * land)
        head.rotation_euler = (
            0,
            -0.72 * body.rotation_euler.y,
            -hips.rotation_euler.z - body.rotation_euler.z,
        )
        for side, shoe in [(1, front), (-1, rear)]:
            hip = hips.location + hips.rotation_euler.to_matrix() @ Vector((0, side * 0.87, 0))
            ankle = shoe.location + shoe.rotation_euler.to_matrix() @ Vector((-0.205, 0, 1.11))
            axis = (ankle - hip).normalized()
            # 両足が揃ったら膝をそれぞれのつま先の方向へ開く。
            yaw = shoe.rotation_euler.z
            bend = Vector((cos(yaw), sin(yaw), 0))
            bend -= axis * axis.dot(bend)
            depth = max(0, 4.28**2 - (ankle - hip).length_squared / 4) ** 0.5
            knee = (hip + ankle) / 2 + bend.normalized() * depth
            thigh, shin = legs[side]
            connect(thigh, hip, knee)
            connect(shin, knee, ankle)

            # 蹴りに合わせて腕を前後に振り、着地後は左右に開く。
            swing = side * (0.81 - 2.25 * push + 1.54 * land) - 0.46 * tuck
            shoulder = Vector((0, side * 1.77, 4.68))
            upper = Vector((swing - 0.73, side * (1.66 + land), -2.38 + 0.52 * land))
            elbow = shoulder + 3.17 * upper.normalized()
            lower = Vector((1.18 + swing, side * (1.94 + 0.72 * land), -1.65 + 0.93 * land + side * sway))
            wrist = elbow + 2.75 * lower.normalized()
            sleeve, forearm = arms[side]
            connect(sleeve, shoulder, elbow)
            connect(forearm, elbow, wrist)

    return pose
