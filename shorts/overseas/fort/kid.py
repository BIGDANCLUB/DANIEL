"""BF-003. Local +Y is forward. Positions are relative to the centre of the skull."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/fort"
OUT = W.parent / "out"
FRAMES = W.parent / "frames_bf"
sys.path.extend([str(HERE.parent / "doghouse"), str(HERE.parent / "hamster")])
from common import (
    at,
    ease,
    Camera as Camera,
    Scene as Scene,
    vec,
    I,
    rx,
    ry,
    rz,
    unit,
    globe,
    LIGHT as LIGHT,
    pose,
    pi,
    cos,
    sin,
    sqrt,
    np,
    Captions as Captions,
)
from look import axes, lattice
import pup
from captions import font as font

# hamster/common.py puts DH first. Keep BF script.py and film.py local.
sys.path.insert(0, str(HERE))

KID_STYLE = "A"
# blush, skin, shadow, hair, shade, highlight, pajamas, shade, piping
palette = {
    "A": "ff8879 ffc693 ed8f69 81422e 51263a bc6840 32c493 137576 c3ffce",
    "B": "f87464 b96a48 853d37 34233b 1d1729 614055 ffb734 e57934 fff4ac",
    "C": "ff8d7e ffd4b2 f69f88 f0602a a72b2c ffa43d a67af7 6747ac f7d5ff",
}


def colors(s, k):
    a = palette[k].split()
    if getattr(s, "undershirt", False):
        a[6:9] = ["fcc965", "e9794b", "fff2c0"]
    return (
        s.mat(a[0], group=71, width=0, lit=0.87, cast=False),
        s.mat(*a[1:3], 1.15, 71),
        s.mat(*a[3:5], 1.05, 1),
        s.mat(a[5], group=1, width=0, lit=0.47),
        s.mat(*a[6:8], 0.94, 5),
        s.mat(a[8], width=0.32, group=5),
    )


def mark(s, index, name):
    pts = np.concatenate([v[:, :3] for v in s.verts[index:]])
    if not hasattr(s, "protect"):
        s.protect = []
    s.protect.append((name, pts))


def rod(s, a, b, r, m):
    d = np.subtract(b, a)
    s.oval(
        (np.array(a) + b) / 2, (r, r, np.linalg.norm(d) / 2 + r * 0.58), m, axes(d), 24
    )


def star(s, p, r, m, R=I, tips=5):
    a = np.arange(2 * tips) * pi / tips
    pts = (
        np.stack([np.sin(a), a * 0, np.cos(a)], 1)
        * np.tile([r, r * 0.45], tips)[:, None]
    )
    pts = pts @ R.T + p
    s.surface(np.stack([pts, np.broadcast_to(p, pts.shape)]), m)


def lock(s, a, b, c, r, m):
    t = np.linspace(0, 1, 21)[:, None]
    s.line(
        (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c,
        r * (1 - t[:, 0] ** 1.8) + 0.0003,
        m,
        20,
    )


def hair(s, k, m, h, t):
    s.oval((0, -0.048, 0.054), (0.21, 0.199, 0.193), m, n=52)
    for i in [-1, 1]:
        s.oval((0.174 * i, 0.035, 0.05), (0.042, 0.076, 0.115), m, ry(0.19 * i), 32)
    if k == "B":
        for j in range(12):
            a = j * pi / 6
            s.oval(
                (0.185 * sin(a), 0.159 * cos(a) - 0.018, 0.158 - 0.05 * sin(a) ** 2),
                (0.072, 0.065, 0.085 + 0.01 * cos(5 * a)),
                m,
                n=28,
            )
        for j in range(7):
            a = j * 2 * pi / 7
            s.oval(
                (0.12 * sin(a), 0.093 * cos(a), 0.21 + 0.012 * cos(4 * a)),
                (0.081, 0.079, 0.065),
                m,
                n=28,
            )
        for j in [-2, -1, 0, 1, 2]:
            x = 0.066 * j
            s.oval(
                (x, 0.153 - 0.23 * x * x * 10, 0.155 + 0.016 * sin(j * 4)),
                (0.058, 0.052, 0.055),
                m,
                n=28,
            )
            s.oval(
                (x - 0.016, 0.199 - 0.23 * x * x * 10, 0.174 + 0.016 * sin(j * 4)),
                (0.015, 0.004, 0.007),
                h,
                rz(-2 * x) @ ry(-0.32),
            )
    else:
        red = k == "C"
        for i in [-1, 1]:
            lock(
                s,
                [i * 0.15, 0.03, 0.115],
                [i * 0.22, 0.034, 0.025],
                [i * 0.242, 0.012, 0.056 if red else -0.017],
                0.056,
                m,
            )
        for j in range(4):
            x = -0.135 + 0.071 * j
            z = 0.159 + 0.019 * cos(4 * j)
            s.oval(
                (x, 0.115 - 2.1 * x * x, z),
                (0.081, 0.081, 0.082 if not red else 0.06),
                m,
                ry(0.38),
                36,
            )
            sign = 1 if j != 0 else -1
            lock(
                s,
                [x, 0.134 - 1.7 * x * x, z],
                [x + 0.036 * sign, 0.182 - 1.5 * x * x, 0.102],
                [
                    x + (0.086 if red else 0.088) * sign,
                    0.172 - 2 * x * x,
                    0.092 if red else 0.069 + 0.021 * sin(2 * j),
                ],
                0.053,
                m,
            )
            s.oval(
                (x - 0.009, 0.194 - 1.9 * x * x, z + 0.015),
                (0.026, 0.004, 0.008),
                h,
                rz(-3 * x) @ ry(-0.52),
                24,
            )
        for j in range(3 if red else 2):
            x = 0.045 * j - 0.044
            lock(
                s,
                [x, 0, 0.193],
                [x - 0.01, 0.013, 0.28],
                [
                    x - 0.085 + 0.01 * sin(t * 4),
                    0.036,
                    0.327 - 0.033 * j if red else 0.275 - 0.028 * j,
                ],
                0.045,
                m,
            )


def head(s, k, mood="smile", t=0, R=I, phones=0, gaze=0, op=1):
    start = len(s.verts)
    blush, skin, mane, shine, pj, trim = colors(s, k)
    ink = s.mat("25182c", width=0, lit=1, cast=False)
    white = s.mat("fffdf1", width=0, lit=1, cast=False)
    brow = s.mat("442338" if k != "C" else "932521", width=0, lit=0.94, cast=False)
    with at(s, (0, 0, 0), R):
        g = globe(80)
        scale = vec(0.202, 0.18, 0.204)
        p = g * scale
        p[:, 0] *= 1 + 0.076 * np.exp(-(((g[:, 2] + 0.43) * 3) ** 2))
        s.mesh(p, unit(g / scale), lattice(41, 80), skin)

        def on(x, z, d=0.002):
            w = 0.202 * (1 + 0.076 * np.exp(-(((z / 0.204 + 0.43) * 3) ** 2)))
            return np.stack(
                np.broadcast_arrays(
                    x,
                    0.18
                    * np.sqrt(np.maximum(0.01, 1 - (x / w) ** 2 - (z / 0.204) ** 2))
                    + d,
                    z,
                ),
                -1,
            )

        hair(s, k, mane, shine, t)
        q = np.linspace(-1, 1, 27)
        a, b = np.mgrid[0:1:5j, 0 : 2 * pi : 32j]

        def spot(x, z, w, h, m, d=0.002):
            s.surface(on(x + w * a * np.cos(b), z + h * a * np.sin(b), d), m)

        def stroke(x, z, r, m):
            s.line(on(x, z, 0.003), r, m)

        wow = mood == "wow"
        oops = mood == "oops"
        fake = mood == "fake"
        nap = mood == "sleep"
        tired = mood == "tired"
        grin = mood == "grin"
        if fake or nap:
            op = 0
        if tired:
            op *= 0.43
        for i in [-1, 1]:
            s.oval((0.197 * i, 0.002, -0.035), (0.041, 0.035, 0.053), skin, n=32)
            s.oval((0.205 * i, 0.033, -0.035), (0.019, 0.005, 0.028), blush)
            spot(i * 0.125, -0.085, 0.034, 0.014, blush)
            if k == "A":
                for x, z in [
                    (0.094, -0.078),
                    (0.121, -0.069),
                    (0.14, -0.082),
                    (0.07, -0.086),
                ]:
                    spot(
                        i * x,
                        z,
                        0.0037,
                        0.0037,
                        s.mat("b8583f", group=71, width=0, lit=0.8),
                        0.004,
                    )
            z = (
                0.043
                + 0.019 * wow
                + 0.01 * oops
                + 0.015 * (grin and i == 1)
                - 0.022 * tired
            )
            stroke(
                i * (0.084 + 0.037 * q),
                z
                + 0.011 * (1 - q * q)
                + (-0.014 if oops or tired else 0.01 if fake or grin else -0.002) * q,
                0.002 + 0.005 * (1 - q**2),
                brow,
            )
            x = i * 0.083 + 0.009 * gaze
            if op < 0.14 or (mood == "peek" and i < 0):
                stroke(
                    x + 0.043 * q,
                    -0.035
                    - (0.005 if fake else 0.012) * (1 - q * q)
                    + 0.008 * fake * i * q,
                    0.002 + 0.004 * (1 - q**2),
                    ink,
                )
                if fake:
                    stroke(
                        x + i * (0.043 - 0.012 * (1 + q)),
                        -0.035 + 0.008 * q,
                        0.003,
                        ink,
                    )
            else:
                rr = 0.041 * (1 + 0.16 * wow + 0.08 * oops)
                F = rz(-i * 0.39) @ rx(-0.13)
                with at(s, on(x, -0.027 - 0.011 * tired), F):

                    def eye(p, r, m, n=28, mask=-1):
                        sca = rr * vec(1, 1, op)
                        s.oval(p * sca, r * sca, m, n=n, mask=mask)

                    eye(
                        [0, 0, 0],
                        [1, 0.5, 1.11],
                        s.mat("321e2e", width=0, alt="aa5336", lit=1),
                        40,
                        -globe(40)[:, 2] - 0.42,
                    )
                    eye([0, 0.09, 0.055], [0.85, 0.434, 0.91], ink)
                    for u, v, w, r in [
                        (0.299, 0.496, 0.426, 0.29),
                        (-0.34, 0.487, -0.24, 0.128),
                        (0.03, 0.37, -0.78, 0.069),
                    ]:
                        eye([u, v, w], [r, 0.087, r], white)
        s.oval(
            on(0, -0.075, 0.001),
            (0.016, 0.016, 0.012),
            s.mat(palette[k].split()[2], width=0, lit=0.48),
            n=32,
        )
        spot(0.003, -0.072, 0.006, 0.0026, white, 0.018)
        if wow or nap or tired:
            spot(0, -0.122, 0.021 if wow else 0.013, 0.026 if wow else 0.012, ink)
        elif grin:
            u, v = np.mgrid[-1:1:41j, 0:1:9j]

            def lip(x, y, d):
                return on(0.054 * x, -0.108 + 0.007 * x - 0.034 * (1 - x * x) * y, d)

            s.surface(lip(u, v, 0.003), ink, False)
            s.surface(lip(u * 0.61, 0.63 + 0.32 * v, 0.004), blush, False)
            s.surface(lip(u * 0.82, v * 0.28, 0.005), white, False)
            if k == "C":
                s.surface(lip(0.2 * u + 0.02, 0.34 * v, 0.006), ink, False)
        else:
            stroke(
                0.039 * q,
                -0.118
                + (
                    0.013 * q * q
                    if not oops
                    else -0.008 * q * q + 0.004 * np.cos(9 * q)
                )
                + 0.008 * fake * q,
                0.0036 - 0.001 * q * q,
                ink,
            )
        if phones:
            m = s.mat("ff7357", "b43c52", 0.93, 6)
            a = np.linspace(-pi / 2, pi / 2, 43)
            with at(
                s,
                (0, (1 - phones) * 0.53, (1 - phones) * 0.04),
                rx((1 - phones) * 1.05),
            ):
                s.line(
                    np.stack([0.248 * np.sin(a), a * 0, 0.31 * np.cos(a)], 1),
                    0.019,
                    m,
                    14,
                )
                for i in [-1, 1]:
                    s.oval((i * 0.237, 0.004, -0.022), (0.052, 0.093, 0.102), ink, n=32)
                    s.oval((i * 0.264, 0.006, -0.022), (0.047, 0.087, 0.09), m, n=32)
                    s.oval((i * 0.298, 0.008, -0.023), (0.017, 0.05, 0.053), trim, n=28)
    mark(s, start, "kid")


def shirt(s, k):
    _, skin, _, _, pj, trim = colors(s, k)
    s.oval((0, 0, 0), (0.144, 0.114, 0.19), pj, n=44)
    s.oval((0, 0, 0.147), (0.109, 0.099, 0.043), trim, n=32)
    for j in [-1, 1]:
        for l in range(0 if getattr(s, "undershirt", False) else 3):
            z = 0.08 - l * 0.086
            x = j * (0.073 if l != 1 else 0.093)
            y = 0.114 * sqrt(1 - (x / 0.144) ** 2 - (z / 0.19) ** 2)
            star(
                s,
                (x, y + 0.004, z),
                0.024,
                trim,
                rz(-j * 0.52) @ rx(z * 4) @ ry(j * 0.36),
            )
    for z in [-0.097, -0.02, 0.057]:
        s.oval((0, 0.114 * sqrt(1 - (z / 0.19) ** 2), z), (0.011, 0.006, 0.011), trim)


def arm(s, k, i, hand, elbow, sock=0):
    _, skin, _, _, pj, trim = colors(s, k)
    rod(s, (i * 0.114, 0, -0.26), elbow, 0.057, pj)
    d = unit(np.subtract(hand, elbow))
    end = hand - 0.04 * d
    rod(s, elbow, end, 0.056, pj)
    s.oval(end - 0.014 * d, (0.057, 0.057, 0.023), trim, axes(d))
    mat = s.mat("ff8272", "b43f61", 1, 8) if sock else skin
    s.oval(
        hand, (0.059, 0.058, 0.069) if sock else (0.054, 0.051, 0.064), mat, axes(d), 28
    )
    s.oval(hand + [-0.033 * i, 0.018, 0.033], (0.027, 0.029, 0.032), mat, n=24)
    if sock:
        s.oval(
            hand - 0.018 * d, (0.058, 0.058, 0.015), s.mat("fff4d1", group=8), axes(d)
        )


def kid(
    s,
    k,
    mood="smile",
    t=0,
    R=I,
    phones=0,
    gaze=0,
    op=1,
    mode="stand",
    sock=0,
    release=None,
):
    _, skin, _, _, pj, trim = colors(s, k)
    with at(s, (0, 0, -0.36)):
        shirt(s, k)
    head(s, k, mood, t, R, phones, gaze, op)
    for i in [-1, 1]:
        x = i * 0.078
        if mode == "stand":
            rod(s, (x, 0, -0.475), (x, 0.004, -0.759), 0.072, pj)
            s.oval((x, 0.035, -0.807), (0.074, 0.117, 0.059), trim, n=32)
            star(s, (x, 0.153, -0.791), 0.023, pj, rx(0.40))
            arm(s, k, i, vec(i * 0.20, 0.082, -0.477), vec(i * 0.191, 0.01, -0.371))
        else:
            rod(s, (x, 0, -0.474), (x, 0.343, -0.454), 0.078, pj)
            s.oval((x, 0.385, -0.442), (0.076, 0.064, 0.1), trim)
            if release is not None:
                a = release
                free = vec(i * 0.196, 0.202, -0.341)
                follow = vec(
                    i * 0.159 + 0.321 * a,
                    0.309 + 0.145 * sin(pi * a),
                    -0.247 - 0.232 * a * a,
                )
                w = ease(a, 0.14, 0.55) if i < 0 else ease(a, 0.3, 0.87)
                arm(s, k, i, follow * (1 - w) + free * w, vec(i * 0.203, 0.098, -0.377))
            elif mode == "play":
                arm(
                    s,
                    k,
                    i,
                    vec(i * 0.159, 0.309, -0.247 + 0.009 * sin(t * 23 + i)),
                    vec(i * 0.209, 0.06, -0.394),
                    sock,
                )
            elif mode == "hug":
                arm(s, k, i, vec(i * 0.123, 0.394, -0.39), vec(i * 0.23, 0.18, -0.36))
            elif mode == "hold":
                arm(s, k, i, vec(i * 0.218, 0.19, -0.192), vec(i * 0.226, 0.065, -0.34))


def puppy(s, p, t, mode="chin", yaw=0, size=1, nod=0.14, roll=0.08, turn=0, blink=None):
    r = pose(mode, t)
    r.head[2] += 0.009 * sin(t * 3.7) + (0.017 if mode == "chin" else 0)
    r.axes = (*r.axes[:2], rz(turn) @ rx(nod) @ ry(roll + 0.035 * sin(t * 4.2)))
    r.shoulder[2] += 0.008 * sin(t * 3.7)
    if blink is not None:
        r.blink = blink
    if r.blink:
        r.mouth = r.tongue = 0
    with at(s, p, rz(yaw), size):
        h = pup.dog(s, r, h=0.0057, style="A", t=t, profile=sin(yaw + turn))
    mark(s, s.headstart, "corgi")
    return h
