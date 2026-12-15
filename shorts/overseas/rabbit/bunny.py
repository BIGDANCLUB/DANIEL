"""RB-006. Shared skeleton. Local forward +Y, ground Z=0."""

import os
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/rabbit"
LOOK = W / "look"
OUT = W.parent / "out"
FRAMES = W.parent / "frames_rb"
for folder in (W, LOOK, OUT, FRAMES, W / "voice"):
    folder.mkdir(exist_ok=True, parents=True)
os.environ.setdefault("TMPDIR", str(W))
for other in ["birdhouse", "catshelter", "hamster"]:
    sys.path.append(str(HERE.parent / other))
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

RABBIT_STYLE = "B"
FRIEND_STYLE = "A"
STYLES = {
    "A": ("b79d99", "866c75", 0.036, "Pebble • Lop"),
    "B": ("474359", "2b263d", 0.042, "Pip • Dutch"),
    "C": ("ffe9af", "e7bf96", 0.034, "Puff • Lionhead"),
}
K = 0.59


@lru_cache(None)
def head(style):
    skin = Skin()
    skin.oval((0, 0, 0.002), (0.146, 0.123, 0.128))
    for i in (-1, 1):
        skin.oval(
            (i * 0.072, 0.016, -0.034),
            (0.087 if style == "A" else 0.079, 0.102, 0.078),
            0.035,
        )
        skin.oval((i * 0.024, 0.109, -0.041), (0.044, 0.037, 0.04), 0.017)
    skin.oval((0, 0.062, -0.068), (0.064, 0.058, 0.041))
    p, n, f = skin.build(0.0046)
    x, y, z = p.T
    if style == "B":
        white = np.minimum(
            y + 0.036,
            -z
            - 0.066
            + 0.028 * (x / 0.15) ** 2
            + 0.206 * np.exp(-((x / (0.049 - 0.12 * z)) ** 2)),
        )
    elif style == "A":
        white = np.minimum(
            y + 0.04,
            -z
            - 0.044
            + 0.046 * (x / 0.15) ** 2
            + 0.10 * np.exp(-(((x + 0.011) / 0.043) ** 2)),
        )
    else:
        white = np.minimum(
            y + 0.04,
            -z - 0.038 + 0.031 * (x / 0.15) ** 2 + 0.035 * np.exp(-((x / 0.073) ** 2)),
        )
    return skin, p, n, f, white


@lru_cache(None)
def features(style, i):
    skin = head(style)[0]

    def point(x, z):
        return surface(skin, i * x, z) + [0, 0.002, 0]

    a, b = np.mgrid[0:1:6j, 0 : 2 * pi : 32j]
    q = np.linspace(0, 1, 19)
    return (
        point(0.074, -0.003),
        point(0.098 + 0.021 * a * np.cos(b), -0.055 + 0.010 * a * np.sin(b)),
        point(0.024 * q, -0.052 - 0.008 * np.sin(pi * q) + 0.005 * q * q),
        point(0.022 * q, -0.053 - 0.009 * q * q),
        point(0.065, -0.061),
    )


def ears(s, i, style, t, mood, fold, hot):
    base, shade, *_ = STYLES[style]
    twitch = max(0, cos(t * 3.9 + i)) ** 12 * sin(22 * t)
    droop = (1 - 0.88 * fold) * (
        (mood == "worried") * 0.48 + (mood == "sleep") * 0.52 + (mood == "bored") * 0.32
    )
    h, a = np.mgrid[0:1:42j, 0 : 2 * pi : 37j]
    h, a = h[:, :-1], a[:, :-1]
    r = np.sin(pi * h) ** 0.49 * (0.82 + 0.38 * h)
    if style == "A":
        # The arc at the root rolls over into the soft, hanging lobe.
        x = i * (
            0.079 + 0.105 * (1 - (1 - h) ** 3) + 0.012 * h * twitch + 0.038 * h * droop
        )
        z = 0.069 + 0.068 * np.sin(h * pi * 1.37) - (0.132 - 0.107 * fold) * h
        y = -0.024 + 0.055 * h - 0.11 * fold * h
        grid = np.stack([x + 0.055 * r * np.cos(a), y + 0.04 * r * np.sin(a), z], -1)
        inside = np.minimum.reduce([np.sin(a) - 0.79, h - 0.38, 0.89 - h])
    else:
        spread = (
            0.17 + 0.064 * i + 0.10 * twitch + 0.024 * sin(t * 4 + i) + droop * 0.47
        )
        if style == "C":
            spread += 0.16
        if mood == "surprise":
            spread *= 0.38
        R = (
            ry(i * spread)
            @ rx(0.08 + fold * 1.39 + droop + 0.042 * sin(t * 4 + i))
            @ rz(-i * 0.28)
        )
        grid = np.stack(
            [
                0.049 * r * np.cos(a),
                0.031 * r * np.sin(a) + 0.016 * np.sin(h * pi),
                h * (0.286 if style == "B" else 0.254),
            ],
            -1,
        )
        grid = grid @ R.T + [i * 0.052, -0.019, 0.073]
        inside = np.minimum.reduce([np.sin(a) - 0.766, h - 0.15, 0.915 - h])
    s.surface(
        grid,
        s.mat(
            base, shade, 1.05, 71, alt="ff686d" if hot else "ffa5af", altshadow="d5647d"
        ),
        mask=inside.ravel(),
    )


def face(s, style, t, mood, view, fold, chew, hot):
    base, shade, r, _ = STYLES[style]
    coat = s.mat(base, shade, 1.11, 71, alt="fffaf1", altshadow="e9d3cb")
    ink = s.mat("28182a", width=0, group=71, lit=1, cast=False)
    pink = s.mat("ff948e", "e37778", 0, 71, 0.82, False)
    _, p, n, f, mask = head(style)
    s.mesh(p, n, f, coat, mask)
    if style == "C":
        for j in range(19):
            a = j * 2 * pi / 19
            c, d = sin(a), cos(a)
            s.oval(
                (0.129 * c, -0.004, 0.112 * d),
                (0.043, 0.086, 0.056 + 0.01 * cos(8 * a)),
                coat,
                ry(a),
                24,
            )
            tuft(
                s,
                (0.145 * c, 0.02, 0.127 * d),
                (0.047 * c + 0.015 * d, 0.01, 0.047 * d - 0.015 * c),
                0.023,
                coat,
            )
        for j in range(3):
            tuft(
                s,
                (0.03 * (j - 1), 0.067, 0.11),
                (0.029, 0.027, -0.05 - 0.017 * (j % 2)),
                0.026,
                coat,
            )
    blink = max(0, 1 - abs((t + 0.48) % 3.15 - 1.98) / 0.113)
    jaw = 0.009 * chew * sin(19 * t)
    q = np.linspace(0, 1, 14)
    for i in (-1, 1):
        ears(s, i, style, t, mood, fold, hot)
        eye, blush, smile, frown, dot = features(style, i)
        s.surface(blush, pink)
        near = i * view[0]
        if near > -0.72:
            R = rz(-i * (0.43 + 0.65 * ease(near, 0.39, 1))) @ rx(
                0.65 * max(0, view[2])
            )
            with at(s, eye + [0, 0.004, 0], R):
                rad = r * (1 + 0.095 * (mood == "surprise"))
                close = max(blink, 0.58 if mood == "bored" else 0)
                if style == "B" and mood not in ("sleep", "happy") and blink < 0.78:
                    s.oval(
                        (0, -0.002, 0),
                        (rad * 1.086, 0.015, rad * 1.142 * (1 - close)),
                        s.mat("ffd79f", width=0, lit=1, group=71),
                        n=32,
                    )
                eyes(s, i, (0, 0.002, 0), 0, rad, mood, close)
        if mood != "surprise":
            s.line(
                (frown if mood in ["worried", "bored"] else smile)
                + [jaw, 0.001, -abs(jaw) * 0.43],
                0.0022,
                ink,
            )
        if near > -0.72:
            for j in (-1, 1):
                s.line(
                    dot
                    + np.stack(
                        [
                            i * (0.005 + 0.089 * q),
                            0.004 - 0.021 * q,
                            j * (0.004 + 0.012 * q) - 0.008 * q * q,
                        ],
                        1,
                    ),
                    0.0016 - 0.00115 * q,
                    ink,
                )
    z = -0.033 + 0.0031 * sin(26 * t) * (0.55 + 0.45 * cos(5 * t))
    g = globe(28)
    point = g * [0.015, 0.009, 0.009]
    point[:, 0] *= 1 + 0.5 * g[:, 2]
    s.mesh(
        point + [0, 0.146, z],
        g,
        lattice(15, 28),
        s.mat("ff7c88", "c75468", 0.49, 4, 0.46),
    )
    s.oval(
        (0.004, 0.154, z + 0.003),
        (0.004, 0.0015, 0.002),
        s.mat("fff2dd", width=0, lit=1),
    )
    s.line([(0, 0.148, z - 0.004), (jaw, 0.148, -0.054 - abs(jaw) * 0.43)], 0.0018, ink)
    if mood in ["happy", "surprise"] or chew:
        s.oval((jaw, 0.144, -0.064), (0.012, 0.005, 0.011 + abs(jaw) * 0.45), ink)
        if mood == "happy" or chew:
            s.oval((jaw, 0.148, -0.069), (0.009, 0.002, 0.006), pink)
    if chew == 1:
        s.line(
            [
                (jaw, 0.151, -0.063),
                (jaw + 0.045, 0.184, -0.059 + jaw),
                (jaw + 0.136, 0.21, -0.032 + 2 * jaw),
            ],
            0.004,
            s.mat("b5bf47", width=0.4),
        )


def rabbit(
    s,
    p=(0, 0, 0),
    yaw=pi,
    t=0,
    style=RABBIT_STYLE,
    eye=(0, -1, 0.1),
    mood="",
    turn=None,
    tilt=0,
    nod=0,
    rise=0,
    flop=0,
    roll=0,
    fold=0,
    chew=0,
    lift=0,
    groom=0,
    leap=0,
    twist=0,
    hot=False,
    k=K,
    crouch=0,
):
    """Rise and flop interpolate from a seated pose. Leap is the flight envelope."""
    base, shade, *_ = STYLES[style]
    cream = s.mat("fff9ee", "e7d1c8", 0.97, 1)
    coat = s.mat(base, shade, 1.02, 1, alt="fff9ee", altshadow="e7d1c8")
    start = len(s.verts)
    root = p
    if roll:
        # Roll around the spine, with the weight settling onto the outer thigh.
        center = vec(0, 0, 0.14)
        root = p + k * (center - rz(yaw) @ ry(roll) @ center)
    with at(s, root, rz(yaw) @ ry(twist + roll), k):
        breath = 0.004 * sin(4.6 * t)
        hc = vec(
            0,
            0.139 - 0.106 * rise + 0.09 * flop + 0.065 * leap,
            0.285
            + 0.161 * rise
            - 0.138 * flop
            + breath
            - 0.027 * leap
            - 0.043 * bool(chew)
            - 0.093 * crouch,
        )
        hip = vec(0, -0.068 + 0.019 * rise, 0.157 - 0.031 * flop + 0.014 * rise)
        body = vec(
            0,
            -0.035 + 0.034 * rise,
            0.161 + 0.075 * rise - 0.045 * flop + breath * 0.53,
        )
        g = globe(48)
        s.oval(
            body,
            (
                0.149 if style == "A" else 0.138,
                0.207 - 0.079 * rise + 0.041 * flop + 0.027 * leap,
                0.151 + 0.074 * rise - 0.038 * flop,
            ),
            coat,
            rx(0.21 * (1 - flop)),
            48,
            np.maximum(g[:, 1] - 0.19, -g[:, 2] - 0.64),
        )
        s.oval(
            (0, hc[1] - 0.065, hc[2] - 0.080 + 0.074 * flop + 0.025 * crouch),
            (0.111, 0.121, 0.117 + 0.051 * rise),
            cream,
            n=32,
        )
        s.oval(
            hip + [0, -0.183 - 0.013 * flop + 0.045 * rise, 0.023 + 0.017 * sin(6 * t)],
            (0.068, 0.068, 0.068),
            cream,
            n=32,
        )
        for i in (-1, 1):
            z = max(0, lift * i) * 0.062
            s.oval(
                hip + [i * 0.103, 0, -0.04 + z * 0.27],
                (0.08, 0.127, 0.109 - 0.031 * flop),
                coat,
                rx(-0.22),
                32,
            )
            foot = vec(
                i * (0.124 - 0.044 * flop),
                -0.026 - 0.258 * flop - 0.136 * leap,
                0.038 + z + 0.01 * leap + 0.02 * flop,
            )
            if flop + leap > 0.4:
                pod(s, hip + [i * 0.1, -0.034, -0.03], foot, 0.044, coat)
            s.oval(
                foot, (0.049, 0.114, 0.038), cream, rz(-i * 0.14) @ rx(-0.1 * flop), 32
            )
            front = vec(
                i * 0.055,
                0.131 + 0.168 * flop + 0.08 * groom + 0.095 * leap,
                0.037 + 0.231 * rise + 0.177 * groom + 0.03 * leap,
            )
            pod(
                s,
                (i * 0.068, 0.065, 0.161 + 0.138 * rise - 0.056 * flop),
                front,
                0.038,
                cream,
            )
            s.oval(
                front, (0.045, 0.062, 0.037), cream, rx(-0.69 * rise + 0.4 * groom), 26
            )
        view = s.transform.T @ unit(np.array(eye)) / k
        if turn is None:
            a = np.arctan2(view[0], view[1])
            turn = (
                -np.sign(a)
                * min(0.79, abs(a) * (0.43 + 0.19 * flop))
                * (1 - ease(abs(a), 2, 2.75))
            )
        nod += (
            0.54 * view[2]
            + 0.023 * sin(4 * t)
            - 0.19 * bool(chew)
            - 0.21 * groom
            - 0.18 * flop
            - 0.088 * crouch
        )
        R = rz(turn) @ rx(nod) @ ry(tilt + 0.025 * sin(t * 3) + 0.21 * flop - 0.39 * roll)
        hi = len(s.verts)
        with at(s, hc, R):
            face(s, style, t, mood, R.T @ view, max(fold, flop * 0.63), chew, hot)
        if roll:
            for v in s.verts[start:hi]:
                v[:, 2] = np.maximum(v[:, 2], p[2])
        # Bend soft tips along the floor when rolling onto one side.
        if flop or fold:
            for v in s.verts[hi:]:
                v[:, 2] = np.maximum(v[:, 2], p[2] + 0.001)
        h = np.concatenate([v[:, :3] for v in s.verts[hi:]])
        s.heads = getattr(s, "heads", []) + [h]
    return np.concatenate([v[:, :3] for v in s.verts[start:]])
