"""なろうシリーズのサムネ（左コマ・中央の縦帯・右コマ）を作る。設定は epXX/thumb.json。
usage: python3 thumb_narou.py ep01   → epXX/thumb.png（1280x720）
文字の色：[赤]…[/] [青]…[/] で囲んだ所だけ色を変える。
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
VERT = {"、": "︑", "。": "︒", "…": "︙", "ー": "丨", "（": "︵", "）": "︶", "！": "︕", "？": "︖",
        "「": "﹁", "」": "﹂", "〜": "≀", "-": "丨"}
COL = {"赤": (225, 20, 30), "青": (20, 60, 210), None: (15, 15, 15)}


def runs(text):
    """'[赤]20年[/]、' → [(ch, color)]"""
    out, cur = [], None
    for tok in re.split(r"(\[赤\]|\[青\]|\[/\])", text):
        if tok in ("[赤]", "[青]"):
            cur = tok[1]
        elif tok == "[/]":
            cur = None
        else:
            out += [(c, cur) for c in tok]
    return out


def vcol(d, x, y, text, fs, stroke=0, sfill="white", scale=None):
    """縦書き1列。x は列の中心、y は上端。scale: {文字の位置: 倍率}（色つきの所を大きく）"""
    for c, col in runs(text):
        s = int(fs * (scale if (scale and col) else 1))
        f = ImageFont.truetype(BLACK, s)
        ch = VERT.get(c, c)
        w = d.textlength(ch, font=f)
        d.text((x - w / 2, y), ch, font=f, fill=COL[col], stroke_width=stroke, stroke_fill=sfill)
        y += s * (0.62 if c in "、。" else 1.02)
    return y


def col_h(text, fs, scale=None):
    return sum(fs * (scale if (scale and col) else 1) * (0.62 if c in "、。" else 1.02) for c, col in runs(text))


def bubble(img, box, cols, fs, scale=None, outline=(20, 20, 20), tail=None):
    import math
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.ellipse(box, fill="white", outline=outline, width=5)
    if tail:                              # しっぽ（話す人の方へ）
        cx0, cy0 = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2 - 4, (y1 - y0) / 2 - 4
        a = math.atan2((tail[1] - cy0) / ry, (tail[0] - cx0) / rx)
        pts = [(cx0 + rx * math.cos(a + da), cy0 + ry * math.sin(a + da)) for da in (-0.22, 0.22)]
        d.polygon([pts[0], tuple(tail), pts[1]], fill="white")
        d.line([pts[0], tuple(tail)], fill=outline, width=5)
        d.line([pts[1], tuple(tail)], fill=outline, width=5)
    n = len(cols)
    gap = fs * (scale or 1) * 1.08
    cx = (x0 + x1) / 2 + gap * (n - 1) / 2
    hmax = max(col_h(c, fs, scale) for c in cols)
    for i, c in enumerate(cols):         # 右の列から
        vcol(d, cx - i * gap, (y0 + y1) / 2 - hmax / 2, c, fs, scale=scale)


def label(img, xy, text, fs=26):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BLACK, fs)
    w = d.textlength(text, font=f)
    x, y = xy
    d.rectangle((x, y, x + w + 16, y + fs + 14), fill=(255, 225, 0), outline=(0, 0, 0), width=3)
    d.text((x + 8, y + 3), text, font=f, fill=(0, 0, 0))


def main():
    ep = os.path.join(HERE, sys.argv[1])
    name = sys.argv[2] if len(sys.argv) > 2 else "thumb"
    t = json.load(open(os.path.join(ep, name + ".json"), encoding="utf-8"))
    W, H, PW = 1280, 720, 540
    img = Image.new("RGB", (W, H), "white")
    for key, x in (("left", 0), ("right", W - PW)):
        p = t[key]
        im = Image.open(os.path.join(ep, "images", p["image"])).convert("RGB")
        r = max(PW / im.width, H / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)))
        ox = round((im.width - PW) * p.get("crop_x", 0.5))
        img.paste(im.crop((ox, 0, ox + PW, H)), (x, 0))
    # 中央の帯
    d = ImageDraw.Draw(img)
    bx0, bx1 = PW, W - PW
    d.rectangle((bx0, 0, bx1, H), fill=(255, 248, 215))
    d.rectangle((bx0, 0, bx0 + 9, H), fill=(245, 140, 20)); d.rectangle((bx1 - 9, 0, bx1, H), fill=(245, 140, 20))
    band = t["band"]
    fs = band.get("fs", 46)
    gap = fs * 1.25
    cx = (bx0 + bx1) / 2 + gap / 2
    for i, c in enumerate(band["cols"]):
        h = col_h(c, fs)
        vcol(d, cx - i * gap, max(16, (H - h) / 2) if band.get("center") else 18, c, fs, stroke=3, sfill="white")
    # 吹き出し・ラベル（座標は画面全体）
    for b in t.get("bubbles", []):
        bubble(img, b["box"], b["cols"], b.get("fs", 34), b.get("scale"), tail=b.get("tail"))
    for l in t.get("labels", []):
        label(img, l["xy"], l["text"], l.get("fs", 26))
    out = os.path.join(ep, name + ".png")
    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
