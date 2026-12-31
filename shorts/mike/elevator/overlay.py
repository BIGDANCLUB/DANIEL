"""Captions, tags, figures and the finishing grade. Same type and rules as BUS-001."""

from script import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2, math, functools

cv2.setNumThreads(1)
Y, R, G, K, F = "#FFD93B", "#FF4A3D", "#4AF397", "#0b0c11", "#ffffff"
PHRASES = """If your elevator|drops out|from under you,|and you want|to live,|don't jump.
With no brakes,|a hundred foot fall|ends at about|fifty-five miles|an hour.|Your best jump?|Maybe six.
The only one|who can time|that jump|is a kangaroo|with a stopwatch.
Late night|at the office.|A man rides|down alone.|Then,|a bang overhead.|A cable snaps,|the lights flicker,|and the car|takes off|down the shaft.
He hammers|every button.|Nothing.|So he waits|for the bottom,|and he jumps.|The brakes|bite first.|He slams|into the floor,|and there goes|his knee.|Now the car|is hanging|between floors.|He pries|the doors open|and starts|to climb out.|He slips.|And under that gap|is nothing|but shaft.|He never|made it home.
But even when|the elevator falls,|Mike always|comes home.
First,|he doesn't panic.|Most elevators|hang from|four to eight|cables,|and typically,|just one|can hold|the car.
Still dropping?|He gets down.|Flat on|his back,|spread out,|so the hit|lands across|his whole body,|not just|his legs.|Arms over|his face|and head,|because pieces|of the ceiling|can come down.|It's no guarantee.|It's his|best shot.
Up top,|a governor feels|the car going|too fast.|It trips,|and steel jaws|under the car|bite the rails.
It stops|between floors.|And this is where|people die.|In one year,|two men|in New York|were killed|trying to climb|out of|stuck elevators.
So he leaves|the doors alone.|He hits|the alarm,|picks up|the phone,|and waits|at the back.|No answer?|Call|nine one one.
Then he|stays put|until trained|rescuers open|the doors|from outside.
Another day,|another disaster.|And Mike always|comes home.""".splitlines()
RED = r"drops out|jump|snaps|bang|flicker|takes off|shaft|hammers|nothing|slams|knee|hanging|pries|climb|slips|never|made it|elevator falls|dropping|ceiling|come down|too fast|people die|killed|stuck|no guarantee|fifty|an hour"
YEL = r"mike|home\.|kangaroo|stopwatch|just one|can hold|flat|his back|spread|whole body|arms|face|and head|best shot|jaws|rails|governor|doors alone|alarm|phone|at the back|911|nine|stays|rescuers|trained|panic|six|disaster"


def groups():
    out = []
    for row, line in zip(ROWS, PHRASES, strict=True):
        j = 0
        for s in line.split("|"):
            a = words(s)
            assert a and len(a) <= 4 and a == [w for w, *_ in row[j : j + len(a)]], (s, row[j : j + len(a)])
            text = {"nine one one.": "911."}.get(s, s)
            low = s.lower()
            c = Y if low in ("best jump?",) else R if re.search(RED, low) else Y if re.search(YEL, low) else F
            out.append((row[j][1], row[j + len(a) - 1][2], text, c))
            j += len(a)
        assert j == len(row)
    return out


CAPS = groups()
TAGS = {
    **dict.fromkeys(("wait", "slam"), (1, "TRIES TO TIME A JUMP")),
    "pry": (1, "PRIES THE DOORS OPEN"),
    **dict.fromkeys(("climb", "slip"), (1, "CLIMBS OUT")),
    "cables": (0, "ONE CABLE CAN HOLD IT"),
    **dict.fromkeys(("down", "flat"), (0, "FLAT ON YOUR BACK")),
    **dict.fromkeys(("cover", "odds"), (0, "COVER YOUR HEAD")),
    **dict.fromkeys(("governor", "jaws"), (0, "THE BRAKES GRAB THE RAILS")),
    "alone": (0, "LEAVE THE DOORS ALONE"),
    **dict.fromkeys(("alarm", "phone", "back", "dial"), (0, "ALARM, PHONE, WAIT")),
    **dict.fromkeys(("stay", "rescue"), (0, "WAIT FOR TRAINED RESCUERS")),
}
HEIGHT = {"hero": 0.885, "catch": 0.72, "hug": 0.899, "porch": 0.86, "flat": 0.88, "alarm": 0.88, "dial": 0.885, "odds": 0.86}


@functools.lru_cache(128)
def font(px):
    f = ImageFont.truetype(str(ROOT / "shorts/fonts/Figtree[wght].ttf"), int(px))
    f.set_variation_by_axes([900])
    return f


def fitted(s, size, width):
    return font(int(min(size, width / font(size).getlength(s) * size)))


def arrow(d, x, y0, y1, w, c):
    """Vertical arrow whose full length, tip included, is |y1 - y0|."""
    s = 1 if y1 > y0 else -1
    head = min(1.15 * w, 0.62 * abs(y1 - y0))
    neck = y1 - s * head
    pts = [(x - w * 0.3, y0), (x + w * 0.3, y0), (x + w * 0.3, neck), (x + w * 0.8, neck), (x, y1), (x - w * 0.8, neck), (x - w * 0.3, neck)]
    d.polygon(pts, c, outline=K, width=7)


def captions(frame, t, n, u):
    canvas = Image.new("RGBA", (1080, 1920))
    d = ImageDraw.Draw(canvas)

    def txt(s, y, px=108, c=F, stroke=12, width=980, x=540):
        d.text((x, y), s.replace("'", "’"), font=fitted(s, px, width), fill=c, anchor="mm", stroke_width=stroke, stroke_fill=K)

    def mark(x, y, bad, r):
        paths = [[(-1, -1), (1, 1)], [(1, -1), (-1, 1)]] if bad else [[(-1, 0), (-0.31, 0.73), (1, -0.86)]]
        for path in paths:
            for sw, cc in ((0.74, K), (0.49, R if bad else G)):
                d.line([(x + int(r * a), y + int(r * b)) for a, b in path], fill=cc, width=int(r * sw), joint="curve")

    if n in ("panic", "claw", "leap"):
        txt("ELEVATOR FALLING?", 157, 104, stroke=12)
        txt("DON'T JUMP", 276, 128, R, 13)
    if n in TAGS:
        bad, s = TAGS[n]
        f = fitted(s, 59, 868)
        w = f.getlength(s) / 2 + 74
        d.rounded_rectangle((540 - w, 93, 540 + w, 216), 35, fill=(7, 10, 15, 231), outline=(255, 255, 255, 151), width=3)
        mark(601 - w, 155, bad, 30)
        txt(s, 151, 59, F, 0, 868, 586)
    if n == "speed":
        # Lengths in the true ratio, 18 px per mph.
        grow = min(1, max(0, (t - when(2, "ends")) / 0.55))
        grow = 1 - (1 - grow) ** 3
        if grow > 0.05:
            arrow(d, 678, 330, 330 + 990 * grow, 118, R)
            if t >= when(2, "fifty") - 0.05:
                txt("55", 700, 150, F, 13, 300, 875)
                txt("mph", 806, 66, F, 9, 300, 875)
        if t >= when(2, "maybe") - 0.05:
            arrow(d, 875, 1320, 1212, 92, Y)
            txt("6 mph", 1140, 78, Y, 10, 300, 875)
        txt("100 ft (about 30 m)", 236, 62, F, 8, 700)
    if n == "cables":
        if t < when(7, "just"):
            if t >= when(7, "four"):
                txt("4 to 8 cables", 330, 104, Y, 12)
        else:
            txt("1", 372, 230, Y, 16)
    if n == "odds":
        txt("No position guarantees survival.", 292, 56, F, 8)
    if n == "toll" and t >= when(10, "two") - 0.05:
        txt("2 KILLED", 236, 158, R, 14)
        txt("New York City, 2015", 372, 66, F, 9)
        txt("(NYC Dept. of Buildings)", 446, 46, F, 7)
    y = HEIGHT.get(n, 0.862)
    for start, end, s, c in reversed(CAPS):
        if start <= t or start == CAPS[0][0]:
            if t < end + 0.157:
                txt(s, int(1920 * y), int(114 + 6 * max(0, 1 - (t - start) * 8)), c, 13, 962)
            break
    over = cv2.resize(np.asarray(canvas), (frame.shape[1], frame.shape[0]), interpolation=cv2.INTER_AREA)
    return np.asarray(Image.alpha_composite(Image.fromarray(frame).convert("RGBA"), Image.fromarray(over)).convert("RGB"))


def fx(raw, t, n, u, draft):
    if draft:
        raw = cv2.bilateralFilter(cv2.medianBlur(raw, 3), 5, 28, 2)
    raw = cv2.addWeighted(raw, 1.27, cv2.GaussianBlur(raw, (5, 5), 1.22), -0.27, 0)
    a = raw.astype("f")
    h, w = a.shape[:2]
    yy, xx = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j].astype("f")
    a *= (1 - 0.127 * xx**2 - 0.104 * yy**2)[:, :, None]
    if n in ("drop", "speed"):
        # Vertical shutter streak away from the car.
        size = 2 * round(w * (0.012 if n == "speed" else 0.03 * u)) + 1
        if size > 1:
            keep = np.clip((xx + (0.05 if n == "speed" else 0.12)) * 5, 0, 1)[:, :, None]
            a += (cv2.blur(a, (1, size)) - a) * keep
    if n in ("panic", "claw", "leap", "wait", "hero", "calm", "down", "flat", "cover", "odds", "mash"):
        a *= np.array([1.02, 0.992, 0.985], "f")
    if n == "glasses":
        a *= min(1, max(0, (1 - u) * 2.4))
    if n == "porch":
        a *= 1 - 0.15 * np.clip(1 - a / 256, 0, 1)
    a = 1.05 * a - 6
    bloom = cv2.resize(np.maximum(a - 202, 0), (180, 320), interpolation=cv2.INTER_AREA)
    glow = 0.18 * cv2.GaussianBlur(bloom, (0, 0), 3) + 0.115 * cv2.GaussianBlur(bloom, (0, 0), 12)
    a += cv2.resize(glow, (w, h)) * (1 - a / 330)
    return np.uint8(np.clip(a, 0, 255))


def process(raw, t, draft=True, copy=True):
    n = shot(t)
    a, b = SHOTS[n]
    u = (t - a) / (b - a)
    img = fx(raw, t, n, u, draft)
    if not draft:
        img = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    return captions(img, t, n, u) if copy else img
