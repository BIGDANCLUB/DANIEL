"""なろうシリーズのサムネ（左コマ・中央の縦帯・右コマ）を作る。設定は epXX/thumb.json。
usage: python3 thumb_narou.py ep01   → epXX/thumb.png（1280x720）
文字の色：[赤]…[/] [青]…[/] で囲んだ所だけ色を変える。
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "fonts", "NotoSansJP.ttf")   # Noto Sans JP（Google Fonts・OFL）
SUBS = [("!?", "⁉"), ("！？", "⁉"), ("!!", "‼"), ("！！", "‼"), ("ー", "ー")]
COL = {"赤": (225, 20, 30), "青": (20, 60, 210), None: (15, 15, 15)}
_fc = {}


WEIGHT = 900   # 太さ。Black（900）・太らせる加工なし。ExtraBold は細すぎ、Black+加工は太すぎだった（2026-12-07）


def font(size, weight=None):
    weight = weight or WEIGHT
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
        if isinstance(weight, (int, float)):
            f.set_variation_by_axes([weight])
        else:
            f.set_variation_by_name(weight)
        _fc[k] = f
    return _fc[k]


def runs(text):
    """'[赤]20年[/]、' → [(ch, color)]。!? は1文字（縦中横）にまとめる"""
    for a, b in SUBS:
        text = text.replace(a, b)
    out, cur = [], None
    for tok in re.split(r"(\[赤\]|\[青\]|\[/\])", text):
        if tok in ("[赤]", "[青]"):
            cur = tok[1]
        elif tok == "[/]":
            cur = None
        else:
            out += [(c, cur) for c in tok]
    return out


SQUASH = 0.92   # 少しだけ平体（つぶれて見えないよう控えめに）
BOLD2 = 1       # 2倍の大きさで描いたときの太らせ幅（1＝実際は0.5ピクセルぶん太く）。ユーザー指示「もう少しだけ太く」2026-12-07


def _adv(c, s):
    return font(s).getlength(c, direction="ttb", features=["vert"]) * SQUASH


def vcol(img, x, y, text, fs, stroke=0, sfill="white", scale=None, track=1.0):
    """縦書き1列。本当の縦組み（小さい「っ」・句読点の位置）＋平体。2倍で描いて縮める（細かい太さ調整のため）"""
    for c, col in runs(text):
        s = int(fs * (scale if (scale and col) else 1))
        f2 = font(s * 2)
        pad = (stroke + BOLD2) * 2 + 8
        g = Image.new("RGBA", (s * 4 + pad * 2, s * 4 + pad * 2), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        o = (g.width // 2, pad)
        if stroke:
            gd.text(o, c, font=f2, fill=sfill, anchor="mt", direction="ttb", features=["vert"],
                    stroke_width=stroke * 2 + BOLD2, stroke_fill=sfill)
        gd.text(o, c, font=f2, fill=COL[col], anchor="mt", direction="ttb", features=["vert"],
                stroke_width=BOLD2, stroke_fill=COL[col])
        g = g.resize((g.width // 2, round(g.height * SQUASH / 2)), Image.LANCZOS)
        img.alpha_composite(g, (round(x - g.width / 2), round(y - pad / 2 * SQUASH)))
        y += _adv(c, s) * track
    return y


def col_h(text, fs, scale=None, track=1.0):
    return sum(_adv(c, int(fs * (scale if (scale and col) else 1))) * track for c, col in runs(text))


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
        vcol(img, cx - i * gap, (y0 + y1) / 2 - hmax / 2, c, fs, scale=scale)


def label(img, xy, text, fs=26):
    d = ImageDraw.Draw(img)
    f = font(fs, "Black")
    w = d.textlength(text, font=f)
    x, y = xy
    d.rectangle((x, y, x + w + 16, y + fs + 14), fill=(255, 225, 0), outline=(0, 0, 0), width=3)
    d.text((x + 8, y + 3), text, font=f, fill=(0, 0, 0))


def main():
    ep = os.path.join(HERE, sys.argv[1])
    name = sys.argv[2] if len(sys.argv) > 2 else "thumb"
    t = json.load(open(os.path.join(ep, name + ".json"), encoding="utf-8"))
    W, H, PW = 1280, 720, 540
    img = Image.new("RGBA", (W, H), "white")
    for key, x in (("left", 0), ("right", W - PW)):
        p = t[key]
        im = Image.open(os.path.join(ep, "images", p["image"])).convert("RGB")
        r = max(PW / im.width, H / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)))
        ox = round((im.width - PW) * p.get("crop_x", 0.5))
        img.paste(im.crop((ox, 0, ox + PW, H)).convert("RGBA"), (x, 0))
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
        vcol(img, cx - i * gap, max(16, (H - h) / 2) if band.get("center") else band.get("top", 26), c, fs, stroke=band.get("stroke", 7), sfill="white", track=band.get("track", 1.06))
    # 吹き出し・ラベル（座標は画面全体）
    for b in t.get("bubbles", []):
        bubble(img, b["box"], b["cols"], b.get("fs", 34), b.get("scale"), tail=b.get("tail"))
    for l in t.get("labels", []):
        label(img, l["xy"], l["text"], l.get("fs", 26))
    out = os.path.join(ep, name + ".png")
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
