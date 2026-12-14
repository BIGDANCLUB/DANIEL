"""Expense ledger and illustrated checklist. Advance a row with each spoken cue."""
from decimal import Decimal
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from art import INK, WHITE, RED, TEAL, HONEY, SANS_B, SANS_BL, W, H, font, picture

PAPER = (255, 255, 255)
GRAY = (65, 74, 79)
LINE = (204, 213, 212)
COSTS = ['C02_trial_house', 'C03_island_shop', 'D01_heat', 'C07_scooter',
         'H02_ishigaki_hotel', 'D05_aircon_broke', 'I02_festival']
TIPS = ['C04_no_vegetables', 'A01_island_sea', 'G02_ferry_cancel', 'C02_trial_house']


def photo(page, name, box):
    x, y, r, b = box
    im = ImageOps.fit(Image.fromarray(picture(name)), (r-x, b-y), Image.Resampling.LANCZOS)
    page.paste(im, (x, y))
    ImageDraw.Draw(page).rectangle(box, outline=INK, width=3)


def write(d, x, y, s, fs, color=INK, anchor='lm', bold=False, limit=1680, mark=None):
    f = font(SANS_BL if bold else SANS_B, fs)
    s = s.replace('、', '')
    while d.textlength(s, font=f) > limit:
        fs -= 1
        f = font(SANS_BL if bold else SANS_B, fs)
    assert fs >= 32 and '、' not in s, s
    if mark:
        a = x + d.textlength(s.split(mark)[0], font=f)
        d.rectangle((a-4, y+fs*.08, a+d.textlength(mark,font=f)+4, y+fs*.53), fill=HONEY)
    d.text((x, y), s, font=f, fill=color, anchor=anchor)


@lru_cache(1)
def paper():
    im = Image.fromarray(picture('A01_island_sea')).filter(ImageFilter.GaussianBlur(17))
    im = Image.blend(im, Image.new('RGB', (W,H), WHITE), .56)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((83, 52, 1837, 1028), 25, fill=PAPER, outline=INK, width=4)
    d.rounded_rectangle((83, 52, 1837, 172), 25, fill=INK)
    d.rectangle((83, 115, 1837, 172), fill=INK)
    return im


def amount(s):
    yen = int(Decimal(s.removesuffix('万円')) * 10000)
    return f'{yen:,}円'


def slide(cut, step):
    page = paper().copy()
    d = ImageDraw.Draw(page)
    data = cut['data']
    write(d, 143, 107, data['title'], 57, PAPER, bold=True)
    write(d, 1780, 110, data['note'], 34, PAPER, 'rm')
    if step == 0:
        photo(page, 'K01_notebook_total' if 'rows' in data else 'C02_trial_house', (136, 215, 1120, 972))
        if 'rows' in data:
            for j, (label, value) in enumerate([('1か月', '15万円'), ('40日', '38万円')]):
                write(d, 1456, 320+j*355, label, 54, GRAY, 'mm')
                write(d, 1456, 460+j*355, value, 121, RED if j else INK, 'mm', True)
            d.line((1218, 588, 1694, 588), fill=LINE, width=4)
        else:
            for i, it in enumerate(data['items']):
                y = 308 + i*188
                d.ellipse((1203,y-39,1281,y+39), fill=INK)
                write(d, 1242, y-3, str(i+1), 47, PAPER, 'mm', True)
                write(d, 1317, y-3, it['mark'] if i!=3 else '1〜2週間', 60, bold=True)
    elif 'rows' in data:
        assert sum(Decimal(r['value'][:-2]) for r in data['rows']) == Decimal(data['total']['big'][:-2])
        for n, row in enumerate(data['rows'], 1):
            y = 253 + (n-1)*111
            active = n == step
            d.rounded_rectangle((134,y-49,1211,y+49), 12, fill=(255,248,216) if active else PAPER,
                                outline=TEAL if active else LINE, width=4 if active else 2)
            if n > step:
                write(d, 159, y-2, row['label'].split('（')[0], 40, GRAY, limit=794)
                d.line((953,y+25,1182,y+25), fill=LINE, width=3)
                continue
            write(d, 159, y-2, row['label'], 40, limit=794)
            write(d, 1182, y-3, amount(row['value']), 45, TEAL if active else INK, 'rm', True)
        if step <= 7:
            photo(page, COSTS[step-1], (1252, 205, 1786, 545))
            write(d, 1519, 656, '1か月', 44, GRAY, 'mm')
            write(d, 1519, 766, '15万円', 92, anchor='mm', bold=True)
            write(d, 1519, 877, '（予定）', 40, GRAY, 'mm')
        else:
            total = data['total']
            write(d, 1519, 293, '40日', 52, anchor='mm')
            write(d, 1519, 382, total['main'], 50, anchor='mm')
            write(d, 1519, 516, total['big'], 109, RED, 'mm', True)
            write(d, 1519, 642, '（1か月の予定は15万円）', 38, anchor='mm')
            d.line((1284, 725, 1754, 725), fill=LINE, width=4)
            write(d, 1519, 805, total['sub'].split('が')[0]+'が', 38, GRAY, 'mm')
            write(d, 1519, 895, total['sub'].split('が')[1], 49, anchor='mm', bold=True)
    else:
        for n, it in enumerate(data['items'], 1):
            y = 298 + (n-1)*196
            d.rounded_rectangle((130,y-89,1790,y+89), 14, fill=PAPER,
                                outline=TEAL if n==step else LINE, width=4 if n==step else 2)
            d.ellipse((164,y-40,244,y+40), fill=INK if n<=step else GRAY)
            write(d, 204, y-3, str(n), 48, PAPER, 'mm', True)
            if n > step:
                write(d, 280, y-3, it['head'], 44, GRAY)
                continue
            write(d, 280, y-37, it['head'], 48, bold=True, mark=it['mark'])
            write(d, 281, y+36, it['sub'], 37, GRAY, limit=1214)
            photo(page, TIPS[n-1], (1519,y-71,1760,y+71))
    return np.asarray(page)
