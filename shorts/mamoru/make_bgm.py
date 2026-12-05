"""身を守るシリーズのBGM（自作）。参考元の雰囲気：低いベースの、ゆっくりで不穏な静かな曲。ナレーションの邪魔をしない。
- 低いベースの「ドゥン…ドゥン」（心臓の鼓動のような2拍、約66BPM）
- 短調の和音のパッド（Dm → B♭ → Gm → A、1和音 約3.6秒）。ゆっくりうなる
- ときどき鳴る、高くて小さいピアノのような音（音階からランダム、メロディはなぞらない）
- events：(秒, 種類)  "swell"＝盛り上げて止める、"cut"＝ほぼ無音、"resume"＝戻す、"bright"＝少しだけ明るく
usage: python3 make_bgm.py out.wav 秒数 [swell秒] [cut秒] [resume秒] [bright秒]"""
import sys
import wave

import numpy as np

SR = 44100
BPM = 66
# D を 0 とした半音
CH = [(0, 3, 7), (-2, 2, 5), (-7, -4, 0), (-5, -1, 2)]     # Dm, B♭, Gm, A
SCALE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15]                # D の自然短音階


def hz(semi, octave):
    return 146.83 * 2 ** (semi / 12) * 2 ** (octave - 3)      # D3 = 146.83


def lp(x, cut):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cut) ** 4)
    return np.fft.irfft(X, len(x))


def make(total, swell=None, cut=None, resume=None, bright=None, seed=3):
    r = np.random.default_rng(seed)
    n = int((total + 1) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    beat = 60 / BPM
    bar = beat * 4
    # パッド
    k = 0
    t0 = 0.0
    while t0 < total + 1:
        ch = CH[k % len(CH)]
        a, b = int(max(0, t0 - 0.3) * SR), min(n, int((t0 + bar + 0.5) * SR))
        tt = t[a:b] - t0
        env = np.clip((tt + 0.3) / 0.8, 0, 1) * np.clip((bar + 0.5 - tt) / 0.8, 0, 1)
        pad = np.zeros(b - a)
        for s in ch:
            for det in (-0.15, 0.15):
                f = hz(s, 3) * 2 ** (det / 12)
                ph = r.uniform(0, 6.28)
                pad += np.sin(2 * np.pi * f * tt + ph) + 0.25 * np.sin(4 * np.pi * f * tt + ph)
        out[a:b] += pad * env * 0.045
        # ベースの鼓動（1小節に2回：ドゥン・ドゥン）
        root = hz(ch[0] if ch[0] <= 0 else ch[0] - 12, 1)
        for bt in (0.0, beat * 0.45, beat * 2, beat * 2.45):
            s0 = int((t0 + bt) * SR)
            if s0 >= n:
                continue
            m = min(n - s0, int(1.2 * SR))
            u = np.arange(m) / SR
            amp = 1.0 if bt in (0.0, beat * 2) else 0.6
            out[s0:s0 + m] += (np.sin(2 * np.pi * root * u) + 0.3 * np.sin(4 * np.pi * root * u)) * np.exp(-u / 0.35) * \
                np.minimum(1, u / 0.01) * 0.30 * amp
        # 高い音（小節に0〜2回）
        for _ in range(r.integers(0, 3)):
            s_ = SCALE[r.integers(len(SCALE))]
            st = t0 + beat * r.integers(0, 4) + beat * 0.5 * r.integers(0, 2)
            s0 = int(st * SR)
            if s0 >= n:
                continue
            m = min(n - s0, int(2.0 * SR))
            u = np.arange(m) / SR
            f = hz(s_, 5)
            out[s0:s0 + m] += (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(2 * np.pi * 2.001 * f * u)) * np.exp(-u / 0.6) * 0.05
        t0 += bar
        k += 1
    # 時計の針のような「チッ…チッ」（1拍ごと、小さく）
    for k in range(int(total / beat) + 1):
        s0 = int(k * beat * SR)
        m = min(n - s0, int(0.03 * SR))
        if m <= 0:
            break
        u = np.arange(m) / SR
        out[s0:s0 + m] += np.sin(2 * np.pi * 3200 * u) * np.exp(-u / 0.004) * (0.10 if k % 2 == 0 else 0.06)
    # シンセベースの刻み（8分音符、とても小さく）
    k = 0
    tt = 0.0
    while tt < total:
        ch = CH[int(tt // bar) % len(CH)]
        root = hz(ch[0] if ch[0] <= 0 else ch[0] - 12, 2)
        s0 = int(tt * SR)
        m = min(n - s0, int(beat / 2 * SR))
        u = np.arange(m) / SR
        out[s0:s0 + m] += np.sign(np.sin(2 * np.pi * root * u)) * np.exp(-u / 0.12) * 0.035
        tt += beat / 2
        k += 1
    # 低いうなり（ずっと）
    out += lp(r.standard_normal(n), 90) * 0.05
    g = np.ones(n)
    if swell is not None:            # 押される前に、少しずつ大きく → 止める
        a = max(0, int((swell - 4.0) * SR))
        b = int(swell * SR)
        g[a:b] *= np.linspace(1.0, 1.7, b - a) if b > a else 1
    if cut is not None:
        a = int(cut * SR)
        b = int((resume or cut + 3) * SR)
        g[a:b] = 0.12
        if swell is not None:
            g[int(swell * SR):a] = 1.7
    if resume is not None:
        a = int(resume * SR)
        g[a:a + int(0.6 * SR)] *= np.linspace(0.3, 1, int(0.6 * SR))
    out *= g
    if bright is not None:           # しめの前：高い D の長い音を足す
        a = int(bright * SR)
        u = np.arange(n - a) / SR
        out[a:] += np.sin(2 * np.pi * hz(0, 5) * u) * np.minimum(1, u / 1.0) * 0.03
    out = out[:int(total * SR)]
    f = int(0.02 * SR)
    out[:f] *= np.linspace(0, 1, f)
    out[-f:] *= np.linspace(1, 0, f)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.7


if __name__ == "__main__":
    p, total = sys.argv[1], float(sys.argv[2])
    ev = [float(a) if a != "-" else None for a in sys.argv[3:7]] + [None] * 4
    x = make(total, *ev[:4])
    with wave.open(p, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print("wrote", p, f"{total}s")
