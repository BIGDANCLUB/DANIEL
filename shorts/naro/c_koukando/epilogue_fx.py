"""第8章。空と光だけを画面に重ね、瞳に返る光は顔のUV側で描く。"""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw, ImageFilter

from compose import HD, SMALL, gradient, label, star
from parts import ease


@lru_cache(maxsize=2)
def clouds(size):
    w, h = size
    im = gradient((w * 2, h), (48, 156, 233), (208, 247, 255)).copy()
    rng = Random(74)
    for x, y, r in (
        (0.23, 0.25, 0.09),
        (0.55, 0.19, 0.056),
        (0.98, 0.31, 0.08),
        (1.39, 0.14, 0.05),
        (0.38, 0.71, 0.15),
        (1.15, 0.78, 0.166),
        (1.77, 0.37, 0.16),
    ):
        d = ImageDraw.Draw(im, "RGBA")
        for j in range(21):
            a = rng.uniform(-1.6, 1.6)
            b = r * rng.uniform(0.28, 0.57) * (1 - 0.36 * abs(a))
            l = (x + a * r) * w
            top = y * h - b * w * (1 - 0.49 * abs(a))
            d.ellipse(
                (l - b * w, top - b * w, l + b * w, top + b * w), (245, 253, 255, 182)
            )
        d.ellipse(
            (
                (x - 2 * r) * w,
                y * h - 0.18 * r * w,
                (x + 2 * r) * w,
                y * h + 0.08 * r * w,
            ),
            "#e7faff",
        )
    return im.filter(ImageFilter.GaussianBlur(0.004 * w))


def blue(size, drift, shift):
    w, h = size
    left = drift * w
    top = (0.14 - min(1, shift) * 0.14) * h
    return clouds(size).resize(
        size, Image.Resampling.BICUBIC, box=(left, top, left + 0.85 * w, top + 0.85 * h)
    )


def freeze(im, t):
    w, h = im.size
    strength = ease((t - 0.22) * 10) * (1 - ease((t - 1.71) * 1.36))
    if not strength:
        return im
    cold = (
        im.convert("L")
        .convert("RGB")
        .point(
            [round(a + (255 - a) * i / 255) for a in (53, 134, 200) for i in range(256)]
        )
    )
    im = Image.blend(im, cold, 0.87 * strength)
    d = ImageDraw.Draw(im, "RGBA")
    rng = Random(4)
    for x, y, dx, dy in (
        (0, 0, 0.29, 0.31),
        (1, 0, -0.32, 0.23),
        (0.48, 0, -0.07, 0.27),
        (0.04, 1, 0.33, -0.28),
        (0.94, 1, -0.23, -0.18),
        (1, 0.52, -0.14, 0.03),
    ):
        for i in range(12):
            nx = x + dx / 12 + rng.uniform(-0.017, 0.017)
            ny = y + dy / 12 + rng.uniform(-0.029, 0.029)
            if i < 42 * (t - 0.22):
                color = (236, 255, 255, round(strength * 249))
                d.line(
                    (x * w, y * h, nx * w, ny * h),
                    color,
                    max(1, round(w * (13 - i) / 4800)),
                )
                if i % 3 == 1:
                    d.line(
                        (x * w, y * h, (x + dy * 0.16) * w, (y - dx * 0.24) * h),
                        color,
                        max(1, w // 912),
                    )
            x, y = nx, ny
    return im


def surprise_lines(im, f, t):
    age = t - (0.36 if f == "when" else 0)
    k = ease(age * 8) * (1 - ease((age - 0.37) * 3))
    if not k:
        return
    w, h = im.size
    d = ImageDraw.Draw(im)
    tips = {
        "eh": [(0.53, 0.33, 1)],
        "snow": [(0.15, 0.37, -1), (0.86, 0.32, 1)],
        "when": [(0.43, 0.35, -1)],
    }
    for x, y, side in tips[f]:
        r = w * k * (0.068 if f == "snow" else 0.091)
        for i in (-1, 0, 1):
            a = 0.51 + 0.51 * i
            dx, dy = side * cos(a), -sin(a)
            l = r * (1.35 - 0.34 * abs(i))
            end = [
                (x * w + l * dx + j * dy * 0.12 * r, y * h + l * dy - j * dx * 0.12 * r)
                for j in (-1, 1)
            ]
            d.polygon(
                [(x * w + 0.34 * r * dx, y * h + 0.34 * r * dy), *end],
                "#ffd241",
                "#fffdf3",
                max(1, round(r * 0.035)),
            )


def landing(im, t, impact):
    age = (t - 1) / 0.46
    if not 0 <= age < 1:
        return im
    w, h = im.size
    x, y = impact
    dust = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(dust)
    for side in (-1, 1):
        for i in range(7):
            u = (0.060 + 0.012 * i) * (0.55 + 1.45 * age**0.5)
            cx = w * (x + side * u)
            cy = h * (y + 0.01 - age * (0.11 + 0.10 * sin(4 * i + side)))
            r = w * (0.016 - 0.002 * i) * (1.1 - 0.5 * age)
            d.ellipse(
                (cx - r, cy - 0.7 * r, cx + r, cy + 0.7 * r),
                (255, 243, 209, round(187 * (1 - ease(age)))),
            )
    dust = dust.filter(ImageFilter.GaussianBlur(w * 0.0016))
    im.paste(dust, mask=dust)
    # 衝撃の数コマだけ、画面の端が出ない範囲で上下に振る。
    pad = h * 0.014 * (1 - ease(age * 1.65))
    if pad:
        dy = pad * cos(age * 27)
        im = im.resize(
            im.size,
            Image.Resampling.BICUBIC,
            box=(pad * w / h, pad + dy, w - pad * w / h, h - pad + dy),
        )
    return im


def glints(im, t, k):
    w, h = im.size
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(49):
        x = (0.618 * i + 0.012 * sin(i + 2 * t)) % 1
        y = (0.376 * i + t * (0.07 + 0.026 * sin(i))) % 1
        if 0.31 < x < 0.69 and 0.24 < y < 0.89:
            continue
        r = w * (0.002 + 0.004 * (0.5 + 0.5 * cos(i * 13 + 4 * t)))
        color = (255, 247, 154, round(225 * k * (0.65 + 0.35 * sin(i + 3 * t))))
        if i % 3:
            d.ellipse(
                (x * w - r / 2, y * h - r / 2, x * w + r / 2, y * h + r / 2), color
            )
        else:
            star(d, x * w, y * h, 2 * r, color)


@lru_cache(maxsize=2)
def rays(size):
    layer = Image.new("RGBA", (480, 270))
    d = ImageDraw.Draw(layer)
    for x, y, span in ((195, 0, 131), (262, 186, 43), (350, 386, 179), (433, 565, 64)):
        d.polygon(
            [(x, 0), (x + span * 0.32, 0), (y + span, 270), (y, 270)],
            (255, 227, 117, 48),
        )
    for y in range(108):
        d.line((0, y, 480, y), (255, 222, 113, round(106 * (1 - y / 108) ** 2)))
    return layer.filter(ImageFilter.GaussianBlur(11)).resize(size)


@lru_cache(maxsize=2)
def title(size):
    w, h = size
    layer = Image.new("RGBA", size)
    label(
        ImageDraw.Draw(layer),
        w * 0.508,
        h * 0.465,
        "つづく？",
        round(w * 0.144),
        "#ffbb31",
        w // 71,
        "#ffcf4c",
    )
    glow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(w * 0.014))
    layer = Image.new("RGBA", size, "#ffee96")
    layer.putalpha(glow)
    label(
        ImageDraw.Draw(layer),
        w * 0.508,
        h * 0.465,
        "つづく？",
        round(w * 0.144),
        "#fffdec",
        w // 228,
        "#eea12a",
    )
    return layer


def picture(im, s, t, u, track, preview):
    f = s.fx
    if f == "ice":
        return freeze(im, t)
    if f in ("eh", "snow", "when"):
        surprise_lines(im, f, t)
    if f == "tumble" and "impact" in track:
        return landing(im, t, track["impact"])
    if f == "continue":
        size = SMALL if preview else HD
        im = blue(size, 0.33 + 0.03 * u, 1)
        glints(im, t, 1)
        lettering = title(size)
        layer = im.copy()
        layer.paste(lettering, mask=lettering)
        im = Image.blend(im, layer, ease(u * 5))
        return Image.blend(im, Image.new("RGB", size, "white"), ease((u - 0.79) * 5))
    w, h = im.size
    if f == "ring":
        im = Image.blend(Image.new("RGB", im.size, "white"), im, ease(t * 3))
        return Image.blend(im, Image.new("RGB", im.size), ease((u - 0.64) / 0.35))
    if f == "download":
        from compose import centre, heart

        progress = ease((t - s.cue("ping")) / 0.28)
        if progress:
            screen = Image.new("RGBA", (360, 360))
            d = ImageDraw.Draw(screen)
            heart(d, 180, 149, 78)
            label(d, 180, 276, "スキメーター", 39, "#4b4061")
            side = max(2, round(w * 0.178 * progress / (1 - 0.067 * ease(u))))
            sprite = screen.rotate(
                10 + 3 * sin(33 * t) * max(0, 1 - t), Image.Resampling.BICUBIC
            )
            centre(
                im, sprite.resize((side, side), Image.Resampling.LANCZOS), w / 2, h / 2
            )
        k = max(0, 1 - abs(t - 0.33) * 6)
        im = Image.blend(im, Image.new("RGB", im.size, "#ddffff"), 0.59 * k)
    if f in ("huh", "above", "scarlet", "hide", "peek", "secret", "howmany", "another"):
        k = ease(t * 2.3) if f == "huh" else 1 - ease(u * 2) if f == "another" else 1
        beam = rays(im.size)
        layer = im.copy()
        layer.paste(beam, mask=beam)
        im = Image.blend(im, layer, k)
        if track.get("held"):
            t = 2.65
        glints(im, t, k)
    if f in ("scarlet", "cough"):
        d = ImageDraw.Draw(im, "RGBA")
        for j in (-1, 1):
            for i in range(7):
                a = (t - 0.3 - 0.089 * i) * 1.3
                if 0 < a < 1:
                    x = (0.5 + j * (0.17 + 0.091 * a + 0.013 * sin(i))) * w
                    y = (0.56 - 0.45 * a) * h
                    r = (0.009 + 0.018 * a) * w
                    d.ellipse(
                        (x - r, y - r, x + r, y + r),
                        (255, 255, 255, round(230 * sin(pi * a))),
                    )
    return im
