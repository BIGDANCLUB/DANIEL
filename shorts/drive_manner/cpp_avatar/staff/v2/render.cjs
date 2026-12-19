// Run from staff/. Only serve the local assets needed by the comparison
// and by the three original film entry points.
const fs = require('node:fs')
const path = require('node:path')
const http = require('node:http')
const { chromium } = require('playwright')
const mode = process.argv[2]
const lib = path.resolve('.cache/node_modules')
const root = path.resolve('../..')
const tmp = 'v2/.tmp/'
const out = 'out/v2/'
const save = (name, obj) => fs.writeFileSync(out + name + '.json', JSON.stringify(obj, null, 2) + '\n')
const binary = (filename, data) => fs.writeFileSync(filename, Buffer.from(data.split(',').at(-1), 'base64'))
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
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
    !/^(cpp_avatar|cars3d|town3d|slope3d|highway3d|draft4_r3|dm002\/film|dm003\/film|lib)\//.test(p) ||
    !/\.(js|mjs|json|png|glb|hdr|vrm|webp)$/.test(p)
  )
    return fail()
  const file = p.startsWith('lib/') ? path.join(lib, p.slice(4)) : path.join(root, p)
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
  async function tab() {
    const page = await browser.newPage()
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('console', (m) => {
      if (m.type() === 'error') {
        errors.push(m.text().slice(0, 500))
        console.error(errors.at(-1))
      }
    })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    return page
  }
  try {
    if (mode === 'films') await require('./films.cjs').test({ tab, binary, save, out })
    else {
      const page = await tab()
      await page.evaluate(async () => {
        window.studio = await import('/cpp_avatar/staff/v2/studio.mjs')
      })
      const invoke = (name, ...args) => page.evaluate(([fn, args]) => studio[fn](...args), [name, args])
      if (mode === 'lineup') {
        binary(out + 'compare_lineup.jpg', await invoke('lineup'))
        return
      }
      if (mode === 'stress') {
        binary(tmp + 'stress.jpg', await invoke('stress'))
        return
      }
      if (mode === 'thumb') {
        await invoke('open', 'glb')
        binary(
          tmp + 'thumb.png',
          await invoke('imageOf', 'glb', { yaw: -10, w: 512, h: 512, span: 244, y: 119, bg: 0xe5eeeb }),
        )
      } else if (mode === 'sketch') {
        for (const key of process.argv.length > 3 ? process.argv.slice(3) : ['v2']) {
          console.log(await invoke('open', key))
          const options = {
            front: {},
            right: { yaw: 34 },
            left: { yaw: -33 },
            side: { yaw: 90 },
            other: { yaw: -90 },
            close: { span: 126, y: 131, z: 48 },
            cabin: { light: 'cabin', yaw: -26 },
            happy: { face: { happy: 1 } },
            troubled: { face: { troubled: 1 } },
            sorry: { face: { sad: 0.86, lookDown: 0.46 } },
            bow: { face: { bow: 1 } },
            blink: { face: { blink: 1 } },
            eyes: { face: { smilingEyes: 1, happy: 0.8 } },
            mouth: { face: { aa: 0.85, troubled: 0.66, lookRight: 0.53 }, yaw: 37 },
          }
          for (const [name, o] of Object.entries(options))
            binary(tmp + key + '_' + name + '.png', await invoke('imageOf', key, o))
        }
      } else if (mode === 'compare') {
        for (const key of ['v1', 'v2', 'minase']) await invoke('open', key)
        const shoot = async (name, ...args) => {
          binary(out + 'compare_' + name + '.jpg', await invoke('comparison', ...args))
          console.log('comparison', name)
        }
        for (const name of ['reference', 'vowels', 'body', 'hair_light', 'minase_v4']) await shoot(name, name)
        for (const light of ['day', 'cabin'])
          for (const id of ['front', 'angle', 'side', 'close'])
            await shoot(light + '_' + id, 'portrait', light, id)
        await shoot('overview', 'overview')
      } else if (mode === 'check' || mode === 'time') {
        await require('./checks.cjs')({ mode, lib, invoke, save, page, tab })
      } else throw Error('Unknown mode')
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
