const fs = require('node:fs')
const path = require('node:path')
const { chromium } = require('playwright')
const mode = process.argv[2]
const root = path.resolve('../..')
const base = 'http://kirara.local/'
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
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '4' },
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
      if (rel === 'cars3d/.cache/light/studio_garden_2k.hdr' && !fs.existsSync(file)) {
        console.log('Using the existing day.hdr environment from town3d')
        file = path.join(root, 'town3d/out/day.hdr')
      }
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
        ...(await import('/cpp_avatar/galmom/studio.mjs')),
        ...(await import('/cpp_avatar/galmom/sheets.mjs')),
      }
    })
    const invoke = (key, ...args) => page.evaluate(([key, args]) => studio[key](...args), [key, args])
    const shot = async (file, config) =>
      binary(file, await invoke('draw', { ...config, png: file.endsWith('.png') }))
    const { sheets, hero, vehicles, performances } = await import('./shots.mjs')
    if (mode === 'views') {
      for (const [name, data] of Object.entries(sheets)) {
        binary('out/' + name + '.jpg', await invoke('sheet', data))
        console.log(name)
      }
      for (const [name, opt] of Object.entries(hero)) await shot('out/' + name + '.png', opt)
      binary('out/vehicles.jpg', await invoke('vehicleSheet', vehicles))
    } else if (mode === 'movie' || mode === 'contact') {
      await require('./movie.cjs')(invoke, performances, mode === 'contact')
    } else if (mode === 'time') {
      save('timing', await invoke('benchmark', performances.Drive))
    } else if (mode === 'thumb') {
      await shot('.tmp/thumb.png', { asset: 'glb', yaw: -13, w: 512, h: 512, y: 291, span: 456, bg: 0xf7edf4 })
    } else if (mode === 'sketch') {
      const poses = JSON.parse(
        process.argv[3] || '{"front":{},"side":{"yaw":90},"angle":{"yaw":45},"back":{"yaw":180}}',
      )
      for (const [name, config] of Object.entries(poses)) await shot('.tmp/' + name + '.png', config)
    } else if (mode === 'check') {
      const validator = require(lib + '/gltf-validator')
      for (const ext of ['glb', 'vrm']) {
        const report = await validator.validateBytes(fs.readFileSync('out/galmom_v1.' + ext), {
          maxIssues: 500,
          writeTimestamp: false,
        })
        save('validator_' + ext, report)
        const { numErrors, numWarnings, messages } = report.issues
        console.log(
          ext,
          numErrors,
          'errors',
          numWarnings,
          'warnings',
          messages.filter((m) => m.severity <= 1).slice(0, 4),
        )
        if (numErrors) errors.push(ext + ' validation failed')
      }
      const tests = await invoke('check')
      save('checks', tests.checks)
      save('poses', tests.poses)
    } else if (mode !== 'fit') throw Error('Unknown mode ' + mode)
    if (mode === 'fit' || mode === 'views') {
      for (const [type, a, b] of [
        ['body', 0, 165],
        ['body', 180, 345],
        ['face', 0, 135],
        ['face', 180, 315],
      ]) {
        binary('out/overlay_' + type + '_' + a + '.jpg', await invoke('overlay', type, a, b))
      }
    }
    if (errors.length) throw Error(errors.join('\n'))
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
