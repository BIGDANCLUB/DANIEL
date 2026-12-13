"""Map the spoken edit to reusable animation clips, in local seconds.

Repeated shots share geometry, acting and effects. Only subtitles and weather
headings run on the continuous master clock.
"""

import bisect
import json
from pathlib import Path
from script import LINES

TIMING = json.loads(Path(__file__).with_name("timing.json").read_text())
DURATION = TIMING["duration"]
assert [l["scene"] for l in LINES] == [l["scene"] for l in TIMING["lines"]]
ANCHORS = [l["start"] for l in TIMING["lines"]] + [DURATION]
START = {r["scene"]: r["start"] for r in TIMING["lines"]}
START["box"] = 0
START["cut"] = TIMING["lines"][0]["words"][7]["start"]
START["snowmelt"] = TIMING["lines"][17]["words"][7]["start"]
START["porch"] = TIMING["lines"][67]["words"][6]["start"]

# scene, in point, out point. Hard cuts are distinct from speed changes.
EDL = [
    ("box", 0, 2),
    ("cut", 2, 3.95),
    ("big", 3.95, 5.92),
    ("frost", 36.4, 41.68),
    ("fit", 41.68, 43.07),
    ("turn", 43.07, 45.42),
    ("warm", 45.42, 47.87),
    ("size", 47.87, 49),
    ("ground", 11.39, 15.45),
    ("lift", 15.45, 19.06),
    ("drain", 19.06, 21.96),
    ("floor", 21.96, 23.21),
    ("pool", 23.21, 27.69),
    ("slope", 27.69, 29.74),
    ("runoff", 29.74, 32.91),
    ("roof", 32.91, 34.25),
    ("hard", 6, 8),
    ("soft", 8, 11.39),
    ("blanket", 166, 168),
    ("snowmelt", 49, 51.77),
    ("ice", 51.77, 55.25),
    ("straw", 55.25, 58.46),
    ("nest", 58.46, 62.24),
    ("bed", 62.24, 63.38),
    ("trail", 63.38, 67.09),
    ("lip", 67.09, 68.07),
    ("step", 68.07, 69.96),
    ("chin", 69.96, 71.03),
    ("sill", 71.03, 72.28),
    ("proud", 162, 166),
    ("metal", 138.94, 142.63),
    ("water", 142.63, 145.33),
    ("drink", 145.33, 147.85),
    ("bowl", 147.85, 148.87),
    ("loss", 109.61, 112.76),
    ("foam", 112.76, 116.21),
    ("retain", 116.21, 118.05),
    ("lining", 118.05, 119.03),
    ("damp", 119.03, 123.62),
    ("vent", 123.62, 126.35),
    ("steam", 126.35, 128.47),
    ("air", 128.47, 129.58),
    ("reach", 129.58, 132.67),
    ("hinge", 132.67, 134.86),
    ("fresh", 134.86, 137.6),
    ("lid", 137.6, 138.94),
    ("ready", 175, 177),
    ("winter", 72.29, 75.45),
    ("line", 168, 170),
    ("away", 75.45, 77.91),
    ("calm", 77.91, 82.51),
    ("shift", 82.51, 86.38),
    ("flap", 102.05, 103.69),
    ("push", 103.69, 106.35),
    ("door", 106.35, 107.23),
    ("leak", 98.73, 102.05),
    ("plan", 170, 173),
    ("offset", 88.28, 91.72),
    ("path", 91.72, 95.19),
    ("wind", 95.19, 97.72),
    ("wall", 97.72, 98.73),
    ("summer", 148.87, 151.12),
    ("shade", 151.12, 153.16),
    ("breeze", 153.16, 155.54),
    ("tree", 155.54, 156.94),
    ("today", 173, 175),
    ("rotate", 75.97, 78.48),
    ("hang", 102.05, 103.49),
    ("swap", 55.25, 58.06),
    ("inside", 156.94, 158.95),
    ("porch", 158.95, 161.91),
    ("loop", -1.6, 0),
]
CUTS = [START[name] for name, _, _ in EDL] + [DURATION]
assert CUTS == sorted(set(CUTS))


def clip(sec):
    return min(len(EDL) - 1, max(0, bisect.bisect_right(CUTS, sec) - 1))


def cue(sec):
    i = clip(sec)
    _, a, b = EDL[i]
    return a + (b - a) * (sec - CUTS[i]) / (CUTS[i + 1] - CUTS[i])


def stamp(t):
    """First occurrence of an animation event on the soundtrack."""
    for i, (_, a, b) in enumerate(EDL):
        if a <= t < b:
            return CUTS[i] + (CUTS[i + 1] - CUTS[i]) * (t - a) / (b - a)
    raise ValueError(t)


def cut_at(sec):
    i = clip(sec)
    return i > 0 and EDL[i - 1][2] != EDL[i][1]
