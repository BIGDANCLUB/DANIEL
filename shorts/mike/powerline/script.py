"""powerline timeline. Shares helper modules with ../bus, which read this file as `script`."""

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
import closing

ROOT = HERE.parents[2]
W = ROOT / "_work/mike/powerline"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.22, 0.26, 0.38, 0.14, 0.8, 0.32, 0.22, 0.24, 0.24, 0.22, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("out", 1, "if"),
    ("jolt", 1, "falls"),
    ("down", 1, "want"),
    ("rings", 2, "the ground"),
    ("legs", 2, "one step"),
    ("flamingo", 3, "the"),
    ("pole", 4, "stormy"),
    ("drop", 4, "and a power"),
    ("listen", 5, "he waits"),
    ("open", 5, "he opens"),
    ("foot", 5, "and puts"),
    ("wire", 5, "now he"),
    ("neighbor", 5, "a neighbor"),
    ("close", 5, "one step"),
    ("glasses", 5, "they never"),
    ("hero", 6, "but"),
    ("stays", 7, "he stays"),
    ("tires", 7, "it's not"),
    ("shell", 7, "the current"),
    ("call", 8, "he calls"),
    ("yell", 8, "he yells"),
    ("silent", 8, "and he treats"),
    ("smoke", 9, "then"),
    ("both", 9, "if he"),
    ("cross", 9, "so he"),
    ("jump", 9, "and jumps"),
    ("land", 10, "he lands"),
    ("shuffle", 10, "he shuffles"),
    ("ruler", 10, "for at"),
    ("crew", 11, "he stays"),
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
    starts[1], starts[2] = 1.15, 2.2  # quick cold open: two mistakes, then he is down
    starts[-6:-1] = closing.starts(END)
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
