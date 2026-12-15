"""Preview full-resolution projection bounds and detect violations across saved frames."""

from collections import defaultdict

from film import START, Pool, draw


def sample(i):
    _, r = draw(i, layout=True)
    risks = [x for item in r["labels"] for x in item["risks"]]
    for h in r["heads"]:
        if min(h[0], 1080 - h[2], h[1], 1920 - h[3]) < 0:
            risks.append("crop")
    for k, gaps in r["checks"].items():
        if min(gaps) < 0:
            risks.append(k)
    return r["scene"], i, risks


def scan(indices):
    issues = defaultdict(list)
    with Pool(4) as pool:
        for c, i, r in pool.imap_unordered(sample, indices, chunksize=3):
            for k in r:
                issues[c, k].append(i)
    for key, ii in sorted(issues.items()):
        print(key, min(ii), max(ii), len(ii))


if __name__ == "__main__":
    import sys

    a, b, step = map(int, sys.argv[1:])
    scan(range(START[a], START[b], step))
