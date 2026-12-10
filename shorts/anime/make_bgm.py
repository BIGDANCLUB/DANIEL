"""アニメ設定3D シリーズの BGM を合成する（自作。既存曲の流用なし）。
短調の行進風：低い太鼓（1・3拍）、小さなスネア（2・4拍）、刻む弦（のこぎり波を丸めた8分音符）、ゆっくりの和音パッド。
Dm → B♭ → F → C を2小節ずつ。BPM 112。
usage: python3 make_bgm.py out.wav 秒数 [seed]"""
import sys
import wave

import numpy as np

SR = 44100
BPM = 112
NOTE = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
PROG = [("D", ("D", "F", "A")), ("Bb", ("Bb", "D", "F")), ("F", ("F", "A", "C")), ("C", ("C", "E", "G"))]


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def lp(x, a):
    """1次のローパス（a＝0〜1、小さいほど丸い）。"""
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def saw(f, t):
    return 2 * ((f * t) % 1.0) - 1


def make(total, seed=1):
    r = np.random.default_rng(seed)
    n = int(total * SR) + SR
    out = np.zeros(n)
    beat = 60.0 / BPM
    bar = beat * 4
    # 和音パッドと刻み
    k = 0
    t0 = 0.0
    while t0 < total + bar:
        root, ch = PROG[(k // 2) % len(PROG)]
        a, b = int(t0 * SR), min(n, int((t0 + bar) * SR))
        if a >= n:
            break
        tt = np.arange(b - a) / SR
        pad = np.zeros(b - a)
        for i, nm in enumerate(ch):
            f = hz(nm, 3 if i == 0 else 4)
            pad += 0.10 * (np.sin(2 * np.pi * f * tt) + 0.6 * np.sin(2 * np.pi * f * 1.003 * tt + i))
        env = np.clip(tt / 0.08, 0, 1) * np.clip((bar - tt) / 0.08, 0, 1)
        out[a:b] += pad * env
        for e in range(8):                       # 8分音符の刻み（根音と5度を交互）
            s = int((t0 + e * beat / 2) * SR)
            L = int(beat / 2 * 0.8 * SR)
            if s + L >= n:
                break
            u = np.arange(L) / SR
            nm = ch[0] if e % 2 == 0 else ch[2]
            f = hz(nm, 3)
            tone = saw(f, u) * 0.5 + saw(f * 2.0, u) * 0.25
            out[s:s + L] += tone * np.exp(-u * 7.0) * (0.16 if e % 2 == 0 else 0.11)
        # ベース
        fb = hz(root, 2)
        out[a:b] += 0.30 * np.sin(2 * np.pi * fb * tt) * env
        t0 += bar
        k += 1
    # 太鼓とスネア
    nb = int(total / beat) + 2
    for i in range(nb):
        s = int(i * beat * SR)
        if s >= n - SR:
            break
        u = np.arange(int(0.5 * SR)) / SR
        if i % 2 == 0:                             # 低い太鼓（ドン）
            f = 70 * np.exp(-u * 6) + 45
            drum = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 7.0)
            out[s:s + len(u)] += 0.55 * drum
        else:                                      # 小さなスネア（タッ）
            nz = r.standard_normal(len(u))
            sn = (nz - np.concatenate([[0], nz[:-1]])) * np.exp(-u * 22.0) * 0.12
            out[s:s + len(u)] += sn
        if i % 16 == 15:                           # 4小節ごとの大太鼓
            f = 55 * np.exp(-u * 3) + 35
            out[s:s + len(u)] += 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * 3.5)
    out = lp(out, 0.35)
    out = out[: int(total * SR)]
    out[: int(0.2 * SR)] *= np.linspace(0, 1, int(0.2 * SR))
    fade = int(1.5 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / np.abs(out).max() * 0.8


def main():
    path, total = sys.argv[1], float(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    x = make(total, seed)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    print("wrote", path, f"{total:.1f}s")


if __name__ == "__main__":
    main()
