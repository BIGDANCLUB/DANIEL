// A local contact sheet and portable review page. All photographs come from the GLBs.
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
process.chdir(__dirname)
process.env.TMPDIR = path.resolve('.tmp')
fs.mkdirSync(process.env.TMPDIR, { recursive: true })
const { chromium } = require('playwright')
const groups = [
  [
    '坂と交差点',
    [
      ['side', '停止位置と坂の傾き'],
      ['profile', '2台を横から'],
      ['downhill', '坂の上から'],
      ['dash', '前方ドラレコの高さ'],
      ['junction', '停止線と横断歩道'],
      ['plan', '真上から見たT字路'],
      ['field', '白いガードレールと空き地'],
      ['corner', 'カーブミラー'],
      ['distance', '坂の上の遠景車3台'],
    ],
  ],
  [
    '縦の画角',
    [
      ['above', '上空から'],
      ['stopped', '赤信号で停車'],
      ['dashTall', '軽の前方ドラレコ'],
      ['impactTall', '接触の瞬間'],
      ['after', '停止したミニバン'],
    ],
  ],
  [
    '信号の切り替え',
    [
      ['red', '赤'],
      ['yellow', '黄'],
      ['green', '青'],
    ],
  ],
  [
    '無人のミニバン',
    [
      ['empty', '開いた運転席'],
      ['brake', '駐車ブレーキがオフ'],
      ['neutral', 'メーターの N'],
    ],
  ],
  [
    '衝突と変形',
    [
      ['dent0', '車体　0'],
      ['dent50', '車体　0.5'],
      ['dent100', '車体　1'],
      ['rail0', '柵　0'],
      ['rail50', '柵　0.5'],
      ['rail100', '柵　1'],
      ['contact', '柵に当たった位置'],
      ['crease', 'グリルとバンパーの折れ'],
    ],
  ],
  [
    '水無瀬の軽',
    [
      ['frontUnit', '前の録画ランプ'],
      ['rearUnit', '後ろの録画ランプ'],
      ['optic', 'カメラのレンズ'],
      ['mirror', 'ルームミラーの反射'],
      ['rear', '後ろのドラレコから'],
      ['reverseEmpty', '同じ位置でミニバンがいない時'],
    ],
  ],
]
const labels = Object.fromEntries(groups.flatMap((g) => g[1]))
const stats = JSON.parse(fs.readFileSync('out/stats.json'))
const checks = JSON.parse(fs.readFileSync('out/checks.json'))
const total = Object.values(stats)
  .reduce((n, s) => n + s.triangles, 0)
  .toLocaleString('ja-JP')
const url = (id) => 'views/' + id + '.jpg'
const card = (id, label = labels[id]) =>
  `<figure><a href="${url(id)}"><img src="${url(id)}" alt="${label}"></a><figcaption>${label}</figcaption></figure>`
const head = `<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>住宅地の下り坂　|　DM-003</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f3ed;color:#152f2d;font-family:system-ui,"Noto Sans CJK JP",sans-serif;font-size:15px}
main{max-width:1240px;margin:auto;padding:36px 4vw 70px}h1,h2,p,figure{margin:0}h1{font-size:clamp(27px,4vw,45px);letter-spacing:.02em;line-height:1.4}
h2{font-size:24px;font-weight:650;margin-bottom:14px}h2 small{font:500 16px monospace;color:#49786c;margin-right:16px}p{line-height:1.9;color:#435954}
a{color:#185c4e;text-underline-offset:.25em}header,section{padding-bottom:28px;border-bottom:1px solid #bccac2}section{margin-top:26px}
.eyebrow{font:600 14px monospace;letter-spacing:.11em;margin-bottom:10px;color:#347560}.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.2fr);gap:20px}
video,img{width:100%;height:auto;display:block;border-radius:6px;background:#d3dad4}video{max-height:72vh;background:#101916}
figure{min-width:0}figcaption{font-size:14px;margin-top:7px}figure a:hover img{filter:brightness(1.07)}
.grid,.heroFields{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px 14px;align-items:start}
.grid.portrait{grid-template-columns:repeat(5,minmax(0,1fr))}.heroFields{grid-template-columns:1fr 1fr;margin-bottom:15px}
.heroFields figure:first-child{grid-column:span 2}.pair{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.control{display:flex;align-items:center;gap:8px;margin:12px 0;flex-wrap:wrap}button{cursor:pointer;background:none;border:1px solid #7a998e;padding:8px 17px;border-radius:60px;color:inherit;font-size:15px}
button[aria-pressed=true]{background:#164d44;border-color:#164d44;color:white}nav{display:flex;gap:10px 20px;flex-wrap:wrap;margin:14px 0 0}footer{margin-top:24px}
@media(max-width:780px){.hero{grid-template-columns:1fr}.grid,.grid.portrait{grid-template-columns:repeat(2,minmax(0,1fr))}.pair{grid-template-columns:1fr}main{padding:22px 14px}.heroFields{gap:9px}figcaption{font-size:13px}h2{font-size:21px}video{max-height:67vh}}
</style>`
const controls = (id, choices) =>
  `<div class="control" data-mode="${id}">${choices.map(([k, t], i) => `<button data-value="${k}" aria-pressed="${i === 0}">${t}</button>`).join('')}</div>`
const html =
  head +
  `<main>
<header><div class="eyebrow">DM-003　 /　 3D</div>
<h1>あおり運転で 車を降りた男</h1>
<p>住宅地の下り坂　｜　勾配 7.5％　｜　新しい部品 3点で ${total} 三角形</p>
<nav><a href="motion.mp4">動画を開く</a><a href="#compare">へこみを比べる</a><a href="#all">全${Object.keys(labels).length}枚</a><a href="overview.jpg">見本を1枚で見る</a></nav></header>
<section class="hero"><div><video controls playsinline preload="metadata" poster="views/impactTall.jpg" src="motion.mp4"></video><figcaption>無人で動き出してから停止まで　約${(checks.frames / checks.fps).toFixed(1)}秒・無音</figcaption></div>
<div><div class="heroFields">${card('side')}${card('frontUnit')}${card('brake')}</div>
<h2>信号を切り替える</h2>${controls('light', [
    ['red', '赤'],
    ['yellow', '黄'],
    ['green', '青'],
  ])}
<a id="signal" href="views/red.jpg"><img src="views/red.jpg" style="max-height:245px;object-fit:cover" alt="信号の赤"></a></div></section>
<section id="compare"><h2>車とガードレールを見比べる</h2>
<p>同じ変形量の2枚です。へこみが見えるように、車と柵を離して撮影しました。</p>
${controls('damage', [
  ['0', '0　衝突前'],
  ['50', '0.5　途中'],
  ['100', '1　衝突後'],
])}
<div class="pair" aria-live="polite">${card('dent0')}${card('rail0')}</div></section>
<div id="all">${groups.map(([title, photos], i) => `<section><h2><small>0${i + 1}</small>${title}</h2><div class="grid ${i === 1 ? 'portrait' : ''}">${photos.map((pair) => card(...pair)).join('')}</div></section>`).join('')}</div>
<footer><p>各画像を押すと元の大きさで開きます。</p>
<nav><a href="slope.glb">住宅地とT字路</a><a href="brake.glb">駐車ブレーキ</a><a href="recorders.glb">前後ドラレコと鏡</a><a href="stats.json">三角形の内訳</a><a href="checks.json">動作検査</a><a href="benchmark.json">描画時間</a></nav></footer></main>
<script>
const names=${JSON.stringify(labels)}
function change(a,id){
  a.href=a.firstElementChild.src='views/'+id+'.jpg'
  a.firstElementChild.alt=names[id]
  if(a.nextElementSibling)a.nextElementSibling.textContent=names[id]
}
for(const group of document.querySelectorAll('.control')){
 const buttons=group.querySelectorAll('button')
 for(const button of buttons)button.onclick=()=>{
  buttons.forEach(b=>b.setAttribute('aria-pressed',b===button))
  const v=button.dataset.value
  if(group.dataset.mode==='light')change(document.querySelector('#signal'),v)
  else document.querySelectorAll('.pair a').forEach((a,i)=>change(a,(i?'rail':'dent')+v))
 }
}
</script></html>`
const sheet =
  head +
  `<style>
main{padding:34px 42px;max-width:1600px}h1{font-size:33px}header{display:flex;justify-content:space-between;align-items:baseline;border:0;padding-bottom:24px}
.grid{gap:15px}.strip{display:grid;grid-template-columns:1.26fr 1fr;gap:15px;margin-bottom:17px}
.strip img{height:377px;object-fit:cover}.strip figure:first-child img{object-position:29% center}
figcaption{font-size:17px}img{border-radius:3px}.grid img{height:283px;object-fit:cover}
</style><main><header><h1>住宅地の下り坂とT字路</h1><div class="eyebrow">DM-003　 /　 7.5%　 /　 3D</div></header>
<div class="strip">${card('profile')}${card('junction')}</div><div class="grid">${['rear', 'frontUnit', 'brake', 'dent0', 'dent50', 'dent100', 'empty', 'contact', 'crease'].map((id) => card(id)).join('')}</div></main></html>`

async function main() {
  const files = fs.readdirSync('out/views').filter((f) => f.endsWith('.jpg'))
  if (files.length !== Object.keys(labels).length) throw Error('Unlisted or missing view')
  for (const id in labels) fs.accessSync('out/' + url(id))
  fs.writeFileSync('out/index.html', html)
  fs.writeFileSync('.tmp/board.html', sheet.replace('<title>', '<base href="../out/"><title>'))
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
    env: { ...process.env, HOME: process.env.TMPDIR },
  })
  try {
    const page = await browser.newPage({ viewport: { width: 1600, height: 1000 } })
    await page.goto(pathToFileURL(path.resolve('.tmp/board.html')).href)
    await page.screenshot({ path: 'out/overview.jpg', quality: 94, fullPage: true })
    await page.goto(pathToFileURL(path.resolve('out/index.html')).href)
    for (const width of [1400, 390]) {
      await page.setViewportSize({ width, height: 880 })
      await page.locator('[data-value="green"]').click()
      await page.locator('[data-value="50"]').click()
      const ok = await page.evaluate(async () => {
        const images = [...document.images]
        await Promise.all(images.map((i) => i.decode()))
        return (
          document.documentElement.scrollWidth <= innerWidth &&
          images.every((i) => i.naturalWidth > 0) &&
          document.querySelector('#signal img').src.endsWith('/green.jpg') &&
          document.querySelector('.pair img').src.endsWith('/dent50.jpg') &&
          document.querySelector('.pair figure:last-child img').src.endsWith('/rail50.jpg')
        )
      })
      if (!ok) throw Error('Review page failed at ' + width)
    }
    console.log('Album and controls checked at 390 and 1400 px,', files.length, 'views')
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
