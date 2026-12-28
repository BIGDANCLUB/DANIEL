"""選んだ録音を本番の声にする。間をつめる → 高さの上げ下げを広げる（WORLD）→ 速さをそろえる → lines/ へ。
PICK: 番号 = (録音, 高さの幅の倍率, 高さ全体の半音, 目標の秒数)。 polish.py で全部。"""
import json, subprocess, wave, os, sys
import numpy as np, pyworld as pw
R = 24000
def load(f): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
def tight(x, keep=.16, least=18):   # 0.12秒より長い無音を keep 秒に
    h = 240; n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6); q = e < e.max() - 34; on = np.flatnonzero(~q); a, b = on[0], on[-1] + 1; o = []; i = a
    while i < b:
        j = i
        while j < b and q[j] == q[i]: j += 1
        s = x[i * h:j * h].copy()
        if q[i] and j - i > least: k = int(keep * R); s = np.concatenate([s[:k // 2], s[-(k - k // 2):]])
        o.append(s); i = j
    return np.concatenate(o)
def lively(x, w, up, thick=1.):     # 高さの上げ下げを w 倍に広げ、強弱も少し広げる
    if w == 1 and up == 0 and thick == 1: return x
    f, t = pw.harvest(x, R, 90, 950, 5.); f = pw.stonemask(x, f, t, R); S = pw.cheaptrick(x, f, t, R); A = pw.d4c(x, f, t, R); v = f > 0; L = np.log2(f[v]); m = np.median(L); d = L - m
    d = np.clip(d * w, -1.1, 1.1); g = f.copy(); g[v] = 2 ** (m + d + up / 12); 
    if thick != 1:   # 声道を長くしたように、響き全体を低く（太い声）
        k = np.arange(S.shape[1]); S = np.array([np.exp(np.interp(k / thick, k, np.log(r + 1e-16))) for r in S]); A = np.array([np.interp(k / thick, k, r) for r in A])
    y = pw.synthesize(g, np.ascontiguousarray(S), np.ascontiguousarray(A), R, 5.)[:len(x)]; return y * np.sqrt((x * x).mean() / ((y * y).mean() + 1e-12))
def deep(x, st):          # 録音をゆっくり回した時のように、高さも響きもいっしょに低くする（加工っぽさが出にくい）
    n = int(len(x) * 2 ** (-st / 12)); return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
def pace(x, sec):
    if sec <= 0: return x
    r = len(x) / R / sec
    if .98 <= r <= 1.02: return x
    if r < .98: sec = -1
    r = min(r, 1.30 if sec in (2.1, 1.8) else 1.22); p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(R), "-ac", "1", "-i", "-", "-af", f"atempo={r:.4f}", "-f", "f32le", "-"], input=x.astype("<f4").tobytes(), capture_output=True, check=True).stdout; return np.frombuffer(p, "<f4").astype(float)
def run(n, src, w, up, sec, out, thick=1., st=0.):
    if src.endswith('_ry.wav'):      # 青山龍星（VOICEVOX）は、速さも間も合成の時に決めてあるので、そのまま使う
        x = load(src); x = x / np.abs(x).max() * .86
        with wave.open(out, 'wb') as o: o.setparams((1, 2, R, 0, 'NONE', '')); o.writeframes((x * 32767).astype('<i2').tobytes())
        return len(x) / R
    x = pace(deep(tight(lively(load(src), w, up, thick), *((.09 if '/21_' in src else .035, 6) if 'kaisetsu' in src else ())), st), sec); x = x / np.abs(x).max() * .86
    with wave.open(out, "wb") as o: o.setparams((1, 2, R, 0, "NONE", "")); o.writeframes((x * 32767).astype("<i2").tobytes())
    return len(x) / R
if __name__ == "__main__":
    P = json.load(open("pick.json")); tot = 0; J = json.load(open("lines.json"))
    for l in J:
        n = l["n"].lstrip("0")
        if n in P: src, w, up, sec, *th = P[n]; l["sec"] = round(run(n, f"takes/{src}.wav", w, up, sec, l["file"], *th), 3); l["take"] = src
        elif l["who"] == "child": l["sec"] = round(len(load(l["file"])) / R, 3)
        tot += l["sec"]
    json.dump(J, open("lines.json", "w"), ensure_ascii=False, indent=1); print("合計", round(tot, 2))
