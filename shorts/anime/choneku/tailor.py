"""蝶ネクタイの型紙と襟。裏を上にして、基板を二枚の布の間に入れる。"""

from math import cos, pi, sin

import stage as S
from kit import empty

from bench import box, cyl, ring, wire


def surface(p, func, m, n=48, k=36, thick=0):
    rows, uv = [], []
    for i in range(n + 1):
        row = []
        for j in range(k + 1):
            x, y, z, u, v = func(i / n, 2 * j / k - 1)
            row.append((x, y, z))
            uv.append((u, v))
        rows.append(row)
    o = S.grid(p, rows, m)
    me = o.data
    layer = me.uv_layers.new()
    for loop in me.loops:
        layer.data[loop.index].uv = uv[loop.vertex_index]
    if thick:
        mod = o.modifiers.new("seam", "SOLIDIFY")
        mod.thickness = thick
        mod.offset = 0
        bevel = o.modifiers.new("hem", "BEVEL")
        bevel.width, bevel.segments = thick * 0.4, 3
    return o


def rim(func):
    return (
        [func(i / 50, -1)[:3] for i in range(50)]
        + [func(1, j / 25 - 1)[:3] for j in range(50)]
        + [func(1 - i / 50, 1)[:3] for i in range(50)]
        + [func(0, 1 - j / 25)[:3] for j in range(50)]
    )


def tie(p):
    cover = empty(parent=p)
    for side in (-1, 1):

        def shape(u, v, side=side):
            x = 0.25 + 4.94 * u + 0.16 * u**4 * (1 - 2 * v**8)
            y = v * (1.31 + 1.12 * u**1.36 - 0.12 * u**18 * abs(v) ** 6) + side * (
                0.07 * u + 0.06 * sin(pi * u)
            )
            return side * x, y

        def face(u, v, side=side):
            x, y = shape(u, v)
            # 結び目で束ねた山ひだ・谷ひだが端でほどける。
            fold = 0.32 * (1 - u) ** 0.82 * cos(v * 2.54 * pi + 0.26 * side + 0.5 * u) + 0.086 * sin(
                3.5 * pi * v + side * u
            )
            z = -1.07 + fold - 0.18 * sin(pi * u) + 0.18 * v * v + 0.27 * u**14 + 0.18 * abs(v) ** 10
            return x, y, z, x, y + 0.22 * sin(3 * v) * (1 - u) + 0.12 * u * u

        surface(p, face, "silk", 70, 64, 0.14)
        wire(p, rim(face), 0.04, "lining", True)

        def inner(u, v):
            x, y = shape(u, v)
            return x * 0.986, y * 0.972, -0.586 + 0.042 * cos(7 * v + u), x, y

        surface(p, inner, "lining", 32, 22, 0.103)

        def back(u, v):
            x, y = shape(u, v)
            z = 0.309 - 0.29 * u**6 - 0.305 * v**8 + 0.055 * cos(v * 5 + u) * u**3
            return x * 1.012, y * 1.019, z, x, y

        surface(cover, back, "lining", 52, 42, 0.081)
        outline = rim(back)
        S.grid(
            cover,
            [
                [(x * s, y * s, z * (1 - t) - 0.64 * t) for x, y, z in outline]
                for s, t in ((1, 0), (1.008, 0.24), (1.003, 0.75), (0.973, 1))
            ],
            "lining",
            True,
            1,
        )
        wire(cover, outline, 0.037, "thread", True)
        for j in (-1, 1):
            wire(
                cover,
                [
                    tuple(a + b for a, b in zip(back(0.967 * i / 54, j * 0.935)[:3], (0, 0, 0.044)))
                    for i in range(55)
                ],
                0.012,
                "thread",
            )
        for i in range(2):
            box(cover, (side * (3.72 + 0.18 * i), 0, 0.37), (0.086, 1.34, 0.088), "thread", 0.042)
        # 端の留め金
        for j in (-1, 1):
            cyl(cover, (4.52 * side, j * 1.48, 0.127), 0.086, 0.108, "brass")

    def knot(u, v):
        a = u * 2 - 1
        x = a * (0.851 + 0.194 * v * v) + 0.076 * v
        y = v * (1.537 - 0.115 * a * a)
        z = -1.696 + 0.23 * a * a + 0.32 * v**10 + 0.045 * sin(a * 7 + v) + 0.08 * a * v
        return x, y, z, y * 0.91, -x

    surface(p, knot, "silk", 44, 44, 0.214)
    edge = rim(knot)
    S.grid(
        p,
        [
            edge,
            [(x * 1.02, y * 1.02, -0.94) for x, y, z in edge],
            [(x * 0.9, y * 0.9, -0.51) for x, y, z in edge],
        ],
        "lining",
        True,
    )
    for side in (-1, 1):
        box(cover, (0, 1.36 * side, -0.21), (1.51, 0.172, 1.02), "lining", 0.079)
    box(cover, (0, 0, 0.227), (1.64, 2.874, 0.384), "lining", 0.17)
    for x in (-0.722, 0.722):
        wire(cover, [(x, y, 0.419) for y in (-1.26, 1.26)], 0.014, "thread")
    # 音抜きの小穴
    for i in range(-3, 4):
        for j in range(-3, 4):
            if i * i + j * j <= 10:
                cyl(cover, (2.87 + i * 0.153, j * 0.153, 0.298), 0.044, 0.062, "onyx", n=12)
    return cover


def shirt():
    # 胸の丸みとボタンの脇から走るしわ
    def front(u, v):
        x, y = v * 16, 11 - 38 * u
        z = -0.016 * x * x + 0.105 * sin(2 * x + 0.27 * y) + 0.08 * sin(3 * x - 0.52 * y) * cos(0.55 * x)
        z -= 0.008 * max(y - 3, 0) ** 2 * 7
        return x, y, z, x, y

    surface(None, front, "cotton", 80, 120)
    box(None, (0, -7, 0.132), (2.37, 26, 0.21), "cotton", 0.09)
    for x in (-0.966, 0.966):
        wire(None, [(x, -20, 0.235), (x, 6, 0.235)], 0.02, "piping")
    for y in (4.43, -2.97, -10.37, -17.77):
        cyl(None, (0, y, 0.245), 0.52, 0.126, "cream")
        ring(None, (0, y, 0.368), 0.456, 0.052, "cotton")
        for i in (-1, 1):
            for j in (-1, 1):
                cyl(None, (i * 0.124, j * 0.124 + y, 0.37), 0.055, 0.013, "tin", n=12)
            wire(None, [(-0.124, 0.124 * i + y, 0.38), (0.124, 0.124 * i + y, 0.38)], 0.029, "cotton")
    S.mesh(None, [(-8, 13, 0.59), (8, 13, 0.59), (0, 5.35, 0.59)], [(0, 1, 2)], "c99170")
    for s in (-1, 1):

        def collar(u, v, s=s):
            a = (v + 1) / 2
            x = s * ((1 - u) * (5.24 - 5.11 * a) + u * (6.9 - 2.72 * a))
            y = (1 - u) * (10 - 4.42 * a) + u * (5.54 - 5.35 * a)
            z = 1.01 + 0.77 * sin(pi * u) + 0.38 * a - 0.041 * x * x - 0.36 * u**5
            return x, y, z, x, y

        surface(None, collar, "cotton", 38, 24, 0.124)
        wire(
            None,
            [(x, y, z + 0.062) for x, y, z in rim(lambda u, v: collar(0.035 + 0.93 * u, 0.935 * v))],
            0.02,
            "piping",
            True,
        )

        def strap(u, v, s=s):
            x = s * (10.21 - 0.9 * cos(pi * u) + v * 1.78)
            return x, 10 - 27 * u, -0.016 * x * x + 0.47 + 0.25 * (1 - v * v), x, u

        surface(None, strap, "navy", 34, 20, 0.42)
        for j in (-1, 1):
            wire(
                None,
                [(x, y, z + 0.21) for x, y, z, *_ in (strap(i / 44, j * 0.84) for i in range(45))],
                0.032,
                "thread",
            )
