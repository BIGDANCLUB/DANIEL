"""第5章の好感度。3D の頭、口、涙の位置から画面上の演出を決める。"""

from functools import lru_cache
from math import cos, hypot, pi, sin, tau

from PIL import Image, ImageDraw, ImageFilter

from committee_fx import sunset
from parts import BOY, GIRL, ease
from parts.p05 import HALL, D, K, T


@lru_cache(maxsize=4)
def halo(color):
    glow = Image.new("RGBA", (300, 180), color)
    mask = Image.new("L", glow.size)
    ImageDraw.Draw(mask).ellipse((51, 51, 249, 129), glow.getpixel((0, 0))[3])
    glow.putalpha(mask.filter(ImageFilter.GaussianBlur(21)))
    return glow


def shine(im, x, y, r, color):
    from compose import centre

    centre(im, halo(color).resize((max(1, round(r)), max(1, round(0.6 * r)))), x, y)


def arrow(d, start, end, w, color):
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    length = hypot(dx, dy)
    if length < 1:
        return
    dx, dy = dx / length, dy / length

    def pt(l, h):
        return x + dx * l - dy * h, y + dy * l + dx * h

    for border, c in ((1.44, "#fffdec"), (1, color)):
        a = w * border
        b = length - 3.4 * a
        d.line([start, pt(b + 1, 0)], c, max(1, round(2 * a)))
        d.polygon(
            [pt(b, -2.7 * a), pt(length + 2 * (border - 1) * w, 0), pt(b, 2.7 * a)], c
        )


def flash(im, t, c):
    if not 0 <= t < 0.79:
        return
    w, h = im.size
    d = ImageDraw.Draw(im, "RGBA")
    amp = 1 - ease((t - 0.15) / 0.63)
    d.rectangle((0, 0, w, h), (*c, round(61 * amp)))
    for j in range(63):
        a = tau * j / 63
        q = 0.52 - 0.14 * amp + 0.10 * sin(j * 7 + t * 11)
        d.polygon(
            [
                (w * (0.5 + r * cos(a + b)), h * (0.5 + r * sin(a + b)))
                for r, b in ((q, 0), (0.88, 0.024), (0.88, -0.024))
            ],
            (255, 245, 217, round(208 * amp)),
        )


def negative(im, f, t, top):
    from compose import label

    w = im.width
    x, y = top
    start = f in ("minus50", "lost")
    dt = t - (0.62 if f == "minus50" else 1.1)
    if f == "minus50" and dt < 0:
        return
    if start:
        flash(im, dt, (255, 20, 42))
    r = 0.155 if f == "minus50" else 0.121 if f in ("below", "lost") else 0.096
    if start and 0 <= dt < 0.36:
        r *= 1 + 0.24 * sin(pi * dt / 0.36)
        x += w * 0.008 * sin(dt * 77)
    size = round(w * r)
    y = max(0.59 * size, y)
    value = "−80" if f == "eighty" or (f == "lost" and dt >= 0) else "−50"
    shine(im, x, y, 3.7 * size, "#ff2421")
    d = ImageDraw.Draw(im)
    for dy, color, b, edge in [
        (0.065, "#86202c", 0.078, "#842235"),
        (0, "#ff2836", 0.05, "#fff4df"),
    ]:
        label(d, x, y + size * dy, value, size, color, max(1, round(b * size)), edge)


def gold(im, t, top, f, u):
    from compose import number

    w = im.width
    x, y = top
    power = ease(u) if f == "constant" else 1 if f == "larger" else 0
    size = round(
        w
        * (
            0.255 + 0.017 * power
            if f in ("constant", "larger")
            else 0.135
            if f == "plunge"
            else 0.177
        )
    )
    y = max(0.293 * size, y)
    if f == "plunge":
        y = 0.137 * im.height
    shine(im, x, y, size * 1.61, "#a55637")
    if power:
        shine(
            im, x, y, size * (1.55 + 0.36 * power), (255, 209, 54, round(192 * power))
        )
    number(im, "100", x, y, size, t)


def crowd(im, s, t, point):
    from compose import centre, digits

    d = ImageDraw.Draw(im, "RGBA")
    w, h = im.size
    up = s.fx == "soar"
    dt = t - s.sounds[0][0]
    k = ease(dt / 0.68)
    color = "#ff7535" if up else "#237aff"
    # 同じ四人、同じ順、同じ移動量。第4章の男子の 3 と 0 も引き継ぐ。
    for i, (name, before, after) in enumerate(
        [
            ("女子A", 6 if up else 62, 44 if up else 40),
            ("男子A", 3 if up else 58, 40 if up else 31),
            ("女子B", 5 if up else 71, 48 if up else 42),
            ("mate2", 0 if up else 49, 35 if up else 18),
        ]
    ):
        side = 1 if i < 2 else -1
        outer = i in (0, 3)
        x, _ = point(name)
        y = (0.167 if outer else 0.344) * h
        dest = (
            w * (0.5 - side * (0.09 if outer else 0.079)),
            0.252 * h if outer else y,
        )
        bend = (w * (0.5 - side * 0.166), y) if outer else (x, y)
        if outer:
            d.line([(x, y), bend], "#fffdec", max(1, round(w * 0.0144)))
            d.line([(x, y), bend], color, max(1, round(w * 0.01)))
        arrow(d, bend, dest, w * 0.005, color)
        cy = y - w * (0.049 + 0.009 * sin(pi * k) * (1 if up else -1))
        ht = round(0.041 * w)
        centre(im, digits(after if k >= 0.5 else before, ht), x, cy)
        if dt >= 0:
            dx = x + side * 0.061 * w
            dy = 0.023 * w * (-1 if up else 1)
            arrow(d, (dx, cy - dy), (dx, cy + dy), 0.0052 * w, color)


def photo(im):
    from compose import label

    w, h = im.size
    scale = w / 1920
    frame = im.filter(ImageFilter.GaussianBlur(round(48 * scale))).point(
        lambda x: x * 0.58
    )
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle(
        (0.049 * w, 0.028 * h, 0.951 * w, 0.971 * h),
        0.049 * w,
        "#17162b",
        "#8085a3",
        round(8 * scale),
    )
    d.rounded_rectangle(
        (0.057 * w, 0.041 * h, 0.943 * w, 0.959 * h), 0.044 * w, "#302c46"
    )
    frame.paste(
        im.resize((round(0.814 * w), round(0.888 * h)), Image.Resampling.LANCZOS),
        (round(0.093 * w), round(0.055 * h)),
    )
    d.rounded_rectangle(
        (0.11 * w, 0.099 * h, 0.328 * w, 0.227 * h), 0.019 * w, "#252633"
    )
    label(d, 0.219 * w, 0.162 * h, "2週間前", round(0.042 * w), "#fff7eb")
    d.ellipse((0.071 * w, 0.489 * h, 0.083 * w, 0.511 * h), "#161627")
    return frame


def picture(im, s, t, u, track):
    from compose import centre, digits, label, star

    f = s.fx
    marks = track["marks"]
    w, h = im.size
    d = ImageDraw.Draw(im, "RGBA")

    def point(name, where="top"):
        x, y = marks[name][where]
        return x * w, y * h

    if f == "photo":
        return photo(im)
    if s.place == HALL:
        glow = sunset(im.size)
        im.paste(glow, mask=glow.getchannel("A"))
        for j in range(32):
            x = (0.133 + 0.725 * (j % 2) + 0.124 * cos(j * 7 + 0.32 * t)) * w
            y = ((j * 0.361 - 0.034 * t) % 1.08) * h
            r = w * (0.0023 if j % 4 else 0.014 + 0.012 * sin(j * 6))
            d.ellipse(
                (x - r, y - r, x + r, y + r),
                (
                    255,
                    247,
                    190,
                    round((0.65 + 0.32 * sin(2 * t + j)) * (55 if j % 4 == 0 else 209)),
                ),
            )
        if f in ("tears", "thanks", "constant", "larger"):
            x, y = point(GIRL, "eye")
            r = (
                w
                / track["width"]
                * (0.021 + 0.051 * (0.5 + 0.5 * cos(4.2 * (t - 0.74))) ** 3)
            )
            shine(im, x, y, 5 * r, "#fff5a8")
            star(d, x, y, r, "white")
    if (
        K in marks
        and (f != "slide" or t > 0.44)
        and f
        not in (
            "whisper",
            "understand",
            "leaves",
            "smiling",
            "truth",
            "tsk",
            "lost",
            "eighty",
            "assembly",
        )
    ):
        x, y = point(K, "face")
        k = w / track["width"]
        fade = 1 - ease((t - 0.42) / 0.85) if f == "crack" else 1
        for j in range(18):
            q = (j * 0.461 - 0.12 * t) % 1
            px = x + (-1 if j % 2 else 1) * k * (
                0.91 + 0.48 * sin(j * 17 + t * 0.52) ** 2
            )
            py = y + k * (q * 2.61 - 1.45)
            r = k * (0.046 + 0.104 * (0.5 + 0.5 * sin(t * 5 + j * 4)) ** 3) * fade
            if any(
                hypot(px - point(name, "face")[0], py - point(name, "face")[1])
                < 0.72 * k
                for name in marks
                if name != K
            ):
                continue
            if r > 1:
                star(d, px, py, r * 1.51, "#ffca49")
                star(d, px, py, r, "#fffdf3")
        if f in ("pretty", "greet", "compare", "only", "stolen"):
            x, y = point(K, "mouth")
            r = 0.081 * k * max(0, cos(t * 4)) ** 7
            if r > 1:
                shine(im, x, y, 4 * r, "#ffdd6d")
                star(d, x, y, r, "white")
    if f in ("minus50", "below", "ten", "lost", "eighty"):
        negative(im, f, t, point(K))
    if f in ("three", "only", "compare"):
        x = point(K, "face")[0] + 0.113 * w
        end = point(GIRL, "face")[0] - 0.113 * w
        y = 0.565 * h
        k = ease(t / 0.67) if f == "three" else 1
        if k > 0.15:
            arrow(d, (x, y), (x + (end - x) * k, y), w * 0.009, "#06b8dd")
        if k > 0.75:
            centre(im, digits(3, round(w * 0.066)), 0.5 * w, 0.411 * h)
    if f in ("plunge", "soar"):
        crowd(im, s, t, point)
    if f in ("bond", "hall"):
        x, y = point(GIRL)
        y = max(0.112 * h, y)
        dest, _ = point(BOY)
        arrow(
            d,
            (x - 0.1 * w, y),
            (dest + 0.044 * w, y + 0.059 * h),
            0.006 * w,
            "#f4a015",
        )
    if f in (
        "popular",
        "three",
        "only",
        "compare",
        "plunge",
        "bond",
        "hall",
        "constant",
        "larger",
    ):
        gold(im, t, point(GIRL), f, u)
    if f in ("dash", "bread5", "askname"):
        old, new, who = (15, 45, T) if f == "askname" else (19, 60, D)
        k = 1 if f == "bread5" else ease((t - s.sounds[0][0]) / 0.56)
        x, y = point(who)
        y = max(0.111 * h, y) - 0.015 * h * sin(pi * k)
        centre(im, digits(new if k > 0.5 else old, round(0.081 * w)), x, y)
        if k > 0 and f != "bread5":
            arrow(
                d,
                (x + 0.099 * w, y + 0.034 * w),
                (x + 0.099 * w, y - 0.034 * w),
                w * 0.008,
                "#ff762c",
            )
    if f in ("assembly", "broken", "hall"):
        word = {"assembly": "翌日　体育館", "broken": "翌朝　体育館", "hall": "放課後"}[
            f
        ]
        if u < 0.79:
            d.rounded_rectangle(
                (0.024 * w, 0.042 * h, 0.244 * w, 0.151 * h),
                0.012 * w,
                (37, 29, 60, 196),
            )
            label(d, 0.134 * w, 0.095 * h, word, round(0.032 * w), "#fff4cc")
    if f in ("stars", "stolen"):
        for j in range(41):
            x = (0.5 + 0.034 * (j % 7)) if j % 2 else (-0.5 + 0.033 * (j % 7))
            r = w * (0.004 + 0.011 * (0.5 + 0.5 * sin(j + t * 3)) ** 4)
            star(
                d,
                (0.398 + x if x > 0 else 0.55 + x) * w,
                h * ((j * 0.318 - 0.059 * t) % 1),
                r,
                "#ffe68c",
            )
    if f in ("shout", "turnall"):
        dt = t - (0.43 if f == "shout" else s.sounds[0][0])
        flash(im, dt, (255, 242, 172))
        if 0 < dt < 0.38:
            k = round(w * 0.008 * sin(63 * dt) * (1 - dt / 0.38))
            im = im.resize(
                im.size, box=(w * 0.012 + k, h * 0.012, w * 0.988 + k, h * 0.988)
            )
    if f == "panic5":
        for j in range(3):
            x, y = (0.23 + 0.032 * j) * w, (0.35 + 0.106 * j + 0.03 * cos(12 * t)) * h
            r = 0.011 * w
            d.ellipse(
                (x - r, y - r, x + r, y + r),
                "#75d8ff",
                "white",
                max(1, round(w * 0.002)),
            )
    if f == "ability":
        d.rounded_rectangle(
            (0.036 * w, 0.224 * h, 0.322 * w, 0.55 * h),
            0.019 * w,
            (33, 36, 77, 226),
            "#73dcfc",
            round(0.003 * w),
        )
        label(d, 0.178 * w, 0.313 * h, "好感度", round(0.04 * w), "#c3faff")
        label(d, 0.178 * w, 0.443 * h, "人  →  人", round(0.05 * w), "white")
    if f in ("paint5", "larger"):
        fade = (
            1 - ease(t / 0.65) if f == "paint5" else ease((t - s.seconds + 1.02) / 0.97)
        )
        if fade:
            im = Image.blend(im, Image.new("RGB", im.size), fade)
    return im
