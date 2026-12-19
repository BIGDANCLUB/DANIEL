// Run from cpp_avatar/police. Serve only local project assets and the shared library cache.
const fs = require('node:fs')
const http = require('node:http')
const path = require('node:path')
const { chromium } = require('playwright')
const mode = process.argv[2]
const lib = path.resolve('../staff/.cache/node_modules')
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1')
  const key = decodeURIComponent(url.pathname.slice(1))
  if (!key)
    return res.end(
      '<!doctype html><meta charset="utf-8"><script type="importmap">' +
        JSON.stringify({ imports }) +
        '</script>',
    )
  const file = key.startsWith('lib/') ? path.join(lib, key.slice(4)) : path.resolve('../..', key)
  if (
    key.includes('..') ||
    !/^(lib|cpp_avatar|slope3d|town3d|cars3d|highway3d|draft4_r3|dm00[23]\/film)\//.test(key) ||
    !/\.(m?js|json|png|jpg|glb|hdr|vrm|webp)$/.test(key) ||
    !fs.existsSync(file)
  ) {
    console.error('Missing asset', key)
    res.writeHead(404)
    return res.end()
  }
  res.setHeader(
    'Content-Type',
    key.endsWith('js') ? 'text/javascript' : key.endsWith('png') ? 'image/png' : 'application/octet-stream',
  )
  fs.createReadStream(file).pipe(res)
})
const image = (name, data) => fs.writeFileSync(name, Buffer.from(data.split(',').at(-1), 'base64'))
const save = (name, report) =>
  fs.writeFileSync('out/v2/' + name + '.json', JSON.stringify(report, null, 2) + '\n')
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
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('console', (m) => {
      if (m.type() === 'error') {
        errors.push(m.text().slice(0, 1600))
        console.error(errors.at(-1))
      }
    })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    return page
  }
  try {
    if (mode === 'films') await require('./films.cjs').compare({ tab, image, save })
    else {
      const page = await tab()
      await page.evaluate(async () => {
        window.studio = await import('/cpp_avatar/police/v2/studio.mjs')
      })
      const invoke = (key, ...args) => page.evaluate(([key, args]) => studio[key](...args), [key, args])
      if (mode === 'thumb') {
        image('v2/.tmp/thumb.png', await invoke('thumb'))
      } else if (mode === 'sketch') {
        for (const name of ['angles', 'expressions', 'stress', 'light'])
          image('v2/.tmp/' + name + '.jpg', await invoke('sketch', name))
      } else if (mode === 'compare') {
        const cast = ['staff', 'kanamori'].every((k) => fs.existsSync('../' + k + '/out/' + k + '_v2.vrm'))
        for (const name of await invoke('comparisons', cast)) {
          image('out/v2/compare_' + name + '.jpg', await invoke('comparison', name))
          console.log(name)
        }
      } else if (mode === 'check' || mode === 'time') {
        await require('./check.cjs')({ mode, lib, tab, page, invoke, save })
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
