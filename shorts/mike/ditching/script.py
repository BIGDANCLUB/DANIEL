"""ditching timeline. Shares helper modules with ../bus, which read this file as `script`."""

from pathlib import Path
import sys, re, json, wave

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BUS = HERE.parent / "bus"
if str(HERE) in sys.path:
    sys.path.remove(str(HERE))
sys.path.insert(0, str(HERE))
for i, d in enumerate((HERE.parent / "kit", HERE.parent / "elevator", BUS, HERE.parent / "skydive"), 1):  # episode, then shared helpers
    if str(d) not in sys.path:
        sys.path.insert(i, str(d))
import closing

ROOT = HERE.parents[2]
W = ROOT / "_work/mike/ditching"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
TIMING = HERE / "timing.json"


def words(t):
    return re.findall("[a-z]+(?:'[a-z]+)?", t.lower().replace("’", "'").replace("911", "nine one one"))


# Seconds of silence after each paragraph. The long one carries the wordless reunion.
GAPS = [0.16, 0.26, 0.36, 0.14, 0.7, 0.3, 0.2, 0.24, 0.2, 0.22, 3.75, 1.9]

# shot, paragraph, first word(s)
CUTS = [
    ("slam", 1, "if"),
    ("burst", 1, "if"),
    ("swept", 1, "if"),
    ("bang", 1, "if"),
    ("limp", 1, "if"),
    ("notin", 2, "not"),
    ("cross", 2, "the water"),
    ("under", 2, "and the way"),
    ("puffer", 3, "the"),
    ("sleep", 4, "row"),
    ("engines", 4, "then"),
    ("sea", 4, "and the ocean"),
    ("tab", 5, "he pulls"),
    ("bag", 5, "he stands"),
    ("impact", 5, "the plane"),
    ("flood", 5, "water"),
    ("ceiling", 5, "and lifts"),
    ("door", 5, "he can see"),
    ("cant", 5, "he kicks"),
    ("air", 5, "and he runs"),
    ("glasses", 5, "he never"),
    ("hero", 6, "but"),
    ("count", 7, "before"),
    ("ahead", 7, "in front"),
    ("dark", 7, "when it"),
    ("vest", 8, "put"),
    ("belt", 8, "now"),
    ("hips", 8, "low"),
    ("brace", 8, "head down"),
    ("comoros", 9, "in nineteen"),
    ("vests", 9, "reports"),
    ("unbelt", 10, "when"),
    ("seats", 10, "count"),
    ("sill", 10, "step out"),
    ("swim", 11, "you're out"),
    ("cold", 11, "cold"),
    ("raft", 11, "so get"),
    ("boats", 11, "and stay"),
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
    starts[1:5] = 0.65, 1.45, 2.15, 2.85  # loud cold open (kickoff.py): crash, mistake, tumble, ceiling, still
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
