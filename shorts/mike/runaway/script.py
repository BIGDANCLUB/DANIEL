"""runaway timeline. Shares helper modules with ../bus, which read this file as `script`."""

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
for d in ("powerline", "ditching", "snake"):  # sets and people borrowed from earlier episodes, looked up last
    if str(HERE.parent / d) not in sys.path:
        sys.path.append(str(HERE.parent / d))
import closing

ROOT = HERE.parents[2]
W = ROOT / "_work/mike/runaway"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.16, 0.26, 0.36, 0.16, 0.75, 0.3, 0.22, 0.24, 0.24, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("floor", 1, "if"),
    ("pumps", 1, "if"),
    ("flip", 1, "if"),
    ("out", 1, "if"),
    ("weaker", 2, "on most"),
    ("booster", 2, "the power"),
    ("gone", 2, "floor it"),
    ("burns", 2, "pump it"),
    ("tortoise", 3, "the"),
    ("highway", 4, "sunny"),
    ("mats", 4, "a man"),
    ("passing", 5, "he pulls"),
    ("stuck", 5, "and the"),
    ("needle", 5, "eighty"),
    ("pump", 5, "he pumps"),
    ("brick", 5, "now it"),
    ("kill", 5, "he kills"),
    ("heavy", 5, "and loses"),
    ("reach", 5, "he looks"),
    ("curve", 5, "one second"),
    ("glasses", 5, "he never"),
    ("hero", 6, "but"),
    ("press", 7, "hit"),
    ("hold", 7, "and keep"),
    ("neutral", 7, "now shift"),
    ("scream", 7, "the engine"),
    ("gears", 7, "it's not"),
    ("hazards", 8, "hazards"),
    ("shoulder", 8, "steer"),
    ("halt", 8, "brake all"),
    ("off", 8, "engine off"),
    ("feeds", 8, "it powers"),
    ("dont", 9, "and don't"),
    ("hundred", 9, "at seventy"),
    ("stopped", 10, "stopped"),
    ("tow", 10, "call"),
    ("stack", 10, "and never"),
    ("hook", 10, "one mat"),
    ("recall", 10, "loose"),
    ("millions", 10, "recalls"),
    ("porch", 11, "another day"),
    ("react", 11, "another day"),
    ("chase", 11, "another day"),
    ("catch", 11, "another disaster"),
    ("hug", 11, "always"),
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
    starts[1:4] = 1.0, 1.79, 2.67  # loud cold open (kickoff.py)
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
