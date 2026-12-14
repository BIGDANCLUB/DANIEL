const fs = require('node:fs')
process.chdir(__dirname)
const demo = process.argv.includes('--proof')
const shots = process.argv.slice(2).filter((n) => !n.startsWith('--'))
fs.mkdirSync('.work', { recursive: true })
require('./browser.cjs')(async (tab) => {
  await tab.evaluate(async (demo) => {
    window.draw = await (await import('/brand/scene.js')).build(demo)
  }, demo)
  for (const name of shots.length ? shots : ['icon_a', 'icon_b', 'icon_c', 'icon_d', 'a', 'b', 'c']) {
    if (!/^(icon_[a-d]|[abc])$/.test(name)) throw Error('不明な案です。')
    const data = await tab.evaluate((name) => window.draw(name), name)
    fs.writeFileSync('.work/' + name + '.png', Buffer.from(data, 'base64'))
    console.log(name)
  }
}).catch((e) => {
  console.error(e)
  process.exitCode = 1
})
