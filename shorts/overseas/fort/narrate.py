"""Use the DH-001 raw English prompt, Orus and blind ASR. Cache takes before editing."""

import sys, json, hashlib
from pathlib import Path
import numpy as np
from script import LINES, words

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / "_work/overseas/fort"
sys.path.extend([str(W / "lib"), str(HERE.parent / "doghouse")])
import voice as v

v.WORK = W / "voice"
v.WORK.mkdir(exist_ok=True)
v.HERE = HERE
v.BREAKS = [0, 7, 17, 26, len(LINES)]
groups = list(zip(v.BREAKS, v.BREAKS[1:]))
original_check = v.check


def check(expected, heard):
    import re

    heard = re.sub(r"\bpyjama\b", "pajama", heard, flags=re.I)
    heard = re.sub(r"\bgoodnight\b", "good night", heard, flags=re.I)
    heard = re.sub(r"\bnight light\b", "nightlight", heard, flags=re.I)
    return original_check(expected, heard)


v.check = check


def transcript(i, j):
    return " ".join(l["text"] for l in LINES[i:j])


def take(i, j):
    for n in ([1, 0, 2] if i in (7, 17) else range(3)):
        path, diff = v.record(i, j, n)
        if not diff:
            return path
    raise ValueError(diff)


if __name__ == "__main__" and "--record" in sys.argv:
    for i, j in groups:
        take(i, j)


def align(x, expected):
    from pocketsphinx import Decoder

    dec = Decoder(loglevel="ERROR")
    if not dec.lookup_word("nightlight"):
        dec.add_word("nightlight", "N AY T L AY T")
    dec.set_align_text(" ".join(expected))
    dec.start_utt()
    dec.process_raw(v.pcm(v.audio_filter(x, "anull", 16000)), False, True)
    dec.end_utt()
    seg = [
        (s.word.split("(")[0], s.start_frame, s.end_frame + 1)
        for s in dec.seg()
        if not s.word.startswith(("<", "["))
    ]
    if [w for w, a, b in seg] != expected:
        raise ValueError(seg)
    return seg


v.align = align


def master():
    lines = []
    samples = []
    for (i, j), seconds in zip(groups, [12.3, 13.8, 16.3, 15.9]):
        path = take(i, j)
        tokens = words(transcript(i, j))
        x = v.edit(path, tokens)
        # Trim padding based on the voiced region, then add a clean beat between takes.
        nz = np.flatnonzero(abs(x) > 0.012)
        x = x[max(0, nz[0] - 1200) : nz[-1] + 2160]
        speed = len(x) / (v.RATE * seconds)
        y = v.audio_filter(x, "atempo=" + str(speed))
        y *= min(0.963 / np.max(abs(y)), 0.14 / np.std(y))
        y = np.r_[np.zeros(1440), y, np.zeros(2400)]
        loc = iter(align(y, tokens))
        base = sum(map(len, samples)) / v.RATE
        samples.append(y)
        print(path.name, seconds, speed, 20 * np.log10(y.std()))
        for line in LINES[i:j]:
            row = []
            for token in words(line["text"]):
                w, a, b = next(loc)
                assert w == token
                row.append(
                    dict(
                        word=w,
                        start=round(base + a / 100, 4),
                        end=round(base + min(b / 100, len(y) / v.RATE), 4),
                    )
                )
            lines.append(
                dict(
                    scene=line["scene"],
                    text=line["text"],
                    words=row,
                    start=row[0]["start"],
                    end=row[-1]["end"],
                )
            )
            print(
                line["scene"],
                round(row[0]["start"], 2),
                round(row[-1]["end"], 2),
                line["text"],
            )
    audio = np.concatenate(samples)
    audio = np.pad(audio, (0, (-len(audio)) % 4800))
    out = v.WORK / "Orus.wav"
    v._write(str(out), v.pcm(audio), v.RATE)
    data = dict(
        **v.TC,
        duration=len(audio) / v.RATE,
        word_count=len(words(transcript(0, len(LINES)))),
        sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        lines=lines
    )
    (HERE / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
    print(data["duration"], data["word_count"])


if __name__ == "__main__":
    if "--master" in sys.argv:
        master()
    if "--verify" in sys.argv:
        v.verify()
