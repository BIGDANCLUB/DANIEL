"""Captions, tags and figures for RUN-007."""

from script import *
from cap import *
from cap import process, captions
from punch import punch


def extra(n, t, u, p):
    if n == "booster":
        p.txt("BRAKE BOOSTER", 330, 96, F, 13, 860)
        a = when(2, "multiplies")
        if t > a - 0.4:
            p.txt("YOUR PUSH", 1170, 62, Y, 10, 380, 268)
        if t > a + 0.1:
            p.txt("MULTIPLIED", 1090, 62, G, 10, 360, 850)
    if n == "gone" and t > when(2, "vacuum disappears") - 0.05:
        p.txt("VACUUM: GONE", 300, 108, R, 14, 860)
    if n == "burns" and t > when(2, "brick") - 0.1:
        p.txt("LIKE A BRICK", 1290, 104, R, 14, 820)
    if n == "needle":
        k = 3 if t > when(5, "a hundred") else 2 if t > when(5, "ninety") else 1 if t > when(5, "eighty") else 0
        if k:
            p.txt(("80", "90", "100")[k - 1] + " MPH", 420, 150, R if k > 1 else Y, 16, 800)
    if n == "pump":
        for i, w in enumerate(("once", "twice")):
            if t > when(5, w):
                p.txt(str(i + 1), 430, 200, Y if i == 0 else R, 18, 200, 430 + 220 * i)
    if n == "neutral" and t > when(7, "neutral") + 0.1:
        p.txt("N", 470, 230, G, 20, 400)
    if n == "hold":
        p.txt("DON'T LET UP", 420, 92, G, 13, 800)
    if n == "scream":
        p.txt("TO THE RED LINE", 300, 84, "#FF9A4A", 12, 840)
    if n == "gears" and t > when(7, "connected"):
        p.txt("DISCONNECTED", 260, 92, G, 13, 820)
        p.txt("ENGINE", 700, 62, F, 10, 260, 250)
        p.txt("WHEELS", 960, 62, F, 10, 260, 250)
    if n == "feeds":
        if t > when(8, "steering") - 0.1:
            p.txt("STEERING", 330, 104, Y, 14, 560)
        if t > when(8, "your brakes") - 0.05:
            p.txt("BRAKES", 450, 104, G, 14, 560)
    if n == "hundred":
        a = when(9, "one second")
        if t > a:
            k = min(1, t - a)
            p.txt(f"{10 * max(1, round(10 * k))} FEET", 330, 138, R, 15, 800)
            p.txt("in 1 second at 70 mph", 440, 62, F, 10, 800)
    if n == "millions" and t > when(10, "nearly") - 0.05:
        a, b = when(10, "nearly"), when(10, "million")
        p.txt("NEARLY 8 MILLION", 320, 112, Y, 14, 880)
        p.txt("cars recalled, 2009 to 2010", 430, 58, F, 9, 860)


HITS = ((0.05, 0.9), (0.68, 0.7), (0.90, 0.6), (1.12, 0.6), (1.33, 0.8), (2.03, 1.0), (2.80, 1.0), (3.80, 0.5))
CUTS_ = tuple(SHOTS[k][0] for k in ("pumps", "spin", "flip", "out", "booster"))


def grade(a, n, t, u):
    return punch(a, t, HITS, CUTS_) if t < 5 else a


setup(
    phrases="""If your|gas pedal sticks,|and you want|to live,|don't pump|the brake.
On most cars,|engine vacuum|multiplies|your push.|Floor it,|and that vacuum|disappears.|Every pump|burns what's left,|until the pedal|feels like|a brick.
The only one|enjoying this|is a tortoise|who's late|for work.
Sunny day.|Open highway.|A man drops|a new floor mat|right on top|of the old one.
He pulls out|to pass,|and the pedal|stays down.|Eighty.|Ninety.|A hundred.|He pumps|the brake.|Once.|Twice.|Now it|won't move.|He kills|the engine,|and loses|the power steering.|He looks down|to grab the mat.|One second|too long.|He never|made it home.
But even when|the pedal sticks,|Mike always|comes home.
Hit the brake|once.|Hard.|And keep it|down.|Now shift|to neutral.|The engine screams.|Let it.|It's not connected|to the wheels|anymore.
Hazards on.|Steer to|the shoulder.|Brake all the way|to a stop.|Engine off|last.|It powers|your steering,|and your brakes.
And don't reach|for that mat|while you're moving.|At seventy,|one second|is a hundred feet.
Stopped?|Don't drive it|again.|Call a tow.|And never|stack floor mats.|One mat,|hooked down.|Loose mats|and sticky pedals|once meant|recalls for|nearly eight|million cars.
Another day,|another disaster.|And Mike always|comes home.""",
    red=r"pedal sticks,$|don't pump|^the brake\.$|floor it|vacuum$|disappears|every pump|burns what|a brick|new floor mat|on top|the old one|and the pedal|stays down|ninety|a hundred\.|twice|won't move|he kills|the engine,$|loses|power steering|to grab|one second$|too long|he never|made it|the engine screams|don't reach|for that mat|a hundred feet|don't drive|^again|and never|stack floor|loose mats|sticky|recalls",
    yel=r"mike|comes home|multiplies|tortoise|for work|hit the|^once\.$|hard|and keep|^down\.$|shift|to neutral|let it|hazards|steer to|shoulder|all the way|to a stop|engine off|^last|your steering|your brakes|call a tow|one mat|hooked|nearly|million|disaster",
    title=("GAS PEDAL STUCK?", "DON'T PUMP THE BRAKE"),
    opening=("floor", "pumps", "spin", "flip", "out"),
    numbers={"Eighty.": "80.", "Ninety.": "90.", "A hundred.": "100.", "At seventy,": "At 70 mph,", "is a hundred feet.": "is 100 feet.", "nearly eight": "nearly 8"},
    stamps=((when(5, "twice") + 0.12, 0.42), (when(5, "steering") + 0.1, 0.36), (when(9, "moving"), 0.42), (when(10, "stack") + 0.35, 0.42)),
    tags={
        "mats": (1, "TWO MATS, ONE ON THE OTHER"),
        "stuck": (1, "MAT JAMS THE GAS"),
        **dict.fromkeys(("pump", "brick"), (1, "PUMPING THE BRAKE")),
        **dict.fromkeys(("kill", "heavy"), (1, "ENGINE OFF WHILE MOVING")),
        **dict.fromkeys(("reach", "curve"), (1, "EYES OFF THE ROAD")),
        **dict.fromkeys(("press", "hold"), (0, "BRAKE: ONCE, HARD, HOLD")),
        "neutral": (0, "SHIFT TO NEUTRAL"),
        "hazards": (0, "HAZARDS ON"),
        "shoulder": (0, "STEER TO THE SHOULDER"),
        "halt": (0, "BRAKE TO A FULL STOP"),
        "off": (0, "ENGINE OFF LAST"),
        "dont": (1, "REACHING FOR THE MAT"),
        "stopped": (1, "DRIVING IT AGAIN"),
        "tow": (0, "CALL A TOW"),
        "stack": (1, "STACKED MATS"),
        "hook": (0, "ONE MAT, HOOKED DOWN"),
    },
    height={"catch": 0.72},
    extra=extra,
    grade=grade,
)
