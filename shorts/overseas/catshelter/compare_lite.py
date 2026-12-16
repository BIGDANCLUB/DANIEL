"""Compare the two CS-005 narration tracks and preserve the retiming evidence."""

from cat import FRAMES, HERE, OUT, W

# isort: split

import hashlib
import json
import sys
from collections import Counter

import numpy as np

from compare_v1 import audio_hash
from film import COUNT, DURATION, LINES, SCENES, SLOTS, START, TIMING, WORDS
from record import STAGE, calls, selected
from script import words


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(media):
    old = W / "lite"
    prior = json.loads((W / "timing_lite.json").read_text())
    preserved = json.loads((old / "comparison.json").read_text())["unchanged"]
    assert sha(W / "timing_lite.json") == preserved["timing.json"]
    assert (
        prior["sha256"] == sha(old / "voice/Orus.wav") == sha(W / "voice/Orus_lite.wav")
    )
    assert all(
        sha(p) == sha(W / "voice" / p.name)
        for p in (old / "voice").glob("*.wav")
        if p.name != "Orus.wav"
    )
    assert TIMING["sha256"] == sha(W / "voice/Orus.wav") != prior["sha256"]
    assert sha(HERE / "script.py") == sha(old / "script.py")
    assert sha(HERE / "DESCRIPTION.md") == sha(old / "DESCRIPTION.md")
    before = [w for row in prior["lines"] for w in row["words"]]
    assert [w["word"] for w in before] == [w["word"] for w in WORDS]
    assert [r["scene"] for r in prior["lines"]] == SCENES
    offsets = np.array(
        [w["start"] - a["start"] for w, a in zip(WORDS, before, strict=True)]
    )
    delays = SLOTS / np.float64(30) - np.array([w["start"] for w in WORDS])
    assert np.abs(delays).max() <= 0.1
    starts = {}
    for i in range(round(prior["duration"] * 30)):
        frame = json.loads(
            (FRAMES.with_name("frames_cs_lite") / f"{i:06}.json").read_text()
        )
        starts.setdefault(frame["scene"], i)
    assert list(starts) == SCENES
    scenes = {
        name: {"lite": starts[name], "flash": i} for name, i in zip(SCENES, START)
    }
    ledger = calls()
    counts = Counter(k for r in ledger for k in r["paragraphs"])
    assert len(ledger) <= 8 and max(counts.values()) <= 3
    accepted = []
    for a, b, path in selected():
        expected = words(" ".join(l["text"] for l in LINES[a:b]))
        assert words(path.with_suffix(".txt").read_text()) == expected
        accepted.append({"wav": path.name, "matched_words": len(expected)})
    assert len(accepted) == 9
    original = " ".join(l["text"] for l in LINES)
    exact = [
        name
        for name in ["master_asr", "literal_asr"]
        if words((W / f"voice/{name}.txt").read_text()) == words(original)
    ]
    assert exact
    result = {
        "requests": len(ledger),
        "accepted": accepted,
        "paragraphs_from_batch": json.loads((STAGE / "batch_passed.json").read_text()),
        "transcripts_matching_word_for_word": exact,
        "script_sha256": sha(HERE / "script.py"),
        "description_sha256": sha(HERE / "DESCRIPTION.md"),
        "lite": {
            "model": prior["model"],
            "seconds": prior["duration"],
            "sha256": prior["sha256"],
        },
        "flash": {
            "model": TIMING["model"],
            "seconds": DURATION,
            "sha256": TIMING["sha256"],
        },
        "words": len(WORDS),
        "changed_word_starts": int(np.count_nonzero(offsets)),
        "median_absolute_shift_sec": round(float(np.median(abs(offsets))), 4),
        "max_absolute_shift_sec": round(float(max(abs(offsets))), 4),
        "max_caption_offset_sec": round(float(max(abs(delays))), 4),
        "new_three_frame_words": int(sum(np.diff(SLOTS + [COUNT]) == 3)),
        "changed_scene_starts": sum(r["lite"] != r["flash"] for r in scenes.values()),
        "scenes": scenes,
    }
    if media:
        backups = {}
        for line in (W / "flash_backup.sha256").read_text().splitlines():
            expected, name = line.split()
            assert sha(OUT / name) == expected == preserved.get(name, expected)
            backups[name] = expected
        assert len(backups) == 4
        result["backup_sha256"] = backups
        for model, suffix in [("lite", "_lite"), ("flash", "")]:
            paths = [OUT / f"CS-005{suffix}{size}.mp4" for size in ("", "_720p")]
            hashes = [audio_hash(p) for p in paths]
            assert hashes[0] == hashes[1]
            result[model].update(aac=hashes[0], sizes=[p.stat().st_size for p in paths])
        assert result["lite"]["aac"] != result["flash"]["aac"]
    (W / "compare_lite.json").write_text(json.dumps(result, indent=2) + "\n")
    print({k: v for k, v in result.items() if k != "scenes"})


if __name__ == "__main__":
    compare("--timing-only" not in sys.argv)
