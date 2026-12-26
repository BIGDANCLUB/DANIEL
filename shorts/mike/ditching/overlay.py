"""Captions, tags and figures for DIT-005."""

from script import *
from cap import *
from cap import process, captions

WET = set("pinned limp ceiling door cant".split())


def extra(n, t, u, p):
    if n == "comoros":
        a, b = when(9, "one hundred"), when(9, "died")
        if t >= when(9, "nineteen") - 0.05:
            p.txt("Comoros, 1996", 170, 76, F, 11, 900)
        if t >= a - 0.05:
            k = min(1, max(0, (t - a) / (b - a)))
            p.txt(f"{round(125 * k)} of 175 died", 274, 104, R, 13, 960)
    if n == "vests":
        p.txt("vests inflated inside", 176, 76, Y, 11, 960)
        p.txt("(according to reports)", 256, 44, F, 7, 900)
    if n == "under":
        if t >= when(2, "way") - 0.05:
            p.txt("WAY OUT", 300, 104, G, 13, 620, 730)
    if n == "air":
        p.txt("OUT OF AIR", 230, 112, R, 13)
    if n == "hips" and t >= when(8, "bone") - 0.08:
        p.txt("HIP BONE", 1400, 104, G, 13)
    if n == "cold":
        a, b = when(11, "cold"), when(11, "minutes") + 0.2
        k = min(1, max(0, (t - a) / (b - a)))
        p.txt(f"{round(10 * k)} MIN", 220, 150, F if k < 1 else R, 15)


def grade(a, n, t, u):
    if n in WET:
        a *= np.array([0.7, 0.98, 1.08], "f")
    if n == "limp":
        a *= 1 - 0.4 * min(1, max(0, (u - 0.8) * 5))
    if n == "air":
        a *= 1 - 0.45 * min(1, max(0, (u - 0.7) * 3.4))
    return a


setup(
    phrases="""If your plane|goes down|in the ocean,|and you want|to live,|don't inflate|your life vest.
Not inside.|The water|comes in.|The vest|floats you up|to the ceiling.|And the way out|is underneath you.
The only one|who gets out|like that|is a puffer fish|with a|boarding pass.
Row twenty-two.|A man sleeps|through the|safety demo.|Then both|engines quit,|and the ocean|is coming up.
He pulls the tab.|The vest|blows up|around his neck.|He stands up|to grab|his suitcase.|The plane hits.|Water pours in,|and lifts him|off his feet.|He can see|the door.|He kicks.|He can't get|down to it.|And he runs|out of air.|He never|made it home.
But even when|the plane goes down,|Mike always|comes home.
Before takeoff,|count the seats|to the exit.|In front of you,|and behind you.|When it|goes dark,|your hands|can still count.
Put the vest on.|Strap it tight.|Keep it flat.|Now the belt.|Low,|across your hips,|where the bone|can take the hit.|Head down.|Feet flat.
In nineteen ninety-six,|a jet|came down|in the sea|off the Comoros.|One hundred twenty-five|people died.|Reports say|many had inflated|their vests inside.
When the plane|stops,|belt off.|Leave the bag.|Count the seats|to the door.|Step out.|Now pull|the tab.
You're out,|but you're not|safe yet.|Cold water|can take|your strength|in ten minutes.|So get|in the raft,|and stay with|the group.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"goes down|don't inflate|not inside|floats you up|the ceiling|engines quit|coming up|pulls the tab\.|blows up|his neck|suitcase|plane hits|pours in|lifts him|off his|can't get|down to it|he runs|out of air|never|made it|twenty-five|people died|had inflated|vests inside|goes dark|safe yet|cold water|your strength|ten minutes",
    yel=r"mike|home\.|puffer|boarding|the way out|underneath you|count|to the exit|in front|behind you|vest on|tight|flat|the belt|^low|your hips|the bone|take the hit|head down|belt off|leave the bag|to the door|step out|now pull|the tab\.|the raft|stay with|the group|disaster",
    title=("PLANE IN THE WATER?", "DON'T INFLATE IT"),
    opening=("pop", "pinned", "limp"),
    numbers={"Row twenty-two.": "Row 22.", "In nineteen ninety-six,": "In 1996,", "One hundred twenty-five": "125", "in ten minutes.": "in 10 minutes."},
    stamps=((when(5, "around"), 0.5), (when(5, "suitcase") + 0.05, 0.5)),
    tags={
        "sleep": (1, "SLEEPING THROUGH THE DEMO"),
        "tab": (1, "INFLATING IT INSIDE"),
        "bag": (1, "GOING FOR HIS BAG"),
        **dict.fromkeys(("count", "ahead", "dark"), (0, "COUNT THE SEATS TO THE EXIT")),
        "vest": (0, "VEST ON, BUT FLAT"),
        **dict.fromkeys(("belt", "hips"), (0, "BELT LOW, ACROSS THE HIPS")),
        "brace": (0, "HEAD DOWN, FEET FLAT"),
        "unbelt": (0, "BELT OFF, LEAVE THE BAG"),
        "seats": (0, "COUNT SEATS TO THE DOOR"),
        "sill": (0, "OUTSIDE FIRST, THEN INFLATE"),
        **dict.fromkeys(("raft", "boats"), (0, "STAY WITH THE GROUP")),
    },
    height={"hero": 0.885, "sill": 0.89, "catch": 0.72, "hug": 0.899, "porch": 0.86},
    extra=extra,
    grade=grade,
)
