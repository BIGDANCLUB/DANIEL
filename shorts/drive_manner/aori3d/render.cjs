// Local-only renderer. Playwright intercepts all requests. No HTTP server is started.
const fs = require('node:fs')
const path = require('node:path')
const { execFileSync } = require('node:child_process')
process.chdir(__dirname)
const tmp = path.resolve('.tmp'),
  root = path.resolve('..')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
const { chromium } = require('playwright')
const deps = path.resolve('../cpp_avatar/staff/.cache/node_modules')
const args = process.argv.slice(2)
const requested = args.filter((a) => !a.startsWith('--'))
const has = (arg) => args.includes('--' + arg)
const quick = has('quick'),
  motion = has('motion') || has('feeds'),
  proof = has('proof') || has('portrait')
const dest = quick ? '.tmp/views' : proof ? '../wagon3d/out/views' : 'out/views'
const jpg = (file, bytes) => {
  fs.writeFileSync(file + '.part', Buffer.from(bytes, 'base64'))
  fs.renameSync(file + '.part', file)
}
const store = (name, obj) => fs.writeFileSync('out/' + name + '.json', JSON.stringify(obj, null, 2) + '\n')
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
    page.on('console', (e) => {
      if (!e.text().includes('GPU stall')) console.log(e.text().slice(0, 240))
    })
    page.on('pageerror', (e) => console.error(e))
    await page.route('**/*', (route) => {
      const { hostname, pathname: p } = new URL(route.request().url())
      if (hostname !== 'dm.local') return route.abort()
      if (p === '/aori3d/viewer.html')
        return route.fulfill({ path: path.resolve('viewer.html'), contentType: 'text/html' })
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
        throw Error('Missing asset ' + p)
      return route.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    if (has('viewer')) {
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      page.on('console', (e) => {
        if (e.type() === 'error') errors.push(e.text().slice(0, 240))
      })
      await page.setViewportSize({ width: 1190, height: 800 })
      await page.goto('http://dm.local/aori3d/viewer.html')
      await page.waitForSelector('#viewport canvas', { timeout: 100000 })
      const snap = async (name) => {
        await page.evaluate(
          () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done()))),
        )
        await page.screenshot({ path: '.tmp/viewer-' + name + '.jpg', quality: 92 })
      }
      await snap('front')
      await page.check('#test')
      await page.click('#side')
      await page.evaluate(() => {
        for (const [id, v] of [
          ['door', 60],
          ['passenger', 50],
          ['glass', 100],
          ['head', false],
        ]) {
          const element = document.getElementById(id)
          if (element.type === 'checkbox') element.checked = v
          else element.value = v
          element.dispatchEvent(new Event('input', { bubbles: true }))
        }
      })
      await snap('test')
      await page.selectOption('#angle', 'inside')
      await snap('inside')
      await page.click('[data-cut=patrol]')
      await page.selectOption('#angle', 'above')
      await snap('above')
      await page.click('[data-cut=rear]')
      await snap('rear')
      if ((await page.isChecked('#test')) || errors.length) throw Error('viewer ' + errors.join(','))
      console.log('Live viewer, inspector and camera switches passed')
      return
    }
    await page.goto('http://dm.local/')
    fs.mkdirSync(dest, { recursive: true })
    if (has('check')) {
      const result = await page.evaluate(async () => (await import('/aori3d/checks.mjs')).check())
      console.log(result)
      store('checks', result)
      return
    }
    const names = await page.evaluate(
      async (opts) => {
        window.v = await import('/aori3d/' + (opts.proof ? 'proof' : 'views') + '.mjs')
        return v.start(opts)
      },
      { quick, proof, motion },
    )
    if (has('portrait')) {
      jpg('../cpp_avatar/husband/out/portrait.png', await page.evaluate(() => v.draw('portrait')))
    } else if (has('feeds')) {
      if (quick) throw Error('Use --feeds without --quick')
      const { fps } = await import('./edit.mjs')
      // Keep two clean, continuous recordings at 1× speed for the phone inserts.
      const feeds = [
        { side: 'rear', from: 0, frames: 120 },
        { side: 'front', from: 7.25, frames: 114 },
      ]
      for (const { side, from, frames } of feeds) {
        const dir = '.tmp/' + side
        fs.mkdirSync(dir, { recursive: true })
        for (let i = 0; i < frames; i++) {
          const file = dir + '/' + String(i).padStart(4, '0') + '.jpg'
          if (has('resume') && fs.existsSync(file)) continue
          jpg(file, await page.evaluate(([name, t]) => v.render(name, t, 0.5), [side, from + i / fps]))
          if (i % fps === 0) console.log(side, i, '/', frames)
        }
      }
      store('feeds', { fps, feeds })
      execFileSync('python3', ['movie.py', '--feeds'], { stdio: 'inherit' })
    } else if (motion) {
      const { fps, count, edit } = await import('./edit.mjs')
      const dir = quick ? '.tmp/stills' : '.tmp/frames'
      fs.mkdirSync(dir, { recursive: true })
      for (const name of requested) if (!edit.some((e) => e.name === name)) throw Error(name)
      for (const e of edit) {
        if (requested.length && !requested.includes(e.name)) continue
        const steps = quick
          ? [0, Math.floor(e.frames / 2), e.frames - 1]
          : Array.from({ length: e.frames }, (_, j) => j)
        for (const j of steps) {
          const i = e.frame + j
          const f = dir + '/' + String(i).padStart(4, '0') + '.jpg'
          if (has('resume') && fs.existsSync(f)) continue
          jpg(f, await page.evaluate((i) => v.frame(i), i))
          if (quick || i % fps === 0) console.log(e.name, i, '/', count)
        }
      }
      if (!quick && !requested.length) {
        store('edit', { fps, count, edit })
        execFileSync('python3', ['movie.py'], { stdio: 'inherit' })
      }
    } else
      for (const name of requested.length ? requested : names) {
        if (!names.includes(name)) throw Error('Unknown view ' + name)
        const start = Date.now()
        jpg(dest + '/' + name + '.jpg', await page.evaluate((n) => v.draw(n), name))
        console.log(name, Date.now() - start, 'ms')
      }
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
