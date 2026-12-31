from fabric import (
    Cloth,
    np,
    vec,
    col,
    surface,
    profile,
    signed,
    mix,
    bell,
    smooth,
    sin,
    cos,
    pi,
    tau,
    norm,
)
from brocade import print_silk, kinran, material

gold = col("ffca51")
light = col("fff6ba")
pink = col("ed0062")
red = col("910033")
ink = col("210f24")
white = col("fffdf9")


class Silk(Cloth):
    def __init__(self, a, name, joint, mat):
        super().__init__(a, name, joint)
        self.uv = []
        self.mat = mat

    def panel(self, p, u, v, lum):
        self.grid(p, mix(np.zeros(3), white, lum))
        self.uv.append(vec(u, v).reshape(-1, 2))

    def finish(self):
        super().finish()
        pr = self.actor.doc["meshes"][-1]["primitives"][0]
        pr["material"] = self.mat
        pr["attributes"]["TEXCOORD_0"] = self.actor.attribute(np.concatenate(self.uv))


def torso(p):
    y = p[..., 1]
    a = smooth(875, 985, y)
    b = smooth(980, 1100, y)
    c = smooth(1090, 1180, y)
    return {0: 1 - a, 1: a * (1 - b), 2: b * (1 - c), 3: c}


def body(a):
    a.silk = material(a, print_silk(), "Botan and butterflies")
    a.gold = material(a, kinran(), "Hishi")
    m = Silk(a, "Kosode", torso, a.silk)
    u, t = surface(120, 68)
    h = 903 + 360 * t
    rows = [
        (903, 142, 108),
        (1030, 149, 115),
        (1110, 158, 123),
        (1190, 177, 100),
        (1215, 161, 84),
        (1240, 101, 68),
        (1263, 32, 34),
    ]
    x, z = profile(h, rows)
    q = tau * (u - 0.5)
    p = vec(x * signed(sin(q), 0.86), h, 12 + z * signed(cos(q), 0.86))
    m.panel(p, u, 0.52 - 0.49 * t, 0.83 + 0.11 * cos(11 * q + t) - 0.14 * sin(q) ** 2)
    m.finish()
    m = Cloth(a, "Eri", torso)
    for s in (-1, 1):

        def collar(u, t):
            y = 1257 - t * (105 if s == -1 else 218)
            rx, rz = profile(y, rows)
            x = s * (
                25 + (u - 0.35) * (36 + 16 * smooth(1256, 1180, y)) - 0.50 * (1257 - y)
            )
            z = 12 + rz * (1 - np.clip(abs(x / rx), 0, 1) ** (2 / 0.86)) ** 0.43
            return vec(x, y, z + (6 if s < 0 else 14) + 3 * sin(pi * u))

        for l, r, c in [
            (0, 0.26, white),
            (0.26, 0.34, red),
            (0.34, 0.43, gold),
            (0.43, 0.97, ink),
            (0.97, 1, pink),
        ]:
            u, t = surface(6, 60)
            u = l + (r - l) * u
            m.grid(collar(u, t), c * (0.86 + 0.12 * sin(pi * u))[..., None])
        for i in [0, 0.46, 0.91, 1]:
            m.line(lambda t: collar(i, t), gold if i else col("cca6ae"), 1, n=56)
        for i in (0, 1):
            u, t = surface(3, 60)
            m.grid(collar(i, t) - vec(0, 0, 24 * u), ink)
    m.finish()
    obi(a)
    fur(a)
    ornament(a)


def obi(a):
    def band(q, t):
        r = 4 * sin(t * pi)
        return vec(
            (161 + r) * signed(sin(q), 0.83),
            882 + 176 * t,
            10 + (136 + r) * signed(cos(q), 0.83),
        )

    m = Silk(a, "Obi", torso, a.gold)
    u, t = surface(144, 36)
    q = tau * (u - 0.5)
    m.panel(
        band(q, t),
        u,
        t,
        0.89 + 0.13 * cos(7 * q) - 0.14 * sin(q) ** 2 - 0.2 * bell((t - 0.5) / 0.09),
    )
    m.finish()
    m = Cloth(a, "Obijime", torso)
    for i in (0, 1):
        m.grid(band(q, i) * vec(1 - 0.3 * t, 1, 1 - 0.32 * t), col("a34818"))
        m.line(lambda t: band(t * tau, i), ink, 3, n=140)
        m.line(lambda t: band(t * tau, 0.04 + 0.92 * i), light, 2, n=140)

    def cord(t):
        q = tau * t
        return band(q, 0.5) + vec(7 * sin(q), 4 * sin(q * 2), 7 * cos(q))

    m.line(cord, red, 10, n=124)
    for j in range(4):

        def braid(t):
            q = t * tau
            return cord(t) + vec(
                8 * sin(q) * cos(76 * q + pi * j / 2),
                8 * sin(76 * q + pi * j / 2),
                8 * cos(q) * cos(76 * q + pi * j / 2),
            )

        m.line(braid, [light, pink, gold, red][j], 3.6, n=720, m=5)
    for i in range(7):
        q = tau * i / 7
        m.ball([17 * cos(q), 970 + 17 * sin(q), 167], [11, 11, 8], light, n=12, m=8)
    m.ball([0, 970, 174], [15, 15, 9], gold)
    m.ball([0, 970, 179], [10, 10, 8], pink)
    for s in (-1, 1):
        for j in range(2):
            m.line(
                [
                    (0, 970, 169),
                    (42 * s, 984 + 6 * j, 161),
                    (69 * s, 969, 154),
                    (58 * s, 952 - 5 * j, 159),
                    (24 * s, 962, 165),
                    (6 * s, 970, 172),
                ],
                pink if j else gold,
                4,
            )
        m.line(
            [
                (10 * s, 970, 162),
                (46 * s, 936, 158),
                (78 * s, 938, 145),
                (93 * s, 926, 140),
            ],
            red,
            6,
        )
        m.ball([93 * s, 926, 140], [8, 9, 8], light)
        for j in range(6):
            m.line(
                [
                    (93 * s, 922, 140),
                    (94 * s + j - 2, 911, 140),
                    (95 * s + (j - 2) * 3, 891, 141),
                ],
                pink if j % 2 else red,
                2,
                n=9,
            )
    m.line(
        lambda t: (
            band(t * tau, 1)
            + vec(-7 * sin(t * tau), 4 + 4 * sin(t * 12 * pi), -7 * cos(t * tau))
        ),
        lambda q, t: mix(
            pink, red, 0.35 + 0.24 * sin(q * 3 + 55 * t) + 0.16 * cos(158 * t)
        ),
        14,
        n=190,
        m=16,
    )
    m.finish()
    m = Silk(a, "Musubi", torso, a.gold)
    edge = Cloth(a, "MusubiTrim", torso)
    for s in (-1, 1):

        def bow(u, t):
            q = t * tau
            d = (1 - cos(q)) / 2
            f = (u - 0.5) * (94 + 80 * d)
            return vec(
                s * (12 + 175 * d - f * 0.31),
                984 + 75 * d + f + 10 * sin(q),
                -159 - 40 * sin(q) - 24 * d + 9 * cos(3 * pi * u),
            )

        def tail(u, t):
            w = (u - 0.5) * (89 + 55 * t)
            return vec(
                s * (27 + 71 * t + w),
                995 - (162 + 23 * s) * t + w * 0.29,
                -139 - 65 * sin(t * 2.6) - 20 * cos(u * tau) * t,
            )

        for fn in (bow, tail):
            u, t = surface(26, 60)
            m.panel(
                fn(u, t),
                t * 0.42,
                u,
                0.84 + 0.13 * sin(t * tau) + 0.11 * cos(4 * pi * u),
            )
            for j in [0, 1]:
                edge.line(lambda t: fn(j, t), red, 4, n=60)
                edge.line(lambda t: fn(0.045 + 0.91 * j, t), light, 2, n=60)
        edge.line(lambda t: tail(t, 1), ink, 4)
    m.finish()
    edge.ball(
        [0, 983, -142],
        [93, 69, 47],
        lambda q, t: mix(col("a84c16"), gold, 0.52 + 0.21 * cos(12 * q)),
    )
    edge.ball(
        [0, 995, -209],
        [55, 60, 37],
        lambda q, t: mix(gold, light, 0.15 + 0.4 * cos(13 * q)),
    )
    edge.line(
        [(0, 941, -211), (0, 975, -245), (0, 1010, -246), (0, 1051, -220)], red, 9
    )
    edge.finish()


def fur(a):
    m = Cloth(a, "Shawl", torso)

    # Open horseshoe with long ends, overlapping tufts in three lengths.
    def path(t):
        q = t * 5.8 - 2.9
        return vec(
            134 * sin(q), 1216 + 22 * cos(q) - 98 * (q / 2.9) ** 6, 35 - 117 * cos(q)
        )

    for t in (0, 1):
        m.ball(
            path(t),
            [44, 45, 44],
            lambda q, t: mix(white, col("cec0d5"), 0.56 * (1 - t)),
        )
    m.ball([0, 1101, 191], [26, 25, 10], gold)
    for i in range(6):
        q = tau * i / 6
        m.ball([16 * cos(q), 1101 + 16 * sin(q), 201], [10, 10, 7], white, n=16, m=8)
    m.ball([0, 1101, 208], [11, 11, 7], pink)
    m.line(
        path,
        lambda q, t: mix(white, col("d3c7da"), 0.37 + 0.24 * cos(2 * q)),
        43,
        n=112,
        m=28,
    )
    rng = np.random.default_rng(86)
    for i in range(510):
        t = (i + 0.5) / 510
        q = i * 2.4
        p = (
            path(t)
            + norm(np.cross(path(t + 0.001) - path(t - 0.001), [0, 1, 0])) * cos(q) * 34
            + [0, sin(q) * 34, 0]
        )
        r = rng.uniform(9, 17)
        m.ball(
            p,
            [r * 1.12, r * 1.21, r],
            lambda b, v: mix(
                white, col("cfc5da"), 0.67 * (1 - v) ** 2 + 0.24 * (1 - sin(q))
            ),
            n=10,
            m=7,
        )
    m.finish()


def ornament(a):
    m = Cloth(a, "Kanzashi", 5, head=True)
    # Fill the gathered crown under the lifted, painted ringlets.
    m.ball(
        [0, 1544, -41],
        [84, 79, 94],
        lambda q, t: mix(
            col("a45725"),
            col("fabb77"),
            0.28 + 0.42 * t + 0.13 * cos(32 * q + 7 * t) + 0.12 * cos(67 * q),
        ),
        n=144,
        m=40,
    )

    def flower(o, size, n, c):
        n = norm(np.array(n))
        x = norm(np.cross([0, 1, 0], n))
        y = np.cross(n, x)
        for j, N in enumerate([11, 9, 6]):
            for i in range(N):
                q = i * tau / N + j * 0.6
                U = x * cos(q) + y * sin(q)
                V = y * cos(q) - x * sin(q)
                u, t = surface(12, 15)
                u = 2 * u - 1

                def petal(u, t):
                    return o + size * (
                        vec(*U) * ((1 - j * 0.21) * t + 0.05)[..., None]
                        + vec(*V) * (u * sin(t * pi * 0.82) ** 0.6 * 0.32)[..., None]
                        + n
                        * (
                            0.09 * j
                            + t * (0.21 + 0.1 * j)
                            + 0.105 * u * u
                            + 0.074 * sin(pi * u)
                            + 0.067 * sin(5 * t)
                        )[..., None]
                    )

                m.grid(petal(u, t), mix(c, white, 0.12 * j + 0.28 * t**4 + 0.18 * u**2))
                m.line(
                    lambda t: petal(2 * t - 1, np.ones_like(t)), gold, 0.9, n=12, m=5
                )
        for i in range(24):
            q = i * 2.4
            p = o + size * (0.58 * n + 0.045 * np.sqrt(i) * (x * cos(q) + y * sin(q)))
            m.ball(p, [3, 3, 3], gold if i % 2 else light, n=7, m=5)

    flower([118, 1524, 24], 68, [0.64, 0.32, 0.82], red)
    flower([147, 1465, 9], 36, [0.86, 0, 0.45], col("ffcb7e"))
    flower([91, 1576, -8], 42, [0.56, 0.38, 0.9], pink)
    for i in range(4):

        def string(t):
            return vec(
                158 + 9 * i + 5 * sin(pi * t),
                1472 - t * (97 + 29 * (i % 3)),
                14 - 17 * i + 3 * sin(t * 5),
            )

        m.line(string, gold, 1.7)
        for j in range(8):
            m.ball(string(j / 7), [4, 6, 4], white if j % 2 else pink, n=8, m=6)
        m.ball(string(1), [7, 12, 6], gold)
    m.finish()
