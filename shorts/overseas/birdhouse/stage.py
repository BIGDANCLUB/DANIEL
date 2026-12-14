"""Acting, staging, cameras. One local clock per spoken beat."""

from yard_bh import *


def peek(s, t, r=SMALL, amount=1, mood="", x=0):
    k = 0.98 if BIRD_STYLE == "A" else 0.875
    h = 0.2 if BIRD_STYLE == "B" else 0.188
    bird(
        s,
        (x, 0.172 - (0.072 if r > 0.15 else 0.147) * amount, Z - h * k),
        t=t,
        k=k,
        tilt=0.19 * sin(4 * t),
        nod=0.081,
        turn=0.18 * sin(3 * t),
        mood=mood,
        headonly=r < 0.15,
        chirp=max(0, sin(14 * t)) ** 8 * 0.51,
    )


def rim(s, t, r=SMALL, angle=0.2, mood=""):
    # Feet curl over the lip. The tail lies to one side of the entrance.
    n = len(s.verts)
    bird(
        s,
        (0, -0.028, Z - r),
        pi + angle,
        t,
        k=0.91,
        turn=0.18 * sin(t * 4),
        tilt=0.15 * sin(4 * t),
        nod=0.11,
        mood=mood,
        puff=0.5 + 0.5 * sin(t * 7),
    )
    for v in s.verts[n:]:
        x, y, z = v[:, :3].T
        limit = np.sqrt(np.maximum(0, (r - 0.002) ** 2 - x * x - (z - Z) ** 2))
        y[:] = np.where(limit > 0, y, np.minimum(y, -0.003))


def transit(s, t, y, sp=False, reverse=False):
    # The primary feathers fold back against the flanks. Keep the shoulders
    # wider than the head on the sparrow, including at his furthest reach.
    n = len(s.verts)
    k = 1.25 if sp else 0.95
    a = pi if reverse else 0
    bird(
        s,
        (0, y, Z - 0.122 * k),
        yaw=a,
        style="S" if sp else BIRD_STYLE,
        t=t,
        tuck=1,
        k=k,
        nod=0.06,
        turn=(-0.19 if reverse else -0.31),
    )
    for v in s.verts[n:]:
        x, Y, z = v[:, :3].T
        forward = (Y - y) * (-1 if reverse else 1)
        d = np.hypot(x, z - Z)
        if sp:
            maxr = 0.157 - 0.062 * np.clip((forward - 0.038) / 0.046, 0, 1)
        else:
            maxr = 0.096
        scale = (1 + (d / maxr) ** 8) ** (-1 / 8)
        x *= scale
        z[:] = Z + (z - Z) * scale


def sparrow(s, t, approach=0, peck=0, depart=0, guard=False):
    # The peg is below the opening. Only the sparrow stands here.
    u = approach + depart
    bird(
        s,
        (0.6 * u, (-0.214 if guard else -0.164) - 0.145 * u, PEG + 0.031 + 0.22 * u),
        yaw=-0.44 - 1.44 * depart,
        t=t,
        k=1.19,
        style="S",
        turn=(-0.58 if guard else -0.7) * (1 - peck) + 0.12 * sin(t * 7),
        tilt=0.095 * sin(5 * t),
        nod=-0.036 - 0.14 * peck,
        tuck=0,
        fly=sin(t * 32) if u > 0.01 else None,
        mood="angry" if peck else "",
    )


def scene(name, u, t):
    q = ease(u)
    c = name
    season = "day"
    if c in "rain pool drill empty drains extend eave roof".split():
        season = "storm"
    if c in "sun hot vents turn venting air".split():
        season = "gold"
    if c in "hand hinge clean door perfect move metal cone saw plug".split():
        season = "snow"
    if c in "night roofguest reach escape climb slide baffle".split():
        season = "dusk"
    if c in ["dawn", "again"]:
        season = "dawn"
    s = Scene(season)
    tree = 0
    fx = []
    cam = None

    def shot(w=1.13, x=0, y=0.164, z=0.418, a=0.32, b=0.145):
        nonlocal cam
        cam = Camera((x, y, z), (sin(a), -cos(a), b), w)

    def section(w=1.02, y=0.105, z=0.411, a=1.37, b=0.115):
        shot(w, 0, y, z, a, b)

    def sparkle(p, age):
        fx.append(("star", p, age))

    shot()
    if c in ("box", "hang", "loop"):
        mount = q if c == "hang" else 0
        tree = 1.81 * (1 - ease(mount, 0, 0.62))
        f = ease(u, 0.654, 0.89) if c == "box" else float(c == "hang")
        if c == "loop":
            u = t = 0
        shot(
            1.077 - 0.219 * ease(u, 0.2, 0.75) if c != "hang" else 0.858 + 0.29 * q,
            y=0.14,
            z=0.413,
            a=0.43 + 0.351 * sin(pi * f) - 0.15 * mount,
            b=0.14 + 0.094 * mount,
        )
        house(s, BIG * f, 0, 0, clean=False, drain=False)
        if c == "box" and 0.44 < u < 0.988:
            d = ease(u, 0.44, 0.681) - ease(u, 0.852, 0.99)
            drill(s, (0, -0.54 * (1 - d), Z), t, 0.98, rz(-1.965))
            for j in range(14):
                h = (j / 14 + t * 1.6) % 1
                if f > 0 and f < 1:
                    s.box(
                        (
                            sin(9 * j) * (0.06 + 0.24 * h),
                            -0.05 - 0.27 * h,
                            Z + 0.11 * cos(j) - 0.31 * h * h,
                        ),
                        (0.017, 0.013, 0.014),
                        "ffe193",
                        rx(t * 8 + j),
                    )
        if c == "hang":
            sparkle((-0.19, -0.03, 0.641), q)
    elif c in ["pair", "land", "in", "out", "shrink", "right", "replay"]:
        r = (
            BIG
            if c not in ("right", "shrink")
            else SMALL if c == "right" else BIG - (BIG - SMALL) * ease(u, 0.13, 0.38)
        )
        shot(0.798 - 0.127 * q, y=0.018, z=0.464, a=0.41 - 0.21 * q)
        house(s, r, 0, 0, clean=False, drain=False)
        if c == "pair":
            if u < 0.458:
                peek(s, t, r, 1 - ease(u, 0.16, 0.458), x=-0.032)
            v = ease(u, 0.03, 0.7)
            if u < 0.67:
                bird(
                    s,
                    (
                        0.437 * (1 - v) + 0.02,
                        -0.23 + 0.101 * v,
                        0.521 - 0.189 * v + 0.067 * ease(u, 0.485, 0.67),
                    ),
                    pi + 0.21 - (pi + 0.21) * ease(u, 0.48, 0.67),
                    t,
                    turn=-0.58 + 0.27 * ease(u, 0.48, 0.67),
                    tuck=ease(u, 0.48, 0.67),
                    fly=sin(29 * t) if u < 0.503 else None,
                    tilt=0.21 * sin(t * 4),
                    k=0.93,
                )
            else:
                transit(s, t, -0.116 + 0.359 * ease(u, 0.67, 1))
        elif c in ("land", "in"):
            shot(
                0.76,
                y=-0.063,
                z=0.445,
                a=0.87 - 0.38 * q if c == "land" else 0.94 + 0.366 * q,
                b=0.207,
            )
            if c == "land":
                sparrow(s, t, 1 - ease(u, 0, 0.54), ease(u, 0.58, 0.99))
            else:
                transit(s, t, -0.175 + 0.349 * q, True)
        elif c == "out":
            peek_y = 0.105
            bird(
                s,
                (0, peek_y, 0.288),
                t=t,
                k=1.21,
                style="S",
                headonly=False,
                mood="angry",
                chirp=1,
            )
            rng = Random(888)
            for i in range(19):
                h = max(0, (u - i * 0.017) * 1.43)
                s.oval(
                    (
                        rng.uniform(-0.48, 0.48) * h,
                        -0.112 - h * 0.32,
                        0.467 + 0.365 * h - 0.94 * h * h,
                    ),
                    (0.018, 0.024, 0.039),
                    ["a3b74f", "eed289", "7c913d"][i % 3],
                    ry(i + 12 * h),
                    n=10,
                )
        elif c == "shrink":
            shot(0.825 - 0.236 * q, y=0, z=0.474, a=0.266 * (1 - q), b=0.02)
            if u > 0.36:
                fx.append(("dim", (-r, -0.012, Z), (r, -0.012, Z)))
        elif c == "right":
            shot(0.55 + 0.108 * q, z=0.409, y=0, a=0.22)
            peek(s, t, amount=ease(u, 0, 0.29), mood="happy" if u > 0.66 else "")
        elif c == "replay":
            if u < 0.39:
                shot(1.1, y=0.123, z=0.403, a=0.31)
            else:
                shot(0.706, y=-0.061, z=0.45, a=0.69)
                sparrow(s, t, 0, 0.4)
    elif c in ["pass", "stuck", "why"]:
        tree = None if c == "why" else 0
        if tree is None:
            pole(s)
        cutbox(s, roof=float(c == "why"), vents=c == "why", drain=c == "why")
        section(
            0.734 - 0.048 * q,
            y=(-0.09 + 0.32 * q if c == "pass" else -0.072),
            z=0.449,
            a=1.463,
            b=0.093,
        )
        if c == "pass":
            transit(s, t, -0.294 + 0.541 * ease(u, 0.07, 0.93))
        else:
            reach = ease(u, 0, 0.29) - ease(u, 0.67, 1)
            transit(
                s, t, -0.207 + 0.127 * reach - 0.013 * max(0, sin(t * 16)) * reach, True
            )
            if 0.33 < u < 0.74:
                fx.append(("stress", (0.13, -0.068, 0.573), u))
    elif c in ["rain", "pool", "empty", "drains", "extend", "eave", "roof"]:
        roof = ease(u, 0.36, 0.916) if c == "extend" else float(c in ["eave", "roof"])
        drains = c not in ("rain", "pool")
        if c in ("rain", "eave", "roof"):
            house(s, roof=roof, vents=0, clean=False, drain=drains)
            shot(
                1.08 - 0.216 * q if c == "rain" else 0.829 + 0.128 * q,
                y=0.06,
                z=0.475,
                a=(
                    0.23 + 0.64 * q
                    if c == "rain"
                    else 1.21 - 0.43 * q if c == "eave" else 0.385
                ),
                b=0.094,
            )
        else:
            cutbox(s, roof=roof, vents=0, drain=drains)
            if c == "pool":
                section(0.99 - 0.256 * q, 0.127, 0.37 - 0.162 * q)
            elif c == "empty":
                section(0.81 + 0.134 * q, 0.168, 0.25 + 0.064 * q)
            elif c == "drains":
                section(0.65, 0.21, 0.075, 1.68, -0.192)
            else:
                section(1.015, 0.102, 0.416, 1.48)
        amount = (
            0.018 + 0.132 * q
            if c == "pool"
            else 0.15 * (1 - ease(u, 0.05, 0.76)) if c == "empty" else 0
        )
        water(s, t, amount, int(drains and not roof), roof)
    elif c == "drill":
        house(s, roof=0, vents=0, clean=False, drain=False)
        shot(0.878, y=0.213, z=0.021, a=0.93 - 0.62 * q, b=-0.77)
        holes = [(-0.178, 0.344), (0.178, 0.344), (-0.178, 0.132), (0.178, 0.132)]
        idx = min(3, int(4 * u))
        for x, y in holes[: idx + 1]:
            s.oval((x, y, -0.003), (0.028, 0.028, 0.004), "512539")
        x, y = holes[idx]
        drill(s, (x, y, -0.079 + 0.102 * sin(pi * (u * 4 % 1))), t, 0.71, ry(pi / 2))
    elif c in ["nest", "eggs", "again", "hatch", "spring", "dawn", "safe"]:
        tree = None if c in ("again", "hatch", "safe") else 0
        inside(s, c, u, q, t, shot)
    elif c in ["sun", "hot", "vents", "turn", "venting", "air"]:
        v = (
            ease(u, 0.11, 0.73)
            if c == "vents"
            else float(c in ["turn", "venting", "air"])
        )
        if c in ["hot", "venting"] or (c == "sun" and u > 0.61):
            section(0.978 - 0.135 * q, 0.152, 0.41, 1.24 + 0.281 * q)
            cutbox(s, vents=v)
            for j in range(3):
                h = (j / 3 + t * 0.74) % 1
                if v:
                    fx.append(
                        (
                            "heat",
                            (-0.06, 0.13 + 0.108 * j, 0.29 + 0.166 * h),
                            (-0.23, 0.13 + 0.108 * j, 0.675),
                            True,
                        )
                    )
                else:
                    fx.append(
                        (
                            "heat",
                            (0, 0.123 + 0.106 * j, 0.117 + 0.305 * h),
                            (0, 0.133 + 0.106 * j, 0.378 + 0.3 * h),
                            False,
                        )
                    )
        else:
            if c == "sun":
                shot(1.24 - 0.16 * q, z=0.47, a=0.53 - q * 0.45)
            elif c == "turn":
                shot(1.376, z=0.426, a=0.86, b=0.378)
                s.sun = vec(1, -1, 0.53)
                tree = 0.534 * q
            elif c == "vents":
                shot(0.825 - 0.22 * q, y=0.202, z=0.634, a=0.868 + 0.59 * q)
            else:
                shot(0.64, y=0.173, z=0.653, a=1.52 - 0.36 * q)
            with at(s, (0, 0.24, 0), rz(-0.645 * q if c == "turn" else 0)):
                with at(s, (0, -0.24, 0)):
                    house(s, vents=v, clean=False)
            if c in ("air", "turn") and (c == "air" or u > 0.41):
                s.sun = vec(0.48, 1, 0.43)
            if c == "air":
                for j in (-1, 0, 1):
                    fx.append(
                        (
                            "heat",
                            (0.304, 0.238 + 0.104 * j, 0.689),
                            (0.417, 0.238 + 0.104 * j, 0.79),
                            True,
                        )
                    )
    elif c in ["fledge", "hand", "hinge", "clean", "door", "perfect"]:
        opening = (
            ease(u, 0.26, 0.98)
            if c == "hinge"
            else 1 if c == "clean" else 1 - ease(u, 0.07, 0.78) if c == "door" else 0
        )
        installed = c not in ["hand", "fledge"]
        house(s, clean=installed, door=1.39 * opening)
        if c == "fledge":
            shot(0.921 + 0.271 * q, y=0.078, a=0.76 - 0.53 * q)
            for i in range(2):
                f = ease(u, 0.015 + 0.242 * i, 0.585 + 0.242 * i)
                if f > 0:
                    bird(
                        s,
                        (f * 0.905, -0.21 - f * 0.24, 0.35 + 0.172 * f),
                        pi + 0.935,
                        t + i,
                        k=0.845,
                        fly=sin(t * 30 + i),
                        tuck=0.54,
                    )
            if u > 0.65:
                shot(0.82, y=0.25, z=0.18, a=0.315, b=1.427)
                s = Scene("day")
                house(s, cut="front", cap=False)
            nest(s, old=True)
        elif c == "hand":
            shot(0.718, y=-0.038, z=0.452, a=0.45 - 0.32 * q)
            glove(
                s,
                (
                    0.08 + 0.371 * (1 - ease(u, 0, 0.41)) + 0.043 * abs(sin(10 * t)),
                    -0.103,
                    0.5,
                ),
                1.24,
                rz(-0.39),
            )
        elif c in ["hinge", "clean", "door"]:
            f = ease(u, 0.31, 0.87) if c == "clean" else float(c == "door")
            shot(
                1.24 if c != "clean" else 1.03,
                x=0.179 + 0.226 * f,
                y=0.204,
                z=0.457 if c != "clean" else 0.285,
                a=0.79 + 0.42 * q if c == "hinge" else 1.19 - 0.393 * q,
                b=0.184,
            )
            if c != "door":
                nest(s, (f * 1.12, 0.239, 0.046 + 0.16 * sin(pi * f)), old=True)
            if c == "clean":
                glove(
                    s,
                    (
                        0.217 + 0.666 * (1 - ease(u, 0, 0.31)) + 1.12 * f,
                        0.234,
                        0.164 + 0.16 * sin(pi * f),
                    ),
                    0.936,
                )
        else:
            shot(1.264 - 0.066 * q, a=0.52 - 0.25 * q)
            sparkle((0.194, -0.092, 0.731), q)
    else:
        tree = late(s, c, u, t, shot, section, fx)
    garden(s, cam, t, tree)
    return s, cam, fx


def inside(s, c, u, q, t, shot):
    babies = c in ("hatch", "safe")
    above = c in ["nest", "spring", "dawn"]
    eggs = 0 if c in ("nest", "dawn") or babies else 7
    if above:
        shot(0.82 - 0.232 * q, 0, 0.227, 0.127, 0.16 + 0.327 * q, 2.15)
    else:
        shot(
            0.712 - 0.127 * q,
            0,
            0.223,
            0.206,
            0.179 - 0.322 * q,
            0.58 if babies else 0.662 - 0.272 * q,
        )
    house(
        s,
        vents=c not in ["nest", "eggs"],
        clean=c not in ["nest", "eggs"],
        cut="front",
        cap=False,
    )
    if c in ["again", "safe", "hatch"]:
        pole(s)
    nest(
        s,
        k=0.38 + 0.62 * q if c == "nest" else 1,
        eggs=eggs,
        babies=3 if babies else 0,
        t=t,
    )
    if c in ["eggs", "again", "safe"]:
        a = (
            ease(u, 0.42, 0.71)
            if c == "eggs"
            else ease(u, 0, 0.55) if c == "again" else 1
        )
        if a > 0:
            bird(
                s,
                (0.055 if c == "safe" else 0, 0.336, 0.103 + 0.232 * (1 - a)),
                t=t,
                k=0.948,
                tilt=0.214 * sin(4 * t),
                turn=-0.32,
                nod=0.19,
                fly=sin(29 * t) if a < 0.83 else None,
                puff=a,
                mood="sleep" if a > 0.845 and c != "safe" else "",
            )


def late(s, c, u, t, shot, section, fx):
    q = ease(u)
    if c in ("night", "roofguest", "reach", "escape"):
        if c == "night":
            shot(1.502, x=0.203, y=0.35, z=-0.61 + 0.942 * q, a=0.451 - 0.348 * q)
            house(s)
            raccoon(
                s,
                (0.433, 0.681, -1.22 + 1.49 * q),
                yaw=1.864,
                k=0.935,
                t=t,
                tilt=0.116 * sin(t * 7),
                reach={
                    i: vec(i * 0.19, 0.318, 0.533 + i * 0.118 * sin(12 * t))
                    for i in [-1, 1]
                },
            )
        elif c == "roofguest":
            shot(
                1.299 - 0.335 * q,
                y=0.022,
                z=0.845 + 0.103 * q,
                a=0.68 - 0.395 * q,
                b=0.18,
            )
            house(s)
            with at(s, (0.013, 0.058, 0.851), rx(0.253)):
                raccoon(s, yaw=pi + 0.16, k=0.854, t=t, tilt=0.228 * sin(t * 4))
        elif c == "reach":
            section(0.704 - 0.121 * q, 0.016, 0.445, 1.42)
            cutbox(s)
            nest(s, (-0.092, 0.239, 0.04), k=0.72)
            with at(s, (0, 0.058, 0.851), rx(0.253)):
                raccoon(s, yaw=pi, k=0.845, t=t, tilt=0.18, extend=True)
            hand = s.mat("41354e", "27233a", 0.94, 1)
            sleeve = s.mat("998c90", "605a73", 0.92, 1)
            a = vec(0.149, -0.102, 1.121)
            b = vec(0.041, -0.29, 0.886 - 0.102 * q)
            d = vec(-0.018, -0.148 + 0.086 * q, 0.536 - 0.012 * q)
            e = vec(-0.032, -0.083 + 0.245 * ease(u, 0.084, 0.815), 0.518 - 0.046 * q)
            pod(s, a, b, 0.075, sleeve)
            pod(s, b, d, 0.062, sleeve)
            pod(s, d, e, 0.054, hand)
            for i in [-1, 0, 1]:
                s.oval(
                    e + [0.027 * i, 0.021, -0.013],
                    (0.022, 0.058, 0.031),
                    hand,
                    rx(-0.35),
                )
        else:
            shot(0.855, y=-0.023, z=0.555, a=0.346)
            house(s)
            raccoon(s, (0, 0.04, 0.84), pi, 0.822, t)
            bird(
                s,
                (-0.516 * q, -0.142 - 0.302 * q, 0.396 + 0.164 * q),
                pi - 0.684,
                t,
                k=0.91,
                turn=0.372,
                fly=sin(t * 35),
                tuck=0.679,
                mood="surprise",
            )
        return 0
    if c == "move":
        shot(1.421, x=0.051, y=0.27, z=0.294 - 0.395 * q, a=0.58, b=0.083)
        with at(s, (0, -0.261 * q, -0.754 * q)):
            house(s)
        return 0.883 * q
    if c in ["metal", "cone", "climb", "slide", "baffle"]:
        if c == "metal":
            shot(1.35 + 0.776 * q, z=0.101 - 0.397 * q, a=0.72 - 0.49 * q)
            with at(s, (0, 0, 0.752 * (1 - ease(u, 0, 0.44)))):
                house(s)
            pole(s, 0)
            return -1.057 - 1.52 * q
        house(s)
        pole(s, ease(u, 0.07, 0.54) if c == "cone" else 1)
        if c == "cone":
            shot(2.788 - 0.105 * q, z=-0.281, a=0.375, b=0.118)
            if u > 0.428:
                fx.append(("dim", (-1.08, 0.24, -0.97), (1.08, 0.24, -0.97)))
        elif c == "baffle":
            shot(2.829 - 0.112 * q, z=-0.31, a=0.28, b=0.19)
        else:
            v = ease(u, 0, 0.56) if c == "climb" else 1 - q
            shot(
                2.18 - 0.394 * v if c == "climb" else 1.812 + 0.612 * q,
                x=0.113,
                z=-1.765 + 0.632 * v,
                a=-0.27,
                b=-0.285,
            )
            raccoon(
                s,
                (0.268, 0.27, -2.575 + 0.972 * v),
                yaw=2.12,
                k=0.832,
                t=t,
                tilt=0.215 * sin(t * 6),
                reach={
                    i: vec(i * 0.136, 0.304, 0.507 + i * 0.122 * sin(13 * t))
                    for i in [-1, 1]
                },
            )
        return None
    if c == "wild":
        shot(0.575 + 0.128 * q, y=-0.022, z=0.491, a=0.39 - 0.291 * q)
        front(s, 0.126, peg=0, bark=True)
        trunk = s.mat("a16244", "71403b", 0.71, 9)
        s.box((0, 0.329, 0.394), (0.603, 0.291, 2.7), trunk)
        for side in [-1, 1]:
            for d in range(4):
                s.oval(
                    (side * (0.26 + d * 0.019), 0.085, 0.4),
                    (0.046, 0.104, 1.49),
                    trunk,
                    n=20,
                )
            for j in range(4):
                v = vec(side * (0.263 + 0.03 * j), -0.036, 0.327 + j * 0.044)
                s.oval(
                    v,
                    (0.088, 0.017, 0.034),
                    s.mat("9aca59", "4f9b56", 0.68, 1),
                    ry(side * (0.52 if j % 2 else -0.65)),
                )
        for i in range(3):
            a = np.linspace(0, 2 * pi, 65)
            radius = 0.138 + i * 0.018 + 0.005 * np.sin(7 * a + i)
            s.line(
                np.stack(
                    [radius * np.cos(a), a * 0 - 0.004, Z + radius * np.sin(a) * 1.17],
                    1,
                ),
                0.003,
                s.mat("7b402f", width=0),
            )
        s.box((0, 0.192, 0.443), (0.72, 0.014, 0.582), "412c35")
        rim(s, t, r=0.126)
        return 0
    peg = 0 if c in ["gone", "none"] else 1
    if c == "saw":
        peg = int(u < 0.731)
    if c == "plug":
        peg = int(u < 0.427)
    plug = 2 if c == "plug" and u < 0.766 else not peg
    house(s, peg=peg, plug=plug)
    pole(s)
    shot(0.834, y=-0.021, z=0.424, a=0.491)
    if c in ["return", "block", "reveal", "favor"]:
        if c == "return":
            shot(1.105 - 0.26 * q, y=0.036, z=0.49, a=0.35)
            sparrow(s, t, 1 - ease(u, 0.06, 0.919))
        elif c == "block":
            shot(
                0.631 - 0.053 * q,
                x=0.009,
                y=-0.094,
                z=0.448,
                a=1.278 - 0.064 * q,
                b=0.16,
            )
            peck = max(0, cos(2 * pi * (t - 98.105) * 1.53)) ** 3 * ease(u, 0.27, 0.376)
            peek(s, t, amount=0.45 - 0.45 * ease(peck, 0, 0.21), mood="worried")
            sparrow(s, t, peck=peck, guard=True)
        else:
            shot(
                0.758 - 0.264 * q,
                y=-0.088,
                z=0.391 - 0.083 * q,
                a=0.837 - 0.184 * q,
                b=0.169,
            )
            sparrow(s, t)
            if c == "reveal" and u > 0.482:
                fx.append(("ring", (0, -0.147, PEG), u))
    elif c == "grip":
        shot(
            0.651 - 0.103 * q,
            y=-0.069,
            z=0.493 - 0.054 * q,
            a=0.684 - 0.548 * q,
            b=0.02,
        )
        if u < 0.27:
            v = ease(u, 0, 0.27)
            bird(
                s,
                (
                    -0.355 * (1 - v),
                    -0.028 - 0.232 * (1 - v),
                    Z - SMALL + 0.064 * (1 - v),
                ),
                pi + 0.2,
                t,
                k=0.91,
                fly=sin(29 * t),
            )
        else:
            rim(s, t)
    elif c in ("saw", "plug", "today"):
        shot(0.643 - 0.114 * q, y=-0.042, z=0.337, a=0.809 - 0.31 * q)
        if c == "saw":
            if u < 0.766:
                saw(s, ease(u, 0.29, 0.738))
            else:
                v = (u - 0.766) * 4.28
                with at(s, (0.161 * v, -0.05 * v, -0.677 * v * v), rx(1.7 * v)):
                    dowel(s)
        elif c == "plug":
            g = ease(u, 0.427, 0.612)
            f = ease(u, 0.612, 0.788)
            glove(
                s,
                (
                    0.048
                    + 0.498 * (1 - ease(u, 0.19, 0.38) + g - f + ease(u, 0.842, 1)),
                    -0.211 + 0.14 * f,
                    PEG,
                ),
                0.675,
            )
            if 0.427 <= u < 0.611:
                with at(s, (0.498 * g, -0.096 * ease(u, 0.427, 0.457), 0)):
                    dowel(s)
            if 0.612 <= u < 0.77:
                s.cylinder(
                    (0.498 * (1 - f), -0.138 * (1 - f), PEG),
                    (0.498 * (1 - f), -0.138 * (1 - f) - 0.048, PEG),
                    0.032,
                    "f8b252",
                )
    elif c == "gone":
        shot(0.887 + 0.116 * q, y=-0.018, z=0.491, a=0.694 - 0.445 * q)
        v = 1 - ease(u, 0, 0.257) + ease(u, 0.644, 0.965)
        bird(
            s,
            (0.87 * v, -0.228 - 0.13 * v, 0.314 + 0.28 * v + 0.048 * sin(14 * t)),
            yaw=-1.315 - 1.05 * ease(u, 0.54, 0.758),
            t=t,
            k=1.157,
            style="S",
            fly=sin(36 * t),
            turn=-0.69,
            tuck=0.45,
            mood="worried",
        )
    elif c == "none":
        shot(0.728 - 0.15 * q, y=0.015, z=0.487, a=0.317)
        rim(s, t, mood="happy" if q > 0.83 else "")
        fx.append(("star", (0.191, -0.044, 0.609), q))
    return None
