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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
        return im, best

    def nframes(self, scene):
        i = SCN.index(scene)
        t1 = CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL
        return int(round(t1 * FPS)) - int(round(CUTS[i][1] * FPS))


def font(size):
    return ImageFont.truetype(FONT, size)


F_CAP = font(92)
F_MARK = font(64)


def text(g, xy, s, f, fill=(255, 255, 255), stroke=(0, 0, 0), sw=10, shadow=True):
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", g.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 6), s, font=f, fill=(0, 0, 0, 140), anchor="mm", stroke_width=sw, stroke_fill=(0, 0, 0, 140))
        lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=(*fill, 255), anchor="mm", stroke_width=sw, stroke_fill=(*stroke, 255))
    g.alpha_composite(lay)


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
        f = F_CAP
        while f.getlength(s) > W - 120 and f.size > 50:
            f = font(f.size - 6)
        if L.get("red"):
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
    seq = [("s02_push", f) for f in range(F.nframes("s02_push"), 0, -1)] + [("s01_open", f) for f in range(F.nframes("s01_open"), 0, -1)]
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
    a[::4] *= 0.93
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
        put(HC.clack(seed + k) * 0.8 + HC.thud(seed + k, 110, 0.12) * 0.3, t, vol)
        t += every
        k += 1


def sfx(put):
    st = ST
    # 駅の空気（ずっと）：低いうなり
    put(HC.lp_fast(HC.noise(TOTAL, 1), 200) * 0.25, 0.0, 0.3)
    # s01 / s13：男の足音
    steps(put, 0.2, st["s02_push"], 0.46, 0.35, 10)
    steps(put, st["s13_loop"] + 0.1, TOTAL, 0.46, 0.35, 20)
    # s02：服のこすれ、電車が近づく、警笛、押す
    a = st["s02_push"]
    tp = cap_t("s02_push", 6)
    put(HC.swish(0.6, 30), a + 0.5, 0.5)
    put(HC.swish(0.5, 31), a + 1.8, 0.4)
    r = HC.rumble(tp - a - 1.0 + 0.8, 32)
    put(r, a + 1.5, 0.9)
    put(train_horn(1.2), a + 2.45, 0.55)
    put(HC.swish(0.4, 33), tp - 0.1, 0.8)
    put(HC.thud(34, 90, 0.4), tp + 0.1, 0.8)
    put(train_horn(0.9), tp + 0.1, 0.8)
    # s03：巻き戻し
    rw = st["s03_rewind"]
    put(tape_rewind(st["s04_choose"] - rw), rw, 1.0)
    # s04：足音
    steps(put, st["s04_choose"] + 0.1, st["s05_door"], 0.5, 0.35, 40)
    # s05：近づく足音、手がドアに当たる「トン」
    steps(put, st["s05_door"] + 0.1, st["s05_door"] + 1.4, 0.45, 0.3, 50)
    put(HC.thud(51, 140, 0.25), st["s05_door"] + 2.05, 0.5)
    steps(put, st["s05_door"] + 2.6, st["s06_twostep"], 0.45, 0.3, 52)
    # s06：2歩（ポン）
    t2 = cap_t("s06_twostep", 4)
    for k in range(2):
        put(HC.clack(60 + k), t2 + 0.3 + 0.65 * k, 0.5)
        put(HC.ding() * 0.6, t2 + 0.35 + 0.65 * k, 0.5)
    # s07：押す（シュッ）、よろける足音、止まる
    a = st["s07_stagger"]
    put(HC.whoosh(0.5, 70), a + 0.95, 0.8)
    put(HC.thud(71, 90, 0.3), a + 1.05, 0.6)
    put(HC.clack(72), a + 1.45, 0.5)
    put(HC.clack(73), a + 1.7, 0.45)
    # s08：ざわざわ
    put(murmur(st["s09_bench"] - st["s08_crowd"] + 0.3, 80), st["s08_crowd"], 0.6)
    # s09：座る
    put(HC.thud(90, 120, 0.2), st["s09_bench"] + 0.15, 0.3)
    # s10：通りすぎる足音、見える範囲が出る「シュッ」
    steps(put, st["s10_wall"] + 1.0, st["s11_fall"], 0.46, 0.3, 100)
    put(HC.whoosh(0.5, 101), cap_t("s10_wall", 5) - 0.05, 0.5)
    # s11：電車が近づく、体をすべりこませる、ボタン「カチッ」と警報
    a = st["s11_fall"]
    tb = cap_t("s11_fall", 6) - 0.1
    put(HC.rumble(tb - a + 0.4, 110), a, 0.8)
    put(HC.swish(0.8, 111), a + 1.2, 0.6)
    put(train_horn(0.8), a + 1.0, 0.4)
    put(HC.clack(112), tb + 1.6, 0.8)
    put(beep(4), tb + 1.65, 0.45)
    # s12：スマホをしまう、しめの「チン」
    put(HC.swish(0.4, 120), st["s12_face"] + 0.7, 0.4)
    put(HC.ding(), cap_t("s12_face", 4), 0.4)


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
    tp = cap_t("s02_push", 6)
    bgm = make_bgm.make(TOTAL, swell=tp, cut=ST["s03_rewind"], resume=ST["s04_choose"], bright=ST["s12_face"])
    bgm = bgm[:n] if len(bgm) >= n else np.concatenate([bgm, np.zeros(n - len(bgm))])
    # 声が出ている間は BGM を少し下げる
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.35 * np.clip(env * 3, 0, 1)
    out = voice * 1.0 + fx * 0.55 + bgm * 0.30 * duck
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
                    "-frames:v", str(nfr), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
