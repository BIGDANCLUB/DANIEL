const path = require('node:path')
const assert = require('node:assert/strict')
const film = '/draft4_r3/film.js'
const versions = ['v1', 'v2']

// Only DM-001 casts the staff. Supply the other file at the exact URL the
// real film requests. Nothing on disk in the film directories is changed.
async function stage(tab, name, version, width) {
  const page = await tab()
  let requests = 0
  await page.route('**/cpp_avatar/staff/out/staff_v1.vrm', (route) => {
    requests++
    if (!version) return route.continue()
    return route.fulfill({
      path: path.resolve('out/staff_' + version + '.vrm'),
      contentType: 'application/octet-stream',
    })
  })
  await page.evaluate(
    async ([name, w, dm1]) => {
      window.frame = await (await import(name)).build(w, dm1 ? true : 30)
    },
    [name, width, name === film],
  )
  assert.equal(requests, version ? 1 : 0, 'Unexpected staff requests in ' + name)
  return { page, requests }
}

exports.test = async function ({ tab, binary, save, out }) {
  const width = 540,
    height = 960,
    results = [],
    rows = []
  const shots = [
    ['窓の案内', 23.79],
    ['窓の案内', 24.49],
    ['首を振る', 27.88],
    ['お辞儀', 51.4],
    ['配膳', 52.82],
    ['配膳', 53.14],
  ]
  async function capture(id, name, version, times) {
    const { page, requests } = await stage(tab, name, version, width)
    const images = []
    for (const seconds of times) {
      const data = await page.evaluate((t) => window.frame(t), seconds)
      const bytes = Buffer.from(data, 'base64')
      assert.ok(bytes.length > 4000 && bytes.readUInt16BE() === 0xffd8, id + ' did not render')
      if (version) images.push(data)
      console.log(id, version ?? 'original', seconds, 'OK')
    }
    results.push({ id, entry: name, version, staffRequests: requests, times })
    if (version) rows.push(images)
    await page.close()
  }
  for (const key of versions)
    await capture(
      'DM-001',
      film,
      key,
      shots.map((x) => x[1]),
    )
  for (let i = 0; i < shots.length; i++)
    assert.notEqual(rows[0][i] === rows[1][i], true, 'No visible change at ' + shots[i][1])
  await capture('DM-002', '/dm002/film/film.mjs', null, [13.48, 13.9])
  await capture('DM-003', '/dm003/film/film.mjs', null, [3.43, 18.08, 36.17])
  const page = await tab()
  const data = await page.evaluate(
    async ([rows, shots]) => {
      const { compare } = await import('/cpp_avatar/staff/v2/sheets.mjs')
      const frames = {}
      for (const [i, row] of rows.entries()) {
        frames['v' + (i + 1)] = await Promise.all(
          row.map(async (src) => {
            const image = new Image()
            image.src = 'data:image/jpeg;base64,' + src
            await image.decode()
            if (image.width !== 540 || image.height !== 960) throw Error('Wrong film dimensions')
            return image
          }),
        )
      }
      return compare(
        'DM-001  /  本編での差し替え',
        '店員のファイルだけを切り替えて、同じ時刻を本編のカメラと光で撮影しました。',
        shots.map(([name, t]) => name + '   ' + t.toFixed(2) + ' 秒'),
        405,
        720,
        (k, j) => frames[k][j],
      )
    },
    [rows, shots],
  )
  binary(out + 'compare_films.jpg', data)
  save('films', { width, height, results })
  await page.close()
}
exports.benchmark = async function (tab, warmup) {
  const pages = {}
  const batch = { v1: [], v2: [] },
    first = 714,
    count = 36
  for (const k of versions) pages[k] = (await stage(tab, film, k, 1080)).page
  for (let i = -warmup; i < count; i++) {
    for (const k of i % 2 ? ['v2', 'v1'] : versions) {
      const elapsed = await pages[k].evaluate(
        async (t) => {
          const start = performance.now()
          const data = await window.frame(t)
          if (data.length < 4000) throw Error('Missing film frame')
          return performance.now() - start
        },
        (first + i) / 30,
      )
      if (i >= 0) batch[k].push(+elapsed.toFixed(2))
    }
  }
  for (const p of Object.values(pages)) await p.close()
  return {
    entry: film,
    shot: 'window',
    format: 'DM-001 composite + captions + JPEG 0.97',
    first,
    count,
    ...batch,
  }
}
