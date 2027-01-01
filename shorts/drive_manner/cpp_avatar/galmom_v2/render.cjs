// Run one WebGL context and one draw at a time. Only expose local review inputs.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
const lib = fs.existsSync('node_modules/three') ? 'node_modules/' : '../kanamori/.cache/v2/node_modules/'
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const server = require('node:http').createServer((req, res) => {
  const p = new URL(req.url, 'http://localhost').pathname.slice(1)
  if (!p)
    return res.end('<!doctype html><script type="importmap">' + JSON.stringify({ imports }) + '</script>')
  if (
    !/^(lib|cpp_avatar|cars3d|town3d|highway3d|oneway3d|wagon3d|omairi3d)\/[a-zA-Z0-9@._/-]+\.(m?js|glb|vrm|hdr|json)$/.test(
      p,
    ) ||
    p.includes('..')
  )
    return res.writeHead(404).end()
  const file = p.startsWith('lib/') ? path.join(lib, p.slice(4)) : path.join('../..', p)
  res.setHeader('Content-Type', p.endsWith('js') ? 'text/javascript' : 'application/octet-stream')
  fs.createReadStream(file)
    .on('error', () => res.writeHead(404).end())
    .pipe(res)
})
server.listen(0, '127.0.0.1', async () => {
  let browser
  const errors = []
  try {
    browser = await chromium.launch({
      env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '3' },
      args: ['--disable-dev-shm-usage', '--disable-gpu-watchdog', '--enable-unsafe-swiftshader'],
    })
    const page = await browser.newPage()
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text())
      console.log(m.text().slice(0, 1200))
    })
    page.on('pageerror', (e) => errors.push(e.message))
    await page.goto('http://127.0.0.1:' + server.address().port)
    await page.exposeFunction('useKimonoV2', async () => {
      await page.route('**/cpp_avatar/kimono_kirara/out/kirara_kimono_v1.vrm', (r) =>
        r.fulfill({ path: 'out/kirara_kimono_v2.vrm', contentType: 'application/octet-stream' }),
      )
    })
    await page.exposeFunction('save', (name, url) => {
      if (!/^[a-z0-9_]+\.(jpg|png|json)$/.test(name)) throw Error(name)
      const file = name.endsWith('thumb.png') ? name : 'out/review/' + name
      fs.writeFileSync(
        file,
        name.endsWith('json')
          ? JSON.stringify(url, null, 2) + '\n'
          : Buffer.from(url.split(',')[1], 'base64'),
      )
      console.log(file)
    })
    await page.evaluate(
      async (args) => (await import('/cpp_avatar/galmom_v2/studio.mjs')).review(args),
      process.argv.slice(2),
    )
    if (errors.length) throw Error(errors.join('\n').slice(0, 2000))
  } catch (e) {
    console.error(e)
    process.exitCode = 1
  } finally {
    await browser?.close()
    server.close()
  }
})
