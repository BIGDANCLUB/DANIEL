# All surface callbacks are evaluated immediately in the current iteration.
# ruff: noqa: B023
from fabric import (
    Cloth,
    abs,
    bell,
    col,
    cos,
    mix,
    np,
    pi,
    profile,
    sat,
    signed,
    sin,
    smooth,
    surface,
    tau,
    torso,
    vec,
)

white = col("fffdf9")
blue = col("a7afc9")
seam = col("77758b")
red = col("e43139")
wine = col("801332")
gold = col("c59b5f")
violet = col("635190")
dark = col("302753")


def silk(shadow):
    return mix(white, blue, shadow)


def top(actor):
    priest = actor.priest
    m = Cloth(actor, "Kariginu" if priest else "Kosode", torso)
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
        amp = 1 if priest else 0.91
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
    m.grid(panel, silk(shade))

    def front(x, y, h):
        rx, _ = profile(y, rows)
        a = np.arcsin(
            signed(np.clip(x / (rx * (1 if priest else 0.91)), -0.99, 0.99), 1 / 0.86)
        )
        return body(a, y, h * 0.15) + vec(0, 0, h)

    # Crossed inner and outer lapels. Outer left front continues all the way to the sash.
    for s in [] if priest else [-1, 1]:

        def lapel(u, t):
            y = 1453 - t * ((90 + 45 * u) if s == -1 else 369)
            if hasattr(actor, "rest"):
                y -= 13 * (1 - t)
            center = s * (47 - (1453 - y) * 0.472)
            x = center + s * (u - 0.5) * (36 + 15 * smooth(1440, 1340, y))
            return front(x, y, (7 if s == -1 else 14) + 3 * sin(u * pi))

        u, t = surface(18, 55)
        if not priest:
            m.grid(
                lapel(u, t),
                silk(0.09 + 0.24 * u + 0.09 * cos(t * 8) + 0.39 * bell(u / 0.13)),
            )
            for j, r in [(0, 1.45), (0.14, 0.8), (1, 1.3)]:
                m.line(lambda t: lapel(j, t), red if j == 0.14 else seam, r, n=44)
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
                silk(0.13 + 0.31 * u + 0.19 * bell(u / 0.1) + 0.11 * cos(t * 5)),
            )
            for j, r in [(0, 1.45), (0.14, 0.8), (1, 1.3)]:
                m.line(lambda v: facing(j, v), red if j == 0.14 else seam, r, n=50)
    # Curved stand collar with piping and wrapped button closure.
    if priest:

        def band(a, t):
            return vec(
                (61 + 37 * (1 - t)) * sin(a),
                1404 + 65 * t + 9 * (1 - cos(a)),
                (111 - 36 * t) * cos(a) - 6,
            )

        a, t = surface(80, 10)
        a = a * tau
        m.grid(band(a, t), silk(0.17 + 0.34 * sin(a) ** 2 + 0.26 * (1 - t) ** 4))
        for v in (0, 0.88, 1):
            m.line(lambda t: band(t * tau, v), seam if v != 0.88 else gold, 1.1, n=82)
        for s in [-1, 1]:
            # Fold running out from the collar at the shoulder.
            m.line(
                lambda t: front(s * (63 + 79 * t), 1432 - 46 * t, 2.1),
                col("b6b3c2"),
                lambda t: 1.25 * sin(t * pi) + 0.05,
            )
            m.line(
                [
                    (s * 2, 1459, 84),
                    (s * 14, 1465, 80),
                    (s * 20, 1454, 85),
                    (s * 6, 1448, 92),
                    (s * 3, 1458, 85),
                ],
                dark,
                2.2,
            )
            m.line(
                [
                    (s * 5, 1452, 91),
                    (s * 13, 1433, 97),
                    (s * 10, 1400, 111),
                    (s * 17, 1380, 116),
                ],
                dark,
                1.7,
            )
        m.ball([0, 1456, 88], [7, 6, 6], gold)
    else:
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


def sleeve(actor, s):
    priest = actor.priest
    arm, fore = (7, 8) if s > 0 else (30, 31)
    name = ("Left" if s > 0 else "Right") + "Sode"

    def weights(p):
        x = abs(p[..., 0])
        f = smooth(302, 460, x)
        h = 0.75 * smooth(195, 112, x)
        return {3: h, arm: (1 - h) * (1 - f), fore: f}

    m = Cloth(actor, name, weights, correct="Fold")

    def panel(a, t, v=0):
        # Rounded top seam and deep closed lower pocket. The wrist exits through the short opening.
        k = cos(a)
        q = sin(a)
        x = 128 + 451 * t
        drop = smooth(0.10, 0.43, t) * (248 if priest else 214) * (1 - 0.12 * t**8)
        lower = smooth(-0.27, -1, k)
        d = drop * lower
        b = signed(q, 0.55)
        ry = 66 + 14 * sin(pi * t) - 11 * t
        rz = 79 - 22 * t + 6 * cos(4 * pi * t)
        fold = sin(7 * pi * t + 0.8 * k) + 0.44 * cos(16 * pi * t + k)
        y = 1368 + ry * signed(k, 0.72) + 2.4 * fold - d * (1 - 0.78 * v)
        z = -11 + b * (rz + 3 * fold - 23 * lower) - v * d * 0.74
        x = x - 22 * lower * t**8 + v * d * (0.41 - 0.38 * t)
        if hasattr(actor, "rest"):
            # A deep sleeve folds back along the forearm when lowered. Lift the
            # inside of the elbow over the sash, maintaining the cuff opening.
            y += (
                v
                * smooth(0.05, 0.34, t)
                * (51 * lower + 19 * smooth(0.20, -0.55, k))
                * (1 - 0.65 * t**4)
            )
        return vec(s * x, y, z)

    a, t = surface(54, 70)
    a *= tau
    crease = t + 0.14 * cos(a) + 0.08 * sin(a)
    shade = (
        0.05
        + 0.21 * (1 - cos(a))
        + 0.05 * sin(7 * pi * t + 0.8 * cos(a))
        + 0.035 * cos(16 * pi * t + cos(a))
        + 0.21 * bell((crease - 0.44) / 0.027)
        + 0.12 * bell((crease - 0.49) / 0.018)
        + 0.24 * bell((t - 0.958) / 0.014)
        + 0.10 * bell((t - 0.18) / 0.017)
        + 0.22 * bell((t - 0.58 - 0.25 * cos(a)) / 0.024) * smooth(1, 0, cos(a))
    )
    p = panel(a, t)
    m.grid(p, silk(shade), delta=panel(a, t, 1) - p)
    # Turn the upper sleeve into the shoulder under the body panel.
    a, t = surface(54, 6)
    a *= tau
    m.grid(mix(panel(a, 0), vec(s * 120, 1368, -11), t), silk(0.22 + 0.23 * t))

    def rim(a, t, v):
        p = panel(a, 1, v)
        inner = vec(s * 581, 1368 + 37 * cos(a), -11 + 43 * sin(a))
        return mix(p, inner, t) + vec(s * 3 * sin(pi * t), 0, 0)

    a, t = surface(54, 10)
    a *= tau
    p = rim(a, t, 0)
    m.grid(p, silk(0.42 + 0.33 * t + 0.21 * cos(2 * a)), delta=rim(a, t, 1) - p)
    inner = vec(
        s * (581 - 46 * t), 1368 + (37 - 3 * t) * cos(a), -11 + (43 - 5 * t) * sin(a)
    )
    m.grid(inner, mix(col("b7b1bd"), col("635565"), t))
    m.grid(vec(s * 535, 1368 + 34 * t * cos(a), -11 + 38 * t * sin(a)), col("51465a"))
    for u in [0.973, 1]:
        m.line(
            lambda t: panel(t * tau, u),
            dark if priest and u < 1 else seam,
            2 if u < 1 else 1.3,
            n=72,
            delta=lambda p, i, w: (
                panel(surface(7, 72)[1] * tau, u, 1) - panel(surface(7, 72)[1] * tau, u)
            ),
        )
    if priest:
        for u in np.arange(0, 1, 0.055):
            m.line(
                lambda t: panel((u + t * 0.023) * tau, 0.975),
                gold,
                2.45,
                n=6,
                delta=lambda p, i, w: (
                    panel((u + surface(7, 6)[1] * 0.023) * tau, 0.975, 1)
                    - panel((u + surface(7, 6)[1] * 0.023) * tau, 0.975)
                ),
            )
    m.finish()


def legs(p):
    x, y, _z = np.moveaxis(p, -1, 0)
    left = smooth(-135, 135, x)
    h = smooth(1065, 832, y)
    b = smooth(653, 399, y)
    # At any height only one of hips and calves is active.
    return [
        (np.where(y > 750, 0, 26), (1 - h) + h * b * left),
        (25, h * (1 - b) * left),
        (48, h * (1 - b) * (1 - left)),
        (49, h * b * (1 - left)),
    ]


def seated(p, ids, ws, q, rest=None):
    # Invert each vertex's actual linear blend so the folded cloth follows the lap.
    def turn(a, v):
        x, y, z = np.moveaxis(v, -1, 0)
        return vec(x, y * cos(a) - z * sin(a), y * sin(a) + z * cos(a))

    hip = np.array([0, 946.14119, 5.6486])
    knee = np.array([0, 525.32018, 11.2972])
    if rest is not None:
        hip, knee = rest[25], rest[26]
    upper = -1.15
    lower = 1.48
    a = np.where(ids == 0, 0, np.where((ids == 25) | (ids == 48), upper, lower))
    r = turn(a, p[..., None, :] - hip) + hip
    shift = turn(upper, knee - hip) - turn(lower, knee - hip)
    r += ((ids == 26) | (ids == 49))[..., None] * shift
    delta = q - (r * ws[..., None]).sum(-2)
    c = (cos(a) * ws).sum(-1)
    s = (sin(a) * ws).sum(-1)
    dx, dy, dz = np.moveaxis(delta, -1, 0)
    return vec(
        dx, (dy * c + dz * s) / (s * s + c * c), (dz * c - dy * s) / (s * s + c * c)
    )


def hakama(actor):
    priest = actor.priest
    rest = getattr(actor, "rest", None)

    def lap(p, i, w, q):
        return seated(p, i, w, q, rest)

    m = Cloth(actor, "Hakama", legs, correct="Seiza")
    main, shade, light = (
        (violet, dark, col("9483bc")) if priest else (red, wine, col("ff6860"))
    )

    def skirt(a, t):
        # Pressed pleats with a steep return face and a longer, shallow face.
        x = signed(sin(a), 0.9)
        z = signed(cos(a), 0.88)
        phase = pi * (5.6 * x + 0.17 * sin(2 * a) + 0.05 * sin(4 * t + a))
        f = 0.71 * sin(phase) - 0.26 * sin(2 * phase) + 0.18 * sin(3 * phase)
        pleat = f * (8 + 11 * t) + 3 * cos(16 * a)
        rx, rz = profile(
            t,
            [
                (0, 143, 105),
                (0.12, 168, 124),
                (0.22, 185, 138),
                (0.52, 210, 152),
                (0.88, 249, 178),
                (1, 255, 187),
            ],
        )
        y = 1095 - 995 * t + 20 * t**6 + 8 * f * t**5 + 6 * t * sin(a * 4)
        point = vec(x * (rx + pleat * 0.69), y, z * (rz + pleat) - 4)
        rx, front, back, height = profile(
            t,
            [
                (0, 143, 105, 105, 1095),
                (0.12, 168, 124, 124, 975),
                (0.2, 180, 145, 143, 922),
                (0.32, 226, 214, 290, 890),
                (0.52, 246, 363, 349, 859),
                (0.67, 248, 453, 361, 818),
                (0.78, 251, 486, 362, 757),
                (0.96, 255, 496, 364, 695),
                (1, 258, 507, 366, 691),
            ],
        )
        target = vec(
            x * (rx + pleat * 0.62),
            height
            + f * 5 * t * (1 - t)
            + smooth(0.17, 0.63, t) * (1 - t) * 34 * cos(a),
            (front - back) / 2
            + signed(z, 1 - 0.32 * smooth(0.21, 0.49, t) * smooth(0, -0.42, z))
            * ((front + back) / 2 + pleat)
            - 4,
        )
        if rest is not None:
            point *= [0.79, 1, 0.83]
            target *= [0.79, 1, 0.92]
            target[..., 1] += 6 * smooth(0.22, 0.96, t)
        return point, target, phase, f

    a, t = surface(192, 64)
    a *= tau
    p, q, phase, f = skirt(a, t)
    v = (
        0.11
        + 0.25 * sin(a) ** 2
        - 0.47 * f
        + 0.51 * bell((abs((phase + pi) % tau - pi) - 2.55) / 0.31)
        + 0.38 * bell(t / 0.095)
    )
    color = mix(mix(main, shade, sat(v)), light, sat(-v) * 1.2)
    m.grid(p, color, delta=lambda p, i, w: lap(p, i, w, q))
    for j, r in [(1, 1.7), (0.982, 0.82)]:
        m.line(
            lambda t: skirt(t * tau, j)[0],
            shade,
            r,
            n=220,
            delta=lambda p, i, w: lap(
                p,
                i,
                w,
                p
                + skirt(surface(7, 220)[1] * tau, j)[1]
                - skirt(surface(7, 220)[1] * tau, j)[0],
            ),
        )
    a, t = surface(192, 5)
    a *= tau
    p, q, *_ = skirt(a, 1)
    v = vec(1 - 0.045 * t, 1, 1 - 0.045 * t)
    m.grid(
        p * v + vec(0, 19 * t, 0),
        shade,
        delta=lambda p, i, w: lap(p, i, w, q * v + vec(0, 10 * t, 0)),
    )
    m.finish()
    if priest:
        # The long front and rear of the kariginu separate at both sides.
        m = Cloth(actor, "KariginuPanels", legs, correct="Seiza")
        for side in (1, -1):

            def flap(u, t):
                a = (u - 0.5) * (2.42 - 0.28 * t) + (pi if side < 0 else 0)
                k = 0.36 * t
                p, q, _, _ = skirt(a, k)
                offset = vec(
                    (11 + 7 * t) * sin(a), 0, cos(a) * (12 + 14 * smooth(0.12, 0.39, t))
                )
                return p + offset, q + offset + vec(0, 12 * t, 0)

            u, t = surface(58, 28)
            p, q = flap(u, t)
            m.grid(
                p,
                silk(0.15 + 0.17 * cos(14 * u + 1) + 0.16 * t + 0.32 * bell(t / 0.13)),
                delta=lambda p, i, w: lap(p, i, w, q),
            )
            for j in [1, 0.957]:
                m.line(
                    lambda t: flap(t, j)[0],
                    seam if j == 1 else gold,
                    1.36,
                    n=56,
                    delta=lambda p, i, w: lap(
                        p,
                        i,
                        w,
                        p
                        + flap(surface(7, 56)[1], j)[1]
                        - flap(surface(7, 56)[1], j)[0],
                    ),
                )
        m.finish()


def sash(actor):
    priest = actor.priest
    m = Cloth(actor, "ObiHimo", torso)
    base, shade, light = (
        (dark, col("211d3e"), gold) if priest else (red, wine, col("ff8370"))
    )

    def obi(a, t):
        r = 6 * sin(pi * t)
        return vec(
            (170 + r) * signed(sin(a), 0.85),
            1063 + 65 * t + 4 * cos(2 * a),
            -5 + (143 + r) * signed(cos(a), 0.85),
        )

    a, t = surface(96, 16)
    a *= tau
    m.grid(
        obi(a, t), mix(base, shade, 0.14 + 0.47 * sin(a) ** 2 + 0.23 * cos(2 * pi * t))
    )
    for j in [0, 1]:
        m.grid(
            obi(a, j) * vec(1 - 0.24 * t, 1, 1 - 0.31 * t),
            mix(base, shade, 0.32 + 0.47 * t),
        )
    for j in [0, 0.08, 0.45, 0.55, 0.93, 1]:
        m.line(
            lambda t: obi(t * tau, j),
            light if j in [0.08, 0.55, 0.93] else shade,
            1.7,
            n=92,
        )
    # Doubled, hollow bow loops and two bias-cut hanging ends.
    for s in (-1, 1):

        def loop(u, t):
            a = t * tau
            w = (u - 0.5) * (28 - 6 * cos(a))
            return vec(
                s * (6 + 42 * (1 - cos(a)) + w * 0.14),
                1099 + 13 * (1 - cos(a)) + 12 * sin(a) + w,
                160 + 16 * sin(a) - 13 * (1 - cos(a)) + 4 * cos(u * pi),
            )

        def tail(u, t):
            w = (u - 0.5) * (22 + 10 * t)
            return vec(
                s * (11 + 52 * t + 9 * sin(4 * t) + w),
                1090 - (122 if s == 1 else 168) * t + 8 * u * t,
                157 + (25 if priest else 8) * sin(t * 2.1) + 4 * sin(pi * u) + 4 * t,
            )

        u, t = surface(10, 44)
        for fn in (loop, tail):
            m.grid(
                fn(u, t),
                mix(base, shade, 0.12 + 0.21 * cos(t * tau) + 0.16 * cos(u * tau)),
            )
            for j in (0, 1):
                m.line(lambda t: fn(j, t), shade, 1.2, n=42)
            m.line(lambda t: fn(0.17, t), light, 1.45, n=40)
    m.ball(
        [0, 1100, 169],
        [21, 19, 15],
        lambda a, t: mix(base, shade, 0.27 + 0.26 * cos(a * 4)),
    )
    m.line([(0, 1084, 175), (0, 1100, 184), (0, 1116, 176)], light, 2.4)
    m.finish()


def footwear(actor):
    for s, j in [(1, 27), (-1, 50)]:
        m = Cloth(actor, "LeftTabiZori" if s == 1 else "RightTabiZori", j)

        def foot(x, y, z):
            if hasattr(actor, "rest"):
                return vec(s * (97 + 0.87 * x + 0.07 * (z + 9)), y, 0.9 * z)
            return vec(s * (134 + x + 0.105 * (z + 9)), y, z)

        a, t = surface(64, 28)
        a *= tau
        # Woven sole and dark welt
        x = signed(sin(a), 0.8) * (53 + 6 * cos(a) + 3 * sin(pi * t))
        z = 65 + 136 * signed(cos(a), 0.82)
        y = 1 + 27 * t + 4 * (z / 200) ** 4
        m.grid(
            foot(x, y, z),
            mix(
                col("ebc48b"),
                col("805537"),
                0.25 + 0.16 * sin(44 * a) + 0.44 * bell((t - 0.23) / 0.12),
            ),
        )
        for h in [1, 28]:
            m.grid(
                foot(x * t, h + 4 * (z * t / 200) ** 4, 65 + (z - 65) * t),
                col("c9a472"),
            )
        for h in [4, 24]:
            m.line(
                lambda t: foot(
                    signed(sin(t * tau), 0.8) * (55 + 6 * cos(t * tau)),
                    h + 4 * ((65 + 136 * cos(t * tau)) / 200) ** 4,
                    65 + 136 * signed(cos(t * tau), 0.82),
                ),
                col("6e432a"),
                2,
                n=72,
            )
        a, t = surface(72, 48)
        a *= tau
        width, center, length = profile(
            t,
            [
                (0, 41, 64, 122),
                (0.12, 49, 64, 126),
                (0.21, 49, 61, 122),
                (0.28, 46, 45, 107),
                (0.44, 40, 16, 74),
                (0.62, 38, -6, 52),
                (1, 39, -7, 43),
            ],
        )
        x = signed(sin(a), 0.9) * (width + 5 * cos(a))
        gap = bell((x + 12) / 4) * smooth(0.75, 1, cos(a))
        z = center + length * signed(cos(a), 0.85) - 16 * gap
        m.grid(
            foot(x, 26 + t * 122, z),
            silk(0.15 + 0.35 * sin(a) ** 2 + 0.43 * gap + 0.16 * cos(18 * t)),
        )
        for d in [-1, 1]:

            def strap(t):
                return foot(
                    -12 + (d * 54 + 12) * sin(t * pi * 0.5),
                    61 + 24 * sin(t * pi) - 33 * t**4,
                    139 - 100 * t,
                )

            m.line(strap, dark if actor.priest else wine, 8, n=32, m=12)
            m.line(
                lambda t: strap(t) + vec(0, 6, 0),
                violet if actor.priest else red,
                5,
                n=32,
            )
        m.line([foot(-12, 30, 139), foot(-12, 61, 139)], wine, 7)
        m.finish()
