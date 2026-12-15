"""Check the unchanged words, timing and audio. Quantify the camera changes."""

from cat import FRAMES, HERE, OUT, W

# isort: split
# Set up shared modules before importing the camera and title helpers.

import hashlib
import json
import subprocess

import numpy as np

from film import COUNT, SCENES, beat, scene
from shelter import DOOR
from titles import font


def audio_hash(path):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-c",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    ).strip()


def measure(i):
    j, u = beat(i)
    _s, cam, fx = scene(SCENES[j], u, i / 30)
    (dim,) = [data for k, *data in fx if k == "dim"]
    # Project the front rim at the same height as the measurement ticks.
    left, right = cam.project(dim[:2])
    center = np.mean(dim[:2], axis=0)
    center[1] = 0
    actual = cam.project([center + [0, -DOOR / 2, 0], center + [0, DOOR / 2, 0]])
    assert np.max(abs(actual - [left, right])) < 0.01
    return round(float(abs(right[0] - left[0])), 1)


def compare():
    original = FRAMES.with_name("frames_cs_v1")
    hashes = {}
    for name in ["script.py", "timing.json", "CS-005_v1.mp4", "CS-005_v1_720p.mp4"]:
        path = (OUT if name.endswith(".mp4") else HERE) / name
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    before = W / "v1_checksums.txt"
    if before.exists():
        known = {
            row.split()[-1].split("/")[-1]: row.split()[0]
            for row in before.read_text().splitlines()
        }
        assert all(known[name] == sha for name, sha in hashes.items())
    audio = {
        name: audio_hash(OUT / name)
        for name in (
            "CS-005_v1.mp4",
            "CS-005_v1_720p.mp4",
            "CS-005.mp4",
            "CS-005_720p.mp4",
        )
    }
    assert len(set(audio.values())) == 1
    ratios = {}
    checks = 0
    for i in range(COUNT):
        path = f"{i:06}.json"
        a, b = [json.loads((base / path).read_text()) for base in (original, FRAMES)]
        assert a["scene"] == b["scene"]
        assert [l["text"] for l in a["labels"]] == [l["text"] for l in b["labels"]]
        assert a["labels"][-1]["peak"] == b["labels"][-1]["peak"]
        checks += 1
        if i in (480, 510, 552, 600, 660, 750, 960, 1020, 2820, 3540) and b["heads"]:
            group = []
            for r in (a, b):
                l, t, right, bottom = r["heads"][-1]
                group.append(
                    {
                        "width_pct": round((right - l) / 10.8, 1),
                        "center_y_pct": round((bottom + t) / 38.4, 1),
                    }
                )
            ratios[str(i / 30)] = group
    dims = {str(i / 30): measure(i) for i in (420, 435, 450, 3990)}
    heights = []
    for text, size in [("6 in", 98), ("about 15 cm", 72)]:
        _, top, _, bottom = font(size).getbbox(text)
        heights.append((bottom - top) / 4)
    assert heights[1] >= 0.6 * heights[0]
    result = {
        "unchanged": hashes,
        "aac": audio,
        "same_text_frames": checks,
        "head_projections_v1_v2": ratios,
        "width_of_opening_px": dims,
        "type_ink_heights_px": heights,
    }
    (W / "comparison.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    compare()
