// DM-025. Local preview adapted from hoso3d/probe.cjs.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
process.chdir(__dirname)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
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
    if (issues.numErrors || bytes.length > 25000000) throw Error(file)
  }
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disk-cache-dir=' + tmp + '/cache',
    ],
    env: { ...process.env, LP_NUM_THREADS: '1' },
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
    const album = path.resolve('out/review')
    fs.mkdirSync(album, { recursive: true })
    if (selection.filter((k) => k !== 'test').length > 6) throw Error('Choose up to six views')
    for (const name of [
      'lot',
      'hole',
      'road',
      'stop',
      'slide',
      'tree',
      'head',
      'inside',
      'kit',
      'compact',
      'fold',
    ])
      fs.rmSync(path.join(album, name + '.jpg'), { force: true })
    await page.exposeFunction('save', (name, data) =>
      fs.writeFileSync('out/review/' + name + '.jpg', Buffer.from(data.split(',')[1], 'base64')),
    )
    await page.evaluate(
      async (selection) => (await import('/snow3d/views.mjs')).review(selection),
      selection,
    )
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
