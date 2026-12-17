const fs = require('node:fs'),
  http = require('node:http')
const { chromium } = require('playwright')
const mode = process.argv[2] || 'proof',
  proof = mode === 'proof',
  full = mode === 'final'
if (!['preview', 'proof', 'final'].includes(mode)) throw Error('Unknown mode')
const W = full ? 1080 : proof ? 324 : 540,
  fps = full ? 30 : 15
const dir = '.work/' + mode
fs.mkdirSync(dir, { recursive: true })
const name = (i) => dir + '/' + String(i).padStart(4, '0') + '.jpg'
const shots = JSON.parse(fs.readFileSync('shots.json'))
// A change of voice in #17b/c leaves all shots before the arrival intact.
// Reuse only if the geometry, code, artwork and that part of the clock match.
if (!proof && process.env.ASSETS) {
  const boundary = shots.find((s) => s.name === 'arrive').start
  const before = (x) => x.start < boundary
  const signature = JSON.stringify([
    process.env.ASSETS,
    shots.filter(before),
    JSON.parse(fs.readFileSync('captions.json')).filter(before),
    Object.entries(JSON.parse(fs.readFileSync('.work/mouth.json'))).filter(
      ([i]) => Number(i) < boundary * 100 + 5,
    ),
  ])
  const old = process.env.PREVIOUS
  if (old && fs.existsSync(old + '/prefix') && fs.readFileSync(old + '/prefix', 'utf8') === signature) {
    for (let i = 0; i / fps < boundary; i++) {
      const source = name(i).replace(dir, old)
      if (fs.existsSync(source)) fs.linkSync(source, name(i))
    }
  }
  fs.writeFileSync(dir + '/prefix', signature)
}
const frames =
  process.argv.length > 3
    ? process.argv.slice(3).map(Number)
    : proof
      ? shots.map((s) => Math.round((s.start + (s.end - s.start) * 0.58) * fps))
      : Array.from({ length: Math.round(shots.at(-1).end * fps) }, (_, i) => i)
const todo = proof || process.env.REDRAW === '1' ? frames : frames.filter((i) => !fs.existsSync(name(i)))
if (!todo.length && fs.existsSync(dir + '/stage.json')) process.exit()
const lib = '../../cpp_avatar/staff/.cache/node_modules/'
const pageHTML =
  '<script type="importmap">' +
  JSON.stringify({
    imports: {
      three: '/lib/three/build/three.module.js',
      'three/': '/lib/three/',
      '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
    },
  }) +
  '</script>'
const server = http.createServer((req, res) => {
  const p = decodeURIComponent(req.url.slice(1))
  if (!p) return res.end(pageHTML)
  if (
    p.includes('..') ||
    !/^((cpp_avatar|cars3d|town3d|slope3d|highway3d|dm002\/film|dm003\/film|draft4_r3|lib)\/)/.test(p) ||
    !/\.(js|mjs|json|png|glb|hdr|vrm)$/.test(p)
  ) {
    res.writeHead(404)
    return res.end()
  }
  let f = p.startsWith('lib/') ? lib + p.slice(4) : '../../' + p
  res.setHeader('Content-Type', p.endsWith('js') ? 'text/javascript' : 'application/octet-stream')
  fs.createReadStream(f)
    .on('error', () => {
      res.writeHead(404)
      res.end()
    })
    .pipe(res)
})
async function run() {
  const start = Date.now()
  const browser = await chromium.launch({
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '4' },
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
    ],
  })
  try {
    const tab = await browser.newPage()
    tab.on('pageerror', (e) => console.error(e))
    tab.on('console', (m) => {
      if (!m.text().includes('GPU stall')) console.log(m.text().slice(0, 400))
    })
    await tab.goto('http://127.0.0.1:' + server.address().port + '/')
    await tab.evaluate(
      async ([W, fps]) => {
        window.frame = await (await import('/dm003/film/film.mjs')).build(W, fps)
      },
      [W, fps],
    )
    if (!proof || process.argv.includes('--audit')) {
      const report = await tab.evaluate(() => window.frame.audit())
      fs.writeFileSync(dir + '/stage.json', JSON.stringify(report, null, 2) + '\n')
      if (process.argv.includes('--audit')) return
    }
    let n = 0,
      last = Date.now()
    for (const i of todo) {
      const data = await tab.evaluate((t) => window.frame(t), i / fps)
      const buf = Buffer.from(data, 'base64')
      if (buf.length < 2000) throw Error('Empty frame')
      fs.writeFileSync(name(i) + '.part', buf)
      fs.renameSync(name(i) + '.part', name(i))
      const now = Date.now()
      n++
      if (proof || n <= 4 || n % 10 === 0 || n === todo.length)
        console.log(
          i,
          n + '/' + todo.length,
          ((now - last) / 1000).toFixed(3),
          's',
          (((now - start) * 0.001) / n).toFixed(3),
          'avg',
          ((now - start) * 0.001).toFixed(2),
          'total',
        )
      last = now
    }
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
