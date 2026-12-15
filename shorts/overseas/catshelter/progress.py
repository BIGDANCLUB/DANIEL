"""Read the sidecars already committed by film.py, including partial renders."""

import json
import shutil
from collections import Counter

from cat import FRAMES, W


def inspect():
    frames = sorted(int(p.stem) for p in FRAMES.glob("??????.png"))
    print(
        "frames", len(frames), "available GB", round(shutil.disk_usage(W).free / 1e9, 3)
    )
    issues = Counter()
    area = dark = 0
    for i in frames:
        r = json.loads((FRAMES / f"{i:06}.json").read_text())
        a, n, f = r["audit"]
        area += n
        dark += a
        if f:
            issues[(r["scene"], "dark")] += 1
        for l in r["labels"]:
            if l["risks"] or l["peak"][2] > 950.4 or l["peak"][3] > 1497.6:
                issues[(r["scene"], l["text"])] += 1
        for x, y, b, d in r["heads"]:
            if x < 0 or y < 0 or b > 1080 or d > 1920:
                issues[(r["scene"], "head cut")] += 1
    print("area", area, "dark including flecks", dark, issues)


if __name__ == "__main__":
    inspect()
