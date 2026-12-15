"""CS-005. The cat faces local +Y and rests on Z=0."""

import os
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/catshelter"
LOOK = W / "look"
OUT = W.parent / "out"
FRAMES = W.parent / "frames_cs"
for folder in [W, LOOK, OUT, FRAMES, W / "voice"]:
    folder.mkdir(exist_ok=True, parents=True)
os.environ.setdefault("TMPDIR", str(W))
sys.path.append(str(HERE.parent / "birdhouse"))
from birds import (
    at,
    cos,
    ease,
    eyes,
    globe,
    lattice,
    np,
    pi,
    pod,
    rx,
    ry,
    rz,
    sin,
    tuft,
    unit,
    vec,
)
from dog import Skin, surface

CAT_STYLE = "A"
# Coat, shade, markings, iris radius, cheek width
STYLES = {
    "A": ("ffac51", "e6783b", "c4542d", 0.035, 0.079),
    "B": ("464158", "29273e", "242337", 0.043, 0.070),
    "C": ("a6b4ca", "71819e", "657394", 0.034, 0.082),
}
SCALE = 0.535


@lru_cache(None)
def skull(style):
    s = Skin()
    s.oval((0, 0, 0), (0.143, 0.119, 0.123))
    for i in [-1, 1]:
        s.oval((i * 0.076, 0.009, -0.029), (STYLES[style][-1], 0.100, 0.076), 0.032)
        s.oval((i * 0.022, 0.101, -0.040), (0.044, 0.036, 0.037), 0.014)
    s.oval((0, 0.062, -0.059), (0.067, 0.055, 0.044), 0.018)
    p, n, f = s.build(0.0045)
    x, y, z = p.copy().T
    if style == "C":
        for j in range(5):
            peak = np.maximum(
                0, 1 - abs(z - 0.004 + j * 0.018) / 0.018
            ) ** 1.45 * np.clip((abs(x) - 0.124) / 0.027, 0, 1)
            p[:, 0] += np.sign(x) * peak * (0.034 - 0.002 * j)
            p[:, 2] += peak * (0.014 - 0.007 * j)
    white = np.minimum(
        y + 0.042,
        -z
        - 0.056
        + 0.046 * (x / 0.15) ** 2
        + (0.137 if style == "B" else 0.039)
        * np.exp(-((x / (0.042 if style == "B" else 0.057)) ** 2)),
    )
    # Reserve forehead and temples for tapered tabby stripes.
    stripe = np.maximum.reduce(
        [
            0.015 - abs(abs(x) - j * 0.042) - np.maximum(0, 0.115 - z) * 0.14
            for j in range(3)
        ]
    )
    stripe = np.minimum(stripe, z - 0.053)
    for j in range(2):
        stripe = np.maximum(
            stripe,
            np.minimum(
                abs(x) - 0.119,
                0.012
                - abs(z - 0.006 + 0.034 * j - (abs(x) - 0.14) * 0.45)
                - 0.27 * np.maximum(0, y - 0.013),
            ),
        )
    upper = white[f].max(1) < 0
    return s, p, n, f, upper, white, stripe


@lru_cache(None)
def marks(style, i):
    s = skull(style)[0]

    def point(x, z):
        return surface(s, i * x, z) + [0, 0.0015, 0]

    a, b = np.mgrid[0:1:5j, 0 : 2 * pi : 32j]
    q = np.linspace(0, 1, 18)
    return (
        point(0.071, -0.003),
        point(0.099 + 0.021 * a * np.cos(b), -0.046 + 0.009 * a * np.sin(b)),
        point(0.036 * q, -0.050 - 0.007 * np.sin(q * pi) + 0.004 * q**3),
        point(0.033 * q, -0.050 - 0.012 * q**1.5),
        point(0.062, -0.067),
    )


def face(s, style, t, mood, view, tuck):
    base, dark, mark, r, _ = STYLES[style]
    coat = s.mat(base, dark, 1.14, 71, alt="fff8e8", altshadow="f1caac", warm=0.78)
    ink = s.mat("251628", width=0, lit=1, group=71, cast=False)
    pink = s.mat("ff9489", "ee716c", 0, 71, 0.77, False)
    _, p, n, f, upper, white, stripe = skull(style)
    if style == "B":
        s.mesh(p, n, f, coat, white)
    else:
        s.mesh(p, n, f[~upper], coat, white)
        s.mesh(
            p,
            n,
            f[upper],
            s.mat(base, dark, 1.14, 71, alt=mark, altshadow=mark, warm=0.78),
            stripe,
        )
    q = np.linspace(0, 1, 14)
    blink = max(0, 1 - abs((t + 0.5) % 3.26 - 1.95) / 0.105)
    for i in (-1, 1):
        twitch = max(0, cos(4 * t + i)) ** 18 * sin(31 * t)
        fold = (
            0.53 * (mood == "worried")
            + 0.27 * (mood == "sleep")
            + 0.32 * tuck
            + 0.095 * twitch
        )
        R = ry(i * (0.285 + fold)) @ rx(0.42 * tuck + 0.17 * fold) @ rz(-i * 0.31)
        h, a = np.mgrid[0:1:30j, 0 : 2 * pi : 49j]
        h, a = h[:, :-1], a[:, :-1]
        z = np.minimum(h, 0.877 if i == 1 else 1)
        outer = (1 - h) ** 0.68
        ear = np.stack(
            [
                0.073 * outer * np.cos(a),
                0.035 * outer * np.sin(a) + 0.012 * np.sin(pi * h),
                0.147 * z,
            ],
            -1,
        )
        inside = np.minimum.reduce([np.sin(a) - 0.62, h - 0.147, 0.775 - h])
        s.surface(
            ear @ R.T + [i * 0.078, -0.008, 0.041 - 0.012 * fold],
            s.mat(base, dark, 1.09, 71, alt="ff9a91", altshadow="d76e73", warm=0.79),
            mask=inside.ravel(),
        )
        eye, blush, smile, frown, dot = marks(style, i)
        s.surface(blush, pink)
        near = i * view[0]
        if near > -0.74:
            k = ease(near, 0.37, 0.99)
            # Normal of visible iris turns with the lens, independent of body yaw.
            with at(
                s,
                eye + [0, 0.003, 0],
                rz(-i * (0.455 + 0.58 * k)) @ rx(0.56 * max(0, view[2])),
            ):
                if style == "B" and mood not in ("sleep", "happy"):
                    s.oval(
                        (0, -0.001, 0),
                        (r * 1.08, 0.013, r * 1.13 * (1 - blink * 0.88)),
                        s.mat("ffdb92", width=0, lit=1, group=71),
                    )
                eyes(
                    s,
                    i,
                    (0, 0.002, 0),
                    0,
                    r * (1 + 0.09 * (mood == "surprise")),
                    mood,
                    blink,
                )
        if mood != "surprise":
            s.line(frown if mood in ["angry", "worried"] else smile, 0.0022, ink)
        if tuck and near < -0.74:
            continue
        for j in [-1, 0, 1]:
            s.line(
                dot
                + np.stack(
                    [
                        i * (0.011 + 0.134 * q * (1 - 0.55 * tuck)),
                        0.004
                        - (0.052 if tuck and near > 0.69 else 0.017 if tuck else 0.058)
                        * q,
                        0.005 * j + 0.021 * j * q - 0.014 * q * q,
                    ],
                    1,
                ),
                0.00185 - 0.00118 * q,
                ink,
            )
    nose = 0.137
    g = globe(28)
    v = g * [0.015, 0.009, 0.009]
    v[:, 0] *= 1 + 0.48 * g[:, 2]
    s.mesh(
        v + [0, nose, -0.033 + 0.0014 * sin(24 * t)],
        g,
        lattice(15, 28),
        s.mat("ff8286", "c34f5b", 0.56, 4, 0.36),
    )
    s.oval(
        (0.004, 0.145, -0.03), (0.004, 0.001, 0.0017), s.mat("fff5ce", width=0, lit=1)
    )
    s.line([(0, 0.138, -0.039), (0, 0.137, -0.052)], 0.0018, ink)
    if mood in ["surprise", "happy"]:
        s.oval((0, 0.135, -0.063), (0.012, 0.005, 0.014), ink)
        if mood == "happy":
            s.oval((0, 0.139, -0.069), (0.009, 0.002, 0.006), pink)


def cat(
    s,
    p=(0, 0, 0),
    yaw=pi,
    t=0,
    pose="sit",
    mood="",
    style=CAT_STYLE,
    eye=(0, -1, 0.12),
    turn=None,
    nod=0,
    tilt=0,
    k=SCALE,
    phase=None,
    reach=0,
):
    base, dark, mark, _, _ = STYLES[style]
    cream = s.mat("fff8e8", "edc7ac", 0.91, 1, warm=0.7)
    coat = s.mat(base, dark, 1.04, 1, alt=mark, altshadow=mark, warm=0.7)
    pad = s.mat("fc918b", "e56e69", 0, 1, 0.78)
    curl = pose == "curl"
    low = pose in ("loaf", "shiver")
    sit = pose in ("sit", "wave")
    step = pose in ("walk", "enter")
    tuck = pose == "enter"
    stretch = pose == "stretch"
    sniff = pose == "sniff"
    if not mood:
        mood = (
            "sleep"
            if curl
            else "worried" if pose == "shiver" else "happy" if stretch else ""
        )
    if phase is None:
        phase = t * 10.8
    breath = 0.004 * sin(4 * t)
    shake = 0.008 * sin(49 * t) if pose == "shiver" else 0
    start = len(s.verts)
    with at(s, p, rz(yaw), k):
        if curl:
            c = (0.032, -0.045, 0.126)
            size = (0.216, 0.174, 0.13)
            hc = vec(-0.082, 0.122, 0.166)
            if turn is None:
                turn = -0.14
            tilt += 0.17
        elif sit:
            c = (0, -0.031, 0.186)
            size = (0.138, 0.146, 0.193)
            hc = vec(0, 0.061, 0.347)
        else:
            h = 0.123 if low else 0.153 if tuck else 0.207
            c = (0, -0.043, h)
            size = (0.144 if low else 0.117, 0.224 if not stretch else 0.261, 0.125)
            hc = vec(
                0, 0.143 if low else 0.192, 0.174 if low else 0.191 if tuck else 0.255
            )
            if stretch:
                hc = vec(0, 0.223, 0.146)
                c = (0, -0.046, 0.173)
            if sniff:
                hc[2] = 0.2 + 0.016 * sin(10 * t)
                nod -= 0.24 + 0.094 * sin(10 * t)
        hc += vec(shake, 0, breath + (0.009 * cos(phase * 2) if step else 0))
        g = globe(88)
        s.oval(
            c,
            size,
            coat,
            rx(-0.36 if stretch else -0.21 if sit else 0),
            88,
            (
                np.minimum(
                    0.036 - abs(np.sin(g[:, 1] * 11)) * 0.105,
                    g[:, 2] + 0.08 + 0.18 * np.cos(11 * g[:, 1]),
                )
                if style == "A"
                else -1
            ),
        )
        if not curl:
            s.oval(
                (0, hc[1] - 0.028, hc[2] - 0.098),
                (0.093, 0.093, 0.12 if sit else 0.078),
                cream,
            )
            if style == "C":
                for i in (-1, 1):
                    for j in range(5):
                        tuft(
                            s,
                            [i * 0.058, hc[1] + 0.009, hc[2] - 0.07 - j * 0.016],
                            [i * 0.063, 0.02, -0.041],
                            0.028,
                            cream,
                        )
        for i in (-1, 1):
            for front in [0, 1]:
                if (low or curl) and not front:
                    continue
                a = phase + pi * (front + (i < 0))
                x = i * (0.067 if front else 0.088)
                y = (0.12 if front else -0.174) + (0.075 * cos(a) if step else 0)
                z = 0.028 + (0.049 * max(0, sin(a)) if step else 0)
                if front and i == 1:
                    y += reach
                if sit:
                    y = 0.104 if front else -0.003
                    if not front:
                        x = i * 0.113
                        s.oval((x, -0.065, 0.082), (0.066, 0.096, 0.083), coat)
                if low:
                    y = 0.181
                if curl:
                    x, y = i * 0.046 - 0.073, 0.194
                if stretch and front:
                    y = 0.372
                wave = pose == "wave" and i == 1 and front
                if wave:
                    y, z = 0.177, 0.23 + 0.018 * sin(9 * t)
                foot = vec(x, y, z)
                joint = vec(
                    i * 0.074,
                    0.072 if front else -0.164,
                    hc[2] - 0.077 if front else c[2],
                )
                if not curl and not low:
                    pod(s, joint, foot, 0.041, coat)
                with at(s, foot, rx(1.41 if wave else 0)):
                    s.oval((0, 0, 0), (0.042, 0.054, 0.029), cream)
                    s.oval((0, -0.008, -0.026), (0.019, 0.018, 0.004), pad)
                    for j in (-1, 0, 1):
                        s.oval(
                            (j * 0.018, 0.022 - 0.004 * abs(j), -0.019),
                            (0.007, 0.009, 0.005),
                            pad,
                        )
        q = np.linspace(0, 1, 56)
        if curl or low or sit or sniff:
            a = q * (4.07 if curl else 3.48 if low else 2.24)
            path = np.stack(
                [
                    (0.251 if curl else 0.176) * np.sin(a),
                    -(0.22 if not sit else 0.161) * np.cos(a),
                    0.058
                    + 0.053 * (1 - q) ** 6
                    + 0.009 * q * sin(3 * t)
                    + 0.013 * np.sin(2 * a),
                ],
                1,
            )
        else:
            path = np.stack(
                [
                    0.054 * np.sin(3 * t + q * 3) * q * (not tuck),
                    -0.212 - 0.268 * q - 0.076 * np.sin(pi * q),
                    c[2]
                    + (
                        0.305 * q + 0.061 * np.sin(q * 4 + 2 * t) * q
                        if not tuck
                        else -0.072 * q
                    ),
                ],
                1,
            )
        rad = (0.041 + (0.036 * np.sin(pi * q) if style == "C" else 0)) * (
            1 - 0.63 * ease_array(q)
        )
        # A continuous tube, with markings interpolated along its arc.
        tg = unit(np.gradient(path, axis=0))
        b = unit(np.cross(tg, [0, 0, 1] if curl or low or sit or sniff else [1, 0, 0]))
        a = np.arange(20) * pi / 10
        normals = (
            b[:, None] * np.cos(a)[None, :, None]
            + np.cross(tg, b)[:, None] * np.sin(a)[None, :, None]
        )
        tube = path[:, None] + normals * rad[:, None, None]
        for sl, m in [(slice(0, 46), coat), (slice(45, None), cream)]:
            s.mesh(
                tube[sl],
                normals[sl],
                lattice(len(q[sl]), 20),
                m,
                np.repeat(-np.sin(6 * pi * q[sl]), 20) if style != "B" else -1,
            )
        s.oval(path[-1], (rad[-1],) * 3, cream)
        view = s.transform.T @ unit(np.array(eye)) / k
        if turn is None:
            ang = np.arctan2(view[0], view[1])
            turn = (
                -np.sign(ang)
                * min(0.78, abs(ang) * 0.41)
                * (1 - ease(abs(ang), 2, 2.85))
                * (0.49 if tuck else 1)
            )
        if not tuck:
            nod += 0.54 * view[2] + 0.023 * sin(4 * t)
        R = rz(turn) @ rx(nod) @ ry(tilt + (0.027 * sin(3 * t) if not tuck else 0))
        hi = len(s.verts)
        with at(s, hc, R, 0.91 if tuck else 1):
            face(s, style, t, mood, R.T @ view, tuck)
        s.heads = getattr(s, "heads", []) + [
            np.concatenate([v[:, :3] for v in s.verts[hi:]])
        ]
    return np.concatenate([v[:, :3] for v in s.verts[start:]])


def ease_array(q):
    a = np.clip((q - 0.91) / 0.09, 0, 1)
    return a * a * (3 - 2 * a)
