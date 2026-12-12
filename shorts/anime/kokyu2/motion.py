"""南向きの人物。顔の曲面に瞼、虹彩、眉と唇を沿わせる。服の座標系は帯の上で屈む。"""

from math import cos, exp, pi, radians, sin, sqrt, tau

import kit as K
from mathutils import Vector

from landscape import ball, cyl, grid, lathe, line, rgb, ring, stroke

# 上衣・裳・帯・縁・髪・身長倍率
COSTUME = {
    "herbal": ("c17b48", "574c65", "743437", "fff0bc", "462029", 0.921),
    "chief": ("123f4e", "132336", "803647", "gold", "191923", 1.09),
    "lady": ("e85354", "9d223e", "1b786c", "gold", "241329", 1),
    "rival": ("945498", "542551", "db7943", "light", "271832", 0.98),
    "maid": ("85cbbc", "39718a", "b55145", "cream", "301d27", 0.955),
    "porter": ("ac6744", "513937", "2b4047", "d8ab77", "301e26", 1.045),
    "guard": ("446a87", "263550", "642843", "deb279", "1b1720", 1.025),
    "thief": ("303449", "222134", "863444", "59607b", "191726", 1.015),
}
NOBLE = ("lady", "rival", "chief")
MEN = ("guard", "chief", "thief", "porter")


def flower(p, c, r, col="light"):
    x, y, z = c
    for j in range(5):
        t = j * tau / 5
        ball(p, (x + sin(t) * r * 0.56, y, z + cos(t) * r * 0.56), (r * 0.35, r * 0.22, r * 0.56), col, (0, t, 0))
    ball(p, (x, y - 0.22 * r, z), 0.35 * r, "gold")


def complexion(kind):
    if kind in ("porter", "thief"):
        return "d88d66"
    return "fac49f" if kind in MEN else "ffdabd"


def face(p, kind, expression):
    male = kind in MEN
    chief = kind == "chief"
    girl = kind == "herbal"
    lady = kind in ("lady", "rival")
    skin = rgb(complexion(kind))
    blush = rgb("c34f46" if male else "fc8280")

    # 額から顎先まで。男性は下顎角を残して頬から顎への面を広く取る。
    def profile(z):
        h = z / 0.141
        jaw = max(0, -h)
        arc = sqrt(max(0.00001, 1 - h * h))
        w = (0.11 if male else 0.107) * arc
        w *= (1 + 0.065 * jaw - 0.118 * jaw**3) if male else 1 - (0.23 if girl else 0.29) * jaw**1.45
        if chief:
            w *= 1 + 0.091 * exp(-(((jaw - 0.74) / 0.225) ** 2))
        return w, 0.122 * arc, 0.009 - (0.044 if male else 0.04) * jaw**2

    def surface(x, z):
        a = abs(x)
        ridge = exp(-((x / 0.014) ** 2)) * (
            (0.026 if chief else 0.021 if male else 0.015) * exp(-(((z + 0.019) / 0.045) ** 2))
            + 0.016 * exp(-(((z + 0.047) / 0.012) ** 2))
        )
        nose = ridge + 0.005 * exp(-(((a - 0.011) / 0.007) ** 2) - ((z + 0.052) / 0.007) ** 2)
        cheek = 0.006 * exp(-(((a - 0.059) / 0.036) ** 2) - ((z + 0.039) / 0.031) ** 2)
        brow = (0.009 if male else 0.004) * exp(-(((a - 0.04) / 0.039) ** 2) - ((z - 0.018) / 0.016) ** 2)
        socket = 0.006 * exp(-(((a - 0.043) / 0.029) ** 2) - ((z + 0.005) / 0.015) ** 2)
        chin = (0.015 if male else 0.01) * exp(-((a / 0.041) ** 2) - ((z + 0.119) / 0.019) ** 2)
        mouth = 0.009 * exp(-((x / 0.038) ** 2) - ((z + 0.078) / 0.021) ** 2)
        return nose + cheek + mouth + chin + brow - socket

    def front(x, z):
        w, d, y = profile(z)
        return y - d * sqrt(max(0, 1 - (x / w) ** 2)) - surface(x, z)

    rows, colors = [], []
    for j in range(97):
        z = 0.141 * sin(pi * (j / 96 - 0.5))
        w, d, y = profile(z)
        row = []
        for i in range(128):
            a = tau * i / 128
            x = w * sin(a)
            row.append((x, y - d * cos(a) - (surface(x, z) if cos(a) > 0 else 0), z))
            q = abs(x)
            mix, shade = 0, 1
            if cos(a) > 0:
                mix = (
                    (0.12 if male else 0.31) * exp(-(((q - 0.06) / 0.031) ** 2) - ((z + 0.04) / 0.018) ** 2)
                    + 0.22 * exp(-(((q - 0.05) / 0.036) ** 2) - ((z - 0.005) / 0.016) ** 2)
                    + 0.14 * exp(-((x / 0.017) ** 2) - ((z + 0.049) / 0.012) ** 2)
                )
                shade -= 0.19 * exp(-(((q - 0.042) / 0.032) ** 2) - ((z - 0.002) / 0.016) ** 2)
                shade -= 0.15 * exp(-((x / 0.019) ** 2) - ((z + 0.057) / 0.006) ** 2)
                shade -= 0.13 * exp(-((x / 0.018) ** 2) - ((z + 0.091) / 0.006) ** 2)
                shade += 0.095 * exp(-((x / 0.006) ** 2) - ((z + 0.023) / 0.032) ** 2)
            colors.append(tuple(shade * c for c in K.lerp(skin, blush, mix)))
        rows.append(row)
    grid(p, rows, "skin", True, colors)
    iris = rgb("347276" if chief else "ad5623" if girl else "854137" if lady else "603735")
    for s in (-1, 1):
        ball(p, (s * 0.103, 0.002, -0.031), (0.019, 0.014, 0.031), complexion(kind))
        ball(p, (s * 0.112, -0.01, -0.03), (0.008, 0.003, 0.018), "da8869")
        if lady or girl:
            line(p, [(s * 0.112, -0.01, -0.054), (s * 0.112, -0.01, -0.097 if lady else -0.071)], 0.0016, "gold")
            ball(p, (s * 0.112, -0.01, -0.056), 0.005, "light")
            ball(
                p,
                (s * 0.112, -0.01, -0.094 if lady else -0.071),
                (0.007, 0.007, 0.013 if lady else 0.008),
                "jade" if lady else "pearl",
            )

        def eye(u, v, s=s):
            x = s * (0.018 + (0.049 if male else 0.052) * u)
            curve = max(0, sin(pi * u)) ** 0.79
            opening = 0.014 if chief else 0.016 if male else 0.024 if girl else 0.019
            z = (
                -0.012
                + (0.009 if lady else 0.004 if chief else 0.006) * u
                + curve * opening * (v - 0.42 + 0.11 * (0.5 - u))
            )
            return x, front(x, z) - 0.0011 - 0.005 * curve * sin(pi * v), z

        rows, colors = [], []
        for j in range(21):
            row = []
            for i in range(65):
                x, y, z = eye(i / 64, j / 20)
                row.append((x, y, z))
                size = 0.0106 if male else 0.0132 if girl else 0.0116
                dx = (s * x - (0.041 if male else 0.042)) / size
                h = (z + 0.006) / size
                r = sqrt(dx * dx + h * h)
                col = (0.95, 0.86, 0.8)
                if r < 1:
                    k = min(1, max(0, (1 - r) * 6)) * min(1, max(0, (r - 0.35) * 9)) * max(0.08, 0.56 - h)
                    col = tuple(0.009 + k * c * (1 + 0.15 * cos(38 * dx)) for c in iris)
                colors.append(tuple(c * (1 - 0.46 * (j / 20) ** 3) for c in col))
            rows.append(row)
        grid(p, rows, "iris", colors=colors)
        for u, r in ((0.46 - s * 0.083, 0.00245), (0.46 + s * 0.12, 0.001)):
            x, y, z = eye(u, 0.67 if r > 0.002 else 0.32)
            ball(p, (x, y - 0.0007, z), r, "glint")
        for v in (0, 1):
            path = []
            crease = []
            for i in range(17):
                u = i / 16
                x, y, z = eye(u, v)
                thickness = (0.0016 if male else 0.00225) if v else 0.00045
                path.append((x, y, z, 0.00023 + thickness * sin(u * pi * 0.85)))
                z += 0.0055 + 0.001 * sin(pi * u)
                crease.append((x, front(x, z) - 0.00065, z, 0.0007 * sin(pi * u)))
            if v:
                x = s * (0.071 if male else 0.078)
                z = path[-1][2] + (0.002 if male else 0.005)
                path.append((x, front(x, z) - 0.001, z, 0))
                stroke(p, crease, "ad6755", 0.55, 6, 2)
                if not male:
                    for i in (13, 15):
                        x, y, z, _ = path[i]
                        stroke(p, [(x, y, z, 0.001), (x + 0.005 * s, y + 0.002, z + 0.005, 0)], "301520", n=6)
            stroke(p, path, "160e18" if v else "88453c", n=8, steps=2)
        brow = []
        for i in range(15):
            u = i / 14
            x = s * ((0.013 if chief else 0.018) + 0.061 * u)
            z = (
                (0.012 if male else 0.019)
                + (0.011 if male else 0.004) * u
                + (0.004 if male else 0.007) * sin(pi * u)
            )
            z += {"angry": -0.012, "worry": 0.009}.get(expression, 0) * (1 - 1.65 * u)
            if girl and s == 1:
                z += 0.004 * (1 - u)
            width = (0.0052 if chief else 0.0035 if male else 0.0029) * (1 - u**3) * min(1, 0.47 + 6 * u)
            brow.append((x, front(x, z) - 0.001, z, width))
        stroke(p, brow, "241722" if male else "49232b", 0.39, 10, 2)
        stroke(
            p,
            [
                (s * x, front(x, z) - 0.0006, z, w)
                for x, z, w in [(0.004, -0.055, 0), (0.009, -0.054, 0.0011), (0.012, -0.055, 0)]
            ],
            "a65546",
            0.65,
        )
    # 唇は口角で上下の面を合わせ、中央の山と下唇に丸みを持たせる
    for side in (-1, 1):
        rows = []
        seam = []
        for j in range(7):
            v = j / 6
            row = []
            for i in range(-20, 21):
                u = i / 20
                x = (0.031 if chief else 0.028 if male else 0.024) * u
                f = 1 - u * u
                z = -0.079 + (-0.003 if expression else 0.001 if chief else 0.004) * u * u
                z += 0.0008 * sin(abs(u) * tau)
                if j == 0:
                    seam.append((x, front(x, z) - 0.003 * f - 0.001, z, 0.0008 * f))
                z += side * v * f * (0.005 if side == 1 else 0.007) * (0.46 if chief else 0.65 if male else 1)
                if side == 1:
                    z += v * f * 0.002 * sin(abs(u) * tau)
                row.append((x, front(x, z) - 0.0005 - f * (0.003 * (1 - v) + 0.0025 * sin(pi * v)), z))
            rows.append(row)
        grid(
            p,
            rows,
            (
                ("b46351" if male else "ad3044" if lady else "bc5655")
                if side == 1
                else ("e6987a" if male else "ed7273")
            ),
        )
    stroke(p, seam, "652635", 0.65, 6, 1)
    if lady:
        flower(p, (0, front(0, 0.041) - 0.001, 0.041), 0.006, "red")
    if kind == "thief":
        lathe(
            p,
            [
                (-0.15, 0.054, 0.078, 0, 0, -0.019),
                (-0.105, 0.092, 0.114),
                (-0.075, 0.104, 0.126),
                (-0.048, 0.114, 0.145),
                (-0.036, 0.112, 0.141),
            ],
            "222233",
        )


def lock(p, path, hair, depth=0.55, sheen=1):
    """頭の曲面に沿って扁平な房を送り、房の中にも細い筋と天使の輪を描く。"""
    points = [Vector(v) for v in path]
    rows, colors = [], []
    base = rgb(hair)
    shine = rgb("a4513b" if hair == COSTUME["herbal"][4] else "535374" if hair == "191923" else "713d57")
    prev = None
    for j in range((len(path) - 1) * 6 + 1):
        i = min(len(path) - 2, j // 6)
        a, b, c, d = (points[max(0, min(k, len(points) - 1))] for k in (i - 1, i, i + 1, i + 2))
        t = j / 6 - i
        l, m, n = c - a, 2 * a - 5 * b + 4 * c - d, 3 * (b - c) + d - a
        point = b + 0.5 * t * (l + t * (m + t * n))
        direction = (l + t * (2 * m + 3 * t * n)).xyz.normalized()
        across = direction.cross(point.xyz).normalized()
        if prev is not None and across.dot(prev) < 0:
            across.negate()
        prev = across
        out = across.cross(direction)
        row = []
        for k in range(44):
            angle = tau * k / 44
            trace = 0.5 + 0.28 * sin(12 * angle) + 0.22 * cos(19 * angle)
            loc = point.xyz + max(0.00006, point.w) * (1 + 0.065 * trace) * (
                across * sin(angle) + out * depth * cos(angle)
            )
            row.append(loc)
            h = loc.z - 0.028 * cos(1.45 * loc.x / 0.11) + 0.004 * trace
            band = 0.58 * exp(-(((h - 0.047) / 0.017) ** 2)) + 0.16 * exp(-(((h - 0.094) / 0.032) ** 2))
            colors.append(K.lerp(base, shine, sheen * (0.025 + band) * (0.095 + 1.14 * trace)))
        rows.append(row)
    grid(p, rows, "locks", True, colors)


def coiffure(p, kind, hair):
    lady = kind in ("lady", "rival")
    girl = kind == "herbal"
    male = kind in MEN
    rows = []
    for j in range(26):
        row = []
        for i in range(80):
            t = tau * i / 80
            a = (1.85 - 0.76 * cos(t) - 0.12 * cos(2 * t)) * (1 - j / 25)
            row.append((0.116 * sin(t) * sin(a), 0.011 - 0.133 * cos(t) * sin(a), 0.152 * cos(a)))
        rows.append(row)
    grid(p, rows, hair, True)
    part = 0.036 if girl else -0.018 if kind == "chief" else 0
    for s in (-1, 1):
        for i in reversed(range(5)):
            h = (i / 4) ** (1.21 if s > 0 else 0.91)
            lift = 0.012 if male else -0.009 if girl and s < 0 else 0
            lock(
                p,
                [
                    (
                        part * (1 - h * 0.6) - s * 0.007,
                        -0.089 + 0.092 * h,
                        0.096 + 0.061 * h + 0.012 * sin(pi * h),
                        0.014,
                    ),
                    (
                        s * 0.041 + 0.44 * part,
                        -0.108 + 0.089 * h,
                        0.078 + 0.068 * h + 0.014 * sin(pi * h) + lift * (1 - h),
                        0.023,
                    ),
                    (s * (0.082 - 0.005 * h), -0.085 + 0.098 * h, 0.055 + 0.065 * h + lift * (1 - h), 0.024),
                    (s * (0.109 - 0.018 * h), -0.044 + 0.092 * h, 0.035 + 0.057 * h, 0.022),
                    (s * (0.111 - 0.032 * h), 0.016 + 0.063 * h, 0.022 + 0.041 * h, 0.021),
                    (s * 0.065, 0.109, 0.012 + 0.052 * h, 0.016),
                    (0, 0.132, -0.017 + 0.08 * h, 0.001),
                ],
                hair,
                0.53,
            )
        for i in range(2 if not male else 1):
            offset = i * 0.009
            lock(
                p,
                [
                    (part, -0.095, 0.105, 0.003),
                    (part * 0.43 + s * 0.044, -0.112, 0.066 - offset + (0.016 if male else 0), 0.009 - i * 0.006),
                    (s * 0.077, -0.095, 0.049 - offset, 0.007 - i * 0.005),
                    (s * 0.097, -0.063, 0.021 - 2 * offset, 0.004 - i * 0.003),
                    (s * 0.098, -0.052, -0.024 - 2 * offset, 0),
                ],
                hair,
                0.7,
            )
        if not male:
            # 一、二本を額に沿って遊ばせる
            lock(
                p,
                [
                    (part, -0.097, 0.1, 0.001),
                    (part * 0.62 + s * 0.037, -0.116, 0.065, 0.0024),
                    (s * 0.074, -0.1, 0.044, 0.002),
                    (s * 0.097, -0.073, 0.03, 0.0012),
                    (s * 0.105, -0.05, -0.003, 0),
                ],
                hair,
                0.6,
            )
        length = 0.121 if girl else 0.063 if male else 0.159
        for i in range(3 if not male else 2):
            r = (0.012 if not male else 0.009) / (i + 1) ** 1.6
            lock(
                p,
                [
                    (s * 0.098, -0.059, 0.054, r),
                    (s * (0.107 + i * 0.004), -0.046 + i * 0.005, 0.012, r * 1.16),
                    (s * (0.101 + i * 0.008), -0.046 - i * 0.004, -length * 0.44, r * 0.69),
                    (s * (0.097 + i * 0.004), -0.051 - i * 0.008, -length * 0.83, r * 0.42),
                    (s * (0.083 + i * 0.011), -0.067, -length * (1.05 + 0.06 * s - 0.044 * i), 0),
                ],
                hair,
                0.7,
            )
    if kind == "guard":
        lathe(p, [(0.104, 0.094), (0.139, 0.095), (0.191, 0.067), (0.205, 0.001)], "132132")
        ring(p, (0, 0, 0.131), 0.098, 0.004, "deb279")
        ball(p, (0, -0.091, 0.149), 0.012, "deb279")
        for s in (-1, 1):
            stroke(
                p,
                [
                    (s * 0.061, 0.04, 0.135, 0.021),
                    (s * 0.139, 0.069, 0.109, 0.018),
                    (s * 0.167, 0.074, 0.064, 0.002),
                ],
                "132132",
            )
    elif kind == "chief":
        lathe(
            p,
            [(0.127, 0.095, 0.094), (0.153, 0.092, 0.091), (0.167, 0.065), (0.235, 0.051), (0.244, 0.001)],
            "132132",
        )
        for z, r in ((0.141, 0.095), (0.157, 0.087), (0.231, 0.054)):
            ring(p, (0, 0, z), r, 0.004, "gold")
        for s in (-1, 1):
            stroke(p, [(0, 0, 0.162, 0.006), (s * 0.112, 0, 0.172, 0.008), (s * 0.173, 0.02, 0.18, 0.0001)], "gold")
            for i in range(4):
                line(
                    p,
                    [(s * i * 0.015, -0.065 + i * 0.004, 0.167), (s * i * 0.012, -0.054 + i * 0.005, 0.235)],
                    0.002,
                    "gold",
                )
        ball(p, (0, -0.071, 0.191), (0.019, 0.008, 0.029), "gold")
        ball(p, (0, -0.079, 0.191), (0.013, 0.007, 0.02), "jade")
        ball(p, (0, 0, 0.25), 0.019, "pearl")
    elif girl:
        # 栗色の斜め分け。襟足の低い位置で編み込みを輪にし、竹のへらで束ねる
        ball(p, (0.042, 0.116, -0.059), (0.092, 0.083, 0.085), hair)
        for i in range(12):
            t = tau * i / 12
            lock(
                p,
                [
                    (0.048 + r * sin(t + a), y, -0.059 + r * 0.88 * cos(t + a), w)
                    for r, a, y, w in [
                        (0.046, -0.38, 0.055, 0.009),
                        (0.091, -0.22, 0.075, 0.024),
                        (0.099, 0, 0.121, 0.029),
                        (0.069, 0.26, 0.178, 0.028),
                        (0.012, 0.4, 0.196, 0.008),
                    ]
                ],
                hair,
                0.86,
            )
        stroke(
            p,
            [
                (0.015, 0.166, -0.09, 0.004),
                (0.111, 0.078, 0.012, 0.005),
                (0.161, 0.045, 0.069, 0.01),
                (0.167, 0.04, 0.075, 0.001),
            ],
            "b87d3d",
        )
        line(p, [(0.145, 0.056, 0.06), (0.132, -0.064, 0.049)], 0.003, "gold")
        for x, z, r in [(0.154, 0.065, 0.012), (0.126, 0.079, 0.014), (0.132, 0.047, 0.028)]:
            flower(p, (x, -0.071, z), r, "white")
            for j in range(5):
                a = tau * j / 5
                ball(p, (x + sin(a) * r * 0.32, -0.071 - r * 0.29, z + cos(a) * r * 0.32), r * 0.096, "light")
        line(p, [(0.12, -0.016, 0.041), (0.131, -0.013, -0.018)], 0.0015, "gold")
        ball(p, (0.131, -0.013, -0.022), 0.006, "apricot")
    else:
        ball(p, (0, 0.055, 0.154), (0.092 if lady else 0.065, 0.072, 0.078 if lady else 0.056), hair)
        ring(p, (0, 0.046, 0.16), 0.071, 0.009, "gold" if lady else "lacquer")
        for j in range(10):
            t = tau * j / 10
            w = 0.094 if lady else 0.064
            lock(
                p,
                [
                    (w * sin(t + a) * r, 0.055 - 0.075 * cos(t + a) * r, 0.15 + h * w, b * w)
                    for a, r, h, b in [
                        (-0.8, 0.65, -0.45, 0.13),
                        (-0.47, 1, 0.1, 0.34),
                        (0.1, 0.8, 0.6, 0.33),
                        (0.6, 0.2, 0.81, 0.19),
                        (1, 0, 0.8, 0.02),
                    ]
                ],
                hair,
            )
        if lady:
            for i in range(-3, 4):
                x = i * 0.034
                z = 0.194 - 0.013 * abs(i)
                stroke(p, [(x * 0.65, -0.074, 0.108, 0.002), (x, -0.064, z, 0.003)], "gold")
                flower(p, (x, -0.069, z), 0.022 if i else 0.032, "light")
                ball(p, (x, -0.079, z), 0.009, "jade" if i else "red")
            for s in (-1, 1):
                flower(p, (s * 0.108, -0.036, 0.101), 0.039, "rose")
                for i in range(3):
                    x = s * (0.131 + 0.009 * i)
                    line(
                        p, [(s * 0.106, -0.046, 0.115), (x, -0.031, 0.099), (x, -0.031, -0.02 * i)], 0.0017, "gold"
                    )
                    for j in range(4):
                        ball(p, (x, -0.031, 0.077 - 0.019 * j - 0.02 * i), 0.003, "light" if j % 2 else "pearl")
                    ball(p, (x, -0.031, -0.02 * i), (0.005, 0.005, 0.01), "pearl")
                    ball(p, (x, -0.031, -0.02 * i - 0.012), 0.003, "jade")
    if kind in ("porter", "thief"):
        lathe(
            p,
            [(0.05, 0.125, 0.13), (0.056, 0.131, 0.132), (0.078, 0.122, 0.122), (0.083, 0.117, 0.115)],
            "952b22" if kind == "porter" else "ink",
        )


def spray(p, point, trim, petal):
    """曲面上に茎、葉、花びらを直接縫い付ける。"""
    stem = lambda u: 0.012 * sin(1.8 * pi * u)
    line(p, [point(stem(j / 20), j * 0.006) for j in range(21)], 0.0012, trim)
    for i in range(5):
        y = 0.015 + i * 0.017
        x = stem(y / 0.12)
        s = (-1) ** i
        for a in (-1, 1):
            grid(
                p,
                [
                    [
                        point(
                            x + s * (0.024 * u + 0.004 * v * sin(pi * u)),
                            y + a * (0.016 * u - 0.004 * v * sin(pi * u)),
                        )
                        for v in (-1, 0, 1)
                    ]
                    for u in [j / 6 for j in range(7)]
                ],
                trim,
            )
    for x, y, r in [(0, 0.118, 0.017), (-0.018, 0.057, 0.011), (0.019, 0.026, 0.009)]:
        for j in range(5):
            a = tau * j / 5
            grid(
                p,
                [
                    [
                        point(x + r * u * sin(a + v * (1 - u**6)), y + r * u * cos(a + v * (1 - u**6)))
                        for v in (-0.45, 0, 0.45)
                    ]
                    for u in (0, 0.74, 1)
                ],
                petal,
            )
        ball(p, point(x, y), 0.0036, trim)


def robe(p, kind, w, top, sash, trim):
    noble = kind in NOBLE
    waist = 0.131 if kind in MEN else 0.115
    # 胸の断面を共用して襟の縁と刺繍を布地から離さない。
    sections = [
        (0.905, waist + 0.007, 0.099),
        (0.955, waist, 0.085),
        (1.006, waist + 0.002, 0.091),
        (1.08, waist + 0.017, 0.102),
        (1.157, w - 0.007, 0.119),
        (1.208, w, 0.122),
        (1.257, w + 0.011, 0.106),
        (1.301, w, 0.09),
        (1.329, w - 0.032, 0.081),
        (1.351, 0.076, 0.064),
        (1.366, 0.062 if kind in MEN else 0.048, 0.063 if kind in MEN else 0.05),
    ]

    def radius(z):
        for (a, r, d), (b, q, e) in zip(sections, sections[1:]):
            if z <= b:
                return K.lerp((r, d), (q, e), (z - a) / (b - a))
        return sections[-1][1:]

    def surface(z, t, offset=0):
        r, d = radius(z)
        tuck = 0.0035 * sin(t * 16 - 6 * z) * exp(-(((z - 1.039) / 0.104) ** 2))
        return ((r + offset + tuck) * sin(t), -(d + offset + tuck) * cos(t), z)

    heights = sorted([z for z, r, d in sections] + [1.015 + i * 0.012 for i in range(12)])
    grid(p, [[surface(z, tau * j / 112) for j in range(112)] for z in heights], top, True)

    # 交領。白い内襟、色襟、極細の二本の縁を一緒に折り返す。
    def cross_angle(z):
        r, d = radius(z)
        x = (z - 1.215) * 0.82
        if x > 0:
            x = x / (1 + (x / 0.068) ** 3) ** (1 / 3)
        return max(-1.27, min(1.53, x / r))

    # 襟の内側を白絹で包み、首まわりに立ち上げる。
    grid(
        p,
        [
            [surface(z, (i / 16 - 1) * cross_angle(z), 0.001) for i in range(33)]
            for z in [1.215 + 0.151 * j / 28 for j in range(29)]
        ],
        "cream",
    )
    n = 0.062 if kind in MEN else 0.048
    lathe(
        p,
        [
            (1.354, n + 0.002, n + 0.002),
            (1.368, n + 0.002, n + 0.003),
            (1.378, n, n + 0.001),
            (1.378, n - 0.006, n - 0.005),
        ],
        "cream",
    )
    for s in (-1, 1):

        def lapel(z, u):
            r, d = radius(z)
            t = cross_angle(z)
            width = 0.067 if noble else 0.051
            return surface(
                z,
                s * (t + u * width / r),
                0.008 + 0.0035 * s * exp(-(((z - 1.215) / 0.072) ** 2)) + 0.002 * cos(u * pi),
            )

        for a, b, col in [
            (-0.54, -0.32, "white"),
            (-0.32, -0.26, trim),
            (-0.26, 0.31, sash),
            (0.31, 0.35, trim),
            (0.35, 0.46, sash),
            (0.46, 0.51, trim),
        ]:
            grid(
                p, [[lapel(0.993 + j * 0.373 / 60, a + (b - a) * i / 6) for i in range(7)] for j in range(61)], col
            )
        if noble:
            spray(
                p,
                lambda x, y: surface(1.151 + y, s * (0.76 + x / w), 0.0018),
                trim,
                "light" if kind == "chief" else "cream",
            )
    # 帯の上下を締め、結び目の両側に輪をつくる。
    for a, b, m in [(0.895, 0.902, trim), (0.902, 0.99, sash), (0.99, 0.998, trim)]:
        lathe(
            p,
            [
                (z, waist + 0.014 + 0.077 * abs(z - 0.948), 0.099 + 0.18 * abs(z - 0.948))
                for z in (a, (a + b) * 0.5, b)
            ],
            m,
            64,
        )
    for s in (-1, 1):
        stroke(
            p,
            [
                (0, -0.108, 0.94, 0.014),
                (s * 0.042, -0.118, 0.966, 0.015),
                (s * 0.065, -0.108, 0.962, 0.013),
                (s * 0.058, -0.114, 0.946, 0.01),
                (0, -0.117, 0.936, 0.011),
            ],
            sash,
            0.55,
        )
        for z in (0.932, 0.955):
            line(
                p,
                [
                    (s * (waist + 0.014) * sin(t * 0.12), -0.102 * cos(t * 0.12), z + 0.009 * sin(t * 0.19))
                    for t in range(14)
                ],
                0.0025,
                trim,
            )
    ball(p, (0, -0.121, 0.944), (0.029, 0.015, 0.032), trim if noble else sash)
    if noble:
        ball(p, (0, -0.132, 0.944), (0.021, 0.009, 0.024), "jade")


def pleats(p, kind, hem, skirt, sash, top, trim):
    noble = kind in NOBLE
    waist = 0.129 if kind in MEN else 0.115

    def surface(z, t, offset=0):
        u = 1 - z
        radius = waist + (hem - waist) * u**1.22 + 0.018 * exp(-(((z - 0.78) / 0.14) ** 2))
        radius -= 0.031 * K.smooth((z - 0.795) / 0.131)
        angle = t + 0.062 * sin(z * 3 + t * 3)
        f = 16 * angle
        fold = (0.001 + 0.014 * u) * (sin(f) + 0.33 * sin(2 * f + 0.7) + 0.2 * sin(7 * t))
        r = radius + fold + offset
        return (r * sin(t), -r * 0.82 * cos(t), z - 0.97 + 0.005 * u * cos(5 * t))

    for a, b, m in [
        (0.061, 0.068, trim),
        (0.068, 0.112, sash),
        (0.112, 0.117, trim),
        (0.117, 0.125, skirt),
        (0.125, 0.128, trim),
        (0.128, 0.935, skirt),
    ]:
        steps = max(1, int(28 * (b - a)))
        grid(
            p,
            [
                [surface(a + (b - a) * j / steps, tau * i / 160) for i in range(160)]
                for j in range(steps + 1)
            ],
            m,
            True,
        )
    for s in (-1, 1):

        def ribbon(z, a):
            t = 0.128 + 0.39 * (1 - z) + 0.034 * sin(8 * z) + a * 0.226
            return surface(z, s * t, 0.016 + 0.005 * cos(a * pi) + 0.026 * K.smooth((z - 0.8) / 0.121))

        low = 0.19 if noble else 0.4
        for a, b, col in [(-0.53, -0.47, trim), (-0.47, 0.47, top), (0.47, 0.53, trim)]:
            grid(
                p,
                [
                    [
                        ribbon(low + (0.936 - low) * j / 32 + 0.019 * (1 - j / 32) * v, v)
                        for v in [a + (b - a) * i / 8 for i in range(9)]
                    ]
                    for j in range(33)
                ],
                col,
            )
        if noble:
            for t in (0.81, 1.26, 1.71):
                spray(p, lambda x, y: surface(0.144 + y, s * (t + x / 0.265), 0.003), trim, "light")


def sleeves(upper, lower, kind, top, sash, trim, skin):
    # 上腕に袖山を丸くかぶせる。前腕のローカルYは常に上向き。
    noble = kind in NOBLE
    work = kind in ("porter", "thief")
    r = 0.078 if kind in MEN else 0.068
    lathe(
        upper,
        [
            (z, r * k, 1.07 * r * k, f)
            for z, k, f in [
                (-1.24, 0.34, 0.001),
                (-1.14, 0.9, 0.003),
                (-1, 1.11, 0.005),
                (-0.76, 1.06, 0.006),
                (-0.4, 1, 0.004),
                (-0.1, 1, 0.001),
                (0.06, 0.93, 0.001),
                (0.16, 0.71, 0),
                (0.214, 0.44, 0),
                (0.23, 0.01, 0),
            ]
        ],
        top,
        64,
        8,
    )
    radius = 0.089 if noble else 0.061 if work else 0.072
    hang = 0.122 if noble else 0.023 if work else 0.045

    def sleeve(u, t, offset=0):
        f = 0.003 * sin(9 * t + 2 * u) + 0.002 * cos(6 * t - 3 * u) + 0.0025 * cos(8 * pi * u - 1.5 * cos(t))
        w = r + (radius - r) * u + f + offset
        bottom = (0.022 + (hang - 0.022) * u**0.8) * (1 - cos(t)) * 0.5
        return (w * sin(t), w * cos(t) - bottom, -u)

    for a, b, m in [
        (0, 0.63, top),
        (0.63, 0.645, trim),
        (0.645, 0.665, top),
        (0.665, 0.681, trim),
        (0.681, 0.806, sash),
        (0.806, 0.826, trim),
    ]:
        steps = max(1, int((b - a) * 24))
        grid(
            lower,
            [
                [sleeve(a + (b - a) * j / steps, i * tau / 72) for i in range(72)]
                for j in range(steps + 1)
            ],
            m,
            True,
        )
    grid(
        lower,
        [
            [sleeve(u, i * tau / 72, d) for i in range(72)]
            for u, d in ((0.826, 0), (0.823, -0.005), (0.74, -0.007), (0.61, -0.009))
        ],
        "301e31",
        True,
    )
    grid(
        lower,
        [
            [sleeve(0.61, i * tau / 72, -0.009) for i in range(72)],
            [(0.039 * sin(i * tau / 72), 0.039 * cos(i * tau / 72), -0.59) for i in range(72)],
        ],
        "301e31",
        True,
    )
    lathe(
        lower,
        [(-0.87, 0.026, 0.026), (-0.839, 0.046, 0.047), (-0.704, 0.055, 0.058), (-0.55, 0.058, 0.061)],
        "cream",
    )
    lathe(lower, [(-1.035, 0.01), (-0.987, 0.023), (-0.95, 0.026), (-0.8, 0.033)], skin)
    if noble:
        for j in range(18):
            line(
                lower,
                [sleeve(0.741 + 0.034 * sin(k * pi / 2), (j + k / 4) * tau / 18, 0.0015) for k in range(5)],
                0.0016,
                trim,
            )


def fingers(p, s, skin, grip):
    # 手首から中手骨に向かって扇形に広げ、指の節ごとに曲げる。
    ball(p, (0, 0.032, 0), (0.026, 0.034, 0.021), skin)
    palm = K.empty(parent=p)
    palm.rotation_euler.x = pi / 2
    lathe(
        palm,
        [
            (-0.058, 0.022, 0.016),
            (-0.034, 0.028, 0.019),
            (-0.006, 0.036, 0.02),
            (0.016, 0.037, 0.017),
            (0.026, 0.032, 0.013),
            (0.031, 0.023, 0.006),
        ],
        skin,
        32,
    )
    for j, length in enumerate((0.069, 0.076, 0.069, 0.055)):
        x = s * (j - 1.5) * 0.017
        r = 0.009 if j != 3 else 0.0078
        y = -(0.019 - 0.004 * abs(j - 1))
        z = 0
        pts = [(x, y, z, r * 1.11)]
        if grip == "vial":
            angles = (0.43, 1.07, 1.65)
        elif grip:
            angles = (0.69, 1.86, 2.86)
        else:
            angles = (0.09 + 0.069 * j, 0.27 + 0.111 * j, 0.42 + 0.102 * j)
        for angle, q, d in zip(angles, (0.45, 0.34, 0.21), (0.97, 0.88, 0.73)):
            x += x * (0.015 if grip else 0.042)
            y -= cos(angle) * length * q
            z -= sin(angle) * length * q
            pts.append((x, y, z, r * d))
        pts.append((x, y - 0.005 * cos(angle), z - 0.005 * sin(angle), 0))
        stroke(p, pts, skin, 0.94, 10, 4)
        if not grip:
            ball(p, (x, y + 0.005, z + r * 1.14), (0.0049, 0.007, 0.0016), "f5b99c", (angle, 0, 0))
    stroke(
        p,
        [
            (-s * 0.016, 0.036, -0.002, 0.013),
            (-s * 0.032, 0.013, -0.004, 0.014),
            (-s * 0.042, -0.009, -0.014, 0.011),
            (-s * (0.029 if grip else 0.04), -0.032, -0.026, 0.009),
            (-s * (0.023 if grip else 0.038), -0.038, -0.029, 0),
        ],
        skin,
        0.93,
    )


class Actor:
    def __init__(self, kind, x=0, y=0, yaw=0, expression="", z=0, grips=()):
        self.kind = kind
        top, skirt, sash, trim, hair, self.scale = COSTUME[kind]
        top, skirt, sash = ("silk." + m for m in (top, skirt, sash))
        self.root = K.empty((x, y, z), name=kind)
        self.root.rotation_euler.z = radians(yaw)
        self.root.scale = (self.scale,) * 3
        self.body = K.empty((0, 0, 0.98), self.root, "waist")
        self.chest = K.empty((0, 0, -0.98), self.body)
        p = self.chest
        self.head = K.empty((0, -0.014, 1.525), p, "face")
        self.head.scale = (0.756 if kind in MEN else 0.739, 0.76, 0.76)
        face(self.head, kind, expression)
        coiffure(self.head, kind, hair)
        skin = complexion(kind)
        neck = 0.057 if kind == "chief" else 0.051 if kind in MEN else 0.041
        # 耳の下から鎖骨にかけて、首筋と喉にわずかな起伏を残す。
        rows = []
        for j in range(23):
            z = 1.30 + j * 0.008
            r = neck * (1 + 0.16 * exp(-(((z - 1.30) / 0.045) ** 2)) + 0.11 * exp(-(((z - 1.49) / 0.04) ** 2)))
            row = []
            for i in range(64):
                a = i * tau / 64
                h = min(a, tau - a)
                tendon = exp(-(((h - 0.48 - (z - 1.38) * 7) / 0.22) ** 2))
                throat = exp(-((h / 0.31) ** 2) - ((z - 1.401) / 0.012) ** 2)
                q = r + (0.0026 if kind == "chief" else 0.0011) * (tendon + throat)
                row.append((q * sin(a), -q * cos(a), z))
            rows.append(row)
        grid(p, rows, skin, True)
        w = 0.199 if kind == "chief" else 0.177 if kind in MEN else 0.151
        hem = 0.225 if kind in ("porter", "thief") else 0.326 if kind in NOBLE else 0.269
        self.skirt = K.empty((0, 0, 0.97), self.root)
        pleats(self.skirt, kind, hem, skirt, sash, top, trim)
        robe(p, kind, w, top, sash, trim)
        self.feet = []
        self.legs = []
        for s in (-1, 1):
            foot = K.empty((s * 0.076, 0, 0), self.root)
            self.feet.append(foot)
            ball(foot, (0, -0.051, 0.043), (0.051, 0.118, 0.043), "ink")
            ball(foot, (0, -0.064, 0.019), (0.052, 0.117, 0.019), "231923")
            self.legs.append(cyl(foot, (0, 0, 0.036), 0.037, 0.338, skirt, 0.047))
            ball(foot, (0, -0.145, 0.052), (0.044, 0.042, 0.025), sash)
        if kind == "herbal":
            pouch = K.empty((0.156, -0.118, 0.71), p)
            line(p, [(0.12, -0.09, 0.957), (0.171, -0.118, 0.778)], 0.006, "wood")
            lathe(pouch, [(-0.088, 0.01), (-0.065, 0.073), (0, 0.084), (0.055, 0.034), (0.087, 0.052)], "ddae67")
            ring(pouch, (0, 0, 0.052), 0.035, 0.007, "red")
            for i in range(-2, 3):
                ball(pouch, (i * 0.024, 0, 0.11), (0.018, 0.01, 0.058), "leaf", (0, i * 0.51, 0))
        self.arms = {}
        for s in (-1, 1):
            shoulder = (s * (w - 0.005), 0, 1.26)
            upper = K.empty(shoulder, p)
            lower = K.empty(parent=p)
            hand = K.empty(parent=p)
            self.arms[s] = (upper, lower, hand)
            sleeves(upper, lower, kind, top, sash, trim, skin)
            fingers(hand, s, skin, "vial" if kind == "rival" and s in grips else s in grips)
            self.reach(s, 1, (s * 0.027, -0.197 - 0.021 * s, 1.035 + s * 0.024), rest=True)

    def reach(self, s, f, target, elbow=None, rest=False, pose=None):
        upper, lower, hand = self.arms[s]
        if elbow is None:
            elbow = (s * (0.238 if self.kind in MEN else 0.21), -0.058, 0.971)
        for obj, a, b in ((upper, upper.location, elbow), (lower, elbow, target)):
            d = Vector(b) - Vector(a)
            K.key_loc(obj, f, a)
            obj.rotation_mode = "QUATERNION"
            q = d.to_track_quat("-Z", "Y") if obj == lower else Vector((0, 0, -1)).rotation_difference(d)
            if f > 1 and q.dot(obj.rotation_quaternion) < 0:
                q.negate()
            obj.rotation_quaternion = q
            obj.keyframe_insert("rotation_quaternion", frame=f)
            K.key_scale(obj, f, (1, 1, d.length))
        K.key_loc(hand, f, target)
        if pose is not None:
            K.key_rot(hand, f, pose)
        elif rest:
            K.key_rot(hand, f, (0.17, s * 1.03, -s * 1.43))
        else:
            q = d.to_track_quat("-Y", "Z")
            K.key_rot(hand, f, q.to_euler("XYZ", hand.rotation_euler))
        return hand

    def look(self, f, yaw=0, nod=0, tilt=0, bend=0):
        K.key_rot(self.head, f, tuple(map(radians, (nod, tilt, yaw))))
        K.key_rot(self.body, f, (radians(bend), 0, 0))

    def walk(self, nf, distance, period=31):
        """支持足は床に固定し、逆の足と裾を前へ送る。"""
        start = self.root.location.copy()
        speed = distance / (nf - 1) / self.scale
        # 大股でも脛が裾を抜けないよう、足を出す側だけ膝下を押し広げる。
        folds = []
        for mesh in self.skirt.children:
            mesh.shape_key_add(name="Basis")
            for side in (-1, 1):
                key = mesh.shape_key_add(name="stride")
                folds.append((key, side))
                for v in key.data:
                    x, y, z = v.co
                    weight = K.smooth((-z - 0.46) / 0.39) * K.smooth((0.09 + side * x) / 0.16)
                    v.co.y += 0.224 * weight * y / (abs(y) + 0.022)
        for f in range(1, nf + 1):
            u = (f - 1) / period
            K.key_loc(
                self.root,
                f,
                start + self.root.rotation_euler.to_matrix() @ Vector((0, -speed * (f - 1) * self.scale, 0)),
            )
            K.key_loc(self.body, f, (0.012 * sin(tau * u), 0, 0.98 - 0.019 * (0.5 + 0.5 * cos(2 * tau * u))))
            K.key_rot(self.skirt, f, (0.024 * cos(2 * tau * u), 0.018 * sin(tau * u), 0.046 * sin(tau * u)))
            for i, foot in enumerate(self.feet):
                phase = (u + i * 0.5) % 1
                dy = speed * period * (phase - 0.25 - K.smooth((phase - 0.5) * 2))
                lift = 0.078 * sin(pi * max(0, 2 * phase - 1)) ** 2
                K.key_rot(self.legs[i], f, (1.95 * dy, 0, 0))
                for key, side in folds:
                    if side == 2 * i - 1:
                        key.value = min(1, max(0, (abs(dy) - 0.088) / 0.215))
                        key.keyframe_insert("value", frame=f)
                K.key_loc(foot, f, ((i * 2 - 1) * 0.076, dy, lift))
