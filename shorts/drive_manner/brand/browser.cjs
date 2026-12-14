const fs = require('node:fs')
const http = require('node:http')
const path = require('node:path')
const { chromium } = require('playwright')

module.exports = async function browserTask(task) {
  const base = path.dirname(__dirname)
  const lib = [__dirname + '/node_modules', base + '/cpp_avatar/v3/.cache/node_modules'].find((p) =>
    fs.existsSync(p + '/three/build/three.module.js'),
  )
  const imports = {
    three: '/lib/three/build/three.module.js',
    'three/': '/lib/three/',
    '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
  }
  const server = http.createServer((req, res) => {
    const p = req.url.slice(1)
    if (!p) {
      res.setHeader('Content-Type', 'text/html; charset=utf-8')
      return res.end(
        '<!doctype html><html lang="ja"><script type="importmap">' +
          JSON.stringify({ imports }) +
          '</script></html>',
      )
    }
    if (
      p.includes('..') ||
      !/^(brand|cpp_avatar|town3d|cars3d|lib)\/[\w.\-@/]+\.(m?js|json|hdr|glb|vrm|png)$/.test(p)
    ) {
      return res.writeHead(404).end()
    }
    const file = p.startsWith('lib/')
      ? path.join(lib, p.slice(4))
      : p.startsWith('brand/')
        ? path.join(__dirname, p.slice(6))
        : path.join(base, p)
    res.setHeader('Content-Type', p.endsWith('js') ? 'text/javascript' : 'application/octet-stream')
    fs.createReadStream(file)
      .on('error', () => res.writeHead(404).end())
      .pipe(res)
  })
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  let browser
  try {
    browser = await chromium.launch({
      env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '4' },
      args: ['--disable-dev-shm-usage', '--disable-gpu-watchdog', '--enable-unsafe-swiftshader'],
    })
    const tab = await browser.newPage()
    tab.on('pageerror', console.error)
    tab.on('console', (m) => {
      if (m.type() === 'log') console.log(m.text().slice(0, 350))
    })
    await tab.goto('http://127.0.0.1:' + server.address().port + '/')
    await task(tab)
  } finally {
    await browser?.close()
    server.close()
  }
}
