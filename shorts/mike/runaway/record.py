"""One batched reading in the series voice, then a whole-take transcription check."""
from script import *
import voice, pocketsphinx


EXTRA = {"mower": "M OW ER", "beekeeper's": "B IY K IY P ER Z", "tweezers": "T W IY Z ER Z", "stingers": "S T IH NG ER Z", "swats": "S W AA T S", "swat": "S W AA T"}


class Decoder(pocketsphinx.Decoder):
    """The stock dictionary lacks a few words from this script."""

    def __init__(self, **k):
        super().__init__(**{**dict(beam=1e-80, pbeam=1e-80, wbeam=1e-60), **k})

    def set_align_text(self, text):
        for w, ph in EXTRA.items():
            if not self.lookup_word(w):
                self.add_word(w, ph)
        super().set_align_text(text)


pocketsphinx.Decoder = Decoder

if __name__ == "__main__":
    p = voice.record("Charon", "Charon", LINES)
    voice.check(p, " ".join(LINES))
    marks = voice.align(voice.samples(voice.read(p)), words(" ".join(LINES)))
    (W / "speech/marks.json").write_text(json.dumps(marks))
    print("aligned", len(marks))
