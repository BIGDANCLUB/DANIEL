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
import make_bgm  # noqa: E402

W, H = 1080, 1920
FPS = 30
SR = 44100
FONT = os.path.join(HERE, "..", "..", "fonts", "MPLUSRounded1c-ExtraBold.ttf")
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
        im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.28)).enhance(1.04)     # 参考元のように明るく鮮やかに
        return im, best

    def nframes(self, scene):
        i = SCN.index(scene)
        t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL
        return int(round(t1 * FPS)) - int(round(CUTS[i][1] * FPS))


_FONTS = {}


def font(size):
    if size not in _FONTS:
        _FONTS[size] = ImageFont.truetype(FONT, size)
    return _FONTS[size]


F_CAP = font(98)
F_MARK = font(64)


def text(g, xy, s, f, fill=(255, 255, 255), stroke=(0, 0, 0), sw=10, shadow=True):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 6), s, font=f, fill=(0, 0, 0, 140), anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0, 140))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=(*fill, 255), anchor="mm", stroke_width=sw, stroke_fill=(*stroke, 255))
    g.alpha_composite(lay)


KEYWORDS = {"ホームドアのない", "ドアの前で", "2歩", "とまれる", "ベンチに", "壁ぎわに", "死角は", "片方", "場所を", "すき間に", "非常ボタンを",
            "守るのだ"}


def caption(g, t):
    for i, L in enumerate(LINES):
        if not L["caps"]:
            continue
        end = L["start"] + L["dur"] + 0.25
        if i + 1 < len(LINES):
            end = min(end, LINES[i + 1]["start"])
        if not (L["caps"][0]["t"] - 0.02 <= t < end):
            continue
        caps = L["caps"]
        k = max(j for j, c in enumerate(caps) if c["t"] - 0.02 <= t)
        s = caps[k]["text"]
        age = t - caps[k]["t"]
        bounce = 1.0 + 0.18 * max(0.0, 1 - age / 0.12) if age < 0.12 else 1.0 - 0.04 * math.sin(min(1, (age - 0.12) / 0.1) * math.pi)
        size = F_CAP.size
        while F_CAP.getlength(s) * size / F_CAP.size > W - 120 and size > 50:
            size -= 6
        f = font(int(size * bounce))
        if s in KEYWORDS:
            text(g, (W // 2, int(H * 0.64)), s, font(min(int(f.size * 1.4), int(f.size * (W - 100) / max(1, f.getlength(s))))),
                 fill=(255, 214, 0), sw=13)
        elif L.get("red") and s == "押された":
            text(g, (W // 2, int(H * 0.64)), s, font(int(f.size * 1.4)), fill=(205, 22, 22), stroke=(255, 240, 235), sw=12)
        elif L.get("red"):
            text(g, (W // 2, int(H * 0.64)), s, f, fill=(205, 22, 22), stroke=(255, 240, 235), sw=9)
        else:
            text(g, (W // 2, int(H * 0.64)), s, f)
        return


def rounded_frame(g, box, r=46, w=12):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, outline=(255, 255, 255, 255), width=w)
    g.alpha_composite(lay)


def rewind_mark(g, cx, cy, s=1.0):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bw, bh = int(150 * s), int(92 * s)
    d.rounded_rectangle((cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2), int(20 * s), fill=(30, 30, 34, 220),
                        outline=(255, 255, 255, 255), width=int(5 * s))
    for k in (0, 1):
        x0 = cx - int(8 * s) + k * int(38 * s) - int(22 * s)
        d.polygon([(x0 + int(30 * s), cy - int(24 * s)), (x0 + int(30 * s), cy + int(24 * s)), (x0, cy)], fill=(255, 255, 255, 255))
    g.alpha_composite(lay)


def rewind_frame(F, u, t):
    """u＝巻き戻しの進み（0→1）。s02 の最後 → s01 の最初へ。"""
    seq = [("s02_push", f) for f in range(F.nframes("s02_push"), 0, -1)] + [("s01_open", f) for f in range(F.nframes("s01_open"), 30, -1)]
    e = u * u * (3 - 2 * u)
    sc, lf = seq[min(len(seq) - 1, int(e * (len(seq) - 1)))]
    im, _ = F.get(sc, lf)
    a = np.asarray(im).astype(np.float32) / 255
    gray = a.mean(axis=2, keepdims=True)
    a = gray * 0.75 + a * 0.25
    a = a * np.array([0.82, 0.90, 1.05]) + np.array([0.02, 0.04, 0.08])
    a = np.clip(a * 0.92, 0, 1)
    # 横の線のノイズ（ビデオの巻き戻し）
    rng = np.random.default_rng(int(t * 100))
    for _ in range(3):
        y = rng.integers(0, H - 30)
        h_ = rng.integers(6, 24)
        a[y:y + h_] = np.roll(a[y:y + h_], rng.integers(-40, 40), axis=1) + 0.08
    a[::4] *= 0.85
    yy = np.arange(H)                                # 画面が横に大きく波打つ（ビデオの巻き戻し）
    sh_rows = (22 * np.sin(yy * 0.012 + t * 31) + 10 * np.sin(yy * 0.05 - t * 47)).astype(int)
    xx = (np.arange(W)[None, :] - sh_rows[:, None]) % W
    a = a[yy[:, None], xx]
    a += rng.normal(0, 0.05, a.shape[:2])[:, :, None]   # ざらつき
    sh = 6 + int(6 * abs(math.sin(t * 23)))          # 色ずれ（赤と青を左右に）
    a[:, :, 0] = np.roll(a[:, :, 0], sh, axis=1)
    a[:, :, 2] = np.roll(a[:, :, 2], -sh, axis=1)
    for _ in range(5):                               # ブロックのノイズ
        bx, by = rng.integers(0, W - 200), rng.integers(0, H - 80)
        a[by:by + rng.integers(20, 70), bx:bx + rng.integers(80, 260)] = rng.uniform(0.3, 0.9)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    sc_ = 0.90
    small = im.resize((int(W * sc_), int(H * sc_)), Image.LANCZOS)
    g = Image.new("RGBA", (W, H), (18, 20, 26, 255))
    x0, y0 = (W - small.width) // 2, (H - small.height) // 2
    mask = Image.new("L", small.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, small.width - 1, small.height - 1), 46, fill=255)
    g.paste(small, (x0, y0), mask)
    rounded_frame(g, (x0 - 2, y0 - 2, x0 + small.width + 2, y0 + small.height + 2))
    rewind_mark(g, W // 2, y0 + 120)
    return g


def labels(g, scene, F, lf, t):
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
            ta = cap_t("s06_twostep", 4) + 0.35 + 0.65 * k
            if t >= ta and key in d:
                x, y = d[key][0] * 2, d[key][1] * 2
                text(g, (x + 150, y), f"{k + 1}歩", F_MARK, fill=(255, 255, 255), sw=8)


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
            g = rewind_frame(F, (t - rw0) / (rw1 - rw0), t)
        else:
            lf = int(round((t - t0) * FPS)) + 1
            im, best = F.get(sc, lf)
            g = im.convert("RGBA")
            labels(g, sc, F, best, t)
            caption(g, t)
        g.convert("RGB").save(p, quality=92)
        if i % 150 == 0:
            print(f"frame {i}/{nfr}", flush=True)
    return nfr


# ---------- 音 ----------
def train_horn(dur=1.1):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for f in (370, 466):
        ph = 2 * np.pi * f * t
        x += np.sign(np.sin(ph)) * 0.3 + np.sin(ph) * 0.5
    env = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.2)
    return HC.lp_fast(x, 2500) * env * 0.6


def tape_rewind(dur):
    """テープの早戻し：キュルキュル（高い音が速くゆれる）＋シャー。"""
    t = np.arange(int(dur * SR)) / SR
    f = 1700 + 900 * np.sin(2 * np.pi * 7 * t) + 500 * np.sin(2 * np.pi * 13 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t))
    x += HC.hp_fast(HC.noise(dur, 5), 2500) * 0.35
    env = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15)
    return x * env * 0.35


def beep(n=3, f=1250, on=0.12, off=0.1):
    out = []
    for _ in range(n):
        t = np.arange(int(on * SR)) / SR
        out.append(np.sign(np.sin(2 * np.pi * f * t)) * 0.25)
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
        put(HC.clack(seed + k) * 0.8 + HC.thud(seed + k, 110, 0.12) * 0.3, t, vol * 1.4)
        t += every
        k += 1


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
            put(pop(), c["t"], 0.18)
    # s01：男の足音 → 両手が上がる（服のこすれ）→「でも」で押す（ドン・シュッ）
    a = st["s01_open"]
    tp = cap_t("s01_open", 5)
    steps(put, 0.1, 1.5, 0.42, 0.4, 10)
    put(HC.swish(0.5, 11), tp - 0.7, 0.5)
    put(HC.whoosh(0.4, 12), tp - 0.1, 0.9)
    put(HC.thud(13, 85, 0.45), tp + 0.05, 1.4)
    put(HC.bang(15), tp + 0.05, 0.6)
    put(HC.swish(0.6, 14), tp + 0.1, 0.6)
    # s02：ゆっくり傾く（低いうなり）、電車が近づく（ゴー）、警笛、男が去る足音、ライトが強くなる
    a = st["s02_push"]
    put(HC.rumble(st["s03_rewind"] - a + 0.3, 32), a, 1.0)
    put(HC.roar(st["s03_rewind"] - a - 1.8, 33), a + 1.8, 0.6)
    put(train_horn(1.3), a + 2.05, 0.75)
    steps(put, a + 4.1, a + 5.3, 0.4, 0.35, 34)
    put(train_horn(1.0), a + 5.5, 0.9)
    # s03：巻き戻し
    rw = st["s03_rewind"]
    put(tape_rewind(st["s04_choose"] - rw), rw, 1.7)
    # s04 / s04b：足音
    steps(put, st["s04_choose"] + 0.1, st["s04b_other"], 0.5, 0.35, 40)
    steps(put, st["s04b_other"] + 2.0, st["s05_door"], 0.5, 0.35, 45)
    # s05：近づく足音、手がドアに当たる「トン」
    steps(put, st["s05_door"] + 0.1, st["s05_door"] + 1.4, 0.45, 0.3, 50)
    put(HC.thud(51, 140, 0.25), st["s05_door"] + 2.05, 0.6)
    steps(put, st["s05_door"] + 2.6, st["s06_twostep"], 0.45, 0.3, 52)
    # s06：2歩（コツ・ポン）
    t2 = cap_t("s06_twostep", 4)
    for k in range(2):
        put(HC.clack(60 + k), t2 + 0.3 + 0.65 * k, 0.6)
        put(HC.ding() * 0.6, t2 + 0.35 + 0.65 * k, 0.5)
    # s07：押す（シュッ）、よろける足音、止まる（ザッ）
    a = st["s07_stagger"]
    put(HC.whoosh(0.5, 70), a + 0.95, 0.9)
    put(HC.thud(71, 90, 0.3), a + 1.05, 1.0)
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
    bgm = make_bgm.make(TOTAL, swell=tp + 0.2, cut=ST["s03_rewind"], resume=ST["s04_choose"], bright=ST["s12_face"])
    bgm = bgm[:n] if len(bgm) >= n else np.concatenate([bgm, np.zeros(n - len(bgm))])
    # 声が出ている間は BGM を少し下げる
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.35 * np.clip(env * 3, 0, 1)
    out = voice * 1.0 + fx * 0.85 + bgm * 0.5 * duck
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
