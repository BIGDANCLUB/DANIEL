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


def text_img(text, size, fill, sx=0.8, stroke=0, stroke_col="white", bold=0.011):
    """極太ゴシックで文字を描き、横幅を sx 倍に縮めて縦長にする。fill は色か (上の色, 下の色)。"""
    f = F(BLACK, size)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    bw = int(size * bold)                      # 文字そのものを太らせる（参考の書体はさらに極太）
    stroke = stroke + bw
    l, t, r, b = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    # 上下は「漢」の高さを基準にそろえる（「で」など背の低い字だけ上にずれないように）
    _, t2, _, b2 = d0.textbbox((0, 0), "漢", font=f, stroke_width=stroke)
    t, b = min(t, t2), max(b, b2)
    w, h = r - l + 4, b - t + 4
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((-l + 2, -t + 2), text, font=f, fill=255, stroke_width=bw, stroke_fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if stroke:
        sm = Image.new("L", (w, h), 0)
        ImageDraw.Draw(sm).text((-l + 2, -t + 2), text, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        out.paste(Image.new("RGBA", (w, h), stroke_col), (0, 0), sm)
    if isinstance(fill, tuple) and isinstance(fill[0], tuple):
        g = Image.new("RGBA", (1, h))
        for y in range(h):
            k = y / max(1, h - 1)
            g.putpixel((0, y), tuple(int(fill[0][i] * (1 - k) + fill[1][i] * k) for i in range(3)) + (255,))
        out.paste(g.resize((w, h)), (0, 0), mask)
    else:
        out.paste(Image.new("RGBA", (w, h), fill), (0, 0), mask)
    return out.resize((max(1, int(w * sx)), h), Image.LANCZOS)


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
    # 文字の高さは帯に合わせて固定し、横幅いっぱいになるよう字の横幅（sx）を伸び縮みさせる
    tp = parts(c["top"])
    size = int(band * c.get("top_fill", 1.04))
    ink_max = band * c.get("top_ink", 0.945)   # 字の実際の高さの上限（帯に対する割合。1話と同じ余白）
    while True:
        nat = [text_img(t, size, "white", 1.0) for t, _ in tp]
        natw = sum(i.width for i in nat)
        sx = (W - 2 * c.get("top_margin", 8)) / natw
        sx = min(sx, c.get("top_sx_max", 0.95))
        segs = [text_img(t, size, (255, 230, 0) if hi else "white", sx) for t, hi in tp]
        tw = sum(i.width for i in segs) - 2 * (len(segs) - 1)
        th = max(i.height for i in segs)
        row = Image.new("RGBA", (tw + 4, th), (0, 0, 0, 0))
        x = 0
        for i in segs:
            row.alpha_composite(i, (x, 0))
            x += i.width - 2
        l0, t0, r0, b0 = row.getbbox()
        if size < 30 or (sx >= 0.55 and b0 - t0 <= ink_max):
            break
        size -= 2
    # 実際の字（インク）の上下の中心を、帯の中心にそろえる（どの字でも上下の余白が同じになる）
    img.alpha_composite(row, ((W - tw) // 2, (band - (b0 - t0)) // 2 - t0))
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
    # 下の赤い文字：赤のグラデーション、白い太ふち、後ろに黒いもや
    size = c.get("bottom_size", 150)
    red = ((255, 50, 28), (110, 0, 3))
    while True:
        st = max(5, size // 15)
        natw = text_img(c["bottom"], size, red, 1.0, stroke=st).width
        sx = (W - 2 * c.get("bottom_side", 6)) / natw
        if sx >= 0.55 or size < 40:
            break
        size -= 2
    ti = text_img(c["bottom"], size, red, min(sx, c.get("bottom_sx_max", 0.95)), stroke=st)
    x, y = (W - ti.width) // 2, H - ti.height - c.get("bottom_margin", 10)
    sh = Image.new("L", (W, H), 0)
    sh.paste(ti.getchannel("A"), (x, y + 4))
    sh = sh.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(11))
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W, H), "black").split(), sh.point(lambda v: min(255, int(v * 2.2))))))
    img.alpha_composite(ti, (x, y))
    out = os.path.join(ep, c.get("out", "thumbnail.png"))
    img.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
