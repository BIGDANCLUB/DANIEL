"""Cairo painter for the glass, water and cutaway artwork. Coordinates in design pixels."""

import ctypes as ct
from functools import lru_cache
from math import pi, sin, cos, sqrt
import numpy as np
from PIL import Image
from fish import portrait
import cv2

cv2.setNumThreads(1)
lib = ct.CDLL("libcairo.so.2")
P, I, D = ct.c_void_p, ct.c_int, ct.c_double


def fn(name, args=(), result=None):
    f = getattr(lib, "cairo_" + name)
    f.argtypes = [P, *args]
    f.restype = result
    return f


make = fn("image_surface_create_for_data", [I] * 4, P)
create = fn("create", [], P)
destroy = fn("destroy")
release = fn("surface_destroy")
flush = fn("surface_flush")
source = fn("set_source_rgba", [D] * 4)
surface = fn("set_source_surface", [P, D, D])
paint = fn("paint")
save, restore, clip, close, fill, both, stroke = [
    fn(x)
    for x in (
        "save",
        "restore",
        "clip",
        "close_path",
        "fill",
        "fill_preserve",
        "stroke",
    )
]
move, to, scale, translate = [
    fn(x, [D, D]) for x in ("move_to", "line_to", "scale", "translate")
]
curve = fn("curve_to", [D] * 6)
arc = fn("arc", [D] * 5)
rotate, width = fn("rotate", [D]), fn("set_line_width", [D])


@lru_cache(None)
def color(c):
    return tuple(v / 255 for v in bytes.fromhex(c if len(c) == 8 else c + "ff"))


INK = "43334a"
AQUA = "27617b"
WHITE = "ffffff"


class Canvas:
    def __init__(self, w, h, bg="fef6e4"):
        self.buf = np.zeros((h, w, 4), np.uint8)
        self.s = make(self.buf.ctypes.data, 0, w, h, w * 4)
        self.c = create(self.s)
        for tag in ("cap", "join"):
            fn("set_line_" + tag, [I])(self.c, 1)
        if bg:
            source(self.c, *color(bg))
            paint(self.c)
        self.boxes = []
        self.heads = []
        self.checks = {}
        self.patches = []

    def __del__(self):
        destroy(self.c)
        release(self.s)

    def image(self):
        flush(self.s)
        return Image.fromarray(cv2.cvtColor(self.buf, cv2.COLOR_BGRA2RGB))

    def push(self, x=0, y=0, k=1, a=0, h=None):
        save(self.c)
        translate(self.c, x, y)
        rotate(self.c, a)
        scale(self.c, k, k if h is None else h)

    def pop(self):
        restore(self.c)

    def finish(self, f=None, l=None, w=4):
        if f:
            source(self.c, *color(f))
            (both if l else fill)(self.c)
        if l:
            source(self.c, *color(l))
            width(self.c, w)
            stroke(self.c)
        if not (f or l):
            clip(self.c)

    def path(self, pts, f=None, l=None, w=4, closed=False):
        c = self.c
        move(c, *pts[0])
        for p in pts[1:]:
            (to if len(p) == 2 else curve)(c, *p)
        if closed or f:
            close(c)
        self.finish(f, l, w)

    def line(self, pts, l=INK, w=4):
        self.path(pts, None, l, w)

    def oval(self, x, y, r, h, f=None, l=None, w=4, a=0):
        if min(r, h) <= 0:
            return
        self.push(x, y, r, a, h)
        arc(self.c, 0, 0, 1, 0, pi * 2)
        self.pop()
        self.finish(f, l, w)

    def rect(self, x, y, w, h, r, f=None, l=None, d=4):
        r = max(0.001, min(w * 0.5, h * 0.5, r))
        for j, (X, Y) in enumerate(
            [
                (x + w - r, y + r),
                (x + w - r, y + h - r),
                (x + r, y + h - r),
                (x + r, y + r),
            ]
        ):
            arc(self.c, X, Y, r, (j - 1) * pi / 2, j * pi / 2)
        close(self.c)
        self.finish(f, l, d)

    def fish(self, x, y, length, **opts):
        # Render the mesh at the actual on-screen sampling rate.
        matrix = (D * 6)()
        fn("get_matrix", [P])(self.c, ct.byref(matrix))
        a, b, d, e, X, Y = matrix
        k = np.hypot(a, b)
        buf, o, p = portrait(length * k, **opts)
        xyz = p[:, [0, 2]] * [length, -length] + [x, y]
        points = xyz @ np.array([[a, b], [d, e]]) + [X, Y]
        self.boxes.append([*points.min(0), *points.max(0)])
        self.heads.append(self.boxes[-1])
        self.patches.append(
            (
                int(X + a * x + d * y - o[0]),
                int(Y + b * x + e * y - o[1]),
                cv2.resize(
                    buf[:, :, 3], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA
                ),
            )
        )
        h, w, _ = buf.shape
        surf = make(buf.ctypes.data, 0, w, h, w * 4)
        self.push(x - o[0] / k, y - o[1] / k, 0.5 / k)
        surface(self.c, surf, 0, 0)
        paint(self.c)
        self.pop()
        release(surf)
        return p


def sparkle(c, x, y, r, col="fffde2"):
    c.push(x, y, r)
    c.path(
        [
            (0, -1),
            (0.12, -0.21, 0.21, -0.12, 0.8, 0),
            (0.21, 0.12, 0.12, 0.21, 0, 1),
            (-0.12, 0.21, -0.21, 0.12, -0.8, 0),
            (-0.21, -0.12, -0.12, -0.21, 0, -1),
        ],
        col,
    )
    c.pop()


def bubble(c, x, y, r):
    c.oval(x, y, r, r, "f8ffff50", "4ba9c9", max(1, r * 0.12))
    c.oval(x - 0.32 * r, y - 0.4 * r, r * 0.31, r * 0.18, WHITE, a=-0.53)
    c.line(
        [
            (x + 0.17 * r, y + 0.74 * r),
            (
                x + 0.56 * r,
                y + 0.62 * r,
                x + 0.67 * r,
                y + 0.42 * r,
                x + 0.71 * r,
                y + 0.21 * r,
            ),
        ],
        "ffffff",
        r * 0.1,
    )


def crumb(c, x, y, r=10, a=0):
    c.push(x, y, r / 10, a)
    c.path(
        [(-10, -3), (-6, -11, 8, -7, 10, -1), (15, 6, -5, 11, -10, -3)],
        "df6928",
        "893d28",
        2,
    )
    c.oval(-1, -3, 6, 2, "ffcc63")
    c.pop()


def shell(c, x, y, k=1):
    c.push(x, y, k, -0.18)
    c.oval(0, 9, 72, 14, "a5544266")
    c.path(
        [
            (-22, 0),
            (-84, -39, -62, -65, -47, -60),
            (-44, -77, -30, -79, -22, -74),
            (-17, -94, 12, -94, 19, -74),
            (37, -83, 47, -65, 46, -57),
            (74, -56, 60, -19, 19, 1),
            (29, 20, -24, 25, -22, 0),
        ],
        "ffa297",
        INK,
        5,
    )
    for j in range(-2, 3):
        c.oval(j * 19, -42 + 4 * abs(j), 9, 30 - 4 * abs(j), "ffe1b7", a=0.29 * j)
        c.line([(j * 7, 0), (j * 10, -18)], "d76369", 3)
    c.oval(-1, 2, 21, 6, "fff1be")
    c.pop()


def plant(c, x, y, k=1, t=0):
    c.push(x, y, k)
    for i, (dx, dy) in enumerate(
        [(-125, -174), (90, -229), (-33, -309), (24, -171), (-94, -83), (127, -101)]
    ):
        u = dx + 14 * sin(2 * t + i)
        c.push(0, 0, 1, np.arctan2(u, -dy))
        h = np.hypot(u, dy)
        c.path(
            [
                (0, 0),
                (-39, -0.21 * h, -64, -0.80 * h, 0, -h),
                (63, -0.8 * h, 27, -0.15 * h, 0, 0),
            ],
            ["329671", "57be6f", "229e82", "79cf6e", "a2d954", "60c358"][i],
            "27555a",
            5,
        )
        c.path(
            [(0, -6), (0, -0.86 * h), (55, -0.81 * h, 22, -0.19 * h, 0, -6)], "d1f98980"
        )
        c.line([(0, -3), (0, -0.78 * h)], "295e54", 3)
        c.pop()
    c.pop()


def rock(c, x, y, k=1, f="ac96a4", l="72677e"):
    c.push(x, y, k)
    c.path(
        [
            (-62, 0),
            (-72, -33, -28, -67, 17, -55),
            (38, -52, 85, -14, 57, 6),
            (40, 19, -56, 20, -62, 0),
        ],
        f,
        INK,
        4,
    )
    c.path(
        [
            (-60, -1),
            (-23, 3, 32, 8, 29, -48),
            (60, -32, 71, -1, 55, 5),
            (33, 17, -52, 18, -60, -1),
        ],
        l,
    )
    c.oval(-20, -39, 18, 6, "ffffff77", a=-0.31)
    c.pop()


def gravel(c, x, y, w, step=43):
    c.oval(x, y + 32, w, 60, "e8bd94", "a86d63", 4)
    for row in range(3):
        n = int(2 * w / step) - 2
        for j in range(n):
            u = j * 37 + row * 79
            c.oval(
                x + w * ((j + 0.9 + row * 0.21) / n * 1.92 - 0.99),
                y + row * 24 + 10 * sin(u),
                step * (0.55 + 0.14 * sin(6 * u)),
                step * (0.32 + 0.055 * cos(3 * u)),
                ["f8bf88", "fceed1", "c9988a", "e19e77", "eaac78", "ffda9b", "a48180"][
                    u % 7
                ],
                "8a6564",
                2.8,
                0.28 * cos(u),
            )


def sponge(c, x, y, k=1, dirty=0):
    c.push(x, y, k)
    c.rect(-59, -74, 118, 148, 18, "4b4271", INK, 5)
    for j in range(5):
        c.rect(-63, -72 + j * 29, 126, 26, 9, "8077aa", INK, 3)
        c.rect(-58, -70 + j * 29, 94, 7, 3, "a89ac6")
        for i in range(5):
            c.oval(i * 19 - 44, -55 + j * 29 + 2 * sin(j * i), 3.6, 3, "504273")
    for i in range(int(dirty * 42)):
        c.oval(53 * sin(5 * i), 61 * cos(8 * i), 6 + i % 4, 6, "976840")
    c.pop()


def filterunit(c, x, y, k=1, t=0):
    c.push(x, y, k)
    c.rect(-39, -37, 78, 210, 12, "65a1ae", INK, 5)
    c.rect(-18, -22, 32, 194, 9, "c5ebe3", INK, 3)
    c.rect(-60, -40, 120, 91, 19, "2a6479", INK, 6)
    c.rect(-52, -32, 94, 61, 13, "3a8e9d")
    c.oval(-28, -11, 10, 10, "bef475", INK, 3)
    c.rect(28, -20, 99, 37, 7, "58b2bc", INK, 5)
    c.rect(101, -23, 31, 45, 7, "1f556e", INK, 4)
    c.rect(-75, 244, 150, 33, 13, "316374", INK, 5)
    sponge(c, 0, 177)
    for j in range(7):
        u = (j / 7 + t * 0.66) % 1
        bubble(c, 149 + u * 151, -3 - 35 * u + 9 * sin(j * 17 + t), 6 + 5 * cos(j))
    c.pop()


WATER = ["87dbef", "e4e6e4", "a5cf7c"]
SHADE = ["4cb8d9", "bac5cd", "6fb573"]
SURF = ["c4f9fe", "f9fcf9", "d9f6a4"]


def aquarium(
    c,
    t=0,
    water=0,
    tank=False,
    level=1,
    garden=False,
    filter=False,
    inside=None,
    roomy=False,
    depth=0,
):
    # origin at the centre, top of the gravel at +240
    w = 450 if not tank else 660
    shape = [
        (-293, -332),
        (-505, -167, -530, 184, -248, 331),
        (-151, 365, 158, 365, 248, 331),
        (530, 184, 505, -167, 293, -332),
    ]
    if roomy:
        shape = [
            (-219, -332),
            (-548, -159, -501, 192, -248, 331),
            *shape[2:3],
            (501, 192, 548, -159, 219, -332),
        ]

    def outline(f=None, l=None, d=6):
        if tank:
            c.rect(-w, -336 - depth, 2 * w, 686 + 2 * depth, 16, f, l, d)
        else:
            c.path(shape, f, l, d, True)

    c.oval(0, 353 + depth, w * 0.9, 63, "9c584346")
    if not tank:
        c.oval(0, 331, 263, 44, "86bccc", AQUA, 7)
    outline("d6f8fa94", AQUA, 8)
    c.push()
    outline()
    y = 298 + depth - level * (520 + 54 * roomy + 2 * depth)
    if level > 0:
        c.rect(-w, y, w * 2, 720 + 2 * depth, 0, WATER[water] + "f2")
        c.push()
        c.rect(-w, y, w * 2, 720 + 2 * depth, 0)
        if tank:
            c.rect(-w, y, 2 * w, 700 + 2 * depth, 2, SHADE[water])
            c.rect(-w + 59, y, 2 * w - 121, 600 + 2 * depth, 0, WATER[water])
        else:
            c.oval(0, 78, 448, 406, SHADE[water])
            c.oval(-19, -86, 421, 377, WATER[water])
        for x, r in [(-175, 90), (-58, 31), (494, 71)]:
            c.path(
                [
                    (x, y - 100),
                    (x + r, y - 100),
                    (x + r - 288, 350 + depth),
                    (x - 288, 350 + depth),
                ],
                "fffef129",
            )
        c.pop()
        wave = [(j, y + 4 * sin(t * 3 + j * 0.021)) for j in range(-w, w + 1, 9)]
        c.path(
            wave + [(w, y + 17), (w * 0.51, y + 47, -w * 0.53, y + 45, -w, y + 18)],
            SURF[water],
        )
        c.line(wave, AQUA, 4)
        c.line([(-191, y + 12), (-165, y + 15, -130, y + 14, -104, y + 12)], WHITE, 6)
        c.line([(11, y + 21), (165, y + 19)], WHITE, 6)
        if water:
            for j in range(43):
                c.oval(
                    (w - 32) * sin(17 * j + t * 0.059),
                    36 + 196 * cos(j * 7 + t * 0.12),
                    5 + 4 * sin(j),
                    5 + 4 * sin(j),
                    "ffffff88" if water == 1 else "448f5666",
                )
        for j in range(8):
            v = (j * 0.39 + t * 0.13) % 1
            Y = 210 - v * (198 - y)
            bubble(
                c,
                (w - 154 - 58 * sin(11 * j + t)) * (-1 if j % 2 else 1),
                Y,
                5 + 8 * (j % 3),
            )
    c.push(0, depth)
    if garden:
        c.push(0, 244, 1, 0, max(float(garden), 0.001))
        translate(c.c, 0, -244)
        plant(c, w - 185, 242, 0.99, t)
        plant(c, -w + 158, 238, 0.79 if not tank else 1.12, t + 1)
        rock(c, w - 199, 232, 1.23)
        rock(c, -w + 217, 244, 0.87, "95bbc5", "608094")
        rock(c, w - 290, 249, 0.64, "f4c586", "bd836b")
        c.pop()
    gravel(c, 0, 259, w if tank else 355)
    c.pop()
    if filter:
        filterunit(
            c,
            -w + 131,
            -146 - depth * 0.57 - 612 * (1 - filter),
            1.23 + depth * 0.0038,
            t,
        )
    if inside:
        inside(c, y)
    c.pop()
    outline(None, AQUA, 8)
    if tank:
        for a in (-1, 1):
            c.rect(
                a * w - 10, -332 - depth, 20, 673 + 2 * depth, 6, "b3f9f6dc", AQUA, 5
            )
            c.line([(a * (w - 28), -168), (a * (w - 28), 155)], "ffffffce", 7)
        for Y in (-355 - depth, 322 + depth):
            c.rect(-w - 22, Y, w * 2 + 44, 46, 12, "31546e", INK, 6)
            c.rect(-w - 16, Y + 5, w * 2 + 32, 13, 6, "6995a0")
    else:
        r = 245 if roomy else 314
        c.oval(0, -337, r, 46, "cfeff4ba", AQUA, 7)
        c.oval(0, -345, r - 15, 29, "a9d6de83", AQUA, 4)
        c.line([(-r + 58, -320), (-r * 0.52, -306, -60, -302, -39, -302)], WHITE, 8)
        c.line([(-343, -202), (-379, -154, -404, -76, -406, -31)], "ffffffed", 23)
        c.oval(-404, 13, 10, 16, "ffffffdd")
        c.line([(403, 43), (400, 122, 328, 232, 289, 252)], "ffffffbf", 12)
        c.line([(-221, 307), (-187, 317, -125, 323, -59, 324)], "ffffffcc", 9)
        sparkle(c, 342, -194, 28)
    return y


def jar(c, x, y, k=1, kind="feed"):
    c.push(x, y, k)
    col, trim = {
        "feed": ("ffb453", "e97842"),
        "drop": ("72d9ca", "1b8c88"),
        "pot": ("ffac8a", "dc7754"),
    }[kind]
    c.oval(0, 74, 95, 18, "9c584357")
    c.rect(-76, -82, 152, 156, 28, trim, INK, 6)
    c.rect(-72, -78, 125, 138, 22, col)
    c.rect(-59, -53, 13, 67, 6, "fff6d486")
    if kind == "pot":
        plant(c, 0, -89, 0.77)
        c.rect(-89, -95, 178, 45, 14, trim, INK, 6)
    else:
        c.rect(-79, -105, 158, 42, 10, "375f74", INK, 5)
        c.rect(-72, -100, 129, 11, 5, "76afb7")
        if kind == "drop":
            c.rect(-30, -131, 60, 24, 6, "fcf1d2", INK, 5)
            c.path([(0, -41), (69, 58, -70, 58, 0, -41)], WHITE, AQUA, 4)
        else:
            for j in range(3):
                crumb(c, 22 * cos(2 * pi * j / 3), 21 * sin(2 * pi * j / 3), 16, j)
    c.pop()


def bucket(c, x, y, k=1, level=0.72):
    c.push(x, y, k)
    c.oval(0, 151, 156, 25, "9c584357")
    c.path(
        [(-175, -127), (-144, 132), (-123, 171, 132, 168, 144, 132), (176, -127)],
        "3d9eab",
        INK,
        7,
    )
    c.path(
        [(-159, -109), (-128, 117), (-111, 147, 19, 139, 73, 132), (101, -114)],
        "72d3c8",
    )
    c.line([(-113, -70), (-103, 0)], "b3f6df", 16)
    c.oval(0, -129, 182, 48, "b7ece0", INK, 6)
    c.oval(0, -128, 167, 36, "397e91", AQUA, 4)
    if level:
        c.oval(0, -117, 157, 25, SURF[0], AQUA, 3)
    c.line([(-154, -56), (-146, 96, 162, 98, 158, -56)], INK, 15)
    c.line([(-154, -56), (-146, 96, 162, 98, 158, -56)], "ffe4aa", 7)
    c.pop()


def strip(c, x, y, k=1, v=0):
    c.push(x, y, k, 0.16)
    c.rect(-23, -212, 46, 329, 7, "fffdf3", INK, 4)
    for j, f in enumerate(
        ["fdbe49", "76acd8", "e15e70" if v == 1 else "89cc61" if v == 2 else "f1deb6"]
    ):
        c.rect(-16, -14 + j * 46, 32, 34, 2, f, INK, 2)
    c.pop()


def jug(c, x, y, k=1, a=0):
    c.push(x, y, k, a)
    c.path([(95, -89), (217, -130, 218, 77, 102, 51)], None, INK, 30)
    c.path([(95, -89), (217, -130, 218, 77, 102, 51)], None, "98cfde", 19)
    c.path(
        [
            (-106, 120),
            (-120, -83),
            (-166, -136),
            (115, -136),
            (106, 120),
            (98, 148, -98, 148, -106, 120),
        ],
        "dcf7f9cb",
        INK,
        6,
    )
    c.path(
        [(-97, 115), (-103, -59), (98, -59), (95, 115), (85, 130, -85, 130, -97, 115)],
        "65c6e9",
        AQUA,
        3,
    )
    for j in range(6):
        c.line([(6, -86 + j * 33), (42 + 16 * (j % 2), -86 + j * 33)], AQUA, 6)
    c.line([(-72, -86), (-66, 83)], WHITE, 12)
    c.pop()
