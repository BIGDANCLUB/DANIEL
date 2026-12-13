"""Record in paragraphs, blind ASR, align the mastered PCM with PocketSphinx."""

from pathlib import Path
import re, sys, base64, json, difflib, subprocess, wave, hashlib
import numpy as np
from script import LINES, words

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / "_work/overseas/voice"
WORK.mkdir(exist_ok=True, parents=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1]))
from tts_gemini import _request, _tts, _write

TC = dict(model="gemini-3.8-flash-tts", voice="Orus")
BREAKS = [0, 7, 15, 22, 28, 36, 44, 54, 59, len(LINES)]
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
    # Keep raw transcripts on disk. Compare alternate spellings of the same sound alike.
    heard = re.sub(r"\bwall's dry\b", "walls dry", heard, flags=re.I)
    heard = re.sub(r"\bdog house\b", "doghouse", heard, flags=re.I)
    heard = re.sub(r"\bdoorsill\b", "door sill", heard, flags=re.I)
    heard = re.sub(r"\bdraught\b", "draft", heard, flags=re.I)
    heard = re.sub(r"\bwind break\b", "windbreak", heard, flags=re.I)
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
    path = WORK / f"{i:02}-{j - 1:02}_{key}_{take}.wav"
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
    dec.add_word("sloped", "S L OW P T")
    dec.add_word("corgis", "K AO R G IY Z")
    dec.add_word("scorches", "S K AO R CH IH Z")
    dec.add_word("unwinds", "AH N W AY N D Z")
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
    x = np.pad(x, (0, RATE // 10))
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
        want = (
            47
            if word == "perfect"
            else 29 if word == "quiet" else 16 if word in special else 9
        )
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
        target = [18.6, 19.7, 18.1, 12.0, 20.4, 21.0, 20.9, 17.6, 20.3][BREAKS.index(i)]
        speed = len(x) / RATE / target
        print(i, "tempo", round(speed, 3))
        x = audio_filter(x, "atempo=" + str(speed)) if abs(speed - 1) > 0.01 else x
        x *= min(0.97 / np.max(abs(x)), 0.14 / np.std(x))
        x = np.r_[np.zeros(1440), x, np.zeros(2400 if i == 44 else 840)]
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
    audio = np.pad(audio, (0, -len(audio) % 4800))
    duration = len(audio) / RATE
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
        master([1, 0, 1, 0, 0, 0, 1, 0, 0])
    elif "--verify" in sys.argv:
        verify()
    else:
        for i, j in zip(BREAKS, BREAKS[1:]):
            record(i, j)
