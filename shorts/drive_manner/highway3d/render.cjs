// Local-only test harness. Resolve imports through Playwright without exposing a file server.
const fs = require('node:fs'),
  path = require('node:path')
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
const { chromium } = require('playwright')
const root = path.resolve('..')
const deps = path.resolve('../cpp_avatar/staff/.cache/node_modules')
const flags = process.argv.slice(2)
const fast = flags.includes('--quick'),
  bench = flags.includes('--bench')
const dir = fast ? '.tmp/views' : 'out/views'
fs.mkdirSync(dir, { recursive: true })
async function run() {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--enable-unsafe-swiftshader',
      '--use-angle=swiftshader',
      '--disable-dev-shm-usage',
      '--disable-gpu-shader-disk-cache',
    ],
    env: { ...process.env, HOME: tmp },
  })
  try {
    const page = await browser.newPage()
    page.on('pageerror', (err) => console.error(err))
    page.on('console', (e) => {
      if (!e.text().includes('GPU stall')) console.log(e.text().slice(0, 400))
    })
    await page.route('**/*', (route) => {
      const u = new URL(route.request().url()),
        p = u.pathname
      if (u.hostname !== 'dm.local') return route.abort()
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>',
        })
      const f =
        p === '/vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : p.startsWith('/three/')
            ? path.join(deps, p)
            : path.join(root, p)
      if (!f.startsWith(root + '/') || !/\.(glb|vrm|m?js|json|hdr|png|jpg)$/.test(f) || !fs.existsSync(f)) {
        console.error('Missing', p)
        return route.abort()
      }
      return route.fulfill({
        path: f,
        contentType: f.endsWith('js')
          ? 'text/javascript'
          : f.endsWith('json')
            ? 'application/json'
            : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    if (flags.includes('--motion')) {
      const cast = flags.includes('--officer')
      const { fps, count } = await page.evaluate(async (cast) => {
        window.reel = await import('/highway3d/motion.mjs')
        return reel.start(cast)
      }, cast)
      const images = path.join(tmp, cast ? 'steps' : 'lights')
      fs.mkdirSync(images, { recursive: true })
      for (let i = 0; i < count; i++) {
        const jpg = path.join(images, String(i).padStart(4, '0') + '.jpg')
        if (flags.includes('--resume') && fs.existsSync(jpg)) continue
        const data = await page.evaluate((t) => reel.draw(t), i / fps)
        fs.writeFileSync(jpg, Buffer.from(data, 'base64'))
        if (i % fps === 0) console.log('motion', i, '/', count)
      }
      const out = cast ? '../cpp_avatar/police/out/acting.mp4' : 'out/motion.mp4'
      require('node:child_process').execFileSync('ffmpeg', [
        '-v',
        'error',
        '-y',
        '-framerate',
        String(fps),
        '-i',
        path.join(images, '%04d.jpg'),
        '-frames:v',
        String(count),
        '-an',
        '-c:v',
        'libx264',
        '-threads',
        '3',
        '-crf',
        '16',
        '-pix_fmt',
        'yuv420p',
        '-movflags',
        '+faststart',
        out,
      ])
      return
    }
    if (flags.includes('--check')) {
      const report = await page.evaluate(async () => (await import('/highway3d/checks.mjs')).audit())
      fs.writeFileSync('out/checks.json', JSON.stringify(report, null, 2) + '\n')
      console.log('Checked tyres, lamps and vehicle spacing')
      return
    }
    const group = flags.find((k) => k.startsWith('--group='))?.slice(8)
    if (bench && fast) throw Error('Benchmarks require full size')
    const requested = flags.filter((x) => !x.startsWith('--'))
    const names = await page.evaluate(
      async (opts) => {
        window.v = await import('/highway3d/views.mjs')
        return v.start(opts)
      },
      {
        requested,
        fast,
        bench,
        group,
        officer: flags.includes('--officer'),
        monitor: fs.existsSync('out/views/record.jpg'),
      },
    )
    const records = []
    for (const name of names) {
      if (bench)
        await page.evaluate(async (name) => {
          await v.draw(name)
        }, name)
      for (let i = 0; i < (bench ? 3 : 1); i++) {
        const since = performance.now()
        const r = await page.evaluate(async (name) => v.draw(name), name)
        const data = Buffer.from(r.data, 'base64')
        delete r.data
        const file = r.file && !fast ? r.file : dir + '/' + name + (r.png ? '.png' : '.jpg')
        fs.writeFileSync(file, data)
        r.totalMs = Math.round(performance.now() - since)
        if (bench && (r.width !== 1080 || r.height !== 1920)) throw Error('Wrong resolution')
        r.bytes = data.length
        console.log(name, r.triangles, r.totalMs + 'ms')
        records.push(r)
      }
    }
    if (bench) {
      const platform = await page.evaluate(() => v.platform())
      const median = (values) => values.sort((a, b) => a - b)[Math.floor(values.length / 2)]
      const shots = {}
      for (const name of names) {
        const rows = records.filter((r) => r.name === name)
        shots[name] = {
          medianWriteMs: median(rows.map((r) => r.totalMs)),
          medianBrowserMs: median(rows.map((r) => r.browserMs)),
          triangles: rows[0].triangles,
        }
      }
      const report = {
        platform: {
          ...platform,
          chromium: browser.version(),
          cpu: require('node:os').availableParallelism(),
        },
        samplesPerView: 3,
        warmupsPerView: 1,
        format: 'PNG, 1080 x 1920',
        medianWriteMs: median(records.map((r) => r.totalMs)),
        shots,
        records,
      }
      fs.writeFileSync('out/benchmark.json', JSON.stringify(report, null, 2) + '\n')
    }
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
