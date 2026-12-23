from pathlib import Path
import sys, re

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W = ROOT / "_work/mike/bus"
W.mkdir(exist_ok=True, parents=True)
LINES = (HERE / "transcript.txt").read_text().splitlines()
assert len(LINES) == 18


def words(t):
    return re.findall(
        "[a-z]+(?:'[a-z]+)?",
        t.lower()
        .replace("’", "'")
        .replace("911", "nine one one")
        .replace("77%", "seventy seven percent")
        .replace("seatbelt", "seat belt")
        .replace("aaa's", "triple a's"),
    )


import wave, json

TIMING = HERE / "timing.json"
EXIT_PAUSE = 0.84
GAPS = [
    0.15,
    0.19,
    0.31,
    0.12,
    0.55,
    0.24,
    0.22,
    0.21,
    0.19,
    0.89 - EXIT_PAUSE,
    0.2,
    0.16,
    0.16,
    0.16,
    0.19,
    0.23,
    3.55,
    1.875,
]
SLIDE_PAUSE = 1.125
BEATS = {4: ("flames", SLIDE_PAUSE), 10: ("push", EXIT_PAUSE)}
BEAT_TOTAL = sum(delay for key, delay in BEATS.values())


def save_timing(marks, mode, rate):
    rows = []
    t = 0.0
    for n, (a, delay) in enumerate(zip(marks, GAPS), 1):
        assert [w for w, *_ in a] == words(LINES[n - 1])
        rows.append(dict(p=n, words=[[w, round(t + s, 4), round(t + e, 4)] for w, s, e in a]))
        t += a[-1][-1] + delay
    assert len(rows) == 18 and 100 <= t <= 105
    tmp = TIMING.with_suffix(".new")
    tmp.write_text(
        json.dumps(
            dict(mode=mode, reference_wps=rate, duration=round(t, 4), paragraphs=rows), indent=1
        )
        + "\n"
    )
    tmp.replace(TIMING)


def provisional():
    with wave.open(str(W / "speech/Charon.wav")) as f:
        speed = len(words(LINES[5])) * f.getframerate() / f.getnframes()
    marks = []
    for i, line in enumerate(LINES):
        ws = words(line)
        weights = [0.53 + 0.116 * len(w) for w in ws]
        d = (len(ws) / speed + (0.65 if i == 17 else 0)) / sum(weights)
        t = 0
        a = []
        for w, k in zip(ws, weights):
            if i + 1 in BEATS and w == BEATS[i + 1][0]:
                t += BEATS[i + 1][1]
            a.append((w, t, t + d * k))
            t += d * k
        marks.append(a)
    # A scratch estimate must never displace the word timings used by the
    # approved, already captioned source clips.
    if TIMING.exists() and json.loads(TIMING.read_text())["mode"] == "recorded":
        raise SystemExit("Recorded timing is in use.")
    save_timing(marks, "provisional", speed)


# Words specify the edit boundaries. Add a second word to disambiguate repeats.
CUTS = [
    ("hook", 1, "if"),
    ("button", 1, "don't"),
    ("section", 2, "the bus"),
    ("plunge", 2, "let"),
    ("circus", 3, "the"),
    ("curve", 4, "friday"),
    ("wheel", 4, "riding"),
    ("inside", 4, "when"),
    ("roll", 4, "on a wet"),
    ("engine", 4, "down"),
    ("wreck", 4, "of the engine"),
    ("fall", 5, "he punches"),
    ("door", 5, "he crawls"),
    ("fumes", 5, "so"),
    ("glasses", 5, "he never"),
    ("hero", 6, "but"),
    ("fasten", 7, "first"),
    ("stat", 7, "in"),
    ("brace", 8, "now"),
    ("release", 8, "then"),
    ("low", 9, "stay"),
    ("find", 10, "skip"),
    ("turn", 10, "most"),
    ("handle", 10, "wall"),
    ("escape", 10, "push"),
    ("lend", 11, "first"),
    ("detour", 12, "hatch"),
    ("rebound", 13, "don't count"),
    ("panes", 13, "two panes"),
    ("laminate", 13, "car"),
    ("load", 14, "on"),
    ("signal", 14, "pounds"),
    ("grips", 15, "pull"),
    ("thrust", 15, "and drive"),
    ("boost", 16, "because"),
    ("descent", 16, "sit"),
    ("case", 17, "leave"),
    ("aid", 17, "get"),
    ("verge", 17, "upwind"),
    ("call", 17, "and call"),
    ("porch", 18, "another day"),
    ("react", 18, "another day"),
    ("chase", 18, "another day"),
    ("catch", 18, "another disaster"),
    ("hug", 18, "always"),
]


INSERT = tuple(n for n, p, key in CUTS if 11 <= p <= 16)


def index(p, key):
    a = words(LINES[p - 1])
    b = words(key)
    (i,) = [i for i in range(len(a)) if a[i : i + len(b)] == b]
    return i


def when(p, key):
    return ROWS[p - 1][index(p, key)][1]


def load():
    global DATA, ROWS, END, SHOTS
    DATA = json.loads(TIMING.read_text())
    ROWS = [r["words"] for r in DATA["paragraphs"]]
    END = DATA["duration"]
    starts = [when(n, k) for _, n, k in CUTS] + [END]
    starts[0] = 0
    # The passenger clears the hatch on the stressed word, before the window cue.
    starts[CUTS.index(("escape", 10, "push"))] -= EXIT_PAUSE
    for i, lead in enumerate((0.895, 0.548, 0.126)):
        starts[-6 + i] -= lead * GAPS[16]
    starts[-5] = starts[-4] - 1.5  # reaction leads the run by one breath
    SHOTS = {nm: (a, b) for (nm, _, _), a, b in zip(CUTS, starts, starts[1:])}
    assert min(b - a for a, b in SHOTS.values()) > 0


def shot(t):
    return next(k for k, (a, b) in SHOTS.items() if a <= t < b)


if __name__ == "__main__" and "--provisional" in sys.argv:
    provisional()
if TIMING.exists():
    load()
    if __name__ == "__main__":
        for nm, (a, b) in SHOTS.items():
            print(nm, round(a, 2), round(b - a, 2))
        print(END)
