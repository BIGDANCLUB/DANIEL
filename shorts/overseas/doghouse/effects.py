"""World-space props for the paired demonstrations."""

from math import sin, cos, pi
import numpy as np
from look import vec, rx, ry, rz
from acting import mix, ease, between
from yard import bowl

BOWL = vec(0.324, -1.925, 0)
TUBE = np.array(
    [
        BOWL + [0.104, 0.04, 0.016],
        BOWL + [0.182, 0.07, 0.018],
        BOWL + [0.315, 0.104, 0.019],
        BOWL + [0.46, 0.136, 0.019],
        BOWL + [0.674, 0.167, 0.019],
        BOWL + [0.846, 0.238, 0.019],
        BOWL + [0.976, 0.442, 0.019],
        BOWL + [1.32, 1.09, 0.019],
        BOWL + [1.78, 2.42, 0.019],
        BOWL + [1.99, 4.82, 0.019],
    ]
)


def color(a, b, k):
    return bytes(mix(vec(*a), vec(*b), k).astype("uint8")).hex()


def props(sc, t, c, p, head, rig):
    water = sc.mat("6bd7ff", "3877c3", 0.35, 90, lit=0.57)
    white = sc.mat("f8fdff", "add4f6", 0.28, 91, lit=0.71)
    gleam = sc.mat("ffffff", width=0, lit=1, cast=False)
    F = c.floor
    if t < 6 or (t >= 158.95 and not 166 <= t < 170):
        return

    def droplet(q, r):
        sc.oval(q, (r, r, r * 1.26), water, n=12)
        sc.oval(
            q + [-r * 0.32, -r * 0.88, r * 0.44],
            (r * 0.27, r * 0.16, r * 0.35),
            gleam,
            n=8,
        )

    def splat(q, k):
        if not 0 < k < 1:
            return
        for j in range(7):
            sc.oval(
                q
                + [
                    0.145 * cos(j * 2.4) * k,
                    0.145 * sin(j * 2.4) * k,
                    0.096 * sin(pi * k) - 0.07 * k * k,
                ],
                (0.014, 0.011, 0.019),
                water,
                n=8,
            )

    if 8 <= t < 11.39 or 166 <= t < 168:
        k = ease(t, 8.13, 9.48)
        if k > 0.005:
            center = p + [0.261, 0.621, F + 0.011 * k]
            fabric = sc.mat("f56971", width=0.69, group=85, lit=0.64)
            sc.box(center, (0.774 * k, 0.901 * k, 0.023 * k), fabric)
            for side in (-1, 1):
                for inset in (0, 0.032):
                    sc.box(
                        center + [(0.353 - inset) * side * k, 0, 0.012 * k],
                        (0.012 * k, 0.897 * k, 0.004 * k),
                        white,
                    )
                    sc.box(
                        center + [0, (0.416 - inset) * side * k, 0.012 * k],
                        (0.775 * k, 0.017 * k, 0.004 * k),
                        white,
                    )
        if t >= 166 and rig:
            r, pos, yaw, _ = rig
            for j in range(21):
                point = pos + rz(yaw) @ (
                    (r.head if j < 7 else r.shoulder)
                    + [
                        0.073 * sin(j * 2),
                        0.043 * cos(j) if j < 7 else 0.14 * cos(j) - 0.12,
                        0.102 if j < 7 else 0.114,
                    ]
                )
                sc.oval(point, (0.044, 0.039, 0.028), white, n=10)
    if 168 <= t < 170 or 95.19 < t < 98.73 or 98.73 <= t < 102.05:
        # Use the same narrow gust twice, showing how far the snow travels.
        sheltered = 95.19 < t < 98.73
        for j in range(39):
            u = ((t * 1.14) + 0.131 * j) % 1
            y = -0.56 + u * (1.62 if sheltered else 1.17)
            if 98.73 <= t < 102.05 and y > 0 and (c.flap[0] < 0.27 or j % 3):
                continue
            q = p + [
                c.entry + 0.151 * sin(j * 4 + u * 2),
                y,
                0.264 + 0.109 * sin(3 * j + u * 8),
            ]
            sc.oval(q, (0.017, 0.025, 0.016), white, n=8)
    if 11.39 < t < 23.21:
        k = between(t, 11.42, 21.26, 1.48)
        wet = sc.mat("6a4246", "452e3c", 0.23, 81, lit=0.44)
        sc.oval(p + [0, 0.2, 0.001], (0.92, 0.49, 0.008), water, n=24)
        if k > 0:
            for i in range(9):
                q = p + [-0.28 + 0.077 * i, 0.145 + 0.041 * sin(i * 3), F + 0.002]
                sc.oval(
                    q, (0.132 * k, (0.144 + 0.071 * sin(i * 4)) * k, 0.002), wet, n=16
                )
                sc.oval(q + [0, -0.05, 0.003], (0.057 * k, 0.006, 0.001), water, n=10)
            for j in range(3):
                q = p + [0.05 + 0.115 * j, -0.016, c.lift + 0.031]
                sc.box(q, (0.119 * k, 0.009, 0.057 * k), wet)
        rot = between(t, 14, 16.8, 0.66)
        if rot > 0:
            for j in range(19):
                q = p + [0.026 + j * 0.019, -0.028, c.lift + 0.039 + 0.012 * sin(j * 5)]
                sc.box(
                    q,
                    (0.028 * rot, 0.013, 0.019 * rot * (1 + j % 3)),
                    sc.mat("482320", "301825", 0.35, 86, lit=0.4),
                    ry(0.46 * sin(j)),
                )
            for j in range(3):
                q = p + [0.215 + j * 0.081, -0.018, c.lift + 0.047]
                sc.line([q, q + [0.014, 0, -0.022], q + [0.048, 0, -0.036]], 0.003, wet)
        if 18.84 < t < 21:
            for i in range(14):
                q = p + [
                    -0.4 + 1.55 * ((t * 1.13 + i * 0.31) % 1),
                    -0.048 - 0.062 * sin(i),
                    0.015,
                ]
                sc.oval(q, (0.064, 0.011, 0.003), gleam, n=8)
    if 23.22 < t < 31.64:
        k = between(t, 23.23, 29.72, 1.24)
        if k > 0 and not c.section:
            y = 0.61 + 0.606 * ease(t, 27.94, 29.7)
            q = p + [0, y, c.top + 0.096 - c.pitch * y]
            sc.oval(q, (0.62 * k, 0.45 * k, 0.018), water, rx(-c.pitch), n=42)
            for j in range(4):
                sc.oval(
                    q + [0.43 * k * cos(4 * j), 0.214 * k * sin(4 * j), 0.016],
                    (0.132 * k, 0.024 * k, 0.003),
                    gleam,
                    n=10,
                )
        if 25.39 < t < 27.78 and head is not None:
            q = head + [0, -0.02, 0.115]
            u = ease(t, 26.13, 27.01)
            if t < 27.01:
                droplet(q + [0, 0, (c.top - q[2] - 0.014) * (1 - u * u)], 0.032)
            splat(q, (t - 27.01) / 0.36)
        if 28.44 < t:
            for j in range(47):
                u = (t * 1.05 + j * 0.379) % 1
                y = 0.105 + 1.663 * u
                a = max(0, y - 1.266)
                q = p + [
                    0.68 * sin(j * 12),
                    y,
                    c.top + 0.097 - y * c.pitch - 3.93 * a * a,
                ]
                sc.oval(
                    q,
                    (0.024, 0.127, 0.016),
                    water,
                    rx(-c.pitch - 1.33 * ease(a, 0, 0.13)),
                    n=8,
                )
            if 29.07 < t < 31.42:
                for i in range(3):
                    y = 1.286
                    q = p + [-0.662 + i * 0.542, y, c.top + 0.077 - y * c.pitch]
                    for j in range(8):
                        v = (t * 1.94 + j * 0.125 + 0.07 * i) % 1
                        pos = q + [0, 0.209 * v, -0.786 * v * v]
                        sc.oval(
                            pos, (0.025, 0.035, 0.036 + 0.044 * v), water, rx(0.4), n=8
                        )
    if 49.0 <= t < 56.25:
        k = 1 - ease(t, 55.34, 56.23)
        wet = ease(t, 49.74, 51.46)
        icy = ease(t, 52.06, 52.94)
        q = p + [0.261 + 0.92 * (1 - k), 0.621, F + 0.011 + 0.24 * (1 - k)]
        tone = (
            color((245, 105, 113), (97, 37, 86), wet)
            if icy == 0
            else color((97, 37, 86), (109, 197, 248), icy)
        )
        fabric = sc.mat(tone, width=0.69, group=85, lit=0.64)
        sc.box(q, (0.774, 0.901, 0.023), fabric)
        for j in [-1, 1]:
            for i in [0, 1]:
                sc.box(
                    q + [j * (0.353 - 0.031 * i), 0, 0.012],
                    (0.013, 0.897, 0.004),
                    white,
                )
                sc.box(
                    q + [0, j * (0.416 - 0.032 * i), 0.012],
                    (0.775, 0.017, 0.004),
                    white,
                )
        for j in range(14):
            u = ease(t, 49.36 + 0.094 * j, 50.07 + 0.094 * j)
            if u < 1:
                loc = mix(
                    p + [-0.326 + 0.054 * sin(j), 0.655 + 0.15 * cos(j * 3), 0.48],
                    q + [0.252 * sin(j * 3), 0.315 * cos(3 * j), 0.026],
                    u,
                )
                sc.oval(loc, (0.042, 0.031, 0.029), white, n=10)
            if u > 0:
                loc = q + [0.241 * sin(j * 2.1), 0.304 * cos(3 * j), 0.014]
                sc.oval(
                    loc,
                    (0.095 * u, 0.067 * u, 0.006),
                    white if icy > 0.5 else water,
                    n=12,
                )
        if icy > 0.2:
            for j in range(4):
                loc = q + [0.28 * sin(3 * j), -0.32 + 0.187 * j, 0.022]
                sc.line(
                    [
                        loc + [-0.109, 0, 0],
                        loc + [0, 0.058, 0],
                        loc + [0.011, 0.023, 0],
                        loc + [0.083, 0.112, 0],
                    ],
                    0.005,
                    gleam,
                )
    if 56.28 < t < 63.37 or 134.9 < t < 136.77:
        for i in range(129):
            if t < 63:
                a = 56.28 + i * 0.0079
                u = 1 - ease(t, a, a + 0.54)
                x, y = 0.52 * sin(i), 0.621 + 0.434 * cos(2.7 * i)
                if t > 58.34:
                    u = between(t, 58.34, 60.83, 0.47) * (
                        0.16 * max(0, sin(12 * t + i * 5.88)) ** 2
                    )
                    x, y = 0.32 * cos(i * 1.63), 0.477 + 0.24 * sin(2.71 * i)
            else:
                x, y = -0.27 + 0.273 * cos(i), 0.55 + 0.36 * sin(i)
                a = 134.91 + i * 0.003
                u = (
                    ease(t, a, a + 0.52)
                    if t < 135.84
                    else 1 - ease(t, a + 0.93, a + 1.43)
                )
                if t < 135.84:
                    x -= 1.11 * u * u
            if 0.001 < u < 0.998:
                sc.box(
                    p + [x, y, c.bed + 0.013 + 1.25 * u],
                    (0.143, 0.014, 0.006),
                    sc.mat(
                        "c3965a" if t > 130 and t < 135.84 else "ffdb65",
                        width=0.23,
                        lit=0.42,
                    ),
                    rz(i + 6 * u) @ rx(4 * u),
                )
    if 60.89 < t < 63.38:
        k = ease(t, 60.89, 61.62)
        for i in range(58):
            sc.box(
                p
                + [
                    0.279 * cos(i),
                    0.635 + 0.245 * sin(i),
                    c.bed + k * (0.048 + 0.032 * sin(7 * i)),
                ],
                (0.128, 0.017, 0.011),
                sc.mat("ffdd86", width=0.24, lit=0.61),
                rz(i + 1.4) @ rx(0.3 * cos(i)),
            )
    if 63.59 < t < 67.21 or 68.12 < t < 69.96 or 72.48 < t < 75.39:
        for j in range(73):
            if t < 67.21:
                a = 63.79 + j * 0.018
                k = ease(t, a, a + 0.43)
                if t < a:
                    continue
                y = -0.057 - (0.066 + 0.82 * j / 73) * k
                q = p + [
                    0.187 * cos(7 * j) + 0.025 * k,
                    y,
                    0.195 * (1 - k) + 0.133 * sin(pi * k) + 0.014,
                ]
                if k == 1:
                    q[2] = 0.011 + 0.141 * max(0, 1 + y / 0.4)
                q[0] += 0.197 * sin(2.88 * j) * k
                if t < a + 0.18 and rig:
                    r, pos, ang, _ = rig
                    q = mix(
                        pos
                        + rz(ang) @ vec(0.086 * cos(j), -0.086, 0.066 + 0.034 * sin(j)),
                        q,
                        ease(t, a, a + 0.18),
                    )
            elif t < 70:
                k = ease(t, 68.21 + 0.008 * j, 68.98 + 0.008 * j)
                q = p + [
                    0.174 * cos(j * 7),
                    0.079 + 0.27 * (1 - k),
                    c.bed + 0.009 + 0.015 * sin(j) * sin(j),
                ]
            else:
                k = (t * 1.35 + j * 0.19) % 1
                q = p + [
                    0.188 * sin(j),
                    0.016 + 0.581 * k,
                    c.bed + 0.26 * sin(k * pi) * abs(sin(j)),
                ]
            sc.box(
                q,
                (0.127, 0.016, 0.008),
                sc.mat("ffb312", "b16a23", 0.51, 94, lit=0.69),
                rz(j + 5 * k) @ rx(0.21 * sin(j)),
            )
    if 106.92 < t < 109.61:
        for i in range(26):
            k = (t * 1.32 + 0.137 * i) % 1
            sc.oval(
                p
                + [
                    c.entry + 0.174 * sin(i),
                    -0.092 - 0.36 * (1 - k),
                    0.193 + 0.58 * (1 - k),
                ],
                (0.021, 0.019, 0.018),
                white,
                n=8,
            )
            sc.oval(
                p + [c.entry + 0.164 * sin(3 * i), -0.053, 0.134],
                (0.064, 0.047, 0.049),
                white,
                n=10,
            )
    if 119 < t < 129.6:
        k = between(t, 119.46, 128.21, 1.7)
        if k > 0:
            for i in range(25):
                q = p + [
                    -0.54 + 0.641 * (i * 0.318 % 1),
                    1.134,
                    0.301 + 0.421 * (i * 0.213 % 1) - 0.051 * k,
                ]
                droplet(q, 0.021 * k)
            for i in range(7):
                droplet(p + [-0.555 + 0.097 * i, 1.127, 0.779], 0.019 * k)
        if 121.6 < t < 122.82 and head is not None:
            nose = head + rz(rig[2]) @ rig[0].axes[-1] @ vec(0, 0.164, -0.006)
            if t < 122.4:
                droplet(
                    nose + [0, 0, 0.399 * (1 - ease(t, 121.63, 122.41) ** 2)], 0.026
                )
            splat(nose, (t - 122.4) / 0.28)
        if 122.62 < t < 128.01:
            for j in range(21):
                u = ease(t, 122.62 + 0.018 * j, 123.07 + 0.019 * j) * (
                    1 - ease(t, 126.8, 128.01)
                )
                if u > 0:
                    sc.oval(
                        p + [-0.538 + 0.076 * sin(7 * j), 1.131, 0.41 + 0.078 * cos(j)],
                        (0.021 * u, 0.006, 0.022 * u),
                        sc.mat("24322b", "161e22", 0.27, 93, lit=0.8),
                        n=10,
                    )
    if 129.83 < t < 132.88:
        # The soiled patch at the far end remains well beyond the fingertips.
        for j in range(25):
            sc.oval(
                p + [-0.15 + 0.204 * sin(9 * j), 0.941 + 0.116 * cos(j), c.bed + 0.004],
                (0.072, 0.027, 0.007),
                sc.mat("996346", "714331", 0.25),
                rz(j * 4),
                n=8,
            )
        k = between(t, 129.83, 132.88, 0.59)
        x = -0.048 - 0.029 * sin(t * 7) * k
        q = p + [x, -0.424 + (0.773 + 0.044 * sin(8 * t)) * k, 0.356]
        rubber = sc.mat("38bfbb", "157e89", 0.73, 94, lit=0.54)
        cuff = sc.mat("eed7aa", "c3986d", 0.51)
        sc.cylinder(
            p + [0.011, -1.72, 0.336],
            q + [0.052, -0.157, 0],
            0.093,
            sc.mat("39689e", "25335f", 0.75),
        )
        sc.cylinder(q + [0.043, -0.189, 0], q + [0.036, -0.106, 0], 0.105, cuff)
        sc.oval(q + [0.022, -0.045, 0], (0.081, 0.129, 0.056), rubber, rz(0.33))
        for i in range(4):
            a = q + [0.034 * i - 0.052, 0.017, 0]
            b = a + [-0.024, 0.113 - 0.011 * abs(i - 1), 0]
            sc.cylinder(a, b, 0.021, rubber, n=8)
            sc.oval(b, (0.021, 0.021, 0.021), rubber, n=8)
        sc.oval(q + [-0.055, -0.042, 0.023], (0.027, 0.061, 0.028), rubber, rz(0.66))
    if 138.94 <= t < 148.87:
        metal = t < 142.99
        shift = (
            0.69 * ease(t, 142.62, 142.99)
            if metal
            else 0.69 * (1 - ease(t, 142.99, 143.63))
        )
        q = BOWL + [shift * 1.4, 0, 0]
        bowl(sc, q, 1.13, metal)
        ice = ease(t, 139.63, 140.37)
        if metal and ice > 0:
            sc.oval(q + [0, 0, 0.087], (0.102 * ice, 0.102 * ice, 0.005), white, n=32)
            for i in range(4):
                R = rz(i * 1.62)
                sc.line(
                    [
                        q + R @ vec(x, y, 0.092)
                        for x, y in [
                            (0, 0),
                            (0.036, 0.021),
                            (0.051, 0.013),
                            (0.078, 0.043),
                        ]
                    ],
                    0.002,
                    water,
                )
        if not metal:
            sc.box(
                q + [0, -0.128, 0.039],
                (0.051, 0.012, 0.024),
                sc.mat("273548", width=0.56),
            )
            sc.oval(
                q + [0, -0.137, 0.039], (0.014, 0.004, 0.007), sc.mat("ffcb41", lit=1)
            )
            if t >= 143.6:
                sc.line(TUBE[:4], 0.008, sc.mat("413444", width=0.46))
                u = ease(t, 143.83, 145.19)
                tube = sc.mat("ffa433", "ae5c2e", 0.67, 80, lit=0.37)
                for i, (a, b) in enumerate(zip(TUBE, TUBE[1:])):
                    k = min(1, u * (len(TUBE) - 1) - i)
                    if k < 0.001:
                        break
                    sc.cylinder(a, mix(a, b, k), 0.019, tube, n=10)
                    sc.oval(a, (0.021, 0.021, 0.021), tube, n=10)
                    v = (b - a) / np.linalg.norm(b - a)
                    for j in range(1, int(np.linalg.norm(b - a) * k / 0.062)):
                        loc = a + v * j * 0.062
                        sc.cylinder(
                            loc,
                            loc + v * 0.009,
                            0.021,
                            sc.mat("7a4940", width=0.29),
                            n=8,
                        )
        if 146.09 < t < 148.87:
            for j in range(2):
                a = np.arange(33) * pi / 16
                r = 0.093 * ((3 * t + 0.5 * j) % 1)
                sc.line(
                    BOWL + np.stack([r * np.cos(a), r * np.sin(a), a * 0 + 0.088], 1),
                    0.002,
                    gleam,
                )
