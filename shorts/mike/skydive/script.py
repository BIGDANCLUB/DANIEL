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
    ("plunge", 6, "the ground"),
    ("slam", 6, "and he"),
    ("glasses", 7, "he never made"),
    ("hero", 8, "but"),
    ("calm", 9, "he doesn't"),
    ("two", 9, "he's wearing"),
    ("check", 10, "first"),
    ("limit", 10, "new"),
    ("judge", 11, "is it"),
    ("clean", 12, "his spare"),
    ("whatif", 12, "but if"),
    ("order", 12, "so"),
    ("handles", 13, "one"),
    ("throw", 15, "so he"),
    ("rings", 16, "the straps"),
    ("loose", 16, "and the whole"),
    ("clear", 17, "now"),
    ("ready", 18, "yes"),
    ("second", 19, "then"),
    ("open", 19, "that's"),
    ("rigger", 19, "by law"),
    ("once", 20, "in one"),
    ("backup", 20, "and if"),
    ("glide", 21, "he steers"),
    ("land", 21, "feet"),
    ("porch", 22, "another day"),
    ("react", 22, "another day"),
    ("chase", 22, "another day"),
    ("catch", 22, "another disaster"),
    ("hug", 22, "always"),
]
# Redrawn for version 2. Everything else keeps its finished cut.
FRESH = ("flop", "plunge", "slam", "calm", "two", "clean", "whatif", "order", "handles", "rings", "loose", "ready")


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
