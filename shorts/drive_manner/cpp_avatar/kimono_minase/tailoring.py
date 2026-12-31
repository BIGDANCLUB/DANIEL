"""Pattern pieces in millimetres. Sleeve and neckline derived from shrine/robes.py."""

from fabric import (
    Cloth,
    col,
    mix,
    vec,
    smooth,
    surface,
    tau,
    sin,
    cos,
    pi,
    signed,
    profile,
    np,
    bell,
    torso,
    sat,
)
from dye import textile

navy = col("253550")
gold = col("ddac5c")
cream = col("fff2ce")
plum = col("a63a50")
rose = col("ee9090")
blue = col("5384a3")
white = col("fffef8")


def silk(k):
    return mix(col("e2f7fd"), col("6395b9"), k)


def sleeve(actor, s):
    arm, fore = (7, 8) if s > 0 else (30, 31)

    def weights(p):
        x = abs(p[..., 0])
        f = smooth(282, 394, x)
        h = 0.85 * smooth(161, 76, x)
        return {3: h, arm: (1 - h) * (1 - f), fore: f}

    m = Cloth(actor, ("Left" if s > 0 else "Right") + "Sode", weights, correct="Fold")

    def panel(a, t, fold=0):
        k = cos(a)
        low = smooth(-0.06, -1, k)
        depth = smooth(0.125, 0.36, t) * (1 - 0.07 * t**12) * low
        wave = sin(t * 26 + k) + 0.55 * cos(t * 46 + k)
        x = 87 + 443 * t - 16 * low * t**9
        y = 1317 + signed(k, 0.80) * (53 + 10 * sin(pi * t) - 8 * t) + 2 * wave
        z = -16.7 + signed(sin(a), 0.61) * (63 - 17 * t + 3 * wave - 17 * low)
        y -= depth * 337
        # Store the folded silhouette separately from the straight hanging sleeve.
        y -= 12 * smooth(0.18, 0, t) * smooth(0, 1, k)
        y += fold * (depth * 337)

        return vec(x * s, y, z)

    u, t = surface(96, 62)
    a = u * tau
    lower = smooth(-0.06, -1, cos(a))
    uv = 0.5 + np.sign(u - 0.5) * (0.5 - 0.113 * (1 - cos(a)) - 0.274 * lower)

    def coords(a, t, edge=1):
        return vec(
            t,
            smooth(0.125, 0.36, t) * smooth(-0.06, -1, cos(a)) * edge,
            sin(a) * edge,
            edge,
        ).reshape(-1, 4)

    pattern = [coords(a, t)]
    sleeve_uv = (uv, t)
    tone = (
        0.055
        + 0.11 * (1 - cos(a))
        + 0.047 * sin(26 * t + cos(a))
        + 0.03 * cos(46 * t + cos(a))
        + 0.145 * bell((t + 0.13 * cos(a) - 0.46) / 0.026)
        + 0.13 * bell((t - 0.96) / 0.022)
    )
    c = mix(
        silk(tone + 0.09 * lower + 0.075 * cos(t * 28 + lower * 4)),
        col("6faccc"),
        0.65 * smooth(0.49, 1, t) * (0.45 + 0.55 * lower),
    )
    p = panel(a, t)
    m.grid(p, c, delta=panel(a, t, 1) - p)
    u, t = surface(96, 9)
    a = u * tau
    m.grid(mix(panel(a, 0), vec(s * 85, 1317, -17), t), silk(0.3 + 0.2 * t))
    pattern.extend([coords(a, 0), coords(a, 1, 1 - t), coords(a, 0), coords(a, 0)])

    def rim(a, t, v):
        inner = vec(s * 532, 1317 + 32 * cos(a), -16.7 + 34 * sin(a))
        return mix(panel(a, 1, v), inner, t) + vec(s * 2 * sin(pi * t), 0, 0)

    p = rim(a, t, 0)
    m.grid(
        p,
        mix(silk(0.46 + 0.32 * t), white, smooth(0.68, 0.99, t)),
        delta=rim(a, t, 1) - p,
    )
    m.grid(
        vec(
            s * (532 - 45 * t),
            1317 + (32 - 2 * t) * cos(a),
            -16.7 + (34 - 3 * t) * sin(a),
        ),
        mix(white, col("656078"), smooth(0, 0.8, t)),
    )
    m.grid(vec(s * 487, 1317 + 30 * t * cos(a), -16.7 + 31 * t * sin(a)), col("50485e"))
    for k in [0.97, 1]:
        b = surface(7, 96)[1] * tau
        pattern.append(coords(b, k))
        m.line(
            lambda t: panel(t * tau, k),
            gold if k < 1 else blue,
            1.25,
            n=96,
            delta=panel(b, k, 1) - panel(b, k),
        )
    textile(m, [sleeve_uv], "Sode")
    attr = actor.doc["meshes"][-1]["primitives"][0]["attributes"]
    attr["_DRAPE"] = actor.attribute(np.concatenate(pattern))


def lower(a):
    m = Cloth(a, "Susomawashi", 0)
    u, v = surface(184, 82)
    b = (u - 0.5) * tau
    x, z = profile(
        v,
        [
            (0, 160, 120),
            (0.52, 155, 119),
            (0.81, 163, 127),
            (0.90, 143, 112),
            (1, 130, 96),
        ],
    )
    edge = (b + 0.72 + 0.17 * v + pi) % tau - pi
    f = (
        1.9 * cos(9 * b + v * 2)
        + 1.2 * sin(17 * b + v)
        + 5 * bell((edge - 0.044) / 0.05)
    )
    y = 111 + v * 946 + 7 * cos(b) * (1 - v) ** 3
    p = vec((x + f) * signed(sin(b), 0.74), y, (z + f) * signed(cos(b), 0.74) - 3)
    c = mix(
        col("689fbe"), col("f6fcfd"), smooth(-0.1, 0.61, v + 0.077 * sin(3 * b + v * 6))
    )
    c = mix(c, col("aed9ec"), 0.72 * smooth(0.55, 0.94, v))
    shadow = (
        0.11 * sin(b) ** 2
        - 0.017 * f
        + 0.30 * bell(edge / 0.028)
        + 0.13 * bell((v - 0.92) / 0.025)
    )
    m.grid(p, c * (1 - shadow)[..., None])
    for ix in [0, 1]:
        u1, t = surface(184, 3)
        foot = p[0][None, :]
        q = (
            foot * vec(1 - 0.025 * t, 1, 1 - 0.025 * t) + vec(0, 6 * t, 0)
            if not ix
            else foot * vec(0.975, 1, 0.975) + vec(0, 6 + t * 58, 0)
        )
        m.grid(q, mix(blue, navy, 0.35 * t + ix * 0.55))
    textile(m, [(u, v)], "UmeMatsu")
    a.doc["nodes"][-1]["extras"] = {"rings": [u.shape[1], u.shape[0] + 8]}
    m = Cloth(a, "Ohashori", 0)
    u, v = surface(128, 14)
    b = tau * u
    f = 3 * cos(b * 7 + v * 1.4) + 1.2 * sin(13 * b) + 3 * sin(pi * v)
    p = vec(
        (161 + f - 21 * v) * signed(sin(b), 0.76),
        938 + v * 82 + 6 * cos(b + 1),
        -2 + (131 + f - 16 * v) * signed(cos(b), 0.76),
    )
    m.grid(
        p,
        silk(0.25 + 0.11 * sin(b * 7 + v * 1.4) + 0.45 * v**3 + 0.18 * bell(v / 0.06)),
    )
    m.grid(p[:1] * vec(1 - 0.16 * v, 1, 1 - 0.16 * v), silk(0.6 + 0.3 * v))
    m.finish()


def obi(a):
    m = Cloth(a, "Obi", torso)
    u, v = surface(128, 24)

    def sash(b, v):
        r = 3.5 * sin(pi * v)
        return vec(
            (153 + r) * signed(sin(b), 0.77),
            990 + 175 * v + 3 * cos(b),
            (139 + r) * signed(cos(b), 0.77) - 1,
        )

    m.grid(
        sash(u * tau, v),
        white * (0.985 - 0.16 * sin(tau * u) ** 2 - 0.09 * cos(tau * v))[..., None],
    )
    uv = [(u, v)]
    # The flap sits behind the hollow roll.
    u, v = surface(54, 18)
    p = vec(
        (u - 0.5) * 242,
        907 + 188 * v + 4 * sin(pi * u),
        -157 + 10 * cos(tau * u) + 10 * v,
    )
    m.grid(p, white * (0.80 + 0.14 * cos(tau * u) + 0.05 * cos(5 * v))[..., None])
    uv.append((0.625 + 0.25 * u, v))

    def roll(u, v):
        b = (v - 0.5) * tau
        return vec(
            (u - 0.5) * (267 + 4 * cos(b)),
            1090 + 116 * signed(sin(b), 0.56) + 5 * sin(pi * u),
            -159 - 58 * signed(cos(b), 0.58) - 9 * sin(pi * u),
        )

    u, v = surface(52, 92)
    m.grid(
        roll(u, v),
        white
        * (0.81 + 0.14 * sin(pi * u) - 0.18 * cos(tau * v) - 0.16 * cos(pi * 4 * v))[
            ..., None
        ],
    )
    uv.append((0.60 + 0.30 * u, 0.5 + 0.497 * signed(sin((v - 0.5) * tau), 0.56)))
    textile(m, uv, "Nishiki")
    m = Cloth(a, "Obijime", torso)
    for side in (0, 1):
        u, v = surface(128, 8)
        p = sash(u * tau, side)
        m.grid(p * vec(1 - 0.32 * v, 1, 1 - 0.35 * v), mix(navy, col("141832"), v))
        u, v = surface(92, 9)
        p = roll(side, u)
        m.grid(
            mix(p, vec((side - 0.5) * 240, 1094, -148), v), mix(navy, col("121522"), v)
        )
        m.line(lambda t: roll(side, t), gold, 1.55, n=106)
    # Shibori obiage and the two-colour braided cord.
    m.line(
        lambda t: (
            sash(t * tau, 1)
            + vec(-8 * sin(t * tau), 2 + 4 * sin(3 * tau * t), -7 * cos(t * tau))
        ),
        lambda b, t: mix(
            col("bb5366"),
            col("ffd0b5"),
            0.45 + 0.23 * cos(b) + 0.14 * sin(40 * tau * t + b),
        ),
        13,
        n=240,
        m=16,
    )
    for j in (-1, 0, 1):
        m.line(
            lambda t: (
                sash(t * tau, 0.5) + vec(4 * sin(t * tau), 5 * j, 4 * cos(t * tau))
            ),
            lambda b, t: mix(
                plum if j else gold,
                rose if j else cream,
                0.46 + 0.27 * sin(b * 2 + 76 * tau * t),
            ),
            3.4,
            n=320,
        )
    for s in [-1, 1]:
        m.line(
            [
                (s * 13, 1085, 146),
                (s * 3, 1072, 154),
                (-s * 10, 1074, 156),
                (-s * 11, 1086, 152),
                (s * 4, 1084, 154),
                (s * 27, 1070, 149),
                (s * 62, 1061, 139),
            ],
            plum,
            4.5,
            n=48,
        )
        m.line([(s * 54, 1063, 142), (s * 62, 1061, 139)], gold, 5, n=5)
    m.ball([0, 1080, 157], [7, 7, 4], cream)
    m.finish()


def top(actor):
    seam = col("617c96")
    red = col("d99977")
    m = Cloth(actor, "Kosode", torso)
    rows = [
        (1000, 140, 104),
        (1080, 146, 105),
        (1115, 155, 116),
        (1155, 174, 132),
        (1210, 173, 130),
        (1280, 180, 134),
        (1345, 190, 124),
        (1390, 192, 105),
        (1420, 175, 84),
        (1442, 118, 74),
        (1455, 58, 60),
        (1462, 39, 40),
    ]

    def body(a, y, extra=0):
        rx, rz = profile(y, rows)
        f = smooth(1420, 1260, y)
        amp = 0.91
        fold = (
            smooth(1420, 1350, y)
            * smooth(1060, 1130, y)
            * (
                3 * sin(a * 12 + 0.01 * y)
                + 2 * cos(19 * a - 0.014 * y)
                + 9 * bell((y - 1149 - 38 * abs(sin(a))) / 18)
                - 5 * bell((y - 1178 - 38 * abs(sin(a))) / 14)
            )
        )
        x = (rx * amp + fold + extra) * signed(sin(a), 0.86)
        z = -5 + (rz * (0.97 + 0.03 * f) + fold + extra) * signed(cos(a), 0.86)
        return vec(x, y, z)

    a, t = surface(120, 74)
    a = (a - 0.5) * tau
    y = 1084 + 378 * t
    shade = (
        0.08
        + 0.34 * abs(sin(a)) ** 3
        + 0.12 * bell((y - 1178 - 38 * abs(sin(a))) / 16)
        + 0.1 * cos(12 * a + y * 0.01)
        + 0.22 * bell((y - 1100) / 19)
        + 0.28 * bell(a / 0.61) * bell((y - 1438) / 21)
    )
    panel = body(a, y)
    if hasattr(actor, "rest"):
        # Turn the neckline inward beneath the lapels.
        panel[..., 2] -= 16 * smooth(1445, 1462, y) * smooth(0, 1, cos(a))
    m.grid(
        panel,
        mix(silk(shade), white, smooth(1393, 1425, y) * smooth(0.49, 0.24, abs(a))),
    )

    def front(x, y, h):
        rx, _ = profile(y, rows)
        a = np.arcsin(signed(np.clip(x / (rx * (0.91)), -0.99, 0.99), 1 / 0.86))
        return body(a, y, h * 0.15) + vec(0, 0, h)

    # Crossed inner and outer lapels. Outer left front continues all the way to the sash.
    for s in [-1, 1]:

        def lapel(u, t):
            y = 1453 - t * ((90 + 45 * u) if s == -1 else 369)
            if hasattr(actor, "rest"):
                y -= 13 * (1 - t)
            center = s * (47 - (1453 - y) * 0.52)
            x = center + s * (u - 0.5) * (49 + 18 * smooth(1440, 1340, y))
            return front(x, y, (7 if s == -1 else 14) + 3 * sin(u * pi))

        u, t = surface(18, 55)
        m.grid(
            lapel(u, t),
            mix(
                white, silk(0.24 + 0.15 * u + 0.09 * cos(t * 8)), smooth(0.20, 0.26, u)
            ),
        )
        for j, r in [(0, 1.45), (0.24, 1.2), (1, 1.3)]:
            m.line(lambda t: lapel(j, t), red if j == 0.24 else seam, r, n=44)
        # The turned edges tuck back against the chest.
        u, t = surface(5, 55)
        for j in (0, 1):
            m.grid(
                mix(lapel(j, t), lapel(j, t) - vec(0, 0, 20), u),
                silk(0.28 + 0.53 * u),
            )
        if hasattr(actor, "rest"):
            # Continue each lapel round the throat to a shared centre-back seam.
            def facing(u, t):
                edge = lapel(u, 0 * t)
                band = vec(
                    s * (48 + 30 * u) * sin(pi * t),
                    1479 - u * (34 + 21 * t**2) - 17 * (1 - t) ** 3,
                    -6 + (70 + 6 * u) * cos(pi * t),
                )
                cub = vec(s * (29 + 44 * u), 1451 - 8 * u, 58 - 16 * u)
                mid = vec(s * (43 + 37 * u), 1461 - 14 * u, 49 - 10 * u)
                k = sat(t / 0.40)
                q = mix(mix(edge, cub, k), mix(cub, mid, k), k)
                return mix(q, band, smooth(0.19, 0.49, t))

            u, t = surface(20, 48)
            m.grid(
                facing(u, t),
                mix(
                    white,
                    silk(0.29 + 0.31 * u + 0.08 * cos(t * 5)),
                    smooth(0.20, 0.26, u),
                ),
            )
            for j, r in [(0, 1.45), (0.24, 1.2), (1, 1.3)]:
                m.line(lambda v: facing(j, v), red if j == 0.24 else seam, r, n=50)
    if hasattr(actor, "rest"):
        u, t = surface(64, 9)
        a = 0.78 + u * (tau - 1.56)
        m.grid(
            vec(
                (55 + 26 * t) * sin(a),
                1466 - 29 * t - 14 * cos(a),
                (58 + 18 * t) * cos(a),
            ),
            silk(0.3 + 0.2 * t),
        )
    m.finish()
