"""MM-005 の合成（3話 v10 の型）。「もしも」の作戦の書類（合成）を重ねる。ドラマの絵・ロゴ・音楽は使わない。
：3Dの画（540x960）を 1080x1920 に広げ、字幕・巻き戻し・目印をのせ、声・BGM・効果音を混ぜる。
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
sys.path.insert(0, os.path.join(HERE, "..", "drive"))   # 巻き戻しの問いの字（title.py）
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
class _ST(dict):
    def __missing__(self, k):      # 短い版で消した場面：とても遠い時刻（効果音などは出ない）
        return 1e9


ST = _ST(CUTS)
SCN = [n for n, _ in CUTS]


def scene_at(t):
    cur = CUTS[0]
    for c in CUTS:
        if c[1] <= t + 1e-6:
            cur = c
    return cur


def cap_t(scene, k):
    L = next((L for L in LINES if L["scene"] == scene), None)
    if L is None or k >= len(L["caps"]):
        return 1e9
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


KEYWORDS = {"すぐに", "かくれられない", "ちがう出口", "110番", "知られちゃダメ", "警察に相談"}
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


def date_box(g, s="もしも"):
    """左上の時間の札（白い角丸の箱に黒い太字）。"""
    f = font(46, 900)
    w = int(f.getlength(s)) + 44
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0 = 46, 410          # 上の帯（2行）の下に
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
    n2 = F.nframes("s04b_real")
    if lt_ < PAUSE:
        sc, lf, kind = "s04b_real", n2, "pause"
    else:
        u = min(1.0, (lt_ - PAUSE) / max(0.01, rw1 - rw0 - PAUSE))
        seq = []
        for name in ("s04b_real", "s04_after", "s03_case", "s02b_stop", "s02_glass", "s01_open"):
            seq += [(name, f) for f in range(F.nframes(name), 0, -6)]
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
    rewind_question(g, lt_)
    return g


REWIND_Q = ("どうすれば", "達人から逃げ切れるのか？")


def rewind_question(g, lt):
    """巻き戻しの間、上に問いを出す（冒頭の見出しと同じ字：太い明朝・黒いふち・影）。"""
    import title as TT
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    for k, (s_, y, col) in enumerate(((REWIND_Q[0], 330, (239, 221, 83)), (REWIND_Q[1], 480, (210, 56, 49)))):
        uk = (lt - 0.05 - 0.12 * k) / 0.18
        if uk <= 0:
            continue
        size = 140
        while TT.head_width(s_, size) > W - 120:
            size -= 4
        sc = 1.0 + 0.2 * max(0.0, 1 - uk) if uk < 1 else 1.0
        TT.heavy(lay, W / 2, y, s_, int(size * sc), col, seed=k + 5)
    g.alpha_composite(lay)


BOARDS = {   # 場面：(出す字幕の番号, 見出し, [(項目, 答え)])
    "s06_check": (1, "うしろの確かめ方", [("お店のガラス", "○"), ("カーブミラー", "○"), ("何度もふり返る", "×")]),
    "s06b_route": (1, "確認ルート", [("わざと遠回り", "○"), ("同じ顔が2回", "要注意")]),
    "s08_store": (1, "にげこむ建物", [("出口が2つ以上", "○"), ("人が多い", "○")]),
    "s08b_coat": (1, "見た目を変える", [("髪", "まとめる"), ("帽子", "かぶる")]),
    "s11_record": (1, "メモすること", [("日時", "○"), ("場所", "○"), ("相手の見た目", "○")]),
}


def door_board(g, t, t0, title="ホームドア", rows=(("事件の駅", "なし"),)):
    """一覧の札（参考元の型）：白い札に見出し、行が1つずつ出る。"""
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # 水無瀬の顔にかからないように、字幕のすぐ下に小さく（決まり：札は顔を隠さない）
    x0, x1 = 60, W - 200
    y0 = int(H * CAP_Y) + CAP_SIZE // 2 + 40
    y1 = y0 + 92 + 60 * len(rows)
    d.rounded_rectangle((x0, y0, x1, y1), 16, fill=(248, 246, 238, 245), outline=(60, 60, 64, 255), width=4)
    ft, fr_ = font(46, 900), font(42, 800)
    d.text((x0 + 34, y0 + 42), title, font=ft, fill=(20, 20, 24, 255), anchor="lm")
    d.rectangle((x0 + 34, y0 + 72, x1 - 34, y0 + 77), fill=(225, 140, 40, 255))
    for k, (name, v) in enumerate(rows):
        if t < t0 + 0.5 + 0.7 * k:
            continue
        yy = y0 + 118 + k * 60
        d.rectangle((x0 + 34, yy - 16, x0 + 66, yy + 16), fill=(130, 130, 134, 255), outline=(40, 40, 44, 255), width=3)
        d.text((x0 + 86, yy), name, font=fr_, fill=(20, 20, 24, 255), anchor="lm")
        d.text((x1 - 40, yy), v, font=fr_, fill=(205, 28, 28, 255), anchor="rm")
    g.alpha_composite(lay)


BOARD = None


def labels(g, scene, F, lf, t):
    if scene in BOARDS:
        k, title, rows = BOARDS[scene]
        tb = cap_t(scene, k) - 0.1
        if t >= tb:
            door_board(g, t, tb - 0.4, title, rows)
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


TOPBAR_A = ("～もしも", "別班に尾行されたら～")            # 冒頭のあと、巻き戻しの前まで（2行）
TOPBAR_B = ("～どうすれば", "達人から逃げ切れるのか？～")        # 巻き戻しのあと、しめの前まで（2行）
TOPBAR_Y0, TOPBAR_LH = 200, 84


def topbar(g, lines):
    """上の軽い帯：うすい黒の帯に白い大きな字（2行）、上下に細い黄色の線。"""
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y0 = TOPBAR_Y0
    y1 = y0 + 24 + TOPBAR_LH * len(lines)
    d.rectangle((0, y0, W, y1), fill=(16, 16, 20, 155))
    d.rectangle((0, y0, W, y0 + 5), fill=(242, 196, 48, 225))
    d.rectangle((0, y1 - 5, W, y1), fill=(242, 196, 48, 225))
    size = 72
    while max(cap_font(size).getlength(s_) for s_ in lines) > W - 60 and size > 40:
        size -= 2
    f = cap_font(size)
    for k, s_ in enumerate(lines):
        d.text((W // 2, y0 + 12 + TOPBAR_LH * k + TOPBAR_LH // 2), s_, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(14, 14, 16, 255))
    g.alpha_composite(lay)


def render_video(root, out_png_dir):
    F = Frames(root)
    os.makedirs(out_png_dir, exist_ok=True)
    nfr = int(round(TOTAL * FPS))
    rw0 = ST["s05_rewind"]
    rw1 = ST[SCN[SCN.index("s05_rewind") + 1]]
    for i in range(nfr):
        p = os.path.join(out_png_dir, f"c_{i:05d}.jpg")
        t = i / FPS
        sc, t0 = scene_at(t)
        if sc == "s05_rewind":
            g = rewind_frame(F, t, rw0, rw1)
        else:
            lf = int(round((t - t0) * FPS)) + 1
            im, best = F.get(sc, lf)
            g = im.convert("RGBA")
            labels(g, sc, F, best, t)
            spy_file(g, sc, t)
            if t < ST["s12_face"]:                    # 「親切そうな1杯こそ」（しめ）からは帯なし
                topbar(g, TOPBAR_A if t < rw0 else TOPBAR_B)
            if sc in ("s03_case", "s04_after"):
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


def hum(dur, seed=0):
    """車のエンジン：低いうなり（高い音なし）。"""
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * 42 * t + 0.4 * np.sin(2 * np.pi * 1.3 * t)) * 0.5 + HC.lp_fast(HC.noise(dur, seed), 260) * 1.6
    return x * np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4) * 0.35


def heartbeat(n=4, every=0.9):
    out = np.zeros(int((n * every + 0.5) * SR))
    for k in range(n):
        for dt, v in ((0, 1.0), (0.22, 0.7)):
            x = HC.thud(300 + k * 2 + int(dt * 10), 55, 0.18) * v
            a = int((k * every + dt) * SR)
            out[a:a + len(x)] += x[:len(out) - a]
    return HC.lp_fast(out, 600)


def ring(dur=1.6, seed=0):
    """やわらかい着信音（2音のくり返し）＋小さなバイブ。"""
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for k in range(int(dur / 0.4) + 1):
        for j, f in enumerate((988, 784)):
            a0 = k * 0.4 + j * 0.12
            m = (t >= a0) & (t < a0 + 0.11)
            tt = t[m] - a0
            x[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.06) * 0.25
    buzz = HC.lp_fast(HC.noise(dur, seed), 160) * (np.sin(2 * np.pi * 1.25 * t) > 0) * 1.2
    return HC.lp_fast(x + buzz, 3000) * np.minimum(1, (dur - t) / 0.1)


def dtmf(n=5, every=0.22):
    out = []
    pairs = ((941, 1209), (852, 1477), (697, 1209), (697, 1209), (941, 1336))
    for k in range(n):
        f1, f2 = pairs[k % len(pairs)]
        t = np.arange(int(0.12 * SR)) / SR
        out.append((np.sin(2 * np.pi * f1 * t) + np.sin(2 * np.pi * f2 * t)) * 0.08 * np.minimum(1, (0.12 - t) / 0.02))
        out.append(np.zeros(int((every - 0.12) * SR)))
    return HC.lp_fast(np.concatenate(out), 3000)


def connect():
    """ビデオ通話がつながる「ポロン」。"""
    t = np.arange(int(0.5 * SR)) / SR
    x = np.sin(2 * np.pi * 660 * t) * np.exp(-t / 0.12) * (t < 0.2) + np.sin(2 * np.pi * 990 * (t - 0.15)) * np.exp(-np.maximum(t - 0.15, 0) / 0.15) * (t >= 0.15)
    return x * 0.3


def user_se(name):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", os.path.join(HERE, "..", "sfx", name), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    return x / (np.abs(x).max() + 1e-9)


def chime_notify():
    """通知の「ポロン」（やわらかい2音）。"""
    t = np.arange(int(0.6 * SR)) / SR
    x = np.sin(2 * np.pi * 880 * t) * np.exp(-t / 0.12) * (t < 0.25) + np.sin(2 * np.pi * 1320 * (t - 0.12)) * np.exp(-np.maximum(t - 0.12, 0) / 0.18) * (t >= 0.12)
    return x * 0.3


def spy_file(g, sc, t):
    """「もしも」の場面に、紙の極秘ファイル（作戦メモ）を左上に重ねる。ドラマの意匠は使わない。"""
    if sc not in ("s03_case", "s04_after"):
        return
    t0 = ST[sc] + 0.2
    if t < t0:
        return
    u = min(1.0, (t - t0) / 0.3)
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0 = 40, 600 + int((1 - u) * 60)
    w, h = 520, 600
    d.rounded_rectangle((x0 + 10, y0 + 14, x0 + w + 10, y0 + h + 14), 14, fill=(20, 12, 6, 110))
    d.rounded_rectangle((x0, y0 - 40, x0 + 200, y0 + 20), 12, fill=(196, 160, 100, 255))          # ファイルの耳
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 14, fill=(214, 180, 118, 255), outline=(120, 90, 50, 255), width=4)
    d.rectangle((x0 + 30, y0 + 40, x0 + w - 30, y0 + h - 40), fill=(248, 244, 232, 255))
    f1, f2 = font(44, 900), font(34, 800)
    d.text((x0 + w // 2, y0 + 100), "作戦メモ", font=f1, fill=(30, 30, 34, 255), anchor="mm")
    rows = ["人員：3人で交代", "距離：その都度かえる", "服装：とちゅうで変える"] if sc == "s04_after" else ["対象：帰り道の女性", "尾行役：達人"]
    for k, r in enumerate(rows):
        if t >= t0 + 0.4 + 0.6 * k:
            d.text((x0 + 60, y0 + 190 + 80 * k), r, font=f2, fill=(40, 40, 44, 255), anchor="lm")
    # 「極秘」のはんこ（赤い四角の枠に字。かたむける）
    st = Image.new("RGBA", (300, 140), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((6, 6, 294, 134), 10, outline=(205, 40, 40, 230), width=10)
    sd.text((150, 70), "極秘", font=font(84, 900), fill=(205, 40, 40, 230), anchor="mm")
    if t >= t0 + 0.25:
        sc_ = 1.0 + 0.4 * max(0.0, 1 - (t - t0 - 0.25) / 0.15)
        st = st.resize((int(300 * sc_), int(140 * sc_))).rotate(-12, resample=Image.BICUBIC, expand=True)
        lay.alpha_composite(st, (x0 + w - st.width + 20, y0 + h - st.height - 20))
    g.alpha_composite(lay)


def sfx(put):
    st = ST
    put(HC.lp_fast(HC.noise(TOTAL, 1), 300) * 0.25, 0.0, 0.3)          # 夜の町の空気
    steps(put, st["s01_open"] + 0.1, st["s02_glass"], 0.48, 0.3, 50)    # 自分の足音
    steps(put, st["s01_open"] + 0.34, st["s02_glass"], 0.48, 0.22, 60)  # うしろの足音（少しずれて）
    put(HC.lp_fast(HC.thud(31, 60, 0.4), 500), cap_t("s02_glass", 3), 0.6)   # 男に気づく「ズン」
    steps(put, st["s02b_stop"] + 0.1, st["s02b_stop"] + 1.0, 0.48, 0.22, 70)
    put(heartbeat(3, 0.8), cap_t("s02b_stop", 1), 0.6)                  # 止まった…
    put(HC.swish(0.4, 21), st["s03_case"] + 0.2, 0.3)                   # ファイルが出る
    put(pop(), st["s03_case"] + 0.45, 0.4)                              # はんこ
    put(pop(), st["s04_after"] + 0.45, 0.4)
    rw = st["s05_rewind"]
    put(user_se("hatena_maou.mp3"), rw + 0.03, 0.55)                   # 問いが出る「ハテナ？」
    put(tape_rewind(st[SCN[SCN.index("s05_rewind") + 1]] - rw - PAUSE), rw + PAUSE, 1.2)
    for sc, (k, _, rows) in BOARDS.items():
        if sc not in ST:
            continue
        tb = cap_t(sc, k) - 0.1 - 0.4
        for j in range(len(rows)):
            put(HC.ding() * 0.6, tb + 0.5 + 0.7 * j, 0.45)
    steps(put, st["s04b_real"] + 0.1, st["s04b_real"] + 2.0, 0.3, 0.3, 75)   # 走る
    put(HC.lp_fast(HC.thud(33, 60, 0.4), 500), cap_t("s04b_real", 1), 0.55)  # 先回りされる
    steps(put, st["s06b_route"] + 0.1, st["s07_turn"] + 2.5, 0.45, 0.25, 80)
    steps(put, st["s08_store"] + 0.1, st["s08_store"] + 2.4, 0.42, 0.3, 90)
    put(HC.swish(0.4, 23), cap_t("s08b_coat", 2), 0.3)                  # 帽子をかぶる
    steps(put, st["s08c_exit"] + 0.1, st["s08c_exit"] + 2.6, 0.36, 0.3, 95)
    put(beep(2, 640, 0.3, 0.25), st["s09_call"] + 0.4, 0.35)          # 電話の呼び出し
    put(HC.ding(), cap_t("s12_face", 2), 0.4)


def mix():
    n = int(TOTAL * SR)
    voice = np.zeros(n)
    for L in LINES:
        if not L.get("wav"):
            continue
        x = HC.read_wav(L["wav"])
        a = int((L["start"] + L.get("voice_offset", 0.0)) * SR)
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
    bgm = make_bgm2.make(TOTAL, hits=(ST["s02_glass"],))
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
    if os.environ.get("AUDIO_ONLY"):          # 音だけ作り直す：前に書き出した動画の画をそのまま使う
        a = mix()
        wp = out + ".wav"
        with wave.open(wp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        old = out + ".video.mp4"
        os.replace(out, old)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", old, "-i", wp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
        print("wrote", out, "(audio only)")
        return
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
