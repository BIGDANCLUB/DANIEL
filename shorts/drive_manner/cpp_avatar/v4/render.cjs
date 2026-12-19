// Run from cpp_avatar. Only the film tests and film timing redirect the original URL.
const fs = require('node:fs')
const path = require('node:path')
const http = require('node:http')
const { chromium } = require('playwright')
const mode = process.argv[2] || 'sketch'
const tmp = 'v4/.tmp/',
  out = 'out/v4/'
const lib = require('./deps.cjs')
const save = (name, obj) => fs.writeFileSync(out + name + '.json', JSON.stringify(obj, null, 2) + '\n')
const binary = (filename, data) => fs.writeFileSync(filename, Buffer.from(data.split(',').at(-1), 'base64'))
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const root = path.resolve('..')
const server = http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname).slice(1)
  if (!p)
    return res.end(
      '<!doctype html><meta charset="utf-8"><script type="importmap">' +
        JSON.stringify({ imports }) +
        '</script>',
    )
  const fail = () => {
    res.writeHead(404)
    res.end()
  }
  if (
    p.includes('..') ||
    !/^(cpp_avatar|cars3d|town3d|slope3d|highway3d|draft4_r3|dm002\/film|dm003\/film|lib|poses)\//.test(p) ||
    !/\.(js|mjs|json|png|glb|hdr|vrm|webp)$/.test(p)
  )
    return fail()
  let file = path.join(root, p)
  if (p.startsWith('lib/')) file = path.resolve(lib, p.slice(4))
  if (p.startsWith('poses/')) file = path.resolve('../../mamoru/ref/anime', p)
  if (!fs.existsSync(file)) {
    console.error('Missing', p)
    return fail()
  }
  res.setHeader(
    'Content-Type',
    p.endsWith('js') ? 'text/javascript' : p.endsWith('png') ? 'image/png' : 'application/octet-stream',
  )
  fs.createReadStream(file).on('error', fail).pipe(res)
})

async function run() {
  const browser = await chromium.launch({
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '4' },
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
    ],
  })
  const errors = []
  const tab = async () => {
    const page = await browser.newPage()
    page.on('pageerror', (error) => {
      errors.push(error.message)
      console.error(error.message)
    })
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text().slice(0, 2600))
      if (m.type() === 'error') console.error(m.text().slice(0, 2600))
    })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    return page
  }
  try {
    if (mode === 'films') await require('./films.cjs')({ tab, binary, save, tmp, out })
    else {
      const page = await tab()
      await page.evaluate(async () => {
        window.studio = await import('/cpp_avatar/v4/studio.mjs')
      })
      const invoke = (key, ...args) => page.evaluate(([key, args]) => studio[key](...args), [key, args])
      if (mode === 'thumb') {
        await invoke('open', 'glb4')
        binary(
          tmp + 'thumb.png',
          await invoke('imageOf', 'glb4', { yaw: -9, w: 512, h: 512, span: 215, y: 103, bg: 0xe2edee }),
        )
      } else if (mode === 'sketch') {
        const models = process.argv.slice(3)
        for (const key of models.length ? models : ['v4']) {
          console.log(await invoke('open', key))
          const views = {
            front: {},
            left: { yaw: -33 },
            right: { yaw: 32 },
            side: { yaw: -90 },
            back: { yaw: 180, span: 458, y: 222 },
            close: { span: 113, y: 120, z: 45 },
            cabin: { light: 'cabin', yaw: -29 },
            blink: { face: { blink: 1 } },
            turn: { yaw: -64, face: { surprised: 1, lookLeft: 0.7 } },
            angles: { yaw: -41, pitch: 7, face: { aa: 0.8, notice: 0.7 } },
            notice: { take: 'Notice', time: 0.74, yaw: 8, span: 186 },
            smile: { take: 'Itadakimasu', time: 0.76, yaw: -8, span: 198 },
            sad: { face: { sad: 1 } },
            happy: { face: { happy: 1 } },
            angry: { face: { angry: 1 } },
            surprise: { face: { surprised: 1 } },
            test: { face: { surprised: 0.8, blink: 1, lookUp: 0.9, lookLeft: 0.8 }, yaw: -27 },
          }
          for (const [name, options] of Object.entries(views))
            binary(tmp + key + '_' + name + '.png', await invoke('imageOf', key, options))
        }
      } else if (mode === 'stress') {
        const key = process.argv[3] || 'v4'
        binary(tmp + 'stress_' + key + '.jpg', await invoke('stress', key))
      } else if (mode === 'overlay') {
        await invoke('open', 'v3')
        await invoke('open', 'v4')
        binary(tmp + 'overlay.jpg', await invoke('comparison', 'overlay'))
        binary(tmp + 'expressions.jpg', await invoke('comparison', 'expressions'))
      } else if (mode === 'distance') {
        for (const k of ['v3', 'v4']) await invoke('open', k)
        binary(tmp + 'distance.jpg', await invoke('comparison', 'distance'))
      } else if (mode === 'compare') {
        await require('./compare.cjs')({ invoke, binary, out, tmp, save })
      } else if (mode === 'check' || mode === 'time') {
        await require('./check.cjs')({ mode, lib, invoke, save, tab, page })
      } else throw Error('Unknown render mode')
    }
    if (errors.length) throw Error(errors.join('\n'))
  } finally {
    await browser.close()
  }
}
server.listen(0, '127.0.0.1', () =>
  run()
    .catch((e) => {
      console.error(e)
      process.exitCode = 1
    })
    .finally(() => server.close()),
)
