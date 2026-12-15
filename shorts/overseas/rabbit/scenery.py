"""Daylight, moving shadows, living room and camera-specific foreground details."""

from bunny import at, cos, lru_cache, pi, rx, ry, rz, sin, vec

# isort: split
# Import bunny first to add the shared rendering modules to the search path.

from copy import copy
from random import Random

from birds import LIGHT, Scene
from yard import flower, yard
from yard_bh import glove

from home import panel

LIGHT["meadow"] = (
    "73d5f4",
    "fff9d9",
    (-0.54, -0.81, 1.36),
    (1, 1, 1),
    (0.72, 0.8, 0.84),
    0.76,
    0.21,
)
LIGHT["lounge"] = (
    "bee7ec",
    "fff2da",
    (-0.67, -1.0, 1.52),
    (1, 1, 1),
    (0.72, 0.78, 0.86),
    0.82,
    0.18,
)


@lru_cache(None)
def garden_base(detail, cleared=False):
    s = Scene("meadow")
    yard(s, detail=detail, close=True)
    if detail:
        # Move the porch upstage and plant a flowering border in front.
        for vtx in s.verts:
            vtx[:, 1] += 1.65
            # Keep the inherited yard's low flowers off the running path.
            if (
                cleared
                and vtx[:, 2].max() < 0.12
                and vtx[:, 1].min() > -1.3
                and vtx[:, 1].max() < 1.25
            ):
                vtx[:, 2] -= 0.16
        rng = Random(73)
        for j in range(35):
            x = (j - 17) * 0.18
            r = rng.uniform(0.19, 0.34)
            s.oval(
                (x, 1.68, 0.108),
                (r, r, r),
                s.mat(rng.choice(["80bf55", "5fa867", "8ccf5c"]), "499568", 0.34, 9),
                n=16,
            )
            flower(
                s,
                vec(x, 1.424, r + 0.057),
                0.063,
                s.mat(rng.choice(["ff787c", "fff6df", "ffce4e"]), width=0.19),
                rng.uniform(-0.4, 0.4),
            )
    # Treat rigid fence and porch surfaces the same as the hutch.
    s.boards = {i for i, m in enumerate(s.materials) if m[13] in [50, 55, 56]}
    return s


def garden(detail=True, cleared=False):
    b = garden_base(detail, cleared)
    s = copy(b)
    s.materials = [m.copy() for m in b.materials]
    s._paint_ids = b._paint_ids.copy()
    s.boards = b.boards.copy()
    s.verts = b.verts.copy()
    s.faces = [f.copy() for f in b.faces]
    return s


def foreground(s, cam, j, indoor=False):
    rng = Random(j + 997)
    # Place detail on the actual ground plane, below the type zone.
    for k in range(2 + j % 3):
        x = (-1 if k == 0 else 1 if k == 1 else rng.choice([-1, 1])) * rng.uniform(
            0.27, 0.48
        )
        y = rng.uniform(0.849, 0.982) if k < 2 else rng.uniform(0.83, 0.93)
        pt = cam.o + cam.span * (x * cam.B[0] + (y - 0.5) * 16 / 9 * cam.B[1])
        pt -= cam.B[2] * pt[2] / max(0.04, cam.B[2, 2])
        r = cam.span * rng.uniform(0.034, 0.068)
        if indoor:
            z = 0.002 if abs(pt[1]) < 1 else -0.03
            m = s.mat(
                rng.choice(["ffedcb", "58b3ad", "f9d78b"]), "71b8ad", 0, 50, cast=False
            )
            for a in range(5):
                R = rz(a * 2 * pi / 5 + 0.17 * j)
                s.oval(pt + R @ [r, 0, z], (r * 0.73, r * 0.41, 0.001), m, R, 14)
            s.oval(
                pt + [0, 0, z],
                (0.49 * r, 0.49 * r, 0.001),
                s.mat("fff8db", width=0, cast=False),
            )
        else:
            for i in range(-2, 3):
                s.oval(
                    pt + [r * i * 0.51, 0, r * 0.37],
                    (r * 0.32, r * 0.28, r * rng.uniform(0.76, 1.69)),
                    s.mat(
                        rng.choice(["76b849", "5cb15b", "a2d752"]), "5b9e5c", 0.18, 51
                    ),
                    ry(i * 0.56),
                    10,
                )
            if (k + j) % 3 and j % 5 != 3:
                flower(
                    s,
                    pt + [0.15 * r, 0, 2.25 * r],
                    r * 0.89,
                    s.mat(
                        rng.choice(["fff9d9", "ff8081", "ffce58", "fff9f4"]), width=0.27
                    ),
                    rng.uniform(-0.55, 0.55),
                )


def hawk(s, x, y):
    m = s.mat("619671", "4d836a", 0, 50, 0.68, False)
    s.oval((x, y, 0.004), (0.051, 0.152, 0.001), m, rz(0.28))
    for i in [-1, 1]:
        s.oval(
            (x + 0.168 * i, y - 0.013, 0.004),
            (0.193, 0.066, 0.001),
            m,
            rz(-0.24 * i),
            32,
        )
        for q in range(4):
            s.oval(
                (x + i * (0.306 + q * 0.027), y + 0.029 - q * 0.023, 0.004),
                (0.106, 0.017, 0.001),
                m,
                rz(i * (0.58 - 0.11 * q)),
                16,
            )
        s.oval(
            (x - 0.043 + 0.034 * i, y + 0.138, 0.004),
            (0.036, 0.085, 0.001),
            m,
            rz(-0.45 * i),
            20,
        )


def living(s, offset=0, wide=False):
    for j in range(-46 if wide else -18, 10):
        panel(
            s,
            (0, j * 0.29, -0.062),
            (13, 0.289, 0.048),
            "f2bd83" if j % 3 else "e9ac78",
            "cc8968",
            0.19,
        )
    wall = "ffe2b4"
    panel(s, (0, 2.5, 1.6), (14, 0.09, 3.55), wall, "f7cfab")
    panel(s, (0, 2.42, 0.097), (14, 0.09, 0.256), "fffcde", "ebc3ae")
    x = -1.87 + offset
    panel(s, (x, 2.39, 1.23), (1.95, 0.08, 1.81), "fff9dc")
    panel(s, (x, 2.331, 1.23), (1.80, 0.04, 1.68), "98e8ff", "a1ddf6")
    s.oval(
        (x - 0.36, 2.274, 1.68),
        (0.23, 0.013, 0.23),
        s.mat("ffe16d", width=0.36, lit=1),
        n=48,
    )
    for j in range(7):
        s.oval(
            (x - 0.71 + j * 0.23, 2.276, 0.58),
            (0.20, 0.023, 0.15 + 0.21 * abs(cos(j))),
            s.mat("94d568", "82c590", 0.27, 9),
        )
    panel(s, (x, 2.225, 1.23), (0.07, 0.08, 1.8), "fffbe9")
    panel(s, (x, 2.22, 1.19), (1.92, 0.09, 0.067), "fffbe9")
    panel(s, (x, 2.19, 0.34), (2.09, 0.34, 0.08), "fffbe9")
    for i in [-1, 1]:
        for q in range(3):
            s.oval(
                (x + i * (0.94 + 0.061 * q), 2.09, 1.38),
                (0.091, 0.08, 1.07),
                s.mat("ff8a79", "ec6761", 0.29, 5),
                ry(-i * 0.05),
                24,
            )
    # A low sofa and cushions, rounded at both arms.
    x = 1.12 + offset
    panel(s, (x, 1.96, 0.207), (2.06, 0.84, 0.38), "eb8261", "bd5958")
    panel(s, (x, 2.25, 0.615), (2, 0.26, 0.86), "ffac7e", "df7263")
    for i in [-1, 1]:
        s.oval(
            (x + i * 0.996, 1.89, 0.444),
            (0.15, 0.47, 0.299),
            s.mat("ff986d", "cb6062", 0.56),
        )
        s.oval(
            (x + i * 0.45, 1.873, 0.415),
            (0.52, 0.4, 0.136),
            s.mat("ffbc85", "e5866a", 0.45),
        )
        panel(
            s,
            (x + i * 0.6, 1.92, 0.75),
            (0.42, 0.18, 0.4),
            "ffe296" if i == 1 else "6ad4c1",
            "bc9169",
            0.39,
            ry(0.19 * i) @ rx(-0.23),
        )
    panel(s, (-0.37 + offset, 2.353, 1.516), (0.56, 0.063, 0.69), "bd714f")
    panel(s, (-0.37 + offset, 2.308, 1.516), (0.49, 0.029, 0.62), "fff7d5")
    flower(s, vec(-0.37 + offset, 2.249, 1.594), 0.103, s.mat("ffb341", width=0.5))
    # A sunbeam stays by the window as the playpen moves away.
    panel(
        s,
        (-2.43 + offset, 1.58, -0.036),
        (1.14, 1.61, 0.002),
        "fff4a2",
        "fff4a2",
        0,
        rz(-0.32),
    )


GLOVE_ANGLE = ry(-0.43)


def hand(s, p, k=0.47, R=GLOVE_ANGLE, indoor=False, extend=False):
    if not indoor:
        glove(s, p, k, R)
        if extend:
            with at(s, p, R, k):
                s.cylinder(
                    (0.80, 0, 0),
                    (2.1, 0, 0),
                    0.081,
                    s.mat("196977", "164362", 0.65, 4),
                    24,
                )
        return
    with at(s, p, R, k):
        skin = s.mat("db946b", "b96557", 0.8, 1)
        s.oval((0.14, 0, 0), (0.127, 0.056, 0.093), skin)
        for j in range(4):
            s.oval(
                (0.012 - 0.014 * sin(j), 0, 0.034 * (j - 1.5)),
                (0.11, 0.044, 0.023),
                skin,
                ry(0.06 * (j - 1.5)),
            )
        s.oval((0.066, -0.045, 0.057), (0.082, 0.037, 0.035), skin, ry(0.6))
        s.cylinder((0.20, 0, 0), (0.303, 0, 0), 0.089, s.mat("ffd879", "dfa163"), 26)
        s.cylinder((0.29, 0, 0), (0.97, 0, 0), 0.097, s.mat("cf6664", "a04652"), 26)
