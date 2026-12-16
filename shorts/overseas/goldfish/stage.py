"""Shot choreography. All swimming coordinates are local to the vessel."""

from room import *
from water_view import submerged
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


def vessel(c, x, y, span):
    visible = min(1080, x + span / 2) - max(0, x - span / 2)
    c.checks["vessel_width"] = [float(visible - 918)]
    c.checks["vessel_center"] = [float(y - 729.6), float(883.2 - y)]


def sketch(c, n, u, t):
    if n == "orbit":
        vessel(c, 540, 804, 924)
        c.rect(-10, -15, 1100, 1950, 0, "ffce96")
        c.push(0, -51)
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
        c.pop()
    elif n == "compare":
        # One full-size, registered split view. Both moments share the same scale.
        vessel(c, 540, 811, 911 * 1.116)
        for j in range(2):
            c.push()
            c.rect(j * 540, 0, 540, 1310, 0)
            c.push(540, 815, 1.116)
            aquarium(
                c,
                t,
                garden=j,
                inside=lambda c, y: c.fish(
                    -178 if not j else 166,
                    6,
                    146 + j * 150,
                    t=t,
                    yaw=1.47 if not j else -1.47,
                ),
            )
            shell(c, 340, 368, 1.03)
            c.pop()
            c.pop()
            center = 340 + 385 * j
            half = 81 * (j + 1)
            for h in (-1, 1):
                c.line([(center + h * half, 981), (center + h * half, 1031)], INK, 8)
            c.line([(center - half, 1006), (center + half, 1006)], INK, 8)
        c.line([(540, 253), (540, 1250)], "45425d", 10)
        c.line([(540, 253), (540, 1250)], "fff6d8", 5)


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
        if n == "bacteria":
            vessel(c, 540, 803, 911 * 1.107)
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
                (540 + 527 * cos(a), 811 + 461 * sin(a))
                for a in np.linspace(-1.7, -1.7 + pi * 2.056 * z, 126)
            ],
            "ff483c",
            16,
        )
    if not c.close:
        tabletop(c, j, n)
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
        L = 247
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
    if n in ("morning", "dawn", "gulp", "sign"):
        pitch = 0.66 + 0.035 * sin(7 * t)
        # A strict three-quarter profile keeps the far eye behind the head.
        yaw = 1.24 if n == "sign" else 1.10
        y = top + 0.442 * L + 6 + 4 * sin(t * 8)
    zoom = {
        "fins": 657,
        "low": 684,
        "chlorine": 617,
        "spread": 676,
        "treat": 631,
        "sink": 606,
        "pinch": 574,
        "bite": 708,
        "none": 646,
        "tiny": 973,
        "back": 681,
        "refill": 582,
        "hot": 583,
        "gulp": 746,
        "afternoon": 654,
        "under": 635,
        "peck": 671,
        "rest": 695,
        "explore": 780,
        "morning": 711,
        "sign": 790,
        "small": 702,
        "waste": 633,
        "move": 598,
        "glide": 642,
        "middle": 762,
        "today": 654,
        "checkfeed": 588,
        "simple": 802,
        "better": 670,
        "unwell": 848,
    }
    if n in zoom:
        size = zoom[n] + 28 * ease(u)
        cx = 540 + 0.47 * x
        cy = 849 + 13 * sin(t * 3)
        if n in ("low", "chlorine", "fins", "spread", "back"):
            cy = 842 + 105 * fold + 4 * sin(3 * t)
        if n in ("tiny", "unwell", "simple", "explore", "middle"):
            size += max(0, 1 - abs(yaw)) * 111
        if n in ("under", "afternoon", "glide", "better", "treat"):
            cx = 540 + x * 0.81
            cy += y
        if n == "middle":
            cx = 540 + 47 * sin(pi * u)
        if n in ("peck", "none"):
            cy = 857 + 27 * sin(pi * u)
        if n in ("gulp", "hot", "morning", "sign"):
            cy = 858 + 6 * sin(t * 7)
            cx = 471 if n == "hot" else 521
        if n == "move":
            cy = 788 + 108 * ease(u)
        if n in ("sink", "pinch", "bite", "checkfeed"):
            cx = 444
        pose = (
            cx,
            cy,
            size,
            dict(yaw=yaw, pitch=pitch, fold=fold, gape=gape, mood=mood, beat=beat),
        )
        return submerged(c, n, j, t, u, water, garden, pose)
    # The glass base stays on one broad, receding surface throughout.
    mag = 0.765 if tank else 1.112
    X, Y = 540, 814
    if n in ("stand", "away", "shade", "checksun"):
        mag = 0.751 if tank else 1.061
        if n == "stand":
            X -= 62 * (1 - ease(u))
    if n in ("plain", "loop"):
        mag = 1.07 + 0.042 * (ease(u) if n == "plain" else 1 - ease(u))
    if n in ("big", "neck", "ammonia"):
        mag = 1.158
    if n == "volume":
        Y = 871
        mag = 0.734
    if n == "bigger":
        mag = 0.734 + 0.045 * ease(u)
    if n in ("red", "test", "ill", "ammonia", "often", "ready", "vet", "checktest"):
        X = 531
    if n in ("wide", "big"):
        Y -= 52 * (1 - ease(u, 0.02, 0.61))
    if n == "net":
        x, y = -134, 6
    if n == "rain":
        x = -29
    if n == "checkpart":
        x = 60
    if n in ("part", "changes", "quarter"):
        x = -17
    vessel(
        c,
        X,
        Y + (6.5 if tank else -4) * mag,
        mag * (1364 if tank else 903 if big else 911),
    )
    if tank:
        top = 418 - level * 760

    def inside(c, sy):
        if n in group("rain cloud net empty"):
            for i in range(32):
                xx = 207 * sin(27 * i) + 11 * sin(t * 3 + i)
                yy = {
                    "rain": -230 + 439 * ease(u - 0.018 * i, 0.03, 0.86),
                    "net": 214 - 380 * ease(u),
                }.get(n, 218)
                if n == "net":
                    xx = 157 + 77 * sin(i * 32)
                    yy -= 103 * ease(u)
                c.oval(xx, yy + 9 * cos(i * 17), 10, 6, "ad693b", INK, 2, a=sin(i))
        if n == "ammonia":
            for a in range(21):
                c.oval(
                    306 * sin(3.08 * a + t * 0.2),
                    166 * cos(a * 7 + t * 0.11),
                    10,
                    9,
                    "be7674",
                    "954f61",
                    2,
                )
        if show:
            actor(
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
            if n == "home":
                for a in range(3):
                    v = (t * 0.75 + a * 0.33) % 1
                    bubble(c, mx + 18 * sin(v * 4) + 8, my - 132 * v - 9, 3 + 8 * v)
        if n in group("quarter part changes checkpart"):
            c.line([(-291, 101), (-291, -306)], "42758a", 34)
            c.line([(-291, 101), (-291, -306)], "b9f9fc", 23)
        if n == "net":
            net(c, 159, 114 - 480 * ease(u), 0.98)
        if n in ("hot", "sun"):
            temp(c, 263, 15, 0.77, 69 + 68 * (ease(u) if n == "sun" else 1))

    c.push(X, Y, mag)
    aquarium(
        c, t, water, tank, level, garden, running, inside, big, depth=120 if tank else 0
    )
    if not c.close:
        shell(
            c,
            339 if not tank else 508,
            492 if tank else 372,
            1.09 if not tank else 1.48,
        )
    if n in ("home", "perfect", "plain", "loop"):
        for i in range(3):
            sparkle(c, -275 + 72 * i, -309 - 82 * sin(i), 23 + 19 * cos(5 * t + i * 5))
    if n == "pour":
        stream(c, -86, -435, top, t, 1.07)
        faucet(c, -86, -533, 1.08)
    if n == "rain":
        hand(c, 152, -415 + 10 * cos(t * 6), 1.01, -0.065)
        for i in range(17):
            v = (u * 2 + i * 0.345) % 1
            crumb(
                c,
                84 + 122 * v * sin(i * 19),
                -409 + 202 * v * v,
                10,
                t + i,
            )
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
        sy = -125 - (120 if tank else 0) - (307 if big else 255) * (1 - dip)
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
