"""LB-007 shot list. The mint box follows the cat, the periwinkle one stays in the hall."""

from script import LINES
from studio import (
    BIG,
    FILL,
    HIGH,
    SIDE,
    THIN,
    Camera,
    at,
    background,
    bag,
    blossom,
    clump,
    cos,
    dishes,
    ease,
    foreground,
    kitty,
    panel,
    pi,
    room,
    ry,
    rz,
    scoop,
    sin,
    tub,
    vec,
)

NAMES = [x["scene"] for x in LINES]


def palm(s, p, angle=0):
    with at(s, p, rz(angle)):
        skin = s.mat("ffbb94", "d58470", 0.56, 82)
        s.cylinder(
            (0.024, 0.016, 0.024),
            (1.51, 0.93, 1.06),
            0.063,
            s.mat("7297c2", "47578c", 0.62),
            24,
        )
        s.cylinder(
            (0.025, 0.014, 0.023),
            (0.074, 0.047, 0.064),
            0.068,
            s.mat("91cadd", "4f85ae", 0.54),
            24,
        )
        s.oval((0, 0, 0), (0.074, 0.059, 0.061), skin)
        for j in range(4):
            s.oval(
                (-0.037, (j - 1.5) * 0.023, -0.013),
                (0.052, 0.014, 0.021),
                skin,
                ry(-0.47),
            )
        s.oval((-0.004, -0.043, 0.004), (0.023, 0.026, 0.053), skin, ry(-0.94))


def stream(s, u, z, small=False):
    f = ease(u, 0.04, 0.24) * (1 - ease(u, 0.78, 0.98))
    top = vec(0.017 + 0.056 * sin(6 * u), 0, 0.26 + 0.18 * (1 - f))
    with at(s, top, ry(2.45 - 0.32 * (1 - f))), at(s, (0, 0, -0.275)):
        bag(s, small)
    palm(s, top + [-0.039, -0.066, 0.114])
    if f > 0.03:
        for i in range(90):
            a = (u * 3.6 + i * 0.618) % 1
            q = top * (1 - a * a) + vec(0, 0, z) * a * a
            r = (0.008 + 0.002 * sin(i)) * f
            s.oval(
                q + [0.017 * cos(5 * i), 0.021 * sin(i), 0.006],
                (r, r, r * 1.39),
                s.mat("ffd293" if i % 2 else "fff1c6", width=0.12),
                n=6,
            )


def froth(s, t):
    for i in range(46):
        r = 0.011 + 0.016 * abs(sin(i * 1.31))
        p = vec(0.23 * cos(i * 3), 0.13 * sin(i * 13), 0.025 + r + 0.007 * cos(i + t))
        s.oval(p, (r, r, r), s.mat("e6faff", "abdcec", 0.34, 45), n=14)
        s.oval(
            p + [-r * 0.42, -r * 0.52, r * 0.72],
            (r * 0.25,) * 3,
            s.mat("ffffff", width=0),
            n=8,
        )


def grit(s, sign, v):
    for i in range(36):
        f = (v + i * 0.010) % 1
        if f > 0.56:
            continue
        f /= 0.56
        s.oval(
            (
                sign * (0.167 - f * (0.162 + 0.023 * (i % 4))),
                -(0.049 + 0.016 * (i % 4)),
                FILL + 0.33 * f * (1 - f) * (0.58 + 0.1 * (i % 6)),
            ),
            (0.005, 0.004, 0.005),
            s.mat("fcca78" if i % 2 else "fff3c6", width=0.25),
            n=8,
        )


def scene(c, u, t):
    if c == "rewind":
        names = ["daily", "clumps", "depth", "flowers", "size", "home", "plain"]
        phase = u * len(names)
        s, cam, _ = scene(names[int(phase)], 0.96 - 0.90 * (phase % 1), t)
        return s, cam, [("back",)]
    s = room()
    j = NAMES.index(c)
    fx = []
    cam = None
    v = ease(u)
    place = "laundry"
    if c in ("far", "hurry", "hall", "near", "extra", "used", "checkcount"):
        place = "hall"
    if c in ("pause", "away"):
        place = "door"
    if c == "dinner":
        place = "food"
    if NAMES.index("corner") <= j < NAMES.index("loop") and c != "checkcount":
        place = "corner"
    spin = 0
    if c == "spin":
        spin = ease(u, 0.25, 0.7)
    if c in ("bolt", "rattle"):
        spin = 1
    offset = 0.435 * (v if c == "step" else 1 if c in ("rattle", "separate") else 0)
    background(s, place, spin, t, c != "separate", offset)

    def shot(x=0, y=0, z=0.116, w=0.77, a=0.59, pan=0.16):
        nonlocal cam
        cam = Camera((x, y, z), (pan, -1, a), w)

    def cat(x=0, y=0, z=FILL, yaw=SIDE, pose="stand", **kw):
        return kitty(s, cam, t, (x, y, z), yaw, pose, **kw)

    def wide(zoom=1):
        shot(0.016, 0.126, 0.191, 1.21 * zoom, 0.575, 0.122)

    def tackle(phase):
        # A short hop. The airborne interval spans both pairs of paws crossing the lip.
        f = ease(phase)
        z = 0.002 + f * (THIN - 0.002) + 0.163 * sin(pi * f)
        cat(-0.632 + 0.637 * f, -0.026, z, SIDE, "walk", phase=phase * 8)

    if c in ("plain", "loop", "home", "where", "drum", "meals"):
        tub(s, True, 0 if c in ("plain", "loop", "where", "drum", "meals") else 0.031)
        if c in ("plain", "loop"):
            a = v if c == "plain" else 1 - v
            shot(
                0.016 * (1 - a),
                0.126 * (1 - a),
                0.191 * (1 - a) + 0.043 * a,
                1.21 - 0.68 * a,
                0.575 + 0.2 * a,
                0.122 - 0.29 * a,
            )
        else:
            wide(1.0 - 0.057 * v if c == "home" else 1)
            if c == "drum":
                shot(-0.154, 0.147, 0.224, 0.865, 0.469, -0.091)
            if c == "meals":
                shot(0.184, 0.017, 0.13, 0.956, 0.781, 0.093)
        if c == "drum":
            fx.append(("ring", (-0.218, 0.225, 0.347), (333, 293)))
        if c == "meals":
            fx.append(("ring", (0.455, 0, 0.035), (131, 184)))
    elif c in ("pour", "mix", "more"):
        small = c == "pour"
        f = ease(u, 0.19, 0.86)
        z = (
            0.017 + 0.016 * f
            if small
            else 0.018 + 0.003 * f if c == "mix" else THIN + (FILL - THIN) * f
        )
        shot(
            0.044,
            0,
            0.117,
            0.506 + 0.045 * v if small else 0.725 - 0.071 * v,
            0.69,
            -0.21,
        )
        tub(s, small, z)
        stream(s, u, z, small)
    elif c in ("front", "back", "stuck"):
        tub(s, True, 0.032)
        if c == "front":
            shot(-0.055, 0, 0.111, 0.65 - 0.077 * v, 0.45, 0.24)
        if c == "back":
            shot(-0.101, 0, 0.109, 0.637, 0.704, -0.34 + 0.21 * v)
        if c == "stuck":
            shot(-0.071, 0.003, 0.087, 0.616 + 0.044 * v, 1.38, 0.09)
        cat(
            -0.078,
            0,
            0.032,
            SIDE + (0.251 * sin(pi * u) if c == "stuck" else 0),
            mood="worried",
            tilt=0.153 * sin(6 * t),
            hold=0.75 * sin(pi * u),
            straddle=True,
        )
        if c == "back":
            fx.append(("stress", (-0.247, 0, 0.253)))
    elif c in ("swap", "hall", "corner"):
        z = 0.277 * (1 - ease(u, 0.035, 0.77))
        shot(0, 0.01, 0.113, 0.995 - 0.115 * v, 0.61, -0.19 + 0.33 * v)
        with at(s, (0, 0, z)):
            tub(s, fill=THIN if c == "swap" else FILL, blue=c == "hall")
        if u < 0.96:
            palm(
                s,
                (
                    0.323 + 0.23 * ease(u, 0.76, 0.96),
                    -0.032,
                    HIGH + z + 0.057 + 0.24 * ease(u, 0.76, 0.96),
                ),
            )
    elif c in ("length", "checksize"):
        tub(s, fill=THIN if c == "length" else FILL)
        shot(0.0, -0.109, 0.01, 0.891 - 0.061 * v, 1.18, 0.025)
        cat(0.032, -0.387, 0.002)
        fx.append(("measure", (0, 0.002, 0.129), BIG))
    elif c in ("turn", "size"):
        tub(s, fill=THIN)
        if c == "turn":
            shot(0, 0, 0.083, 0.816, 1.18, 0.19)
            cat(
                0.055,
                -0.009,
                THIN,
                SIDE - v * 2 * pi,
                "walk",
                phase=u * 6 * pi,
                nod=-0.54 * ease(cos(SIDE - v * 2 * pi), -0.14, 0.53),
                compact=True,
            )
        else:
            shot(0.023, 0, 0.117, 0.759 - 0.048 * v, 0.48, 0.293)
            cat(z=THIN, yaw=-2.08)
    elif c in ("flowers", "fine", "checkfine"):
        tub(s, fill=FILL if c == "checkfine" else THIN)
        if c == "flowers":
            wide()
        else:
            shot(-0.115, -0.074, 0.101, 0.64 - 0.067 * v, 0.66, -0.19)
        with at(s, (-0.215, -0.098, THIN if c != "checkfine" else FILL), rz(0.142)):
            bag(s, c == "flowers")
        if c == "flowers":
            for i in range(3):
                f = (u + i / 3) % 1
                blossom(
                    s,
                    (0.092 + 0.064 * cos(6 * f + i), -0.063, 0.043 + 0.32 * f),
                    0.033 * sin(pi * f) + 0.001,
                )
        else:
            for i in range(16):
                s.oval(
                    (
                        0.087 + 0.04 * cos(i),
                        -0.118 + 0.05 * sin(i),
                        THIN + 0.007 + 0.014 * sin(5 * i) ** 2,
                    ),
                    (0.013, 0.011, 0.008),
                    s.mat("ffe2af", width=0.19),
                    n=8,
                )
    elif c in ("sniff", "again", "sneeze", "enter"):
        tub(s, fill=THIN)
        if c == "enter":
            shot(
                -0.598 + 0.596 * v,
                -0.022,
                0.122 + 0.107 * sin(pi * v),
                0.645,
                0.51,
                0.16,
            )
            tackle(u)
        else:
            shy = ease(u, 0.18, 0.7) if c == "sneeze" else 0
            x = -0.635 - 0.178 * shy
            shot(x + 0.134, -0.048, 0.106, 0.465 + 0.231 * shy, 0.415, 0.295)
            cat(
                x,
                -0.039,
                0.002,
                SIDE,
                "stand" if shy else "sniff",
                mood="happy" if 0.02 < shy < 0.42 else "worried" if shy else "",
                turn=-0.29 - 0.978 * shy,
                nod=-0.18 + 0.187 * shy,
                tilt=sin(shy * pi) * 0.35,
            )
            if c == "sniff":
                blossom(s, (-0.314, -0.042, 0.122), 0.026)
            if c == "sneeze" and 0.09 < u < 0.48:
                fx.append(("stress", (x + 0.25, -0.047, 0.171)))
    elif c == "scent":
        tub(s, fill=THIN)
        shot(0.047, 0, 0.115, 0.581 - 0.073 * v, 0.413, 0.28)
        cat(y=-0.02, z=THIN, yaw=-2.71, compact=True, tilt=0.14)
    elif c in ("sound", "scrape", "thin", "dig", "cover", "dig2", "cover2", "depth"):
        shallow = c in ("sound", "scrape", "thin")
        reverse = c in ("cover", "cover2")
        z = THIN if shallow else FILL
        hollow = (
            0
            if shallow or c == "depth"
            else -(1 - ease(u, 0.15, 0.9)) if reverse else ease(u, 0.06, 0.77)
        )
        tub(s, fill=z, hollow=hollow)
        if shallow:
            s.oval(
                (0.157, -0.044, z + 0.001),
                (0.088, 0.041, 0.003),
                s.mat("61cabd", "328986", width=0.32),
            )
        sign = -1 if reverse else 1
        if c == "thin":
            shot(0.025, 0, 0.079, 0.748, 1.67, 0.09)
        elif c == "depth":
            shot(0, 0, 0.127, 0.784, 0.57, 0.41)
        elif c == "scrape":
            shot(0.116, -0.042, 0.058, 0.409, 0.386, 0.165)
        else:
            shot(
                sign * 0.079,
                -0.028,
                0.134 if not shallow else 0.095,
                0.574 - 0.055 * v,
                0.48 + 0.13 * v,
                0.23 * sign,
            )
        phase = u * (3 if c in ("sound", "scrape", "dig") else 2) + 0.01
        cat(
            y=0.007,
            z=z,
            yaw=-SIDE if reverse else SIDE,
            dig=phase if c != "depth" else 0,
            nod=-0.383 if c != "depth" else 0.04,
            shallow=shallow,
        )
        if not shallow and c != "depth":
            grit(s, sign, phase)
        if c == "scrape":
            fx.append(("stress", (0.141, -0.088, 0.033)))
    elif c in ("days", "clumps", "paws", "four"):
        tub(s, clumps=1 + int(v * 8) if c == "days" else 9)
        if c == "days":
            shot(0, 0, 0.073, 0.78 + 0.051 * v, 1.047, 0.225)
        if c == "clumps":
            wide(1.018)
        if c in ("paws", "four"):
            if c == "paws":
                shot(-0.023 + 0.076 * v, -0.206, 0.185, 0.59 + 0.073 * v, 0.405, 0.071)
            else:
                shot(0, -0.177, 0.122, 0.765, 1.486, 0.056)
            cat(y=-0.243, z=HIGH, perch=True, mood="worried", nod=-0.165)
    elif c in ("scoop", "checkclean"):
        q = ease(u, 0.23, 0.75)
        x = 0.13 + 0.052 * q
        z = FILL + 0.186 * q
        shot(0.087, -0.056, 0.137, 0.57 + 0.06 * v, 0.77, -0.22)
        tub(s, clumps=0)
        with at(s, (x, -0.08 + 0.044 * (1 - ease(u, 0, 0.23)), z), rz(-0.81)):
            scoop(s)
            clump(s, (0, 0, 0.013))
            palm(s, (0, 0.216, 0.096))
    elif c in ("soap", "mild"):
        shot(0, 0, 0.087, 0.796 - 0.18 * v if c == "soap" else 0.482, 0.836, 0.12)
        tub(s, fill=0)
        froth(s, t)
        x = 0.147 * sin(4 * pi * u)
        with at(s, (x, 0.01, 0.051), rz(0.235)):
            panel(s, (0, 0, 0), (0.148, 0.089, 0.046), "ffe797")
            panel(s, (0, 0, -0.019), (0.15, 0.09, 0.012), "65bcb1")
            palm(s, (0.012, 0, 0.066))
        if c == "mild":
            s.oval(
                (-0.103, -0.135, 0.041),
                (0.075, 0.046, 0.024),
                s.mat("fffce0", width=0.55),
            )
    elif c in (
        "clean",
        "inside",
        "daily",
        "only",
        "count",
        "perfect",
        "morning",
        "used",
        "checkcount",
    ):
        tub(s, clumps=int(c == "used"), blue=place == "hall")
        if c == "clean":
            if u < 0.411:
                shot(0, 0, 0.123, 0.78, 0.632, 0.102)
                stream(s, u / 0.411, FILL)
            else:
                shot(0.022, 0, 0.126, 0.618, 0.73, 0.34)
                cat(hold=1 - ease(u, 0.44, 0.87))
        elif c == "inside":
            shot(0, 0, 0.093, 0.73, 1.49, -0.048)
            cat(yaw=-1.99)
        elif c in ("daily", "perfect"):
            wide(0.946 - 0.032 * v)
            if c == "daily":
                shot(0.034, 0.018, -0.026, 0.956 - 0.018 * v, 0.674, 0.34)
        elif c in ("only", "count"):
            shot(0.045, 0, 0.083, 0.846 + 0.236 * v, 0.84, 0.216)
        else:
            shot(0.038, -0.033, 0.079, 0.811 - 0.173 * v, 0.963, 0.249)
        if c in ("perfect", "morning", "daily"):
            fx.append(("spark", (0.172, -0.075, 0.15), v))
    elif c in ("far", "hurry", "near", "extra"):
        if c in ("near", "extra"):
            tub(s, blue=True)
            if c == "extra":
                shot(
                    0.0,
                    -0.462 + 0.461 * v,
                    0.085 - 0.067 * v + 0.094 * sin(pi * v),
                    0.676,
                    0.84,
                    -0.12,
                )
                cat(
                    0,
                    -0.548 + 0.548 * v,
                    0.002 + FILL * v + 0.141 * sin(pi * v),
                    0,
                    "walk",
                    phase=u * 9,
                    nod=-0.36,
                )
            else:
                y = -0.994 + 0.443 * v
                shot(0, y * 0.62, 0.056, 0.967, 0.809, 0.43)
                cat(0, y, 0.002, 0, "walk", phase=u * 14)
        else:
            y = -0.142 - (0.84 * v if c == "hurry" else 0)
            shot(
                0,
                y,
                0.109,
                1.025 - 0.275 * v if c == "far" else 0.606 + 0.096 * v,
                0.499,
                -0.179,
            )
            cat(
                0,
                y,
                0.002,
                -2.94,
                "walk" if c == "hurry" else "stand",
                mood="surprise",
                phase=u * 27,
            )
    elif c in ("pause", "away"):
        q = 0 if c == "pause" else ease(u, 0, 0.71)
        y = -0.092 + 0.31 * (ease(u, 0.58, 1) if c == "away" else 0)
        shot(0, y, 0.124, 0.655 - 0.137 * v if c == "pause" else 0.761, 0.422, 0.19)
        cat(
            0,
            y,
            0.002,
            -pi + pi * q,
            "walk" if c == "away" else "stand",
            mood="worried",
            hold=1 - q,
            tilt=-0.201 * sin(pi * u),
            phase=u * 11,
            compact=True,
        )
    elif c in ("spin", "bolt", "rattle"):
        tub(s)
        if c == "spin":
            shot(-0.063, 0, 0.198, 0.963 - 0.106 * v, 0.338, -0.313)
            cat(
                y=-0.021,
                yaw=-2.293,
                compact=True,
                mood="surprise" if u > 0.57 else "",
                tilt=0.19 * sin(pi * v),
            )
        else:
            h = ease(u, 0.068, 0.886)
            z = 0.002 + FILL * (1 - h) + (0.274 if c == "bolt" else 0.142) * sin(pi * h)
            y = -0.564 * h
            shot(
                0.018,
                y,
                0.123 + z,
                0.735 + 0.205 * (1 - v),
                0.44,
                0.42 if c == "bolt" else -0.18,
            )
            if c == "rattle" and u < 0.37:
                wide(1.08)
            cat(
                0.013,
                y - 0.017,
                z,
                -2.84,
                "walk",
                compact=True,
                mood="surprise",
                phase=u * 9,
            )
            if 0.066 < u < 0.44:
                fx.append(("stress", (-0.173, y, 0.355 + z)))
    elif c == "step":
        tub(s)
        shot(0, 0.114 + 0.161 * v, 0.137, 1.25 + 0.084 * v, 0.649, 0.122)
        palm(s, (0.311, -0.147, 0.151))
    elif c == "separate":
        shot(0.416, 0.404, 0.128, 0.762, 0.653, 0.159)
        with at(s, (0.502 + 0.109 * v, 0.435, 0.281 * v)):
            dishes(s, -0.049)
            palm(s, (0.025, -0.109, 0.069))
            palm(s, (0.025, 0.109, 0.069))
    elif c == "dinner":
        shot(-0.036, 0, 0.114, 0.657, 0.681, 0.198)
        dishes(s, 0.119)
        cat(-0.155, -0.086, 0.002, SIDE, "sniff", nod=-0.28)
    elif c in ("view", "distant", "slow", "tail", "quiet", "checkroom"):
        tub(s)
        if c in ("view", "checkroom"):
            shot(0.02, 0.014, 0.118, 1.15 - 0.228 * v, 0.71, -0.29 + 0.447 * v)
        if c == "distant":
            shot(0.033, -0.522, 0.111, 0.613 - 0.111 * v, 0.437, 0.26)
            cat(0, -0.533, 0.002, -2.188, tilt=0.13 * sin(4 * t))
        if c in ("slow", "tail"):
            h = v if c == "tail" else 1 - v
            z = 0.002 + FILL * (1 - h) + 0.182 * sin(pi * h)
            y = -0.533 * h
            shot(0, y, 0.079 + z, 0.708, 0.618, 0.256)
            cat(0, y, z, -2.98 if c == "tail" else 0.061, "walk", phase=u * 13)
        if c == "quiet":
            shot(0, -0.304, -0.025, 0.904, 0.754, 0.103)
            cat(0, -0.536, 0.002, -2.29, "walk", phase=u * 5)
    elif c in ("today", "simple", "different", "stop", "vet"):
        tub(s)
        angle = 0.47 if c in ("today", "simple") else 0.25
        shot(
            -0.01,
            -0.464,
            0.108,
            {
                "today": 0.559,
                "simple": 0.62,
                "different": 0.466,
                "stop": 0.48 - 0.092 * v,
                "vet": 0.44,
            }[c],
            angle,
            0.257 - 0.38 * v,
        )
        cat(
            0,
            -0.454,
            0.002,
            -pi,
            "sit",
            tilt=(
                0.185 * sin(2.7 * t)
                if c in ("today", "different")
                else 0.057 * sin(3 * t)
            ),
        )
    else:
        raise ValueError(c)
    foreground(s, cam, 0 if c == "loop" else j)
    return s, cam, fx
