"""BH-004. Z up, bills point along local Y. Positions on the feet."""

import sys, os
from pathlib import Path
from math import pi, sin, cos, sqrt
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/birdhouse"
OUT = W.parent / "out"
LOOK = W / "look"
FRAMES = W.parent / "frames_bh"
for folder in [W, LOOK, OUT, FRAMES, W / "voice"]:
    folder.mkdir(exist_ok=True, parents=True)
sys.path.append(str(HERE.parent / "doghouse"))
from look import Scene, Camera, vec, rx, ry, rz, axes, I, globe, lattice, LIGHT, unit
from sheets import title, TEAL, CREAM

BIRD_STYLE = "A"


def ease(x, a=0, b=1):
    u = max(0, min(1, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


@contextmanager
def at(s, p, R=I, k=1):
    o, T = s.origin, s.transform
    s.origin = o + T @ p
    s.transform = T @ R * k
    try:
        yield
    finally:
        s.origin, s.transform = o, T


def pod(s, a, b, r, m, flat=1):
    d = np.subtract(b, a)
    s.oval(
        np.add(a, b) / 2,
        (r, r * flat, np.linalg.norm(d) * 0.5 + r * 0.42),
        m,
        axes(d),
        24,
    )


def tuft(s, p, d, r, m):
    q = np.linspace(0, 1, 9)
    s.line(
        p + np.outer(q, d) + np.outer(np.sin(pi * q), [0, 0, -0.004]),
        r * (1 - q**1.45) + 0.0002,
        m,
        12,
    )


def eyes(s, i, p, angle, size, mood, blink=0):
    dark = s.mat("211524", width=0, lit=1, group=71, cast=False)
    light = s.mat("ffffff", width=0, lit=1, group=71, cast=False)
    iris = s.mat("301d2c", width=0, group=71, lit=1, cast=False, alt="ac5734")
    q = np.linspace(-1, 1, 19)
    with at(s, p, rz(-angle * i), size):
        if mood in ("sleep", "happy") or blink > 0.78:
            s.line(
                np.stack(
                    [
                        q,
                        0.18 - 0.13 * q * q,
                        (0.44 if mood == "happy" else -0.21) * (1 - q * q),
                    ],
                    1,
                ),
                0.047 + 0.087 * (1 - q * q),
                dark,
            )
        else:
            with at(s, (0, 0, 0), np.diag([1, 1, 1 - blink])):
                s.oval(
                    (0, 0, 0),
                    (1, 0.39, 1.055),
                    iris,
                    n=32,
                    mask=-globe(32)[:, 2] - 0.416,
                )
                s.oval((0, 0.078, 0.065), (0.86, 0.34, 0.87), dark, n=28)
                for x, y, z, r in [
                    (0.31, 0.396, 0.37, 0.284),
                    (-0.31, 0.395, -0.26, 0.127),
                    (0.071, 0.313, -0.707, 0.07),
                ]:
                    s.oval((x, y, z), (r, 0.066, r), light)
        if mood in ("angry", "worried", "surprise"):
            h = {"angry": 0.8, "worried": 1.28, "surprise": 1.42}[mood]
            slope = {"angry": 0.34, "worried": -0.28, "surprise": 0}[mood]
            s.line(
                np.stack(
                    [
                        0.68 * i * q,
                        0.34 - 0.04 * q * q,
                        h + slope * q + 0.115 * (1 - q * q),
                    ],
                    1,
                ),
                0.049 + 0.063 * (1 - q * q),
                s.mat("996448" if mood != "angry" else "231626", width=0, lit=1),
            )


def bird(
    s,
    p=(0, 0, 0),
    yaw=pi,
    t=0,
    k=1,
    style=BIRD_STYLE,
    mood="",
    tilt=0,
    turn=0,
    nod=0,
    fly=None,
    puff=0,
    chirp=0,
    tuck=0,
    headonly=False,
):
    sp = style == "S"
    fluff = style == "C"
    w, h, e, b = {
        "A": (0.091, 0.075, 0.023, 0.097),
        "B": (0.106, 0.094, 0.031, 0.078),
        "C": (0.093, 0.073, 0.021, 0.106),
        "S": (0.089, 0.075, 0.019, 0.102),
    }[style]
    body = s.mat(
        "ad6740" if sp else "8497ac",
        "784338" if sp else "566081",
        1.08,
        1,
        alt="f8ddae" if sp else "ffda9d",
        altshadow="d29d79",
    )
    wing = s.mat(
        "9c5435" if sp else "70859d",
        "663435" if sp else "485471",
        0.92,
        5,
        alt="efc286" if sp else "d7e3eb",
        altshadow="abaac5",
    )
    cap = s.mat(
        "392f3e" if sp else "2d2b40",
        "221e31",
        1.1,
        71,
        alt="fff9ed",
        altshadow="e6c7b9",
        warm=0.65,
    )
    bib = s.mat("30283b", "211c2f", 0.9, 71)
    milk = s.mat("fff6e1", "eec5a4", 0.94, 1)
    feet = s.mat("c67b54", "894459", 0.72, 11)
    beak = s.mat("81565a", "382638", 0.65, 7, lit=0.28)
    blush = s.mat("ff998b", width=0, lit=0.94, cast=False, group=71)
    breathe = sin(5 * t) * 0.002
    blink = max(0, 1 - abs((t + 0.82) % 3.2 - 1.6) / 0.085)
    with at(s, p, rz(yaw), k):
        if not headonly:
            for i in (-1, 1):
                with at(s, (0.032 * i, 0, 0.009 + tuck * 0.067), rx(-tuck * 1.1)):
                    pod(s, (0, 0, 0), (0, -0.01, 0.054), 0.008, feet)
                    for j in (-1, 0, 1):
                        pod(
                            s,
                            (0, -0.008, 0.001),
                            (j * 0.014, 0.022 - 0.005 * abs(j), -0.001),
                            0.006,
                            feet,
                        )
            with at(s, (0, -0.012, 0.112 + breathe), rx(0.74 * tuck)):
                for i in (-1, 0, 1):
                    s.oval(
                        (i * 0.018, -0.128, -0.014),
                        (0.021, 0.082, 0.012),
                        wing,
                        rz(i * 0.125) @ rx(0.22 + 0.11 * sin(6 * t)),
                    )
                g = globe(48)
                s.oval(
                    (0, 0, 0),
                    (b + 0.009 * puff, 0.107, 0.088 + 0.01 * puff),
                    body,
                    n=48,
                    mask=g[:, 1] - 0.04,
                )
                # The bib is a colour boundary on the breast, never a separate solid.
                X, Y, H = globe(80).T
                fringe = 0.074 * np.cos(24 * X) + 0.13 * abs(X)
                patch = np.minimum.reduce(
                    [0.48 + 0.19 * H - abs(X), H - 0.018 - fringe, Y - 0.1]
                )
                breast = s.mat(
                    "fff6e1", "eec5a4", 0.94, 1, alt="2d2b40", altshadow="211e31"
                )
                s.oval(
                    (0, 0.042, -0.002), (0.077, 0.071, 0.082), breast, n=80, mask=patch
                )
                for i in (-1, 1):
                    if fluff:
                        for j in range(5):
                            tuft(
                                s,
                                [i * 0.071, 0.029, 0.024 - 0.013 * j],
                                [i * (0.05 - j * 0.003), 0.015, -0.022 - j * 0.002],
                                0.018,
                                milk,
                            )
                    with at(
                        s,
                        (i * (b - 0.029), 0.01, 0.035),
                        ry(-i * (0.095 if fly is None else 1.75 + 0.93 * fly))
                        @ rx(-0.63 if fly is None else -0.18),
                    ):
                        for j in range(3):
                            y = 0.009 - 0.026 * j
                            r = 0.106 + 0.02 * j if fly is None else 0.187 - 0.014 * j
                            s.oval(
                                (i * 0.012, y, -r * 0.51),
                                (0.018, 0.032, r * 0.53),
                                wing,
                                rx(0.04 - 0.19 * j),
                                n=24,
                                mask=-globe(24)[:, 2] - 0.69,
                            )
                        s.oval(
                            (i * 0.018, 0.001, -0.044),
                            (0.027, 0.058, 0.064),
                            wing,
                            n=32,
                            mask=-abs(globe(32)[:, 2] + 0.37) + 0.097,
                        )
        hc = (
            0,
            0.036 + 0.058 * tuck,
            0.188
            + breathe
            - 0.066 * tuck
            + (0.012 if style == "B" else 0)
            + (0.012 if mood == "surprise" else 0),
        )
        with at(s, hc, rz(turn) @ ry(tilt) @ rx(nod)):
            start = len(s.verts)
            g = globe(64)
            x, y, z = g.T
            mask = np.minimum(0.185 - z + 0.125 * x * x, y + 0.64)
            scarf = np.minimum.reduce(
                [-0.248 - z, 0.16 + (-z - 0.25) * 0.65 - abs(x), y - 0.05]
            )
            if sp:
                cap = s.mat(
                    "a24e2c", "6a3231", 1.08, 71, alt="ffebcf", altshadow="e6c8ae"
                )
                # Split chestnut crown and charcoal throat at the equator.
                f = lattice(33, 64)
                lower = z[f].max(axis=1) < 0.01
                s.mesh(g * [w, 0.082, h], g, f[~lower], cap, mask)
                s.mesh(
                    g * [w, 0.082, h],
                    g,
                    f[lower],
                    s.mat(
                        "2d2b40", "221e31", 1.08, 71, alt="ffebcf", altshadow="e6c8ae"
                    ),
                    np.minimum(mask, -scarf),
                )
                s.oval(
                    (0, 0.008, 0.021),
                    (0.066, 0.078, 0.058),
                    s.mat("a6a6ae", "7f7482", 1, 71),
                    n=44,
                )
            else:
                s.oval(
                    (0, 0, 0), (w, 0.082, h), cap, n=64, mask=np.minimum(mask, -scarf)
                )
            for i in (-1, 1):
                if fluff:
                    for j in range(4):
                        tuft(
                            s,
                            [i * 0.067, 0.014, 0.002 - j * 0.012],
                            [i * (0.043 - 0.003 * j), 0.011, 0.012 - j * 0.007],
                            0.015,
                            milk,
                        )
                    tuft(s, [0.009 * i, 0, 0.058], [0.027, -0.019, 0.03], 0.014, bib)
                # Cheek colour lies on the ellipsoid.
                a, q = np.mgrid[0:1:5j, 0 : 2 * pi : 26j]
                ang = i * (0.807 + 0.195 * a * np.cos(q))
                lat = -0.424 + 0.084 * a * np.sin(q)
                s.surface(
                    np.stack(
                        [
                            (w + 0.001) * np.sin(ang) * np.cos(lat),
                            0.083 * np.cos(ang) * np.cos(lat),
                            (h + 0.001) * np.sin(lat),
                        ],
                        -1,
                    ),
                    blush,
                )
                eyes(
                    s,
                    i,
                    (i * w * 0.501, 0.071, -0.003),
                    0.514,
                    e * (1.08 if mood == "surprise" else 1),
                    mood,
                    blink,
                )
            op = max(chirp, 1 if mood == "surprise" else 0.54 if mood == "happy" else 0)
            if op:
                s.oval(
                    (0, 0.089, -0.023),
                    (0.014, 0.011, 0.012 * op),
                    s.mat("e36e69", width=0, lit=0.95),
                )
            for i in (1, -1):
                a = globe(28)
                v = a * [0.016, 0.021 if not sp else 0.027, 0.007]
                v[:, 0] *= 1 - 0.61 * a[:, 1]
                s.mesh(
                    v @ rx(i * 0.4 * op).T
                    + [0, 0.092, -0.016 + i * (0.002 + 0.008 * op)],
                    a,
                    lattice(15, 28),
                    beak,
                )
            s.oval(
                (0.003, 0.1, -0.009 + 0.01 * op),
                (0.005, 0.003, 0.002),
                s.mat("be9991", width=0, lit=1),
            )
            s.heads = getattr(s, "heads", []) + [
                np.concatenate([v[:, :3] for v in s.verts[start:]])
            ]


def nestling_bill(s, op):
    # The two halves meet at the gape corners, tapering to a short point.
    # The inner lining is visible between them when the chick calls.
    horn = s.mat("50505b", "353445", 0.47, 71, lit=0.25)
    lining = s.mat("ffa18e", "e16b74", 0, 71, lit=0.63)
    rim = s.mat("ffe59c", width=0, group=71, lit=0.98)
    gap = ease(op, 0.12, 0.94)
    a, b = np.mgrid[-1:1:21j, 0:1:9j]
    for side in (-1, 1):
        depth = 1 - abs(a) ** 1.5
        height = side * (0.0003 + 0.010 * gap) * depth
        x = 0.012 * a
        y = 0.045 + (0.014 - gap * 0.004) * depth
        z = -0.010 + height - 0.002 * depth
        thickness = (0.006 if side > 0 else 0.0045) * side
        upper = np.stack(
            [x, y * (1 - b) + 0.041 * b, z + thickness * depth * np.sin(b * 2.12)], -1
        )
        s.surface(upper, horn, wrap=False)
        if gap > 0:
            s.surface(
                np.stack([x, y * (1 - b) + 0.046 * b, z - height * b], -1),
                lining,
                wrap=False,
            )
        for i in (-1, 1):
            t = np.linspace(0, 1, 10)
            u = i * (1.07 - (0.29 + 0.42 * gap) * t)
            h = np.maximum(0, 1 - abs(u) ** 1.5)
            s.line(
                np.stack(
                    [
                        0.012 * u,
                        0.0458 + (0.014 - gap * 0.004) * h,
                        -0.010 + side * (0.0003 + 0.010 * gap) * h - 0.002 * h,
                    ],
                    1,
                ),
                0.00195 * (1 - 0.53 * t),
                rim,
            )


def chick(s, p, k=1, op=1, yaw=pi):
    with at(s, p, rz(yaw), k):
        down = s.mat("c1b8b4", "968990", 0.93, 1, alt="eae6df", altshadow="c0b3b2")
        s.oval(
            (0, 0, 0.029), (0.044, 0.044, 0.042), down, n=32, mask=globe(32)[:, 1] - 0.4
        )
        for i in (-1, 1):
            s.oval((i * 0.033, 0, 0.03), (0.014, 0.033, 0.024), down, ry(-0.29 * i))
        with at(s, (0, 0.01, 0.065 + 0.012 * op), rx(0.425 + 0.24 * op)):
            start = len(s.verts)
            # Cap, cheeks and soft-edged bib all lie on the same head surface.
            x, y, z = globe(64).T
            cap = np.minimum(
                0.235 + 0.13 * x * x - z + 0.019 * np.cos(21 * x), y + 0.58
            )
            bib = np.minimum.reduce(
                [
                    -0.22 - z,
                    0.155 - 0.21 * (z + 0.22) - abs(x),
                    z + 0.586 + 0.037 * np.cos(37 * x),
                    y - 0.43,
                ]
            )
            crown = s.mat(
                "676573", "4c4959", 0.91, 71, alt="fffdf5", altshadow="e2d7d2"
            )
            face = s.mat("8e8890", "706776", 0.91, 71, alt="fffdf5", altshadow="e2d7d2")
            g = globe(64)
            f = lattice(33, 64)
            lower = z[f].max(axis=1) < 0.01
            for sel, mat, mark in [
                (~lower, crown, cap),
                (lower, face, np.minimum(cap, -bib)),
            ]:
                s.mesh(g * [0.052, 0.046, 0.045], g, f[sel], mat, mark)
            for x, h in [(-0.011, 0.01), (0, 0.016), (0.010, 0.012)]:
                s.oval((x, 0, 0.039), (0.0078, 0.007, 0.82 * h), crown, ry(-0.65))
            # A few lighter wisps follow the curve of the crown.
            tips = s.mat("85818b", width=0, group=71, lit=0.88, cast=False)
            for xx, zz in [
                (0.22, 0.59),
                (0.36, 0.57),
                (0.45, 0.46),
                (-0.62, 0.45),
                (-0.52, 0.41),
            ]:
                t = np.linspace(-1, 1, 9)
                X = xx + 0.045 * t
                Z = zz + 0.072 * t
                Y = np.sqrt(1 - X * X - Z * Z)
                s.line(
                    np.stack([0.0523 * X, 0.0464 * Y, 0.0453 * Z], 1),
                    0.00095 * (1 - t * t) + 0.00007,
                    tips,
                )
            cheek = s.mat("fffdf5", "e2d7d2", 0.81, 71)
            for i in (-1, 1):
                for j in range(2):
                    tuft(
                        s,
                        [i * 0.041, 0.006, -0.005 - 0.008 * j],
                        [i * (0.013 - 0.002 * j), 0, 0.002 - 0.005 * j],
                        0.007,
                        cheek,
                    )
                eyes(s, i, (i * 0.024, 0.0405, 0.0005), 0.46, 0.0124, "")
                s.oval(
                    (i * 0.031, 0.035, -0.012),
                    (0.0064, 0.0008, 0.0023),
                    s.mat("ffb6a9", width=0, lit=0.94, cast=False, group=71),
                    rz(-i * 0.6),
                )
            nestling_bill(s, op)
            s.heads = getattr(s, "heads", []) + [
                np.concatenate([v[:, :3] for v in s.verts[start:]])
            ]


def raccoon(s, p=(0, 0, 0), yaw=pi, k=1, t=0, reach=None, tilt=0, extend=False):
    gray = s.mat("a79b97", "796f7e", 1, 1, alt="fff1d7", altshadow="e3c8b9")
    mask = s.mat("4a4050", "352b40", 0.88, 71, alt="c6afa0", altshadow="928393")
    cream = s.mat("fff0cf", "e3bd9e", 0.98, 71)
    with at(s, p, rz(yaw), k):
        for i in range(9):
            q = i / 8
            s.oval(
                (
                    0.22 + 0.48 * q,
                    -0.12,
                    0.18 - 0.06 * sin(q * pi) + 0.14 * q * q + 0.047 * sin(t * 5) * q,
                ),
                (0.129, 0.091, 0.103 - 0.02 * q),
                mask if i % 2 == 0 else gray,
                ry(-0.6 * q),
            )
        s.oval(
            (0, 0, 0.316),
            (0.277, 0.246, 0.315),
            gray,
            n=44,
            mask=globe(44)[:, 1] - 0.63,
        )
        for i in (-1, 1):
            s.oval((i * 0.155, 0.078, 0.059), (0.091, 0.145, 0.059), mask)
            if extend and i == -1:
                continue
            a = vec(i * 0.196, 0.089, 0.42)
            b = (
                vec(i * 0.247, 0.218, 0.256 + 0.02 * sin(5 * t))
                if reach is None
                else reach[i]
            )
            pod(s, a, b, 0.068, gray)
            s.oval(b, (0.066, 0.078, 0.076), mask)
            for j in (-1, 0, 1):
                s.oval(b + [j * 0.034, 0.045, -0.041], (0.022, 0.04, 0.042), mask)
        with at(s, (0, 0.082, 0.626), ry(tilt) @ rx(-0.09)):
            start = len(s.verts)
            s.oval(
                (0, 0, 0),
                (0.32, 0.243, 0.242),
                gray,
                n=48,
                mask=-globe(48)[:, 2] - 0.24,
            )
            for i in (-1, 1):
                s.oval((i * 0.218, 0, 0.171), (0.097, 0.058, 0.101), cream)
                s.oval((i * 0.218, 0.035, 0.171), (0.078, 0.038, 0.077), mask)
                R = rz(-0.47 * i) @ ry(0.35 * i)
                s.oval((i * 0.158, 0.189, 0.004), (0.161, 0.047, 0.108), cream, R, n=32)
                s.oval((i * 0.155, 0.197, -0.018), (0.163, 0.051, 0.099), mask, R, n=32)
                eyes(
                    s,
                    i,
                    (i * 0.129, 0.244, 0.002),
                    0.42,
                    0.054,
                    "",
                    max(0, 1 - abs(t % 2.7 - 1.3) / 0.09),
                )
                s.oval(
                    (i * 0.196, 0.226, -0.074),
                    (0.032, 0.011, 0.014),
                    s.mat("ec8c80", width=0, lit=0.93),
                    rz(-i * 0.6),
                )
            s.oval((0, 0.224, -0.092), (0.119, 0.079, 0.078), cream)
            s.oval((0, 0.293, -0.066), (0.059, 0.035, 0.036), mask)
            s.oval((0.012, 0.323, -0.05), (0.018, 0.005, 0.008), cream)
            s.line(
                [(-0.045, 0.298, -0.111), (0, 0.307, -0.123), (0.045, 0.298, -0.108)],
                0.006,
                mask,
            )
            s.heads = getattr(s, "heads", []) + [
                np.concatenate([v[:, :3] for v in s.verts[start:]])
            ]
