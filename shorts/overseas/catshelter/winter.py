"""Winter garden, practical props and weather. All shots use the same garden."""

from shelter import BIG, board

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

from random import Random

from birds import LIGHT, at, cos, ease, np, pi, rx, ry, rz, sin, vec
from yard import bowl
from yard_bh import glove

LIGHT["dawn"] = (
    "ffc29c",
    "fff2cb",
    (-0.31, -0.94, 0.55),
    (1, 0.963, 0.94),
    (0.79, 0.74, 0.88),
    1.37,
    0.15,
)
LIGHT["noon"] = (
    "65cdf1",
    "f0feff",
    (-0.65, -0.72, 1.33),
    (1, 1, 1),
    (0.70, 0.79, 0.92),
    1.32,
    0.16,
)
LIGHT["gust"] = (
    "6082ab",
    "c7d9fa",
    (0.33, -1, 0.7),
    (0.93, 0.96, 1),
    (0.57, 0.68, 0.91),
    1.15,
    0.17,
)
SPOT = vec(-1.24, 1.14, 0)
PORCH = vec(-0.714, 1.836, 0.054)


def yard(s, cam, detail=True, near=False, section=False):
    rng = Random(367)
    snow = s.mat("f6fbff", "b3c9ea", 0, 50)
    s.box((0, 0, -0.044), (40, 40, 0.088), snow)
    trim = s.mat("fff0ce", "d8a984", 0.49, 42)
    wood = s.mat("b87452", "75414b", 0.55, 41)
    beam = s.mat("e5a162", "a76647", 0.55, 44)
    blue = s.mat("6ab4bc", "437084", 0.5, 45)
    glass = s.mat("ffca65", "ffac44", 0.4, 43, lit=0.9)
    bank = s.mat("f7fbff", "c3daf6", 0.27, 9)
    for j in range(80 if detail else 25):
        x, y = rng.uniform(-2, 2), rng.uniform(-1.8, 2)
        if getattr(s, "clear_snow", False) and -1.76 < x < -0.315 and abs(y) < 0.5:
            rng.random()
            continue
        s.oval(
            (x, y, -0.001),
            (0.024 + rng.random() * 0.051, 0.014, 0.002),
            s.mat("d5e8ff", width=0, cast=False),
            rz(0.27),
            n=10,
        )
    if not detail:
        return
    # Porch on the north side. The short return wall shelters the sunny corner.
    for j in range(22):
        s.box((-0.854, 2.55, 0.067 + j * 0.134), (2.29, 0.114, 0.133), blue)
    for x in [-1.52, -0.42]:
        s.box((x, 2.47, 1.467), (0.811, 0.11, 1.03), trim)
        s.box((x, 2.391, 1.467), (0.702, 0.063, 0.907), glass)
        s.box((x, 2.342, 1.467), (0.037, 0.044, 0.94), trim)
        s.box((x, 2.341, 1.45), (0.748, 0.044, 0.041), trim)
        s.box((x, 2.339, 0.946), (0.88, 0.185, 0.06), wood)
        s.box((x, 2.333, 0.993), (0.87, 0.177, 0.04), bank)
    for j in range(8):
        s.box(
            (-0.856, 1.725 + j * 0.10, 0.619),
            (2.201, 0.099, 0.079),
            wood if j % 2 else beam,
        )
        s.box(
            (-0.856, 1.725 + j * 0.10, 0.026),
            (2.201, 0.099, 0.052),
            wood if j % 2 else beam,
        )
    s.box((-0.856, 1.689, 0.56), (2.211, 0.09, 0.075), wood)
    s.box((-0.856, 1.698, 0.668), (2.219, 0.119, 0.034), snow)
    for x in [-1.88, 0.153]:
        s.box((x, 1.777, 1.44), (0.122, 0.129, 1.582), trim)
        for z in [0.741, 2.155]:
            s.box((x, 1.777, z), (0.159, 0.159, 0.088), beam)
    s.box((-0.866, 2.103, 2.303), (2.45, 1.131, 0.122), wood, rx(0.211))
    s.box((-0.866, 2.103, 2.386), (2.47, 1.151, 0.079), bank, rx(0.211))
    if near or cam.B[2, 0] > -0.54:
        for j in range(3 if section else 11):
            s.box((-1.981, 1.463, 0.052 + j * 0.104), (0.098, 1.962, 0.102), beam)
        s.box((-1.981, 1.463, 0.326 if section else 1.158), (0.16, 2, 0.048), bank)
        for y in ([] if section else [0.525, 1.64]):
            s.box((-1.902, y, 0.59), (0.088, 0.099, 1.19), wood)
            s.box((-1.902, y, 1.19), (0.111, 0.122, 0.035), bank)
    for j in range(-18, 19):
        x = j * 0.16
        s.box((x, 2.816, 0.507), (0.153, 0.054, 1.016), beam)
        s.box((x, 2.816, 1.033), (0.154, 0.072, 0.04), bank)
    for z in [0.237, 0.807]:
        s.box((0, 2.763, z), (6, 0.061, 0.068), wood)
    for j, (x, y, h) in enumerate(
        [
            (1.52, 1.76, 1.48),
            (2.06, 1.19, 0.95),
            (0.818, 2.36, 0.89),
            (-2.51, 1.46, 1.27),
            (-2.36, 0.16, 0.76),
            (1.97, -0.51, 0.77),
        ]
    ):
        if cam.B[2, 0] < -0.52 and x < 0 and not near:
            continue
        s.cylinder((x, y, 0), (x, y, 0.58 * h), h * 0.061, wood)
        pine = s.mat("419280" if j % 2 else "378679", "275a68", 0.37, 9)
        for a in range(3):
            for b, m in [(0, pine), (1, bank)]:
                rad = h * (0.31 - 0.049 * a - 0.026 * b)
                z = h * (0.155 + 0.209 * a + 0.052 * b)
                q = np.linspace(0, 2 * pi, 24, endpoint=False)
                s.surface(
                    np.stack(
                        [
                            np.stack(
                                [
                                    x + rad * r * np.cos(q),
                                    y + rad * r * np.sin(q),
                                    z + h * dz + 0.018 * r * np.sin(5 * q + j),
                                ],
                                1,
                            )
                            for r, dz in [
                                (0, 0),
                                (1, 0),
                                (0.95, 0.056),
                                (0.043, 0.46),
                                (0, 0.462),
                            ]
                        ]
                    ),
                    m,
                )
        for a in range(5):
            s.oval(
                (x + rng.uniform(-0.32, 0.32), y + rng.uniform(-0.29, 0.23), 0.02),
                (0.21, 0.16, 0.065 + rng.random() * 0.076),
                bank,
                n=14,
            )
    for j in range(13):
        s.oval(
            (0.33 + j * 0.164, 2.313 + 0.09 * sin(j), 0),
            (0.225, 0.247, 0.115 + rng.random() * 0.113),
            bank,
            n=14,
        )


def gloved_cut(s, u):
    p = [
        vec(-0.367, y, z)
        for y, z in [
            (-BIG / 2, 0.014),
            (-BIG / 2, 0.333),
            (BIG / 2, 0.333),
            (BIG / 2, 0.014),
            (-BIG / 2, 0.014),
        ]
    ]
    pos = 4 * ease(u, 0, 0.77)
    for j in range(4):
        if pos <= j:
            break
        tip = p[j] + (p[j + 1] - p[j]) * min(1, pos - j)
        s.cylinder(p[j], tip, 0.0035, s.mat("36445e", width=0, lit=1))
    if pos == 0:
        tip = p[0]
    with at(s, tip + vec(-0.28, 0.42, 0.14) * ease(u, 0.77, 1), rz(1.93) @ ry(-0.41)):
        s.box((0.037, 0, 0), (0.079, 0.009, 0.027), s.mat("c8ddea", "6e7891", 0.53))
        s.box((0.129, 0, 0), (0.158, 0.032, 0.045), s.mat("0aacac", "086d7c", 0.76))
        s.box((0.108, -0.018, 0), (0.033, 0.009, 0.016), s.mat("ffd472", "f58832", 0.4))
        glove(s, (0.158, 0.026, 0), 0.59)
    if u > 0.77:
        v = ease(u, 0.77, 1)
        s.box(
            (-0.36 - 0.18 * v, -0.38 * v, 0.173 - 0.11 * v),
            (0.014, BIG, 0.318),
            board(s, "e4ebed", "a0b7ca"),
            ry(-1.19 * v),
        )


def liquid(s, p, r=0.015, d=1):
    s.oval(p, (r, r, r * d), s.mat("57d9fc", "268fd7", 0.55, 37, lit=0.38))
    s.oval(
        np.add(p, [-0.29 * r, -0.8 * r, 0.4 * r * d]),
        (0.22 * r, 0.13 * r, 0.23 * r * d),
        s.mat("edffff", width=0, lit=1),
    )


def spill(s, p, rad, u):
    if not u:
        return
    s.oval(
        p,
        (rad * u, 0.68 * rad * u, 0.005),
        s.mat("57d3ef", "228fd3", 0.42, 9, 0.35),
        n=42,
    )
    for i in range(9):
        a = 2 * pi * i / 9
        v = (u * 1.6 + 0.13 * i) % 1
        liquid(
            s,
            np.add(
                p,
                [
                    rad * u * cos(a),
                    0.6 * rad * u * sin(a),
                    0.003 + 0.058 * sin(v * pi) * (1 - u),
                ],
            ),
            0.008,
            0.7,
        )


def stream(s, t, stop):
    water = s.mat("63d3ec", "51aadb", 0.41, 9, lit=0.52)
    tip = min(stop, -1.12 + t * 1.76)
    if tip <= -1.12:
        return
    # Irregular banks and white streaks keep the current legible end-on.
    q = np.linspace(-1.12, tip, 101)
    edge = 0.081 + 0.012 * np.sin(25 * q - 5 * t) + 0.006 * np.cos(q * 49 - 9 * t)
    grid = np.array(
        [
            np.stack([q, edge * i, np.full_like(q, z)], 1)
            for i, z in [(-1, 0), (-1, 0.052), (1, 0.052), (1, 0)]
        ]
    )
    s.surface(grid, water, wrap=False)
    for i in [-1, 1]:
        s.line(
            np.stack([q, edge * i, q * 0 + 0.052], 1),
            0.0018,
            s.mat("aff4ff", width=0, lit=0.8),
        )

    for j in range(37):
        x = -1.12 + ((t * 1.76 + 0.13 * j) % 2.24)
        if x < tip:
            s.oval(
                (x, 0.071 * cos(23 * j), 0.052),
                (0.026, 0.005, 0.002),
                s.mat("dcfcff", width=0, lit=1),
                n=10,
            )
    s.oval((tip, 0, 0.028), (0.029, 0.076, 0.024), water)


def deep_bowl(s, p, angle=0):
    with at(s, p, ry(angle) @ np.diag([0.515, 0.515, 0.887])):
        bowl(s)


def burst(s, t, stop, z):
    mat = s.mat("f7ffff", width=0, lit=0.95, cast=False)
    for j in range(69):
        x = -1.34 + (1.31 * t + 0.773 * j) % 1.78
        if x < stop:
            s.oval(
                (x, 0.077 * sin(14 * j), z + 0.065 * cos(31 * j) - 0.07 * (x + 0.41)),
                (0.015, 0.004, 0.005),
                mat,
                ry(0.16),
                n=8,
            )


def domestic(s):
    # A different silhouette in a lighted house window.
    warm = s.mat("ffcc76", width=0, lit=1)
    cocoa = s.mat("75405a", "5f354c", 0.83, 71, lit=0.71)
    trim = s.mat("fff5ce", "e0b484", 0.87, 52)
    s.box((0, 0.152, 0.331), (2.2, 0.1, 2.22), s.mat("6699b4", "3a5f86"))
    s.box((0, 0.091, 0.321), (0.964, 0.051, 0.886), warm)
    for i in [-1, 1]:
        s.box((i * 0.481, 0.019, 0.324), (0.068, 0.093, 0.99), trim)
        s.box((0, 0.019, 0.324 + i * 0.47), (1.06, 0.096, 0.064), trim)
        s.box((i * 0.322, 0.042, 0.324), (0.021, 0.042, 0.89), trim)
    s.box((0, -0.08, -0.111), (1.17, 0.34, 0.074), trim)
    s.box((0, -0.19, -0.066), (1.19, 0.14, 0.039), s.mat("effaff", "b0c5de"))
    s.oval((0.024, 0, 0.09), (0.143, 0.062, 0.211), cocoa)
    s.oval((0.014, -0.006, 0.31), (0.152, 0.071, 0.113), cocoa)
    for i in [-1, 1]:
        s.line([(i * 0.067, 0, 0.351), (i * 0.13, 0, 0.492)], [0.075, 0.003], cocoa, 24)
    q = np.linspace(0, 1, 28)
    s.line(
        np.stack([0.094 + 0.162 * np.sin(q * 2.8), q * 0, 0.023 + 0.231 * q**2], 1),
        0.03 - 0.013 * q,
        cocoa,
        18,
    )


def snowdrifts(s, cam, scene, phase):
    """Near banks, shadow pools and blades of winter grass on the ground plane."""
    sky = s.weather
    night = sky == "winter"
    # Vary the near bank between setups. Match the wide shot at both loop points.
    wide = scene in {
        "loop",
        "replay",
        "plain",
        "reveal",
        "thaw",
        "wind",
        "pull",
        "move",
        "open",
        "storm",
    }
    key = sum(map(ord, scene)) if not wide else 451
    rng = Random(key)
    shift = 0 if wide else (phase - 0.5) * rng.uniform(-0.081, 0.081)
    span = cam.span
    right, down, forward = cam.B
    rot = rz(np.arctan2(right[1], right[0]))

    def ground(x, y):
        ray = cam.o + span * (right * (x + shift - 0.5) + down * (y - 0.5) * 16 / 9)
        return ray - forward * (ray[2] / forward[2])

    def paint(day, dusk, width=0):
        return s.mat(dusk if night else day, width=width, lit=1, cast=False, group=50)

    wash = paint("d3e5fa", "8da5e2")
    cool = paint("bcd4f2", "798fc8")
    ridge = paint("e6f2fc", "b8cbf8")
    cap = paint("fcfeff", "d0dffd")
    stem = paint("96a886", "78869f", 0.26)
    glint = paint("e5bd79", "cca580", 0.25)
    # Keep the arc of empty snow clear between the observer and the door.
    for j in range(13 if not wide else 24):
        x = rng.random()
        y = rng.uniform(0.765 if not wide else 0.675, 1.02)
        if scene in ("tracks", "morning") and 0.1 < x < 0.9:
            continue
        a = rng.uniform(0.01, 0.061)
        p = ground(x, y)
        s.oval(
            p,
            (span * a, span * 0.009, span * 0.0017),
            wash if j % 4 else cap,
            rot @ rz(0.21),
            n=12,
        )
    for side in (-1, 1):
        x = 0.5 + side * rng.uniform(0.404, 0.508)
        y = rng.uniform(0.831, 0.925) + (0.055 if scene == "tracks" else 0)
        if scene == "straw":
            y = 0.971 + 0.013 * side
        elif scene == "burrow":
            y += 0.078
        size = rng.uniform(0.74, 1.08)
        p = ground(x, y)
        if scene == "drops":
            # The angled table extends farther on screen than the snow plane.
            p[1] = min(p[1], -0.712)
        with at(s, p, rot, span * size):
            s.oval((-0.022, 0, 0), (0.276, 0.113, 0.012), wash, n=26)
            s.oval((-0.014, 0, 0.004), (0.208, 0.08, 0.017), cool, n=26)
            if (side == 1) == bool(key % 2) and scene not in ("tracks", "straw"):
                for j in range(5):
                    k = (j - 2) / 2
                    h = rng.uniform(0.095, 0.164)
                    a = -side * 0.066
                    s.line(
                        np.array(
                            [
                                (a, 0.03, 0),
                                (a + 0.018 * k, 0.032, h * 0.66),
                                (a + 0.051 * k, 0.04, h),
                            ]
                        ),
                        np.array([0.008, 0.006, 0.001]),
                        stem if j % 2 else glint,
                        7,
                    )
            for dx, dy, r, h in [
                (0, 0.025, 0.157, 0.082),
                (-side * 0.106, -0.016, 0.077, 0.047),
                (side * 0.123, -0.021, 0.105, 0.059),
            ]:
                s.oval((dx, dy, 0.007), (r, r * 0.65, h), ridge, n=22)
                s.oval(
                    (dx + 0.009, dy + 0.01, 0.016),
                    (r * 0.905, r * 0.563, h * 0.951),
                    cap,
                    n=22,
                )
            for dx in (0.187, 0.213):
                s.oval((-side * dx, -0.042, 0.003), (0.019, 0.012, 0.011), ridge, n=12)


def worktop(s):
    """Planks and small knots sit below the two samples, fixed to the worktop."""
    for plank in range(-2, 3):
        y = plank * 0.223
        s.box(
            (0, y, 0.033),
            (1.5, 0.219, 0.063),
            board(s, "efb787" if plank % 2 else "e9ab7e", "ba6843", 9),
        )
        grain = s.mat("d99568", "c4865f", width=0, group=9, lit=0.8, cast=False)
        gleam = s.mat("f7c38d", "e4ad7e", width=0, group=9, lit=0.7, cast=False)
        with at(s, (0, y, 0.065)):
            for k in range(4):
                x = np.linspace(-0.55 + 0.074 * k, 0.55 - 0.052 * k, 60)
                cx = 0.136 if plank % 2 else -0.116
                h = -0.071 + 0.047 * k + 0.005 * np.sin(x * 21 + plank + k)
                h += (0.009 if k >= 2 else -0.009) * np.exp(-(((x - cx) * 9) ** 2))
                for a, b in ((2, 19), (28, 54)):
                    s.line(
                        np.stack((x[a:b], h[a:b], 0 * x[a:b]), axis=1),
                        0.00235 * np.sin(np.linspace(0.04, 3.10, b - a)),
                        gleam if k % 2 else grain,
                        6,
                    )
            for n in range(3):
                s.oval(
                    (cx, 0, 0.0003 * n),
                    (0.042 - 0.013 * n, 0.014 - 0.005 * n, 0.00045),
                    grain if n != 1 else gleam,
                    n=20,
                )
