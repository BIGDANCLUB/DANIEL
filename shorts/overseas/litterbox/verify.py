"""Independent pass over saved frame reports and the audio time map."""

from collections import Counter, defaultdict

from film import COUNT, FRAMES, LINES, SLOTS, W, beat, bisect, json, words
from transcript import validate

# isort: split
from titles import check, font


def verify():
    validate()
    totals = Counter()
    clearance = defaultdict(list)
    heights = defaultdict(list)
    names = set()
    expected = words(" ".join(l["text"] for l in LINES))
    issues = []
    for i in range(COUNT):
        j, _u = beat(i)
        line = LINES[j]
        scene = line["scene"]
        record = json.loads((FRAMES / f"{i:06}.json").read_text())
        assert record["scene"] == scene
        captions = record["labels"]
        headboxes = record["heads"]
        assert [label["text"] for label in captions] == [
            x
            for x in (
                line["heading"],
                line["label"],
                expected[bisect.bisect_right(SLOTS, i) - 1],
            )
            if x
        ]
        if line["label"]:
            names.add(line["label"])
            bbox = font(73).getbbox(line["label"], anchor="ls", stroke_width=28)
            assert (bbox[2] - bbox[0]) / 4 * 1.08 < 948 - 67
        keep = [("head", h) for h in headboxes]
        for item in captions:
            risks = check(item["peak"], keep) + item["risks"]
            if risks:
                issues.append([i, scene, risks])
            keep.append(("caption", item["peak"]))
        for h in headboxes:
            if min(h[0], 1080 - h[2], h[1], 1920 - h[3]) < 0:
                issues.append([i, scene, "crop"])
            heights[scene].append((h[3] - h[1]) / 1920)
        for key, gaps in record["checks"].items():
            clearance[key].append(min(gaps))
            if min(gaps) < 0:
                issues.append([i, scene, key])
        totals.update(dict(zip(["dark", "area", "filled"], record["audit"])))
        totals.update(
            frames=1,
            heads=len(headboxes),
            labels=len(captions),
            black_frames=bool(record["audit"][2]),
        )
    assert len(names) == 6
    output = {
        "totals": totals,
        "issues": issues,
        "names": sorted(names),
        "clearance_m": {key: [len(vals), min(vals)] for key, vals in clearance.items()},
        "head_fraction": {k: [min(v), max(v)] for k, v in heights.items()},
    }
    (W / "verification.json").write_text(json.dumps(output, indent=2))
    print(totals, output["clearance_m"], issues[:8])
    assert not issues and not totals["filled"]


if __name__ == "__main__":
    verify()
