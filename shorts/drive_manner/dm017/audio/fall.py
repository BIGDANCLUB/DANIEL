"""語尾だけ上がった録音の、最後の音の高さを下げる。 fall.py 元 先 秒（語尾の長さ） 半音（終わりの下げ幅）"""
import sys, wave, numpy as np, pyworld as pw
from polish import load, R
x = load(sys.argv[1]).astype(float); sec, st = float(sys.argv[3]), float(sys.argv[4]); f, t = pw.harvest(x, R, 90, 950, 5.); f = pw.stonemask(x, f, t, R); S = pw.cheaptrick(x, f, t, R); A = pw.d4c(x, f, t, R)
v = np.flatnonzero(f > 0); print('前', [int(q) for q in f[v][::8]]); e = v[-1]; a = e - int(sec / .005); base = np.median(f[a - 24:a][f[a - 24:a] > 0]); g = f.copy()
for i in range(a, len(f)):
    if f[i] > 0: g[i] = min(f[i], base * 2 ** (-st / 12 * min(1, (i - a) / (e - a))))
print('後', [int(q) for q in g[v][::8]]); y = pw.synthesize(g, S, A, R, 5.)[:len(x)]; b = int(max(0, a - 4) * .005 * R); k = 480; o = x.copy(); w = np.clip((np.arange(len(x)) - b) / k, 0, 1); o = x * (1 - w) + y * w
with wave.open(sys.argv[2], 'wb') as q: q.setparams((1, 2, R, 0, 'NONE', '')); q.writeframes((np.clip(o, -1, 1) * 32767).astype('<i2').tobytes())
