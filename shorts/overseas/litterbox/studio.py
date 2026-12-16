"""LB-007. Use the CS-005 model unchanged, with local paw targets and a collar."""

import os
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/litterbox"
LOOK = W / "look"
FRAMES = W.parent / "frames_lb"
OUT = W.parent / "out"
for folder in (LOOK, FRAMES, OUT, W / "voice"):
    folder.mkdir(exist_ok=True, parents=True)
os.environ["TMPDIR"] = str(W)
sys.path.append(str(HERE.parent / "catshelter"))
import cat as tabby
from birds import (
    LIGHT,
    Camera,  # noqa: F401
    Scene,
    at,
    ease,  # noqa: F401
    pod,
    rx,
    ry,
    rz,
    vec,
)

CAT_STYLE = "A"
LIGHT["cotton"] = (
    "ffedd3",
    "ffefd0",
    (-0.72, -1, 1.52),
    (1, 1, 1),
    (0.72, 0.79, 0.88),
    0.89,
    0.17,
)
SIDE = -pi / 2
HIGH = 0.106
FILL = 0.069
THIN = 0.021
BIG = 0.69
SMALL = 0.225
K = 0.70


def room():
    s = Scene("cotton")
    s.boards = set()
    s.protect = []
    return s


IDENTITY = np.eye(3)


def panel(s, p, d, col, shade=None, width=0.44, R=IDENTITY, cast=True):
    m = s.mat(col, shade, width, 34, 0.10, cast)
    s.boards.add(m)
    s.box(p, d, m, R)


def protect(s, name, start):
    s.protect.append((name, np.concatenate([v[:, :3] for v in s.verts[start:]])))


def kitty(
    s,
    cam,
    t,
    p=(0, 0, FILL),
    yaw=SIDE,
    pose="stand",
    mood="",
    dig=0,
    perch=False,
    hold=0,
    straddle=False,
    compact=False,
    shallow=False,
    **kw
):
    """Retarget feet in model space. Rebuild each modified limb between its original shoulder and the new foot."""
    begin = len(s.verts)
    tabby.cat(s, p, yaw, t, pose, mood, CAT_STYLE, eye=cam.B[2], k=K, **kw)
    T = rz(yaw)
    # CS-005 emits a leg followed by its mitten, pad and three toes.
    # Read the unmodified model's centres, including walking phase and breathing.
    with at(s, p, T, K):
        if dig or perch or hold or straddle:
            assert pose in ("stand", "walk")
            for n in range(4):
                j = begin + 2 + 6 * n
                arm = s.verts[j]
                foot = s.verts[j + 1]
                assert len(foot) == 220 and len(arm) == 312
                a = ((foot[:, :3].min(0) + foot[:, :3].max(0)) * 0.5 - p) @ T / K
                mid = ((arm[:, :3].min(0) + arm[:, :3].max(0)) * 0.5 - p) @ T / K
                target = a.copy()
                if straddle and n % 2 == 0:
                    target[2] -= 0.030 / K
                if perch:
                    target[0] = np.sign(a[0]) * 0.014
                    target[1] += 0.061 * np.sign(a[0])
                if n == (3 if yaw > 0 else 1) and dig:
                    phase = dig * 2 * pi
                    target[1] = 0.18 + 0.112 * cos(phase)
                    target[2] += 0.095 * max(0, -sin(phase)) - (
                        0.001 if shallow else 0.012
                    ) * max(0, sin(phase))
                if n == 1 and hold:
                    target[1] += 0.04 * hold
                    target[2] += 0.092 * hold
                for part in s.verts[j + 1 : j + 6]:
                    part[:, :3] += T @ (target - a) * K
                pod(s, 2 * mid - a, target, 0.041, int(s.faces[j][0, 3]))
                s.verts[j] = s.verts.pop()
                s.n -= len(s.verts[j])
                s.faces.pop()
        if compact:
            for part in s.verts[begin + 26 : begin + 29]:
                pts = (part[:, :3] - p) @ T / K
                pts[:, 1] = -0.211 + (pts[:, 1] + 0.211) * 0.27
                part[:, :3] = pts @ T.T * K + p
        neck = 0.063 if pose == "sit" else 0.173
        z = 0.247 if pose == "sit" else 0.144 if pose == "sniff" else 0.164
        band = s.mat("22bfbd", "157486", 0.64, 82)
        s.oval((0, neck, z), (0.119, 0.110, 0.036), band, rx(0.26), 36)
        s.oval(
            (0, neck + 0.108, z - 0.009),
            (0.031, 0.011, 0.034),
            s.mat("ffca39", "df8735", 0.65, 83),
        )
        s.oval(
            (-0.008, neck + 0.118, z), (0.008, 0.003, 0.009), s.mat("fff5b9", width=0)
        )
    s.animal = np.concatenate([v[:, :3] for v in s.verts[begin:]])
    return s.animal


def rounded(s, p, w, d, r, levels, m):
    # Horizontal rings traced counterclockwise around the tub's rounded corners.
    arc = np.linspace(0, pi / 2, 10)
    a = np.concatenate([arc + i * pi / 2 for i in range(4)])
    c = np.repeat([[1, 1], [-1, 1], [-1, -1], [1, -1]], 10, axis=0)
    unit = np.stack([np.cos(a), np.sin(a)], 1)
    grid = []
    for offset, z in levels:
        ring = c * [w / 2 - r, d / 2 - r] + unit * (r + offset)
        if offset == -1:
            ring *= 0
        grid.append(np.column_stack([ring, np.full(len(a), z)]) + p)
    s.surface(np.array(grid), m)


def tub(s, small=False, fill=FILL, clumps=0, blue=False, hollow=0):
    w, d, h = (SMALL, 0.24, 0.055) if small else (BIG, 0.495, HIGH)
    m = s.mat(
        "65d9cc" if not blue else "93a3fc", "339aa2" if not blue else "6564b7", 0.78, 11
    )
    s.boards.add(m)
    rounded(
        s,
        (0, 0, 0),
        w,
        d,
        0.042,
        [
            (-1, 0.001),
            (-0.017, 0.001),
            (-0.012, 0.007),
            (0, h - 0.008),
            (-0.012, h - 0.008),
            (-0.023, 0.017),
            (-1, 0.017),
        ],
        m,
    )
    rim = s.mat(
        "a3f5dd" if not blue else "c6c5ff", "56babb" if not blue else "9286eb", 0.65, 12
    )
    s.boards.add(rim)
    rounded(
        s,
        (0, 0, 0),
        w,
        d,
        0.042,
        [
            (-0.015, h - 0.016),
            (0.006, h - 0.016),
            (0.011, h - 0.012),
            (0.011, h - 0.005),
            (0.006, h),
            (-0.016, h),
            (-0.020, h - 0.005),
            (-0.020, h - 0.016),
        ],
        rim,
    )
    if fill <= 0.017:
        return
    sand = s.mat("ffdea5", "d9a575", 0.19, 13)
    s.boards.add(sand)

    def bed(x, y):
        if not hollow:
            return fill
        # Scoop out the centre and bank displaced grains on the near side.
        r2 = ((x * np.sign(hollow) - 0.144) / 0.082) ** 2 + ((y + 0.079) / 0.076) ** 2
        bank = ((x * np.sign(hollow) - 0.044) / 0.056) ** 2 + ((y + 0.125) / 0.069) ** 2
        return fill + abs(hollow) * (0.023 * np.exp(-bank) - 0.042 * np.exp(-2 * r2))

    if not hollow:
        rounded(
            s,
            (0, 0, 0),
            w,
            d,
            0.042,
            [(-0.017, 0.014), (-0.015, fill), (-1, fill)],
            sand,
        )
    else:
        # The camera crosses the box on the reverse angle.
        Y, X = np.mgrid[-0.233:0.233:58j, -0.33:0.33:82j]
        Z = bed(X, Y)
        sand = s.mat("ffdea5", "d9a575", 0.19, 13, alt="ecc28a", altshadow="b5825e")
        s.boards.add(sand)
        s.surface(np.stack([X, Y, Z], 2), sand, False, mask=(fill - 0.009 - Z).ravel())
    rng = np.random.default_rng(733)
    for x, y, v in rng.uniform(-1, 1, (40 if small else 220, 3)):
        r = 0.004 + 0.002 * v
        s.oval(
            (
                x * (w / 2 - 0.034),
                y * (d / 2 - 0.034),
                bed(x * (w / 2 - 0.034), y * (d / 2 - 0.034)),
            ),
            (r * 1.3, r, r * 0.56),
            s.mat("ecb574" if v > 0 else "fff2ce", width=0, group=13, cast=False),
            n=6,
        )
    for x, y in [
        (0.13, -0.08),
        (-0.16, 0.052),
        (0.03, 0.128),
        (-0.05, -0.12),
        (0.24, 0.10),
        (-0.235, -0.107),
        (0.026, 0.004),
        (-0.19, 0.15),
        (0.238, -0.14),
    ][:clumps]:
        clump(s, (x, y, fill))


def clump(s, p):
    s.oval(p, (0.041, 0.035, 0.027), s.mat("aba8a7", "817c86", 0.46, 16))


def washer(s, t=0, spin=0):
    with at(s, (-0.218 + 0.009 * spin * sin(t * 55), 0.591, 0)):
        panel(s, (0, 0, 0.389), (0.615, 0.615, 0.75), "fffdf5", "c5d8e2", 0.82)
        panel(s, (0, 0, 0.772), (0.634, 0.624, 0.03), "fffefa")
        panel(s, (0, -0.311, 0.678), (0.602, 0.016, 0.123), "e1f1f2")
        panel(s, (-0.173, -0.323, 0.68), (0.195, 0.019, 0.069), "ffffff")
        panel(s, (0.158, -0.324, 0.679), (0.142, 0.021, 0.057), "405674")
        for i in range(3):
            s.oval(
                (0.123 + i * 0.035, -0.339, 0.68),
                (0.008, 0.004, 0.008),
                s.mat("80ffe3" if spin else "8194a5", width=0),
            )
        for z, r, y, c in [
            (0.68, 0.045, -0.345, "96a8bc"),
            (0.68, 0.037, -0.354, "ffffff"),
            (0.347, 0.241, -0.333, "aac2cf"),
            (0.347, 0.216, -0.346, "f8ffff"),
            (0.347, 0.188, -0.357, "374664"),
            (0.347, 0.163, -0.361, "628da9"),
        ]:
            s.cylinder((0, -0.31, z), (0, y, z), r, s.mat(c, width=0.55), 64)
        with at(s, (0, -0.363, 0.347), ry(spin * t * 11)):
            for j, c in enumerate(("8ed7dc", "a9ade8", "f8c4af", "f9f1ce")):
                a = j * 1.57 + 0.54
                s.oval(
                    (0.082 * cos(a), -0.002 * j, 0.082 * sin(a)),
                    (0.066, 0.006, 0.098),
                    s.mat(c, width=0.3),
                    ry(-a),
                    28,
                )
        for a in (0.34, 0.8):
            s.oval(
                (0.118 * cos(a), -0.383, 0.347 + 0.118 * sin(a)),
                (0.013, 0.003, 0.048 if a < 0.5 else 0.014),
                s.mat("e4ffff", width=0, lit=1),
                ry(-a),
                16,
            )
        for x in (-0.235, 0.235):
            panel(s, (x, 0, 0.008), (0.08, 0.54, 0.016), "4d5d76")
        for j, c in enumerate(["fdb4b0", "ffdf97", "91d7d5"]):
            panel(s, (-0.09, 0.02, 0.816 + 0.056 * j), (0.331, 0.39, 0.052), c)
            s.cylinder(
                (-0.252, -0.171, 0.816 + 0.056 * j),
                (0.076, -0.171, 0.816 + 0.056 * j),
                0.026,
                s.mat(c, width=0.37),
            )


def basket(s):
    start = len(s.verts)
    with at(s, (0.411, 0.532, 0), rz(-0.13)):
        rounded(
            s,
            (0, 0, 0),
            0.383,
            0.322,
            0.066,
            [(-1, 0), (-0.027, 0), (0.002, 0.276), (-0.01, 0.276), (-0.03, 0.073)],
            s.mat("ffbd66", "c8794e", 0.78),
        )
        for i in range(6):
            rounded(
                s,
                (0, 0, 0),
                0.383,
                0.322,
                0.066,
                [
                    (i * 0.005 - 0.019, 0.035 + i * 0.046),
                    (i * 0.005 - 0.019, 0.045 + i * 0.046),
                ],
                s.mat("ffe49f", width=0.21),
            )
        for i in range(8):
            s.line(
                [((i - 3.5) * 0.039, -0.144, 0.02), ((i - 3.5) * 0.046, -0.165, 0.27)],
                0.005,
                s.mat("d68553", width=0.15),
            )
        for i, c in enumerate(["fc8f93", "fff7d0", "a6b2ff", "78ceb8"]):
            s.oval(
                (0.07 * cos(i * 2), 0.045 * sin(i * 2), 0.26 + i * 0.021),
                (0.098, 0.104, 0.074),
                s.mat(c, width=0.39),
                ry(i * 0.21),
            )
        s.line(
            [
                (0.067, 0, 0.34),
                (0.074, -0.125, 0.322),
                (0.08, -0.186, 0.276),
                (0.076, -0.18, 0.15),
            ],
            0.063,
            s.mat("ff9fa7", width=0.52),
            16,
        )
    protect(s, "basket", start)


def dishes(s, x=0.455, y=0):
    for i, c in enumerate(["ff8275", "76bafb"]):
        start = len(s.verts)
        with at(s, (x, y - 0.107 + i * 0.218, 0)):
            s.cylinder((0, 0, 0), (0, 0, 0.053), 0.089, s.mat(c, width=0.83), 44)
            a = np.linspace(0, 2 * pi, 54)
            s.line(
                np.stack([0.081 * np.cos(a), 0.081 * np.sin(a), a * 0 + 0.054], 1),
                0.008,
                s.mat("fff7df", width=0.36),
            )
            s.cylinder(
                (0, 0, 0.052),
                (0, 0, 0.055),
                0.073,
                s.mat("90553c" if not i else "56cedf", width=0.22),
                44,
            )
            if i:
                for j in range(2):
                    s.oval(
                        (0.035 * j - 0.013, 0.026 - 0.019 * j, 0.056),
                        (0.009, 0.003, 0.001),
                        s.mat("ffffff", width=0),
                    )
            else:
                for j in range(30):
                    r = 0.0115 * j**0.5
                    s.oval(
                        (r * cos(j * 2.4), r * sin(j * 2.4), 0.078 - r * 0.32),
                        (0.012, 0.011, 0.009),
                        s.mat(["d97933", "a35028", "ffad52"][j % 3], width=0.29),
                        n=10,
                    )
            s.oval((0, -0.088, 0.022), (0.014, 0.003, 0.009), s.mat("fffae0", width=0))
            for j in [-1, 0, 1]:
                s.oval(
                    (j * 0.015, -0.088, 0.039 - 0.004 * abs(j)),
                    (0.005, 0.003, 0.005),
                    s.mat("fff8de", width=0),
                )
        protect(s, "bowl", start)


def scoop(s):
    for x in [-0.05, 0.05]:
        panel(s, (x, 0, 0.012), (0.008, 0.139, 0.027), "ffc345")
    for x in range(-3, 4):
        panel(s, (x * 0.014, 0, 0), (0.009, 0.137, 0.006), "ffcf59")
    for y in [-0.065, 0.061]:
        panel(s, (0, y, 0), (0.103, 0.012, 0.007), "ffb342")
    s.cylinder((0, 0.062, 0.004), (0, 0.217, 0.059), 0.015, s.mat("f57c54"))
    s.oval((0, 0.206, 0.055), (0.021, 0.046, 0.018), s.mat("ff9f55"), rx(0.29))


def bag(s, flower=False):
    c = "f595b9" if flower else "87c8ed"
    rounded(
        s,
        (0, 0, 0),
        0.195,
        0.118,
        0.049,
        [
            (-1, 0),
            (-0.009, 0),
            (0.009, 0.051),
            (0.004, 0.212),
            (-0.04, 0.267),
            (-1, 0.275),
        ],
        s.mat("fff5da", "eac7a2", 0.67),
    )
    panel(s, (0, 0, 0.27), (0.193, 0.031, 0.021), c)
    rounded(
        s,
        (0, 0, 0),
        0.195,
        0.118,
        0.049,
        [(0.006, 0.006), (0.012, 0.06)],
        s.mat(c, width=0.32),
    )
    s.oval((0, -0.064, 0.144), (0.066, 0.006, 0.066), s.mat(c, width=0.36))
    if flower:
        blossom(s, (0, -0.074, 0.144), 0.028)
    else:
        s.oval((0, -0.072, 0.127), (0.027, 0.005, 0.02), s.mat("fff7ce", width=0))
        for i in [-1, 0, 1]:
            s.oval(
                (0.028 * i, -0.071, 0.164 - 0.008 * abs(i)),
                (0.011, 0.006, 0.014),
                s.mat("fff7ce", width=0),
            )


def blossom(s, p, r):
    with at(s, p):
        for j in range(5):
            a = j * 2 * pi / 5
            s.oval(
                (r * cos(a), 0, r * sin(a)),
                (r * 0.71, r * 0.27, r * 0.56),
                s.mat("fff9ed", width=0.3),
                ry(-a),
                14,
            )
        s.oval(
            (0, -r * 0.32, 0),
            (r * 0.56, r * 0.28, r * 0.56),
            s.mat("ffbe3d", width=0.31),
        )


def background(s, place="laundry", spin=0, t=0, bowls=True, offset=0):
    wash = place == "laundry"
    back = 0.949 + offset if wash else 0.53
    panel(s, (0, -1, -0.03), (16, 12, 0.055), "bc8067", width=0)
    for i in range(-25, 9):
        panel(
            s,
            (0, i * 0.192, -0.017),
            (12, 0.191, 0.034),
            ["f2c58d", "f8cd9d", "f5c392"][i % 3],
            "d69c76",
            0.12,
        )
    wall = {
        "laundry": "9adbd8",
        "hall": "ffdaa2",
        "corner": "bce4b2",
        "door": "a5ddd9",
        "food": "ffc9ad",
    }[place]
    panel(s, (0, back, 1.2), (9, 0.04, 2.42), wall, width=0)
    for i in range(-12, 13):
        panel(
            s, (i * 0.153, back - 0.024, 0.281), (0.009, 0.008, 0.562), wall, width=0.15
        )
    for h in [0.042, 0.575]:
        panel(
            s,
            (0, back - 0.035, h),
            (9, 0.035, 0.082 if h < 0.1 else 0.028),
            "fff3d5",
            "e6c6a5",
        )
    if wash:
        with at(s, (0, offset, 0)):
            washer(s, t, spin)
            basket(s)
        if bowls:
            dishes(s, 0.454, offset)
    elif place == "door":
        for i in [-1, 1]:
            panel(s, (0.772 * i, 0.062, 0.73), (0.97, 0.08, 1.46), "fff1d1")
            panel(s, (0.284 * i, 0.009, 0.73), (0.043, 0.061, 1.46), "e38b61")
        panel(s, (0, 0.04, 0.006), (0.54, 0.083, 0.012), "d68456")
    else:
        panel(s, (-0.566, 0, 0.87), (0.044, 1.03, 1.74), wall, cast=False)
        panel(s, (-0.539, 0, 0.039), (0.025, 1.03, 0.078), "fff8dc")
        # Framed sunrise and a potted plant mark the two ends of the hall.
        x = -0.195 if place == "corner" else 0.142
        for y, w, c in [
            (0, 0.316, "ce8156"),
            (-0.012, 0.288, "fff9df"),
            (-0.018, 0.228, "95d8e8"),
        ]:
            panel(s, (x, back - 0.051 + y, 0.415), (w, 0.019, w * 0.84), c)
        s.oval(
            (x + 0.032, back - 0.083, 0.45),
            (0.041, 0.007, 0.041),
            s.mat("ffde69", width=0.24),
        )
        for i in [-1, 1]:
            s.oval(
                (x + 0.036 * i, back - 0.093 + i * 0.008, 0.363),
                (0.079, 0.006, 0.043),
                s.mat("44ad94" if i == 1 else "83be69", width=0.16),
                ry(-0.29 * i),
            )
        with at(s, ((0.423 if place == "corner" else -0.425), 0.322, 0)):
            s.cylinder((0, 0, 0), (0, 0, 0.184), 0.089, s.mat("ff9675", width=0.64), 32)
            s.cylinder(
                (0, 0, 0.149), (0, 0, 0.18), 0.098, s.mat("ffd693", width=0.4), 32
            )
            for j in range(9):
                a = j * 2.4
                R = rz(a) @ ry(0.35 + j * 0.107)
                s.oval(
                    R @ [0, 0, 0.111] + vec(0, 0, 0.184),
                    (0.05, 0.031, 0.135),
                    s.mat(["469e76", "a1d366", "6cc693"][j % 3], width=0.52),
                    R,
                )
        if place == "corner":
            panel(s, (0.809, 0.006, 0.196), (0.536, 0.57, 0.311), "ed8c81")
            s.oval(
                (0.63, -0.015, 0.333),
                (0.113, 0.295, 0.137),
                s.mat("ffa498", width=0.67),
            )
            panel(s, (0.789, 0.212, 0.427), (0.428, 0.113, 0.386), "f89b84")


def floor_point(cam, x, y):
    pt = cam.o + cam.span * (x * cam.B[0] + (y - 0.5) * 16 / 9 * cam.B[1])
    return pt - cam.B[2] * pt[2] / cam.B[2, 2]


def foreground(s, cam, j):
    # A different mat and toy, entirely below the text baseline.
    w = cam.span
    idx = len(s.verts)
    pal = ["7acdc0", "faa694", "93bfd8", "ffcc73"]
    c = pal[(j // 2) % 4]
    mid = floor_point(cam, 0.076 * sin(j), 0.941)
    R = rz(np.arctan2(cam.B[0, 1], cam.B[0, 0]) + 0.065 * cos(j))
    d = 0.372 * w / cam.B[2, 2]
    with at(s, mid, R):
        rounded(
            s,
            (0, 0, 0),
            w * 1.23,
            d * 0.68,
            0.08 * w,
            [(0, 0), (0, 0.004), (-1, 0.004)],
            s.mat(c, width=0.36),
        )
        for r in [-0.305, -0.27]:
            panel(
                s,
                (0, d * r, 0.0045),
                (1.09 * w, d * 0.013, 0.001),
                "fff3cc",
                width=0,
                cast=False,
            )
        for i in range(-6, 7):
            panel(
                s,
                (i * 0.085 * w, d * 0.344, 0.001),
                (0.035 * w, d * 0.035, 0.002),
                "fff2c5",
                width=0.17,
                cast=False,
            )
    for k in [-1, 1]:
        p = floor_point(
            cam, k * (0.313 + 0.079 * sin(7 * j + k)), 0.924 + 0.03 * cos(4 * j + k)
        )
        with at(s, p + [0, 0, 0.005], R @ rz(0.53 * k + 0.3 * cos(j)), w):
            kind = (j + (k > 0)) % 4
            m = s.mat(["ec706b", "f4ac45", "fff6da", "6791ae"][kind], width=0.48)
            if kind == 0:
                s.oval((0, 0, 0.05), (0.052,) * 3, m)
                s.line(
                    [
                        (0.041, 0, 0.03),
                        (0.084, 0.04, 0.005),
                        (0.128, 0.04, 0.004),
                        (0.175, -0.024, 0.004),
                    ],
                    0.005,
                    m,
                )
                for a in [-0.021, 0.012]:
                    s.cylinder(
                        (0, 0, 0.05 + a),
                        (0, 0, 0.057 + a),
                        0.052,
                        s.mat("fff0bf", width=0.07),
                        26,
                    )
            elif kind == 1:
                for y in [0, 0.026]:
                    panel(s, (0, y, 0.01), (0.18, 0.02, 0.02), "ffd37b")
                panel(s, (0.018, 0.013, 0.023), (0.024, 0.056, 0.009), "677893")
            elif kind == 2:
                for i in [-1, 1]:
                    s.oval((i * 0.054, 0, 0.014), (0.049, 0.119, 0.018), m)
                    s.oval(
                        (i * 0.054, 0.058, 0.029),
                        (0.053, 0.068, 0.039),
                        s.mat("ef8583", width=0.51),
                    )
            else:
                with at(s, (0, 0, 0.008), rx(-1.57)):
                    blossom(s, (0, 0, 0), 0.054)
    protect(s, "rug and toys", idx)
