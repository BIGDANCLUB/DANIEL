"""DM-001 title and subtitle typography."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ART = Path(".work/art")
SLOTS = json.loads((Path("captions.json")).read_text())
WHITE = "#ffffff"
GOLD = "#ffda16"


def bake():
    ART.mkdir(parents=True, exist_ok=True)
    bold = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
    rounded = str(ROOT.parent / "fonts/MPLUSRounded1c-ExtraBold.ttf")

    def line(pic, text, highlight, center, size, title=False):
        font = ImageFont.truetype(bold if title else rounded, size * 3)
        # Draw at twice master resolution, then compress only when necessary.
        border = 0 if title else 21
        thick = 0 if title else 3
        x0, y0, x1, y1 = font.getbbox(text)
        pad = border + thick + 4
        mask = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad))
        d = ImageDraw.Draw(mask)
        xy = (pad - x0, pad - y0)
        if border:
            d.text(
                xy,
                text,
                font=font,
                stroke_width=border + thick,
                stroke_fill="black",
                fill="black",
            )
        off = text.find(highlight) if highlight else -1
        for i, c in enumerate(text):
            col = GOLD if off >= 0 and off <= i < off + len(highlight) else WHITE
            d.text(
                (xy[0] + font.getlength(text[:i]), xy[1]),
                c,
                font=font,
                fill=col,
                stroke_width=thick,
                stroke_fill=col,
            )
        w = min(int(mask.width / 2), 1017 if title else 1060)
        h = int(mask.height / 2)
        mask = mask.resize((w, h), Image.Resampling.LANCZOS)
        pic.alpha_composite(mask, ((1080 - w) // 2, round(center * 1.5 - h / 2)))

    title = Image.new("RGBA", (1080, 458), "black")
    ImageDraw.Draw(title).rectangle((0, 450, 1079, 457), fill=GOLD)
    line(title, "合流で", "", 112, 87, True)
    line(title, "入れない男", "入れない", 219, 87, True)
    title.save(ART / "title.png")
    for s in SLOTS:
        if not s["art"].startswith("talk"):
            continue
        p = Image.new("RGBA", (1080, 360))
        for j, t in enumerate(s["caption"].split("／")):
            line(p, t, s["highlight"], 370 - 300 + j * 67, 60)
        p.save(ART / (s["art"] + ".png"))
    p = Image.new("RGBA", (1000, 320), "#cb1421")
    d = ImageDraw.Draw(p)
    d.rectangle((9, 9, 990, 310), outline=WHITE, width=7)
    center(d, 500, 90, "車間を詰めて、よそ見", 85, WHITE)
    center(d, 500, 225, "→ 高級車に追突", 119, GOLD)
    p.rotate(-2, resample=Image.Resampling.BICUBIC, expand=True).save(
        ART / "result.png"
    )
    for name, txt, w in [
        (
            s["art"],
            s["caption"],
            1000
            if s["n"] == 3
            else 354
            if s["n"] == 8
            else len(s["caption"]) * 63 + 86,
        )
        for s in SLOTS
        if s["art"].startswith("note")
    ] + [("tel", "110", 260)]:
        height = 194 if name == "note3" else 99
        p = Image.new("RGBA", (w, height))
        d = ImageDraw.Draw(p)
        d.rounded_rectangle(
            (0, 0, w - 1, height - 1),
            20,
            fill="#121620ef",
            outline=WHITE if name == "tel" else GOLD,
            width=4,
        )
        if name == "note3":
            for i, t in enumerate(txt.split("／")):
                center(d, w / 2, 52 + i * 88, t, [70, 57][i], WHITE)
        else:
            center(
                d,
                w / 2 + (31 if name == "tel" else 0),
                48,
                txt,
                72 if name in ("tel", "note8") else 57,
                WHITE,
            )
        if name == "tel":
            d.arc((37, 13, 126, 85), 113, 243, fill="#43fa94", width=16)
            for y in [29, 70]:
                d.ellipse((48, y - 10, 71, y + 10), fill="#43fa94")
        p.save(ART / f"{name}.png")


def center(d, x, y, text, size, color):
    font = ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", size
    )
    l, t, r, b = font.getbbox(text)
    assert r - l <= x * 2, (text, r - l)
    d.text((x - (l + r) / 2, y - (t + b) / 2), text, fill=color, font=font)


bake()
