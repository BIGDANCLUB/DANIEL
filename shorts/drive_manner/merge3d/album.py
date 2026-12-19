"""Offline contact sheet and comparison page made only from the delivered renders."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parent / 'out'
views = out / 'views'
groups = [
    (
        'road',
        '合流部',
        'tall',
        [
            ('above', '上空から'),
            ('plan', '真上から'),
            ('taper', '車線が終わる所'),
            ('plain', '文字のない標識で撮影'),
        ],
    ),
    (
        'approach',
        '車線と標識',
        'wide',
        [
            ('entry', '左から近づく加速車線'),
            ('sign', '合流注意'),
            ('pictogram', '本線側の警戒標識'),
            ('profile', '横から見た3台の位置'),
            ('side', '車間を詰めるミニバン'),
            ('touch', '横から見た接触'),
        ],
    ),
    (
        'seat',
        '車内から',
        'wide',
        [
            ('minase', '水無瀬の右側の窓'),
            ('mirror', '右ミラーに映る青い車'),
            ('kanamori', '金森の運転席'),
            ('before', 'ブレーキを踏む前'),
            ('brake', 'セダンのブレーキランプ'),
            ('driveBy', '先に路肩に寄せた場合'),
        ],
    ),
    (
        'cast',
        '運転席と接触',
        'tall',
        [
            ('mintDriver', '右を確かめる水無瀬'),
            ('vanDriver', '左を向いた金森'),
            ('contact', '接触は1回'),
        ],
    ),
    (
        'signals',
        '事故車のランプと傷',
        'wide',
        [
            ('vanLamps', 'ミニバンのハザードとブレーキ'),
            ('sedanLamps', 'セダンのハザード'),
            ('front', '傷の位置を正面から'),
        ],
    ),
    (
        'thanks',
        '軽が入ったあと',
        'tall',
        [
            ('gap', '青い車が待つ'),
            ('merge', '本線に入る'),
            ('thanks1', 'お礼の1回目'),
            ('off', '消灯'),
            ('thanks2', '2回目'),
        ],
    ),
    (
        'shoulder',
        '左の路肩と草地',
        'tall',
        [
            ('pull', '左へ寄せる2台'),
            ('parked', '白いセダンが前に停車'),
        ],
    ),
    (
        'grass',
        '柵の外',
        'wide',
        [
            ('triangle', '後方の三角表示板'),
            ('verge', '金森と警察官'),
            ('pass', '水無瀬の車内から通過'),
        ],
    ),
]
# Every still is included either in a gallery or in the linked comparison.
paths = {name for _, _, _, rows in groups for name, _ in rows}
paths.update(name + v for name in ('dent', 'rear') for v in ['0', '50', '100'])
assert paths == {p.stem for p in views.glob('*.jpg')}, paths ^ {p.stem for p in views.glob('*.jpg')}


def sheet():
    palette = ('#0c2327', '#ecf6f1', '#8de8ce')
    page = Image.new('RGB', (1800, 1900), palette[0])
    draw = ImageDraw.Draw(page)
    font = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

    def label(x, y, s, n=27, color=1):
        draw.text((x, y), s, font=ImageFont.truetype(font, n), fill=palette[color], anchor='lm')

    def put(name, x, y, w, text):
        with Image.open(views / (name + '.jpg')) as im:
            h = round(w * im.height / im.width)
            page.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y))
            label(x, y + h + 30, text)

    label(48, 62, 'DM-004', 35, 2)
    label(235, 60, '合流で 入れない男', 47)
    label(1365, 67, '高速道路の合流部　／　昼', 27, 2)
    put('above', 48, 125, 550, '本線の左へ入る加速車線')
    put('profile', 624, 125, 550, '横からの車間')
    put('minase', 1200, 125, 550, '水無瀬の右の窓')
    put('brake', 624, 501, 550, '金森の車内から')
    put('touch', 1200, 501, 550, '歩くほどの速さで接触')
    put('driveBy', 624, 878, 550, 'ルームミラーと左の路肩')
    put('verge', 1200, 878, 550, 'ガードレールの外')
    label(48, 1195, 'バンパーの変化', 35, 2)
    for j, (suffix, value) in enumerate([('0', '0'), ('50', '0.5'), ('100', '1')]):
        x = 48 + 576 * j
        put('dent' + suffix, x, 1260, 550, 'ミニバン　前　／　' + value)
        with Image.open(views / ('rear' + suffix + '.jpg')) as im:
            # Detail from the centre of the same rear shot.
            page.paste(im.crop((0, 238, 1600, 816)).resize((550, 199), Image.Resampling.LANCZOS), (x, 1630))
            label(x, 1856, 'セダン　後ろ　／　' + value)
    page.save(out / 'overview.jpg', quality=94, subsampling=0)


def link(name, title):
    path = 'views/' + name + '.jpg'
    return f'<a class="shot" href="{path}"><img src="{path}" alt="{title}">' f'<span>{title}</span></a>'


def section(tag, title, kind, rows):
    cards = ''.join(link(name, text) for name, text in rows)
    return (
        f'<section id="{tag}"><h2>{title}</h2><div class="grid {kind}" '
        f'style="--n:{len(rows) if kind=="tall" else 3}">{cards}</div></section>'
    )


sheet()
sections = '\n'.join(section(*group) for group in groups)
page = '''<!doctype html>
<html lang="ja"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DM-004　合流で 入れない男　3D部品の確認</title>
<style>
*{box-sizing:border-box}
html{color-scheme:dark;--mint:#96ebcc;--fg:#f3f8f7;--soft:#b3cac9;--rule:#345154}
body{margin:0;background:#0c2024;color:var(--fg);font:16px/1.65 system-ui,sans-serif}
a{color:var(--mint);text-underline-offset:4px}
a:hover{color:#fff}
main{width:min(1240px,92%);margin:auto;padding:26px 0 60px}
header,nav,.actions,.switches{display:flex;align-items:center;flex-wrap:wrap;gap:.6rem 1.4rem}
header{justify-content:space-between}
h1,h2,p{margin:0}
h1{font-size:clamp(28px,4vw,44px);letter-spacing:.02em}
h2{font-size:clamp(20px,2.6vw,29px);letter-spacing:.04em}
p{color:var(--soft);margin-top:.7rem}
small{color:var(--mint);font-weight:bold;letter-spacing:.13em}
nav,.meta{font-size:14px}
section{border-top:1px solid var(--rule);margin-top:32px;padding-top:24px}
.hero{display:grid;grid-template-columns:minmax(220px,340px) 1fr;gap:4vw;align-items:center}
video{display:block;width:100%;aspect-ratio:9/16;background:black}
.actions{margin-top:18px}
.list{margin-top:17px;display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:8px}
button{font:inherit;font-weight:600;cursor:pointer;background:#183438;color:var(--fg);
border:1px solid var(--rule);padding:9px 15px;border-radius:6px}
button:hover,button[aria-pressed=true]{background:var(--mint);color:#0c2024}
button b{font:500 15px monospace;color:var(--mint);margin-right:12px}
button:hover b{color:#0c2024}
.list button{text-align:left}
.grid{display:grid;grid-template-columns:repeat(var(--n,2),minmax(0,1fr));gap:14px;margin-top:15px}
.shot{display:block;color:var(--fg);text-decoration:none}
.shot:hover{color:var(--mint)}
.shot img{width:100%;display:block;background:#091719}
.shot:hover img{outline:2px solid var(--mint)}
.shot span{display:block;font-size:14px;padding-top:6px}
.switches{margin-top:14px;gap:.4rem}
.switches button{min-width:76px}
@media(max-width:900px){.tall,.wide{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){
main{padding-top:16px}.hero,.grid:not(.tall){grid-template-columns:1fr}
video{width:min(100%,284px);margin:auto}
nav{gap:10px 16px}
.list{grid-template-columns:1fr 1fr}
.list button{font-size:14px;padding:8px}
.list b{display:block}
}
</style></head>
<body><main>
<header><div><small>DM-004　／　3D 部品</small><h1>合流で 入れない男</h1></div>
<nav><a href="#dent">へこみ</a><a href="#road">合流部</a><a href="#seat">車内</a>
<a href="#thanks">点滅</a><a href="#shoulder">路肩</a><a href="overview.jpg">一覧画像</a></nav></header>
<section class="hero">
<video controls playsinline muted preload="metadata" poster="views/above.jpg" src="motion.mp4"></video>
<div><small>14.25 秒　／　24 fps　／　無音</small><h2>合流と追突の動き</h2>
<p>赤い車が先に入り、白いセダンが止まります。黒いミニバンが軽く当たったあと、青い車が待ち、ミントの軽が入ります。</p>
<div class="list">
<button data-seek="0"><b>00.00</b>先に入る1台</button>
<button data-seek="3.75"><b>03.75</b>ブレーキ</button>
<button data-seek="4.75"><b>04.75</b>こつん</button>
<button data-seek="6.5"><b>06.50</b>空いた車間へ</button>
<button data-seek="11.75"><b>11.75</b>お礼を2回</button>
</div>
<div class="actions"><button data-speed="0.5" aria-pressed="false">半分の速さ</button>
<button data-speed="1" aria-pressed="true">等速</button><a href="motion.mp4">動画を開く</a></div>
<p class="meta">確認動画はお礼の点滅あり。台本 v2 用に点滅と標識の文字を消す設定もあります。</p></div>
</section>
<section id="dent"><h2>へこみと擦り傷</h2>
<p>ボタンで前後のバンパーを同時に切り替えます。画像を押すと原寸で見られます。</p>
<div class="switches"><button data-weight="0" aria-pressed="false">0</button>
<button data-weight="50" aria-pressed="false">0.5</button><button data-weight="100" aria-pressed="true">1</button></div>
<div class="grid" id="pair">%%PAIR%%</div></section>
%%SECTIONS%%
<section><nav><a href="merge.glb">道路 GLB</a><a href="driver.glb">周囲の運転手 GLB</a>
<a href="triangle.glb">三角表示板 GLB</a><a href="stats.json">三角形の数</a>
<a href="benchmark.json">書き出し時間</a><a href="checks.json">動きの検査</a>
<a href="movie.json">動画の検査</a><a href="../LICENSES.md">素材</a></nav></section>
</main><script>
const video=document.querySelector('video')
for(const b of document.querySelectorAll('[data-seek]'))b.onclick=()=>{
  video.scrollIntoView({block:'nearest'})
  video.currentTime=Number(b.dataset.seek)
  video.play().catch(()=>{})
}
for(const key of ['weight','speed']){
  const buttons=document.querySelectorAll('[data-'+key+']')
  for(const button of buttons)button.onclick=()=>{
    for(const b of buttons)b.setAttribute('aria-pressed',String(b===button))
    const v=button.dataset[key]
    if(key==='speed')video.playbackRate=Number(v)
    else document.querySelectorAll('#pair a').forEach((a,i)=>{
      a.href=a.querySelector('img').src='views/'+(i?'rear':'dent')+v+'.jpg'
    })
  }
}
</script></body></html>
'''
pair = link('dent100', 'ミニバンの前') + link('rear100', 'セダンの後ろ')
(out / 'index.html').write_text(page.replace('%%PAIR%%', pair).replace('%%SECTIONS%%', sections))
print(len(paths), 'stills')
