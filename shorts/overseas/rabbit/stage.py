"""RB-006 shot choreography. Coordinates are in metres, +Z up."""

from bunny import (
    FRIEND_STYLE,
    RABBIT_STYLE,
    at,
    cos,
    ease,
    face,
    np,
    pi,
    rabbit,
    rx,
    ry,
    rz,
    sin,
    vec,
)

# isort: split
# Import bunny first to add the shared rendering modules to the search path.

from birds import Camera, Scene
from yard import bowl

from home import hay, hide, hutch, litter, panel, pen, rug
from scenery import foreground, garden, hand, hawk, living
from script import LINES

NAMES = [x["scene"] for x in LINES]
SIDE = 1.5 * pi
LEFT = 0.5 * pi
WIDE = (0.22, -1, 0.42)
HIDE = (-0.79, 0.55, 0)
TRAY = (0.78, 0.53, 0)
POND = (-0.39, -0.48, 0)


def scene(c, u, t):
    if c == "rewind":
        names = ["inside", "doors", "box", "hay", "room", "solid"]
        m = u * len(names)
        s, cam, fx = scene(names[int(m)], 0.87 - 0.72 * (m % 1), t)
        return s, cam, [("back",)]
    if c == "one":
        name = ["room", "box", "inside"][int(u * 3)]
        s, cam, fx = scene(name, 0.86, t)
        return s, cam, [("ring", s.space)]
    j = NAMES.index(c)
    v = ease(u)
    inside = j >= NAMES.index("move") and c not in ("loop", "start", "count")
    s = (
        Scene("lounge")
        if inside
        else garden(
            c
            not in (
                "feet",
                "dance",
                "wire",
                "board",
                "mat",
                "rest",
                "bonk",
                "wall",
                "paper",
                "top",
                "corner",
                "dots",
                "trail",
                "in",
            ),
            cleared=c in ("run", "chew", "teeth", "jaw", "learn", "freeze", "nose"),
        )
    )
    s.checks = {}
    fx = []
    cam = None

    def shot(aim, span, angle=0.27, pan=0, decor=True):
        nonlocal cam
        cam = Camera(aim, (pan, -1, angle), span)
        if decor:
            foreground(s, cam, 0 if c == "loop" else j, inside)

    def bun(p=(0, 0, 0), yaw=pi, friend=False, **kw):
        return rabbit(
            s,
            p,
            yaw,
            t + (0.62 if friend else 0),
            style=FRIEND_STYLE if friend else RABBIT_STYLE,
            eye=cam.B[2],
            **kw
        )

    def safety(a, roof=0.366):
        s.checks["hutch"] = [
            float(
                min(
                    0.381 - np.max(abs(a[:, 0])),
                    0.216 - np.max(abs(a[:, 1])),
                    roof - a[:, 2].max(),
                )
            )
        ]

    def solo(x=-0.16, y=0, z=0, **kw):
        a = bun((x, y, z), **kw)
        safety(a)

    def shine(p):
        fx.append(("spark", p, u))

    def dash(a, b, y, n, amount):
        x = a + (b - a) * amount
        f = (amount * n) % 1
        flight = max(0, 1 - ((f - 0.48) / 0.44) ** 2)
        return bun(
            (x, y, 0.094 * flight),
            SIDE if b > a else LEFT,
            leap=flight,
            fold=0.38 * flight,
            tilt=0.065 * sin(f * pi * 2),
        )

    if c in ("plain", "loop"):
        a = v if c == "plain" else 0.56 * (1 - ease(u, 0, 0.95))
        shot(
            (0, 0, 0.157 - 0.046 * a),
            1.90 - 0.894 * a,
            0.315 - 0.145 * a,
            0.30 - 0.178 * a,
        )
        hutch(s)
    elif c == "set":
        d = 1 - ease(u, 0.04, 0.68)
        away = ease(u, 0.65, 0.96)
        z = 0.04 * d
        y = -0.431 * d
        shot((-0.15, y * 0.77, 0.133), 0.579 - 0.107 * v, 0.17, 0.13 - 0.24 * v)
        hutch(s)
        a = bun((-0.16, y, z), fold=0.613 + 0.031 * d, tilt=0.057)
        for i in [-1, 1]:
            hand(
                s,
                (
                    -0.16 + i * (0.076 + 0.38 * away),
                    y - 0.016 - 0.262 * away,
                    z + 0.048,
                ),
                0.43,
                rz(-0.61 if i > 0 else pi + 0.61) @ ry(-0.16),
            )
    elif c in ("home", "start", "count"):
        shot(
            (-0.054 * (1 - v), 0, 0.133),
            0.87 + 0.245 * v,
            0.151 + 0.07 * v,
            0.08 - 0.168 * v,
        )
        hutch(s, section=True)
        solo(fold=0.46, tilt=0.104 * sin(t * 3.5))
        s.space = (0.155, -0.035, 0.131)
        if c == "count":
            fx.append(("ring", s.space))
        if c == "home":
            shine((0.24, -0.237, 0.334))
    elif c in ("feet", "dance", "wire"):
        foot = c != "wire"
        if c == "feet":
            shot(
                (-0.151, 0, 0.138 - 0.026 * v), 0.473 - 0.053 * v, 0.32 + 0.04 * v, 0.36
            )
        if c == "dance":
            shot((-0.16, 0, 0.102), 0.36 - 0.012 * v, 0.18, -0.084)
        if c == "wire":
            shot(
                (-0.155, 0, 0.089 + 0.063 * v),
                0.377 + 0.069 * v,
                0.136,
                0.024 + 0.189 * v,
            )
        hutch(s, roof=not foot, section=True)
        lift = (
            sin(2 * pi * u)
            if c == "dance"
            else (0.6 * sin(pi * u) if foot else 0.5 * sin(4 * pi * u))
        )
        solo(lift=lift, mood="worried", fold=0.43)
    elif c in ("board", "mat"):
        a = ease(u, 0.04, 0.81)
        board = c == "board"
        shot(
            (-0.04, -0.23 * (1 - a) if board else 0, 0.04),
            1.071 - 0.24 * v if board else 0.813 - 0.063 * v,
            0.65 + 0.31 * v,
            -0.253 if board else 0.24,
        )
        hutch(s, a if board else 1, 0 if board else a, roof=False)
        hand(
            s,
            (
                (-0.149 if board else -0.27 + 0.621 * a),
                (-0.211 - 0.48 * (1 - a) if board else -0.137)
                - 0.44 * ease(u, 0.81, 1),
                0.063 if board else 0.098,
            ),
            0.78,
            rz(pi + 0.52) @ ry(-0.39),
            extend=True,
        )
    elif c in ("rest", "solid"):
        a = ease(u, 0.05, 0.79) if c == "rest" else 1
        if c == "rest":
            shot(
                (-0.082 + 0.045 * v, 0, 0.118 - 0.017 * v),
                0.465 + 0.076 * v,
                0.246 + 0.062 * v,
                -0.14 + 0.18 * v,
            )
        else:
            shot((-0.045, 0, 0.123), 0.69 + 0.216 * v, 0.19, -0.166)
        hutch(s, 1, 1, section=True)
        solo(
            -0.079,
            0,
            0.036,
            yaw=SIDE,
            fold=0.72,
            flop=a,
            mood="sleep" if a > 0.73 else "",
        )
    elif c == "bonk":
        d = ease(u, 0.07, 0.68) - 0.55 * ease(u, 0.74, 0.98)
        shot((-0.118, 0, 0.155 + 0.025 * v), 0.524 - 0.097 * v, 0.108, 0.08 - 0.14 * v)
        hutch(s, 1, 1, section=True)
        solo(
            -0.119,
            0,
            0.036,
            fold=0.67 + 0.032 * d,
            rise=0.396 * d,
            mood="surprise" if d > 0.84 else "",
        )
        if 0.64 < u < 0.88:
            fx.append(("stress", (-0.134, 0, 0.384)))
    elif c in ("wall", "small"):
        a = ease(u, 0.07, 0.68) if c == "wall" else 1
        x = -0.123 + 0.32 * a
        f = sin(pi * a)
        if c == "wall":
            shot((x + 0.047, 0, 0.168), 0.556 - 0.071 * v, 0.16, -0.125)
        else:
            shot((0.126 * (1 - v), 0, 0.16), 0.572 + 0.531 * v, 0.195, -0.26 * v)
        hutch(s, 1, 1, section=True)
        solo(
            x,
            0,
            0.036 + 0.031 * f,
            yaw=SIDE,
            fold=0.708 + 0.168 * f,
            leap=0.36 * f,
            mood="surprise" if a > 0.88 else "",
        )
    elif c == "open":
        a = ease(u, 0.04, 0.39)
        d = ease(u, 0.38, 0.84)
        shot(
            (0.338 + 0.299 * d, 0, 0.175),
            0.838 + 0.75 * v,
            0.268 + 0.234 * v,
            -0.054 + 0.138 * v,
        )
        hutch(s, 1, 1, a, section=True)
        if a < 1:
            hand(
                s,
                (
                    0.396 + 0.437 * sin(a * pi / 2),
                    0.207 - 0.438 * cos(a * pi / 2),
                    0.169,
                ),
                0.51,
                ry(-0.37),
            )
        with at(s, (1.92, 0, 0)):
            pen(s, join=True)
        bun(
            (0.155 + 0.756 * d, 0, 0.036 * (1 - d) + 0.056 * abs(sin(2 * pi * d))),
            SIDE,
            fold=0.71 * (1 - ease(d, 0.61, 0.96)),
            leap=0.36 * abs(sin(2 * pi * d)),
        )
    elif c == "stand":
        shot(
            (0, 0, 0.146 + 0.035 * v),
            0.488 + 0.05 * v,
            0.257 - 0.137 * v,
            0.349 - 0.358 * v,
        )
        pen(s)
        bun(rise=ease(u, 0.09, 0.75), tilt=0.083 * sin(pi * u))
    elif c == "run":
        x = -1.11 + 2.19 * u
        shot(
            (x + 0.031, 0, 0.173), 0.822 - 0.22 * v, 0.205 + 0.141 * v, 0.23 - 0.354 * v
        )
        pen(s)
        dash(-1.11, 1.08, 0, 5, u)
    elif c == "twist":
        a = ease(u, 0.076, 0.825)
        f = 4 * a * (1 - a)
        x = 0.77 - 1.082 * a
        shot((x, 0, 0.172 + 0.152 * f), 0.641 + 0.131 * f, 0.263, -0.174 + 0.269 * v)
        pen(s)
        bun(
            (x, 0, 0.236 * f),
            LEFT + 1.152 * f,
            leap=f,
            twist=0.501 * sin(2 * pi * a),
            fold=0.296 * f,
            tilt=0.13 * f,
        )
    elif c == "room":
        shot((-0.108, 0, 0.109), 0.806 + 0.67 * v, 0.466 + 0.346 * v, 0.15)
        pen(s)
        bun((-0.32, 0, 0), pi + 0.453, tilt=-0.093)
        s.space = (0.136, 0, 0.118)
    elif not inside:
        outside(c, u, v, t, s, shot, bun, fx, shine)
    else:
        indoors(c, u, v, t, s, shot, bun, fx, shine, dash)
    return s, cam, fx


def outside(c, u, v, t, s, shot, bun, fx, shine):
    def pellets(x, y, z=0, count=4):
        for j in range(count):
            s.oval(
                (x + 0.028 * cos(j * 2.3), y + 0.023 * sin(j * 1.9), z + 0.01),
                (0.012, 0.012, 0.011),
                s.mat("854e38", "563042", 0.42),
                n=14,
            )

    def nibble(x=-0.149):
        return bun((x, 0, 0), SIDE, chew=1, nod=0.048 * sin(t * 12))

    pen(s)
    if c in ("chew", "teeth"):
        if c == "chew":
            shot((1.278, 0, 0.125), 0.52 - 0.094 * v, 0.27, -0.25 + 0.166 * v)
        else:
            shot(
                (1.325, -0.016, 0.112),
                0.455 - 0.055 * v,
                0.98 - 0.29 * v,
                -0.277 + 0.175 * v,
            )
        # The low cross rail is on the inside of the pen.
        panel(s, (1.431, 0, 0.092), (0.076, 0.18, 0.184), "ecaa64")
        bun(
            (1.236 + 0.005 * cos(18 * t), 0, 0),
            SIDE,
            chew=2,
            nod=-0.044 + 0.056 * cos(18 * t),
            fold=0.22,
            turn=-0.43,
        )
        for j in range(6):
            f = (t * 2.3 + j * 0.17) % 1
            s.oval(
                (1.39 - 0.068 * f, -0.083 - 0.043 * f, 0.111 * (1 - f * f)),
                (0.006, 0.003, 0.003),
                s.mat("ffdc87", width=0.16),
                ry(7 * f),
                10,
            )
    elif c in ("pile", "size", "more", "jaw", "grind", "hay"):
        amount = 1
        if c == "pile":
            shot((0.104, 0, 0.094), 0.567 - 0.077 * v, 0.43, 0.12 + 0.207 * v)
            amount = ease(u, 0.08, 0.83)
        elif c == "size":
            shot((0.025, 0, 0.144), 0.837 + 0.112 * v, 0.22, -0.12 + 0.155 * v)
            bun((-0.184, 0, 0), pi + 0.53, tilt=0.147 * sin(5 * u))
        elif c == "more":
            shot((0.086, 0, 0.089), 0.547 - 0.048 * v, 0.63 - 0.192 * v, -0.327)
            amount = 0.52 + 0.48 * ease(u, 0.251, 0.82)
        elif c == "jaw":
            shot((-0.025, -0.043, 0.127), 0.421 - 0.049 * v, 0.12, 0.86 - 0.51 * v)
            bun(
                (-0.046, 0.038, 0),
                pi + 0.31,
                chew=1,
                fold=0.27,
                tilt=0.039 * sin(t * 5),
            )
        elif c == "grind":
            shot((-0.093, 0, 0.137), 0.475 + 0.047 * v, 0.284 + 0.15 * v, 0.24)
            nibble()
        else:
            shot((0.06, 0, 0.113), 0.867 + 0.323 * v, 0.37, 0.108)
            nibble()
        if c in ("pile", "more"):
            z = 0.319 - 0.155 * amount + 0.37 * ease(u, 0.812, 1)
            hand(s, (0.211, 0, z), 0.59, ry(-0.77))
            for j in range(9):
                f = (u * 3 + 0.161 * j) % 1
                if 0.045 < u < 0.826:
                    s.oval(
                        (
                            0.153 + 0.105 * cos(11 * j) * f,
                            -0.047 + 0.058 * sin(5 * j),
                            0.111 + (z - 0.11) * (1 - f * f),
                        ),
                        (0.047, 0.005, 0.005),
                        s.mat("dfd659", width=0.3),
                        ry(4 * f + j),
                        10,
                    )
        if c == "jaw":
            hay(s, (0.197, -0.038, 0), 0.74)
        else:
            hay(s, (0.155, 0, 0), 1.05, amount)
    elif c in ("dots", "trail"):
        dots = [(-0.435, -0.218), (-0.166, 0.162), (0.286, -0.068)]
        if c == "dots":
            shot(
                (-0.433 + 0.053 * v, -0.218, 0.021),
                0.298 + 0.156 * v,
                1.03 + 0.436 * v,
                0.18,
            )
        else:
            x = np.interp(ease(u, 0.155, 0.86), [0, 0.52, 1], [-0.444, -0.163, 0.283])
            y = np.interp(ease(u, 0.155, 0.86), [0, 0.52, 1], [-0.217, 0.161, -0.065])
            if u > 0.735:
                shot((0.39, 0, 0.105), 0.594 + 0.066 * v, 1.157, -0.20)
            else:
                shot((x, y, 0.051), 0.702 + 0.159 * sin(pi * u), 2.31 + 0.91 * v, 0.115)
            if u > 0.735:
                bun((0.494, 0.041, 0), pi - 0.59, tilt=-0.135)
        for x, y in dots:
            pellets(x, y)
        hay(s, (-0.417, 0.42, 0))
    elif c in ("learn", "paper", "top", "snack", "corner", "box"):
        x, y, _ = TRAY
        level = ease(u, 0.065, 0.721) if c == "learn" else 1
        paper = 0 if c == "learn" else ease(u, 0.066, 0.873) if c == "paper" else 1
        food = (
            0 if c in ("learn", "paper") else ease(u, 0.06, 0.88) if c == "top" else 1
        )
        if c == "learn":
            shot(
                (x, y, 0.263 - 0.192 * level),
                0.999 - 0.212 * v,
                0.527,
                0.26 - 0.171 * v,
            )
            hand(
                s,
                (
                    x + 0.291,
                    y,
                    0.5 * (1 - level) + 0.115 + 0.371 * ease(u, 0.726, 0.99),
                ),
                0.504,
                ry(-0.6),
            )
        elif c == "paper":
            shot((x, y - 0.052, 0.067), 0.787 - 0.066 * v, 1.52 + 0.33 * v, -0.277)
        elif c == "top":
            shot((x + 0.057, y, 0.079), 0.616 + 0.114 * v, 0.577, -0.106)
            hand(
                s,
                (x + 0.205, y, 0.302 - 0.124 * food + 0.44 * ease(u, 0.806, 1)),
                0.469,
                ry(-0.57),
            )
        else:
            if c == "snack":
                shot((x - 0.046, y, 0.122), 0.572 - 0.038 * v, 0.311, 0.155)
            elif c == "corner":
                shot(
                    (x - 0.152, y - 0.087, 0.076),
                    0.558 + 0.166 * v,
                    1.523,
                    -0.433 + 0.157 * v,
                )
            else:
                shot((0.476, 0.316, 0.082), 1.176 + 0.457 * v, 0.967, -0.047)
                s.space = (0.161, 0.358, 0.106)
            bun((x - 0.103, y, 0.052), SIDE, chew=1, nod=0.047 * sin(11 * t))
            if c != "snack":
                pellets(x - 0.226, y - 0.094, 0.048, 3)
        first = len(s.verts)
        litter(s, (x, y, 0.5 * (1 - level)), paper, food)
        s.protect = [
            ("tray", np.concatenate([part[:, :3] for part in s.verts[first:]]))
        ]
        if c == "box":
            hay(s, (-0.422, 0.611, 0))
    elif c in ("shadow", "freeze", "prey", "build", "again", "in", "nose", "doors"):
        x, y, _ = HIDE
        if c in ("shadow", "freeze", "prey"):
            if c == "shadow":
                shot(
                    (x - 0.067, 0.058, 0.103),
                    1.251 - 0.537 * v,
                    0.98 - 0.524 * v,
                    0.163,
                )
                hawk(s, x - 1.11 + 2.17 * u, 0.029)
            elif c == "freeze":
                shot(
                    (x - 0.155, -0.007, 0.129),
                    0.437 - 0.049 * v,
                    0.189,
                    0.386 - 0.212 * v,
                )
            else:
                shot(
                    (x - 0.172 + 0.534 * v, 0.038, 0.128),
                    0.54 + 1.59 * v,
                    0.301 + 0.549 * v,
                    -0.14,
                )
                litter(s, TRAY)
                hay(s, (0.12, 0.596, 0))
            bun(
                (x - 0.146, 0.037, 0),
                pi + 0.49,
                tilt=-0.097 if c == "freeze" else -0.097 * v,
                mood="surprise" if c != "shadow" or u > 0.396 else "",
            )
        else:
            drop = 1 - ease(u, 0.08, 0.691) if c == "build" else 0
            hide(s, (x, y, 0.566 * drop))
            if c == "build":
                shot(
                    (x, y, 0.41 * drop + 0.139),
                    1.164 - 0.207 * v,
                    0.416 - 0.245 * v,
                    0.257 - 0.213 * v,
                )
                hand(
                    s,
                    (x + 0.22, y, 0.36 + 0.566 * drop + 0.698 * ease(u, 0.739, 0.984)),
                    0.693,
                    ry(-0.68),
                )
            elif c == "again":
                shot((x, 0.217, 0.106), 1.066 - 0.194 * v, 0.688 - 0.249 * v, 0.082)
                hawk(s, x - 1.12 + 2.129 * u, 0.03)
                bun((x - 0.2, 0.037, 0), pi - 0.407, mood="surprise", fold=0.42 * v)
            elif c == "in":
                shot(
                    (x - 0.15, 0.302, 0.104),
                    0.731 - 0.135 * v,
                    0.481 - 0.22 * v,
                    -0.051,
                )
                a = bun((x - 0.2, 0.045 + 0.475 * v, 0), 0, fold=1, crouch=1)
                tunnel(s, a, -0.2)
            else:
                if c == "nose":
                    shot(
                        (x + 0.2, 0.356, 0.092),
                        0.414 - 0.041 * v,
                        0.14,
                        0.116 - 0.162 * v,
                    )
                else:
                    shot((x, 0.369, 0.131), 0.912 + 0.113 * v, 0.187, -0.189)
                out = ease(u, 0.066, 0.752) if c == "nose" else 1
                a = bun(
                    (x + 0.2, 0.53 - 0.237 * out, 0),
                    pi,
                    fold=1,
                    crouch=1,
                    tilt=0.08 * sin(t * 5),
                )
                tunnel(s, a, 0.2)
    elif c in ("summer", "flat", "risk"):
        if c == "summer":
            shot((-0.092, 0, 0.211), 2.811 - 1.818 * v, 0.558 - 0.194 * v, 0.247)
            hide(s, HIDE)
            litter(s, TRAY)
            hay(s, (0.132, 0.577, 0))
            shine((0.451, 0, 0.453))
        elif c == "flat":
            shot((-0.117, -0.206, 0.115), 0.72 - 0.127 * v, 0.276 + 0.281 * v, -0.057)
        else:
            shot((-0.073, -0.181, 0.089), 0.473 - 0.061 * v, 0.659, 0.51 - 0.267 * v)
        bun(
            (-0.149, -0.155, 0),
            SIDE,
            flop=v if c == "flat" else int(c == "risk"),
            hot=True,
            fold=0.309 if c == "summer" else 0.524,
        )
    else:
        raise ValueError(c)


def tunnel(s, a, dx):
    x, y, z = a.T
    offset = abs(x - HIDE[0] - dx)
    within = abs(y - HIDE[1] + 0.18) < 0.02
    radius = np.sqrt(offset**2 + np.maximum(z - 0.121, 0) ** 2)
    s.checks["arch"] = [
        float(0.12 - radius[within].max()) if within.any() else 0.12,
        float(0.72 - y.max()),
    ]


def water(s, reflect=False, t=0):
    first = len(s.verts)
    bowl(s, POND, 1.11)
    s.protect = [("bowl", np.concatenate([v[:, :3] for v in s.verts[first:]]))]
    if reflect:
        # Project the actual animated head onto a shallow blue water surface.
        # The rim is in front and the highlight ripples independently.
        first = len(s.verts)
        old_cache = s._paint_ids
        s._paint_ids = {}
        m = len(s.materials)
        with at(
            s,
            np.add(POND, [0, -0.022, 0.087]),
            rx(-pi / 2) @ rz(pi) @ ry(0.16 * sin(4 * t)),
            0.242,
        ):
            face(s, RABBIT_STYLE, t, "", vec(0, 1, 0), 0.38, 0, False)
        for part in s.verts[first:]:
            x, y, z = part[:, :3].T
            z[:] = 0.087 + (z - 0.087) * 0.046
            y[:] += 0.0014 * np.sin(151 * x + 4 * t)
        for color in s.materials[m:]:
            for j in [0, 3, 6, 9]:
                color[j : j + 3] = 0.69 * color[j : j + 3] + 0.31 * vec(96, 205, 249)
            color[12] *= 0.49
            color[15] = 0
        s._paint_ids = old_cache
        for i in [-1, 1]:
            s.oval(
                np.add(POND, [0.054 * i, 0.019 * i + 0.004 * cos(t * 4), 0.092]),
                (0.023, 0.002, 0.0007),
                s.mat("deffff", width=0, lit=1),
                rz(0.19),
                18,
            )


def indoors(c, u, v, t, s, shot, bun, fx, shine, dash):
    wide = c in ("move", "window", "inside", "perfect", "half")
    split = c in ("social", "slow", "fixed", "pens", "checkpair", "checkslow")
    if c in ("move", "window"):
        offset = 1.49 * (1 - (v if c == "window" else 0))
    else:
        offset = 0
    living(s, offset, c in ("move", "window"))
    rug(s)
    pen(s, divider=split)
    if wide or split or c in ("checkdoors", "bond", "checkrun", "today", "checkfloor"):
        hide(s, HIDE)
        litter(s, TRAY)
        hay(s, (0.249, 0.594, 0))
    if (wide and c != "half") or c in ("still", "water", "reflection", "look"):
        water(s, c in ("water", "reflection"), t)
    if c == "move":
        shot(
            (0.03 - 0.527 * v, 0.459 - 0.682 * v, 0.584 - 0.507 * v),
            3.987 - 3.18 * v,
            0.46 + 0.165 * v,
            0.14,
        )
        bun((-0.636, -0.149, 0), pi + 0.471, flop=1, fold=0.59)
    elif c == "window":
        shot(
            (-0.237, 0.433, 0.482),
            3.716 - 0.412 * v,
            0.32 + 0.194 * v,
            0.068 - 0.131 * v,
        )
        bun(
            (-0.636 + 0.162 * v, -0.149, 0), pi + 0.56, flop=1 - v, fold=0.559 * (1 - v)
        )
    elif c == "wash":
        shot((-0.48, -0.184, 0.15), 0.519 - 0.103 * v, 0.21, 0.28 - 0.348 * v)
        bun(
            (-0.474, -0.149, 0),
            pi + 0.141,
            groom=0.76 + 0.24 * sin(13 * t),
            mood="happy",
            tilt=0.124 * sin(9 * t),
            fold=0.203,
        )
    elif c in ("inside", "perfect"):
        if c == "inside":
            shot((-0.069, -0.139, 0.169), 1.306 + 0.244 * v, 0.793, 0.064)
        else:
            shot((-0.024, 0.146, 0.227), 3.816 - 0.648 * v, 0.761 - 0.203 * v, 0.218)
            shine((-0.648, 0.443, 0.402))
            fx.append(("spark", (0.924, 0.549, 0.31), 1 - u))
        bun((-0.411, -0.173, 0), pi + 0.122, tilt=0.064, fold=0.09)
        s.space = (0.207, -0.196, 0.11)
    elif c in ("still", "water"):
        if c == "still":
            shot(
                (-0.196 - 0.192 * v, -0.293, 0.07),
                1.228 - 0.698 * v,
                0.616 - 0.146 * v,
                -0.152 + 0.411 * v,
            )
        else:
            shot(
                (-0.389, -0.398 - 0.067 * v, 0.072),
                0.603 - 0.108 * v,
                0.724 + 0.537 * v,
                0.12,
            )
        bun(
            (-0.389, -0.216, 0),
            pi,
            nod=-0.421 - 0.162 * v,
            tilt=0.089 * sin(3 * t),
            fold=0.32,
        )
    elif c == "reflection":
        shot((-0.39, -0.512, 0.069), 0.414 - 0.042 * v, 3.16 + 0.92 * v, -0.161)
    elif split:
        if c == "social":
            # Cut from her half to both pens.
            a = ease(u, 0.49, 0.94)
            if u < 0.48:
                shot((-0.249, -0.221, 0.132), 0.466 + 0.051 * v, 0.208, 0)
            else:
                shot((0, -0.221, 0.119), 1.134 - 0.232 * a, 0.197 + 0.18 * v, 0)
            left, right = -0.266, 0.367 - 0.091 * a
        elif c in ("fixed", "checkpair"):
            shot((0, -0.242, 0.144), 0.964 - 0.088 * v, 0.49 - 0.286 * v, 0)
            left, right = -0.27, 0.27
        elif c == "slow":
            shot((0.012, -0.22, 0.202), 0.924 + 0.417 * v, 0.847 + 0.635 * v, 0.046)
            left, right = -0.278, 0.275
        else:
            shot((0, -0.205, 0.114), 1.151 - 0.236 * v, 0.271 + 0.344 * v, -0.023)
            left, right = -0.309 + 0.038 * v, 0.30 - 0.03 * v
        bun(
            (left, -0.202, 0),
            pi + (0.539 if c == "fixed" else 1.11),
            tilt=0.064 * sin(4 * t),
            fold=0.17,
        )
        if c != "social" or u >= 0.48:
            bun(
                (right, -0.201, 0),
                pi - (0.531 if c == "fixed" else 1.11),
                True,
                tilt=-0.102 * sin(4 * t),
            )
    elif c == "bond":
        shot((-0.143, -0.15, 0.139), 1.489 - 0.602 * v, 0.477, -0.15)
        bun((-0.389, -0.213, 0), pi + 0.23, tilt=0.108)
        bun(
            (0.396 - 0.532 * v, -0.199, 0.057 * abs(sin(2 * pi * v))),
            LEFT,
            True,
            leap=0.33 * abs(sin(2 * pi * v)),
            tilt=-0.071,
        )
    elif c == "look":
        shot((-0.294, -0.293, 0.119), 0.765 - 0.094 * v, 0.476 - 0.216 * v, 0.039)
        bun(
            (-0.389, -0.208, 0),
            pi + 0.642 * v,
            nod=-0.436 + 0.593 * v,
            tilt=0.117 * v,
            fold=0.32 - 0.152 * v,
        )
        bun((-0.126, -0.19, 0), LEFT, True, tilt=-0.101)
    elif c in ("groom", "return"):
        him = c == "groom"
        q = sin(3 * pi * u) ** 2
        shot(
            (-0.263, -0.223, 0.161),
            0.545 - 0.078 * v if him else 0.536 - 0.042 * v,
            0.244 if him else 0.394,
            0.176 if him else -0.216,
        )
        bun(
            (-0.387 + (0.019 * q if not him else 0), -0.211, 0),
            pi + 0.49 if him else SIDE,
            turn=-0.62 if not him else None,
            fold=0.413 if him else 0.23,
            mood="happy" if him else "",
            nod=-0.396 if him else -0.09 - 0.141 * q,
            tilt=0.083,
            crouch=0.35 if him else 0,
        )
        bun(
            (-0.115 - 0.018 * q * him, -0.192, 0),
            LEFT if him else pi - 0.602,
            True,
            turn=0.51 if him else None,
            mood="" if him else "happy",
            nod=-0.076 - 0.17 * q if him else -0.162,
            tilt=-0.105,
        )
    elif c in ("flop", "friend", "half"):
        a = ease(u, 0.06, 0.42) if c == "flop" else 1
        b = ease(u, 0.546, 0.949) if c == "flop" else 1
        if c == "flop":
            shot(
                (-0.253, -0.218, 0.132 - 0.046 * v),
                0.733 - 0.108 * v,
                0.25 + 0.313 * v,
                0.047,
            )
        elif c == "friend":
            shot((-0.264, -0.245, 0.102), 0.556 + 0.051 * v, 0.483, 0.083)
        else:
            shot(
                (-0.248, -0.233, 0.117),
                0.651 + 0.456 * v,
                0.435 + 0.508 * v,
                0.23 - 0.28 * v,
            )
        bun(
            (-0.369, -0.172, 0),
            pi + 0.106,
            flop=a,
            roll=0.98 * a + 0.19 * sin(pi * a),
            fold=0.32 + 0.368 * a,
            mood="sleep" if a > 0.65 else "",
            tilt=-0.127,
        )
        bun(
            (-0.148, -0.176, 0),
            pi - 0.11,
            True,
            flop=b,
            roll=-0.99 * b - 0.19 * sin(pi * b),
            fold=0.424 * b,
            mood="sleep" if b > 0.63 else "",
            tilt=-0.124 - 0.087 * b,
        )
    elif c in ("today", "checkfloor"):
        if c == "today":
            shot((-0.156, -0.79, 0.143), 0.837 - 0.192 * v, 0.721, 0.156)
            hand(
                s, (-0.131, -0.811, 0.244 - 0.201 * sin(pi * u)), 0.616, ry(-0.43), True
            )
            bun((-0.325, -0.51, 0), pi + 0.47, tilt=0.159)
        else:
            shot((-0.33, -0.729, 0.074), 0.527 - 0.045 * v, 0.443 - 0.161 * v, -0.236)
            bun(
                (-0.355, -0.619, 0),
                pi + 0.139,
                lift=0.316 * sin(2 * pi * u),
                fold=0.576,
            )
            panel(s, (0, -0.982, -0.05), (2.98, 0.182, 0.037), "fac481")
    elif c == "checkrun":
        if u < 0.53:
            shot((-0.516, 0, 0.18), 0.526, 0.24, 0.11)
            bun((-0.516, 0, 0), rise=sin(pi * u / 0.53))
        else:
            f = (u - 0.53) / 0.47
            shot((-0.516 + 1.014 * f, 0, 0.152), 0.701, 0.389, -0.25)
            dash(-0.516, 0.498, 0, 2, f)
    elif c == "checkhay":
        shot((0.163, -0.044, 0.128), 0.649 - 0.096 * v, 0.404, 0.041)
        hay(s, (0.307, 0, 0))
        bun((0.016, 0, 0), SIDE, chew=1)
    elif c == "checkdoors":
        shot((HIDE[0], 0.323, 0.126), 1.097 - 0.174 * v, 0.29, 0.192 - 0.32 * v)
        for i in [-1, 1]:
            fx.append(("spark", (HIDE[0] + 0.2 * i, 0.327, 0.159), u))
    else:
        raise KeyError(c)
