"""MM-001 の合成：3Dの画（540x960）を 1080x1920 に広げ、字幕・巻き戻し・目印をのせ、声・BGM・効果音を混ぜる。
usage: python3 compose.py frames_root out.mp4
- 字幕：画面の真ん中より少し下に、1〜2語ずつ。白い文字・黒いふち。危ない場面（red）は赤い文字・白いふち。
- 巻き戻し（s03）：s02→s01 の画を逆に速く流す。少し小さくして角の丸い白い枠、上に「◀◀」、青みがかった灰色、横の線のノイズ。
- 音：声（行ごと）、BGM（自作 make_bgm.py）、効果音（hcompose の合成音＋ここで作る音）。"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "howto"))
sys.path.insert(0, os.path.join(HERE, ".."))
import hcompose as HC  # noqa: E402
import make_bgm2  # noqa: E402

W, H = 1080, 1920
FPS = 30
SR = 44100
FONT = os.path.join(HERE, "..", "..", "fonts", "NotoSansJP[wght].ttf")   # 参考元と同じ太いゴシック体（角ゴシック）
T = json.load(open(os.path.join(HERE, "voice", "timing.json")))
TOTAL = T["total"]
LINES = T["lines"]
CUTS = []
for L in LINES:
    CUTS.append((L["scene"], 0.0 if not CUTS else round(L["start"] - 0.08, 3)))
ST = dict(CUTS)
SCN = [n for n, _ in CUTS]


def scene_at(t):
    cur = CUTS[0]
    for c in CUTS:
        if c[1] <= t + 1e-6:
            cur = c
    return cur


def cap_t(scene, k):
    L = next(L for L in LINES if L["scene"] == scene)
    return L["caps"][k]["t"]


# ---------- 画 ----------
class Frames:
    def __init__(self, root):
        self.root = root
        self.cache = {}
        self.markers = {}

    def avail(self, scene):
        if scene not in self.cache:
            d = os.path.join(self.root, scene)
            fs = sorted(int(f[2:6]) for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png")) if os.path.isdir(d) else []
            self.cache[scene] = fs
            p = os.path.join(d, "markers.json")
            self.markers[scene] = json.load(open(p)) if os.path.exists(p) else {}
        return self.cache[scene]

    def get(self, scene, lf):
        fs = self.avail(scene)
        if not fs:
            return Image.new("RGB", (W, H), (40, 40, 44)), lf
        best = min(fs, key=lambda f: (abs(f - lf), f > lf))
        im = Image.open(os.path.join(self.root, scene, f"f_{best:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        if os.environ.get("GRADE") == "paper":     # 紙の画：明るく、赤茶をおさえる（暗い所を持ち上げ、少し青へ）
            a = np.asarray(im).astype(np.float32) / 255
            a = a ** 0.82 * 1.02     # 書き出し側も明るくしたので、ここは控えめに
            a = a * np.array([0.94, 1.0, 1.08], np.float32)
            m = a.mean(axis=2, keepdims=True)
            a = m + (a - m) * 0.9
            im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        else:
            im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.08)).enhance(1.0)
        return im, best

    def nframes(self, scene):
        i = SCN.index(scene)
        t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL
        return int(round(t1 * FPS)) - int(round(CUTS[i][1] * FPS))


_FONTS = {}


def font(size, weight=800):
    if (size, weight) not in _FONTS:
        f = ImageFont.truetype(FONT, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        _FONTS[(size, weight)] = f
    return _FONTS[(size, weight)]


FONT_CAP = os.path.join(HERE, "..", "..", "fonts", "MPLUSRounded1c-ExtraBold.ttf")   # 参考元の字幕：丸みのある極太ゴシック
_CAPF = {}


def cap_font(size):
    if size not in _CAPF:
        _CAPF[size] = ImageFont.truetype(FONT_CAP, size)
    return _CAPF[size]


CAP_SIZE = 100        # 参考元：字の高さが画面の約4%（1920なら約77px）
CAP_SW = 7           # 黒いふちの太さ
F_CAP = cap_font(CAP_SIZE)
F_MARK = font(56)
CAP_Y = 0.68


def text(g, xy, s, f, fill=(255, 255, 255), stroke=(20, 20, 24), sw=4, shadow=True):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 4), s, font=f, fill=(0, 0, 0, 170), anchor="mm", stroke_width=sw + 3, stroke_fill=(0, 0, 0, 170))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=(*fill, 255), anchor="mm", stroke_width=sw, stroke_fill=(*stroke, 255))
    g.alpha_composite(lay)


KEYWORDS = {"押された", "わざと", "とまれる", "できない", "非常ボタンを", "守るのだ"}     # 参考元のように、大事な言葉は赤
RED = (226, 36, 56)     # 参考元の赤（黒いふち）


def cap_now(t):
    """t に出ている字幕（行, 文字）。"""
    for i, L in enumerate(LINES):
        if not L["caps"]:
            continue
        end = L["start"] + L["dur"] + 0.25
        if i + 1 < len(LINES):
            end = min(end, LINES[i + 1]["start"])
        if not (L["caps"][0]["t"] - 0.02 <= t < end):
            continue
        k = max(j for j, c in enumerate(L["caps"]) if c["t"] - 0.02 <= t)
        return L, L["caps"][k]["text"]
    return None, None


def draw_cap(g, L, s):
    f = F_CAP
    while f.getlength(s) > W - 120 and f.size > 48:
        f = cap_font(f.size - 4)
    fill = RED if (s in KEYWORDS or (L and L.get("red"))) else (255, 255, 255)
    text(g, (W // 2, int(H * CAP_Y)), s, f, fill=fill, stroke=(14, 14, 16), sw=CAP_SW)


def caption(g, t):
    L, s = cap_now(t)
    if s:
        draw_cap(g, L, s)


def date_box(g, s="11月30日 夜　JR馬喰町駅"):
    """左上の時間の札（白い角丸の箱に黒い太字）。"""
    f = font(46, 900)
    w = int(f.getlength(s)) + 44
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0 = 46, 150
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 76), 14, fill=(255, 255, 255, 245), outline=(20, 20, 24, 255), width=4)
    d.text((x0 + w // 2, y0 + 38), s, font=f, fill=(15, 15, 18, 255), anchor="mm")
    g.alpha_composite(lay)


def rounded_frame(g, box, r=46, w=12):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, outline=(255, 255, 255, 255), width=w)
    g.alpha_composite(lay)


def player_icon(g, cx, cy, kind):
    """上の真ん中の小さな黒い角丸に、白い「||」（一時停止）か「◀◀」（巻き戻し）。"""
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bw, bh = 104, 70
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), 16, fill=(28, 28, 32, 235), outline=(240, 240, 240, 255), width=3)
    if kind == "pause":
        for dx in (-11, 11):
            d.rectangle((cx + dx - 5, cy - 16, cx + dx + 5, cy + 16), fill=(255, 255, 255, 255))
    else:
        for k in (0, 1):
            x0 = cx - 24 + k * 24
            d.polygon([(x0 + 22, cy - 16), (x0 + 22, cy + 16), (x0, cy)], fill=(255, 255, 255, 255))
    g.alpha_composite(lay)


PAUSE = 1.0      # 巻き戻しのうち、止める秒（残りで一気に戻す）


def rewind_frame(F, t, rw0, rw1):
    """参考元の型：押された直後で止める（明るい灰色・白い枠・「||」・赤い字幕）→「◀◀」で一気に押す前まで戻る。"""
    lt_ = t - rw0
    n2 = F.nframes("s02_push")
    if lt_ < PAUSE:
        sc, lf, kind = "s02_push", n2, "pause"
    else:
        u = min(1.0, (lt_ - PAUSE) / max(0.01, rw1 - rw0 - PAUSE))
        seq = [("s02_push", f) for f in range(n2, 0, -3)] + [("s01_open", f) for f in range(F.nframes("s01_open"), 30, -3)]
        sc, lf = seq[min(len(seq) - 1, int(u * (len(seq) - 1)))]
        kind = "rew"
    im, _ = F.get(sc, lf)
    a = np.asarray(im).astype(np.float32) / 255
    gray = a.mean(axis=2, keepdims=True)
    a = gray * 0.7 + a * 0.3                         # 色を抜いて
    a = a * 0.72 + np.array([0.24, 0.26, 0.29])      # 明るい青みの灰色に
    g = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    m = 26
    rounded_frame(g, (m, m, W - m, H - m), r=40, w=7)
    player_icon(g, W // 2, 120, kind)
    if kind == "pause":
        L = next(L for L in LINES if L.get("red"))
        draw_cap(g, L, L["caps"][-1]["text"])
    return g


def door_board(g, t, t0):
    """ホームドアの札（参考元の一覧の札の型）：白い札に見出し、行が1つずつ出る。"""
    rows = [("事件の駅", "なし"), ("立ち寄った駅", "なし")]
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = 150, 300, W - 150, 760
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(248, 246, 238, 250), outline=(60, 60, 64, 255), width=5)
    ft, fr_ = font(60, 900), font(56, 800)
    d.text((x0 + 50, y0 + 70), "ホームドア", font=ft, fill=(20, 20, 24, 255), anchor="lm")
    d.rectangle((x0 + 50, y0 + 115, x1 - 50, y0 + 122), fill=(225, 140, 40, 255))
    for k, (name, v) in enumerate(rows):
        if t < t0 + 0.5 + 0.7 * k:
            continue
        yy = y0 + 200 + k * 110
        d.rectangle((x0 + 50, yy - 22, x0 + 94, yy + 22), fill=(130, 130, 134, 255), outline=(40, 40, 44, 255), width=3)
        d.text((x0 + 120, yy), name, font=fr_, fill=(20, 20, 24, 255), anchor="lm")
        d.text((x1 - 60, yy), v, font=fr_, fill=(205, 28, 28, 255), anchor="rm")
    g.alpha_composite(lay)


BOARD = None


def labels(g, scene, F, lf, t):
    if scene == "s04b_other" and t >= ST["s04b_other"] + 0.3:
        door_board(g, t, ST["s04b_other"] + 0.3)
    mk = F.markers.get(scene, {})
    d = None
    for k in (str(lf), str(lf - 1), str(lf + 1)):
        if k in mk:
            d = mk[k]
            break
    if not d:
        return
    if scene == "s06_twostep":
        for k, key in enumerate(("step1", "step2")):
            ta = cap_t("s06_twostep", 4) + 0.1 + 0.6 * k - 0.03     # 足が着いた時（film.js の t1, t2 と同じ）
            if t >= ta and key in d:
                x, y = d[key][0] * 2, d[key][1] * 2
                text(g, (x + 150, y), f"{k + 1}歩", F_MARK, fill=(255, 255, 255), sw=4)


def render_video(root, out_png_dir):
    F = Frames(root)
    os.makedirs(out_png_dir, exist_ok=True)
    nfr = int(round(TOTAL * FPS))
    rw0 = ST["s03_rewind"]
    rw1 = ST["s04_choose"]
    for i in range(nfr):
        p = os.path.join(out_png_dir, f"c_{i:05d}.jpg")
        t = i / FPS
        sc, t0 = scene_at(t)
        if sc == "s03_rewind":
            g = rewind_frame(F, t, rw0, rw1)
        else:
            lf = int(round((t - t0) * FPS)) + 1
            im, best = F.get(sc, lf)
            g = im.convert("RGBA")
            labels(g, sc, F, best, t)
            if sc in ("s01_open", "s02_push"):
                date_box(g)
            caption(g, t)
        g.convert("RGB").save(p, quality=92)
        if i % 150 == 0:
            print(f"frame {i}/{nfr}", flush=True)
    return nfr


# ---------- 音 ----------
def train_horn(dur=1.1):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for f in (370, 466):                       # 角ばった波はやめて、丸い音（sin と弱い倍音）
        ph = 2 * np.pi * f * t
        x += np.sin(ph) * 0.5 + np.sin(2 * ph) * 0.08
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.35)
    return HC.lp_fast(x, 1400) * env * 0.4


def tape_rewind(dur):
    """テープの早戻し：キュルキュル（高い音が速くゆれる）＋シャー。"""
    t = np.arange(int(dur * SR)) / SR
    f = 700 + 300 * np.sin(2 * np.pi * 5 * t) + 150 * np.sin(2 * np.pi * 11 * t)     # 低めのやわらかいキュルキュル
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))
    x += HC.lp_fast(HC.hp_fast(HC.noise(dur, 5), 600), 2200) * 0.15
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.25)
    return HC.lp_fast(x, 1800) * env * 0.2


def beep(n=3, f=880, on=0.14, off=0.12):
    out = []
    for _ in range(n):
        t = np.arange(int(on * SR)) / SR
        out.append(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.01) * np.minimum(1, (on - t) / 0.03) * 0.18)
        out.append(np.zeros(int(off * SR)))
    return HC.lp_fast(np.concatenate(out), 4000)


def murmur(dur, seed=0):
    t = np.arange(int(dur * SR)) / SR
    x = HC.lp_fast(HC.hp_fast(HC.noise(dur, seed), 250), 1400) * (0.7 + 0.3 * np.sin(t * 2.3))
    return x * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.3) * 0.35


def steps(put, t0, t1, every=0.48, vol=0.35, seed=0):
    k = 0
    t = t0
    while t < t1:
        put(HC.lp_fast(HC.clack(seed + k) * 0.5 + HC.thud(seed + k, 110, 0.12) * 0.5, 1800), t, vol * 0.8)   # 足音：やわらかく小さく
        t += every
        k += 1


def push_hit():
    """押される音：こもった「ドンッ」（体に当たる低い音）＋服の「ザッ」。高い音は入れない。"""
    dur = 0.45
    t = np.arange(int(dur * SR)) / SR
    body = np.sin(2 * np.pi * np.cumsum(55 + 45 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.1)
    muff = HC.lp_fast(HC.noise(dur, 201), 420) * np.exp(-t / 0.045) * 2.2
    cloth = HC.lp_fast(HC.hp_fast(HC.noise(dur, 202), 500), 2200) * np.exp(-np.maximum(t - 0.02, 0) / 0.11) * np.minimum(1, t / 0.02) * 0.35
    x = HC.lp_fast(body + muff + cloth, 1800)
    return x / (np.abs(x).max() + 1e-9) * 0.8


def pop():
    """字幕が出る時の小さな「ポッ」。"""
    t = np.arange(int(0.08 * SR)) / SR
    return np.sin(2 * np.pi * (700 + 500 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.025) * 0.5


def sfx(put):
    st = ST
    # 駅の空気（ずっと）：低いうなり＋遠くの電車
    put(HC.lp_fast(HC.noise(TOTAL, 1), 200) * 0.25, 0.0, 0.3)
    # 字幕のポッ
    for L in LINES:
        for c in L["caps"]:
            pass   # 参考元に字幕の音はない
    # s01：男の足音 → 両手が上がる（服のこすれ）→「でも」で押す（ドン・シュッ）
    a = st["s01_open"]
    tp = cap_t("s01_open", 5)
    steps(put, 0.1, 1.5, 0.42, 0.4, 10)
    put(HC.swish(0.5, 11), tp - 0.7, 0.5)
    put(HC.whoosh(0.4, 12), tp - 0.1, 0.6)
    put(push_hit(), tp + 0.08, 1.0)
    put(HC.swish(0.6, 14), tp + 0.15, 0.4)
    # s02：ゆっくり傾く（低いうなり）、電車が近づく（ゴー）、警笛、男が去る足音、ライトが強くなる
    a = st["s02_push"]
    put(HC.rumble(st["s03_rewind"] - a + 0.3, 32), a, 1.0)
    put(HC.roar(st["s03_rewind"] - a - 1.8, 33), a + 1.8, 0.6)
    put(train_horn(1.3), a + 2.05, 0.75)
    steps(put, a + 4.1, a + 5.3, 0.4, 0.35, 34)
    put(train_horn(1.0), a + 5.5, 0.9)
    # s03：巻き戻し
    rw = st["s03_rewind"]
    put(tape_rewind(st["s04_choose"] - rw - PAUSE), rw + PAUSE, 1.2)
    # s04 / s04b：足音
    steps(put, st["s04_choose"] + 0.1, st["s04b_other"], 0.5, 0.35, 40)
    steps(put, st["s04b_other"] + 2.0, st["s05_door"], 0.5, 0.35, 45)
    for k in range(2):     # 札の行が出る「ピコン」
        put(HC.ding() * 0.7, st["s04b_other"] + 0.8 + 0.7 * k, 0.5)
    # s05：近づく足音、手がドアに当たる「トン」
    steps(put, st["s05_door"] + 0.1, st["s05_door"] + 1.4, 0.45, 0.3, 50)
    put(HC.thud(51, 140, 0.25), st["s05_door"] + 2.05, 0.6)
    steps(put, st["s05_door"] + 2.6, st["s06_twostep"], 0.45, 0.3, 52)
    # s06：2歩（コツ・ポン）
    t2 = cap_t("s06_twostep", 4)
    for k in range(2):
        put(HC.lp_fast(HC.clack(60 + k), 2200), t2 + 0.07 + 0.6 * k, 0.6)
        put(HC.ding() * 0.6, t2 + 0.07 + 0.6 * k, 0.5)
    # s07：押す（シュッ）、よろける足音、止まる（ザッ）
    a = st["s07_stagger"]
    put(HC.whoosh(0.5, 70), a + 0.95, 0.9)
    put(push_hit(), a + 1.05, 0.8)
    put(HC.thud(75, 70, 0.35), a + 1.55, 1.1)
    put(HC.clack(72), a + 1.55, 0.8)
    put(HC.clack(73), a + 1.7, 0.55)
    put(HC.swish(0.3, 74), a + 1.75, 0.5)
    # s08：ざわざわ
    put(murmur(st["s09_bench"] - st["s08_crowd"] + 0.3, 80), st["s08_crowd"], 0.7)
    # s09：座る
    put(HC.thud(90, 120, 0.2), st["s09_bench"] + 0.15, 0.3)
    # s10：通りすぎる足音、見える範囲が出る「シュッ」
    steps(put, st["s10_wall"] + 1.0, st["s10b_ear"], 0.46, 0.3, 100)
    put(HC.whoosh(0.5, 101), cap_t("s10_wall", 5) - 0.05, 0.6)
    # s10b：イヤホンをはずす（カサッ・コツ）、うしろの足音
    a = st["s10b_ear"]
    put(HC.swish(0.3, 105), a + 0.6, 0.5)
    put(HC.clack(106) * 0.5, a + 1.3, 0.5)
    steps(put, a + 1.5, st["s10c_move"], 0.42, 0.45, 107)
    # s10c：彼女が歩いて移る
    steps(put, st["s10c_move"] + 1.6, st["s11_fall"], 0.45, 0.35, 108)
    # s11：電車が近づく、体をすべりこませる、ボタン「カチッ」と警報
    a = st["s11_fall"]
    tb = cap_t("s11_fall", 6) - 0.1
    put(HC.rumble(tb - a + 0.4, 110), a, 0.9)
    put(HC.swish(0.8, 111), a + 1.2, 0.6)
    put(train_horn(0.8), a + 1.0, 0.5)
    put(HC.clack(112), tb + 1.6, 0.9)
    put(beep(4), tb + 1.65, 0.5)
    # s12：スマホをしまう、しめの「チン」
    put(HC.swish(0.4, 120), st["s12_face"] + 0.7, 0.4)
    put(HC.ding(), cap_t("s12_face", 4), 0.4)
    # s13：足音（最初の画へ）
    steps(put, st["s13_loop"] + 0.1, TOTAL, 0.42, 0.4, 130)


def mix():
    n = int(TOTAL * SR)
    voice = np.zeros(n)
    for L in LINES:
        if not L.get("wav"):
            continue
        x = HC.read_wav(L["wav"])
        a = int(L["start"] * SR)
        m = min(n - a, len(x))
        voice[a:a + m] += x[:m]
    fx = np.zeros(n)

    def put(x, t, vol=1.0):
        a = int(t * SR)
        if a >= n or a < 0:
            return
        m = min(n - a, len(x))
        fx[a:a + m] += x[:m] * vol

    sfx(put)
    tp = cap_t("s01_open", 5)
    bgm = make_bgm2.make(TOTAL, hits=(tp,))
    bgm = bgm[:n] if len(bgm) >= n else np.concatenate([bgm, np.zeros(n - len(bgm))])
    # 声が出ている間は BGM を少し下げる
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.35 * np.clip(env * 3, 0, 1)
    fx = HC.lp_fast(fx, 3200)                  # 効果音は高い所を落として、耳ざわりにしない
    out = voice * 1.0 + fx * 0.45 + bgm * 0.55 * duck
    out = HC.limiter(out)
    out = HC.loudness_to(out, -14.0)
    return out


def main(root, out):
    tmp = out + "_frames"
    nfr = render_video(root, tmp)
    a = mix()
    wp = out + ".wav"
    with wave.open(wp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    ff = __import__("imageio_ffmpeg").get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c_%05d.jpg"), "-i", wp,
                    "-frames:v", str(nfr), "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
