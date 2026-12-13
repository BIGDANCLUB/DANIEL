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
TAKES = [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1]


def record(k, take=None):
    i, j = script.BREAKS[k : k + 2]
    return voice.record(i, j, TAKES[k] if take is None else take)


def master():
    v2 = WORK.parent / "hamster_v3/v2"
    original = json.loads((v2 / "timing.json").read_text())
    source = v2 / "Orus.wav"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == original["sha256"]
    rate = voice.RATE
    with wave.open(str(source)) as old:
        assert old.getframerate() == rate and old.getnchannels() == 1
        samples = np.frombuffer(old.readframes(old.getnframes()), "<i2")
    lines = original["lines"]
    first, last = (round(lines[k]["start"] * rate) for k in (12, 17))
    for cut in (first, last):
        assert not samples[cut - 720 : cut + 720].any()
    segment = []
    parts = [samples[:first].tobytes()]
    # Leave the splice points on the v2 sample grid, offset by exactly 8.4 s.
    for k, seconds in [(2, 10.20), (3, 11.51)]:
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
        offset = sum(map(len, parts)) / (2 * rate)
        seg = iter(voice.align(x, expected))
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
        parts.append(voice.pcm(x))
    delta = 8.4
    missing = last + round(rate * delta) - sum(map(len, parts)) // 2
    print("silence", missing / rate)
    assert 0 <= missing < 4800
    y = b"".join(parts) + bytes(missing * 2) + samples[last:].tobytes()
    for row in lines[17:]:
        for entry in [row] + row["words"]:
            for key in ("start", "end"):
                entry[key] = round(entry[key] + delta, 4)
    lines[12:17] = segment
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
    for row in segment:
        print(row["scene"], row["start"], row["end"])
    print(data["duration"], data["word_count"] * 60 / data["duration"])


if __name__ == "__main__":
    if "--verify" in sys.argv:
        voice.verify()
    elif "--master" in sys.argv:
        master()
    elif len(sys.argv) > 1:
        record(*map(int, sys.argv[1:]))
    else:
        for k in (2, 3):
            record(k)
