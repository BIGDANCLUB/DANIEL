"""snake timeline. Shares helper modules with ../bus, which read this file as `script`."""

from pathlib import Path
import sys, re, json, wave

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BUS = HERE.parent / "bus"
if str(HERE) in sys.path:
    sys.path.remove(str(HERE))
sys.path.insert(0, str(HERE))
for i, d in enumerate((HERE.parent / "kit", HERE.parent / "elevator", BUS, HERE.parent / "powerline"), 1):  # episode, then shared helpers
    if str(d) not in sys.path:
        sys.path.insert(i, str(d))
import closing

ROOT = HERE.parents[2]
W = ROOT / "_work/mike/snake"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.16, 0.26, 0.34, 0.16, 0.7, 0.3, 0.18, 0.2, 0.2, 0.18, 0.24, 0.24, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("suck", 1, "if"),
    ("dash", 1, "bites"),
    ("sprawl", 1, "want"),
    ("needle", 2, "fangs"),
    ("inside", 2, "the venom"),
    ("pump", 2, "even"),
    ("mozzie", 3, "the"),
    ("trail", 4, "desert"),
    ("reach", 4, "a man"),
    ("fangs", 4, "two"),
    ("mouth", 5, "he sucks"),
    ("belt", 5, "he ties"),
    ("choke", 5, "now the"),
    ("bolt", 5, "so he"),
    ("spread", 5, "but the"),
    ("glasses", 5, "he never"),
    ("hero", 6, "but"),
    ("away", 7, "back"),
    ("dead", 7, "even"),
    ("tight", 8, "take"),
    ("tie", 8, "emily's"),
    ("trap", 8, "when"),
    ("call", 9, "call"),
    ("still", 9, "keep"),
    ("slow", 9, "the less"),
    ("clean", 10, "wash"),
    ("mark", 10, "cover"),
    ("nope", 11, "no belt"),
    ("vial", 11, "only"),
    ("grabs", 11, "it grabs"),
    ("fine", 12, "feel"),
    ("wheel", 12, "and don't"),
    ("help", 13, "get"),
    ("early", 13, "and almost"),
    ("porch", 14, "another day"),
    ("react", 14, "another day"),
    ("chase", 14, "another day"),
    ("catch", 14, "another disaster"),
    ("hug", 14, "always"),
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
    starts[1], starts[2] = 1.15, 2.1  # quick cold open: two mistakes, then he is down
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
