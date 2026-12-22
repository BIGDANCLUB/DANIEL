# -*- coding: utf-8 -*-
"""ユーザーの BGM（mp3）を、声＋効果音（out/mix.wav）の下に控えめに敷く。
出力: out/mix_bgm.wav（本番用）, out/stems/bgm.wav（BGM だけ）
映像は作り直さない。tools/render.py は mix_bgm.wav があればそれを使う。

使い方: python tools/bgm_mix.py            （既定の音量）
        python tools/bgm_mix.py --lufs -34  （BGM の大きさを変える）
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import audio_mix as am

ROOT = am.ROOT
OUT = ROOT / "out"
SR = am.SR
BGM_DIR = Path(os.environ.get("TOKAIDO_BGM_DIR", "bgm"))

# (ファイル, 始まる秒, 終わる秒 or None＝曲の最後まで)。東海道線（1152.8 秒）用。1 作目と同じ 3 曲を使い、曲を途中でループさせない。
#   0.0    冒頭〜第1部 … 西に浸る（最後まで。約 388 秒＝小田原の場面の頭で曲が終わる）
#   389.3  第1部の残り〜第2部の前半 … 星降る夜のホットココア（最後まで。約 325 秒）
#   716.5  第2部の後半 … 西に浸る（2 回目。ランキングの入りでフェードアウト）
#   1004.9 ランキングの発表（R-3 のあと）〜結び … Purple（動画の終わりと同時にフェードアウト）
PLAN = [
    ("西に浸る.mp3", 0.0, None),
    ("星降る夜のホットココア.mp3", 389.3, None),
    ("西に浸る.mp3", 716.5, 1002.6),
    ("著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3", 1004.9, None),
]
FADE_IN = 0.4      # 曲の頭
FADE_CUT = 4.0     # 途中で切る曲の終わり
FADE_END = 1.5     # 動画の終わり


def decode(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                       capture_output=True)
    if r.returncode:
        sys.exit(f"読み込めません: {path}\n{r.stderr.decode(errors='ignore')[:300]}")
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).copy()


def trim(a, thr_db=-50.0):
    """頭と終わりの無音を落とす"""
    env = np.abs(a).max(axis=1)
    idx = np.nonzero(env > am.db(thr_db))[0]
    return a[idx[0]: idx[-1] + 1]


def loudness(a):
    tmp = OUT / "_bgm_tmp.wav"
    am.write_wav(tmp, a * min(1.0, 0.98 / max(np.abs(a).max(), 1e-9)))
    i, _ = am.lufs(tmp)
    tmp.unlink()
    return i - 20 * np.log10(min(1.0, 0.98 / max(np.abs(a).max(), 1e-9)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lufs", type=float, default=-31.0, help="BGM の大きさ（声は -13.5 LUFS）")
    ap.add_argument("--out", default="mix_bgm.wav")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    base = am.read_wav(OUT / "mix.wav")
    if base.shape[1] == 1:
        base = np.repeat(base, 2, axis=1)
    n = len(base)
    bed = np.zeros((n, 2), np.float32)
    for fn, t0, t1 in PLAN:
        x = trim(decode(BGM_DIR / fn))
        lu = loudness(x)
        x = x * am.db(a.lufs - lu)           # 曲ごとの大きさをそろえる
        i0 = int(round(t0 * SR))
        cut = t1 is not None and (t1 - t0) < len(x) / SR
        i1 = min(n, i0 + len(x)) if not cut else min(n, int(round((t1 + FADE_CUT * 0.5) * SR)))
        seg = x[: i1 - i0].copy()
        f = int(FADE_IN * SR)
        seg[:f] *= np.linspace(0, 1, f)[:, None] ** 2
        if cut:
            f = int(FADE_CUT * SR)
            seg[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
        if i1 >= n:                              # 動画の終わりにかかる曲
            f = int(FADE_END * SR)
            seg[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
        bed[i0:i1] += seg
        print(f"{fn[:24]:26} {t0:6.1f} → {i1 / SR:6.1f} 秒  （曲 {len(x) / SR:5.1f} 秒・元 {lu:5.1f} LUFS・{'途中で切る' if cut else '最後まで'}）")

    mix = am.limit(base + bed, -1.0)
    am.write_wav(OUT / a.out, mix)
    am.write_wav(OUT / "stems" / "bgm.wav", bed)
    for name, p in ((a.out, OUT / a.out), ("stems/bgm.wav", OUT / "stems" / "bgm.wav"), ("mix.wav（BGMなし）", OUT / "mix.wav")):
        i, pk = am.lufs(p)
        print(f"{name:22} {i:6.1f} LUFS  ピーク {pk:5.1f} dBFS")
    # BGM が鳴っていない区間（曲と曲の間など）
    env = np.abs(bed).max(axis=1) > am.db(-60)
    gaps, start = [], None
    for k in range(0, n, SR // 10):
        on = env[k: k + SR // 10].any()
        if not on and start is None:
            start = k
        if on and start is not None:
            if (k - start) / SR >= 0.5:
                gaps.append((round(start / SR, 1), round(k / SR, 1)))
            start = None
    if start is not None and (n - start) / SR >= 0.5:
        gaps.append((round(start / SR, 1), round(n / SR, 1)))
    print("BGM が鳴っていない区間:", gaps)


main()
