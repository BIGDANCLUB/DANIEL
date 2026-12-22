"""夕方と寝室は既存のセットを広めに一度撮影。縁日は奥行き順に重ねる。"""

import tempfile
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from compose import gradient, label
from festival_fx import shine
from parts import NIGHT, OUT
from parts.p06 import FAIR, ROOM


@lru_cache
def interior(place):
    from types import SimpleNamespace

    import bpy
    from chars import linear
    from make_sheet import camera, lamp, setup
    from sets import bedroom

    from committee import committee_room

    night = place == NIGHT
    cache = OUT / ("p06_night.png" if night else "p06_sun.png")
    from inspect import getfile

    if cache.exists() and cache.stat().st_mtime > max(
        Path(getfile(src)).stat().st_mtime
        for src in (bedroom, committee_room, interior.__wrapped__)
    ):
        with Image.open(cache) as im:
            return im.copy()
    scene = setup("CYCLES", True)
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.cycles.samples = 2
    scene.view_settings.exposure = -0.53
    world = scene.world.node_tree.nodes["Background"]
    world.inputs[0].default_value = (*linear("6371c5" if night else "ffd1be"), 1)
    camera((0, -15, 2.72), (0, 0, 2.42), 10.8)
    if night:
        world.inputs[1].default_value = 0.29
        lamp((-3, 1, 5), 250, 3, "688aff")
        lamp((4, 2, 4), 95, 3, "c793ff")
        bedroom()
    else:
        committee_room(SimpleNamespace(place=place))
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        scene.render.filepath = str(Path(tmp) / "room.png")
        bpy.ops.render.render(write_still=True)
        bg = Image.new("RGB", (1920, 1080), "#191a3b" if night else "#ffce99")
        with Image.open(scene.render.filepath) as im:
            bg.paste(im, mask=im.getchannel("A"))
        tmpfile = Path(tmp) / "set.png"
        bg.save(tmpfile)
        tmpfile.replace(cache)
    return bg


def circle(d, x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), c)


@lru_cache
def fair():
    rng = Random(725)
    bg = gradient((1920, 1080), (21, 23, 65), (140, 79, 129)).copy()
    d = ImageDraw.Draw(bg)
    for i in range(230):
        circle(
            d, rng.randrange(1920), rng.randrange(494), rng.uniform(0.5, 2), "#ffe6ce"
        )
    for i in range(40):
        circle(
            d, i * 51, 510 + rng.randrange(-60, 60), rng.randrange(60, 150), "#202344"
        )
    d.rectangle((0, 730, 1920, 1080), "#413450")
    for i in range(11):
        y = 727 + i * i * 4
        r = 71 + 20 * i
        for x in range(-r, 1920, r):
            left = x + i % 2 * r / 2
            d.rounded_rectangle(
                (left, y, left + r - 3, y + 8 * i + 2),
                4,
                rng.choice(["#6f576a", "#735a6b", "#785f70", "#64536c"]),
            )
    for x, name, color in [
        (326, "きんぎょ", "#b4294f"),
        (970, "わたあめ", "#3967a0"),
        (1614, "りんごあめ", "#d34353"),
    ]:
        d.rectangle((x - 280, 446, x + 280, 774), "#774052")
        d.rectangle((x - 266, 450, x + 266, 657), "#ffb770")
        for j in range(22):
            xx = x + rng.randint(-229, 229)
            y = rng.randint(522, 622)
            d.line((xx, y, xx, 660), "#ffe8ad", 4)
            circle(
                d,
                xx,
                y,
                rng.randrange(16, 32),
                rng.choice(["#ffdffc", "#fffad4", "#ff764d"])
                if x != 1614
                else "#e03643",
            )
        d.rectangle((x - 304, 638, x + 304, 780), color)
        d.rectangle((x - 305, 630, x + 305, 654), "#ffdfac")
        d.polygon(
            [(x - 314, 420), (x - 243, 312), (x + 243, 312), (x + 314, 420)], color
        )
        for j in range(-4, 5):
            xx = x + 69 * j
            d.rounded_rectangle(
                (xx - 34, 402, xx + 34, 481), 14, color if j % 2 else "#ffdbad"
            )
        d.rounded_rectangle((x - 204, 339, x + 204, 443), 15, "#fff0ce")
        label(d, x, 390, name, 64, color)
        shine(bg, x, 550, 680, (255, 175, 75, 95))
    for row, base in enumerate([18, 154]):

        def height(i, base=base):
            return base + sin(pi * (i + 0.8) / 14) * 71

        d.line([(132 * i, height(i)) for i in range(16)], "#191827", 6)
        for i in range(16):
            x = 132 * i
            y = height(i) + 52
            shine(bg, x, y, 327, (255, 118, 47, 170))
            d.rectangle((x - 22, y - 54, x + 22, y + 53), "#462031")
            d.rounded_rectangle(
                (x - 41, y - 47, x + 41, y + 46),
                33,
                "#fc5c34" if (i + row) % 2 else "#ffad52",
            )
            for k in range(-3, 4):
                w = 36 - abs(k) * 2
                d.line((x - w, y + k * 10, x + w, y + k * 10), "#ffb566", 2)
            shine(bg, x, y, 146, (255, 247, 149, 214))
    shade = Image.new("RGBA", bg.size)
    pen = ImageDraw.Draw(shade)
    for i in range(33):
        x = rng.randint(0, 1920)
        y = rng.randint(747, 822)
        h = rng.randint(138, 254)
        c = rng.choice(["#302742", "#4e334f", "#372d47", "#564055"])
        circle(pen, x, y - h, h * 0.155, c)
        pen.rounded_rectangle(
            (x - h * 0.19, y - h * 0.86, x + h * 0.19, y - h * 0.25), 28, c
        )
        for sign in (-1, 1):
            pen.line(
                (x + sign * h * 0.09, y - h * 0.31, x + sign * h * 0.105, y),
                c,
                round(h * 0.118),
            )
    shade = shade.filter(ImageFilter.GaussianBlur(6))
    bg.paste(shade, mask=shade)
    return bg


@lru_cache
def room():
    im = gradient((1920, 1080), (102, 83, 125), (232, 158, 125)).copy()
    d = ImageDraw.Draw(im)
    d.rectangle((100, 162, 823, 753), "#262757", "#ffe4bc", 24)
    for i in range(60):
        circle(d, 128 + i * 11, 215 + 188 * (1 + sin(8 * i)), i % 3 + 1, "#fff1d5")
    for i in range(3):
        d.rectangle(
            (1310, 269 + 179 * i, 1852, 442 + 179 * i), "#624057", "#d49472", 15
        )
        for j in range(13):
            d.rectangle(
                (
                    1335 + 38 * j,
                    300 + 179 * i + int(19 * sin(j)),
                    1367 + 38 * j,
                    425 + 179 * i,
                ),
                ["#e49680", "#8bbac3", "#fff3cf"][j % 3],
            )
    for j in range(9):
        circle(d, 193 * j, 123 + 60 * sin(j), 17, "#fff5ca")
        shine(im, 193 * j, 123 + 60 * sin(j), 315, (255, 183, 87, 163))
    return im


@lru_cache
def sky():
    bg = gradient((1920, 1080), (10, 16, 53), (94, 70, 136)).copy()
    rng = Random(6)
    d = ImageDraw.Draw(bg)
    for i in range(360):
        circle(
            d, rng.randrange(1920), rng.randrange(840), rng.uniform(0.5, 2), "#cfccee"
        )
    d.rectangle((0, 872, 1920, 1080), "#38315f")
    for x in range(0, 1920, 8):
        h = rng.randint(34, 59) + 30 * sin(x * 0.009)
        d.rectangle((x, 878 - h, x + 12, 880), "#191937")
        if rng.random() < 0.4:
            circle(d, x, 864, 2, "#ffe2a7")
            for i in range(6):
                y = 892 + i * 8 + rng.randrange(5)
                d.line((x - i, y, x + i, y), "#b27c87", 2)
    d.rectangle((0, 994, 1920, 1080), "#241e43")
    return bg


def firework(im, dt, x, y, r, c):
    if not -0.95 < dt < 2.67:
        return
    w, h = im.size
    x, y, r = x * w, y * h, r * w
    if dt < 0:
        y += (h - y) * dt * dt
        d = ImageDraw.Draw(im)
        d.line((x, y, x, y + h * 0.047), "#ffce81", max(1, w // 770))
        shine(im, x, y, w * 0.072, (255, 211, 149, 230))
        return
    rng = Random(int(r * 100 / w))
    layer = Image.new("RGB", im.size)
    pen = ImageDraw.Draw(layer)
    for j in range(294):
        a = j * 2.39996
        v = r * rng.uniform(0.92, 1.03) * (0.52 if j % 4 == 0 else 1 if j % 3 else 0.81)
        life = rng.uniform(1.64, 2.66)
        if dt > life:
            continue
        b = min(1, (life - dt) * 1.4) * (0.82 + 0.18 * cos(j * 13 + dt * 26))

        def point(t, v=v, a=a):
            k = v * (1 - exp(-2.25 * t))
            return x + k * cos(a), y + k * sin(a) + r * 0.108 * t * t

        end = point(dt)
        for i in (4, 3, 2, 1):
            pen.line(
                [point(max(0, dt - 0.114 * i)), end],
                tuple(int(q * b * (0.83 - 0.169 * i)) for q in c),
                max(1, w // 1140),
            )
        circle(
            pen, *end, max(1, w / 801), tuple(min(255, int((q + 75) * b)) for q in c)
        )
    blur = layer.filter(ImageFilter.GaussianBlur(w * 0.0035))
    im.paste(ImageChops.add(im, ImageChops.add(layer, blur)))
    shine(im, x, y, r * 2.4, (*c, round(165 * exp(-4 * dt))))


SKY = {
    "launch",
    "river",
    "wonderboy",
    "pretty6",
    "inaudible",
    "drowned",
    "goodbye",
    "name",
}
GOLD, PINK, BLUE = (255, 176, 52), (255, 79, 139), (79, 183, 255)


def over_river(size, f, t, u):
    im = sky().resize(size)
    if f == "launch":
        # The rising shell reaches the first burst 0.24 s into the next cut.
        dt = -0.92 + 0.68 * u
        firework(im, dt, 0.31, 0.32, 0.158, GOLD)
        d = ImageDraw.Draw(im, "RGBA")
        rng = Random(66)
        for j in range(88):
            k = j / 88
            y = 0.32 + 0.68 * (dt - 0.283 * k) ** 2
            x = 0.31 + rng.uniform(-0.013, 0.013) * k
            circle(
                d,
                x * size[0],
                y * size[1],
                max(0.64, size[0] * 0.0011),
                (255, 197, 109, round(225 * (1 - k) * (0.7 + 0.3 * cos(j + 14 * t)))),
            )
    else:
        bursts = [
            (0.24, 0.31, 0.32, 0.158, GOLD),
            (1.04, 0.72, 0.24, 0.114, BLUE),
            (2.36, 0.56, 0.37, 0.191, PINK),
            (3.75, 0.22, 0.23, 0.114, BLUE),
            (4.44, 0.76, 0.36, 0.16, GOLD),
        ]
        if f != "river":
            bursts = [
                (-0.61, 0.21, 0.32, 0.195, BLUE),
                (0.57, 0.79, 0.26, 0.2, GOLD),
                (1.51, 0.24, 0.49, 0.205, PINK),
                (2.63, 0.75, 0.54, 0.18, BLUE),
            ]
        for start, x, y, r, c in bursts:
            firework(im, t - start, x, y, r, c)
    if f not in ("river", "launch", "drowned"):
        im = im.filter(ImageFilter.GaussianBlur(size[0] * 0.002))
    return im


def background(s, size, t, u):
    f = s.fx
    if f in SKY:
        return over_river(size, f, t, u)
    n = int(s.name[-2:])
    span = 1450 if n % 2 else 1060
    left = (190 + 413 * n) % max(1, 1850 - span)
    top = (1080 - span * 9 / 16) * 0.48
    blur = 6
    if s.place == FAIR:
        src = fair()
        if f == "lanterns":
            span, left, top, blur = 1824, 48, 12, 0
        elif f == "crowd6":
            span, left, top, blur = 936, 380, 522, 2
        elif f in ("walk6", "lostgirl", "crouch", "mother", "run6"):
            span, left, top, blur = 1680, 108, 130, 2
        elif f == "trip":
            span, left, top = 780, 477, 625
        else:
            top = 28 + 95 * (n % 3)
    elif s.place == ROOM:
        src = room()
        span, left, top = 1720, 78, 19
    else:
        src = interior(s.place)
        if f in ("floor", "pickup"):
            src = gradient((1920, 1080), (135, 70, 49), (227, 152, 89)).copy()
            d = ImageDraw.Draw(src)
            for j in range(9):
                d.line((0, 156 * j, 1920, 156 * j - 379), "#975238", 5)
            blur = 2
        elif f == "ticks":
            # Clock on the noticeboard of committee_room.
            span, left, top, blur = 632, 980, 0, 0.42
        elif f in ("tidy", "together", "numbers", "asleep"):
            span, left, top, blur = 1824, 52, 48, 1.3
        elif f in ("treasure", "wide6", "reason", "cool", "lonely", "blushing"):
            span, left, top, blur = 1024, 167, 135, 14
    x = left + min(1920 - left - span, 55) * u
    im = src.resize(
        size, Image.Resampling.BICUBIC, box=(x, top, x + span, top + span * 9 / 16)
    )
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur * size[0] / 960))
    return im
