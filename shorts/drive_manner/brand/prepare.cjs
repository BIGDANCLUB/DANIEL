const png = require('./output.cjs')
const fs = require('node:fs')
process.chdir(__dirname)
const icons = Array.from('abcd')
fs.mkdirSync('icons', { recursive: true })
for (const id of icons)
  png('.work/icon_' + id + '.png', 'icons/' + id + '.png', [
    '-resize',
    '800x800',
    '-unsharp',
    '0x0.65+0.52+0.01',
  ])
for (const k of icons)
  for (const n of [48, 98])
    png('icons/' + k + '.png', '.work/' + k + n + '.png', [
      '-resize',
      n + 'x' + n,
      '-unsharp',
      '0x0.6+0.62+0.008',
    ])
for (const id of ['a', 'b', 'c']) {
  fs.mkdirSync('banner_' + id, { recursive: true })
  png('.work/' + id + '.png', 'banner_' + id + '/background.png', [
    '-resize',
    '2560x1440',
    '-unsharp',
    '0x0.55+0.37+0.01',
  ])
}
require('./browser.cjs')(async (tab) => {
  const data = await tab.evaluate(async (ids) => {
    const c = document.createElement('canvas'),
      g = c.getContext('2d')
    c.width = 1352
    c.height = 641
    g.fillStyle = '#f5f7f8'
    g.fillRect(0, 0, c.width, c.height)
    g.fillStyle = '#111f32'
    g.fillRect(0, 442, c.width, 199)
    g.textAlign = 'center'
    g.textBaseline = 'middle'
    for (const [i, k] of ids.entries()) {
      const x = 196 + i * 320
      g.fillStyle = '#0d2843'
      g.font = '900 25px "Noto Sans CJK JP"'
      g.fillText(k.toUpperCase(), x, 37)
      for (const [size, cx, cy] of [
        [284, x, 208],
        [98, x - 40, 507],
        [48, x + 60, 507],
      ]) {
        g.save()
        g.beginPath()
        const img = new Image()
        img.src = size === 284 ? '/brand/icons/' + k + '.png' : '/brand/.work/' + k + size + '.png'
        await img.decode()
        g.arc(cx, cy, size / 2, 0, Math.PI * 2)
        g.clip()
        g.imageSmoothingEnabled = true
        g.imageSmoothingQuality = 'high'
        g.drawImage(img, cx - size / 2, cy - size / 2, size, size)
        g.restore()
      }
      g.font = '700 21px "Noto Sans CJK JP"'
      g.fillText(['運転席でにやり', '横目でちらり', '余裕の高笑い', '眉を寄せて挑発'][i], x, 393)
      g.font = '500 17px "Noto Sans CJK JP"'
      g.fillStyle = '#dfebf4'
      g.fillText('98 px', x - 40, 594)
      g.fillText('48 px', x + 60, 594)
    }
    return c.toDataURL().split(',')[1]
  }, icons)
  png(Buffer.from(data, 'base64'), 'icons/compare.png')
}).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
