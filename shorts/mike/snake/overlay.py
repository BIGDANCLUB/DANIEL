"""Captions, tags and figures for SNK-004."""

from script import *
from cap import *
from cap import process, captions


def extra(n, t, u, p):
    if n == "pump":
        if t >= SHOTS[n][0] + 0.1:
            p.txt("VENOM IN", 1512, 58, F, 9, 330, 356)
        if t >= when(2, "less") - 0.05:
            p.txt("PUMPED OUT", 1512, 58, F, 9, 330, 724)
            p.txt("less than 0.1%", 232, 118, R, 14)
            p.txt("Alberts et al., 2004 (simulated venom)", 316, 42, F, 7, 900)
    if n == "nope":
        for x, k in ((202, "belt"), (540, "ice"), (878, "whiskey")):
            if t >= when(11, k) + 0.2:
                p.mark(x, 1190, 1, 84)
    if n == "inside" and t >= when(2, "deep") - 0.1:
        p.txt("VENOM", 230, 120, G, 14, 480, 300)
    if n == "choke" and t >= when(5, "get") - 0.1:
        p.txt("NO BLOOD", 330, 96, R, 13, 520, 300)
    if n == "slow" and t >= when(9, "slower") - 0.05:
        p.txt("SLOWER", 300, 112, G, 13)
    if n == "fine" and t >= when(12, "it can") - 0.05:
        p.txt("HOURS LATER", 300, 112, R if t >= when(12, "hit") else F, 13)
    if n == "early":
        if t >= SHOTS[n][0] + 0.15:
            p.txt("7,000 to 8,000 bitten a year (U.S.)", 180, 66, F, 10, 980)
        if t >= when(13, "survives") - 0.35:
            p.txt("about 5 die", 280, 104, G, 13, 900)
    if n == "vial":
        p.txt("Treatment differs by country and snake.", 292, 48, F, 8, 940)


def grade(a, n, t, u):
    if n == "sprawl":
        a *= 1 - 0.4 * min(1, max(0, (u - 0.8) * 5))
    if n == "wheel":
        a *= 1 - 0.55 * min(1, max(0, (u - 0.86) * 7))
    return a


setup(
    phrases="""If a venomous snake|bites you,|and you want|to live,|don't suck out|the venom.
Fangs are needles.|The venom|is already|deep inside.|Even a|suction pump|got back|less than|a tenth of|one percent.
The only one|who can|suck it out|is a mosquito|with a|medical degree.
Desert trail,|late afternoon.|A man reaches|behind a rock|without looking.|Two fangs.|One second.
He sucks|on the bite.|Nothing comes out.|He ties his belt|around his arm.|Now the blood|can't get in,|and his hand|starts to die.|So he runs.|But the more|he moves,|the faster|the venom spreads.|He never|made it home.
But even when|the snake strikes,|Mike always|comes home.
Back away,|and leave|that snake alone.|Even a dead one|can bite|for hours.
Take off|anything tight.|Rings.|Watches.|Emily's hair tie.|When the swelling|starts,|it turns into|a trap.
Call|nine one one.|Sit down.|Keep that|arm still.|The less|you move,|the slower|it spreads.
Wash the bite.|Cover it.|Mark the edge|of the swelling,|and write down|the time.
No belt.|No ice.|No whiskey.|Only one thing|really fights venom.|Antivenom.|It grabs|the poison|in your blood,|and shuts it|down.
Feel fine?|Go anyway.|It can take|hours|to hit you.|And don't|drive yourself.|You could|pass out|at the wheel.
Get treated early,|and almost|everyone survives.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"venomous|bites you|suck out|the venom\.|^the venom$|deep inside|less than|a tenth|one percent|fangs|one second|sucks|nothing|ties his|can't get in|starts to die|he runs|the faster|venom spreads|never|made it|strikes|dead one|can bite|for hours|a trap|no belt|no ice|no whiskey|the poison|^hours$|to hit you|drive yourself|pass out|the wheel",
    yel=r"mike|home\.|mosquito|medical|back away|alone|hair tie|rings|watches|tight|911|nine|sit down|still|the slower|it spreads|wash|cover|mark|the time|antivenom|it grabs|shuts it|^down\.|fights venom|go anyway|treated early|survives|disaster",
    title=("SNAKE BITE?", "DON'T SUCK IT OUT"),
    opening=("suck", "dash", "sprawl"),
    numbers={"nine one one.": "911."},
    stamps=((when(5, "nothing"), 0.5), (when(5, "arm") + 0.1, 0.5), (when(5, "so he") + 0.35, 0.5), (when(12, "yourself"), 0.5)),
    tags={
        "mouth": (1, "SUCKING THE BITE"),
        **dict.fromkeys(("belt", "choke"), (1, "TYING IT OFF")),
        **dict.fromkeys(("bolt", "spread"), (1, "RUNNING")),
        **dict.fromkeys(("away", "dead"), (0, "BACK AWAY, LEAVE IT ALONE")),
        **dict.fromkeys(("tight", "tie", "trap"), (0, "TAKE OFF ANYTHING TIGHT")),
        **dict.fromkeys(("call", "still", "slow"), (0, "CALL 911, SIT, KEEP STILL")),
        **dict.fromkeys(("clean", "mark"), (0, "WASH, COVER, MARK THE TIME")),
        **dict.fromkeys(("vial", "grabs"), (0, "GET ANTIVENOM FAST")),
        "fine": (0, "GO, EVEN IF YOU FEEL FINE"),
        "wheel": (1, "DRIVING YOURSELF"),
    },
    shift={"choke": -165},
    height={"hero": 0.885, "tie": 0.885, "mark": 0.88, "catch": 0.72, "hug": 0.899, "porch": 0.86},
    extra=extra,
    grade=grade,
)
