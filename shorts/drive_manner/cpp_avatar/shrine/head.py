# All surface callbacks are evaluated immediately in the current iteration.
# ruff: noqa: B023
from fabric import (
    Cloth,
    bell,
    col,
    cos,
    mix,
    np,
    pi,
    profile,
    signed,
    sin,
    smooth,
    spline,
    surface,
    tau,
    vec,
)
from model import array


def priest_details(actor):
    m = Cloth(actor, "SmileLines", 5, True)
    pr = actor.doc["meshes"][0]["primitives"][2]
    p = array(actor.doc, actor.buf, pr["attributes"]["POSITION"]) * 1000
    # Ray-cast to the existing cheek surface for the fine ink strokes.
    tri = p[array(actor.doc, actor.buf, pr["indices"]).reshape(-1, 3)]

    def fit(knots):
        x, y = spline(knots, np.linspace(0, 1, 32)).T
        a, b, c = tri.transpose(1, 0, 2)
        u, v = b - a, c - a
        d = u[:, 0] * v[:, 1] - v[:, 0] * u[:, 1]
        d[abs(d) < 1e-8] = np.nan
        dx, dy = x[:, None] - a[:, 0], y[:, None] - a[:, 1]
        j = (dx * v[:, 1] - dy * v[:, 0]) / d
        k = (dy * u[:, 0] - dx * u[:, 1]) / d
        z = np.where(
            (j >= 0) & (k >= 0) & (j + k <= 1),
            a[:, 2] + j * u[:, 2] + k * v[:, 2],
            -1000,
        ).max(1)
        assert z.min() > 0
        return vec(x, y, z + 0.61)

    for s in [-1, 1]:
        for pts, r in [
            ([(51, 1584), (56, 1582), (59, 1579)], 0.52),
            ([(49, 1581), (53, 1577), (54, 1575)], 0.46),
            ([(16, 1531), (22, 1525), (26, 1516), (28, 1508), (27, 1503)], 0.66),
            ([(19, 1509), (21, 1510), (22, 1511)], 0.44),
        ]:
            path = fit([[s * x, y] for x, y in pts])
            m.line(
                path,
                col("cc927c"),
                lambda t: r * (0.06 + sin(t * pi) ** 0.6),
                n=32,
                m=6,
            )
    m.finish()
    m = Cloth(actor, "Eboshi", 5, True)

    def cap(a, t):
        rx, rz, z = profile(
            t,
            [
                (0, 92, 109, -4),
                (0.16, 94, 110, -7),
                (0.37, 86, 105, -16),
                (0.53, 74, 98, -29),
                (0.77, 63, 83, -50),
                (0.90, 58, 73, -59),
                (0.95, 50, 61, -61),
                (0.98, 34, 46, -60),
                (1, 0.08, 0.08, -52),
            ],
        )
        y = (
            1637
            + 225 * t
            + (1 - t) * (20 * cos(a) - 5 * sin(a) ** 2)
            + 10 * t * cos(a) * smooth(1, 0.94, t)
        )
        return vec(rx * sin(a), y, z + rz * cos(a))

    a, t = surface(104, 60)
    a *= tau
    c = mix(
        col("100f1c"),
        col("464657"),
        0.21 + 0.36 * bell((sin(a) + 0.51) / 0.23) + 0.055 * cos(32 * a) + 0.14 * t,
    )
    m.grid(cap(a, t), c)
    m.grid(mix(cap(a, 0), vec(0, 1650, 0), t), col("141220"))
    m.grid(cap(a, t * 0.115) * [1.014, 1, 1.014], mix(col("151321"), col("373545"), t))
    for v in (0, 0.02, 0.109, 0.121):
        m.line(
            lambda t: cap(t * tau, v) * [1.015, 1, 1.015],
            col("080815") if v != 0.109 else col("565466"),
            1.7,
            n=90,
        )
    for angle in [0, pi, pi / 2, -pi / 2]:
        m.line(lambda t: cap(angle, t * 0.87 + 0.13), col("141422"), 1.35, n=44)
    m.finish()
    m = Cloth(actor, "Shaku", 32)
    a, t = surface(40, 54)
    a *= tau

    def wood(a, t):
        r = 19 + 10 * t
        return vec(
            -665 + r * signed(sin(a), 0.34),
            1339 + 6 * signed(cos(a), 0.34) + 17 * t * t,
            -135 + 391 * t + (10 * t**8 - 3 * (1 - t) ** 8) * cos(a) ** 2,
        )

    m.grid(
        wood(a, t),
        mix(
            col("ffe0a8"),
            col("ac713d"),
            0.12 + 0.1 * sin(38 * a + 5 * sin(3 * t)) + 0.46 * sin(a) ** 8,
        ),
    )
    for h in [0, 1]:
        m.grid(mix(wood(a, h), wood(0, h), t), col("daab70"))
    for angle in [1.55, 4.71]:
        m.line(lambda t: wood(angle, t), col("915530"), 1.1)
    m.finish()


def ponytail(actor):
    m = Cloth(actor, "Motodori", 5, True)
    black = col("191625" if actor.a else "211d29")
    glint = col("494453")
    shift = -21 if actor.a else 0
    drop = 0 if actor.a else 18

    def tail(a, t):
        w, d, z = profile(
            t,
            [
                (0, 44, 33, -95),
                (0.1, 26, 30, -132),
                (0.21, 22, 19, -153),
                (0.3, 39, 24, -171),
                (0.55, 55, 27, -182),
                (0.85, 58, 26, -191),
                (1, 45, 17, -208),
            ],
        )
        # Gather the roots just inside the top rim. Leave the exposed
        # lengths below the paper and the paper pattern untouched.
        gather = smooth(0.145, 0.077, t)
        w *= 1 - 0.23 * gather
        d *= 1 - 0.28 * gather
        z -= (8 if actor.a else 4) * gather
        x = 10 * sin(t * 4) + cos(a * 13) * 2
        return vec(
            x + (w + 2 * cos(17 * a)) * sin(a),
            1573
            - drop
            - t * (511 if actor.a else 438)
            + (13 * cos(9 * a) + 7 * sin(14 * a)) * t**9,
            z + shift + (d + 2 * cos(17 * a)) * cos(a),
        )

    a, t = surface(100, 64)
    a *= tau
    m.grid(
        tail(a, t),
        mix(
            black,
            glint,
            0.3
            + 0.11 * sin(17 * a)
            + 0.35 * bell((t - 0.45 - 0.06 * sin(a)) / 0.033)
            + 0.1 * sin(7 * a),
        ),
    )
    for j in range(18):
        m.line(lambda t: tail(j * tau / 18, 0.30 + 0.70 * t), black, 1.15, n=45)
    m.finish()
    m = Cloth(actor, "Danshi", 5, True)

    def paper(a, t):
        r = 38 + 11 * t**4 + 3 * cos(6 * a)
        return vec(
            6 + r * sin(a),
            1530 - drop - 79 * t + 8 * cos(a) - 6 * t**8 * sin(5 * a),
            shift - 130 - 38 * t + r * cos(a),
        )

    a, t = surface(72, 18)
    a *= tau
    m.grid(paper(a, t), mix(col("fffefa"), col("adb4cd"), 0.22 + 0.22 * cos(6 * a)))
    for v in (0, 0.33, 0.41, 1):
        m.line(
            lambda t: paper(t * tau, v),
            col("ba1729") if v in (0.33, 0.41) else col("88869a"),
            2.4 if v in (0.33, 0.41) else 1,
            n=72,
        )
    for s in [-1, 1]:
        u, t = surface(10, 16)
        m.grid(
            vec(
                7 + s * (18 + 32 * t + (u - 0.5) * 19),
                1503 - drop - 125 * t + 14 * u,
                -176 + shift - 37 * t + 5 * cos(pi * u),
            ),
            mix(col("fffdf8"), col("acb1c6"), 0.12 + 0.22 * u),
        )
    m.finish()
