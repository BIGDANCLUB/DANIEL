"""Narration boundaries in seconds. All set coordinates are local to the shot."""

from dataclasses import dataclass
import json
from math import cos, sin, radians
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
    'aft': ((-49, -29, 11), (0, 0, 0), 36),
    'profile': ((0, -68, 0), (0, 0, 0), 51),
    'cabin': ((0.2, -6.4, 1.85), (0, 0, 1.7), 41),
    'quarry': ((12, -22, 6), (0, 1, 2.9), 38),
    'rail': ((-3, -18, 3.1), (0, 12, 3), 31),
    'wind': ((5, -9, 4), (0, -2, 1.5), 42),
    'refinery': ((11, -14, 4.6), (0, 0, 3.6), 34),
    'freight': ((35, -16, 8), (17, 0, 0), 30),
    'reflect': ((12, -62, 7), (0, 0, 0), 43),
    'radiation': ((29, -53, 7), (0, 0, 0), 41),
    'field': ((0, -34, 1), (0, 0, 0), 41),
    'complete': ((-33, -53, 18), (0, 0, 0), 38),
    'dawn': ((0, -40, 3), (0, 0, 1), 39),
    'factory': ((26, -42, 17), (0, 2, 3), 30),
    'farewell': ((26, -31, 3), (0, 0, 0), 34),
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

# Metres along the estuary, yaw/elevation (degrees), lens (mm), travel and
# change of view. Y follows the cylinder. Keep the horizon stable even at zenith.
INTERIORS = {
    'A02': ('day', (0,-904,524), 0,-9,22, (34,318,-119), 1,2),
    'A03': ('dusk', (17,-197,4), -3,8,29, (16,14,1), 3,6),
    'A07': ('day', (-210,-153,375), 15,-26,34, (70,35,-28), -6,2),
    'B10': ('day', (0,-112,7), 0,76,19, (0,49,0), 0,12),
    'C09': ('day', (-2,-162,2.5), 7,0,34, (1,1,0), -4,0),
    'C11': ('dusk', (-108,-180,7), 24,5,27, (94,20,0), -15,-2),
    'D03': ('vacuum', (140,-13320,2970), -1,0,21, (0,970,0), 0,1),
    'F01': ('air', (-225,-11200,2500), 2,4,19, (0,1200,0), -1,-1),
    'F15': ('day', (17,-175,12), -33,-15,39, (-6,1,-2), 10,2),
    'F16': ('dusk', (-6,-171,6.2), 23,-9,34, (3,2,-.4), -9,0),
    'F17': ('day', (3.2,-155,3.53), 0,-13,18, (0,5,-.22), 0,5),
    'G01': ('night', (-6,-429,107), 4,-5,25, (10,6,1), -3,1),
    'G06': ('day', (-64,23,18), 13,44,23, (0,12,0), -5,13),
    'G07': ('day', (32,-144,8), -5,65,36, (0,4,0), 10,0),
    'G08': ('dusk', (1,-432,95.94), 1,-6.5,24, (2,3,0), 1,1),
    'G09': ('dawn', (-52,-226,42), -5,8,25, (24,24,16), 6,3),
    'I01': ('dusk', (5,-818,241), 0,-10,27, (-6,349,-121), 1,4),
    'I03': ('day', (-1,-316,11), -4,-33,27, (3,37,-7), 8,12),
    'I04': ('dusk', (0,-212,2), 0,2,13, (0,18,5), 0,11),
    'I05': ('day', (-64,23,18), 20,32,15, (0,12,0), -18,37),
    'I07': ('day', (8,-92,4), 0,64,41, (3,9,2), 2,3),
    'I08': ('rain', (45,-332,221), -7,0,26, (23,88,-72), 4,-15),
    'I09': ('day', (-4,-162,6.7), 17,-22,38, (2,0,-1), -7,1),
    'I10': ('dusk', (0,-170,5.6), 0,-8,41, (1,1,0), -3,0),
    'I11': ('day', (0,-451,98), 0,-13,31, (3,2,1), -5,0),
    'I12': ('day', (0,-803,3219), 0,-70,49, (1,0,0), -8,0),
    'I13': ('dusk', (-19,-1385,3100), 0,-59,37, (43,60,-12), 0,0),
}

SETS = {
    'orbit': 'approach aft profile spin complete farewell launch escape radii reflect mirrors radiation freight field dawn',
    'cabin': 'cabin float',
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
        scale = 0.075
        dx, dy, dz = (b - e for e, b in zip(eye, aim))
        to = (eye[0] + scale * (dx + 0.53 * dy), eye[1] + scale * (dy - 0.53 * dx), eye[2] + scale * dz)
        if key in INTERIORS:
            scene = 'estuary'
            _, eye, yaw, pitch, lens, move, turn, tilt = INTERIORS[key]
            to = tuple(x+d for x,d in zip(eye,move))

            def target(p,a,e):
                a,e = radians(a),radians(e)
                return (p[0]+sin(a)*cos(e)*100, p[1]+cos(a)*cos(e)*100, p[2]+sin(e)*100)

            aim = target(eye,yaw,pitch)
            pan = tuple(b-a for a,b in zip(aim,target(to,yaw+turn,pitch+tilt)))
            roll = 0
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
        '# 円筒の街　絵コンテ（第3稿）',
        '',
        f'全{len(SHOTS)}ショット。時刻は秒、終了時刻は次のカットの開始位置。発話間の無音の中央で切り替える。12fps で計 {sum(s.frames(12) for s in SHOTS)} コマ。',
        '',
        '内部風景は河口の共通セットを使用。D03・F01 は入居前の空の筒。I11 は湖を望む登山道から山の高さと重さの関係を示す。',
        '',
        '| ID | 開始 | 終了 | 台本 | 絵 | ラベル |',
        '|---|---:|---:|---|---|---|',
    ]
    times = dict(day='昼',dusk='夕方',dawn='朝から昼',night='夜',rain='雨天',air='給気',vacuum='真空')
    for s in SHOTS:
        desc = s.description
        if s.id in INTERIORS:
            light = '夕方から夜' if s.id == 'G08' else times[INTERIORS[s.id][0]]
            desc = f'{desc}（{light}）'
        out.append(
            f'| {s.id} | {s.start:.4f} | {s.end:.4f} | {"、".join(s.lines)} | {desc} | {" ／ ".join(s.labels) or "—"} |'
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
