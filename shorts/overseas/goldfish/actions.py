"""Illustrated tools, hands and magnified insets."""

from art import *
from birds import ease


def hand(c, x, y, k=1, a=0):
    c.push(x, y, k, a)
    c.path(
        [
            (157, -63),
            (112, -60),
            (42, -103, -42, -106, -80, -51),
            (-96, -32, -79, -10, -52, -18),
            (-24, -29),
            (-69, 17, -43, 69, 13, 70),
            (88, 71, 118, 35, 162, 47),
        ],
        "ffbf92",
        INK,
        6,
    )
    c.path(
        [
            (-26, -21),
            (12, -45, 55, -29, 58, 4),
            (56, 29, 28, 33, 4, 13),
            (-25, 4, -70, 29, -77, 3),
            (-83, -20, -58, -26, -26, -21),
        ],
        "ffd2aa",
        INK,
        5,
    )
    for i in range(2):
        c.line([(28 + 21 * i, 38), (28 + 21 * i, 54)], "d98166", 4)
    c.rect(139, -98, 819, 182, 26, "368b92", INK, 8)
    c.rect(122, -101, 68, 192, 21, "66c5b8", INK, 6)
    for i in range(3):
        c.line([(139 + 15 * i, -79), (139 + 15 * i, 67)], "449f9d", 4)
    c.pop()


def faucet(c, x, y, k):
    c.push(x, y, k)
    c.path([(-825, 0), (-68, 0), (-18, 0, 0, 15, 0, 68)], None, INK, 84)
    c.path([(-825, 0), (-68, 0), (-18, 0, 0, 15, 0, 68)], None, "92a9be", 70)
    c.line([(-825, -21), (-72, -21), (-20, -21, 14, -14, 18, 26)], "d4edf2", 16)
    c.rect(-46, 47, 92, 51, 10, "c2dfe1", INK, 6)
    c.rect(-180, -101, 49, 68, 7, "96aebd", INK, 6)
    c.rect(-229, -117, 149, 40, 12, "f57c66", INK, 5)
    c.pop()


def stream(c, x, y, stop, t, k=1):
    if stop <= y:
        return
    c.push(x, y, k)
    h = (stop - y) / k
    c.path(
        [
            (-29, 0),
            (-23, h * 0.4, -12, h * 0.58, -23, h),
            (21, h),
            (9, h * 0.57, 24, h * 0.43, 29, 0),
        ],
        "8feaffdc",
        AQUA,
        3,
    )
    c.line([(-12, 0), (-4, h)], "f0ffffb0", 9)
    for j in range(7):
        v = (j / 7 + t * 2.1) % 1
        c.oval(
            (22 + 53 * v) * (-1 if j % 2 else 1),
            h - 42 * sin(v * pi),
            8 - v * 4,
            12 - v * 5,
            "b6f6ff",
            AQUA,
            2,
            a=v,
        )
    c.pop()


def net(c, x, y, k=1, a=0):
    c.push(x, y, k, a)
    c.line([(95, 0), (383, -362)], INK, 27)
    c.line([(95, 0), (383, -362)], "72bbb9", 16)
    c.push()
    shape = [(-117, 0), (-113, 183, 105, 179, 117, 0)]
    c.path(shape)
    c.rect(-120, 0, 240, 170, 1, "e1fbf998")
    for j in range(-6, 7):
        for d in [-1, 1]:
            c.line([(j * 29, 0), (j * 29 + d * 117, 155)], "477689aa", 3)
    c.pop()
    c.line(shape, AQUA, 4)
    c.oval(0, 0, 119, 25, None, INK, 16)
    c.oval(0, 0, 119, 25, "cff7ff63", "48b7af", 9)
    c.pop()


def temp(c, x, y, k, v):
    c.push(x, y, k)
    c.rect(-34, -192, 68, 245, 31, "fcf4d3", INK, 6)
    c.rect(-14, -166, 28, 195, 14, "ffdcc8", INK, 4)
    c.rect(-10, -v, 20, v + 29, 10, "f65442")
    c.oval(0, 35, 37, 37, "f65442", INK, 5)
    c.oval(-7, 24, 9, 6, "ffb38d")
    for j in range(4):
        c.line([(20, -j * 43), (34, -j * 43)], INK, 4)
    c.pop()


def crew(c, x, y, k, t, alive=1):
    for j in range(4):
        c.push(
            x + cos(pi * j / 2 + 0.5) * 128 * k,
            y + sin(pi * j / 2 + 0.5) * 113 * k + 12 * sin(t * 4 + j),
            k * (0.04 + 0.96 * alive),
            0.3 * sin(4 * t + j),
        )
        c.rect(
            -67, -51, 134, 102, 49, ["ffbc50", "8ddf9e", "ff9e93", "8bdbfa"][j], INK, 5
        )
        for i in [-1, 1]:
            c.oval(i * 25, -7, 7, 11, INK)
            c.oval(i * 25 - 2, -11, 2.8, 3, WHITE)
            c.oval(i * 35, 11, 9, 5, "ef6471")
        c.line([(-11, 7), (-7, 21, 7, 21, 11, 7)], INK, 4)
        c.pop()


def bench(c, n, u, t):
    if n in ("tap", "condition", "temp", "checktap"):
        jug(c, 479, 942, 2.06)
        if n == "tap":
            faucet(c, 437, 391, 1.95)
            c.oval(437, 601 + 195 * ((u * 2) % 1), 19, 29, SURF[0], AQUA, 4)
        else:
            hand(c, 740, 425 + 19 * sin(t * 3), 1.45)
            jar(c, 596, 437 + 19 * sin(t * 3), 1.28, "drop")
            for j in range(2):
                v = (2 * u + j * 0.53) % 1
                c.oval(561, 543 + 259 * v * v, 13, 17, "56becb", AQUA, 3)
            if n == "temp":
                temp(c, 213, 858, 1.25, 79)
                temp(c, 819, 858, 1.25, 149 - 70 * ease(u, 0.04, 0.56))
                c.line([(272, 760), (766, 760)], "fff9b3", 6)
    elif n in ("crew", "breakdown", "stop", "save", "bacteria"):
        if n == "bacteria":
            c.push(540, 807, 1.107)
            aquarium(c, t, level=0.23)
            c.pop()
        else:
            sponge(c, 256, 793, 3.52, 0.72 if n == "stop" else 0)
        c.line(
            [
                (290 if n == "bacteria" else 196, 1098 if n == "bacteria" else 738),
                (497, 564),
            ],
            INK,
            6,
        )
        c.line(
            [
                (290 if n == "bacteria" else 196, 1118 if n == "bacteria" else 852),
                (499, 1044),
            ],
            INK,
            6,
        )
        c.oval(667, 791, 353, 353, "fff8dc", INK, 9)
        c.oval(
            667, 791, 329, 329, "a0def1" if n == "bacteria" else "b0a0d2", "765786", 6
        )
        for j in range(19):
            a = 6.28 * j / 19
            c.oval(
                667 + 278 * cos(a),
                791 + 276 * sin(a),
                18,
                22,
                "e8bc87" if n == "bacteria" else "8270ae",
                a=a,
            )
        crew(
            c,
            667,
            788,
            1.24,
            t,
            (
                1 - ease(u, 0.27, 0.94)
                if n == "bacteria"
                else ease(u, 0.09, 0.48) if n == "crew" else 1
            ),
        )
        if n == "breakdown":
            for j in range(11):
                a = j * 2.4
                v = (u * 1.67 + j / 9) % 1
                c.oval(
                    667 + 156 * v * cos(a),
                    795 + 156 * v * sin(a),
                    22 * (1 - v),
                    22 * (1 - v),
                    "985e42",
                    INK,
                    3,
                )
    else:
        rinsing = n in ("swish", "used")
        if n == "scrub":
            faucet(c, 384, 358, 1.52)
            c.line([(276, 505), (479, 687)], "fff7da", 31)
            c.line([(276, 687), (479, 505)], "fff7da", 31)
            for x in [-1, 1]:
                c.line([(380 + x * 101, 505), (380 - x * 101, 687)], "e94643", 18)
        bucket(c, 508, 969, 1.86)
        px = 544 + (103 * sin(u * 4 * pi) if rinsing else 28 * cos(t * 2))
        if n == "scrub":
            px += 181
        py = {
            "dirty": 665 - 178 * ease(u),
            "scrub": 546,
            "swish": 741 - 113 * (1 - ease(u, 0.02, 0.21)),
            "used": 732 - 215 * ease(u),
        }[n]
        # The front half of the bucket lip occludes the wet end of the sponge.
        c.push()
        rim = [(508 + 309 * cos(a), 731 + 65 * sin(a)) for a in np.linspace(0, pi, 80)]
        c.path([(-15, -15), (1090, -15), (1090, 730), *rim, (-15, 730)])
        hand(c, px + 109, py - 97, 1.7, -0.38)
        sponge(
            c, px, py, 2.09, 1 - ease(u) if n == "swish" else 0.03 if rinsing else 0.84
        )
        if rinsing:
            c.path(
                [
                    (199, 736),
                    (325, 756, 654, 719, 816, 736),
                    (788, 847, 243, 854, 198, 770),
                ],
                "83dfefea",
                AQUA,
                4,
            )
            for j in range(9):
                bubble(c, 266 + 63 * j, 741 + 17 * sin(9 * t + j * 2), 7 + j % 4 * 3)

        c.pop()


def calendar(c, x, y, k, t):
    c.push(x, y, k)
    c.rect(-116, -101, 232, 208, 21, "fff9db", INK, 5)
    c.rect(-116, -101, 232, 59, 15, "f37154", INK, 5)
    for j in range(4):
        c.rect(-84 + j * 49, -121, 16, 42, 7, "ffcf6f", INK, 4)
        for i in range(3):
            c.rect(
                -91 + j * 48,
                -25 + i * 39,
                30,
                24,
                5,
                "6ac4aa" if (j + 4 * i) < t * 12 else "e5caab",
            )
    c.pop()
