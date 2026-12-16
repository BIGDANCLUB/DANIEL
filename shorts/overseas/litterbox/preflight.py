"""Test the caption collision volumes before the production pass."""

import json
import sys
from collections import defaultdict

from film import SCENES, START, Pool, W, beat, draw


def check(i):
    _, r = draw(i, 108, layout=True)
    issues = [q["text"] + "+" + ",".join(q["risks"]) for q in r["labels"] if q["risks"]]
    for a, b, x, y in r["heads"]:
        if min(a, b, 1080 - x, 1920 - y) < 0:
            issues.append("crop")
    for name, vals in r["checks"].items():
        if min(vals) < 0:
            issues.append(name)
    return i, issues


if __name__ == "__main__":
    res = defaultdict(list)
    with Pool(4) as p:
        for i, issues in p.imap(
            check,
            [
                i
                for i in range(0, START[-1], int(sys.argv[1]))
                if len(sys.argv) < 3 or SCENES[beat(i)[0]] in sys.argv[2:]
            ],
        ):
            for name in issues:
                res[SCENES[beat(i)[0]] + ":" + name].append(i)
    for k, v in res.items():
        print(k, len(v), min(v), max(v))
    (W / "preflight.json").write_text(json.dumps(res, indent=2))
