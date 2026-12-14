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
const list = { ...primary, ...more }
const names = Object.keys(list)
if (names.length !== Object.keys(layout.cameras).length)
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
<title>喫茶 葉あかり ｜ 白線と、最後のひとつ</title>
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
@media(max-width:950px){main{padding:20px}section{grid-template-columns:repeat(2,1fr)}header{padding-top:10px}.shot span{font-size:14px}}
@media(max-width:510px){main{padding:12px}section{gap:0 9px}nav{font-size:14px}.shot span{font-size:12px;gap:.4em}}
</style><main>
<div id="lead"><header><h1>喫茶 葉あかり</h1><p>白線と、最後のひとつ　／　舞台確認</p></header>
<section>${gallery(primary)}</section></div>
<nav><p>撮影位置と細部</p><aside><a href="town.glb" download>GLB · ${(stats.bytes / 1e6).toFixed(1)} MB</a><a href="layout.json">配置とカメラ</a><a href="day.hdr" download>昼の HDRI</a></aside></nav>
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
    const bottom = await page
      .locator('#lead')
      .evaluate((e) => Math.ceil(e.getBoundingClientRect().bottom) + 19)
    await page.screenshot({
      path: 'out/preview.jpg',
      quality: 94,
      clip: { x: 0, y: 0, width: 1800, height: bottom },
    })
    console.log(
      'Decoded',
      dims.length,
      'full-size stills. Preview',
      1800,
      bottom
    )
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
