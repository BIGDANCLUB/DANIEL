// Exercise the real entry points, including their own lights, lens, expression
// mixers, car rig and caption compositing. Redirect just the one asset request.
const path = require('node:path')
const fs = require('node:fs')
const episodes = [
  ['DM-001', '/draft4_r3/film.js', [2.53, 13.17, 26.86, 38.71, 42.83, 56.65]],
  ['DM-002', '/dm002/film/film.mjs', [9.74, 15.26, 41.94, 53.12]],
  ['DM-003', '/dm003/film/film.mjs', [1.67, 3.83, 42.81, 43.6, 45.45]],
]
async function stage(tab, module, version, w) {
  const page = await tab(w === 540)
  let served = 0
  await page.route('**/cpp_avatar/kanamori/out/kanamori_v1.vrm', (route) => {
    served++
    return route.fulfill({
      path: path.resolve('out/kanamori_' + version + '.vrm'),
      contentType: 'application/octet-stream',
    })
  })
  await page.evaluate(
    async ([name, width]) => {
      window.frame = await (await import(name)).build(width, name.endsWith('film.js') ? true : 30)
    },
    [module, w],
  )
  if (!served) throw Error('No Kanamori request in ' + module)
  return page
}
async function films({ tab, binary, save, tmp, out }) {
  const results = []
  const w = 540
  const samples = []
  for (const [id, module, times] of episodes) {
    for (const version of ['v1', 'v2']) {
      const still = (seconds) => tmp + id + '_' + version + '_' + seconds + '.jpg'
      // A normal run always renders from scratch. During a long render a
      // stopped process can resume a complete batch from its own stills.
      const lastChange = Math.max(
        ...[out + '../kanamori_' + version + '.vrm', '../..' + module].map((f) => fs.statSync(f).mtimeMs),
      )
      const resume =
        process.argv.includes('--resume') &&
        times.every((t) => fs.existsSync(still(t)) && fs.statSync(still(t)).mtimeMs > lastChange)
      if (!resume) {
        console.log(id, version, 'loading')
        const page = await stage(tab, module, version, w)
        for (const seconds of times) {
          const data = await page.evaluate((t) => window.frame(t), seconds)
          if (data.length < 4000) throw Error(id + ' returned an empty frame')
          binary(still(seconds), data)
          console.log(id, version, seconds, 'OK')
        }
        await page.close()
      }
      for (const seconds of times)
        samples.push({ id, version, seconds, data: fs.readFileSync(still(seconds), 'base64') })

      results.push({ id, module, version, times })
    }
  }
  const page = await tab()
  const contact = await page.evaluate(async (frames) => {
    const { board } = await import('/cpp_avatar/kanamori/v2/sheets.mjs')
    const chosen = frames.filter((f) => [38.71, 56.65, 9.74, 53.12, 1.67, 45.45].includes(f.seconds))
    const w = 350,
      h = 622
    const { text, place, jpg } = board(
      6 * (w + 10) + 70,
      2 * h + 288,
      '本編での差し替え確認',
      '各作品の同じ時刻を、元の撮影設定のまま描画。上段は v1、下段は v2 です。',
    )
    for (const [i, f] of chosen.entries()) {
      const img = new Image()
      img.src = 'data:image/jpeg;base64,' + f.data
      await img.decode()
      const x = 40 + (w + 10) * (2 * Math.floor(i / 4) + (i % 2)),
        y = 186 + (h + 61) * Number(f.version === 'v2')
      text(
        x,
        y - 29,
        f.version + '   /   ' + f.id + '     ' + f.seconds.toFixed(2) + ' 秒',
        22,
        undefined,
        700,
      )
      place(img, x, y, w, h)
    }
    return jpg()
  }, samples)
  binary(out + 'compare_films.jpg', contact)
  save('films', { width: w, height: (w * 16) / 9, results })
  await page.close()
}
exports.films = films

// Keep both shots loaded. Warm the exact shot on both pages, then alternate
// A/B and B/A. The inner timer includes the film's JPEG readback, captions
// and compositing. It excludes delivery of the resulting string to Node.
module.exports.benchmark = async function (tab, count, warmup) {
  const module = '/dm002/film/film.mjs',
    fps = 30,
    width = 1080
  const pages = {},
    samples = { v1: [], v2: [] }
  const first = 240
  for (const k of Object.keys(samples)) pages[k] = await stage(tab, module, k, width)
  for (let i = -warmup; i < count; i++) {
    for (const key of i % 2 ? ['v2', 'v1'] : ['v1', 'v2']) {
      const ms = await pages[key].evaluate(
        (t) => {
          const start = performance.now()
          const data = window.frame(t)
          if (data.length < 4000) throw Error('Missing frame')
          return performance.now() - start
        },
        (first + i) / fps,
      )
      if (i >= 0) samples[key].push(+ms.toFixed(2))
    }
  }
  for (const p of Object.values(pages)) await p.close()
  return { module, shot: 'scheme', first, fps, ...samples }
}
