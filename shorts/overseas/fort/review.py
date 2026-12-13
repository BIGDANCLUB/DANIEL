"""Cast changes and sample repeatability tests, separate from final delivery audits."""

import argparse
from PIL import Image
import numpy as np
from kid import W, palette
from props import overlay
import json
from timeline import N, captions, shot, starts
from shots import scene
from film import draw, paths, risks


def rig(k, f):
    s, c = scene(f, k)
    v, tri, m = s.arrays()
    assert np.isfinite(v).all() and np.isfinite(m).all()
    assert tri[:, :3].min() >= 0 and tri[:, :3].max() < len(v)
    assert tri[:, 3].min() > 0 and tri[:, 3].max() < len(m)
    img = Image.new("RGB", (108, 192))
    overlay(img, s, c)
    meta = captions(img, s, c, f)
    return dict(style=k, frame=f, scene=shot(f)[0], points=len(v), risks=risks(meta))


def rigs():
    results = [
        rig(k, f)
        for k in palette
        for a, b in zip(starts[:-1], starts[1:])
        for f in [a, (a + b) // 2, b - 1]
    ]
    (W / "casts.json").write_text(json.dumps(results, indent=1))
    print(
        "cast samples",
        len(results),
        "warnings",
        [item for item in results if item["risks"]],
        flush=True,
    )


def repeat():
    tests = [
        0,
        44,
        87,
        148,
        261,
        388,
        516,
        590,
        633,
        705,
        772,
        825,
        946,
        1080,
        1140,
        1228,
        1270,
        1315,
        1340,
        1398,
        1430,
        1525,
        1589,
        1650,
        1705,
        N - 1,
    ]
    checked = []
    for f in tests:
        img, meta = draw(f, 1260)
        path, log = paths(f)
        assert np.array_equal(np.asarray(img), np.asarray(Image.open(path))), f
        assert json.loads(json.dumps(meta)) == json.loads(log.read_text()), f
        checked.append(f)
    (W / "repeated.json").write_text(json.dumps(checked))
    print("identical RGB and labels", len(checked))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--casts", action="store_true")
    parser.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    if args.casts:
        rigs()
    if args.repeat:
        repeat()
