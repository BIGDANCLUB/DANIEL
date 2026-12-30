"""Shared captions, tags and finishing grade for one-file-per-episode overlays.

An episode calls setup(...) once and re-exports process and captions."""

from script import *
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2, math, functools

cv2.setNumThreads(1)
Y, R, G, K, F = "#FFD93B", "#FF4A3D", "#4AF397", "#0b0c11", "#ffffff"
# Where the Shorts app leaves room, measured on an iPhone screenshot (1080x1920 film pixels):
# above 215 the back and search buttons, below 1600 the channel name and Subscribe,
# right of 920 the like and share column from 1020 down, and about 48 px cropped off each side.
TOP, LOW, RIGHT = 225, 1590, 912
LINE, WIDE = 0.75, 710  # caption centre as a share of the height, widest caption


class C:
    """Per-episode configuration."""
    phrases, red, yel, caps, tags, height = [], "", "", [], {}, {}
    title, opening = ("", ""), ()
    numbers = {}
    shift = {}  # sideways nudge of a tag, for a shot whose head sits under it
    two = False  # two-line captions: one even size, held longer, readable on any picture (RUN-007 v2 on)
    stamps = ()  # (time, y as a share of the height): big cross over the picture for half a second
    extra = staticmethod(lambda n, t, u, pen: None)
    grade = staticmethod(lambda a, n, t, u: a)


def setup(**k):
    for key, v in k.items():
        setattr(C, key, staticmethod(v) if callable(v) else v)
    if isinstance(C.phrases, str):
        C.phrases = C.phrases.strip().splitlines()
    C.caps = groups()
    C.blocks = blocks() if C.two else []


def groups():
    out = []
    for row, line in zip(ROWS, C.phrases, strict=True):
        j = 0
        for s in line.split("|"):
            a = words(s)
            assert a and len(a) <= 4 and a == [w for w, *_ in row[j : j + len(a)]], (s, row[j : j + len(a)])
            text = C.numbers.get(s, s)
            low = s.lower()
            c = R if re.search(C.red, low) else Y if re.search(C.yel, low) else F
            out.append((row[j][1], row[j + len(a) - 1][2], text, c))
            j += len(a)
        assert j == len(row)
    return out


BIG, SMALL, GAP2 = 122, 92, 1.06  # caption size, the size it should not go under, line pitch
SOFT_R = "#FF6257"  # a lighter red: the caption red sinks into red cars and brick


def wrapped(parts):
    """Best one- or two-line setting of [(text, colour)...]: (size, [[(word, colour)...], ...])."""
    ws = [(w, c) for s, c in parts for w in s.split()]
    wide = lambda a: font(BIG).getlength(" ".join(w for w, _ in a).replace("'", "’"))
    size = lambda rows: min(BIG, BIG * (WIDE - 26) / max(map(wide, rows)))
    if len(ws) == 1 or size([ws]) >= 100:
        return size([ws]), [ws]
    ends = np.cumsum([len(s.split()) for s, _ in parts])[:-1]  # breaking between phrases reads best
    best = max(range(1, len(ws)), key=lambda k: size([ws[:k], ws[k:]]) + (24 if k in ends else 0) - (18 if min(sum(len(w) for w, _ in a) for a in (ws[:k], ws[k:])) < 4 else 0))
    return size([ws[:best], ws[best:]]), [ws[:best], ws[best:]]


def blocks():
    """Join neighbouring phrases of a sentence so that each caption stays up long enough to read."""
    out, i, caps = [], 0, C.caps
    last = lambda k: caps[k][2].rstrip()[-1] in ".?!" or k + 1 == len(caps) or caps[k + 1][0] - caps[k][1] > 0.5
    while i < len(caps):
        j = i
        while not last(j):
            j += 1
        run = caps[i : j + 1]
        n, cost, step = len(run), [0.0] * (len(run) + 1), {}
        for a in range(n - 1, -1, -1):
            tries = []
            for b in range(a + 1, min(n, a + 3) + 1):
                px, _ = wrapped([(s, c) for *_, s, c in run[a:b]])
                d = (run[b][0] if b < n else run[-1][1] + 0.1) - run[a][0]
                tries.append((max(0, SMALL + 10 - px) * 0.25 + max(0, 0.95 - d) * 6 + max(0, d - 1.7) * 3 + 4 * sum(s[-1] == "," for *_, s, _ in run[a : b - 1]) + cost[b], b))
            cost[a], step[a] = min(tries)
        a = 0
        while a < n:
            b = step[a]
            px, rows = wrapped([(s, c) for *_, s, c in run[a:b]])
            out.append((run[a][0], run[b - 1][1], px, rows))
            a = b
        i = j + 1
    return out


def lettered(canvas, d, px, rows, y):
    """Rows of coloured words over a soft shadow."""
    f = font(int(px))
    pitch, gap = px * GAP2, f.getlength(" ")
    y0 = y - pitch * (len(rows) - 1) / 2
    put = []
    for k, row in enumerate(rows):
        ws = [w.replace("'", "’") for w, _ in row]
        x = 540 - (sum(map(f.getlength, ws)) + gap * (len(ws) - 1)) / 2
        for w, (_, c) in zip(ws, row):
            put.append((x, y0 + k * pitch, w, SOFT_R if c == R else c))
            x += f.getlength(w) + gap
    dark = Image.new("L", (270, 480))
    q, g = ImageDraw.Draw(dark), font(int(px / 4))
    for x, yy, w, _ in put:
        q.text((x / 4, yy / 4 + 1), w, font=g, fill=255, anchor="lm", stroke_width=9, stroke_fill=255)
    a = cv2.resize(cv2.GaussianBlur(np.asarray(dark), (0, 0), 5), (1080, 1920), interpolation=cv2.INTER_LINEAR)
    shade = np.zeros((1920, 1080, 4), "u1")
    shade[:, :, 3] = np.uint8(a * 0.62)
    canvas.alpha_composite(Image.fromarray(shade))
    for fill in (False, True):  # every outline first, so no letter is nibbled by its neighbour
        for x, yy, w, c in put:
            d.text((x, yy), w, font=f, fill=c if fill else K, anchor="lm", stroke_width=0 if fill else 14, stroke_fill=K)


@functools.lru_cache(128)
def font(px):
    f = ImageFont.truetype(str(ROOT / "shorts/fonts/Figtree[wght].ttf"), int(px))
    f.set_variation_by_axes([900])
    return f


def fitted(s, size, width):
    return font(int(min(size, width / font(size).getlength(s) * size)))


class Pen:
    """What an episode's extra() may draw with."""

    def __init__(self, d, txt, mark):
        self.d, self.txt, self.mark = d, txt, mark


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

    if n in C.opening:
        txt(C.title[0], 278, 100, stroke=12, width=880)
        if C.two:  # white on a red plate: holds against sky, brick and water alike
            f = fitted(C.title[1], 122, 820)
            w = f.getlength(C.title[1]) / 2 + 30
            d.rounded_rectangle((540 - w, 341, 540 + w, 449), 24, fill="#E02B20", outline=K, width=6)
            txt(C.title[1], 393, 122, F, 0, 820)
        else:
            txt(C.title[1], 390, 122, R, 13, 880)
    if n in C.tags:
        bad, s = C.tags[n]
        f = fitted(s, 59, 740)
        w = f.getlength(s) / 2 + 74
        x = 540 + C.shift.get(n, 0)
        d.rounded_rectangle((x - w, 230, x + w, 349), 35, fill=(7, 10, 15, 231), outline=(255, 255, 255, 151), width=3)
        mark(x + 61 - w, 290, bad, 30)
        txt(s, 286, 59, F, 0, 740, x + 46)
    C.extra(n, t, u, Pen(d, txt, mark))
    for at, y in C.stamps:
        q = (t - at) / 0.5
        if 0 <= q < 1 and SHOTS[n][0] <= at + 1e-6:  # never spill over a cut
            mark(540, int(1920 * y), 1, int(225 * (1 + 0.45 * max(0, 1 - q * 5) - 0.06 * q)))
    y = C.height.get(n, LINE)
    for i in range(len(C.blocks) - 1, -1, -1):
        start, end, px, rows = C.blocks[i]
        if start <= t or i == 0:
            if t < end + 0.3:
                lettered(canvas, d, px * (1 + 0.05 * max(0, 1 - (t - start) * 9)), rows, int(1920 * y))
            break
    for start, end, s, c in reversed([] if C.two else C.caps):
        if start <= t or start == C.caps[0][0]:
            if t < end + 0.157:
                txt(s, int(1920 * y), int(114 + 6 * max(0, 1 - (t - start) * 8)), c, 13, WIDE)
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
    a = C.grade(a, n, t, u)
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
