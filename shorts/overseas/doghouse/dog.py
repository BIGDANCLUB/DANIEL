"""Pembroke rig. +Y is nose direction, Z up. Joint positions in metres."""

import ctypes as ct
from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from look import I, native, ptr, rx, ry, rz, unit, vec

POSES = ("stand", "walk", "sit", "down", "curl", "chin", "look", "shiver", "drink")
HONEY = "f7a13a"
GINGER = "d7692c"
MILK = "fff5dd"
BISCUIT = "e5bfa6"


class Skin:
    def __init__(self):
        self.b = []

    def oval(self, p, r, k=0.024, R=I):
        self.b.append(np.r_[p, p, r, R.T.ravel(), k])

    def bone(self, p, q, r, s, k=0.025):
        self.b.append(np.r_[p, q, r, s, 0, I.ravel(), k])

    def build(self, h):
        b = np.array(self.b, np.float32)
        rad = b[:, 6:9].max(axis=1, keepdims=True) + 0.035
        o = np.min(np.minimum(b[:, :3], b[:, 3:6]) - rad, axis=0)
        extent = np.max(np.maximum(b[:, :3], b[:, 3:6]) + rad, axis=0) - o
        dims = np.ceil(extent / h).astype(int) + 2
        capacity = int(np.prod(dims))
        v = np.empty((capacity, 6), np.float32)
        f = np.empty((capacity * 6, 3), np.int32)
        nf = ct.c_int()
        n = native.skin(
            ptr(b),
            len(b),
            ptr(o),
            *map(int, dims),
            ct.c_float(h),
            ptr(v),
            ptr(f),
            ct.byref(nf),
        )
        v = v[:n].copy()
        f = f[: nf.value].copy()
        # Relax the grid without erasing the ankles or corners of the mouth.
        a = f.ravel()
        b = f[:, [1, 2, 0]].ravel()
        weights = np.bincount(a, minlength=n).clip(min=1)
        for _ in range(2):
            for j in range(6):
                v[:, j] = (
                    0.38 * v[:, j]
                    + 0.62 * np.bincount(a, weights=v[b, j], minlength=n) / weights
                )
        return v[:, :3], unit(v[:, 3:]), f


@lru_cache(None)
def skull(h):
    s = Skin()
    s.oval((0, 0, 0.005), (0.121, 0.106, 0.112))
    for side in [-1, 1]:
        s.oval((side * 0.065, 0.022, -0.033), (0.067, 0.079, 0.059), 0.031)
    s.oval((0, 0.06, -0.068), (0.067, 0.086, 0.038), 0.026)
    for side in [-1, 1]:
        s.oval((side * 0.023, 0.112, -0.041), (0.046, 0.057, 0.035), 0.014)
    return s, s.build(h)


def surface(s, x, z, polar=False):
    """Project markings onto blended skull, including the projecting snout."""
    x, z = np.broadcast_arrays(x, z)
    a = np.zeros_like(x)
    b = a + 0.21
    u, v = (np.sin(x), np.cos(x)) if polar else (0, 1)
    for _ in range(17):
        y = (a + b) * 0.5
        p = np.stack([u * y if polar else x, v * y, z], -1)
        d = 1
        for bone in s.b:
            r = bone[6:9]
            l = (p - bone[:3]) / r
            k = np.sqrt((l * l).sum(-1))
            q = k * (k - 1) / np.maximum(np.sqrt(((l / r) ** 2).sum(-1)), 1e-7)
            d = (
                np.minimum(d, q)
                - 0.25 * np.maximum(bone[-1] - abs(d - q), 0) ** 2 / bone[-1]
            )
        a = np.where(d < 0, y, a)
        b = np.where(d < 0, b, y)
    return p


def ear(sc, side, angle, tip, coat, colors=None):
    # The pinna curls toward the face. Its raised rim surrounds a recessed lining.
    origin = (
        vec(side * 0.087, -0.021, 0.075) if colors else vec(side * 0.072, -0.025, 0.059)
    )
    R = ry(side * angle) @ rx(tip) @ rz(-side * 0.24)
    t, a = np.mgrid[0:1:63j, 0 : 2 * pi : 113j]
    a = a[:, :-1]
    t = t[:, :-1]
    w = 0.074 * np.sin(pi * t) ** 0.44 * (1.18 - 0.77 * t)
    x = w * np.cos(a)
    z = t * (0.157 if colors else 0.173)
    y = (
        (0.029 * np.sin(a) - 0.019 * np.maximum(0, np.sin(a)) ** 4)
        * np.sin(pi * t) ** 0.45
        + 0.012 * np.sin(t * pi)
        - 0.009 * t
    )
    grid = np.stack([x, y, z], -1) @ R.T + origin
    pink = np.minimum(
        np.sin(a) - 0.681, 0.33 - 1.88 * (t - 0.51) ** 2 - 0.10 * (0.5 - t)
    )
    pink = np.minimum(pink, t - 0.175 - 0.07 * np.sin(a))
    sc.surface(
        grid,
        sc.mat(
            *(colors or (HONEY, GINGER)),
            1.08,
            1,
            alt="ffab8d",
            altshadow="db6652",
            warm=0.59,
        ),
        mask=pink.ravel(),
    )


@lru_cache(36)
def marking(h, shape, x, z):
    return surface(
        skull(h)[0], np.frombuffer(x).reshape(shape), np.frombuffer(z).reshape(shape)
    )


def face(sc, blink, ears, mouth, tongue, h, gaze=(0, 0), worried=False):
    s, (p, n, f) = skull(h)
    coat = sc.mat(HONEY, GINGER, 1.13, 71, alt=MILK, altshadow=BISCUIT, warm=0.65)
    x, y, z = p.T
    mark = (
        -0.037
        + 0.018 * (np.abs(x) / 0.125) ** 1.8
        + 0.039 * np.exp(-((x / 0.043) ** 2)) * np.clip((y - 0.04) * 28, 0, 1)
        - z
    )
    mark = np.minimum(mark, (y + 0.064 + z * 0.16) * 0.67)
    sc.mesh(p, n, f, coat, mark)
    black = sc.mat("271927", "251a27", 0, 71, 0.94)

    def on(x, z, d=0.001):
        a, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        q = marking(h, a.shape, a.tobytes(), b.tobytes()).copy()
        q[..., 1] += d
        return q

    def patch(x, z, w, r, m, depth=0.001, tilt=0):
        t, a = np.mgrid[0:1:6j, 0 : 2 * pi : 49j]
        a = a[:, :-1]
        t = t[:, :-1]
        X = x + w * t * np.cos(a)
        Z = z + r * t * np.sin(a) + tilt * (X - x)
        sc.surface(on(X, Z, depth), m)

    for i, side in enumerate([-1, 1]):
        ear(sc, side, *ears[i], coat)
        X = side * 0.065
        Z = 0.015
        t = np.linspace(-1, 1, 29)
        # brows and cream cheek spots
        patch(
            X * 1.04,
            0.050,
            0.016,
            0.007,
            sc.mat("ffdc94", "f49b51", 0, 71, warm=0.7),
            0.001,
            side * (-0.37 if worried else -0.11),
        )
        patch(
            side * 0.087,
            -0.022,
            0.018,
            0.0075,
            sc.mat("ffab79", "e78460", 0, 71, warm=0.67),
            0.0012,
            -side * 0.08,
        )
        op = 1 - blink
        if op > 0.035:
            a, b = np.mgrid[-1:1:31j, -1:1:33j]
            dx = 0.022 * b * np.sqrt(np.maximum(0, 1 - a * a))
            dz = 0.024 * a * op + (1 - op) * 0.005 * (1 - (dx / 0.02) ** 2)

            def eye(dx, dz, depth, X=X, Z=Z, op=op):
                base = on(X + dx, Z + dz, depth)
                base[..., 1] += 0.0065 * (
                    1 - (dx / 0.021) ** 2 - ((dz - 0.003 * (1 - op)) / 0.025) ** 2
                )
                return base

            sc.surface(
                eye(dx, dz, 0.002),
                sc.mat(
                    "291c27", "281923", 0, 71, 0.93, alt="8b4423", altshadow="7d3520"
                ),
                False,
                (-dz - 0.009).ravel(),
            )

            def dot(cx, cz, w, r, m, d, op=op):
                t, a = np.mgrid[0:1:6j, 0 : 2 * pi : 33j]
                a = a[:, :-1]
                t = t[:, :-1]
                sc.surface(
                    eye(cx + t * w * np.cos(a), cz + t * r * np.sin(a) * op, d), m
                )

            dot(
                0.002 * gaze[0],
                0.002 * op + 0.002 * gaze[1],
                0.016,
                0.020,
                sc.mat("1a1320", width=0, group=71, lit=0.95),
                0.003,
            )
            white = sc.mat("ffffff", width=0, group=71, lit=1, cast=False)
            dot(0.006, 0.009 * op, 0.0066, 0.0069, white, 0.004)
            dot(-0.007, -0.009 * op, 0.0028, 0.003, white, 0.004)
        path = on(
            X + 0.022 * t,
            Z + (0.024 * op + 0.005 * (1 - op)) * np.sqrt(1 - t * t),
            0.0024,
        )
        if op > 0.035:
            path = eye(
                0.021 * t, (0.024 * op + 0.005 * (1 - op)) * np.sqrt(1 - t * t), 0.0024
            )
        sc.line(path, 0.0006 + (0.0024 + 0.0009 * blink) * (1 - t * t) ** 0.45, black)
        for x0, z0 in [(0.039, -0.040), (0.052, -0.047), (0.036, -0.052)]:
            patch(
                side * x0,
                z0,
                0.0022,
                0.002,
                sc.mat("b76b41", width=0, group=71, lit=0.65),
                0.001,
            )
    # Tapered triangular nose, central highlight and nostrils.
    a, t = np.mgrid[-pi / 2 : pi / 2 : 33j, 0 : 2 * pi : 65j]
    a = a[:, :-1]
    t = t[:, :-1]
    nose = np.stack(
        [
            0.027 * np.cos(a) * np.cos(t) * (1 + 0.43 * np.sin(a)),
            0.166 + 0.019 * np.cos(a) * np.sin(t),
            -0.026 + 0.018 * np.sin(a),
        ],
        -1,
    )
    sc.surface(nose, sc.mat("332737", "201925", 0.55, 7, lit=0.42))
    sc.oval(
        (0.005, 0.180, -0.016),
        (0.010, 0.002, 0.003),
        sc.mat("827180", width=0, lit=0.9),
        n=24,
    )
    for side in [-1, 1]:
        sc.oval((0.016 * side, 0.181, -0.026), (0.004, 0.002, 0.003), black)
    t = np.linspace(-1, 1, 81)

    def smile(t):
        if worried:
            return -0.060 - 0.012 * np.abs(t) ** 0.68
        return -0.059 - 0.009 * np.sin(np.abs(t) * pi) + 0.012 * t**4

    mid = smile(t)

    def lip(t, z, d):
        xy = surface(s, t * 0.77, z, True)
        xy[..., :2] *= 1 + d
        return xy

    if mouth:
        u, t0 = np.mgrid[0:1:12j, -1:1:81j]
        z = smile(t0) - u * 0.031 * mouth * (1 - t0**2) ** 1.4
        sc.surface(lip(t0, z, 0.011), sc.mat("4e2231", "421e2d", 0, 71, 0.77), False)
    sc.line(lip(t, mid, 0.022), 0.001 + 0.0011 * (1 - t**4), black)
    sc.line(on(t * 0, -0.039 - (t + 1) * 0.010, 0.002), 0.0016, black)
    if tongue:
        t, a = np.mgrid[0:1:26j, 0 : 2 * pi : 41j]
        t = t[:, :-1]
        a = a[:, :-1]
        w = 0.019 * (1 + 0.20 * t) * np.sqrt(1 - np.maximum(0, (t - 0.52) / 0.48) ** 2)
        tip = np.stack(
            [
                w * np.cos(a),
                0.139 + 0.033 * np.sin(t * 1.83) + 0.006 * np.sin(a),
                -0.067 - t * 0.050 * tongue,
            ],
            -1,
        )
        sc.surface(tip, sc.mat("ff8291", "d74767", 0.45, 8, lit=0.85, warm=0.75))
        u = np.linspace(0.20, 0.61, 18)
        sc.line(
            np.stack(
                [u * 0, 0.146 + 0.033 * np.sin(u * 1.83), -0.067 - u * 0.050 * tongue],
                1,
            ),
            0.0009,
            sc.mat("bc3d55", width=0, group=8, lit=0.9),
        )


@dataclass
class Rig:
    hip: np.ndarray
    shoulder: np.ndarray
    head: np.ndarray
    axes: tuple
    paws: dict
    blink: float = 0
    ears: tuple = ((0.36, 0), (0.36, 0))
    mouth: float = 1
    tongue: float = 0.95
    wag: float = 0
    worried: bool = False
    fold: float = 0
    tail: float = 0.35
    feet: dict | None = None
    gaze: tuple = (0, 0)


def pose(name="stand", time=0):
    if name not in POSES:
        raise ValueError(name)
    hip = vec(0, -0.164, 0.209)
    shoulder = vec(0, 0.148, 0.224)
    head = vec(0, 0.224, 0.371)
    paws = {
        (front, s): vec(s * 0.071, 0.17 if front else -0.169, 0)
        for front in [0, 1]
        for s in (-1, 1)
    }
    r = Rig(hip, shoulder, head, (I, I, I), paws, wag=0.35 * sin(9 * time))
    if name == "sit":
        hip[:] = [0, -0.134, 0.111]
        shoulder[:] = [0, 0.089, 0.222]
        head[:] = [0, 0.133, 0.383]
        for s in (-1, 1):
            paws[0, s] = vec(0.104 * s, -0.042, 0)
            paws[1, s] = vec(0.063 * s, 0.137, 0)
        r.axes = (I, I, ry(0.12) @ rx(0.09))
        r.fold = 0.85
    if name in ("down", "curl", "chin"):
        hip[2] = 0.108
        shoulder[2] = 0.115
        head[:] = [0, 0.245, 0.222]
        for s in (-1, 1):
            paws[0, s] = vec(0.103 * s, -0.073, 0)
            paws[1, s] = vec(0.067 * s, 0.295, 0)
        r.fold = 1
        r.tongue = 0
        r.mouth = 0.4
    if name == "chin":
        head[:] = [0, 0.298, 0.132]
        r.blink = 1
        r.axes = (I, I, rx(-0.08))
        r.mouth = 0
    if name == "curl":
        hip[:] = [-0.090, -0.080, 0.111]
        shoulder[:] = [-0.044, 0.105, 0.115]
        head[:] = [0.117, 0.005, 0.154]
        r.axes = (rz(0.35), rz(-1.48), rz(-3.63) @ rx(0.013))
        for s in (-1, 1):
            paws[0, s] = vec(0.016 + 0.043 * s, -0.061, 0)
            paws[1, s] = vec(0.084, 0.055 + s * 0.042, 0)
        r.blink = 1
        r.mouth = 0
        r.ears = ((0.50, 0.45), (0.31, 0.22))
    if name == "look":
        head[:] = [0, 0.186, 0.395]
        r.axes = (I, I, rz(0.12) @ rx(0.74))
        r.ears = ((0.31, 0.02), (0.51, 0.21))
    if name == "shiver":
        r.blink = 0.7
        r.mouth = 0
        r.tongue = 0
        r.worried = True
        shoulder[:] = [0.007 * sin(time * 53), 0.142, 0.198]
        head[:] = [0.005 * sin(time * 53), 0.235, 0.299]
        r.axes = (I, I, rx(-0.24))
        r.ears = ((0.85, 0.64), (0.96, 0.42))
        r.tail = -0.42
    if name == "drink":
        shoulder[2] = 0.191
        head[:] = [0, 0.312, 0.234]
        r.axes = (I, I, rx(-0.65))
        r.tongue = 0.78 + 0.25 * cos(21 * time)
        r.blink = 0.3
    if name == "walk":
        for (front, side), p in paws.items():
            a = 0.69 + time * 12 + (1 - front) * pi + side * pi / 2
            p[1] += 0.092 * sin(a)
            p[2] += 0.051 * max(0, cos(a))
        r.ears = ((0.28, 0), (0.49, 0.11))
    return r


def dog(
    sc, r=None, at=(0, 0, 0), yaw=0, h=0.004, support=None, *, style="NOW", acting=None
):
    r = r or pose()
    puppy = style != "NOW"
    if puppy:
        from pup import STYLES, locks, face as puppy_face

        gold_color, dark = STYLES[style][-2:]
        acting = acting or {}
    A, B, C = r.axes
    old = sc.origin, sc.transform
    root = sc.origin + sc.transform @ at
    R = sc.transform @ rz(yaw)
    sc.origin = root
    sc.transform = R
    hp, sh, hd = r.hip, r.shoulder, r.head
    s = Skin()
    s.oval(hp, (0.142, 0.145, 0.131) if puppy else (0.119, 0.135, 0.108), R=A)
    chest = sh + vec(0, 0, 0.001)
    s.oval(chest, (0.128, 0.137, 0.133) if puppy else (0.112, 0.13, 0.113), R=B)
    mid = (sh + hp) * 0.5
    if A[:, 1] @ B[:, 1] < 0.6:
        mid += 0.054 * (A[:, 1] - B[:, 1])
    for p in [(hp + mid) * 0.5, mid, (sh + mid) * 0.5]:
        s.oval(
            p + vec(0, 0, 0.008),
            (0.122, 0.118, 0.119) if puppy else (0.103, 0.108, 0.097),
            0.042,
        )
    neck = hd - C[:, 1] * 0.036
    s.bone(sh, neck, 0.107, 0.089, 0.042)
    tail = hp - A[:, 1] * 0.118 + vec(0, 0, 0.049)
    s.bone(
        tail,
        tail - A @ rz(r.wag) @ rx(-r.tail)[:, 1] * getattr(r, "tail_length", 0.052),
        0.046,
        0.033,
        0.018,
    )
    for (front, side), sole in r.paws.items():
        T = B if front else A
        p = (sh if front else hp) + T[:, 0] * side * 0.068
        pad = r.feet[front, side] if r.feet else T
        wrist = sole - T[:, 1] * 0.019 + vec(0, 0, 0.046 if front else 0.059)
        if front:
            elbow = (
                p
                - T[:, 1] * (0.032 + 0.022 * (1 - min(1, sh[2] / 0.22)))
                + vec(0, 0, -0.085)
            )
            elbow[2] = max(0.045, elbow[2])
            s.bone(p, elbow, 0.058, 0.042, 0.033)
            s.bone(
                elbow, wrist, 0.05 if puppy else 0.042, 0.040 if puppy else 0.033, 0.019
            )
        else:
            knee = (
                p
                + T[:, 1] * (0.039 + 0.043 * r.fold)
                + vec(0.021 * r.fold * side, 0, -0.066)
            )
            knee[2] = max(0.061, knee[2])
            heel = wrist - T[:, 1] * (0.023 + 0.062 * r.fold)
            s.bone(p, knee, 0.069, 0.052, 0.032)
            s.bone(knee, heel, 0.049, 0.034, 0.014)
            s.bone(heel, wrist, 0.032, 0.029, 0.011)
        s.bone(wrist, sole + vec(0, 0, 0.028), 0.032, 0.031, 0.012)
        s.oval(
            sole + pad @ vec(0, 0.012, 0.027),
            (0.048, 0.054, 0.035) if puppy else (0.041, 0.050, 0.030),
            0.013,
            pad,
        )
        for j in [-1, 0, 1]:
            s.oval(
                sole + pad @ vec(0.023 * j, 0.047 - 0.007 * abs(j), 0.019),
                (0.020, 0.028, 0.024) if puppy else (0.017, 0.026, 0.021),
                0.004,
                pad,
            )
    p, n, f = s.build(h)
    # Flatten pads on the local support plane, retaining lift on swing legs.
    for key, sole in r.paws.items():
        near = np.sum((p[:, :2] - sole[:2]) ** 2, axis=1) < 0.076**2
        if r.feet:
            normal = r.feet[key][:, 2]
            p[near, 2] = np.maximum(
                p[near, 2], sole[2] - (p[near, :2] - sole[:2]) @ normal[:2] / normal[2]
            )
        else:
            p[near, 2] = np.maximum(p[near, 2], sole[2])
    floor = support(p) if support else 0
    p[:, 2] = np.maximum(p[:, 2], floor)
    x, y, z = ((p - sh) @ B).T
    u, v, w = ((p - hp) @ A).T
    bib = np.maximum(
        y + 0.012 - z * 0.50 + 0.036 * np.cos(24 * x),
        -z - 0.074 + 0.007 * np.sin(14 * y),
    )
    rear = (
        0.081
        - (
            (v + 0.134) ** 2
            + (w + 0.046 - 0.022 * np.sin(abs(u) * 29)) ** 2
            + u**2 * 0.40
        )
        ** 0.5
    )
    mark = np.maximum.reduce(
        [bib, rear, 0.082 + floor - p[:, 2] + 0.008 * np.sin(y * 39)]
    )
    coat = sc.mat(HONEY, GINGER, 1.13, 1, alt=MILK, altshadow=BISCUIT, warm=0.65)
    if puppy:
        coat = sc.mat(
            gold_color, dark, 1.13, 1, alt="fff6e1", altshadow="eac3a7", warm=0.67
        )
        sc.mesh(p, n, f, coat, np.maximum(mark, rear + 0.019))
        locks(sc, r, style, coat)
    else:
        sc.mesh(p, n, f, coat, mark)
    # Woven collar and brass tag, aligned to the neck.
    axis = unit(neck - sh)
    U = unit(np.cross(B[:, 1], axis))
    V = np.cross(axis, U)
    center = sh + (neck - sh) * (0.31 if puppy else 0.41)
    t = np.arange(65) * 2 * pi / 64
    normal_floor = float(support(center[None, :])[0]) if support else 0
    center[2] = max(center[2], normal_floor + (0.148 if puppy else 0.124))
    band = np.array(
        [
            center
            + axis * k
            + rad
            * (1.175 if puppy else 1)
            * (np.cos(t[:, None]) * U + np.sin(t[:, None]) * V)
            for k, rad in [
                (-0.023, 0.102),
                (-0.020, 0.119),
                (0.020, 0.119),
                (0.023, 0.102),
            ]
        ]
    )
    sc.surface(band, sc.mat("0cc4b6", "087983", 0.83, 9, warm=0.56), False)
    tag = center + V * (0.149 if puppy else 0.132) - axis * 0.029
    # The tag swings forward instead of burying itself under a resting chin.
    # At the threshold the outer edge of the tag can reach the sill first.
    if support:
        footprint = tag + np.array([[0, -0.009, 0], [0, 0, 0], [0, 0.009, 0]])
        tag[2] = max(tag[2], 0.024 + float(max(support(footprint))))
    else:
        tag[2] = max(tag[2], 0.024)
    sc.line(
        [center + V * 0.114 + axis * 0.004, tag], 0.006, sc.mat("a46730", width=0.25)
    )
    gold = sc.mat("ffca42", "c17a25", 0.54, 11, lit=0.65, warm=0.6)
    sc.oval(tag, (0.021, 0.008, 0.022), gold, B)
    sc.oval(
        tag + B @ vec(0, 0.007, 0), (0.009, 0.003, 0.009), sc.mat("fff3b0", width=0), B
    )
    sc.origin = root + R @ hd
    sc.transform = R @ C
    sc.headstart = len(sc.verts)
    if puppy:
        stretch = acting.pop("stretch", 0)
        sc.transform = sc.transform @ np.diag(
            [1 - stretch * 0.38, 1, 1 + stretch * 0.55]
        )
        puppy_face(
            sc,
            r.blink,
            r.ears,
            r.mouth,
            r.tongue,
            h * 0.72,
            r.gaze,
            r.worried,
            style=style,
            **acting,
        )
    else:
        face(
            sc,
            r.blink,
            r.ears,
            r.mouth,
            r.tongue,
            h * 0.72,
            gaze=r.gaze,
            worried=r.worried,
        )
    sc.origin, sc.transform = old
    return root + R @ hd
