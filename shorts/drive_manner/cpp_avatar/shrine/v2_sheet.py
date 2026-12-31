"""Compose the orthographic daylight turnarounds and acting reference."""

from PIL import Image, ImageDraw

from sheets import font, ink, panel, paper, red


def compose(poses=False):
    labels = (
        ["腕を上げる", "両手を広げる", "腰に手をあてる", "指をさす", "歩く", "正座"]
        if poses
        else ["正面", "ななめ", "横", "後ろ", "ふつう", "笑顔", "怒って話す"]
    )
    widths = [654, 864, 520, 636, 520, 724] if poses else [450] * 4 + [710] * 3
    title = "六つの姿勢" if poses else "装束と表情"
    margin = 60
    gap = 12
    w = sum(widths) + gap * (len(labels) - 1) + margin * 2
    page = Image.new("RGB", (w, 2290), paper)
    draw = ImageDraw.Draw(page)

    def text(x, y, t, size, style="Sans", color=ink, anchor="lm"):
        draw.text(
            (x, y),
            t,
            font=font(size, style, "Bold" if style == "Serif" else "Medium"),
            fill=color,
            anchor=anchor,
        )

    text(margin, 76, "巫女　" + title, 62, "Serif")
    text(w - margin, 82, "DM-023     /     VRM  2.0", 33, color=red, anchor="rm")
    draw.line((margin, 138, w - margin, 138), fill=ink, width=3)
    for row, letter in enumerate("ab"):
        y = 231 + row * 1018
        name = "miko_" + letter + "_v2"
        text(margin, y - 47, "巫女 " + letter.upper(), 44, "Serif", red)
        text(margin + 160, y - 45, "20代前半" if not row else "20代後半", 28)
        x = margin
        for c, (label, width) in enumerate(zip(labels, widths)):
            i = c + (7 if poses else 0)
            close = 4 <= i <= 6
            h = width if close else 920
            bg = panel(width, h, close)
            with Image.open(f"work/{name}{i}.png") as frame:
                im = frame.resize((width, h), Image.Resampling.LANCZOS)
                if not close:
                    l, t, r, b = im.getbbox()
                    assert l > 0 and t > 0 and r < width and b < h, (i, l, t, r, b)
            bg.paste(im, (0, 0), im)
            if i == 4:
                bg.resize((512, 512), Image.Resampling.LANCZOS).save(
                    "work/" + name + ".png"
                )
            page.paste(bg, (x, y))
            if close:
                draw.line((x, y + h, x + width, y + h), fill=red, width=4)
                text(x + width // 2, y + h + 80, label, 44, "Serif", ink, "mm")
            else:
                text(x + width - 22, y - 43, label, 32, color=ink, anchor="rm")
            x += width + gap
    page.save(
        "out/miko_v2_" + ("poses" if poses else "sheet") + ".jpg",
        quality=95,
        subsampling=0,
    )
    print(title, page.size)


if __name__ == "__main__":
    compose()
    compose(True)
