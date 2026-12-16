"""Read-only summary of completed frame pairs and the space used for LB-007."""

import json
from collections import Counter

from film import COUNT
from studio import FRAMES, OUT, W


def progress():
    files = [p for p in FRAMES.glob("??????.json") if p.with_suffix(".webp").is_file()]
    print(len(files), "/", COUNT)
    counts = Counter()
    for f in files:
        data = json.loads(f.read_text())
        for item in data["labels"]:
            for risk in item["risks"]:
                counts[(data["scene"], risk)] += 1
        for a, b, x, y in data["heads"]:
            if min(a, b, 1080 - x, 1920 - y) < 0:
                counts[(data["scene"], "crop")] += 1
        if data["audit"][2]:
            counts[(data["scene"], "black")] += 1
    print(counts)
    total = 0
    for p in [FRAMES, W, OUT]:
        paths = (
            p.rglob("*")
            if p != OUT
            else [*OUT.glob("lb_*.jpg"), *OUT.glob("LB-007*.mp4")]
        )
        used = sum(f.stat().st_blocks * 512 for f in paths if f.exists())
        print(p.name, round(used / 1e6, 2), "MB")
        total += used
    print("total", round(total / 1e6, 2), "MB")
    assert total <= 2500000000


if __name__ == "__main__":
    progress()
