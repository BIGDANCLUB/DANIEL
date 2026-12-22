"""校庭の消失、星空の投影、冒頭の再現とその先。字幕はすべての合成の後。"""

from dataclasses import replace
from functools import lru_cache
from math import cos, exp, hypot, pi, sin, tau
from random import Random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from compose import (
    HD,
    SMALL,
    centre,
    close_sky,
    digits,
    dust,
    gradient,
    heart,
    label,
    loop,
    mobile,
    number,
    rooftop,
    star,
)
from festival_fx import shine
from keepsake_sets import over_river
from parts import GIRL, ROOF, ease
from parts.p05 import SHOW, WING
from parts.p07 import REPRISE


def particles(im, x, y, w, q, gold=False):
    if not 0 < q < 1:
        return
    pen = ImageDraw.Draw(im, "RGBA")
    rng = Random(77)
    for j in range(118 if gold else 49):
        a = rng.uniform(-1, 1)
        b = rng.random()
        px = x + w * (a * (0.46 + q * 0.51) + 0.16 * sin(8 * q + j) * q)
        py = y + w * (b - 0.5) * 0.45 - w * q * (0.21 + b * 0.93)
        r = max(0.55, w * rng.uniform(0.006, 0.029) * (1 - q))
        color = (255, 222, 117) if gold else (194, 244, 255)
        pen.ellipse(
            (px - r, py - r, px + r, py + r), (*color, round(248 * (1 - q * q)))
        )
        if j % 6 == 0:
            star(pen, px, py, r * 2, "white")


def scores(im, s, t, track):
    w, h = im.size
    f = s.fx
    for i, (who, mark) in enumerate(track["marks"].items()):
        x, top = mark["top"]
        x *= w
        if who == GIRL:
            large = f in ("return7", "flicker", "hundred", "apron")
            size = (
                min(0.182 if large else 0.075 if f == "morning7" else 0.094, top * 0.81)
                * w
            )
            y = top * h - size * 0.338
            q = ease((t - 2.26) / 1.29) if f == "flicker" else 0
            fade = 1 - ease(q * 2.1)
            if f == "return7":
                fade = ease((t - 0.31) / 0.36)
            if f == "flicker" and 0.47 < t < 2.33:
                fade *= (
                    0.14 + 0.86 * (0.5 + 0.5 * cos(t * 16 + 2.3 * sin(17 * t))) ** 0.43
                )
            if fade > 0:
                temp = im.copy()
                number(temp, "100", x, y, size, t)
                im.paste(Image.blend(im, temp, fade))
            particles(im, x, y, size, q, True)
        else:
            height = round(
                w * ((0.032 if f == "morning7" else 0.039) - 0.003 * (i // 2))
            )
            y = top * h - 0.77 * height
            q = (
                ease((t - 0.41 - 0.94 * (i // 2) - 0.064 * (i % 2)) / 1.12)
                if f == "erase"
                else 0
            )
            if q < 0.58:
                sprite = digits((43, 61, 28, 75, 52, 34, 16, 87)[i], height)
                if q:
                    sprite = sprite.copy()
                    sprite.putalpha(
                        sprite.getchannel("A").point(
                            lambda a, q=q: a * (1 - ease(q / 0.58))
                        )
                    )
                centre(im, sprite, x, y)
            particles(im, x, y, height * 1.64, q)


def phone(s, t, u):
    f = s.fx
    # The case, status symbols and heart are the same assets as s09.
    im = mobile(0, replace(s, sounds=()))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((512, 116, 759, 184), "#4b427d")
    label(d, 652, 149, "17:12" if f == "message7" else "10:06", 35, "white")
    d.rectangle((508, 202, 1412, 1080), "#4b427d")
    if f == "message7":
        label(d, 960, 293, "白雪まどか", 58, "white")
        if t > 0.23:
            y = 490 + 83 * (1 - ease((t - 0.23) / 0.31))
            d.rounded_rectangle((563, y - 102, 1357, y + 102), 54, "#ffedf0")
            label(d, 960, y, "屋上に、来てくれる？", 65, "#602f4a")
    else:
        q = ease((u - 0.09) / 0.76) if f == "sand" else 0
        tile = Image.new("RGBA", (720, 574))
        pen = ImageDraw.Draw(tile)
        heart(pen, 360, 219, 162)
        label(pen, 360, 467, "スキメーター", 66, "white")
        if q:
            rng = Random(24)
            for y in range(0, 574, 7):
                for x in range(0, 720, 7):
                    dy = 1.49 * q - y / 574 * 0.69 - rng.random() * 0.37
                    if dy <= 0:
                        continue
                    c = tile.getpixel((x, y))
                    pen.rectangle((x, y, x + 6, y + 6), (0, 0, 0, 0))
                    if c[3] and dy < 0.59:
                        xx = (
                            600
                            + x
                            + dy * (rng.uniform(-340, 340) + 164 * sin(12 * dy + y))
                        )
                        yy = 219 + y + dy * dy * 1440
                        d.rectangle(
                            (xx, yy, xx + 5, yy + 6),
                            (*c[:3], round(255 * (1 - dy / 0.59))),
                        )
        im.paste(tile, (600, 219), tile)
        if f == "cutoff" and t > 0.48:
            d.rectangle(
                (498, 196, 1422, 1080), (255, 20, 41, round(76 + 69 * sin(24 * t)))
            )
            for j in range(5):
                y = 210 + (176 * j + 610 * t) % 828
                d.rectangle((514, y, 1406, y + 14), (255, 105, 129, 83))
        if f == "expired":
            label(d, 960, 797, "おためし期間終了", 49, "#ffbec4")
    return im


@lru_cache(maxsize=2)
def heavens(size):
    w, h = size
    rng = Random(700)
    sky = gradient(size, (8, 12, 60), (64, 43, 113)).copy()
    for i in range(65):
        x = rng.random()
        y = 0.48 - 0.43 * x + rng.gauss(0, 0.083)
        shine(
            sky,
            w * x,
            h * y,
            w * rng.uniform(0.11, 0.32),
            rng.choice([(94, 141, 255, 127), (237, 132, 251, 76), (46, 225, 255, 92)]),
        )
    pen = ImageDraw.Draw(sky, "RGBA")
    for i in range(3400):
        x = rng.random()
        y = rng.uniform(0, 0.87) if i % 2 else 0.48 - 0.43 * x + rng.gauss(0, 0.078)
        r = max(0.39, w * 0.00148 * rng.random() ** 3)
        pen.ellipse(
            (w * x - r, h * y - r, w * x + r, h * y + r),
            (219, 243, 255, rng.randint(75, 253)),
        )
    return sky


@lru_cache(maxsize=2)
def dome_mask(size):
    w, h = size
    mask = Image.new("L", size, 255)
    d = ImageDraw.Draw(mask)
    for y in range(h):
        d.line((0, y, w, y), round(255 * (1 - ease((y / h - 0.37) / 0.335))))
    return mask


def stage_light(im, f, t, u):
    w, h = im.size
    if f == "blackout":
        return Image.blend(im, Image.new("RGB", im.size), ease((u - 0.33) / 0.33))
    wide = f in ("galaxy", "dome")
    q = ease(t / 3.72) if f == "galaxy" else 1
    if wide:
        sky = heavens(im.size)
        mask = dome_mask(im.size)
        if q < 1:
            circle = Image.new("L", (320, 180))
            r = 216 * q
            ImageDraw.Draw(circle).ellipse(
                (160 - r, 83 - 0.74 * r, 160 + r, 83 + 0.74 * r), 255
            )
            mask = ImageChops.multiply(
                mask, circle.filter(ImageFilter.GaussianBlur(14)).resize(im.size)
            )
        im = Image.blend(
            Image.new("RGB", im.size),
            im,
            0.58 * ease(t / 2.7) if f == "galaxy" else 0.56,
        )
        im.paste(sky, mask=mask)
    elif f in ("wow", "best"):
        # Dim the hall at the edge of the follow spot as the audience looks up.
        falloff = Image.new("L", (240, 135), 183)
        ImageDraw.Draw(falloff).ellipse((35, -17, 205, 155), 39)
        im.paste(
            "#151443", mask=falloff.filter(ImageFilter.GaussianBlur(21)).resize(im.size)
        )
        shine(im, w * 0.35, 0, w * 1.2, (129, 167, 255, 104))
    rng = Random(751)
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(184 if wide else 52):
        x, y = rng.random(), rng.random() * (0.62 if wide else 0.93)
        if (
            wide
            and hypot((x - 0.5) * 1.6, y - 0.45) > q
            or not wide
            and 0.24 < x < 0.76
        ):
            continue
        k = 0.61 + 0.36 * sin(3 * t + i * 63)
        r = w * (0.009 if wide else 0.006) * k
        if i % 7 == 0:
            shine(im, x * w, y * h, 13 * r, (132, 202, 255, 152))
        star(d, x * w, y * h, r, "#ffffda" if i % 3 else "#94ecff")
    return im


def ascend(im, t, u):
    w, h = im.size
    q = ease((u - 0.12) / 0.78)
    im = Image.blend(im, over_river(im.size, "launch", t, u), ease((u - 0.48) / 0.5))
    if u < 0.48:
        sprite = im.copy()
        number(sprite, "∞", w * 0.5, h * 0.233, w * 0.262, t)
        im = Image.blend(im, sprite, 1 - ease((u - 0.13) / 0.32))
    rng = Random(717)
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(411):
        a = rng.random() * tau
        dx, dy = loop(a)
        k = ease((u - 0.114 - rng.random() * 0.23) / 0.61)
        spread = (0.004 + 0.115 * sin(pi * k)) * rng.random()
        x = w * (0.5 - 0.19 * k + 0.131 * dx * (1 - k) + spread * sin(i + 3 * t))
        y = h * (
            0.233
            + 0.087 * k
            + 0.233 * dy * (1 - k)
            + spread * cos(i + 3 * t)
            - 0.19 * sin(k * pi)
        )
        star(d, x, y, w * 0.004 * (1 - q) * (0.22 + rng.random()), "#ffefac")
    return im


def picture(im, s, t, u, track, preview):
    f = s.fx
    size = SMALL if preview else HD
    if f in REPRISE:
        orig = REPRISE[f]
        if im is not None and im.size != HD:
            im = im.resize(HD, Image.Resampling.BICUBIC)
        if f == "smile":
            dust(im, t + 24)
            return im
        return rooftop(im, orig, t, u, track)
    if f == "door7":
        im = close_sky().resize(size)
        w, h = size
        x = w * (0.94 - 0.99 * ease((u - 0.12) / 0.74))
        d = ImageDraw.Draw(im)
        d.rectangle((-w, 0, x, h), "#415078")
        d.rectangle((x - 0.032 * w, 0, x, h), "#243050")
        d.rounded_rectangle(
            (x - 0.21 * w, h * 0.51, x - 0.062 * w, h * 0.57), 0.015 * w, "#bbc9df"
        )
        shine(im, x, 0.34 * h, w * 1.44, (255, 228, 164, 203))
        return im
    if f == "end7":
        im = over_river(size, "drowned", t, u)
        return Image.blend(im, Image.new("RGB", size), ease((u - 0.38) / 0.59))
    if im is None:
        return phone(s, t, u)
    w, h = im.size
    if f in ("morning7", "crowd7", "apron", "hundred", "erase", "flicker", "return7"):
        scores(im, s, t, track)
    if f == "morning7":
        im = Image.blend(Image.new("RGB", im.size), im, ease(t / 0.72))
    if s.place in (SHOW, WING):
        return stage_light(im, f, t, u)
    if f == "treasure":
        import keepsake_fx

        return keepsake_fx.picture(im, s, t, u, track, False)
    if f == "pico":
        shine(
            im,
            w * 0.5,
            h * 0.32,
            w * 1.06,
            (169, 237, 255, round(255 * exp(-5 * abs(t - 0.24)))),
        )
    if f == "rise7":
        return ascend(im, t, u)
    if s.place == ROOF and f not in (
        "bloom7",
        "hands7",
        "last7",
        "inverted",
        "pout",
        "forced",
    ):
        pen = ImageDraw.Draw(im, "RGBA")
        for i in range(64):
            x = (0.718 * i + 0.013 * t) % 1
            if 0.265 < x < 0.735:
                continue
            y = (i * 0.307 - 0.036 * t) % 1
            r = w * (0.004 + 0.003 * sin(3 * t + i))
            if f in ("forever", "teardrop", "closer") and i % 2:
                r += 0.018 * w
            pen.ellipse(
                (w * x - r, h * y - r, w * x + r, h * y + r), (255, 236, 162, 77)
            )
        if f == "forever":
            shine(im, w * 0.88, h * 0.1, w * 1.1, (255, 199, 124, 177))
    return im
