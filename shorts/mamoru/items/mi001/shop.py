"""MI-001：商品ページ（どこのお店でもない架空のお店）と、商品の紙の小物（実物の見た目をまねる）。
- 商品ページは左のスマホ（police/phone.py の紙のスマホ）に出す。実在の通販サイトのロゴ・色・形はまねない。
- 星の評価は、確かな数字がないので出さない。値段は字幕の下と商品ページだけ（「定価」「参考価格」）。
overlay(g, scene, t, st, sw_t) を compose から毎コマ呼ぶ。"""
import importlib.util
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script as S  # noqa: E402

_spec = importlib.util.spec_from_file_location("phone", os.path.join(HERE, "..", "..", "police", "phone.py"))
PH = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PH)
font, ease, back = PH.font, PH.ease, PH.back
K = PH.S                       # 2倍で描く
PAPER = (246, 238, 220)
INK = (110, 74, 44)
ITEMS = {it["n"]: it for it in S.ITEMS}
SCENE_N = {L["scene"]: L.get("n") for L in S.LINES}


# ---------- 紙のふち ----------
def paper_rim(im, r=9):
    """小物の形のまわりに、クリーム色の紙のふちと茶色の細い線、やわらかい影。"""
    a = im.getchannel("A")
    pad = r * 3
    big = Image.new("L", (im.width + pad * 2, im.height + pad * 2), 0)
    big.paste(a, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(r * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0)
    line = rim.filter(ImageFilter.MaxFilter(5))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sh.paste((40, 24, 10, 110), (0, 0), line.filter(ImageFilter.GaussianBlur(8)))
    out.alpha_composite(sh, (0, 0))
    out.paste((*INK, 255), (0, 0), line)
    rng = np.random.default_rng(5)
    tex = (rng.random((big.size[1], big.size[0])) * 14 - 7).astype(np.int16)
    pc = np.clip(np.array(PAPER, np.int16)[None, None, :] + tex[:, :, None], 0, 255).astype(np.uint8)
    out.paste(Image.fromarray(pc, "RGB").convert("RGBA"), (0, 0), rim)
    out.alpha_composite(im, (pad, pad))
    return out


def _fluff(d, box, col, n, seed, r=5):
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


# ---------- 紙の小物（実物の見た目をまねる。大きさは 2倍） ----------
def prop_dakimakura(lt=0.0, heat=True):
    """サンコー「推しの温もり抱き枕」：白い長い抱き枕、端からUSB-Cのコードがモバイルバッテリーへ。"""
    w, h = 300 * K, 760 * K
    im = Image.new("RGBA", (w + 260 * K, h + 40 * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 30 * K, 20 * K
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 140 * K, fill=(250, 250, 247, 255), outline=(170, 162, 150, 255), width=4 * K)
    d.rounded_rectangle((x0 + 26 * K, y0 + 40 * K, x0 + 90 * K, y0 + h - 40 * K), 40 * K, fill=(236, 234, 228, 255))     # 影の面
    d.line((x0 + w // 2, y0 + 30 * K, x0 + w // 2, y0 + h - 30 * K), fill=(222, 218, 210, 255), width=3 * K)              # ぬい目
    if heat:                                                                                                                 # 中のシートヒーター（あたたかい色）
        a = int(90 + 50 * math.sin(lt * 3))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((x0 + 60 * K, y0 + 150 * K, x0 + w - 60 * K, y0 + h - 160 * K), 60 * K, fill=(255, 150, 90, a))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30 * K)))
        d = ImageDraw.Draw(im)
    cx, cy = x0 + w - 40 * K, y0 + h - 70 * K                                                                               # コード → バッテリー
    d.line([(cx, cy), (cx + 80 * K, cy + 10 * K), (cx + 140 * K, cy - 60 * K), (cx + 180 * K, cy - 110 * K)], fill=(60, 60, 64, 255), width=7 * K, joint="curve")
    bx, by = cx + 150 * K, cy - 260 * K
    d.rounded_rectangle((bx, by, bx + 80 * K, by + 150 * K), 14 * K, fill=(70, 74, 82, 255), outline=(30, 30, 34, 255), width=3 * K)
    for k in range(4):
        d.ellipse((bx + 18 * K + k * 13 * K, by + 20 * K, bx + 26 * K + k * 13 * K, by + 28 * K), fill=(120, 220, 140, 255))
    return paper_rim(im)


def prop_pocket(lt=0.0, heat=True):
    """サンコー「おなかぽかぽかポッケ」：ふわもこの小さいブランケットに細いベルト、ボタンでポケットになる。灰色。"""
    w, h = 520 * K, 320 * K
    im = Image.new("RGBA", (w + 520 * K, h + 80 * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 260 * K, 40 * K
    by = y0 + 150 * K
    for xa, xb in ((20 * K, x0 + 30 * K), (x0 + w - 30 * K, x0 + w + 240 * K)):            # 細いベルト（左右に長く）
        d.rounded_rectangle((xa, by, xb, by + 34 * K), 17 * K, fill=(96, 98, 106, 255))
    d.rounded_rectangle((60 * K, by - 8 * K, 110 * K, by + 42 * K), 8 * K, outline=(60, 60, 66, 255), width=6 * K)   # バックル
    rng = np.random.default_rng(9)
    for k in range(60):                                                                    # もこもこのふち
        a_ = k / 60 * 2 * math.pi
        cx_, cy_ = x0 + w / 2 + math.cos(a_) * (w / 2 - 20 * K), y0 + h / 2 + math.sin(a_) * (h / 2 - 20 * K)
        r_ = (26 + rng.random() * 8) * K
        d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(176, 178, 184, 255))
    d.ellipse((x0 + 10 * K, y0 + 10 * K, x0 + w - 10 * K, y0 + h - 10 * K), fill=(180, 182, 188, 255))
    _fluff(d, (x0 + 50 * K, y0 + 40 * K, x0 + w - 50 * K, y0 + h - 40 * K), (198, 200, 206, 255), 240, 3, 6 * K)
    d.rounded_rectangle((x0 + 40 * K, y0 + 20 * K, x0 + w - 40 * K, y0 + 110 * K), 40 * K, fill=(162, 164, 170, 255))     # 折り返し（ポケットの口）
    _fluff(d, (x0 + 60 * K, y0 + 30 * K, x0 + w - 60 * K, y0 + 100 * K), (186, 188, 194, 255), 90, 4, 5 * K)
    for bx in (x0 + 52 * K, x0 + w - 86 * K):                                                 # はしのボタン
        d.ellipse((bx, y0 + 96 * K, bx + 34 * K, y0 + 130 * K), fill=(240, 240, 236, 255), outline=(100, 100, 104, 255), width=3 * K)
    if heat:
        a = int(110 + 60 * math.sin(lt * 3))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse((x0 + 120 * K, y0 + 100 * K, x0 + w - 120 * K, y0 + h - 50 * K), fill=(255, 150, 90, a))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(34 * K)))
    return paper_rim(im)


def prop_arm(lt=0.0, color=(40, 40, 44)):
    """エレコム「Zアーム型スタンド」：金属のクランプ、Z字に折れる細いアーム、ボールジョイントのホルダーにスマホ。"""
    W_, H_ = 620 * K, 700 * K
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # クランプ（金属）
    cx, cy = 90 * K, 560 * K
    d.rectangle((cx - 50 * K, cy, cx + 50 * K, cy + 30 * K), fill=(190, 194, 200, 255), outline=(110, 114, 120, 255), width=3 * K)
    d.rectangle((cx - 50 * K, cy + 30 * K, cx - 26 * K, cy + 120 * K), fill=(190, 194, 200, 255), outline=(110, 114, 120, 255), width=3 * K)
    d.rectangle((cx - 50 * K, cy + 100 * K, cx + 50 * K, cy + 124 * K), fill=(190, 194, 200, 255), outline=(110, 114, 120, 255), width=3 * K)
    d.line((cx + 20 * K, cy + 124 * K, cx + 20 * K, cy + 60 * K), fill=(90, 94, 100, 255), width=8 * K)                        # しめるねじ
    # Z字のアーム（少しゆれる）
    sw_ = math.sin(lt * 1.6) * 6 * K
    p = [(cx, cy), (cx + 40 * K, 300 * K), (cx + 330 * K + sw_, 380 * K), (cx + 360 * K + sw_, 150 * K)]
    for a_, b_ in zip(p, p[1:]):
        d.line([a_, b_], fill=(*color, 255), width=16 * K)
    for q in p[1:3]:
        d.ellipse((q[0] - 16 * K, q[1] - 16 * K, q[0] + 16 * K, q[1] + 16 * K), fill=(70, 70, 76, 255))
    hx, hy = p[3]
    d.ellipse((hx - 22 * K, hy - 22 * K, hx + 22 * K, hy + 22 * K), fill=(90, 90, 96, 255), outline=(30, 30, 34, 255), width=3 * K)   # ボールジョイント
    # ホルダーにスマホ（横向き、動画）
    pw, ph = 300 * K, 160 * K
    x0, y0 = hx - pw // 2, hy - ph - 10 * K
    d.rounded_rectangle((x0 - 10 * K, y0 - 10 * K, x0 + pw + 10 * K, y0 + ph + 10 * K), 22 * K, fill=(28, 30, 36, 255))
    d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), 14 * K, fill=(120, 180, 230, 255))
    d.polygon([(x0 + 120 * K, y0 + 50 * K), (x0 + 120 * K, y0 + 110 * K), (x0 + 175 * K, y0 + 80 * K)], fill=(255, 255, 255, 230))  # 再生
    d.rectangle((x0 - 14 * K, y0 + 40 * K, x0, y0 + 120 * K), fill=(*color, 255))                                                 # はさむつめ
    d.rectangle((x0 + pw, y0 + 40 * K, x0 + pw + 14 * K, y0 + 120 * K), fill=(*color, 255))
    return paper_rim(im)


def prop_xr(lt=0.0):
    """VITURE「Pro 2」：サングラスのような黒い細いフレーム、つるの先からUSB-Cのコード。"""
    W_, H_ = 640 * K, 300 * K
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 60 * K
    for x0 in (60 * K, 330 * K):
        d.rounded_rectangle((x0, y, x0 + 240 * K, y + 120 * K), 46 * K, fill=(30, 32, 40, 255), outline=(10, 10, 14, 255), width=6 * K)
        d.rounded_rectangle((x0 + 30 * K, y + 20 * K, x0 + 120 * K, y + 44 * K), 12 * K, fill=(120, 130, 170, 160))         # レンズの光
    d.rectangle((60 * K, y, 570 * K, y + 18 * K), fill=(18, 18, 22, 255))                                                     # 上のフレーム（細い）
    d.arc((280 * K, y + 40 * K, 350 * K, y + 110 * K), 200, 340, fill=(18, 18, 22, 255), width=10 * K)                         # 鼻
    d.line([(570 * K, y + 20 * K), (620 * K, y + 40 * K)], fill=(18, 18, 22, 255), width=10 * K)                               # つる
    d.line([(620 * K, y + 40 * K), (610 * K, y + 120 * K), (560 * K, y + 200 * K), (520 * K, 280 * K)], fill=(60, 60, 64, 255), width=6 * K, joint="curve")   # コード
    return paper_rim(im)


def prop_hub(lt=0.0, temp="22℃", on=False):
    """SwitchBot「ハブ4」：黒い本体を机に斜めに置く。前に2.8インチの画面、右に回すダイヤル。"""
    W_, H_ = 520 * K, 400 * K
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(40 * K, 360 * K), (480 * K, 360 * K), (450 * K, 40 * K), (70 * K, 40 * K)], fill=(32, 33, 38, 255), outline=(10, 10, 12, 255))   # 本体（斜め）
    d.rectangle((40 * K, 352 * K, 480 * K, 380 * K), fill=(20, 20, 24, 255))                                                    # 置いた足
    sx0, sy0, sx1, sy1 = 105 * K, 85 * K, 330 * K, 300 * K                                                                       # 画面
    d.rounded_rectangle((sx0, sy0, sx1, sy1), 16 * K, fill=(20, 60, 90, 255) if on else (24, 40, 56, 255))
    d.text(((sx0 + sx1) // 2, sy0 + 70 * K), temp, font=font(44, 900), fill=(255, 255, 255, 255), anchor="mm")
    d.text(((sx0 + sx1) // 2, sy0 + 130 * K), "暖房 ON" if on else "エアコン", font=font(22, 800), fill=(255, 190, 120, 255) if on else (200, 210, 220, 255), anchor="mm")
    for k in range(4):                                                                                                           # ショートカット
        x = sx0 + 22 * K + k * 52 * K
        d.rounded_rectangle((x, sy1 - 52 * K, x + 40 * K, sy1 - 16 * K), 8 * K, fill=(60, 90, 120, 255))
    dx, dy, r = 400 * K, 190 * K, 46 * K                                                                                          # ダイヤル
    d.ellipse((dx - r, dy - r, dx + r, dy + r), fill=(70, 72, 80, 255), outline=(150, 152, 160, 255), width=4 * K)
    a = lt * 2.0
    d.line((dx, dy, dx + math.cos(a) * r * 0.7, dy + math.sin(a) * r * 0.7), fill=(230, 230, 236, 255), width=5 * K)
    d.ellipse((dx - 12 * K, dy + 70 * K, dx + 12 * K, dy + 94 * K), fill=(90, 92, 100, 255))                                    # ボタン
    return paper_rim(im)


def prop_for(n, lt=0.0, on=False):
    return {1: lambda: prop_dakimakura(lt), 2: lambda: prop_pocket(lt), 3: lambda: prop_arm(lt), 4: lambda: prop_xr(lt),
            5: lambda: prop_hub(lt, "22℃" if on else "16℃", on)}[n]()


# ---------- 商品ページ（架空のお店「くらしの紙ストア」） ----------
SHOP = "くらしの紙ストア"


def _fit(text, size, wgt, maxw):
    f = font(size, wgt)
    while f.getlength(text) > maxw and size > 14:
        size -= 1
        f = font(size, wgt)
    return f


def scr_shop(sw, sh, lt, it):
    im = Image.new("RGBA", (sw, sh), (250, 247, 240, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, sw, 110 * K), fill=(118, 84, 56, 255))                     # 上の帯（紙の茶色）
    d.text((28 * K, 22 * K), "9:41", font=font(20, 700), fill=(255, 255, 255, 230), anchor="lm")
    d.text((sw // 2, 76 * K), SHOP, font=font(26, 900), fill=(255, 248, 230, 255), anchor="mm")
    # 写真の代わりの絵（紙の小物）
    box = (24 * K, 124 * K, sw - 24 * K, 340 * K)
    d.rounded_rectangle(box, 18 * K, fill=(236, 230, 216, 255))
    pr = prop_for(it["n"], lt)
    bw, bh = box[2] - box[0] - 30 * K, box[3] - box[1] - 30 * K
    k = min(bw / pr.width, bh / pr.height)
    pr = pr.resize((max(1, int(pr.width * k)), max(1, int(pr.height * k))), Image.LANCZOS)
    im.alpha_composite(pr, ((box[0] + box[2] - pr.width) // 2, (box[1] + box[3] - pr.height) // 2))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((box[0] + 10 * K, box[1] + 10 * K, box[0] + 92 * K, box[1] + 46 * K), 10 * K, fill=(222, 60, 60, 255))
    d.text((box[0] + 51 * K, box[1] + 28 * K), "NEW", font=font(20, 900), fill=(255, 255, 255, 255), anchor="mm")
    y = 362 * K
    d.text((26 * K, y), it["maker"], font=font(20, 700), fill=(110, 110, 116, 255), anchor="lm")
    y += 34 * K
    f = _fit(it["name"], 30, 900, sw - 52 * K)
    d.text((26 * K, y), it["name"], font=f, fill=(24, 24, 28, 255), anchor="lm")
    y += 38 * K
    d.text((26 * K, y), it["when"], font=font(21, 800), fill=(70, 110, 160, 255), anchor="lm")
    y += 46 * K
    if it.get("price"):
        d.text((26 * K, y), it["price"], font=font(38, 900), fill=(200, 40, 40, 255), anchor="lm")
        pw = font(38, 900).getlength(it["price"])
        d.text((34 * K + pw, y + 4 * K), f"（{it['price_tag']}）", font=font(18, 800), fill=(120, 120, 124, 255), anchor="lm")
        y += 46 * K
    for k_, p in enumerate(it["points"]):                                         # 特長（1つずつ出る）
        if lt < 0.35 + 0.3 * k_:
            break
        d.ellipse((26 * K, y - 12 * K, 50 * K, y + 12 * K), fill=(90, 170, 110, 255))
        d.line([(32 * K, y), (37 * K, y + 6 * K), (45 * K, y - 6 * K)], fill=(255, 255, 255, 255), width=3 * K)
        d.text((62 * K, y), p, font=_fit(p, 23, 800, sw - 90 * K), fill=(40, 40, 44, 255), anchor="lm")
        y += 38 * K
    d.rounded_rectangle((40 * K, sh - 74 * K, sw - 40 * K, sh - 24 * K), 25 * K, fill=(232, 164, 60, 255))
    d.text((sw // 2, sh - 49 * K), "くわしく見る", font=font(24, 900), fill=(255, 255, 255, 255), anchor="mm")
    return im


# ---------- ユーザーがくれた実際のページ（切り抜き・写真） ----------
PAGES = os.path.join(HERE, "pages")          # pages/1.png〜5.png（jpg も可）。あればこちらを使い、なければ架空のページ


def page_file(n):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(PAGES, f"{n}.{ext}")
        if os.path.exists(p):
            return p
    return None


_PG = {}


def scr_real(sw, sh, lt, n, dur=3.0):
    """実際のページの画像を画面の幅に合わせる。縦に長いときは、上からゆっくり下へ動かす。"""
    if n not in _PG:
        im = Image.open(page_file(n)).convert("RGBA")
        k = sw / im.width
        _PG[n] = im.resize((sw, max(1, int(im.height * k))), Image.LANCZOS)
    im = _PG[n]
    out = Image.new("RGBA", (sw, sh), (255, 255, 255, 255))
    if im.height <= sh:
        out.alpha_composite(im, (0, (sh - im.height) // 2))
    else:
        u = ease(max(0.0, (lt - 0.6) / max(0.5, dur - 0.8)))
        y = int((im.height - sh) * u)
        out.alpha_composite(im.crop((0, y, sw, y + sh)))
    return out


# ---------- 合成 ----------
def number_badge(g, n, u, at=(452, 452)):
    """左上の番号の札「1/5」（紙の丸い札がポンと出る）。"""
    sc = back(min(1.0, u))
    if sc <= 0.01:
        return
    r = int(92 * sc)
    lay = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse((130 - r - 8, 130 - r - 8, 130 + r + 8, 130 + r + 8), fill=(*PAPER, 255), outline=(*INK, 255), width=4)
    d.ellipse((130 - r, 130 - r, 130 + r, 130 + r), fill=(226, 64, 70, 255))
    if sc > 0.5:
        d.text((130, 118), str(n), font=font(int(84 * sc / K), 900), fill=(255, 255, 255, 255), anchor="mm")
        d.text((130, 178), "/5", font=font(int(30 * sc / K), 900), fill=(255, 240, 230, 255), anchor="mm")
    g.alpha_composite(lay, (at[0] - 130, at[1] - 130))


def price_line(g, it, y):
    """字幕の下：値段（声では言わない）。"""
    if not it.get("price"):
        return
    s = f"{it['price']}（{it['price_tag']}）"
    f = font(23, 900)
    w = int(f.getlength(s)) + 48
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0 = (g.width - w) // 2
    d.rounded_rectangle((x0, y, x0 + w, y + 64), 14, fill=(255, 255, 255, 235), outline=(30, 30, 34, 255), width=3)
    d.text((g.width // 2, y + 32), s, font=font(23, 900), fill=(200, 40, 40, 255), anchor="mm")
    g.alpha_composite(lay)


def heat_waves(g, cx, cy, lt, n=3):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(n):
        ph = (lt * 0.8 + k / n) % 1
        x = cx + (k - 1) * 60
        y = cy - ph * 120
        a = int(220 * math.sin(ph * math.pi))
        pts = [(x + 14 * math.sin(j / 3 + lt * 4), y - j * 6) for j in range(14)]
        d.line(pts, fill=(255, 120, 60, a), width=8)
    g.alpha_composite(lay)


def bubble(g, s, x, y, u):
    sc = back(min(1.0, u))
    if sc < 0.05:
        return
    f = font(int(26 * sc), 900)
    w = int(f.getlength(s)) + 56
    h = int(80 * sc)
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - w // 2, y - h // 2, x + w // 2, y + h // 2), 26, fill=(255, 255, 255, 245), outline=(30, 30, 34, 255), width=4)
    d.polygon([(x + w // 4, y + h // 2 - 2), (x + w // 4 + 34, y + h // 2 - 2), (x + w // 4 + 46, y + h // 2 + 30)], fill=(255, 255, 255, 245))
    d.text((x, y), s, font=f, fill=(20, 20, 24, 255), anchor="mm")
    g.alpha_composite(lay)


def place(g, im, cx, bottom, height, rot=0.0):
    k = height / im.height
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    if abs(rot) > 1e-3:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    g.alpha_composite(im, (int(cx - im.width / 2), int(bottom - im.height)))


def overlay(g, scene, t, t0, t_sw, t_md=1e9, md_kind="cu"):
    """t0：場面の頭、t_sw：寄りの画に切りかわる時刻（それまで商品ページ）。"""
    n = SCENE_N.get(scene)
    lt = t - t0
    if n:
        it = ITEMS[n]
        if t < t_sw + 0.15:                                       # 前半：左のスマホに商品ページ
            sw, sh = PH.screen_size()
            card = PH.phone_card(scr_real(sw, sh, lt, n, t_sw - t0) if page_file(n) else scr_shop(sw, sh, lt, it))
            card = card.resize((card.width // K, card.height // K), Image.LANCZOS)
            u = ease(lt / 0.28)
            a = u * (1.0 if t < t_sw else max(0.0, 1 - (t - t_sw) / 0.15))
            card = card.rotate((1 - u) * -4 + math.sin(lt * 1.3) * 0.6, resample=Image.BICUBIC, expand=True)
            if a < 0.999:
                card.putalpha(card.getchannel("A").point(lambda v: int(v * a)))
            g.alpha_composite(card, (PH.PX - 30 + (PH.PW + 60 - card.width) // 2, PH.PY - 30 + int((1 - u) * 50) + (PH.PH + 60 - card.height) // 2))
            if lt > 0.3:
                price_line(g, it, 1400)
            number_badge(g, n, lt / 0.3)
        else:                                                    # 後半：下に紙の小物（顔と字幕にかけない）
            ut = t - t_sw
            u = back(min(1.0, ut / 0.3))
            bob = 8 * math.sin(ut * 2.4)
            if t >= t_md and md_kind == "wide":                  # ひいた画：水無瀬は右、小物は左に大きく
                um = back(min(1.0, (t - t_md) / 0.3))
                big = {1: (prop_dakimakura(ut), 620, 0), 2: (prop_pocket(ut), 300, 4), 3: (prop_arm(ut), 460, 0), 4: (prop_xr(ut), 200, -6),
                       5: (prop_hub(ut, "22℃", True), 320, 3)}[n]
                hh = min(big[1], 500 * big[0].height / big[0].width)   # 横長の小物は横はば500までにして水無瀬にかけない
                place(g, big[0], 290, 1200 + bob, hh * um + 1, big[2])
                if n in (1, 2):
                    heat_waves(g, 290, 1200 - hh * 0.6, ut)
                number_badge(g, n, 1.0, (130, 470))
                return
            if n == 1:
                place(g, prop_dakimakura(ut).rotate(90, expand=True), 540, 1890 + bob, 430 * u + 1)
                heat_waves(g, 540, 1530, ut)
            elif n == 2:
                place(g, prop_pocket(ut), 540, 1890 + bob, 430 * u + 1)
                heat_waves(g, 540, 1520, ut)
            elif n == 3:
                place(g, prop_arm(ut), 560, 1900 + bob, 560 * u + 1)
            elif n == 4:
                place(g, prop_xr(ut), 540, 1860 + bob, 330 * u + 1, -4)
            elif n == 5:
                on = ut > 1.4
                place(g, prop_hub(ut, "22℃" if on else "16℃", on), 560, 1890 + bob, 420 * u + 1, 3)
                bubble(g, "エアコンつけて", 330, 1440, (ut - 0.3) / 0.3)
            number_badge(g, n, 1.0, (130, 470))
    elif scene == "s06_sum":                                     # まとめ：5つを上にならべる
        props = [prop_for(k, lt, True) for k in range(1, 6)]
        pos = [(180, 560), (480, 560), (780, 560), (180, 960), (480, 960)]     # 右下の水無瀬にかけない
        for k, (pr, (x, y)) in enumerate(zip(props, pos)):
            u = back(min(1.0, max(0.0, (lt - 0.12 * k) / 0.3)))
            if u <= 0.02:
                continue
            if k == 0:
                pr = pr.rotate(90, expand=True)
            hgt = 230 * u
            place(g, pr, x, y + hgt / 2 + 6 * math.sin(lt * 2 + k), hgt)
            lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            d.ellipse((x - 120 - 30, y - 140 - 30, x - 120 + 30, y - 140 + 30), fill=(226, 64, 70, 255), outline=(*PAPER, 255), width=4)
            d.text((x - 120, y - 140), str(k + 1), font=font(20, 900), fill=(255, 255, 255, 255), anchor="mm")
            g.alpha_composite(lay)
