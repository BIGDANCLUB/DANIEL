"""Swept crown, layered fringes and tapered ear locks for the two attendants."""

from fabric import Cloth, bell, col, cos, mix, np, pi, sin, smooth, spline, surface, vec


def hair(actor):
    a = actor.a
    dark = col("141320" if a else "1b1521")
    light = col("444358" if a else "504453")
    crown = Cloth(actor, "Crown", 5, True)

    # Polar cap. Below the ears the horizontal sections gather at the nape.
    def cap(angle, b, extra=0):
        y = 1612 + 98 * cos(b)
        n = smooth(1597, 1507, y)
        x = (85 + extra) * sin(b) * sin(angle) * (1 - 0.44 * n)
        z = -6 + (103 + extra) * sin(b) * cos(angle) - n * (80 if a else 65)
        return vec(x, y + extra * cos(b), z)

    u, t = surface(168, 64)
    angle = (2 * u - 1) * pi
    end = (
        1655
        - 81 * smooth(0.18, 1.55, abs(angle))
        - (29 if a else 44) * smooth(1.45, 2.45, abs(angle))
    )
    end += 7 * sin(4 * angle) * smooth(1.35, 0.5, abs(angle))
    if a:
        end -= 18 * smooth(1.3, 0.4, abs(angle))
        end += 10 * bell((abs(angle) - 1.36) / 0.165)
    b = np.arccos((end - 1612) / 98) * (0.001 + 0.999 * t)
    phase = angle * 34 + 2.5 * sin(b + angle * 2)
    c = (
        0.19
        + 0.13 * sin(b) ** 2
        + 0.06 * sin(phase)
        + 0.03 * cos(phase * 2)
        + 0.16 * bell((b - 1) / 0.24)
    )
    crown.grid(cap(angle, b), mix(dark, light, c))
    edge = cap(angle, b[-1])
    crown.grid(mix(edge, vec(0, 1592, -35), t), dark)
    # Fine low-relief ridges turn back from the temples.
    for s in (-1, 1):
        for j in range(16):
            u, t = surface(9, 40)
            start = 1.2 + 0.13 * j
            end = 1.66 + 0.64 * smooth(1, 2.36, start)
            b = 0.04 + t * (end - 0.04)
            angle = s * (
                start
                + 0.34 * t**3
                + 0.065 * sin(t * pi)
                + 0.094 * (2 * u - 1) * sin(pi * t) ** 0.54
            )
            depth = (1.1 + 1.9 * sin(pi * u)) * sin(pi * t) ** 0.5
            p = cap(angle, b, depth)
            c = (
                0.16
                + 0.12 * sin(pi * u)
                + 0.09 * cos(3 * j)
                + 0.08 * sin(7 * u + j)
                + 0.22 * bell((b - 0.99 + 0.035 * sin(8 * u + j)) / 0.146)
            )
            crown.grid(p, mix(dark, light, c))
    # The hair gathered above the paper covers the cut end of the tail.
    u, t = surface(108, 34)
    angle = u * 2 * pi
    drop = 0 if a else 18
    depth = 0 if a else 21
    x, y, z, w, r = spline(
        [
            (0, 1663, -55, 22, 13),
            (0, 1632, -72, 47, 30),
            (0, 1600 - drop, -91 + depth, 53, 39),
            (1, 1570 - drop, -111 + depth, 49, 42),
            (3, 1540 - drop, -146 + depth, 32, 30),
            (5, 1510 - drop, -157 + depth, 24, 21),
        ],
        t,
    ).transpose(2, 0, 1)
    ridge = sin(17 * angle + 1.7 * t)
    crown.grid(
        vec(x + (w + ridge) * sin(angle), y, z + (r + ridge) * cos(angle)),
        mix(
            dark,
            light,
            0.18
            + 0.074 * ridge
            + 0.045 * sin(angle * 8)
            + 0.12 * bell((t - 0.51) / 0.18),
        ),
    )
    crown.finish()

    m = Cloth(actor, "Fringe", 5, True)

    # The path is an azimuth over the head. Sweep the outer edge of the
    # ribbon a little further to avoid a row of identical pointed tips.
    def lock(j, angles, tip, width, slant, depth=6, thin=False):
        u, t = surface(6 if thin else 18, 42)
        q = 2 * u - 1
        end = np.arccos((tip - 1612) / 98)
        b = 0.065 + (end - 0.065) * t
        f = (1 - smooth(0.54 if thin else 0.62 + 0.115 * cos(j), 1, t) ** 2) ** (
            0.47 if thin else 0.35 + 0.094 * cos(j)
        )
        f *= 0.67 + 0.37 * sin(pi * t) + 0.15 * bell((t - 0.72) / 0.18)
        h = spline([[v] for v in angles], t)[..., 0]
        ang = h + width / 85 * (q * f + 0.27 * sin(pi * t) * slant)
        ang += 0.036 * sin(j * 11 + 1.2) * smooth(0.74, 1, t)
        ang += 0.031 * sin(3 * j) * sin(2 * pi * t)
        if not a and j < 8:
            ang += 0.15 * bell((t - 0.54) / 0.34)
        b += slant * q * 0.075 * f * t**3
        d = depth * sin(t * pi * 0.825) ** 0.9 + (1 - q * q) * 2.4 * f
        if a:
            ang -= 0.047 * sin(3.3 * j) * bell((t - 0.85) / 0.17)
            d -= 2.2 * smooth(0.76, 1, t)
        p = cap(ang, b, d)
        sheen = bell((b - 0.96 - 0.032 * cos(6 * ang) - 0.024 * sin(15 * u + j)) / 0.11)
        c = (
            0.24
            + 0.092 * sin(4 * j)
            + 0.13 * sin(pi * u)
            + 0.032 * cos(21 * u + j)
            + 0.055 * cos(6 * u + 1.1 * j)
        )
        c += (
            sheen * (0.24 + 0.084 * sin(14 * u + 2 * j))
            + 0.105 * bell((b - 1.2) / 0.45)
            + 0.095 * bell((b - 0.93 - 0.038 * sin(15 * u + j)) / 0.05)
        )
        c -= 0.086 * q**6 + 0.17 * t**10
        if thin:
            c *= 0.68
        m.grid(p, mix(dark, light, c))

    if a:
        # Irregular translucent-looking gaps between the short centre locks.
        paths = [
            ([-1.35, -1.26, -1.18, -1.12, -1.04], 1578, 16, -1),
            ([-1.22, -1.05, -0.95, -0.92, -0.99], 1595, 14, -1),
            ([-1, -0.91, -0.81, -0.73, -0.79], 1602, 12, -1),
            ([-0.92, -0.72, -0.63, -0.54, -0.61], 1604, 12, -1),
            ([-0.7, -0.54, -0.45, -0.38, -0.45], 1607, 9, -1),
            ([-0.47, -0.32, -0.25, -0.21, -0.27], 1603, 10, -1),
            ([-0.29, -0.15, -0.09, -0.065, -0.045], 1606, 7, -1),
            ([-0.14, 0.01, 0.048, 0.07, 0.13], 1603, 8, 1),
            ([0.14, 0.17, 0.21, 0.22, 0.24], 1607, 6, 1),
            ([0.3, 0.33, 0.37, 0.39, 0.44], 1605, 9, 1),
            ([0.58, 0.5, 0.53, 0.56, 0.54], 1608, 7, 1),
            ([0.71, 0.74, 0.72, 0.73, 0.68], 1603, 11, 1),
            ([0.92, 0.93, 0.89, 0.91, 0.86], 1597, 13, 1),
            ([1.13, 1.07, 1.11, 1.15, 1.07], 1577, 16, 1),
        ]
    else:
        paths = [
            ([-1.13, -1.19, -1.18, -1.17, -1.09], 1576, 18, -1),
            ([-0.71, -0.87, -0.96, -1.05, -1.12], 1582, 17, -1),
            ([-0.36, -0.57, -0.72, -0.88, -1.05], 1589, 15, -1),
            ([0.08, -0.23, -0.48, -0.74, -1.02], 1596, 17, -1),
            ([0.43, 0.08, -0.17, -0.36, -0.9], 1596, 17, -1),
            ([0.52, 0.31, 0.1, -0.14, -0.77], 1600, 17, -1),
            ([0.64, 0.45, 0.26, 0.02, -0.64], 1606, 16, -1),
            ([0.71, 0.57, 0.41, 0.16, -0.45], 1613, 13, -1),
            ([0.84, 0.62, 0.5, 0.56, 0.95], 1593, 16, 1),
            ([1.11, 0.93, 0.86, 0.94, 1.16], 1587, 17, 1),
            ([1.31, 1.19, 1.12, 1.16, 1.13], 1578, 15, 1),
        ]
    for j, (angles, tip, width, slant) in enumerate(paths):
        layer = (6 + 0.95 * sin(3 * j)) if a else (4 + min(j, 7) * 0.86)
        lock(j, angles, tip, width, slant, layer)
        lock(
            j,
            [v + slant * 0.066 for v in angles],
            tip - 4 - j % 4,
            1.2 + 0.55 * (j % 3),
            slant,
            layer + 1.8,
            True,
        )
    # Light flyaways arc above the part, then settle into the fringe.
    if a:
        lock(24, [-0.03, -0.012, 0.05, 0.04, 0.008], 1604, 6, -1, 6)
        lock(25, [0.32, 0.2, 0.12, 0.08, 0.09], 1608, 2, 1, 7, True)
        lock(21, [0.11, 0.12, 0.12, 0.145, 0.21], 1606, 4, 1, 6)
        lock(22, [-0.55, -0.38, -0.35, -0.34, -0.42], 1608, 4.2, -1, 6)
        lock(23, [0.45, 0.47, 0.51, 0.49, 0.46], 1610, 3.9, 1, 6)
        lock(18, [-0.52, -0.38, -0.21, -0.13, -0.2], 1601, 2, -1, 10, True)
        lock(17, [0.52, 0.4, 0.29, 0.31, 0.34], 1602, 2, 1, 9, True)
    else:
        lock(18, [0.69, 0.57, 0.48, 0.3, -0.2], 1621, 9, -1, 10)
        lock(19, [0.8, 0.61, 0.46, 0.47, 0.84], 1595, 5, 1, 10)
        lock(20, [0.73, 0.57, 0.45, 0.33, -0.31], 1615, 1.65, -1, 13, True)
        lock(21, [0.72, 0.6, 0.45, 0.21, -0.28], 1601, 3.9, -1, 12)
        lock(22, [0.8, 0.64, 0.48, 0.31, -0.19], 1606, 1.15, -1, 11, True)
    for s in (-1, 1):
        for j in range(3):
            knots = [
                (s * (-14 + 8 * j), 1704, 9),
                (s * (12 + j * 5), 1711 - j, 14 + j * 4),
                (s * (51 + j * 4), 1691 - 3 * j, 38),
                (s * (74 + j * 4), 1655 - 6 * j, 45 - j * 6),
                (s * (84 + j * 3), 1607 + j * 6, 31 - j * 5),
                (s * (73 + j), 1586 + j * 8, 22),
            ]
            m.line(
                knots,
                mix(dark, light, 0.32 + 0.09 * j),
                lambda t, j=j: (0.06 + 0.85 * sin(pi * t) ** 0.7) * (1 - 0.31 * j),
                m=5,
                n=44,
            )
    m.finish()
    m = Cloth(actor, "TempleLocks", 5, True)
    for s in (-1, 1):
        # Flattened sections with a gradual turn, fine wisp along each edge.
        locks = (
            [(-7, 0.95, 9), (-3.3, 3.45, 0), (2, 3.2, 7), (6, 1.25, 17), (9, 0.6, 14)]
            if a
            else [(-9, 1.1, 7), (-5, 4.4, 0), (2, 5.1, 5), (8, 2.6, 14), (12, 0.83, 20)]
        )
        for j, (offset, r, length) in enumerate(locks):
            tip = (1516 if a else 1489) + length + s * 2
            knots = [
                (52, 1672, 40),
                (67, 1640, 53),
                (71, 1605, 49),
                (71, 1574, 53),
                (71 if a else 73, 1556 if a else 1543, 54),
                (67 if a else 70, tip + 13, 54),
                (61 + 2 * sin(j * 4) if a else 60 + 2 * cos(j * 2), tip, 59),
            ]
            u, t = surface(16, 44)
            x, y, z = spline(knots, t).transpose(2, 0, 1)
            angle = u * 2 * pi
            f = (1 - t**4) ** 1.1
            w = offset * (0.86 + 0.22 * t) + r * cos(angle) * f
            c = (
                0.24
                + 0.117 * sin(angle)
                + 0.052 * cos(j * 4)
                + 0.23 * bell((y - 1593 - 4 * sin(angle * 3)) / 14)
                + 0.041 * cos(6 * angle)
            )
            p = vec(s * (x + w), y, z - 0.87 * w + 3.85 * sin(angle) * f)
            m.grid(p, mix(dark, light, c))
        # The narrow section in front of the ear curves into the cheek lock.
        for j in range(3):
            m.line(
                [
                    (s * 72, 1643, 30),
                    (s * (79 - j), 1619, 29 + j * 3),
                    (s * (78 - j), 1595, 28 + j * 4),
                    (s * (75 - j), 1574 + j * 4, 31 + j * 3),
                    (s * (69 - j), 1562 + j * 5, 34 + j * 5),
                ],
                mix(dark, light, 0.21 + 0.055 * j),
                lambda t: (0.05 + 4.5 * sin(pi * t) ** 0.65) * (1 - t**3),
                n=35,
                m=9,
            )
        for j in range(9):
            # Looped over the ear, gathered into the paper collar.
            knots = [
                (58, 1660 + 3 * j, 19 - 3 * j),
                (78 - 1.3 * j, 1620 + 4 * j, -8 - 4 * j),
                (74 - 1.72 * j, 1587 + 5 * j, -39 - 4 * j),
                (58 - 2 * j, 1556 + 6 * j, -74 - 3 * j),
                (24 - j, 1547 + 3 * j - (0 if a else 18), -132 - j + (0 if a else 21)),
                (5, 1512 - (0 if a else 18), -157 + (0 if a else 21)),
            ]
            u, t = surface(14, 34)
            x, y, z = spline(knots, t).transpose(2, 0, 1)
            angle = u * 2 * pi
            f = sin(pi * t) ** 0.5
            p = vec(
                s * (x + 5 * cos(angle) * f),
                y + 8 * sin(angle) * f,
                z - 5 * cos(angle) * f,
            )
            c = (
                0.21
                + 0.085 * sin(angle * 3)
                + 0.07 * cos(3 * j)
                + 0.135 * bell((t - 0.44) / 0.063)
            )
            m.grid(p, mix(dark, light, c))
    m.finish()
