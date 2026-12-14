"""Set Japanese display type and rebuild the two parking sign faces."""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ART = Path(".work/art")
SLOTS = json.loads((Path("timing.json")).read_text())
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
    line(title, "傷を嫌って", "", 112, 87, True)
    line(title, "２台分とめる男", "２台分", 219, 87, True)
    title.save(ART / "title.png")
    for i, s in enumerate(SLOTS):
        p = Image.new("RGBA", (1080, 360))
        for j, t in enumerate(s["caption"].split("／")):
            line(p, t, s["highlight"], 370 - 300 + j * 67, 60)
        p.save(ART / f"talk{i:02}.png")
    for i, text in enumerate(["駐車2台分 →", "料金も2台分（800円）", "・プリン0個"]):
        col, bg = ("#d41a24", "#fffaf1") if i < 2 else (WHITE, "#d41a24")
        p = Image.new("RGBA", ([670, 995, 704][i], 169), bg)
        d = ImageDraw.Draw(p)
        d.rectangle((7, 7, p.width - 8, 161), outline=col, width=6)
        center(d, p.width / 2, 82, text, [106, 91, 115][i], col)
        p.rotate([3, -2, 4][i], resample=Image.Resampling.BICUBIC, expand=True).save(
            ART / f"score{i}.png"
        )


def center(d, x, y, text, size, color):
    font = ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", size
    )
    l, t, r, b = font.getbbox(text)
    assert r - l <= x * 2, (text, r - l)
    d.text((x - (l + r) / 2, y - (t + b) / 2), text, fill=color, font=font)


def parking():
    from zipfile import ZipFile

    root = Path("../town3d/out/parking")
    out = Path("town3d/out/parking")
    out.mkdir(exist_ok=True, parents=True)
    deep, red, yellow, ink, paper = (
        "#063d40",
        "#bd301c",
        "#ffca28",
        "#112d31",
        "#f7f8ef",
    )
    for name in ["rules", "rate"]:
        orig = Image.open(root / (name + ".png"))
        w, h = orig.size
        im = Image.new("RGB", (w, h), paper)
        im.paste(orig.crop((0, 0, w, 220)))
        d = ImageDraw.Draw(im)

        def row(y, s, n, c=ink, d=d, w=w):
            center(d, w / 2, y, s, n, c)

        if name == "rules":
            row(398, "入庫から約５分で", 171, red)
            row(614, "ロック板が上がります", 131)
            d.rectangle((0, 748, w, 1298), fill=yellow)
            row(935, "１台１枠", 330)
            row(1194, "でお停めください", 129)
            row(1416, "白線をまたいでの駐車は禁止です", 92, red)
            row(1581, "出庫前に必ず精算し、板が", 91)
            row(1698, "下がったことをご確認ください", 92)
            d.rectangle((0, 1810, w, h), fill=deep)
            row(1925, "１枠ごとに精算　30分 400円", 99, yellow)
        else:
            d.rectangle((0, 220, w, 809), fill=yellow)
            row(365, "１枠ごとに精算", 191)
            row(631, "30分 400円", 278, red)
            row(946, "入庫から約５分で", 168)
            row(1157, "ロック板が上がります", 138)
        im.save(out / (name + ".png"))
    with ZipFile(root / "timer.zip") as z:
        for i in range(238, 301):
            z.extract(f"timer_{i}.png", ART)


bake()
parking()
