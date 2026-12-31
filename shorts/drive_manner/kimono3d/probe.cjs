// Playwright lab based on ../market3d/probe.cjs. Run node probe.cjs or see README.
const fs = require('fs'),
  path = require('path')
const { chromium } = require('playwright')
const root = path.resolve(__dirname, '..'),
  deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
process.chdir(__dirname)
fs.mkdirSync('.tmp', { recursive: true })
process.env.TMPDIR = path.resolve('.tmp')
;(async () => {
  const b = await chromium.launch({
    args: ['--no-sandbox', '--enable-unsafe-swiftshader', '--disable-gpu-watchdog', '--disable-dev-shm-usage'],
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', LP_NUM_THREADS: '4' },
  })
  try {
    const p = await b.newPage()
    p.on('pageerror', (e) => console.error('ERR', e.message.slice(0, 400)))
    p.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 3000))
    })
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
          : path.join(q.startsWith('/three/') ? deps : root, q)
      if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' })
      r.fulfill({ path: f, contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream' })
    })
    await p.goto('http://dm.local/')
    const out = await p.evaluate(
      async ([m, f, a]) => (await import(m))[f](a),
      ['/kimono3d/views.mjs', 'render', JSON.parse(process.argv[2] || '{}')],
    )
    for (const [k, v] of Object.entries(out || {})) {
      if (typeof v === 'string' && v.startsWith('data:'))
        fs.writeFileSync('.tmp/' + k + '.jpg', Buffer.from(v.split(',')[1], 'base64'))
      else console.log(k, JSON.stringify(v))
    }
  } finally {
    await b.close()
  }
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
