"""All cut points, captions and foley share the aligned Orus clock."""

from script import LINES, words
import numpy as np
from kid import Captions, HERE
import bisect, json

data = json.loads((HERE / "timing.json").read_text())
D = data["duration"]
N = round(30 * D)
rows = data["lines"]
keys = [r["scene"] for r in rows]
starts = [round(30 * r["start"]) for r in rows]
# Cut to the buttons in the gap after "layer". The next two cuts
# land just after "But", and the tuck begins as "decoy" ends.
for name, frame in dict(click=368, fail=800, still=1040, tuck=1280).items():
    starts[keys.index(name)] = frame
starts[0] = 0
starts.append(N)
start = dict(zip(keys, starts))
assert all(
    150 <= n <= 240
    for n in np.diff(
        [start[k] for k in ("leak", "click", "feet", "fail", "still", "tuck")]
    )
)


def sec(key):
    return start[key] / 30


def shot(f):
    i = bisect.bisect_right(starts, f) - 1
    return keys[i], (f - starts[i]) / (starts[i + 1] - starts[i])


tokens = [w for r in rows for w in r["words"]]
assert [w["word"] for w in tokens] == words(" ".join(l["text"] for l in LINES))
# Share a short syllable's deficit between its neighbours.
onsets = np.rint([w["start"] * 30 for w in tokens]).astype(int)
for j in range(5):
    for i in np.where(np.diff(onsets) < 3)[0]:
        a = (onsets[i] + onsets[i + 1] - 3) // 2
        onsets[i : i + 2] = [a, a + 3]
for i in range(1, len(onsets)):
    onsets[i] = max(onsets[i], onsets[i - 1] + 3)
onsets = list(map(int, onsets)) + [N]
onsets[0] = 0
assert min(np.diff(onsets)) >= 3


def intersects(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def captions(img, s, cam, f):
    keep = []
    for name, pts in getattr(s, "protect", []):
        xy = cam.project(pts)
        box = [*xy.min(0), *xy.max(0)]
        if intersects(box, [0, 0, 1080, 1920]):
            keep.append((name, box))
    keep += getattr(s, "safe", [])
    cap = Captions(img, keep)

    def label(text, kind, y, age, rem):
        box = cap.label(text, kind, (512, y), age, rem, max_right=948)
        cap.report[-1]["kind"] = kind
        cap.keep = cap.keep + [(kind, box)]

    for i, l in enumerate(LINES):
        for key, kind in [("heading", "heading"), ("label", "name")]:
            if not l[key]:
                continue
            a, b = starts[i : i + 2]
            if kind == "heading":
                a = max(a, round(30 * rows[i]["start"]))
                b = max(b, a + 49)
            if kind == "name":
                b = (
                    min(b, round(30 * rows[i]["end"]) + 6)
                    if l["scene"] in ("act", "decoy")
                    else b
                )
                a = max(a, b - 48)
                if l["scene"] == "decoy":
                    a += 11
            if a <= f < b:
                label(l[key], kind, 210 if kind == "heading" else 262, f - a, b - f)
    n = bisect.bisect_right(onsets, f) - 1
    if n >= 0:
        label(tokens[n]["word"], "word", 1455, f - onsets[n], onsets[n + 1] - f)
    else:
        n = -1
    return dict(frame=f, scene=shot(f)[0], token=n, labels=cap.report, faces=keep)
