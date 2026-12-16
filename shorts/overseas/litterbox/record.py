"""Use the DH-001 voice chain, with independent LB-007 recordings and alignment."""

from studio import HERE, W

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import hashlib
import itertools
import json
import os
import sys
import urllib.request
from unittest.mock import patch

import numpy as np
import voice as vo

from script import BREAKS, LINES, words

sys.path.append(str(W.parent / "fort/lib"))
sys.path.insert(0, str(HERE.parent))
import voice_batch

vo.TC = {"model": "gemini-3.8-flash-tts", "voice": "Orus"}
vo.WORK = W / "voice/flash"
vo.LINES = LINES
V = vo.WORK
V.mkdir(exist_ok=True)
LOG = V / "calls.jsonl"
BATCH = V / "prefill.json"


# Suppress provider error payloads (they may contain credentials).
def safe_exit(kind, value, trace):
    import traceback

    if issubclass(kind, (urllib.error.URLError, TimeoutError, OSError)):
        print("Connection failed:", kind.__name__, getattr(value, "errno", None))
    else:
        traceback.print_exception(kind, value, trace)


sys.excepthook = safe_exit


def counted_tts(config, prompt):
    """Count actual HTTP attempts, including any retries inside the shared client."""
    assert config == {"model": "gemini-3.8-flash-tts", "voice": "Orus"}
    batch = prompt.startswith(voice_batch.HEAD)
    key = hashlib.sha256(prompt.encode()).hexdigest()
    cache = V / f"raw_{key}.pcm"
    if batch and cache.exists():
        return cache.read_bytes(), vo.RATE
    paragraphs = [
        a
        for a, b in itertools.pairwise(BREAKS)
        if voice_batch.path_for(vo, a, b)[1] in prompt
    ]
    assert paragraphs and (batch or len(paragraphs) == 1)
    original = urllib.request.urlopen

    def send(req, **kwargs):
        history = (
            [json.loads(row) for row in LOG.read_text().splitlines()]
            if LOG.exists()
            else []
        )
        if len(history) >= 8:
            raise SystemExit("TTS limit (8)")
        if not batch and sum(r["paragraphs"] == paragraphs for r in history) >= 2:
            raise SystemExit("Two retakes already attempted")
        item = {
            "call": len(history) + 1,
            "paragraphs": paragraphs,
            "model": config["model"],
            "voice": config["voice"],
        }
        with LOG.open("a") as f:
            print(json.dumps(item), file=f, flush=True)
            os.fsync(f.fileno())
        print(item, flush=True)
        return original(req, **kwargs)

    with patch.object(urllib.request, "urlopen", send):
        pcm, rate = original_tts(config, prompt)
    if batch:
        assert rate == vo.RATE
        cache.with_suffix(".part").write_bytes(pcm)
        cache.with_suffix(".part").replace(cache)
    return pcm, rate


original_tts = vo._tts
vo._tts = counted_tts


def record():
    os.environ["TTS_BATCH"] = "12"
    if not BATCH.exists():
        voice_batch.prefill(vo, BREAKS)
        passed = []
        for a, b in itertools.pairwise(BREAKS):
            path, text = voice_batch.path_for(vo, a, b)
            out = path.with_suffix(".txt")
            if path.exists() and out.exists() and not vo.check(text, out.read_text()):
                passed.append(path.stem)
        BATCH.write_text(json.dumps(passed, indent=2))
    for a, b in itertools.pairwise(BREAKS):
        for take in range(2):
            _path, d = vo.record(a, b, take)
            if not d:
                break
        if d:
            raise ValueError(d)


def align(x, expected):
    from pocketsphinx import Decoder

    dec = Decoder(loglevel="ERROR")
    for w, pron in {
        "unscented": "AH N S EH N T IH D",
        "scooped": "S K UW P T",
        "clumps": "K L AH M P S",
        "rattle": "R AE T AH L",
        "spotless": "S P AA T L AH S",
        "scooping": "S K UW P IH NG",
        "she's": "SH IY Z",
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
    for a, b in itertools.pairwise(BREAKS):
        for take in range(2):
            path, _ = voice_batch.path_for(vo, a, b, take)
            if not path.exists() or not path.with_suffix(".txt").exists():
                raise ValueError("Run the recording and transcript checks first.")
            path, d = vo.record(a, b, take)
            if not d:
                break
        assert not d
        tokens = words(" ".join(l["text"] for l in LINES[a:b]))
        x = vo.edit(path, tokens)
        target = len(tokens) * 0.328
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
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )
    (V / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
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
    assert words(heard) == words(" ".join(l["text"] for l in LINES))


if __name__ == "__main__":
    if "--closed" in sys.argv:
        compounds()
    elif "--dict" in sys.argv:
        align(None, words(" ".join(l["text"] for l in LINES)))
    elif "--master" in sys.argv:
        master()
    elif "--verify" in sys.argv:
        heard = vo.hear(V / "Orus.wav")
        (V / "master_asr.txt").write_text(heard)
        assert words(heard) == words(" ".join(l["text"] for l in LINES))

    else:
        try:
            record()
        except SystemExit as err:
            if "1日の上限" in str(err) or "per_day" in str(err):
                (HERE / "REPORT.md").write_text("声：上限で停止\n")
                raise SystemExit("声：上限で停止") from None
            raise SystemExit(str(err).split(":")[0]) from None
