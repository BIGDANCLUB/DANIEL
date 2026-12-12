"""Record in paragraphs, blind ASR, align the mastered PCM with PocketSphinx."""

from pathlib import Path
import sys, base64, json, difflib, subprocess, wave, hashlib
import numpy as np
from script import LINES, words

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / "_work/overseas/voice"
WORK.mkdir(exist_ok=True, parents=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1]))
from tts_gemini import _request, _tts, _write

TC = dict(model="gemini-3.8-flash-tts", voice="Orus")
BREAKS = [0, 6, 11, 16, 22, 26, 30, len(LINES)]
RATE = 24000


def hear(path):
    raw = base64.b64encode(path.read_bytes()).decode()
    prompt = "Transcribe this English audio verbatim. Include every word even if repeated or unexpected. Preserve contractions, use standard American English spelling including closed compounds and spell numbers out in words. Return only the transcript."
    res = _request(
        "models/gemini-3.8-flash:generateContent",
        {
            "contents": [
                {
                    "parts": [
                        {"inlineData": {"mimeType": "audio/wav", "data": raw}},
                        {"text": prompt},
                    ]
                }
            ]
        },
    )
    return res["candidates"][0]["content"]["parts"][-1]["text"]


def check(text, heard):
    a, b = words(text), words(heard)
    return [
        (i, a[i:j], b[k:l])
        for tag, i, j, k, l in difflib.SequenceMatcher(
            None, a, b, autojunk=False
        ).get_opcodes()
        if tag != "equal"
    ]


def record(i, j, take=0):
    text = " ".join(l["text"] for l in LINES[i:j])
    key = hashlib.sha1((text + str(TC)).encode()).hexdigest()[:7]
    path = WORK / f"{i:02}-{j-1:02}_{key}_{take}.wav"
    if not path.exists():
        data, rate = _tts(TC, text)
        assert rate == RATE
        _write(str(path), data, rate)
    out = path.with_suffix(".txt")
    if not out.exists():
        out.write_text(hear(path))
    with wave.open(str(path)) as audio:
        duration = audio.getnframes() / RATE
    diff = check(text, out.read_text())
    print(
        path.name,
        len(words(text)),
        duration,
        round(len(words(text)) * 60 / duration),
        diff,
        flush=True,
    )
    return path, diff


def pcm(x):
    return np.rint(np.clip(x, -0.999, 0.999) * 32767).astype("<i2").tobytes()


def audio_filter(x, af, rate=RATE):
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "s16le",
            "-ar",
            str(RATE),
            "-ac",
            "1",
            "-i",
            "-",
            "-af",
            af,
            "-ar",
            str(rate),
            "-f",
            "s16le",
            "-",
        ],
        input=pcm(x),
    )
    return np.frombuffer(raw, "<i2") / 32768.0


def align(x, expected):
    from pocketsphinx import Decoder

    dec = Decoder(loglevel="ERROR")
    dec.add_word("windbreak", "W IH N D B R EY K")
    dec.set_align_text(" ".join(expected))
    dec.start_utt()
    dec.process_raw(pcm(audio_filter(x, "anull", 16000)), False, True)
    dec.end_utt()
    seg = [
        (s.word.split("(")[0], s.start_frame, s.end_frame + 1)
        for s in dec.seg()
        if not s.word.startswith(("<", "["))
    ]
    if [w for w, _, _ in seg] != expected:
        raise ValueError((seg, expected))
    return seg


def edit(path, expected):
    with wave.open(str(path)) as f:
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    # Trim long pauses at sentence ends. Never splice voiced samples.
    marks = align(x, expected)
    rms = np.sqrt((x[: len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(1))
    last = 0
    parts = []
    special = {
        "inches",
        "centimeters",
        "blocks",
        "overhang",
        "straw",
        "windbreak",
        "flap",
        "lining",
        "vent",
        "rod",
        "tube",
        "plastic",
        "roof",
    }
    for (word, st, ed), (_, nxt, _) in zip(marks, marks[1:]):
        lo = max(st + 3, ed - 6)
        hi = nxt + 5
        if hi <= lo:
            continue
        quiet = rms[lo:hi] < 0.006
        a, b = max(
            np.diff(np.r_[False, quiet, False]).nonzero()[0].reshape(-1, 2),
            key=lambda k: k[1] - k[0],
            default=(0, 0),
        )
        want = 16 if word in special else 9
        if b - a <= want and not (word in special and b - a >= 5):
            continue
        i, j = (lo + a + 2) * 240, (lo + b - 2) * 240
        parts.extend([x[last:i], np.zeros((want - 4) * 240)])
        last = j
    parts.append(x[last:])
    x = np.concatenate(parts)
    x *= min(0.98 / np.max(abs(x)), 0.134 / np.std(x))
    ramp = np.linspace(0, 1, 96)
    x[:96] *= ramp
    x[-96:] *= ramp[::-1]
    return x


def pickup_pauses(audio, rows):
    """Reallocate room tone on the approved take. No voiced samples are cut."""
    # Times are centiseconds on the edited recording. Move the longer pauses
    # onto the dimensions, the names of parts and the end of the loop.
    if hashlib.sha256(pcm(audio)).hexdigest() != TAKE:
        return audio
    changes = [
        (2382, -4),
        (2543, 2),
        (2793, 2),
        (3311, 6),
        (3429, 1),
        (3794, -7),
        (4979, -11),
        (5116, 7),
        (5410, -6),
        (5668, 6),
        (5819, -7),
        (6175, 6),
        (6360, 5),
        (15904, -18),
        (16012, 10),
        (16275, 8),
    ]
    assert sum(n for at, n in changes) == 0
    for at, n in reversed(changes):
        k = at * 240
        end = k + max(0, -n * 240)
        assert np.std(audio[k - 240 : end + 240]) < 0.007
        audio = np.r_[audio[:k], np.zeros(max(0, n * 240)), audio[end:]]

    def adjust(t):
        return round(t + sum(n * 0.01 for at, n in changes if t * 100 >= at), 4)

    for l in rows:
        l["cue"] = l["start"]
        for item in [l, *l["words"]]:
            item["start"] = adjust(item["start"])
            item["end"] = adjust(item["end"])
    return audio


TAKE = "78fac41d05ff7298682be7325d885d93a3605400cd696a3b929e8848168e96ba"


def master(takes):
    parts = []
    result = []
    duration = 0
    for (i, j), take in zip(zip(BREAKS, BREAKS[1:]), takes):
        path, diff = record(i, j, take)
        if diff:
            raise ValueError(diff)
        expected = words(" ".join(l["text"] for l in LINES[i:j]))
        x = edit(path, expected)
        # Spare time for the overhead walk. Preserve pitch when retiming.
        target = len(expected) * 60 / (190 if i == 16 else 211)
        speed = len(x) / RATE / target
        print(i, "tempo", round(speed, 3))
        x = audio_filter(x, "atempo=" + str(speed)) if abs(speed - 1) > 0.01 else x
        x *= min(0.97 / np.max(abs(x)), 0.14 / np.std(x))
        x = np.r_[np.zeros(1440), x, np.zeros(2400 if i == 16 else 840)]
        seg = iter(align(x, expected))
        for l in LINES[i:j]:
            row = []
            for word in words(l["text"]):
                w, a, b = next(seg)
                assert word == w
                row.append(
                    dict(
                        word=w,
                        start=round(duration + a / 100, 4),
                        end=round(duration + min(b / 100, len(x) / RATE), 4),
                    )
                )
            result.append(
                dict(
                    scene=l["scene"],
                    start=row[0]["start"],
                    end=row[-1]["end"],
                    text=l["text"],
                    words=row,
                )
            )
        parts.append(x)
        duration += len(x) / RATE
    audio = np.concatenate(parts)
    audio = np.pad(audio, (0, -len(audio) % 1600))
    duration = len(audio) / RATE
    audio = pickup_pauses(audio, result)
    _write(str(WORK / "Orus.wav"), pcm(audio), RATE)
    data = dict(
        **TC,
        duration=duration,
        word_count=sum(len(r["words"]) for r in result),
        lines=result,
        sha256=hashlib.sha256((WORK / "Orus.wav").read_bytes()).hexdigest(),
    )
    (HERE / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
    print("duration", duration, "WPM", data["word_count"] * 60 / duration)
    for l in result:
        print(
            l["scene"],
            round(l["start"], 2),
            round(l["end"], 2),
            " ".join(w["word"] + "@" + str(round(w["start"], 2)) for w in l["words"]),
        )


def verify():
    transcript = hear(WORK / "Orus.wav")
    (WORK / "master_asr.txt").write_text(transcript)
    diff = check(" ".join(l["text"] for l in LINES), transcript)
    print("Final ASR differences", diff)
    if diff:
        raise SystemExit(1)


if __name__ == "__main__":
    if Path("/tmp/danlib/pocketsphinx").exists():
        sys.path.append("/tmp/danlib")
    if "--master" in sys.argv:
        master([0] * 7)
    elif "--verify" in sys.argv:
        verify()
    else:
        for i, j in zip(BREAKS, BREAKS[1:]):
            record(i, j)
