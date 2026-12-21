"""第4章専用の画面効果。値と時刻は24fpsの本編と12fpsの試写で共有。"""

from functools import lru_cache
from math import cos, pi, sin

from PIL import Image, ImageDraw, ImageFilter

from parts import ease
from parts.p04 import PAGES


@lru_cache(maxsize=2)
def sunset(size):
    im = Image.new("RGBA", (480, 270))
    d = ImageDraw.Draw(im)
    d.ellipse((-174, -123, 154, 172), (255, 231, 167, 147))
    d.polygon([(0, 0), (116, 0), (270, 270), (155, 270)], (255, 210, 122, 39))
    d.ellipse((367, 120, 580, 370), (255, 167, 118, 54))
    return im.filter(ImageFilter.GaussianBlur(41)).resize(size)


def page_turn(im, day, t):
    from compose import label

    if t > 0.86:
        return
    w, h = im.size
    top = round(h * (1 - ease(t / 0.30)))
    page = Image.new("RGB", im.size, "#fff8e4")
    d = ImageDraw.Draw(page)
    d.rectangle((0, 0, w, 0.14 * h), "#df584b")
    for j in range(1, 13):
        x = w * j / 13
        d.rounded_rectangle(
            (x - 0.012 * w, 0.049 * h, x + 0.012 * w, 0.177 * h), 0.01 * w, "#765766"
        )
    label(d, w / 2, 0.54 * h, str(day), round(0.65 * h), "#334362")
    # The leading edge curls back to reveal the next day.
    if t > 0.4:
        fold = round(h * ease((t - 0.40) / 0.46))
        d.polygon([(0, h - fold), (w, h - fold), (w, h), (0, h)], "#e6bf97")
        top = -fold
        page = page.crop((0, 0, w, max(1, h - fold // 2)))
    im.paste(page, (0, top))


def picture(im, s, t, u, track):
    from compose import centre, digits, evening_phone, number, window_shade

    f = s.fx
    if im is None:
        return evening_phone(s, t, u)
    d = ImageDraw.Draw(im, "RGBA")
    w, h = im.size
    k = w / 1920
    if f == "clock":
        scale = w / (2.55 - 0.35 * ease(u))
        x, y = w * 0.5 + 0.15 * scale, h * 0.5
        angle = (9 + int(t + 0.97)) * pi / 30
        r = scale * 0.336
        d.line(
            (x, y, x + r * sin(angle), y - r * cos(angle)),
            "#c7373f",
            max(1, round(7 * k)),
        )
        d.ellipse((x - 11 * k, y - 11 * k, x + 11 * k, y + 11 * k), "#af3546")
    for i, (value, px, py, width) in enumerate(track["labels"]):
        x, y = w * px, h * py
        if value == 100:
            r = round(min(520, 2240 / width) * k)
            y = max(y, 0.24 * r + 26 * k)
            shade = window_shade().resize((round(r * 1.62), round(r * 0.92)))
            centre(im, shade, x, y)
            number(im, "100", x, y, r, 0 if f == "still" else t)
            continue
        height = round(min(161, 825 / width) * k)
        y = max(y, 0.68 * height + 22 * k)
        if f in ("cascade", "betrayed", "minus", "zeroes"):
            dt = t - s.sounds[i][0] if s.sounds else t + 0.48
            if dt >= 0:
                fall = ease(dt / 0.42)
                if fall >= 0.5:
                    value = {12: 3, 8: 0, 10: 2, 25: 19}.get(value, value)
                y += height * 0.43 * sin(pi * fall)
                cx = x + height * 1.18
                cy = y + height * (0.15 + 0.15 * sin(dt * 7))
                for a, color in [(1.22, "#faffff"), (1, "#237aff")]:
                    r = height * a
                    d.polygon(
                        [
                            (cx + r * dx, cy + r * dy)
                            for dx, dy in [
                                (-0.139, -0.46),
                                (0.139, -0.46),
                                (0.139, 0.03),
                                (0.36, 0.03),
                                (0, 0.49),
                                (-0.36, 0.03),
                                (-0.139, 0.03),
                            ]
                        ],
                        color,
                    )
        centre(im, digits(value, height), x, y)
    if f in ("relief", "different", "better", "bloom", "choose", "look"):
        im.paste(sunset(im.size), mask=sunset(im.size).getchannel("A"))
        for j in range(26):
            x = (0.157 + 0.69 * (j % 2) + 0.116 * sin(j * 45 + t * 0.41)) * w
            y = ((j * 0.357 - 0.043 * t) % 1.07) * h
            r = (0.003 + 0.032 * (j % 5 == 0)) * w
            d.ellipse(
                (x - r, y - r, x + r, y + r),
                (
                    255,
                    244,
                    189,
                    round((37 if j % 5 == 0 else 161) * (0.56 + 0.44 * sin(j + t * 2))),
                ),
            )
    if f == "red":
        x = 0.733 * w
        y = (0.25 + 0.18 * ease(t / 1.4)) * h
        r = 0.024 * w
        d.polygon([(x, y - r * 2), (x - r, y), (x + r, y)], "#77d9fe")
        d.ellipse((x - r, y - r * 0.48, x + r, y + r * 1.37), "#77d9fe")
        d.ellipse((x - 0.67 * r, y, x - 0.21 * r, y + 0.65 * r), "white")
    if f == "pout":
        for sg in (-1, 1):
            for j in range(3):
                x = w * (0.5 + sg * (0.284 + 0.014 * sin(t * 11)))
                y = h * (0.55 + 0.078 * j)
                d.line(
                    (x, y, x + w * sg * 0.053, y + h * (j - 1) * 0.05),
                    "#fff5ba",
                    max(2, round(11 * k)),
                )
    if f in PAGES:
        page_turn(im, PAGES[f], t)
    if f in ("lottery", "end"):
        fade = (
            1 - ease(t / 0.66)
            if f == "lottery"
            else ease((t - s.seconds + 1.18) / 1.08)
        )
        if fade:
            im = Image.blend(im, Image.new("RGB", im.size), fade)
    return im
