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
    board(0, -2.88, -0.253, 3.4, 6.72, 0.12, "ffcc91", "efa26e")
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


def tabletop(c, j, scene):
    """Props are grounded at varying depths on a single unbroken tabletop."""
    # Long diagonal reflections at the edges, out of the caption sightline.
    if c.window:
        c.path([(-20, 1145), (16, 1145), (76, 1300), (-20, 1555)], "fff3be61")
        c.path([(968, 1139), (997, 1139), (1348, 1930), (1160, 1930)], "ffefae77")
    # Short tapered traces in the wood, with no front lip or horizontal seam.
    for i in range(6):
        x = (j * 47 + 299 * i) % 1221 - 74
        y = 1541 + (i * 149 + j * 73) % 380
        c.path(
            [
                (x - 132, y),
                (x - 47, y - 9, x + 67, y - 10, x + 131, y),
                (x + 28, y - 1, x - 91, y + 9, x - 132, y),
            ],
            "bd664532",
        )
    # A foreground object and, on some shots, a smaller companion off axis.
    # (name, x, baseline y, scale). Choose props by the current action.
    choices = {
        "start": ("jug", "book", "drop"),
        "food": ("feed", "book", "mat"),
        "clean": ("jug", "drop", "mat"),
        "light": ("pot", "book", "mat"),
        "test": ("book", "jug", "drop"),
        "sponge": ("jug", "mat", "pot"),
        "plan": ("book", "pot", "jug"),
    }
    theme = (
        "start"
        if j < 10
        else (
            "food"
            if j < 18
            else (
                "clean"
                if j < 27
                else (
                    "light"
                    if j < 45
                    else (
                        "test"
                        if j < 56
                        else (
                            "plan"
                            if j < 64
                            else "clean" if j < 69 else "sponge" if j < 79 else "test"
                        )
                    )
                )
            )
        )
    )
    if scene in ("checkfeed", "rain", "net", "cloud", "empty", "pinch"):
        theme = "food"
    if scene in (
        "checksun",
        "garden",
        "plain",
        "loop",
        "home",
        "sun",
        "away",
        "stand",
        "shade",
    ):
        theme = "light"
    if scene in (
        "checktap",
        "quarter",
        "part",
        "checkpart",
        "pour",
        "refill",
        "changes",
    ):
        theme = "clean"
    primary, aux, third = choices[theme]
    if scene in ("plain", "loop"):
        primary, aux = "jug", "mat"
    if scene == "home":
        primary, aux = "jug", "drop"
    if scene == "filter":
        primary, aux = "book", "jug"
    if scene == "away":
        primary, aux = "pot", "mat"
    if scene in ("sun", "stand", "perfect"):
        primary, aux = "book", "pot"
    if scene in ("tap", "condition", "temp", "checktap"):
        primary, aux = "drop", "book"
    if scene in ("rain", "cloud", "empty", "pinch"):
        primary, aux = "feed", "mat" if j % 2 else "book"
    if scene in ("plan", "wide", "install", "volume"):
        primary, aux = "book", "pot"
    if scene in ("ill", "test", "red", "often", "ready", "checktest", "vet"):
        primary, aux = "jug", "book"
    if scene in ("quarter", "part", "checkpart", "changes"):
        primary, aux = "drop", "jug"
    if scene in ("crew", "breakdown", "save", "stop"):
        primary, aux = "mat", "jug"

    def place(name, x, y, k):
        c.oval(
            x + 42 * k,
            y + 9 * k,
            {"book": 188, "jug": 150, "mat": 188}.get(name, 112) * k,
            31 * k,
            "a8543f39",
        )
        if name == "book":
            book(c, x, y - 78 * k, k, (-1 if x > 500 else 1) * 0.104)
        elif name == "jug":
            jug(c, x, y - 139 * k, k)
        elif name == "mat":
            c.oval(x, y - 9 * k, 183 * k, 74 * k, "c48262", INK, 5)
            c.oval(x, y - 22 * k, 182 * k, 72 * k, "ffe39c", "995b41", 5)
            c.oval(x, y - 24 * k, 155 * k, 56 * k, "f2b877", "bb7549", 4)
            for i in range(12):
                a = i * pi / 6
                c.oval(
                    x + 133 * k * cos(a),
                    y + k * (46 * sin(a) - 23),
                    5 * k,
                    3 * k,
                    "ffebaf",
                )
        else:
            jar(c, x, y - 74 * k, k, name)

    if scene in ("swish", "used", "dirty", "scrub", "stop", "save"):
        primary, aux = "jug", "drop"
    if scene in ("garden", "round", "perfect", "dawn", "orbit"):
        primary, aux = "pot", "mat"
    if scene in ("tap", "condition", "temp", "checktap"):
        primary, aux = "book", "mat"
    if scene == "cloud":
        primary, aux = "feed", "jug"
    left = j % 2 == 1
    x = 219 + 89 * sin(j * 5.1)
    a = x if left else 1080 - x
    b = 856 + 56 * cos(j * 4) if left else 178 + 84 * cos(j * 5)
    k = {
        "jug": 1.14,
        "feed": 1.79,
        "drop": 1.58,
        "pot": 0.866,
        "book": 1.53,
        "mat": 1.38,
    }

    # Pots and cups approach the edges of the shot; lower their bases so the
    # foliage is never behind a word, even on a very wide subtitle.
    def set_down(kind, px, depth, size):
        s = k[kind] * size
        reach = {
            "jug": 280,
            "feed": 185,
            "drop": 211,
            "pot": 408,
            "book": 165,
            "mat": 100,
        }[kind]
        place(kind, px, max(depth, 1518 + s * reach), s)

    if scene in (
        "rain",
        "home",
        "away",
        "garden",
        "stand",
        "changes",
        "filter",
        "plan",
        "sun",
        "tiny",
        "empty",
    ):
        # Use the side of the tabletop beside short words as well as the near corners.
        px = 931 if left else 122
        if scene in ("home", "rain", "away", "garden", "filter", "empty"):
            place(aux, px, 1548 + 43 * sin(j * 3), 0.79 if aux != "drop" else 1.04)
        else:
            set_down(aux, b, 1601 + 48 * cos(j), 0.72)
    elif scene == "breakdown":
        set_down("jug", 182, 1745, 0.91)
    elif j % 4 != 2:
        set_down(aux, b, 1601 + 48 * cos(j), 0.72)
    set_down(primary, a, 1782 + 64 * sin(2.7 * j), 1.0)
