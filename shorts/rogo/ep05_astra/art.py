"""Lettering, framing, and the two illustrated spreads."""
import math
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from build import OLD
from render import (SERIF, SANS_B, SANS_BL, W, H, font, wrap, strip_commas,
                    draw_col, tokens, col_height)

INK = (25, 26, 28)
RED = (172, 43, 24)
TEAL = (14, 84, 90)
WHITE = (255, 254, 250)
HONEY = (255, 226, 128)


@lru_cache(5)
def picture(name):
    a = cv2.imread(str(OLD / 'images' / (name + '.png')))
    assert a.shape == (H, W, 3), name
    return cv2.cvtColor(a, cv2.COLOR_BGR2RGB)


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def camera(source, z, x, y, panel):
    # Subpixel resampling avoids the wobble of integer crop coordinates.
    if z == 1:
        a = source
    else:
        k = 1 / z
        mat = np.array([[k, 0, x * W / 100 * (1-k)], [0, k, y * H / 100 * (1-k)]])
        a = cv2.warpAffine(source, mat, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                           borderMode=cv2.BORDER_REPLICATE)
    if not panel:
        return a
    page = np.full_like(a, WHITE)
    page[122:958, 38:1518] = INK
    page[127:953, 43:1513] = cv2.resize(a, (1470, 826), interpolation=cv2.INTER_AREA)
    return page


def balloon(draw, w, h, side):
    # A rounded oval, slightly flatter near the glyphs than a true ellipse.
    cx, cy = w/2, h/2
    rx, ry = (w-10)/2, (h-10)/2
    def f(a):
        return math.copysign(abs(a)**.69, a)
    outline = [(cx + rx*f(math.cos(t)), cy + ry*f(math.sin(t)))
               for t in np.linspace(0, math.tau, 181)]
    if side in ('r', 'l'):
        k = 1 if side == 'r' else -1
        q = cx + rx*k
        start = 0 if k == 1 else 90
        outline = outline[start:-1] + outline[:start+1]
        if k == 1:
            outline[-8:-2] = [(q+40, cy-ry*.34)]
        else:
            outline[3:9] = [(q-40, cy-ry*.34)]
    if side == 'u':
        outline[129:134] = [(cx-rx*.15, -38)]
    draw.polygon(outline, WHITE)
    draw.line(outline, INK, 4, joint='curve')


# Fade in the written columns of the opening just before the respective syllables.
BEATS = {
    (0, 0): [0, 1.13, 2.87], (0, 1): [0, 1.5, 2.9, 3.9],
    (1, 0): [0, 1.26, 2.45], (1, 1): [0, 1.82, 3.01],
    (3, 4): [0, 2.1, 3.74], (4, 0): [0, 2.03], (4, 1): [0, 1.08, 2.45],
    (6, 1): [0, 2.48, 3.7], (8, 1): [0, 2.77, 4.47]
}
MARKS = {
    (0, 0): (0, '15万円'), (0, 1): (2, '38万円'), (3, 2): (1, '15万円'),
    (3, 4): (2, '38万円'), (4, 1): (1, '星の砂'), (14, 1): (0, '350円'),
    (17, 0): (2, '3万円'), (25, 3): (0, '1万円'), (42, 2): (0, 'ゆいまーる'),
    (54, 0): (1, '白い砂'), (57, 0): (0, '15万円'), (58, 0): (1, '38万円')
}


def letters(key, it, pos):
    """Generate alpha layers once per cue. Coordinates never depend on zoom."""
    talk = it['who'] != 'N'
    cols = strip_commas(wrap(it['text'], 15))
    assert cols == strip_commas(it['text'].split('/')), (key, cols)
    fs = 54 if talk else 56
    if key[0] in (0, 2):
        fs = 68
    if pos == 'P':
        fs = min(fs, 235 // len(cols) + 1)
    if key in [(43, 6), (43, 8), (35, 5), (35, 6), (51, 3), (49, 2), (52, 1), (11, 1), (11, 2), (43, 10), (60, 1), (68, 0), (68, 2), (35, 4)]:
        fs = 46
    fs = min(fs, int(785 / max(map(lambda s: col_height(s, 1), cols))))
    pitch = round(fs*1.30)
    th = math.ceil(max(col_height(c, fs) for c in cols))
    tw = pitch*(len(cols)-1) + fs
    if talk:
        w, h = round((tw+1.72*fs)*1.08), round((th+2.14*fs)*1.1)
    else:
        w, h = tw+fs, th+fs
    if pos == 'P' and talk:
        fs = 44
        pitch = round(fs*1.26)
        th = math.ceil(max(col_height(c, fs) for c in cols))
        tw = pitch*(len(cols)-1) + fs
        w, h = tw+90, round((th+2.14*fs)*1.1)
    if pos in ('R', 'L', 'P'):
        x = {'R': W-73-w, 'L': 73, 'P': 1714-w//2}[pos]
        y = 61 if pos != 'P' else (H-h)//2
    else:
        x = int(W*int(pos[:2])/100-w/2)
        y = int(H*int(pos[2:4])/100-h/2)
    x = max(56, min(x, W-w-56))
    y = max(54, min(y, H-h-54))
    offsets = BEATS.get(key, [0])
    assert len(offsets) == 1 or len(offsets) == len(cols)
    frame = Image.new('RGBA', (w+120, h+120))
    for k, delay in enumerate(offsets):
        layer = Image.new('RGBA', frame.size)
        d = ImageDraw.Draw(layer)
        if talk:
            # Draw at 2x for a smooth ink edge. Translate via the pad.
            tmp = Image.new('RGBA', (2*w+240, 2*h+240))
            class Pen:
                def polygon(self, pts, fill):
                    ImageDraw.Draw(tmp).polygon([(2*a+120, 2*b+120) for a,b in pts], fill)
                def line(self, pts, ink, width, joint):
                    ImageDraw.Draw(tmp).line([(2*a+120, 2*b+120) for a,b in pts],
                                             fill=ink, width=width*2, joint=joint)
            balloon(Pen(), w, h, pos[4:])
            layer = tmp.resize(frame.size, Image.Resampling.LANCZOS)
            d = ImageDraw.Draw(layer)
        else:
            left = 60 if len(offsets) == 1 else 60 + (len(cols)-1-k)*pitch
            d.rectangle((left, 60, 60+w, 60+h), WHITE, outline=INK, width=4)
        f = font(SERIF, fs)
        for n, col in enumerate(cols[:k+1] if len(offsets)>1 else cols):
            xx = 60 + w/2 + (len(cols)-1-2*n)*pitch/2
            yy = 60 + (h-th)/2
            if MARKS.get(key, (-1,))[0] == n:
                word = MARKS[key][1]
                first, after = col.split(word)
                yy = draw_col(layer, xx, yy, first, fs, f, INK)
                yy = draw_col(layer, xx, yy, word, fs, f, RED if '円' in word else TEAL)
                col = after
            draw_col(layer, xx, yy, col, fs, f, INK)
        shadow = Image.new('RGBA', frame.size, (23, 15, 10))
        shadow.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: v*.36))
        frame.paste(shadow, (3, 7))
        frame.alpha_composite(layer)
        yield delay, frame.copy(), x-60, y-60
