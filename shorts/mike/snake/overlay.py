"""Captions, tags and figures for SNK-004."""

from script import *
from cap import *
from cap import process, captions


def extra(n, t, u, p):
    if n == "pump":
        if t >= when(2, "fake") - 0.05:
            p.txt("VENOM IN", 398, 62, F, 9, 420, 330)
        if t >= when(2, "less") - 0.05:
            p.txt("PUMPED OUT", 398, 62, F, 9, 420, 770)
            p.txt("less than 0.1%", 232, 118, R, 14)
            p.txt("Alberts et al., 2004 (simulated venom)", 316, 42, F, 7, 900)
    if n == "nope":
        for x, k in ((202, "belt"), (540, "ice"), (878, "whiskey")):
            if t >= when(10, k) - 0.02:
                p.mark(x, 1040, 1, 92)
    if n == "crowd":
        if t >= when(11, "seven") - 0.05:
            p.txt("7,000 to 8,000 bitten", 170, 92, F, 12, 960)
            p.txt("each year in the U.S.", 256, 52, F, 8, 900)
        if t >= when(11, "about") - 0.05:
            p.txt("about 5 die", 356, 104, R, 13, 900)
    if n == "wait":
        p.txt("U.S. Poison Control: 1-800-222-1222", 292, 50, F, 8, 940)
    if n == "vial":
        p.txt("Treatment differs by country and snake.", 292, 48, F, 8, 940)


def grade(a, n, t, u):
    if n == "sprawl":
        a *= 1 - 0.4 * min(1, max(0, (u - 0.8) * 5))
    return a


setup(
    phrases="""If a venomous snake|bites you,|and you want|to live,|don't suck out|the venom.
Scientists tested|a suction pump|on fake venom.|It got back|less than|a tenth of|one percent.
The only one|who can|suck it out|is a mosquito|with a|medical degree.
Desert trail,|late afternoon.|A man reaches|behind a rock|without looking.|Two fangs.|One second.
He sucks|on the bite.|He ties his belt|around his arm.|He takes|a shot of whiskey|to calm down.|Then he|goes back|to catch the snake,|to show|the doctor.|It bites him again.|Now his hand|is swelling,|and he starts|to run.|He never|made it home.
But even when|the snake strikes,|Mike always|comes home.
First,|he backs away,|and he leaves|that snake alone.|Even a dead one|can bite|for hours.
Off comes|Emily's hair tie.|Rings, watches,|anything tight.|When the swelling|starts,|it turns into|a trap.
He calls|nine one one,|sits down,|and keeps|that arm still.|He washes|the bite,|covers it,|and marks|the edge of|the swelling|with the time.
No belt.|No ice.|No whiskey.|Because only|one thing|really fights venom.|Antivenom,|at a hospital.
Every year,|seven to|eight thousand|Americans get bitten|by venomous snakes.|About five|of them die.|Almost everyone|who gets|treated early|survives.
So he|doesn't run|for help.|He lets help|come to him.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"venomous|bites you|suck out|the venom\.|less than|a tenth|one percent|fangs|one second|sucks|ties his|whiskey|goes back|catch the|bites him|swelling,|to run\.|never|made it|strikes|dead one|can bite|for hours|a trap|no belt|no ice|get bitten|about five|them die",
    yel=r"mike|home\.|mosquito|medical|backs away|alone|hair tie|rings|tight|911|nine|sits down|still|washes|covers|marks|the time|antivenom|hospital|fights venom|treated early|survives|doesn't run|for help|come to him|disaster",
    title=("SNAKE BITE?", "DON'T SUCK IT OUT"),
    opening=("suck", "again", "sprawl"),
    numbers={"nine one one,": "911,"},
    tags={
        "mouth": (1, "SUCKS THE BITE"),
        "belt": (1, "TIES IT OFF"),
        "whiskey": (1, "DRINKS WHISKEY"),
        **dict.fromkeys(("grab", "rebite"), (1, "GOES BACK FOR THE SNAKE")),
        "bolt": (1, "RUNS"),
        **dict.fromkeys(("away", "dead"), (0, "BACK AWAY, LEAVE IT ALONE")),
        **dict.fromkeys(("tie", "trap"), (0, "TAKE OFF ANYTHING TIGHT")),
        "call": (0, "CALL 911, SIT, KEEP STILL"),
        **dict.fromkeys(("clean", "mark"), (0, "WASH, COVER, MARK THE TIME")),
        "vial": (0, "GET ANTIVENOM FAST"),
        **dict.fromkeys(("wait", "help"), (0, "LET HELP COME TO YOU")),
    },
    height={"hero": 0.885, "tie": 0.885, "mark": 0.88, "catch": 0.72, "hug": 0.899, "porch": 0.86},
    extra=extra,
    grade=grade,
)
