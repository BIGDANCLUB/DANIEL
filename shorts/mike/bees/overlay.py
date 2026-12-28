"""Captions, tags and figures for BEE-008."""

from script import *
from cap import *
from cap import process, captions
from punch import punch


def extra(n, t, u, p):
    if n == "breath":
        k = min(60, max(1, round(60 * u**0.8)))
        p.txt(f"0:{k:02}" if k < 60 else "1:00", 420, 170, R if u > 0.7 else F, 18, 560)
        p.txt("HOLDING YOUR BREATH", 530, 58, F, 9, 820)
    if n == "wait":
        p.txt("STILL WAITING", 330, 104, R, 13, 860)
    if n == "face" and t > when(2, "your face") - 0.25:
        p.txt("EYES. NOSE. MOUTH.", 300, 92, R, 13, 880)
    if n == "scent" and t > when(5, "scent") - 0.1:
        p.txt("ALARM SCENT", 330, 104, Y, 14, 820)
    if n == "banana" and t > when(5, "like") - 0.05:
        p.txt("SMELLS LIKE BANANA", 330, 88, Y, 13, 880)
    if n == "hive" and t > when(5, "sting here") - 0.1:
        p.txt("STING HERE!", 330, 128, R, 16, 860)
    if n == "count":
        for w, s in (("thirty", "30"), ("twenty", "20"), ("ten", "10")):
            if t > when(5, w) - 0.05:
                p.txt(s + " SECONDS", 330, 124, R if s == "30" else Y, 16, 860)
                break
    if n == "line":
        p.txt("STRAIGHT LINE", 330, 104, G, 13, 840)
    if n == "eyes":
        p.txt("EYES CLEAR", 330, 104, G, 13, 820)
    if n == "quarter" and t > when(8, "quarter mile") - 0.1:
        p.txt("1/4 MILE", 300, 138, R, 16, 800)
        p.txt("about 400 m", 408, 58, F, 9, 600)
    if n == "better":
        if t > when(9, "a few is") - 0.05:
            p.txt("INSIDE: 5", 330, 100, G, 13, 560)
        if t > when(9, "a thousand") - 0.1:
            p.txt("OUTSIDE: 1,000+", 440, 100, R, 13, 860)
    if n == "pulse":
        if t > when(10, "keep pumping") - 0.05:
            p.txt("STILL PUMPING VENOM", 330, 84, "#D8FF3A", 12, 880)
        if t > when(10, "gone") - 0.05:
            p.txt("bee: gone", 430, 62, F, 9, 600)
    if n == "scrape" and t > when(10, "fast") - 0.1:
        p.txt("FAST", 330, 138, G, 16, 600)
    if n == "throat" and t > when(11, "trouble") + 0.1:
        p.txt("AIRWAY SWELLING", 330, 96, R, 13, 880)
        if t > when(11, "that's nine") - 0.05:
            p.txt("CALL 911", 445, 112, Y, 14, 700)


HITS = ((0.04, 0.9), (0.30, 0.5), (0.67, 0.8), (0.95, 0.5), (1.32, 0.6), (1.65, 1.0), (2.02, 1.0), (2.35, 0.5), (2.86, 1.0), (3.72, 0.5))
CUTS_ = tuple(SHOTS[k][0] for k in ("flail", "dive", "gulp", "out", "breath"))


def grade(a, n, t, u):
    return punch(a, t, HITS, CUTS_) if t < 5 else a


setup(
    phrases="""If a swarm|of bees|attacks you,|and you want|to live,|don't jump|in the water.
You can hold|your breath|for a minute.|They can|wait longer.|Come up|for air,|and they go|for your face.
The only one|safe in that pool|is a rubber duck|in a beekeeper's|hat.
Saturday morning.|A man starts|his mower,|right beside|a hive|he never saw.
One bee|stings him,|and leaves|a scent behind,|like ripe bananas.|It tells|the whole hive,|sting here.|He swats.|He waves|his arms.|Now there are|thousands.|So he dives|in the pool.|Ten seconds.|Twenty.|Thirty.|They're|still there.|And he has|to breathe.|He never|made it home.
But even when|the whole hive|comes,|Mike always|comes home.
Run.|Right now,|in a straight line.|Don't swat.|Pull your shirt|up over your head|and face,|but keep|your eyes clear.
Don't stop|after a few yards.|They can chase you|for a|quarter mile.|Get inside.|A house,|or a car.|Shut the door.
A few will|follow you in.|That's fine.|A few is better|than a thousand.
Now the stingers.|They keep|pumping venom|after the bee|is gone.|Don't go looking|for tweezers.|Scrape them out,|fast.
Someone|still out there?|Don't run|back in.|Yell for them|to run,|and call|nine one one.|Trouble breathing?|That's|nine one one|too.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"of bees$|attacks|don't jump|in the water|wait longer|and they go|for your face|a hive$|never saw|stings him|a scent|bananas|the whole hive|sting here|he swats|he waves|his arms|thousands|he dives|in the pool|thirty|^they're$|still there|to breathe|he never|made it|^comes,|don't swat|don't stop|a few yards|chase you|quarter mile|than a thousand|the stingers|pumping venom|don't go|tweezers|don't run|back in|trouble",
    yel=r"mike|comes home|rubber duck|beekeeper|^hat|^run\.$|right now|straight line|pull your|over your head|and face|eyes clear|get inside|a house|or a car|shut the|that's fine|scrape|^fast|^yell|^to run|nine one|disaster",
    title=("BEES ATTACKING?", "DON'T JUMP IN WATER"),
    opening=("swarm", "flail", "dive", "gulp", "out"),
    numbers={"Ten seconds.": "10 seconds.", "Twenty.": "20.", "Thirty.": "30.", "nine one one.": "911.", "nine one one": "911"},
    stamps=((when(5, "waves") + 0.15, 0.42), (when(5, "dives") + 0.45, 0.42), (when(10, "tweezers") - 0.15, 0.42)),
    tags={
        **dict.fromkeys(("swat", "thousands"), (1, "SWATTING")),
        **dict.fromkeys(("dives", "count", "still", "air"), (1, "HIDING IN THE POOL")),
        "go": (0, "RUN RIGHT NOW"),
        "line": (0, "RUN STRAIGHT"),
        "noswat": (0, "DON'T SWAT"),
        "shirt": (0, "SHIRT OVER HEAD AND FACE"),
        "eyes": (0, "KEEP YOUR EYES CLEAR"),
        "yards": (1, "STOPPING TOO SOON"),
        "inside": (0, "GET INSIDE"),
        "shut": (0, "SHUT THE DOOR"),
        "tweezers": (1, "HUNTING FOR TWEEZERS"),
        "scrape": (0, "SCRAPE IT OUT"),
        "back": (1, "RUNNING BACK IN"),
        "yell": (0, "YELL: RUN!"),
        "call": (0, "CALL 911"),
    },
    height={"catch": 0.72},
    extra=extra,
    grade=grade,
)
