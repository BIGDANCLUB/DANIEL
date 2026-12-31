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
    !/^(lib|cpp_avatar\/(shrine|v4|v7hands|v8\/look)|highway3d|town3d)\/[\w@./-]+\.(js|mjs|vrm|hdr)$/.test(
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
    const name = process.argv[2]
    const page = await browser.newPage()
    page.on('console', (m) => {
      if (m.type() === 'error') console.log(m.text())
    })
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    await page.evaluate(async (n) => {
      window.studio = await import(
        n.endsWith('_v2') ? '/cpp_avatar/shrine/day.mjs' : '/cpp_avatar/shrine/studio.mjs'
      )
      await studio.start(n)
    }, name)
    if (process.argv[3] === 'sweep') {
      const results = await page.evaluate(
        async (n) => (await import('/cpp_avatar/shrine/fit.mjs')).sweep(studio.person, n),
        Number(process.argv[4] || 10),
      )
      console.log(name, JSON.stringify(results))
      if (Object.keys(results).length) throw Error('Check transitions')
      return
    }
    if (process.argv[3] === 'fit') {
      const values = await page.evaluate(async () =>
        (await import('/cpp_avatar/shrine/fit.mjs')).measure(studio.person),
      )
      console.table(values)
      for (const [pose, dist] of Object.entries(values)) {
        if (Object.values(dist).includes(0)) throw Error('Intersection in ' + pose)
      }
      fs.writeFileSync('work/' + name + '.json', JSON.stringify(values))
      return
    }
    if (process.argv[3] === 'audit') {
      for (const key of ['stand', 'raise', 'spread', 'hips', 'point', 'walk', 'seiza']) {
        const angle = key === 'seiza' ? 154 : key === 'walk' ? 120 : key === 'stand' ? -90 : -139
        const data = await page.evaluate(([k, a]) => studio.audit(k, a), [key, angle])
        fs.writeFileSync('work/' + name + key + '.png', Buffer.from(data.split(',')[1], 'base64'))
      }
      return
    }
    if (process.argv[3] === 'faces') {
      const frames =
        process.argv.length > 4
          ? process.argv.slice(4).map(Number)
          : Array.from({ length: 9 }, (_, i) => i)
      for (const i of frames) {
        const data = await page.evaluate(
          ([i, s]) => studio.portrait(i, s),
          [i, Number(process.env.SCALE || 1)],
        )
        fs.writeFileSync(
          'work/' + name + 'face' + i + '.png',
          Buffer.from(data.split(',')[1], 'base64'),
        )
      }
      return
    }
    for (const i of process.argv.length > 3
      ? process.argv.slice(3).map(Number)
      : Array.from({ length: name.endsWith('_v2') ? 13 : 12 }, (_, i) => i)) {
      const data = await page.evaluate(
        ([i, s]) => studio.draw(i, s),
        [i, Number(process.env.SCALE || 1)],
      )
      fs.writeFileSync('work/' + name + i + '.png', Buffer.from(data.split(',')[1], 'base64'))
      console.log(name, i)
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
