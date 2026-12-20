const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const { pathToFileURL } = require('node:url')
const { chromium } = require('playwright')
process.chdir(__dirname)
const groups = [
  [
    '大通り',
    '片側2車線。信号は細い道の左右、32 m先の横断歩道にあります。',
    [
      ['above', '上空から'],
      ['map', '丁字路と左右の信号'],
      ['side', '向かいの歩道から'],
      ['avenue', '手前の車線'],
      ['green', '青'],
      ['yellow', '黄'],
      ['red', '赤'],
      ['queue', '停止線の手前に並ぶ車'],
    ],
  ],
  [
    '一方通行の出口',
    '赤い標識は大通りを向き、青い標識と白い矢印は大通りを指します。',
    [
      ['entrance', '大通りから見た入口'],
      ['noEntry', '車両進入禁止'],
      ['oneWay', '一方通行'],
      ['lane', '塀の間の道'],
      ['arrow', '路面の矢印'],
      ['into', '左折する金森'],
      ['wrongWay', '矢印と反対に進む'],
    ],
  ],
  [
    '鉢合わせ',
    'セダンが先に止まります。クラクションが短く1回鳴り、金森が止まります。',
    [
      ['approach', '金森の目線'],
      ['inside', '車内から見たセダン'],
      ['panic', '金森が固まる'],
      ['meet', '上から見た2台'],
      ['close', '鼻先のすき間'],
      ['fromWindow', 'セダンの窓から金森を見る'],
      ['shut', '運転席の窓が閉まった状態'],
      ['half', '窓が下がる途中'],
      ['window', '顔を出す'],
      ['folded', '腕を組んで待つ'],
      ['glasses', 'サングラスを下げる'],
    ],
  ],
  [
    '後ろを確かめる',
    '車内の画面にはミニバンの後ろのカメラの映像を左右反転して表示します。',
    [
      ['glance', '振り向く金森'],
      ['hazard', 'ハザードと白い後退灯'],
      ['monitor', 'バックを始める'],
      ['waiting', '歩道の手前で停止'],
      ['guides', 'ハンドルを切ったときの線'],
      ['traffic', '次々に車が通る'],
      ['clear', '最後の車が通り過ぎる'],
    ],
  ],
  [
    '元の車線へ',
    '最初の2枚は同じ43.6秒の比較です。車の流れを変えると、ミニバンの動きも変わります。',
    [
      ['constant', '車が途切れず停止を続ける'],
      ['backOut', '車が途切れてバックで出る'],
      ['gap', '後退を再開する直前'],
      ['turn', '車体の向きが変わる'],
      ['straight', '車線に沿って停止'],
      ['away', '前へ発進'],
      ['legal', 'セダンが正しい向きで左折'],
    ],
  ],
  [
    '第2稿用の差し替え',
    '白い後退灯だけを点灯する設定です。自転車の通過を待ち、歩道の店員が合図を出します。',
    [
      ['reverseOnly', '白い後退灯'],
      ['cyclist', '自転車を待つ'],
      ['helper', '角の店の店員'],
      ['guiding', '歩道からの誘導'],
    ],
  ],
]
const views = groups.flatMap((g) => g[2])
const selected = [
  'map',
  'side',
  'entrance',
  'noEntry',
  'oneWay',
  'wrongWay',
  'meet',
  'inside',
  'window',
  'glasses',
  'hazard',
  'monitor',
  'traffic',
  'backOut',
  'straight',
  'legal',
]
const alt = Object.fromEntries(views)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
function writeAlbum() {
  const files = fs
    .readdirSync('out/views')
    .filter((s) => s.endsWith('.jpg'))
    .sort()
  assert.deepEqual(views.map(([k]) => k + '.jpg').sort(), files)
  let i = 0
  const nav = groups.map(([title], j) => '<a href="#g' + j + '">' + title + '</a>').join('')
  const content = groups
    .map(([title, description, rows], j) => {
      const cards = rows
        .map(([id, label]) => {
          const url = 'views/' + id + '.jpg'
          return (
            '<a class="card" href="' +
            url +
            '"><img alt="' +
            label +
            '" src="' +
            url +
            '"><span><b>' +
            String(++i).padStart(2, '0') +
            '</b>' +
            label +
            '</span></a>'
          )
        })
        .join('')
      return (
        '<section id="g' +
        j +
        '"><h2>' +
        title +
        '</h2><p>' +
        description +
        '</p><div class="grid">' +
        cards +
        '</div></section>'
      )
    })
    .join('\n')
  const page = fs
    .readFileSync('album.html', 'utf8')
    .replace('<!--nav-->', nav)
    .replace('<!--content-->', content)
  fs.writeFileSync('out/index.html', page)
}
async function review() {
  writeAlbum()
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
    env: { ...process.env, HOME: tmp, TMPDIR: tmp, XDG_CACHE_HOME: tmp },
  })
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    const url = pathToFileURL(path.resolve('out/index.html')).href
    for (const width of [390, 1410]) {
      await page.setViewportSize({ width, height: 880 })
      await page.goto(url)
      await page.evaluate(async () =>
        Promise.all([...document.querySelectorAll('a.card img')].map((e) => e.decode())),
      )
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      await page.locator('.card').first().click()
      await page.keyboard.press('ArrowRight')
      assert.equal(await page.locator('dialog img').getAttribute('alt'), views[1][1])
      await page.getByText('前へ', { exact: true }).click()
      assert.equal(await page.locator('dialog img').getAttribute('alt'), views[0][1])
      await page.keyboard.press('Escape')
      assert.equal(await page.locator('dialog[open]').count(), 0)
      console.log(width, views.length, 'views, keyboard and buttons OK')
    }
    await page.setViewportSize({ width: 2140, height: 1610 })
    await page.evaluate(
      async ({ selected, alt }) => {
        document.body.className = 'sheet'
        document.body.innerHTML =
          '<header><b>DM-005</b><h1>一方通行を 逆走した男</h1><strong>大通りと一方通行の道</strong></header>' +
          '<div class="grid">' +
          selected
            .map(
              (key, i) =>
                '<div class="card"><img src="views/' +
                key +
                '.jpg"><span><b>' +
                String(i + 1).padStart(2, '0') +
                '</b>' +
                alt[key] +
                '</span></div>',
            )
            .join('') +
          '</div>'
        await Promise.all([...document.images].map((e) => e.decode()))
        await document.fonts.ready
      },
      { selected, alt },
    )
    await page.locator('body').screenshot({ path: 'out/overview.jpg', type: 'jpeg', quality: 95 })
    assert.deepEqual(errors, [])
  } finally {
    await browser.close()
  }
}
review().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
