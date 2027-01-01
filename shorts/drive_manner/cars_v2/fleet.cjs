const { chromium } = require('playwright')
const fs = require('node:fs'),
  path = require('node:path')
const root = path.resolve(__dirname, '..')
const deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
const tmp = path.join(__dirname, '.work')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
async function main() {
  const [mode = 'review', ...list] = process.argv.slice(2)
  const models = ['wagon', 'wagon_empty', 'sedan', 'kei_mint', 'kei_yellow']
  const targets = mode === 'reference' ? ['van'] : list.length ? list : models
  for (const name of targets) {
    if (mode !== 'reference' && !models.includes(name)) throw new RangeError(name)
    // Release the previous WebGL context and software-rendering buffers first.
    await renderOne(name, mode)
  }
}

async function renderOne(name, mode) {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--enable-unsafe-swiftshader',
      '--disable-gpu-watchdog',
      '--disable-gpu-shader-disk-cache',
    ],
    env: {
      ...process.env,
      LP_NUM_THREADS: '3',
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
      MESA_SHADER_CACHE_DISABLE: 'true',
    },
  })
  try {
    const page = await browser.newPage()
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 400))
    })
    page.on('pageerror', console.error)
    await page.route('**/*', (r) => {
      const { hostname, pathname: q } = new URL(r.request().url())
      if (hostname !== 'dm.local') return r.abort()
      if (q === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>',
        })
      const file =
        q === '/vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : path.join(q.startsWith('/three/') ? deps : root, q)
      return r.fulfill({
        path: file,
        contentType: file.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.exposeFunction('save', (name, src) =>
      fs.writeFileSync(
        path.join(__dirname, ['review', 'look'].includes(mode) ? 'out/review' : '.work', name + '.jpg'),
        Buffer.from(src.split(',')[1], 'base64'),
      ),
    )
    await page.goto('http://dm.local/')
    await page.evaluate(
      async ([name, mode, w]) => {
        if (mode === 'reference') {
          const { look } = await import('/quality/board.mjs')
          await window.save('reference', (await look({ file: '../cars_v2/out/van_v2.glb' })).look)
        } else await (await import('/cars_v2/fleet.mjs')).run(name, mode, w)
      },
      [name, mode, Number(process.env.WIDTH) || 1060],
    )
    console.log(mode, name)
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
