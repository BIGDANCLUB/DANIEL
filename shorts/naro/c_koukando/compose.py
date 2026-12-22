"""Composite at 1920 x 1080 in design coordinates, then stream frames to ffmpeg."""

import argparse
import json
import random
import subprocess
import wave
from functools import lru_cache
from math import cos, exp, pi, sin, tau
from time import perf_counter

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from parts import APP, FONT, FPS, GIRL, OUT, ROOF, ease
from timeline import load_shots

HD = (1920, 1080)
SMALL = (480, 270)
SR = 48000


@lru_cache(maxsize=96)
def font(size):
    return ImageFont.truetype(str(FONT), size)


def label(d, x, y, text, size, color, stroke=0, edge="#161123", anchor="mm"):
    d.text(
        (x, y),
        text,
        font=font(size),
        fill=color,
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill=edge,
    )


def centre(frame, sprite, x, y):
    frame.paste(sprite, (round(x - sprite.width / 2), round(y - sprite.height / 2)), sprite)


@lru_cache(maxsize=16)
def gradient(size, top, bottom):
    return (
        Image.linear_gradient("L")
        .resize(size)
        .convert("RGB")
        .point([round(a + (b - a) * i / 255) for a, b in zip(top, bottom) for i in range(256)])
    )


def star(d, x, y, r, color):
    d.polygon(
        [
            (
                x + cos(i * pi / 4) * r * (0.2 if i % 2 else 0.77),
                y + sin(i * pi / 4) * r * (0.2 if i % 2 else 1),
            )
            for i in range(8)
        ],
        fill=color,
    )


def dust(im, t):
    d = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(15)
    for i in range(84):
        x = (rng.uniform(0, 2000) + t * rng.uniform(31, 104)) % 2000 - 40
        y = (rng.uniform(0, 1140) - t * rng.uniform(18, 87) + 16 * sin(i + t * 2)) % 1140 - 30
        k = 0.5 + 0.5 * sin(i * 34 + t * 3)
        radius = rng.uniform(2, 7) * (k + 0.34)
        for r, alpha in [(2.2 * radius, 22), (radius, 127)]:
            d.ellipse((x - r, y - r, x + r, y + r), (255, 237, 141, int(k * alpha)))
        if i % 5 == 0:
            star(d, x, y, radius * 3, (255, 255, 229, int(224 * k)))


def loop(angle):
    return cos(angle), 0.423 * sin(2 * angle)


@lru_cache(maxsize=40)
def emblem(kind, cracks=0):
    """Bevel and glow are drawn once in local coordinates, including the fracture mask."""
    infinity = kind == "∞"
    mask = Image.new("L", (1400, 660))
    d = ImageDraw.Draw(mask)
    if infinity:
        d.line(
            [(700 + 520 * x, 330 + 520 * y) for x, y in map(loop, np.linspace(0, tau, 501))],
            255,
            97,
            joint="curve",
        )
    else:
        d.text((700, 330), kind, 255, font=font(600), anchor="mm", stroke_width=3)
    mask = mask.crop(mask.getbbox())
    w, h = mask.size
    im = Image.new("RGBA", (w + 252, h + 252))
    alpha = Image.new("L", im.size)
    alpha.paste(mask, (126, 126))
    gold = kind in ("100", "∞")
    for radius, color in [
        (51, "#ffa124" if gold else "#376778"),
        (20, "#ffe96d" if gold else "#354357"),
    ]:
        glow = Image.new("RGBA", im.size, color)
        glow.putalpha(alpha.filter(ImageFilter.GaussianBlur(radius)))
        im = Image.alpha_composite(im, glow)
    rim = alpha.filter(ImageFilter.MaxFilter(27))
    for depth, tone in [
        (31, "#cf5727"),
        (18, "#ff9820"),
        (5, "#ffde47"),
        (0, "#fff197"),
    ]:
        im.paste(tone if gold else "#38435b", (0, depth, *[im.width, im.height + depth]), rim)
    sheen = gradient((w, h), (255, 255, 255), (255, 228, 94) if gold else (222, 255, 255)).copy()
    stripes = ImageDraw.Draw(sheen, "RGBA")
    for x in range(-210, w, 510):
        stripes.polygon([(x, 0), (x + 143, 0), (x - 105, h), (x - 248, h)], (255, 255, 255, 137))
    im.paste(sheen.convert("RGBA"), (126, 126), mask)
    if cracks:
        broken = Image.new("RGBA", mask.size)
        pen = ImageDraw.Draw(broken)
        rand = random.Random(18)
        for cx, cy in [(0.47, 0.44), (0.82, 0.56), (0.12, 0.26)][:cracks]:
            for j in range(7):
                angle = tau * (j + rand.random() * 0.45) / 7
                pts = [(cx * w, cy * h)]
                for _ in range(rand.randint(4, 9)):
                    a = angle + rand.uniform(-0.79, 0.79)
                    pts.append((pts[-1][0] + 45 * cos(a), pts[-1][1] + 45 * sin(a)))
                pen.line(pts, "#fffdf9", 15)
                pen.line(pts, "#7e3d47", 8, joint="curve")
        broken.putalpha(ImageChops.multiply(broken.getchannel("A"), mask))
        im.alpha_composite(broken, (126, 126))
    return im


def number(im, kind, x, y, w, t, cracks=0, angle=0):
    src = emblem(kind, cracks)
    k = w / (src.width - 252)
    h = (src.height - 252) * k
    icon = src.resize((round(src.width * k), round(src.height * k)), Image.Resampling.LANCZOS)
    if angle:
        icon = icon.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    centre(im, icon, x, y)
    if kind != "78":
        d = ImageDraw.Draw(im, "RGBA")
        for j, (dx, dy) in enumerate(
            [(-0.55, 0.12), (-0.32, -0.49), (0.15, 0.49), (0.51, -0.32), (0.57, 0.25)]
        ):
            star(
                d,
                x + dx * w,
                y + dy * h,
                (0.7 + 0.4 * sin(5 * t + j * 7)) * w * 0.066,
                "#fffef2",
            )


@lru_cache(maxsize=1)
def close_sky():
    sky = gradient(HD, (93, 67, 146), (255, 169, 106)).copy()
    d = ImageDraw.Draw(sky, "RGBA")
    rng = random.Random(90)
    for i in range(36):
        x = rng.randrange(-400, 1920)
        y = rng.randrange(0, 1080)
        d.ellipse(
            (x, y, x + rng.randrange(140, 890), y + rng.randrange(5, 34)),
            (255, 209, 157, 80),
        )
    return sky.filter(ImageFilter.GaussianBlur(14))


@lru_cache(maxsize=1)
def shards():
    # Cut the cracked numerals into triangles, keeping each piece's own gold texture.
    src = emblem("100", 3)
    src = src.crop((111, 111, src.width - 111, src.height - 87))
    src.putalpha(src.getchannel("A").point(lambda a: 255 if a > 245 else 0))
    rand = random.Random(44)
    pieces = []
    for i in range(0, src.width, 108):
        for j in range(0, src.height, 102):
            tile = src.crop((i, j, i + 108, j + 102))
            for points in [
                [(0, 0), (108, 0), (0, 102)],
                [(108, 0), (0, 102), (108, 102)],
            ]:
                m = Image.new("L", tile.size)
                ImageDraw.Draw(m).polygon(points, 255)
                piece = tile.copy()
                piece.putalpha(ImageChops.multiply(tile.getchannel("A"), m))
                if piece.getbbox():
                    pieces.append(
                        (
                            piece,
                            i + 54 - src.width / 2,
                            j + 51 - src.height / 2,
                            rand.uniform(0.6, 1.65),
                            rand.uniform(-360, 360),
                        )
                    )
    return pieces


def transform(im, s, t, x, head):
    dt = t - s.cue("shatter")
    hit = s.cue("hit")
    y = head * 0.53
    if dt < 0:
        number(im, "100", x, y, 1050, t, 3)
        return
    if dt < 1.32:
        for piece, dx, dy, speed, spin in shards():
            q = dt * speed
            k = max(0.01, 1 - ease(dt / 1.32))
            chip = piece.resize((max(1, int(piece.width * k)), max(1, int(piece.height * k))))
            centre(
                im,
                chip.rotate(q * spin, expand=True),
                x + dx * (1 + q * 2),
                y + dy * (1 + q * 2) + 440 * dt * dt,
            )
    w = min(670, head * 1.51)
    if t < hit + 0.9:
        rng = random.Random(12)
        d = ImageDraw.Draw(im, "RGBA")
        for i in range(490):
            a = rng.uniform(0, tau)
            dx, dy = loop(a)
            r = rng.uniform(230, 1030)
            q = ease((t - s.cue("gather") + rng.uniform(-0.26, 0.6)) / 1.35)
            dist = r * (1 - q) * (0.36 + ease(dt / 0.8)) + r * ease((t - hit) / 0.94)
            b = a + t * 1.27
            px = x + dist * cos(b) + dx * q * w / 2
            py = y + dist * sin(b) * 0.68 + dy * q * w / 2
            size = rng.uniform(3, 11) * (1 - ease((t - hit) / 0.9))
            d.ellipse((px - size, py - size, px + size, py + size), (255, 226, 119, 162))
            star(d, px, py, size * 2, "#fffec7")
    if t > hit - 0.12:
        number(im, "∞", x, y, w * (1 + 0.22 * exp(-6 * abs(t - hit))), t)
    flash = max(0.76 * exp(-8 * dt), 0.91 * exp(-7 * abs(t - hit)))
    im.paste("white", (0, 0, *HD), Image.new("L", HD, int(flash * 255)))


def rooftop(im, s, t, u, track):
    if s.fx == "crack":
        margin = round(84 * u)
        im = close_sky().resize(HD, box=(margin, 0, 1920 - margin, 1080 - 1.125 * margin))
        dt = t - s.cue("crack")
        dt2 = t - s.cue("tick")
        phase = int(dt >= 0) + int(dt >= 0.115) + int(dt2 >= 0)
        shake = exp(-9 * abs(dt)) + 0.5 * exp(-8 * abs(dt2))
        number(
            im,
            "100",
            960 + 22 * shake * sin(t * 83),
            507 + 16 * shake * cos(t * 73),
            950 + 274 * u,
            t,
            phase,
        )
    elif s.fx in ("gold", "infinity"):
        x, y = 1920 * track["x"], 1080 * track["y"]
        if s.fx == "gold":
            number(im, "100", x, y * 0.51 + 6 * sin(t * 3), 409 + 100 * u, t)
        else:
            transform(im, s, t, x, y)
    dust(im, t + int(s.name[1:]) * 4)
    if s.fx == "smile":
        im = Image.blend(
            im,
            Image.new("RGB", HD, "white"),
            ease((t - s.cue("wash")) / (s.seconds - s.cue("wash") - 0.05)),
        )
    return im


def heart(d, x, y, r):
    d.rounded_rectangle(
        (x - r, y - r, x + r, y + r),
        r * 0.47,
        "#ff5389",
        outline="#ffb4d1",
        width=max(1, int(0.046 * r)),
    )
    pts = [
        (
            x + r * 0.044 * 16 * sin(a) ** 3,
            y - r * 0.044 * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)),
        )
        for a in np.linspace(0, tau, 100)
    ]
    d.polygon(pts, "#fff7f4")
    star(d, x + 0.63 * r, y - 0.62 * r, r * 0.23, "white")


def title(t, s):
    im = gradient(HD, (255, 255, 255), (255, 236, 216)).copy()
    d = ImageDraw.Draw(im)
    k = ease((t - 0.21) / 0.63)
    for sg in (-1, 1):
        x = 960 + sg * (431 + 28 * t)
        star(d, x, 505, 26 + 10 * sin(3 * t), "#e1a159")
        d.line((x + sg * 45, 505, x + sg * 218, 505), "#f5c175", 4)
    label(d, 960, 500 + 37 * (1 - k), "1か月前", 173 + round(t * 4), "#423754")
    im = Image.blend(Image.new("RGB", HD, "white"), im, k)
    return im


def notification(im, t, s):
    t -= s.cue("ping")
    if t <= 0 or t > 3.06:
        return
    x = 51 - round(810 * (1 - ease(t / 0.25) + ease((t - 2.78) / 0.28)))
    y = 225 + 10 * sin(t * 2)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((x, y - 114, x + 750, y + 114), 47, (246, 249, 255, 239), "#ceeaff", 4)
    heart(d, x + 102, y, 68)
    label(d, x + 213, y - 42, "スキメーター", 52, "#282445", anchor="lm")
    label(d, x + 213, y + 38, "インストールしました", 43, "#504c73", anchor="lm")


def mobile(t, s):
    im = gradient(HD, (21, 22, 55), (70, 48, 94)).copy()
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(19):
        x = (i * 757 + t * 24) % 2120 - 100
        y = i * 311 % 1080
        d.ellipse((x - 97, y - 97, x + 97, y + 97), (156, 141, 255, 18))
    X = 960 + 26 * sin(t * 1.2)
    y = 61 - t * 14
    d.rounded_rectangle((X - 506, y, X + 506, 1690), 114, "#17192c", "#98a4c5", 10)
    d.rounded_rectangle((X - 465, y + 40, X + 465, 1690), 82, "#4b427d")
    d.rounded_rectangle((X - 94, y + 53, X + 94, y + 96), 23, "#17192c")
    label(d, X - 308, y + 88, "23:48", 35, "#f8f9ff")
    for i in range(4):
        x = X + 255 + 16 * i
        d.rounded_rectangle((x, y + 93 - i * 7, x + 9, y + 106), 3, "white")
    d.rounded_rectangle((X + 334, y + 77, X + 403, y + 106), 7, None, "white", 4)
    d.rectangle((X + 341, y + 84, X + 362, y + 99), "#ffacb8")
    dt = max([t - at for at, _ in s.sounds if at <= t], default=-1)
    shake = 0 if dt < 0 else sin(60 * dt) * 34 * exp(-6 * dt)
    heart(d, X + shake, y + 331, 132 + 7 * sin(4 * t))
    label(d, X, y + 546, "スキメーター", 60, "white")
    if dt < 0:
        d.rounded_rectangle((X - 197, y + 640, X + 197, y + 768), 46, "#ffdae6")
        label(d, X, y + 704, "削除", 55, "#9e2555")
        r = 88 * ease((t - 0.33) / 0.4)
        d.ellipse((X - r, y + 704 - r, X + r, y + 704 + r), outline="#fff9fb", width=7)
    else:
        x = X + shake
        d.rounded_rectangle((x - 370, y + 634, x + 370, y + 809), 41, "#fff4fa")
        label(d, x, y + 720, "削除できません", 70, "#ac2154")
    return Image.blend(
        im, Image.new("RGB", HD, "#100e21"), 0.98 * ease((t - s.seconds + 0.86) / 0.82)
    )


def explanation(im, s, t):
    full = s.part == "p03"
    k = 1 if s.fx == "devotion" else ease((t - s.cue("ping")) / 0.39)
    if k == 0:
        return
    d = ImageDraw.Draw(im, "RGBA")
    x = 916 + round((1 - k) * 1010)
    y = 164 + round(9 * sin(t * 2))
    aqua = "#98f8ff"
    d.rounded_rectangle((x, y, x + 925, y + 621), 47, (12, 34, 63, 211), aqua, 6)
    for i in range(4):
        d.rectangle(
            (x + 765 + i * 27, y + 53, x + 778 + i * 27, y + 81),
            aqua if i <= int(t * 3) % 4 else "#547991",
        )
    heart(d, x + 90, y + 82, 44)
    label(d, x + 169, y + 80, "スキメーター", 49, aqua, anchor="lm")
    d.line((x + 45, y + 153, x + 880, y + 153), (163, 253, 255, 140), 3)
    label(
        d,
        x + 462,
        y + 258,
        "好感度 100" if full else "好感度",
        93,
        "#ffdf65" if full else "white",
    )
    if full:
        text = "最大値" if s.fx == "maximum" else "あなたのためなら、なんでもできる"
        label(d, x + 462, y + 377, text, 46, "#ffe1ee")
    elif t >= s.captions[1][0]:
        label(d, x + 462, y + 377, "あなたをどれくらい好きか", 53, "#ffe1ee")
    d.rounded_rectangle((x + 98, y + 476, x + 826, y + 505), 13, "#486582")
    r = 1 if full else 0.78 * ease((t - 0.64) / 1.55) + 0.22 * ease((t - s.captions[2][0]) / 0.84)
    if r > 0:
        d.rounded_rectangle(
            (x + 98, y + 476, x + 98 + 728 * r, y + 505),
            13,
            "#ffda44" if full else "#ff77a8",
        )
        star(d, x + 98 + 728 * r, y + 490, 27, "white")
    for xx, n in [(98, "0"), (826, "100")]:
        label(d, x + xx, y + 554, n, 49, aqua)


def score(im, s, t, track):
    dt = t - s.cue("pop") if s.fx == "pop" else t + 2
    if dt <= 0:
        return
    x = track["x"] * 1920
    y = track["y"] * 540
    sway = sin(t * 4.5) * ease((t - 1.68) / 1.06) if s.fx == "sway" else 0
    k = ease(dt / 0.18) * (1 + 0.21 * exp(-5 * abs(dt - 0.18)) * cos((dt - 0.18) * 17))
    w = 241 * k * (6.6 / track["width"]) ** 0.48
    number(im, "78", x + 22 * sway, y + 7 * sin(4 * t), max(w, 2), t, angle=-6 * sway)


@lru_cache(maxsize=240)
def digits(value, height):
    src = emblem(str(value))
    scale = height / (src.height - 252)
    return src.resize(
        (max(1, round(src.width * scale)), max(1, round(src.height * scale))),
        Image.Resampling.LANCZOS,
    )


def school_fx(im, s, t, u, track):
    d = ImageDraw.Draw(im, "RGBA")
    for i, (value, px, py, h) in enumerate(track.get("labels", ())):
        if s.fx in ("class", "puppy"):
            age = t - s.sounds[i][0]
            if age <= 0:
                continue
            h *= ease(age / 0.15) * (1 + 0.22 * exp(-7 * abs(age - 0.15)) * cos((age - 0.15) * 20))
        if s.fx in ("hurry", "plus"):
            h *= 0.635
        if s.fx == "pet":
            px -= 0.039
        x = px * 1920
        y = max(h * 0.63 + 16, py * 1080 + 5 * sin(4 * t + i))
        change = {"plus": 1, "gain": 4, "drop": -2}.get(s.fx)
        if change:
            dt = t - s.sounds[0][0]
            value += round(change * ease(dt / 0.62))
            if 0 < dt < 1.41:
                sign = 1 if change > 0 else -1
                color = "#79ffab" if sign > 0 else "#83caff"
                sx = x + h * 0.98 + 92
                sy = y + sign * (36 - 54 * ease(dt / 0.57))
                k = ease(dt / 0.15) * (1 - ease((dt - 1.1) / 0.29))
                if k > 0.08:
                    label(
                        d,
                        sx,
                        sy,
                        ("+" if sign > 0 else "−") + str(abs(change)),
                        round(83 * k),
                        color,
                        6,
                        "#253955",
                    )
                    ax = sx + 98
                    for ink, r in (("#253955", 1.36), (color, 1)):
                        a = k * r
                        d.polygon(
                            [
                                (ax + dx * a, sy - sign * dy * a)
                                for dx, dy in [
                                    (-9, -34),
                                    (9, -34),
                                    (9, 5),
                                    (26, 5),
                                    (0, 37),
                                    (-26, 5),
                                    (-9, 5),
                                ]
                            ],
                            ink,
                        )
                for j in range(10):
                    angle = tau * j / 10
                    r = 69 + 101 * ease((dt - 0.62) / 0.64)
                    size = 15 * sin(pi * ease((dt - 0.52) / 0.86))
                    if size > 0:
                        star(
                            d,
                            sx + r * cos(angle),
                            sy + 0.5 * r * sin(angle),
                            size,
                            color,
                        )
        scale = im.width / HD[0]
        centre(im, digits(value, max(1, round(h * scale))), x * scale, y * scale)
    if s.fx in ("hint", "meter"):
        x = 940 + round(1020 * (1 - ease(t / 0.42))) if s.fx == "hint" else 940
        y = 230 + round(7 * sin(t * 3))
        d.rounded_rectangle((x, y, x + 844, y + 451), 44, (17, 35, 66, 222), "#9cfaff", 5)
        heart(d, x + 83, y + 73, 38)
        label(d, x + 149, y + 74, "スキメーター　ヒント", 45, "#adfcff", anchor="lm")
        d.line((x + 44, y + 139, x + 800, y + 139), "#7eaccc", 3)
        label(d, x + 422, y + 234, "行動で変わる好感度", 64, "white")
        k = 0.53 if s.fx == "hint" else 0.53 + 0.33 * sin(t * 3)
        d.rounded_rectangle((x + 155, y + 339, x + 689, y + 370), 15, "#4e6784")
        d.rounded_rectangle((x + 155, y + 339, x + 155 + 534 * k, y + 370), 15, "#ff7b9e")
        for dx, txt, c in [(91, "−", "#83caff"), (749, "+", "#79ffab")]:
            label(d, x + dx, y + 352, txt, 71, c)
    if s.fx == "light":
        x, y = track["door"]
        x, y = x * 1920, y * 1080
        k = ease(u)
        glow = Image.new("RGBA", HD)
        beam = ImageDraw.Draw(glow)
        beam.polygon(
            [(x, y - 319), (x + 20, y + 321), (x - 680, 1080), (x - 1270, 1080)],
            (255, 239, 174, round(104 * k)),
        )
        beam.ellipse((x - 105, y - 358, x + 104, y + 391), (255, 241, 179, round(167 * k)))
        glow = glow.filter(ImageFilter.GaussianBlur(59))
        im.paste(glow, mask=glow)
        for j in range(33):
            cx = x - 740 * (0.5 + 0.5 * sin(j * 38 + t * 0.37))
            cy = y + 267 * sin(j * 5 + t * 0.52) + 0.37 * (x - cx)
            d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), (255, 248, 192, round(213 * k)))


@lru_cache(maxsize=2)
def backlight():
    # A soft fan of light across the floor from the sliding door.
    layer = Image.new("RGBA", (480, 270))
    d = ImageDraw.Draw(layer)
    d.polygon([(242, 3), (335, 3), (424, 280), (-10, 280)], (255, 224, 151, 68))
    d.ellipse((179, -43, 393, 301), (255, 244, 201, 121))
    return layer.filter(ImageFilter.GaussianBlur(26)).resize(HD)


def thump(im, dt):
    if not 0 < dt < 1.62:
        return
    k = ease(dt / 0.15) * (1 - ease((dt - 1.09) / 0.53))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(28):
        a = i * tau / 28
        r = 1.22 - 0.41 * k + 0.12 * sin(i * 52)
        points = [
            (960 + 1010 * q * cos(a + b), 520 + 625 * q * sin(a + b))
            for q, b in ((r, 0), (1.52, -0.038), (1.52, 0.038))
        ]
        d.polygon(points, (255, 243, 219, round(214 * k)))
    for side in (-1, 1):
        x, y = 960 + side * (430 + 154 * ease(dt / 0.76)), 415 + 47 * side
        for size in (92, 121):
            r = k * size / 16
            pts = [
                (
                    x + 16 * r * sin(a) ** 3,
                    y - r * (13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)),
                )
                for a in np.linspace(0, tau, 61)
            ]
            d.line(pts, (255, 101, 134, round(238 * k)), 12, joint="curve")
    label(d, 960, 114, "！", max(1, round(k * 234)), "#ff5272", 12, "#fff2bb")


def evening_phone(s, t, u):
    night = s.fx == "screen4"
    colors = (
        ((32, 31, 79), (72, 81, 153)) if night else ((128, 74, 112), (255, 180, 105))
    )
    im = gradient(HD, *colors).copy()
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(24):
        x = (j * 733 + 18 * t) % 2120 - 100
        y = j * 427 % 1180
        r = 56 + j % 4 * 24
        d.ellipse((x - r, y - r, x + r, y + r), (255, 220, 154, 32))
    x = 960
    y = 64 - round(37 * ease(u))
    d.rounded_rectangle((x - 506, y, x + 506, 1500), 114, "#17192c", "#98a4c5", 10)
    d.rounded_rectangle((x - 465, y + 40, x + 465, 1500), 82, "#413a72")
    d.rounded_rectangle((x - 94, y + 53, x + 94, y + 96), 23, "#17192c")
    label(d, x - 308, y + 88, "22:14" if night else "17:26", 35, "#f8f9ff")
    for i in range(4):
        p = x + 255 + 16 * i
        d.rounded_rectangle((p, y + 93 - i * 7, p + 9, y + 106), 3, "white")
    d.rounded_rectangle((x + 334, y + 77, x + 403, y + 106), 7, None, "white", 4)
    d.rectangle((x + 341, y + 84, x + 382, y + 99), "#ffacb8")
    heart(d, x - 200, y + 263, 60)
    label(d, x + 70, y + 263, "スキメーター", 63, "white")
    d.line((x - 382, y + 377, x + 382, y + 377), "#9788bc", 3)
    label(d, x, y + 493, "白雪まどか", 88, "#ffde78", 4, "#6d3f49")
    number(im, "100", x, y + 711, 472, t)
    if s.fx == "notice":
        k = ease((t - s.cue("ping")) / 0.29)
        if k > 0:
            top = y + 138 - round(497 * (1 - k))
            d.rounded_rectangle(
                (x - 439, top, x + 439, top + 249),
                44,
                (249, 249, 255, 253),
                "#cce4fa",
                4,
            )
            heart(d, x - 339, top + 124, 61)
            for j, line in enumerate(("スキメーター：", "明日、あなたに大きな", "変化があります")):
                label(
                    d,
                    x - 233,
                    top + 50 + 70 * j,
                    line,
                    43 if j == 0 else 55,
                    "#554a7c" if j == 0 else "#282445",
                    anchor="lm",
                )
    return im


@lru_cache(maxsize=1)
def window_shade():
    # Hold contrast behind the gold leaf against the west-facing windows.
    shade = Image.new("RGBA", (320, 184), "#8e4739")
    alpha = Image.new("L", shade.size)
    ImageDraw.Draw(alpha).ellipse((48, 47, 272, 137), 142)
    shade.putalpha(alpha.filter(ImageFilter.GaussianBlur(23)))
    return shade


def chapter_three(im, s, t, u, track):
    f = s.fx
    if im is None:
        return evening_phone(s, t, u)
    if f == "door":
        im.paste(
            backlight(),
            mask=backlight()
            .getchannel("A")
            .point(lambda p: round(p * (0.5 + 0.49 * ease(t / 1.6)))),
        )
    if f in ("door", "entrance", "locks", "hello", "portrait", "kind"):
        dust(im, t + int(s.name[-2:]) * 2)
        if f != "door":
            d = ImageDraw.Draw(im, "RGBA")
            for j in range(14):
                x = 960 + (1 if j % 2 else -1) * (514 + 304 * sin(j * 78) ** 2) + 37 * sin(t + j)
                y = 110 + ((73 * j - 42 * t) % 835)
                k = (0.5 + 0.5 * cos(4 * t + 17 * j)) ** 2
                star(d, x, y, 47 * k, (255, 242, 162, 222))
                star(d, x, y, 31 * k, (255, 255, 255, 255))
    scale = im.width / 1920
    for value, px, py, width in track["labels"]:
        x = px * 1920 - (67 if f == "pat" else 0)
        y = py * 1080
        if value == 100:
            # Deliberately no easing, idle drift, reaction or score change.
            w = min(600, (1880 if f == "arrive" else 2230) / width)
            if f != "reveal":
                y = max(0.235 * w + 30, y)
            if f in ("arrive", "fixed", "farewell"):
                shade = window_shade().resize((round(w * scale * 1.65), round(w * scale * 0.95)))
                centre(im, shade, x * scale, y * scale)
            number(im, "100", x * scale, y * scale, w * scale, t)
            continue
        h = min(166, 890 / width)
        y = max(0.69 * h + 29, y)
        if f == "bounce":
            y -= 57 * sin(pi * ease((t - 0.48) / 0.52))
        if f in ("pocket", "pat"):
            dt = t - s.sounds[0][0]
            sign = 1 if f == "pat" else -1
            if dt > 0.21:
                value += sign
            if 0 < dt < 1.14:
                k = ease(dt / 0.18) * (1 - ease((dt - 0.81) / 0.33))
                label(
                    ImageDraw.Draw(im),
                    x + h + 90,
                    y + 12 - sign * 34 * k,
                    f"{sign:+}",
                    max(1, round(87 * k)),
                    "#81ffbe" if sign == 1 else "#8bd7ff",
                    6,
                    "#242449",
                )
        centre(im, digits(value, max(1, round(h * scale))), x * scale, y * scale)
    if f in ("maximum", "devotion"):
        explanation(im, s, t)
    if f == "heart":
        thump(im, t - s.cue("pulse"))
    if f == "sunset":
        return Image.blend(im, Image.new("RGB", im.size), ease((t - s.seconds + 1.93) / 1.8))
    return im


def frame_path(s, n, preview):
    return OUT / ("frames_preview" if preview else "frames") / s.name / f"{n:04}.png"


@lru_cache(maxsize=8)
def caption(line, color, small):
    image = Image.new("RGBA", (1920, 128))
    label(
        ImageDraw.Draw(image),
        960,
        64,
        line,
        min(68, 1740 // len(line)),
        color,
        9,
        "#140f1b",
    )
    return image.resize((480, 32), Image.Resampling.LANCZOS) if small else image


def picture(s, n, preview=False):
    t = (n - 1) / FPS
    u = (n - 1) / (s.frames - 1)
    track = None
    im = None
    if s.actor:
        path = frame_path(s, n, preview)
        track = json.loads(path.with_suffix(".json").read_text())
        if s.part != "p01" and track.get("timing") != s.timing:
            raise SystemExit(
                f"{s.name} 音声時刻が変わりました。film.py --part {s.part} --shot all を再実行してください"
            )
        with Image.open(path) as src:
            if src.size != (SMALL if preview else HD):
                raise ValueError(f"Unexpected dimensions: {path}")
            # Simple score shots can be composited at the native preview resolution.
            native = s.part != "p01" and s.fx not in (
                "door",
                "entrance",
                "locks",
                "hello",
                "portrait",
                "kind",
                "maximum",
                "devotion",
                "heart",
                "pocket",
                "pat",
                "hint",
                "meter",
                "light",
                "drop",
                "plus",
                "gain",
            )
            im = src.resize(HD, Image.Resampling.BICUBIC) if preview and not native else src.copy()
    if s.part == "p08":
        import epilogue_fx

        im = epilogue_fx.picture(im, s, t, u, track, preview)
    elif s.part == "p07":
        import finale_fx

        im = finale_fx.picture(im, s, t, u, track, preview)
    elif s.part == "p06":
        import keepsake_fx

        im = keepsake_fx.picture(im, s, t, u, track)
    elif s.part == "p05":
        import festival_fx

        im = festival_fx.picture(im, s, t, u, track)
    elif s.part == "p04":
        import committee_fx

        im = committee_fx.picture(im, s, t, u, track)
    elif s.part == "p03":
        im = chapter_three(im, s, t, u, track)
    elif s.part != "p01":
        school_fx(im, s, t, u, track)
    elif s.place == ROOF:
        im = rooftop(im, s, t, u, track)
    elif s.fx == "title":
        im = title(t, s)
    elif s.fx == "install":
        notification(im, t, s)
    elif s.fx == "delete":
        im = mobile(t, s)
    elif s.fx == "explain":
        explanation(im, s, t)
    else:
        score(im, s, t, track)
    for start, end, speaker, words in s.captions:
        if start <= t < end:
            color = {GIRL: "#ffdfec", "小さいまどか": "#ffdfec", APP: "#c3faff"}.get(speaker, "white")
            for i, line in enumerate(reversed(words.splitlines())):
                if s.part != "p01":
                    # Keep the final narration in the sky as the camera tilts up.
                    top = s.part == "p08" and s.fx == "another"
                    centre(
                        im,
                        caption(line, color, im.size == SMALL),
                        im.width * 0.2 if s.part == "p07" and s.fx == "doubt" else im.width / 2,
                        ((96 if top else 984) - i * 87) * im.width / 1920,
                    )
                else:
                    label(
                        ImageDraw.Draw(im),
                        960,
                        984 - i * 87,
                        line,
                        68,
                        color,
                        9,
                        "#140f1b",
                    )
    return im.resize(SMALL, Image.Resampling.LANCZOS) if preview and im.size != SMALL else im


def clock(duration):
    return np.arange(round(SR * duration)) / SR


def note(key):
    return 440 * 2 ** ((key - 69) / 12)


def chapter_music(shots, music, tone):
    """Resolve p02's Fmaj9, then switch arrangements on the actual fitted cuts."""
    starts = {}
    end = 0
    for s in shots:
        starts[s.fx] = end
        end += s.seconds
    for j, key in enumerate((65, 69, 72, 76, 79, 84, 88, 91, 96)):
        tone(music, 0.27 + 0.145 * j, note(key), 2.55, 0.044, 1.67, 0.012, 0.32)
    chords = [
        (41, 53, 60, 64, 69, 72),
        (45, 57, 60, 64, 67, 72),
        (46, 53, 58, 62, 65, 69),
        (48, 55, 60, 64, 67, 74),
        (50, 57, 62, 65, 69, 76),
        (45, 52, 60, 64, 67, 72),
        (43, 50, 58, 62, 65, 69),
        (48, 55, 58, 62, 64, 67),
    ]
    for evening, start, stop, bar in (
        (False, 1.61, starts["under"], 3.0),
        (True, starts["alone"], end, 4.12),
    ):
        for i, at in enumerate(np.arange(start, stop - 0.4, bar)):
            chord = chords[
                ([4, 1, 2, 0, 6, 4, 2, 3] if evening else [0, 1, 2, 3, 4, 5, 6, 7])[i % 8]
            ]
            for j, key in enumerate(chord[:5]):
                duration = min(bar * 1.27, stop - at + 0.52)
                t = clock(duration)
                pad = np.sin(pi * t / duration) ** 1.65
                for detune in (0.997, 1.003):
                    wave = np.sin(tau * note(key) * detune * t)
                    pos = round(SR * at)
                    music[pos : pos + len(t)] += 0.008 * wave * pad
            for j, idx in enumerate((0, 2, 4, 3, 5, 4, 3, 2)):
                if evening and j in (1, 3, 6):
                    continue
                when = at + bar * j / 8
                if when < stop:
                    key = chord[idx] + (12 if not evening and j == 4 else 0)
                    tone(
                        music,
                        when,
                        note(key),
                        2.6,
                        0.058 if not j else 0.036,
                        1.51,
                        0.014,
                        0.22,
                    )
    # Short alternating bass and woodblock-like offbeats. Leave room for the holds.
    for i, at in enumerate(np.arange(starts["under"], starts["alone"] - 0.38, 0.225)):
        chord = chords[(i // 8) % 8]
        beat = i % 8
        if beat in (0, 4):
            tone(
                music,
                at,
                note(chord[0] + (7 if beat else 0)),
                0.57,
                0.072,
                4.1,
                0.009,
                0.45,
            )
        if beat in (2, 6):
            for key in chord[2:5]:
                tone(music, at, note(key), 0.21, 0.025, 9, 0.012, 0.35)
        if i % 16 in (0, 3, 5, 7, 10, 11, 14):
            key = chord[2 + (i // 16 + i) % 4]
            tone(
                music,
                at + 0.022,
                note(key + 12),
                0.42,
                0.043,
                7,
                0.007,
                0.24,
                slide=-16,
            )
    for fx in ("reveal", "steady", "fixed", "heart", "pen", "notice"):
        pos = round(starts[fx] * SR)
        length = next(s.seconds for s in shots if s.fx == fx)
        t = clock(length)
        music[pos : pos + len(t)] *= 1 - 0.76 * np.sin(pi * t / length) ** 2
    start = round((end - 1.93) * SR)
    music[start:] *= np.clip(1 - clock((len(music) - start) / SR) / 1.8, 0, 1) ** 1.45


def mix_audio(path, shots):
    school = shots[0].part != "p01"
    epilogue = shots[0].part == "p08"
    finale = shots[0].part == "p07"
    keepsake = shots[0].part == "p06"
    festival = shots[0].part == "p05"
    committee = shots[0].part == "p04"
    chapter = shots[0].part == "p03"
    length = sum(s.frames for s in shots) * SR // FPS
    picture_end = length / SR
    length += SR  # one second of music for the next part
    music = np.zeros(length, dtype=np.float32)
    effects = np.zeros_like(music)
    voices = np.zeros_like(music)
    rng = np.random.default_rng(104)

    def put(track, start, samples):
        i = round(SR * start)
        section = track[i : i + len(samples)]
        section += samples[: len(section)]

    def tone(track, start, hz, duration, level, decay, attack=0.006, harmonic=0.23, slide=0):
        t = clock(duration)
        phase = tau * (hz * t + slide * t * t / 2)
        env = np.minimum(1, t / attack) * np.minimum(1, (duration - t) / 0.035) * np.exp(-decay * t)
        put(
            track,
            start,
            level * env * (np.sin(phase) + harmonic * np.sin(2.002 * phase) * np.exp(-4 * t)),
        )

    # Broken piano chords over a slowly beating pad, sustaining across the title.
    night = next((i for i, s in enumerate(shots) if s.fx == "install"), 0)
    change = sum(s.seconds for s in shots[:night])
    chords = [
        (50, 57, 64, 65, 72),
        (46, 53, 60, 62, 69),
        (48, 55, 62, 64, 67),
        (45, 52, 60, 64, 71),
        (46, 53, 57, 62, 65),
        (50, 57, 60, 65, 69),
        (43, 50, 58, 62, 69),
        (48, 55, 59, 62, 67),
    ]
    bar = change / len(chords)
    for i, chord in enumerate(chords if night else []):
        start = i * bar
        for j, key in enumerate(chord):
            f = note(key)
            tone(
                music,
                start + 0.055 * j,
                f,
                bar * 1.36,
                0.061 / (1 + j * 0.13),
                1.09,
                0.004,
                0.34,
            )
            for detune in (0.998, 1.002):
                t = clock(bar * 1.45)
                put(
                    music,
                    start,
                    0.012 * np.sin(tau * f * detune * t) * np.sin(pi * t / (bar * 1.45)) ** 1.5,
                )
        for j, key in enumerate([chord[-2] + 12, chord[-1], chord[2] + 12]):
            tone(music, start + bar * (0.47 + 0.138 * j), note(key), 2.3, 0.029, 2)
    # A softer, syncopated pulse in the bedroom. Add the upper octave at breakfast.
    morning = (
        0
        if school
        else sum(s.seconds for s in shots[: next(i for i, s in enumerate(shots) if s.fx == "pop")])
    )
    for i, start in enumerate(
        ()
        if chapter or committee or festival or keepsake or finale or epilogue
        else np.arange(change, picture_end - 1 if school else picture_end + 1, 0.25)
    ):
        chord = [
            (50, 57, 62, 65, 69),
            (46, 53, 62, 65, 72),
            (48, 55, 60, 64, 67),
            (53, 60, 64, 67, 69),
        ][i // 8 % 4]
        if i % 4 == 0:
            tone(music, start, note(chord[0]), 0.93, 0.073, 3, 0.012)
        key = chord[(2, 1, 3, 4, 1, 2, 4, 3)[i % 8]]
        tone(music, start, note(key), 0.49, 0.039, 6, 0.013, 0.33)
        if start >= morning and i % 8 in (0, 3, 6):
            tone(music, start, note(key + 12), 0.56, 0.027, 7, 0.009)
        if i % 4 == 2:
            t = clock(0.104)
            put(music, start, 0.015 * rng.normal(size=t.size) * np.exp(-50 * t))

        if school:
            # Light offbeat chords and a short answering phrase every other bar.
            if i % 8 in (2, 6):
                for key in chord[2:4]:
                    tone(music, start, note(key), 0.22, 0.023, 9, harmonic=0.46)
            if i % 16 in (7, 10, 11, 13):
                key = chord[(i // 16 + i) % 3 + 2]
                tone(music, start + 0.033, note(key + 12), 0.33, 0.03, 6, slide=-14)
    if epilogue:
        import epilogue_audio

        epilogue_audio.score(shots, music, effects, tone, put, rng, chords)
    elif finale:
        import finale_audio

        finale_audio.score(shots, music, effects, tone, put, rng, chords)
    elif keepsake:
        import keepsake_audio

        keepsake_audio.score(shots, music, effects, tone, put, rng)
    elif festival:
        import festival_audio

        festival_audio.score(shots, music, effects, tone, put, rng)
    elif committee:
        import committee_audio

        committee_audio.score(shots, music, effects, tone, put, rng)
    elif chapter:
        chapter_music(shots, music, tone)
    elif school:
        for key in (53, 60, 64, 69, 79):
            tone(music, picture_end - 1, note(key), 2, 0.046, 1.16, attack=0.069)

    def effect(start, name):
        if keepsake:
            keepsake_audio.effect(name, start, effects, tone, put, rng)
            return
        if festival:
            festival_audio.effect(name, start, effects, tone, put, rng)
            return
        if committee and name in ("page", "puff", "crowd", "chair"):
            committee_audio.effect(name, start, effects, tone, put, rng)
            return
        if name == "fanfare":
            for i, key in enumerate((41, 48, 53, 60, 65, 69, 72, 76, 84)):
                tone(
                    effects,
                    start + 0.021 * i,
                    note(key),
                    2.46,
                    0.108,
                    1.52,
                    0.007,
                    0.39,
                )
            t = clock(1.84)
            put(
                effects,
                start,
                0.041 * np.diff(rng.normal(size=t.size + 1)) * np.exp(-3.8 * t),
            )
            return
        if name == "pulse":
            for delay, hz in ((0, 109), (0.19, 86)):
                tone(effects, start + delay, hz, 0.34, 0.37, 9, 0.008, 0.27, -154)
            return
        if name in ("slide", "paper"):
            for j in range(1 if name == "slide" else 5):
                duration = 1.54 if name == "slide" else 0.41
                t = clock(duration)
                noise = rng.normal(size=t.size)
                if name == "slide":
                    noise = np.convolve(noise, np.ones(23) / 10, "same")
                else:
                    noise = np.diff(noise, prepend=0) * 0.27
                put(
                    effects,
                    start + j * 0.175,
                    0.061 * noise * np.sin(pi * t / duration) ** 2,
                )
            if name == "slide":
                tone(effects, start + 1.55, 132, 0.2, 0.13, 21)
            return
        if name == "tap":
            tone(effects, start, 728, 0.134, 0.114, 37, 0.002, 0.47)
            tone(effects, start, 294, 0.127, 0.132, 43, 0.001)
            return
        if name == "fall":
            tone(effects, start, 1060, 0.69, 0.16, 2, slide=-1280)
            return
        if name == "bell":
            for i, key in enumerate((76, 72, 74, 67)):
                tone(effects, start + 0.51 * i, note(key), 1.6, 0.121, 2.2, harmonic=0.39)
            return
        if name in ("gleam", "gather", "ping", "deny"):
            keys = {
                "gleam": [86, 93, 98, 101, 105],
                "gather": [62, 69, 74, 77, 81, 84, 89, 93],
                "ping": [86, 93],
                "deny": [68, 61],
            }[name]
            for i, key in enumerate(keys):
                tone(
                    effects,
                    start + i * (0.15 if name == "gather" else 0.097),
                    note(key),
                    1.35,
                    0.108 if len(keys) == 2 else 0.066,
                    5 if len(keys) == 2 else 3,
                )
        elif name == "pop":
            tone(effects, start, 378, 0.23, 0.23, 12, slide=3760)
        elif name == "hit":
            t = clock(1.4)
            put(
                effects,
                start,
                0.32
                * np.sin(tau * (51 * t - 3.3 * np.exp(-41 * t)))
                * np.exp(-4 * t)
                * np.minimum(1, 600 * t),
            )
        elif name == "wash":
            t = clock(1.43)
            noise = np.convolve(rng.normal(size=t.size), np.ones(12) / 12, "same")
            put(effects, start, 0.29 * noise * np.sin(pi * t / 1.43) ** 2)
        elif name in ("crack", "shatter", "tick"):
            # Short dry fractures followed by randomly staggered glass resonances.
            count = {"crack": 12, "shatter": 54, "tick": 6}[name]
            for j in range(count):
                at = start + rng.uniform(0, 0.85 if name == "shatter" else 0.145) ** 1.7
                t = clock(0.054)
                noise = rng.normal(size=t.size)
                put(effects, at, 0.062 * np.diff(noise, prepend=0) * np.exp(-96 * t))
                tone(
                    effects,
                    at,
                    rng.uniform(1290, 6260),
                    0.76,
                    0.037,
                    8 if name == "shatter" else 18,
                    0.001,
                )
        else:
            raise ValueError(name)

    offset = 0
    reused = {}
    if finale or epilogue:
        from timeline import cuts

        reused = {
            line["id"]: OUT.parent / line["out"]
            for _, _, _, line, *_ in cuts(shots[0].part)
        }
    for s in shots:
        for at, name in s.sounds:
            effect(offset + at, name)
        for ident, start, end, _, _ in s.lines():
            src = reused.get(ident, OUT / "voice" / f"{ident}.wav")
            if not src.is_file():
                continue
            data = subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(src),
                    "-ar",
                    str(SR),
                    "-ac",
                    "1",
                    "-f",
                    "f32le",
                    "-",
                ]
            )
            samples = np.frombuffer(data, "<f4")
            if len(samples) > round((end - start) * SR) + 1:
                print("Voice exceeds subtitle duration:", ident)
            if samples.size:
                put(
                    voices,
                    offset + start,
                    samples * 0.58 / max(0.01, np.abs(samples).max()),
                )
        offset += s.seconds

    bed = music + effects
    stereo = np.repeat((bed + voices)[:, None], 2, axis=1)
    for channel, delay in enumerate((0.132, 0.185)):
        n = round(SR * delay)
        stereo[n:, channel] += 0.17 * bed[:-n]
    stereo[:480] *= np.linspace(0, 1, 480)[:, None]
    stereo[-SR // 4 :] *= np.linspace(1, 0, SR // 4)[:, None]
    with wave.open(str(path), "wb") as stream:
        stream.setparams((2, 2, SR, 0, "NONE", ""))
        stream.writeframes((np.tanh(stereo * 1.24) * 31100).astype("<i2").tobytes())


def movie(preview, part="p01"):
    shots = load_shots(part)
    OUT.mkdir(exist_ok=True)
    stem = "open" if part == "p01" else part
    target = OUT / (stem + ("_preview" if preview else "") + ".mp4")
    temp = target.with_suffix(".part.mp4")
    audio = target.with_suffix(".wav")
    step = 2 if preview else 1
    w, h = SMALL if preview else HD
    for s in shots:
        if s.actor:
            for n in range(1, s.frames + 1, step):
                path = frame_path(s, n, preview)
                if not path.exists() or not path.with_suffix(".json").exists():
                    options = " --scale 0.25 --step 2" if preview else ""
                    raise SystemExit(
                        f"{s.name}:{n} の PNG または JSON がありません。"
                        f"python3 film.py --part {part} --shot all{options} で再開してください。"
                    )
    mix_audio(audio, shots)
    duration = sum(s.frames for s in shots) / FPS
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(FPS // step),
        "-i",
        "pipe:0",
        "-i",
        str(audio),
        "-t",
        str(duration),
        "-af",
        f"afade=t=out:st={duration - 0.12}:d=0.12",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for s in shots:
            start = perf_counter()
            for n in range(1, s.frames + 1, step):
                proc.stdin.write(picture(s, n, preview).tobytes())
            print(s.name, round(perf_counter() - start, 2), flush=True)
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)
    temp.replace(target)
    print(target)


def join():
    """Use video durations as the clock. Crossfade only the extra music handles."""
    import re

    files = sorted(
        (p for p in OUT.glob("p*.mp4") if re.fullmatch(r"p\d+\.mp4", p.name)),
        key=lambda p: int(p.stem[1:]),
    )
    if (OUT / "open.mp4").exists():
        files.insert(0, OUT / "open.mp4")
    if not files:
        raise SystemExit("完成したパートがありません")
    if (OUT / "p08.mp4") in files:
        expected = [OUT / "open.mp4"] + [OUT / f"p{i:02}.mp4" for i in range(2, 9)]
        missing = [p.name for p in expected if p not in files]
        if missing:
            raise SystemExit("結合に必要な完成動画がありません " + ", ".join(missing))
    # The earliest incoming line starts at 0.468 s. Keep the music transition
    # inside that lead-in, including when the outgoing mix has a silent tail.
    fade = 3 * SR // 8
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-copyts",
        "-protocol_whitelist",
        "file,pipe",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        "pipe:0",
    ]
    listing = ""
    filters = []
    previous = None
    overlap = False
    for i, path in enumerate(files, 1):
        duration = float(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=duration",
                    "-of",
                    "csv=p=0",
                    str(path),
                ]
            )
        )
        listing += f"file 'file:{path}'\nduration {duration}\n"
        # Part mixes have a one second release beyond picture end. Standalone MP4s
        # remain sufficient when only the finished files have been checked out.
        audio = path.with_suffix(".wav")
        handle = False
        if audio.exists():
            with wave.open(str(audio), "rb") as wav:
                handle = abs(wav.getnframes() / wav.getframerate() - duration - 1) < 0.001
        source = audio if handle else path
        print(f"{path.name}  {duration:.6f}s  音源 {source.name}")
        args += ["-i", str(source)]
        handle = handle and i < len(files)
        samples = round(duration * SR) + (fade if handle else 0)
        filters.append(
            f"[{i}:a]aresample={SR},apad,atrim=end_sample={samples},asetpts=N/SR/TB[a{i}]"
        )
        if previous:
            op = f"acrossfade=ns={fade}" if overlap else "concat=n=2:v=0:a=1"
            filters.append(f"[{previous}][a{i}]{op}[mix{i}]")
            previous = f"mix{i}"
        else:
            previous = f"a{i}"
        overlap = handle
    temp = OUT / "full.part.mp4"
    args += [
        "-filter_complex",
        ";".join(filters),
        "-map",
        "0:v:0",
        "-map",
        f"[{previous}]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    subprocess.run(args, input=listing.encode(), check=True)
    temp.replace(OUT / "full.mp4")
    print(*files, "→", OUT / "full.mp4")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--part", default="p01")
    group.add_argument("--join", action="store_true")
    parser.add_argument("--preview", action="store_true")
    options = parser.parse_args()
    if options.join:
        if options.preview:
            parser.error("--join は本番用です")
        join()
    else:
        movie(options.preview, options.part)
