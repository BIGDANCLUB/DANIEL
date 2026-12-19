// Run from kanamori/. Only the film tests redirect the original asset URL.
const fs = require('node:fs')
const path = require('node:path')
const http = require('node:http')
const { chromium } = require('playwright')
const mode = process.argv[2] || 'sketch'
const out = 'out/v2/',
  tmp = '.tmp/v2/'
const save = (name, object) => fs.writeFileSync(out + name + '.json', JSON.stringify(object, null, 2) + '\n')
const binary = (file, data) => fs.writeFileSync(file, Buffer.from(data.split(',').at(-1), 'base64'))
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
    !/^(cpp_avatar|cars3d|town3d|slope3d|highway3d|draft4_r3|dm002\/film|dm003\/film|lib|art\/kanamori3d)\//.test(
      p,
    ) ||
    !/\.(js|mjs|json|png|glb|hdr|vrm|webp)$/.test(p)
  )
    return fail()
  const file = p.startsWith('lib/') ? path.join('.cache/v2/node_modules', p.slice(4)) : path.join('../..', p)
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
  const launch = () =>
    chromium.launch({
      env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '4' },
      args: [
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-gpu-watchdog',
        '--enable-unsafe-swiftshader',
      ],
    })
  let browser
  const errors = []
  async function tab(fresh = false) {
    if (fresh) await browser?.close()
    if (!browser?.isConnected()) browser = await launch()
    const page = await browser.newPage()
    page.on('crash', () => errors.push('Page crashed in ' + mode))
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text().slice(0, 500))
    })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    return page
  }
  try {
    const page = mode === 'films' ? null : await tab()
    if (page)
      await page.evaluate(async () => {
        window.studio = await import('/cpp_avatar/kanamori/v2/studio.mjs')
      })
    const invoke = (k, ...args) => page.evaluate(([k, args]) => studio[k](...args), [k, args])
    const tools = { tab, page, binary, invoke, save, tmp, out }
    if (mode === 'thumb') binary(tmp + 'thumb.png', await invoke('thumbnail'))
    else if (mode === 'sketch' || mode === 'stress') {
      const key = process.argv[3] || 'v2'
      console.log(await invoke('open', key))
      binary(tmp + key + '_' + mode + '.jpg', await invoke(mode, key))
    } else if (mode === 'compare' || mode === 'cast') {
      const names = await invoke('comparisons', mode === 'cast')
      for (const name of names) {
        if (process.argv.length > 3 && !process.argv.slice(3).includes(name)) continue
        binary(out + 'compare_' + name + '.jpg', await invoke('comparison', name))
        console.log('comparison', name)
      }
    } else if (mode === 'films') await require('./films.cjs').films(tools)
    else if (mode === 'time' || mode === 'check') await require('./check.cjs')[mode](tools)
    else throw Error('Unknown render mode')
    if (errors.length) throw Error(errors.join('\n'))
  } finally {
    await browser?.close()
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
