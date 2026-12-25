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
ROOT = HERE.parents[2]
W = ROOT / "_work/mike/powerline"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.22, 0.26, 0.38, 0.14, 0.8, 0.32, 0.2, 0.26, 0.2, 0.26, 0.2, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("panic", 1, "if"),
    ("claw", 1, "out"),
    ("leap", 1, "want"),
    ("speed", 2, "with"),
    ("roo", 3, "the"),
    ("office", 4, "late"),
    ("snap", 4, "then"),
    ("flicker", 4, "the lights"),
    ("drop", 4, "and the car"),
    ("mash", 5, "he hammers"),
    ("wait", 5, "so he"),
    ("bite", 5, "the brakes"),
    ("slam", 5, "he slams"),
    ("hang", 5, "now the"),
    ("pry", 5, "he pries"),
    ("climb", 5, "and starts"),
    ("slip", 5, "he slips"),
    ("pit", 5, "and under"),
    ("glasses", 5, "he never"),
    ("hero", 6, "but"),
    ("calm", 7, "first"),
    ("cables", 7, "most"),
    ("down", 8, "still"),
    ("flat", 8, "flat"),
    ("cover", 8, "arms"),
    ("odds", 8, "it's no"),
    ("governor", 9, "up top"),
    ("jaws", 9, "and steel"),
    ("between", 10, "it stops"),
    ("toll", 10, "in one"),
    ("alone", 11, "so"),
    ("alarm", 11, "he hits"),
    ("phone", 11, "picks"),
    ("back", 11, "and waits"),
    ("dial", 11, "no answer"),
    ("stay", 12, "then"),
    ("rescue", 12, "until"),
    ("porch", 13, "another day"),
    ("react", 13, "another day"),
    ("chase", 13, "another day"),
    ("catch", 13, "another disaster"),
    ("hug", 13, "always"),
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
