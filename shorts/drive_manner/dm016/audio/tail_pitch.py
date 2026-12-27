"""語尾の高さ（半音）と、Gemini の聞き取りをならべる。 tail_pitch.py takes/*.wav"""
import sys, re, subprocess, numpy as np, parselmouth
from concurrent.futures import ThreadPoolExecutor
S = "/tmp/claude-0/s/472038201879/scratchpad/judge9.py"
Q = "水無瀬（女子大生）が、時計を見てあせるセリフです。①聞こえたとおりのひらがな ②語尾は「上がる／平ら／下がる」のどれか ③あせりが伝わるか10点 ④発音とイントネーションの自然さ10点。厳しく。1行で「かな|語尾|あせり|自然さ|気になる点」の形だけで答えて。"
def m(f):
    s = parselmouth.Sound(f); p = s.to_pitch(.005, 120, 700); F = p.selected_array["frequency"]; t = p.xs(); v = F > 0; F, t = F[v], t[v]; e = t[-1]; st = 12 * np.log2(F / np.median(F))
    a = np.median(st[(t > e - .10)]); b = np.median(st[(t > e - .38) & (t < e - .20)]); r = np.percentile(st, 95) - np.percentile(st, 5)
    j = subprocess.run(["python3", S, f, Q], capture_output=True, text=True).stdout.strip().split("\n")[-1]
    return f.split("_")[-1][:-4], round(s.duration, 2), "語尾", round(a - b, 1), "最後", round(a, 1), "幅", round(r, 1), j[:150]
with ThreadPoolExecutor(8) as ex:
    for r in sorted(ex.map(m, sys.argv[1:]), key=lambda r: r[3]): print(*r)
