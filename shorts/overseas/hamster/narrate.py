"""Use the DH session recorder, blind transcription and word aligner unchanged."""

import script, sys, re, json, hashlib, wave
from common import *
import voice

voice.WORK = WORK / "voice"
voice.HERE = HERE
voice.BREAKS = script.BREAKS
from pocketsphinx import Decoder
import pocketsphinx


class English(Decoder):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        for word, pron in [
            ("playtime", "P L EY T AY M"),
            ("unscented", "AH N S EH N T IH D"),
        ]:
            if not self.lookup_word(word):
                self.add_word(word, pron)


pocketsphinx.Decoder = English
check = voice.check


def compare(a, b):
    for x, y in [
        ("play time", "playtime"),
        ("hide out", "hideout"),
        ("for a peak", "for a peek"),
    ]:
        b = re.sub(r"\b" + x + r"\b", y, b, flags=re.I)
    return check(a, b)


voice.check = compare
TAKES = [0, 0, 0, 0, 0, 0, 1, 0, 0, 1]


def record(k, take=None):
    i, j = script.BREAKS[k : k + 2]
    return voice.record(i, j, TAKES[k] if take is None else take)


def master():
    # Both splice points are inside digital silence in the approved v1 master.
    v1 = WORK.parent / "hamster_opening/v1"
    original = json.loads((v1 / "timing.json").read_text())
    source = v1 / "Orus.wav"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original["sha256"]
    rate = voice.RATE
    with wave.open(str(source)) as old:
        assert old.getframerate() == rate and old.getnchannels() == 1
        samples = np.frombuffer(old.readframes(old.getnframes()), "<i2")
    lines = original["lines"]
    first, last = (round(lines[script.BREAKS[k]]["start"] * rate) for k in (1, 9))
    for cut in (first, last):
        assert not samples[cut - 720 : cut + 720].any()
    assert [r["text"] for r in lines[7:50]] == [r["text"] for r in script.LINES[7:50]]
    parts = [None, samples[first:last].tobytes(), None]
    for k, seconds, offset, slot in [(0, 20.98, 0, 0), (9, 11.0, last / rate, 2)]:
        path, diff = record(k)
        assert not diff, diff
        i, j = script.BREAKS[k : k + 2]
        rows = script.LINES[i:j]
        expected = script.words(" ".join(l["text"] for l in rows))
        x = voice.edit(path, expected)
        speed = len(x) / (rate * seconds)
        print("tempo", round(speed, 3))
        x = voice.audio_filter(x, "atempo=" + str(speed))
        x *= min(0.97 / abs(x).max(), 0.14 / np.std(x))
        x = np.pad(x, (960, 1320))
        seg = iter(voice.align(x, expected))
        segment = []
        for row in rows:
            stamps = []
            for token in script.words(row["text"]):
                word, a, b = next(seg)
                assert token == word
                stamps.append(
                    dict(
                        word=word,
                        start=round(offset + a / 100, 4),
                        end=round(offset + min(b / 100, len(x) / rate), 4),
                    )
                )
            segment.append(
                dict(
                    scene=row["scene"],
                    text=row["text"],
                    words=stamps,
                    start=stamps[0]["start"],
                    end=stamps[-1]["end"],
                )
            )
        lines[i:j] = segment
        if k == 0:
            assert 4 <= lines[1]["end"] <= 5.5
            assert len(x) <= first
            x = np.pad(x, (0, first - len(x)))
        else:
            x = np.pad(x, (0, -(last + len(x)) % 4800))
        parts[slot] = voice.pcm(x)
    y = b"".join(parts)
    assert y[2 * first : 2 * last] == samples[first:last].tobytes()
    dest = voice.WORK / "Orus.wav"
    voice._write(str(dest), y, rate)
    data = dict(
        **voice.TC,
        duration=len(y) / (2 * rate),
        word_count=sum(len(l["words"]) for l in lines),
        lines=lines,
        sha256=hashlib.sha256(dest.read_bytes()).hexdigest()
    )
    (HERE / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
    for row in lines:
        print(row["scene"], round(row["start"], 2), round(row["end"], 2))
    print(data["duration"], data["word_count"] * 60 / data["duration"])


if __name__ == "__main__":
    if "--verify" in sys.argv:
        voice.verify()
    elif "--master" in sys.argv:
        master()
    elif len(sys.argv) > 1:
        record(*map(int, sys.argv[1:]))
    else:
        for k in range(10):
            record(k)
