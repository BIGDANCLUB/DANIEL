"""老後の失敗談シリーズ：timeline.json から動画を書き出す。

- 絵は epXX/images/<ID>.png|jpg|webp。無い絵は「仮の絵」（灰色に場面の説明）で埋める
- 場面（cut）ごとに seg/NNN_<hash>.mp4 を書き出す。途中で止まっても、作り直しは中身が変わった場面だけ
- 最後に全部をつないで、声と BGM を重ねる

usage:
  python3 render.py ep01                 # 全部
  python3 render.py ep01 --only 0-5      # cut 0〜5 だけ（確認用）
  python3 render.py ep01 --still 12 3.0  # cut 12 の開始3秒後の1枚を PNG に（確認用）
  python3 render.py ep01 --audio         # 音だけ作り直す
"""
import hashlib, json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTDIR = "/usr/share/fonts/opentype/noto/"
SERIF = FONTDIR + "NotoSerifCJK-SemiBold.ttc"
SANS_B = FONTDIR + "NotoSansCJK-Bold.ttc"
SANS_BL = FONTDIR + "NotoSansCJK-Black.ttc"
SANS_M = FONTDIR + "NotoSansCJK-Medium.ttc"
W, H = 1920, 1080
VERSION = "v4"
CFG_FACE_BOX = {}   # main() で config の face_box を入れる（cut_hash 用）

_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size, index=0)
    return _fonts[k]


# ---------------------------------------------------------------- 縦書き
ROT = set("ー－―─～〜…‥()（）[]［］{}｛｝<>〈〉《》=＝-→←")
SMALL = set("ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ")
PUNCT = set("、。，．")


def tokens(col):
    """1列の文字列を、縦に積む単位に分ける。半角の数字1〜2けたは横に並べる（縦中横）。"""
    out, i = [], 0
    while i < len(col):
        m = re.match(r"[0-9]+", col[i:])
        if m:
            s = m.group(0)
            if len(s) <= 2:
                out.append(("tcy", s))
            else:
                out += [("ch", d) for d in s]
            i += len(s)
            continue
        if col[i] == "." and i + 1 < len(col) and col[i + 1].isdigit():
            out.append(("dot", "."))
            i += 1
            continue
        out.append(("ch", col[i]))
        i += 1
    return out


def wrap(text, maxc):
    """'/' で列に分け、長すぎる列は自然な切れ目で折る。
    ①読点・句点のあと ②「を・に・が・は・で・の・と・も・へ」のあと ③長さをそろえた位置、の順に探す。
    2〜3字だけが次の列に残らないようにする。"""
    cols = []
    for part in text.split("/"):
        while len(tokens(part)) > maxc:
            tk = tokens(part)
            ends = []
            n = 0
            for _, s0 in tk:
                n += len(s0)
                ends.append(n)
            ncols = -(-len(tk) // maxc)
            per = -(-len(tk) // ncols)
            cut = None
            # ① 読点・句点（いちばん後ろのもの）
            for j in range(min(maxc, len(tk)) - 1, 1, -1):
                if tk[j][1] in "、。" and len(tk) - (j + 1) >= 3:
                    cut = ends[j]
                    break
            # ② 助詞のあと（長さをそろえた位置にいちばん近いもの）
            if cut is None:
                best = None
                for j in range(2, min(maxc, len(tk) - 3)):
                    prev_h = j > 0 and "\u3041" <= tk[j - 1][1][-1:] <= "\u309f"
                    next_h = "\u3041" <= tk[j + 1][1][:1] <= "\u309f"
                    if (tk[j][1] in "をにがはでのともへ" and tk[j + 1][1] not in "、。」』）ーぁぃぅぇぉっゃゅょ？！…"
                            and not (prev_h and next_h)):
                        d = abs((j + 1) - per)
                        if best is None or d < best[0]:
                            best = (d, ends[j])
                if best:
                    cut = best[1]
            # ③ ひらがなの切れ目（ひらがなの次が漢字・カタカナ・かぎかっこ）で、長さがそろう位置
            if cut is None:
                def hira(x):
                    return "\u3041" <= x[:1] <= "\u309f"
                best = None
                for j in range(1, min(maxc, len(tk) - 2)):
                    if (hira(tk[j][1]) and not hira(tk[j + 1][1]) and tk[j + 1][1] not in "、。」』）ー？！…") \
                            or tk[j][1] in "」』）":
                        d = abs((j + 1) - per)
                        if best is None or d < best[0]:
                            best = (d, ends[j])
                if best:
                    cut = best[1]
            # ④ 長さをそろえる
            if cut is None:
                cut = ends[per - 1]
            # 数字の途中では折らない
            while 0 < cut < len(part) and part[cut].isdigit() and part[cut - 1].isdigit():
                cut -= 1
            # 行頭に来てはいけない文字は前の列にぶら下げる
            while cut < len(part) and part[cut] in "、。」』）ーぁぃぅぇぉっゃゅょァィゥェォッャュョ？！…":
                cut += 1
            cols.append(part[:cut])
            part = part[cut:]
        if part:
            cols.append(part)
    return cols


def draw_col(img, x, y, col, fs, fnt, fill=(20, 20, 20)):
    """列の中央 x、上端 y から縦に描く。戻り値は下端の y。"""
    d = ImageDraw.Draw(img)
    pitch = fs * 1.04
    for kind, s in tokens(col):
        if kind == "tcy":
            f2 = font(fnt.path, int(fs * (0.92 if len(s) == 1 else 0.78)))
            w = d.textlength(s, font=f2)
            d.text((x - w / 2, y + fs * 0.5), s, font=f2, fill=fill, anchor="lm")
            y += pitch
        elif kind == "dot":
            d.text((x, y + fs * 0.25), "・", font=fnt, fill=fill, anchor="mm")
            y += fs * 0.5
        elif s in PUNCT:
            d.text((x + fs * 0.55, y - fs * 0.05), s, font=fnt, fill=fill, anchor="mm")
            y += pitch * (0.62 if s == "、" else 0.7)
        elif s in ROT or s == "「" or s == "」" or s == "『" or s == "』":
            if s in "「」『』":
                g = {"「": "﹁", "」": "﹂", "『": "﹃", "』": "﹄"}[s]
                d.text((x, y + fs * 0.5), g, font=fnt, fill=fill, anchor="mm")
            else:
                tile = Image.new("RGBA", (int(fs * 1.6), int(fs * 1.6)), (0, 0, 0, 0))
                ImageDraw.Draw(tile).text((tile.width / 2, tile.height / 2), s, font=fnt, fill=fill, anchor="mm")
                tile = tile.rotate(-90, resample=Image.BICUBIC)
                img.alpha_composite(tile, (int(x - tile.width / 2), int(y + fs * 0.5 - tile.height / 2)))
            y += pitch
        elif s in SMALL:
            d.text((x + fs * 0.12, y + fs * 0.42), s, font=fnt, fill=fill, anchor="mm")
            y += pitch
        elif s in "？！?!":
            d.text((x, y + fs * 0.5), {"?": "？", "!": "！"}.get(s, s), font=fnt, fill=fill, anchor="mm")
            y += pitch
        else:
            d.text((x, y + fs * 0.5), s, font=fnt, fill=fill, anchor="mm")
            y += pitch
    return y


def col_height(col, fs):
    pitch = fs * 1.04
    h = 0
    for kind, s in tokens(col):
        if kind == "dot":
            h += fs * 0.5
        elif s == "、":
            h += pitch * 0.62
        elif s == "。":
            h += pitch * 0.7
        else:
            h += pitch
    return h


def strip_commas(cols):
    """字幕には読点をつけない（ユーザー指示）。列の区切りは残す。"""
    out = [c.replace("、", "") for c in cols]
    return [c for c in out if c]


PACK = [9]          # 1列にまとめる字数の目安（置き場所が無いときに変えて試す）
NARR_FS, BUB_FS = 54, 54   # 字幕・吹き出しの文字の大きさ（ユーザー指示：年配の方が読める大きさに。42/40 から上げた）


def pack(cols, maxc):
    """短い列がならぶときは、言葉の区切りを保ったまま、となりの列とまとめる（文の終わり「。」ではまとめない）。"""
    out = []
    for c in cols:
        if out and out[-1][-1:] not in "、。？！」" and len(tokens(out[-1] + c)) <= maxc:
            out[-1] += c
        else:
            out.append(c)
    return out


def narr_box(text, fs=None):
    """ナレーションの白い四角い枠（縦書き）。"""
    fs = fs or NARR_FS
    cols = strip_commas(pack(wrap(text, 12), PACK[0]))
    lp = fs * 1.32
    pad = int(fs * 0.38)
    th = max(col_height(c, fs) for c in cols)
    w = int(lp * len(cols) + pad * 2 - (lp - fs * 1.05))
    h = int(th + pad * 2)
    img = Image.new("RGBA", (w + 6, h + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, w + 2, h + 2], fill=(255, 255, 255, 245), outline=(30, 30, 30, 255), width=2)
    f = font(SERIF, fs)
    x = w + 3 - pad - fs * 0.52
    for c in cols:
        draw_col(img, x, 3 + pad, c, fs, f)
        x -= lp
    return img


BUB_N = 3.0      # 吹き出しの丸み（2＝だ円。大きいほど四角に近く、角の文字がはみ出しにくい）


def bubble(text, fs=None):
    """吹き出し（白い丸みのある形、縦書き）。全部の列の四すみが、線の内側に余白つきで入る大きさにする。"""
    fs = fs or BUB_FS
    cols = strip_commas(pack([c for part in text.split("/") for c in wrap(part, 12)], PACK[0]))
    lp = fs * 1.3
    hs = [col_height(c, fs) for c in cols]
    th = max(hs)
    tw = lp * (len(cols) - 1) + fs
    m = fs * 0.22                                   # 文字と線のあいだの余白
    pts = []                                        # 列ごとの四すみ（中心から）
    for i, h in enumerate(hs):
        cx = tw / 2 - fs / 2 - i * lp
        for sx in (-1, 1):
            pts += [(abs(cx + sx * fs * 0.54) + m, th / 2 + m), (abs(cx + sx * fs * 0.54) + m, abs(h - th / 2) + m)]
    # 四すみが全部入る形のうち、いちばん面積の小さい、横と縦の組をさがす
    best = None
    a_min = max(max(x for x, _ in pts) * 1.02, fs * 1.1)
    for j in range(60):
        aa = a_min * (1 + j * 0.012)
        bb = max(y / (1 - (x / aa) ** BUB_N) ** (1 / BUB_N) for x, y in pts)
        if best is None or aa * bb < best[0]:
            best = (aa * bb, aa, bb)
    _, a, b = best
    ew, eh = int(a * 2) + 1, int(b * 2) + 1
    img = Image.new("RGBA", (ew + 8, eh + 8), (0, 0, 0, 0))
    ss = 3                                          # 線をなめらかに
    big = Image.new("RGBA", (img.width * ss, img.height * ss), (255, 255, 255, 0))
    poly = []
    for j in range(240):
        t = 2 * math.pi * j / 240
        ct, st = math.cos(t), math.sin(t)
        poly.append(((4 + a + a * math.copysign(abs(ct) ** (2 / BUB_N), ct)) * ss,
                     (4 + b + b * math.copysign(abs(st) ** (2 / BUB_N), st)) * ss))
    bd = ImageDraw.Draw(big)
    bd.polygon(poly, fill=(255, 255, 255, 250))
    bd.line(poly + poly[:2], fill=(25, 25, 25, 255), width=3 * ss, joint="curve")
    img.alpha_composite(big.resize(img.size, Image.LANCZOS))
    f = font(SERIF, fs)
    x = 4 + a + tw / 2 - fs / 2
    y0 = 4 + b - th / 2
    for c in cols:
        draw_col(img, x, y0, c, fs, f)
        x -= lp
    return img


# ---------------------------------------------------------------- 絵
def find_image(ep, iid):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(ep, "images", f"{iid}.{ext}")
        if os.path.exists(p):
            return p
    return None


def load_bg(ep, iid, desc, scale=1.06):
    """絵を 16:9 に切って少し大きめ（ズーム用）に。無ければ仮の絵。"""
    BW, BH = int(W * scale), int(H * scale)
    p = find_image(ep, iid)
    if p:
        im = Image.open(p).convert("RGB")
        r = max(BW / im.width, BH / im.height)
        im = im.resize((math.ceil(im.width * r), math.ceil(im.height * r)), Image.LANCZOS)
        l, t = (im.width - BW) // 2, (im.height - BH) // 2
        return im.crop((l, t, l + BW, t + BH))
    im = Image.new("RGB", (BW, BH), (150, 156, 160))
    d = ImageDraw.Draw(im)
    for yy in range(0, BH, 4):
        c = int(140 + 40 * yy / BH)
        d.line([(0, yy), (BW, yy)], fill=(c, c + 4, c + 8), width=4)
    d.text((BW * 0.06, BH * 0.62), f"［仮の絵］{iid}", font=font(SANS_B, 46), fill=(255, 255, 255))
    d.text((BW * 0.06, BH * 0.70), desc, font=font(SANS_M, 40), fill=(255, 255, 255))
    return im


def slide_image(ep, data, step):
    """解説スライド（横書き）。step 番目の行まで見せる。"""
    bg = find_image(ep, data["bg"])
    if bg:
        base = Image.open(bg).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(8))
    else:
        base = Image.new("RGB", (W, H), (190, 180, 165))
    base = Image.blend(base, Image.new("RGB", (W, H), (255, 255, 255)), 0.72).convert("RGBA")
    d = ImageDraw.Draw(base)
    L, T, R, B = 110, 52, W - 110, H - 52
    # 影
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([L + 6, T + 8, R + 6, B + 8], 22, fill=(0, 0, 0, 70))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))

    def fit(text, path, size, maxw):
        """入る幅まで、文字を少しずつ小さくする。"""
        while size > 20 and d.textlength(text, font=font(path, size)) > maxw:
            size -= 1
        return font(path, size)
    d.rounded_rectangle([L, T, R, B], 22, fill=(255, 255, 255, 255), outline=(40, 40, 40, 255), width=2)
    d.rounded_rectangle([L, T, R, T + 104], 22, fill=(24, 24, 24, 255))
    d.rectangle([L, T + 60, R, T + 104], fill=(24, 24, 24, 255))
    d.text((L + 52, T + 52), data["title"], font=fit(data["title"], SANS_BL, 60, 1100), fill=(255, 255, 255), anchor="lm")
    if data.get("note"):
        d.text((R - 40, T + 52), data["note"], font=fit(data["note"], SANS_B, 34, 560), fill=(225, 225, 225), anchor="rm")

    def marked(x, y, text, mark, f, anchor="lm"):
        if mark and mark in text:
            a = text.index(mark)
            x0 = x + d.textlength(text[:a], font=f)
            x1 = x0 + d.textlength(mark, font=f)
            d.rectangle([x0 - 2, y + f.size * 0.05, x1 + 2, y + f.size * 0.45], fill=(255, 226, 80, 255))
        d.text((x, y), text, font=f, fill=(25, 25, 25), anchor=anchor)

    if "rows" in data:
        n = len(data["rows"])
        y0, tot, gap = T + 122, 226, 12
        rh = min(118, int((B - 16 - y0 - tot - 10) / n - gap))       # 行の数に合わせて、必ず枠の中に収める
        y = y0
        for i, r in enumerate(data["rows"]):
            if i + 1 > step:
                break
            d.rounded_rectangle([L + 50, y, R - 50, y + rh], 10, fill=(255, 255, 255), outline=(30, 30, 30), width=2)
            fv = font(SANS_BL, min(80, int(rh * 0.72)))
            wv = d.textlength(r["value"], font=fv)
            marked(L + 80, y + rh / 2, r["label"], r.get("mark"), fit(r["label"], SANS_B, min(62, int(rh * 0.56)), R - L - 190 - wv))
            d.text((R - 80, y + rh / 2), r["value"], font=fv, fill=(25, 25, 25), anchor="rm")
            y += rh + gap
        if step > n:
            t = data["total"]
            y = y0 + (rh + gap) * n + 4
            d.rounded_rectangle([L + 40, y, R - 40, y + tot], 14, fill=(255, 255, 255), outline=(25, 25, 25), width=4)
            f1, f2, f3 = font(SANS_B, 62), font(SANS_BL, 134), font(SANS_B, 54)
            w1, w2, w3 = d.textlength(t["main"], font=f1), d.textlength(t["big"], font=f2), d.textlength(t["after"], font=f3)
            x = W / 2 - (w1 + w2 + w3 + 30) / 2
            cy = y + 84
            d.text((x, cy), t["main"], font=f1, fill=(25, 25, 25), anchor="lm")
            d.text((x + w1 + 12, cy), t["big"], font=f2, fill=(200, 40, 30), anchor="lm")
            d.text((x + w1 + w2 + 30, cy), t["after"], font=f3, fill=(25, 25, 25), anchor="lm")
            d.text((W / 2, y + 188), t["sub"], font=fit(t["sub"], SANS_B, 46, R - L - 130), fill=(40, 40, 40), anchor="mm")
    else:
        n = len(data["items"])
        y, gap = T + 118, 12
        ih = min(176, int((B - 14 - y) / n - gap))
        for i, it in enumerate(data["items"]):
            if i + 1 > step:
                break
            d.rounded_rectangle([L + 36, y, R - 36, y + ih], 12, fill=(255, 255, 255), outline=(30, 30, 30), width=2)
            cx, cy = L + 96, y + ih / 2
            d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(20, 20, 20))
            d.text((cx, cy), str(i + 1), font=font(SANS_BL, 52), fill=(255, 255, 255), anchor="mm")
            mw = R - 36 - 24 - (cx + 62)
            marked(cx + 62, y + ih * 0.32, it["head"], it.get("mark"), fit(it["head"], SANS_BL, 60, mw))
            d.text((cx + 64, y + ih * 0.75), it["sub"], font=fit(it["sub"], SANS_B, 48, mw), fill=(60, 60, 60), anchor="lm")
            y += ih + gap
    return base.convert("RGB")


# ---------------------------------------------------------------- 時間割 → 場面
def load(ep):
    tl = json.load(open(os.path.join(ep, "timeline.json"), encoding="utf-8"))
    cfg = json.load(open(os.path.join(ep, "config.json"), encoding="utf-8"))
    pos = json.load(open(os.path.join(ep, "images.json"), encoding="utf-8"))
    FACES.clear()
    STRICT_SIDE.clear()
    STRICT_SIDE.update(cfg.get("strict_side", []))
    fp = os.path.join(ep, "faces.json")
    if os.path.exists(fp):
        FACES.update({k: v for k, v in json.load(open(fp)).items() if v is not None})
    desc = {}
    sys.path.insert(0, ep)
    try:
        import images as _im
        desc = {i[0]: i[1] for i in _im.IMAGES}
    except Exception:
        pass
    cuts = tl["cuts"]
    fps = cfg["fps"]
    lead = 0.45
    for i, c in enumerate(cuts):
        c["vs"] = 0.0 if i == 0 else max(c["start"] - lead, cuts[i - 1]["start"] + 0.1)
    for i, c in enumerate(cuts):
        c["ve"] = cuts[i + 1]["vs"] if i + 1 < len(cuts) else tl["duration"]
        c["f0"], c["f1"] = round(c["vs"] * fps), round(c["ve"] * fps)
    # 同じ絵が続く区間（ズームを続けるため）
    run = 0
    for i, c in enumerate(cuts):
        if i > 0 and c["new_img"]:
            run += 1
        c["run"] = run
    return tl, cfg, pos, desc, cuts


def narr_xs(c, pos, fb=1.0):
    """語り枠の左はしの x の列（右から順）。ふつうは右はしから詰めて並べる。
    fb != 1 の回は、1枠ずつ、前の枠より左で、顔にかからない位置を探す。"""
    ims = [narr_box(it["text"]) for it in c["items"] if it.get("who") == "N" and "text" in it]
    xs, xr = [], W - 26
    for im in ims:
        xs.append(xr - im.width)
        xr = xs[-1] - 8
    if fb == 1.0 or not ims:
        return xs
    faces = face_boxes(c, pos, 14, fb)

    def face_ov(x0, im):
        a = 0
        for f in faces:
            ox = min(x0 + im.width, f[2]) - max(x0, f[0])
            oy = min(22 + im.height, f[3]) - max(22, f[1])
            if ox > 0 and oy > 0:
                a += ox * oy
        return a
    out, xr = [], W - 26
    for im in ims:
        cands = list(range(xr - im.width, 9, -10))
        if not cands:                             # 左に入りきらない：ふつうの並べ方にもどす
            return xs
        x = min(cands, key=lambda x0: face_ov(x0, im) * 50 + (xr - im.width - x0))
        out.append(x)
        xr = x - 8
    if sum(face_ov(x, im) for x, im in zip(out, ims)) >= sum(face_ov(x, im) for x, im in zip(xs, ims)):
        return xs
    return out


STRICT_SIDE = set()  # config の strict_side：2人が近くて、だれのセリフかわかりにくい絵の ID
FACES = {}          # load() で ep/faces.json（find_faces.py が作る。名前の無い人の顔も入る）を読む


def face_boxes(c, pos, pad=0, fb=1.0):
    """この絵の顔の四角（画面の座標）。faces.json があればそれを、なければ images.json の位置から作る。"""
    L = FACES.get(c.get("img"))
    if L is not None:
        q = lambda v: 0.5 + (v - 0.5) * 1.06                # 動画は 1.06 倍に寄せて映すので、その分ずらす
        return [(q(a) * W - pad, q(b) * H - pad, q(d) * W + pad, q(e) * H + pad) for a, b, d, e in L]
    out = []
    for v in pos.get(c.get("img"), {}).values():
        k = (v[2] if len(v) > 2 else 1.0) * fb
        out.append((v[0] * W - 80 * k - pad, v[1] * H - 95 * k - pad, v[0] * W + 80 * k + pad, v[1] * H + 95 * k + pad))
    return out


def wrong_side(im, x, y, c, pos, b=None):
    """吹き出しが、話していない人の顔のほうに近いか。"""
    who = im.info.get("who")
    P = pos.get(c.get("img"), {})
    if not who or who not in P:
        return False
    # ほかの人の顔：名前のある人と、faces.json の顔（話す人にいちばん近い顔は本人とみなす）
    others = [v for k, v in P.items() if k != who]
    L = [((a + d) / 2, (b2 + e) / 2) for a, b2, d, e in FACES.get(c.get("img")) or []]
    if L:
        me0 = min(L, key=lambda q: math.hypot(q[0] - P[who][0], q[1] - P[who][1]))
        others += [q for q in L if q is not me0]
    if not others:
        return False

    def dist(v):                                              # 吹き出しの四角から顔の中心までの近さ
        fx, fy = v[0] * W, v[1] * H
        x0, y0, x1, y1 = b or (x, y, x + im.width, y + im.height)
        return math.hypot(max(x0 - fx, 0, fx - x1), max(y0 - fy, 0, fy - y1))
    def mid(v):                                               # 吹き出しの中心から顔までの距離
        x0, y0, x1, y1 = b or (x, y, x + im.width, y + im.height)
        return math.hypot((x0 + x1) / 2 - v[0] * W, (y0 + y1) / 2 - v[1] * H)
    me, mm = dist(P[who]), mid(P[who])
    return any(dist(v) < me * 0.95 or mid(v) < mm * (1.15 if c.get("img") in STRICT_SIDE else 0.8) for v in others)


def conflicts(els, c, pos):
    """枠どうし・顔・画面の外との、目につく重なりの面積。話す人とちがう側に出た吹き出しも数える。"""
    bx = []
    for _, im, x, y in els:
        b = im.info.get("body", (0, 0, im.width, im.height))    # しっぽの分は数えない
        bx.append((x + b[0], y + b[1], x + b[2], y + b[3]))
    fc = face_boxes(c, pos, -8)

    def ov(a, b):
        return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    n = 0
    for i, b in enumerate(bx):
        n += sum(ov(b, q) for q in bx[:i]) + sum(ov(b, f) for f in fc)
        if b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > H:
            n += 99999
    n += sum(2600 for (_, im, x, y), b in zip(els, bx) if wrong_side(im, x, y, c, pos, b))
    return n


PAGE_MAX = 4        # 1度に出しておく枠の数の上限


def layout(c, pos, fb=1.0):
    """[(出る時刻, img, x, y, 消える時刻)]。文字を大きくした分、枠が入りきらなくなったら、
    前の枠を消して、新しいページとして置き直す（重ねない・顔を隠さない）。"""
    items = []
    for it in c["items"]:
        if "text" not in it or "who" not in it:
            continue
        seg = it["text"].split("/")
        if len(seg) >= 4 and "d" in it:                       # 長いセリフが1人分でも置けないときは、2つに分けて順に出す
            one = place_best(dict(c, items=[it]), pos, fb)
            if conflicts(one, c, pos) > 1500:
                n = [len(x) for x in seg]
                k = min(range(1, len(seg)), key=lambda j: abs(sum(n[:j]) - sum(n) / 2) - (6 if seg[j - 1][-1:] == "。" else 0))
                r = sum(n[:k]) / sum(n)
                items += [dict(it, text="/".join(seg[:k]), d=it["d"] * r),
                          dict(it, text="/".join(seg[k:]), t=it["t"] + it["d"] * r, d=it["d"] * (1 - r))]
                continue
        items.append(it)
    pages, cur = [], []
    for it in items:
        if cur:
            tr = cur + [it]
            if len(tr) > (1 if str(c.get("img")).startswith("MAP") else PAGE_MAX) or conflicts(place(dict(c, items=tr), pos, fb), c, pos) > 2500:
                pages.append(cur)
                cur = [it]
                continue
        cur = cur + [it]
    if cur:
        pages.append(cur)
    out = []
    for i, pg in enumerate(pages):
        end = pages[i + 1][0]["t"] if i + 1 < len(pages) else 1e9
        out += [(*tail(e, c, pos), end) for e in place_best(dict(c, items=pg), pos, fb)]
    return out


def tail(e, c, pos):
    """吹き出しに、話している人のほうを向いた、しっぽをつける（だれのセリフか、ひと目でわかるように）。"""
    t, im, x, y = e
    v = pos.get(c.get("img"), {}).get(im.info.get("who"))
    if not v:
        return e
    fx, fy = v[0] * W, v[1] * H + 30
    cx, cy = x + im.width / 2, y + im.height / 2
    dx, dy = fx - cx, fy - cy
    D = math.hypot(dx, dy)
    if D < 60:
        return e
    ux, uy = dx / D, dy / D
    al = np.array(im.getchannel("A"))
    r = 0
    while r < D:                                             # 中心から顔のほうへ進んで、線の外に出る所
        px, py = int(im.width / 2 + ux * r), int(im.height / 2 + uy * r)
        if not (0 <= px < im.width and 0 <= py < im.height) or al[py, px] < 120:
            break
        r += 2
    L = min(58, D - r - 70)
    if L < 16:
        return e
    M, ss = 70, 3
    cv = Image.new("RGBA", ((im.width + 2 * M) * ss, (im.height + 2 * M) * ss), (255, 255, 255, 0))
    ox, oy = M + im.width / 2, M + im.height / 2
    b0, hw = r - 9, 21
    A = (ox + ux * b0 - uy * hw, oy + uy * b0 + ux * hw)
    B = (ox + ux * b0 + uy * hw, oy + uy * b0 - ux * hw)
    T = (ox + ux * (r + L), oy + uy * (r + L))
    d = ImageDraw.Draw(cv)
    S = lambda q: (q[0] * ss, q[1] * ss)
    d.polygon([S(A), S(T), S(B)], fill=(255, 255, 255, 255))
    d.line([S(A), S(T), S(B)], fill=(25, 25, 25, 255), width=3 * ss, joint="curve")
    cv = cv.resize((im.width + 2 * M, im.height + 2 * M), Image.LANCZOS)
    out = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    out.alpha_composite(im, (M, M))
    out.alpha_composite(cv)
    bb = out.getbbox()
    if x - M + bb[0] < 0 or y - M + bb[1] < 0 or x - M + bb[2] > W or y - M + bb[3] > H:
        return e
    o2 = out.crop(bb)
    o2.info.update(who=im.info.get("who"), body=(M - bb[0], M - bb[1], M - bb[0] + im.width, M - bb[1] + im.height))
    return t, o2, x - M + bb[0], y - M + bb[1]


def place_best(c, pos, fb):
    """ふつうに置いて重なるときは、列の長さ・枠の上下・文字の大きさ（54→48 まで）を変えて、重ならない置き方をさがす。"""
    global NARR_FS, BUB_FS
    keep = (NARR_FS, BUB_FS, PACK[0])
    best = None
    try:
        for fs in (keep[0], 51, 48):
            for pk in (9, 12, 7, 5):
                NARR_FS = BUB_FS = fs
                PACK[0] = pk
                els = place(c, pos, fb)
                for low in (False, True):
                    e2 = els
                    if low:                                   # 語り枠を下の段へ
                        ns = [it["t"] for it in c["items"] if it["who"] == "N"]
                        if not ns:
                            continue
                        e2 = [(t, im, x, H - im.height - 30 if t in ns else y) for t, im, x, y in els]
                    k = conflicts(e2, c, pos)
                    if k <= 1500:
                        return e2
                    if best is None or k < best[0]:
                        best = (k, e2)
    finally:
        NARR_FS, BUB_FS, PACK[0] = keep
    return best[1]


def place(c, pos, fb=1.0):
    """1ページ分の字幕・吹き出しの置き場所を決める。[(t, img, x, y)]"""
    els, boxes = [], []
    xr = W - 26
    hpos = pos.get(c.get("img"), {})
    nb = {}
    # 1回目：語り枠（右から順に並ぶ）を先に全部置く。face_box がある回は、顔にかからないよう列ごと左へずらす
    nxs = iter(narr_xs(c, pos, fb))
    for it in c["items"]:
        if it.get("who") == "N" and "text" in it:
            im = narr_box(it["text"])
            x, y = next(nxs), 22
            boxes.append((x, y, x + im.width, y + im.height))
            els.append((it["t"], im, x, y))
    # 2回目：吹き出しを、語り枠と顔を避けて置く
    for it in c["items"]:
        if "say" not in it or "text" not in it or it["who"] == "N":
            continue
        else:
            im = bubble(it["text"])
            hp = hpos.get(it["who"], [0.5, 0.3])
            hx, hy = hp[0], hp[1]
            off = hp[2] if len(hp) > 2 else 1.0  # 顔が大きい絵（アップ）は顔から離す
            k = nb.get(it["who"], 0)
            nb[it["who"]] = k + 1
            # 顔（全員分）は避ける場所
            faces = face_boxes(c, pos, 18, fb)
            im.info["who"] = it["who"]
            side = 1 if hx < 0.5 else -1
            px = hx * W + side * (105 * off + 40 + im.width / 2)   # 好ましい中心（顔の横）
            py = hy * H

            def overlap(x, y):
                a = 0
                for bx in boxes + faces:
                    ox = min(x + im.width, bx[2]) - max(x, bx[0])
                    oy = min(y + im.height, bx[3]) - max(y, bx[1])
                    if ox > 0 and oy > 0:
                        a += ox * oy
                return a
            best = None
            for dx in range(-1100, 1101, 40):
                for dy in range(-600, 601, 40):
                    cx, cy = px + dx * side, py + dy
                    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
                    if x < 10 or y < 14 or x + im.width > W - 10 or y + im.height > H - 14:
                        continue
                    cost = overlap(x, y) * 50 + abs(dx) + abs(dy) * 1.3 + (400 if dx < -60 else 0)
                    if best is not None and cost >= best[0]:
                        continue
                    if wrong_side(im, x, y, c, pos):
                        cost += 60000
                    if best is None or cost < best[0]:
                        best = (cost, x, y)
            _, x, y = best
            boxes.append((x, y, x + im.width, y + im.height))
            els.append((it["t"], im, x, y))
    return els


def find_clips(ep, iid):
    """MiniMax H3 などで作った動画クリップ。<ID>.mp4 に、続きの <ID>_b.mp4, <ID>_c.mp4 … をつなげて使う。"""
    d = os.path.join(ep, "clips")
    out = []
    if not iid or not os.path.isdir(d):
        return out
    for suf in [""] + ["_" + ch for ch in "bcdefgh"]:
        p = os.path.join(d, f"{iid}{suf}.mp4")
        if os.path.exists(p):
            out.append(p)
        elif suf:
            break
    return out


_clip_cache = {}


class ClipReader:
    """クリップを fps のコマに直して、1コマずつ順に読む（ディスクに生データを置かない）。
    1920x1080 より少し大きめ（ズーム用）。前に戻るときだけ、最初から読み直す。"""

    def __init__(self, paths, fps):
        self.paths, self.fps = paths, fps
        self.BW, self.BH = int(W * 1.06), int(H * 1.06)
        dur = 0.0
        for p in paths:
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", p], capture_output=True, text=True)
            dur += float(r.stdout.strip() or 0)
        self.n = int(dur * fps)
        self.proc, self.pos, self.last = None, -1, None

    def __len__(self):
        return self.n

    def _open(self):
        self.close()
        inp = []
        for p in self.paths:
            inp += ["-i", p]
        k = len(self.paths)
        fc = "".join(f"[{j}:v]" for j in range(k)) + f"concat=n={k}:v=1:a=0," \
             f"fps={self.fps},scale={self.BW}:{self.BH}:force_original_aspect_ratio=increase,crop={self.BW}:{self.BH}[v]"
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", *inp, "-filter_complex", fc, "-map", "[v]",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.pos = -1

    def close(self):
        if self.proc:
            self.proc.stdout.close()
            self.proc.kill()
            self.proc.wait()
            self.proc = None

    def __getitem__(self, k):
        if self.last is not None and k == self.pos:
            return self.last                   # 同じコマ（最後まで読んで止めたあとも、ここで返す）
        if self.proc is None or k < self.pos:
            self._open()
        sz = self.BW * self.BH * 3
        while self.pos < k:
            b = self.proc.stdout.read(sz)
            if len(b) < sz:
                self.close()                   # 最後まで読んだら、すぐ止める
                break
            self.last = np.frombuffer(b, np.uint8).reshape(self.BH, self.BW, 3)
            self.pos += 1
        return self.last


def load_clip(paths, fps):
    return ClipReader(paths, fps)


MOTIONS = ["zin", "left", "up", "zout", "right", "down"]


class CutRenderer:
    def __init__(self, ep, cfg, pos, desc, cuts, i, need_prev=True):
        self.c = c = cuts[i]
        self.cfg = cfg
        self.fps = cfg["fps"]
        if "slide" in c:
            d = c["data"]
            n = len(d.get("rows") or d.get("items")) + (1 if "total" in d else 0)
            self.slides = [slide_image(ep, d, s) for s in range(n + 1)]
            self.steps = [(it["t"], it["step"]) for it in c["items"] if "step" in it]
            self.els = []
            self.bg = None
        else:
            self.slides = None
            self.clip = None
            self.scale = cfg.get("pan_scale", 1.12) if cfg.get("pan") else 1.06
            self.zamt = cfg.get("zoom_amount", 0.05)
            self.bg = load_bg(ep, c["img"], desc.get(c["img"], ""), scale=self.scale)
            self.els = layout(c, pos, cfg.get("face_box", 1.0))
            run = [x for x in cuts if x["run"] == c["run"]]
            self.rs, self.re = run[0]["vs"], run[-1]["ve"]
            self.zin = (c["run"] % 2 == 0)
            self.motion = MOTIONS[c["run"] % len(MOTIONS)] if cfg.get("pan") else ("zin" if self.zin else "zout")
            cl = find_clips(ep, c["img"]) if cfg.get("clips", True) else []
            self.clip = load_clip(cl, self.fps) if cl else None
        self.prev = None
        if need_prev and i > 0 and c["new_img"]:
            # 前の cut の最後のコマ（前の cut のさらに前はたどらない。クリップを読む ffmpeg はすぐ止める）
            p = CutRenderer(ep, cfg, pos, desc, cuts, i - 1, need_prev=False) if cuts[i - 1].get("img") or cuts[i - 1].get("slide") else None
            self.prev = p.frame(cuts[i - 1]["ve"] - 1e-3) if p else None
            if p is not None and getattr(p, "clip", None) is not None:
                p.clip.close()
        elif i > 0 and not c["new_img"]:
            # 同じ絵：前の cut の字幕が消えたところから
            self.prev = None

    def base(self, t):
        if self.slides is not None:
            s = 0
            for tt, st in self.steps:
                if t >= tt:
                    s = st
            return self.slides[s].copy().convert("RGBA")
        p = (t - self.rs) / max(self.re - self.rs, 1e-3)
        p = min(max(p, 0), 1)
        p = p * p * (3 - 2 * p)
        src = self.bg
        if self.clip is not None and len(self.clip):
            k = int((t - self.rs) * self.fps)
            k = min(max(k, 0), len(self.clip) - 1)
            src = Image.fromarray(np.asarray(self.clip[k]))
            # 動画が終わったあとは、最後のコマをゆっくり寄せて続ける
            clen = len(self.clip) / self.fps
            hold = max(0.0, (t - self.rs) - clen)
            rest = max(self.re - self.rs - clen, 1e-3)
            q = min(hold / rest, 1.0)
            z = 1.0 + 0.03 * q
            BW, BH = src.size
            k0 = 1.0 if str(self.c.get("img")).startswith("MAP") else 1.06   # 地図は端の札と出典が切れないよう、全体を映す
            cw, ch = W * (BW / W) / (k0 * z), H * (BH / H) / (k0 * z)
            box = (BW / 2 - cw / 2, BH / 2 - ch / 2, BW / 2 + cw / 2, BH / 2 + ch / 2)
            return src.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")
        BW, BH = src.size
        m = self.motion
        if m in ("zin", "zout"):
            z = 1.0 + self.zamt * (p if m == "zin" else 1 - p)
            # 寄り・引き：pan のときは絵の全体から zoom_amount だけ寄る（第1話は従来どおり）
            if self.cfg.get("pan"):
                cw, ch = BW / z, BH / z
            else:
                cw, ch = BW / (self.scale * z), BH / (self.scale * z)
            cx, cy = BW / 2, BH / 2
        else:
            # 上下左右にゆっくり動かす（余白の範囲で）
            cw, ch = W, H
            mx, my = (BW - W) / 2, (BH - H) / 2
            d = (p - 0.5) * 2 * 0.9
            cx = BW / 2 + (d * mx if m == "right" else -d * mx if m == "left" else 0)
            cy = BH / 2 + (d * my if m == "down" else -d * my if m == "up" else 0)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return src.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")

    def frame(self, t):
        im = self.base(t)
        for (t0, e, x, y, t1) in self.els:
            if t < t0 - 0.02 or t >= t1 - 0.02:
                continue
            a = min(1.0, (t - t0 + 0.02) / 0.18)
            if a < 1:
                e2 = e.copy()
                e2.putalpha(e.getchannel("A").point(lambda v: int(v * a)))
                im.alpha_composite(e2, (x, y))
            else:
                im.alpha_composite(e, (x, y))
        im = im.convert("RGB")
        xf = self.cfg["xfade"]
        if self.prev is not None and t < self.c["vs"] + xf:
            a = (t - self.c["vs"]) / xf
            im = Image.blend(self.prev, im, min(max(a, 0), 1))
        return im


def cut_hash(ep, c, pos):
    h = hashlib.sha1()
    h.update(VERSION.encode())
    h.update(json.dumps({k: c.get(k) for k in ("img", "slide", "items", "vs", "ve", "new_img", "run")}, ensure_ascii=False, sort_keys=True).encode())
    h.update(json.dumps([pos.get(c.get("img"), {}), FACES.get(c.get("img"))]).encode())
    if c.get("data"):                             # スライドの中身（文字の大きさなど）が変わったら作り直す
        h.update(json.dumps(c["data"], ensure_ascii=False, sort_keys=True).encode())
    if CFG_FACE_BOX.get("v", 1.0) != 1.0:
        h.update(str(CFG_FACE_BOX["v"]).encode())
        nx = narr_xs(c, pos, CFG_FACE_BOX["v"])
        if nx != narr_xs(c, pos):                 # 語り枠をずらした cut だけ作り直す
            h.update(("nx" + ",".join(map(str, nx))).encode())
    for iid in [c.get("img"), (c.get("data") or {}).get("bg")]:
        if iid:
            p = find_image(ep, iid)
            h.update((p + str(os.path.getmtime(p))).encode() if p else b"none")
    for p in find_clips(ep, c.get("img")):
        h.update((p + str(os.path.getmtime(p))).encode())
    return h.hexdigest()[:10]


def render_cut(ep, cfg, pos, desc, cuts, i, segdir):
    c = cuts[i]
    hsh = cut_hash(ep, c, pos) + ("p" if cfg.get("pan") else "")
    out = os.path.join(segdir, f"{i:03d}_{hsh}.mp4")
    if os.path.exists(out):
        return out, False
    for f in os.listdir(segdir):
        if f.startswith(f"{i:03d}_"):
            os.remove(os.path.join(segdir, f))
    r = CutRenderer(ep, cfg, pos, desc, cuts, i)
    fps = cfg["fps"]
    tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-g", str(fps * 2), tmp], stdin=subprocess.PIPE)
    for f in range(c["f0"], c["f1"]):
        p.stdin.write(r.frame(f / fps).tobytes())
    p.stdin.close()
    p.wait()
    if getattr(r, "clip", None) is not None:   # クリップを読む ffmpeg を必ず止める（残すとメモリが足りなくなる）
        r.clip.close()
    os.replace(tmp, out)
    return out, True


# ---------------------------------------------------------------- 音
def read_wav(path):
    with wave.open(path) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch == 2:
        a = a.reshape(-1, 2).mean(1)
    if sr != 48000:
        a = np.interp(np.arange(0, len(a), sr / 48000), np.arange(len(a)), a).astype(np.float32)
    return a


def decode(path, sr=48000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def make_audio(ep, tl, cfg, out):
    sr = 48000
    n = int(tl["duration"] * sr) + sr
    mix = np.zeros((n, 2), np.float32)
    for c in tl["cuts"]:
        for it in c["items"]:
            if "wav" in it:
                a = read_wav(os.path.join(ep, it["wav"])) * 0.95
                s = int(it["t"] * sr)
                mix[s:s + len(a)] += a[:, None]
    # 効果音（script の「! 名前 [dB]」）。ピークを 0.35×10^(dB/20) にそろえる
    sed = os.path.join(HERE, cfg.get("se_dir", "../se"))
    for c in tl["cuts"]:
        for it in c["items"]:
            if "se" in it:
                f = next((os.path.join(sed, it["se"] + e) for e in (".mp3", ".wav") if os.path.exists(os.path.join(sed, it["se"] + e))), None)
                if not f:
                    print("効果音が見つからない:", it["se"])
                    continue
                a = decode(f)
                a *= 0.35 * 10 ** (it.get("db", 0.0) / 20) / max(np.abs(a).max(), 1e-6)
                s = int(it["t"] * sr)
                e = min(n, s + len(a))
                mix[s:e] += a[:e - s]
    # BGM（bgm_plan）：章ごとに曲を決め、ループ仕様の曲はすき間なくくり返す。曲の切りかえは数秒かけて重ねる
    plan = cfg.get("bgm_plan")
    if plan:
        end = int(tl["duration"] * sr)
        chs = {c["chapter"]: c["start"] for c in tl["cuts"] if c.get("chapter")}
        starts = [0 if p.get("from") is None else int((chs[p["from"]] - 0.45) * sr) for p in plan] + [end]
        xf = int(cfg.get("bgm_xfade", 3.0) * sr)
        vo = np.abs(mix[:, 0])
        frm = vo[:len(vo) // 4800 * 4800].reshape(-1, 4800)
        rms = np.sqrt((frm ** 2).mean(1))
        speech = np.percentile(rms[rms > 1e-3], 90)
        bgm = np.zeros((n, 2), np.float32)
        for k, p in enumerate(plan):
            a = decode(os.path.join(HERE, "..", "bgm", p["file"]))
            s0, s1 = max(0, starts[k] - (xf // 2 if k else 0)), min(n, starts[k + 1] + xf // 2)
            seg = np.zeros((s1 - s0, 2), np.float32)
            pos, lx = 0, int(0.03 * sr)
            while pos < len(seg):
                b = a.copy()
                b[:lx] *= np.linspace(0, 1, lx)[:, None]
                b[-lx:] *= np.linspace(1, 0, lx)[:, None]
                e = min(len(seg), pos + len(b))
                seg[pos:e] += b[:e - pos]
                pos += len(a) - lx
            # 音量：声の大きいところ（上位10%）から bgm_rel_db 下げる
            r = np.sqrt((seg ** 2).mean())
            seg *= speech * 10 ** (cfg.get("bgm_rel_db", -22) / 20) / max(r, 1e-6)
            if k:
                seg[:xf] *= np.linspace(0, 1, xf)[:, None]
            if k + 1 < len(plan):
                seg[-xf:] *= np.linspace(1, 0, xf)[:, None]
            bgm[s0:s1] += seg
        fi = int(1.0 * sr)
        bgm[:fi] *= np.linspace(0, 1, fi)[:, None]
        fo = int(4 * sr)
        bgm[end - fo:end] *= np.linspace(1, 0, fo)[:, None]
        bgm[end:] = 0
        mix += bgm
    songs = [os.path.join(HERE, "..", "bgm", s) for s in cfg.get("bgm_list", [])] if not plan else []
    if songs:
        bgm = np.zeros((n, 2), np.float32)
        pos, k, xf = 0, 0, 2 * sr
        while pos < n:
            a = decode(songs[k % len(songs)])
            fade = np.linspace(0, 1, xf)[:, None]
            a[:xf] *= fade
            a[-xf:] *= fade[::-1]
            e = min(n, pos + len(a))
            bgm[pos:e] += a[:e - pos]
            pos += len(a) - xf
            k += 1
        g = 10 ** (cfg.get("bgm_db", -20) / 20)
        bgm *= g
        fi = int(1.5 * sr)
        bgm[:fi] *= np.linspace(0, 1, fi)[:, None]
        fo = int(4 * sr)
        end = int(tl["duration"] * sr)
        bgm[end - fo:end] *= np.linspace(1, 0, fo)[:, None]
        bgm[end:] = 0
        mix += bgm
    # 効果音：冒頭の時計の秒針
    if cfg.get("clock", True):
        tick = np.zeros(int(0.05 * sr), np.float32)
        tt = np.arange(len(tick)) / sr
        # 低く短い「コッ」という木の音（高い音は耳ざわりなので避ける）
        f1 = cfg.get("clock_hz", 700)
        tick = (np.sin(2 * np.pi * f1 * tt) * np.exp(-tt * 140) + 0.4 * np.sin(2 * np.pi * f1 * 0.5 * tt) * np.exp(-tt * 90)) * cfg.get("clock_gain", 0.12)
        first_voice = min(it["t"] for c in tl["cuts"] for it in c["items"] if "t" in it)
        tsec = 0.4
        while tsec < first_voice + 3.5:
            s = int(tsec * sr)
            g = 1.0 if tsec < first_voice else max(0, 1 - (tsec - first_voice) / 3.5)
            mix[s:s + len(tick)] += (tick * g)[:, None]
            tsec += 1.0
    peak = np.abs(mix).max()
    if peak > 0.98:
        mix *= 0.98 / peak
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- main
def main():
    ep = os.path.join(HERE, sys.argv[1])
    tl, cfg, pos, desc, cuts = load(ep)
    CFG_FACE_BOX["v"] = cfg.get("face_box", 1.0)
    segdir = os.path.join(ep, "seg")
    os.makedirs(segdir, exist_ok=True)
    args = sys.argv[2:]
    if args[:1] == ["--still"]:
        i, t = int(args[1]), float(args[2])
        r = CutRenderer(ep, cfg, pos, desc, cuts, i)
        out = os.path.join(ep, f"still_{i:03d}.png")
        r.frame(cuts[i]["vs"] + t).save(out)
        print(out)
        return
    if args[:1] == ["--audio"]:
        make_audio(ep, tl, cfg, os.path.join(ep, "audio.wav"))
        return
    rng = range(len(cuts))
    if args[:1] == ["--only"]:
        a, _, b = args[1].partition("-")
        rng = range(int(a), int(b or a) + 1)
    segs = []
    for i in rng:
        out, made = render_cut(ep, cfg, pos, desc, cuts, i, segdir)
        segs.append(out)
        if made:
            print(f"cut {i}/{len(cuts)-1} 書き出し {cuts[i]['f1']-cuts[i]['f0']} フレーム", flush=True)
    lst = os.path.join(ep, "seg_list.txt")
    open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    video = os.path.join(ep, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video], check=True)
    audio = os.path.join(ep, "audio.wav")
    make_audio(ep, tl, cfg, audio)
    t0 = cuts[rng.start]["vs"]
    final = os.path.join(ep, "final.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ss", str(t0), "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11",
                    "-shortest", final], check=True)
    print(final)


if __name__ == "__main__":
    main()
