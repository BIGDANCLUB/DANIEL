"""The added lines of the second version: one batched reading, one transcription, word times."""
from record import *

NEW = (HERE / "new_lines.txt").read_text().splitlines()
if __name__ == "__main__":
    p = voice.record("Charon_v2", "Charon", NEW)
    voice.check(p, " ".join(NEW))
    marks = voice.align(voice.samples(voice.read(p)), words(" ".join(NEW)))
    (W / "speech/marks_v2.json").write_text(json.dumps(marks))
    print("aligned", len(marks), [(a[0], b[0], (b[1] - a[2]) / 100) for a, b in zip(marks, marks[1:]) if b[1] - a[2] > 12])
