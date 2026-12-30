"""Swap paragraph 2 into the finished voice. Everything after it moves by a whole number of frames."""
from script import *
import voice, numpy as np

R = voice.R
SHIFT = 19 / 24
A, B = 3.55, 12.28  # the new paragraph inside its take
v1 = W / "voice_v1.wav"
if not v1.exists():
    (W / "voice.wav").rename(v1)
old = voice.samples(voice.read(v1))
T1 = json.loads((HERE / "timing_v1.json").read_text())
P = T1["paragraphs"]
end1, start2, end2, start3 = P[0]["words"][-1][2], P[1]["words"][0][1], P[1]["words"][-1][2], P[2]["words"][0][1]
x = voice.samples(voice.read(W / "speech/para2.wav"))
x = voice.filter_audio(x, "highpass=f=70")[round(A * R) : round(B * R)].copy()
loud = lambda y: np.sqrt(np.mean(y[abs(y) > 0.02] ** 2))
x *= loud(old[round(start2 * R) : round(end2 * R)]) / loud(x)
n = round(0.006 * R)
x[:n] *= np.linspace(0, 1, n)
x[-n:] *= np.linspace(1, 0, n)
cut = round((start3 - 0.08) * R)
head = old[: round((end1 + 0.13) * R)]
new = np.zeros(cut + round(SHIFT * R) + len(old) - cut)
new[: len(head)] = head
a = round((start2 - 0.02) * R)
new[a : a + len(x)] += x
new[cut + round(SHIFT * R) :] += old[cut:]
new *= min(1, 0.95 / abs(new).max())
voice.api._write(str(W / "voice.wav"), voice.pcm(new), R)
marks = json.loads((W / "speech/para2.json").read_text())
at = lambda c: round(max(start2, c / 100 - A + start2 - 0.02), 4)
P[1]["words"] = [[w, at(s), at(e)] for w, s, e in marks]
for p in P[2:]:
    p["words"] = [[w, s + SHIFT, e + SHIFT] for w, s, e in p["words"]]
T1["duration"] += SHIFT
TIMING.write_text(json.dumps(T1, indent=1) + "\n")
L = (HERE / "transcript_v1.txt").read_text().splitlines()
import record2
L[1] = record2.NEW
(HERE / "transcript.txt").write_text("\n".join(L) + "\n")
print("paragraph 2:", start2, "to", round(start2 - 0.02 + len(x) / R, 2), "then", round(start3 + SHIFT, 2), "end", T1["duration"], "peak", round(abs(new).max(), 2))
