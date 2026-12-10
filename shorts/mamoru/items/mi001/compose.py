"""MI-001 の合成（MM-003 の型）。前半は左のスマホに商品ページ、後半は下に商品の紙の小物。
usage: GRADE=paper python3 compose.py frames_root out.mp4
- 字幕：CAP_SIZE 100、丸みのある極太ゴシック、黒いふち。値段は声で言わず、字幕の下に「（定価）」「（参考価格）」。
- 上の軽い帯：s01〜s05「～布団から出れない時の～／便利グッズ5選」、まとめ（s06）は帯なし。
- 音：声（行ごと）、BGM（make_bgm2）、効果音（合成音）。"""
import json
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MAM = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(MAM, "..", "howto"))
sys.path.insert(0, MAM)
sys.path.insert(0, HERE)
import hcompose as HC  # noqa: E402
import make_bgm2  # noqa: E402
import shop as SH  # noqa: E402

W, H = 1080, 1920
FPS = 30
SR = 44100
FONTS = os.path.join(MAM, "..", "fonts")
T = json.load(open(os.path.join(HERE, "voice", "timing.json")))
TOTAL = T["total"]
LINES = T["lines"]
CUTS = []
for L in LINES:
    CUTS.append((L["scene"], 0.0 if not CUTS else round(L["start"] - 0.08, 3)))
ST = dict(CUTS)
SCN = [n for n, _ in CUTS]
SW = {"s01_dakimakura": 5, "s02_pocket": 4, "s03_arm": 4, "s04_xr": 3, "s05_remote": 3}   # 寄りの画に切りかわる字幕の番号（film.js と同じ）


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


MID = json.load(open(os.path.join(HERE, "mid.json")))    # 3つ目の画：[字幕の番号, ポーズ, "wide"|"cu"]（film.js と同じ）


# 紙の場面のカメラが実際に切りかわる時刻（場面の頭から何秒か）。書き出したコマから測った値。
# 字幕の時刻から計算すると、絵の切りかえより約0.3秒おそくなり、寄りの顔にスマホがかかるため、こちらに合わせる。
_CUTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuts.json")
FILM_CUTS = json.load(open(_CUTF)) if os.path.exists(_CUTF) else {}


def _t0(scene):
    return next(c[1] for c in CUTS if c[0] == scene)


def t_switch(scene):
    if scene in FILM_CUTS:
        return _t0(scene) + FILM_CUTS[scene][0]
    return cap_t(scene, SW[scene]) - 0.12 if scene in SW else -1


def t_mid(scene):
    if scene not in MID:
        return (1e9, "cu")
    if scene in FILM_CUTS:
        return (_t0(scene) + FILM_CUTS[scene][1], MID[scene][2])
    return (cap_t(scene, MID[scene][0]) - 0.12, MID[scene][2])


# ---------- 画 ----------
class Frames:
    def __init__(self, root):
        self.root = root
        self.cache = {}

    def avail(self, scene):
        if scene not in self.cache:
            d = os.path.join(self.root, scene)
            self.cache[scene] = sorted(int(f[2:6]) for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png")) if os.path.isdir(d) else []
        return self.cache[scene]

    def get(self, scene, lf):
        fs = self.avail(scene)
        if not fs:
            return Image.new("RGB", (W, H), (40, 40, 44))
        best = min(fs, key=lambda f: (abs(f - lf), f > lf))
        im = Image.open(os.path.join(self.root, scene, f"f_{best:04d}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
        if os.environ.get("GRADE") == "paper":
            a = np.asarray(im).astype(np.float32) / 255
            a = a ** 0.82 * 1.02
            a = a * np.array([0.94, 1.0, 1.08], np.float32)
            m = a.mean(axis=2, keepdims=True)
            a = m + (a - m) * 0.9
            im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        return im


_CAPF = {}


def cap_font(size):
    if size not in _CAPF:
        _CAPF[size] = ImageFont.truetype(os.path.join(FONTS, "MPLUSRounded1c-ExtraBold.ttf"), size)
    return _CAPF[size]


CAP_SIZE = 100
CAP_SW = 7
CAP_Y = 0.68
KEYWORDS = {"切り忘れない", "スマホが使える", "見やすい位置に", "大画面に", "操作できる", "手で持たなくていい", "いらない"}     # 「ここが楽」のことばは黄色
YEL = (255, 222, 60)


def text(g, xy, s, f, fill=(255, 255, 255), stroke=(20, 20, 24), sw=4):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 4), s, font=f, fill=(0, 0, 0, 170), anchor="mm", stroke_width=sw + 3, stroke_fill=(0, 0, 0, 170))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=(*fill, 255), anchor="mm", stroke_width=sw, stroke_fill=(*stroke, 255))
    g.alpha_composite(lay)


def cap_now(t):
    for i, L in enumerate(LINES):
        if not L["caps"]:
            continue
        end = L["start"] + L["dur"] + 0.6
        if i + 1 < len(LINES):
            end = min(end, LINES[i + 1]["start"])
        if not (L["caps"][0]["t"] - 0.02 <= t < end):
            continue
        k = max(j for j, c in enumerate(L["caps"]) if c["t"] - 0.02 <= t)
        return L, L["caps"][k]["text"]
    return None, None


def caption(g, t):
    L, s = cap_now(t)
    if not s:
        return
    f = cap_font(CAP_SIZE)
    while f.getlength(s) > W - 120 and f.size > 48:
        f = cap_font(f.size - 4)
    text(g, (W // 2, int(H * CAP_Y)), s, f, fill=YEL if s in KEYWORDS else (255, 255, 255), stroke=(14, 14, 16), sw=CAP_SW)


TOPBAR = ("～布団から出れない時の～", "便利グッズ5選")
TOPBAR_Y0, TOPBAR_LH = 200, 84


def topbar(g, lines):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y0 = TOPBAR_Y0
    y1 = y0 + 24 + TOPBAR_LH * len(lines)
    d.rectangle((0, y0, W, y1), fill=(16, 16, 20, 155))
    d.rectangle((0, y0, W, y0 + 5), fill=(236, 140, 80, 225))
    d.rectangle((0, y1 - 5, W, y1), fill=(236, 140, 80, 225))
    size = 72
    while max(cap_font(size).getlength(s_) for s_ in lines) > W - 60 and size > 40:
        size -= 2
    f = cap_font(size)
    for k, s_ in enumerate(lines):
        d.text((W // 2, y0 + 12 + TOPBAR_LH * k + TOPBAR_LH // 2), s_, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(14, 14, 16, 255))
    g.alpha_composite(lay)


def note(g):
    """値段の注意書き（小さく、下のはし）。"""
    f = cap_font(30)
    text(g, (W // 2, H - 60), SH.S.NOTE, f, fill=(255, 255, 255), sw=3)


def render_video(root, out_png_dir):
    F = Frames(root)
    os.makedirs(out_png_dir, exist_ok=True)
    nfr = int(round(TOTAL * FPS))
    for i in range(nfr):
        p = os.path.join(out_png_dir, f"c_{i:05d}.jpg")
        if os.environ.get("RESUME") and os.path.exists(p):
            continue
        sh = os.environ.get("SHARD")
        if sh and i % int(sh.split("/")[1]) != int(sh.split("/")[0]):
            continue
        t = i / FPS
        sc, t0 = scene_at(t)
        lf = int(round((t - t0) * FPS)) + 1
        g = F.get(sc, lf).convert("RGBA")
        SH.overlay(g, sc, t, t0, t_switch(sc), *t_mid(sc))
        if sc != "s06_sum":
            topbar(g, TOPBAR)
        caption(g, t)
        if sc in SW and t < t_switch(sc):
            note(g)
        g.convert("RGB").save(p, quality=92)
        if i % 150 == 0:
            print(f"frame {i}/{nfr}", flush=True)
    return nfr


# ---------- 音 ----------
def pop():
    t = np.arange(int(0.08 * SR)) / SR
    return np.sin(2 * np.pi * (700 + 500 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.025) * 0.5


def beep(f=1320, dur=0.09):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * f * t) * np.minimum(1, (dur - t) / 0.02) * 0.3


def sfx(put):
    put(HC.lp_fast(HC.noise(TOTAL, 1), 300) * 0.25, 0.0, 0.3)          # 部屋の空気
    for sc in SW:
        put(pop(), ST[sc] + 0.02, 0.5)                                  # 番号の札・商品ページが出る「ポッ」
        put(HC.swish(0.4, 21 + len(sc)), t_switch(sc) - 0.05, 0.3)      # 寄りの画へ（紙のめくり）
        put(pop(), t_switch(sc) + 0.1, 0.35)                            # 小物が出る
        put(HC.swish(0.35, 41 + len(sc)), t_mid(sc)[0] - 0.05, 0.25)    # 3つ目の画へ
    t5 = t_switch("s05_remote")
    put(beep(), t5 + 1.4, 0.5)                                          # スマートリモコンが反応「ピッ」
    put(beep(1760, 0.07), t5 + 1.52, 0.4)
    for k in range(5):                                                  # まとめ：5つが順に出る
        put(pop(), ST["s06_sum"] + 0.12 * k + 0.05, 0.35)
    put(HC.ding(), cap_t("s06_sum", 3), 0.35)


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
    bgm = make_bgm2.make(TOTAL, hits=())
    bgm = bgm[:n] if len(bgm) >= n else np.concatenate([bgm, np.zeros(n - len(bgm))])
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.35 * np.clip(env * 3, 0, 1)
    fx = HC.lp_fast(fx, 3200)
    out = voice * 1.0 + fx * 0.45 + bgm * 0.55 * duck
    out = HC.limiter(out)
    return HC.loudness_to(out, -14.0)


def main(root, out):
    tmp = out + "_frames"
    nfr = render_video(root, tmp)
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
    main(sys.argv[1], sys.argv[2])
