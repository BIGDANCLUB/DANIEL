"""Arrange the daylight renders with Japanese captions."""

from pathlib import Path
import sys

sys.path.insert(0, "../shrine")
from sheets import font
from PIL import Image, ImageDraw
import numpy as np

ink = "#233650"
red = "#a64a54"
gold = "#c29252"
labels = [
    "正面",
    "ななめ",
    "横",
    "後ろ",
    "ふつう",
    "笑顔",
    "あきれ顔",
    "びっくりして話す",
    "立つ",
    "手を重ねる",
    "小またで歩く",
    "おじぎ",
    "指をさす",
    "両手を口もとに",
    "腕を広げる",
    "巾着を持って歩く",
]
keys = ["stand", "fold", "walk", "bow", "point", "cover", "spread", "walk  +  bag"]


def panel(w, h, face):
    x, y = np.meshgrid(
        np.linspace(-1, 1, w, dtype="f"), np.linspace(-1, 1, h, dtype="f")
    )
    color = [231, 225, 218] if face else [207, 217, 221]
    light = 11 * (1 - x**2) - y * 6
    if not face:
        light -= 35 * np.exp(-3 * (x / 0.87) ** 2 - ((y - 0.923) / 0.015) ** 2)
    return Image.fromarray(
        (np.array(color) + light[..., None]).clip(0, 255).astype("uint8")
    )


def compose(poses):
    name = "poses" if poses else "sheet"
    margin, gap = 58, 16
    row_width = 3380 if poses else 3000
    width = row_width + margin * 2
    height = 165 + 1400 + (1375 if poses else 877) + margin
    page = Image.new("RGB", (width, height), "#faf8f3")
    d = ImageDraw.Draw(page)

    def title(x, y, text, size, c=ink, anchor="lm", serif=False):
        d.text(
            (x, y),
            text,
            anchor=anchor,
            fill=c,
            font=font(
                size, "Serif" if serif else "Sans", "Bold" if serif else "Medium"
            ),
        )

    title(margin, 78, "水無瀬　初詣", 68, serif=True)
    title(margin + 513, 83, "所作と歩行" if poses else "訪問着と表情", 38, red)
    title(width - margin, 83, "DM–024     /     MINASE     01", 32, anchor="rm")
    d.line((margin, 140, width - margin, 140), fill=ink, width=3)
    for row in range(2):
        face = not poses and row == 1
        h = 738 if face else 1260
        y = 165 + row * 1400
        x = margin
        widths = (
            [738] * 4 if not poses else [833] * 4 if not row else [842, 702, 1092, 696]
        )
        for j, w in enumerate(widths):
            i = j + row * 4 + 8 * poses
            bg = panel(w, h, face)
            with Image.open(f"work/view{i}.png") as im:
                if face:
                    frame = im.resize(bg.size, Image.Resampling.LANCZOS)
                else:
                    l, t, r, b = im.getbbox()
                    assert l > 0 and r < im.width and t > 0 and b < im.height, (
                        i,
                        l,
                        r,
                        t,
                        b,
                    )
                    frame = im.crop((l, 0, r, im.height))
                    frame = frame.resize(
                        (round(frame.width * h / frame.height), h),
                        Image.Resampling.LANCZOS,
                    )
                    assert frame.width < w - 6, (i, frame.width, w)
                bg.paste(frame, ((w - frame.width) // 2, 0), frame)
            if i == 4:
                bg.resize((512, 512), Image.Resampling.LANCZOS).save(
                    "work/minase_kimono.png"
                )
            page.paste(bg, (x, y))
            d.line((x, y + h, x + w - 1, y + h), fill=gold, width=3)
            title(x + 12, y + h + 54, labels[i], 38, serif=True)
            if poses:
                title(x + w - 12, y + h + 55, keys[i - 8], 26, red, "rm")
            x += w + gap
    page.save(Path("out") / (name + ".jpg"), quality=96, subsampling=0)
    print(name, page.size)


if __name__ == "__main__":
    compose(False)
    compose(True)
