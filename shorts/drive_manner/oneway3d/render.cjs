// Offline Playwright runner. No listening socket, no requests to external hosts.
const fs = require('node:fs')
const path = require('node:path')
const { execFileSync } = require('node:child_process')
const tmp = path.resolve(__dirname, '.tmp')
process.chdir(__dirname)
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
const { chromium } = require('playwright')
const root = path.resolve('..')
const deps = path.resolve('../cpp_avatar/staff/.cache/node_modules')
const args = process.argv.slice(2)
const quick = args.includes('--quick'),
  bench = args.includes('--bench'),
  motion = args.includes('--motion')
const dir = quick ? '.tmp/views' : bench ? '.tmp/bench' : motion ? '.tmp/frames' : 'out/views'
fs.mkdirSync(dir, { recursive: true })
fs.mkdirSync('out', { recursive: true })
function store(key, data) {
  fs.writeFileSync('out/' + key + '.json', JSON.stringify(data, null, 2) + '\n')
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
      CHROMIUM_LAVAPIPE_THREADS: '4',
    },
  })
  try {
    const page = await browser.newPage()
    page.on('pageerror', (e) => console.error(e))
    page.on('console', (e) => {
      if (!e.text().includes('GPU stall') && !e.text().startsWith('{"bones"'))
        console.log(e.text().slice(0, 290))
    })
    await page.route('**/*', (route) => {
      const u = new URL(route.request().url()),
        p = u.pathname
      if (u.hostname !== 'dm.local') return route.abort()
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/three-vrm.js"}}</script>',
        })
      const f =
        p === '/three-vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : path.join(p.startsWith('/three/') ? deps : root, p)
      if (!f.startsWith(root + '/') || !/\.(glb|vrm|m?js|json|hdr)$/.test(f) || !fs.existsSync(f))
        throw Error('Missing local asset ' + p)
      return route.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    if (args.includes('--check')) {
      const checks = await page.evaluate(async () => (await import('/oneway3d/checks.mjs')).check())
      store('checks', checks)
      store('cues', { cues: checks.cues, events: checks.events })
      console.log(JSON.stringify(checks.reports, null, 2))
      return
    }
    if (quick && bench) throw Error('Full resolution needed for benchmark')
    const config = await page.evaluate(
      async (opts) => {
        window.v = await import('/oneway3d/views.mjs')
        return v.start(opts)
      },
      { quick, bench, motion, requested: args.filter((a) => !a.startsWith('--')) },
    )
    if (motion) {
      const { fps, count, edit } = await import('./edit.mjs')
      const wanted = args.filter((a) => !a.startsWith('--'))
      for (const name of wanted) {
        if (!edit.some((cut) => cut.name === name)) throw Error('Unknown cut ' + name)
      }
      const indexes = edit.flatMap((o) =>
        wanted.length && !wanted.includes(o.name)
          ? []
          : quick
            ? [o.frame, o.frame + Math.floor(o.frames / 2), o.frame + o.frames - 1]
            : Array.from({ length: o.frames }, (_, j) => o.frame + j),
      )
      const key = quick ? '.tmp/stills' : dir
      fs.mkdirSync(key, { recursive: true })
      for (const i of indexes) {
        const f = key + '/' + String(i).padStart(4, '0') + '.jpg'
        if (args.includes('--resume') && fs.existsSync(f)) continue
        const data = await page.evaluate((i) => v.frame(i), i)
        fs.writeFileSync(f, Buffer.from(data, 'base64'))
        if (quick || i % fps === 0) console.log(i, '/', count)
      }
      if (!quick && !wanted.length) {
        store('edit', { fps, count, edit })
        execFileSync('python3', ['movie.py'], { stdio: 'inherit' })
      }
      return
    }
    const records = []
    for (const name of config.names) {
      if (bench)
        await page.evaluate((name) => {
          v.draw(name)
        }, name)
      for (let i = 0; i < (bench ? 3 : 1); i++) {
        const start = performance.now()
        const r = await page.evaluate((name) => v.draw(name), name)
        const bytes = Buffer.from(r.data, 'base64')
        fs.writeFileSync(dir + '/' + name + (bench ? '.png' : '.jpg'), bytes)
        r.totalMs = Math.round(performance.now() - start)
        r.bytes = bytes.length
        delete r.data
        if (bench && (r.width !== 1080 || r.height !== 1920)) throw Error('Wrong resolution')
        console.log(name, r.triangles, r.totalMs + ' ms')
        records.push(r)
      }
    }
    if (bench) {
      const median = (rows) => {
        const a = rows.map((r) => r.totalMs).sort((x, y) => x - y)
        return (a[Math.floor((a.length - 1) / 2)] + a[Math.floor(a.length / 2)]) / 2
      }
      const views = Object.fromEntries(
        config.names.map((name) => [name, median(records.filter((r) => r.name === name))]),
      )
      store('benchmark', {
        ...config.platform,
        chromium: browser.version(),
        cpu: require('node:os').availableParallelism(),
        samplesPerView: 3,
        warmupsPerView: 1,
        format: 'PNG',
        medianMs: median(records),
        medianMsByShot: views,
        records,
      })
    }
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
