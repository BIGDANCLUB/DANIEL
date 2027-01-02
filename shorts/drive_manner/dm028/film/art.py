"""DM-028 title and subtitle typography."""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ART = Path(".work/art")
SLOTS = json.loads((Path("captions.json")).read_text())
sys.path.insert(0, str(ROOT))
from caplines import halves, scale

SAFE = json.loads((ROOT / "safe.json").read_text())
WHITE = "#ffffff"
GOLD = "#ffda16"


def bake():
    ART.mkdir(parents=True, exist_ok=True)
    bold = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
    rounded = str(ROOT.parent / "fonts/MPLUSRounded1c-ExtraBold.ttf")

    def line(pic, text, highlight, center, size, title=False, tint=GOLD):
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
            col = tint if off >= 0 and off <= i < off + len(highlight) else WHITE
            d.text(
                (xy[0] + font.getlength(text[:i]), xy[1]),
                c,
                font=font,
                fill=col,
                stroke_width=thick,
                stroke_fill=col,
            )
        w, h = mask.width / 2, mask.height / 2
        q = min(1, 940 / w) if title else 1
        w, h = int(w * q), int(h * (q if not title else max(q, .94)))
        mask = mask.resize((w, h), Image.Resampling.LANCZOS)
        pic.alpha_composite(mask, ((1080 - w) // 2, round(center * 1.5 - h / 2)))

    title = Image.new("RGBA", (1080, 458), "black")
    ImageDraw.Draw(title).rectangle((0, 450, 1079, 457), fill=GOLD)
    line(title, "レンタカーを", "レンタカー", 104, 118, True)
    line(title, "あおる男", "あおる", 224, 138, True)
    title.save(ART / "title.png")
    for s in SLOTS:
        if not s["art"].startswith("talk"):
            continue
        p = Image.new("RGBA", (1080, 360))
        parts = halves(s["caption"], s["highlight"], rounded)
        zoom = scale(parts, rounded)
        for j, t in enumerate(parts):
            line(
                p,
                t,
                s["highlight"],
                70 + (34 if len(parts) == 1 else j * 68),
                round(60 * zoom),
                tint="#8fe3ff" if s.get("who") == "evman" else GOLD,
            )
        p.save(ART / (s["art"] + ".png"))
    def row(name, text, back, col):
        r = Image.new("RGBA", (1000, 190), back); d = ImageDraw.Draw(r); d.rectangle((8, 8, 991, 181), outline=WHITE, width=6)
        center(d, 290, 94, name, 62, WHITE); center(d, 765, 94, text, 92, col); return r
    a = row("レンタカーの女性", "0円", "#0f6a45", GOLD); b = row("あおった男", "全部 自腹", "#cb1421", GOLD); W = SAFE["wide"]; h = round(190 * W / 1000)
    a, b = (x.resize((W, h), Image.Resampling.LANCZOS) for x in (a, b)); a.save(ART / "noteCard.png"); p = Image.new("RGBA", (W, 36 + 2 * h + 18)); p.paste(a, (0, 36)); p.paste(b, (0, 36 + h + 18)); p.save(ART / "result.png")
    for note in SLOTS:
        if not note["art"].startswith("note") or note["art"] == "noteCard":
            continue
        txt = note["caption"]
        if "／" in txt:            # 罪の名前と、刑の2段
            u, v = txt.split("／"); p = Image.new("RGBA", (1000, 214)); d = ImageDraw.Draw(p)
            d.rounded_rectangle((0, 0, 999, 213), 22, fill="#121620ef", outline="#ff4b4b", width=6); center(d, 500, 62, u, 82, "#ff6a5c"); center(d, 500, 156, v.replace(" ", ""), 64, WHITE)
            p.resize((SAFE["wide"], round(p.height * SAFE["wide"] / p.width)), Image.Resampling.LANCZOS).save(ART / (note["art"] + ".png")); continue
        w = min(1040, len(txt) * 74 + 90)
        p = Image.new("RGBA", (w, 116))
        d = ImageDraw.Draw(p)
        d.rounded_rectangle(
            (0, 0, w - 1, 115), 20, fill="#121620ef", outline=GOLD, width=5
        )
        center(d, w / 2, 57, txt, 72, GOLD if True else WHITE)
        if p.width > SAFE["wide"]:
            p = p.resize((SAFE["wide"], round(p.height * SAFE["wide"] / p.width)), Image.Resampling.LANCZOS)
        p.save(ART / (note["art"] + ".png"))


def center(d, x, y, text, size, color):
    font = ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", size
    )
    l, t, r, b = font.getbbox(text)
    assert r - l <= x * 2, (text, r - l)
    d.text((x - (l + r) / 2, y - (t + b) / 2), text, fill=color, font=font)


bake()
