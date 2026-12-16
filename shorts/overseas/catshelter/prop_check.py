"""Find visible subtitle overlaps with hand props in the retimed animation."""

from film import COUNT, SCENES, SLOTS, WORDS, W, beat

# isort: split

import bisect
import json
from collections import Counter
from functools import wraps
from unittest.mock import patch

import numpy as np
from PIL import Image

import stage
from titles import Captions

SHOTS = {
    "cut",
    "inner",
    "soft",
    "damp",
    "drops",
    "soggy",
    "squish",
    "beads",
    "flood",
    "lift",
    "tie",
    "flap",
    "bowl",
    "spill",
    "out",
    "water",
    "perfect",
    "morning",
    "tracks",
    "pull",
    "reveal",
    "open",
    "move",
    "sun",
    "wall",
    "gap",
    "today",
    "checkbase",
}


def track(fn):
    @wraps(fn)
    def tracked(s, *args, **kw):
        start = len(s.verts)
        value = fn(s, *args, **kw)
        if not hasattr(s, "props"):
            s.props = []
        for v, f in zip(s.verts[start:], s.faces[start:]):
            # Exclude the removable plastic panel.
            if f[0, 3] not in getattr(s, "boards", set()):
                s.props.append((fn.__name__, v[:, :3]))
        return value

    return tracked


def inspect(i):
    j, u = beat(i)
    name = SCENES[j]
    s, cam, _ = stage.scene(name, u, i / 30)
    idx = bisect.bisect_right(SLOTS, i) - 1
    text = WORDS[idx]["word"]
    age = i - SLOTS[idx]
    label = Captions(Image.new("RGB", (108, 192)))
    left, top, right, bottom = label.label(
        text, "word", (531, 1450), age=age, max_right=948
    )
    mask = None
    hits = set()
    for kind, part in getattr(s, "props", []):
        xy = cam.project(part)
        x, y = xy.min(axis=0) - 4
        r, b = xy.max(axis=0) + 4
        if y > bottom or x > right or r < left or b < top:
            continue
        if mask is None:
            full = Captions(Image.new("RGB", (1080, 1920)))
            full.label(text, "word", (531, 1450), age=age, max_right=948)
            mask = np.asarray(full.image)[:, :, 0] > 7
        if np.any(mask[max(0, int(y)) : int(b) + 1, max(0, int(x)) : int(r) + 1]):
            hits.add(kind)
    return name, sorted(hits), text


def main():
    samples = Counter()
    flags = []
    with patch.multiple(
        stage,
        **{
            name: track(getattr(stage, name))
            for name in ("gloved_cut", "deep_bowl", "glove", "liquid")
        }
    ):
        for i in range(COUNT):
            if SCENES[beat(i)[0]] not in SHOTS:
                continue
            scene, hits, text = inspect(i)
            samples[scene] += 1
            if hits:
                flags.append((i, scene, hits, text))
    data = {"frames": sum(samples.values()), "by_scene": samples, "candidates": flags}
    (W / "props.json").write_text(json.dumps(data, indent=2))
    print(
        sum(samples.values()),
        "frames;",
        len(flags),
        "candidates",
        Counter(f[1] for f in flags),
    )
    assert not flags, flags[:10]


if __name__ == "__main__":
    main()
