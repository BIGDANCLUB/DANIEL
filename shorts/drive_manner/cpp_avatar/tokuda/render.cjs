const fs = require('node:fs')
const path = require('node:path')
const { chromium } = require('playwright')
const mode = process.argv[2]
const root = path.resolve('../..')
const base = 'http://tokuda.local/'
const lib = require('./dependencies.cjs')
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const binary = (file, url) => fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'))
const save = (file, data) => fs.writeFileSync('out/' + file + '.json', JSON.stringify(data, null, 2) + '\n')
async function run() {
  const browser = await chromium.launch({
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '2' },
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--enable-unsafe-swiftshader'],
  })
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text())
      if (!m.text().includes('GPU stall')) console.log(m.text().slice(0, 450))
    })
    await page.route('**/*', (route) => {
      const url = route.request().url()
      if (url === base)
        return route.fulfill({
          contentType: 'text/html',
          body:
            '<!doctype html><meta charset="utf-8"><script type="importmap">' +
            JSON.stringify({ imports }) +
            '</script>',
        })
      if (!url.startsWith(base)) return route.abort()
      const rel = decodeURIComponent(url.slice(base.length))
      if (rel.includes('..') || !/^([@\w.\/-]+)\.(js|mjs|glb|vrm|png|jpg|hdr|json)$/.test(rel))
        return route.abort()
      let file = rel.startsWith('lib/') ? path.join(lib, rel.slice(4)) : path.join(root, rel)
      if (!fs.existsSync(file)) {
        console.log('Missing', rel)
        return route.abort()
      }
      return route.fulfill({
        path: file,
        contentType: rel.endsWith('js')
          ? 'text/javascript'
          : rel.endsWith('png')
            ? 'image/png'
            : 'application/octet-stream',
      })
    })
    await page.goto(base)
    await page.evaluate(async () => {
      window.studio = {
        ...(await import('/cpp_avatar/tokuda/studio.mjs')),
      }
    })
    const invoke = (key, ...args) => page.evaluate(([key, args]) => studio[key](...args), [key, args])
    const shot = async (file, config) =>
      binary(file, await invoke('draw', { ...config, png: file.endsWith('.png') }))
    if (mode === 'sketch') {
      const poses = JSON.parse(
        process.argv[3] ||
          '{"front":{},"side":{"yaw":90},"angle":{"yaw":45},"back":{"yaw":180},"body":{"w":360,"h":640,"span":1920,"y":960},"sit":{"span":1680,"y":973,"yaw":60,"motion":"Drive","w":520,"h":640}}',
      )
      for (const [name, config] of Object.entries(poses)) await shot('.tmp/' + name + '.png', config)
    }
    if (mode === 'proof' || mode === 'views')
      for (const name of process.argv.slice(3).length
        ? process.argv.slice(3)
        : ['props', 'actions', 'driving', 'compare_cast', 'expressions']) {
        binary(
          (mode === 'views' ? 'out/' : '.tmp/') + name + '.jpg',
          await invoke('sheet', name, mode === 'proof'),
        )
        console.log(name)
      }
    if (mode === 'overlay' || mode === 'views')
      for (const kind of ['face', 'body'])
        binary(
          (mode === 'views' ? 'out/' : '.tmp/') + 'overlay_' + kind + '.jpg',
          await invoke('overlay', kind, mode === 'overlay'),
        )
    if (mode === 'probe') console.log(await invoke('contacts'))
    if (mode === 'check') {
      const validator = require(lib + '/gltf-validator')
      for (const ext of ['glb', 'vrm']) {
        const report = await validator.validateBytes(fs.readFileSync('out/tokuda_v1.' + ext), {
          writeTimestamp: false,
          maxIssues: 500,
        })
        save('validator_' + ext, report)
        const { numErrors, numWarnings } = report.issues
        console.log(ext, numErrors, 'errors', numWarnings, 'warnings')
        if (numErrors) throw Error('See validator report')
      }
      const result = await invoke('check')
      console.log(result)
      result.garment = await invoke('clothCheck', false)
      save('checks', result)
      console.log(result.garment.samples, Object.keys(result.garment.failures))
      if (Object.keys(result.garment.failures).length) throw Error('Clothing intersects')
    }
    if (mode === 'cloth') console.log(JSON.stringify(await invoke('clothCheck', true)))
    if (mode === 'movie' || mode === 'turnproof') await require('./movie.cjs')(invoke, mode === 'turnproof')
    if (mode === 'thumb')
      await shot('.tmp/thumb.png', { asset: 'glb', yaw: -15, span: 430, w: 512, h: 512, y: 268 })
    if (errors.length) throw Error(errors.join('\n'))
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
