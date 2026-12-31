"""つまみ細工の梅・房と巾着。金具や房も独立した立体。"""

from fabric import (
    Cloth,
    col,
    mix,
    vec,
    surface,
    tau,
    sin,
    cos,
    pi,
    signed,
    profile,
    np,
    norm,
)
from tailoring import gold, cream, rose, plum, navy, white
from dye import textile


def ornament(a):
    m = Cloth(a, "Kanzashi", 5, True)

    def flower(center, radius, tint, shadow, angle):
        n = norm(np.array([cos(angle), 0.12, sin(angle)]))
        x = norm(np.cross([0, 1, 0], n))
        y = np.cross(n, x)
        for j in range(5):
            b = j * tau / 5 + 0.24
            f = cos(b) * x + sin(b) * y
            h = np.cross(n, f)
            u, v = surface(20, 14)
            rad = sin(pi * v) ** 0.59
            p = center + radius * (
                f * v[..., None]
                + h * (0.412 * rad * sin(tau * u))[..., None]
                + n
                * (0.2 * v + 0.17 * rad * cos(tau * u) - 0.12 * rad * cos(2 * tau * u))[
                    ..., None
                ]
            )
            m.grid(
                p,
                mix(
                    tint,
                    shadow,
                    0.1
                    + 0.36 * (1 - v)
                    + 0.26 * cos(2 * tau * u)
                    + 0.12 * cos(tau * u),
                ),
            )
            end = center + radius * (0.26 * f + 0.36 * n)
            m.line([center, end], gold, 0.68, n=5)
            m.ball(end, [1.45] * 3, cream, n=10, m=7)
        m.ball(
            center + n * (radius * 0.24),
            [0.18 * radius] * 3,
            lambda b, t: mix(gold, cream, t),
        )

    m.line(
        [(30, 1448, -149), (58, 1469, -125), (82, 1492, -94), (85, 1510, -95)],
        gold,
        2.6,
    )
    for k in range(3):
        m.line(
            [
                (53, 1454, -135),
                (69, 1470, -123),
                (63 + k * 7, 1508 - k * 3, -123 - k * 2),
                (82, 1483, -102),
            ],
            cream if k == 1 else gold,
            1.1,
        )
    flower([82, 1486, -96], 26, rose, plum, -0.21)
    flower([70, 1461, -123], 19, white, col("e4a078"), -0.86)
    flower([88, 1466, -79], 12, col("d64a51"), plum, 0.78)
    for i in [0, 1]:
        x = 90 + 9 * i
        z = -91 + i * 11
        y = 1424 + i * 12
        m.line([(85, 1478, -98), (x, 1450, z), (x, y, z)], gold, 1.3)
        for j in range(3):
            m.ball([x, y + 8 * j, z], [3, 4, 3], cream if j % 2 else rose, n=14, m=8)
        u, v = surface(64, 14)
        b = tau * u
        r = (3.1 + 3.8 * v**2) * (1 + 0.12 * cos(14 * b))
        m.grid(
            vec(x + sin(b) * r, y - 5 - 32 * v + v**6 * cos(7 * b), z + cos(b) * r),
            mix(plum, rose, 0.38 + 0.18 * cos(14 * b) + 0.30 * v),
        )
        m.ball([x, y - 5, z], [4.6, 3, 4.6], gold)
    m.finish()


def bag(a):
    m = Cloth(a, "Kinchaku", 0)
    u, v = surface(120, 48)
    b = (u - 0.5) * tau
    r, y = profile(
        v,
        [
            (0, 0, -264),
            (0.09, 64, -260),
            (0.16, 76, -249),
            (0.31, 80, -222),
            (0.65, 69, -163),
            (0.77, 46, -144),
            (0.83, 41, -136),
            (0.95, 54, -118),
            (1, 50, -114),
        ],
    )
    f = (2 + 5 * v) * sin(15 * b + v * 2) * v
    p = vec(
        (r + f) * signed(sin(b), 0.83),
        y + v**6 * 5 * sin(b * 15),
        (r + f) * 0.69 * signed(cos(b), 0.85),
    )
    m.grid(
        p,
        mix(
            cream,
            col("a75151"),
            0.06
            + 0.26 * (1 - v) ** 3
            + 0.19 * sin(15 * b + v * 2) * v
            + 0.08 * sin(b) ** 2,
        ),
    )
    m.grid(mix(p[-1:], vec(0, -151, 0), v), mix(rose, plum, v))
    for j in [0, 1]:
        d = j * 2 - 1
        m.line(
            [
                (-43, -133, 0),
                (-53, -84, d * 9),
                (-28, -7, d * 4),
                (0, 0, 0),
                (28, -7, d * 4),
                (53, -84, d * 9),
                (43, -133, 0),
            ],
            lambda b, t: mix(gold, plum, 0.57 + 0.42 * cos(b * 2 + 120 * t)),
            3.3,
            n=84,
        )
        m.line(
            lambda t: vec(47 * sin(t * tau), -137 + d * 2, 32 * cos(t * tau)),
            plum,
            2.5,
            n=80,
        )
        m.ball([d * 47, -135, 0], [7, 6, 6], gold)
    m.line(
        lambda t: vec(
            75 * signed(sin(t * tau), 0.83), -250, 51 * signed(cos(t * tau), 0.85)
        ),
        navy,
        3,
        n=80,
    )
    textile(m, [(u, 0.11 + 0.34 * v)], "UmeMatsu")
    # Unskinned prop. The midpoint of the two handles is (0,0,0).
    node = a.doc["nodes"][-1]
    del node["skin"]
    node["translation"] = [-0.626, 1.29, 0]
    pr = a.doc["meshes"][-1]["primitives"][0]
    for k in ["JOINTS_0", "WEIGHTS_0"]:
        del pr["attributes"][k]
