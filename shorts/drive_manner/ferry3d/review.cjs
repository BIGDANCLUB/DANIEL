// DM-027. Local preview adapted from snow3d/review.cjs.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
process.chdir(__dirname)
const tmp = fs.mkdtempSync(path.resolve('.browser-'))

for (const key of ['HOME', 'TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME', 'XDG_CONFIG_HOME'])
  process.env[key] = tmp
const root = path.resolve('..'),
  deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
;(async () => {
  for (const file of fs.readdirSync('out').filter((x) => x.endsWith('.glb'))) {
    const bytes = fs.readFileSync('out/' + file)
    console.log(file)
    const { issues } = await require(path.join(deps, 'gltf-validator')).validateBytes(bytes)
    const gltf = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)))
    const triangles = gltf.nodes.reduce(
      (sum, n) =>
        sum +
        (n.mesh == null
          ? 0
          : gltf.meshes[n.mesh].primitives.reduce(
              (total, p) => total + gltf.accessors[p.indices].count / 3,
              0,
            )),
      0,
    )
    console.log(
      bytes.length,
      'bytes',
      triangles,
      'triangles',
      issues.numErrors,
      'errors',
      issues.numWarnings,
      'warnings',
    )
    if (issues.numErrors || issues.numWarnings) console.log(issues.messages.slice(0, 3))
    const limits = { 'port.glb': 20000000, 'ship.glb': 20000000, 'island.glb': 16000000 }
    if (issues.numErrors || bytes.length > limits[file]) throw Error(file)
  }
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disk-cache-dir=' + tmp + '/cache',
    ],
    env: { ...process.env, LP_NUM_THREADS: '4' },
  })
  try {
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 } })
    page.on('pageerror', (e) => console.error(e))
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 2500))
    })
    await page.route('**/*', (r) => {
      const u = new URL(r.request().url()),
        q = u.pathname
      if (u.hostname !== 'dm.local') return r.abort()
      if (q === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/"}}</script>',
        })
      const f = path.join(q.startsWith('/three/') ? deps : root, q)
      if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' })
      return r.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    const selection = process.argv.slice(2)
    if (selection[0] === 'bench') {
      await page.evaluate(async () => (await import('/ferry3d/views.mjs')).benchmark())
      return
    }
    const album = path.resolve('out/review')
    fs.mkdirSync(album, { recursive: true })
    if (selection.length > 10) throw Error('Choose up to ten views')
    // Keep the last complete set if a validation or rendering step fails.
    const frames = new Map()
    await page.exposeFunction('save', (name, data) => {
      if (!/^[a-z]+$/.test(name) || frames.size >= 10) throw Error('Invalid view ' + name)
      frames.set(name, Buffer.from(data.split(',')[1], 'base64'))
    })
    await page.evaluate(
      async (selection) => (await import('/ferry3d/views.mjs')).review(selection),
      selection,
    )
    if (frames.size !== (selection.length || 10)) throw Error('Incomplete review')
    for (const file of fs.readdirSync(album)) if (file.endsWith('.jpg')) fs.unlinkSync(path.join(album, file))
    for (const [name, bytes] of frames) fs.writeFileSync(path.join(album, name + '.jpg'), bytes)
  } finally {
    await browser.close()
  }
})()
  .catch((e) => {
    console.error(e)
    process.exitCode = 1
  })
  .finally(() => fs.rmSync(tmp, { recursive: true, force: true }))
