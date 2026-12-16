"""Use the DH-001 voice chain, with independent CS-005 recordings and alignment."""

from cat import HERE, W

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import hashlib
import itertools
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone

import numpy as np
import voice as vo

from script import LINES, words

sys.path.append(str(W.parent / "fort/lib"))
vo.WORK = W / "voice"
vo.LINES = LINES
sys.path.insert(0, str(HERE.parent))
import voice_batch

vo.TC = {"model": "gemini-3.8-flash-tts", "voice": "Orus"}
V = vo.WORK
BREAKS = [0, 11, 18, 30, 36, 42, 48, 56, 64, len(LINES)]


def check(text, heard):
    heard = re.sub(r"\b6\s*inches", "six inches", heard, flags=re.IGNORECASE)
    return orig(re.sub(r"\bon to\b", "onto", text), re.sub(r"\bon to\b", "onto", heard))


orig = vo.check
vo.check = check


STAGE = V / "flash"
LEDGER = STAGE / "tts.jsonl"


def calls():
    return (
        [json.loads(line) for line in LEDGER.read_text().splitlines()]
        if LEDGER.exists()
        else []
    )


def guard(event, args):
    # Count requests before dispatch, including any HTTP retries by the shared helper.
    if (
        event != "urllib.Request"
        or "gemini-3.8-flash-tts:generateContent" not in args[0]
    ):
        return
    text = json.loads(args[1])["contents"][0]["parts"][0]["text"]
    paragraphs = [
        i
        for i, (a, b) in enumerate(itertools.pairwise(BREAKS), 1)
        if " ".join(l["text"] for l in LINES[a:b]) in text
    ]
    log = calls()
    if (
        not paragraphs
        or len(log) >= 8
        or any(sum(k in r["paragraphs"] for r in log) >= 3 for k in paragraphs)
    ):
        raise SystemExit("TTS budget exhausted or unknown request")
    item = dict(
        call=len(log) + 1,
        paragraphs=paragraphs,
        utc=datetime.now(timezone.utc).isoformat(),
        **vo.TC
    )
    with LEDGER.open("a") as f:
        print(json.dumps(item), file=f, flush=True)
        os.fsync(f.fileno())
    print(item, flush=True)


def selected():
    pairs = list(itertools.pairwise(BREAKS))
    for (a, b), take in zip(
        pairs, json.loads((STAGE / "takes.json").read_text()), strict=True
    ):
        path, text = voice_batch.path_for(vo, a, b, take)
        assert path.is_file() and not check(text, path.with_suffix(".txt").read_text())
        yield a, b, path


def record():
    STAGE.mkdir(exist_ok=True)
    if (STAGE / "quota").exists():
        raise SystemExit("Daily quota reached")
    sys.addaudithook(guard)
    os.environ["TTS_BATCH"] = "12"
    if not calls():
        voice_batch.prefill(vo, BREAKS)
        passed = [
            i
            for i, (a, b) in enumerate(itertools.pairwise(BREAKS), 1)
            if voice_batch.path_for(vo, a, b)[0].with_suffix(".txt").exists()
        ]
        (STAGE / "batch_passed.json").write_text(json.dumps(passed))
    takes = []
    for a, b in itertools.pairwise(BREAKS):
        for take in range(3):
            _path, d = vo.record(a, b, take)
            if not d:
                takes.append(take)
                break
        else:
            raise ValueError(d)
    (STAGE / "takes.json").write_text(json.dumps(takes))
    print(
        "Accepted",
        len(takes),
        "paragraphs in",
        len(calls()),
        "TTS requests",
        flush=True,
    )


def align(x, expected):
    from pocketsphinx import Decoder

    dec = Decoder(loglevel="ERROR")
    for w, pron in {
        "soggy": "S AA G IY",
        "beads": "B IY D Z",
        "coziest": "K OW Z IY AH S T",
        "shiver": "SH IH V ER",
        "flutters": "F L AH T ER Z",
        "bedding's": "B EH D IH NG Z",
        "pallet": "P AE L AH T",
        "raccoon": "R AE K UW N",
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
    for a, b, path in selected():
        tokens = words(" ".join(l["text"] for l in LINES[a:b]))
        x = vo.edit(path, tokens)
        # Keep the take's pace when splitting the two syllables of "on to".
        target = (len(tokens) - int(a == 18)) * 0.30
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
    path = STAGE / "Orus.wav"
    vo._write(str(path), vo.pcm(x), 24000)
    data = dict(
        **vo.TC,
        duration=len(x) / 24000,
        word_count=sum(len(l["words"]) for l in rows),
        lines=rows,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest()
    )
    (STAGE / "timing.json").write_text(json.dumps(data, indent=2) + "\n")
    for row in rows:
        print(
            row["start"],
            row["scene"],
            " ".join(w["word"] + "@" + str(w["start"]) for w in row["words"]),
        )
    print(data["duration"], data["word_count"])


def precise_asr():
    """Blind, orthographically literal repeat when numbers collapse into digits."""
    data = vo.base64.b64encode((STAGE / "Orus.wav").read_bytes()).decode()
    prompt = "Listen carefully and transcribe this recording verbatim. Type all words, including articles, hesitations, contractions, and repeated words. Keep contractions exactly as heard. Do not expand them or merge separately articulated syllables. Use standard American English spelling and correct phrasal verb spacing. Spell out all quantities, fractions and units EXACTLY as spoken, using English letters only. Do not standardize the way the speaker reads numbers. Do not use digits, abbreviations or symbols. Return only the spoken transcript."
    body = {
        "contents": [
            {
                "parts": [
                    {"inlineData": {"mimeType": "audio/wav", "data": data}},
                    {"text": prompt},
                ]
            }
        ]
    }
    heard = vo._request("models/gemini-3.8-flash:generateContent", body)["candidates"][
        0
    ]["content"]["parts"][-1]["text"]
    (STAGE / "literal_asr.txt").write_text(heard)
    diff = check(" ".join(l["text"] for l in LINES), heard)
    print(diff)
    assert not diff, diff


def verify():
    path = STAGE / "master_asr.txt"
    heard = vo.hear(STAGE / "Orus.wav")
    path.write_text(heard)
    diff = check(" ".join(l["text"] for l in LINES), heard)
    print("Master ASR differences", diff, flush=True)
    precise_asr()
    assert not diff, diff


def install():
    data = json.loads((STAGE / "timing.json").read_text())
    assert (
        data["sha256"] == hashlib.sha256((STAGE / "Orus.wav").read_bytes()).hexdigest()
    )
    for file in ("master_asr.txt", "literal_asr.txt"):
        assert not check(" ".join(l["text"] for l in LINES), (STAGE / file).read_text())
    for name in ("Orus.wav", "master_asr.txt", "literal_asr.txt", "timing.json"):
        dst = (HERE if name == "timing.json" else V) / name
        temp = dst.with_suffix(".new")
        shutil.copyfile(STAGE / name, temp)
        temp.replace(dst)


if __name__ == "__main__":
    try:
        if "--dict" in sys.argv:
            align(None, words(" ".join(l["text"] for l in LINES)))
        elif "--master" in sys.argv:
            master()
        elif "--verify" in sys.argv:
            verify()
        elif "--install" in sys.argv:
            install()
        else:
            record()
    except SystemExit as error:
        if "1日の上限" in str(error):
            (STAGE / "quota").write_text(str(error))
        raise
