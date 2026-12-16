"""+X が進行方向。板の裏が z=0、車軸は -DROP、板長は12。"""

from math import cos, pi, sin, tau

import kit as K
import stage as S
from bench import ball, box, cyl, ring, screw, text, wire
from kit import empty

AXLE, TRACK, DROP, R = 3.81, 1.21, 0.96, 0.48
HEIGHT = DROP + R
SIDES = (-1, 1)


def finishes():
    for name, lo, hi, freq in [
        ("grip", "121820", "525b62", (69, 69, 69)),
        ("maple", "ab5930", "ffdc92", (0.95, 18, 32)),
        ("pave", "222733", "909396", (12, 12, 12)),
        ("stone", "545053", "c1b495", (7, 7, 7)),
    ]:
        m = K.mat("ep4." + name, S.rgb(lo), 0.68)
        s = S.Shader(m)
        p = s.node("TexCoord").outputs["Object"]
        n = s.noise(s.scale(p, freq), 1, 2)
        s.link(s.ramp(n, [(0.31, S.rgb(lo)), (0.71, S.rgb(hi))]), s.bs.inputs[0])
        s.link(
            s.node("Bump", 0.37, 0.009 if name in ("grip", "maple") else 0.054, n).outputs[0],
            s.bs.inputs["Normal"],
        )
    for i, c in enumerate(("0a2150", "112e5f", "103264")):
        m = K.mat("ep4.pv" + str(i), S.rgb(c), 0.33)
        s = S.Shader(m)
        s.bs.inputs["Metallic"].default_value = 0.48
        s.bs.inputs["Coat Weight"].default_value = 0.12
    S.GLOW.update(charge=("21ffb2", 3), beam=("d4f5ff", 13), arc=("ff6507", 7))


def group(p, xyz=(0, 0, 0), rot=(0, 0, 0)):
    o = empty(xyz, p)
    o.rotation_euler = rot
    return o


def lathe(p, profile, m, angle=tau, n=64):
    # 閉断面の回転体。切り欠きがある時は、両側の断面も張る。
    rev = angle == tau
    rows = [
        [(r * cos(a), r * sin(a), z) for r, z in profile]
        for a in [angle * i / n for i in range(n + int(not rev))]
    ]
    k = len(profile)
    fs = [
        (i * k + j, ((i + 1) % len(rows)) * k + j, ((i + 1) % len(rows)) * k + (j + 1) % k, i * k + (j + 1) % k)
        for i in range(n)
        for j in range(k)
    ]
    if not rev:
        fs.extend([tuple(range(k)), tuple(range(n * k, (n + 1) * k))[::-1]])
    obj = S.mesh(p, [pt for row in rows for pt in row], fs, m)
    if not rev:
        for f in obj.data.polygons[-2:]:
            f.use_smooth = False
    return obj


def washer(p, z, ri, ro, h, m):
    b = min(0.012, h * 0.25, (ro - ri) * 0.24)
    return lathe(
        p,
        [
            (ri, z + b),
            (ri + b, z),
            (ro - b, z),
            (ro, z + b),
            (ro, z + h - b),
            (ro - b, z + h),
            (ri + b, z + h),
            (ri, z + h - b),
        ],
        m,
    )


def deck(p, bare=False):
    # 反り上がるキック、積層した木口と滑り止め
    def section(x, u, z):
        v = max(0, (abs(x) - 4.35) / 1.65)
        y = u * (1.47 + 0.09 * (x / 6) ** 2) * (max(0.00001, 1 - v**2.55) ** 0.44)
        return (x, y, z + 0.43 * v**1.7 + 0.062 * (y / 1.55) ** 4)

    xs = [-6, -5.99, -5.96, -5.90] + [i * 0.1 for i in range(-58, 59)] + [5.90, 5.96, 5.99, 6]
    for z, h, m in [
        (0, 0.037, "maple" if bare else "graphite"),
        (0.037, 0.05, "maple"),
        (0.087, 0.022, "walnut"),
        (0.109, 0.048, "maple"),
        (0.157, 0.036, "orange"),
        (0.193, 0.05, "maple" if bare else "grip"),
    ]:
        rows = []
        for x in xs:
            profile = [(i / 6, z) for i in range(-6, 7)] + [(i / 6, z + h) for i in range(6, -7, -1)]
            rows.append([section(x, u, zz) for u, zz in profile])
        S.grid(p, rows, m, True)
    if bare:
        return
    for side in SIDES:
        for u, m, w in [(0.91, "orange", 0.024), (0.85, "tin", 0.008)]:
            wire(p, [section(x, side * u, 0.245) for x in xs[4:-4]], w, m)
        for x in (-AXLE, AXLE):
            for d in SIDES:
                screw(p, x + 0.34 * d, side * 0.59, 0.218, 0.076)
        # ストライプをノーズとテールに沿わせる
        for i in range(3):
            x = side * (4.62 + 0.21 * i)
            S.grid(
                p,
                [
                    [
                        section(x + side * (0.28 * (1 - abs(j / 10)) + d), j * 0.071, 0.248)
                        for j in range(-10, 11)
                    ]
                    for d in (0.0, 0.122)
                ],
                "orange" if i != 1 else "cream",
            )
    for y in (-1, 1):
        wire(p, [section(x, y * 0.78, -0.004) for x in xs[6:-6]], 0.032, "orange")
    underside = group(p, (0, 0, -0.008), (pi, 0, 0))
    text(underside, (0, 0, 0), "V E L O   /   0 9", 0.46, "cotton")
    for i in SIDES:
        for j in range(3):
            box(underside, (i * (2.08 + 0.2 * j), 0, 0.002), (0.1, 0.78, 0.008), "orange", 0, (0, 0, -0.4))


def truck(p):
    box(p, (0, 0, 0.85), (0.98, 1.46, 0.2), "graphite", 0.07)
    box(p, (0, 0, 0.756), (0.84, 1.31, 0.14), "tin", 0.052)
    for z, r, h, m in [
        (0.2, 0.24, 0.45, "tin"),
        (0.42, 0.29, 0.21, "orange"),
        (0.61, 0.32, 0.07, "nickel"),
        (0.66, 0.24, 0.1, "abs"),
    ]:
        cyl(p, (0, 0, z), r, h, m)
    for side in SIDES:
        arm = group(p, (0, 0, 0), (-side * pi / 2, 0, 0))
        cyl(arm, (0, 0, 0), 0.244, 0.88, "tin", 0.146)
        cyl(arm, (0, 0, 0.77), 0.177, 0.14, "graphite")
        cyl(arm, (0, 0, 0.91), 0.162, 0.048, "nickel")
        box(p, (0.02, side * 0.35, 0.12), (0.29, 0.76, 0.19), "tin", 0.045, (side * -0.32, 0, 0))
    cyl(p, (0, 0, -0.254), 0.194, 0.22, "nickel", n=6)
    cyl(p, (0, 0, -0.27), 0.104, 0.03, "graphite", n=6)


def wheel(p, cut=False):
    # 車輪の外向きがローカル +Z。奥のリムを残して表側だけ切る。
    lathe(
        p,
        [
            (0.25, -0.242),
            (0.35, -0.263),
            (0.42, -0.252),
            (0.47, -0.209),
            (0.48, -0.165),
            (0.48, 0.17),
            (0.465, 0.212),
            (0.421, 0.25),
            (0.362, 0.26),
            (0.275, 0.251),
            (0.25, 0.233),
        ],
        "cream",
        tau * 0.80 if cut else tau,
    )
    washer(p, -0.235, 0.186, 0.273, 0.451, "graphite")
    washer(p, 0.19, 0.184, 0.267, 0.043, "orange")
    if not cut:
        ring(p, (0, 0, 0.254), 0.316, 0.009, "orange")
        ring(p, (0, 0, 0.258), 0.397, 0.008, "graphite")
        for j in range(3):
            a = tau * j / 3
            wire(
                p,
                [(0.356 * cos(a + i * 0.04), 0.356 * sin(a + i * 0.04), 0.262) for i in range(18)],
                0.021,
                "graphite",
            )
    washer(p, -0.176, 0.076, 0.201, 0.258, "abs")


def bearing(p):
    washer(p, 0.1, 0.183, 0.227, 0.14, "nickel")
    washer(p, 0.096, 0.065, 0.101, 0.145, "nickel")
    ring(p, (0, 0, 0.232), 0.212, 0.005, "graphite")
    balls = group(p)
    for i in range(10):
        a = tau * i / 10
        ball(balls, (0.142 * cos(a), 0.142 * sin(a), 0.196), (0.0415,) * 3, "nickel", n=28)
    return balls


def motor(p):
    axis = group(p, (0, 0.676, 0), (pi / 2, 0, 0))
    cyl(axis, (0, 0, 0), 0.366, 1.35, "graphite")
    for z in (0.06, 0.23, 0.4, 0.95, 1.12, 1.29):
        ring(axis, (0, 0, z), 0.364, 0.027, "copper")
    for z in (0, 1.23):
        cyl(axis, (0, 0, z), 0.408, 0.12, "tin")
        ring(axis, (0, 0, z + 0.06), 0.402, 0.018, "nickel")
    for i in range(12):
        a = i * tau / 12
        box(axis, (0.369 * cos(a), 0.369 * sin(a), 0.675), (0.04, 0.104, 1.04), "rubber", 0.014, (0, 0, a))
    cyl(axis, (0, 0, 0.415), 0.385, 0.52, "graphite")
    cyl(axis, (0, 0, 1.35), 0.295, 0.052, "abs")
    cyl(axis, (0, 0, 1.4), 0.18, 0.08, "brass")
    for j in SIDES:
        box(p, (0, 0.52 * j, 0.265), (0.74, 0.17, 0.65), "graphite", 0.055)
        for y in (-0.51, 0.51):
            wire(p, [(0.2 * j, y, 0.1), (0.38 * j, y, 0.33), (0.55 * j, y, 0.54)], 0.056, "tin")
    for i in range(2):
        wire(
            p,
            [
                (0.28, -0.1 + i * 0.2, 0.02),
                (0.51, -0.28 + i * 0.3, -0.14),
                (0.72, -0.37 + i * 0.28, -0.11),
                (0.88, -0.28 + i * 0.3, 0.28),
                (0.94, -0.24 + i * 0.3, 0.55),
            ],
            0.047,
            "cord" if i else "abs",
        )


def gauge(p, n, w, h):
    leds = []
    for i in range(n):
        loc = ((i - (n - 1) / 2) * w, 0, 0.012)
        box(p, loc, (w * 0.77, h, 0.032), "slate", 0.014)
        leds.append(box(p, (*loc[:2], 0.032), (w * 0.72, h * 0.95, 0.02), "charge", 0.009))
    return leds


def battery(p):
    box(p, (0, 0, -0.29), (4.36, 2.13, 0.58), "rubber", 0.155)
    box(p, (0, 0, -0.33), (4.38, 2.14, 0.11), "orange", 0.048)
    face = group(p, (0, 0, -0.57), (pi, 0, 0))
    box(face, (0, 0, 0), (4.21, 1.99, 0.13), "graphite", 0.06)
    for i in SIDES:
        for j in SIDES:
            screw(face, 1.88 * i, 0.79 * j, 0.057, 0.084)
        for j in range(8):
            box(face, (1.63 * i, (j - 3.5) * 0.178, 0.069), (0.33, 0.089, 0.043), "onyx", 0.021)
    text(face, (0, 0.51, 0.077), "Li-ion", 0.4, "cotton")
    text(face, (0, -0.59, 0.077), "36 V   /   4.2 Ah", 0.19, "piping")
    box(face, (0, -0.034, 0.078), (2.28, 0.554, 0.086), "tin", 0.042)
    box(face, (0, -0.034, 0.099), (2.21, 0.48, 0.09), "onyx", 0.037)
    box(face, (1.155, -0.034, 0.09), (0.117, 0.245, 0.062), "tin", 0.02)
    return gauge(group(face, (0, -0.034, 0.143)), 8, 0.25, 0.352)


def solar(p):
    box(p, (0, 0, 0.014), (5.98, 2.31, 0.067), "tin", 0.032)
    box(p, (0, 0, 0.032), (5.92, 2.25, 0.068), "midnight", 0.033)
    for i in range(8):
        for j in range(3):
            x, y = (i - 3.5) * 0.73, (j - 1) * 0.73
            box(p, (x, y, 0.065), (0.714, 0.714, 0.032), "pv" + str((i + j * 2) % 3), 0.015)
    for i in range(8):
        for off in (-0.19, 0.19):
            box(p, ((i - 3.5) * 0.73 + off, 0, 0.083), (0.009, 2.15, 0.003), "thread")
    for j in range(4):
        box(p, (0, (j - 1.5) * 0.73, 0.084), (5.83, 0.014, 0.003), "tin")
    for i in range(9):
        box(p, ((i - 4) * 0.73, 0, 0.084), (0.014, 2.2, 0.003), "tin")


def turbine(p):
    box(p, (0.07, 0, 0.398), (0.7, 0.63, 0.52), "graphite", 0.07)
    axis = group(p, (0.587, 0, 0), (0, -pi / 2, 0))
    cyl(axis, (0, 0, 0), 0.263, 0.68, "graphite", 0.46)
    for i in range(4):
        cyl(axis, (0, 0, 0.169 + 0.116 * i), 0.375 + i * 0.031, 0.058, "tin")
    lathe(
        axis, [(0.26, 0.51), (0.46, 0.59), (0.472, 0.78), (0.37, 1.18), (0.325, 1.18), (0.27, 0.86)], "graphite"
    )
    for z, r, m in [(0.65, 0.467, "orange"), (0.77, 0.47, "tin"), (1.16, 0.36, "nickel")]:
        ring(axis, (0, 0, z), r, 0.035, m)
    for i in range(14):
        a = i * tau / 14
        wire(
            axis, [(0.453 * cos(a), 0.453 * sin(a), 0.81), (0.369 * cos(a), 0.369 * sin(a), 1.14)], 0.022, "tin"
        )
    cyl(axis, (0, 0, 0.62), 0.326, 0.18, "onyx")
    cyl(axis, (0, 0, 0.77), 0.118, 0.32, "copper", 0.035)
    glow = group(axis)
    for z, r in [(0.837, 0.203), (0.91, 0.27), (1.14, 0.326)]:
        ring(glow, (0, 0, z), r, 0.025, "arc")
    return glow


def brake(p):
    disc = group(p)
    washer(disc, 0, 0.131, 0.402, 0.049, "nickel")
    for r in (0.218, 0.373, 0.392):
        ring(disc, (0, 0, 0.049), r, 0.004, "graphite")
    for j in range(12):
        for r, offset in [(0.33, 0), (0.273, 0.2)]:
            a = tau * j / 12 + offset
            cyl(disc, (r * cos(a), r * sin(a), 0.048), 0.023, 0.003, "onyx", n=12)
    washer(disc, 0.046, 0.084, 0.169, 0.039, "graphite")
    for i in range(6):
        a = tau * i / 6
        cyl(disc, (0.129 * cos(a), 0.129 * sin(a), 0.084), 0.021, 0.017, "tin", n=6)
    clamp = group(p, (0.306, 0.162, 0.021), (0, 0, 0.5))
    box(clamp, (0.098, 0, 0), (0.09, 0.327, 0.24), "cord", 0.038)
    for s in SIDES:
        box(clamp, (0, 0, s * 0.089), (0.204, 0.382, 0.097), "red", 0.046)
        cyl(clamp, (0, s * 0.106, 0.123), 0.046, 0.028, "graphite", n=6)
        cyl(clamp, (0, s * 0.106, 0.15), 0.024, 0.014, "nickel", n=6)
    return disc, clamp


def spring(p):
    cyl(p, (0, 0, 0), 0.057, 1, "nickel")
    for z in (0, 0.91):
        cyl(p, (0, 0, z), 0.185, 0.09, "graphite")
        ring(p, (0, 0, z + 0.053), 0.174, 0.015, "nickel")
    wire(
        p,
        [(0.132 * cos(i * pi / 14), 0.132 * sin(i * pi / 14), 0.08 + 0.84 * i / 126) for i in range(127)],
        0.036,
        "orange",
    )


def pedal(p):
    box(p, (0, 0, 0), (1.13, 0.89, 0.094), "graphite", 0.047)
    box(p, (0, 0, 0.045), (0.965, 0.716, 0.064), "orange", 0.03)
    pad = group(p, (0, 0, 0.08))
    box(pad, (0, 0, 0), (0.876, 0.623, 0.089), "rubber", 0.044)
    for i in range(3):
        wire(
            pad,
            [((i - 1) * 0.221 + x, y, 0.046) for x, y in [(-0.067, -0.186), (0.046, 0), (-0.067, 0.186)]],
            0.024,
            "orange",
        )
    return pad


def meter(p):
    box(p, (0, 0, 0), (1.07, 0.514, 0.066), "tin", 0.032)
    box(p, (0, 0, 0.015), (1, 0.452, 0.071), "onyx", 0.034)
    return gauge(group(p, (0, 0, 0.045)), 6, 0.138, 0.286)


def headlight(p):
    box(p, (0, 0, 0), (0.356, 1.06, 0.286), "graphite", 0.092)
    box(p, (0.159, 0, 0), (0.078, 0.948, 0.211), "onyx", 0.038)
    beam = group(p)
    for i in range(5):
        loc = (0.196, (i - 2) * 0.167, 0)
        cyl(p, loc, 0.076, 0.018, "tin", r=(0, pi / 2, 0))
        ball(beam, (0.218, loc[1], 0), (0.036, 0.062, 0.062), "beam")
    return beam
