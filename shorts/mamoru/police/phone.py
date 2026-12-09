"""MM-003：左に出すスマホの画面（紙の小物の見た目：クリーム色の紙のふち・やわらかい影）。
水無瀬が右（RIGHT）にいる場面だけに出す。顔にはかからない。
overlay(g, scene, t, ST, cap_t) を compose から毎コマ呼ぶ。"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "..", "fonts", "NotoSansJP[wght].ttf")
W, H = 1080, 1920
S = 2                                  # 2倍で描いて縮める（線をなめらかに）
PX, PY, PW, PH = 46, 430, 400, 760     # 画面の左、帯（〜392）の下、字幕（1305）の上
_F = {}


def font(size, weight=800):
    k = (size, weight)
    if k not in _F:
        f = ImageFont.truetype(FONT, size * S)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        _F[k] = f
    return _F[k]


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def back(u):
    """少し行きすぎて戻る（ポンと出る）。"""
    u = max(0.0, min(1.0, u))
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


# ---------- 画面の中身（座標は画面の左上が 0,0、幅 sw・高さ sh、2倍） ----------
def _status(d, sw, label=""):
    d.text((28 * S, 22 * S), "9:41", font=font(20, 700), fill=(255, 255, 255, 230), anchor="lm")
    d.rounded_rectangle((sw - 70 * S, 14 * S, sw - 30 * S, 30 * S), 4 * S, outline=(255, 255, 255, 220), width=2 * S)
    d.rectangle((sw - 66 * S, 18 * S, sw - 42 * S, 26 * S), fill=(255, 255, 255, 220))
    if label:
        d.text((sw // 2, 60 * S), label, font=font(22, 700), fill=(255, 255, 255, 220), anchor="mm")


def _button(d, cx, cy, r, col, kind):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    w = 6 * S
    if kind == "end":       # 横に寝た受話器
        d.rounded_rectangle((cx - r * 0.5, cy - w * 0.6, cx + r * 0.5, cy + w * 0.6), w, fill=(255, 255, 255, 255))
        d.rounded_rectangle((cx - r * 0.55, cy - w * 0.4, cx - r * 0.3, cy + w * 1.4), w // 2, fill=(255, 255, 255, 255))
        d.rounded_rectangle((cx + r * 0.3, cy - w * 0.4, cx + r * 0.55, cy + w * 1.4), w // 2, fill=(255, 255, 255, 255))
    else:                   # 立った受話器（応答）
        d.rounded_rectangle((cx - w * 0.6, cy - r * 0.45, cx + w * 0.6, cy + r * 0.45), w, fill=(255, 255, 255, 255))
        d.rounded_rectangle((cx - w * 1.4, cy - r * 0.5, cx + w * 0.4, cy - r * 0.28), w // 2, fill=(255, 255, 255, 255))
        d.rounded_rectangle((cx - w * 1.4, cy + r * 0.28, cx + w * 0.4, cy + r * 0.5), w // 2, fill=(255, 255, 255, 255))


def scr_incoming(sw, sh, lt, number, sub="不明な番号"):
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(0, sh, 4):        # 上から下へ、紺→濃い灰
        u = y / sh
        d.rectangle((0, y, sw, y + 4), fill=(int(40 + 20 * u), int(52 + 10 * u), int(84 - 20 * u), 255))
    _status(d, sw, "着信")
    cx, cy, r = sw // 2, 210 * S, 62 * S
    for k in range(3):               # 鳴っている輪
        ph = (lt * 1.4 + k / 3) % 1
        rr = r + ph * 70 * S
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, int(120 * (1 - ph))), width=3 * S)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(150, 156, 170, 255))
    d.text((cx, cy + 4 * S), "?", font=font(70, 900), fill=(255, 255, 255, 255), anchor="mm")
    f = font(36, 800)
    while f.getlength(number) > sw - 40 * S:
        f = font(f.size // S - 2, 800)
    d.text((cx, 340 * S), number, font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text((cx, 392 * S), sub, font=font(24, 600), fill=(220, 224, 235, 255), anchor="mm")
    by = sh - 120 * S
    _button(d, sw // 2 - 100 * S, by, 44 * S, (226, 60, 60, 255), "end")
    _button(d, sw // 2 + 100 * S, by, 44 * S, (60, 190, 90, 255), "ans")
    d.text((sw // 2 - 100 * S, by + 66 * S), "拒否", font=font(20, 700), fill=(255, 255, 255, 230), anchor="mm")
    d.text((sw // 2 + 100 * S, by + 66 * S), "応答", font=font(20, 700), fill=(255, 255, 255, 230), anchor="mm")
    return im


def scr_video(sw, sh, lt, bubble=None, bubble_t=0.0):
    """ビデオ通話：制服の男（顔は影）、警察手帳と逮捕状。"""
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(0, sh, 4):        # うしろの壁（灰青）
        u = y / sh
        d.rectangle((0, y, sw, y + 4), fill=(int(120 - 30 * u), int(132 - 30 * u), int(150 - 30 * u), 255))
    d.rectangle((0, int(sh * 0.12), sw, int(sh * 0.14)), fill=(96, 104, 122, 255))     # 壁の線
    sway = math.sin(lt * 2.2) * 3 * S
    cx = sw // 2 + sway
    # 体（紺の制服）
    d.polygon([(cx - 170 * S, sh), (cx - 140 * S, 420 * S), (cx - 60 * S, 370 * S), (cx + 60 * S, 370 * S), (cx + 140 * S, 420 * S), (cx + 170 * S, sh)], fill=(28, 44, 86, 255))
    d.polygon([(cx - 30 * S, 372 * S), (cx, 430 * S), (cx + 30 * S, 372 * S)], fill=(210, 214, 222, 255))      # シャツ
    d.polygon([(cx - 10 * S, 380 * S), (cx, 470 * S), (cx + 10 * S, 380 * S)], fill=(30, 36, 60, 255))         # ネクタイ
    for k in (-1, 1):
        d.ellipse((cx + k * 96 * S - 8 * S, 440 * S, cx + k * 96 * S + 8 * S, 456 * S), fill=(214, 180, 70, 255))
    # 頭（影：顔は描かない）と帽子
    d.ellipse((cx - 62 * S, 220 * S, cx + 62 * S, 362 * S), fill=(24, 26, 34, 255))
    d.rectangle((cx - 24 * S, 340 * S, cx + 24 * S, 384 * S), fill=(24, 26, 34, 255))
    d.chord((cx - 70 * S, 168 * S, cx + 70 * S, 290 * S), 180, 360, fill=(22, 36, 72, 255))
    d.rectangle((cx - 70 * S, 228 * S, cx + 70 * S, 252 * S), fill=(22, 36, 72, 255))
    d.ellipse((cx - 84 * S, 242 * S, cx + 84 * S, 266 * S), fill=(14, 18, 30, 255))                         # つば
    d.ellipse((cx - 13 * S, 198 * S, cx + 13 * S, 224 * S), fill=(220, 186, 72, 255))                       # 帽章
    # 左手：警察手帳（開いた黒い手帳に金の記章）
    bx, by = cx - 150 * S, 480 * S
    d.rounded_rectangle((bx, by, bx + 120 * S, by + 150 * S), 8 * S, fill=(40, 26, 20, 255), outline=(14, 10, 8, 255), width=2 * S)
    d.ellipse((bx + 30 * S, by + 18 * S, bx + 90 * S, by + 78 * S), fill=(214, 176, 64, 255))
    d.regular_polygon((bx + 60 * S, by + 48 * S, 22 * S), 5, fill=(170, 130, 40, 255))
    d.rectangle((bx + 18 * S, by + 96 * S, bx + 102 * S, by + 104 * S), fill=(214, 176, 64, 200))
    d.rectangle((bx + 18 * S, by + 114 * S, bx + 80 * S, by + 120 * S), fill=(214, 176, 64, 160))
    # 右手：逮捕状（白い紙に赤い印）
    ax, ay = cx + 34 * S, 470 * S
    d.polygon([(ax, ay + 6 * S), (ax + 140 * S, ay), (ax + 148 * S, ay + 190 * S), (ax + 8 * S, ay + 196 * S)], fill=(250, 248, 240, 255), outline=(150, 150, 150, 255))
    d.text((ax + 74 * S, ay + 36 * S), "逮捕状", font=font(30, 900), fill=(20, 20, 24, 255), anchor="mm")
    for k in range(5):
        d.rectangle((ax + 20 * S, ay + (72 + 18 * k) * S, ax + (120 - 10 * (k % 2)) * S, ay + (78 + 18 * k) * S), fill=(120, 120, 124, 255))
    d.ellipse((ax + 92 * S, ay + 150 * S, ax + 130 * S, ay + 188 * S), outline=(210, 40, 40, 255), width=4 * S)
    # 上：通話の表示、右上：自分の小窓
    d.rectangle((0, 0, sw, 84 * S), fill=(0, 0, 0, 110))
    _status(d, sw)
    m, ss = int(lt) // 60, int(lt) % 60 + 12
    d.text((sw // 2, 60 * S), f"ビデオ通話  00:{ss:02d}", font=font(20, 700), fill=(255, 255, 255, 235), anchor="mm")
    d.rounded_rectangle((sw - 104 * S, 100 * S, sw - 20 * S, 220 * S), 12 * S, fill=(244, 214, 214, 255), outline=(255, 255, 255, 255), width=3 * S)
    d.ellipse((sw - 80 * S, 120 * S, sw - 44 * S, 156 * S), fill=(30, 26, 30, 255))                     # 自分（黒髪）
    d.rectangle((sw - 92 * S, 170 * S, sw - 32 * S, 220 * S), fill=(200, 50, 56, 255))                  # 赤いニット
    _button(d, sw // 2, sh - 70 * S, 36 * S, (226, 60, 60, 255), "end")
    if bubble and lt >= bubble_t:
        u = back((lt - bubble_t) / 0.25)
        bw, bh = sw - 60 * S, 76 * S
        x0, y0 = 30 * S, 290 * S
        lay = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 20 * S, fill=(255, 255, 255, 245), outline=(30, 30, 34, 255), width=3 * S)
        dl.polygon([(x0 + bw // 2 - 14 * S, y0 + bh), (x0 + bw // 2 + 14 * S, y0 + bh), (x0 + bw // 2, y0 + bh + 22 * S)], fill=(255, 255, 255, 245))
        dl.text((x0 + bw // 2, y0 + bh // 2), bubble, font=font(28, 900), fill=(20, 20, 24, 255), anchor="mm")
        lay = lay.resize((max(1, int(sw * u)), max(1, int(sh * u))), Image.LANCZOS) if u < 0.999 else lay
        im.alpha_composite(lay, ((sw - lay.width) // 2, (sh - lay.height) // 3) if u < 0.999 else (0, 0))
    return im


def scr_chat(sw, sh, lt):
    """メッセージアプリ：相手は「警察官」。ビデオ通話に切りかえるよう誘う。"""
    im = Image.new("RGBA", (sw, sh), (138, 168, 206, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, sw, 110 * S), fill=(40, 46, 60, 255))
    _status(d, sw)
    d.text((sw // 2, 76 * S), "警察官（捜査二課）", font=font(26, 800), fill=(255, 255, 255, 255), anchor="mm")
    msgs = [("警察です。至急、確認したい", "ことがあります"), ("このあと", "ビデオ通話に切りかえます"), ("だれにも言わないで", "ください")]
    y = 150 * S
    for k, (a, b) in enumerate(msgs):
        if lt < 0.2 + 0.45 * k:
            break
        u = back((lt - 0.2 - 0.45 * k) / 0.2)
        d.ellipse((18 * S, y, 66 * S, y + 48 * S), fill=(28, 44, 86, 255))
        bw = int((sw - 110 * S) * min(1, u))
        d.rounded_rectangle((80 * S, y, 80 * S + bw, y + 104 * S), 22 * S, fill=(255, 255, 255, 255))
        if u > 0.8:
            d.text((100 * S, y + 32 * S), a, font=font(23, 700), fill=(20, 20, 24, 255), anchor="lm")
            d.text((100 * S, y + 72 * S), b, font=font(23, 700), fill=(20, 20, 24, 255), anchor="lm")
        y += 132 * S
    if lt >= 1.6:                    # ビデオ通話の呼び出し
        d.rounded_rectangle((60 * S, y + 6 * S, sw - 60 * S, y + 96 * S), 22 * S, fill=(60, 190, 90, 255))
        d.text((sw // 2, y + 51 * S), "ビデオ通話に参加", font=font(26, 900), fill=(255, 255, 255, 255), anchor="mm")
    return im


def scr_transfer(sw, sh, lt):
    im = Image.new("RGBA", (sw, sh), (246, 247, 250, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, sw, 110 * S), fill=(24, 74, 150, 255))
    _status(d, sw)
    d.text((sw // 2, 76 * S), "振込", font=font(30, 900), fill=(255, 255, 255, 255), anchor="mm")
    rows = (("振込先", "ケイサツ　カクニン"), ("口座", "普通 ●●●●●●●"), ("金額", "300,000 円"))
    y = 160 * S
    for k, (a, b) in enumerate(rows):
        d.text((34 * S, y), a, font=font(22, 700), fill=(110, 114, 124, 255), anchor="lm")
        big = k == 2
        d.text((34 * S, y + 46 * S), b, font=font(40 if big else 28, 900), fill=(20, 20, 24, 255) if not big else (200, 30, 40, 255), anchor="lm")
        d.line((34 * S, y + 86 * S, sw - 34 * S, y + 86 * S), fill=(214, 216, 222, 255), width=2 * S)
        y += 130 * S
    d.rounded_rectangle((40 * S, sh - 170 * S, sw - 40 * S, sh - 90 * S), 18 * S, fill=(24, 74, 150, 255))
    d.text((sw // 2, sh - 130 * S), "振込する", font=font(30, 900), fill=(255, 255, 255, 255), anchor="mm")
    return im


def scr_call(sw, sh, lt, ended_t=None):
    """通話中 →（ended_t で）通話終了。"""
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(0, sh, 4):
        u = y / sh
        d.rectangle((0, y, sw, y + 4), fill=(int(44 + 16 * u), int(48 + 8 * u), int(64 - 10 * u), 255))
    _status(d, sw, "通話中" if ended_t is None or lt < ended_t else "通話終了")
    cx = sw // 2
    d.ellipse((cx - 60 * S, 150 * S, cx + 60 * S, 270 * S), fill=(28, 44, 86, 255))
    d.chord((cx - 52 * S, 140 * S, cx + 52 * S, 220 * S), 180, 360, fill=(14, 22, 44, 255))
    d.text((cx, 320 * S), "警察官を名乗る男", font=font(28, 900), fill=(255, 255, 255, 255), anchor="mm")
    ss = 34 + int(lt)
    d.text((cx, 364 * S), f"00:{ss:02d}" if ended_t is None or lt < ended_t else "", font=font(24, 600), fill=(220, 224, 235, 255), anchor="mm")
    for k in range(6):
        r_, c_ = divmod(k, 3)
        x = cx + (c_ - 1) * 110 * S
        yy = 440 * S + r_ * 110 * S
        d.ellipse((x - 38 * S, yy - 38 * S, x + 38 * S, yy + 38 * S), fill=(255, 255, 255, 40))
    by = sh - 110 * S
    if ended_t is not None and lt < ended_t:      # 「切る」を光らせる
        ph = (lt * 1.6) % 1
        rr = 52 * S + ph * 40 * S
        d.ellipse((cx - rr, by - rr, cx + rr, by + rr), outline=(255, 120, 120, int(200 * (1 - ph))), width=4 * S)
    pressed = ended_t is not None and lt >= ended_t
    _button(d, cx, by, (46 if not pressed else 40) * S, (226, 60, 60, 255) if not pressed else (150, 40, 40, 255), "end")
    if pressed:
        d.text((cx, by - 90 * S), "切りました", font=font(30, 900), fill=(255, 255, 255, 255), anchor="mm")
    return im


def scr_dial(sw, sh, lt, typed_t):
    """自分でかけ直す：#9110 を押す。"""
    im = Image.new("RGBA", (sw, sh), (250, 250, 252, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, sw, 40 * S), fill=(230, 232, 238, 255))
    d.text((28 * S, 22 * S), "9:41", font=font(20, 700), fill=(40, 40, 44, 255), anchor="lm")
    num = "#9110"
    n = 0 if lt < typed_t else min(len(num), 1 + int((lt - typed_t) / 0.22))
    d.text((sw // 2, 120 * S), num[:n] if n else " ", font=font(56, 800), fill=(20, 20, 24, 255), anchor="mm")
    if n == len(num):
        d.text((sw // 2, 180 * S), "警察相談専用電話", font=font(24, 800), fill=(24, 74, 150, 255), anchor="mm")
    keys = "123456789*0#"
    hit = num[n - 1] if n else None
    for k, ch in enumerate(keys):
        r_, c_ = divmod(k, 3)
        x = sw // 2 + (c_ - 1) * 112 * S
        y = 270 * S + r_ * 96 * S
        on = ch == hit and lt - typed_t - (n - 1) * 0.22 < 0.15
        d.ellipse((x - 40 * S, y - 40 * S, x + 40 * S, y + 40 * S), fill=(200, 214, 236, 255) if on else (232, 234, 240, 255))
        d.text((x, y), ch, font=font(34, 700), fill=(20, 20, 24, 255), anchor="mm")
    _button(d, sw // 2, sh - 70 * S, 40 * S, (60, 190, 90, 255), "ans")
    return im


# ---------- 上にのせる印 ----------
def stamp_x(lay, cx, cy, u, size):
    d = ImageDraw.Draw(lay)
    sc = back(u)
    r = size * sc
    w = int(size * 0.26 * sc)
    for col, ww in (((255, 255, 255, 255), w + 10 * S), ((222, 30, 40, 255), w)):
        d.line((cx - r, cy - r, cx + r, cy + r), fill=col, width=ww)
        d.line((cx - r, cy + r, cx + r, cy - r), fill=col, width=ww)


def stamp_text(lay, cx, cy, u, s):
    d = ImageDraw.Draw(lay)
    sc = back(u)
    f = font(max(10, int(60 * sc)), 900)
    w = f.getlength(s) + 50 * S * sc
    h = 110 * S * sc
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 18 * S, fill=(255, 255, 255, 235), outline=(222, 30, 40, 255), width=int(9 * S * sc) + 1)
    d.text((cx, cy), s, font=f, fill=(222, 30, 40, 255), anchor="mm")


# ---------- 電話の本体（紙） ----------
def phone_card(screen, shake=0.0):
    pw, ph = PW * S, PH * S
    pad = 30 * S
    im = Image.new("RGBA", (pw + pad * 2, ph + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 8 * S, pad + 14 * S, pad + pw + 8 * S, pad + ph + 14 * S), 56 * S, fill=(30, 20, 10, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + pw, pad + ph), 56 * S, fill=(250, 245, 232, 255), outline=(150, 128, 100, 255), width=2 * S)   # 紙のふち
    b = 12 * S
    d.rounded_rectangle((pad + b, pad + b, pad + pw - b, pad + ph - b), 46 * S, fill=(28, 30, 36, 255))                                   # 本体
    s = 10 * S
    x0, y0 = pad + b + s, pad + b + s
    sw, shh = pw - 2 * (b + s), ph - 2 * (b + s)
    scr = screen.resize((sw, shh)) if screen.size != (sw, shh) else screen
    mask = Image.new("L", (sw, shh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, shh - 1), 36 * S, fill=255)
    im.paste(scr, (x0, y0), Image.composite(scr.getchannel("A"), Image.new("L", (sw, shh), 0), mask))
    d.rounded_rectangle((pad + pw // 2 - 50 * S, y0 + 6 * S, pad + pw // 2 + 50 * S, y0 + 28 * S), 11 * S, fill=(14, 14, 18, 255))       # 上の黒い切りかき
    return im


def screen_size():
    b, s = 12 * S, 10 * S
    return PW * S - 2 * (b + s), PH * S - 2 * (b + s)


def scene_cfg(ST, cap_t):
    """場面ごとに：(出る時刻, 画面を作る関数(lt), 印 [(時刻, 種類, 文字)])"""
    num = "080-●●●●-●●●●"
    return {
        "s01_open": (ST["s01_open"] + 0.15, lambda lt, sw, sh: scr_incoming(sw, sh, lt, num), [], cap_t("s01_open", 1) - 0.12),
        "s02_video": (cap_t("s02_video", 2) + 0.05, lambda lt, sw, sh: scr_video(sw, sh, lt), [], None),
        "s07_video": (ST["s07_video"] + 0.15, lambda lt, sw, sh: scr_video(sw, sh, lt), [(cap_t("s07_video", 4), "x", "")], None),
        "s07b_line": (ST["s07b_line"] + 0.1, lambda lt, sw, sh: scr_chat(sw, sh, lt), [(cap_t("s07b_line", 3), "x", "")], None),
        "s07c_check": (ST["s07c_check"] + 0.15, lambda lt, sw, sh: scr_video(sw, sh, lt, "「身体検査」をします", 0.9), [(cap_t("s07c_check", 4), "x", "")], None),
        "s08_money": (ST["s08_money"] + 0.15, lambda lt, sw, sh: scr_transfer(sw, sh, lt), [(cap_t("s08_money", 3), "x", "")], None),
        "s09_hangup": (ST["s09_hangup"] + 0.15, lambda lt, sw, sh, e=cap_t("s09_hangup", 3) + 0.2 - (ST["s09_hangup"] + 0.15): scr_call(sw, sh, lt, e), [], None),
        "s09b_call": (ST["s09b_call"] + 0.15, lambda lt, sw, sh, e=cap_t("s09b_call", 2) - (ST["s09b_call"] + 0.15): scr_dial(sw, sh, lt, e), [], None),
        "s10_number": (ST["s10_number"] + 0.1, lambda lt, sw, sh: scr_incoming(sw, sh, lt, "+●●● ●●-●●●●-●●●●", "海外からの着信"), [(cap_t("s10_number", 2), "t", "出ない")], None),
        "s13_loop": (ST["s13_loop"] + 0.05, lambda lt, sw, sh: scr_incoming(sw, sh, lt, num), [], None),
    }


_CFG = None


def overlay(g, scene, t, ST, cap_t):
    global _CFG
    if _CFG is None:
        _CFG = scene_cfg(ST, cap_t)
    if scene not in _CFG:
        return
    t_in, fn, marks, t_out = _CFG[scene]
    if t < t_in or (t_out is not None and t >= t_out + 0.2):
        return
    lt = t - t_in
    sw, sh = screen_size()
    scr = fn(lt, sw, sh)
    card = phone_card(scr)
    lay = Image.new("RGBA", card.size, (0, 0, 0, 0))
    for (tm, kind, s) in marks:
        if t >= tm:
            u = (t - tm) / 0.25
            if kind == "x":
                stamp_x(lay, card.width // 2, card.height // 2, u, 150 * S)
            else:
                stamp_text(lay, card.width // 2, card.height // 2 + 40 * S, u, s)
    card.alpha_composite(lay)
    card = card.resize((card.width // S, card.height // S), Image.LANCZOS)
    # 出るとき：下から少し上がって、ふわっと
    u = ease(lt / 0.28)
    a = u
    if t_out is not None and t > t_out:
        a *= max(0.0, 1 - (t - t_out) / 0.2)
    dy = int((1 - u) * 50)
    rot = (1 - u) * -4 + math.sin(lt * 1.3) * 0.6       # 紙らしく少しかたむく
    card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 0.999:
        card.putalpha(card.getchannel("A").point(lambda v: int(v * a)))
    g.alpha_composite(card, (PX - 30 + (PW + 60 - card.width) // 2, PY - 30 + dy + (PH + 60 - card.height) // 2))
