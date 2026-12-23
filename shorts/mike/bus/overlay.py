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
First one out|helps the next|one through.
Hatch jammed?|Get away|from the smoke,|and find|an exit window.
Don't count|on smashing it.|A fist|just bounces off.|Many bus windows|are two panes|of tempered glass.|Some are laminated,|and in|Triple A's|car window tests,|not one|of six tools|got through that.|So don't break it.|Open it.
On its side,|that window's|overhead,|and heavy.|In one crash|investigation,|it took|eighty-five pounds|of push.|So team up.
Two people|step up|on the seats.|Pull the|release bar,|hands flat|on the frame,|and drive up|with your legs.|Together.
Someone holds it,|because it can|swing shut.|Boost people up|one at a time.|Sit on the edge,|slide down|feet first.|Don't jump.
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
                else (
                    Y
                    if re.search(
                        r"mike|home\.|low|braces|feet|arms?|hatch|handle|push|hold|911|upwind|cleaner|risk|seventy|belt|circus|knees|emergency|hundred|disaster|seat below|landing|buckle|frame",
                        s,
                        re.I,
                    )
                    else F
                )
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
            [[(-1, -1), (1, 1)], [(1, -1), (-1, 1)]]
            if bad
            else [[(-1, 0), (-0.31, 0.73), (1, -0.86)]]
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
    if n in INSERT:
        from panels8 import notes

        notes(d, txt, n, t, u)
    if n in TAGS or n in INSERT and n != "load":
        s = TAGS.get(n)
        bad = n in ("fall", "door", "fumes")
        if n in INSERT:
            s = {
                11: "FIRST ONE OUT HELPS THE NEXT",
                12: "JAMMED? FIND AN EXIT WINDOW",
                13: "TRIES TO SMASH THE GLASS",
                14: "TEAM UP",
                15: "PUSH TOGETHER, WITH YOUR LEGS",
                16: "HOLD IT OPEN",
            }[next(p for p in range(16, 10, -1) if t >= ROWS[p - 1][0][1])]
            bad = s.startswith("TRIES")
            if bad and t >= when(13, "open"):
                s, bad = "OPEN IT, DON'T BREAK IT", False
            if n == "descent":
                s = "SLIDE DOWN, DON'T JUMP"
        f = fitted(s, 59, 868)
        w = f.getlength(s) / 2 + 74
        d.rounded_rectangle(
            (540 - w, 93, 540 + w, 216),
            35,
            fill=(7, 10, 15, 231),
            outline=(255, 255, 255, 151),
            width=3,
        )
        mark(601 - w, 155, bad, 30)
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
        if u < 0.64:
            txt("ROOF HATCH", 333, 75, Y, 8)
        else:
            txt("EXIT", 978, 81, Y, 8, x=309)
            d.line([(185, 978), (111, 978)], fill=K, width=21)
            d.line([(185, 978), (111, 978)], fill=Y, width=10)
            d.ellipse((103, 969, 121, 987), fill=Y)
    if n == "stat":
        txt("−77%", 300, 234, Y, 14)
        txt("estimated risk of death in a rollover (NHTSA)", 414, 43, F, 6)
    if n == "case":
        mark(541, 896, True, 164)
    if n == "verge":
        txt("100 ft", 213, 161, Y, 12)
        txt("(about 30 m)", 346, 64, F, 7)
    if n == "call" and t >= when(17, "never"):
        txt("NEVER GO BACK IN", 252, 86, R)
    y = {
        "section": 0.848,
        "plunge": 0.848,
        "turn": 0.836,
        "hook": 0.865,
        "button": 0.836,
        "circus": 0.859,
        "curve": 0.83,
        "wheel": 0.833,
        "inside": 0.84,
        "roll": 0.832,
        "engine": 0.83,
        "wreck": 0.83,
        "fall": 0.867,
        "brace": 0.851,
        "release": 0.855,
        "fasten": 0.136,
        "hero": 0.899,
        "stat": 0.919,
        "door": 0.865,
        "handle": 0.866,
        "escape": 0.873,
        "verge": 0.842,
        "aid": 0.878,
        "low": 0.919,
        "find": 0.846,
        **dict.fromkeys(INSERT, 0.887),
        "glasses": 0.838,
        "case": 0.847,
        "fumes": 0.873,
        "call": 0.915,
        "porch": 0.849,
        "react": 0.846,
        "chase": 0.855,
        "catch": 0.706,
        "hug": 0.899,
    }.get(n, 0.79)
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
                    np.asarray(canvas),
                    (frame.shape[1], frame.shape[0]),
                    interpolation=cv2.INTER_AREA,
                )
            ),
        ).convert("RGB")
    )


def fx(raw, t, n, u, draft):
    if n in ("section", "plunge", "turn"):
        return cv2.bilateralFilter(raw, 5, 33, 2)
    if draft:
        if n in ("aid", "verge"):
            blurred = cv2.GaussianBlur(raw, (0, 0), 0.964)
            filtered = cv2.bilateralFilter(blurred, 11, 53, 4)
            raw = cv2.addWeighted(
                filtered, 1.23, cv2.GaussianBlur(filtered, (0, 0), 2.94), -0.23, 0
            )
        a = cv2.medianBlur(raw, 3)
        if n in (
            "react",
            "chase",
            "catch",
            "aid",
            "wheel",
            "inside",
            "call",
            "porch",
            "hug",
            "verge",
            "curve",
            "engine",
            "roll",
            "glasses",
            "hero",
            *INSERT,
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
        raw = cv2.addWeighted(raw, 1.27, cv2.GaussianBlur(raw, (5, 5), 1.22), -0.27, 0)
    a = raw.astype("f")
    if not draft and n in ("react", "chase", "call"):
        a = lens_background(a, n, u)
    h, w = a.shape[:2]
    sc = w / 360
    yy, xx = np.mgrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j].astype("f")
    a *= (1 - 0.127 * xx**2 - 0.104 * yy**2)[:, :, None]
    if n in ("curve", "wheel"):
        a = optics(a, t, n)
    if (
        (n in ("thrust", "boost") and t > when(15, "legs"))
        or n
        in (
            "curve",
            "engine",
            "wreck",
            "roll",
            "wheel",
            "verge",
            "aid",
            "call",
            "escape",
            "lend",
            "descent",
        )
        or (n == "handle" and t > when(10, "handle"))
    ):
        rng = np.random.default_rng(round(t * 240))
        drops = np.zeros((h, w), np.uint8)
        for x, y, k in rng.random((530, 3)):
            X, Y1 = int(x * w), int(y * h)
            if n in ("thrust", "boost") and (y > 0.42 or x < 0.13 or x > 0.87):
                continue
            if n == "handle" and (x > 0.5 or y < 0.29 or y > 0.78):
                continue
            if n == "call" and y > 0.28:
                continue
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
        if n in ("verge", "aid") or (n in ("engine", "wreck") and t >= when(4, "flames")):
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
        if n in ("roll", "engine", "curve", "wheel"):
            # A short shutter streak with a sharp core. Nothing crosses an edit point.
            strength = {
                "curve": 0.23 + 0.19 * u,
                "wheel": 0.47,
                "roll": 0.41 * min(1, u * u * 1.7),
                "engine": 0.47 * max(0, 1 - u * 2.04),
            }[n]
            size = round(sc * strength * 19) * 2 + 1
            streak = np.zeros((size, size), np.float32)
            end = size - 1
            cv2.line(
                streak,
                (0, int(end * (0.18 if n == "roll" else 0.43))),
                (end, int(end * (0.82 if n == "roll" else 0.57))),
                1.0,
                1,
            )
            a = cv2.addWeighted(
                a, 1 - strength, cv2.filter2D(a, -1, streak / streak.sum()), strength, 0
            )
        if n == "wheel":
            spray = np.zeros_like(a)
            for f, g, k in rng.random((624, 3)):
                x1 = int((0.308 + 0.8 * f) * w)
                y1 = int((0.692 - 0.365 * g * f + 0.12 * f * f) * h)
                cv2.line(
                    spray,
                    (x1, y1),
                    (x1 + round(15 * k * sc), y1 - round((g - 0.43) * 19 * k * sc)),
                    (71 * k, 126 * k, 184 * k),
                    max(1, int(sc)),
                )
            a += 0.63 * spray + 0.42 * cv2.GaussianBlur(spray, (0, 0), 3 * sc)
        if n in ("roll", "engine"):
            d = t - when(4, "slams")
            if -0.056 < d < when(4, "flames") - when(4, "slams") - 0.09:
                hot = np.zeros_like(raw)
                # Fragments move ballistically. Vary their length with the turning face.
                direction = -1 if n == "roll" else 1
                burst = min(1, max(0, d + 0.06) * 1.6)
                origin = 0.236 if n == "roll" else 0.64 - 0.33 * burst
                glass = np.zeros_like(raw)
                stream = np.random.default_rng(518)
                for phase, velocity, lift, twist in stream.random((92, 4)):
                    age = (d - phase * 0.83) % 0.73
                    px = (origin + direction * (velocity - 0.41) * age * 1.59) * w
                    py = (0.635 + 0.18 * age - lift * age * 0.91 + age * age * 0.99) * h
                    angle = twist * 5 + age * (3 + phase * 11)
                    dx = math.sin(angle) * sc * 5
                    dy = math.cos(angle) * sc * 5
                    corners = np.array(
                        [
                            (px + dx, py + dy),
                            (px - dx, py - dy),
                            (px - dy * twist, py + dx * twist),
                        ],
                        np.int32,
                    )
                    cv2.fillConvexPoly(glass, corners, (93, 165, 205))
                a += (
                    glass
                    * (0.45 + 0.42 * math.cos(d * 15) ** 2)
                    * min(1, (when(4, "flames") - t) * 1.37)
                )
                for x, y, k in rng.random((128, 3)):
                    v = x**2
                    X, Y1 = (
                        int(w * (origin + direction * (0.42 * v + 0.092 * math.sin(29 * t)))),
                        int(h * (0.661 - y * 0.26 * v + 0.085 * v * v)),
                    )
                    cv2.line(
                        hot,
                        (X, Y1),
                        (
                            X + (-1 if n == "roll" else 1) * int(33 * k * sc),
                            Y1 + int((0.52 - y) * 28 * k * sc),
                        ),
                        (255, int(112 + 120 * k), 58),
                        max(1, int(sc)),
                        cv2.LINE_AA,
                    )
                a += hot * min(1, (when(4, "flames") - t) * 1.37)
                a += cv2.GaussianBlur(hot, (0, 0), 3 * sc) * min(1, (when(4, "flames") - t) * 1.37)
    if n == "glasses":
        a *= min(1, max(0, (1 - u) * 2.14))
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
        *INSERT,
    ):
        a *= np.array([1.11, 1.038, 0.99], "f") if draft else np.array([1.01, 0.994, 0.99], "f")
    if draft and n in ("signal", "thrust", "boost", "grips", "rebound", "descent", "lend"):
        a += np.minimum(255 - a, np.sqrt(np.maximum(a, 0)) * 2.1).clip(min=0)
    if n == "detour" and t >= when(12, "find"):
        v = np.clip((yy - 0.42) / 0.31, 0, 1)
        a *= 1 - 0.78 * (v * v * (3 - 2 * v))[:, :, None]
    if n == "inside":
        a *= 1 if int(u * 12) not in (3, 6, 7, 10) else 0.59
    if n == "hero" and draft:
        a[:, :, 0] *= 1 + 0.155 * np.maximum(0.7 - xx, 0) * (
            0.64 + 0.28 * math.sin(t * 17) + 0.18 * math.sin(t * 31)
        )
    if n in ("curve", "wheel", "roll", "engine", "wreck", "aid", "verge", "call") and draft:
        a *= 1.24
    if not draft and n in ("hero", "button", "hook", "porch", "call"):
        strength = {"hero": 0.31, "button": 0.21, "hook": 0.135, "porch": 0.15, "call": 0.17}[n]
        a *= 1 - strength * np.clip(1 - a / 256, 0, 1)
        if n in ("hook", "button"):
            # Keep the illuminated switch distinct from the nickel plate.
            red = np.clip((a[:, :, 0] - a[:, :, 1] - 54) / 39, 0, 1) * np.clip(
                (21 - np.abs(a[:, :, 1] - a[:, :, 2])) / 12, 0, 1
            )
            a[:, :, 1:] *= 1 - 0.47 * red[:, :, None]
    if not draft and n == "inside":
        a *= 1 + 0.12 * np.clip(1 - a / 245, 0, 1)
    a = 1.05 * a - 6
    bloom = np.maximum(a - 202, 0)
    sm = cv2.resize(bloom, (180, 320), interpolation=cv2.INTER_AREA)
    gl = 0.18 * cv2.GaussianBlur(sm, (0, 0), 3) + 0.115 * cv2.GaussianBlur(sm, (0, 0), 12)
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


def optics(a, t, n):
    h, w = a.shape[:2]
    path = W / "tracking" / f"{n}_{round(t*100000)}.json"
    if not path.exists():
        return a
    for group in json.loads(path.read_text()):
        points = np.float32(group) * [w, h]
        if n == "curve":
            p, q = points
            y, x = np.ogrid[:h, :w]
            v = q - p
            d = np.linalg.norm(v)
            along = ((x - p[0]) * v[0] + (y - p[1]) * v[1]) / max(1, d * d)
            across = np.abs((x - p[0]) * v[1] - (y - p[1]) * v[0]) / max(1, d)
            cloud = np.exp(-((across / (w * 0.021 + np.maximum(0, along) * d * 0.19)) ** 2))
            light = cloud * np.exp(-np.maximum(0, along) * 1.26) * np.clip(along * 14 + 1, 0, 1)
            glow = np.exp(-np.hypot(x - p[0], y - p[1]) / (w * 0.043))
            a += (glow * 126 + light * 152)[:, :, None] * np.array([0.71, 0.89, 1])
        else:
            # Shutter integration in the wheel plane, masked to the tyre and hub.
            mat = cv2.getPerspectiveTransform(
                np.float32([[-1, -1], [1, -1], [1, 1], [-1, 1]]), np.float32(points)
            )
            inv = np.linalg.inv(mat)
            mask = np.zeros((h, w), "f")
            q = np.linspace(0, 2 * math.pi, 96)
            xy = cv2.perspectiveTransform(
                np.float32(np.stack((np.cos(q), np.sin(q)), 1))[None], mat
            )
            cv2.fillConvexPoly(mask, np.int32(xy[0]), 1)
            mask = cv2.GaussianBlur(mask, (0, 0), max(1, w * 0.006))[:, :, None]
            blurred = np.zeros_like(a)
            for theta in np.linspace(-0.171, 0.171, 11):
                c, s = math.cos(theta), math.sin(theta)
                blurred += cv2.warpPerspective(
                    a,
                    mat @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ inv,
                    (w, h),
                    borderMode=cv2.BORDER_REFLECT,
                )
            a += (blurred / 11 - a) * mask * 0.84
    return a


def lens_background(rgb, n, u):
    """Defocus the garden/highlight edges outside the action, in normalized camera coordinates."""
    h, w = rgb.shape[:2]
    y, x = np.mgrid[:h, :w].astype("f")
    x /= w
    y /= h

    def ease(v):
        k = np.clip(v, 0, 1)
        return k * k * (3 - 2 * k)

    def surround(cx, cy, rx, ry):
        return ease((((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 - 1.03) * 2.7)

    if n == "react":
        gate = surround(0.477, 0.533, 0.377, 0.335) * ease((0.625 - y) / 0.21)
    elif n == "call":
        gate = ease((0.462 - x) / 0.083) * ease((0.573 - y) / 0.037)
    elif n == "chase":
        gate = ease((0.215 - y) / 0.068) * ease((0.475 - x) / 0.14)
    else:
        return rgb
    radius = w * (0.0039 if n == "call" else 0.0029)
    return rgb + (cv2.GaussianBlur(rgb, (0, 0), radius) - rgb) * gate[:, :, None]
