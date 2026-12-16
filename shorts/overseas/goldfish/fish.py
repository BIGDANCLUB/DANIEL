"""Three goldfish. +Y points to the mouth. Angles are in radians, length is one unit."""

import studio
from birds import (
    Scene,
    Camera,
    at,
    globe,
    lattice,
    rz,
    rx,
    ry,
    unit,
    vec,
    ease,
    np,
    sin,
    cos,
    pi,
)
from look import ptr
from surface_check import LIB
import ctypes as ct

FISH_STYLE = "A"
STYLES = {
    "A": ("Marmalade", "ff9423", "f45a1c", "ff6430", "df3924", "ffcc51", "ffd165"),
    "B": ("Ribbon", "fffcf1", "e6c9ca", "ff5347", "cd3044", "fff3e1", "ff3e35"),
    "C": ("Inky", "414269", "282541", "373356", "241f40", "8981ad", "706498"),
}


def fish(
    s,
    t=0,
    style=FISH_STYLE,
    yaw=pi / 2,
    pitch=0,
    roll=0,
    mood="",
    fold=0,
    gape=0,
    beat=1,
):
    _, base, dark, fin, shade, tip, belly = STYLES[style]
    long = style == "B"
    moor = style == "C"
    R = rz(pi + yaw) @ rx(pitch) @ ry(roll)
    view = R.T @ vec(0, -1, 0)
    body = s.mat(
        base,
        dark,
        1.12,
        71,
        alt=belly,
        altshadow=("d1273a" if long else "ff9131" if not moor else "4d456c"),
    )
    wing = s.mat(
        fin,
        shade,
        1.0,
        1,
        alt=tip,
        altshadow="ffaf88" if long else "ff9832" if not moor else "685678",
    )
    line = s.mat("ffbf81" if not moor else "8981a6", width=0, group=1, lit=1)
    ink = s.mat("29182a", width=0, group=71, lit=1)
    cream = s.mat("fff5cf", width=0, group=71, lit=1)
    pink = s.mat("ff8583" if long or moor else "ff665b", width=0, group=71, lit=1)
    q = np.linspace(-1, 1, 21)
    start = len(s.verts)
    with at(s, (0, 0, 0), R):
        # The blunt nose, deep belly and tapered caudal peduncle share one surface.
        a, b, c = 0.224, 0.322 if not long else 0.296, 0.261 if not long else 0.267
        center = 0.14 if not long else 0.16

        def skin(x, y, z):
            return np.stack(
                [
                    a * x * (1 + 0.20 * y),
                    center + b * y,
                    c * z * (1 + 0.24 * y) + 0.023 * np.minimum(y, 0) ** 2,
                ],
                -1,
            )

        g = globe(80)
        x, y, z = g.T
        p = skin(x, y, z)
        normal = unit(
            np.stack(
                [
                    x / (a * (1 + 0.2 * y)),
                    (y - 0.2 * x * x / (1 + 0.2 * y) - 0.24 * z * z / (1 + 0.24 * y))
                    / b,
                    z / (c * (1 + 0.24 * y)),
                ],
                1,
            )
        )
        mask = -z - 0.55 + 0.1 * np.sin(y * 4)
        if long:
            mask = np.maximum.reduce(
                [
                    z - 0.63 + 0.17 * y + 0.12 * np.cos(6 * y),
                    0.27 - (y + 0.46) ** 2 * 2 - (z - 0.08) ** 2,
                    0.075 - (z - 0.27) ** 2 - (y - 0.05) ** 2,
                ]
            )
        s.mesh(p, normal, lattice(41, 80), body, mask)
        # Caudal fan. The wave travels backwards with a lag across the rays.
        u, h = np.mgrid[0:1:42j, 0 : 2 * pi : 61j]
        u, h = 1 - (1 - u[:, :-1]) ** 1.65, h[:, :-1]
        for side in ([-1, 1] if long else [0]):

            def fan(u, h):
                v = np.cos(h)
                fl = 1 - 0.64 * fold
                r = (0.055 + (0.185 if not long else 0.091) * u**1.12) * fl
                cap = np.sqrt(1 - u**6)
                w = (0.438 if not long else 0.49) * u
                y = (
                    -0.084
                    - w * (0.94 + 0.14 * (v * cap) ** 2 + 0.015 * np.cos(v * cap * 10))
                    + 0.027 * side * u
                    + 0.014 * long
                )
                z = (
                    0.024
                    + r * v * cap
                    + side * 0.198 * u * fl
                    + 0.027 * u * np.sin(9 * t - 4 * u) * beat
                )
                x = (
                    0.032 * np.sin(h) * cap
                    + 0.143 * u**1.3 * np.sin(11 * t - 3.4 * u + 0.31 * v * cap) * beat
                    + side * 0.061 * u
                )
                return np.stack([x, y, z], -1)

            s.surface(
                fan(u, h), wing, mask=(u - 0.80 + 0.06 * np.cos(4 * np.cos(h))).ravel()
            )
            for j in ([-0.46, 0.42] if long else [-0.66, -0.27, 0.22, 0.62]):
                w = np.linspace(0.26, 0.79, 14)
                for sign in [-1, 1]:
                    ray = fan(w, np.arccos(j) * sign) + [0.002 * sign, 0, 0]
                    s.line(ray, 0.0029 * np.sin(np.linspace(0.1, 3, 14)) ** 0.5, line)
        # Dorsal sail and ventral pair.
        cap = (1 - u**5) ** 0.52
        v = np.cos(h)
        s.surface(
            np.stack(
                [
                    0.031 * np.sin(h) * cap,
                    0.089 - 0.13 * u + (0.166 - 0.077 * u) * cap * v,
                    0.142 + (0.215 - 0.151 * fold) * u + 0.042 * v * u * cap,
                ],
                -1,
            ),
            wing,
            mask=(u - 0.83).ravel(),
        )
        for i in [-1, 1]:
            wave = (1 - fold) * (0.11 + 0.04 * sin(t * 10 + i))
            s.surface(
                np.stack(
                    [
                        i * (0.165 + u * wave + 0.024 * cap * np.sin(h)),
                        0.11 - 0.18 * u + 0.03 * v * cap,
                        -0.056 - u * (0.117 - 0.105 * fold) + 0.072 * v * cap,
                    ],
                    -1,
                ),
                wing,
                mask=(u - 0.78).ravel(),
            )
            s.oval(
                (i * 0.065, 0.055, -0.219 + 0.073 * fold),
                (0.03, 0.057, 0.097),
                wing,
                rx(-0.65 - 0.50 * fold),
                24,
            )

            def point(y, z, lift=0.003):
                z = (z - 0.023 * np.minimum(y, 0) ** 2) / c / (1 + 0.24 * y)
                return skin(i * np.sqrt(np.maximum(0, 1 - y * y - z * z)), y, z) + [
                    i * lift,
                    0,
                    0,
                ]

            for j, (Y, Z, r) in enumerate(
                [(-0.23, 0.27, 0.047), (-0.405, 0.16, 0.029), (-0.10, 0.39, 0.023)]
            ):
                s.oval(
                    point(Y, Z * 0.34),
                    (0.007, r * 0.85, r * 0.68),
                    cream if not j else line,
                    n=16,
                )
            if view[1] > -0.36 or i * view[0] > 0.3:
                # Surface blush, with a warm crescent of light over the crown.
                rr, theta = np.mgrid[0:1:5j, 0 : 2 * pi : 32j]
                if view[1] <= 0.85:
                    s.surface(
                        point(
                            0.425 + 0.151 * rr * np.cos(theta),
                            -0.106 + 0.026 * rr * np.sin(theta),
                        ),
                        pink,
                    )
                s.surface(
                    point(
                        0.435 + 0.125 * rr * np.cos(theta),
                        0.186 + 0.012 * rr * np.sin(theta),
                    ),
                    cream,
                )
                if 0.85 < view[1]:
                    X = (0.134 + 0.037 * rr * np.cos(theta)) * (1.10 if moor else 1)
                    Z = -0.102 + 0.018 * rr * np.sin(theta)
                    Y = np.full_like(X, 0.78)
                    for _ in range(7):
                        Y = np.sqrt(
                            np.maximum(
                                0,
                                1
                                - (X / (a * (1 + 0.20 * Y))) ** 2
                                - (Z / (c * (1 + 0.24 * Y))) ** 2,
                            )
                        )
                    s.surface(np.stack([X * i, center + b * Y + 0.003, Z], -1), pink)
            near = i * view[0]
            if near < -0.73:
                continue
            eye = point(
                0.625 + 0.202 * max(0, view[1]), 0.027, 0.016 if moor else 0.002
            )
            if not moor and view[1] > 0:
                eye = eye - vec(0.063 * i, 0.10, 0) * ease(-near, 0.46, 0.73)
            radius = (0.103 if moor else 0.085) * (1 + 0.094 * (mood == "surprise"))
            if moor:
                s.oval(eye, (0.111, 0.113, 0.118), body, n=42)
            normal = unit(
                vec(0.72 * i, 0.7, 0.085) + view * (1.65 if near > -0.28 else 0.22)
            )
            T = rz(-np.arctan2(normal[0], normal[1])) @ rx(np.arcsin(normal[2]))
            with at(s, eye + normal * (0.086 if moor else 0.009), T, radius):
                if moor or mood != "sleep":
                    s.oval((0, -0.12, 0), (1.105, 0.46, 1.13), cream, n=44)
                if mood == "sleep":
                    s.line(
                        np.stack([q, 0.36 - 0.21 * q * q, -0.19 * (1 - q * q)], 1),
                        0.064 + 0.067 * (1 - q * q),
                        ink,
                    )
                else:
                    s.oval(
                        (0, 0.02, 0),
                        (1, 0.45, 1.023),
                        s.mat("321d2c", width=0, lit=1, group=71, alt="a95433"),
                        n=44,
                        mask=-globe(44)[:, 2] - 0.38,
                    )
                    s.oval((0, 0.13, 0.077), (0.86, 0.38, 0.85), ink, n=36)
                    for X, Z, r in [
                        (0.29, 0.35, 0.294),
                        (-0.325, -0.22, 0.134),
                        (0.06, -0.70, 0.07),
                    ]:
                        s.oval(
                            (
                                X + 0.057 * sin(t * 3),
                                0.478 if r > 0.1 else 0.37,
                                Z + 0.04 * cos(t * 4),
                            ),
                            (r, 0.081, r),
                            s.mat("ffffff", width=0, group=71, lit=1),
                            n=22,
                        )
                if mood in ("sad", "surprise", "happy"):
                    s.line(
                        np.stack(
                            [
                                0.65 * q,
                                0.44 - 0.12 * q * q,
                                1.29
                                + 0.2 * (mood == "surprise")
                                + 0.16 * (1 - q * q)
                                - 0.26 * i * q * (mood == "sad"),
                            ],
                            1,
                        ),
                        0.046 + 0.048 * (1 - q * q),
                        ink,
                    )
        y = center + b
        gape = max(gape, 0.48 * (mood == "surprise"), 0.74 * (mood == "happy"))
        z = -0.042
        if gape > 0.12:
            r = 0.009 + 0.040 * gape
            s.oval((0, y + 0.005, z), (0.043, 0.028, r + 0.009), pink, n=28)
            s.oval((0, y + 0.019, z), (0.035, 0.022, r), ink, n=28)
            if mood == "happy":
                s.oval((0, y + 0.031, z - 0.016), (0.021, 0.007, 0.011), pink)
        else:
            bend = 0.091 * view[0]
            X = 0.054 * q + bend
            Z = z + (0.024 if mood != "sad" else -0.017) * q * q
            s.line(
                np.stack([X, y + 0.005 - 2.35 * X * X - 1.8 * Z * Z, Z], 1),
                0.0065 + 0.001 * (1 - q * q),
                ink,
                12,
            )
    return np.concatenate([v[:, :3] for v in s.verts[start:]])


def portrait(length, **opts):
    s = Scene("study")
    pts = fish(s, **opts)
    lo, hi = pts[:, [0, 2]].min(0), pts[:, [0, 2]].max(0)
    w, h = np.ceil((hi - lo) * length + 18).astype(int)
    cx, cz = (lo + hi) / 2
    cam = Camera((cx, 0, cz), (0, -1, 0), w / length)
    sun = Camera(cam.o, (-0.45, -1, 1.36), 1.7)
    v, f, m = s.arrays()
    ss = 2
    buf = np.zeros((h * ss, w * ss, 4), np.uint8)
    colors = np.array([[0, 0, 0], [0, 0, 0], [46, 29, 49], [9, 0, 0]], np.float32)
    cameras = np.array([cam.data(length * ss), sun.data(384 / 1.7)], np.float32)
    LIB.fish_layer(
        ptr(v),
        len(v),
        ptr(f),
        len(f),
        ptr(m),
        ptr(cameras),
        int(w * ss),
        int(h * ss),
        384,
        ct.c_float(ss * max(1.75, length * 0.0106)),
        ptr(colors),
        ptr(buf),
    )
    return buf, cam.project([[0, 0, 0]], w, h)[0], pts
