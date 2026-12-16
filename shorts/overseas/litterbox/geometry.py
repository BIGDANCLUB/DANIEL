"""Penetration test for the cat mesh against the hard parts of the tray and room."""

from collections import defaultdict

import numpy as np

from film import COUNT, SCENES, Pool, W, beat, json
from stage import scene


def collision(i):
    j, u = beat(i)
    c = SCENES[j]
    s, _cam, _fx = scene(c, u, i / 30)
    if not hasattr(s, "animal"):
        return i, {}
    p = s.animal
    x, y, z = p.T
    hit = {"floor": float(max(0, -z.min()))}
    if c not in ("dinner", "far", "hurry", "pause", "away"):
        box = (
            (0.225, 0.24, 0.055)
            if c in ("front", "back", "stuck")
            else (0.69, 0.495, 0.106)
        )
        a, b, h = box
        # Signed distance to a rounded rectangle in plan. The rolled lip
        # extends 11 mm outside and 20 mm inside the nominal edge.
        xx = np.abs(x) - a / 2 + 0.042
        yy = np.abs(y) - b / 2 + 0.042
        dist = (
            np.hypot(np.maximum(xx, 0), np.maximum(yy, 0))
            + np.minimum(0, np.maximum(xx, yy))
            - 0.042
        )
        inside = np.minimum(0.011 - dist, dist + 0.020)
        hit["rim"] = float(max(0, np.minimum(inside, h - z).max()))
        hit["base"] = float(max(0, np.minimum(-dist, 0.017 - z).max()))
    if c in ("pause", "away"):
        hit["jamb"] = float(
            max(0, np.minimum(abs(x) - 0.262, 0.031 - abs(y - 0.009)).max())
        )
    if c in (
        "front",
        "stuck",
        "back",
        "turn",
        "spin",
        "bolt",
        "paws",
        "four",
        "inside",
        "size",
        "scent",
        "clean",
        "sniff",
        "sneeze",
        "again",
        "enter",
        "depth",
        "dig",
        "cover",
        "sound",
        "scrape",
        "thin",
    ):
        hit["washer"] = float(
            max(
                0,
                np.minimum(0.31 - abs(x + 0.218), y - 0.281).max(),
                np.minimum(0.242 - np.hypot(x + 0.218, z - 0.347), y - 0.252).max(),
                np.minimum(0.19 - np.hypot(x + 0.218, z - 0.347), y - 0.215).max(),
            )
        )
    if c in (
        "far",
        "hurry",
        "near",
        "extra",
        "tail",
        "quiet",
        "today",
        "simple",
        "different",
        "stop",
        "vet",
        "distant",
        "slow",
        "dig2",
        "cover2",
        "checksize",
        "dinner",
    ):
        hit["wall"] = float(max(0, y.max() - 0.477, -0.526 - x.min()))
    if c in ("pause", "away"):
        hit["wall"] = float(max(0, y.max() - 0.477))
    if c in (
        "front",
        "back",
        "stuck",
        "length",
        "turn",
        "size",
        "sniff",
        "sneeze",
        "again",
        "enter",
        "scent",
        "sound",
        "scrape",
        "thin",
        "dig",
        "cover",
        "depth",
        "paws",
        "four",
        "inside",
        "clean",
        "spin",
        "bolt",
        "rattle",
        "dinner",
    ):
        cx, cy = (0.119, 0) if c == "dinner" else (0.454, 0.435 if c == "rattle" else 0)
        for k in [-0.107, 0.111]:
            hit["dish" + str(k)] = float(
                max(
                    0, np.minimum(0.089 - np.hypot(x - cx, y - cy - k), 0.061 - z).max()
                )
            )
    return i, hit


if __name__ == "__main__":
    import sys

    issues = defaultdict(list)
    totals = defaultdict(float)
    with Pool(4) as pool:
        for i, r in pool.imap(
            collision,
            range(0, COUNT, int(sys.argv[1]) if len(sys.argv) > 1 else 1),
            chunksize=8,
        ):
            for k, h in r.items():
                totals[k] = max(totals[k], h)
                if h > 0.002:
                    issues[SCENES[beat(i)[0]] + "_" + k].append([i, round(h, 5)])
    print(totals)
    for k, v in issues.items():
        print(k, len(v), v[0], v[-1], max(v, key=lambda q: q[1]))
    (W / "geometry.json").write_text(
        json.dumps(
            {
                "step": int(sys.argv[1]) if len(sys.argv) > 1 else 1,
                "frames": COUNT,
                "max_depth": totals,
                "issues": issues,
            },
            indent=2,
        )
    )
