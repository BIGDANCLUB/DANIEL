// Local Playwright capture. Requests are resolved under drive_manner only.
const fs = require('node:fs'),
  path = require('node:path')
const { execFileSync } = require('node:child_process')
const { chromium } = require('playwright')
process.chdir(__dirname)
const args = process.argv.slice(2),
  has = (k) => args.includes('--' + k)
const names = args.filter((a) => !a.startsWith('--')),
  quick = has('quick'),
  movie = has('motion')
const root = path.resolve('..'),
  tmp = path.resolve('.tmp')
const deps = path.resolve('../cpp_avatar/staff/.cache/node_modules')
const folder = has('edges')
  ? '.tmp/edges'
  : movie
    ? '.tmp/frames'
    : has('mobs')
      ? '.tmp/mobs'
      : quick
        ? '.tmp/stills'
        : 'out/views'
fs.mkdirSync(folder, { recursive: true })
process.env.TMPDIR = tmp
function store(name, v) {
  fs.writeFileSync('out/' + name + '.json', JSON.stringify(v, null, 2) + '\n')
}
async function run() {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disable-gpu-shader-disk-cache',
    ],
    env: {
      ...process.env,
      HOME: tmp,
      XDG_CACHE_HOME: tmp,
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
      CHROMIUM_LAVAPIPE_THREADS: '2',
      LP_NUM_THREADS: '2',
    },
  })
  try {
    const page = await browser.newPage()
    page.on('pageerror', (e) => console.error(e.message.slice(0, 220)))
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 236))
    })
    await page.route('**/*', (route) => {
      const { hostname, pathname: p } = new URL(route.request().url())
      if (hostname !== 'dm.local') return route.abort()
      if (p === '/favicon.ico') return route.fulfill({ status: 204 })
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>',
        })
      const f =
        p === '/vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : path.join(p.startsWith('/three/') ? deps : root, p)
      if (!f.startsWith(root + '/') || !/\.(glb|vrm|m?js|json|hdr)$/.test(f) || !fs.existsSync(f))
        return route.abort()
      return route.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    const settings = {
      width: quick ? 324 : movie ? 576 : 756,
      height: quick ? 576 : movie ? 1024 : 1344,
      quality: quick ? 1024 : movie ? 1664 : 2688,
      mobs: has('mobs'),
    }
    if (has('check')) {
      const checks = await page.evaluate(
        async (mobs) => (await import('/exit3d/checks.mjs')).check(mobs),
        settings.mobs,
      )
      console.log(JSON.stringify(checks))
      if (!settings.mobs) store('checks', checks)
      return
    }
    const start = Date.now()
    const list = await page.evaluate(async (options) => {
      window.v = await import('/exit3d/views.mjs')
      return v.start(options)
    }, settings)
    const capture = async (key, info) => {
      const target = folder + '/' + key + '.jpg'
      if (has('resume') && fs.existsSync(target)) return
      const jpg = await page.evaluate((data) => v.draw(data), info)
      fs.writeFileSync(target + '.part', Buffer.from(jpg, 'base64'))
      fs.renameSync(target + '.part', target)
    }
    console.log('set ready', Date.now() - start, 'ms')
    if (movie) {
      const { fps, edit, frames, atFrame } = await import('./edit.mjs')
      for (let i = 0; i < frames; i++) {
        const { name, t, u, id } = atFrame(i)
        if (has('edges') && !edit.some((e) => e.frame === i || e.frame + e.frames - 1 === i)) continue
        if (names.length && !names.includes(name) && !names.includes(id)) continue
        await capture(String(i).padStart(4, '0'), [name, t, u])
        if (i % fps === 0) console.log(i, frames, name, Math.round((Date.now() - start) / 1000) + 's')
      }
      if (!names.length && !has('edges')) {
        store('edit', { fps, frames, edit })
        execFileSync('python3', ['review.py', 'motion'], { stdio: 'inherit' })
      }
    } else {
      for (const key of names.length ? names : list) {
        const [name, t] = key.split('@')
        if (!list.includes(name)) throw Error('unknown camera ' + name)
        const a = Date.now()
        await capture(key, [name, t == null ? null : Number(t)])
        console.log(key, Date.now() - a)
      }
    }
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
