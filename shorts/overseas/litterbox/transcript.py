"""Check the selected recordings against the script, timing data and blind transcripts."""

import hashlib
import itertools
import json
import wave

from script import BREAKS, LINES, words
from studio import HERE, W


def validate(timing=HERE / "timing.json"):
    data = json.loads(timing.read_text())
    v = W / "voice/flash"
    assert data["model"] == "gemini-3.8-flash-tts"
    assert hashlib.sha256((v / "Orus.wav").read_bytes()).hexdigest() == data["sha256"]
    text = words(" ".join(r["text"] for r in LINES))
    assert len(text) == data["word_count"]
    marks = [w for r in data["lines"] for w in r["words"]]
    assert [w["word"] for w in marks] == text
    with wave.open(str(v / "Orus.wav")) as a:
        assert data["duration"] == a.getnframes() / a.getframerate()
    for a, b in itertools.pairwise(marks):
        assert a["start"] < a["end"] <= b["start"], (a, b)
    assert len(data["lines"]) == len(LINES)
    assert 125 <= data["duration"] <= 155
    assert all(
        a["text"] == b["text"] and a["scene"] == b["scene"]
        for a, b in zip(data["lines"], LINES)
    )
    assert len({a["scene"] for a in LINES}) == len(LINES)
    assert all(1 <= int(n) <= 12 for r in LINES for n in r["facts"].split(","))
    assert all(r["meaning"] and r["ja"] for r in LINES)
    script = " ".join(r["text"] for r in LINES)
    required = (
        (HERE / "FACTS.md").read_text().split("## 必ず入れる一文")[1].split('"')[1]
    )
    assert required in (HERE / "DESCRIPTION.md").read_text() and required in script
    assert all(
        t not in script.split("Rewind.")[0].lower()
        for t in ["machine", "quiet", "food", "water", "corner"]
    )
    assert len([l for l in LINES if l["label"]]) == 6
    assert data["voice"] == "Orus"
    tc = {k: data[k] for k in ["model", "voice"]}
    selected = []
    for i, j in itertools.pairwise(BREAKS):
        para = " ".join(l["text"] for l in LINES[i:j])
        key = hashlib.sha1((para + str(tc)).encode()).hexdigest()[:7]
        for path in sorted(v.glob(f"{i:02}-{j - 1:02}_{key}_*.txt")):
            if path.with_suffix(".wav").is_file() and words(path.read_text()) == words(
                para
            ):
                selected.append(path.stem)
                break
        else:
            raise RuntimeError(para)
    (v / "selected.json").write_text(json.dumps(selected, indent=2))
    print(
        data["model"],
        len(text),
        data["duration"],
        len(text) * 60 / data["duration"],
        selected,
    )
    for name in ["master_asr"]:
        assert words((v / (name + ".txt")).read_text()) == text
    print("master matches", len(text))
    return data


if __name__ == "__main__":
    import sys

    if "--install" in sys.argv:
        candidate = W / "voice/flash/timing.json"
        validate(candidate)
        tmp = HERE / "timing.json.part"
        tmp.write_bytes(candidate.read_bytes())
        tmp.replace(HERE / "timing.json")
    else:
        validate()
