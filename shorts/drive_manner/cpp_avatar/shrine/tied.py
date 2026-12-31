"""Fine fringe, swept crown and a tied ponytail. Coordinates here are mm."""

import bezier
import numpy as np
from numpy import cos, pi, sin

from fabric import Cloth, col, mix, norm, smooth, spline, surface, tau, vec


class Hair:
    def __init__(self, a, name):
        self.a, self.name = a, name
        self.parts = []
        self.count = 0

    def append(self, p, n, uv, f):
        self.parts.append((p, n, uv, f + self.count))
        self.count += len(p)

    def ribbon(self, pts, normal, width, lift=1.2, taper=0.74):
        # Flattened, convex cross section, with the V direction along the shaft.
        t = np.linspace(0, 1, len(pts))
        along = norm(np.gradient(pts, axis=0))
        side = norm(np.cross(along, normal))
        up = norm(np.cross(side, along))
        u, v = surface(6, len(pts) - 1)
        w = np.broadcast_to(width, t.shape) * (1 - smooth(taper, 1, t) * 0.996)
        k = 2 * u - 1
        p = (
            pts[:, None]
            + side[:, None] * (0.5 * k * w[:, None])[..., None]
            + up[:, None]
            * ((1 - k * k) * lift * np.minimum(w[:, None] / 4, 1))[..., None]
        )
        self.grid(p, norm(up[:, None] + 0.48 * k[..., None] * side[:, None]), u, v)

    def grid(self, p, n, u, v):
        h, w = u.shape
        i = np.arange(h * w).reshape(h, w)[:-1, :-1, None]
        f = (i + [0, 1, w, w, 1, w + 1]).reshape(-1, 3)
        p = p.reshape(-1, 3)
        n = n.reshape(-1, 3)
        if (
            np.sum(
                np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]) * n[f[:, 0]]
            )
            < 0
        ):
            f = f[:, ::-1]
        self.append(p * 0.001, n, vec(u, v).reshape(-1, 2), f)

    def finish(self, mat=24):
        a = self.a
        p, n, uv, f = [np.concatenate(v) for v in zip(*self.parts)]
        assert self.count < 65536
        if self.name == "Forelocks":
            # Match the root end of the fringe UVs across the crown.
            uv[:, 1] = uv[:, 1] * 0.31
        c = np.tile([242, 38, 128, 255], (len(n), 1))
        c[:, 0] = 214 + 40 * smooth(0, 0.47, uv[:, 1])
        ids = np.tile([5, 0, 0, 0], (len(n), 1))
        attr = {
            "POSITION": a.attribute(p, position=True),
            "NORMAL": a.attribute(n),
            "TEXCOORD_0": a.attribute(uv),
            "COLOR_0": a.attribute(c, 5121, normalized=True),
            "JOINTS_0": a.attribute(ids, 5121),
            "WEIGHTS_0": a.attribute(ids == 5),
        }
        pr = {
            "attributes": attr,
            "indices": a.attribute(f.reshape(-1, 1), 5123),
            "material": mat,
        }
        i = a.add({"name": self.name, "primitives": [pr]})
        a.vrm["firstPerson"]["meshAnnotations"].append(
            {"node": i, "type": "thirdPersonOnly"}
        )


def bangs(a):
    h = Hair(a, "Fringe")
    base = bezier.surface(a.fringe)

    def R(b, y):
        return base(b, y) - 0.004 * smooth(1.585, 1.52, y)

    if a.a:
        locks = []
        for k, x in enumerate(
            [
                -77,
                -70,
                -63,
                -55,
                -46,
                -36,
                -26,
                -17,
                -7,
                3,
                12,
                22,
                33,
                43,
                53,
                62,
                70,
                76,
            ]
        ):
            y = 1518 - 19 * smooth(48, 78, abs(x)) + 2.6 * sin(k * 4.1)
            locks.append(
                (
                    x * 0.46,
                    x * 0.86,
                    x * 0.98 - 3,
                    x,
                    y,
                    16.5 + 2 * sin(k),
                    0.9 + 0.85 * cos(k * 4),
                )
            )
    else:
        # Part above the viewer's left eye. Sweep the long section to screen right.
        locks = [
            (-24, -28, -20, 3, 1535, 17, 1),
            (-21, -23, -6, 16, 1530, 19, 1.2),
            (-18, -17, 0, 29, 1524, 21, 1.8),
            (-15, -13, 12, 39, 1518, 21, 1),
            (-10, 0, 26, 50, 1513, 22, 2),
            (-5, 15, 40, 60, 1506, 21, 1),
            (1, 25, 49, 67, 1497, 21, 1.6),
            (9, 35, 59, 74, 1488, 20, 1.3),
            (18, 46, 67, 79, 1485, 22, 0.5),
            (30, 56, 74, 81, 1482, 19, 1.1),
            (-26, -28, -34, -46, 1532, 16, 1),
            (-28, -33, -45, -56, 1518, 18, 1.6),
            (-30, -42, -56, -65, 1504, 21, 1),
            (-34, -52, -65, -72, 1493, 20, 1.6),
            (-41, -60, -74, -79, 1482, 20, 1),
        ]
    for k, L in enumerate(locks):
        *xs, y, w, l = L
        for j, b in enumerate(
            bezier.split((*[x * 0.001 for x in xs], y * 0.001, w, l), k)
        ):
            h.append(*bezier.lock(R, *b, leaf=3.6 if j else 2.7))
        h.append(
            *bezier.lock(
                R,
                *[x * 0.001 for x in xs[:3]],
                (xs[-1] + 2) * 0.001,
                (y - 4) * 0.001,
                1.15,
                l + 0.9
            )
        )
    for s in [-1, 1]:
        # Side layers connect the broad swept fringe to the temple locks.
        for j in range(13):
            t = np.linspace(0, 1, 44)
            b = j / 12
            p = spline(
                [
                    (29 + 14 * b, 1630, 58 - 17 * b),
                    (55 + 11 * b, 1601, 70 - 28 * b),
                    (71 + 13 * b, 1560, 71 - 38 * b),
                    (77 + 9 * b, 1527, 58 - 43 * b),
                    (75 + 4 * b, 1486 + 9 * sin(j), 42 - 33 * b),
                ],
                t,
            )
            p[:, 0] *= s
            h.ribbon(p, vec(s, 0.1, 0.79 - b * 0.57), 10 + 2 * sin(j), 1.2, 0.639)
        for j in range(8):
            t = np.linspace(0, 1, 40)
            b = j / 7
            p = spline(
                [
                    (47, 1614, 47),
                    (73, 1568, 60 - 22 * b),
                    (78, 1516, 50 - 37 * b),
                    (71 + 3 * b, 1468, 43 - 39 * b),
                    (61 + 5 * b, 1414 + 19 * b + (9 if a.a else 23), 32 - 24 * b),
                    (
                        54 + 14 * b,
                        1396 + 18 * b + 14 * sin(j * 5) + (0 if a.a else 20),
                        34 - 26 * b,
                    ),
                ],
                t,
            )
            p[:, 0] *= s
            h.ribbon(
                p,
                vec(s, 0, 0.56 - b * 0.4),
                (11 + 2 * cos(j)) * (1 - 0.28 * t),
                1.2,
                0.63,
            )
    h.finish()


def hair(a):
    bangs(a)
    tie = 1446 if a.a else 1484

    # Elliptical sections around a path going back from the forehead into the tie.
    def cap(theta, t):
        x, top, bottom, z, slant = spline(
            [
                (70, 1574, 1440, 31, 72),
                (82, 1604, 1427, 26, 69),
                (87, 1640, 1425, 5, 58),
                (91, 1659, 1428, -21, 26),
                (86, 1651, 1434, -58, -5),
                (72, 1621, 1440, -89, -8),
                (49, 1574, 1442, -112, -6),
                (30, tie + 45, tie - 2, -125, -4),
                (19, tie + 5, tie - 13, -143, 0),
            ],
            t,
        ).transpose(*([t.ndim] + list(range(t.ndim))))
        k = cos(theta)
        return vec(
            sin(theta) * x,
            (top + bottom) * 0.5 + (top - bottom) * 0.5 * k,
            z + slant * k,
        )

    def normal(b, t):
        return norm(
            np.cross(
                cap(b + 0.001, t) - cap(b - 0.001, t),
                cap(b, t + 0.001) - cap(b, t - 0.001),
            )
        )

    h = Hair(a, "HairInner")
    u, t = surface(112, 62)
    b = u * tau
    h.grid(cap(b, t), normal(b, t), u, t)
    h.finish(25)
    crown = Hair(a, "Crown")
    rng = np.random.default_rng(865 + int(a.a))
    for j in range(116):
        t = np.linspace(0, 1, 54)
        b = (
            j * tau / 116
            + 0.074 * sin(5 * t + j * tau / 116)
            + 0.024 * sin(j) * sin(pi * t)
        )
        n = normal(b, t)
        p = (
            cap(b, t)
            + n * (rng.uniform(0.25, 2.0) - 6 * (1 - smooth(0, 0.30, t)))[:, None]
        )
        w = rng.uniform(6, 11) * (1 - 0.69 * smooth(0.47, 1, t))
        crown.ribbon(p, n, w, 1.2, 0.91)
    crown.finish()
    # Flow from the crown down to the brow without a visible horizontal joint.
    bridge = Hair(a, "Forelocks")
    for j in range(49):
        t = np.linspace(0, 1, 41)
        b = (j - 24) / 24
        x = 68 * b
        shift = 0 if a.a else -12 * (1 - b * b)
        jitter = rng.uniform(-4, 4)
        p = spline(
            [
                (x * 0.12 + shift, 1655, -15),
                (x * 0.38 + shift, 1659 - 4 * b * b, 23),
                (x * 0.61 + shift, 1642 - 8 * b * b, 63 - 10 * b * b),
                (x * 0.82 + shift * 0.75, 1618 - 6 * b * b, 91 - 19 * b * b),
                (x * 0.95 + shift * 0.4, 1585 + jitter, 112 - 31 * b * b),
                (x, 1554 + 3 * jitter, 115 - 40 * b * b),
            ],
            t,
        )
        n = norm(vec(p[:, 0] * 1.26, p[:, 1] - 1546, p[:, 2]))
        p += n * (rng.uniform(0, 2) - 6 * (1 - smooth(0, 0.32, t)))[:, None]
        bridge.ribbon(
            p, n, rng.uniform(6, 10) * (0.5 + 0.5 * smooth(0.05, 0.48, t)), 1.1, 0.64
        )
    bridge.finish()

    tail = Hair(a, "Lengths")
    for j in range(110):
        t = np.linspace(0, 1, 60)
        b = tau * j / 110 + 0.26 * sin(5 * t + j * 0.045) + t * 0.23
        length = (526 if a.a else 484) + rng.uniform(-60, 38) + 14 * sin(5 * b)
        f = rng.uniform(0.57, 1.04)
        w = 17 + smooth(0.10, 0.37, t) * (32 if a.a else 26) + 6 * sin(4 * t)
        d = 15 + smooth(0.11, 0.37, t) * 9
        taper = 1 - 0.30 * smooth(0.62, 1, t)
        p = vec(
            9 * sin(7 * t) * t + sin(b) * w * f * taper,
            tie + 9 - t * length,
            -128
            - 43 * smooth(-0.05, 0.26, t)
            - 15 * t
            - 6 * sin(9 * t)
            + cos(b) * d * f * taper,
        )
        # Cinch the lengths to the axis inside the paper, then release the tips.
        r = (tie + 3 - p[:, 1]) / 79
        tight = 1 - smooth(0.94, 1.55, r)
        p[:, 0] = p[:, 0] * (1 - tight) + tight * 16 * sin(b) * f
        p[:, 2] = p[:, 2] * (1 - tight) + tight * (-139 - 32 * r + 15 * cos(b) * f)
        n = norm(vec(sin(b), 0, cos(b) * 1.35))
        tail.ribbon(
            p,
            n,
            rng.uniform(6, 13) * (0.42 + 0.58 * smooth(0.08, 0.24, t)),
            1.35,
            rng.uniform(0.58, 0.88),
        )
    tail.finish()
    paper(a, tie)


def paper(a, y):
    m = Cloth(a, "Danshi", 5, True)

    def wrap(b, t):
        r = 26 + 10 * t**4 + 2 * cos(6 * b)
        return vec(
            sin(b) * r,
            y + 3 - 79 * t + 6 * cos(b) - 6 * sin(5 * b) * t**8,
            -139 - 32 * t + r * cos(b),
        )

    u, t = surface(88, 24)
    m.grid(
        wrap(tau * u, t),
        mix(col("fffefa"), col("a1acc5"), 0.22 + 0.20 * cos(6 * tau * u)),
    )
    red = col("cb1f34")
    for k in (0, 0.27, 0.35, 1):
        m.line(
            lambda t, k=k: wrap(tau * t, k),
            red if 0 < k < 1 else col("aca1aa"),
            2 if 0 < k < 1 else 0.85,
            n=80,
        )
    for s in (-1, 1):
        u, t = surface(10, 24)
        m.grid(
            vec(
                s * (16 + 29 * t + 18 * (u - 0.5)),
                y - 19 - 112 * t + 11 * u,
                -169 - 44 * t + 4 * cos(pi * u),
            ),
            mix(col("fffdfa"), col("afbacd"), 0.09 + 0.33 * u),
        )
        m.line(
            [
                (0, y - 26, -178),
                (s * 19, y - 15, -180),
                (s * 29, y - 20, -179),
                (s * 17, y - 27, -180),
                (0, y - 26, -179),
                (s * 11, y - 52, -204),
                (s * 22, y - 94, -215),
            ],
            red,
            2.1,
            n=54,
        )
    m.ball([0, y - 25, -180], [5, 5, 4], red)
    m.finish()
