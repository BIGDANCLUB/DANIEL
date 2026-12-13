"""Splice two Orus pickups into the unchanged middle of the archived v3 master."""

import sys
from pathlib import Path

if Path("/tmp/danlib").exists():
    sys.path.append("/tmp/danlib")
import json, hashlib, wave
import numpy as np
from voice import (
    HERE,
    WORK,
    LINES,
    RATE,
    TC,
    words,
    pcm,
    edit,
    record,
    audio_filter,
    align,
    verify,
    _write,
)

V = WORK.parent / "doghouse_v4"
OLD = V / "v3"


def pickup(first, last, take, start, stop, lead, tail):
    path, diff = record(first, last, take)
    assert not diff, diff
    expected = words(" ".join(row["text"] for row in LINES[first:last]))
    source = edit(path, expected)
    length = stop - start
    tempo = len(source) / (length - round((lead + tail) * RATE))
    print(path.name, "tempo", tempo)
    x = audio_filter(source, "atempo=" + str(tempo))
    x = np.pad(x, (round(lead * RATE), 0))
    assert len(x) <= length
    x = np.pad(x, (0, length - len(x)))
    x *= min(0.97 / max(abs(x)), 0.14 / np.std(x))
    speech = iter(align(x, expected))
    for line, row in zip(LINES[first:last], data["lines"][first:last]):
        marks = []
        for token in words(line["text"]):
            w, a, b = next(speech)
            assert w == token
            marks.append(
                dict(
                    word=w,
                    start=round(start / RATE + a / 100, 4),
                    end=round(start / RATE + b / 100, 4),
                )
            )
        row.update(
            text=line["text"],
            words=marks,
            start=marks[0]["start"],
            end=marks[-1]["end"],
        )
        print(row["scene"], " ".join(w["word"] + "@" + str(w["start"]) for w in marks))
    return pcm(x)


def measure():
    import parselmouth as pm

    sound = pm.Sound(str(WORK / "Orus.wav"))
    print("first, last, rate (wpm), rms (dBFS), voiced median (Hz)")
    for i, j in [(0, 7), (7, 15), (67, 69), (69, 70)]:
        lines = data["lines"]
        part = sound.extract_part(
            lines[i]["start"] if i else 0,
            lines[j]["start"] if j < len(lines) else sound.duration,
        )
        pitch = part.to_pitch().selected_array["frequency"]
        print(
            i,
            j - 1,
            *np.round(
                [
                    60 * sum(len(l["words"]) for l in lines[i:j]) / part.duration,
                    20 * np.log10(np.std(part.values)),
                    np.median(pitch[pitch > 0]),
                ],
                2,
            )
        )


def master():
    old = OLD / "Orus.wav"
    assert hashlib.sha256(old.read_bytes()).hexdigest() == data["sha256"]
    with wave.open(str(old)) as f:
        raw = f.readframes(f.getnframes())
    a, b = round(18.64 * RATE), round(167.51 * RATE)
    duration = 168.8
    head = pickup(0, 7, 0, 0, a, 0.058, 0.048)
    tail = pickup(69, 70, TAKE, b, round(duration * RATE), 0.056, 0.122)
    source = WORK / "Orus.wav"
    _write(str(source), head + raw[2 * a : 2 * b] + tail, RATE)
    data.update(
        **TC,
        duration=duration,
        word_count=sum(len(l["words"]) for l in data["lines"]),
        sha256=hashlib.sha256(source.read_bytes()).hexdigest()
    )
    assert [(r["text"], r["scene"]) for r in data["lines"]] == [
        (l["text"], l["scene"]) for l in LINES
    ]
    (HERE / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
    print(duration, data["word_count"], "unchanged PCM", a, b)
    measure()


TAKE = 1
if __name__ == "__main__":
    data = json.loads((OLD / "timing.json").read_text())
    master()
    if "--verify" in sys.argv:
        verify()
