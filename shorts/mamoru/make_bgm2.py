"""身を守るシリーズのBGM（自作・2版）。参考元の音を調べた結果に合わせる：
- 拍もメロディもない、暗いシンセのアンビエント。「ズーーン」という低い持続音（ドローン）がずっと鳴る（音の半分ほどが 20〜60Hz）
- ゆっくり揺れる暗いパッド（短調、くぐもった音）。盛り上がりやサビはなく、一定の不穏さのまま
- 巻き戻しでも止まらない
usage: python3 make_bgm2.py out.wav 秒数"""
import sys
import wave

import numpy as np

SR = 44100


def lp(x, cut):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cut) ** 4)
    return np.fft.irfft(X, len(x))


def make(total, seed=5, hits=()):
    r = np.random.default_rng(seed)
    n = int((total + 1) * SR)
    t = np.arange(n) / SR
    # 1) 低い持続音：D1（36.7Hz）とその1オクターブ上、ゆっくり大きさが揺れる
    f0 = 36.71
    drone = np.sin(2 * np.pi * f0 * t) + 0.55 * np.sin(2 * np.pi * f0 * 2 * t + 1.0) + 0.25 * np.sin(2 * np.pi * f0 * 3.01 * t)
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 7.3)
    # 2) 暗いパッド：D・F・A（短調）と、ときどき B♭（不安な半音）。少しずらした2本でうなる。くぐもらせる
    pad = np.zeros(n)
    for semi, w in ((0, 1.0), (3, 0.7), (7, 0.8), (8, 0.35)):
        f = 73.42 * 2 ** (semi / 12)
        for det in (-0.12, 0.12):
            ff = f * 2 ** (det / 12)
            pad += w * (np.sin(2 * np.pi * ff * t + r.uniform(0, 6)) + 0.4 * np.sin(4 * np.pi * ff * t + r.uniform(0, 6)))
    swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 11.0 + 0.5) * np.sin(2 * np.pi * t / 5.3)
    pad = lp(pad * swell, 500)
    # 3) 風のようなノイズ（とても小さく、低め）
    air = lp(r.standard_normal(n), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 9.0))
    out = drone * 0.55 + pad * 0.09 + air * 0.25
    # 4) 大事な瞬間の低い「ドーン」
    for h in hits:
        a = int(h * SR)
        m = min(n - a, int(3.0 * SR))
        u = np.arange(m) / SR
        out[a:a + m] += (np.sin(2 * np.pi * 42 * u) + 0.5 * lp(r.standard_normal(m), 120) * 3) * np.exp(-u / 0.9) * 0.9
    out = out[:int(total * SR)]
    k = int(0.5 * SR)
    out[:k] *= np.linspace(0.6, 1, k)        # 最初から鳴っている（ループでつながるよう、ゼロからは始めない）
    out[-k:] *= np.linspace(1, 0.6, k)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.7


if __name__ == "__main__":
    x = make(float(sys.argv[2]))
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
