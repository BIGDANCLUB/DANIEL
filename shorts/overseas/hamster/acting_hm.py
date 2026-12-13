"""Blocking, prop changes and editorial overlays in voice time."""

from shots import *
from timeline import *


def stagebg(s, stage, depth=DEPTH):
    room(s, depth, stage == 5)
    if depth > 0:
        paper(s, 1.24, 0.79, depth)
    else:
        s.box((0, -0.167, -0.022), (1.24, 1.124, 0.044), TEALBLUE)
    bars(s, 0.396, h=0.84)
    bottle(s, -0.536, 0.293)
    if stage < 2:
        return
    if stage < 4:
        wheel(s, (0.316, 0.196, 0.018), SMALL, stage < 3)
    else:
        wheel(s, (0.211, 0.2, 0.018), BIG)
    if stage >= 5:
        with at(s, (-0.359, 0.15, 0), size=0.51):
            hide(s, (0, 0, 0))
        tube(s, (-0.463, -0.189, 0), 0.16, 0.278)
    if stage >= 6:
        dish(s, (0.378, -0.207, 0), 0.165, "sand")


def nibble(t, u, w, stage=0, ring=False):
    s = Scene("cool" if ring else "lamp")
    stagebg(s, stage, DEPTH if stage >= 2 else 0.028 if stage else 0)
    if not stage:
        pile(s, (-0.41, -0.202, 0), 0.14, True)
    if stage >= 7:
        stick(s, (0.194, -0.349, 0.008), 0.04, 0.195, 0.024)
    x = -0.041
    clock = t
    if not stage:
        # Limit the jaw to one cycle and put its peak on the metal tap.
        clock = (0.25 + max(-0.5, min(0.5, (t - BITE_HIT) * 3.6))) / 4.4
    hamster(
        s,
        "bite",
        (
            x if stage else x - 0.006,
            -0.224 if stage else -0.2229 + 0.012 * (1 - ease(u, 0.28, 0.83)),
            0,
        ),
        pi,
        clock,
    )
    bars(s, -0.392, 0.139 if stage else 0.166, x, count=4)
    cam = view(
        (x, -0.247 if stage else -0.289, 0.175),
        0.464 - 0.055 * u,
        0.139,
        -0.409 + 0.098 * u if stage else -0.77 - 0.08 * u,
        793,
        ("chew" if stage >= 7 else "bowl" if stage else "tray", 1368, 24),
    )
    c = photograph(s, cam, w)
    if ring:
        c.ring(cam.project((x, -0.389, 0.184)), (133, 131), u * 39)
    return c


def bedroom(t, u, w, k):
    s = Scene("cool" if k in ("snag", "thread") else "lamp")
    new = k in ("nest", "paper")
    amount = 1 if new else ease(u, 0.28, 0.72) if k == "replace" else 0
    stagebg(s, 1, 0.038 * amount)
    x = -0.036 - 0.115 * (1 - ease(u, 0.335, 0.76)) if k == "snag" else -0.036
    y = -0.15
    if k in ("snag", "thread"):
        q = vec(x - 0.04, y - 0.114, 0.092 - 0.022 * sin(4.4 * pi * t))
        hamster(
            s,
            "stuck",
            (x, y, 0),
            pi,
            t,
            nod=-0.18 * ease(u, 0.35, 0.95) if k == "thread" else 0,
        )
        pile(s, (x - 0.217, y - 0.035, 0), 0.106, True)
        m = s.mat("ffffff", "bdc8f9", 0.58, 24)
        a = np.linspace(0, 1, 50)
        s.line(
            q
            + np.stack(
                [
                    -0.164 * a,
                    -0.038 * np.sin(a * pi),
                    -0.019 * a + 0.012 * np.sin(7 * a),
                ],
                -1,
            ),
            0.006,
            m,
        )
        b = a * 4 * pi
        s.line(
            q + np.stack([0.026 * np.cos(b), 0.03 * np.sin(b), 0.021 * a], -1), 0.006, m
        )
        if k == "thread":
            s.line(
                q
                + np.stack(
                    [0.036 * a, -0.049 * a, 0.014 + a * 0.045 * ease(u, 0.23, 0.75)], -1
                ),
                0.005,
                m,
            )
    elif k == "replace":
        if u < 0.35:
            pile(
                s,
                (
                    -0.213 - 0.42 * ease(u, 0.105, 0.327),
                    y,
                    0.132 * ease(u, 0.105, 0.327),
                ),
                0.138,
                True,
            )
        if amount:
            for i in range(42):
                z = 0.661 * (1 - ease(u, 0.23 + i * 0.008, 0.57 + i * 0.009))
                s.box(
                    (-0.08 + 0.31 * cos(i * 2.4), -0.152 + 0.141 * sin(i), 0.012 + z),
                    (0.114, 0.029, 0.008),
                    "fffaef",
                    rz(i) @ ry(z * 12),
                )
    else:
        asleep = k == "paper" or u > 0.55
        hamster(
            s,
            "sleep" if asleep else "dig",
            (x, y, 0),
            pi - 0.59,
            t,
            nod=0.22 if asleep else 0.30,
        )
        for i in range(36):
            a = i * 2.4
            r = 0.192 + 0.12 * (1 - ease(u, 0.02, 0.51)) if not asleep else 0.187
            s.box(
                (x + r * cos(a), y + 0.176 * sin(a), 0.026 + 0.02 * cos(i)),
                (0.094, 0.024, 0.006),
                s.mat("fff9eb", width=0.52, group=44),
                rz(a) @ ry(sin(i)),
            )
    cam = view(
        (-0.049 if new else x - (0.108 if k == "replace" else 0.074), -0.142, 0.122),
        (
            0.548
            if k == "thread"
            else 0.595 - 0.047 * u if k == "snag" else 0.57 - 0.045 * u
        ),
        0.51 if new or k == "replace" else 0.32,
        -0.025,
        846,
        ("folds" if new else "tray", 1297, 14),
    )
    c = photograph(s, cam, w)
    if k in ("snag", "thread") and (k == "thread" or u > 0.22):
        c.ring(cam.project(q), (98, 92))
    return c


def excavation(t, u, w, k):
    s = Scene("cool" if k == "scratch" else "lamp")
    depth = (
        0.037
        if k == "scratch"
        else 0.037 + (DEPTH - 0.037) * ease(u, 0.12, 0.88) if k == "base" else DEPTH
    )
    fill = 0.037 if k != "fill" else 0.037 + (DEPTH - 0.037) * ease(u, 0.044, 0.764)
    room(s, depth)
    bars(s, 0.368, h=0.61)
    s.box((0, 0, -depth - 0.04), (1.24, 0.794, 0.08), TEALBLUE)
    for x in [-0.602, 0.602]:
        s.box((x, 0, -depth / 2), (0.034, 0.773, depth + 0.045), TEALBLUE)
    with at(s, (0, 0, fill - depth)):
        paper(s, 1.166, 0.69, fill)
    s.box((0, 0.367, 0.012), (1.228, 0.04, 0.031), TEALBLUE)
    if k == "scratch":
        hamster(
            s,
            "dig",
            (-0.176, -0.206, 0),
            -pi / 2 - 0.34,
            t,
            turn=-0.50,
            nod=0.34,
            profile_camera=0.11,
        )
        cam = view(
            (-0.168, -0.192, 0.092),
            0.627 - 0.061 * u,
            0.18,
            0.11,
            898,
            ("bare", 1180, 9),
        )
    else:
        if k == "fill" and u < 0.76:
            for j in range(44):
                v = (t * 1.78 + j * 0.37) % 1
                x = 0.53 * sin(j * 2.5)
                s.box(
                    (x, -0.29 + 0.19 * sin(j), fill - depth + (1 - v * v) * 0.84),
                    (0.083, 0.026, 0.006),
                    "fff8ee",
                    rz(j) @ ry(11 * v),
                )
        cam = view(
            (0, 0, 0.14 - 0.605 * depth),
            1.369,
            0.114,
            -0.1 + 0.1 * u,
            884,
            ("desk", int(1140 + 350 * depth), 5),
        )
    c = photograph(s, cam, w)
    if k == "scratch" and u > 0.24:
        loc = cam.project((-0.041, -0.312, 0.006))
        c.ring(loc, (131, 83))
        for i in (-1, 0, 1):
            if sin(t * 28) > -0.3:
                c.stroke([loc + [i * 41, 2], loc + [i * 72, 45]], 9, "#ff5040")
    if k == "fill" and u > 0.14:
        a, b = cam.project([[-0.522, -0.36, 0], [-0.522, -0.36, -DEPTH]])
        c.dimension(a, b, "6 in+", "15 cm+", (316, 948))
    return c


def night_run(t, u, w, k):
    if k in ("dash", "exercise"):
        travel = (t - st("dash")) / (end("exercise") - st("dash"))
        return track(
            t,
            travel,
            w,
            "bend",
            SMALL,
            True,
            draw=False,
            span=0.81 - 0.085 * travel,
            oblique=True,
            joyful=True,
        )
    s = Scene("cool")
    room(s, DEPTH)
    paper(s, 1.24, 0.79, DEPTH)
    bars(s, 0.395, h=0.62)
    for side in (-1, 1):
        with at(s, (side * 0.62, 0, 0), rz(pi / 2)):
            bars(s, 0, 0.103, h=0.62, count=3)
        s.box((side * 0.619, 0, -0.298), (0.026, 0.81, 0.64), TEALBLUE)
    bottle(s, -0.532, 0.299)
    s.oval((-0.34, 0.067, 0.009), (0.159, 0.14, 0.009), s.mat("643547", width=0))
    for side in (-1, 1):
        pile(s, (-0.34 + side * 0.14, 0.098, -0.026), 0.089)
    if k == "emerge":
        rise = ease(u, 0.12, 0.68)
        hamster(
            s,
            "stand",
            (-0.34, 0.06, -0.355 * (1 - rise) + 0.027 * sin(pi * rise)),
            pi + 0.32,
            t,
            nod=0.32 - 0.22 * rise,
            turn=0.63 * ease(u, 0.62, 1),
        )
        cam = view(
            (-0.34, 0.06, 0.105),
            0.774 - 0.155 * rise,
            0.37,
            -0.07,
            650 + 210 * rise,
            ("folds", 1320, 14),
        )
    elif k == "pace" or (k == "blocked" and u < 0.34):
        stride = (t - st("pace")) / (
            st("blocked") + 0.34 * (end("blocked") - st("blocked")) - st("pace")
        )
        # Accelerate out of each turn, rotate via the front and brake at each end.
        x = -0.38 * cos(3 * pi * stride)
        yaw = pi + 0.5 * pi * np.clip(sin(3 * pi * stride) * 3.6, -1, 1)
        # Blend through zero as the body reverses direction.
        hamster(
            s,
            "walk",
            (x, -0.12, 0),
            yaw,
            t * 1.58,
            turn=-0.66 * sin(yaw - pi),
            profile_camera=0.04,
        )
        cam = view(
            (x * 0.67, -0.12, 0.116), 0.818, 0.23, 0.04, 855, ("folds", 1320, 14)
        )
    elif k == "blocked":
        # Wrists reach two adjacent rods while the nose stays between them.
        hamster(s, "reach", (0.451, -0.0515, 0), -pi / 2, t, mood="worried")
        cam = view((0.467, -0.053, 0.172), 0.537, 0.205, 0.54, 815, ("folds", 1320, 14))
    else:
        a = ease(u, 0.035, 0.75)
        wheel(
            s,
            (
                0.214,
                0.098,
                0.018 + 0.94 * (1 - a) + 0.028 * sin(pi * ease(u, 0.75, 0.97)),
            ),
            SMALL,
            True,
        )
        hamster(
            s,
            "stand",
            (-0.247, -0.102, 0),
            pi + 0.72,
            t,
            nod=0.47 - 0.26 * a,
            turn=0.25,
        )
        cam = view(
            (0.04, 0, 0.228), 1.067 - 0.081 * a, 0.232, 0.098, 835, ("folds", 1320, 14)
        )
    return photograph(s, cam, w)


def wheelshot(t, u, w, k):
    if k == "swap":
        s = Scene("lamp")
        room(s, DEPTH)
        paper(s, 1.3, 0.664)
        bars(s, 0.362, h=0.85)
        # Keep both wheels on the same moving baseline during the swap.
        travel = ease(u, 0.128, 0.79)
        wheel(s, (-0.782 * travel, 0, 0.018), SMALL, True, t)
        wheel(s, (0.782 * (1 - travel), 0, 0.018), SMALL, False, t)
        return photograph(
            s, view((0, 0, 0.27), 0.799, 0.25, -0.351, 838, ("bowl", 1305, 12)), w
        )
    if k == "grow":
        r = SMALL + (BIG - SMALL) * ease(u, 0.053, 0.504)
        c = track(t, u, w, "run", r, empty=True, draw=False, span=0.958)
        if u > 0.28:
            c.dimension(
                (540 - 1080 * r / 0.958, 671),
                (540 + 1080 * r / 0.958, 671),
                "12 in",
                "30 cm",
                (540, 504),
            )
        return c
    if k == "fall":
        f = ease(u, 0.12, 0.31) * (1 - ease(u, 0.8, 0.988))
        c = track(0.231, u, w, "slip", SMALL, True, f, False, span=0.673, oblique=True)
        c.ring((695, 1014 + 106 * f), (114, 81))
        return c
    if k == "bigger":
        return compare(t, u, w)
    wire = k == "spin"
    big = k in ("straight", "wheel")
    c = track(
        t,
        u,
        w,
        "run" if big else "bend",
        BIG if big else SMALL,
        wire,
        draw=k in ("arch", "strain", "straight"),
        span=(0.751 if k in ("spin", "land", "solid") else 0.713) if not big else 0.911,
        oblique=k in ("spin", "land", "solid"),
        recap=k == "wheel",
    )
    if k == "strain":
        c.ring((428, 723), (245, 116))
    if k == "land" and u > 0.28:
        c.arrow((549, 975), (651, 1111))
    return c


def shadow(c, f):
    if f <= 0 or f >= 1:
        return
    layer = Image.new("RGBA", c.image.size)
    x = -561 + 2202 * f
    d = ImageDraw.Draw(layer)
    d.ellipse(
        tuple(np.array([x - 175, 175, x + 175, 632]) * c.scale), fill=(36, 46, 110, 99)
    )
    d.rounded_rectangle(
        tuple(np.array([x - 327, 562, x + 327, 2300]) * c.scale),
        radius=round(258 * c.scale),
        fill=(36, 46, 110, 99),
    )
    c.image.paste(layer, (0, 0), layer)


def house(t, u, w, k):
    if k == "shadow":
        s = Scene("cool")
        stagebg(s, 4)
        x = -0.202 - 0.164 * ease(u, 0.48, 0.88)
        hamster(
            s,
            "stand" if u < 0.24 else "freeze",
            (x, -0.028, 0),
            pi + 0.26,
            min(t, st(k) + 1.43),
        )
        cam = view(
            (x, -0.064, 0.135), 0.56 - 0.057 * u, 0.36, 0.12, 849, ("bowl", 1390, 9)
        )
        c = photograph(s, cam, w)
        shadow(c, (u - 0.052) * 1.43)
        if u > 0.625:
            c.ring(cam.project((x, -0.091, 0.108)), (384, 320))
    elif k == "shelter":
        s = Scene("day")
        room(s, DEPTH, True)
        paper(s, 1.46, 0.78, DEPTH)
        hide(s, (0, 0, 0.39 * (1 - ease(u, 0.015, 0.503))))
        tube(s, (-0.54 - 0.82 * (1 - ease(u, 0.53, 0.884)), 0.018, 0))
        c = photograph(
            s,
            view(
                (-0.056, 0, 0.132),
                1.334 - 0.149 * u,
                0.5,
                -0.287 + 0.087 * u,
                886,
                ("bowl", 1311, 17),
            ),
            w,
        )
    else:
        c = den(t, 0.78, w, ease(u, 0, 0.234) if k == "roof" else 1, recap=k == "hut")
        if k == "roof":
            shadow(c, (u - 0.24) * 1.76)
    return c


def portrait(t, u, w, k):
    s = Scene("lamp")
    stage = 8 if k in ("soon", "loop", "free") else 5
    if stage == 8:
        room(s, DEPTH)
        paper(s, 2.5, 1.25, DEPTH)
        hide(s, (-0.387, 0.324, 0))
        tube(s, (0.22, 0.196, 0), 0.618)
        wheel(s, (0.822, 0.31, 0.016), BIG)
    else:
        stagebg(s, stage)
    x = -0.076
    y = -0.148
    full = (
        ease(u, 0.084, 0.624)
        if k == "cheeks"
        else 0.87 if k == "free" else 0.42 + 0.104 * sin(4 * t)
    )
    walking = (k == "cheeks" and u > 0.7) or k == "free"
    if walking:
        x = 0.17 - (0.37 if k == "cheeks" else 0.552) * ease(
            u, 0.70 if k == "cheeks" else 0, 1
        )
        y = -0.357 if k == "free" else -0.196
        hamster(s, "walk", (x, y, 0), pi * 0.66, t, full, scale=0.78)
    else:
        hamster(
            s,
            "eat" if k == "cheeks" else "stand",
            (x, y, 0),
            pi + 0.176 * cos(3 * u),
            t,
            full,
            nod=0.075 + 0.079 * sin(5 * t),
        )
        if k == "cheeks" and u < 0.61:
            seed(s, (x, y - 0.165, 0.156 + 0.046 * ((u * 5) % 1)))
            for i in range(round((0.62 - u) * 10)):
                seed(s, (x + 0.081 + 0.021 * i, y - 0.13, 0.014), i)
    span = 0.59 if walking else 0.476 + 0.025 * cos(3 * u)
    return photograph(
        s,
        view(
            (x, y, 0.133 if walking else 0.193),
            span,
            0.171,
            -0.036,
            765,
            ("bowl", 1370, 17),
        ),
        w,
    )


def wash(t, u, w, k):
    s = Scene("cool" if k in ("grease", "water") else "lamp")
    stagebg(s, 5)
    if k in ("grease", "water"):
        hamster(s, "groom", (-0.107, -0.112, 0), pi + 0.16, t)
        a = ease(u, 0.491, 0.954) if k == "grease" else 1 - ease(u, 0.408, 0.89)
        dish(s, (0.129 + 0.606 * (1 - a), -0.243, 0.08), 0.133, "water")
        cam = view(
            (-0.009, -0.17, 0.155), 0.593, 0.37, -0.136, 905, ("folds", 1325, 19)
        )
        c = photograph(s, cam, w)
        if k == "grease":
            for i in range(3):
                a = cam.project((-0.172 + 0.021 * i, -0.21, 0.256))
                c.stroke([a + [-17, 12], a + [5, -19], a + [21, -27]], 8, "#9c5927")
            if u < 0.48:
                c.ring(cam.project((-0.141, -0.21, 0.257)), (104, 72))
        if k == "water" and u < 0.593:
            stop(c, 788, 1011, 118)
        return c
    a = 1 - ease(u, 0.053, 0.504) if k == "sand" else 0
    x, y = -0.034, -0.228
    dish(s, (x, y, 0.397 * a), 0.26, "sand", 0.067)
    if k == "roll":
        angle = pi * 1.055 * (ease(u, 0, 0.268) - ease(u, 0.335, 0.616))
        hamster(
            s,
            "roll",
            (x + 0.085 - 0.17 * angle / (1.055 * pi), y, 0.056),
            pi + 0.28,
            t,
            roll=angle,
            scale=0.748,
        )
        for i in range(23):
            f = (t * 2.87 + i * 0.61) % 1
            if u < 0.65:
                s.oval(
                    (
                        x + 0.206 * sin(i * 2.4) * f,
                        y - 0.148 * f,
                        0.066 + 0.085 * sin(pi * f),
                    ),
                    (0.006,) * 3,
                    "ffd369",
                    n=8,
                )
    if k == "bath":
        hamster(s, "stand", (x, y, 0.056), pi - 0.118, t, scale=0.78)
    c = photograph(
        s,
        view((x, y, 0.141), 0.716 - 0.049 * u, 0.585, 0.169, 855, ("folds", 1345, 19)),
        w,
    )
    if k == "bath" or (k == "roll" and u > 0.65):
        for i in range(3):
            p = vec(258 + 285 * i, 666 - 124 * (i % 2))
            b = 28 + 13 * sin(16 * t + i)
            for v in ([b, 0], [0, b * 1.3]):
                c.stroke([p - v, p + v], 10, "#fff9d9")
    return c


def chew(t, u, w, k):
    s = Scene("lamp")
    stagebg(s, 6)
    p = (-0.041, -0.121, 0)
    if k == "teeth":
        hamster(s, "teeth", p, pi, t)
        c = photograph(
            s,
            view((p[0], -0.271, 0.195), 0.423, 0.055, 0.047, 749, ("bowl", 1402, 19)),
            w,
        )
        if u > 0.224:
            for i in (-1, 1):
                c.arrow(
                    (540 + i * 64, 757),
                    (540 + i * 86, 864 + 61 * ease(u, 0.225, 0.713)),
                )
        return c
    a = 1 - ease(u, 0.07, 0.766) if k == "wood" else 0
    if k != "wood":
        hamster(s, "wood", p, pi, t)
        stick(s, (p[0], -0.284, 0.070 - 0.003 * sin(t * 27.64)), 0.097, 0.281, 0.024)
    else:
        # The cut to his paws follows the chews landing on the paper.
        for j in range(2):
            stick(
                s,
                (p[0] - 0.018 * j, -0.304 + 0.088 * j, 0.357 * a),
                0.072 - 0.28 * j,
                0.287,
                0.03,
            )
    return photograph(
        s,
        view(
            (p[0], -0.17, 0.169),
            0.493 - 0.029 * u,
            0.233,
            -0.326,
            736 if k == "wood" else 808,
            ("folds", 1370, 19),
        ),
        w,
    )


def veto(t, u, w, k):
    s = Scene("lamp")
    cage(s, 7, DEPTH, latch=-0.50 if k in ("friend", "alone", "solo") else 0)
    hamster(s, "stand", (-0.161, -0.126, 0.003), pi + 0.1, t, scale=0.59, nod=0.32)
    if k in ("friend", "alone"):
        a = ease(u, 0, 0.65) if k == "friend" else 1 - ease(u, 0.181, 0.430)
        descend = 1 if k == "alone" and u >= 0.33 else 0
        if a > 0 and not descend:
            with at(
                s,
                (-0.012 + 0.856 * (1 - a), -0.282, 1.026 + 0.24 * (1 - a)),
                rz(-pi / 2),
            ):
                hand(s, (0, 0, 0), 1)
                hamster(
                    s, "stand", (0, -0.036, -0.001), -pi / 2, t, grey=True, scale=1.12
                )
        cam = view(
            (-0.041 - 0.12 * descend, -0.2, 1.116 - 0.995 * descend),
            0.706 - 0.184 * descend,
            0.215,
            0.044,
            837,
            ("chew", 1276, 23) if descend == 1 else None,
        )
        c = photograph(s, cam, w)
        if k == "alone" and u < 0.25:
            stop(c, 536, 932, 199)
        return c
    if k in ("ball", "reject"):
        a = ease(u, 0.006, 0.635) if k == "ball" else 1 - ease(u, 0.691, 1)
        c = photograph(
            s, view((0, 0, 0.256), 1.515, 0.303, 0.089, 871, ("desk", 1575, 5)), w
        )
        ball(c, (540 + 1180 * (1 - a), 792), 425)
        if k == "reject" and u < 0.741:
            stop(c, 540, 792, 251)
        return c
    return photograph(
        s, view((-0.161, -0.11, 0.126), 0.467, 0.229, 0.18, 910, ("chew", 1276, 23)), w
    )


def homecoming(t, u, w, k):
    if k == "over":
        if u < 0.52:
            s = Scene("lamp")
            cage(s, 7, DEPTH, roof=False)
            hamster(s, "stand", (-0.161, -0.126, 0.003), pi + 0.1, t, scale=0.59)
            return photograph(
                s,
                view(
                    (0, 0, 0.135),
                    1.624,
                    0.345 + 1.225 * ease(u, 0, 0.48),
                    0.17 * (1 - ease(u, 0, 0.48)),
                ),
                w,
            )
        return plan(t, 0, w)
    if k == "measure":
        return plan(t, u, w)
    if k == "move":
        s = Scene("lamp")
        cage(s, 8, DEPTH, front_trim=False)
        a = ease(u, 0, 0.84)
        hamster(
            s,
            "walk",
            (-0.812 + 0.385 * a, -0.298, 0.004),
            -pi / 2,
            t,
            scale=0.67,
            turn=-0.55 * ease(a, 0.3, 0.9),
            profile_camera=0.15 * a if a > 0.3 else None,
        )
        s.box((0, -1.35, -0.74), (5, 0.74, 0.13), "c58769")
        cam = view(
            (0, 0, 0.12), 2.909, pi / 2 - 1.11 * a, 0.15 * a, 937, ("desk", 1406, 5)
        )
        return photograph(s, cam, w)
    if k == "free":
        if t < stamp(k, 3):
            return track(t, u, w, "run", BIG, draw=False, glass=True, span=0.908)
        if t < stamp(k, 4):
            s = Scene("lamp")
            paper(s, 2.5, 1.25, DEPTH)
            hide(s, (-0.64, 0.215, 0))
            tube(s, (0.192, 0.014, 0))
            hamster(
                s,
                "dig",
                (-0.292, -0.292, 0.002),
                -pi / 2 - 0.52,
                t,
                turn=-0.55,
                nod=0.34,
                profile_camera=-0.14,
            )
            for i in range(6):
                f = (t * 2.4 + i * 0.1667) % 1
                s.box(
                    (-0.34 - 0.255 * f, -0.417, 0.016 + 0.09 * sin(pi * f)),
                    (0.039, 0.022, 0.006),
                    s.mat("fff6ec", width=0.18),
                    ry(f * 12),
                )
            return photograph(
                s,
                view(
                    (-0.276, -0.224, 0.102),
                    0.611,
                    0.316,
                    -0.14,
                    897,
                    ("chew", 1348, 14),
                ),
                w,
            )
        if t < stamp(k, 7):
            return portrait(t, (t - stamp(k, 4)) / (stamp(k, 7) - stamp(k, 4)), w, k)
    return overview(8, t, u, w, "sticks")


def draw(t, w):
    k, u = cue(t)
    if k == "loop" or t < BITE_IN:
        return opening(
            t - D if k == "loop" else t,
            w,
            stamp("shop", 5),
            stamp("shop", 11),
            st("first"),
            stamp("first", 1),
        )
    if t < BITE_OUT:
        return nibble(t, (t - BITE_IN) / (BITE_OUT - BITE_IN), w)
    if k in ("gnaw", "again", "stress"):
        return nibble(
            t, u, w, 6 if k == "gnaw" else 7, k == "again" and t >= stamp("again", 2)
        )
    if k in ("scratch", "arch") and t - st(k) < 0.425:
        return nibble(t, 0.5, w, 1 if k == "scratch" else 3)
    if k in ("snag", "thread", "replace", "nest", "paper"):
        return bedroom(t, u, w, k)
    if k in ("scratch", "base", "fill"):
        return excavation(t, u, w, k)
    if k in ("tunnel", "deep", "more"):
        return cut(t, u if k == "tunnel" else 1, w, recap=k == "more")
    if k in ("emerge", "pace", "blocked", "install", "dash", "exercise"):
        return night_run(t, u, w, k)
    if k in (
        "spin",
        "fall",
        "swap",
        "land",
        "solid",
        "arch",
        "strain",
        "grow",
        "straight",
        "bigger",
        "wheel",
    ):
        return wheelshot(t, u, w, k)
    if k in ("shadow", "shelter", "roof", "hide", "hut"):
        return house(t, u, w, k)
    if k == "cheeks":
        return portrait(t, u, w, k)
    if k in ("grease", "water", "sand", "roll", "bath"):
        return wash(t, u, w, k)
    if k in ("teeth", "wood", "bitewood", "toys"):
        return chew(t, u, w, k)
    if k in ("perfect", "tonight"):
        return overview(7, t, u, w, "measure" if k == "tonight" else "desk")
    if k in ("friend", "alone", "solo", "ball", "reject"):
        return veto(t, u, w, k)
    if k in ("over", "measure", "move", "free", "roam", "soon"):
        return homecoming(t, u, w, k)
    raise ValueError(k)
