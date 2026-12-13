"""Adapt DH-001 caption scheduling and review sheets to the new voice track."""

import json, bisect, hashlib, importlib.util
from common import *
import compose
import mix

spec = importlib.util.spec_from_file_location("hm_script", HERE / "script.py")
book = importlib.util.module_from_spec(spec)
spec.loader.exec_module(book)
DATA = json.loads((HERE / "timing.json").read_text())
D = DATA["duration"]
ROWS = DATA["lines"]
assert [(l["scene"], l["text"]) for l in ROWS] == [
    (l["scene"], l["text"]) for l in book.LINES
]
assert (
    hashlib.sha256((WORK / "voice/Orus.wav").read_bytes()).hexdigest() == DATA["sha256"]
)
NAMES = [l["scene"] for l in ROWS]
START = [l["start"] for l in ROWS] + [D]
START[0] = 0


def st(key):
    return START[NAMES.index(key)]


def end(key):
    return START[NAMES.index(key) + 1]


def stamp(key, word):
    return ROWS[NAMES.index(key)]["words"][word]["start"]


compose.TIMING = DATA
compose.DURATION = D
compose.WORDS = [w for l in ROWS for w in l["words"]]
compose.ANCHORS = START
compose.slots.cache_clear()


def cue(t):
    i = bisect.bisect_right(START, t) - 1
    return NAMES[i], (t - START[i]) / (START[i + 1] - START[i])


@compose.lru_cache(None)
def schedule(fps):
    if fps != 30:
        return compose.slots(fps)
    # Project desired starts onto nondecreasing (start - 3 * index)
    # by pooling adjacent violators. Split timing adjustments on both sides.
    blocks = []
    for j, word in enumerate(compose.WORDS):
        blocks.append((word["start"] * fps - 1 - 3 * j, 1))
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            b, n = blocks.pop()
            a, m = blocks.pop()
            blocks.append(((a * m + b * n) / (m + n), m + n))
    slots = []
    for value, n in blocks:
        base = max(0, min(round(value), round(D * fps) - 3 * len(compose.WORDS)))
        slots.extend(base + 3 * j for j in range(len(slots), len(slots) + n))
    return slots


# One bite, from the end of "home" to the start of "watch".
BITE_IN = stamp("first", 4) + 0.025
BITE_HIT = round((st("snag") + 0.06) * 30) / 30
BITE_OUT = schedule(30)[sum(len(l["words"]) for l in ROWS[:2]) + 1] / 30


def captions(c, i, fps):
    t = i / fps
    key, u = cue(t)
    row = book.LINES[NAMES.index(key)]
    h = row["heading"]
    label = row["label"]
    age = (t - st(key)) * 30
    remaining = (end(key) - t) * 30
    if key in ("scratch", "arch"):
        age -= 0.425 * 30
    if key == "shop":
        remaining = (stamp("shop", 5) - t) * 30
    if key == "snag":
        age = (t - BITE_OUT) * 30
    if h and age >= 0 and not label and remaining > 0:
        c.label(
            h,
            "heading",
            (540, 194),
            age=max(0, age),
            remaining=remaining,
        )
    if label:
        lines = (
            ["ONE HAMSTER,", "ONE HOME"]
            if key == "solo"
            else ["EXERCISE", "WHEEL"] if key == "exercise" else [label]
        )
        for j, line in enumerate(lines):
            c.label(
                line,
                "name",
                (540, 225 + 105 * j),
                age=age,
                remaining=999,
                max_right=1015,
            )
    slots = schedule(fps)
    index = bisect.bisect_right(slots, i) - 1
    c.label(compose.WORDS[index]["word"], age=(i - slots[index]) * 30 / fps)
    return index
