from film import *
from collections import defaultdict


def sample(i):
    _, r = draw(i)
    return i, r


if __name__ == "__main__":
    import sys

    stride = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    issues = defaultdict(list)
    with Pool(4) as pool:
        for i, r in pool.imap_unordered(
            sample,
            sorted(
                set(range(0, COUNT, stride))
                | set(START[:-1])
                | {j - 1 for j in START[1:]}
            ),
        ):
            for k, v in r["checks"].items():
                if min(v) < 0:
                    issues[k, r["scene"]].append(min(v))
            for l in r["labels"]:
                if l["risks"]:
                    issues[l["text"], r["scene"]].append(i)
            if r["audit"][2]:
                issues["black", r["scene"]].append(i)
    print({k: (len(v), min(v)) for k, v in issues.items()})
