"""bees timeline. Shares helper modules with ../bus, which read this file as `script`."""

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
for d in ("runaway", "powerline", "ditching", "snake"):  # sets and people borrowed from earlier episodes, looked up last
    if str(HERE.parent / d) not in sys.path:
        sys.path.append(str(HERE.parent / d))
import closing

ROOT = HERE.parents[2]
W = ROOT / "_work/mike/bees"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.16, 0.26, 0.36, 0.16, 0.75, 0.3, 0.22, 0.24, 0.22, 0.22, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("swarm", 1, "if"),
    ("flail", 1, "if"),
    ("dive", 1, "if"),
    ("gulp", 1, "if"),
    ("out", 1, "if"),
    ("breath", 2, "you can"),
    ("wait", 2, "they can"),
    ("face", 2, "come up"),
    ("duck", 3, "the"),
    ("yard", 4, "saturday"),
    ("mower", 4, "a man"),
    ("sting", 5, "one bee"),
    ("scent", 5, "and leaves"),
    ("banana", 5, "like ripe"),
    ("hive", 5, "it tells"),
    ("swat", 5, "he swats"),
    ("thousands", 5, "now there"),
    ("dives", 5, "so he"),
    ("count", 5, "ten"),
    ("still", 5, "they're"),
    ("air", 5, "and he has"),
    ("glasses", 5, "he never"),
    ("hero", 6, "but"),
    ("go", 7, "run"),
    ("line", 7, "in a straight"),
    ("noswat", 7, "don't"),
    ("shirt", 7, "pull"),
    ("eyes", 7, "but keep"),
    ("yards", 8, "don't"),
    ("quarter", 8, "they can"),
    ("inside", 8, "get inside"),
    ("shut", 8, "shut"),
    ("few", 9, "a few will"),
    ("better", 9, "a few is"),
    ("pulse", 10, "now"),
    ("tweezers", 10, "don't"),
    ("scrape", 10, "scrape"),
    ("back", 11, "someone"),
    ("yell", 11, "yell"),
    ("call", 11, "and call"),
    ("throat", 11, "trouble"),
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
    starts[1:5] = 0.65, 1.3, 2.0, 2.7  # loud cold open (kickoff.py)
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
