"""手もとの光、記憶のソフトフォーカスと現在の数字。"""

from functools import lru_cache
from math import cos, sin

from PIL import Image, ImageDraw, ImageFilter

from committee_fx import sunset
from compose import label, number, star
from festival_fx import shine
from parts import GIRL, NIGHT, ease
from parts.p06 import FAIR, ROOM


@lru_cache
def vignette(size):
    mask = Image.new("L", (480, 270), 203)
    ImageDraw.Draw(mask).ellipse((2, 0, 478, 270), 0)
    return mask.filter(ImageFilter.GaussianBlur(39)).resize(size)


def mother(im, t):
    w, h = im.size
    layer = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(layer)

    def p(x, y):
        return round(w * (0.53 + 0.82 * x)), round(h * (0.442 + 0.82 * y))

    d.ellipse((p(-0.032, -0.12), p(0.032, 0.011)), "#492a40")
    d.ellipse((p(-0.024, -0.083), p(0.024, -0.005)), "#f3c3a3")
    d.polygon([p(-0.035, 0), p(0.035, 0), p(0.058, 0.365), p(-0.058, 0.365)], "#8eb0c6")
    d.rectangle((p(-0.038, 0.117), p(0.038, 0.17)), "#f3af85")
    d.line([p(-0.027, 0.028), p(-0.059, 0.19)], "#859aba", round(w * 0.034))
    d.line([p(0.022, 0.047), p(0.072, -0.015)], "#8eb0c6", round(w * 0.042))
    d.line(
        [p(0.072, -0.015), p(0.077 + 0.021 * sin(11 * t), -0.137)],
        "#f1b69e",
        round(w * 0.018),
    )
    d.ellipse((p(-0.022, -0.16), p(0.018, -0.091)), "#442538")
    d.line([p(-0.021, 0.001), p(0.013, 0.112)], "#f3eee1", round(0.006 * w))
    d.line([p(0.023, 0.001), p(-0.018, 0.112)], "#f3eee1", round(0.006 * w))
    for j in (-1, 1):
        d.ellipse((p(j * 0.023 - 0.016, 0.354), p(j * 0.023 + 0.016, 0.38)), "#432738")
    for i in range(9):
        x = (0.094 + i * 0.098) * w
        if 0.431 * w < x < 0.621 * w:
            continue
        y = (0.687 + 0.082 * sin(7 * i)) * h
        d.ellipse((x - 0.037 * w, y - 0.06 * h, x + 0.037 * w, y + 0.06 * h), "#392942")
        d.rounded_rectangle(
            (x - 0.056 * w, y + 0.037 * h, x + 0.056 * w, h * 1.12),
            0.045 * w,
            "#392942",
        )
    layer = layer.filter(ImageFilter.GaussianBlur(w * 0.0046))
    im.paste(layer, mask=layer.getchannel("A"))


def picture(im, s, t, u, track, show_score=True):
    w, h = im.size
    f = s.fx
    if s.place == FAIR:
        if f == "mother":
            mother(im, t)
        if f == "crowd6":
            d = ImageDraw.Draw(im, "RGBA")
            for j in range(6):
                x = w * ((0.41 * j + 0.32 * t * (-1) ** j) % 1.32 - 0.16)
                for k in (-1, 1):
                    end = x + w * (0.036 + k * 0.04 * sin(6 * t + j))
                    y = h * (0.73 + 0.04 * sin(j) - 0.05 * k * cos(6 * t + j))
                    color = ("#2b2548", "#52354d", "#3d3353")[j % 3]
                    d.line((x + k * 0.044 * w, 0, end, y), color, round(w * 0.073))
                    d.ellipse(
                        (end - w * 0.05, y - h * 0.065, end + w * 0.079, y + h * 0.032),
                        color,
                    )
        if f == "lanterns" and 0.33 < t < s.seconds - 0.32:
            label(
                ImageDraw.Draw(im),
                0.5 * w,
                0.714 * h,
                "10年前",
                round(w * 0.067),
                "#fff6cb",
                round(w * 0.005),
                "#422c48",
            )
    elif s.place == NIGHT:
        glow = ease((t - 0.62) / 0.14) if f == "trial" else 1 - ease((t - 0.16) / 1.2)
        x, y = track["screen"]
        a = w / track["width"]
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle(
            (
                w * x - 0.179 * a,
                h * y - 0.064 * a,
                w * x + 0.179 * a,
                h * y + 0.064 * a,
            ),
            0.009 * a,
            (156, 222, 255, round(251 * glow)),
        )
        shine(im, x * w, y * h, a * 2, (76, 175, 255, round(142 * glow)))
        if f == "asleep":
            im = Image.blend(im, Image.new("RGB", im.size), ease((u - 0.48) / 0.49))
    elif s.place == ROOM:
        if f in ("mirror", "practice"):
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            d = ImageDraw.Draw(im, "RGBA")
            for i, col in enumerate(["#7c4547", "#ffd49d", "#994c51"]):
                x, y = w * (0.134 + i * 0.014), h * (0.011 + i * 0.018)
                d.rounded_rectangle(
                    (x, y, w - x, h - y), 0.065 * w, outline=col, width=round(0.015 * w)
                )
            for x in (0.194, 0.233, 0.78):
                d.line(
                    (x * w, 0.16 * h, (x - 0.083) * w, 0.58 * h),
                    (255, 253, 235, 88),
                    round(0.012 * w),
                )
    else:
        if f not in ("ticks", "floor", "pickup"):
            light = sunset(im.size)
            im.paste(light, mask=light)
        if f in (
            "treasure",
            "wide6",
            "reason",
            "numbers",
            "lonely",
            "wholeyear",
            "together",
            "cool",
        ):
            d = ImageDraw.Draw(im, "RGBA")
            for j in range(34):
                x = (0.131 * j + 0.012 * sin(j * 16 + t)) % 1
                y = (0.39 * j - 0.026 * t) % 1
                if 0.25 < x < 0.76:
                    continue
                r = w * (0.005 + 0.019 * (0.5 + 0.5 * sin(321 * j)))
                d.ellipse(
                    (w * x - r, h * y - r, w * x + r, h * y + r),
                    (255, 251, 198, round(36 + 24 * cos(17 * j + 2 * t))),
                )
            shine(im, 0.24 * w, 0.11 * h, 0.87 * w, (255, 222, 138, 119))
        if show_score and GIRL in track["marks"] and f != "lift":
            large = f in ("together", "reason", "numbers")
            # Keep a single anchor throughout each push-in, even on the blink.
            if f in ("together", "numbers", "tidy"):
                x, y = 0.617, 0.118
                size = w * (0.15 if large else 0.134)
            elif len(track["marks"]) > 1:
                x, y = 0.886, 0.117
                size = w * 0.14
            else:
                x, y = 0.122, 0.126
                size = w * (0.116 if f in ("heart6", "lonely") else 0.133)
            if large:
                shine(im, x * w, y * h, size * 1.69, (255, 191, 66, 177))
            number(im, "100", x * w, y * h, size, t)
    if s.place in (ROOM, FAIR):
        blur = im.filter(ImageFilter.GaussianBlur(w * 0.0037))
        im.paste(blur, mask=vignette(im.size))
    if "key" in track:
        x, y = track["key"]
        power = ease(u * 1.6) if f == "sunstar" else 0.5 + 0.5 * sin(4 * t)
        r = w / track["width"]
        shine(
            im,
            x * w,
            y * h,
            r * (0.37 + 0.31 * power),
            (255, 205, 68, round(41 + 62 * power)),
        )
        star(
            ImageDraw.Draw(im),
            w * x + 0.04 * r,
            h * y - 0.063 * r,
            r * (0.023 + 0.048 * power),
            "#ffffe3",
        )
        if f == "sunstar":
            shine(
                im,
                x * w,
                y * h,
                w * (0.264 + 1.74 * power),
                (255, 244, 162, round(224 * power)),
            )
    if f in ("sunstar", "goodbye", "lanterns", "return6"):
        opacity = (
            ease((u - 0.55) / 0.42)
            if f in ("sunstar", "goodbye")
            else 1 - ease(u / 0.29)
        )
        im = Image.blend(im, Image.new("RGB", im.size, "#fff9df"), opacity)
    return im
