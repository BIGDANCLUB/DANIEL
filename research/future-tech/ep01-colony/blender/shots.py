"""Narration boundaries in seconds. All set coordinates are local to the shot."""

from dataclasses import dataclass
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
PERIOD = 114.0
O = (0, 0, 0)

# Eye, target, focal length. Angles and distances differ between visits.
VIEWS = {
    'balance': ((4, -8, 5), (0, 5.1, 3.18), 61),
    'triangle': ((-1, -23, 1), (0, 1, 0), 40),
    'distance': ((2, -22, 2), (0, 0, 0), 38),
    'height': ((-4, -22, 4), O, 42),
    'center': ((5, -12, 1), O, 45),
    'loads': ((-3, -21, 5), (0, 0, 0.68), 41),
    'plate': ((9, -15, 8), (0, 0, -1.3), 42),
    'pressure': ((4, -15, 8), O, 38),
    'crack': ((3, -11, 2), (0, 0, 0.35), 39),
    'double': ((-4, -14, 1.3), O, 38),
    'repair': ((3, -14, 7), O, 40),
    'impact': ((2, -12, 4), (0, 0, 1), 38),
    'approach': ((45, -50, 5), (0, 0, 0), 35),
    'enter': ((-15.55, 0, -1.85), (-6, 0, -2.7), 16),
    'lake': ((-9.55, -0.3, -3.106), (-5.1, 2.32, -1.59), 16),
    'aft': ((-49, -29, 11), (0, 0, 0), 36),
    'profile': ((0, -68, 0), (0, 0, 0), 51),
    'cabin': ((0.2, -6.4, 1.85), (0, 0, 1.7), 41),
    'vacuum': ((-15.3, 0, -1.3), (0, 0, 0), 19),
    'quarry': ((12, -22, 6), (0, 1, 2.9), 38),
    'rail': ((-3, -18, 3.1), (0, 12, 3), 31),
    'wind': ((5, -9, 4), (0, -2, 1.5), 42),
    'air': ((-14.8, 0, -1), (0, 0, 0), 18),
    'refinery': ((11, -14, 4.6), (0, 0, 3.6), 34),
    'freight': ((35, -16, 8), (17, 0, 0), 30),
    'river': ((-11.3, -0.38, -1.93), (-9.25, 0.04, -3.01), 24),
    'dark': ((-14, 0, -1.1), (-4, 0, -1.8), 18),
    'reflect': ((12, -62, 7), (0, 0, 0), 43),
    'morning': ((-10.3, -0.1, -2.71), (-6, 1, -2.1), 19),
    'evening': ((-10.12, -0.11, -2.71), (-6, 1, -2.1), 19),
    'radiation': ((29, -53, 7), (0, 0, 0), 41),
    'field': ((0, -34, 1), (0, 0, 0), 41),
    'complete': ((-33, -53, 18), (0, 0, 0), 38),
    'inverted': ((-8.71, 0.15, -3.14), (-2, 2, 1.9), 17),
    'rain': ((-10, -1.45, -0.35), (-9, 0, -0.15), 22),
    'dawn': ((0, -40, 3), (0, 0, 1), 39),
    'factory': ((26, -42, 17), (0, 2, 3), 30),
    'recycle': ((-9.51, -0.028, -3.099), (-9.5, 0, -3.1), 35),
    'farewell': ((26, -31, 3), (0, 0, 0), 34),
    'up': ((-10, 0, -3.03), (-8, 0, 2), 19),
    'slope': ((-10.6, 0.04, -3.08), (-5, 0, -2), 16),
    'window': ((-9, 0, -2.7), (-6, 0, 2), 23),
    'moving': ((-10, 0, -2.7), (-7, 0, 2.2), 32),
    'earthview': ((-8, 0, -2.8), (-5, 0, 2.4), 26),
    'stand': ((-9.5, -0.012, -3.103), (-9.5, 0, -3.103), 34),
    'ball': ((-9.503, -0.009, -3.098), (-9.5, 0, -3.103), 34),
    'run': ((-9.502, -0.015, -3.1), (-9.5, 0, -3.103), 33),
    'axis': ((-8, -0.022, 0.002), (-8, 0, 0), 32),
    'fly': ((-8, -0.016, -0.245), (-8, 0, -0.245), 32),
    'sealed': ((-9.484, -0.022, -3.093), (-9.5, 0, -3.102), 35),
    'monitor': ((-9.509, -0.018, -3.1), (-9.5, 0, -3.102), 32),
    'float': ((-2, -7, 2.6), (0, 0, 1.6), 36),
    'coils': ((6, -8, 5), (0, 3, 2), 37),
    'launchrail': ((-11, -19, 8), (0, 7, 2), 34),
    'longrail': ((22, -35, 29), (0, 28, 3), 35),
    'pad': ((16, -34, 6), (0, 0, 9), 32),
    'cut': ((28, -3, 1), (13, 0, 0), 31),
    'strips': ((0, -1, 61), O, 46),
    'ribbon': ((19, -25, 44), O, 30),
    'area': ((-0.4, -8, 54), O, 39),
    'frame': ((26, -40, 12), O, 42),
    'cable': ((13, -13, 6), (0, -1, 0), 38),
    'mirrors': ((24, -52, 4), O, 36),
    'launch': ((0, -40, 1), O, 38),
    'escape': ((10, -30, 4), (6, 0, 1), 39),
    'radii': ((12, -62, 13), O, 42),
    'twin': ((49, -61, 26), O, 38),
    'counter': ((85, -2, 9), O, 41),
    'sunward': ((24, -71, 38), O, 34),
    'ferry': ((63, -12, 20), O, 32),
    'tangent': ((48, -4, 8), (12, 0, 0), 30),
    'heat': ((21, -51, 13), O, 37),
    'infrared': ((12, -13, 7), (3, 0, 9), 34),
    'radiator': ((-18, -46, 16), O, 37),
    'budget': ((12, -63, 12), O, 37),
    'spin': ((42, -5, 4), (16, 0, 0), 49),
    'layers': ((8, -12, 8), O, 42),
    'shield': ((4, -16, 6), (0, 0, 0.88), 40),
    'sand': ((-7, -9, 6), (-1, 0, 0), 43),
    'laminate': ((6, -9, 2), (1, 0, 0), 42),
    'pie': ((1, -13, 11), O, 40),
    'nitrogen': ((-6, -10, 9), O, 36),
    'half': ((7, -13, 6), O, 39),
    'robot': ((12, -12, 6), (3, 0, 0), 36),
    'extend': ((20, -29, 11), O, 38),
    'farm': ((14, -14, 9), O, 39),
    'furnace': ((6, -16, 7), O, 37),
    'solar': ((-9, -24, 8), O, 36),
    'catcher': ((9, -16, 7), O, 39),
}

CITY = set(
    'enter inverted river up stand lake recycle sealed monitor dark morning evening window moving earthview rain slope ball run axis fly air vacuum'.split()
)
SETS = {
    'orbit': 'approach aft profile spin complete farewell launch escape radii reflect mirrors radiation freight field dawn',
    'cabin': 'cabin float',
    'city': ' '.join(CITY),
    'moon': 'quarry rail coils launchrail longrail factory refinery',
    'pad': 'pad',
    'section': 'cut',
    'frame': 'frame wind cable',
    'diagram': 'area strips ribbon layers shield sand laminate',
    'pair': 'twin counter sunward ferry tangent',
    'thermal': 'heat infrared radiator budget',
    'workshop': 'robot extend farm',
    'processing': 'furnace solar catcher',
}
SCENES = {v: k for k, names in SETS.items() for v in names.split()}


@dataclass(frozen=True)
class Shot:
    id: str
    chapter: str
    start: float
    end: float
    scene: str
    eye: tuple
    to: tuple
    aim: tuple
    lens: float
    animation: str
    spin: float
    roll: float
    pan: tuple
    lines: tuple
    labels: tuple
    description: str

    def frames(self, fps):
        return round(self.end * fps) - round(self.start * fps)


def timeline():
    data = json.loads((OUT / 'timeline.json').read_text(encoding='utf8'))
    lines = [line for sec in data['sections'] for line in sec['lines']]
    plan = [row.split() for row in (HERE / 'plan.txt').read_text(encoding='utf8').splitlines()]
    ids = [l['id'][0] + l['id'].split('-')[1].zfill(2) for l in lines]
    indices = [ids.index(row[0]) for row in plan] + [len(lines)]
    assert indices[0] == 0

    # Cut in the silence between successive cues, including interchapter pauses.
    def boundary(i):
        if i == 0:
            return 0.0
        if i == len(lines):
            return data['duration']
        prev = lines[i - 1]
        return round((prev['start'] + prev['dur'] + lines[i]['start']) / 2, 4)

    seen = set()
    for j, ((key, a, labels, desc), lo, hi) in enumerate(zip(plan, indices, indices[1:])):
        assert 1 <= hi - lo <= 2, key
        start, end = boundary(lo), boundary(hi)
        assert 3 <= end - start <= 10, (key, end - start)
        scene = SCENES.get(a, 'graphic')
        eye, aim, lens = VIEWS.get(a, (((j % 5 - 2) * 1.1, -20, 1 + j % 4), O, 39 + j % 3))
        pan = O
        roll = {
            'approach': 0.31,
            'aft': -0.23,
            'complete': -0.21,
            'farewell': 0.31,
            'radiation': 0.16,
            'frame': 0.12,
        }.get(a, 0)
        if a in seen:
            eye = tuple(b + (e - b) * 1.1 for e, b in zip(eye, aim))
            lens *= 1.16 if a != 'farm' else 0.82
            roll += 0.07
        seen.add(a)
        if key == 'I01':
            eye, aim, lens = (-15.1, 0.33, -1.1), (-5, 0.04, -2.7), 21
        if key == 'I03':
            eye, aim, lens = (-10.88, -0.43, -2.77), (-10.6, -0.21, -3.14), 26
        if key == 'I05':
            eye, aim, lens = (-9.51, 0.07, -3.05), (-7, 0.82, 1.91), 15
        if key == 'J09':
            eye, aim, lens = (9, -11, 3), (4, -2.7, 1), 40
        if key == 'J11':
            eye, aim, lens = (12, -22, 4), (-1, 0, 0), 42
        if key == 'D01':
            lens = 57
        if key == 'J10':
            eye, lens = (19, -43, 12), 39
        if key == 'J04':
            eye, aim, lens = (32, -16, 6), (24, 0, 0), 34
        # Translate the camera along the optical axis and a small lateral rail.
        scale = 0.075 if scene != 'city' else 0.045
        dx, dy, dz = (b - e for e, b in zip(eye, aim))
        to = (eye[0] + scale * (dx + 0.53 * dy), eye[1] + scale * (dy - 0.53 * dx), eye[2] + scale * dz)
        if a == 'fly':
            pan = (0.02, 0, 0)
            to = (-7.98, -0.015, -0.246)
        if a == 'farewell':
            to = (54, -60, 6)
        spin = int(scene in ('orbit', 'pair', 'thermal', 'frame', 'section'))
        yield Shot(
            key,
            key[0],
            start,
            end,
            scene,
            eye,
            to,
            aim,
            lens,
            a,
            spin,
            roll,
            pan,
            tuple(l['id'] for l in lines[lo:hi]),
            tuple(labels.replace('_', ' ').split('|')) if labels != '-' else (),
            desc,
        )


SHOTS = list(timeline())


def storyboard():
    out = [
        '# 円筒の街　絵コンテ（第2稿）',
        '',
        f'全{len(SHOTS)}ショット。時刻は秒、終了時刻は次のカットの開始位置。発話間の無音の中央で切り替える。12fps で計 {sum(s.frames(12) for s in SHOTS)} コマ。',
        '',
        '| ID | 開始 | 終了 | 台本 | 絵 | ラベル |',
        '|---|---:|---:|---|---|---|',
    ]
    for s in SHOTS:
        out.append(
            f'| {s.id} | {s.start:.4f} | {s.end:.4f} | {"、".join(s.lines)} | {s.description} | {" ／ ".join(s.labels) or "—"} |'
        )
    (HERE.parent / 'storyboard.md').write_text('\n'.join(out) + '\n', encoding='utf8')


def contact():
    from PIL import Image, ImageDraw, ImageFont

    dest = OUT / 'shot_previews'
    try:
        font = ImageFont.truetype('DejaVuSans-Bold.ttf', 17)
    except OSError:
        font = ImageFont.load_default()
    for start in range(0, len(SHOTS), 30):
        group = SHOTS[start : start + 30]
        board = Image.new('RGB', (1624, 4 + ((len(group) + 4) // 5) * 184), '#172430')
        draw = ImageDraw.Draw(board)
        for i, s in enumerate(group):
            x, y = 4 + i % 5 * 324, 4 + i // 5 * 184
            with Image.open(dest / (s.id + '.png')) as im:
                lo, hi = im.convert('L').getextrema()
                if hi - lo < 10:
                    raise ValueError(f'{s.id} has nearly constant brightness')
                board.paste(im.convert('RGB').resize((320, 180), Image.Resampling.LANCZOS), (x, y))
            draw.rectangle((x, y, x + 51, y + 23), fill='#071525')
            draw.text((x + 6, y + 1), s.id, font=font, fill='white')
        board.save(dest / f'contact_{1 + start // 30:02}.jpg', quality=96, subsampling=0)


if __name__ == '__main__':
    storyboard()
    contact()
