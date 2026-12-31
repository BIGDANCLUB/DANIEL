const fs = require('node:fs'),
  http = require('node:http'),
  path = require('node:path')
const { chromium } = require('playwright')
const lib = path.resolve('../staff/.cache/node_modules')
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const server = http.createServer((req, res) => {
  const p = req.url.slice(1)
  if (!p)
    return res.end(
      '<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><script type="importmap">' +
        JSON.stringify({ imports }) +
        '</script>',
    )
  const file = p.startsWith('lib/') ? path.join(lib, p.slice(4)) : path.resolve('../..', p)
  if (
    !/^(lib|cpp_avatar\/(kimono_minase|v4|v7hands|v8\/look)|omairi3d|highway3d|town3d)\/[\w@./-]+\.(js|mjs|vrm|hdr)$/.test(
      p,
    ) ||
    p.includes('..') ||
    !fs.existsSync(file)
  ) {
    res.writeHead(404)
    return res.end()
  }
  res.setHeader('Content-Type', p.endsWith('js') ? 'text/javascript' : 'application/octet-stream')
  fs.createReadStream(file).pipe(res)
})
async function render() {
  const browser = await chromium.launch({
    env: {
      ...process.env,
      LP_NUM_THREADS: '2',
      CHROMIUM_LAVAPIPE_THREADS: '2',
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
    },
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--enable-unsafe-swiftshader',
      '--disable-gpu-watchdog',
    ],
  })
  try {
    const page = await browser.newPage()
    page.on('console', (m) => {
      if (m.type() !== 'warning') console.log(m.text())
    })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    if (process.argv[2] === 'check') {
      const results = await page.evaluate(
        async (brief) => {
          // Geometry only. No WebGL context or render target needed.
          const { kimonoMinase } = await import('/cpp_avatar/kimono_minase/kimono.mjs')
          const { check } = await import('/cpp_avatar/kimono_minase/check.mjs')
          return check(await kimonoMinase(), brief)
        },
        process.argv[3] === 'brief',
      )
      console.log(JSON.stringify(results))
      if (Object.keys(results).length) throw Error('Intersections')
      return
    }
    await page.evaluate(async () => {
      window.studio = await import('/cpp_avatar/kimono_minase/studio.mjs')
      await studio.start()
    })
    for (const i of process.argv.length > 2
      ? process.argv.slice(2).map(Number)
      : Array.from({ length: 16 }, (_, i) => i)) {
      const data = await page.evaluate(
        ([i, s]) => studio.draw(i, s),
        [i, Number(process.env.SCALE || 1)],
      )
      fs.writeFileSync('work/view' + i + '.png', Buffer.from(data.split(',')[1], 'base64'))
      console.log(i)
    }
  } finally {
    await browser.close()
  }
}
server.listen(0, '127.0.0.1', () =>
  render()
    .catch((e) => {
      console.error(e)
      process.exitCode = 1
    })
    .finally(() => server.close()),
)
