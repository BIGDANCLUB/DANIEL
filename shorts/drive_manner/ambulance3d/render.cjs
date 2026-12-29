// Resolve local ES modules and assets in Playwright. One browser, one page, one frame at a time.
const fs = require('node:fs')
const path = require('node:path')
const tmp = path.resolve(__dirname, '.tmp')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
const { chromium } = require('playwright')
const root = path.dirname(__dirname)
const three = path.join(root, 'cpp_avatar/staff/.cache/node_modules/three')
const args = process.argv.slice(2)
const quick = args.includes('--quick')
const normals = args.includes('--normals')
const check = args.includes('--check')
const motion = args.includes('--motion')
const samples = args.includes('--samples')
const dir = path.join(quick || normals ? tmp : path.join(__dirname, 'out'), normals ? 'normals' : 'views')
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
    page.on('pageerror', (error) => console.error(error))
    page.on('console', (msg) => {
      if (!msg.text().includes('GPU stall')) console.log(msg.text().slice(0, 480))
    })
    await page.route('**/*', (route) => {
      const u = new URL(route.request().url())
      if (u.hostname !== 'dm.local') return route.abort()
      const p = u.pathname
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/"}}</script>',
        })
      const file = p.startsWith('/three/') ? path.join(three, p.slice(7)) : path.join(root, p)
      if (
        !file.startsWith(root + '/') ||
        !/\.(m?js|hdr|jpg|png|glb|json)$/.test(file) ||
        !fs.existsSync(file)
      ) {
        console.error('Missing', p)
        return route.abort()
      }
      const contentType = file.endsWith('js')
        ? 'text/javascript'
        : file.endsWith('json')
          ? 'application/json'
          : 'application/octet-stream'
      return route.fulfill({ path: file, contentType })
    })
    await page.goto('http://dm.local/')
    if (check) {
      const result = await page.evaluate(async () => (await import('/ambulance3d/checks.mjs')).audit())
      result.chromium = browser.version()
      fs.writeFileSync(path.join(__dirname, 'out/checks.json'), JSON.stringify(result, null, 2) + '\n')
      console.log('Motion and lighting tests passed')
      return
    }
    const names = await page.evaluate(
      async (opts) => {
        window.v = await import('/ambulance3d/views.mjs')
        return v.start(opts)
      },
      {
        quick,
        normals,
        requested: motion || samples ? ['portrait', 'passing'] : args.filter((x) => !x.startsWith('--')),
      },
    )
    if (motion || samples) {
      // Stream directly into one FFmpeg process. Do not accumulate frames on disk.
      const { spawn } = require('node:child_process')
      const { once } = require('node:events')
      const fps = 24
      const frames = 78
      const file = path.join(tmp, 'motion.mp4')
      const enc = samples
        ? null
        : spawn(
            'ffmpeg',
            [
              '-hide_banner',
              '-loglevel',
              'error',
              '-y',
              '-f',
              'image2pipe',
              '-framerate',
              String(fps),
              '-vcodec',
              'mjpeg',
              '-i',
              '-',
              '-an',
              '-c:v',
              'libx264',
              '-threads',
              '2',
              '-crf',
              '16',
              '-pix_fmt',
              'yuv420p',
              '-movflags',
              '+faststart',
              file,
            ],
            { stdio: ['pipe', 'ignore', 'inherit'] },
          )
      const finished = enc && once(enc, 'exit')
      try {
        for (let frame = 0; frame < frames; frame++) {
          if (samples && ![0, 33, 53, 54, 71, 77].includes(frame)) continue
          const image = await page.evaluate(
            (t) => v.draw(t < 2.25 ? 'portrait' : 'passing', t).data,
            frame / fps,
          )
          const data = Buffer.from(image, 'base64')
          if (samples) fs.writeFileSync(path.join(tmp, 'frame' + frame + '.jpg'), data)
          else if (!enc.stdin.write(data)) await once(enc.stdin, 'drain')
          if (!(frame % 12) || samples) console.log('Frame', frame + 1, '/', frames)
        }
      } finally {
        enc?.stdin.end()
      }
      if (enc) {
        if ((await finished)[0] !== 0) throw Error('Motion encoding failed')
        if (!quick) fs.renameSync(file, path.join(__dirname, 'out/motion.mp4'))
      }
      return
    }
    for (const name of names) {
      const start = performance.now()
      const { data, width, height, triangles } = await page.evaluate((name) => v.draw(name), name)
      fs.writeFileSync(path.join(dir, name + '.jpg'), Buffer.from(data, 'base64'))
      console.log(name, width + 'x' + height, triangles, Math.round(performance.now() - start) + 'ms')
    }
  } finally {
    await browser.close()
  }
}
run().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
