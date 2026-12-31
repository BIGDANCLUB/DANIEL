"""Version 2: a sharper second paragraph, read between its neighbours so the tone matches."""
from script import *
import record, voice

OLD = (HERE / "transcript_v1.txt").read_text().splitlines()
NEW = "On most cars, every pump makes your brakes weaker. The power assist runs on engine vacuum. Floor it, and that vacuum disappears. Pump it, and you burn what's left, until the pedal feels like a brick."
CTX = [OLD[0], NEW, OLD[2]]
# Sentences of the new paragraph and the pauses around them, in seconds of the take.
PARTS = [(3.45, 5.80), (5.80, 7.85), (7.85, 9.75), (9.75, 12.45)]

if __name__ == "__main__":
    p = voice.record("para2", "Charon", CTX)
    voice.check(p, " ".join(CTX))
    x = voice.samples(voice.read(p))
    marks = []
    for s, (a, b) in zip(re.split(r"(?<=\.) ", NEW), PARTS, strict=True):
        m = voice.align(x[int(a * voice.R) : int(b * voice.R)], words(s))
        marks += [[w, round(i + a * 100), round(j + a * 100)] for w, i, j in m]
    (W / "speech/para2.json").write_text(json.dumps(marks))
    print("aligned", [(w, s / 100, e / 100) for w, s, e in marks])
