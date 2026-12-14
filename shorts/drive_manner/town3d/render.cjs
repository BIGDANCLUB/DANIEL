// Offline checks against the distributed GLB. All files served from an allowlist.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
const localPackages = path.resolve('.cache/node_modules')
const packages = fs.existsSync(path.join(localPackages, 'three'))
  ? localPackages
  : path.resolve('../cpp_avatar/.cache/view/node_modules')
const localVRM = path.join(
  localPackages,
  '@pixiv/three-vrm/lib/three-vrm.module.js'
)
const vrmlib = fs.existsSync(localVRM)
  ? localVRM
  : path.resolve(
      '../cpp_avatar/kanamori/.cache/v2/node_modules/@pixiv/three-vrm/lib/three-vrm.module.js'
    )
const validator = require(packages + '/gltf-validator')
const root = path.join(packages, 'three')
const mode = process.argv[2] || 'final',
  final = mode === 'final' || mode === 'lot'
const layout = JSON.parse(fs.readFileSync('out/layout.json', 'utf8'))
const shots =
  process.argv.length > 3 ? process.argv.slice(3) : Object.keys(layout.cameras).filter(k => mode !== 'lot' || k.startsWith('lot_'))
async function run() {
  if (final || mode === 'validate') {
    for (const name of ['town','kei_yellow_beginner']) {
    const report = await validator.validateBytes(
      new Uint8Array(fs.readFileSync('out/'+name+'.glb')),
      { maxIssues: 200 }
    )
    const { numErrors, numWarnings, numInfos, messages } = report.issues
    fs.writeFileSync(
      name === 'town'?'out/validation.json':'out/'+name+'_validation.json',
      JSON.stringify(report, null, 2) + '\n'
    )
    console.log(
      { numErrors, numWarnings, numInfos },
      messages.filter((m) => m.severity < 2).slice(0, 5)
    )
    if (numErrors) throw Error('Invalid glTF')
    }
    if (mode === 'validate') return
  }
  const dir = final ? 'out/views' : '.tmp'
  fs.mkdirSync(dir, { recursive: true })
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--enable-unsafe-swiftshader',
      '--use-angle=swiftshader',
      '--disable-dev-shm-usage',
      '--disable-background-timer-throttling',
    ],
  })
  try {
    const page = await browser.newPage()
    const issues = []
    page.on('pageerror', (err) => issues.push(err.message))
    page.on('console', (m) => {
      if (m.type() === 'error') issues.push(m.text().slice(0, 160))
    })
    page.on('pageerror', (e) => console.error(e.message))
    page.on('console', (m) => {
      if (!m.text().includes('GPU stall'))
        console.log(m.type(), m.text().slice(0, 600))
    })
    const files = {
      '/town.glb': 'out/town.glb',
      '/parking.js': 'parking.js',
      '/parking_stage.js': 'parking_stage.js',
      '/van.glb':'../cars3d/out/van.glb',
      '/kei_yellow_beginner.glb':'out/kei_yellow_beginner.glb',
      ...Object.fromEntries(Object.values(layout.coinParking.meter.display.states).map(v=>['/'+v.file,'out/'+v.file])),
      '/env.hdr': 'out/day.hdr',
      '/studio.js': 'studio.js',
      '/lens.js': 'lens.js',
      '/penumbra.js': 'penumbra.js',
      '/vrm.js': vrmlib,
      '/player.js': '../cpp_avatar/v3/player.mjs',
      '/kanamori.json': '../cpp_avatar/kanamori/out/poses.json',
      '/minase.vrm': '../cpp_avatar/out/minase_v3.vrm',
      '/kanamori.vrm': '../cpp_avatar/kanamori/out/kanamori_v1.vrm',
    }
    await page.route('**/*', async (route) => {
      const url = new URL(route.request().url()),
        p = url.pathname
      if (url.hostname !== 'town.local') return route.abort()
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>',
        })
      if (files[p])
        return route.fulfill({
          contentType: p.endsWith('.js')
            ? 'text/javascript'
            : p.endsWith('.png')?'image/png':'application/octet-stream',
          path: files[p],
        })
      if (!/^\/(build|examples\/jsm)\/[A-Za-z0-9_/.+-]+\.js$/.test(p))
        return route.abort()
      return route.fulfill({
        contentType: 'text/javascript',
        path: path.join(root, p),
      })
    })
    await page.goto('http://town.local/')
    await page.evaluate(
      async ({ layout, final }) => {
        const { studio } = await import('/studio.js')
        window.capture = await studio(layout, final)
      },
      { layout, final: final || mode === 'quality' }
    )
    for (const key of shots) {
      const start = Date.now()
      const cam = layout.cameras[key]
      if (!cam) throw Error('Unknown view ' + key)
      const ratio = cam.aspect[0] / cam.aspect[1]
      const side = +(process.env.PX || (final ? 1920 : 800))
      const w = Math.round(side * Math.min(1, ratio)),
        h = Math.round(side * Math.min(1, 1 / ratio))
      const ext = final ? path.extname(cam.file).substring(1) : 'png'
      const scale = final ? (ext === 'png' ? 1.5 : 1) : 1
      const data = await page.evaluate(
        (a) => window.capture(...a),
        [key, w, h, scale, ext]
      )
      if (issues.length || data.length < 10240)
        throw Error('Render failed for ' + key + ' ' + issues.join(' '))
      fs.writeFileSync(final ? path.join('out',cam.file) : dir + '/' + key + '.' + ext, Buffer.from(data, 'base64'))
      console.log(key, w, h, Date.now() - start, 'ms')
    }
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
