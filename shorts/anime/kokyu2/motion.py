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


def face(p, kind, expression):
    male = kind in MEN
    chief = kind == "chief"
    tan = kind in ("porter", "thief")
    lady = kind in ("lady", "rival")
    worry = expression in ("worry", "angry")
    skin = rgb("ce8457" if tan else "ffd3ad" if male else "ffdab8")
    blush = rgb("d05048" if tan else "ff7d7e")

    def profile(z):
        h = z / 0.141
        w = 0.111 * sqrt(max(0.0001, 1 - h * h)) * (1 - (0.025 if male else 0.21) * max(0, -h) ** 1.5)
        d = 0.119 * sqrt(max(0.0001, 1 - h * h))
        return w, d, 0.009 - 0.034 * max(0, -h) ** 2

    def surface(x, z):
        a = abs(x)
        nose = exp(-((x / 0.012) ** 2)) * (
            0.014 * exp(-(((z + 0.02) / 0.044) ** 2)) + 0.014 * exp(-(((z + 0.048) / 0.012) ** 2))
        )
        cheek = 0.006 * exp(-(((a - 0.052) / 0.034) ** 2) - ((z + 0.039) / 0.026) ** 2)
        socket = 0.005 * exp(-(((a - 0.043) / 0.028) ** 2) - ((z + 0.005) / 0.018) ** 2)
        mouth = 0.009 * exp(-((x / 0.038) ** 2) - ((z + 0.079) / 0.026) ** 2)
        return nose + cheek + mouth - socket

    def front(x, z):
        w, d, y = profile(z)
        return y - d * sqrt(max(0, 1 - (x / w) ** 2)) - surface(x, z)

    rows = []
    colors = []
    for j in range(85):
        z = 0.141 * sin(pi * (j / 84 - 0.5))
        w, d, y = profile(z)
        row = []
        for i in range(112):
            a = tau * i / 112
            x = w * sin(a)
            row.append((x, y - d * cos(a) - (surface(x, z) if cos(a) > 0 else 0), z))
            mix = (
                (
                    (0.29 if male else 0.58) * exp(-(((abs(x) - 0.057) / 0.029) ** 2) - ((z + 0.041) / 0.017) ** 2)
                    + 0.29 * exp(-(((abs(x) - 0.05) / 0.034) ** 2) - ((z - 0.006) / 0.017) ** 2)
                    + 0.25 * exp(-((x / 0.018) ** 2) - ((z + 0.05) / 0.016) ** 2)
                )
                if cos(a) > 0
                else 0
            )
            colors.append(K.lerp(skin, blush, mix))
        rows.append(row)
    grid(p, rows, "skin", True, colors)
    iris = rgb("29716a" if chief else "a95822" if kind == "herbal" else "713644")
    for s in (-1, 1):
        ball(p, (s * 0.104, 0.002, -0.032), (0.019, 0.014, 0.031), "e99b7a")
        if lady or kind == "herbal":
            for i in range(3 if lady else 1):
                ball(p, (s * 0.112, -0.01, -0.059 - i * 0.011), 0.006, "gold")
            ball(
                p,
                (s * 0.112, -0.01, -0.095 if lady else -0.072),
                (0.008, 0.008, 0.013),
                "jade" if lady else "pearl",
            )

        def eye(u, v, s=s):
            x = s * (0.017 + 0.054 * u)
            curve = max(0, sin(pi * u)) ** 0.77
            z = -0.012 + 0.009 * u + curve * ((0.021 if male else 0.027) * v - (0.009 if male else 0.012))
            return x, front(x, z) - 0.001 - 0.007 * curve * sin(pi * v), z

        rows = []
        colors = []
        for j in range(17):
            row = []
            for i in range(49):
                x, y, z = eye(i / 48, j / 16)
                row.append((x, y, z))
                dx = (s * x - 0.041) / (0.012 if male else 0.014)
                h = (z + 0.006) / (0.013 if male else 0.015)
                r = sqrt(dx**2 + h * h)
                col = (0.94, 0.828, 0.74)
                if r < 1:
                    k = min(1, max(0, (1 - r) * 7)) * min(1, max(0, (r - 0.34) * 6)) * max(0, 0.62 - h)
                    col = tuple(0.009 + k * c for c in iris)
                colors.append(tuple(v * (1 - 0.36 * (j / 16) ** 4) for v in col))
            rows.append(row)
        grid(p, rows, "iris", colors=colors)
        for u, r in ((0.45 - s * 0.09, 0.0033), (0.45 + s * 0.13, 0.0015)):
            x, y, z = eye(u, 0.64 if r > 0.002 else 0.32)
            ball(p, (x, y - 0.0006, z), r, "glint")
        for v in (0, 1):
            path = [(*eye(i / 10, v), 0.00034 + (0.00245 if v else 0.0006) * sin(i * pi / 12)) for i in range(11)]
            if v and not male:
                path.append((s * 0.08, front(0.08, 0.003) - 0.002, 0.003, 0.0001))
            stroke(p, path, "170f1a" if v else "994843")
        points = []
        for i in range(7):
            u = i / 6
            x = s * (0.019 + 0.058 * u)
            z = 0.019 + (0.008 if male else 0.005) * u + 0.005 * sin(pi * u)
            z += {"angry": -0.014, "worry": 0.011}.get(expression, 0) * (1 - 1.6 * u)
            points.append((x, front(x, z) - 0.001, z, (0.0042 if male else 0.003) * (1 - u**3)))
        stroke(p, points, "39202a")
        x = s * 0.008
        ball(p, (x, front(x, -0.054), -0.054), (0.0025, 0.00065, 0.001), "b96857")
    for k in (1, -1, 0):
        pts = []
        for i in range(-6, 7):
            u = i / 6
            x = 0.024 * u
            z = -0.078 + (-0.004 if worry else 0.004) * u * u + k * 0.003 * (1 - u * u)
            if k == 1:
                z += 0.0016 * sin(abs(u) * pi * 2)
            pts.append((x, front(x, z) - 0.0015, z, ((0.0025 if male else 0.0036) if k else 0.001) * (1 - u**2)))
        stroke(p, pts, (("a8544a" if male else "9a3541") if k == 1 else "e67469") if k else "671931", 0.8)
    if lady:
        flower(p, (0, -0.112, 0.042), 0.007, "red")
    if kind == "thief":
        lathe(
            p,
            [
                (-0.149, 0.048, 0.074, 0, 0, -0.015),
                (-0.085, 0.101, 0.116),
                (-0.036, 0.114, 0.142),
                (-0.029, 0.111, 0.135),
            ],
            "222233",
        )


def coiffure(p, kind, hair):
    lady = kind in ("lady", "rival")
    girl = kind == "herbal"
    # 弧を描く生え際から後頭部へ
    rows = []
    for j in range(25):
        row = []
        for i in range(72):
            t = tau * i / 72
            a = (1.83 - 0.71 * cos(t) - 0.16 * cos(2 * t)) * (1 - j / 25)
            row.append((0.121 * sin(t) * sin(a), 0.011 - 0.135 * cos(t) * sin(a), 0.159 * cos(a)))
        rows.append(row)
    rows.append([(0, 0.011, 0.159)] * 72)
    grid(p, rows, hair, True)
    part = 0.041 if girl else -0.012 if kind == "chief" else 0
    for s in (-1, 1):
        for i in range(4):
            a = i * 0.008
            pts = [
                (part, -0.07 + a, 0.106 + a, 0.026),
                (s * 0.056, -0.094 + 1.3 * a, 0.084 + a, 0.031),
                (s * 0.099, -0.055 + a, 0.043 + a, 0.024),
                (s * 0.11, 0.008, 0.022 + a, 0.016),
                (s * 0.07, 0.098, 0.044 + a, 0.004),
            ]
            stroke(p, pts, hair, 0.74, 14)
            if i == 0:
                stroke(
                    p,
                    [
                        (part, -0.109, 0.087, 0.008),
                        (s * 0.055, -0.111, 0.065, 0.009),
                        (s * 0.089, -0.079, 0.038, 0.006),
                        (s * 0.101, -0.047, -0.01, 0.0001),
                    ],
                    hair,
                )
        length = 0.155 if girl else 0.105 if kind in MEN else 0.206
        stroke(
            p,
            [
                (s * 0.094, -0.05, 0.05, 0.018),
                (s * 0.102, -0.037, -0.014, 0.012),
                (s * 0.099, -0.039, -length * 0.7, 0.007),
                (s * 0.084, -0.06, -length, 0),
            ],
            hair,
            0.74,
        )
    if kind == "guard":
        lathe(p, [(0.104, 0.094), (0.139, 0.095), (0.191, 0.067), (0.205, 0.001)], "132132")
        ring(p, (0, 0, 0.126), 0.094, 0.005, "deb279")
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
            [(0.127, 0.085, 0.083), (0.153, 0.086, 0.08), (0.167, 0.065), (0.235, 0.051), (0.244, 0.001)],
            "132132",
        )
        for z, r in ((0.141, 0.086), (0.157, 0.08), (0.231, 0.054)):
            ring(p, (0, 0, z), r, 0.004, "gold")
        for s in (-1, 1):
            stroke(p, [(0, 0, 0.162, 0.006), (s * 0.112, 0, 0.172, 0.008), (s * 0.19, 0.02, 0.18, 0.002)], "gold")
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
        for i in range(14):
            t = tau * i / 14
            ball(
                p, (0.048 + 0.078 * sin(t), 0.108, -0.059 + 0.068 * cos(t)), (0.034, 0.057, 0.024), hair, (0, t, 0)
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
        flower(p, (0.122, -0.046, 0.049), 0.023, "cream")
        line(p, [(0.12, -0.016, 0.041), (0.131, -0.013, -0.018)], 0.0015, "gold")
        ball(p, (0.131, -0.013, -0.022), 0.006, "apricot")
    else:
        ball(p, (0, 0.055, 0.154), (0.092 if lady else 0.065, 0.072, 0.078 if lady else 0.056), hair)
        ring(p, (0, 0.046, 0.16), 0.071, 0.009, "gold" if lady else "lacquer")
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
                    ball(p, (x, -0.031, -0.02 * i), 0.005, "pearl")
    if kind in ("porter", "thief"):
        ring(p, (0, 0, 0.061), 0.117, 0.016, "952b22" if kind == "porter" else "ink", 1.04)


class Actor:
    def __init__(self, kind, x=0, y=0, yaw=0, expression="", z=0):
        self.kind = kind
        top, skirt, sash, trim, hair, self.scale = COSTUME[kind]
        self.root = K.empty((x, y, z), name=kind)
        self.root.rotation_euler.z = radians(yaw)
        self.root.scale = (self.scale,) * 3
        self.body = K.empty((0, 0, 0.98), self.root, "waist")
        self.chest = K.empty((0, 0, -0.98), self.body)
        p = self.chest
        self.head = K.empty((0, -0.017, 1.51), p, "face")
        face(self.head, kind, expression)
        coiffure(self.head, kind, hair)
        skin = "ce8457" if kind in ("porter", "thief") else "ffceaa"
        cyl(p, (0, 0, 1.26), 0.071, 0.194, skin, 0.055)
        noble = kind in NOBLE
        w = 0.204 if kind in MEN else 0.173
        hem = 0.24 if kind in ("porter", "thief") else 0.30 if not noble else 0.35
        self.skirt = K.empty((0, 0, 0.97), self.root)

        def skirt_row(z, r):
            return (z - 0.97, r, r * 0.85, 0.015 * (1 - z))

        for a, b, m in [(0.075, 0.09, trim), (0.09, 0.127, sash), (0.127, 0.134, trim), (0.134, 0.93, skirt)]:
            lathe(
                self.skirt,
                [skirt_row(h, 0.149 + (hem - 0.149) * (1 - h) ** 1.44) for h in (a, (a + b) * 0.5, b)],
                m,
                96,
                16,
            )
        self.feet = []
        for s in (-1, 1):
            foot = K.empty((s * 0.092, 0, 0), self.root)
            self.feet.append(foot)
            ball(foot, (0, -0.049, 0.054), (0.064, 0.133, 0.054), "ink")
            cyl(foot, (0, 0, 0.05), 0.051, 0.243, skirt)
            ball(foot, (0, -0.159, 0.065), (0.047, 0.036, 0.028), sash)
        lathe(
            p,
            [
                (0.881, 0.17, 0.118),
                (0.961, 0.143, 0.101),
                (1.055, 0.158, 0.113),
                (1.174, w, 0.134),
                (1.256, w + 0.009, 0.109),
                (1.307, w - 0.038, 0.088),
                (1.33, 0.071, 0.078),
                (1.33, 0.043, 0.056),
            ],
            top,
        )
        # 交領。左右の合わせと下着の白い襟を別々に縫う。
        for s in (-1, 1):
            pts = [
                (s * 0.066, -0.018, 1.351),
                (s * 0.071, -0.084, 1.304),
                (s * 0.038, -0.123, 1.236),
                (-s * 0.022, -0.142, 1.165),
                (-s * 0.103, -0.101, 1.075),
                (-s * 0.131, -0.069, 0.996),
            ]
            for dx, dy, r, m in [
                (-0.017, 0, 0.024, "cream"),
                (0.014, -0.006, 0.033, sash),
                (-0.009, -0.01, 0.006, trim),
                (0.042, -0.009, 0.004, trim),
            ]:
                stroke(p, [(x + s * dx, y + dy - 0.011 * s, h, r) for x, y, h in pts], m, 0.28)
        for a, b, m in [(0.881, 0.899, trim), (0.899, 0.996, sash), (0.996, 1.01, trim)]:
            lathe(p, [(a, 0.171, 0.125), (b, 0.17, 0.124)], m)
        for s in (-1, 1):
            stroke(
                p,
                [
                    (0, -0.128, 0.94, 0.03),
                    (0.068 * s, -0.15, 0.75, 0.035),
                    (0.09 * s, -0.205 if noble else -0.187, 0.51, 0.034),
                    (0.127 * s, -hem * 0.73, 0.303, 0.032),
                ],
                top,
                0.1,
            )
            if noble:
                for i in range(4):
                    flower(p, (s * (0.046 + 0.012 * i), -0.131 + i * 0.001, 0.945), 0.011, trim)
                for i in range(3):
                    flower(p, (s * (0.118 + 0.009 * i), -0.112 + i * 0.008, 1.172 + i * 0.028), 0.012, "light")
        ball(p, (0, -0.134, 0.946), (0.047, 0.016, 0.048), trim)
        ball(p, (0, -0.149, 0.946), (0.034, 0.008, 0.034), "jade" if noble else sash)
        if kind == "herbal":
            pouch = K.empty((0.171, -0.118, 0.71), p)
            line(p, [(0.145, -0.09, 0.957), (0.171, -0.118, 0.778)], 0.006, "wood")
            lathe(pouch, [(-0.088, 0.01), (-0.065, 0.073), (0, 0.084), (0.055, 0.034), (0.087, 0.052)], "ddae67")
            ring(pouch, (0, 0, 0.052), 0.035, 0.007, "red")
            for i in range(-2, 3):
                ball(pouch, (i * 0.024, 0, 0.11), (0.018, 0.01, 0.058), "leaf", (0, i * 0.51, 0))
        self.arms = {}
        for s in (-1, 1):
            shoulder = (s * (w - 0.009), 0, 1.211)
            upper = K.empty(shoulder, p)
            lower = K.empty(parent=p)
            hand = K.empty(parent=p)
            self.arms[s] = (upper, lower, hand)
            ball(p, shoulder, (0.083, 0.087, 0.09), top)
            lathe(
                upper,
                [(-1.24, 0.042), (-1.12, 0.083), (-0.91, 0.102), (-0.34, 0.091), (0, 0.086), (0.19, 0.048)],
                top,
            )
            cuff = 0.146 if noble else 0.107 if kind not in ("porter", "thief") else 0.075
            for a, b, r1, r2, m in [
                (-0.89, -0.857, cuff, cuff, trim),
                (-0.857, -0.73, cuff, cuff * 0.99, sash),
                (-0.73, -0.708, cuff, cuff, trim),
                (-0.708, 0, cuff, 0.099, top),
                (0, 0.17, 0.099, 0.067, top),
            ]:
                lathe(lower, [(a, r1, r1 * 1.17), (b, r2, r2 * 1.17)], m)
            lathe(lower, [(-0.89, 0.028), (-0.89, cuff, cuff * 1.17)], skirt)
            cyl(lower, (0, 0, -1), 0.033, 0.24, skin, 0.051)
            ball(hand, (0, 0, 0), (0.045, 0.053, 0.039), skin)
            for j in range(4):
                ball(
                    hand,
                    ((j - 1.5) * 0.018, -0.043, 0.003),
                    (0.011, 0.035 - abs(j - 1.5) * 0.005, 0.014),
                    skin,
                    (0.34, 0, 0),
                )
            ball(hand, (-s * 0.035, -0.023, 0.02), (0.018, 0.036, 0.019), skin, (0, 0, -s * 0.56))
            self.reach(s, 1, (s * 0.018, -0.245, 1.017 + s * 0.032))
            hand.rotation_euler.z = -s * 1.18

    def reach(self, s, f, target, elbow=None):
        upper, lower, hand = self.arms[s]
        if elbow is None:
            elbow = (s * 0.244, -0.049, 0.978)
        for obj, a, b in ((upper, upper.location, elbow), (lower, elbow, target)):
            d = Vector(b) - Vector(a)
            K.key_loc(obj, f, a)
            obj.rotation_mode = "QUATERNION"
            obj.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d)
            obj.keyframe_insert("rotation_quaternion", frame=f)
            K.key_scale(obj, f, (1, 1, d.length))
        K.key_loc(hand, f, target)
        return hand

    def look(self, f, yaw=0, nod=0, tilt=0, bend=0):
        K.key_rot(self.head, f, tuple(map(radians, (nod, tilt, yaw))))
        K.key_rot(self.body, f, (radians(bend), 0, 0))

    def walk(self, nf, distance, period=31):
        """支持足は床に固定し、逆の足と裾を前へ送る。"""
        start = self.root.location.copy()
        speed = distance / (nf - 1) / self.scale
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
                K.key_loc(foot, f, ((i * 2 - 1) * 0.092, dy, lift))
