"""Use the DH-001 voice chain, with independent BH-004 recordings and alignment."""

from script import LINES, words, compare
from birds import W, HERE
import voice as vo
import re, sys, hashlib, json, wave
import numpy as np

sys.path.append(str(W.parent / "fort/lib"))
vo.WORK = W / "voice"
vo.LINES = LINES
V = vo.WORK
B = [0, 10, 20, 31, 38, 44, 50, 57, len(LINES)]


def check(text, heard):
    heard = re.sub(r"107\s*°\s*F\b", "one hundred seven degrees Fahrenheit", heard)
    heard = (
        heard.replace("107°", "one hundred seven degrees ")
        .replace("12 days", "twelve days")
        .replace("3 feet", "three feet")
    )
    for a, b in [
        ("sidewalls", "side walls"),
        ("bird house", "birdhouse"),
        ("cleanout", "clean out"),
        ("blackcapped", "black capped"),
        ("foothold", "foot hold"),
        ("overhang", "over hang"),
    ]:
        text = re.sub(a, b, text, flags=re.I)
        heard = re.sub(a, b, heard, flags=re.I)
    return orig(text, heard)


orig = vo.check
vo.check = check


def record():
    for a, b in zip(B, B[1:]):
        for take in range(3):
            path, d = vo.record(a, b, take)
            if not d:
                break
        if d:
            raise ValueError(d)


def align(x, expected):
    from pocketsphinx import Decoder

    dec = Decoder(loglevel="ERROR")
    for w, pron in {
        "chickadees": "CH IH K AH D IY Z",
        "foothold": "F UH T HH OW L D",
        "vents": "V EH N T S",
        "baffle": "B AE F AH L",
        "hatchlings": "HH AE CH L IH NG Z",
        "slips": "S L IH P S",
        "tucks": "T AH K S",
        "peck": "P EH K",
        "birdhouse": "B ER D HH AW S",
        "drain": "D R EY N",
        "hinge": "HH IH N JH",
        "overhang": "OW V ER HH AE NG",
        "perch": "P ER CH",
        "puddle": "P AH D AH L",
        "cavity": "K AE V AH T IY",
        "sparrow": "S P AE R OW",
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
    for a, b in zip(B, B[1:]):
        for take in range(3):
            path, d = vo.record(a, b, take)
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
                    dict(
                        word=w,
                        start=round(start + lo / 100, 4),
                        end=round(start + hi / 100, 4),
                    )
                )
            rows.append(
                dict(
                    scene=l["scene"],
                    text=l["text"],
                    start=marks[0]["start"],
                    end=marks[-1]["end"],
                    words=marks,
                )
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


def precise_asr():
    """Blind, orthographically literal repeat when numbers collapse into digits."""
    data = vo.base64.b64encode((V / "Orus.wav").read_bytes()).decode()
    prompt = "Listen carefully and transcribe this recording verbatim. Type all words, including articles, hesitations, contractions, and repeated words. Spell out all quantities, fractions and units EXACTLY as spoken, using English letters only. Do not standardize the way the speaker reads numbers. Do not use digits, abbreviations or symbols. Return only the spoken transcript."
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
    (V / "literal_asr.txt").write_text(heard)
    print(check(" ".join(l["text"] for l in LINES), heard))


if __name__ == "__main__":
    print("reference", compare())
    if "--dict" in sys.argv:
        align(None, words(" ".join(l["text"] for l in LINES)))
    elif "--master" in sys.argv:
        master()
    elif "--verify" in sys.argv:
        vo.verify()
    else:
        record()
