"""Hutch, attached run and furnishings. All rigid surfaces share the board audit."""

from random import Random

from bunny import at, cos, np, pi, ry, rz, sin, vec

IDENTITY = np.eye(3)


def panel(s, p, size, col="eba46a", shade="b76448", width=0.67, R=IDENTITY, cast=True):
    m = s.mat(col, shade, width, 34, 0.09, cast)
    if not hasattr(s, "boards"):
        s.boards = set()
    s.boards.add(m)
    s.box(p, size, m, R)


def hutch(s, solid=0, soft=0, door=0, roof=True, side=True, section=False):
    for j in range(5):
        panel(
            s,
            (0, 0.232, 0.039 + j * 0.075),
            (0.81, 0.028, 0.074),
            "e4a366" if j % 2 else "f1b676",
            "c1825e",
            0.35,
        )
    for i in [-1, 1]:
        if i == -1 or (side and door == 0):
            panel(s, (0.40 * i, 0, 0.184), (0.032, 0.46, 0.372), "dd9458", "ad6547")
            panel(s, (0.4 * i, -0.221, 0.184), (0.049, 0.041, 0.373), "f5ba79")
        panel(s, (0, 0.224 * i, -0.016), (0.84, 0.044, 0.044))
    if 0 < door < 1:
        panel(
            s,
            (
                0.399 + 0.22 * sin(door * pi / 2),
                0.22 - 0.22 * cos(door * pi / 2),
                0.182,
            ),
            (0.033, 0.44, 0.364),
            "e49a56",
            R=rz(door * pi / 2),
        )
    if roof:
        for j in range(3 if section else 0, 6):
            panel(
                s,
                (0, (j - 2.5) * 0.092, 0.389),
                (0.91, 0.091, 0.04),
                "e49b5f" if j % 2 else "f2b779",
            )
        if section:
            return hutch_floor(s, solid, soft)
        panel(s, (0, -0.264, 0.389), (0.924, 0.044, 0.055), "f8c585")
        for x in [-0.4, 0.4]:
            s.oval((x, -0.286, 0.387), (0.011, 0.004, 0.011), s.mat("966444"), n=14)
    hutch_floor(s, solid, soft)


def hutch_floor(s, solid, soft):
    if solid < 1:
        wire = s.mat("aabac8", "677b8a", 0.22, 38)
        for j in range(-11, 12):
            s.cylinder(
                (j * 0.034, -0.225, -0.003), (j * 0.034, 0.225, -0.003), 0.0037, wire, 8
            )
        for j in range(-6, 7):
            s.cylinder(
                (-0.41, j * 0.034, -0.004), (0.41, j * 0.034, -0.004), 0.0038, wire, 8
            )
    if solid:
        panel(
            s, (0, -0.48 * (1 - solid), 0.009), (0.78, 0.44, 0.018), "ffc987", "cd8f65"
        )
    if soft:
        panel(
            s,
            (-0.39 * (1 - soft), 0, 0.027),
            (0.77 * soft, 0.43, 0.018),
            "77d6c9",
            "46a39e",
            0.41,
        )
        for i in [-1, 1]:
            panel(
                s,
                (-0.39 * (1 - soft), 0.191 * i, 0.036),
                (0.77 * soft, 0.01, 0.001),
                "ffefd5",
                "ffc99d",
                0,
            )
        if soft < 1:
            s.cylinder(
                (-0.39 + 0.77 * soft, -0.212, 0.063),
                (-0.39 + 0.77 * soft, 0.212, 0.063),
                0.032,
                s.mat("65c9c1", "41969b", 0.57),
                26,
            )


def hay(s, p=(0, 0, 0), size=1, volume=1):
    if volume < 0.01:
        return
    rng = Random(321)
    with at(s, p, k=size):
        colors = [
            s.mat(c, d, 0.17, 9, 0.15)
            for c, d in [
                ("a0b740", "688736"),
                ("d6db59", "95a23c"),
                ("ffdc74", "b9ae3c"),
                ("bcc64a", "7f9b35"),
            ]
        ]
        s.oval((0, 0, 0.058 * volume), (0.137, 0.105, 0.063 * volume), colors[0], n=28)
        for j in range(148):
            a = j * 2.3999
            h = rng.random() ** 0.89
            r = (1 - h**2) ** 0.6
            x, y = 0.13 * r * cos(a), 0.095 * r * sin(a)
            d = rng.uniform(0.20, 0.9)
            axis = rz(a + rng.uniform(-0.75, 0.75)) @ ry(d)
            z = (0.038 + 0.119 * h) * volume
            s.oval(
                (x, y, z), (0.083, 0.009, 0.008 * volume), rng.choice(colors), axis, n=8
            )
            if j % 3 == 0:
                s.oval(
                    (x * 0.98, y * 0.98, z + 0.012),
                    (0.091, 0.005, 0.004),
                    rng.choice(colors),
                    rz(a + 0.8) @ ry(0.28),
                    n=8,
                )


def litter(s, p=(0, 0, 0), paper=1, food=1):
    with at(s, p):
        panel(s, (0, 0, 0.009), (0.61, 0.373, 0.018), "3c9595", "266374")
        for i in (-1, 1):
            panel(s, (0.298 * i, 0, 0.05), (0.018, 0.384, 0.094), "51c0ba", "337b8b")
            panel(s, (0, 0.182 * i, 0.039), (0.61, 0.018, 0.071), "66cec0", "39969d")
            panel(s, (0, 0.182 * i, 0.074), (0.616, 0.024, 0.012), "a1ebd8", "5bb8ab")
        if paper:
            panel(
                s,
                (0, 0, 0.018 + 0.014 * paper),
                (0.58, 0.345, 0.028 * paper),
                "e4cfaf",
                "af998e",
                0.1,
            )
            rng = Random(925)
            for j in range(140):
                z = 0.043 + rng.random() * 0.009 + (1 - paper) * rng.random() * 0.24
                s.oval(
                    (rng.uniform(-0.27, 0.27), rng.uniform(-0.16, 0.16), z),
                    (0.017, 0.009, 0.007),
                    s.mat(
                        rng.choice(["fff3d8", "f8ddbe", "c8b4a6"]), "b59884", 0.15, 9
                    ),
                    rz(j),
                    8,
                )
        if food:
            hay(s, (0.168, 0, 0.049), 0.81, food)


def hide(s, p=(0, 0, 0), cut=False):
    with at(s, p):
        panel(s, (0, 0.185, 0.163), (0.80, 0.03, 0.326))
        for i in (-1, 1):
            panel(s, (i * 0.385, 0, 0.163), (0.03, 0.372, 0.326), "f6b96e")
        if not cut:
            panel(s, (0, 0, 0.342), (0.862, 0.438, 0.036), "66bdae", "33868c")
            panel(s, (0, -0.217, 0.343), (0.868, 0.026, 0.049), "86dacf", "4da2a2")
            for x, w in [(-0.366, 0.068), (0, 0.136), (0.366, 0.068)]:
                panel(s, (x, -0.18, 0.162), (w, 0.031, 0.324), "ffca82", "c58658")
            for x in [-0.20, 0.20]:
                a = np.linspace(0, pi, 35)
                xx = x + 0.132 * np.cos(a)
                zz = 0.121 + 0.131 * np.sin(a)
                for y in [-0.196, -0.164]:
                    grid = np.array(
                        [
                            np.stack([xx, xx * 0 + y, top], -1)
                            for top in (zz, xx * 0 + 0.324)
                        ]
                    )
                    m = s.mat("ffca82", "c58658", 0.62, 34)
                    s.boards.add(m)
                    s.surface(grid, m, False)
                arch = np.stack([xx, xx * 0 - 0.198, zz], 1)
                s.line(
                    np.vstack(([x + 0.132, -0.198, 0], arch, [x - 0.132, -0.198, 0])),
                    0.014,
                    s.mat("d88553", "a54a3a", 0.46, 28),
                    12,
                )
            # Petal motif above the central pier.
            for j in range(6):
                R = ry(pi * j / 3)
                s.oval(
                    R @ [0, 0, 0.027] + vec(0, -0.201, 0.231),
                    (0.014, 0.007, 0.024),
                    s.mat("fff8d6", width=0.18),
                    R,
                    12,
                )
            s.oval(
                (0, -0.209, 0.231), (0.018, 0.009, 0.018), s.mat("ffac36", width=0.19)
            )


def pen(s, divider=False, front=False, join=False):
    for i in (-1, 1):
        for z in (0.035, 0.912):
            if not (join and i == -1):
                panel(s, (i * 1.49, 0, z), (0.048, 2, 0.066))
            if i == 1 or front:
                panel(s, (0, i * 0.985, z), (3, 0.044, 0.066))
        for j in range(21):
            if join and i == -1 and j <= 12:
                continue
            panel(
                s,
                (1.49 * i, (j - 10) * 0.098, 0.46),
                (0.018, 0.016, 0.88),
                "a1c9b6",
                "659789",
                0.22,
            )
        for y in [-0.976, 0, 0.976]:
            if join and i == -1 and y <= 0:
                continue
            panel(s, (i * 1.49, y, 0.478), (0.069, 0.069, 0.956), "ffcd84")
    for j in range(-15, 16):
        panel(
            s, (j * 0.098, 0.98, 0.46), (0.016, 0.018, 0.88), "a1c9b6", "659789", 0.22
        )
        if j % 5 == 0:
            panel(s, (j * 0.098, 0.98, 0.47), (0.054, 0.054, 0.94), "f5b66f")
    if divider:
        for i in [-1, 1]:
            for j in range(-10, 11):
                panel(
                    s,
                    (i * 0.048, j * 0.096, 0.455),
                    (0.014, 0.016, 0.90),
                    "86acaa",
                    "587c89",
                    0.28,
                )
            for z in [0.02, 0.91]:
                panel(s, (i * 0.048, 0, z), (0.033, 1.97, 0.038), "f5b66f")


def rug(s):
    panel(s, (0, 0, -0.016), (3.03, 2.02, 0.032), "90dacf", "64aea7", 0.4)
    for i in [-1, 1]:
        for y in [0.887, 0.92]:
            panel(s, (0, i * y, 0.0004), (2.93, 0.014, 0.0008), "ffefcc", "f9cfad", 0)
        for j in range(36):
            panel(
                s,
                ((j - 17.5) * 0.081, 1.028 * i, -0.013),
                (0.035, 0.06, 0.008),
                "fff4da",
                "d7ae8d",
                0.1,
            )
