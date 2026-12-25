"""skydive timeline. Shares helper modules with ../bus, which read this file as `script`."""

from pathlib import Path
import sys, re, json, wave

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BUS = HERE.parent / "bus"
if str(HERE) in sys.path:
    sys.path.remove(str(HERE))
sys.path.insert(0, str(HERE))
for i, d in enumerate((HERE.parent / "kit", HERE.parent / "elevator", BUS), 1):  # episode, then shared helpers
    if str(d) not in sys.path:
        sys.path.insert(i, str(d))
ROOT = HERE.parents[2]
W = ROOT / "_work/mike/skydive"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.24, 0.3, 0.38, 0.14, 0.8, 0.34, 0.24, 0.24, 0.24, 0.26, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("yank", 1, "if"),
    ("spin", 1, "doesn't"),
    ("flop", 1, "want"),
    ("fall", 2, "you fall"),
    ("octo", 3, "the"),
    ("door", 4, "sunny"),
    ("pull", 4, "he pulls"),
    ("knot", 4, "and his"),
    ("tug", 5, "he yanks"),
    ("whirl", 5, "it spins"),
    ("dial", 5, "and he never"),
    ("spare", 5, "then he"),
    ("wrap", 5, "the two"),
    ("glasses", 5, "he never made"),
    ("hero", 6, "but"),
    ("check", 7, "first"),
    ("limit", 7, "new"),
    ("judge", 8, "is it"),
    ("throw", 8, "so he"),
    ("loose", 8, "one"),
    ("clear", 8, "now"),
    ("second", 9, "then"),
    ("open", 9, "that's"),
    ("rigger", 9, "by law"),
    ("once", 10, "in one"),
    ("backup", 10, "and if"),
    ("glide", 11, "he steers"),
    ("land", 11, "feet"),
    ("porch", 12, "another day"),
    ("react", 12, "another day"),
    ("chase", 12, "another day"),
    ("catch", 12, "another disaster"),
    ("hug", 12, "always"),
]


def index(p, key):
    a, b = words(LINES[p - 1]), words(key)
    return next(i for i in range(len(a)) if a[i : i + len(b)] == b)


def when(p, key):
    return ROWS[p - 1][index(p, key)][1]


def load():
    global DATA, ROWS, END, SHOTS
    DATA = json.loads(TIMING.read_text())
    ROWS = [r["words"] for r in DATA["paragraphs"]]
    END = DATA["duration"]
    starts = [when(p, k) for _, p, k in CUTS] + [END]
    starts[0] = 0
    starts[1], starts[2] = 1.12, 2.02  # quick cold open: two mistakes, then he is down
    starts[-6] -= 3.2
    starts[-4] -= 0.45
    starts[-5] = starts[-4] - 1.5
    SHOTS = {n: (a, b) for (n, _, _), a, b in zip(CUTS, starts, starts[1:])}
    assert min(b - a for a, b in SHOTS.values()) > 0.2


def shot(t):
    return next(k for k, (a, b) in SHOTS.items() if a <= t < b)


if TIMING.exists():
    load()
    if __name__ == "__main__":
        for n, (a, b) in SHOTS.items():
            print(f"{n:9} {a:6.2f} {b-a:5.2f}")
        print(END)
