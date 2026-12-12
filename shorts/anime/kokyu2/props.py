"""手に持つ道具と卓上の器。"""

from math import cos, pi, sin, tau

import kit as K

from landscape import ball, box, cyl, lathe, line, mat, ring, stroke


def bucket(a, s):
    c = (0.35 * s, -0.195, 0.919)
    a.reach(s, 1, (c[0], c[1] + 0.023, c[2] + 0.034), (s * 0.267, -0.065, 1.019), pose=(0.4, 0, 0))
    p = K.empty(c, a.chest)
    line(p, [(0.166 * cos(i * pi / 20), 0, 0.207 * sin(i * pi / 20) - 0.199) for i in range(21)], 0.013, "wood")
    cyl(p, (0, 0, -0.53), 0.125, 0.303, "b8743a", 0.169)
    for z, r in ((-0.525, 0.127), (-0.44, 0.139), (-0.291, 0.162), (-0.228, 0.169)):
        ring(p, (0, 0, z), r, 0.015, "wood")
    for j in range(14):
        t = tau * j / 14
        line(p, [(r * sin(t), r * cos(t), z) for r, z in ((0.125, -0.53), (0.171, -0.23))], 0.003, "wood")
    cyl(p, (0, 0, -0.23), 0.155, 0.007, "sea")
    for i in range(3):
        ring(p, (0, 0, -0.221), 0.05 + 0.03 * i, 0.002, "sky")
    return p


def parcel(a):
    p = a.chest
    for s in (-1, 1):
        a.reach(s, 1, (s * 0.261, -0.357, 1.017), (s * 0.30, -0.09, 1.014), pose=(0.15, s * 1.47, 0))
    box(p, (0, -0.355, 1.136), (0.459, 0.357, 0.33), "ae6334", 0.012)
    for s in (-1, 1):
        for h in (1.012, 1.265):
            box(p, (0, -0.355, h), (0.477, 0.376, 0.041), "wood", 0.006)
        box(p, (0.139 * s, -0.355, 1.136), (0.024, 0.39, 0.36), "stone", 0.005)
    box(p, (0, -0.355, 1.136), (0.497, 0.029, 0.367), "stone", 0.004)


def bundle(a):
    p = a.chest
    ball(p, (0.214, 0.152, 1.317), (0.221, 0.235, 0.236), "884435")
    for j in (-1, 1):
        stroke(
            p,
            [(0.214, 0.156, 1.353, 0.062), (0.198, -0.08, 1.351, 0.057), (0.236 + j * 0.05, -0.245, 1.228, 0.021)],
            "984a33",
        )
    a.reach(1, 1, (0.215, -0.229, 1.254), (0.305, -0.108, 1.065))
    for i in range(4):
        ring(p, (0.214, 0.152, 1.317), 0.222, 0.004, "d4955e", 1.06).rotation_euler.x = i * pi / 4


def cradle(start):
    p = K.empty((0, -0.82, 0.89))
    K.show(p, start)
    for s in (-1, 1):
        box(p, (s * 0.195, 0, -0.48), (0.049, 0.49, 0.85), "wood", 0.014)
    lathe(
        p,
        [(-0.202, 0.15, 0.25), (-0.16, 0.21, 0.329), (-0.034, 0.26, 0.397), (0, 0.25, 0.387), (-0.04, 0.218, 0.35)],
        "bc6943",
    )
    for j in range(9):
        r = 0.198 + j * 0.007
        ring(p, (0, 0, -0.169 + j * 0.018), r, 0.006, "gold", 1.55)
    ball(p, (0, 0, -0.055), (0.24, 0.377, 0.096), "cream")
    ball(p, (0, -0.094, 0.036), (0.15, 0.232, 0.12), "7ebfc4")
    for s in (-1, 1):
        stroke(
            p,
            [(0.132 * s, 0.018, 0.091, 0.025), (0, -0.091, 0.153, 0.026), (-0.131 * s, -0.194, 0.071, 0.02)],
            "cream",
            0.36,
        )
    ball(p, (0, 0.142, 0.069), (0.127, 0.13, 0.118), "red")
    ball(p, (0, 0.118, 0.104), (0.106, 0.11, 0.099), "ffd1a6")
    for s in (-1, 1):
        stroke(
            p,
            [(0.025 * s, 0.102, 0.203, 0.002), (0.045 * s, 0.095, 0.199, 0.003), (0.064 * s, 0.1, 0.185, 0.001)],
            "wood",
        )
        ball(p, (0.061 * s, 0.068, 0.17), (0.02, 0.012, 0.007), "ff957a")
    ball(p, (0, 0.06, 0.185), 0.008, "rose")
    for x in (-0.226, 0.226):
        stroke(
            p,
            [
                (x, -0.045, 0.185, 0.02),
                (x + 0.042, 0.013, 0.252, 0.02),
                (x, 0.045, 0.286, 0.017),
                (x - 0.043, 0.014, 0.26, 0.013),
            ],
            "gold",
        )
        ball(p, (x, -0.075, 0.171), 0.015, "gold")


def flower_dish(x, y, z):
    p = K.empty((x, y, z))
    lathe(p, [(0, 0.065), (0.008, 0.121), (0.031, 0.16), (0.039, 0.163), (0.023, 0.131), (0.017, 0.003)], "jade")
    ring(p, (0, 0, 0.037), 0.162, 0.004, "gold")
    for j in range(8):
        t = j * tau / 8
        ball(p, (0.087 * cos(t), 0.087 * sin(t), 0.048), (0.04, 0.026, 0.021), "apricot", (0, 0, t))
        ball(p, (0.063 * cos(t), 0.063 * sin(t), 0.069), (0.028, 0.016, 0.012), "cream", (0, 0, t))
    ball(p, (0, 0, 0.058), 0.049, "red")


def dining():
    q = K.empty((0, -0.62, 0.907))
    for s in (-1, 1):
        for t in (-1, 1):
            box(q, (s * 0.974, t * 0.289, -0.483), (0.074, 0.076, 0.866), "wood", 0.009)
    for z, w, d, h, m in (
        (-0.105, 2.02, 0.686, 0.086, "lacquer"),
        (-0.066, 2.06, 0.69, 0.021, "gold"),
        (-0.026, 2.18, 0.749, 0.052, "wood"),
    ):
        box(q, (0, 0, z), (w, d, h), m, 0.008)
    box(q, (0, 0, 0.005), (0.793, 0.728, 0.008), "blue", 0.004)
    for s in (-1, 1):
        for x in (0.361, 0.38):
            box(q, (x * s, 0, 0.011), (0.006, 0.729, 0.003), "gold")
        for y in (-0.257, 0.254):
            box(q, (0.309 * s, y, 0.013), (0.057, 0.057, 0.005), "gold", 0, (0, 0, 0.785))
        flower_dish(0.595 * s, -0.591, 0.907)
        lathe(
            q, [(0.008, 0.041), (0.041, 0.048), (0.128, 0.061), (0.132, 0.059), (0.049, 0.037)], "cream"
        ).location = (s * 0.319, 0.195, 0)
        ring(q, (s * 0.319, 0.195, 0.128), 0.061, 0.0035, "gold")
    for j in range(2):
        stroke(q, [(-0.287 + 0.024 * j, -0.208, 0.024, 0.005), (-0.24 + 0.024 * j, 0.15, 0.024, 0.009)], "red")
    return q


BOWL = (0, -0.576, 0.917)


def soup(material="white"):
    p = K.empty(BOWL)
    lathe(
        p,
        [
            (0, 0.084),
            (0.027, 0.084),
            (0.041, 0.115),
            (0.074, 0.154),
            (0.14, 0.182),
            (0.16, 0.189),
            (0.164, 0.186),
            (0.16, 0.176),
            (0.112, 0.161),
            (0.09, 0.149),
            (0.04, 0.002),
        ],
        material,
        88,
    )
    for h, r in ((0.016, 0.085), (0.15, 0.187), (0.163, 0.188)):
        ring(p, (0, 0, h), r, 0.004, "gold" if material == "white" else material)
    if material == "white":
        for j in range(28):
            t = tau * j / 28
            ball(p, (0.173 * cos(t), 0.173 * sin(t), 0.119), (0.006, 0.011, 0.015), "teal", (0, 0.38, t))
        ring(p, (0, 0, 0.089), 0.161, 0.003, "teal")
    return p


def broth():
    p = K.empty(BOWL)
    cyl(p, (0, 0, 0.112), 0.17, 0.02, "bc5720")
    for i in range(10):
        t = tau * i / 10
        x = 0.115 * sin(t)
        y = 0.111 * cos(t)
        if i % 2:
            for j in range(-1, 2):
                ball(
                    p, (x + j * 0.014, y + j * 0.009, 0.139), (0.017, 0.028, 0.014), "leaf", (0, -0.24, j * 0.4 - t)
                )
        else:
            ball(p, (x, y, 0.125), (0.033, 0.032, 0.034), "ffd995")
            ball(p, (x, y, 0.157), (0.021, 0.021, 0.005), "apricot")
    for i in range(5):
        t = tau * i / 5
        ball(p, (0.063 * sin(t), 0.072 * cos(t), 0.134), (0.013, 0.009, 0.009), "red")
    ring(p, (0, 0, 0.132), 0.161, 0.002, "light")
    return p


def spill(start, vanish=False):
    for j in range(0 if vanish else 3):
        f = start + j * 6
        o = ball(None, (0, -0.576, 1.298), (0.019, 0.019, 0.027), "violet")
        K.key_loc(o, f)
        K.key_loc(o, f + 3, (0.004, -0.576, 1.246))
        K.key_loc(o, f + 7, (0.002, -0.576, 1.039))
        K.show(o, f, f + 8)
        rip = ring(None, (0.002, -0.576, 1.054), 0.021, 0.002, "violet")
        K.key_scale(rip, f + 6, 0.0001)
        K.key_scale(rip, f + 7, 1)
        K.key_scale(rip, f + 15, 3.3)
        K.key_scale(rip, f + 16, 0.0001)
    o = ball(None, (0, -0.576, 1.051), (0.002, 0.002, 0.001), "violet")
    if not vanish:
        K.key_scale(o, start + 6, 0.0001)
    K.key_scale(o, start + 21, (0.051, 0.048, 0.005))
    if vanish:
        K.key_scale(o, start + 34, (0.09, 0.081, 0.0001))
        K.key_loc(o, start + 21)
        K.key_loc(o, start + 35, (0, -0.576, 1.044))


def vial(a, beat):
    p = K.empty()
    lathe(
        p,
        [
            (0, 0.024),
            (0.014, 0.028),
            (0.023, 0.019),
            (0.077, 0.019),
            (0.098, 0.047),
            (0.13, 0.061),
            (0.176, 0.053),
            (0.199, 0.032),
            (0.203, 0.001),
        ],
        "542564",
    )
    for h, r in ((0.009, 0.028), (0.065, 0.02), (0.097, 0.046), (0.18, 0.053)):
        ring(p, (0, 0, h), r, 0.003, "gold")
    # 白い髑髏の印
    ball(p, (0, -0.06, 0.141), (0.027, 0.007, 0.025), "white")
    box(p, (0, -0.061, 0.117), (0.025, 0.01, 0.019), "white", 0.003)
    for s in (-1, 1):
        ball(p, (s * 0.011, -0.067, 0.142), 0.008, "ink")
    for f, loc, angle in (
        (1, (0.247, -0.35, 1.39), 2.92),
        (beat - 12, (0.13, -0.442, 1.361), 2.42),
        (beat, (0, -0.576, 1.309), 1.21),
        (beat + 22, (0, -0.576, 1.309), 1.02),
        (beat + 36, (0.129, -0.478, 1.36), 2.24),
    ):
        K.key_loc(p, f, loc)
        K.key_rot(p, f, (0, angle, 0))
        x, y, z = loc
        # 瓶の底と側面に掌を沿わせ、指も手首ごと傾ける。
        a.reach(
            1,
            f,
            (
                (x + 0.181 * sin(angle) + 0.056 * cos(angle)) / a.scale,
                (y + 0.008) / a.scale,
                (z + 0.181 * cos(angle) - 0.056 * sin(angle)) / a.scale,
            ),
            (0.322, -0.227, 1.195),
            pose=(0, angle + pi / 2, 0),
        )
    spill(beat)


def spoon(a, beat, withdraw=False):
    # 匙の先から柄へ。手と一緒に動かす
    q = K.empty(parent=a.chest)
    ball(q, (0, 0, 0), (0.046, 0.031, 0.013), "white")
    bite = ball(q, (0, 0, 0.011), (0.03, 0.024, 0.009), "apricot")
    stroke(q, [(-0.029, 0, 0, 0.009), (-0.119, -0.031, 0.012, 0.009), (-0.258, -0.089, 0.021, 0.014)], "cream")
    path = (
        (1, 0, -0.562, 1.112),
        (beat - 14, 0.015, -0.399, 1.256),
        (beat, 0, -0.163, 1.422),
        (beat + 9, 0, -0.166, 1.421),
        (beat + 33, 0.033, -0.456, 1.207),
        (beat + 54, 0.025, -0.54, 1.119),
    )
    if withdraw:
        path = (
            (1, 0, -0.545, 1.232),
            (beat - 12, 0, -0.363, 1.314),
            (beat, 0, -0.218, 1.39),
            (beat + 13, -0.044, -0.321, 1.33),
            (beat + 21, -0.19, -0.338, 1.174),
        )
        K.show(q, 1, beat + 21)
    else:
        K.show(bite, 1, beat + 6)
    for f, x, y, z in path:
        K.key_loc(q, f, (x, y, z))
        a.reach(-1, f, (x - 0.223, y - 0.053, z + 0.042), (-0.279, -0.285, 1.166), pose=(0.13, -0.13, -0.24))
    a.reach(1, 1, (0.172, -0.158, 1.078), pose=(0.49, 1.22, -0.96))


def herbs():
    p = K.empty((0, -0.583, 0.919))
    # 舟形の薬研と軸つきの車輪
    for h, w, d, m in ((0.021, 0.416, 0.17, "wood"), (0.052, 0.34, 0.124, "blue")):
        box(p, (0, 0, h), (w, d, 0.048), m, 0.011)
    for s in (-1, 1):
        stroke(
            p,
            [
                (-0.241, 0.056 * s, 0.168, 0.021),
                (-0.151, 0.056 * s, 0.094, 0.042),
                (0, 0.056 * s, 0.072, 0.047),
                (0.159, 0.056 * s, 0.102, 0.042),
                (0.236, 0.056 * s, 0.168, 0.021),
            ],
            "jade",
            0.48,
        )
        for j in range(6):
            t = 0.43 * j + 0.42
            ball(
                p,
                (s * (0.208 + 0.101 * sin(t)), 0.1 * cos(t) - 0.108, 0.027),
                (0.068, 0.023, 0.012),
                "leaf" if j % 2 else "moss",
                (0.09, 0.17, j * 1.19),
            )
    for j in range(4):
        ball(p, (0.195 + j * 0.037, -0.186, 0.031), (0.022, 0.02, 0.018), "red")
    wheel = K.empty((0, 0, 0.169), p)
    for r, h, m in ((0.11, 0.052, "blue"), (0.088, 0.055, "gold"), (0.078, 0.064, "teal"), (0.023, 0.343, "wood")):
        cyl(wheel, (0, -h / 2, 0), r, h, m).rotation_euler.x = -pi / 2
    return wheel


def silver(beat):
    """滴の落ちた中心を起点に、銀の縁から脚へ黒変が広がる。"""
    import landscape as L

    m = mat("silver")
    s = L.Shader(m)
    d = s.node(
        "VectorMath", s.node("NewGeometry").outputs["Position"], (0, -0.576, 1.05), operation="DISTANCE"
    ).outputs[1]
    threshold = s.node("MapRange", d, 0.12, 0.166, 1, 0)
    for f, r in ((beat, 0.014), (beat + 12, 0.16), (beat + 28, 0.224)):
        for i, k in ((1, r), (2, r + 0.018)):
            a = threshold.inputs[i]
            a.default_value = k
            a.keyframe_insert("default_value", frame=f)
    fac = threshold.outputs[0]
    s.link(s.mix((*L.rgb("silver"), 1), (0.003, 0.002, 0.005, 1), fac, "MIX"), s.bs.inputs["Base Color"])
    s.link(s.node("MapRange", fac, 0, 1, 0.23, 0.69).outputs[0], s.bs.inputs["Roughness"])
    return soup(m)
