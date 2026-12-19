const path = require('node:path')
const assert = require('node:assert/strict')

// The entry points, shot times, captions and camera/light setup are the originals.
// DM-001 never requests an officer. Build it once as a control.
const episodes = [
  ['DM-001', '/draft4_r3/film.js', [8.2, 54.23]],
  ['DM-002', '/dm002/film/film.mjs', [38.51, 39.34, 39.93, 46.04]],
  ['DM-003', '/dm003/film/film.mjs', [37.62, 38.85, 39.64, 40.52, 41.31]],
]
async function setup(tab, file, version, width) {
  const page = await tab()
  let requests = 0
  await page.route('**/cpp_avatar/police/out/police_v1.vrm', (route) => {
    requests++
    return route.fulfill({
      path: path.resolve('out/police_' + version + '.vrm'),
      contentType: 'application/octet-stream',
    })
  })
  await page.evaluate(
    async ([module, w]) => {
      window.frame = await (await import(module)).build(w, module.endsWith('film.js') ? true : 30)
    },
    [file, width],
  )
  assert.equal(requests, version ? 1 : 0, file + ' officer requests')
  return page
}

exports.compare = async function ({ tab, image, save }) {
  const results = [],
    pairs = [[], []],
    width = 540
  for (const [id, module, times] of episodes) {
    for (const version of id === 'DM-001' ? [null] : ['v1', 'v2']) {
      const page = await setup(tab, module, version, width)
      for (const [j, t] of times.entries()) {
        const data = await page.evaluate((t) => window.frame(t), t)
        assert.ok(data.length > 4000, id + ' empty frame')
        image('v2/.tmp/' + id + '_' + (version ?? 'control') + '_' + t + '.jpg', data)
        if (version && (id === 'DM-002' ? [0, 1, 3] : [1, 2, 3]).includes(j))
          pairs[version === 'v1' ? 0 : 1].push({ id, t, data })
        console.log(id, version ?? 'control', t, 'OK')
      }
      results.push({ id, module, police: version, times })
      await page.close()
    }
  }
  const page = await tab()
  const photo = await page.evaluate(async (pairs) => {
    const { grid } = await import('/cpp_avatar/police/v2/sheets.mjs')
    const { versions } = await import('/cpp_avatar/police/v2/studio.mjs')
    const photos = []
    for (const row of pairs) {
      const images = []
      for (const { data } of row) {
        const img = new Image()
        img.src = 'data:image/jpeg;base64,' + data
        await img.decode()
        images.push(img)
      }
      photos.push(images)
    }
    return grid(
      '本編での見え方',
      'DM-002 と DM-003 で警察官のファイルだけを差し替え、同じコマを撮りました。',
      pairs[0].map(({ id, t }) => id + '   ' + t.toFixed(2) + ' 秒'),
      versions,
      378,
      672,
      photos,
    )
  }, pairs)
  image('out/v2/compare_films.jpg', photo)
  save('films', { width, height: 960, results })
  await page.close()
}

exports.benchmark = async function (tab, count, warmup) {
  const module = episodes[2][1],
    fps = 30,
    first = 1184
  const samples = { v1: [], v2: [] },
    pages = {}
  for (const k of Object.keys(samples)) pages[k] = await setup(tab, module, k, 1080)
  for (let i = -warmup; i < count; i++) {
    for (const k of i % 2 ? ['v2', 'v1'] : ['v1', 'v2']) {
      const ms = await pages[k].evaluate(
        (t) => {
          const start = performance.now()
          const data = window.frame(t)
          const elapsed = performance.now() - start
          if (data.length < 4000) throw Error('Empty film frame')
          return elapsed
        },
        (first + i) / fps,
      )
      if (i >= 0) samples[k].push(+ms.toFixed(2))
    }
  }
  for (const page of Object.values(pages)) await page.close()
  return { module, shot: 'officer', first, fps, ...samples }
}
