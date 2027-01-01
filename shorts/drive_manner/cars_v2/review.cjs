const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
const root = path.resolve(__dirname, '..')
const deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
process.chdir(__dirname)
const out = 'out/review'
fs.mkdirSync(out, { recursive: true })
async function main() {
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--enable-unsafe-swiftshader', '--disable-gpu-watchdog', '--disable-dev-shm-usage'],
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', LP_NUM_THREADS: '3' },
  })
  try {
    const p = await browser.newPage()
    p.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 1600))
    })
    p.on('pageerror', (e) => console.error(e))
    let replace = false
    await p.route('**/*', (r) => {
      const u = new URL(r.request().url()),
        q = u.pathname
      if (u.hostname !== 'dm.local') return r.abort()
      if (q === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>',
        })
      const f =
        q === '/vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : path.join(
              q.startsWith('/three/') ? deps : root,
              replace && q === '/cars3d/out/van.glb' ? '/cars_v2/out/van_v2.glb' : q,
            )
      if (!fs.existsSync(f)) {
        console.error(f)
        return r.fulfill({ status: 404, body: '' })
      }
      return r.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await p.exposeFunction('measurement', (r) =>
      fs.writeFileSync(out + '/timing.json', JSON.stringify(r, null, 2) + '\n'),
    )
    await p.exposeFunction('saveFrame', (k, v) =>
      fs.writeFileSync(out + '/' + k + '.jpg', Buffer.from(v.split(',')[1], 'base64')),
    )
    await p.goto('http://dm.local/')
    const shots = process.argv.slice(2)
    if (shots.includes('materials')) {
      for (const file of [
        'wagon3d/out/galmom_wagon',
        'merge3d/out/luxury_sedan',
        'cars3d/out/kei_yellow',
        'cars_v2/out/van_v2',
      ]) {
        await p.reload()
        await p.evaluate(async (file) => {
          const { applyCarLook } = await import('/cars_v2/paint.mjs')
          const { loadModel, finish } = await import('/highway3d/studio.mjs')
          const root = finish((await loadModel('/' + file + '.glb')).scene)
          const original = root.clone()
          const color = 0x506580
          await applyCarLook(root, { color, flake: file.includes('van_v2') ? 0.6 : 1, glass: { Glass: 0.39 } })
          let painted = 0,
            glass = 0,
            lens = 0
          root.traverse((o) => {
            const m = o.material
            if (!m) return
            if (['Body', 'Roof', 'Paint'].includes(m.name)) {
              if (
                !m.isMeshPhysicalMaterial ||
                m.clearcoat !== 1 ||
                !m.envMap ||
                !m.roughnessMap ||
                !o.geometry.attributes.uv3
              )
                throw Error(file + ' finish')
              if (m.name !== 'Roof' && m.color.getHex() !== color) throw Error(file + ' paint')
              painted++
            }
            if (m.name === 'Glass' && m.opacity === 0.39) glass++
            if (['Lens', 'Blue glass', 'Optical glass'].includes(m.name) && m.envMap) lens++
          })
          original.traverse((o) => {
            if (o.material?.name === 'Body' && o.material.color.getHex() === color)
              throw Error('affected clone')
          })
          if (!painted || !glass || !lens) throw Error(file + ' material selection')
          console.log(file, painted, glass, lens)
        }, file)
      }
      return
    }
    if (shots.includes('smoke')) {
      replace = true
      for (const stage of ['sa3d', 'gas3d', 'evac3d', 'omairi3d', 'fumi3d']) {
        await p.reload()
        await p.evaluate(async (stage) => {
          const { createSet } = await import('/' + stage + '/stage.mjs')
          const set = await createSet({ actors: false })
          const id = { gas3d: '12', evac3d: '17', omairi3d: '1', sa3d: '1', fumi3d: '27' }[stage]
          const van = set.van
          let number
          van.traverse((o) => {
            if (o.material?.name === 'Plate') number = o.material.map?.name
          })
          if (number !== 'Kana 12-34') throw Error('missing v2 in ' + stage)
          for (const t of [0.1, 0.5, 1]) {
            set.pose({ id, t, ct: t, sec: t, arrive: t, name: 'test', since: () => t, mouth: {} })
            if (!van.visible || !van.matrixWorld.elements.every(Number.isFinite)) throw Error(stage + ' pose')
          }
          console.log(stage, 'passed')
        }, stage)
      }
      return
    }
    if (shots.includes('street')) {
      const w = +process.env.WIDTH || 970
      const street = (previous) =>
        p.evaluate(
          async ([w, previous]) => (await import('/cars_v2/review.mjs')).street(w, previous),
          [w, previous],
        )
      const first = await street(null)
      replace = true
      await p.reload()
      await street(first)
      return
    }
    await p.evaluate(
      async ([shots, w]) => (await import('/cars_v2/review.mjs')).studio(shots, w),
      [shots, +process.env.WIDTH || 1100],
    )
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
