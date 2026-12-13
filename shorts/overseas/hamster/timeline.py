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
    if h and age >= 0:
        c.label(
            h,
            "heading",
            (540, 249 if key != "bigger" else 202),
            age=max(0, age),
            remaining=remaining,
        )
    if label:
        c.label(
            label,
            "name",
            (
                540,
                (
                    305
                    if key == "bigger"
                    else 341 if key in ("paper", "solid", "hide", "toys") else 402
                ),
            ),
            age=age,
            remaining=remaining,
        )
    slots = compose.slots(fps)
    index = bisect.bisect_right(slots, i) - 1
    c.label(compose.WORDS[index]["word"], age=(i - slots[index]) * 30 / fps)
    return index
