// Exercise the real entry points, including their own lights, lens, expression
// mixers, car rig and caption compositing. Redirect just the one asset request.
const path = require('node:path')
// Frame numbers on the original 30 fps timelines. The two dial shots
// establish what the character is doing just before the belt/phone close-up.
const episodes = [
  [
    'DM-003',
    '/dm003/film/film.mjs',
    [
      [117, 'ミラーを見る'],
      [130, 'まばたき'],
      [245, '悲鳴'],
      [538, '110 番'],
      [550, '手元を見る'],
      [566, '通報とベルト'],
      [610, '目線を上げる'],
      [1206, '運転席'],
    ],
  ],
  [
    'DM-006',
    '/dm006/film/film.mjs',
    [
      [49, '運転席'],
      [420, '悲鳴'],
      [495, 'シートベルト'],
      [630, '顔の寄り'],
      [697, '110 番'],
      [721, '通報とベルト'],
      [1038, '目を閉じる'],
      [1648, '顔の寄り'],
    ],
  ],
]
async function stage(tab, module, version, w, inspect = false) {
  const page = await tab()
  let served = 0
  await page.route('**/cpp_avatar/out/minase_v4.vrm', (route) => {
    served++
    return route.fulfill({
      path: path.resolve('out/minase_' + version + '.vrm'),
      contentType: 'application/octet-stream',
    })
  })
  if (inspect)
    await page.evaluate(async () => {
      // Use the scene observation hook supplied by Three.js. This exposes
      // the original skinned actor without changing either film's code.
      const scenes = []
      window.__THREE_DEVTOOLS__ = new EventTarget()
      window.__THREE_DEVTOOLS__.addEventListener('observe', (e) => {
        if (e.detail?.isScene) scenes.push(e.detail)
      })
      const { contact } = await import('/cpp_avatar/v5/contact.mjs')
      window.beltCheck = () => {
        for (const scene of scenes) {
          const g = scene.getObjectByName('Minase')
          const strap = g?.children[1]?.children[0]
          if (strap?.isMesh && strap.geometry.index?.count === 384) {
            scene.updateMatrixWorld(true)
            return contact(g.children[0], strap)
          }
        }
        throw Error('Could not find the Minase belt')
      }
    })
  await page.evaluate(
    async ([name, width]) => {
      window.frame = await (await import(name)).build(width, 30)
    },
    [module, w],
  )
  if (!served) throw Error('No Minase request in ' + module)
  return page
}
// Compare the same camera and the same section of webbing on the original
// actor. Keep these two frames in memory, separate from the 16 v5 stills.
async function beltDetails({ tab, binary, out, save }) {
  const originals = []
  for (const [i, [, module]] of episodes.entries()) {
    const page = await stage(tab, module, 'v4', 1080)
    const frame = i ? 495 : 566
    originals.push('data:image/jpeg;base64,' + (await page.evaluate((n) => window.frame(n / 30), frame)))
    await page.close()
  }
  const canvas = await tab()
  binary(
    out + 'compare_belt.jpg',
    await canvas.evaluate(async (originals) => {
      const { beltSheet } = await import('/cpp_avatar/v5/sheets.mjs')
      return beltSheet(originals)
    }, originals),
  )
  const seat = await canvas.evaluate(async () => {
    const { checkSeat } = await import('/cpp_avatar/v5/contact.mjs')
    return checkSeat()
  })
  save('belt_seat', seat)
  await canvas.close()
  console.log('Sheet belt')
}
async function films({ tab, binary, save, out }) {
  const results = []
  const w = 1080
  const audits = {}
  const fs = require('node:fs')
  fs.mkdirSync(out + 'films', { recursive: true })
  for (const [id, module, times] of episodes) {
    const page = await stage(tab, module, 'v5', w, true)
    // The original audits capture the starting hierarchy before stage() reparents actors.
    audits[id] = await page.evaluate(() => window.frame.audit())
    console.log(id, audits[id].count, 'frames audited')
    for (const [frame, caption] of times) {
      const t = frame / 30
      const data = await page.evaluate((t) => window.frame(t), t)
      if (data.length < 4000) throw Error(id + ' returned an empty frame')
      const file = 'films/' + id + '_' + String(frame).padStart(4, '0') + '.jpg'
      binary(out + file, data)
      const belt = await page.evaluate(() => window.beltCheck())
      const crossings = Object.values(belt).reduce((n, x) => n + x.intersections, 0)
      results.push({ id, module, frame, caption, seconds: t, file, belt })
      console.log(id, file, crossings, 'crossing triangles')
    }
    await page.close()
  }
  save('films', { width: w, height: (w * 16) / 9, fps: 30, results, audits })
  const page = await tab()
  binary(
    out + 'compare_films.jpg',
    await page.evaluate(async (results) => {
      const { filmSheet } = await import('/cpp_avatar/v5/sheets.mjs')
      return filmSheet(results)
    }, results),
  )
  await page.close()
  const failed = results.filter((test) => Object.values(test.belt).some((part) => part.intersections))
  if (failed.length) throw Error('Check shoulder belt on ' + failed.map((test) => test.file).join(' '))
  await beltDetails({ tab, binary, out, save })
}
module.exports = films
module.exports.beltDetails = beltDetails

// Keep both shots loaded. Warm the exact shot on both pages, then alternate
// A/B and B/A. The inner timer includes the film's JPEG readback, captions
// and compositing. It excludes delivery of the resulting string to Node.
module.exports.benchmark = async function (tab, count, warmup) {
  const module = '/dm003/film/film.mjs',
    fps = 30,
    width = 1080
  const pages = {},
    samples = { v4: [], v5: [] }
  const first = 551
  for (const k of Object.keys(samples)) pages[k] = await stage(tab, module, k, width)
  for (let i = -warmup; i < count; i++) {
    for (const key of i % 2 ? ['v5', 'v4'] : ['v4', 'v5']) {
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
