"""Garden, weather, tools and section models."""

from house_bh import *
from captions import Captions

LIGHT["storm"] = (
    "6688b2",
    "ceddea",
    (-0.73, -1, 0.64),
    (0.92, 0.94, 1),
    (0.61, 0.64, 0.83),
    0.86,
    0.21,
)
LIGHT["dawn"] = (
    "ffbf9a",
    "fff5ca",
    (0.74, -0.56, 0.61),
    (1, 0.97, 0.94),
    (0.83, 0.64, 0.72),
    0.9,
    0.18,
)
LIGHT["dusk"] = (
    "17204a",
    "839acc",
    (-0.82, -1, 0.9),
    (0.78, 0.81, 1),
    (0.48, 0.54, 0.78),
    1,
    0.19,
)
LIGHT["gold"] = (
    "ffd26c",
    "fff8ce",
    (0.66, -1, 0.6),
    (1.07, 1, 0.92),
    (0.71, 0.6, 0.61),
    1,
    0.18,
)


def garden(s, cam, t, tree):
    snow = s.weather == "snow"
    night = s.weather == "dusk"
    rng = Random(741)
    wood = s.mat("a55d3e", "6f3931", 0.78, 3)
    bark = s.mat("7a4031", "5d3435", 0, 3)
    green = s.mat("86bd52", "46895a", 0.32, 9, cast=False)
    leaf = s.mat("bfd963", "7ab34d", 0.43, 9, cast=False)
    ice = s.mat("fffafb", "c9dcf8", 0.32, 9)
    if tree is not None:
        cx = tree
        s.cylinder((cx, 0.85, -4), (cx, 0.85, 3), 0.369, wood, 36)
        for j in range(13):
            a = (j - 6) * 0.224
            u = np.linspace(-1, 1, 23)
            b = a + 0.042 * np.sin(9 * u + j) + 0.018 * np.sin(22 * u + j)
            s.line(
                np.stack(
                    [
                        cx + 0.37 * np.sin(b),
                        0.85 - 0.37 * np.cos(b),
                        u * 1.8 + 0.56 * rng.uniform(-1, 1),
                    ],
                    1,
                ),
                0.005 + 0.005 * np.cos(7 * u + j),
                bark,
            )
        for i in (-1, 1):
            base = vec(cx + i * 0.15, 0.865, 0.64 if i == 1 else 0.42)
            top = base + [i * 0.816, -0.1, 0.805]
            s.line(
                [base, base + [i * 0.39, -0.04, 0.21], top],
                [0.142, 0.105, 0.048],
                wood,
                18,
            )
            for j in range(6):
                p = top + [
                    rng.uniform(-0.19, 0.19),
                    rng.uniform(-0.22, 0.22),
                    rng.uniform(-0.24, 0.24),
                ]
                s.oval(
                    p, (0.29, 0.28, 0.22), ice if snow else [leaf, green][j % 2], n=16
                )
            for j in range(7):
                a = base + vec(i * (0.32 + j * 0.042), -0.21, 0.203 + j * 0.067)
                s.oval(
                    a,
                    (0.089, 0.024, 0.039),
                    ice if snow else [leaf, green][j % 2],
                    ry(i * (0.5 * (-1) ** j + 0.13 * sin(t * 3 + j))),
                )
    # A distant belt of trees and fence, facing the moving camera.
    u = cam.B[0]
    v = vec(-u[1], u[0], 0)
    with at(s, v * 2.63, rz(np.arctan2(u[1], u[0]))):
        far = s.mat("88bf83", "539f7a", 0, 9, lit=0.59, cast=False)
        planks = s.mat("fbe3af", "d4bda9", 0.42, 9)
        for j in range(-9, 10):
            x = j * 0.232
            s.box((x, 0.1, -1.11), (0.202, 0.065, 1.29), planks)
            s.oval((x, 0.1, -0.47), (0.102, 0.033, 0.081), planks, n=12)
            s.oval(
                (x, -0.12, -0.72 + rng.random() * 0.19),
                (0.368, 0.26, 0.29),
                ice if snow else far,
                n=12,
            )
        for i in (-1, 1):
            for j in range(3):
                x = i * (0.91 + j * 0.89)
                s.cylinder((x, 0.33, -2), (x, 0.33, 0.8), 0.112, wood)
                for a in range(8):
                    p = (
                        x + rng.uniform(-0.47, 0.47),
                        rng.uniform(0.12, 0.72),
                        rng.uniform(0.11, 1.38),
                    )
                    s.oval(
                        p,
                        (0.43, 0.34, 0.39),
                        ice if snow else [green, far, leaf][a % 3],
                        n=14,
                    )
        s.box((0, 0.1, -3.64), (12, 12, 0.2), ice if snow else green)
    # Fluffy clouds behind the tree line.
    for j in range(7):
        p = (
            cam.o
            - cam.B[2] * 4
            + cam.B[0] * ((j - 3) * 0.66 + cos(j + t * 0.18) * 0.13)
            - cam.B[1] * (0.56 + 0.22 * sin(9 * j))
        )
        s.oval(
            p,
            (0.38, 0.32, 0.1),
            s.mat("fdf8e5" if not night else "343875", width=0, lit=0.78),
            n=16,
        )


def glove(s, p, k=1, R=I):
    with at(s, p, R, k):
        canvas = s.mat("ffbd40", "ed7c32", 0.9, 1)
        cuff = s.mat("148f8a", "125567", 1, 4)
        s.oval((0.13, 0, 0), (0.129, 0.066, 0.092), canvas)
        for j in range(4):
            s.oval(
                (0.018 - 0.016 * sin(j), 0, 0.034 * (j - 1.5)),
                (0.094, 0.05, 0.025),
                canvas,
                ry(-0.045 * (j - 1.5)),
            )
        s.oval((0.084, -0.047, 0.067), (0.083, 0.04, 0.039), canvas, ry(0.58))
        s.cylinder((0.206, 0, 0), (0.286, 0, 0), 0.098, cuff, 24)
        s.cylinder(
            (0.28, 0, 0), (0.83, 0, 0), 0.081, s.mat("196977", "164362", 0.65, 4), 24
        )


def drill(s, p, t, k=1, R=I):
    with at(s, p, R, k):
        teal = s.mat("27b7ac", "116581", 1, 4)
        steel = s.mat("d7e9ed", "72819e", 0.7, 11)
        dark = s.mat("41354a", "29243b", 0.76, 3)
        s.cylinder((0, 0, 0), (0.21, 0, 0), 0.021, steel)
        a = np.linspace(0, 10 * pi, 91)
        s.line(
            np.stack(
                [a * 0.0054, 0.021 * np.sin(a + t * 31), 0.021 * np.cos(a + t * 31)], 1
            ),
            0.004,
            dark,
        )
        s.cylinder((0.16, 0, 0), (0.24, 0, 0), 0.049, dark)
        s.cylinder((0.24, 0, 0), (0.54, 0, 0), 0.102, teal, 28)
        s.cylinder((0.252, 0, 0), (0.28, 0, 0), 0.105, steel, 28)
        s.oval((0.525, 0, 0), (0.065, 0.103, 0.102), teal)
        s.box((0.44, 0, -0.148), (0.105, 0.104, 0.26), dark)
        for j in range(3):
            s.box((0.435 + 0.029 * j, -0.101, 0), (0.012, 0.009, 0.063), dark)
        glove(s, (0.375, -0.053, -0.164), 0.86)


def saw(s, t):
    with at(s, (0.075 * sin(t * 31), -0.021, 0.348 - 0.098 * t), ry(-0.115)):
        s.box((0, 0, 0), (0.56, 0.009, 0.086), s.mat("d3e6e9", "8b9abd", 0.92, 12))
        for i in range(24):
            s.box(
                (-0.273 + i * 0.023, 0, -0.043),
                (0.016, 0.009, 0.016),
                s.mat("a6c1da", "7684a9", 0.5, 12),
                ry(pi / 4),
            )
        s.box((0.307, 0, 0.009), (0.157, 0.04, 0.153), s.mat("21aba5", "11647b", 1, 11))
        glove(s, (0.256, -0.04, 0.01), 0.63)


def cutbox(s, r=SMALL, roof=1, vents=1, drain=True, peg=1):
    # A longitudinal section through the centre of the bore.
    m = s.mat("ffbf72", "e38c47", 0.86, 3)
    pine = s.mat("f1a052", "ad5f3b", 0.79, 9)
    s.box((-0.282, 0.24, 0.391), (0.036, 0.42, 0.78), pine)
    s.box((-0.14, 0.46, 0.39), (0.32, 0.04, 0.78), pine)
    s.box((-0.14, 0.24, 0.019), (0.32, 0.48, 0.038), m)
    for a, b in [(0, Z - r), (Z + r, 0.78)]:
        s.box((-0.14, 0.018, (a + b) / 2), (0.32, 0.036, b - a), m)
    if peg:
        dowel(s)
    d = 0.48 + 0.209 * roof
    y = 0.48 - d / 2
    s.box(
        (-0.14, y, 0.808 + roof * y * 0.26),
        (0.35, d, 0.056),
        s.mat("24998d", "13576b", 0.9, 11) if roof else m,
        tilt=0.26 * roof,
    )
    if roof:
        # Section of the sloping upper trim and wedge above the back board.
        s.box(
            (-0.14, 0.465, 0.78 + 0.24 * 0.26 * roof),
            (0.32, 0.03, 0.48 * 0.26 * roof),
            pine,
        )
        pts = np.array(
            [
                [-0.265, 0.48, 0.78],
                [-0.265, 0, 0.78],
                [-0.265, 0.48, 0.78 + 0.48 * 0.26 * roof],
            ]
        )
        s.mesh(pts, np.array([[1, 0, 0]] * 3), np.array([[0, 1, 2]]), pine)
    if vents:
        for j in (-1, 0, 1):
            s.oval(
                (-0.262, 0.24 + 0.109 * j, 0.691),
                (0.009, 0.029, 0.029),
                s.mat("3f2b40", width=0.52),
            )
    if drain:
        for a in [0.125, 0.344]:
            s.box((0.021, a, 0.019), (0.003, 0.045, 0.038), s.mat("5e3039", width=0))


def water(s, t, height, run=0, roof=0):
    blue = s.mat("6ed9ff", "269dd9", 0.4, 9, lit=0.55)
    if height > 0.001:
        s.box((-0.09, 0.239, 0.04 + height / 2), (0.224, 0.394, height), blue)
        for i in range(11):
            s.oval(
                (0.01, 0.052 + i * 0.037, 0.04 + height + 0.005 * sin(t * 17 + i * 2)),
                (0.021, 0.028, 0.008),
                blue,
                n=12,
            )
    for j in range(24):
        a = (j / 24 + t * 1.4) % 1
        y = -0.17 + 0.508 * a
        z = 0.597 - 0.15 * a - 0.38 * a**3 + 0.042 * sin(j * 23)
        if roof < 0.6 and z > 0.045 + height:
            s.oval((-0.018, y, z), (0.008, 0.008, 0.031), blue, rx(1.21 - a), n=12)
        if roof > 0.22:
            s.oval(
                (0.014, -0.21 * roof + 0.008 * sin(j), 0.752 - a * 0.9),
                (0.009, 0.009, 0.024),
                blue,
                n=12,
            )
    if run:
        for j in range(10):
            u = (j / 5 + t * 2.3) % 1
            s.oval(
                (0.026, (0.125 if j < 5 else 0.344), 0.015 - 0.36 * u),
                (0.011, 0.015, 0.028 * run),
                blue,
                n=12,
            )


def weather(pic, cam, t, season):
    d = ImageDraw.Draw(pic, "RGBA")
    f = pic.width / 1080
    rng = Random(741)
    if season in ("storm", "snow", "dusk", "gold"):
        for i in range(146 if season == "storm" else 81):
            z = rng.uniform(0.45, 1.15)
            x = rng.random() * 1080
            y = rng.random() * 1920
            if season == "storm":
                x = (x + t * z * 795) % 1080
                y = (y + t * z * 1907) % 1920
                d.line(
                    (x * f, y * f, (x + 26 * z) * f, (y + 63 * z) * f),
                    (202, 236, 255, 126),
                    max(1, round(4 * z * f)),
                )
            elif season == "snow":
                x = (x + 31 * sin(t + z * 6)) % 1080
                y = (y + t * z * 118) % 1920
                d.ellipse(
                    (
                        (x - 6 * z) * f,
                        (y - 6 * z) * f,
                        (x + 6 * z) * f,
                        (y + 6 * z) * f,
                    ),
                    (250, 252, 255, 190),
                )
            elif season == "dusk" and (x < 213 or x > 880 or y < 415):
                r = 3 + sin(4 * t + i) * 2
                d.ellipse(
                    ((x - r) * f, (y - r) * f, (x + r) * f, (y + r) * f),
                    (255, 236, 168, 190),
                )
        if season == "gold":
            for i in range(5):
                a = 0.46 + i * 0.207
                d.line(
                    (
                        930 * f,
                        185 * f,
                        (930 - 193 * cos(a)) * f,
                        (185 + 193 * sin(a)) * f,
                    ),
                    (255, 223, 103, 221),
                    max(1, round(f * 12)),
                )
            d.ellipse(
                (815 * f, 70 * f, 1045 * f, 300 * f),
                "#ffe159",
                outline="#fff5a7",
                width=max(1, round(10 * f)),
            )


def glint(cap, x, y, u):
    for i in range(4):
        a = 2 * pi * i / 4 + 0.42
        r = 32 * max(0, sin(pi * u))
        X = x + 91 * cos(a)
        Y = y + 91 * sin(a)
        if r > 1:
            p = [
                (
                    X + cos(q * pi / 4) * r * (0.25 if q % 2 else 0.76),
                    Y + sin(q * pi / 4) * r * (0.25 if q % 2 else 1.15),
                )
                for q in range(8)
            ]
            ImageDraw.Draw(cap.image).polygon(
                [(a * cap.scale, b * cap.scale) for a, b in p],
                fill="#fffaa4",
                outline="#fff8da",
                width=max(1, int(3 * cap.scale)),
            )
