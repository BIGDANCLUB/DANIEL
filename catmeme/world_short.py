"""「日本vs海外」型・「会社員の1日」型・「左右くらべ（日本／世界）」型の1分ショート（縦 1080x1920）。
10/24 ユーザー提供の参考動画4本（税金格差・有給の反応・定時で帰る予定・地震の反応）の作りをまねる。長さは厳密に 59.9 秒。
土台は income_short.py（猫のステッカー・黒い帯・音）。ここでは足りない部品を足す。

- 帯：行ごとに色を分けられる（「日本」赤・「vs」白・「海外」水色 など）。rich_band()
- 札：赤（国・時刻）／黄（フランス）／オレンジ（アメリカ）／白地オレンジ枠（震度）。小さい国旗も付けられる
- セリフ：*ここ* と書いた所だけ赤くなる
- カット：solo（1匹だけ）／talk（2匹・左右どちらにも役名）／phone（スマホのトーク画面）／split（左右くらべ）
- 下のすきま（SAFE_BOTTOM=1540 より下）と右のはしには、説明の箱を置かない（ショートの決まり）
使い方は short_25a_tax.py など
"""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import income_short as I
import render as R
import story_style as S

W, H = I.W, I.H
WHITE, BLACK, RED, YELLOW = I.WHITE, I.BLACK, I.RED, I.YELLOW
CYAN, GREEN, ORANGE, BLUE = (40, 200, 255), (60, 220, 60), (255, 140, 0), (20, 40, 230)
SAFE_BOTTOM = 1540
_PIC = {}
SHIFT_Y = 150   # 画面ぜんたいを下にずらす量（11/15 ユーザー指定・タイトル帯1行ぶん）
HERE = I.HERE
for _d in ("25_world", "19_inawashiro", "18_semicon"):
    _p = os.path.join(HERE, "backgrounds", _d)
    if _p not in I.BGS:
        I.BGS.insert(0, _p) if _d == "25_world" else I.BGS.append(_p)

# ChatGPT で作ってもらう背景（scripts/25_world_bg_prompts.md）。届くまでは手もちの絵で代わりにする
STANDIN = {"bg113_fuji_town": "bg59_sakura_park", "bg114_singapore_bay": "bg44_world_map",
           "bg115_japan_diet": "bg84_courthouse", "bg116_paris_assembly": "bg104_supreme_court",
           "bg117_paris_office": "bg78_agency_office", "bg118_us_capitol": "bg84_courthouse",
           "bg119_us_office": "bg01_us_ai_office"}


def bg_name(n):
    try:
        I.bg_path(n)
        return n
    except FileNotFoundError:
        if n in STANDIN:
            return STANDIN[n]
        # ほかの動画用に届いた背景も使えるように（11/2）
        import glob
        for d in sorted(glob.glob(os.path.join(HERE, "backgrounds", "*"))):
            if os.path.isdir(d) and d not in I.BGS and glob.glob(os.path.join(d, n + ".*")):
                I.BGS.append(d)
                return n
        raise


def cover(name, blur=0, dark=0.0):
    im = I.cover(bg_name(name))
    if blur:
        im = cv2.GaussianBlur(im, (0, 0), blur)
    if dark:
        im = im * (1 - dark)
    return im


# ---- 文字 ----

def segs_of(t, base, hi=RED):
    """「*ここ*」だけ色を変える → [(文字, 色), ...]。"""
    out, on = [], False
    for i, part in enumerate(t.split("*")):
        if part:
            out.append((part, hi if on else base))
        on = not on
    return out


EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def _is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF


def _emoji(ch, h):
    """絵文字は Noto Color Emoji で描いて貼る（11/7）。"""
    f = ImageFont.truetype(EMOJI_FONT, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)


def _pieces(s):
    """文字列を「ふつうの文字のかたまり」と「絵文字1つ」に分ける。"""
    out, buf = [], ""
    for ch in s:
        if _is_emoji(ch):
            if buf:
                out.append(buf)
            buf = ""
            out.append(ch)
        elif ord(ch) in (0xFE0F, 0x200D):
            continue
        else:
            buf += ch
    if buf:
        out.append(buf)
    return out


def rich(lines, size, stroke=0, stroke_col=BLACK, max_w=W - 50, lh=1.18):
    """lines = [[(文字, 色), ...], ...]。行ごとに真ん中そろえ。はみ出すときは小さくする。絵文字も使える（11/7）。"""
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))

    def plen(p, f, size):
        return size * 1.05 if len(p) == 1 and _is_emoji(p) else d0.textlength(p, font=f)
    while True:
        f = I.font(size)
        ws = [sum(plen(p, f, size) for s, _ in ln for p in _pieces(s)) for ln in lines]
        if max(ws) + stroke * 2 <= max_w or size < 30:
            break
        size -= 3
    h = int(size * lh)
    im = Image.new("RGBA", (int(max(ws)) + stroke * 2 + 10, h * len(lines) + stroke * 2 + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (ln, w) in enumerate(zip(lines, ws)):
        x = (im.width - w) / 2
        for s, col in ln:
            for p in _pieces(s):
                if len(p) == 1 and _is_emoji(p):
                    e = _emoji(p, int(size * 0.92))
                    im.alpha_composite(e, (int(x + size * 0.06), int(stroke + 4 + i * h + size * 0.12)))
                else:
                    d.text((x, stroke + 4 + i * h), p, font=f, fill=col, stroke_width=stroke, stroke_fill=stroke_col)
                x += plen(p, f, size)
    return im.crop(im.getbbox())


def say_img(t, size=80, base=WHITE, stroke=7):
    return rich([segs_of(ln, base) for ln in t.split("\n")], size, stroke=stroke, max_w=W - 60)


def rich_band(rows, y0, y1):
    """上の黒い帯。rows = [(行のマークアップ, 文字の大きさ, 縁の色, 中心のy), ...]。
    行のマークアップは「{r}日本{w}vs{c}海外」のように {色} で色を切りかえる。"""
    cols = dict(r=RED, w=WHITE, c=CYAN, y=YELLOW, g=GREEN, k=BLACK, b=BLUE)
    im = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 255))
    for mk, size, sc, cy in rows:
        segs, col = [], WHITE
        for part in mk.split("{")[0:]:
            if not part:
                continue
            if "}" in part:
                key, txt = part.split("}", 1)
                col = cols[key]
            else:
                txt = part
            if txt:
                segs.append((txt, col))
        t = rich([segs], size, stroke=4, stroke_col=sc, max_w=W - 170)   # スマホで左右が少し切れるので余白をとる（10/26）
        im.alpha_composite(t, ((W - t.width) // 2, int(cy - y0 - t.height / 2)))
    return im


def tag_img(t, style="red", flag=None, size=104):
    """区切りの札。"""
    fill, fg, border, sc = dict(red=(RED, WHITE, WHITE, (150, 0, 0)), yellow=(YELLOW, BLACK, None, None),
                                orange=(ORANGE, BLACK, None, None), time=(RED, WHITE, WHITE, (150, 0, 0)),
                                shindo=(WHITE, RED, ORANGE, None))[style]
    tx = rich([[(t, fg)]], size, stroke=3 if sc else 0, stroke_col=sc or BLACK)
    fl = S.flag_img(flag, h=int(size * 0.72)) if flag else None
    inner = tx.width + (fl.width + 22 if fl else 0)
    bw = 12 if style == "shindo" else 6
    im = Image.new("RGBA", (max(inner + 80, 320), int(size * 1.36)), (border or fill) + (255,))
    ImageDraw.Draw(im).rectangle((bw, bw, im.width - bw - 1, im.height - bw - 1), fill=fill)
    x = (im.width - inner) // 2
    if fl:
        im.alpha_composite(fl.convert("RGBA"), (x, (im.height - fl.height) // 2))
        x += fl.width + 22
    im.alpha_composite(tx, (x, (im.height - tx.height) // 2))
    return im


# ---- カット ----

def _cat(a, x, h, w, bottom, label=None, mute=True):
    return dict(a=a, x=x, h=h, w=w, bottom=bottom, label=label, mute=mute)


def solo(bg, tag, say, cat, label=None, lines=False, dur=2.5, se=None, scale=1.0, tag_style="red", flag=None, big_say=False, **extra):
    """1匹だけ（真ん中に大きく）。lines=True で白い集中線。"""
    c = dict(kind="solo", bg=bg, tag=tag, say=say, tag_style=tag_style, flag=flag, lines=lines, big_say=big_say, dur=dur,
             fixed=True, no_pop=True, cats=[_cat(cat, 540, 860 * scale, 900 * scale, 1600, label, mute=False)], **extra)
    if se:
        c["se"] = se
    return c


def talk(bg, tag, say, left, right, who="R", llabel=None, rlabel=None, dur=2.5, se=None, lscale=1.0, rscale=1.0,
         tag_style="red", flag=None, **extra):
    """2匹の会話。しゃべる側（who）の猫だけ音を出す。役名は左右どちらにも付けられる。"""
    cats = [_cat(left, 300, 860 * lscale, 640 * lscale, 1580, llabel, mute=who != "L"),
            _cat(right, 780, 860 * rscale, 640 * rscale, 1580, rlabel, mute=who != "R")]
    c = dict(kind="talk", bg=bg, tag=tag, say=say, tag_style=tag_style, flag=flag, cats=cats, dur=dur, fixed=True, no_pop=True, **extra)
    if se:
        c["se"] = se
    return c


def phone(bg, tag, msgs, cat=None, say=None, dur=3.0, se="pikon", friend_icon="meow_gray_white_kitten", me_icon="huh_huh_cat"):
    """スマホのトーク画面（水色の画面・緑の枠のふきだし）。msgs = [(\"friend\"|\"me\", 文, 時刻), ...]。手前に猫。"""
    return dict(kind="phone", bg=bg, tag=tag, msgs=msgs, say=say, tag_style="red", flag=None, dur=dur, fixed=True, no_pop=True,
                se=se, icons=dict(friend=friend_icon, me=me_icon), say_y=1010,
                cats=[_cat(cat, 360, 640, 620, 1590, None, mute=False)] if cat else [],
                props=[("phone", 610, 1220, 190)] if cat else [])


def split(bg, tag, left=None, right=None, cap=None, cap_side="R", sound="R", dur=3.2, se=None, cap_full=False):
    """左右くらべ：左「日本」右「世界」。cap は下の緑の枠の説明（cap_side の側に出す）。sound の側の猫だけ鳴く。"""
    cats = []
    if left:
        cats.append(_cat(left, 275, 600, 500, 1290, None, mute=sound != "L"))
    if right:
        cats.append(_cat(right, 805, 600, 500, 1290, None, mute=sound != "R"))
    c = dict(kind="split", bg=bg, tag=tag, cap=cap, cap_side=cap_side, cap_full=cap_full, tag_style="shindo", flag=None, cats=cats, dur=dur,
             fixed=True, no_pop=True, say=None)
    if se:
        c["se"] = se
    return c


# ---- 描画 ----

FANCY_FONT = os.path.join(HERE, "fonts", "GreatVibes-Regular.ttf")   # おしゃれな筆記体（OFL・11/16 ショート110）


def fancy_box(t, col=None, size=92):
    """「{fancy}Congratulations」のように書くと、白地の枠に筆記体（金色・こげ茶のふち）で出す（11/16 ユーザー指定）。
    11/29：col を渡すとその色（右＝世界は赤のルール）・改行（\n）にも対応（ショート156「oh my / goodness」）。"""
    f = ImageFont.truetype(FANCY_FONT, size)
    fill, sf = (col, (90, 20, 20)) if col else ((196, 150, 40), (90, 50, 10))
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    l, tp, r, bt = [int(v) for v in d0.multiline_textbbox((0, 0), t, font=f, stroke_width=3, align="center", spacing=4)]
    tx = Image.new("RGBA", (r - l + 20, bt - tp + 20), (0, 0, 0, 0))
    ImageDraw.Draw(tx).multiline_text((10 - l, 10 - tp), t, font=f, fill=fill, stroke_width=3, stroke_fill=sf, align="center", spacing=4)
    im = Image.new("RGBA", (max(tx.width + 50, 300), tx.height + 34), GREEN + (255,))
    ImageDraw.Draw(im).rectangle((9, 9, im.width - 10, im.height - 10), fill=WHITE)
    im.alpha_composite(tx, ((im.width - tx.width) // 2, (im.height - tx.height) // 2))
    return im


def cap_box(t, full=False, col=None, size=None):
    """下の説明：白地・緑の太い枠・青い太字。full=True は横いっぱい（まとめ用・10/26）。col・size は読み上げ型（11/22）で使う。"""
    if t.startswith("{fancyc}"):   # 筆記体を字幕の色（右＝赤・左＝青）で出す（11/29 ショート156）
        return fancy_box(t[len("{fancyc}"):], col, 130)
    if t.startswith("{fancy}"):
        return fancy_box(t[len("{fancy}"):])
    tx = rich([[(ln, col or BLUE)] for ln in t.split("\n")], size or (96 if full else 76), stroke=3, stroke_col=WHITE,
              max_w=960 if (full or size) else 450, lh=1.12)
    im = Image.new("RGBA", (W - 60 if full else max(tx.width + 50, 300), tx.height + 44), GREEN + (255,))
    ImageDraw.Draw(im).rectangle((9, 9, im.width - 10, im.height - 10), fill=WHITE)
    im.alpha_composite(tx, ((im.width - tx.width) // 2, (im.height - tx.height) // 2))
    return im


EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"   # Noto Color Emoji（Apache 2.0）
_EMO = {}


def emoji_img(e, size):
    """字幕に合わせた小道具（11/23 ユーザー指定：ベンチマークの体温計・時計のような絵）。白いふち取りのステッカーにする。"""
    key = (e, size)
    if key not in _EMO:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), e, font=f, embedded_color=True)
        im = im.crop(im.getbbox())
        k = size / max(im.size)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        a = np.asarray(im)[..., 3]
        pad = 16
        big = np.zeros((a.shape[0] + 2 * pad, a.shape[1] + 2 * pad), np.uint8)
        big[pad:-pad, pad:-pad] = a
        edge = cv2.dilate((big > 60).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
        out = Image.new("RGBA", (big.shape[1], big.shape[0]), (255, 255, 255, 0))
        out.putalpha(Image.fromarray(edge))
        out.alpha_composite(im, (pad, pad))
        _EMO[key] = out
    return _EMO[key]


def rounded(w, h, r, fill):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill)
    return im


def icon_img(name, d=120):
    """猫の顔の丸いアイコン（素材の1枚目から）。"""
    cl = R.Clip(name)
    fr, a = cl.frame(0.5)
    if getattr(cl, "cap", None) is not None:
        cl.cap.release()
    y0, y1, x0, x1 = I.clip_bbox(name)
    al = a[y0:y1, x0:x1].astype(np.float32)[..., None]
    fr = (fr[y0:y1, x0:x1].astype(np.float32) * al + 255 * (1 - al)).astype(np.uint8)   # 抜いた所は白に
    s = min(fr.shape[:2])
    cy, cx = fr.shape[0] // 3, fr.shape[1] // 2
    y = max(0, min(cy - s // 2, fr.shape[0] - s))
    x = max(0, min(cx - s // 2, fr.shape[1] - s))
    sq = cv2.resize(fr[y:y + s, x:x + s], (d, d))
    pil = Image.fromarray(sq[:, :, ::-1]).convert("RGBA")
    m = Image.new("L", (d, d), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    out = Image.new("RGBA", (d + 12, d + 12), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, d + 11, d + 11), fill=GREEN + (255,))
    out.paste(pil, (6, 6), m)
    return out


def phone_img(c):
    """スマホ（黒い角丸）＋水色の画面＋ふきだし。"""
    pw, ph = 800, 1000
    im = rounded(pw, ph, 70, (40, 40, 44, 255))
    im.alpha_composite(rounded(pw - 44, ph - 44, 52, (40, 225, 200, 255)), (22, 22))
    y = 190
    for who, t, tm in c["msgs"]:
        tx = rich([[(ln, BLACK)] for ln in t.split("\n")], 60, max_w=420, lh=1.12)
        b = Image.new("RGBA", (tx.width + 48, tx.height + 40), GREEN + (255,))
        ImageDraw.Draw(b).rectangle((8, 8, b.width - 9, b.height - 9), fill=WHITE)
        b.alpha_composite(tx, (24, 20))
        ic = icon_img(c["icons"][who], 120)
        if who == "friend":   # 相手は左、自分は右によせる
            bx, ix = 60, 60 + b.width + 16
        else:
            bx = pw - 60 - b.width
            ix = bx - 16 - ic.width
        im.alpha_composite(b, (bx, y))
        im.alpha_composite(ic, (ix, y - 20))
        tt = rich([[(tm, BLACK)]], 40)
        im.alpha_composite(tt, (bx + 10, y + b.height + 8))
        y += b.height + 90
    return im


def prop_img(kind, w):
    """小道具（絵で描く）：desk 机／tv テレビ／phone スマホ（手に持つ）。"""
    if kind == "desk":
        h = int(w * 0.62)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for x in (int(w * 0.08), int(w * 0.86)):
            d.rectangle((x, int(h * 0.2), x + int(w * 0.06), h), fill=(150, 150, 160, 255), outline=BLACK + (255,), width=4)
        d.rectangle((0, 0, w - 1, int(h * 0.24)), fill=(230, 180, 60, 255), outline=BLACK + (255,), width=5)
        return im
    if kind == "tv":
        h = int(w * 0.8)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, int(h * 0.86)), 18, fill=(70, 70, 76, 255), outline=BLACK + (255,), width=5)
        d.rectangle((int(w * 0.08), int(h * 0.08), int(w * 0.92), int(h * 0.74)), fill=(120, 200, 255, 255))
        d.rectangle((int(w * 0.35), int(h * 0.86), int(w * 0.65), h - 1), fill=(60, 60, 60, 255))
        return im
    if kind == "phone":
        h = int(w * 1.9)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.16), fill=(235, 215, 190, 255), outline=(120, 100, 80, 255), width=4)
        for i, (cx, cy) in enumerate(((0.3, 0.12), (0.3, 0.27), (0.6, 0.2))):
            r = w * 0.11
            d.ellipse((w * cx - r, h * cy - r, w * cx + r, h * cy + r), fill=(40, 40, 50, 255))
        return im
    if kind.startswith("phone:"):   # スマホの画面に赤い文字（「給料明細」「残高」など）
        im = prop_img("phone", w)
        tx = rich([[(ln, RED)] for ln in kind[6:].split("\n")], int(w * 0.42), stroke=5, stroke_col=WHITE, max_w=int(w * 2.2), lh=1.1)
        out = Image.new("RGBA", (max(im.width, tx.width) + 20, im.height), (0, 0, 0, 0))
        out.alpha_composite(im, ((out.width - im.width) // 2, 0))
        out.alpha_composite(tx, ((out.width - tx.width) // 2, int(im.height * 0.55 - tx.height / 2)))
        return out
    if kind.startswith("cloud:"):   # 考えごとの雲（白い楕円＋黒い字）
        tx = rich([[(ln, BLACK)] for ln in kind[6:].replace("@R", "").split("\n")], 64, max_w=int(w * 0.8), lh=1.15)
        h = max(int(w * 0.55), tx.height + 90)
        im = Image.new("RGBA", (w, h + 70), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((0, 0, w - 1, h - 1), fill=WHITE + (255,), outline=(60, 60, 60, 255), width=5)
        tail = ((w * 0.7, h + 18, 22), (w * 0.78, h + 52, 13)) if kind.startswith("cloud:") and "@R" in kind else \
            ((w * 0.3, h + 18, 22), (w * 0.22, h + 52, 13))
        for cx, cy, r in tail:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE + (255,), outline=(60, 60, 60, 255), width=4)
        im.alpha_composite(tx, ((w - tx.width) // 2, (h - tx.height) // 2))
        return im
    if kind.startswith("paper:"):   # 白い紙（少し傾けて・黒い字。「遅延証明書」など・10/29）
        tx = rich([[(ln, BLACK)] for ln in kind[6:].split("\n")], int(w * 0.24), max_w=int(w * 0.86), lh=1.1)
        h = max(int(w * 1.3), tx.height + 60)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w - 1, h - 1), fill=(252, 252, 246, 255), outline=(60, 60, 60, 255), width=4)
        for k in range(3):   # うすい罫線
            y_ = int(h * (0.72 + 0.08 * k))
            d.line((int(w * 0.12), y_, int(w * 0.88), y_), fill=(170, 170, 170, 255), width=3)
        im.alpha_composite(tx, ((w - tx.width) // 2, int(h * 0.12)))
        return im.rotate(-8, expand=True, resample=Image.BICUBIC)
    if kind.startswith("bar:"):   # 棒グラフの棒（"bar:高さpx:色:棒の中の文字"）。猫はこの上に立つ（10/30 昔と今の物価）
        _, hh, col, lab = kind.split(":", 3)
        hh = max(int(float(hh)), 40)
        if col in ("yellow", "cred"):   # 世帯年収のショートと同じ基調（10/30）：平らな色＋黒い太いふち。黄色に赤い字・赤に白い字
            c0, tc, sc = {"yellow": ((255, 236, 36), (228, 24, 30), WHITE), "cred": ((232, 32, 40), WHITE, BLACK)}[col]
            im = Image.new("RGBA", (w, hh), BLACK + (255,))
            ImageDraw.Draw(im).rectangle((6, 6, w - 7, hh - 7), fill=c0 + (255,))
            if lab and hh >= 90:
                tx = rich([[(lab, tc)]], min(64, hh - 20), stroke=6, stroke_col=sc, max_w=w - 24)
                im.alpha_composite(tx, ((w - tx.width) // 2, hh - tx.height - 14))
            return im
        c0 = {"blue": (70, 140, 235), "red": (235, 80, 90)}[col]
        im = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for y in range(hh):   # 上が明るいグラデーション
            k = y / max(hh - 1, 1)
            d.line((0, y, w, y), fill=tuple(int(min(255, c_ + 70) * (1 - k) + max(0, c_ - 30) * k) for c_ in c0) + (255,))
        mask = Image.new("L", (w, hh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, hh - 1), radius=min(22, hh // 2), fill=255)
        im.putalpha(mask)
        ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, hh - 1), radius=min(22, hh // 2), outline=WHITE + (255,), width=5)
        if lab and hh >= 90:
            tx = rich([[(lab, WHITE)]], min(64, hh - 20), stroke=6, stroke_col=BLACK, max_w=w - 20)
            im.alpha_composite(tx, ((w - tx.width) // 2, hh - tx.height - 12))
        return im
    if kind.startswith("tag:"):   # 役名の札（叩かれている猫などに名前を付ける・10/29）
        return I.name_tag(kind[4:])
    raise ValueError(kind)


def bubble_img(t, size=60):
    """緑の枠の白いふきだし（黒い字）。"""
    tx = rich([[(ln, BLACK)] for ln in t.split("\n")], size, max_w=720, lh=1.12)
    b = Image.new("RGBA", (tx.width + 48, tx.height + 40), GREEN + (255,))
    ImageDraw.Draw(b).rectangle((8, 8, b.width - 9, b.height - 9), fill=WHITE)
    b.alpha_composite(tx, (24, 20))
    return b


def subscribe_img(done):
    """チャンネル登録ボタン（参考の最後と同じ。赤→「登録済み」の灰色）。"""
    tx = rich([[("登録済み" if done else "チャンネル登録", WHITE)]], 84)
    im = rounded(tx.width + 90, tx.height + 50, 22, ((140, 140, 140, 255) if done else (220, 0, 20, 255)))
    im.alpha_composite(tx, ((im.width - tx.width) // 2, (im.height - tx.height) // 2))
    return im


class Renderer(I.Renderer):
    def __init__(self, c, band):
        self.c, self.band = c, band
        k = c["kind"]
        self.base = cover(c["bg"], blur=c.get("blur", 0), dark=c.get("dark", 0.0))
        if c.get("letterbox") is not None:   # 横長の絵を黒い画面のまん中に（参考「社会人1年目と2年目」の作り）
            y0 = c["letterbox"]
            im = Image.open(I.bg_path(bg_name(c["bg"]))).convert("RGB")
            k = max(W / im.width, 608 / im.height)
            im = im.resize((int(im.width * k + 0.5), int(im.height * k + 0.5)), Image.LANCZOS)
            x_, y_ = (im.width - W) // 2, (im.height - 608) // 2
            self.base = np.zeros((H, W, 3), np.float32)
            self.base[y0:y0 + 608] = np.asarray(im.crop((x_, y_, x_ + W, y_ + 608)))[:, :, ::-1].astype(np.float32) / 255
        self.foot = None
        if c.get("foot"):   # 下の白い四角の文字（「これが現実」など）
            tx = rich([[(c["foot"], BLACK)]], 84)
            self.foot = Image.new("RGBA", (tx.width + 60, tx.height + 40), (255, 255, 255, 255))
            self.foot.alpha_composite(tx, (30, 20))
        if c.get("lines"):
            I.speed_lines(self.base, W / 2, 1150)
        self.tag = tag_img(c["tag"], c.get("tag_style", "red"), c.get("flag"))
        self.tag_y = c.get("tag_y", 600)
        self.say = None
        if c.get("say"):
            big = c.get("big_say")
            longest = max(len(ln.replace("*", "")) for ln in c["say"].split("\n"))
            size = c.get("say_size") or (120 if big else (128 if longest <= 5 else (110 if longest <= 8 else 96)))   # 字幕は大きめ。短い字幕はもっと大きく（10/28 ユーザー指定）
            if c["kind"] == "solo" and not c.get("say_size") and len(c["cats"]) == 1 and not c.get("props"):
                # 1匹の場面は「40分たってた!?」と同じ：時刻の下にまん中で大きく（画面からはみ出さない大きさまで・10/28 ユーザー指定）
                wid = max(sum(1 if ord(ch) > 255 else 0.55 for ch in ln.replace("*", "")) for ln in c["say"].split("\n"))
                size = int(min(135 if "\n" not in c["say"] else 118, 960 / wid))
            self.say = say_img(c["say"], size, stroke=12 if size >= 150 else 8)
        self.say_y = c.get("say_y", 690)
        self.huh = None
        if c.get("say_fx") == "huh":   # 「!?!?!?」：1つずつポンと出る・赤と黄色・少し傾けて震える（10/28 ユーザー指定）
            n = c["say"].count("!?")
            size = c.get("say_size", 150)
            self.huh = [rich([[("!?", (RED, YELLOW)[j % 2])]], size, stroke=10, stroke_col=BLACK).rotate(
                (-12, 9, -6, 12, -9)[j % 5], expand=True, resample=Image.BICUBIC) for j in range(n)]
            self.say = None
        self.clips = [R.Clip(q["a"], q.get("ss", 0.0)) for q in c["cats"]]
        self.labels = [I.name_tag(q["label"]) if q.get("label") else None for q in c["cats"]]
        self.bbox = {}
        self.phone = phone_img(c) if k == "phone" else None
        self.props = [(prop_img(kd, int(w)), x, y) for kd, x, y, w in c.get("props", [])]
        self.bubbles = [(bubble_img(t_), x, y, at) for t_, x, y, at in c.get("bubbles", [])]
        self.subs = (subscribe_img(False), subscribe_img(True)) if c.get("subscribe") else None
        if k == "split":
            hl, hr = c.get("heads", ("日本", "世界"))
            sz = c.get("heads_size") or (140 if max(len(hl), len(hr)) <= 2 else int(min(140, 480 / max(len(hl), len(hr)))))   # 長い見出しは片側におさまる大きさに（11/1）
            self.heads = (rich([[(hl, BLUE)]], sz, stroke=6, stroke_col=WHITE, max_w=500), rich([[(hr, RED)]], sz, stroke=6, stroke_col=WHITE, max_w=500))
            if c.get("ref"):   # 読み上げ型（11/22）：字幕は下のまん中・日本は青、世界は赤
                self.cap = cap_box(c["cap"], col=BLUE if c["cap_side"] == "L" else RED, size=100) if c.get("cap") else None
            else:
                # 11/24 ユーザー指定（全ショートのルール）：右側（世界・赤の見出しの側）の字幕は赤い字、左側は青い字
                side_col = RED if c.get("cap_side") == "R" else BLUE
                self.cap = cap_box(c["cap"], c.get("cap_full", False), col=RED if c.get("one") else None if c.get("cap_full") else side_col) if c.get("cap") else None   # one：1つの世代だけ（12/5 ショート167・赤）
            self.cap2 = cap_box(c["cap2"], col=BLUE if c.get("cap_side") == "R" else RED) if c.get("cap2") else None   # 反対側にも説明を出しっぱなしにする（11/7 ショート81）
            # 見出しの下に出しっぱなしにする説明（11/2 ショート57：平均と中央値のちがい）
            self.note = rich(c["note"], c.get("note_size", 46), stroke=6, stroke_col=WHITE, max_w=1040) if c.get("note") else None

    def side_layout(self):
        """字幕が猫とかさなるときは、猫を左によせて字幕を猫の右どなりに出す（10/26 ユーザー指定）。1匹だけの場面で使う。"""
        c = self.c
        self.say_xy = None
        if c["kind"] != "solo" or self.say is None or len(c["cats"]) != 1 or c.get("big_say"):
            return
        q = c["cats"][0]
        y0, y1, x0, x1 = I.clip_bbox(q["a"])
        sc = min(q["h"] / (y1 - y0), q.get("w", 10 ** 6) / (x1 - x0))
        w, h = int((x1 - x0) * sc) + 28, int((y1 - y0) * sc) + 28
        top = q["bottom"] - h
        say_top, say_bot = self.say_y, self.say_y + self.say.height
        if say_bot < top + 10 and not UNDER:   # かさならない
            return
        if self.props:   # 小道具（スマホ・雲）がある場面は、猫を字幕の下まで小さくする
            k = (q["bottom"] - say_bot - 20) / h
            q["h"], q["w"] = q["h"] * k, q.get("w", 10 ** 6) * k
            return
        if UNDER:   # 字幕は時刻の下にまん中、猫はその下にまん中で大きく（字幕に少しかかってよい・10/28 ユーザー指定）
            q["bottom"] = max(q["bottom"], 1680)
            avail = q["bottom"] - (say_bot - 25)
            q["h"], q["w"], q["x"] = avail - 28, W - 160, W / 2
            return
        need = min(max(self.say.width * 0.5, 300), W - 90 - 0.6 * W)   # 字幕は小さくしない。猫と少しかさなってよい（10/28 ユーザー指定）。猫は画面の幅の6割より小さくしない
        if W - w - 90 < need:
            k = (W - 90 - need) / w
            if k < (0.8 if c.get("under") else 0.45):   # 横に置くと猫が小さくなりすぎる → 字幕を上、猫をその下に大きく（10/26 ユーザー指定）
                if not c.get("under"):
                    return
                k2 = (q["bottom"] - say_bot - 20) / h
                q["h"], q["w"] = q["h"] * k2, q.get("w", 10 ** 6) * k2 * 1.3
                return
            q["h"], q["w"] = q["h"] * k, q.get("w", 10 ** 6) * k
            w, h = int(w * k), int(h * k)
            top = q["bottom"] - h
        q["x"] = 20 + w / 2
        cx = min(20 + w + (W - 20 - w) / 2, W - 25 - self.say.width / 2)   # 入りきらない分は猫にかぶせる
        cy = max(top + h * 0.3, self.tag_y + 120 + self.say.height / 2)
        self.say_xy = (cx, cy)

    def vid_frame(self, T):
        """11/24 ユーザー指定：動画の背景（assets_video/wide の横動画を縦に切り出してくり返す・少しぼかす）。"""
        c = self.c
        if not hasattr(self, "cap"):
            self.cap = cv2.VideoCapture(os.path.join(HERE, "assets_video", "wide", c["bgvid"] + ".mp4"))
            self.vfps = self.cap.get(cv2.CAP_PROP_FPS) or 30
            self.vn = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
            self.vi = -1
            self.vimg = None
        want = int(T * self.vfps) % self.vn
        if want < self.vi or self.vi < 0 or want - self.vi > 60:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, want)
            self.vi = want - 1
        while self.vi < want:
            ok, fr = self.cap.read()
            if not ok:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, fr = self.cap.read()
            self.vi += 1
            if ok:
                self.vimg = fr
        fr = self.vimg
        k = H / fr.shape[0]
        fr = cv2.resize(fr, (int(fr.shape[1] * k), H), interpolation=cv2.INTER_LINEAR)
        x0 = (fr.shape[1] - W) // 2
        fr = fr[:, x0:x0 + W].astype(np.float32) / 255
        if c.get("blur"):
            fr = cv2.GaussianBlur(fr, (0, 0), c["blur"])
        return fr * (1 - c.get("dark", 0.0))

    def frame(self, t):
        c = self.c
        if c.get("bgvid"):
            out = self.vid_frame(c.get("t0", 0.0) + t)
        elif c.get("ref"):   # 読み上げ型（11/22 参考どおり）：背景を少し大きくして、横にゆっくりスライド（カットをまたいで続く）
            if not hasattr(self, "wide"):
                self.wide = cv2.resize(self.base, None, fx=1.35, fy=1.35, interpolation=cv2.INTER_LINEAR)
            T = c.get("t0", 0.0) + t
            span = self.wide.shape[1] - W
            ph = (T / 10.0) % 2.0   # 10秒で端から端へ、そのあと戻る（11/23 ユーザー指定：動いているのがわかるように）
            x0 = int(span * (ph if ph <= 1 else 2 - ph))
            y0 = (self.wide.shape[0] - H) // 2
            out = self.wide[y0:y0 + H, x0:x0 + W].copy()
        else:
            out = self.base.copy()
        if c.get("rays"):   # 12/5 参考（お風呂の温度の冒頭）：見せ場の背景にオレンジと黒の集中線（チラチラ動く）
            rays_fx(out, t)
        if not hasattr(self, "say_xy"):
            self.side_layout()
        if self.phone is not None:
            I.put(out, self.phone, W / 2 + 20, 1010)
        if c.get("bars"):   # 11/24 勝ち抜き棒グラフ（chain_bars）
            bars_draw(out, c, t)
        if c.get("scroll"):   # 11/24 最後に登場した全業界を左から右へ流す
            scroll_draw(out, c, t)
        if c.get("danger"):   # 11/25：黄色と黒のしま模様（危険の帯ふう）の枠に大きな題名
            txt, y = c["danger"]
            im = danger_box(txt, c.get("t0", 0.0) + t)
            if t < 0.15 and not c.get("danger_static"):   # 横からシュッと入る（danger_static なら1フレーム目から出ている）
                I.put(out, im, W / 2 - W * (1 - t / 0.15), y)
            else:
                I.put(out, im, W / 2, y)
        if c["kind"] == "split" and not c.get("skit") and not c.get("one"):   # one（12/5）：1つの世代だけなので仕切り線なし
            if c.get("ref"):   # 読み上げ型：線はゆらゆら少し左右に動く・下の字幕の後ろまでのばす
                lx = int(W // 2 + 22 * math.sin((c.get("t0", 0.0) + t) * 2 * math.pi / 3.2))
                cv2.rectangle(out, (lx - 8, 680), (lx + 8, 1560), (0, 0, 0), -1)
            else:
                cv2.rectangle(out, (W // 2 - 8, 680), (W // 2 + 8, 1290), (0, 0, 0), -1)
        for i, q in enumerate(c["cats"]):
            s = 1.0 if t > 0.12 else 0.85 + 0.15 * (t / 0.12)   # ポンと出る
            img, al = self.cat_img(i, q, t)
            if s < 1:
                img = cv2.resize(img, None, fx=s, fy=s)
                al = cv2.resize(al, None, fx=s, fy=s)
            h, w = al.shape
            lo, hi = (20, W - 20) if c["kind"] != "split" or c.get("skit") or c.get("ref") or c.get("one") else ((20, W // 2 - 14) if q["x"] < W / 2 else (W // 2 + 14, W - 40))
            if t < q.get("appear", 0.0):   # 決まった時間まで出さない
                continue
            qx = q["x"]
            if q.get("slide_from") is not None and t < SLIDE_T:
                u = 1 - (1 - t / SLIDE_T) ** 3
                qx = q["slide_from"] + (q["x"] - q["slide_from"]) * u
            x0 = min(max(int(qx - w / 2), lo), hi - w)   # 画面（左右くらべでは自分の側）からはみ出さない
            over_cat(out, img, al, x0, int(q["bottom"] - h), c["kind"] == "split")
            if self.labels[i] is not None:
                lx = q["x"] - 60 if q["x"] < W / 2 else q["x"] + 40
                lw = self.labels[i].width / 2
                I.put(out, self.labels[i], min(max(lx, lw + 40), W - lw - 60), q["bottom"])
        for im, x, y in self.props:   # 小道具は猫の手前
            I.put(out, im, x, y)
        for txt, x, y in c.get("minis", []):   # 11/24：猫の左上などに小さい注記（例「※社員」）
            I.put(out, _btx(txt, WHITE, 52, stroke=8, scol=BLACK), x, y)
        if c.get("talks"):   # 猫より手前に
            talks_draw(out, c, t)
        for j, (e, x, y, size) in enumerate(c.get("emojis", [])):   # 字幕に合わせた絵：ポンと出て、ゆらゆら揺れる（11/23）
            T = c.get("t0", 0.0) + t
            ang = 9 * math.sin(T * 2 * math.pi / 1.1 + j * 1.7)
            k = 1.0 if t > 0.12 else 0.6 + 0.4 * (t / 0.12)
            im = emoji_img(e, int(size * k)).rotate(ang, expand=True, resample=Image.BICUBIC)
            I.put(out, im, x, y + 6 * math.sin(T * 2 * math.pi / 0.9 + j))
        for im, x, y, at in self.bubbles:
            if t >= at:
                I.put(out, im, x, y)
        if c["kind"] == "split" and not c.get("skit"):   # 「日本」「世界」は猫より手前
            if c.get("one"):   # 12/5 ショート167：見出しは1つだけ（まん中・赤）
                I.put(out, self.heads[1], W / 2, 600)
            else:
                I.put(out, self.heads[0], 275, 600)
                I.put(out, self.heads[1], 805, 600)
            if self.note is not None:
                I.put(out, self.note, W / 2, c.get("note_y", 740))
        if c.get("pic_mid"):   # 12/6 ショート168：商品の写真を下のまん中（両方の猫の手前）に白いふちで出す。pic_mid=(ファイルのパス, 横の最大)
            pp, pw = c["pic_mid"]
            key = ("mid", pp, pw)
            if key not in _PIC:
                im = Image.open(pp).convert("RGBA")
                k = min(pw / im.width, pw * 0.8 / im.height)
                im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
                fr = Image.new("RGBA", (im.width + 16, im.height + 16), (255, 255, 255, 255))
                fr.alpha_composite(im, (8, 8))
                _PIC[key] = fr
            im = _PIC[key]
            k = 1.0 if t > 0.12 or c.get("pic_cont") else 0.85 + 0.15 * (t / 0.12)
            if k != 1.0:
                im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
            I.put(out, im, W / 2, c.get("pic_mid_y", 1180))
        if c.get("skit"):   # 11/18 ユーザー指定（ネイルサロンの参考）：枠なし。右に白いふちの写真、左に大きな猫、文字は白い太字＋黒ふち
            skit_draw(out, c, t)
        elif c.get("pic"):   # 11/18 新しい作風：右側に料理の写真（白いふち）。pic=(写真の名前, 大きさ)。大きいと上にはみ出してよい
            pn, ps = c["pic"]
            key = (pn, ps)
            if key not in _PIC:
                im = Image.open(I.bg_path(bg_name(pn))).convert("RGBA")
                k = min(470 / im.width, 520 / im.height) * ps
                im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
                _PIC[key] = im
            im = _PIC[key]
            k = 1.0 if t > 0.12 or c.get("pic_cont") else 0.85 + 0.15 * (t / 0.12)
            if k != 1.0:
                im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
            I.put(out, im, min(805, W - 10 - im.width / 2), 1290 - im.height / 2)   # 大きいときは右はしにそろえる
        if c["kind"] == "split" and self.cap is not None and not c.get("skit") and c.get("ref"):
            cp = self.cap
            if t < 0.12 and not c.get("cap_cont"):   # ポンと出る
                k = 0.7 + 0.3 * (t / 0.12)
                cp = cp.resize((max(1, int(cp.width * k)), max(1, int(cp.height * k))), Image.BILINEAR)
            I.put(out, cp, W / 2, min(1440, SAFE_BOTTOM - self.cap.height / 2))
        elif c["kind"] == "split" and self.cap is not None and not c.get("skit"):
            cx = W / 2 if c.get("cap_full") else (275 if c["cap_side"] == "L" else 805)
            cx = min(max(cx, self.cap.width / 2 + 20), W - self.cap.width / 2 - 20)
            cy = min(1310 + self.cap.height / 2, SAFE_BOTTOM - self.cap.height / 2)
            I.put(out, self.cap, cx, cy)
        if c["kind"] == "split" and getattr(self, "cap2", None) is not None and not c.get("skit"):
            cx = 805 if c["cap_side"] == "L" else 275
            cx = min(max(cx, self.cap2.width / 2 + 20), W - self.cap2.width / 2 - 20)
            cy = min(1310 + self.cap2.height / 2, SAFE_BOTTOM - self.cap2.height / 2)
            I.put(out, self.cap2, cx, cy)
        b = R.to_np(self.band)
        I.over(out, b[0], b[1], 0, c.get("band_y", I.BAND[0]))
        if not c.get("skit") and not c.get("no_tag"):
            I.put(out, self.tag, W / 2, self.tag_y)
        if self.huh:
            n = len(self.huh)
            rng = np.random.default_rng(int(t * R.FPS))
            for j, im in enumerate(self.huh):
                t0 = 0.08 * j
                if t < t0:
                    break
                k = 1.0 + 0.5 * max(0.0, 1 - (t - t0) / 0.1)   # 大きく出て縮む
                if k != 1.0:
                    im = im.resize((int(im.width * k), int(im.height * k)), Image.BILINEAR)
                cx = 30 + (W - 60) * (j + 0.5) / n + rng.integers(-6, 7)   # 少し画面からはみ出てもよい（10/28 ユーザー指定）
                cy = self.say_y + 90 + (-18 if j % 2 else 12) + rng.integers(-6, 7)
                I.put(out, im, cx, cy)
        if self.say is not None:
            if self.say_xy:
                I.put(out, self.say, *self.say_xy)
            else:
                I.put(out, self.say, W / 2, self.say_y + self.say.height / 2)
        if self.foot is not None:
            I.put(out, self.foot, W / 2, c.get("foot_y", 1330))
        if self.subs is not None:   # 参考の最後：ボタンが出て、少しあとに「登録済み」
            I.put(out, self.subs[1 if t > 1.3 else 0], W / 2, 1180)
        if c.get("hype"):
            out = hype_fx(out, t)
        if c.get("flash_in") and t < 0.2:   # 12/5 参考：見せ場のあと白くパッと光って次へ
            k = 1 - t / 0.2
            out = out * (1 - k) + k
        if SHIFT_Y:   # 11/15 ユーザー指定：YouTube の上の表示でタイトル帯の1行目が隠れるので、画面ぜんたいを下にずらす（上は黒で埋める）
            out = np.concatenate([np.zeros((SHIFT_Y,) + out.shape[1:], out.dtype), out[:H - SHIFT_Y]], axis=0)
        return out


_VIG = None


_SKIT = {}


def _skit_text(t, col, size, max_w=W - 80):
    key = (t, col, size, max_w)
    if key not in _SKIT:
        _SKIT[key] = rich([[(ln, col)] for ln in t.split("\n")], size, stroke=10, stroke_col=BLACK, max_w=max_w, lh=1.1)
    return _SKIT[key]


def skit_draw(out, c, t):
    """寸劇型：右に写真カード（白い角丸のふち・中に料理の絵）、その上に黄色い札、写真の下の方に白い字幕。
    猫の字幕は猫の上に白い文字。カードは猫に少し重ねる。"""
    pn, ps = c["pic"]
    key = ("card", pn, ps, c.get("pic_max_h"))
    if key not in _PIC:
        im = Image.open(I.bg_path(bg_name(pn))).convert("RGBA")
        side = min(int(700 * ps), 530)   # 右半分からはみ出さない（11/18 ユーザー指定）
        k = min(side / im.width, c.get("pic_max_h", side) / im.height)   # pic_max_h：縦長の絵（スマホ画面など）は縦を大きくしてよい（11/20）
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        if c.get("pic_card", True) and im.getpixel((2, 2))[3] == 255:   # 背景のある写真だけ白いふちのカードにのせる（透過の絵はそのまま・11/18）
            card = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
            ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 24, fill=(255, 255, 255, 255))
            card.alpha_composite(im, (20, 20))
            im = card
        _PIC[key] = im
    card = _PIC[key]
    k = 1.0 if t > 0.12 or c.get("pic_cont") else 0.85 + 0.15 * (t / 0.12)
    if k != 1.0:
        card = card.resize((int(card.width * k), int(card.height * k)), Image.BILINEAR)
    cx = W - 8 - card.width / 2 if c.get("pic_right") else c.get("pic_x", 740)   # pic_right：画面の右はしぎりぎり（11/18）
    bottom = c.get("skit_bottom", 1360)
    I.put(out, card, cx, bottom - card.height / 2)
    tag = _skit_text(c.get("tag") or "", YELLOW, 96)
    I.put(out, tag, max(cx, 560 + tag.width / 2 + 20), bottom - card.height - tag.height / 2 + 10)   # 猫の字幕とかさならないよう右寄せ
    if c.get("pic_cap"):
        pc = _skit_text(c["pic_cap"], WHITE, 92, max_w=W / 2 - 20)
        py = bottom + pc.height / 2 + 12 if c.get("pic_cap_below") else bottom - pc.height / 2 - 18   # below：絵の下に出す（カレンダーなど）
        I.put(out, pc, min(cx, W - 10 - pc.width / 2), py)
    if c.get("cat_cap"):
        if c.get("cat_cap_over"):   # 11/21 ユーザー指定：いつもの大きさのまま、画面に収まりきらず右へはみ出す（「ああああ…」）
            key = ("over", c["cat_cap"])
            if key not in _SKIT:   # 文字を縮めないよう5文字ずつ作って横につなぐ
                txt = c["cat_cap"]
                parts = [_skit_text(txt[i:i + 5], WHITE, 96, max_w=100000) for i in range(0, len(txt), 5)]
                wide = Image.new("RGBA", (sum(p.width for p in parts), max(p.height for p in parts)), (0, 0, 0, 0))
                x = 0
                for p in parts:
                    wide.alpha_composite(p, (x, 0))
                    x += p.width - 20   # ふちの分だけ重ねて文字間をそろえる
                _SKIT[key] = wide
            cc = _SKIT[key]
            I.put(out, cc, 16 + cc.width / 2, c.get("cat_cap_y", 640))
        else:
            cc = _skit_text(c["cat_cap"], WHITE, 96, max_w=540)   # 左半分に収める
            I.put(out, cc, max(290, cc.width / 2 + 16), c.get("cat_cap_y", 640))


_RAYS = {}


def rays_fx(out, t, cx=W / 2, cy=1000):
    """12/5 参考（日本vs海外 お風呂の温度の冒頭）：オレンジと黒の太い集中線を背景に重ねる。0.08秒ごとに線を変えてチラつかせる。"""
    k = int(t / 0.08) % 4
    if k not in _RAYS:
        rng = np.random.default_rng(40 + k)
        ov = np.zeros((H, W), np.float32)
        col = np.zeros((H, W, 3), np.float32)
        Rr = math.hypot(W, H)
        n = 64
        for i in range(n):
            a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n
            r0 = rng.uniform(260, 520)
            half = rng.uniform(0.012, 0.03)
            pts = np.array([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a - half) * Rr, cy + math.sin(a - half) * Rr),
                            (cx + math.cos(a + half) * Rr, cy + math.sin(a + half) * Rr)], np.int32)
            cv2.fillConvexPoly(ov, pts, 1.0, cv2.LINE_AA)
            cv2.fillConvexPoly(col, pts, (0.05, 0.45, 0.95) if i % 2 else (0.05, 0.05, 0.08), cv2.LINE_AA)   # BGR：オレンジと黒
        _RAYS[k] = (col, ov[..., None] * 0.85)
    col, al = _RAYS[k]
    out[:] = out * (1 - al) + col * al


def hype_fx(out, t):
    """エフェクト全力（10/28 ユーザー指定：前日深夜の暴飲暴食＆ゲームの場面）。
    ドンと寄る＋リズムで脈打つ・まわりがパーティーの光（ピンク→水色→黄色）で点滅・頭に白い光。"""
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _VIG = np.clip((d - 0.55) / 0.6, 0, 1)[..., None] ** 1.5
    z = 1.0 + 0.14 * max(0.0, 1 - t / 0.18) + 0.03 * abs(math.sin(t * 9))
    big = cv2.resize(out, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR)
    y0, x0 = (big.shape[0] - H) // 2, (big.shape[1] - W) // 2   # 画面は揺らさない（10/28 ユーザー指定）
    out = big[y0:y0 + H, x0:x0 + W]
    col = np.array([(0.85, 0.25, 1.0), (1.0, 0.9, 0.2), (0.2, 0.95, 1.0)][int(t / 0.12) % 3], np.float32)   # BGR：ピンク・水色・黄色
    out = out * (1 - _VIG * 0.55) + col * _VIG * 0.55
    if t < 0.1:
        out = out * 0.35 + 0.65 * (1 - t / 0.1) + out * 0.65 * (t / 0.1)
    return out


def over_cat(out, img, al, x, y, split_mode):
    I.over(out, img, al, x, y)


HAI_TAIL = 0.8   # 右の猫が鳴いてから、この秒数までは見せる


def hai_extend(cs):
    """11/3 ユーザー指定：「怒る猫と怒られる猫」などは、右の猫が鳴くまで場面をのばす（play.json の hai＝右の猫が鳴く秒）。
    のばした分は、ほかの場面から少しずつ引いて合計の長さを変えない。"""
    add = 0.0
    longer = set()
    for i, c in enumerate(cs):
        hs = [R.ASSET_PLAY.get(q["a"], {}).get("hai") for q in c.get("cats", [])]
        hs = [h[0] for h in hs if h]
        if hs:
            need = min(hs) - 0.25 + HAI_TAIL   # 素材は 0.25 秒先から流れる
            if c["dur"] < need:
                add += need - c["dur"]
                c["dur"] = need
                longer.add(i)
    rest = [c for i, c in enumerate(cs) if i not in longer]
    if add and rest:
        tot = sum(c["dur"] for c in rest)
        for c in rest:
            c["dur"] -= add * c["dur"] / tot
    return cs


def run(cs, band, out_path, prev=None):
    hai_extend(cs)
    dedupe(cs)
    t0 = 0.0
    for c in cs:   # 背景のスライド・線のゆれ・絵文字のゆれ・動画の背景を、場面をまたいでつなげる（長さが変わったあとに数え直す）
        if c.get("ref") or c.get("bgvid"):
            c["t0"] = t0
        t0 += c["dur"]
    I.run(cs, None, None, out_path, prev, band=band, renderer=Renderer)


# 帯のひな形（参考どおりの位置・色。文字は台本ごとに変える）
def band_vs(line1, line2):
    """「日本vs海外」型：1行目 {r}日本{w}vs{c}海外、2行目 黄色（一部の色を変えてもよい）。"""
    return rich_band([(line1, 150, WHITE, 300), (line2, 104, BLACK, 440)], *I.BAND)


# ---- 同じ素材が続かないようにする（10/26 ユーザー指定：同じ素材が連続で使われがち） ----
MOODS = [
    ["stare_tabby_wide_eyes_cat", "surprise_big_pupils_cat", "stare_big_eyes_tabby_kitten", "peek_what_happen_cat", "huh_huh_cat", "scream_phone_orange_cat"],
    ["dance_tabby_standing_cat", "happy_hamster_open_arms", "happy_girlfriend_dance_cat", "happy_chipi_chapa_cat", "dance_wop_cat",
     "dance_three_kittens", "dance_orange_gray_cats", "laugh_laughing_dog", "yell_orange_fat_cat", "excited_hodomoe_city_cat",
     "dance_happy_banana_cat", "walk_white_duck"],
    ["sad_banana_cat_cry", "despair_dramatic_kitten", "sad_black_dog", "sulk_hungry_cat", "sleepy_old_memories_cat",
     "blank_black_cat_zoning_out", "sad_looking_away_tabby", "stare_lying_tabby_cat"],
    ["talk_orange_white_sitting_cat", "stare_interviewer_cat", "realize_wet_cat_stare", "read_book_orange_kitten", "rizz_cat_rizz",
     "cocky_dj_cat", "showoff_gojo_cosplay_cat", "money_counting_orange_cat", "think_bike_front_seat_cat", "calmdown_dancing_cat",
     "think_chin_paw_orange_cat", "ignore_orange_cat_sniffed"],
    ["rage_talking_cat", "glare_disgusted_cat", "angry_aiming_cat", "meow_ragdoll_chubby_cat", "punch_boxing_white_cat", "slap_cat_slaps_kitten"],
]


UNDER = True   # 1匹の場面の並べ方（10/28 ユーザー指定：「40分たってた!?」の場面を参考に、字幕は上まん中・猫はその下にまん中で大きく）
KEEP = {"scream_standing_marmot"}   # 続けて使ってよい素材（マーモットのくり返しは演出・10/26 ユーザー指定）


def dedupe(cs, key="cats"):
    """前のカットと同じ素材があれば、同じ気持ちのグループの別の素材にかえる。"""
    def names(c):
        return {q["a"] for q in c.get(key, []) if q.get("a")}
    for i in range(1, len(cs)):
        if cs[i].get("kind") == "split" or cs[i].get("keep_cat"):   # 左右くらべ・同じ人物が続く場面（12/2 ずるいのは誰？）は同じ猫のまま
            continue
        prev = names(cs[i - 1])
        nxt = names(cs[i + 1]) if i + 1 < len(cs) else set()
        for q in cs[i].get(key, []):
            a = q.get("a")
            if not a or a not in prev or a in KEEP:
                continue
            group = next((g for g in MOODS if a in g), MOODS[3])
            used = prev | nxt | names(cs[i])
            alt = [x for x in group if x not in used] or [x for x in MOODS[3] if x not in used]
            q["a"] = alt[(i * 7 + len(a)) % len(alt)]
    return cs


def vs_rows(st, rows, heads=("日本", "世界"), total=59.9, emoji=False, ref=False):
    """11/23 ユーザー指定：ベンチマークのようにエフェクトを増やした段階型。
    rows = [(札, 右の猫, 右の字幕, 左の猫, 左の字幕[, 右の絵文字, 左の絵文字]), ...]
    参考どおりの画面（線がゆれる・猫大きめで重なってよい・字幕は下まん中で左は青/右は赤・背景が横に流れる）＋
    字幕に合わせた絵文字の小道具（ポンと出て揺れる）。後から出る左の猫を上に重ねる。"""
    K = total / (len(rows) * 6.5)
    out = []
    for k, r in enumerate(rows):
        lv, wcat, wcap, jcat, jcap = r[:5]
        we, je = (r[5], r[6]) if len(r) > 6 else (None, None)
        big = k >= len(rows) - 4
        jfirst = len(r) > 7 and r[7] == "J"   # 11/23 ユーザー指定：この段だけ日本→世界の順（後から出る世界の猫を上に重ねる）
        a = split(st, lv, dur=1.2 * K, se=["explosion_chudoon"] if big else ["pi"])
        if jfirst:
            b = split(st, lv, left=jcat, cap=jcap, cap_side="L", sound="L", dur=2.3 * K, se="don_hit")
            c = split(st, lv, left=jcat, right=wcat, cap=wcap, cap_side="R", sound="R", dur=3.0 * K, se="pikon")
            c["right_top"] = True
        else:
            b = split(st, lv, right=wcat, cap=wcap, cap_side="R", sound="R", dur=2.3 * K, se="don_hit")
            c = split(st, lv, left=jcat, right=wcat, cap=jcap, cap_side="L", sound="L", dur=3.0 * K, se="pikon")
        c["cap2"] = jcap if jfirst else wcap   # 11/24 ユーザー指定：後の側に移っても、先に出た側の字幕は残す
        if we and emoji:   # 11/23 ユーザー指定：絵文字スタンプは抜く（emoji=True のときだけ出す）
            b["emojis"] = [(we, 930, 860, 230)]
            c["emojis"] = [(we, 930, 860, 230)] + ([(je, 150, 860, 230)] if je else [])
        out += [a, b, c]
    if not ref:   # 11/24 ユーザー指定：少し前の形に戻す（猫は大きくしない・字幕はそれぞれの側に出す・背景は止まったまま）
        for c in out:
            c.update(blur=9, band_y=0, tag_y=460, heads=heads)
            c.pop("right_top", None)
        return out
    t0 = 0.0
    for c in out:
        c.update(blur=9, band_y=0, tag_y=460, heads=heads, ref=True, t0=t0)
        t0 += c["dur"]
        for q in c["cats"]:
            q.update(h=860, w=660, bottom=1500, x=330 if q["x"] < 540 else 750)
        c["cats"].sort(key=lambda q: (q["x"] < 540) != bool(c.get("right_top")))   # 後から出る側の猫を上に
    return out


# ---- 勝ち抜き棒グラフ（11/24 ユーザー指定：業界別の平均年収。順位は出さず、低い順に比べて勝った側が次へ） ----
# 配置は参考動画（日本vs海外 損する国はどこ？）どおり：縦に長い棒・下に白い札（業界名＋金額）・猫は棒の下のほうに大きく重ねる・
# 字幕は棒の上にまん中で白い太字（黒ふち）。背景は動画
SLIDE_T = 0.7   # 11/25：前の勝者が動く時間
BAR_BASE, BAR_MAXH, BAR_MAXV = 1225, 685, 900.0   # 11/25：棒の起点を上げて、下の白い札を高く（文字を大きく）
_BARTX = {}


def _btx(t, col, size, stroke=8, scol=BLACK, max_w=1000):
    key = (t, col, size, stroke, scol, max_w)
    if key not in _BARTX:
        _BARTX[key] = rich([[(ln, col)] for ln in t.split("\n")], size, stroke=stroke, stroke_col=scol, max_w=max_w, lh=1.05)
    return _BARTX[key]


def bars_draw(out, c, t):
    """c["bars"] = [dict(name, val(万円), x, w, grow, win)]。grow の棒は 0 からのびて金額が数え上がる。win の棒は赤。"""
    # 11/24 ユーザー指定：白い枠の中ではなく、比べるたびに上下の幅を使い切る（いちばん高い棒＝上いっぱい、いちばん低い棒＝3割）。
    # 数十万円の差でも棒の長さではっきりわかるようにする
    vals = [b["val"] for b in c["bars"]]
    lo, hi = min(vals), max(vals)
    sliding = any(b.get("slide_from") is not None for b in c["bars"])
    for b in c["bars"]:
        k = 1.0
        if b.get("grow"):
            if sliding:   # 前の勝者が動き終わってから、新しい棒が出てのびる
                if t < SLIDE_T:
                    continue
                u = min(1.0, max(0.0, (t - SLIDE_T - 0.05) / 1.5))
            else:
                u = min(1.0, max(0.0, (t - 0.15) / 2.2))
            k = 1 - (1 - u) ** 3
        frac = 0.55 + 0.45 * (b["val"] - lo) / (hi - lo) if hi > lo else 1.0   # 11/24：右以外も高めに（いちばん低い棒＝55%）
        h = int(BAR_MAXH * frac * k)
        cxb = b["x"]
        if b.get("slide_from") is not None and t < SLIDE_T:   # 11/25：前の勝者は棒・札ごと元の位置からスッと動いてくる
            u = 1 - (1 - t / SLIDE_T) ** 3
            cxb = b["slide_from"] + (b["x"] - b["slide_from"]) * u
        x0, x1 = int(cxb - b["w"] / 2), int(cxb + b["w"] / 2)
        col = (40, 40, 225) if b.get("win") else (30, 225, 255)   # BGR：勝ち＝赤、ふつう＝黄色
        if h > 0:
            cv2.rectangle(out, (x0 - 7, BAR_BASE - h - 7), (x1 + 7, BAR_BASE), (0, 0, 0), -1)
            cv2.rectangle(out, (x0, BAR_BASE - h), (x1, BAR_BASE - 1), tuple(v / 255 for v in col), -1)
        v = b["val"] * k
        # 下の白い札：業界名（色つき）＋金額
        nm = _btx(b["name"].replace("\n", ""), RED if b.get("win") else BLUE, 62, stroke=0, max_w=int(b["w"] - 10))
        am = _btx(c.get("unit_fmt", "%d万") % (v if "." in c.get("unit_fmt", "%d万") else round(v)), RED if b.get("win") else BLACK, 86, stroke=0, max_w=int(b["w"] - 10))
        bh = nm.height + am.height + 44
        box = Image.new("RGBA", (int(b["w"]) + 14, bh), (255, 255, 255, 255))
        box.alpha_composite(nm, ((box.width - nm.width) // 2, 14))
        box.alpha_composite(am, ((box.width - am.width) // 2, 20 + nm.height))
        I.put(out, box, cxb, BAR_BASE + 6 + bh / 2)
    if c.get("say_mid"):   # 字幕：棒の上のまん中に白い太字
        sm = _btx(c["say_mid"], c.get("say_mid_col", WHITE), c.get("say_mid_size", 84), stroke=c.get("say_mid_stroke", 14), scol=c.get("say_mid_scol", BLACK), max_w=W - 40)
        k2 = 1.0 if t > 0.12 else 0.7 + 0.3 * (t / 0.12)
        if k2 != 1.0:
            sm = sm.resize((int(sm.width * k2), int(sm.height * k2)), Image.BILINEAR)
        I.put(out, sm, W / 2, c.get("say_mid_y", 700))


def chain_cut(st, bars, cats, dur, say=None, se=None, say_y=700, bgvid="v09_shibuya_crossing_aerial"):
    """bars=[(名前, 値, grow, win)]・cats=[(素材, 鳴らす, 大きさ)]（棒と同じ並び）。"""
    n = len(bars)
    xs = {2: (295, 785), 3: (200, 540, 880)}[n]
    bw = {2: 440, 3: 310}[n]
    c = dict(kind="chain", bg=st, tag="", tag_style="red", flag=None, say=None, say_mid=say, say_mid_y=say_y, dur=dur, fixed=True,
             no_pop=True, no_tag=True, bgvid=bgvid, blur=3, dark=0.15, band_y=0,
             bars=[dict(dict(name=b_[0], val=b_[1], x=x, w=bw, grow=b_[2], win=b_[3]), **(b_[4] if len(b_) > 4 else {})) for b_, x in zip(bars, xs)],
             cats=[_cat(a, x, sz, sz * 1.15, BAR_BASE - 2, None, mute=not snd) for (a, snd, sz), x in zip(cats, xs) if a])
    if se:
        c["se"] = se
    return c


_TALK = {}


def bubble_talk(txt, big):
    """11/24 ユーザー指定：吹き出しではなくテキストボックス（白い角丸・黒い太いふち）。勝ち＝赤い太字（大）、負け＝青い字（小）。3行まで。"""
    key = (txt, big)
    if key not in _TALK:
        tx = rich([[(ln, RED if big else BLUE)] for ln in txt.split("\n")], 76 if big else 54, stroke=4, stroke_col=WHITE,
                  max_w=620 if big else 360, lh=1.08)
        pw, ph = tx.width + 56, tx.height + 40
        im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, pw - 1, ph - 1), 22, fill=BLACK)
        d.rounded_rectangle((7, 7, pw - 8, ph - 8), 16, fill=WHITE)
        im.alpha_composite(tx, ((pw - tx.width) // 2, (ph - tx.height) // 2))
        _TALK[key] = im
    return _TALK[key]


_SCLIP = {}


def _scroll_cat(name, t, h):
    if name not in _SCLIP:
        _SCLIP[name] = (R.Clip(name), I.clip_bbox(name))
    cl, (y0, y1, x0, x1) = _SCLIP[name]
    fr, al = cl.frame(t + 0.25)
    fr, al = fr[y0:y1, x0:x1], al[y0:y1, x0:x1]
    k = h / fr.shape[0]
    w = max(1, int(fr.shape[1] * k))
    img = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    a = cv2.resize(al.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    pad = 10
    img = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    edge = cv2.dilate((a > 0.4).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(np.float32)
    img = img * a[..., None] + (1 - a[..., None]) * 1.0
    return img, np.maximum(a, edge)


SC_BW, SC_GAP, SC_CAT, SC_NM, SC_AM = 330, 40, 440, 62, 84   # 11/26 ユーザー指定：流れるランキングはアップで（同時に3列くらい）・猫と文字を大きく


def scroll_x(c, i, t):
    """流れる帯の i 本目の棒の中心 x（全体の時間 T のうち、この場面は t0 から）。左端の業界から読み、右端（いちばん高い業界）で止まる。"""
    bw, gap = SC_BW, SC_GAP
    n = len(c["scroll"])
    strip = n * (bw + gap)
    T = c.get("scroll_T", c["dur"])
    u = min(1.0, (c.get("scroll_t0", 0.0) + t) / T)
    off = 75 - (strip + 75 - W) * u
    return off + i * (bw + gap) + bw / 2


def scroll_draw(out, c, t):
    """c["scroll"] = [(名前, 値, 勝ち, 猫)]（低い順・左から）。11/24 ユーザー指定：左から右へ読むように流す（中身は左へ動く）・
    いちばん高い業界までたどり着いたらファンファーレ（SE は場面側で鳴らす）・各棒の上に猫。高さは全体でそろえる。"""
    items = c["scroll"]
    vals = [it[1] for it in items]
    lo, hi = min(vals), max(vals)
    bw = SC_BW
    for i, it in enumerate(items):
        nm, v, win = it[:3]
        x = scroll_x(c, i, t)
        if x < -bw or x > W + bw:
            continue
        frac = 0.3 + 0.7 * (v - lo) / (hi - lo) if hi > lo else 1.0
        h = int((BAR_MAXH - SC_CAT + 140) * frac)   # 猫を大きくしても上が切れないよう、棒は少し低め
        x0, x1 = int(x - bw / 2), int(x + bw / 2)
        col = (40, 40, 225) if win else (30, 225, 255)
        if x1 > -7 and x0 < W + 7:
            cv2.rectangle(out, (max(0, x0 - 7), BAR_BASE - h - 7), (min(W - 1, x1 + 7), BAR_BASE), (0, 0, 0), -1)
            cv2.rectangle(out, (max(0, x0), BAR_BASE - h), (min(W - 1, x1), BAR_BASE - 1), tuple(q / 255 for q in col), -1)
        if len(it) > 3 and it[3]:
            img, al = _scroll_cat(it[3], c.get("scroll_t0", 0.0) + t, SC_CAT)
            ch, cw = al.shape
            xx, yy = int(x - cw / 2), int(BAR_BASE - h - ch + 30)
            if xx + cw > 0 and xx < W:
                sx0, sx1 = max(0, -xx), min(cw, W - xx)
                I.over(out, img[:, sx0:sx1], al[:, sx0:sx1], xx + sx0, yy)
        nmi = _btx("？？？" if (c.get("hide_names") and (win or c["hide_names"] == "all")) else nm, RED if win else BLUE, SC_NM, stroke=0, max_w=bw - 10)   # 11/26：冒頭は1位の名前だけ隠す
        am = _btx(c.get("unit_fmt", "%d万") % v, RED if win else BLACK, SC_AM, stroke=0, max_w=bw - 10)
        bh = nmi.height + am.height + 28
        box = Image.new("RGBA", (bw + 14, bh), (255, 255, 255, 255))
        box.alpha_composite(nmi, ((box.width - nmi.width) // 2, 8))
        box.alpha_composite(am, ((box.width - am.width) // 2, 12 + nmi.height))
        I.put(out, box, x, BAR_BASE + 6 + bh / 2)


def talks_draw(out, c, t):
    for j, (x, y, txt, big) in enumerate(c.get("talks", [])):   # 11/24 ユーザー指定：猫がしゃべっているテキストボックス（勝ち＝大きく、負け＝小さく）
        if not txt:
            continue
        tt = t - 0.08 * j
        if tt < 0:
            continue
        im = bubble_talk(txt, big)
        k3 = 1.0 if tt > 0.15 else 0.5 + 0.5 * (tt / 0.15)
        if k3 != 1.0:
            im = im.resize((max(1, int(im.width * k3)), max(1, int(im.height * k3))), Image.BILINEAR)
        cx = min(max(x, im.width / 2 + 16), W - im.width / 2 - 16)
        I.put(out, im, cx, y - im.height / 2)


_DANGER = {}


def _warn_tri(size):
    """黄色い三角形に黒い「！」（注意の標識ふう）。"""
    key = ("tri", size)
    if key not in _DANGER:
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(size / 2, 4), (size - 4, size - 6), (4, size - 6)], fill=BLACK)
        d.polygon([(size / 2, 16), (size - 15, size - 13), (15, size - 13)], fill=YELLOW)
        ex = rich([[("！", BLACK)]], int(size * 0.55), stroke=0)
        im.alpha_composite(ex, ((size - ex.width) // 2, int(size * 0.62 - ex.height / 2)))
        _DANGER[key] = im
    return _DANGER[key]


def danger_box(txt, t=0.0):
    """11/25 ユーザー指定：黄色と黒の斜めじま（危険・注意の帯ふう）の枠。画面の横を貫く帯で、しまが流れて動く。
    中は黒、1行目は白、2行目は黄色の極太字。左右に注意の三角マーク、上下に「! WARNING !」の文字が点滅する。"""
    if txt not in _DANGER:
        lines = txt.split("\n")
        rows = [[(lines[0], WHITE)]] + [[(ln, YELLOW)] for ln in lines[1:]]
        _DANGER[txt] = rich(rows, 124, stroke=10, stroke_col=BLACK, max_w=W - 280, lh=1.02)   # 長い行は自動で小さくなる
    tx = _DANGER[txt]
    bw = 40
    h = tx.height + 110
    im = Image.new("RGBA", (W, h + 2 * bw), YELLOW + (255,))
    d = ImageDraw.Draw(im)
    off = int(t * 160) % 70   # しまが横に流れる
    for x in range(-im.height - 70 + off, W + im.height, 70):
        d.polygon([(x, 0), (x + 35, 0), (x + 35 - im.height, im.height), (x - im.height, im.height)], fill=BLACK)
    d.rectangle((0, bw, W - 1, bw + h - 1), fill=BLACK)
    on = int(t / 0.25) % 2 == 0   # 点滅（0.25秒ごと）
    if on:
        wk = "warn_line"
        if wk not in _DANGER:
            _DANGER[wk] = rich([[("! WARNING !  ! WARNING !  ! WARNING !", (230, 40, 40))]], 40, stroke=0, max_w=W - 20)
        wl = _DANGER[wk]
        im.alpha_composite(wl, ((W - wl.width) // 2, bw + 8))
        im.alpha_composite(wl, ((W - wl.width) // 2, bw + h - wl.height - 8))
        tri = _warn_tri(124)
        im.alpha_composite(tri, (10, bw + (h - tri.height) // 2))
        im.alpha_composite(tri, (W - 10 - tri.width, bw + (h - tri.height) // 2))
    im.alpha_composite(tx, ((W - tx.width) // 2, bw + (h - tx.height) // 2))
    return im
