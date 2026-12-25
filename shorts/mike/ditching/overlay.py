"""Captions, tags and figures for DIT-005."""

from script import *
from cap import *
from cap import process, captions

WET = set("pinned limp ceiling door cant puffer".split())


def extra(n, t, u, p):
    if n == "count":
        k = 1 + int((t - SHOTS[n][0]) / 0.46)
        if t < when(7, "behind") - 0.1:
            p.txt(f"ROW {min(k, 5)}", 330, 96, Y, 13, 900)
        else:
            p.txt("AHEAD  +  BEHIND", 330, 76, Y, 11, 960)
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
    if n == "hudson":
        p.txt("Hudson River, 2009", 170, 72, F, 11, 900)
        if t >= when(11, "all") - 0.05:
            p.txt("155 of 155 lived", 268, 104, G, 13, 960)
    if n == "ten":
        p.txt("about 10", 170, 124, Y, 15, 900)
        p.txt("took a life vest", 276, 60, F, 9, 900)


def grade(a, n, t, u):
    if n in WET:
        a *= np.array([0.7, 0.98, 1.08], "f")
    if n == "limp":
        a *= 1 - 0.4 * min(1, max(0, (u - 0.8) * 5))
    return a


setup(
    phrases="""If your plane|goes down|in the ocean,|and you want|to live,|don't inflate|your life vest.
Not inside.|When the water|comes in,|a full vest|pins you|to the ceiling,|and the way out|is under you.
The only one|who can|swim out like that|is a puffer fish|with a|boarding pass.
Row twenty-two.|A man sleeps|through the|safety demo.|Then both|engines quit,|and the ocean|is coming up.
He pulls the tab,|and the vest|blows up|around his neck.|He stands up|to get his suitcase.|The plane hits.|Water pours in.|It lifts him|off his feet|and holds him|against the ceiling.|He can see|the door.|He can't get|down to it.|He never|made it home.
But even when|the plane goes down,|Mike always|comes home.
Before takeoff,|he counts the rows|to the nearest exit,|in front of him|and behind him.|In the dark,|his hands|can still count.
Vest on,|strapped tight,|and flat.|Belt low|and tight.|Head down,|feet flat|on the floor.
In nineteen ninety-six,|a hijacked jet|came down|in the sea|off the Comoros.|One hundred twenty-five|people died.|Reports say|many had inflated|their vests inside.
The plane stops.|Belt off.|The bag stays.|He counts|the seats|to the door.|He steps out,|and only then,|he pulls the tab.
On the Hudson River|in two thousand nine,|all one hundred|fifty-five people|lived.|Only about ten|of them|had grabbed a vest.|So grab yours.
He climbs|in the raft,|stays with|the group,|and waits|for the boats.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"goes down|don't inflate|not inside|a full|pins you|the ceiling|engines quit|coming up|pulls the tab,|blows up|his neck|suitcase|plane hits|pours in|against|can't get|down to it|never|made it|hijacked|twenty-five|people died|had inflated|vests inside",
    yel=r"mike|home\.|puffer|boarding|the way out|under you|counts|nearest exit|in front|behind him|still count|vest on|tight|flat|belt low|head down|on the floor|belt off|bag stays|the seats|to the door|steps out|only then|pulls the tab\.|lived|grab yours|the raft|stays with|the group|the boats|disaster",
    title=("PLANE IN THE WATER?", "DON'T INFLATE IT"),
    opening=("pop", "pinned", "limp"),
    numbers={"Row twenty-two.": "Row 22.", "In nineteen ninety-six,": "In 1996,", "One hundred twenty-five": "125", "in two thousand nine,": "in 2009,", "all one hundred": "all", "fifty-five people": "155 people"},
    tags={
        "sleep": (1, "SLEEPS THROUGH THE DEMO"),
        "tab": (1, "INFLATES IT INSIDE"),
        "bag": (1, "GOES FOR HIS BAG"),
        **dict.fromkeys(("count", "dark"), (0, "COUNT THE ROWS TO THE EXIT")),
        **dict.fromkeys(("vest", "belt", "brace"), (0, "VEST ON, BUT FLAT")),
        "belt": (0, "BELT LOW AND TIGHT"),
        "brace": (0, "HEAD DOWN, FEET FLAT"),
        "unbelt": (0, "BELT OFF, LEAVE THE BAG"),
        "seats": (0, "COUNT SEATS TO THE DOOR"),
        "sill": (0, "OUTSIDE FIRST, THEN INFLATE"),
        "grab": (0, "TAKE YOUR VEST"),
        **dict.fromkeys(("raft", "boats"), (0, "STAY WITH THE GROUP")),
    },
    height={"hero": 0.885, "sill": 0.89, "grab": 0.89, "catch": 0.72, "hug": 0.899, "porch": 0.86},
    extra=extra,
    grade=grade,
)
