"""Captions, tags and figures for PWR-006."""

from script import *
from cap import *
from cap import process, captions
from punch import punch


def extra(n, t, u, p):
    if n == "rings":
        a, b = when(2, "thirty"), when(2, "feet")
        if t >= a:
            k = min(1, max(0, (t - a) / (b - a)))
            p.txt(f"{max(1, round(35 * k))} FEET", 330, 132, R, 15, 900)
            p.txt("can be live", 442, 66, F, 10, 900)
    if n == "legs":
        if t >= when(2, "up") - 0.05:
            p.txt("UP", 930, 100, Y, 13, 300, 170)
        if t >= when(2, "down") - 0.05:
            p.txt("DOWN", 930, 92, Y, 13, 400, 856)
    if n == "tires" and u > 0.05:
        if t < when(7, "metal") - 0.05:
            p.txt("TIRES?", 300, 116, F, 14, 700, 470)
            p.mark(860, 300, 1, 100)
        else:
            p.txt("METAL SHELL", 300, 116, G, 14, 900)
    if n == "circuit" and t >= when(5, "heart") - 0.1:
        p.txt("HEART", 330, 128, R, 15, 700)
    if n == "back" and t >= when(8, "back on") - 0.05:
        p.txt("LIVE AGAIN", 300, 124, R, 15, 960)
    if n == "ruler":
        p.txt("at least 35 ft", 430, 100, G, 13, 900)
        p.txt("(about 11 m)", 520, 56, F, 9, 900)


STUDIO = set("rings legs circuit run flamingo tires shell both porch react chase catch hug crew".split())


HITS = ((0.09, 1.0), (0.66, 0.5), (1.27, 0.9), (1.97, 0.9), (2.70, 1.0), (3.83, 0.8))  # wire, door, boot, blast, road, rings
CUTS_ = tuple(SHOTS[k][0] for k in ("leap", "jolt", "blown", "down", "rings"))


def grade(a, n, t, u):
    """Lift the night so it reads on a phone outdoors."""
    a = punch(a, t, HITS, CUTS_) if t < 5 else a
    if n in STUDIO:
        return a
    return 255 * np.maximum(a / 255, 0) ** (0.92 if n in ("jolt", "wire", "close", "yell") else 0.8)


setup(
    phrases="""If a power line|falls on your car,|and you want|to live,|don't get out.
The ground|can be live|for thirty-five feet|around you.|Take one step,|and the current|runs up one leg,|and down|the other.
The only one|safe out there|is a flamingo|standing on one leg.
Stormy night.|A pole snaps,|and a power line|drops across|a man's hood.
He waits.|No sparks.|No sound.|So he figures|the line is dead.|He opens the door,|holds on|to the frame,|and puts|one foot down.|Now he is|the wire.|In through|the hand,|out through|the foot,|right across|his heart.|A neighbor runs over|to pull him away.|One step|too close.|They never|made it home.
But even when|the power line falls,|Mike always|comes home.
Stay in the car.|It's not the tires|that protect you.|It's the metal.|The current runs|around the outside,|and into the ground.
Call|nine one one.|Tell everyone|to stay back,|at least|thirty-five feet.|And treat|that line as live,|even when|it goes quiet.|The power|can come back on|by itself.
Smell smoke?|Now, and only now,|get out.|Never touch|the car|and the ground|at the same time.|Cross your arms.|Feet together.|Jump clear.
Land|on both feet.|Don't run.|Shuffle.|Feet together,|never leaving|the ground,|for at least|thirty-five feet.
Someone's down?|Don't touch them,|or you're next.|Stay back|until the|power company|says the line|is dead.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"don't get out|can be live|one step|up one leg|and down$|^the other|pole snaps|power line$|drops across|hood|^the line is dead\.$|holds on|the frame|one foot down|now he is|the wire|the hand|the foot,|right across|his heart|too close|never$|made it|smoke|same time|never touch|come back on|by itself|don't run|don't touch|you're next",
    yel=r"mike|comes home|thirty-five|flamingo|one leg\.|stay in|the metal|the outside|^call$|nine one|stay back|as live|only now|^get out\.|cross your|feet together|jump clear|^land$|both feet|shuffle|leaving|the ground,$|power company|says the line|^is dead|disaster",
    title=("POWER LINE ON YOUR CAR?", "DON'T GET OUT"),
    opening=("strike", "leap", "jolt", "blown", "down"),
    numbers={"nine one one.": "911.", "for thirty-five feet": "for 35 feet", "thirty-five feet.": "35 feet."},
    stamps=((when(5, "foot") - 0.05, 0.5), (when(5, "close") + 0.05, 0.5), (when(11, "touch"), 0.5)),
    tags={
        **dict.fromkeys(("quiet", "listen"), (1, "THINKS IT'S DEAD")),
        **dict.fromkeys(("open", "foot", "wire"), (1, "ONE FOOT ON THE GROUND")),
        **dict.fromkeys(("neighbor", "close"), (1, "RUNS IN TO HELP")),
        "stays": (0, "STAY IN THE CAR"),
        "call": (0, "CALL 911"),
        "yell": (0, "KEEP EVERYONE BACK"),
        "silent": (0, "TREAT IT AS LIVE"),
        "smoke": (0, "GET OUT ONLY FOR FIRE"),
        "cross": (0, "ARMS CROSSED, FEET TOGETHER"),
        "jump": (0, "JUMP CLEAR"),
        "land": (0, "LAND ON BOTH FEET"),
        "run": (1, "RUNNING"),
        **dict.fromkeys(("shuffle", "ruler"), (0, "SHUFFLE, DON'T RUN")),
        "touch": (1, "TOUCHING SOMEONE WHO'S DOWN"),
        "crew": (0, "WAIT FOR THE POWER COMPANY"),
    },
    height={"catch": 0.72},
    extra=extra,
    grade=grade,
)
