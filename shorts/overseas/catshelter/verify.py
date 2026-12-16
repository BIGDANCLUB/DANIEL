"""Cross-check the delivered images, camera-space bounds and the narration."""

import bisect
import hashlib
import itertools
import json
from unittest.mock import patch

import numpy as np

from cat import LOOK
from film import COUNT, FRAMES, HERE, LINES, SCENES, SLOTS, START, TIMING, WORDS, W
from script import words
from shelter import DOOR, PAL, RISE
from titles import font


def wall_clearance():
    """Check posed cat vertices against the return wall and posts in winter.yard."""
    import stage

    cat = stage.cat

    def trace(s, *args, **kwargs):
        start = len(s.verts)
        value = cat(s, *args, **kwargs)
        # Keep references until the tail has been curved around the hip.
        s.cat_parts = s.verts[start:]
        return value

    result = {}
    with patch.object(stage, "cat", trace):
        for name in ("gap", "sniff", "enter", "spot", "lesson"):
            j = SCENES.index(name)
            clearances = []
            for i in range(START[j], START[j + 1]):
                u = (i - START[j]) / (START[j + 1] - START[j])
                s, _, _ = stage.scene(name, u, i / 30)
                if not hasattr(s, "cat_parts"):
                    continue
                v = np.vstack([q[:, :3] for q in s.cat_parts])
                wall = v[:, 0] - (-1.981 + 0.098 / 2)
                posts = (abs(v[:, 1] - 0.525) <= 0.099 / 2) | (
                    abs(v[:, 1] - 1.64) <= 0.099 / 2
                )
                wall[posts] = v[posts, 0] - (-1.902 + 0.088 / 2)
                assert wall.min() > 0, (i, name, wall.min())
                clearances.append(float(wall.min()))
            result[name] = {"frames": len(clearances), "min_gap": min(clearances)}
    return result


def inspect():
    from record import check

    text = " ".join(row["text"] for row in LINES)
    heard = [
        (W / "voice" / fn).read_text() for fn in ("master_asr.txt", "literal_asr.txt")
    ]
    assert all(not check(text, transcript) for transcript in heard)
    assert any(words(transcript) == words(text) for transcript in heard)
    assert TIMING["model"] == "gemini-3.8-flash-tts" and TIMING["voice"] == "Orus"
    assert (
        TIMING["sha256"]
        == hashlib.sha256((W / "voice/Orus.wav").read_bytes()).hexdigest()
    )
    assert all(
        w["start"] <= w["end"] <= q["start"] for w, q in itertools.pairwise(WORDS)
    )
    assert len(WORDS) == len(SLOTS) == TIMING["word_count"]
    assert len(LINES) == len(TIMING["lines"]) == len(SCENES) == len(set(SCENES))
    assert all(
        l["scene"] == q["scene"] and l["text"] == q["text"]
        for l, q in zip(LINES, TIMING["lines"])
    )
    assert (LOOK / "stage1.flag").stat().st_size == 0
    for name in [
        "A_sheet.png",
        "B_sheet.png",
        "C_sheet.png",
        "cast.png",
        "candidates.png",
        "with_pets.png",
        "README.md",
    ]:
        assert (LOOK / name).stat().st_size
    desc = (HERE / "DESCRIPTION.md").read_text()
    facts = (HERE / "FACTS.md").read_text()
    required = next(
        l.strip("`")
        for l in facts.splitlines()
        if l.startswith("`This is a simplified animation")
    )
    assert desc.split("# Description\n\n")[1].startswith(
        " ".join(l["text"] for l in LINES[:3])
    )
    assert required in desc and desc.splitlines()[-1].count("#") == 5
    assert "Watch more cozy builds with Paws & Plans." in desc
    assert 120 <= TIMING["duration"] <= 150
    assert len(list(FRAMES.glob("??????.png"))) == COUNT
    head_count = 0
    passage = {}
    flaps = []
    contact = []
    labels = {}
    samples = {}
    for i in range(COUNT):
        d = json.loads((FRAMES / f"{i:06}.json").read_text())
        l = LINES[bisect.bisect_right(START, i) - 1]
        name = l["scene"]
        assert not d["audit"][2] and d["scene"] == name
        assert all(not item["risks"] for item in d["labels"])
        expected = []
        if name in ("twins", "drops"):
            expected += ["HAY", "STRAW"]
        if l["heading"]:
            expected.append(l["heading"])
        if l["label"]:
            expected += l["label"].split(" / ")
        expected.append(WORDS[bisect.bisect_right(SLOTS, i) - 1]["word"])
        assert expected == [item["text"] for item in d["labels"]], (
            i,
            expected,
            d["labels"],
        )
        if l["label"] and "/" not in l["label"]:
            x, y, r, b = d["labels"][0]["peak"]
            glyph = font(85).getbbox(l["label"], anchor="ls", stroke_width=28)
            scale = (r - x) / ((glyph[2] - glyph[0]) / 4 * 1.08)
            assert abs(scale - 1) < 0.00001, (i, scale)
            labels[l["label"]] = 85
        for x, y, r, b in d["heads"]:
            head_count += 1
            assert x >= 0 and r <= 1080 and y >= 0 and b <= 1920, (i, x, y, r, b)
        if d.get("clearance"):
            x, z0, z1 = d["clearance"]
            base = 0.014 if name == "pass" else PAL + RISE
            assert x < DOOR / 2 and z0 >= base and z1 <= base + 0.238, (
                i,
                d["clearance"],
            )
            passage.setdefault(name, []).append(
                [2 * x / DOOR, z0 - base, base + 0.238 - z1]
            )
        if "contact" in d:
            x, y = d["contact"]
            assert x < -0.36 and y < DOOR / 2, (i, x, y)
            contact.append([x, y])
        if "flap_gap" in d:
            gap = d["flap_gap"]
            assert gap > 0, (i, gap)
            flaps.append(gap)
    assert len(labels) == 7
    for key, q in passage.items():
        arr = np.array(q)
        samples[key] = {
            "frames": len(q),
            "max_width_ratio": arr[:, 0].max(),
            "min_vertical_margin": arr[:, 1:].min(),
        }
    result = {
        "verified_faces": head_count,
        "wall": wall_clearance(),
        "passage": samples,
        "flap_frames": len(flaps),
        "min_flap_gap": min(flaps),
        "max_raccoon_x": max(a for a, b in contact),
        "raccoon_frames": len(contact),
        "label_font_px": labels,
        "caption_frames": COUNT,
        "narration_sha256": TIMING["sha256"],
    }
    (W / "verification.json").write_text(json.dumps(result, indent=2))
    print(result)


if __name__ == "__main__":
    inspect()
