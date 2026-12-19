// Exercise the real entry points, including their own lights, lens, expression
// mixers, car rig and caption compositing. Redirect just the one asset request.
const path = require('node:path')
const episodes = [
  ['DM-001', '/draft4_r3/film.js', [8.2, 14.6, 54.23]],
  ['DM-002', '/dm002/film/film.mjs', [13.48, 13.9]],
  ['DM-003', '/dm003/film/film.mjs', [3.43, 7.23, 18.08, 36.17]],
]
async function stage(tab, module, version, w) {
  const page = await tab()
  let served = 0
  await page.route('**/cpp_avatar/out/minase_v3.vrm', (route) => {
    served++
    return route.fulfill({
      path: path.resolve('out/minase_' + version + '.vrm'),
      contentType: 'application/octet-stream',
    })
  })
  await page.evaluate(
    async ([name, width]) => {
      window.frame = await (await import(name)).build(width, name.endsWith('film.js') ? true : 30)
    },
    [module, w],
  )
  if (!served) throw Error('No Minase request in ' + module)
  return page
}
async function films({ tab, binary, save, tmp, out }) {
  const results = []
  const w = 540
  const samples = []
  for (const [id, module, times] of episodes) {
    for (const version of ['v3', 'v4']) {
      const page = await stage(tab, module, version, w)
      for (const seconds of times) {
        const data = await page.evaluate((t) => window.frame(t), seconds)
        if (data.length < 4000) throw Error(id + ' returned an empty frame')
        binary(tmp + id + '_' + version + '_' + seconds + '.jpg', data)
        console.log(id, version, seconds, 'OK')
        if (seconds === times[0] || seconds === times.at(-1)) samples.push({ id, version, seconds, data })
      }
      await page.close()
      results.push({ id, module, version, times })
    }
  }
  const page = await tab()
  const contact = await page.evaluate(async (frames) => {
    const { sheet } = await import('/cpp_avatar/v4/sheets.mjs')
    const w = 350,
      h = 622
    const { text, header, place, jpg } = sheet(6 * (w + 10) + 70, 2 * h + 288)
    header('本編での差し替え確認', '各作品の同じ時刻を、元の撮影設定のまま描画。上段は v3、下段は v4 です。')
    for (const [i, f] of frames.entries()) {
      const img = new Image()
      img.src = 'data:image/jpeg;base64,' + f.data
      await img.decode()
      const x = 40 + (w + 10) * (2 * Math.floor(i / 4) + (i % 2)),
        y = 186 + (h + 61) * Number(f.version === 'v4')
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
module.exports = films

// Keep both shots loaded. Warm the exact shot on both pages, then alternate
// A/B and B/A. The inner timer includes the film's JPEG readback, captions
// and compositing. It excludes delivery of the resulting string to Node.
module.exports.benchmark = async function (tab, count, warmup) {
  const module = '/dm003/film/film.mjs',
    fps = 30,
    width = 1080
  const pages = {},
    samples = { v3: [], v4: [] }
  const first = 519
  for (const k of Object.keys(samples)) pages[k] = await stage(tab, module, k, width)
  for (let i = -warmup; i < count; i++) {
    for (const key of i % 2 ? ['v4', 'v3'] : ['v3', 'v4']) {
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
  return { module, shot: 'help', first, fps, ...samples }
}
