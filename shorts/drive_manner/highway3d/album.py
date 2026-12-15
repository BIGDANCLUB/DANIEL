"""Build four annotated contact sheets and a file:// gallery of the unmodified renders."""

from html import escape
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path('out')
POLICE = '../../cpp_avatar/police/out/'
STILLS = 'views/'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
LABELS = {}
GROUPS = []


def group(key, title, entries, directory=STILLS):
    GROUPS.append((key, title, list(entries)))
    for name, caption in entries.items():
        filename = directory + name + '.jpg'
        with Image.open(OUT / filename) as im:
            LABELS[name] = (caption, filename, im.width, im.height)
            im.verify()


group(
    'traffic',
    '渋滞と路肩',
    {
        'jam': '2車線の渋滞',
        'overhead': '真上から',
        'crossing': '白線を越える瞬間',
        'dash': 'パトカーのドラレコ',
        'mint': '水無瀬の車内から',
        'shoulder': '路肩のミニバン',
        'arrive': '後ろから来るパトカー',
        'stop': '停車位置と草地',
        'verge_talk': '柵の外で話す警察官',
        'after': '動き出した列から',
        'record': '前方カメラの横長映像',
        'pass': '助手席の窓から',
        'driver': '横から見た運転席',
    },
)
group(
    'place',
    '高速道路',
    {
        'road': '走行車線と路肩',
        'plan': '上から見た道路幅',
        'guide': '案内標識と防音壁',
        'asphalt': '外側線と路面の粒',
        'rail': 'ガードレールの継ぎ目',
        'verge': '草地からの眺め',
    },
)
group(
    'metal',
    '路肩の金具',
    {
        'debris': 'ねじれた鋼板',
        'debris_top': '真上から',
        'debris_side': '路面の高さから',
        'thread': 'ねじ山と切り口',
    },
)
group(
    'tyres',
    '左前輪と車体',
    {
        'impact': '金具を踏む瞬間',
        'tyre': '変形 0',
        'tyre_half': '変形 0.5',
        'flat': '変形 1',
        'flat_side': '接地面を横から',
        'level': '通常の姿勢',
        'tilt': '左前が下がった姿勢',
        'van_side': '車体の左側',
        'van_top': '停止位置を真上から',
    },
)
group(
    'lamps',
    'ハザードとタイヤ警告灯',
    {
        'unlit': 'ハザード消灯',
        'hazard': 'ハザード点灯',
        'nose': '前から見た点灯',
        'cluster': '運転席のメーター',
        'dark': '警告灯の消灯',
        'warning': '警告灯の点灯',
    },
)
group(
    'bag',
    '後ろの席のゴルフバッグ',
    {'golf': '前の席から', 'golf_top': '上から', 'golf_side': '横から', 'irons': 'クラブとヘッドカバー'},
)
vehicles = {
    'patrol': 'パトカー',
    'sedan': 'セダン',
    'compact': 'コンパクトカー',
    'wagon': 'ワゴン',
    'delivery': '小型トラック',
    'lorry': '大型トラック',
}
for car, title in vehicles.items():
    suffixes = dict(front='斜め前', rear='斜め後ろ', side='横', top='上', detail='前面の寄り', cab='車内から')
    if car != 'patrol':
        suffixes['far'] = '遠くで使う軽い版'
    group(car, title, {car + '_' + k: v for k, v in suffixes.items()})
    if car == 'patrol':
        group(
            'equipment',
            'パトカーの装備',
            {
                'patrol_word': 'ドアの文字',
                'patrol_off': '赤色灯の消灯',
                'patrol_beacon': '赤色灯の点灯',
                'patrol_lens': '前方カメラのレンズ',
                'patrol_camera': '運転席側のモニター',
            },
        )

group(
    'officer',
    '警察官の姿と表情',
    {
        'front': '正面',
        'profile': '横',
        'back': '後ろ',
        'top': '上',
        'serious': 'まじめ',
        'smile': '少し笑う',
        'stern': 'きびしい',
    },
    POLICE,
)
group(
    'acting',
    '警察官の動き',
    {
        'walk': '歩き始め',
        'step': '踏み出した足',
        'lean': 'かがむ姿勢',
        'window': '窓の高さで話す',
        'signal': '手で合図する',
        'talk': '立って話す',
        'tablet': '画面を見せる',
        'hands': '画面と指先',
    },
    POLICE,
)
group(
    'window',
    '助手席の窓から見た演技テスト',
    {'window_lean': 'かがんだ時の目線', 'window_tablet': '画面を見せた時の高さ'},
)

expected = {STILLS + f.name for f in (OUT / STILLS).glob('*.jpg')}
expected.update(POLICE + f.name for f in (OUT / POLICE).glob('*.jpg') if f.stem != 'overview')
assert expected == {p for _, p, _, _ in LABELS.values()}, 'Update the gallery captions for the new cameras'


def sheet(path, title, rows, size, captions=None):
    w, h = size
    gap = 14
    pad = 32
    cols = len(rows[0])
    width = 2 * pad + cols * w + (cols - 1) * gap
    page = Image.new('RGB', (width, 104 + len(rows) * (h + 61) + 8), '#f6f5ef')
    draw = ImageDraw.Draw(page)
    big = ImageFont.truetype(FONT, 38)
    small = ImageFont.truetype(FONT, 22)
    draw.text((pad, 46), title, fill='#18283b', font=big, anchor='lm')
    draw.text((width - pad, 49), 'DM–002    /    3D', fill='#156657', font=small, anchor='rm')
    draw.rectangle((pad, 83, width - pad, 86), '#156657')
    for j, row in enumerate(rows):
        for i, label in enumerate(row):
            caption, file, _, _ = LABELS[label]
            x, y = pad + i * (w + gap), 104 + j * (h + 61)
            with Image.open(OUT / file) as im:
                pic = ImageOps.contain(im, (w, h), Image.Resampling.LANCZOS)
                if pic.size != (w, h):
                    draw.rectangle((x, y, x + w - 1, y + h - 1), '#f2f1e9')
                page.paste(pic, (x + (w - pic.width) // 2, y + (h - pic.height) // 2))
            text = captions[j] + '　' + caption if captions else caption
            draw.text((x + 1, y + h + 23), text, fill='#203248', font=small, anchor='lm')
    page.save(path, quality=95, subsampling=0)


sheet(
    OUT / 'overview.jpg',
    '渋滞と左の路肩',
    [['jam', 'crossing', 'dash', 'mint'], ['shoulder', 'arrive', 'stop', 'verge_talk']],
    (396, 704),
)
sheet(
    OUT / 'fleet.jpg',
    '渋滞の車とパトカー',
    [[key + '_' + s for s in ['front', 'rear', 'side']] for key in vehicles],
    (480, 320),
    list(vehicles.values()),
)
sheet(
    OUT / 'parts.jpg',
    '路面、金具、パンクと小物',
    [
        ['road', 'rail', 'guide'],
        ['debris', 'thread', 'impact'],
        ['tyre', 'tyre_half', 'flat'],
        ['hazard', 'warning', 'golf'],
        ['patrol_word', 'patrol_beacon', 'patrol_camera'],
    ],
    (504, 336),
)
sheet(
    OUT / POLICE / 'overview.jpg',
    '高速道路の警察官',
    [
        ['front', 'profile', 'back', 'top', 'walk'],
        ['serious', 'smile', 'stern', 'talk', 'signal'],
        ['step', 'lean', 'window', 'tablet', 'hands'],
    ],
    (324, 422),
)


def gallery():
    sections = []
    menu = []
    for key, title, labels in GROUPS:
        menu.append(f'<a href="#{key}">{title}</a>')
        cards = []
        for name in labels:
            caption, file, w, h = LABELS[name]
            target = file
            if name in ['jam', 'dash', 'mint'] and (OUT / f'views/{name}.png').is_file():
                target = f'views/{name}.png'
            cards.append(
                f'<a href="{target}"><figure><img loading="lazy" width="{w}" height="{h}" src="{file}" alt="{escape(caption)}"><figcaption>{caption}</figcaption></figure></a>'
            )
        sections.append(
            f'<section id="{key}"><h2>{title}</h2><div class="grid {"tall" if key in ("traffic","officer","acting") else ""}">'
            + ''.join(cards)
            + '</div></section>'
        )
    movies = []
    for src, poster, caption in [
        ('motion.mp4', 'views/flat.jpg', '左前輪、車体、警告灯、ハザード、赤色灯'),
        (POLICE + 'acting.mp4', POLICE + 'signal.jpg', '警察官の歩き、合図、会話、表情'),
    ]:
        if (OUT / src).is_file():
            movies.append(
                f'<figure><video controls playsinline preload="none" poster="{poster}" src="{src}"></video><figcaption>{caption}</figcaption></figure>'
            )
    page = '''<!doctype html>
<html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>DM-002 渋滞と路肩の3D部品</title>
<style>
*{box-sizing:border-box}body{font-family:system-ui,sans-serif;background:#f6f5ef;margin:0 auto;max-width:1560px;color:#18283b;padding:2rem 3vw 4rem}h1{font-size:clamp(1.6rem,3vw,3.4rem);margin:.35em 0}h2{font-size:1.35rem;margin-top:2rem;border-top:3px solid #156657;padding-top:.85em}
b{color:#156657;letter-spacing:.13em}p{line-height:1.8}nav{display:flex;flex-wrap:wrap;gap:5px}a{color:inherit;text-decoration:none}
nav a{font-size:.9em;padding:.45em .75em;background:#e2ece3}nav a:hover,nav a:focus-visible{background:#156657;color:white}
figure{margin:0}img,video{display:block;width:100%;height:auto;background:#e9e8df}figcaption{font-weight:550;padding:.5em 0;font-size:.92rem}
.grid{display:grid;gap:1rem;grid-template-columns:repeat(auto-fill,minmax(min(330px,100%),1fr))}
.tall{grid-template-columns:repeat(auto-fill,minmax(min(235px,100%),1fr))}
figure:hover img,a:focus-visible img{outline:3px solid #156657}
.movies{display:grid;grid-template-columns:2fr 1fr;gap:1em}video{height:min(51vw,620px);background:#18283b}
footer{margin:4rem 0 1rem;line-height:2}footer a{text-decoration:underline}
@media(max-width:720px){.tall{grid-template-columns:repeat(2,1fr)}.movies{display:block}video{height:auto;max-height:75vh}}
</style><main id="top"><b>DM–002　/　3D</b>
<h1>渋滞がイヤで 路肩を走る男</h1>'''
    page += f'<p>確認画像は全{len(LABELS)}枚です。画像を選ぶと元の大きさで開きます。窓越しの演技とタブレットは部品単体のテストです。</p>'
    page += '<nav>' + ''.join(menu) + '<a href="#motion">動きの確認</a></nav>'
    page += ''.join(sections)
    if movies:
        page += (
            '<section id="motion"><h2>動きの確認　無音</h2><div class="movies">'
            + ''.join(movies)
            + '</div></section>'
        )
    page += (
        '<footer><a href="#top">先頭に戻る</a>　<a href="stats.json">三角形の数</a>　<a href="checks.json">配置と接地</a>　<a href="'
        + POLICE
        + 'checks.json">骨と動き</a>'
    )
    if (OUT / 'benchmark.json').is_file():
        page += '　<a href="benchmark.json">書き出し時間</a>'
    page += '</footer></main></html>'
    (OUT / 'index.html').write_text(page, encoding='utf-8')
    print(f'{len(LABELS)} views, {len(movies)} clips')


gallery()
