from birds import *
from random import Random

Z = 0.51
PEG = 0.272
SMALL = 0.098
BIG = 0.182


def front(s, r, peg=1, plug=False, bark=False):
    m = (
        s.mat("ffbb69", "d5854b", 0.9, 9)
        if not bark
        else s.mat("a16244", "71403b", 0.9, 9)
    )
    if r < 0.003:
        s.box((0, 0.018, 0.39), (0.6, 0.036, 0.78), m)
    else:
        # Tunnel and outer face share the exact circle, including the four corner rays.
        a = np.sort(
            np.r_[
                np.linspace(0, 2 * pi, 97)[:-1],
                [
                    np.arctan2(z, x) % (2 * pi)
                    for z in (-Z, 0.78 - Z)
                    for x in [-0.30, 0.30]
                ],
            ]
        )
        c, b = np.cos(a), np.sin(a)
        edge = np.minimum(
            0.30 / np.maximum(1e-7, abs(c)),
            np.where(b > 0, 0.78 - Z, Z) / np.maximum(1e-7, abs(b)),
        )

        def ring(d, y):
            return np.stack([d * c, np.full_like(c, y), Z + d * b], 1)

        for y in (0, 0.036):
            s.surface(np.array([ring(r, y), ring(edge, y)]), m)
        s.surface(
            np.array([ring(r, 0), ring(r, 0.036)]), s.mat("b96136", "834330", 0.82, 10)
        )
        s.surface(np.array([ring(edge, 0), ring(edge, 0.036)]), m)
    stain = s.mat("e89651" if not bark else "804539", width=0, lit=0.34)
    for x, z, h in [
        (-0.248, 0.53, 0.19),
        (0.212, 0.57, 0.13),
        (0.189, 0.142, 0.084),
        (-0.176, 0.12, 0.045),
        (-0.201, 0.281, 0.075),
        (0.268, 0.34, 0.08),
    ]:
        a = np.linspace(-1, 1, 19)
        s.line(
            np.stack([x + 0.006 * np.sin(4 * a), a * 0 - 0.001, z + h * a], 1),
            0.003 * (1 - a * a) + 0.0001,
            stain,
        )
    for x, z in [(-0.234, 0.184), (0.226, 0.375)]:
        s.oval((x, -0.001, z), (0.013, 0.002, 0.033), stain)
        s.oval((x, -0.003, z), (0.008, 0.002, 0.023), m)
    if not bark:
        for i in (-1, 1):
            for z in (0.046, 0.742):
                s.oval(
                    (i * 0.266, 0, z),
                    (0.012, 0.005, 0.012),
                    s.mat("c2794a", "91482b", 0.4, 11),
                )
    if peg > 0:
        dowel(s, peg)
    elif plug:
        s.oval(
            (0, -0.002, PEG),
            (0.032, 0.004, 0.032),
            stain if plug == True else s.mat("522535"),
        )
    s.peg = s.origin + s.transform @ vec(0, -0.13, PEG) if peg else None


def dowel(s, k=1):
    s.cylinder(
        (0, 0, PEG),
        (0, -0.233 * k, PEG),
        0.032,
        s.mat("f39947", "b45531", 0.84, 11),
        32,
    )
    s.oval(
        (0, -0.233 * k, PEG),
        (0.033, 0.009, 0.033),
        s.mat("ffcf75", "f3963f", 0.7, 12),
        n=32,
    )
    for i in (1, 2):
        a = np.linspace(0, 2 * pi, 28)
        s.line(
            np.stack(
                [0.011 * i * np.cos(a), a * 0 - 0.243 * k, PEG + 0.011 * i * np.sin(a)],
                1,
            ),
            0.0016,
            s.mat("db8437", width=0, lit=0.83),
        )


def house(
    s,
    r=SMALL,
    roof=1,
    vents=1,
    peg=1,
    clean=True,
    door=0,
    cut=False,
    drain=True,
    plug=False,
    cap=True,
):
    pine = s.mat("f5a55c", "ba633b", 0.94, 3)
    trim = s.mat("c1723e", "893d32", 0.78, 10)
    brass = s.mat("ffca56", "b26738", 0.68, 12)
    slate = s.mat("24998d", "13576b", 0.94, 15)
    if cut != "front":
        front(s, r, peg, plug)
    s.box((0, 0.46, 0.39), (0.6, 0.04, 0.78), pine)
    s.box((0, 0.24, 0.019), (0.602, 0.48, 0.038), trim)
    if drain:
        for x in (-0.178, 0.178):
            for y in (0.132, 0.344):
                for z in (-0.001, 0.039):
                    s.oval(
                        (x, y, z),
                        (0.028, 0.028, 0.002),
                        s.mat("482333", width=0.45, lit=0.8),
                    )
    for i in (-1, 1):
        if cut == "side" and i == 1:
            continue
        with at(s, (i * 0.282, 0.238, 0.754), rx(0) @ ry(-door if i == 1 else 0)):
            s.box((0, 0, -0.344), (0.036, 0.404, 0.744), pine)
            if vents:
                for j in (-1, 0, 1):
                    for sign in (-1, 1):
                        s.oval(
                            (sign * 0.018, 0.104 * j, -0.065),
                            (0.004, 0.03 * vents, 0.03 * vents),
                            s.mat("582c37", "382438", 0.55, 10),
                            n=28,
                        )
            if clean and i == 1:
                for j in (-1, 1):
                    s.box((0.02, 0.15 * j, -0.007), (0.01, 0.055, 0.082), brass)
                    s.cylinder(
                        (0.028, 0.15 * j - 0.032, 0),
                        (0.028, 0.15 * j + 0.032, 0),
                        0.014,
                        trim,
                    )
                s.oval((0.024, 0, -0.643), (0.031, 0.037, 0.026), brass)
    if cap:
        d = 0.48 + 0.209 * roof
        y = 0.48 - d / 2
        s.box(
            (0, y, 0.808 + roof * y * 0.26),
            (0.61 + 0.09 * roof, d, 0.056),
            pine if roof == 0 else slate,
            tilt=0.26 * roof,
        )
        if roof:
            s.box(
                (0, y, 0.775 + roof * y * 0.26),
                (0.683, d - 0.01, 0.018),
                trim,
                tilt=0.26 * roof,
            )
            s.box(
                (0, 0.24, 0.77 + 0.24 * roof * 0.26),
                (0.6, 0.48, 0.024),
                pine,
                tilt=0.26 * roof,
            )
            for i in (-1, 1):
                v = np.array(
                    [
                        [i * 0.3, 0.48, 0.78],
                        [i * 0.3, 0, 0.78],
                        [i * 0.3, 0.48, 0.78 + 0.48 * 0.26 * roof],
                    ]
                )
                s.mesh(v, np.array([[i, 0, 0]] * 3), np.array([[0, 1, 2]]), pine)
            s.box(
                (0, 0.472, 0.78 + 0.24 * 0.26 * roof),
                (0.60, 0.018, 0.48 * 0.26 * roof),
                pine,
            )


def pole(s, cone=1):
    steel = s.mat("b2cfd9", "627a92", 0.9, 3)
    s.cylinder((0, 0.24, -4), (0, 0.24, 0), 0.059, steel, 32)
    s.box((0, 0.24, -0.022), (0.29, 0.24, 0.044), steel)
    if cone:
        a = np.linspace(0, 2 * pi, 73)[:-1]

        def ring(r, z):
            return np.stack([r * np.cos(a), 0.24 + r * np.sin(a), a * 0 + z], 1)

        rad = 0.062 + 1.02 * cone
        z = -0.36 - 0.58 * cone
        s.surface(
            np.array([ring(rad, z), ring(0.065, -0.36)]),
            s.mat("44b6ae", "22637b", 0.94, 14),
        )
        s.surface(np.array([ring(rad, z), ring(rad, z - 0.032)]), steel)
        s.cylinder((0, 0.24, -0.39), (0, 0.24, -0.29), 0.086, steel)


def nest(s, p=(0, 0.239, 0.04), k=1, eggs=0, babies=0, t=0, old=False):
    rng = Random(12)
    with at(s, p, I, k):
        moss = [
            s.mat(a, b, 0.51, 1)
            for a, b in [
                ("a2b652", "686737"),
                ("8d9a44", "56452d"),
                ("d7b267", "8f5031"),
                ("ffe7b5", "bd8551"),
            ]
        ]
        s.oval((0, 0, 0.047), (0.231, 0.186, 0.054), moss[2], n=32)
        for j in range(3):
            for i in range(21):
                a = 2 * pi * (i + j * 0.38) / 21
                s.oval(
                    (
                        (0.182 - j * 0.013) * cos(a),
                        (0.145 - j * 0.012) * sin(a),
                        0.05 + 0.031 * j + rng.random() * 0.012,
                    ),
                    (0.04, 0.069, 0.032),
                    moss[2 if old else rng.choice([0, 1, 2]) if j < 2 else 3],
                    rz(a) @ rx(0.24 * sin(8 * a)),
                    n=12,
                )
        for i in range(eggs):
            a = i * 2 * pi / 6
            x, y = (0, 0) if i == 6 else (0.092 * cos(a), 0.083 * sin(a))
            s.oval(
                (x, y, 0.133),
                (0.041, 0.039, 0.056),
                s.mat("fff7df", "eac3b5", 0.67, 4),
                ry(0.42 * cos(a)),
                n=24,
            )
            for j in range(5):
                q = rng.random() * 2 * pi
                s.oval(
                    (x + 0.022 * cos(a) + 0.021 * cos(q), y + 0.021 * sin(q), 0.18),
                    (0.003, 0.003, 0.003),
                    moss[2],
                    n=8,
                )
        for i in range(babies):
            chick(
                s,
                ((i - 1) * 0.10, 0, 0.1),
                0.95,
                0.5 + 0.5 * sin(10 * t + 2 * i),
                pi - 0.32 * (i - 1),
            )
