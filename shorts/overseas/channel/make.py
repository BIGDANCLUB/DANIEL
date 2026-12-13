"""Paws & Plans. Run with python shorts/overseas/channel/make.py."""

import random
import sys
from io import BytesIO
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "doghouse"))

from captions import BLACK, FONT, GOLD, WHITE
from dog import dog, face, pose
from house import House, build
from look import Camera, Scene, rx, ry, rz, vec
from yard import bowl, yard

TITLE = "Paws & Plans"
TAG = "Better homes for animals, one fix at a time."
NAVY = "#174772"  # compose.blueprint
ICE = "#dbfcff"

AA = Image.Resampling.LANCZOS
BANNER = (2560, 1440)
SAFE = (663, 551, 1898, 889)
DESKTOP = (0, 509, 2560, 932)
MOBILE = (507, 509, 2053, 932)


def font(size, weight=900):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([weight])
    return f


def paper(size, step, scale=2):
    w, h = (a * scale for a in size)
    sheet = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(sheet, "RGBA")
    for v, extent in enumerate((w, h)):
        for i in range(round(extent / step / scale) + 1):
            p = round((i + 0.5) * step * scale)
            d.line(
                (0, p, w, p) if v else (p, 0, p, h),
                (103, 210, 255, 60 if i % 5 == 2 else 38),
                scale * (2 if i % 5 == 2 else 1),
            )
    return sheet


def icon_plan(s):
    sheet = paper((800, 800), 40, s)
    d = ImageDraw.Draw(sheet)

    # Same side entrance, double walls and windbreak as the video diagram.
    def stroke(points, color, width):
        d.line([(x * s, y * s) for x, y in points], color, width * s, joint="curve")

    draw = Draft(sheet, s)
    draw.dim((105, 148), (693, 148), (0, -53), ICE)
    draw.dim((105, 148), (105, 574), (-44, 0), ICE)
    for w, col in [(19, ICE), (9, "#477fa2")]:
        stroke(
            [(517, 574), (105, 574), (105, 148), (693, 148), (693, 574), (647, 574)],
            col,
            w,
        )
        for x in (517, 647):
            stroke([(x, 552), (x, 596)], col, w)
    for w, col in [(31, "#ffc834"), (13, "#ffefae")]:
        stroke([(493, 574), (493, 367)], col, w)
    return sheet.rotate(-12, resample=Image.Resampling.BICUBIC, fillcolor=NAVY)


def pencil(sc, center, direction, length, radius):
    """A hexagonal pencil, pointing along direction, with a crimped ferrule."""
    axis = direction / np.linalg.norm(direction)

    def at(t):
        return center + axis * (t - 0.5) * length

    def part(a, b, r, col, shadow, n=24, width=0.5):
        sc.cylinder(
            at(a), at(b), radius * r, sc.mat(col, shadow, width, 81, lit=0.36), n
        )

    part(0, 0.102, 1.01, "ff8291", "d74767")
    part(0.10, 0.216, 1.03, "d8ebed", "87adc0")
    for k in (0.116, 0.182):
        part(k, k + 0.015, 1.07, "f3ffff", "89afbd", width=0.26)
    part(0.216, 0.82, 1.07, "ffcf32", "f18c22", 6)
    for a, b, r, c, shade in [
        (0.82, 0.947, 1.07, "ffdfa6", "dc9052"),
        (0.947, 1, 0.32, "332737", "201925"),
    ]:
        t = np.arange(6) * pi / 3
        u = np.cross(axis, vec(0, -1, 0))
        u /= np.linalg.norm(u)
        ring = np.cos(t[:, None]) * u + np.sin(t[:, None]) * np.cross(axis, u)
        sc.surface(
            np.array(
                [
                    at(k) + ring * radius * f
                    for k, f in [(a, r), (b, 0.32 if b < 1 else 0.015)]
                ]
            ),
            sc.mat(c, shade, 0.47, 82),
        )


def portrait(label):
    s = 3
    sc = Scene()
    bg = NAVY if label == "A" else "#46d7ce"
    sc.light = (bg[1:], bg[1:], *sc.light[2:])
    cam = Camera((0, 0, 0), (0, -1, 0), 1)
    if label == "B":
        # A short, tightly framed opening for the portrait only.
        c = House(
            entry=0, opening=0.337, doorway=0.382, flap=None, divider=0, vent=False
        )
        build(sc, c)
        sc.box((0, 0.59, 0.4), (0.7, 0.01, 0.7), sc.mat("573241", "44283b", 0))
        r = pose("chin")
        r.axes = (*r.axes[:2], ry(-0.065) @ rx(0.014))
        r.blink = 0
        r.mouth = 0.53
        r.head[:] = [0, 0.353, 0.16]
        r.ears = ((0.252, 0.15), (0.291, 0.18))
        for side in (-1, 1):
            r.paws[1, side][:] = [0.088 * side, 0.362, c.sill - c.straw]
        first = len(sc.verts)
        dog(sc, r, (0, 0.30, c.bed), pi, h=0.0029)
        cam.o = vec(0, 0, c.floor + c.sill + 0.18)
        cam.span = 0.532
        sc.sun = vec(-0.44, -1, 0.59)
        line = 9
    elif label == "A":
        r = pose("sit")
        r.axes = (*r.axes[:2], rz(-0.064) @ rx(0.052))
        r.ears = ((0.31, 0.15), (0.37, 0.13))
        r.tongue = 0.74
        first = 0
        head = dog(sc, r, yaw=pi, h=0.0029)
        cam.o = head + vec(0, 0, 0.029)
        cam.span = 0.483
        line = 11
    else:
        sc.transform = ry(-0.235) @ rz(pi) @ rx(0.045)
        first = 0
        face(sc, 0, ((0.34, 0.51), (0.37, 0.55)), 1, 1.14, 0.00205)
        pencil(
            sc,
            sc.transform @ vec(0.135, -0.022, 0.032),
            sc.transform @ vec(0.32, 0.28, -1),
            0.219,
            0.015,
        )
        cam.o = vec(-0.009, 0, 0.042)
        cam.span = 0.435
        line = 11
    # Head mesh starts after the body, collar, ring and two parts of the tag.
    start = first + (0 if label == "C" else 5)
    points = cam.project(np.concatenate(sc.verts[start:])[:, :3], 800, 800)
    radius = np.linalg.norm(points - 400, axis=1).max()
    assert radius + line < 400
    print("icon", label, "outer radius", round(radius, 1), flush=True)
    im = sc.render(cam, 800 * s, 800 * s, 1, line=line * s)
    if label == "A":
        diff = ImageChops.difference(im, Image.new("RGB", im.size, bg))
        im.paste(
            icon_plan(s), mask=diff.convert("L").point(lambda x: 255 if x == 0 else 0)
        )
    return im.resize((800, 800), AA)


def icon_preview(icons):
    sheet = Image.new("RGB", (2560, 1392), "#f2f6fa")
    d = ImageDraw.Draw(sheet)
    for x, (key, im) in zip((448, 1280, 2112), icons.items()):
        d.text((x, 48), key + "   /   800 px", font=font(37), anchor="mm", fill=NAVY)
        for y, w in [(488, 800), (1018, 176), (1195, 98), (1315, 48)]:
            mask = Image.new("L", (4 * w, 4 * w))
            ImageDraw.Draw(mask).ellipse((0, 0, 4 * w - 1, 4 * w - 1), fill=255)
            sheet.paste(
                im.resize((w, w), AA), (x - w // 2, y - w // 2), mask.resize((w, w), AA)
            )
            if w < 800:
                d.text(
                    (x - 122, y), f"{w} px", font=font(24, 700), anchor="rm", fill=NAVY
                )
    return sheet


def within(rect, box):
    l, t, r, b = rect
    return box[0] <= l and box[1] <= t and r <= box[2] and b <= box[3]


def lettering(im, center, width, version):
    """Measure the actual ink, including its contour, at 4x before positioning."""
    for title in (True, False):
        text = TITLE if title else TAG
        weight = 900 if title else 720
        edge = 10 if title else (5 if version == "B" else 3)
        size = int((width - edge * 2) * 400 / font(100, weight).getlength(text))
        f = font(size, weight)
        layer = Image.new("RGBA", (4 * (width + 64), 4 * 220))
        d = ImageDraw.Draw(layer)
        pos = (layer.width // 2, layer.height // 2)
        border = BLACK if version == "B" else "#101f35"
        ink = WHITE
        if version == "C":
            border, ink = WHITE, NAVY
        d.text(
            pos,
            text,
            anchor="mm",
            font=f,
            stroke_width=edge * 4,
            stroke_fill=border,
            fill=ink,
        )
        if title and version != "B":
            # Change only the ampersand. The spaces and kerning come from the full line.
            left = pos[0] - f.getlength(TITLE) * 0.5
            d.text(
                (left + f.getlength("Paws "), pos[1]),
                "&",
                font=f,
                anchor="lm",
                fill=GOLD,
                stroke_width=(20 if version == "C" else 0),
                stroke_fill=NAVY,
            )
        layer = layer.crop(layer.getbbox())
        layer = layer.resize((round(layer.width / 4), round(layer.height / 4)), AA)
        x = round(center - layer.width / 2)
        y = round((687 if title else 803) - layer.height / 2)
        depth = 6 if title else 1
        box = (x, y, x + layer.width, y + layer.height + depth)
        assert within(box, SAFE), box
        print(version, text, box, "font", size / 4)
        im.paste(border, (x, y + depth, box[2], box[3]), layer.getchannel("A"))
        im.paste(layer, (x, y), layer)


def aim(camera, point, x, y):
    camera.o = point - camera.B[:2].T @ (
        np.array([x - 1280, y - 720]) * camera.span / 2560
    )
    return camera


def pup(sc, cam, r, root, yaw, x, y):
    start = len(sc.verts)
    head = dog(sc, r, root, yaw, h=0.0031)
    aim(cam, head, x, y)
    points = cam.project(np.concatenate(sc.verts[start + 5 :])[:, :3], *BANNER)
    bounds = (*points.min(0), *points.max(0))
    print("Face incl. ears", np.round(bounds, 1), flush=True)
    assert within(np.array(bounds) + [-5, -5, 5, 5], SAFE), bounds


def garden(version):
    nap = version == "B"
    sc = Scene("summer" if nap else "day")
    yard(sc, right=True)
    c = House(flap=None, ramp=True, sill=0.061)
    if nap:
        p = vec(-0.595, -1.41, 0)
        build(sc, c, p)
        r = pose("chin")
        r.head[2] = 0.147
        for side in (-1, 1):
            r.paws[1, side][2] = c.sill - c.straw
        cam = Camera(p, (-0.11, -1, 0.275), 3.915)
        pup(sc, cam, r, p + [c.entry, 0.302, c.bed], pi - 0.08, 788, 753)
        bowl(sc, p + [-0.036, -0.36, 0], 1.12)
    else:
        p = vec(0, -1.29, 0)
        build(sc, c, p)
        r = pose("sit")
        r.axes = (*r.axes[:2], rz(-0.06) @ ry(0.13) @ rx(0.275))
        cam = Camera(p, (0.315, -1, 0.312), 3.45)
        pup(sc, cam, r, p + [-0.095, -0.41, 0], pi + 0.115, 1731, 765)
    return sc.render(cam, *BANNER, 2, line=4.1, shadow_span=7.3)


def overhead():
    sc = Scene("snow")
    yard(sc, detail=False)
    sc.sun = vec(-0.44, 0.53, 1.46)
    c = House(roof=None, flap=None, ramp=True, section=True, cut=0.112, hood=0)
    build(sc, c)
    cam = Camera((0, 0, 0), (0, 0, 1), 4.33)
    r = pose("curl")
    r.axes = (*r.axes[:2], rz(-2.68) @ rx(0.58) @ ry(0.12))
    r.head[1] = -0.054
    pup(sc, cam, r, vec(-0.294, 0.47, c.bed), -1.76, 1684, 777)
    snow_border(sc, cam)
    return sc.render(cam, *BANNER, 2, line=4.3, shadow_span=5.7), cam, c


class Draft:
    """Ink paths and extension lines in output pixels on a supersampled sheet."""

    def __init__(self, sheet, scale):
        self.s = scale
        self.d = ImageDraw.Draw(sheet)

    def points(self, ps):
        return [tuple(p) for p in np.rint(np.array(ps) * self.s).astype(int)]

    def line(self, ps, color=ICE, w=3):
        self.d.line(self.points(ps), color, round(w * self.s), joint="curve")

    def dim(self, a, b, off, color="#80c8e7"):
        a, b = np.array(a), np.array(b)
        u = (b - a) / np.linalg.norm(b - a)
        v = np.array([-u[1], u[0]])
        for p, t in [(a, u), (b, -u)]:
            self.line([p, p + np.array(off) * 1.25], color, 1.5)
            p = p + off
            self.d.polygon(
                self.points([p, p + 17 * t + 5 * v, p + 17 * t - 5 * v]), fill=color
            )
        self.line([a + off, b + off], color, 2)

    def cross(self, x, y):
        for v in [np.array([12, 0]), np.array([0, 12])]:
            self.line([(x, y) - v, (x, y) + v], "#73b9db", 2)


def axon(d):
    """White-line view using the same dimensions and projection as house.build."""
    c = House(flap=None, ramp=True, sill=0.061)
    cam = Camera((0, 0.54, 0.47), (0.45, -1, 0.285), 2560 / 246)

    def project(*points):
        return cam.project(points, *BANNER) - [925, 5]

    def edge(*points, w=3, col=ICE):
        d.line(project(*points), col, w)

    def loop(*points, **kw):
        edge(*points, points[0], **kw)

    X, Y, H, F = c.width / 2, c.depth, c.top, c.floor
    x0, x1 = c.entry - c.opening / 2, c.entry + c.opening / 2
    U = F + c.sill + c.doorway
    a = X + c.side_eave + 0.009
    b, e = -c.eave - 0.013, Y + 0.046

    def lid(x, y, z=0):
        return (x, y, H - c.pitch * y + z)

    # Project the roof, fascia and standing seams.
    loop(lid(-a, b, 0.08), lid(a, b, 0.08), lid(a, e, 0.08), lid(-a, e, 0.08), w=4)
    edge(lid(-a, b, 0.08), lid(-a, b), lid(a, b), lid(a, e), lid(a, e, 0.08), w=4)
    edge(lid(a, b), lid(a, b, 0.08))
    for x in np.linspace(-a, a, 10)[1:-1]:
        edge(lid(x, b, 0.08), lid(x, e, 0.08), w=2)
    edge(lid(-a, b, 0.05), lid(a, b, 0.05), lid(a, e, 0.05), w=1.5)
    # Board ends and the two visible walls.
    for x, y in [(-X, 0), (X, 0), (X, Y)]:
        edge((x, y, c.lift), lid(x, y, -0.04), w=4)
    for x in (-X + 0.06, X - 0.06):
        edge((x, 0, F), lid(x, 0, -0.04), w=2)
    for z in [F, c.lift]:
        edge((-X, 0, z), (x0, 0, z))
        edge((x1, 0, z), (X, 0, z), (X, Y, z))
    for j in range(1, 9):
        z = F + j * c.height / 9
        for l, r in [(-X + 0.06, x0 - 0.045), (x1 + 0.045, X - 0.06)]:
            edge((l, 0, z), (r, 0, z), col="#8dc9e6", w=1.5)
        edge((X, 0, z), (X, min(Y, (H - 0.032 - z) / c.pitch), z), col="#8dc9e6", w=1.5)
    for gap in (0, 0.045):
        l, r = x0 - gap, x1 + gap
        edge((l, 0, F), (l, 0, U + gap), (r, 0, U + gap), (r, 0, F), w=3.5)
    edge((x0, 0, U), (x0, 0.07, U - 0.04), (x0, 0.07, F + 0.03), w=2)
    edge((x0, 0.07, U - 0.04), (x1, 0, U - 0.04), w=2)
    for x in (-X + 0.12, 0, X - 0.12):
        loop(
            (x - 0.09, 0, c.lift),
            (x - 0.09, 0, 0),
            (x + 0.09, 0, 0),
            (x + 0.09, 0, c.lift),
            w=2,
        )
    # Hide the portions of the piers behind the ramp.
    ramp = project((x0, 0, F), (x1, 0, F), (x1, -0.4, 0), (x0, -0.4, 0))
    d.d.polygon(d.points(ramp), fill=NAVY)
    for x in (x0, x1):
        edge((x, 0, F), (x, -0.4, 0))
    for q in np.linspace(0, 1, 7):
        edge((x0, -0.4 * q, F * (1 - q)), (x1, -0.4 * q, F * (1 - q)), w=2)
    d.dim(*project(lid(-a, b, 0.08), lid(-a, e, 0.08)), (-32, -20))
    d.dim(*project(lid(-a, e, 0.08), lid(a, e, 0.08)), (0, -26))
    d.dim(*project((-X, 0, 0), lid(-X, 0)), (-53, 0))
    d.dim(*project((-X, 0, 0), (X, 0, 0)), (0, 39))


def paw(d, x, y, angle, size, fill="#773e38", rim="#ffecb4"):
    # Dimensions from compose.paw. Angle is counterclockwise from toes up.
    for u, v, r in [
        (0, 0.17, 0.30),
        (-0.34, -0.08, 0.118),
        (-0.135, -0.30, 0.127),
        (0.135, -0.30, 0.127),
        (0.34, -0.08, 0.118),
    ]:
        center = np.array([x, y]) + size * np.array(
            [cos(angle) * u + sin(angle) * v, -sin(angle) * u + cos(angle) * v]
        )
        for radius, col in [(size * r + 2.6, rim), (size * r, fill)]:
            if col:
                d.d.ellipse(d.points([center - radius, center + radius]), fill=col)


def transition(im):
    s = 2
    sheet = paper(BANNER, 44, s)
    d = Draft(sheet, s)
    axon(d)
    # Let the trail on paper lead the eye from the drawing to the lawn.
    for i, (x, y, t) in enumerate(
        [
            (298, 1153, -2.54),
            (454, 1193, -1.94),
            (581, 1274, -1.68),
            (746, 1225, -1.42),
            (889, 1249, -1.2),
            (1030, 1145, -1.04),
            (1162, 1104, -0.93),
            (1240, 981, -0.87),
        ]
    ):
        paw(d, x, y, t, 66, "#4f93b5" if i < 5 else "#83c5de", None)
    for a in (74, 664, 1298):
        for b in (85, 1355):
            d.cross(a, b)
    # A diagonal join, with a narrow light edge like the paper in the film.
    mask = Image.new("L", sheet.size)
    cut = [(1740, 0), (1440, 1440)]
    ImageDraw.Draw(mask).polygon(d.points([(0, 0), *cut, (0, 1440)]), 255)
    d.line(cut, "#f5e6be", 20)
    d.line(np.array(cut) - [20, 0], ICE, 2)
    return Image.composite(sheet.resize(BANNER, AA), im, mask.resize(BANNER, AA))


def snow_border(sc, cam):
    rng = random.Random(114)

    def world(x, y, z):
        return vec(
            cam.o[0] + (x - 1280) * cam.span / 2560,
            cam.o[1] - (y - 720) * cam.span / 2560,
            z,
        )

    # The garden border seen from directly above, with the same winter caps.
    snow = sc.mat("fffefd", "b3c8ed", 0.45, 50)
    for x, y in [
        (8, 368),
        (165, 289),
        (282, 151),
        (466, 74),
        (590, -19),
        (74, 77),
        (44, 1268),
        (195, 1388),
        (360, 1488),
        (0, 1500),
        (2304, -107),
        (2534, 2),
        (2616, 124),
    ]:
        for i in range(9):
            a = i * 2 * pi / 9
            p = world(x + 101 * cos(a), y + 89 * sin(a), rng.uniform(0.13, 0.27))
            r = rng.uniform(0.089, 0.17)
            mat = sc.mat(rng.choice(["548f51", "46995c", "7fbb55"]), "357457", 0.34, 57)
            sc.oval(p, (r * 0.84, r, r), mat, n=14)
            sc.oval(p + vec(0, 0, r * 0.71), (r * 0.81, r * 0.88, r * 0.41), snow, n=14)
    # Short marks in the snow, kept away from the title and the cutaway.
    for _ in range(170):
        x, y = rng.uniform(0, 2560), rng.uniform(0, 1440)
        if (590 < x < 1460 and 525 < y < 900) or (x > 1450 and 150 < y < 1240):
            continue
        sc.oval(
            world(x, y, -0.001),
            (0.054 * rng.random() + 0.008, 0.009, 0.002),
            sc.mat("deebff", width=0, cast=False),
            rz(-0.25),
            n=10,
        )


def tracks(im, cam, c):
    layer = Image.new("RGBA", (5120, 2880))
    d = Draft(layer, 2)
    # Outside prints curve round the lettering into the ramp.
    for x, y, t in [
        (24, 862, -0.89),
        (161, 702, -0.91),
        (357, 678, -1.31),
        (553, 688, -2.23),
        (596, 855, -2.85),
        (697, 1014, -2.28),
        (830, 1163, -2.17),
        (1028, 1165, -1.79),
        (1190, 1277, -1.65),
        (1397, 1260, -1.58),
        (1565, 1361, -1.55),
        (1756, 1328, -1.46),
        (1944, 1383, -1.39),
        (2060, 1320, -0.95),
        (2177, 1292, -0.35),
    ]:
        paw(d, x, y, t, 82, "#89a8d8", None)
    # The corridor is on the right. Turn left beyond the end of the divider.
    for x, y, t in [
        (c.entry - 0.047, -0.29, 0),
        (c.entry + 0.047, -0.115, 0),
        (c.entry - 0.047, 0.062, 0),
        (c.entry + 0.047, 0.24, 0),
        (c.entry - 0.047, 0.422, 0),
        (c.entry + 0.047, 0.603, 0),
        (0.333, 0.740, 0.42),
        (0.28, 0.925, 1.05),
        (0.106, 0.88, 1.56),
        (-0.054, 0.969, 1.82),
        (-0.207, 0.859, 2.26),
    ]:
        u, v = cam.project((x, y, c.bed), *BANNER)
        paw(d, u, v, t, 59)
    layer = layer.resize(BANNER, AA)
    im.paste(layer, mask=layer)
    return im


def banner(key):
    if key == "A":
        im = transition(garden(key))
        lettering(im, 1104, 835, key)
    elif key == "B":
        im = garden(key)
        lettering(im, 1456, 824, key)
    else:
        im = tracks(*overhead())
        lettering(im, 1059, 749, key)
    return im


def banner_preview(im, key):
    """Guide overlay and unmarked crops, all at native resolution."""
    sheet = Image.new("RGB", (2656, 2600), "#0f2037")
    d = ImageDraw.Draw(sheet)
    jp = ImageFont.truetype(str(FONT.with_name("MPLUSRounded1c-Bold.ttf")), 30)

    def caption(x, y, text, dims, col):
        d.rounded_rectangle((x, y - 12, x + 25, y + 13), 5, col)
        d.text((x + 40, y), text, font=jp, fill="white", anchor="lm")
        d.text(
            (x + 56 + round(jp.getlength(text)), y),
            dims,
            font=font(29, 700),
            fill=col,
            anchor="lm",
        )

    d.text((48, 51), key, font=font(52), anchor="lm", fill=WHITE)
    sheet.paste(im, (48, 104))
    for x, rect, title, col in [
        (171, (0, 0, *BANNER), "テレビ", "#ffcb48"),
        (781, DESKTOP, "パソコン", "#35e2fa"),
        (1500, SAFE, "どの機器でも見える範囲", "#ff5286"),
    ]:
        l, t, r, b = rect
        caption(x, 51, title, f"{r-l} × {b-t} px", col)
        box = (48 + l, 104 + t, 47 + r, 103 + b)
        d.rectangle(box, outline="#141b2d", width=8)
        d.rectangle(
            (box[0] + 1, box[1] + 1, box[2] - 1, box[3] - 1), outline=col, width=5
        )
    caption(48, 1593, "パソコン", "2560 × 423 px", "#35e2fa")
    sheet.paste(im.crop(DESKTOP), (48, 1641))
    caption(48, 2115, "スマホ", "1546 × 423 px", "#abc7e9")
    mobile = im.crop(MOBILE)
    sheet.paste(mobile, (48, 2162))
    caption(1906, 2258, "スマホの縮小例", "390 px", "#abc7e9")
    sheet.paste(mobile.resize((390, 107), AA), (1906, 2319))
    return sheet


def save(im, name, size, limit):
    assert im.mode == "RGB" and im.size == size
    path = HERE / (name + ".png")
    data = BytesIO()
    im.save(data, format="PNG")
    if size == BANNER and data.tell() > limit:
        path = path.with_suffix(".jpg")
        data = BytesIO()
        im.save(data, format="JPEG", quality=95, subsampling=0)
    assert data.tell() <= limit
    path.write_bytes(data.getvalue())
    with Image.open(path) as saved:
        return saved.convert("RGB")


def main():
    icons = {k: save(portrait(k), "icon_" + k, (800, 800), 4_000_000) for k in "ABC"}
    icon_preview(icons).save(HERE / "preview_icons.png")
    for key in "ABC":
        im = save(banner(key), "banner_" + key, BANNER, 6_000_000)
        banner_preview(im, key).save(HERE / f"preview_banner_{key}.png")


if __name__ == "__main__":
    main()
