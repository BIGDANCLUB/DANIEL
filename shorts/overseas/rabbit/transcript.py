"""Check the selected recordings against the script, timing data and blind transcripts."""

import hashlib
import itertools
import json
import wave

from bunny import HERE, W
from script import BREAKS, LINES, words


def normalized(source):
    """Equivalent American compound spellings observed in the two blind ASR passes."""
    import re

    return words(
        re.sub(
            r"\bmid[ -]air\b",
            "midair",
            re.sub(r"\bheat[ -]stroke\b", "heatstroke", source.lower()),
        ).replace("litterbox", "litter box")
    )


def validate():
    data = json.loads((HERE / "timing.json").read_text())
    v = W / "voice"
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
    assert 130 <= data["duration"] <= 160
    assert all(
        a["text"] == b["text"] and a["scene"] == b["scene"]
        for a, b in zip(data["lines"], LINES)
    )
    assert len({a["scene"] for a in LINES}) == len(LINES)
    assert all(1 <= int(n) <= 13 for r in LINES for n in r["facts"].split(","))
    assert all(r["meaning"] and r["ja"] for r in LINES)
    assert all(
        t not in words(" ".join(l["text"] for l in LINES[:49]))
        for t in ["friend", "alone", "social", "company", "pair"]
    )
    assert (HERE / "FACTS.md").read_text().split("## 概要欄に必ず入れる一文")[1].split(
        chr(96)
    )[1] in (HERE / "DESCRIPTION.md").read_text()
    assert len([l for l in LINES if l["label"]]) == 7
    assert data["voice"] == "Orus"
    tc = {k: data[k] for k in ["model", "voice"]}
    selected = []
    for i, j in itertools.pairwise(BREAKS):
        para = " ".join(l["text"] for l in LINES[i:j])
        key = hashlib.sha1((para + str(tc)).encode()).hexdigest()[:7]
        for path in sorted(v.glob(f"{i:02}-{j-1:02}_{key}_*.txt")):
            if words(path.read_text()) == words(para):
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
    for name in ["master_asr", "closed_asr"]:
        assert normalized((v / (name + ".txt")).read_text()) == text
    print("normalized master matches", len(text))
    return data


if __name__ == "__main__":
    validate()
