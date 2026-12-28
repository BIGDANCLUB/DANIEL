"""Cut the single take at paragraph ends, tighten long breaths, write voice.wav and timing.json."""
from script import *
import voice, numpy as np

R = voice.R
marks = json.loads((W / "speech/marks.json").read_text())
x = voice.samples(voice.read(W / "speech/Charon.wav"))
SLOW = 0.91  # the take came out at 245 words a minute
x = voice.filter_audio(x, f"highpass=f=70,atempo={SLOW}")
marks = [[w, a / SLOW, b / SLOW] for w, a, b in marks]
out, rows, t, i = [], [], 0.0, 0
for p, line in enumerate(LINES):
    ws = words(line)
    m = [[w, s / 100, e / 100] for w, s, e in marks[i : i + len(ws)]]
    assert [w for w, *_ in m] == ws
    before = marks[i - 1][2] / 100 if i else 0
    after = marks[i + len(ws)][1] / 100 if i + len(ws) < len(marks) else len(x) / R
    a = max(m[0][1] - 0.05, (before + m[0][1]) / 2)
    b = min(m[-1][2] + 0.12, (after + m[-1][2]) / 2)
    y = x[round(a * R) : round(b * R)].copy()
    m = [[w, s - a, e - a] for w, s, e in m]
    for j in range(len(m) - 1, 0, -1):
        s, e = m[j - 1][2], m[j][1]
        if e - s > 0.4:
            cut = e - s - 0.3
            y = np.r_[y[: round((s + 0.15) * R)], y[round((s + 0.15 + cut) * R) :]]
            for k in m[j:]:
                k[1] -= cut
                k[2] -= cut
    n = round(0.006 * R)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    rows.append(dict(p=p + 1, words=[[w, round(t + s, 4), round(t + e, 4)] for w, s, e in m]))
    out += [y, np.zeros(round(GAPS[p] * R))]
    t += (len(y) + round(GAPS[p] * R)) / R
    i += len(ws)
v = np.concatenate(out)
v *= 0.9 / abs(v).max()
voice.api._write(str(W / "voice.wav"), voice.pcm(v), R)
TIMING.write_text(json.dumps(dict(mode="recorded", duration=round(t, 4), paragraphs=rows), indent=1) + "\n")
