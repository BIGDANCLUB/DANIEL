"""子どもの泣き声を作り込む。録音（平らな「うわーん」）を WORLD で分解し、
高さの波・ふるえ・声の裏返り・しゃくり上げ・息つぎを付けて組み直す。→ lines/08,18,24_child.wav と cry/bed.wav"""
import subprocess, wave, sys, glob
import numpy as np, pyworld as pw
R = 24000; HOP = 5.0; rng = np.random.default_rng(24)
def load(f): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
def save(f, x, pk=.8):
    x = x / np.abs(x).max() * pk
    with wave.open(f, "wb") as w: w.setparams((1, 2, R, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
U = []                                      # 元の声の「ひと泣き」ごとの部品
for f in sys.argv[1:] or ["lines/raw/c1_0.wav", "lines/raw/c1_1.wav", "lines/raw/c2_0.wav"]:
    x = load(f); f0, t = pw.harvest(x, R, 200, 900, HOP); sp = pw.cheaptrick(x, f0, t, R); ap = pw.d4c(x, f0, t, R); e = np.sqrt(sp.sum(1)); on = (f0 > 0) & (e > .08 * np.percentile(e, 95)); i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j:j + 8].any(): j += 1
            if j - i > 70: U.append((sp[i:j], ap[i:j], e[i:j]))
            i = j
        i += 1
print("部品", len(U), [round(len(u[0]) * HOP / 1000, 2) for u in U])
def curve(keys, n): k = np.array(keys, float); s = np.linspace(0, 1, n); y = np.interp(s, k[:, 0], k[:, 1]); w = max(3, n // 14) | 1; h = np.hanning(w + 2)[1:-1]; return np.convolve(np.pad(y, w // 2, "edge"), h / h.sum(), "valid")
def cry(sec, kind, power=1.):
    n = int(sec * 1000 / HOP); sp, ap, e = U[rng.integers(len(U))]; a = rng.uniform(0, .25); idx = np.interp(np.linspace(0, 1, n) ** rng.uniform(.8, 1.15), [0, 1], [a * len(sp), len(sp) - 1]); k = idx.astype(int)
    S, A = sp[k].copy(), ap[k].copy(); S /= (S.sum(1, keepdims=True) + 1e-12); s = np.linspace(0, 1, n); T = np.arange(n) * HOP / 1000; b = rng.uniform(.93, 1.08)
    if kind == "wail":   P = [(0, 390), (.12, 560), (.30, 735), (.48, 690), (.66, 610), (.85, 470), (1, 350)]; G = [(0, .25), (.08, .8), (.3, 1), (.6, .85), (.85, .5), (1, .05)]
    elif kind == "rise": P = [(0, 420), (.25, 500), (.55, 640), (.78, 800), (.92, 640), (1, 430)]; G = [(0, .2), (.15, .6), (.6, .9), (.8, 1), (1, .05)]
    elif kind == "two":  P = [(0, 430), (.16, 700), (.40, 500), (.50, 470), (.66, 760), (.85, 540), (1, 380)]; G = [(0, .3), (.15, 1), (.42, .45), (.5, .4), (.65, 1), (1, .05)]
    else:                P = [(0, 600), (.5, 520), (1, 400)]; G = [(0, .7), (.5, .8), (1, .3)]
    p = curve(P, n) * b; g = curve(G, n)
    trem = np.sin(2 * np.pi * np.cumsum(rng.uniform(5.2, 6.8) + .8 * np.sin(T * 5)) * HOP / 1000); dep = (.25 + .9 * s) * rng.uniform(.8, 1.3)
    j = np.convolve(rng.normal(size=n + 6), np.ones(7) / 2.6, "valid"); p = p * 2 ** ((trem * dep + .22 * j) / 12); g = g * (1 - .22 * s * (1 - trem) / 2)
    if kind == "sob": g = g * np.clip(.5 + .75 * np.sin(2 * np.pi * 5.3 * T + .3), 0, 1) ** .7; p = p * 2 ** (1.6 * np.sin(2 * np.pi * 5.3 * T) / 12)
    if kind != "sob" and rng.random() < .55:   # 声がひっくり返る
        c = rng.uniform(.18, .62); w = rng.uniform(.03, .06); z = np.abs(s - c) < w; p[z] *= 1.42; A[z] = np.clip(A[z] * 1.5 + .12, 0, 1)
    A = np.clip(A + (.06 + .22 * (1 - g))[:, None] * np.linspace(.2, 1, A.shape[1]), 0, 1)
    if power > 1: S = S * np.linspace(1, 1.9, S.shape[1])   # 大声は高い響きを強める
    y = pw.synthesize(p.astype(np.float64), np.ascontiguousarray(S), np.ascontiguousarray(A), R, HOP); m = np.sqrt(np.convolve(y * y, np.hanning(481) / 240, "same")) + 1e-5; y = y / m
    return y * np.interp(np.arange(len(y)), np.arange(n) * R * HOP / 1000, g) * power * .2
def breath(sec):                            # ひっ、と息を吸う
    n = int(sec * R); u = np.linspace(0, 1, n); z = np.fft.rfft(rng.normal(size=n)); f = np.fft.rfftfreq(n, 1 / R); c = rng.uniform(1700, 2300)
    z *= np.exp(-((f - c) / 520) ** 2) + .55 * np.exp(-((f - 2.1 * c) / 900) ** 2); y = np.fft.irfft(z, n); y /= np.sqrt((y * y).mean()); return y * np.sin(np.pi * u ** .7) ** 1.5 * .030
def join(L):
    o = np.zeros(int(sum(len(x) for x in L) + R)); a = 0
    for x in L: o[a:a + len(x)] += x; a += len(x) - int(.012 * R)
    return o[:a]
sil = lambda s: np.zeros(int(s * R))
save("lines/08_child.wav", join([cry(.42, "sob", 1.1), cry(1.18, "wail", 1.5)])[:int(1.55 * R)], .85)
save("lines/18_child.wav", join([cry(.78, "wail", 1.4), breath(.13), cry(.78, "rise", 1.5)]), .85)
save("lines/24_child.wav", join([cry(.95, "rise", 1.6), cry(.75, "two", 1.5)]), .88)
L, tot = [], 0
while tot < 50:
    r = rng.random(); seq = [cry(rng.uniform(.95, 1.5), "wail")] if r < .36 else [cry(rng.uniform(.9, 1.35), "rise")] if r < .58 else [cry(rng.uniform(1.2, 1.7), "two")] if r < .80 else [cry(rng.uniform(.55, .9), "sob", .8)]
    seq += [sil(rng.uniform(.01, .05)), breath(rng.uniform(.13, .24)), sil(rng.uniform(0, .03))]
    if rng.random() < .3: seq += [cry(.38, "sob", .7), breath(.12)]
    L += seq; tot += sum(len(x) for x in seq) / R
save("cry/bed.wav", join(L)); print("bed", round(tot, 1))
