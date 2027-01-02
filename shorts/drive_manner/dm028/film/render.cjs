const fs = require('node:fs'),
  http = require('node:http')
const { chromium } = require('playwright')
const mode = process.argv[2] || 'proof',
  proof = mode === 'proof',
  full = mode === 'final'
if (!['preview', 'proof', 'final'].includes(mode)) throw Error('Unknown mode')
const W = full ? 1080 : proof ? 324 : 540,
  fps = 30
const dir = '.work/' + mode
fs.mkdirSync(dir, { recursive: true })
const name = (i) => dir + '/' + String(i).padStart(4, '0') + '.jpg'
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
    !/^safe\.(mjs|json)$/.test(p) && !/^((cpp_avatar|cars3d|town3d|merge3d|aori3d|wagon3d|highway3d|sa3d|lot3d|market3d|litter3d|yield3d|burger3d|announce3d|funa3d|rental3d|jam3d|ferry3d|ogata3d|yard3d|snow3d|usetsu3d|cars_v2|ramen3d|gas3d|bus3d|fumi3d|evac3d|kimono3d|shrine3d|omairi3d|standoff3d|pickup3d|wagon3d|hoso3d|standoff3d|exit3d|oneway3d|slope3d|pickup3d|dm006\/film|dm028\/film|lib)\/)/.test(p) ||
    !/\.(js|mjs|json|png|jpg|glb|hdr|vrm)$/.test(p)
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
const shots = JSON.parse(fs.readFileSync('shots.json'))
const frames = process.argv.slice(3).map(Number)
const only = process.env.ONLY ? new RegExp('^(' + process.env.ONLY + ')$') : null
const jobs = shots
  .filter((c) => !only || only.test(c.n))
  .map((c, k) => {
    const a = Math.ceil(c.start * fps - 1e-7),
      b = Math.ceil(c.end * fps - 1e-7)
    return (
      frames.length
        ? frames.filter((i) => i >= a && i < b)
        : proof
          ? [Math.floor(a + (b - a) * (Number(process.env.AT) || 0.5))]
          : Array.from({ length: b - a }, (_, i) => a + i)
    ).filter((i) => proof || frames.length || !fs.existsSync(name(i)))
  })
  .filter((a) => a.length)
const count = jobs.reduce((n, a) => n + a.length, 0)
let done = 0
const start = Date.now()
// Release the GPU process and image buffers between groups of whole shots.
// A resumed run reuses only frames with an atomic, completed write.
async function run(worker) {
  let first = true
  while (jobs.length) {
    await batch(worker, first)
    first = false
  }
}
async function batch(worker, first) {
  let drawn = 0
  const browser = await chromium.launch({
    env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '2' },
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
      if (!/GPU stall|deprecated/.test(m.text())) console.log(m.text().slice(0, 400))
    })
    await tab.goto('http://127.0.0.1:' + server.address().port + '/')

    await tab.evaluate(
      async ([w, fps]) => {
        window.frame = await (await import('/dm028/film/film.mjs')).build(w, fps)
      },
      [W, fps],
    )
    while (jobs.length && drawn < 98)
      for (const i of jobs.shift()) {
        const [data, meta] = await tab.evaluate((i) => window.frame(i), i)
        const jpg = Buffer.from(data, 'base64')
        if (jpg.length < 2000) throw Error('Empty frame')
        fs.writeFileSync(name(i) + '.json', JSON.stringify(meta))
        fs.writeFileSync(name(i) + '.part', jpg)
        fs.renameSync(name(i) + '.part', name(i))
        drawn++
        done++
        if (proof || done <= 4 || done % 10 === 0 || done === count)
          console.log(done + '/' + count, i, meta.cut, ((Date.now() - start) * 0.001).toFixed(1))
      }
  } finally {
    await browser.close()
  }
}
server.listen(0, '127.0.0.1', () =>
  Promise.all(Array.from({ length: Math.min(jobs.length, Number(process.env.JOBS || 2)) }, (_, i) => run(i)))
    .catch((e) => {
      console.error(e)
      process.exitCode = 1
    })
    .finally(() => server.close()),
)
