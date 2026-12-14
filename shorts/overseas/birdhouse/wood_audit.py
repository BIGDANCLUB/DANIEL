"""Measure near-black coverage in the visible interiors of the boards at 1080p."""

import csv
import json
from multiprocessing import Pool
import numpy as np
from PIL import Image
from film_bh import COUNT, FRAMES, SCENES, beat, scene
from wood_bh import FIX, LIB, board_ids
from look import ptr
from itertools import groupby
import sys

MASKS = FIX / "masks"
MASKS.mkdir(exist_ok=True)


def mask(i):
    j, u = beat(i)
    s, cam, _ = scene(SCENES[j], u, i / 30)
    ids = board_ids(s)
    m = np.zeros((1920, 1080), np.uint8)
    # Encode board IDs in a visibility-only pass. Occluders still write depth.
    if ids:
        for key, faces in enumerate(s.faces, 1):
            faces[:, 3] = key if faces[0, 3] in ids else 0
        v, f, _ = s.arrays()
        camera = np.asarray(cam.data(1080 / cam.span), np.float32)
        LIB.wood_mask(ptr(v), len(v), ptr(f), len(f), ptr(camera), 1080, 1920, ptr(m))
    return m


def measure(task):
    i, version = task
    p = (FIX / "v1" if version == "before" else FRAMES) / f"{i:06}"
    meta = json.loads(p.with_suffix(".json").read_text())
    cache = MASKS / f"{i:06}.npy"
    # Only the chick geometry changed between versions. Re-project it for v2.
    if cache.exists() and (
        version == "before" or meta["scene"] not in ("hatch", "safe")
    ):
        m = np.unpackbits(np.load(cache)).reshape(1920, 1080)
    else:
        m = mask(i)
        for label in meta["labels"]:
            x, y, r, b = map(round, label["peak"])
            m[max(0, y - 12) : b + 13, max(0, x - 12) : r + 13] = 0
        if version == "before":
            np.save(cache, np.packbits(m))
    rgb = np.asarray(Image.open(p.with_suffix(".png")).convert("RGB"))
    filled = np.zeros(1, np.int32)
    count = LIB.black_pixels(ptr(m), ptr(rgb), 1080, 1920, ptr(filled))
    n = int(np.count_nonzero(m))
    return (i, meta["scene"], count, n, count / n if n else 0, int(filled[0]))


def ranges(ids):
    for _, items in groupby(enumerate(ids), lambda q: q[1] - q[0]):
        a = [i for _, i in items]
        yield str(a[0]) if len(a) == 1 else f"{a[0]}–{a[-1]}"


def flagged(row):
    return row[5] > 0


def summary(rows):
    for scene, items in groupby(rows, lambda r: r[1]):
        items = list(items)
        hits = [r[0] for r in items if flagged(r)]
        if hits:
            print(
                scene,
                len(hits),
                ",".join(ranges(hits)),
                "max",
                max(r[2] for r in items),
                "min",
                min(r[2] for r in items if flagged(r)),
            )
    print(
        len(rows),
        "frames",
        sum(flagged(r) for r in rows),
        "hits",
        sum(r[2] for r in rows),
        sum(r[3] for r in rows),
    )


def write_csv(version, rows):
    with (FIX / f"{version}.csv").open("w") as stream:
        out = csv.writer(stream)
        out.writerow(
            [
                "frame",
                "scene",
                "raw_dark",
                "surface",
                "raw_ratio",
                "dark_fill",
                "fill_ratio",
                "flag",
            ]
        )
        for row in rows:
            out.writerow([*row, row[5] / row[3] if row[3] else 0, int(flagged(row))])


if __name__ == "__main__":
    version = sys.argv[1]
    assert version in ("before", "after")
    nums = list(map(int, sys.argv[2:])) or range(COUNT)
    with Pool(4) as pool:
        rows = []
        for row in pool.imap(measure, ((i, version) for i in nums), chunksize=3):
            rows.append(row)
            if len(nums) < 100:
                print(row)
            if len(rows) % 300 == 0:
                print(len(rows), flush=True)
    if len(nums) == COUNT:
        (FIX / f"{version}.json").write_text(json.dumps(rows, indent=1))
        write_csv(version, rows)
    summary(rows)
    if version == "after" and any(map(flagged, rows)):
        sys.exit(1)
