"""One batched reading in the series voice, then a whole-take transcription check."""
from script import *
import voice

if __name__ == "__main__":
    p = voice.record("Charon", "Charon", LINES)
    voice.check(p, " ".join(LINES))
    marks = voice.align(voice.samples(voice.read(p)), words(" ".join(LINES)))
    (W / "speech/marks.json").write_text(json.dumps(marks))
    print("aligned", len(marks))
