"""Use the DH-001 voice chain, with independent RB-006 recordings and alignment."""

from bunny import HERE, W

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import hashlib
import itertools
import json
import sys

import numpy as np
import voice as vo

from script import BREAKS, LINES, words

sys.path.append(str(W.parent / "fort/lib"))
vo.WORK = W / "voice"
vo.LINES = LINES
V = vo.WORK
B = BREAKS
choice = V / "lite.txt"
if choice.exists():
    vo.TC = dict(vo.TC, model="gemini-3.8-flash-lite-tts")


def take_audio(a, b, take):
    try:
        return vo.record(a, b, take)
    except SystemExit as err:
        if "1日の上限" not in str(err) or choice.exists():
            raise
        choice.write_text(str(err))
        print(str(err), flush=True)
        vo.TC = dict(vo.TC, model="gemini-3.8-flash-lite-tts")
        return vo.record(a, b, take)


def record():
    for a, b in itertools.pairwise(B):
        for take in range(2):
            _path, d = take_audio(a, b, take)
            if not d:
                break
        if d:
            raise ValueError(d)


def align(x, expected):
    from pocketsphinx import Decoder

    dec = Decoder(loglevel="ERROR")
    for w, pron in {
        "heatstroke": "HH IY T S T R OW K",
        "she's": "SH IY Z",
        "bonk": "B AA NG K",
        "they've": "DH EY V",
        "spayed": "S P EY D",
        "neutered": "N UW T ER D",
    }.items():
        if not dec.lookup_word(w):
            dec.add_word(w, pron)
    unknown = {w for w in expected if not dec.lookup_word(w)}
    assert not unknown, unknown
    if x is None:
        return
    dec.set_align_text(" ".join(expected))
    dec.start_utt()
    dec.process_raw(vo.pcm(vo.audio_filter(x, "anull", 16000)), False, True)
    dec.end_utt()
    result = [
        (s.word.split("(")[0], s.start_frame, s.end_frame + 1)
        for s in dec.seg()
        if not s.word.startswith(("<", "["))
    ]
    assert [w for w, _, _ in result] == expected
    return result


vo.align = align


def master():
    parts = []
    rows = []
    start = 0
    for a, b in itertools.pairwise(B):
        for take in range(2):
            path, d = take_audio(a, b, take)
            if not d:
                break
        assert not d
        tokens = words(" ".join(l["text"] for l in LINES[a:b]))
        x = vo.edit(path, tokens)
        target = len(tokens) * 0.30
        speed = len(x) / 24000 / target
        print(a, speed)
        x = vo.audio_filter(x, "atempo=" + str(speed))
        x *= min(0.965 / max(abs(x)), 0.14 / np.std(x))
        x = np.r_[np.zeros(1248), x, np.zeros(960)]
        seg = iter(align(x, tokens))
        for l in LINES[a:b]:
            marks = []
            for token in words(l["text"]):
                w, lo, hi = next(seg)
                assert w == token
                marks.append(
                    {
                        "word": w,
                        "start": round(start + lo / 100, 4),
                        "end": round(start + hi / 100, 4),
                    }
                )
            rows.append(
                {
                    "scene": l["scene"],
                    "text": l["text"],
                    "start": marks[0]["start"],
                    "end": marks[-1]["end"],
                    "words": marks,
                }
            )
        parts.append(x)
        start += len(x) / 24000
    x = np.concatenate(parts)
    x = np.pad(x, (0, -len(x) % 4800))
    path = V / "Orus.wav"
    vo._write(str(path), vo.pcm(x), 24000)
    data = dict(
        **vo.TC,
        duration=len(x) / 24000,
        word_count=sum(len(l["words"]) for l in rows),
        lines=rows,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest()
    )
    (HERE / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
    for row in rows:
        print(
            row["start"],
            row["scene"],
            " ".join(w["word"] + "@" + str(w["start"]) for w in row["words"]),
        )
    print(data["duration"], data["word_count"])


def compounds():
    # The ASR receives audio and an orthographic convention only.
    raw = vo.base64.b64encode((V / "Orus.wav").read_bytes()).decode()
    prompt = "Transcribe the complete narration exactly as spoken, using American dictionary headword spelling. Join closed and hyphenated compounds into single words without spaces. Preserve all repetitions, articles and contractions. Return only the transcript."
    result = vo._request(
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
    heard = result["candidates"][0]["content"]["parts"][-1]["text"]
    (V / "closed_asr.txt").write_text(heard)
    print(vo.check(" ".join(l["text"] for l in LINES), heard))


if __name__ == "__main__":

    if "--closed" in sys.argv:
        compounds()
    elif "--dict" in sys.argv:
        align(None, words(" ".join(l["text"] for l in LINES)))
    elif "--master" in sys.argv:
        master()
    elif "--verify" in sys.argv:
        from transcript import normalized

        heard = vo.hear(V / "Orus.wav")
        (V / "master_asr.txt").write_text(heard)
        assert normalized(heard) == words(" ".join(l["text"] for l in LINES))

    else:
        record()
