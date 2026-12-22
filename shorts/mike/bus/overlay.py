"""All copy and motion cues share paragraph/word positions with the reading."""

from script import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2, math, functools, subprocess

cv2.setNumThreads(1)
Y = "#FFD93B"
R = "#FF4A3D"
G = "#4AF397"
K = "#0b0c11"
F = "#ffffff"
PHRASES = """If your bus|flips over|and catches fire,|and you want|to live,|don't hit|that seat belt|button.
The bus|is on its side.|You're not|sitting anymore.|You're hanging|from a wall.|Let go,|and you fall|across|the whole bus.
The only people|who stick|that landing|were raised by|circus cats.
Friday night.|A man is riding|the bus home|when it skids|on a wet curve,|tips,|and slams down|on its side.|Flames climb|out of the engine|in back.
He punches|the buckle|and drops.|There goes|his ankle.|He crawls|to the front door.|It's flat|against the road.|So he stands up|to reach|the windows overhead,|right into|the smoke.|A few breaths,|and he's down.|He|never made it home.
But even when|the bus is|on its side|and burning,|Mike always|comes home.
First, his belt|was on|before the crash.|In a rollover,|that cuts|your risk|of dying|by an estimated|seventy-seven percent.
Now he braces.|Feet on|the seat below,|one arm|locked around|the frame.|Then he clicks|it open,|and climbs|down slow.
Stay low.|Smoke rises.|The cleaner air|is down|by your knees.
Skip the|front door.|Look for|the roof hatch.|Most days,|it's stuck|up on the ceiling.|Tonight the ceiling|is a wall,|and that hatch|is a door.|Turn the handle|and push.
If it's jammed,|find a window|marked|emergency exit,|and have someone|hold it up,|because it can|swing shut.
Leave the bag.|Get a hundred|feet away,|upwind|and clear|of traffic,|and call|nine one one.|Never go|back in.
Another day,|another disaster.|And Mike always|comes home.""".splitlines()


def groups():
    out = []
    for row, line in zip(ROWS, PHRASES):
        j = 0
        for s in line.split("|"):
            a = words(s)
            assert len(a) <= 4 and a == [w for w, *_ in row[j : j + len(a)]], s
            text = {"seventy-seven percent.": "77%.", "nine one one.": "911."}.get(s, s)
            c = (
                R
                if re.search(
                    r"fire|don't|button|fall|skids|slams|drops|ankle|smoke|breaths|he's down|never|shut|back in|burning|jammed",
                    s,
                    re.I,
                )
                else Y
                if re.search(
                    r"mike|home\.|low|braces|feet|arms?|hatch|handle|push|hold|911|upwind|cleaner|risk|seventy|belt|circus|knees|emergency|hundred|disaster|seat below|landing|buckle|frame",
                    s,
                    re.I,
                )
                else F
            )
            out.append((row[j][1], row[j + len(a) - 1][2], text, c))
            j += len(a)
        assert j == len(row)
    return out


CAPS = groups()
TAGS = {
    "fall": "UNBUCKLES WITHOUT BRACING",
    "door": "TRIES THE BLOCKED DOOR",
    "fumes": "STANDS UP IN THE SMOKE",
    "brace": "BRACE FIRST, THEN UNBUCKLE",
    "release": "BRACE FIRST, THEN UNBUCKLE",
    "low": "STAY LOW",
    "find": "ROOF HATCH = YOUR DOOR",
    "turn": "ROOF HATCH = YOUR DOOR",
    "handle": "ROOF HATCH = YOUR DOOR",
    "escape": "ROOF HATCH = YOUR DOOR",
}


@functools.lru_cache(128)
def font(px):
    f = ImageFont.truetype(str(ROOT / "shorts/fonts/Figtree[wght].ttf"), int(px))
    f.set_variation_by_axes([900])
    return f


def fitted(s, size, width):
    return font(int(min(size, width / font(size).getlength(s) * size)))


def captions(frame, t, n, u):
    # 1080 layout units, rasterized once before the final reduction.
    canvas = Image.new("RGBA", (1080, 1920))
    d = ImageDraw.Draw(canvas)

    def txt(s, y, px=108, c=F, stroke=12, width=980, x=540):
        f = fitted(s, px, width)
        d.text((x, y), s, font=f, fill=c, anchor="mm", stroke_width=stroke, stroke_fill=K)

    def mark(x, y, bad, r):
        c = R if bad else G
        paths = (
            [[(-1, -1), (1, 1)], [(1, -1), (-1, 1)]] if bad else [[(-1, 0), (-0.31, 0.73), (1, -0.86)]]
        )
        for path in paths:
            for sw, cc in [(0.74, K), (0.49, c)]:
                d.line(
                    [(x + int(r * a), y + int(r * b)) for a, b in path],
                    fill=cc,
                    width=int(r * sw),
                    joint="curve",
                )

    if n in ("hook", "button"):
        txt("BUS FLIPPED AND BURNING?", 157, 91, stroke=11)
        txt("DON’T HIT THAT BUTTON", 259, 94, R, 11)
    if n in TAGS:
        s = TAGS[n]
        f = fitted(s, 59, 868)
        w = f.getlength(s) / 2 + 74
        d.rounded_rectangle(
            (540 - w, 93, 540 + w, 216),
            35,
            fill=(7, 10, 15, 231),
            outline=(255, 255, 255, 151),
            width=3,
        )
        mark(601 - w, 155, n in ("fall", "door", "fumes"), 30)
        txt(s, 151, 59, F, 0, 868, 586)
    if n in ("section", "plunge"):
        txt("LEFT WINDOWS", 348, 47, Y, 6)
        txt("ROAD", 1470, 47, F, 6)
        end = int(1003 + 141 * min(1, 5 * u))
        if t < when(2, "fall"):
            pts = [
                (520, 832),
                (560, 832),
                (560, end - 60),
                (617, end - 60),
                (540, end + 25),
                (463, end - 60),
                (520, end - 60),
            ]
            d.polygon(pts, R, outline=K, width=6)
    if n == "turn":
        txt("ROOF HATCH" if u < 0.52 else "EXIT", 393, 75, Y, 8)
        if u > 0.64:
            d.line([(462, 447), (132, 725), (113, 979)], fill=Y, width=10)
    if n == "stat":
        txt("−77%", 334, 234, Y, 14)
        txt("estimated risk of death in a rollover (NHTSA)", 460, 43, F, 6)
    if n == "case":
        mark(541, 896, True, 164)
    if n == "verge":
        txt("100 ft", 213, 161, Y, 12)
        txt("(about 30 m)", 346, 64, F, 7)
    if n == "call" and t >= when(12, "never"):
        txt("NEVER GO BACK IN", 252, 86, R)
    y = {
        "section": 0.848,
        "plunge": 0.848,
        "hook": 0.79,
        "brace": 0.806,
        "fasten": 0.81,
        "hero": 0.844,
        "door": 0.8,
        "handle": 0.793,
        "verge": 0.831,
        "low": 0.893,
        "hug": 0.636 if t >= when(13, "comes") else 0.824,
    }.get(n, 0.724)
    for start, end, s, c in reversed(CAPS):
        if start <= t or t == 0 and start == CAPS[0][0]:
            if t < end + 0.157:
                txt(
                    s.replace("'", "’"),
                    int(1920 * y),
                    int(114 + 6 * max(0, 1 - (t - start) * 8)),
                    c,
                    13,
                    962,
                )
            break
    return np.asarray(
        Image.alpha_composite(
            Image.fromarray(frame).convert("RGBA"),
            Image.fromarray(
                cv2.resize(
                    np.asarray(canvas), (frame.shape[1], frame.shape[0]), interpolation=cv2.INTER_AREA
                )
            ),
        ).convert("RGB")
    )


def fx(raw, t, n, u, draft):
    if draft:
        a = cv2.medianBlur(raw, 3)
        if n in (
            "porch",
            "hug",
            "verge",
            "curve",
            "engine",
            "roll",
            "glasses",
            "hero",
            "support",
            "stat",
            "release",
            "brace",
            "handle",
            "fasten",
            "low",
        ):
            # Spatial filter only: avoid ghosting across a moving arm or the windshield.
            guide = cv2.GaussianBlur(a, (7, 7), 1.48)
            a = cv2.addWeighted(guide, 0.82, a, 0.18, 0)
        a = cv2.bilateralFilter(a, 7, 47, 3)
        raw = cv2.addWeighted(a, 1.26, cv2.GaussianBlur(a, (7, 7), 2.1), -0.26, 0)
    else:
        raw = cv2.bilateralFilter(raw, 5, 31, 2.7)
    a = raw.astype("f")
    h, w = a.shape[:2]
    sc = w / 360
    yy, xx = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j].astype("f")
    a *= (1 - 0.127 * xx**2 - 0.104 * yy**2)[:, :, None]
    if n in ("curve", "engine", "roll", "verge", "call"):
        rng = np.random.default_rng(round(t * 240))
        drops = np.zeros((h, w), np.uint8)
        for x, y, k in rng.random((530, 3)):
            X, Y1 = int(x * w), int(y * h)
            length = round((3 + 20 * k**4) * sc)
            cv2.line(
                drops,
                (X, Y1),
                (X - int(length * 0.28), Y1 + length),
                int(14 + 62 * k * k),
                1,
                cv2.LINE_AA,
            )
        a += drops[:, :, None] * np.array([0.65, 0.88, 1], np.float32)
        if n in ("verge", "engine"):
            sparks = np.zeros((h, w, 3), "f")
            for x, y, k in rng.random((136, 3)):
                px, py = int(w * (0.2 + x * 0.52 - 0.14 * y)), int(h * (0.557 - 0.373 * y))
                cv2.line(
                    sparks,
                    (px, py),
                    (px + int(sc * k), py + int(sc * 3 * k)),
                    (174 * k, 87 * k, 26 * k),
                    1,
                    cv2.LINE_AA,
                )
            a += sparks + cv2.GaussianBlur(sparks, (0, 0), 2 * sc)
        if n == "roll":
            d = t - when(4, "slams")
            if -0.11 < d < 1.01:
                hot = np.zeros_like(raw)
                for x, y, k in rng.random((128, 3)):
                    v = x**2
                    X, Y1 = int(w * (0.311 - 0.37 * v)), int(h * (0.661 - y * 0.26 * v + 0.085 * v * v))
                    cv2.line(
                        hot,
                        (X, Y1),
                        (X - int(27 * k * sc), Y1 + int((0.52 - y) * 28 * k * sc)),
                        (255, int(112 + 120 * k), 58),
                        max(1, int(sc)),
                        cv2.LINE_AA,
                    )
                a += hot * min(1, (1.01 - d) * 2)
                a += cv2.GaussianBlur(hot, (0, 0), 3 * sc) * 1.1
    if n == "glasses":
        a *= min(1, max(0, (1 - u) * 2.14))
    if n in ("section", "plunge", "turn"):
        a *= np.array([0.77, 0.89, 1.01], "f")
    if n in (
        "hook",
        "hero",
        "button",
        "brace",
        "low",
        "handle",
        "escape",
        "release",
        "fumes",
        "door",
        "fall",
        "inside",
        "stat",
        "support",
    ):
        a *= np.array([1.11, 1.038, 0.99], "f") if draft else np.array([1.01, 0.994, 0.99], "f")
    bloom = np.maximum(a - 169, 0)
    sm = cv2.resize(bloom, (180, 320), interpolation=cv2.INTER_AREA)
    gl = 0.34 * cv2.GaussianBlur(sm, (0, 0), 3) + 0.45 * cv2.GaussianBlur(sm, (0, 0), 12)
    a += cv2.resize(gl, (w, h)) * (1 - a / 330)
    return np.uint8(np.clip(a, 0, 255))


def process(raw, t, draft=True, copy=True):
    n = shot(t)
    a, b = SHOTS[n]
    u = (t - a) / (b - a)
    img = fx(raw, t, n, u, draft)
    if not draft:
        img = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    return captions(img, t, n, u) if copy else img


if __name__ == "__main__":
    print(len(CAPS), "caption groups")
