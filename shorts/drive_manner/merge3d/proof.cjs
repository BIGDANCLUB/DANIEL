// Local Chromium harness for both DM-004 assets. Serve only project dependencies and generated files.
const path = require('node:path'),
  fs = require('node:fs')
const { chromium } = require('playwright')
const root = path.resolve(__dirname, '..')
const deps = path.resolve(root, 'cpp_avatar/staff/.cache/node_modules')
const [subject, ...args] = process.argv.slice(2)
const tmp = path.resolve(__dirname, '.tmp')
const car = subject === 'car'
const dst = car ? path.resolve(__dirname, 'out/luxury') : path.resolve(root, 'cpp_avatar/kowamote/out')
const movie = args.includes('movie')
fs.mkdirSync(tmp, { recursive: true })
const dir = movie
  ? fs.mkdtempSync(path.join(tmp, 'reel-'))
  : args.includes('--quick')
    ? tmp + '/' + subject
    : dst
for (const folder of [tmp, dir]) fs.mkdirSync(folder, { recursive: true })
async function run() {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader',
      '--disable-gpu-shader-disk-cache',
    ],
  })
  try {
    const page = await browser.newPage()
    page.on('console', (e) => {
      if (!e.text().includes('GPU stall') && !e.text().startsWith('{"bones"'))
        console.log(e.text().slice(0, 350))
    })
    page.on('pageerror', console.error)
    await page.route('**/*', (route) => {
      const { hostname, pathname: p } = new URL(route.request().url())
      if (hostname !== 'dm.local') return route.abort()
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>',
        })
      const f =
        p === '/vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : path.join(p.startsWith('/three/') ? deps : root, p)
      if (!f.startsWith(root + '/') || !/[.](glb|vrm|m?js|json|hdr)$/.test(f) || !fs.existsSync(f))
        return route.abort()
      return route.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.exposeFunction('saveFrame', (name, url) => {
      const thumb = name === 'thumb'
      const file = thumb ? path.resolve(dst, '../.tmp/thumb.png') : path.join(dir, name + '.jpg')
      fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'))
      if (!movie || Number(name) % 24 === 0) console.log(name)
    })
    await page.goto('http://dm.local/')
    const result = await page.evaluate(
      async ({ args, car }) => {
        const mod = await import(car ? '/merge3d/luxury_views.mjs' : '/cpp_avatar/kowamote/views.mjs')
        return await mod.proof(
          args.filter((x) => !x.startsWith('--')),
          args.includes('--quick'),
        )
      },
      { args, car },
    )
    if (movie) {
      const { execFileSync } = require('node:child_process')
      execFileSync('ffmpeg', [
        '-v',
        'error',
        '-y',
        '-framerate',
        '24',
        '-i',
        path.join(dir, '%04d.jpg'),
        '-c:v',
        'libx264',
        '-crf',
        '16',
        '-pix_fmt',
        'yuv420p',
        '-movflags',
        '+faststart',
        path.join(dst, 'acting.mp4'),
      ])
      fs.rmSync(dir, { recursive: true })
    }
    if (result) {
      console.log(JSON.stringify(result).slice(0, 1400))
      fs.writeFileSync(
        dir + (args.includes('stage') ? '/stage.json' : '/checks.json'),
        JSON.stringify(result, null, 2) + '\n',
      )
    }
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
