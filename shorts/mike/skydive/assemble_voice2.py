"""Version 2: the first take keeps its timing shot by shot, new lines go in between.

Every old line moves by a whole number of frames, so finished cuts stay valid."""
from pathlib import Path
(Path(__file__).parent / "timing.json").unlink(missing_ok=True)
from script import *
import voice, numpy as np, math

R, FPS = voice.R, 24
old = json.loads((HERE / "timing_v1.json").read_text())
vo = voice.samples(voice.read(W / "voice_v1.wav"))
wo = [w for r in old["paragraphs"] for w in r["words"]]
vn = voice.filter_audio(voice.samples(voice.read(W / "speech/Charon_v2.wav")), "highpass=f=70")
wn = [[w, s / 100, e / 100] for w, s, e in json.loads((W / "speech/marks_v2.json").read_text())]
NEW = {6, 9, 12, 14, 16, 18}


def level(x):
    k = R // 50
    e = np.sqrt((x[: len(x) // k * k].reshape(-1, k) ** 2).mean(1))
    return np.sqrt((e[e > 0.25 * e.max()] ** 2).mean())


vn = vn * level(vo) / level(vn)
AFTER = {1: 0.95, 6: 1.45}  # the two impacts need room
out, rows, i, j = np.zeros(R * 120), [], 0, 0
end = shift = 0.0
prev_old = None
for p, line in enumerate(LINES, 1):
    ws = words(line)
    if p in NEW:
        m, x = wn[j : j + len(ws)], vn
        a, b = (wn[j - 1][2] if j else 0), (wn[j + len(ws)][1] if j + len(ws) < len(wn) else len(vn) / R)
        j += len(ws)
    else:
        i = next(k for k in range(len(wo)) if [w for w, *_ in wo[k : k + len(ws)]] == ws)
        m, x = wo[i : i + len(ws)], vo
        a, b = (wo[i - 1][2] if i else 0), (wo[i + len(ws)][1] if i + len(ws) < len(wo) else len(vo) / R)
        i += len(ws)
        gap = 0.3
    assert [w for w, *_ in m] == ws, (p, ws, m)
    a, b = max(m[0][1] - 0.05, (a + m[0][1]) / 2), min(m[-1][2] + 0.12, (b + m[-1][2]) / 2)
    y = x[round(a * R) : round(b * R)].copy()
    q = [[w, s - a, e - a] for w, s, e in m]
    if p in NEW:
        for k in range(len(q) - 1, 0, -1):
            s, e = q[k - 1][2], q[k][1]
            if e - s > 0.34:
                keep = 0.28
                y = np.r_[y[: round((s + keep / 2) * R)], y[round((e - keep / 2) * R) :]]
                for z in q[k:]:
                    z[1] -= e - s - keep
                    z[2] -= e - s - keep
        # The new line starts where the old next word did, so the shot before it keeps its length.
        start = end + 0.28 if p == 14 else wo[i][1] + shift
    else:
        # First word lands where version 1 had it, plus whole frames.
        want = end + AFTER.get(p - 1, gap) if p > 1 else 0
        if prev_old == p - 1 and p - 1 not in AFTER:
            want = m[0][1] + shift
        shift = math.ceil((want - m[0][1]) * FPS - 1e-3) / FPS if p > 1 else 0
        start = m[0][1] + shift
        prev_old = p
    n = round(0.008 * R)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    o = round((start - q[0][1]) * R)
    if o < 0:
        y, o = y[-o:], 0
    out[o : o + len(y)] += y
    d = start - q[0][1]
    rows.append(dict(p=p, words=[[w, round(s + d, 6), round(e + d, 6)] for w, s, e in q]))
    end = q[-1][2] + d
total = old["duration"] + shift
v = out[: round(total * R)]
v *= 0.9 / abs(v).max()
voice.api._write(str(W / "voice.wav"), voice.pcm(v), R)
TIMING.write_text(json.dumps(dict(mode="recorded", duration=round(total, 6), paragraphs=rows), indent=1) + "\n")
print("duration", total, "shift", shift)
for r in rows:
    print(r["p"], round(r["words"][0][1], 2), round(r["words"][-1][2], 2))
