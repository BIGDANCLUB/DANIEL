"""Compare saved frame ledgers, frozen inputs and compressed audio for GF-008."""

import json
import subprocess
from collections import Counter
from film import COUNT, FRAMES, W, START, SCENES
from studio import OUT, HERE
from titles import bounce
from budget import used


def audio(path):
    return subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-c:a",
            "copy",
            "-f",
            "hash",
            "-hash",
            "sha256",
            "-",
        ],
        text=True,
    ).strip()


def inspect():
    subprocess.run(
        ["sha256sum", "--quiet", "-c", str(W / "inputs.sha256")], cwd=HERE, check=True
    )
    old = W.parent / "frames_gf"
    widths, centers = [], []
    matches = Counter()
    shots = {}
    volume = []
    for i in range(COUNT):
        path = FRAMES / f"{i:06}.json"
        r = json.loads(path.read_text())
        if (old / path.name).exists():
            prev = json.loads((old / path.name).read_text())
            assert r["scene"] == prev["scene"]
            assert [l["text"] for l in prev["labels"]] == [
                l["text"] for l in r["labels"]
            ], i
            assert r["labels"][-1]["peak"] == prev["labels"][-1]["peak"]
            matches["v1_frame_word_and_position"] += 1
        if r["scene"] == "volume":
            volume.append(r["labels"])
        checks = r["checks"]
        assert checks["plain_backdrop"] == [0], i
        matches["solid_background"] += 1
        if r["close"]:
            x, y, a, b = r["heads"][0]
            assert (a - x) >= 324
            s = shots.setdefault(r["scene"], [])
            s.append((a - x) / 1080)
            matches["submerged"] += 1
        elif "vessel_width" in checks:
            widths.append((checks["vessel_width"][0] + 918) / 1080)
            centers.append((checks["vessel_center"][0] + 729.6) / 1920)
            matches["vessel"] += 1
        else:
            matches["tools_and_details"] += 1
    assert min(widths) >= 0.85 and min(centers) >= 0.38 and max(centers) <= 0.46

    def height(label, kind, age):
        x, y, a, b = label["peak"]
        peak = 1.10 if kind == "heading" else 1.08
        return round((b - y) * bounce(kind, age) / peak)

    j = SCENES.index("volume")
    assert len(volume) == START[j + 1] - START[j]
    ratio = min(
        height(row[0], "heading", age) / height(row[1], "inch", age)
        for age, row in enumerate(volume)
    )
    assert ratio >= 0.60
    streams = {}
    for suf in ("", "_720p"):
        v1 = audio(OUT / f"GF-008_v1{suf}.mp4")
        v2 = audio(OUT / f"GF-008{suf}.mp4")
        assert v1 == v2
        streams[suf or "_1080p"] = v2
    output = dict(
        counts=matches,
        vessel_width=[min(widths), max(widths)],
        center=[min(centers), max(centers)],
        min_width_by_scene={name: min(v) for name, v in shots.items()},
        volume_min_height_ratio=ratio,
        audio_equal_sha256=streams,
        bytes=used(),
    )
    (W / "comparison.json").write_text(json.dumps(output, indent=2))
    return output


if __name__ == "__main__":
    print(inspect())
