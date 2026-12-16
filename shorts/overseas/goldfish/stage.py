"""Shot choreography. All swimming coordinates are local to the vessel."""

from room import *
from actions import *
from script import LINES
from fish import FISH_STYLE, rz, rx

names = [r["scene"] for r in LINES]


def group(s):
    return s.split()


inserts = group(
    "tap condition temp checktap dirty scrub swish used crew breakdown stop save bacteria"
)
clues = group("home rain cloud empty partial sun away round garden perfect dawn ring")
frames = group(
    "home rain cloud empty partial sun away round garden perfect dawn ring wait small checkbowl"
)


def length(n):
    return np.interp(
        names.index(n),
        [0, 2, 9, 10, 17, 18, 26, 27, 33, 34, 41, 42],
        [146, 146, 156, 168, 184, 193, 210, 222, 242, 250, 289, 296],
    )


def actor(c, n, x, y, L, t, top, **opts):
    p = c.fish(x, y, L, t=t, **opts)
    X = x + p[:, 0] * L
    Y = y - p[:, 2] * L
    # Conservative interior envelope of the bowl (the plants sit behind the swim lane).
    if n not in group("orbit compare"):
        side = (
            612
            if c.tank
            else (
                419 - 0.00168 * (Y - 10) ** 2
                if not c.big
                else 411 - 0.00188 * (Y - 14) ** 2
            )
        )
        c.checks.setdefault("glass", []).append(float(np.min(side - abs(X))))
        c.checks.setdefault("gravel", []).append(float(217 - max(Y)))
        c.checks.setdefault("surface", []).append(float(min(Y) - top))
        if c.tank:
            c.checks.setdefault("filter", []).append(float(min(X) + 389))
    return p


def sketch(c, n, u, t):
    if n == "orbit":
        c.rect(-10, -15, 1100, 1341, 0, "ffce96")
        for a in [175, 488, 827, 1140]:
            c.line([(0, a), (1080, a)], "d78e66", 6)
            c.line([(0, a + 8), (1080, a + 8)], "ffe3b0", 6)
        shell(c, 884, 287, 1.25)
        c.oval(544, 885, 478, 465, "8ca9bc", AQUA, 8)
        c.oval(540, 855, 462, 459, "75cfe2", AQUA, 8)
        c.oval(540, 855, 381, 381, "a2e8ef", AQUA, 6)
        c.oval(540, 855, 361, 361, "94e1f1", "edffff", 14)
        for j in range(41):
            a = j * 2 * pi / 41
            c.oval(
                540 + 421 * cos(a),
                855 + 420 * sin(a),
                28,
                19,
                ["f9daaa", "f2baa9", "db9d88"][j % 3],
                "b98774",
                3,
                a=a + pi / 2,
            )
        a = 2 * pi * u * 1.65 + 0.15
        for j in range(8):
            b = a - 0.62 - 0.25 * j
            bubble(c, 540 + 202 * cos(b), 855 + 202 * sin(b), 13 - j)
        x, y = 540 + 202 * cos(a), 855 + 202 * sin(a)
        # Roll around the sightline so the camera looks down on the dorsal fin.
        c.fish(x, y, 305, t=t, yaw=pi / 2, pitch=-a - pi / 2, roll=pi / 2)
    elif n == "compare":
        # Two moments, same eye level and same shelf, on a quiet comparison plate.
        c.rect(-20, -20, 1120, 1340, 0, "ffefd2")
        c.rect(-20, 996, 1120, 345, 0, "ffd49d", "b7785c", 5)
        c.line([(540, 190), (540, 1164)], "e6b294", 5)
        for j in range(2):
            c.push(268 + 540 * j, 848, 0.54)
            aquarium(
                c,
                t,
                garden=j,
                inside=lambda c, y: c.fish(0, 8, 146 + j * 150, t=t, yaw=1.47),
            )
            shell(c, 340, 368, 1.03)
            c.pop()
            for h in [-1, 1]:
                c.line(
                    [
                        (268 + j * 540 + h * (41 + 41 * j), 1103),
                        (268 + j * 540 + h * (41 + 41 * j), 1143),
                    ],
                    INK,
                    8,
                )
            c.line(
                [
                    (268 + j * 540 - 41 - 41 * j, 1123),
                    (268 + j * 540 + 41 + 41 * j, 1123),
                ],
                INK,
                8,
            )


def shot(n, u, t):
    c = Canvas(1080, 1920, None)
    orig = n
    if n == "rewind":
        n = ["perfect", "round", "sun", "partial", "cloud", "rain", "home"][int(u * 7)]
        t = -t
    j = names.index(n)
    if n == "loop":
        j = 0
        t = 0
    window = j <= names.index("gulp")
    c.window = window
    interior(c, window, t, n in ("sun", "hot", "gulp"))
    c.close = False
    if n in inserts:
        bench(c, n, u, t)
    elif n in ("orbit", "compare"):
        sketch(c, n, u, t)
    else:
        main(c, n, u, t, j)
    if orig == "rewind":
        for x in (74, 157):
            c.path([(x, 311), (x + 74, 269), (x + 74, 353)], "fff1b2", INK, 6)
    if n == "ring":
        z = ease(u, 0, 0.55)
        c.line(
            [
                (540 + 497 * cos(a), 837 + 434 * sin(a))
                for a in np.linspace(-1.7, -1.7 + pi * 2.056 * z, 126)
            ],
            "ff483c",
            16,
        )
    foreground(c, j, n not in group("stand away shade checksun"))
    return c


def main(c, n, u, t, j):
    tank = c.tank = j >= names.index("wide") and n not in group(
        "wait changes checkbowl loop"
    )
    big = c.big = n in group("big neck waste ammonia")
    garden = j >= names.index("garden") and n != "loop"
    running = (j > names.index("install")) if tank else False
    show = n not in group(
        "plain pour drain wide surface volume bigger install weeks cycle often ready plan loop"
    )
    if n == "garden":
        garden = ease(u, 0, 0.65)
    if n == "install":
        running = ease(u, 0.47, 0.94)
    L = length(n)
    if big:
        L /= 1.47
    if tank:
        L = 189
    water = (
        1 if n in group("cloud net empty drain") else 2 if n in group("hot gulp") else 0
    )
    level = {
        "plain": 0,
        "loop": 0,
        "pour": ease(u, 0, 0.89),
        "drain": 1 - ease(u, 0, 0.48),
        "quarter": 1 - 0.225 * ease(u),
        "part": 0.775,
        "refill": 0.775 + 0.225 * ease(u),
        "changes": 1 - 0.225 * sin(pi * u) ** 2,
        "checkpart": 1 - 0.22 * ease(u),
        "wide": ease(u, 0.15, 0.92),
    }.get(n, 1.0)
    top = 298 - level * (520 + 54 * big)
    # Midpoints and angles of the spine. Movement and tail wave share the clock.
    x = -87 + 164 * ease(u)
    y = 13 * sin(t * 3.31)
    yaw = 1.42 + 0.07 * sin(4 * t)
    pitch = 0.052 * cos(4 * t)
    fold = 0
    gape = 0
    mood = ""
    beat = 1
    if n in frames:
        x = -70 + 127 * ease(u)
        y = 6 + 12 * sin(t * 2.55)
    if n in group("fins low chlorine back spread"):
        fold = (
            ease(u, 0.07, 0.8)
            if n == "fins"
            else 1 - ease(u, 0.2, 0.77) if n == "spread" else 1
        )
        y = 22 + 136 * fold + 4 * sin(t * 3)
        x = -38 + 64 * u * (1 - fold)
        yaw = 1.25 if n != "back" else -0.94
        mood = "sad" if fold > 0.68 else ""
        beat = 1 - 0.88 * fold
    if n in group("treat afternoon better glide"):
        x = -148 + 289 * ease(u)
        y = -15 + 23 * cos(pi * 2 * u)
        yaw = 1.39 if n != "better" else -1.4
        if n == "better":
            x = -x
    if n in group("sink bite pinch checkfeed"):
        y = -65 + 11 * cos(u * 4 * pi)
        x = -97 + 26 * ease(u)
        yaw = 1.18
        pitch = 0.23 + 0.095 * sin(4 * pi * u)
        gape = 0.18 + 0.77 * (0.5 + 0.5 * cos(u * 4 * pi))
    if n == "none":
        y = 91
        pitch = -0.54
        x = -30
    if n == "tiny":
        yaw = 0.17 * sin(t * 3)
        mood = "happy"
        x = 0
    if n in group("hot gulp morning sign dawn"):
        x = -46 + 9 * sin(4 * t)
        pitch = 0.46 + 0.03 * sin(t * 4)
        yaw = 1.21 if n not in ("sign", "gulp") else 0.77
        y = top + 0.396 * L + 9 + 3 * sin(8 * t)
        gape = 0.13 + 0.867 * (0.5 + 0.5 * sin(13 * t))
        beat = 0.42
    if n in group(
        "quarter part changes checkpart ill test red ammonia often ready checktest vet"
    ):
        x = -102 + 32 * cos(t * 2)
        y = 46 + 9 * sin(3 * t)
    if n == "under":
        x = -134 + 235 * ease(u)
        y = 37 + 24 * sin(pi * u)
        pitch = -0.1 * cos(pi * u)
    if n == "peck":
        x = -29 + 27 * sin(pi * u)
        y = 60 + 22 * sin(u * pi)
        pitch = -0.53 - 0.16 * sin(pi * u)
        gape = 0.8 * sin(pi * u) ** 2
    if n == "rest":
        x = 74
        y = 72
        beat = 0.24
        yaw = -1.12
    if n in ("explore", "simple", "unwell"):
        yaw = 1.36 * (1 - ease(u, 0.01, 0.69)) + 0.11 * sin(t * 4)
        x = -13
        if n == "simple":
            gape = 0.41 * (0.5 + 0.5 * sin(t * 9))
    if n == "middle":
        yaw = 1.44 - 2.88 * ease(u)
        x = 73 + 88 * sin(u * pi)
        y = -34 * sin(u * pi * 2)
    if n == "move":
        x = -83 + 181 * ease(u)
        y = -99 + 104 * ease(u)
    if n == "depends":
        x = -221 + 462 * ease(u)
    # Alternating full-vessel views and tracking closeups.
    mag = 0.994 if not tank else 0.737
    if n == "plain":
        mag = 0.944 + 0.05 * ease(u)
    if n == "loop":
        mag = 1.15 - 0.206 * ease(u)
    if n == "pour":
        mag = 1.04
    if n in group("stand checksun"):
        mag = 0.838 if not tank else 0.65
    if n in group("away shade"):
        mag = 0.92
    if n in group("big neck waste ammonia"):
        mag = 1.102
    if n in group("volume bigger surface weeks often ready"):
        mag = 0.72 + 0.058 * u
    zoom = {
        "fins": 480,
        "low": 554,
        "chlorine": 382,
        "spread": 405,
        "treat": 426,
        "sink": 412,
        "pinch": 307,
        "bite": 557,
        "none": 406,
        "tiny": 648,
        "back": 497,
        "refill": 324,
        "hot": 343,
        "gulp": 562,
        "afternoon": 469,
        "under": 439,
        "peck": 546,
        "rest": 464,
        "explore": 584,
        "morning": 481,
        "sign": 615,
        "small": 406,
        "waste": 370,
        "move": 331,
        "glide": 476,
        "middle": 524,
        "today": 388,
        "checkfeed": 377,
        "simple": 594,
        "better": 373,
        "unwell": 557,
    }
    c.close = n in zoom
    if c.close:
        mag = (zoom[n] + 32 * ease(u)) / L
    X = 540
    Y = 838
    if c.close:
        X -= (
            x
            * mag
            * (
                0.73
                if n in ("afternoon", "glide", "treat", "better", "under")
                else 0.97
            )
        )
        Y = 848 - y * mag + 16 * sin(t * 2.7)
    if not c.close and mag < 0.92:
        Y += min(77, 370 * (0.97 - mag))
    if n == "surface":
        mag = 0.918
        Y = 944
    if n == "bigger":
        mag = 0.74 + 0.095 * ease(u)
        Y = 915
    if n == "install":
        mag = 0.88 + 0.20 * ease(u)
        X = 596 + 233 * ease(u)
        Y = 890
    if n == "stand":
        X -= 295 * (1 - ease(u))
    if n in ("wide", "big"):
        Y -= 132 * (1 - ease(u, 0.02, 0.61))
    if n in ("red", "test", "often", "ready", "vet", "checktest"):
        mag = 0.964 if tank else 1.075
        X = 467
    if n in ("ill", "ammonia"):
        X = 493
    if n == "checkfeed":
        mag = 1.37
        Y = 923
        X = 630
    if n == "pinch":
        mag = 1.32
        Y = 950
        X = 626
    if n == "spread":
        mag = 1.57 + 1.41 * ease(u, 0.36, 0.9)
        X = 430 + 110 * ease(u, 0.2, 0.8)
        Y = 842 - y * mag
    if n == "net":
        x = -134
        y = 6
    if n == "rain":
        x = -29
    if n == "hot":
        x = -46 + 9 * sin(4 * t)
    if n == "checkpart":
        x = 60
    if n in ("part", "changes", "quarter"):
        x = -17
    if n == "refill":
        mag = 1.22
        X = 463
        Y = 862
    if n in ("morning", "dawn", "gulp", "sign"):
        pitch = 0.66 + 0.035 * sin(7 * t)
        yaw = 0.99 if n != "sign" else 0.46
        y = top + 0.442 * L + 6 + 4 * sin(t * 8)
        if c.close:
            Y = 851 - y * mag
    if n == "hot":
        X -= 113
    if n == "red":
        mag = 1.25
        X = 505
        Y = 919
    if n == "weeks":
        mag = 0.75 + 0.055 * ease(u)
    if n == "ready":
        mag = 1.07
        Y = 857
    if n in ("plain", "loop", "pour"):
        Y = 838

    def inside(c, sy):
        if n in group("rain sink cloud net empty"):
            for i in range(32):
                xx = 207 * sin(27 * i) + 11 * sin(t * 3 + i)
                yy = {
                    "rain": -230 + 439 * ease(u - 0.018 * i, 0.03, 0.86),
                    "sink": -32 + 252 * ease(u + i * 0.02, 0, 1.12),
                    "net": 214 - 380 * ease(u),
                }.get(n, 218)
                if n == "net":
                    xx = 157 + 77 * sin(i * 32)
                    yy -= 103 * ease(u)
                c.oval(xx, yy + 9 * cos(i * 17), 10, 6, "ad693b", INK, 2, a=sin(i))
        if n in ("waste", "ammonia"):
            for a in range(21):
                c.oval(
                    306 * sin(3.08 * a + t * 0.2),
                    166 * cos(a * 7 + t * 0.11),
                    10 * ease(u + a * 0.012) if n == "waste" else 10,
                    9,
                    "be7674",
                    "954f61",
                    2,
                )
        if n == "move":
            net(c, -94, -158 - 184 * u, 0.85, -0.12)
        if show:
            p = actor(
                c,
                n,
                x,
                y,
                L,
                t,
                sy,
                yaw=yaw,
                pitch=pitch,
                fold=fold,
                gape=gape,
                mood=mood,
                beat=beat,
            )
            mouth = rz(pi + yaw) @ rx(pitch) @ vec(0, 0.475, -0.042)
            mx, my = x + mouth[0] * L, y - mouth[2] * L
            if n in group("sink bite pinch checkfeed"):
                for a in range(2 if n == "bite" else 1):
                    v = (2 * u + a * 0.52) % 1
                    if v < 0.89:
                        crumb(
                            c,
                            mx + 23 * (1 - v),
                            sy + 9 + (my - sy - 8) * v,
                            8 + 1.4 * sin(t),
                            t,
                        )
            if n in group("treat home explore glide unwell simple"):
                for a in range(3):
                    v = (t * 0.75 + a * 0.33) % 1
                    bubble(c, mx + 18 * sin(v * 4) + 8, my - 132 * v - 9, 3 + 8 * v)
        if n in ("under", "rest"):
            c.path(
                [
                    (-268, 142),
                    (-294, -94, -136, -194, 106, -113),
                    (-127, -40, -186, -132, -268, 142),
                ],
                "70c762",
                "27555a",
                5,
            )
            c.line([(-249, 65), (-223, -72, -74, -119, 34, -109)], "c4eb81", 5)
        if n == "peck":
            rock(c, 142, 217, 0.91, "9bbac7", "6783a2")
        if n in group("quarter part changes checkpart"):
            c.line([(-291, 101), (-291, -306)], "42758a", 34)
            c.line([(-291, 101), (-291, -306)], "b9f9fc", 23)
        if n == "net":
            net(c, 159, 114 - 480 * ease(u), 0.98)
        if n in ("hot", "sun"):
            temp(c, 263, 15, 0.77, 69 + 68 * (ease(u) if n == "sun" else 1))

    if n in ("away", "stand", "shade", "checksun") or (
        tank and not c.close and Y + mag * 361 < 1288
    ):
        bottom = Y + mag * 361
        c.rect(-100, bottom - 6, 1280, 1298 - bottom + 6, 14, "e6a069", "9e6047", 5)
        c.rect(-80, bottom - 4, 1240, 18, 0, "ffdc98")
    c.push(X, Y, mag)
    aquarium(c, t, water, tank, level, garden, running, inside, big)
    if not c.close:
        shell(c, 339 if not tank else 508, 372, 1.09)
    if n in ("home", "perfect", "plain", "loop"):
        for i in range(3):
            sparkle(c, -275 + 72 * i, -309 - 82 * sin(i), 23 + 19 * cos(5 * t + i * 5))
    if n == "pour":
        stream(c, -86, -435, top, t, 1.07)
        faucet(c, -86, -533, 1.08)
    if n in ("rain", "pinch", "checkfeed"):
        hand(c, 92, -445 + 13 * cos(t * 6), 1.1, -0.12)
        for i in range(17 if n == "rain" else 2):
            v = (u * 2 + i * 0.345) % 1
            crumb(
                c,
                22 + (122 if n == "rain" else 23) * v * sin(i * 19),
                -448 + 239 * v * v,
                10,
                t + i,
            )
    if n in ("refill", "spread"):
        stream(c, 139, -383, top, t, 0.94)
        jug(c, 292, -413, 0.786, -0.926)
    if n in ("quarter", "part", "changes", "checkpart"):
        c.line([(-291, -241), (-291, -560, -516, -554, -494, -108)], AQUA, 34)
        c.line([(-291, -241), (-291, -560, -516, -554, -494, -108)], "c3f2f6", 22)
        bucket(c, -420, 25, 0.72)
        if n == "part":
            c.line([(108, -222), (264, -222), (264, top), (108, top)], INK, 7)
    if n == "drain":
        a = ease(u, 0.33, 0.5)
        if a:
            q = 143 * sin(u * 27)
            hand(c, 201 + q, 15, 1.3)
            c.rect(q - 23, -91, 156, 183, 32, "ffde6b", INK, 5)
            for i in range(4):
                sparkle(c, -182 + 107 * i, -152 - 28 * sin(i * 7), 34 * a)
    if n in group("ill test red ammonia often ready checktest vet"):
        dip = (
            1 - ease(u, 0.22, 0.68)
            if n not in ("red", "ill")
            else ease(u) if n == "ill" else 0
        )
        sy = -125 - (307 if big else 255) * (1 - dip)
        col = (
            0
            if n == "ill" or (n == "test" and u < 0.35)
            else 2 if n in ("ready", "checktest", "vet") and u > 0.28 else 1
        )
        hand(c, 341, sy - 123, 1.12, -0.33)
        strip(c, 209, sy, 1.29, col)
        if n == "red" or (n == "ready" and u > 0.47):
            sparkle(c, 262, sy + 111, 42)
    if n in ("neck", "surface"):
        v = 269 if big else 583
        for h in [-1, 1]:
            c.line(
                [
                    (0, top + 11),
                    (v * h, top + 11),
                    (h * (v - 39), top - 17),
                    (v * h, top + 11),
                    (h * (v - 39), top + 39),
                ],
                INK,
                14,
            )
            c.line(
                [
                    (0, top + 11),
                    (v * h, top + 11),
                    (h * (v - 39), top - 17),
                    (v * h, top + 11),
                    (h * (v - 39), top + 39),
                ],
                "ffef82",
                7,
            )
    if n == "weeks":
        calendar(c, 149, -19, 1.72, u)
    c.pop()
