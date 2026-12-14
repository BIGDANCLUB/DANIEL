// node title.cjs "新しいチャンネル名"
const png = require('./output.cjs')
process.chdir(__dirname)
const name = (process.argv[2] ?? '自業自得ドライブ').trim()
if (!name || /[\r\n]/.test(name)) throw Error('名前を1行で入力してください。')
const breakAt = process.argv[3] === undefined ? undefined : Number(process.argv[3])
if (
  breakAt !== undefined &&
  (!Number.isInteger(breakAt) || breakAt < 1 || breakAt > Array.from(name).length)
)
  throw Error('B案の改行位置を文字数で指定してください。')
require('./browser.cjs')(async (tab) => {
  for (const id of ['a', 'b', 'c']) {
    const dir = 'banner_' + id
    const data = await tab.evaluate(
      async ({ id, name, breakAt }) => {
        return (await import('/brand/title.js')).compose(id, name, breakAt)
      },
      { id, name, breakAt },
    )
    const src = Buffer.from(data, 'base64')
    png(src, dir + '/banner.png')
    png(src, dir + '/mobile.png', ['-crop', '1546x423+507+509', '+repage'])
    png(src, dir + '/safe.png', [
      '-fill',
      '#03132492',
      '-draw',
      'rectangle 0,0 2559,508 rectangle 0,932 2559,1439 rectangle 0,509 506,931 rectangle 2053,509 2559,931',
      '-fill',
      'none',
      '-stroke',
      '#40ffdc',
      '-strokewidth',
      '4',
      '-draw',
      'rectangle 504,506 2055,934',
    ])
  }
  const comparison = await tab.evaluate(async () => {
    const c = document.createElement('canvas')
    c.width = 1600
    c.height = 1048
    const g = c.getContext('2d')
    g.fillStyle = '#07182a'
    g.fillRect(0, 0, c.width, c.height)
    g.font = '700 24px "Noto Sans CJK JP"'
    g.fillStyle = '#b6f6f2'
    g.textAlign = 'center'
    g.fillText('全体と安全エリア', 350, 49)
    g.fillText('スマホで見える範囲', 1103, 49)
    g.imageSmoothingQuality = 'high'
    for (const [i, id] of Array.from('abc').entries()) {
      const y = 223 + i * 324
      g.font = '900 32px "Noto Sans CJK JP"'
      g.fillText(id.toUpperCase(), 45, y + 10)
      for (const [file, x, w, h] of [
        ['safe', 82, 536, 302],
        ['mobile', 642, 922, 252],
      ]) {
        const img = new Image()
        img.src = '/brand/banner_' + id + '/' + file + '.png'
        await img.decode()
        g.drawImage(img, x, y - h / 2, w, h)
      }
    }
    return c.toDataURL().split(',')[1]
  })
  png(Buffer.from(comparison, 'base64'), 'banners.png')
}).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
