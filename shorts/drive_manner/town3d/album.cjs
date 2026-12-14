// Local contact sheet and an offline index. The originals stay at their full resolution.
const { chromium } = require('playwright')
const fs = require('node:fs'),
  path = require('node:path')
const { pathToFileURL } = require('node:url')
const layout = JSON.parse(fs.readFileSync('out/layout.json', 'utf8'))
const stats = JSON.parse(fs.readFileSync('out/stats.json', 'utf8'))
const primary = {
  overview: '駐車場の全６枠',
  dash: 'ドラレコの高さ 1.29 m',
  entrance: '喫茶店の入口',
  cast: '水無瀬と金森',
  window: '窓から見た駐車場',
  showcase: 'ショーケース',
  pudding: '最後のひと皿',
  sold: '完売の札',
}
const more = {
  line: '冒頭の白線',
  after_parking: '停め直しの俯瞰',
  parking_rule: '駐車のルール',
  notice: '店頭の黒板',
  bell: '扉のベル',
  through_glass: '窓越しの限定プリン',
  cherry: 'さくらんぼとホイップ',
  vending: '店の横の自動販売機',
  facade: '店と駐車場',
  street: '道の向かいから',
  counter: 'カウンターとレジ',
  seating: 'テーブルと椅子',
  from_till: 'レジの後ろから',
  aerial: '敷地全体',
  road: '向かいの店と住宅',
  staff_view: '店員の目線',
}
const lead = {
  lot_sign: '入庫後5分でロック',
  lot_overhead: '3番と4番の白線',
  lot_turn: 'ミニバンの前で切り返し',
  lot_keypad: '駐車番号を入力',
}
const comparison = {
  lot_low_before: '5分がたつ前',
  lot_low_after: '両方の板が上がった後',
  lot_lock_3: '先に3番が上がる',
  lot_lock_4: '続いて4番が上がる',
}
const exterior = { lot_wide: '6枠と喫茶店', lot_rate: '料金看板' }
const details = {
  lot_station: '精算機と料金看板',
  lot_meter: '精算機',
  lot_van_before: 'ロック前',
  lot_van_after: 'ロック後',
  lot_flap_down: '3番の板を下げた状態',
  lot_flap_up: '3番の板を上げた状態',
  lot_screen_input: '番号入力',
  lot_screen_3: '3番の精算',
  lot_screen_4: '4番の精算',
  lot_screen_thanks: '精算完了',
  lot_front: '黄色い軽の前',
  lot_rear: '黄色い軽の後ろ',
  lot_mark_front: '前の若葉マーク',
  lot_mark_rear: '後ろの若葉マーク',
}
const list = {
  ...lead,
  ...comparison,
  ...exterior,
  ...details,
  ...primary,
  ...more,
}
const names = Object.keys(list)
if (
  names.length !== Object.keys(layout.cameras).length ||
  names.some((k) => !layout.cameras[k])
)
  throw Error('View list does not match layout.json')
function gallery(views) {
  return Object.entries(views)
    .map(([key, title]) => {
      const { file, aspect } = layout.cameras[key]
      const no = String(names.indexOf(key) + 1).padStart(2, '0')
      return `<a class="shot" href="${file}"><img width="${aspect[0]}" height="${aspect[1]}" alt="${title}" src="${file}"><span><b>${no}</b>${title}</span></a>`
    })
    .join('\n')
}
const html = `<!doctype html>
<html lang="ja"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>喫茶 葉あかり ｜ ハアカリパーク</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f2e9;color:#173b32;font-family:"Noto Sans CJK JP",sans-serif}
main{max-width:1800px;margin:auto;padding:34px 44px 54px}header,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{border-top:5px solid #17473b;padding:19px 0 23px}h1{font:700 clamp(24px,3.25vw,56px)/1.35 "Noto Serif CJK JP",serif;letter-spacing:.085em;margin:0}p{font-weight:500;letter-spacing:.095em;font-size:clamp(14px,1.45vw,25px);margin:0}
section{display:grid;grid-template-columns:repeat(4,1fr);gap:13px 18px}
img{display:block;width:100%;height:auto;background:#e6e3da}a{text-decoration:none;color:inherit}
.shot span{font-weight:500;display:flex;align-items:center;gap:.83em;padding:12px 1px 17px;font-size:clamp(15px,1.4vw,24px)}
b{font:500 .78em/1 system-ui;color:#906629;letter-spacing:.08em}
nav{border-top:1px solid #94836a;margin:6px 0 25px;padding-top:14px}
nav a{text-decoration:underline;text-underline-offset:.24em}aside{display:flex;gap:18px;flex-wrap:wrap}
a:hover{color:#985215}a:focus-visible{outline:3px solid #985215}
.pairs{grid-template-columns:repeat(2,1fr)}.road{grid-template-columns:64fr 45fr}
#lead{padding-top:32px}h2{font-size:clamp(20px,2vw,36px);margin:0}
aside{flex-wrap:wrap}
@media(max-width:950px){main{padding:20px}section{grid-template-columns:repeat(2,1fr)}header{padding-top:10px}.shot span{font-size:14px}}
@media(max-width:510px){.pairs,.road{grid-template-columns:1fr}main{padding:12px}section{gap:0 9px}nav{font-size:14px}.shot span{font-size:12px;gap:.4em}}
</style><main>
<div id="parking">
<header><h1>ハアカリパーク</h1><p>傷を嫌って 2台分とめる男　／　台本 v3</p></header>
<section>${gallery(lead)}</section>
<section class="pairs">${gallery(comparison)}</section>
</div>
<nav><p>駐車場と車</p><aside><a href="town.glb" download>町 · ${(stats.bytes / 1e6).toFixed(1)} MB</a><a href="kei_yellow_beginner.glb" download>若葉マークの軽</a><a href="layout.json">配置とカメラ</a><a href="day.hdr" download>昼の HDRI</a></aside></nav>
<section class="road">${gallery(exterior)}</section>
<section>${gallery(details)}</section>
<nav><p>タイマーと動き</p><aside>${fs.existsSync('out/lot_motion.mp4') ? '<a href="lot_motion.mp4">動きの確認動画</a>' : ''}<a href="parking/timer_238.png">3:58</a><a href="parking/timer_280.png">4:40</a><a href="parking/timer_300.png">5:00</a><a href="parking/timer.zip">全63枚のPNG</a></aside></nav>
<div id="lead"><header><h2>喫茶 葉あかり</h2><p>店と街並み　／　舞台確認</p></header>
<section>${gallery(primary)}</section></div>
<nav><p>撮影位置と細部</p></nav>
<section>${gallery(more)}</section>
</main></html>`
fs.writeFileSync('out/index.html', html + '\n')
async function main() {
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
  })
  try {
    const page = await browser.newPage({
      viewport: { width: 1800, height: 2000 },
    })
    await page.goto(pathToFileURL(path.resolve('out/index.html')).href)
    const dims = await page.evaluate(async () => {
      await document.fonts.ready
      return Promise.all(
        [...document.images].map(async (img) => {
          await img.decode()
          return [img.naturalWidth, img.naturalHeight]
        })
      )
    })
    for (let i = 0; i < dims.length; i++) {
      const [w, h] = dims[i],
        key = names[i]
      const [aw, ah] = layout.cameras[key].aspect
      if (Math.max(w, h) !== 1920 || Math.abs(w - (h * aw) / ah) > 1)
        throw Error('Resolution mismatch ' + key)
    }
    for (const [id, output] of [
      ['#lead', 'preview.jpg'],
      ['#parking', 'parking/preview.jpg'],
    ]) {
      const box = await page.locator(id).boundingBox()
      await page.screenshot({
        path: 'out/' + output,
        quality: 94,
        fullPage: true,
        clip: {
          x: 0,
          y: Math.max(0, Math.floor(box.y) - 20),
          width: 1800,
          height: Math.ceil(box.height) + 36,
        },
      })
    }
    console.log('Decoded', dims.length, 'full-size stills')
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
