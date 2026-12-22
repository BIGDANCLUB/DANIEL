"""効果音を自前で合成し、ナレーションと混ぜる（外部の音源は使わない）。第 5 版から BGM は入れない。

  python tools/audio_mix.py            → out/mix.wav（48kHz ステレオ・最終音声）
                                         out/stems/bgm.wav, sfx.wav, voice.wav（確認用）
入力: out/timeline.json, out/narration.wav, あれば out/cues.json（映像側が書き出す効果音のきっかけ）

cues.json の形: [{"t": 秒, "type": "whoosh|descent|chime|chime_big|tick|pop|impact|riser|drop", "gain": 1.0}]
  t は音の出だし（riser だけは音の終わり＝盛り上がりの頂点）。無ければ timeline から既定のきっかけを作る。
"""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SR = 48000
BPM = 90.0
BEAT = 60.0 / BPM
SLOT = BEAT * 8  # 1 つの和音 = 2 小節

# ---- 和音（すべてハ長調の音だけ。どの場面のつなぎ目でも濁らない） ----
CH = {
    "Am7":   {"bass": 45, "pad": [57, 60, 64, 67]},
    "Fmaj7": {"bass": 41, "pad": [53, 57, 60, 64]},
    "Cadd9": {"bass": 48, "pad": [52, 55, 60, 62]},
    "G6":    {"bass": 43, "pad": [55, 59, 62, 64]},
    "Em7":   {"bass": 40, "pad": [52, 55, 59, 62]},
    "Dm7":   {"bass": 50, "pad": [53, 57, 60, 62]},
    "G/B":   {"bass": 47, "pad": [55, 59, 62, 67]},
}
PROG = {
    "neutral": ["Am7", "Fmaj7", "Cadd9", "G6"],
    "growth":  ["Fmaj7", "G6", "Am7", "Cadd9"],
    "decline": ["Am7", "Em7", "Fmaj7", "Dm7"],
    "finale":  ["Cadd9", "G/B", "Am7", "Fmaj7"],
    "credits": ["Fmaj7", "Cadd9"],
}
# 分散和音：8 分音符 16 個ぶんの（音の番号, 強さ）。音の番号は pad の 4 音＋1 オクターブ上の 0..7
ARP = {
    "neutral": {0: (0, .8), 3: (2, .55), 6: (1, .6), 8: (3, .75), 11: (2, .5), 14: (4, .6)},
    "growth":  {i: (n, v) for i, (n, v) in enumerate(
        [(0, .9), (2, .5), (3, .6), (4, .7), (2, .5), (3, .55), (5, .75), (4, .5),
         (1, .85), (2, .5), (4, .6), (5, .7), (6, .8), (5, .5), (4, .6), (2, .5)])},
    "decline": {0: (3, .7), 4: (2, .5), 8: (1, .6), 12: (2, .45)},
    "finale":  {i: (n, v) for i, (n, v) in enumerate(
        [(0, .9), (4, .55), (2, .6), (5, .7), (3, .55), (6, .75), (4, .6), (7, .8),
         (1, .85), (5, .55), (3, .6), (6, .7), (4, .55), (7, .8), (5, .6), (2, .5)])},
    "credits": {0: (0, .7), 4: (2, .5), 8: (4, .6), 12: (3, .45)},
}
PULSE = {"growth", "finale"}  # 控えめなキックとハイハットを入れる場面


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def mood_of(sc):
    if sc.get("mood"):
        return sc["mood"]
    sid, kind, title = sc["id"], sc.get("kind", ""), sc.get("title", "")
    if kind == "credits":
        return "credits"
    if kind == "ranking" or sid in ("summary", "roll"):
        return "finale"
    if "減" in title or "－" in title or "−" in title or sid in ("p2_down", "p2_teiki", "p1_down"):
        return "decline"
    if kind == "station":
        return "growth"
    return "neutral"


class Buf:
    def __init__(self, dur):
        self.n = int(round(dur * SR)) + SR * 4
        self.a = np.zeros((self.n, 2), dtype=np.float32)

    def add(self, t, sig, pan=0.0, gain=1.0):
        """t 秒から sig（モノ or ステレオ）を足す。pan は -1..1"""
        i = int(round(t * SR))
        if i < 0:
            sig = sig[-i:]
            i = 0
        if i >= self.n or len(sig) == 0:
            return
        sig = sig[: self.n - i]
        if sig.ndim == 1:
            l = np.cos((pan + 1) * np.pi / 4) * gain
            r = np.sin((pan + 1) * np.pi / 4) * gain
            self.a[i:i + len(sig), 0] += sig * l
            self.a[i:i + len(sig), 1] += sig * r
        else:
            self.a[i:i + len(sig)] += sig * gain


def tone(f, dur, harm, phase=0.0):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for k, amp in harm:
        if f * k < SR * 0.45:
            y += amp * np.sin(2 * np.pi * f * k * t + phase * k)
    return y.astype(np.float32)


def fade(n, a, r):
    """立ち上がり a 秒・消え際 r 秒のなめらかな包絡"""
    e = np.ones(n, dtype=np.float32)
    na, nr = min(int(a * SR), n), min(int(r * SR), n)
    if na:
        e[:na] = 0.5 - 0.5 * np.cos(np.pi * np.arange(na) / na)
    if nr:
        e[-nr:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(nr) / nr)
    return e


def build_bgm(tl, rng):
    dur = tl["duration"]
    pad, arp, low, perc = Buf(dur), Buf(dur), Buf(dur), Buf(dur)
    scenes = tl["scenes"]
    # 場面の途中で調子を変える所（コロナの行から沈む）
    overrides = []
    for sc in scenes:
        for ln in sc["lines"]:
            if ln["id"] == "P2-4":
                overrides.append((ln["start"] - 0.5, sc["end"], "decline"))

    def mood_at(t):
        for a, b, m in overrides:
            if a <= t < b:
                return m
        for sc in scenes:
            if sc["start"] <= t < sc["end"]:
                return mood_of(sc)
        return "credits"

    pad_h = [(1, 1.0), (2, .50), (3, .30), (4, .18), (5, .10), (6, .06)]
    bass_h = [(1, 1.0), (2, .45), (3, .18), (4, .06)]
    pluck_h = [(1, 1.0), (2, .45), (3, .25), (4, .12)]
    nslot = int(np.ceil(dur / SLOT)) + 1
    prev, k = None, 0
    for s in range(nslot):
        t0 = s * SLOT
        m = mood_at(min(t0 + 0.01, dur - 0.01))
        k = 0 if m != prev else k + 1
        prev = m
        seq = PROG[m]
        ch = CH[seq[k % len(seq)]] if m != "credits" or k < len(seq) else CH["Cadd9"]
        # パッド：左右でわずかに音程をずらした 2 枚
        n = int((SLOT + 1.8) * SR)
        env = fade(n, 1.3, 1.8)
        for j, note in enumerate(ch["pad"]):
            f = hz(note)
            for det, pan in ((-4.5, -0.75), (4.5, 0.75)):
                y = tone(f * 2 ** (det / 1200), SLOT + 1.8, pad_h, phase=rng.uniform(0, 6.28))
                # ゆっくりした揺れ
                trem = 1 + 0.06 * np.sin(2 * np.pi * (0.11 + 0.03 * j) * np.arange(n) / SR + rng.uniform(0, 6.28))
                pad.add(t0 - 0.6, y * env * trem, pan=pan, gain=0.030)
        # ベース
        fb = hz(ch["bass"])
        if m in PULSE:
            for b in (0, 2, 4, 6):  # 2 分音符で刻む
                nb = int(BEAT * 2 * SR)
                y = tone(fb, BEAT * 2, bass_h) * fade(nb, 0.02, 0.35) * np.exp(-np.arange(nb) / SR / 1.6)
                low.add(t0 + b * BEAT, y, gain=0.085)
        else:
            nb = int((SLOT + 0.4) * SR)
            y = tone(fb, SLOT + 0.4, bass_h) * fade(nb, 0.25, 0.6)
            low.add(t0, y, gain=0.060)
        # 分散和音
        notes = ch["pad"] + [x + 12 for x in ch["pad"]]
        base_oct = 0 if m == "decline" else 12
        for step, (ni, vel) in ARP[m].items():
            f = hz(notes[ni] + base_oct)
            d = 1.4
            nn = int(d * SR)
            y = tone(f, d, pluck_h) * np.exp(-np.arange(nn) / SR / 0.28) * fade(nn, 0.004, 0.2)
            arp.add(t0 + step * BEAT / 2, y, pan=(-0.45 if step % 2 == 0 else 0.45), gain=0.090 * vel)
            # 1 オクターブ上の薄い重ね（スマホのスピーカーでも旋律が聞こえるように）
            if step % 4 == 0 and m != "credits":
                y2 = tone(f * 2, d, pluck_h) * np.exp(-np.arange(nn) / SR / 0.22) * fade(nn, 0.004, 0.2)
                arp.add(t0 + step * BEAT / 2, y2, pan=(0.3 if step % 8 == 0 else -0.3), gain=0.048 * vel)
        # 控えめなリズム
        if m in PULSE:
            for b in range(8):
                tb = t0 + b * BEAT
                if b % 2 == 0:
                    nk = int(0.35 * SR)
                    tt = np.arange(nk) / SR
                    fk = 46 + 70 * np.exp(-tt / 0.035)
                    y = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tt / 0.11)
                    perc.add(tb, y.astype(np.float32), gain=0.10)
                nh = int(0.05 * SR)
                hh = rng.standard_normal(nh).astype(np.float32) * np.exp(-np.arange(nh) / SR / 0.012)
                perc.add(tb + BEAT / 2, hh, pan=0.25, gain=0.022)
        elif m != "credits":
            # 地図の場面にも、ごく控えめな裏拍だけ入れる
            for b in range(8):
                nh = int(0.05 * SR)
                hh = rng.standard_normal(nh).astype(np.float32) * np.exp(-np.arange(nh) / SR / 0.012)
                perc.add(t0 + b * BEAT + BEAT / 2, hh, pan=0.25, gain=0.012)
    # ハイハットは高域だけ残す
    sos = signal.butter(2, 6000, "hp", fs=SR, output="sos")
    kick = signal.sosfilt(signal.butter(2, 200, "lp", fs=SR, output="sos"), perc.a, axis=0)
    hat = signal.sosfilt(sos, perc.a, axis=0)
    perc.a = (kick + hat).astype(np.float32)
    # 付点 8 分のディレイ（分散和音）
    wet = np.zeros_like(arp.a)
    step = int(BEAT * 0.75 * SR)
    g = 0.42
    for i in range(1, 5):
        src = arp.a[:-step * i]
        # 左右を入れ替えながら返す
        wet[step * i:] += (src[:, ::-1] if i % 2 else src) * (g ** i)
    arp.a += wet
    # 残響：減衰するノイズを畳み込む
    nir = int(2.6 * SR)
    tt = np.arange(nir) / SR
    ir = rng.standard_normal((nir, 2)).astype(np.float32) * np.exp(-tt / 0.55)[:, None]
    ir = signal.sosfilt(signal.butter(2, [250, 5200], "bp", fs=SR, output="sos"), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(axis=0)).max()
    dry = pad.a * 1.0 + arp.a * 1.0
    rev = np.stack([signal.oaconvolve(dry[:, c], ir[:, c])[: len(dry)] for c in (0, 1)], axis=1).astype(np.float32)
    bgm = pad.a + arp.a + low.a + perc.a + rev * 0.28
    # 低すぎる成分と高すぎる成分を整える
    bgm = signal.sosfilt(signal.butter(2, 38, "hp", fs=SR, output="sos"), bgm, axis=0)
    bgm = signal.sosfilt(signal.butter(1, 9000, "lp", fs=SR, output="sos"), bgm, axis=0)
    bgm = bgm.astype(np.float32)[: int(round(dur * SR))]
    # 順位発表からは少し前に出す
    lift = np.ones(len(bgm))
    for sc in scenes:
        if mood_of(sc) == "finale":
            lift[int(sc["start"] * SR): int(sc["end"] * SR)] = db(1.5)
    lift = uniform_filter1d(lift, int(1.5 * SR))
    return (bgm * lift[:, None]).astype(np.float32)


# ---- 効果音 ----
def noise_sweep(rng, dur, f0, f1, shape="bell"):
    n = int(dur * SR)
    x = rng.standard_normal(n).astype(np.float32)
    cents = np.geomspace(250, 8000, 11)
    pos = np.linspace(np.log(f0), np.log(f1), n)
    y = np.zeros(n, dtype=np.float32)
    for fc in cents:
        sos = signal.butter(2, [fc / 1.25, min(fc * 1.25, SR * 0.45)], "bp", fs=SR, output="sos")
        w = np.exp(-((pos - np.log(fc)) ** 2) / (2 * 0.28 ** 2))
        y += signal.sosfilt(sos, x).astype(np.float32) * w.astype(np.float32)
    u = np.arange(n) / n
    if shape == "bell":
        env = np.sin(np.pi * u ** 0.8) ** 2
    elif shape == "rise":
        env = u ** 2.2 * (1 - np.clip((u - 0.97) / 0.03, 0, 1))
    else:
        env = (1 - u) ** 1.5 * np.clip(u / 0.05, 0, 1)
    return y * env.astype(np.float32)


def bell(notes, dur=2.2, spread=0.07):
    n = int((dur + spread * len(notes)) * SR)
    y = np.zeros(n, dtype=np.float32)
    for i, m in enumerate(notes):
        f = hz(m)
        t = np.arange(n - int(i * spread * SR)) / SR
        s = np.zeros_like(t)
        for ratio, amp, dec in ((1, 1.0, 0.9), (2.0, .45, .55), (3.01, .22, .35), (4.2, .10, .22), (5.43, .05, .15)):
            if f * ratio < SR * 0.45:
                s += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / dec)
        s *= np.clip(t / 0.004, 0, 1)
        y[int(i * spread * SR):] += s.astype(np.float32)
    return y


def sfx_one(rng, typ):
    """(モノ波形, 基準ゲイン, 定位の動き) を返す"""
    if typ == "whoosh":
        return noise_sweep(rng, 1.1, 350, 4200), 0.20, (-0.6, 0.6)
    if typ == "descent":
        y = noise_sweep(rng, 2.0, 5000, 420)
        n = len(y)
        t = np.arange(n) / SR
        f = 190 * np.exp(-t / 1.3) + 62
        y = y + 0.5 * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2).astype(np.float32)
        return y, 0.20, (0.5, -0.3)
    if typ == "riser":
        return noise_sweep(rng, 1.6, 400, 6500, "rise"), 0.22, (0.0, 0.0)
    if typ == "chime":
        return bell([79, 86]), 0.085, (0.2, 0.2)
    if typ == "chime_big":
        return bell([72, 79, 84, 88], dur=3.2, spread=0.09), 0.10, (0.0, 0.0)
    if typ == "tick":
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 2100 * t) * np.exp(-t / 0.009)).astype(np.float32), 0.06, (0.15, 0.15)
    if typ == "pop":
        n = int(0.16 * SR)
        t = np.arange(n) / SR
        f = 660 + 520 * np.clip(t / 0.05, 0, 1)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045)).astype(np.float32), 0.07, (0.2, 0.2)
    if typ == "impact":
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (52 * t + 9 * (1 - np.exp(-t / 0.05)))) * np.exp(-t / 0.45)
        nz = signal.sosfilt(signal.butter(2, 900, "lp", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.09)
        return (y + 0.5 * nz).astype(np.float32), 0.26, (0.0, 0.0)
    if typ == "drop":
        n = int(1.8 * SR)
        t = np.arange(n) / SR
        f = 70 + 260 * np.exp(-t / 0.5)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.8)
        return y.astype(np.float32), 0.16, (0.0, 0.0)
    raise ValueError(typ)


# ---- 第 5 版の効果音（BGM なし。幻想的な「フォンフォン」と「ピコン」を中心に増やす） ----
PENTA = [0, 2, 4, 7, 9]  # ハ長調の五音


def penta(i, base=72):
    """五音音階の i 番目（base=C5）"""
    return base + 12 * (i // 5) + PENTA[i % 5]


def norm(y):
    return (y / max(1e-9, np.abs(y).max())).astype(np.float32)


def pikon(m1, m2, tail=0.16):
    """ピ（短い音）→ コン（響く音）。m1, m2 は MIDI 番号"""
    n1 = int(0.075 * SR)
    t = np.arange(n1) / SR
    a = (np.sin(2 * np.pi * hz(m1) * t) + 0.22 * np.sin(4 * np.pi * hz(m1) * t)) * np.clip(t / 0.003, 0, 1) * np.exp(-t / 0.028)
    n2 = int((tail * 5.5) * SR)
    t = np.arange(n2) / SR
    f = hz(m2) * (1 + 0.018 * np.exp(-t / 0.012))
    ph = 2 * np.pi * np.cumsum(f) / SR
    b = (np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)) * np.clip(t / 0.003, 0, 1) * np.exp(-t / tail)
    y = np.zeros(int(0.085 * SR) + n2, dtype=np.float32)
    y[:n1] += 0.8 * a
    y[int(0.085 * SR):] += b
    return norm(y * fade(len(y), 0, 0.05))


def fwon_one(rng, notes, dur=1.0, glide=-1.2, fc=(380.0, 3000.0, 1000.0), det=7.0):
    """やわらかい「フォン」。倍音を時間で開け閉めして、こもった所から開いて閉じる音色にする。ステレオで返す"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    fc0, fc1, fc2 = fc
    cut = fc2 + (fc1 - fc2) * np.exp(-t / 0.30) - (fc1 - fc0) * np.exp(-t / 0.045)
    env = (1 - np.exp(-t / 0.030)) * np.exp(-t / 0.34)
    out = np.zeros((n, 2), dtype=np.float64)
    for d, ch in ((-det, 0), (det, 1)):
        s = np.zeros(n)
        for m in notes:
            f = hz(m) * 2 ** (d / 1200) * 2 ** (glide * np.exp(-t / 0.085) / 12)
            ph = 2 * np.pi * np.cumsum(f) / SR + rng.uniform(0, 6.28)
            for k in range(1, 15):
                if hz(m) * k > SR * 0.42:
                    break
                w = 1 / (1 + np.exp(-(cut - k * f) / (0.22 * cut)))
                s += (1.0 / k) * w * np.sin(k * ph)
        out[:, ch] += s * env
        out[:, 1 - ch] += 0.35 * s * env
    # きらめき：2 オクターブ上の細い正弦波がゆっくり立ち上がって揺れる
    for j, m in enumerate(notes):
        f = hz(m + 24)
        sh = np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) * (1 - np.exp(-t / 0.18)) * np.exp(-t / 0.55)
        sh *= 1 + 0.45 * np.sin(2 * np.pi * (6.5 + j) * t)
        out[:, j % 2] += 0.10 * sh
    out *= fade(n, 0, 0.12)[:, None]
    return out


def fwon(rng, notes, second=0, gap=0.40, **kw):
    """フォンフォン（2 回）。second は 2 回目の音程差（半音）。None なら 1 回だけ"""
    a = fwon_one(rng, notes, **kw)
    if second is None:
        return norm(a)
    b = fwon_one(rng, [m + second for m in notes], **kw)
    y = np.zeros((int(gap * SR) + len(b), 2))
    y[:len(a)] += a
    y[int(gap * SR):] += 0.78 * b
    return norm(y)


def sparkle(rng, up=True, count=6, base=84):
    idx = sorted(rng.choice(np.arange(0, 11), size=count, replace=False))
    if not up:
        idx = idx[::-1]
    step = 0.055
    n = int((step * count + 0.9) * SR)
    y = np.zeros((n, 2))
    for i, k in enumerate(idx):
        f = hz(penta(int(k), base))
        t = np.arange(n - int(i * step * SR)) / SR
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.05)) * np.clip(t / 0.002, 0, 1) * np.exp(-t / 0.22)
        pan = -0.7 + 1.4 * i / max(1, count - 1)
        y[int(i * step * SR):, 0] += s * np.cos((pan + 1) * np.pi / 4)
        y[int(i * step * SR):, 1] += s * np.sin((pan + 1) * np.pi / 4)
    return norm(y)


def blips(dur, up=True, rate=10.0):
    """グラフが伸びる間の「ピピピピ」。音程が上がって（下がって）いく"""
    count = int(np.clip(round(dur * rate), 3, 28))
    step = dur / count
    n = int((dur + 0.12) * SR)
    y = np.zeros(n, dtype=np.float64)
    for i in range(count):
        k = int(round(i * 9 / max(1, count - 1)))
        if not up:
            k = 9 - k
        f = hz(penta(k, 79))
        m = int(0.05 * SR)
        t = np.arange(m) / SR
        s = np.sin(2 * np.pi * f * t) * np.clip(t / 0.002, 0, 1) * np.exp(-t / 0.013)
        j = int(i * step * SR)
        y[j:j + m] += s[: n - j]
    return norm(y)


# ---- 受け取った効果音ファイル（video/se/。元は猫ミーム動画用の SE 置き場からのコピー） ----
SE_DIR = ROOT / "se"
# 合図の名前: (ファイル, 最大振幅 dBFS, 長さの上限 秒, 終わりのフェード 秒, 合わせる位置 秒)
SE = {
    "open": ("doon_movie.mp3", -13.0, 3.2, 1.2, 0.0),
    "fwon2": ("xylophone_transition.mp3", -14.0, None, 0.05, 0.0),
    "fwon_up": ("power_up.mp3", -17.0, None, 0.1, 0.0),
    "fwon_down": ("boon_small.mp3", -14.0, 1.6, 0.6, 0.0),
    "fwon": ("pikon_boot.wav", -15.0, None, 0.05, 0.0),
    "fwon_q": ("quiz_question_01.mp3", -14.0, None, 0.05, 0.0),
    "descent": ("aura_02.mp3", -18.0, 2.6, 0.9, 0.0),
    "whoosh": ("whoosh_shu.wav", -15.0, None, 0.03, 0.0),
    "swish": ("page_turn_01.mp3", -19.0, None, 0.03, 0.0),
    "chime": ("pinpoon_correct.wav", -14.0, None, 0.05, 0.0),
    "chime_big": ("jan.mp3", -11.5, None, 0.05, 0.0),
    "riser": ("drumroll.mp3", -14.0, None, 0.3, 3.31),   # ロールの締めが発表の瞬間に来る
    "rank": ("pikoon_retro.wav", -13.0, None, 0.05, 0.0),
    "sparkle_up": ("shine_kira_01.mp3", -17.0, None, 0.05, 0.0),
    "sparkle_down": ("chirin.mp3", -18.0, 1.0, 0.3, 0.0),
    "pillars": ("price_display.mp3", -18.0, None, 0.05, 0.0),
    "tick": ("cursor_move_02.mp3", -22.0, None, 0.02, 0.0),
    "pop": ("pa.mp3", -20.0, None, 0.02, 0.0),
    "pip": ("pi.mp3", -23.0, None, 0.01, 0.0),
    "end": ("sparkle_kirakira_01.mp3", -16.0, None, 0.3, 0.0),
}
PIKON_UP = ["pikon.mp3", "button_22.mp3", "button_13.mp3", "button_03.mp3"]
PIKON_DOWN = ["button_42.mp3", "kote.mp3", "cursor_move_01.mp3"]
_se_cache = {}


def load_se(fn, max_dur=None, fade_out=0.05):
    """ファイルを 48kHz ステレオで読み、頭の無音を切って最大振幅 1 にそろえる"""
    key = (fn, max_dur, fade_out)
    if key not in _se_cache:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SE_DIR / fn), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float32)
        pk = float(np.abs(y).max())
        lead = int(np.argmax(np.abs(y).max(axis=1) > 0.02 * pk))
        y = y[max(0, lead - 48):]
        if max_dur and len(y) > int(max_dur * SR):
            y = y[: int(max_dur * SR)]
        n = min(len(y), max(8, int(fade_out * SR)))
        y = y.copy()
        y[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]
        _se_cache[key] = (y / (np.abs(y).max() + 1e-9), lead / SR)
    return _se_cache[key]


def file_sound(name, dur=None):
    """合図の名前 → (波形, 最大振幅 dBFS, 合わせる位置 秒)。ファイルを使わない名前は None"""
    if name.startswith("pikon"):
        twice = name.endswith("x2")
        core = name[:-2] if twice else name
        if twice:
            fn, peak = SE["rank"][0], SE["rank"][1]
        else:
            lst = PIKON_UP if "_u" in core else PIKON_DOWN
            fn, peak = lst[int(core[-1]) % len(lst)], -14.0
        return load_se(fn)[0], peak, 0.0
    if name.startswith("pip"):
        y = load_se(SE["pip"][0], None, 0.01)[0]
        return y, SE["pip"][1], 0.0
    if name.startswith("blips"):   # グラフが伸びる間：小さな「ピ」を並べる
        one = load_se(SE["pip"][0], None, 0.01)[0]
        d = dur or 1.0
        y = np.zeros((int(d * SR) + len(one), 2), dtype=np.float32)
        k = max(2, int(d * 8))
        for i in range(k):
            a = int(i * d / k * SR)
            y[a:a + len(one)] += one * (0.55 + 0.45 * i / (k - 1))
        return y / (np.abs(y).max() + 1e-9), -25.0, 0.0
    if name in SE:
        fn, peak, mx, fo, anchor = SE[name]
        y, lead = load_se(fn, mx, fo)
        return y, peak, max(0.0, anchor - lead)
    return None


def make_sound(rng, name, dur=None):
    """名前 → (波形, 最大振幅の目標 dBFS)。video/se/ にファイルがある音はそちらを使う"""
    f = file_sound(name, dur)
    if f is not None:
        return f[0], f[1]
    old = {"whoosh": -15.0, "descent": -14.0, "riser": -13.0, "chime": -13.0, "chime_big": -9.5,
           "tick": -19.0, "pop": -15.0, "impact": -12.0, "drop": -12.0}
    if name in old:
        y, _, (p0, p1) = sfx_one(rng, name)
        pan = np.linspace(p0, p1, len(y))
        st = np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], axis=1)
        return norm(st), old[name]
    if name == "swish":
        y = noise_sweep(rng, 0.55, 900, 5200)
        pan = np.linspace(-0.5, 0.5, len(y))
        return norm(np.stack([y * np.cos((pan + 1) * np.pi / 4), y * np.sin((pan + 1) * np.pi / 4)], axis=1)), -18.0
    if name.startswith("pikon"):
        # pikon_u0..3（上がる）／pikon_d0..2（下がる）／末尾 x2 で 2 回
        twice = name.endswith("x2")
        core = name[:-2] if twice else name
        ups = [(79, 84), (81, 86), (84, 88), (86, 91)]
        downs = [(84, 79), (81, 76), (79, 74)]
        i = int(core[-1])
        m1, m2 = (ups[i % 4] if "_u" in core else downs[i % 3])
        a = pikon(m1, m2)
        if twice:
            b = pikon(m1 + 2, m2 + 2) if "_u" in core else pikon(m1 - 2, m2 - 2)
            y = np.zeros(int(0.24 * SR) + len(b), dtype=np.float32)
            y[:len(a)] += a
            y[int(0.24 * SR):] += b
            a = norm(y)
        return np.stack([a * 0.66, a * 0.75], axis=1), -12.0
    if name == "fwon":       # フォン（1 回）：パネルが出る
        return fwon(rng, [69, 76], second=None), -14.0
    if name == "fwon2":      # フォンフォン：場面の入り
        return fwon(rng, [69, 76], second=0), -12.5
    if name == "fwon_q":     # 問いかけ：2 回目が上がる
        return fwon(rng, [69, 76], second=3), -12.5
    if name == "fwon_up":    # 増加：明るく、2 回目が 5 度上
        return fwon(rng, [72, 79], second=5, fc=(450.0, 3600.0, 1300.0)), -12.5
    if name == "fwon_down":  # 減少：低く、暗く、下がる
        return fwon(rng, [65, 72], second=-3, glide=1.6, fc=(300.0, 1700.0, 600.0)), -12.5
    if name == "sparkle_up":
        return sparkle(rng, True), -15.0
    if name == "sparkle_down":
        return sparkle(rng, False, base=79), -15.0
    if name.startswith("pip"):   # 連続して数字や行が変わるときの小さな「ピ」。番号で音程が上がる
        f = hz(penta(int(name[3:]) % 10, 79))
        t = np.arange(int(0.07 * SR)) / SR
        y = np.sin(2 * np.pi * f * t) * np.clip(t / 0.002, 0, 1) * np.exp(-t / 0.016)
        return np.stack([y * 0.70, y * 0.72], axis=1), -18.5
    if name.startswith("blips"):
        y = blips(dur or 1.0, up=not name.endswith("down"))
        return np.stack([y * 0.72, y * 0.69], axis=1), -21.0
    raise ValueError(name)


def read_positions():
    """graphics/src/cues.js の語頭の位置（行の中の ms）を読む"""
    src = (ROOT / "graphics" / "src" / "cues.js").read_text(encoding="utf-8")
    pos = {}
    for m in re.finditer(r"'([^']+)':\[(\d+),\{([^}]*)\}\]", src):
        pos[m.group(1)] = (int(m.group(2)), {w: int(v) for w, v in re.findall(r"'([^']+)':(\d+)", m.group(3))})
    return pos


def fallback_events(tl):
    """out/visual_events.json が無いときの代わり。台本の時刻と語頭から、絵が変わりそうな所を拾う"""
    pos = read_positions()
    ev = []
    scs = tl["scenes"]
    for i, sc in enumerate(scs):
        kind = sc.get("kind")
        tone = {"growth": "up", "decline": "down"}.get(mood_of(sc))
        if kind == "station":
            ev.append({"t": sc["start"] - 0.3, "kind": "descend", "scene": sc["id"], "dur": 2.0})
            ev.append({"t": sc["start"] + 2.2, "kind": "panel_in", "scene": sc["id"]})
            ev.append({"t": sc["start"] + 0.9, "kind": "title_in", "scene": sc["id"], "tone": tone})
        elif kind == "credits":
            ev.append({"t": sc["start"], "kind": "end_card", "scene": sc["id"]})
        else:
            ev.append({"t": sc["start"], "kind": "scene_in", "scene": sc["id"], "tone": tone})
            if i and scs[i - 1].get("kind") == "station":
                ev.append({"t": sc["start"] - 0.3, "kind": "ascend", "scene": sc["id"], "dur": 1.2})
            ev.append({"t": sc["start"] + 1.0, "kind": "panel_in", "scene": sc["id"]})
        for ln in sc["lines"]:
            lid, text = ln["id"], ln["text"]
            if lid in ("R-4", "R-4b", "R-4c", "R-5", "R-5b"):
                ev.append({"t": ln["start"] + (1.75 if lid == "R-4" else 0.0), "kind": "rank_in", "scene": sc["id"], "label": lid})
            elif lid == "R-6":
                ev.append({"t": ln["start"] + 1.07, "kind": "rank_in", "scene": sc["id"], "label": "1位"})
            elif text.rstrip().endswith(("か。", "？", "?")):
                ev.append({"t": ln["start"], "kind": "question_in", "scene": sc["id"]})
            if lid in pos:
                length, words = pos[lid]
                for w, off in words.items():
                    if w in ("答えは",):
                        ev.append({"t": ln["start"] + (ln["end"] - ln["start"]) * off / length, "kind": "answer_in", "scene": sc["id"]})
                    else:
                        ev.append({"t": ln["start"] + (ln["end"] - ln["start"]) * off / length, "kind": "value_in", "scene": sc["id"], "tone": tone})
    return sorted(ev, key=lambda e: e["t"])


# kind → (優先度, 種類の組, 同じ組で空ける秒)
RULE = {
    "rank1": (10, "tonal", 0.5), "rank_in": (9, "tonal", 0.5), "answer_in": (9, "tonal", 0.5),
    "question_in": (8, "tonal", 0.5), "end_card": (8, "tonal", 0.5), "scene_in": (8, "tonal", 0.5),
    "descend": (8, "noise", 0.8), "ascend": (8, "noise", 0.8),
    "panel_in": (6, "tonal", 0.45), "title_in": (6, "tonal", 0.40), "value_in": (5, "tonal", 0.9),
    "map_highlight": (5, "tonal", 0.9), "landmark_in": (5, "tonal", 1.5), "pillars": (5, "tonal", 0.45),
    "line_in": (4, "noise", 0.6), "marker_in": (4, "click", 1.2), "tag_in": (3, "click", 1.2),
    "graph_draw": (3, "run", 0.3), "row_in": (2, "tonal", 1.2), "count_in": (4, "tonal", 1.2),
    "closing": (9, "tonal", 0.5),
}


def cues_from_events(events, tl):
    """見た目の出来事 → 効果音。優先度の高いものから置き、近すぎるものは間引く"""
    scene_of = {sc["id"]: sc for sc in tl["scenes"]}
    for e in events:
        if e["kind"] == "rank_in" and re.search(r"(^|[^0-9])1\s*位|第\s*1\s*位", str(e.get("label", ""))):
            e["kind"] = "rank1"
    # 0.9 秒未満の間隔で 3 回以上続く数字の切り替え（年度送りなど）と、表の行は、小さな「ピ」の連なりにする
    vs = [e for e in events if e["kind"] == "value_in"]
    i = 0
    while i < len(vs):
        j = i
        while j + 1 < len(vs) and vs[j + 1]["t"] - vs[j]["t"] < 0.9:
            j += 1
        if j - i >= 2:
            for n_, e in enumerate(vs[i:j + 1]):
                e["kind"], e["n"] = "count_in", n_
        i = j + 1
    rows = [e for e in events if e["kind"] == "row_in"]
    n_ = 0
    for a_, e in enumerate(rows):
        n_ = n_ + 1 if a_ and e["t"] - rows[a_ - 1]["t"] < 0.6 else 0
        e["n"] = n_
    for a_, e in enumerate(rows):   # 前後 1 秒に他の行が無い行（定義の一覧など）は、数字が出るときと同じ音にする
        near = [abs(e["t"] - r["t"]) for b_, r in enumerate(rows) if b_ != a_]
        if not near or min(near) > 1.0:
            e["kind"] = "value_in"
    # 最初の場面の頭と、最後の行のあとにも 1 つずつ置く
    for e in events:
        if e["kind"] == "scene_in" and e["t"] < 0.2:
            e["t"] = 0.2
    last = max(ln["end"] for sc in tl["scenes"] for ln in sc["lines"])
    if tl["duration"] - last > 3:
        events = events + [{"t": round(last + 0.5, 2), "kind": "closing", "scene": tl["scenes"][-1]["id"]}]
    order = sorted(events, key=lambda e: (-RULE.get(e["kind"], (0,))[0], e["t"]))
    taken = {}
    kept = []
    for e in order:
        if e["kind"] not in RULE or not (0.2 <= e["t"] <= tl["duration"] - 0.3):
            continue
        _, grp, gap = RULE[e["kind"]]
        if any(abs(e["t"] - t0) < max(gap, g0) for t0, g0 in taken.get(grp, [])):
            continue
        taken.setdefault(grp, []).append((e["t"], gap))
        kept.append(e)
    kept.sort(key=lambda e: e["t"])
    cues, nth = [], {}
    for e in kept:
        k, t, tone = e["kind"], e["t"], e.get("tone")
        sc = scene_of.get(e.get("scene"), {})
        if tone is None and sc:
            tone = {"growth": "up", "decline": "down"}.get(mood_of(sc))
        i = nth.get(e.get("scene"), 0)
        up = tone != "down"
        pk = f"pikon_{'u' if up else 'd'}{i % (4 if up else 3)}"

        def put(name, dt=0.0, gain=1.0, dur=None):
            cues.append({"t": round(t + dt, 3), "type": name, "gain": gain, **({"dur": round(dur, 2)} if dur else {}), "for": k})
        if k == "rank1":
            put("riser", 0.0, 1.0); put("sparkle_up", 0.35)
        elif k == "rank_in":
            put(pk + "x2", -0.04, 1.25); nth[e.get("scene")] = i + 1
        elif k == "answer_in":
            put("chime", 0, 1.2); put("sparkle_up", 0.12)
        elif k == "question_in":
            put("fwon_q", -0.03)
        elif k == "end_card":
            put("fwon2", -0.03)
        elif k == "scene_in":
            put("open" if t < 1.0 else {"up": "fwon_up", "down": "fwon_down"}.get(tone, "fwon2"), -0.03)
        elif k == "descend":
            put("descent", -0.05)
        elif k == "ascend":
            put("whoosh", -0.05)
        elif k == "panel_in":
            put("fwon", -0.03)
        elif k in ("title_in", "value_in", "map_highlight"):
            put(pk, -0.04, 1.0 if k != "map_highlight" else 0.85); nth[e.get("scene")] = i + 1
        elif k == "landmark_in":
            put("sparkle_up" if up else "sparkle_down")
        elif k == "pillars":
            put("pillars", -0.03)
        elif k == "line_in":
            put("swish", -0.05)
        elif k == "marker_in":
            put("tick")
        elif k == "tag_in":
            put("pop")
        # ユーザー指示（2026-12-20）：1 個ずつ出るときに「ピッピッピッ…」と続けて鳴らさない。
        # 表の行・年度送りは、連なりの最初の 1 回だけ鳴らす。グラフが伸びる間の連続音は無し。
        elif k in ("row_in", "count_in"):
            if e.get("n", 0) == 0:
                put(pk, -0.04, 0.85); nth[e.get("scene")] = i + 1
        elif k == "closing":
            put("end", 0.0, 1.0)
    return cues


def build_sfx(tl, rng):
    p = OUT / "visual_events.json"
    if p.exists():
        events = json.loads(p.read_text(encoding="utf-8"))
        src = f"visual_events.json（{len(events)} 件）"
    else:
        events = fallback_events(tl)
        src = f"台本の時刻から推定（{len(events)} 件）"
    cues = cues_from_events(events, tl)
    (OUT / "cues_used.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1), encoding="utf-8")
    buf = Buf(tl["duration"])
    cache, count = {}, {}
    for c in cues:
        typ, key = c["type"], (c["type"], c.get("dur"))
        if key not in cache:
            cache[key] = make_sound(rng, typ, c.get("dur"))
        y, peak_db = cache[key]
        f = file_sound(typ, c.get("dur"))
        t = c["t"] - (f[2] if f is not None else (len(y) / SR if typ == "riser" else 0))
        buf.add(t, y.astype(np.float32), gain=db(peak_db) * c.get("gain", 1.0))
        base = next((b for b in ("blips", "pikon", "pip") if typ.startswith(b)), typ)
        count[base] = count.get(base, 0) + 1
    print(f"効果音 {len(cues)} 個（{src}）: {count}")
    dry = buf.a[: int(round(tl['duration'] * SR))]
    # 残響（幻想的な余韻）
    nir = int(2.2 * SR)
    tt = np.arange(nir) / SR
    ir = rng.standard_normal((nir, 2)).astype(np.float32) * np.exp(-tt / 0.48)[:, None]
    ir[: int(0.012 * SR)] = 0
    ir = signal.sosfilt(signal.butter(2, [500, 7500], "bp", fs=SR, output="sos"), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(axis=0)).max()
    rev = np.stack([signal.oaconvolve(dry[:, c], ir[:, c])[: len(dry)] for c in (0, 1)], axis=1)
    return (dry + 0.10 * rev).astype(np.float32)   # ファイルの音はそれぞれ響きを持つので、残響は薄く


# ---- ミックス ----
def read_wav(path):
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == SR and w.getsampwidth() == 2
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return a.reshape(-1, w.getnchannels())


def write_wav(path, a):
    path.parent.mkdir(parents=True, exist_ok=True)
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    pk = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    return i, pk


def db(x):
    return 10 ** (x / 20)


def compress(x, thr_db=-22.0, ratio=2.2):
    """声をならす（大きい所だけ少し抑える）"""
    env = np.sqrt(uniform_filter1d(x.astype(np.float64) ** 2, int(0.03 * SR)) + 1e-12)
    lev = 20 * np.log10(env + 1e-9)
    over = np.maximum(lev - thr_db, 0)
    gr = -over * (1 - 1 / ratio)
    gr = uniform_filter1d(gr, int(0.06 * SR))
    return (x * 10 ** (gr / 20)).astype(np.float32)


def limit(a, ceil_db=-1.2):
    """先読みつきのリミッター（歪ませずに頭を抑える）"""
    c = db(ceil_db)
    peak = np.abs(a).max(axis=1)
    need = np.minimum(1.0, c / np.maximum(peak, 1e-9))
    w = int(0.005 * SR)
    g = minimum_filter1d(need, 2 * w + 1)
    g = uniform_filter1d(g, w)
    return (a * g[:, None]).astype(np.float32)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(20261220)
    n = int(round(tl["duration"] * SR))
    voice = read_wav(OUT / "narration.wav")[:, 0]
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    stems = OUT / "stems"
    stems.mkdir(parents=True, exist_ok=True)

    # 第 5 版：BGM は依頼主が後から付けるので入れない（声＋効果音だけ）
    print("効果音を合成中…")
    sfx = build_sfx(tl, rng)

    # 声：ならしてから -16.5 LUFS（モノ計測。ステレオでは約 -13.5）へ。第 3・4 版と同じ高さ
    v = compress(voice)
    write_wav(stems / "voice_tmp.wav", v[:, None])
    v_i, _ = lufs(stems / "voice_tmp.wav")
    v = v * db(-16.5 - v_i)
    (stems / "voice_tmp.wav").unlink()

    # 声がある間は効果音を少しだけ下げる
    env = uniform_filter1d(np.abs(v).astype(np.float64), int(0.05 * SR))
    act = (env > db(-40)).astype(np.float64)
    act = uniform_filter1d(maximum_filter1d(act, int(0.25 * SR)), int(0.15 * SR))
    sduck = db(-2.5 * act)[:, None]
    edge = fade(n, 0.05, 1.5)[:, None]
    sfx_m = sfx * sduck * edge
    vs = limit(np.stack([v, v], axis=1))
    mix = limit(vs + sfx_m)
    write_wav(OUT / "mix.wav", mix)
    write_wav(stems / "sfx.wav", limit(sfx_m))
    write_wav(stems / "voice.wav", vs)
    for name in ("mix.wav", "stems/voice.wav", "stems/sfx.wav"):
        i, pk = lufs(OUT / name)
        print(f"{name:16} {i:6.1f} LUFS  ピーク {pk:5.1f} dBFS")
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(OUT / "mix.wav"), "-af", "silencedetect=noise=-50dB:d=0.5", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
    d = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r.stderr)]
    print(f"0.5 秒以上の無音（-50dB 未満）: {len(d)} か所・合計 {sum(d):.1f} 秒・最長 {max(d, default=0):.1f} 秒（BGM を後で付ける前提）")


if __name__ == "__main__":
    main()
