"""MI-001 第2版の本編の合成。参考動画8本（items/ref/REPORT.md）の作り方：
- 1文ごとに1〜2カット（1カット 約1〜2秒）、ただのカットで切りかえる。効果音なし、明るいBGM。
- 映すのは「使っている所」がほとんど：紙の小物のアップ、手元の絵（表L）、ふとんの中の水無瀬（表K・表I）。
- 紙の部屋の画は 3D で止まった画（スチル）を書き出し（paper/i/film.js の st_*）、ここでゆっくり寄せて動かす。
- 字幕：CAP_SIZE 100、y=0.68。上の帯・番号の札・値段（声では言わない）は第1版と同じ。
usage: python3 compose2.py out.mp4   （SHARD=k/n、RESUME=1 で分けて書ける）"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MAM = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(MAM, "..", "howto"))
sys.path.insert(0, MAM)
sys.path.insert(0, HERE)
import script as S  # noqa: E402  （第2版の台本。shop.py もこれを使う）
sys.path.insert(1, os.path.join(HERE, "..", "mi001"))
import shop as SH  # noqa: E402
import hcompose as HC  # noqa: E402
import make_bgm2  # noqa: E402

W, H = 1080, 1920
FPS = 30
SR = 44100
FONTS = os.path.join(MAM, "..", "fonts")
ST = "/home/user/frames/mi001v2/st"
CUT = os.path.join(MAM, "paper", "cut")
T = json.load(open(os.path.join(HERE, "voice", "timing.json")))
TOTAL = T["total"]
LINES = T["lines"]
font, ease, back = SH.font, SH.ease, SH.back

# ---------- カット割り：文ごとに [(字幕の番号から, 画の種類, 中身)] ----------
# still：紙の部屋のスチル（ゆっくり寄る）／page：商品ページ／prop：紙の小物のアップ／hand：手元の絵（表L。なければ fb の画）
# ac：壁のエアコンが動く／sum：まとめ
PLAN = [
    [(0, "page", 1), (3, "prop", (1, "hero"))],
    [(0, "still", "K2_w"), (1, "stillz", "K2_w")],
    [(0, "hand", ("L1", ("prop", (1, "heat"))))],
    [(0, "hand", ("L2", ("prop", (1, "battery")))), (1, "prop", (1, "hero"))],
    [(0, "prop", (1, "timer")), (1, "still", "I2_c")],
    [(0, "page", 2), (3, "prop", (2, "hero"))],
    [(0, "still", "K3_w")],
    [(0, "hand", ("L3", ("prop", (2, "button"))))],
    [(0, "hand", ("L4", ("prop", (2, "phone")))), (1, "still", "K4_w")],
    [(0, "still", "I3_c")],
    [(0, "page", 3), (3, "prop", (3, "hero"))],
    [(0, "hand", ("L5", ("prop", (3, "clamp")))), (2, "stillz", "K6_w")],
    [(0, "hand", ("L6", ("prop", (3, "bend")))), (1, "still", "K6_w")],
    [(0, "prop", (3, "tablet"))],
    [(0, "still", "I5_c")],
    [(0, "page", 4), (3, "prop", (4, "hero"))],
    [(0, "hand", ("L7", ("prop", (4, "cable"))))],
    [(0, "hand", ("L8", ("float", "K7_w")))],
    [(0, "prop", (4, "light"))],
    [(0, "still", "I6_c")],
    [(0, "page", 5), (3, "prop", (5, "hero"))],
    [(0, "hand", ("L9", ("still", "K8_w"))), (1, "ac", None)],
    [(0, "still", "K8_w")],
    [(0, "prop", (5, "dial"))],
    [(0, "still", "K9_w")],
    [(0, "sum", None)],
    [(0, "sum", None)],
]
assert len(PLAN) == len(LINES), (len(PLAN), len(LINES))


def build_shots():
    out = []
    for L, plan in zip(LINES, PLAN):
        for k, kind, arg in plan:
            t0 = L["start"] if k == 0 else L["caps"][k]["t"] - 0.05
            if kind == "hand":
                key, fb = arg
                if os.path.exists(os.path.join(CUT, f"{key}.png")):
                    kind, arg = "hand", key
                else:
                    kind, arg = fb
            out.append(dict(t0=max(0.0, t0), kind=kind, arg=arg, n=L.get("n")))
    out[0]["t0"] = 0.0
    for a, b in zip(out, out[1:]):
        a["t1"] = b["t0"]
    out[-1]["t1"] = TOTAL
    # 同じ画が続くときは1つにまとめる（まとめの2文など）
    merged = []
    for s in out:
        if merged and merged[-1]["kind"] == s["kind"] and merged[-1]["arg"] == s["arg"]:
            merged[-1]["t1"] = s["t1"]
        else:
            merged.append(s)
    return merged


SHOTS = build_shots()


def shot_at(t):
    for i, s in enumerate(SHOTS):
        if s["t0"] <= t < s["t1"]:
            return i, s
    return len(SHOTS) - 1, SHOTS[-1]


# ---------- 画 ----------
_ST = {}


def grade(im):
    a = np.asarray(im).astype(np.float32) / 255
    a = a ** 0.82 * 1.02
    a = a * np.array([0.94, 1.0, 1.08], np.float32)
    m = a.mean(axis=2, keepdims=True)
    a = m + (a - m) * 0.9
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def still(name):
    if name not in _ST:
        d = os.path.join(ST, f"st_{name}")
        f = sorted(x for x in os.listdir(d) if x.startswith("f_"))[-1]
        _ST[name] = grade(Image.open(os.path.join(d, f)).convert("RGB").resize((W, H), Image.LANCZOS))
    return _ST[name]


def kenburns(im, u, idx, z0=1.0, z1=1.07):
    """ゆっくり寄る（カットごとに少し左右の向きを変える）。"""
    z = z0 + (z1 - z0) * u
    dx = (1 if idx % 2 else -1) * 18 * u
    zi = im.resize((int(W * z), int(H * z)), Image.BILINEAR)
    x0 = (zi.width - W) / 2 + dx
    y0 = (zi.height - H) / 2
    return zi.crop((int(x0), int(y0), int(x0) + W, int(y0) + H))


_BLUR = {}


def blurred(name):
    if name not in _BLUR:
        _BLUR[name] = still(name).filter(ImageFilter.GaussianBlur(14))
    return _BLUR[name]


# ---------- 小物のアップ ----------
DUVET_TOP = 820      # st_none_d：かけぶとんの上のふち（だいたい）


def prop_img(n, lt, var):
    if n == 1:
        return SH.prop_dakimakura(lt).rotate(90, expand=True)
    if n == 2:
        return SH.prop_pocket(lt)
    if n == 3:
        return SH.prop_arm(lt)
    if n == 4:
        return SH.prop_xr(lt)
    on = var in ("hero", "dial") and lt > 0.5
    temp = "22℃" if var != "dial" else f"{min(22, 18 + int(lt * 3))}℃"
    return SH.prop_hub(lt * (3 if var == "dial" else 1), temp, on or var == "dial")


def chip(g, s, cx, cy, u, col=(226, 64, 70)):
    sc = back(min(1.0, max(0.0, u)))
    if sc < 0.05:
        return
    f = font(int(30 * sc), 900)
    w = int(f.getlength(s)) + 60
    h = int(96 * sc)
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w // 2 - 6, cy - h // 2 - 6, cx + w // 2 + 6, cy + h // 2 + 6), h // 2 + 6, fill=(*SH.PAPER, 255), outline=(*SH.INK, 255), width=4)
    d.rounded_rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), h // 2, fill=(*col, 255))
    d.text((cx, cy), s, font=f, fill=(255, 255, 255, 255), anchor="mm")
    g.alpha_composite(lay)


def draw_prop(g, n, var, lt, idx):
    """かけぶとんの上に紙の小物を大きく。var でどこを見せるか（寄る場所）を変える。"""
    bob = 6 * math.sin(lt * 2.2)
    u = back(min(1.0, lt / 0.25))
    big = {1: 760, 2: 520, 3: 660, 4: 380, 5: 600}[n]
    focus = None                       # (x, y, 倍率)：小物の一部に寄る
    if n == 1 and var == "battery":
        focus = (0.86, 0.16, 1.8)
    if n == 3 and var == "clamp":
        focus = (0.22, 0.72, 1.35)
    if n == 2 and var == "button":
        focus = (0.5, 0.4, 1.5)
    if n == 5 and var == "dial":
        focus = (0.72, 0.5, 1.4)
    pr = prop_img(n, lt, var)
    k = big / pr.height
    if pr.width * k > 940:
        k = 940 / pr.width
    pr = pr.resize((max(1, int(pr.width * k)), max(1, int(pr.height * k))), Image.LANCZOS)
    cx, bottom = 540, 1180
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    x0, y0 = int(cx - pr.width / 2), int(bottom - pr.height + bob - (1 - u) * 60)
    ImageDraw.Draw(sh).ellipse((x0 + 40, bottom - 30, x0 + pr.width - 40, bottom + 40), fill=(60, 40, 20, 90))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    lay.alpha_composite(pr, (x0, y0))
    if n in (1, 2):
        SH.heat_waves(lay, cx, y0 + 40, lt)
    if focus:
        fx, fy, z = focus
        z = 1 + (z - 1) * min(1.0, lt / 0.35)
        px, py = x0 + fx * pr.width, y0 + fy * pr.height
        zl = lay.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox = int(px * z - W / 2)
        oy = int(py * z - H * 0.42)
        lay = zl.crop((ox, oy, ox + W, oy + H))
    g.alpha_composite(lay)
    # 数字のチップ（字幕と同じことばを、小物のそばに小さく）
    if n == 1 and var == "heat":
        for j, s in enumerate(("32℃", "36℃", "42℃")):
            chip(g, s, 250 + j * 290, 660, (lt - 0.15 - 0.18 * j) / 0.2, (236, 140 - 30 * j, 80))
    if var == "hero" and SH.ITEMS[n].get("model"):            # 品番（声では言わず、字幕のそばに）
        chip(g, SH.ITEMS[n]["model"], 540, 1430, (lt - 0.15) / 0.2, (70, 74, 82))
    if n == 1 and var == "timer":
        chip(g, "4時間で自動オフ", 540, 660, (lt - 0.1) / 0.2)
    if n == 3 and var == "tablet":
        chip(g, "4.6〜13インチ", 540, 660, (lt - 0.1) / 0.2, (70, 120, 200))
    if n == 4 and var == "light":
        chip(g, "約63g", 540, 660, (lt - 0.1) / 0.2, (70, 120, 200))


def draw_page(g, n, lt):
    sw, sh = SH.PH.screen_size()
    card = SH.PH.phone_card(SH.scr_real(sw, sh, lt, n, 2.6) if SH.page_file(n) else SH.scr_shop(sw, sh, lt, SH.ITEMS[n]))
    hh = 860
    k = hh / card.height
    card = card.resize((int(card.width * k), hh), Image.LANCZOS)
    u = ease(min(1.0, lt / 0.22))
    card = card.rotate((1 - u) * -3 + math.sin(lt * 1.3) * 0.5, resample=Image.BICUBIC, expand=True)
    g.alpha_composite(card, ((W - card.width) // 2, 420 + int((1 - u) * 40)))


def draw_ac(g, lt):
    """部屋の壁の、紙のエアコン。ピッと動いて、ふきだし口が開き、あたたかい風。"""
    on = lt > 0.25
    x0, y0, w, h = 190, 560, 700, 210
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 + 8, y0 + 14, x0 + w + 8, y0 + h + 14), 40, fill=(60, 40, 20, 80))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 40, fill=(250, 250, 246, 255), outline=(*SH.INK, 255), width=5)
    d.line((x0 + 30, y0 + 60, x0 + w - 30, y0 + 60), fill=(220, 218, 210, 255), width=4)
    op = min(1.0, max(0.0, (lt - 0.25) / 0.3))
    d.rounded_rectangle((x0 + 40, y0 + h - 60, x0 + w - 40, y0 + h - 60 + int(14 + 30 * op)), 12, fill=(70, 74, 82, 255))
    d.ellipse((x0 + w - 80, y0 + 90, x0 + w - 60, y0 + 110), fill=(120, 230, 140, 255) if on else (150, 150, 150, 255))
    if on:
        for j in range(4):
            ph = (lt * 1.2 + j / 4) % 1
            yy = y0 + h + 10 + ph * 300
            a = int(220 * math.sin(ph * math.pi))
            pts = [(x0 + 120 + j * 150 + 18 * math.sin(i / 3 + lt * 5), yy + i * 8) for i in range(12)]
            d.line(pts, fill=(255, 150, 80, a), width=9)
        if lt < 0.9:
            chip(lay, "ピッ", x0 + w - 40, y0 - 30, (lt - 0.25) / 0.15, (70, 120, 200))
    g.alpha_composite(lay)


def draw_float(g, lt):
    """XRグラスの大画面（仮）：ふとんの上に、光る大きな画面がうかぶ。"""
    u = back(min(1.0, lt / 0.3))
    if u < 0.02:
        return
    cx, cy, w, h = 540, 615, int(860 * u), int(380 * u)
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - w // 2 - 22, cy - h // 2 - 22, cx + w // 2 + 22, cy + h // 2 + 22), 40, fill=(140, 200, 255, 90))
    for i in range(h):
        y = cy - h // 2 + i
        c = (int(90 + 120 * i / h), int(160 + 60 * i / h), int(240 - 80 * i / h), 235)
        d.line((cx - w // 2, y, cx + w // 2, y), fill=c)
    d.polygon([(cx - w // 2, cy + h // 2), (cx - w // 6, cy), (cx + w // 10, cy + h // 2)], fill=(70, 150, 90, 235))
    d.polygon([(cx - w // 10, cy + h // 2), (cx + w // 4, cy - h // 8), (cx + w // 2, cy + h // 2)], fill=(50, 120, 80, 235))
    d.ellipse((cx + w // 4, cy - h // 3, cx + w // 4 + 80, cy - h // 3 + 80), fill=(255, 230, 140, 245))
    g.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6)))


def draw_hand(g, key, lt):
    im = Image.open(os.path.join(CUT, f"{key}.png")).convert("RGBA")
    k = 1100 / im.width
    im = im.resize((1100, int(im.height * k)), Image.LANCZOS)
    g.alpha_composite(im, ((W - im.width) // 2, 1400 - im.height))


def draw_sum(g, lt):
    props = [SH.prop_for(k, lt, True) for k in range(1, 6)]
    pos = [(130, 360), (335, 360), (540, 360), (745, 360), (950, 360)]
    for k, (pr, (x, y)) in enumerate(zip(props, pos)):
        u = back(min(1.0, max(0.0, (lt - 0.12 * k) / 0.3)))
        if u <= 0.02:
            continue
        if k == 0:
            pr = pr.rotate(90, expand=True)
        hgt = 200 * u
        kk = hgt / pr.height
        if pr.width * kk > 190:
            kk = 190 / pr.width
        SH.place(g, pr, x, y + 100 + 5 * math.sin(lt * 2 + k), pr.height * kk)
        lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.ellipse((x - 30, y - 150 - 30, x + 30, y - 150 + 30), fill=(226, 64, 70, 255), outline=(*SH.PAPER, 255), width=4)
        d.text((x, y - 150), str(k + 1), font=font(22, 900), fill=(255, 255, 255, 255), anchor="mm")
        g.alpha_composite(lay)


# ---------- 字幕・帯 ----------
_CAPF = {}


def cap_font(size):
    if size not in _CAPF:
        _CAPF[size] = ImageFont.truetype(os.path.join(FONTS, "MPLUSRounded1c-ExtraBold.ttf"), size)
    return _CAPF[size]


CAP_SIZE, CAP_SW, CAP_Y = 100, 7, 0.68
YEL = (255, 222, 60)
KEYWORDS = {"寝落ちしても安心", "コンセントはいらない", "スマホが使える", "はさむだけ", "手で持たなくていい", "目の前が大画面", "たった63グラム", "いらない", "部屋をあっためておける"}


def text(g, xy, s, f, fill=(255, 255, 255), stroke=(20, 20, 24), sw=4):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 4), s, font=f, fill=(0, 0, 0, 170), anchor="mm", stroke_width=sw + 3, stroke_fill=(0, 0, 0, 170))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=(*fill, 255), anchor="mm", stroke_width=sw, stroke_fill=(*stroke, 255))
    g.alpha_composite(lay)


def cap_now(t):
    for i, L in enumerate(LINES):
        end = L["start"] + L["dur"] + 0.3
        if i + 1 < len(LINES):
            end = min(end, LINES[i + 1]["start"])
        if not (L["caps"][0]["t"] - 0.03 <= t < end):
            continue
        k = max(j for j, c in enumerate(L["caps"]) if c["t"] - 0.03 <= t)
        return L["caps"][k]["text"]
    return None


def caption(g, t):
    s = cap_now(t)
    if not s:
        return
    f = cap_font(CAP_SIZE)
    while f.getlength(s) > W - 100 and f.size > 48:
        f = cap_font(f.size - 4)
    text(g, (W // 2, int(H * CAP_Y)), s, f, fill=YEL if any(k in s for k in KEYWORDS) else (255, 255, 255), stroke=(14, 14, 16), sw=CAP_SW)


TOPBAR = ("～布団から出れない時の～", "便利グッズ5選")


def topbar(g):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y0, lh = 200, 84
    y1 = y0 + 24 + lh * 2
    d.rectangle((0, y0, W, y1), fill=(16, 16, 20, 155))
    d.rectangle((0, y0, W, y0 + 5), fill=(236, 140, 80, 225))
    d.rectangle((0, y1 - 5, W, y1), fill=(236, 140, 80, 225))
    f = cap_font(72)
    for k, s_ in enumerate(TOPBAR):
        d.text((W // 2, y0 + 12 + lh * k + lh // 2), s_, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(14, 14, 16, 255))
    g.alpha_composite(lay)


def note(g):
    text(g, (W // 2, H - 60), SH.S.NOTE, cap_font(30), sw=3)


# ---------- 1コマ ----------
def frame(t):
    idx, s = shot_at(t)
    lt = t - s["t0"]
    u = min(1.0, lt / max(0.3, s["t1"] - s["t0"]))
    kind, arg, n = s["kind"], s["arg"], s["n"]
    if kind == "still":
        g = kenburns(still(arg), u, idx).convert("RGBA")
    elif kind == "stillz":                                    # 同じ画の、顔への寄り
        g = kenburns(still(arg), u, idx, 1.28, 1.34).convert("RGBA")
    elif kind == "float":
        g = kenburns(still(arg), u, idx).convert("RGBA")
        draw_float(g, lt)
    elif kind == "page":
        g = kenburns(blurred("none_w"), u, idx, 1.04, 1.06).convert("RGBA")
        draw_page(g, arg, lt)
    elif kind == "prop":
        g = kenburns(still("none_d"), u, idx, 1.0, 1.05).convert("RGBA")
        draw_prop(g, arg[0], arg[1], lt, idx)
    elif kind == "hand":
        g = kenburns(still("none_d"), u, idx, 1.0, 1.05).convert("RGBA")
        draw_hand(g, arg, lt)
    elif kind == "ac":
        g = kenburns(still("none_r"), u, idx).convert("RGBA")
        draw_ac(g, lt)
    else:                                                     # sum
        g = kenburns(still("I9_w"), u, idx, 1.0, 1.05).convert("RGBA")
        draw_sum(g, lt)
    if kind != "sum":
        topbar(g)
    if n:
        SH.number_badge(g, n, 1.0, (130, 500))
    if kind == "page":
        it = SH.ITEMS[arg]
        if lt > 0.15:
            SH.price_line(g, it, 1400)
        note(g)
    caption(g, t)
    return g.convert("RGB")


def render(tmp):
    os.makedirs(tmp, exist_ok=True)
    nfr = int(round(TOTAL * FPS))
    sh = os.environ.get("SHARD")
    for i in range(nfr):
        p = os.path.join(tmp, f"c_{i:05d}.jpg")
        if os.environ.get("RESUME") and os.path.exists(p):
            continue
        if sh and i % int(sh.split("/")[1]) != int(sh.split("/")[0]):
            continue
        frame(i / FPS).save(p, quality=92)
    return nfr


def mix():
    n = int(TOTAL * SR)
    voice = np.zeros(n)
    for L in LINES:
        x = HC.read_wav(L["wav"])
        a = int(L["start"] * SR)
        m = min(n - a, len(x))
        voice[a:a + m] += x[:m]
    bgm = make_bgm2.make(TOTAL, hits=())
    bgm = bgm[:n] if len(bgm) >= n else np.concatenate([bgm, np.zeros(n - len(bgm))])
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.35 * np.clip(env * 3, 0, 1)
    out = HC.limiter(voice + bgm * 0.5 * duck)
    return HC.loudness_to(out, -14.0)


def main(out):
    tmp = out + "_frames"
    nfr = render(tmp)
    if os.environ.get("SHARD"):
        return
    a = mix()
    wp = out + ".wav"
    with wave.open(wp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c_%05d.jpg"), "-i", wp,
                    "-frames:v", str(nfr), "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--test":
        S_ = "/tmp/claude-0/s/472038201879/scratchpad/mi"
        ts = [float(x) for x in sys.argv[2].split(",")]
        m = Image.new("RGB", (len(ts) * 270 if len(ts) <= 8 else 8 * 270, 480 * ((len(ts) + 7) // 8)))
        for j, t in enumerate(ts):
            im = frame(t).resize((270, 480))
            ImageDraw.Draw(im).text((5, 5), f"{t:.1f} {shot_at(t)[1]['kind']}", fill=(255, 0, 0))
            m.paste(im, ((j % 8) * 270, (j // 8) * 480))
        m.save(f"{S_}/v2test.jpg")
        print(len(SHOTS), "shots", [round(s["t1"] - s["t0"], 2) for s in SHOTS])
    else:
        main(sys.argv[1])
