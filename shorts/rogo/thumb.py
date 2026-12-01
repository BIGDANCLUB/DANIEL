"""老後の失敗談シリーズのサムネイル（1280×720）。epXX/thumb.json の設定で作る。

型（参考元にそろえる）:
- 上：黒い帯に極太ゴシックの題名1行。白、強調語だけ黄色
- 中：漫画の絵（帯の下から下端まで）
- 名札：白い四角・黒枠・黒の太字「名前(年齢)」
- 吹き出し：白い楕円・黒枠、黒の太字の縦書き
- 下：赤の極太文字、白い太ふち＋外側に黒い細ふち

usage: python3 thumb.py ep01
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/noto/"
BLACK = FD + "NotoSansCJK-Black.ttc"
BOLD = FD + "NotoSansCJK-Bold.ttc"
W, H = 1280, 720


def F(p, s):
    return ImageFont.truetype(p, s, index=0)


def fit(text_parts, font_path, max_w, start):
    s = start
    while s > 20:
        f = F(font_path, s)
        w = sum(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(t, font=f) for t, _ in text_parts)
        if w <= max_w:
            return f, w
        s -= 2
    return F(font_path, s), max_w


def stroked(img, xy, text, font, fill, strokes, anchor="ls"):
    """strokes: [(幅, 色)] 外側から順に"""
    d = ImageDraw.Draw(img)
    for wdt, col in strokes:
        d.text(xy, text, font=font, fill=col, stroke_width=wdt, stroke_fill=col, anchor=anchor)
    d.text(xy, text, font=font, fill=fill, anchor=anchor)


def parts(spec):
    """'退職金で[畑つきの家]を買った夫婦' → [(文字, 強調?)]"""
    out, cur, hi = [], "", False
    for ch in spec:
        if ch in "[]":
            if cur:
                out.append((cur, hi))
            cur, hi = "", ch == "["
        else:
            cur += ch
    if cur:
        out.append((cur, hi))
    return out


def vbubble(text, fs):
    cols = text.split("/")
    f = F(BLACK, fs)
    pitch = fs * 1.02
    th = max(len(c) for c in cols) * pitch
    tw = fs * 1.15 * len(cols)
    ew, eh = int(tw + fs * 1.6), int(th + fs * 1.9)
    im = Image.new("RGBA", (ew + 10, eh + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([5, 5, ew + 4, eh + 4], fill="white", outline="black", width=5)
    x = 5 + ew / 2 + tw / 2 - fs * 0.6
    for c in cols:
        y = 5 + (eh - len(c) * pitch) / 2
        for ch in c:
            if ch in "…ー":
                t = Image.new("RGBA", (fs * 2, fs * 2), (0, 0, 0, 0))
                ImageDraw.Draw(t).text((fs, fs), ch, font=f, fill="black", anchor="mm")
                t = t.rotate(-90, resample=Image.BICUBIC)
                im.alpha_composite(t, (int(x - fs), int(y + fs * 0.5 - fs)))
            elif ch in "、。":
                d.text((x + fs * 0.35, y + fs * 0.2), ch, font=f, fill="black", anchor="mm")
            else:
                d.text((x, y + fs * 0.5), ch, font=f, fill="black", anchor="mm")
            y += pitch
        x -= fs * 1.15
    return im


def main():
    ep = os.path.join(HERE, sys.argv[1])
    c = json.load(open(os.path.join(ep, "thumb.json"), encoding="utf-8"))
    img = Image.new("RGBA", (W, H), "black")
    # 絵：帯の下から下端まで
    band = int(H * c.get("band", 0.165))
    src = Image.open(os.path.join(ep, "images", c["image"])).convert("RGB")
    ah = H - band
    z = c.get("zoom", 1.0)
    r = max(W / src.width, ah / src.height) * z
    s2 = src.resize((int(src.width * r), int(src.height * r)), Image.LANCZOS)
    cx, cy = c.get("center", [0.5, 0.5])
    l = int(min(max(cx * s2.width - W / 2, 0), s2.width - W))
    t = int(min(max(cy * s2.height - ah / 2, 0), s2.height - ah))
    img.paste(s2.crop((l, t, l + W, t + ah)), (0, band))
    # 下の文字のために下側を少し暗く
    g = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(g)
    for y in range(int(H * 0.62), H):
        gd.line([(0, y), (W, y)], fill=int(110 * (y - H * 0.62) / (H * 0.38)))
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W, H), "black").split(), g)))
    # 青ざめ（額に青い影と縦線）
    for sh in c.get("shock", []):
        x0, y0, x1, y1 = [int(v * (W if i % 2 == 0 else H)) for i, v in enumerate(sh)]
        m = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(m)
        for yy in range(y0, y1):
            md.line([(x0, yy), (x1, yy)], fill=int(150 * (1 - (yy - y0) / max(1, y1 - y0)) ** 1.2))
        for xx in range(x0 + 6, x1 - 4, 11):
            md.line([(xx, y0), (xx, y0 + int((y1 - y0) * 0.75))], fill=200, width=3)
        ell = Image.new("L", (W, H), 0)
        ImageDraw.Draw(ell).ellipse([x0, y0 - (y1 - y0), x1, y1], fill=255)
        from PIL import ImageChops
        m = ImageChops.multiply(m, ell.filter(ImageFilter.GaussianBlur(6)))
        blue = Image.new("RGBA", (W, H), (40, 70, 190, 255))
        blue.putalpha(m)
        img.alpha_composite(blue)
    # 上の帯
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, band], fill="black")
    tp = parts(c["top"])
    f, tw = fit(tp, BLACK, W - 40, int(band * 0.86))
    x = (W - tw) / 2
    for txt, hi in tp:
        stroked(img, (x, band * 0.80), txt, f, (255, 225, 0) if hi else "white", [(3, "black")])
        x += d.textlength(txt, font=f)
    # 名札
    for lab in c.get("labels", []):
        fl = F(BLACK, lab.get("size", 30))
        tw2 = d.textlength(lab["text"], font=fl)
        x0, y0 = int(lab["xy"][0] * W - tw2 / 2 - 12), int(lab["xy"][1] * H)
        d.rectangle([x0, y0, x0 + tw2 + 24, y0 + fl.size + 18], fill="white", outline="black", width=3)
        d.text((x0 + 12, y0 + 7), lab["text"], font=fl, fill="black")
    # 吹き出し
    for b in c.get("bubbles", []):
        bi = vbubble(b["text"], b.get("size", 40))
        img.alpha_composite(bi, (int(b["xy"][0] * W - bi.width / 2), int(b["xy"][1] * H - bi.height / 2)))
    # 下の赤い文字
    bp = [(c["bottom"], False)]
    fb, bw = fit(bp, BLACK, W - 70, 112)
    stroked(img, ((W - bw) / 2, H - 34), c["bottom"], fb, (230, 20, 20), [(16, "black"), (12, "white")])
    out = os.path.join(ep, c.get("out", "thumbnail.png"))
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
