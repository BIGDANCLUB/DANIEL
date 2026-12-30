// Same local HTTP/import map approach as standoff3d/probe.cjs.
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
    const subset = process.argv.slice(2)
    const image = await page.evaluate(async (a) => (await import('/hoso3d/views.mjs')).sheet(a), subset)
    fs.writeFileSync(
      (subset.length ? '.tmp' : 'out') + '/board.jpg',
      Buffer.from(image.split(',')[1], 'base64'),
    )
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
