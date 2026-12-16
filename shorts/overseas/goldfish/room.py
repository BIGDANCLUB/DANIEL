"""Orthographic interior plates, shelf trim and foreground props."""

from art import *
from birds import Scene, Camera, vec
from surface_check import prepare, LIB
from look import ptr
from functools import lru_cache


@lru_cache(5)
def plate(window):
    s = Scene("study")
    s.boards = set()
    s.sun = vec(-0.54, -1, 1.3)

    def board(x, y, z, a, b, d, col, shade=None):
        m = s.mat(col, shade, 0.84, 62, lit=0.34)
        s.boards.add(m)
        s.box((x, y, z), (a, b, d), m)

    board(0, 0.64, 0.14, 3.8, 0.08, 4, "ffe7bf" if window else "ffe9cf")
    wood = "e39b65"
    for j in range(9):
        board(
            (j - 4) * 0.31, 0.58, 0.02, 0.309, 0.03, 3, "ffe3b9" if window else "ffe4cb"
        )
    if window:
        board(-0.09, 0.48, 0.65, 1.29, 0.11, 1.88, "fff8d6")
        board(-0.09, 0.408, 0.65, 1.212, 0.038, 1.789, "8bd5ef")
        for x, z, r in [
            (-0.55, 0.605, 0.16),
            (-0.405, 0.575, 0.12),
            (-0.31, 0.585, 0.071),
            (0.26, 0.31, 0.109),
            (0.15, 0.29, 0.09),
            (0.398, 0.305, 0.15),
        ]:
            s.oval(
                (x, 0.36, z),
                (r, 0.023, 0.55 * r),
                s.mat("ffffed", width=0, lit=1),
                n=48,
            )
        for x in (-0.35, 0.32):
            board(x, 0.349, 0.65, 0.046, 0.053, 1.82, "fffbde")
        for z in (0.46, -0.02):
            board(-0.09, 0.339, z, 1.247, 0.052, 0.047, "fffbde")
        board(-0.09, 0.315, -0.18, 1.39, 0.245, 0.053, "fff4c9")
    else:
        for x in (-0.48, 0.365):
            board(x, 0.44, 0.438, 0.287, 0.07, 0.352, wood)
            board(x, 0.38, 0.438, 0.251, 0.057, 0.312, "fff6d1")
            s.oval(
                (x, 0.345, 0.47),
                (0.067, 0.012, 0.067),
                s.mat("ffbb55", width=0, lit=1),
                n=48,
            )
            for j in (1, -1):
                s.oval(
                    (x + j * 0.044, 0.323, 0.36),
                    (0.065, 0.013, 0.034),
                    s.mat("6dbcaa" if j == 1 else "51a59a", width=0, lit=1),
                    n=28,
                )
        board(0.01, 0.42, 0.22, 1.78, 0.197, 0.042, "bb7656")
        for j in range(4):
            board(
                0.10 + j * 0.04,
                0.41,
                0.307,
                0.036,
                0.07,
                0.137 - j * 0.011,
                ["72c5ac", "f8a459", "fb7770", "4392a5"][j],
            )
    board(0, 0, -0.29, 2.3, 1.47, 0.12, "ffcc91", "efa26e")
    board(0, 0, -0.47, 2.29, 1.36, 0.334, "cb805d")
    for x in (-0.451, 0.451):
        board(x, 0, -0.96, 0.116, 1.26, 1, "97513f")
    board(0, 0, -1, 1.77, 1, 0.73, "f7bf80")
    cam = Camera((0, 0, 0), (0, -1, 0.177), 1.08)
    prepare(s)
    im = s.render(cam, 1080, 1920, 1, line=3.6)
    # Same reprojected board mask as CS-005. Reuse for the fixed camera.
    m = np.zeros((1920, 1080), np.uint8)
    for key, faces in enumerate(s.faces, 1):
        faces[:, 3] = key if faces[0, 3] in s.boards else 0
    v, f, _ = s.arrays()
    camera = np.asarray(cam.data(1000), np.float32)
    LIB.wood_mask(ptr(v), len(v), ptr(f), len(f), ptr(camera), 1080, 1920, ptr(m))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGRA), m


def interior(c, window, t, hot=False):
    buf, _ = plate(window)
    c.buf[:] = buf
    if window:
        c.oval(85, 290, 159, 159, "fff49abf")
        c.oval(85, 290, 110, 110, "fff89a")
        for j in range(11):
            a = j * pi / 5.5
            c.line(
                [
                    (85 + cos(a) * 178, 290 + sin(a) * 178),
                    (85 + cos(a) * 223, 290 + sin(a) * 223),
                ],
                "fff6ba",
                17,
            )
        for r, w in [(-210, 402), (254, 84), (427, 146)]:
            off = 22 * sin(t * 0.74)
            c.path(
                [(r, 0), (r + w, 0), (r + w + 624 + off, 1320), (r + 624 + off, 1320)],
                "fff49d9e" if hot else "ffffc86b",
            )
        c.path(
            [
                (791, -8),
                (1110, -9),
                (1100, 1176),
                (965, 1044, 1050, 687, 963, 495),
                (866, 446, 799, 170, 791, -8),
            ],
            "ff9880",
            "994b4b",
            6,
        )
        c.path(
            [(865, -9), (865, 206, 964, 349, 977, 456), (947, 254, 958, 164, 937, -9)],
            "e57565",
        )
        c.path(
            [
                (910, 399),
                (949, 451, 1024, 427, 1100, 352),
                (1100, 432),
                (970, 516, 919, 485, 910, 399),
            ],
            "ffe093",
            INK,
            5,
        )
        for j in range(3):
            sparkle(
                c, 270 + j * 244, 299 + 90 * sin(5 * j + t), 15 + 10 * cos(t * 3 + j)
            )
    else:
        jar(c, 987, 568, 0.82, "pot")
        jar(c, 27, 589, 0.64, "pot")


def book(c, x, y, k=1, a=0):
    c.push(x, y, k, a)
    for j, col in enumerate(("de7163", "397682")):
        c.rect(-153 + j * 19, -63 * j, 294, 66, 13, col, INK, 5)
        c.rect(-119 + j * 19, 11 - 63 * j, 253, 43, 6, "fff1cc", INK, 3)
        c.line([(-105 + j * 19, 32 - 63 * j), (131, 32 - 63 * j)], "ccaa81", 3)
        c.rect(-139 + j * 19, 11 - 63 * j, 9, 44, 4, "ffc75f")
    c.pop()


def foreground(c, j, cover=True):
    # Blank fascia reserved for captions. Each shot dresses the ledge anew.
    if cover:
        c.rect(-10, 1296, 1100, 297, 6, "d98b60", "834743", 6)
        c.rect(-10, 1301, 1100, 18, 7, "ffca86")
        c.rect(-10, 1536, 1100, 385, 9, "f7bd82", "834743", 6)
        c.rect(-10, 1541, 1100, 27, 4, "ffd993")
    else:
        c.rect(-10, 1310, 1100, 212, 7, "ce8054", "8e4a3e", 6)
        c.rect(-10, 1315, 1100, 18, 6, "ffcc8f")
        for x in (86, 879):
            c.rect(x, 1522, 115, 430, 6, "ad6048", INK, 6)
            c.rect(x + 12, 1525, 32, 411, 5, "d37b54")
    c.oval(557, 1841, 413, 73, "de926b")
    c.oval(557, 1823, 404, 66, "ffda98", "aa6450", 6)
    c.oval(557, 1818, 363, 50, "edab74", "c47e59", 4)
    for i in range(2):
        x = 97 + 804 * i + 63 * sin(j * 4 + i * 55)
        y = 1767 + 38 * cos(3 * j + 6 * i)
        kind = (j * 3 + i * 2 + j // 6) % 6
        if kind == 0:
            book(c, x, y, 1.26, -0.057)
        if kind == 1:
            jar(c, x, y, 1.17, "drop")
        if kind == 2:
            jug(c, x - 54, y, 0.98)
        if kind == 3:
            jar(c, x, y + 40, 0.88, "pot")
        if kind == 4:
            jar(c, x, y, 1.35)
        if kind == 5:
            book(c, x, y + 19, 1.13, 0.054)
            # The only shell belongs beside the bowl. Use a pencil on this shelf.
            c.push(x + 12, y - 73, 1, 0.054)
            c.rect(-79, -18, 178, 34, 6, "ffb942", INK, 5)
            c.rect(-79, -16, 25, 32, 4, "ff928a", INK, 4)
            c.path([(99, -18), (139, 0), (99, 16)], "ffdda4", INK, 5)
            c.path([(125, -7), (139, 0), (125, 6)], INK)
            c.line([(-38, -8), (89, -8)], "ffe998", 5)
            c.pop()
    for i in range(3):
        x = 449 + 87 * i + 39 * sin(j)
        c.oval(x, 1819 + 18 * sin(i + j), 34, 15, "be7664")
        c.oval(x, 1815 + 18 * sin(i + j), 29, 13, ["f38b73", "60bfac", "ffedbb"][i])
