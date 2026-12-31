"""Lay out the actual three-vrm renders. All camera angles are in studio.mjs."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from model import actors

ink = "#213448"
paper = "#fbfaf5"
red = "#ae373b"


def font(size, style="Sans", weight="Medium"):
    return ImageFont.truetype(
        f"/usr/share/fonts/opentype/noto/Noto{style}CJK-{weight}.ttc", size
    )


def panel(w, h, close=False):
    x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
    u = 0.2 + 0.48 * y + 0.2 * x * x
    if close:
        u = 0.25 + 0.34 * y + 0.22 * x * x
    color = [222, 230, 234] if not close else [230, 226, 218]
    a = np.array(color)[None, None, :] + u[..., None] * 13
    if not close:
        shade = np.exp(-3.2 * (x / 0.83) ** 2 - ((y - 0.924) / 0.015) ** 2)
        a -= shade[..., None] * 27
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def save(mode):
    poses = mode == "poses"
    widths = [600, 850, 540, 704, 540, 680] if poses else [480] * 4 + [610] * 2
    labels = (
        ["腕を上げる", "両手を広げる", "腰に手をあてる", "指をさす", "歩く", "正座"]
        if poses
        else ["正面", "ななめ", "横", "後ろ", "ふつう", "怒り"]
    )
    title = "六つの姿勢" if poses else "装束と表情"
    gap = 10
    margin = 50
    start = margin + 126
    first = 204
    w = start + sum(widths) + gap * 5 + margin
    h = first + 3 * 920 + 2 * gap + 53
    page = Image.new("RGB", (w, h), paper)
    draw = ImageDraw.Draw(page)

    def label(x, y, t, f, c=ink, anchor="mm"):
        draw.text((x, y), t, font=f, fill=c, anchor=anchor)

    draw.rectangle((margin, 43, margin + 8, 104), fill=red)
    label(
        margin + 34,
        72,
        "神主と巫女　／　" + title,
        font(53, "Serif", "Bold"),
        anchor="lm",
    )
    label(
        w - margin,
        74,
        "DM-023    /    0" + ("2" if poses else "1") + "     VRM 1.0",
        font(32),
        anchor="rm",
    )
    draw.line((margin, 127, w - margin, 127), fill=ink, width=2)
    for row, (name, (_, jp)) in enumerate(actors.items()):
        top = first + row * (920 + gap)
        x = start
        if not poses and not row:
            label(start + 1960 + 615, 163, "表情", font(33))
        for i, width in enumerate(widths):
            close = not poses and i > 3
            height = 610 if close else 920
            k = i + 6 * poses
            im = Image.open(f"work/{name}{k}.png")
            b = im.getbbox()
            assert close or min(b[0], b[1], im.width - b[2], im.height - b[3]) > 1, (
                name,
                k,
                b,
                im.size,
            )
            im = im.resize((width, height), Image.Resampling.LANCZOS)
            back = panel(width, height, close)
            if not close:
                # Ground all figures on their lowest visible point.
                y = height - 36 - im.getbbox()[3]
                back.paste(im, (0, y), im)
            else:
                back.paste(im, (0, 0), im)
                if i == 4:
                    back.resize((512, 512), Image.Resampling.LANCZOS).save(
                        f"work/{name}.png"
                    )
            offset = (920 - height) // 2
            page.paste(back, (x, top + offset))
            if row == 0 and not close:
                label(x + width // 2, 163, labels[i], font(33))
            if close:
                label(
                    x + width // 2,
                    top + offset + height + 49,
                    labels[i] if i == 4 else "怒り ＋ 発話",
                    font(27),
                    ink if i == 4 else red,
                )
            x += width + gap
        draw.rectangle(
            (margin, top, margin + 116, top + 919),
            fill=ink if not row else ("#9f323a" if row == 1 else "#812a37"),
        )
        for k, ch in enumerate(jp):
            label(margin + 58, top + 405 + 54 * k, ch, font(44, "Serif", "Bold"), paper)
        label(margin + 58, top + 60, "0" + str(row + 1), font(28), paper)
    page.save("out/" + mode + ".jpg", quality=95, subsampling=0)
    print(mode, page.size)


def faces():
    size, gap, margin = 820, 12, 50
    group = 3 * size + 2 * gap
    start, top = 192, 307
    w, h = start + group * 2 + 42 + margin, top + group + margin
    page = Image.new("RGB", (w, h), paper)
    draw = ImageDraw.Draw(page)
    draw.rectangle((margin, 43, margin + 8, 104), fill=red)
    draw.text(
        (margin + 34, 72),
        "巫女の表情",
        font=font(53, "Serif", "Bold"),
        fill=ink,
        anchor="lm",
    )
    draw.text(
        (w - margin, 74),
        "DM-023    /    03     VRM 1.0",
        font=font(32),
        fill=ink,
        anchor="rm",
    )
    draw.line((margin, 127, w - margin, 127), fill=ink, width=2)
    background = panel(size, size, True)
    for row, label in enumerate(["ふつう", "笑顔", "怒って話す"]):
        y = top + row * (size + gap)
        draw.rectangle(
            (margin, y, start - gap, y + size - 1), fill=red if row == 2 else ink
        )
        for k, ch in enumerate(label):
            draw.text(
                (
                    (margin + start - gap) // 2,
                    y + size // 2 + 54 * k - 27 * (len(label) - 1),
                ),
                ch,
                font=font(44, "Serif", "Bold"),
                fill=paper,
                anchor="mm",
            )
    for j, name in enumerate(["miko_a", "miko_b"]):
        left = start + j * (group + 42)
        draw.text(
            (left + group // 2, 184),
            actors[name][1],
            font=font(48, "Serif", "Bold"),
            fill=red,
            anchor="mm",
        )
        draw.line((left, 225, left + group, 225), fill=red, width=3)
        for col, label in enumerate(["正面", "ななめ", "横"]):
            x = left + col * (size + gap)
            draw.text((x + size // 2, 263), label, font=font(35), fill=ink, anchor="mm")
            for row in range(3):
                with Image.open(f"work/{name}face{3 * row + col}.png") as frame:
                    assert frame.getbbox()[1] > 0
                    im = frame.resize((size, size), Image.Resampling.LANCZOS)
                tile = background.copy()
                tile.paste(im, (0, 0), im)
                page.paste(tile, (x, top + row * (size + gap)))
    page.save("out/miko_faces.jpg", quality=95, subsampling=0)
    print("miko_faces", page.size)


if __name__ == "__main__":
    save("sheet")
    save("poses")
    faces()
