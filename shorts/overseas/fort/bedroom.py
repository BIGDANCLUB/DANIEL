"""Draped surfaces, set, practical light sources and props for the night shoot."""

from PIL import Image
import numpy as np
from kid import (
    Camera,
    I,
    LIGHT,
    Scene,
    at,
    cos,
    globe,
    head,
    kid,
    lattice,
    pi,
    puppy,
    rod,
    rx,
    ry,
    rz,
    sin,
    star,
    unit,
)
import cv2

cv2.setNumThreads(1)
LIGHT["night"] = (
    "151539",
    "484777",
    (0.62, 1.45, 1.65),
    (0.86, 0.87, 1),
    (0.51, 0.49, 0.76),
    1.4,
    0.18,
)
LIGHT["glow"] = (
    "121130",
    "242047",
    (-0.28, 1.1, -0.69),
    (0.87, 0.90, 1),
    (0.45, 0.46, 0.78),
    1.45,
    0.17,
)
LIGHT["sunrise"] = (
    "ffcf9b",
    "ffe9ca",
    (1, 1, 1.12),
    (1, 0.97, 0.87),
    (0.84, 0.62, 0.64),
    1.5,
    0.12,
)


def new(mode="night"):
    s = Scene(mode)
    s.lamps = []
    return s


def bulb(s, p, size, light):
    s.lamps.append((s.origin + s.transform @ p, np.broadcast_to(size, (2,)), light))


def render(s, cam, w=1080, h=1920, aa=1):
    img = s.render(
        cam, w * aa, h * aa, ss=1, line=w * aa * 0.0044, shadow_span=cam.span * 1.68
    )
    if s.lamps:
        y, x = np.mgrid[:160, :96]
        tint = np.zeros((160, 96, 3), np.float32)
        for p, size, light in s.lamps:
            u, v = cam.project(p, w, h)
            a, b = size * w / cam.span
            tint += (
                np.exp(-(((x * w / 96 - u) / a) ** 2) - ((y * h / 160 - v) / b) ** 2)[
                    :, :, None
                ]
                * light
            )
        glow = cv2.resize(
            np.uint8(np.minimum(255, tint)), img.size, interpolation=cv2.INTER_CUBIC
        )
        # Screen blend keeps ink legible under the glow.
        img = Image.fromarray(
            255 - cv2.multiply(255 - np.asarray(img), 255 - glow, scale=1 / 255)
        )
    return img if aa == 1 else img.resize((w, h), Image.Resampling.LANCZOS)


def puff(s, p, sz, m, R=I, ex=0.49, n=48):
    g = globe(n)
    b = np.sign(g) * abs(g) ** ex
    s.mesh(
        (b * sz) @ R.T + p,
        unit(g * abs(g) ** (1 - ex) / sz) @ R.T,
        lattice(n // 2 + 1, n),
        m,
    )


def room(s, door=0.0, mom=False, day=False):
    lit = lambda c: s.mat(c, width=0, lit=1, cast=False)
    wall = lit("ffcda5" if day else "363567")
    rail = s.mat("c47759" if day else "585683", "39375d", 0.85, 3)
    s.box((0, -1.15, 1), (6, 0.06, 5), wall)
    s.box((0, 0, -0.52), (12, 36, 0.08), lit("e6a47b" if day else "48416a"))
    for x in np.arange(-2.5, 2.51, 0.18):
        s.box((x, -1.111, 1), (0.009, 0.005, 4.4), lit("ffdcb7" if day else "3c3c70"))
    for z in [-0.395, 0.17]:
        s.box((1.28, -1.08, z), (3.26, 0.1, 0.059), rail)
    # Recessed window and night sky
    with at(s, (0.37, -1.04, 1.08)):
        s.box((0, 0, 0), (0.91, 0.035, 1.09), lit("a2e5ff" if day else "222654"))
        s.oval(
            (0.163, 0.038, 0.174),
            (0.142, 0.009, 0.142),
            lit("fff889" if day else "fff2c0"),
            n=56,
        )
        if not day:
            s.oval((0.099, 0.052, 0.224), (0.12, 0.009, 0.12), lit("222654"), n=52)
            for j in range(19):
                x, z = 0.401 * sin(j * 46), 0.499 * cos(j * 19.5)
                if (x - 0.163) ** 2 + (z - 0.174) ** 2 > 0.022:
                    star(
                        s, (x, 0.036, z), 0.009 + 0.013 * (j % 3), lit("aabfff"), tips=4
                    )
        for i in [-1, 0, 1]:
            s.box((i * 0.45, 0.057, 0), (0.047, 0.046, 1.16), rail)
            s.box((0, 0.06, i * 0.545), (0.946, 0.046, 0.041), rail)
        s.box((0, 0.065, -0.572), (1.02, 0.175, 0.049), rail)
        for i in [-1, 1]:
            for j in range(3):
                s.oval(
                    (i * (0.451 + 0.054 * j), 0.121, 0.026),
                    (0.057, 0.049, 0.74),
                    s.mat("897abc", "595592", 0.56, 1),
                    ry(i * 0.042),
                )
    # Door opens on its right-hand hinge.
    with at(s, (-0.842, -1.01, -0.48)):
        for i in [-1, 1]:
            s.box((i * 0.487, 0, 1.022), (0.092, 0.15, 2.1), rail)
        s.box((0, 0, 2.055), (1.057, 0.15, 0.098), rail)
        s.box(
            (0, -0.06, 1), (0.903, 0.02, 2), lit("ffdb83" if door > 0.001 else "181630")
        )
        if door > 0.001:
            bulb(s, (0.33, 0.1, 1.06), (0.45, 1.37), np.array([132, 69, 14]) * door)
            grid = np.array(
                [
                    [[0.44 - 0.9 * door, 0, 0.006], [0.44, 0, 0.006]],
                    [[0.44 - 1.6 * door, 2.5, 0.007], [0.94, 2.5, 0.007]],
                ]
            )
            s.surface(grid, lit("efae76"), False)
        if mom:
            silhouette = lit("583752")
            for i in [-1, 1]:
                rod(
                    s,
                    (0.197 + i * 0.087, 0.02, 0.48),
                    (0.197 + i * 0.087, 0.02, 0.08),
                    0.07,
                    silhouette,
                )
                s.oval(
                    (0.197 + i * 0.087, 0.013, 0.054), (0.083, 0.085, 0.053), silhouette
                )
            puff(s, (0.206, 0.017, 0.87), (0.238, 0.095, 0.48), silhouette, ex=0.72)
            nod = getattr(s, "nod", 0)
            s.oval(
                (0.213 - 0.03 * nod, 0.03, 1.497 - 0.027 * nod),
                (0.155, 0.119, 0.21),
                silhouette,
                ry(-0.16 * nod),
            )
            s.oval(
                (0.336 - 0.062 * nod, 0.031, 1.64 - 0.009 * nod),
                (0.078, 0.091, 0.085),
                silhouette,
            )
            rod(s, (0.327, 0.041, 1.25), (0.4, 0.04, 0.801), 0.063, silhouette)
        with at(s, (-0.449, 0.132, 0), rz(door * 1.42)):
            s.box(
                (0.45, 0, 1.007),
                (0.9, 0.049, 1.989),
                s.mat("676698", "454576", 0.76, 3),
            )
            for z in [0.501, 1.513]:
                s.box((0.449, 0.031, z), (0.718, 0.03, 0.758), rail)
            s.oval(
                (0.808, 0.087, 0.941), (0.063, 0.067, 0.063), s.mat("f7b44c", "b66349")
            )


def bed(s, pillows=True):
    m = s.mat("b76752" if s.weather == "sunrise" else "805481", "483967", 1, 6)
    puff(s, (0, 0.205, -0.218), (0.736, 1.025, 0.091), m, ex=0.21)
    puff(
        s, (0, 0.2, -0.077), (0.705, 1, 0.078), s.mat("b0abe8", "7d70b1", 1, 9), ex=0.22
    )
    for i in [-1, 1]:
        for y in [-0.727, 1.125]:
            z = 0.49 if y < 0 else -0.05
            s.cylinder((i * 0.682, y, -0.48), (i * 0.682, y, z), 0.058, m, 32)
            s.oval((i * 0.682, y, z), (0.075, 0.075, 0.072), m, n=32)
    puff(s, (0, -0.741, 0.143), (0.683, 0.058, 0.313), m, ex=0.34)
    for x in [-0.33, 0, 0.33]:
        star(s, (x, -0.674, 0.337), 0.073, s.mat("ffa660", width=0.55), tips=4)
    if pillows:
        pillow(s, (0, -0.412, 0.125), 0.1)


def pillow(s, p, a=0):
    puff(s, p, (0.496, 0.262, 0.138), s.mat("ffe2d4", "cd99b7", 0.97, 5), rx(a), 0.57)


def blanket(
    s, rise=1, opening=False, layer=0, t=0, edge=0.75, breath=0, tuck=0, pull=1
):
    # Two continuous cloth meshes share a height field. Rolls follow the edge tangents.
    for outer in [False, True]:
        if outer and not layer:
            continue
        v, u = np.mgrid[0:1:82j, -1:1:117j]
        x = u * (0.756 if outer else 0.74)
        back = -0.67 if opening else -0.087
        y = back + v * ((edge if not opening else -0.245 + 0.655 * pull) - back)
        if outer:
            y -= 0.041 + (1 - layer) * (0.94 + 0.08 * u)
        y += 0.021 * np.cos(9 * u + 2 * y)
        if opening:
            shape = np.exp(-((x / 0.51) ** 4) - ((np.minimum(y, 0) / 0.55) ** 4))
        else:
            shape = np.exp(-((x / 0.46) ** 4) - (((y - 0.214) / 0.39) ** 4))
        folds = 0.029 * np.sin(22 * x + 5 * y + 0.52 * np.cos(y * 10)) + 0.013 * np.cos(
            39 * x - 4 * y
        )
        drop = np.maximum(0, (abs(x) - 0.646) / 0.11) ** 2
        z = (
            0.061
            + rise * (0.862 + breath) * shape
            + folds * (0.48 + 0.52 * rise)
            - drop * 0.145
        )
        z += 0.075 * np.exp(-(((x + 0.22) / 0.234) ** 2) - ((y - 0.58) / 0.33) ** 2)
        if not opening:
            z += (
                0.278
                * np.exp(-(((y + 0.36) / 0.332) ** 4))
                * np.exp(-((x / 0.55) ** 6))
            )
        if not outer and layer:
            z -= 0.058 * layer * np.exp(-((x / 0.57) ** 4)) * shape
        if outer:
            z += (
                0.062
                + 0.33 * np.sin(layer * pi) * (v**3)
                + 0.018 * np.cos(x * 16 + y * 4)
            )
        z += (
            tuck
            * np.exp(-((x / 0.419) ** 4))
            * (0.19 + breath)
            * np.exp(-(((y - 0.274) / 0.46) ** 2))
        )
        if opening:
            z += 0.059 + 0.025 * np.cos(x * 14) * (v**4)
        x = np.clip(x, -0.651, 0.651) + (x - np.clip(x, -0.651, 0.651)) * 0.51
        grid = np.stack([x, y, z], 2)
        col, sh, hem = (
            ("4956a2", "292f65", "a39ae8") if outer else ("ed8086", "a8507d", "ffcfa4")
        )
        mat = s.mat(
            col, sh, 0.76, 9, alt=hem, altshadow="80699f" if outer else "db9092"
        )
        mask = np.minimum(v - 0.92, 0.956 - v)
        if outer:
            mask = np.maximum(
                mask, 0.009 - ((u * 5) % 1 - 0.5) ** 2 - ((v * 4) % 1 - 0.5) ** 2
            )
        s.surface(grid, mat, False, mask.ravel())
        for curve in [grid[-1], grid[0], grid[:, 0], grid[:, -1]]:
            s.line(curve, 0.016, s.mat(hem, width=0.67, group=9), 10)


def game(s, p=(0, 0.294, -0.26), R=rx(-0.31), t=0):
    # Pebble with two raised grips and a fan of ventilation slots.
    with at(s, p, R):
        shell = s.mat("ffad39", "e4563b", 1.17, 5)
        dark = s.mat("512952", "2d1b44", 0.86, 6)
        puff(s, (0, 0, 0), (0.165, 0.043, 0.102), shell, ex=0.72)
        for i in [-1, 1]:
            s.oval(
                (i * 0.113, 0.002, -0.037),
                (0.056, 0.038, 0.086),
                shell,
                ry(-i * 0.38),
                n=32,
            )
            s.oval(
                (i * 0.099, 0.009, 0.081 + 0.004 * sin(t * 21 + i)),
                (0.025, 0.02, 0.018),
                dark,
            )
        for j in range(-2, 3):
            s.oval(
                (j * 0.022, 0.044, -0.005),
                (0.005, 0.002, 0.02 - 0.004 * abs(j)),
                dark,
                ry(0.19 * j),
            )
        bulb(s, (0, -0.03, 0.086), (0.284, 0.27), [32, 103 + 10 * cos(9 * t), 164])


def inside(s, k, t, mood="grin", phones=0, sock=0, turn=0, op=1, roll=0, layer=0):
    bed(s, False)
    blanket(s, opening=True, layer=layer, t=t, breath=0.01 * sin(t * 3))
    with at(s, (0, 0, 0.554 + 0.007 * sin(4 * t))):
        kid(
            s,
            k,
            mood,
            t,
            rz(turn) @ ry(roll + 0.046 * sin(4 * t)) @ rx(-0.115 + 0.036 * cos(6 * t)),
            phones,
            op=op,
            mode="play",
            sock=sock,
        )
        game(s, t=t)
    return Camera((0, 0.07, 0.454), (0.11, 1, 0.044), 0.874)


def outside(s, t, rise=1, glow=0, layer=0, door=0, mom=False, day=False):
    room(s, door, mom, day)
    bed(s)
    blanket(s, rise, layer=layer, t=t, breath=0.014 * sin(t * 3.3))
    puppy(s, (0.116, 0.965, 0), t, "chin", -0.79, 0.88, nod=0.22, turn=0.39)
    if glow:
        bulb(s, (0, 0.573, 0.543), (0.506, 0.525), np.array([136, 232, 277]) * glow)
    return Camera((0, 0.15, 0.335), (0.246, 1, 0.514), 1.942)


def pretend(s, k, t, mood="fake", roll=0.18, lift=0):
    room(s, 0.55, True)
    bed(s, False)
    pillow(s, (0, -0.35, 0.134), 0.16)
    with at(s, (0, -0.21, 0.427 + lift + 0.007 * sin(t * 3)), rx(0.63)):
        head(s, k, mood, t, ry(roll) @ rx(-lift * 2))
    blanket(s, 0, t=t, layer=1, tuck=1, breath=0.016 * sin(t * 3))
    return Camera((0, -0.155, 0.389), (-0.112, 1, 0.84), 0.915)


def hug(s, k, t, mood="sleep", lean=0):
    bed(s, False)
    blanket(s, opening=True, layer=1)
    puff(
        s,
        (0.009, -0.332, 0.32),
        (0.391, 0.121, 0.28),
        s.mat("ffddcb", "cd99b7", 0.9, 5),
        rx(-0.3),
        0.7,
    )
    with at(s, (0, -0.107, 0.557 - 0.039 * lean + 0.006 * sin(3 * t))):
        kid(
            s,
            k,
            mood,
            t,
            ry(-0.127 - 0.14 * lean) @ rx(-0.08 - 0.11 * lean),
            mode="hug",
        )
    puppy(
        s, (0.041, 0.205, 0.064), t, "down", 0.57, 0.82, nod=0.16, turn=-0.45, blink=1
    )
    return Camera((0, 0.165, 0.424), (-0.15, 1, 0.148), 0.911)
