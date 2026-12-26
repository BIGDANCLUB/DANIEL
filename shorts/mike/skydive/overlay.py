"""Captions, tags and figures for SKY-003."""

from script import *
from cap import *
from cap import process, captions
from scale import height, height_px
import cap

DOWN = ("yank", "spin", "flop")


def extra(n, t, u, p):
    if n in ("fall", "limit"):
        d = p.d
        x = 118
        top, foot = height_px(4000), height_px(0)
        d.line([(x, top), (x, foot)], fill=K, width=22)
        d.line([(x, top), (x, foot)], fill=F, width=10)
        for ft in range(0, 4001, 1000):
            y = height_px(ft)
            d.line([(x - 30, y), (x + 30, y)], fill=K, width=20)
            d.line([(x - 26, y), (x + 26, y)], fill=F, width=9)
            s = "0 ft" if ft == 0 else f"{ft:,}"
            p.txt(s, y, 52, F, 8, 240, x + 122)
        y = height_px(height(t, n))
        d.polygon([(x + 250, y), (x + 316, y - 40), (x + 316, y + 40)], fill=Y, outline=K, width=7)
        d.line([(x, y), (x + 250, y)], fill=Y, width=8)
        if n == "fall":
            sec = (4000 - height(t, n)) / 200
            p.txt(f"{sec:.0f} s", 250, 210, R if sec > 14 else Y, 16, 600)
            p.txt("about 1,000 ft every 5 s", 392, 58, F, 9, 800)
        elif t >= when(10, "twenty") - 0.1:
            y = height_px(2500)
            d.line([(x - 40, y), (1010, y)], fill=K, width=24)
            d.line([(x - 36, y), (1006, y)], fill=R, width=13)
            p.txt("2,500 ft", y + 84, 110, R, 13, 560, 700)
            p.txt("decide by here", y + 170, 60, F, 9, 560, 700)
    if n == "two" and t >= when(9, "two") - 0.05:
        if t < when(9, "used") - 0.05:
            p.txt("2 PARACHUTES", 316, 112, F, 13)
        else:
            p.txt("1 USED", 316, 104, R, 13, 420, 300)
            p.txt("1 LEFT", 316, 104, G, 13, 420, 780)
    if n == "order":
        p.txt("1. CUT THE BAD ONE", 318, 92, Y, 12, 960)
        p.txt("2. PULL THE SPARE", 434, 92, F, 12, 960)
    if n in ("handles", "throw"):
        p.txt("Handles differ by rig. Train on yours.", 292, 52, F, 8, 940)
    if n == "once":
        if t >= when(20, "once") - 0.05:
            p.txt("1 in ~700 jumps", 236, 122, Y, 13)
            p.txt("USPA estimate, 2025", 352, 56, F, 8)
    if n == "backup":
        p.txt("BACKUP, NOT THE PLAN" if t >= when(20, "that's") - 0.05 else "AUTOMATIC BACKUP", 300, 88, Y, 12, 960)


def grade(a, n, t, u):
    if n == "flop":
        a *= 1 - 0.4 * min(1, max(0, (u - 0.75) * 4))
    return a


setup(
    phrases="""If your parachute|doesn't open,|and you want|to live,|don't fight it.
You fall|about a thousand feet|every five seconds.|From four|thousand feet,|that's|twenty seconds.
The only one|who can untangle it|in time|is an octopus|with a|sailing license.
Sunny Saturday.|A man steps|out of a plane.|He pulls|the handle,|and his parachute|comes out|in a knot.
He yanks|the lines.|He kicks.|It spins him|faster|and faster,|and he never|checks his altitude.|Then he remembers|the spare,|and fires it|straight up|into the mess.|The two parachutes|wrap around|each other.
The ground|comes up fast.|And he slams|into it.
He never|made it home.
But even when|the parachute fails,|Mike always|comes home.
He doesn't panic,|and here's why.|He's wearing|two parachutes.|He's only|used one.
First,|he checks|his altitude.|New jumpers|are taught|to decide|by twenty-five|hundred feet.|After that,|no more trying.
Is it open?|Can he|steer it?|No.
His spare|is still perfect.|But if he|opens it now,|it flies straight|into this tangle.|So the bad one|has to|go first.
One handle,|usually on|the right,|cuts the|bad one loose.
He puts|a hand on|each handle.|Calm.|No yanking.
So he does|the thing|that feels insane.|He throws|his parachute away.
The straps|let go|at his shoulders,|and the whole|mess flies away.
Now there's|nothing left|to tangle.
Yes, he's|falling again.|But he|isn't worried.|His spare|is still|on his back,|clean and ready.
Then,|the other handle.|That's his reserve,|a second parachute.|By law,|a certified rigger|has to|pack it.
In one year,|American jumpers|used theirs|about once|every seven|hundred jumps.|And if he|blacks out,|a small computer|can fire it|for him.|That's the backup,|not the plan.
He steers|for open grass.|Feet together,|knees together,|and he rolls.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"doesn't open|fight it|you fall|every five|twenty seconds|in a knot|yanks|kicks|spins|faster|never|made it|the mess|wrap around|each other|parachute fails|no more|^no\.|insane|bad one|blacks out|comes up|slams|into it|used one|now,|this tangle",
    yel=r"mike|home\.|octopus|sailing|altitude|twenty-five|hundred feet|to decide|parachute away|the right|nothing left|to tangle|other handle|reserve|second para|rigger|about once|hundred jumps|computer|the plan|backup|open grass|feet tog|knees tog|rolls|disaster|panic|two para|still perfect|go first|each handle|calm|yanking|let go|flies away|worried|on his back|clean",
    title=("PARACHUTE WON'T OPEN?", "DON'T FIGHT IT"),
    opening=DOWN,
    tags={
        "tug": (1, "FIGHTS THE LINES"),
        **dict.fromkeys(("whirl", "dial"), (1, "NEVER CHECKS ALTITUDE")),
        **dict.fromkeys(("spare", "wrap"), (1, "FIRES THE SPARE INTO THE MESS")),
        **dict.fromkeys(("check", "limit"), (0, "CHECK YOUR ALTITUDE")),
        **dict.fromkeys(("calm", "two"), (0, "DON'T PANIC")),
        "clean": (0, "THE SPARE IS STILL PACKED"),
        "whatif": (1, "OPENS THE SPARE TOO SOON"),
        "order": (0, "ONE THING AT A TIME"),
        "handles": (0, "A HAND ON EACH HANDLE"),
        "ready": (0, "THE SPARE IS READY"),
        **dict.fromkeys(("throw", "rings", "loose", "clear"), (0, "CUT THE BAD ONE LOOSE")),
        **dict.fromkeys(("second", "open"), (0, "PULL THE RESERVE")),
        "backup": (0, "A COMPUTER BACKS YOU UP"),
        **dict.fromkeys(("glide", "land"), (0, "FEET AND KNEES TOGETHER")),
    },
    height={"hero": 0.885, "throw": 0.885, "second": 0.885, "catch": 0.72, "hug": 0.899, "porch": 0.86},
    extra=extra,
    grade=grade,
)
