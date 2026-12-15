"""Summarize committed frames only. Safe when the renderer is running."""

import json
import shutil
from collections import Counter, defaultdict

from bunny import FRAMES, W


def status():
    issues = defaultdict(list)
    surfaces = Counter()
    made = Counter()
    total = 0
    for path in sorted(FRAMES.glob("??????.json")):
        png = path.with_suffix(".png")
        if not png.exists():
            continue
        total += png.stat().st_size
        r = json.loads(path.read_text())
        c = r["scene"]
        i = int(path.stem)
        made[c] += 1
        for k, n in zip(["dark", "area", "fill"], r["audit"]):
            surfaces[k] += n
        if r["audit"][-1]:
            issues[c, "black"].append(i)
        for l in r["labels"]:
            for name in l["risks"]:
                issues[c, name].append(i)
        for h in r["heads"]:
            if min(h[0], 1080 - h[2], h[1], 1920 - h[3]) < 0:
                issues[c, "crop"].append(i)
        for key, gaps in r["checks"].items():
            if min(gaps) < 0:
                issues[c, key].append(i)
    print(
        sum(made.values()),
        list(made.items())[-2:],
        round(total / 1e6),
        "MB",
        round(shutil.disk_usage(W).free / 1e9, 2),
        "GB free",
        surfaces,
    )
    for k, ids in issues.items():
        print(k, min(ids), max(ids), len(ids))
    return issues


if __name__ == "__main__":
    status()
