"""障子越しの作業場と峠。"""

import random
from math import sin, cos
import kit as K
import stage as S
from stage import ball, box, cyl, line, light, grid, rgb
from joinery import wood, surface, HALF


def atelier(bench=True):
    rng = random.Random(21)
    if bench:
        for i in range(-4, 5):
            box(None, (0, i * 0.215, -0.045), (3, 0.214, 0.09), wood("bench", "x", i), 0.004)
        # かんな屑、端材、台鉋
        for i in range(18):
            x = rng.choice([-1, 1]) * rng.uniform(0.32, 0.82)
            y = rng.uniform(-0.47, 0.56)
            r = rng.uniform(0.008, 0.018)
            rows = []
            for j in range(45):
                a = j * 0.22
                rows.append(
                    [
                        (x + r * cos(a), y + j * 0.0009 + d, r + r * sin(a) * (0.76 + j * 0.005))
                        for d in (0, 0.013)
                    ]
                )
            grid(None, rows, wood("cedar", "x", 1))
        for i in range(4):
            box(
                None,
                (-0.575, 0.24, 0.016 + i * 0.032),
                (0.34, 0.104, 0.032),
                wood("pine", "x", i),
                0.002,
                (0, 0, 0.13 * i),
            )
        plane = K.empty((0.49, 0.078, 0.021))
        plane.rotation_euler.z = -0.71
        box(plane, (0, 0, 0), (0.242, 0.078, 0.042), wood("pine", "x"), 0.004)
        box(plane, (0.008, 0, 0.046), (0.021, 0.064, 0.085), surface("iron"), 0.003, (0, 0.63, 0))
        cyl(plane, (0.026, 0.047, 0.037), 0.005, 0.094, "brass", r=(HALF, 0, 0))
    floor = -0.87 if bench else 0
    for i in range(-14, 15):
        box(None, (0, 0.25 * i, floor - 0.041), (8, 0.248, 0.08), wood("bench", "x", i % 5), 0.003)
    paper = K.glow("washi", rgb("ffe3be"), 2.6)
    dim = K.glow("shade", rgb("d4bb9e"), 0.85)
    for side in range(4) if bench else (0, 1, 3):
        root = K.empty()
        root.rotation_euler.z = HALF * side
        box(root, (0, 2.67, 1.3), (5.41, 0.11, 4.5), "563525")
        for i in range(-3, 4):
            x = i * 0.78
            box(root, (x, 2.57, 1.1), (0.082, 0.145, 4.4), wood("dark"), 0.004)
            if i in (-2, -1, 2) or side == 1:
                box(root, (x + 0.39, 2.584, 1.08), (0.7, 0.01, 1.94), paper if i < 0 or side == 1 else dim)
                for k in range(1, 5):
                    box(root, (x + 0.039 + k * 0.14, 2.557, 1.08), (0.016, 0.032, 1.94), "593320")
                for k in range(11):
                    box(root, (x + 0.39, 2.55, 0.11 + k * 0.194), (0.70, 0.034, 0.018), "593320")
        for z in (0.085, 2.07):
            box(root, (0, 2.56, z), (5.4, 0.15, 0.069), wood("bench", "x"))
        for z in (0.06, 0.46, 0.86):
            box(root, (0.76, 2.325, z), (1.5, 0.4, 0.052), wood("dark", "x"), 0.004)
            for i in range(5):
                cyl(
                    root,
                    (0.21 + i * 0.234, 2.28, z + 0.026),
                    0.068,
                    rng.uniform(0.09, 0.27),
                    rng.choice(["clay", "ink", "walnut"]),
                    0.052,
                )
    light((-1.22, -0.88, 1.52), (0, 0, 0.24), 77, "ffe0b7", 1.15)
    light((0.83, -0.66, 0.72), (0, 0, 0.28), 17, "d1e3ff", 0.92)
    light((0.26, 1.54, 1.37), (0, 0, 0.34), 108, "ffd398", 0.69)
    light((-1.3, 0.54, 1.09), (0, 0, 0.3), 54, "ffbd70", 0.23)
    S.fill(0.16)


def balance():
    """ばね秤。目盛の中心を支点として返す。"""
    iron, brass = surface("iron"), surface("bronze")
    box(None, (0, 0, -0.337), (0.45, 0.36, 0.04), iron, 0.012)
    box(None, (0, 0, -0.314), (0.424, 0.345, 0.012), brass, 0.004)
    box(None, (0, 0, -0.19), (0.305, 0.286, 0.244), "214042", 0.024)
    cyl(None, (0, 0, -0.088), 0.084, 0.071, brass)
    tray = K.empty()
    box(tray, (0, 0, -0.014), (0.483, 0.38, 0.028), iron, 0.009)
    box(tray, (0, 0, -0.009), (0.489, 0.383, 0.009), brass, 0.004)
    for y, r, w, m in [
        (-0.105, 0.146, 0.068, iron),
        (-0.173, 0.138, 0.009, brass),
        (-0.182, 0.126, 0.004, "ffe1aa"),
    ]:
        cyl(None, (0, y, -0.189), r, w, m, r=(HALF, 0, 0), n=80)
    for i in range(41):
        a = (i - 20) * 0.116
        d = 0.021 if i % 5 == 0 else 0.009
        x, z = sin(a), cos(a)
        box(
            None,
            (x * (0.119 - d / 2), -0.187, z * (0.119 - d / 2) - 0.189),
            (0.0045 if i % 5 == 0 else 0.002, 0.002, d),
            "8c1710" if i > 31 else "191416",
            r=(0, a, 0),
        )
    pivot = K.empty((0, -0.195, -0.189))
    S.mesh(pivot, [(-0.008, 0, -0.033), (0.008, 0, -0.033), (0, 0, 0.114)], [(0, 1, 2)], "cf1e10", False)
    cyl(pivot, (0, 0, 0), 0.015, 0.009, iron, r=(HALF, 0, 0))
    cyl(pivot, (0, -0.009, 0), 0.007, 0.004, brass, r=(HALF, 0, 0))
    for x in (-0.05, 0.05):
        S.ball(None, (x, -0.188, -0.253), (0.005, 0.003, 0.005), brass)
    return pivot, tray


def shade(p, base=0.024):
    # 逆光の輪郭だけを見せる。小さく膝を抱える姿勢。
    m = K.glow("silhouette", (0.003, 0.002, 0.005), 0.7)
    body = K.empty((0, -0.008, base), p)
    ball(body, (-0.031, 0, 0.113), (0.063, 0.047, 0.111), m, (0, -0.061, 0))
    ball(body, (-0.012, -0.003, 0.249), (0.058, 0.054, 0.066), m, (0, 0.31, 0))
    ball(body, (-0.021, 0, 0.196), (0.028, 0.034, 0.044), m)
    for k in (-1, 1):
        y = k * 0.032
        ball(body, (0.014, y, 0.058), (0.081, 0.031, 0.032), m, (0, -0.48, 0))
        ball(body, (0.072, y, 0.054), (0.021, 0.023, 0.058), m, (0, -0.26, 0))
        ball(body, (0.086, y, 0.014), (0.035, 0.024, 0.014), m)
        ball(body, (0.006, k * 0.046, 0.15), (0.065, 0.021, 0.019), m, (0, 0.57, 0))
        ball(body, (0.069, k * 0.045, 0.115), (0.039, 0.017, 0.015), m, (0, 0.09, 0))
    return body


def backlight(p, power=1):
    for pos, c, w in [((-0.115, 0.015, 0.214), "ffb868", 1.28), ((0.105, 0.006, 0.313), "849fdf", 0.85)]:
        o = light(pos, (0, 0.11, 0.26), w * power, c, 0.12)
        o.data.specular_factor = 0.0
        o.parent = p


def hands(p, t):
    from tailoring import hand

    # 重い箱の両端に手をかける。袖口から先だけを画面に入れる。
    for s in (-1, 1):
        arm = K.empty(parent=p)
        wrist = K.empty(parent=arm)
        hand(wrist, s, "cf855b", True)
        S.loft(
            wrist,
            [(0.009, 0.036, 0.042), (0.032, 0.041, 0.048), (0.14, 0.063, 0.064), (0.63, 0.122, 0.102)],
            surface("indigo"),
            0.047,
        )
        cyl(wrist, (0, 0, 0.015), 0.049, 0.013, surface("linen"))
        wrist.rotation_euler.y = s * 1.40
        for i, (dt, dx, h) in enumerate(
            [
                (-1.6, 0.19, 0.06),
                (-0.75, 0, 0),
                (-0.35, 0, 0.011),
                (-0.24, 0, 0.004),
                (-0.15, 0, 0.012),
                (0, 0, -0.004),
                (0.23, 0, 0.002),
                (0.87, 0.0, 0.008),
            ]
        ):
            K.key_loc(arm, K.fr(t + dt), (s * (0.623 + dx), -0.299, 0.065 + h))
            K.key_rot(arm, K.fr(t + dt), (0, s * 0.036 * sin(i * 2), 0))


def split(p, t, paint=False):
    # 杉の繊維に沿って裂け、主な割れ目から細い枝が走る。
    paths = [
        [
            (0, 0.556),
            (-0.008, 0.51),
            (0.005, 0.475),
            (-0.011, 0.43),
            (0.002, 0.402),
            (-0.017, 0.352),
            (-0.008, 0.309),
            (-0.021, 0.253),
            (-0.018, 0.215),
        ],
        [(-0.011, 0.43), (-0.022, 0.426), (-0.035, 0.395), (-0.052, 0.38), (-0.07, 0.337)],
        [(-0.017, 0.352), (0.01, 0.315), (0.012, 0.273), (0.028, 0.24)],
    ]
    for j, pts in enumerate(paths):
        for i, ((x, z), (u, v)) in enumerate(zip(pts, pts[1:])):
            w = (0.003 if j == 0 else 0.0016) * (1 - i / len(pts))
            crack = S.mesh(
                p,
                [(0, 0, 0), (2 * w, 0, 0), (u - x + 1.9 * w, 0, v - z), (u - x, 0, v - z)],
                [(0, 1, 2, 3)],
                "180a08",
            )
            crack.location = (x - w, -0.1447, z)
            if paint:
                K.show(crack, 1, K.fr(t + (0.585 - z) * 2.49))
            else:
                K.show(crack, K.fr(t + i * 0.031 + j * 0.08))


def brush():
    p = K.empty()
    for i in range(70):
        x = (i - 34.5) * 0.0058
        box(
            p,
            (x, -0.162, 0.027),
            (0.0059, 0.023, 0.068 + 0.006 * sin(i * 6.7)),
            "211314" if i % 4 else "492313",
            0.001,
            (0.27, 0, 0),
        )
        box(
            p,
            (x, -0.158, 0.003),
            (0.006, 0.023, 0.018 + 0.005 * cos(i * 3.12)),
            "591107",
            0.001,
            (0.27, 0, 0),
        )
    box(p, (0, -0.174, 0.07), (0.412, 0.037, 0.05), wood("pine", "x"), 0.005)
    box(p, (0, -0.176, 0.056), (0.413, 0.04, 0.014), surface("iron"), 0.002)
    for x in (-0.155, 0.155):
        S.ball(p, (x, -0.195, 0.078), (0.006, 0.003, 0.006), "brass")
    cyl(p, (0, -0.18, 0.078), 0.026, 0.38, wood("pine"), 0.017, (1.05, 0.54, 0))
    return p


def shoulder():
    # 片肩だけの寄り。帯に沿って肩の布をくぼませ、前襟・顔は画角外に置く。
    root = K.empty()
    rows = []
    import math

    for i in range(55):
        x = 0.006 * i
        row = []
        for j in range(55):
            a = -1.46 + 2.99 * j / 54
            q = 0.012 * math.exp(-(((x - 0.135) / 0.015) ** 2))
            y = 0.24 + (0.077 - q + 0.001 * sin(69 * x + 3 * a)) * sin(a)
            z = (
                0.294
                + (0.191 - q) * cos(a)
                - 1.97 * (x - 0.117) ** 2
                + 0.003 * sin(87 * x + 4 * a)
                - 0.053 * sin(a)
            )
            row.append((x, y, z))
        rows.append(row)
    grid(root, rows, surface("indigo"), False, 1)
    S.loft(
        root,
        [
            (0.30, 0.11, 0.09, 0, 0.268),
            (0.475, 0.103, 0.092, 0, 0.268),
            (0.541, 0.078, 0.081, 0, 0.268),
            (0.65, 0.073, 0.062, 0, 0.268),
        ],
        surface("indigo"),
    )
    for j in range(2):
        line(
            root,
            [(0.084 * cos(a * 0.06), 0.268 + 0.087 * sin(a * 0.06), 0.504 + j * 0.016) for a in range(107)],
            0.007,
            surface("linen"),
        )
    return root


def flicker(body, times):
    """逆光で輪郭の左側を光の粒へほどく。影全体で共通の座標を使う。"""
    m = body.children[0].material_slots[0].material
    s = S.Shader(m)
    out = next(n for n in s.tree.nodes if n.type == "OUTPUT_MATERIAL")
    shade = out.inputs[0].links[0].from_socket
    p = s.node("TexCoord", object=body).outputs["Object"]
    x = s.node("SeparateXYZ", p).outputs[0]
    n = s.noise(s.scale(p, (1, 0, 1)), 53, 2)
    edge = s.node("Math", n, s.node("Math", x, 4.0, operation="MULTIPLY").outputs[0], operation="ADD")
    threshold = s.node("Math", edge.outputs[0], 0.0, operation="SUBTRACT")
    for t, value in times:
        threshold.inputs[1].default_value = value
        threshold.inputs[1].keyframe_insert("default_value", frame=K.fr(t))
    distance = threshold.outputs[0]
    alpha = s.node("Math", distance, 0.0, operation="LESS_THAN").outputs[0]
    ember = s.node("Math", distance, 0.022, operation="LESS_THAN").outputs[0]
    lit = s.node("Emission", (*rgb("ffaf48"), 1), 2.1)
    rim = s.node("MixShader", ember, shade, lit.outputs[0])
    holes = s.node("MixShader", alpha, rim.outputs[0], s.node("BsdfTransparent").outputs[0])
    s.link(holes.outputs[0], out.inputs[0])
