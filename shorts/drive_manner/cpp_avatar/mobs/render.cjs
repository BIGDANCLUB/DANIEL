const fs = require('node:fs'),
  path = require('node:path'),
  http = require('node:http')
const { chromium } = require('playwright')
const root = path.resolve('../..')
const lib = path.resolve('../staff/.cache/node_modules')
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const server = http.createServer((req, res) => {
  const p = new URL(req.url, 'http://localhost').pathname.slice(1)
  if (!p)
    return res.end(
      '<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><script type="importmap">' +
        JSON.stringify({ imports }) +
        '</script>',
    )
  const file = p.startsWith('lib/') ? path.join(lib, p.slice(4)) : path.join(root, p)
  if (
    !/^(lib|cpp_avatar|exit3d|town3d|cars3d|highway3d|merge3d)\/[\w@./-]+\.(js|mjs|vrm|glb|hdr|json|jpg)$/.test(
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
const save = (p, data) => fs.writeFileSync(p, Buffer.from(data.split(',')[1], 'base64'))
async function run() {
  const browser = await chromium.launch({
    env: {
      ...process.env,
      LP_NUM_THREADS: '2',
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
      CHROMIUM_LAVAPIPE_THREADS: '2',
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
      if (['log', 'error'].includes(m.type())) console.log(m.text().slice(0, 600))
    })
    page.on('pageerror', (e) => console.error(e.message))
    await page.goto('http://127.0.0.1:' + server.address().port + '/')
    const mode = process.argv[2]
    if (mode === 'stage') {
      const image = await page.evaluate(async () => {
        const show = await import('/exit3d/views.mjs')
        const w = 450,
          h = 800,
          g = 5
        const canvas = document.createElement('canvas')
        canvas.width = w * 3 + 4 * g
        canvas.height = h * 2 + 3 * g
        const ctx = canvas.getContext('2d')
        ctx.fillStyle = '#faf9f6'
        ctx.fillRect(0, 0, canvas.width, canvas.height)
        await show.start({ width: w, height: h, quality: 1024, mobs: true })
        const v = show.active()
        for (const row of [0, 1])
          for (let i = 1; i <= 3; i++) {
            const name = (row ? 'blink' : 'mob') + i,
              cut = row ? 12 : 7 + i
            v.render(name, show.stills[name], 0.5, { reaction: { cut, seconds: 0.42 } })
            const actor = v.set.people['mob' + i]
            if (actor.id !== i || actor.vrm.expressionManager.getValue('aa') < 0.85)
              throw Error('Missing driver reaction ' + i)
            ctx.drawImage(v.renderer.domElement, g + (i - 1) * (w + g), g + row * (h + g))
          }
        return canvas.toDataURL('image/jpeg', 0.966)
      })
      save('out/stage.jpg', image)
      return
    }
    await page.evaluate(async (mode) => {
      window.studio =
        mode === 'cuts'
          ? await import('/cpp_avatar/mobs/cuts.mjs')
          : await import('/cpp_avatar/mobs/studio.mjs')
    }, mode)
    const call = (fn, ...args) => page.evaluate(([fn, args]) => studio[fn](...args), [fn, args])
    if (mode === 'compare') {
      for (const i of [2, 5, 8]) await call('load', i)
      save('out/mob2_faces.jpg', await call('sheet', 'mob2_faces'))
      return
    }
    if (mode === 'samples') {
      for (let i = 1; i <= 3; i++) {
        await call('sit', i)
      }
      save('.tmp/samples.jpg', await call('samples'))
      return
    }
    if (mode === 'test') {
      const results = {}
      for (let i = 1; i <= 3; i++) {
        await call('sit', i)
        const r = await call('verify', i)
        results['mob' + i] = r
        console.log(i, r.webbingMm, r.clearanceMm)
      }
      fs.writeFileSync('out/fit.json', JSON.stringify(results, null, 2) + '\n')
      return
    }
    if (mode === 'movie' || mode === 'turn' || mode === 'cuts') {
      const { count, fps } = mode === 'cuts' ? await call('init') : { count: 180, fps: 30 }
      if (mode !== 'cuts') {
        for (let i = 1; i <= 3; i++) {
          await call(mode === 'movie' ? 'sit' : 'load', i)
        }
      }
      const { spawn, execFileSync } = require('node:child_process')
      fs.mkdirSync('.tmp', { recursive: true })
      const name = (mode === 'movie' ? 'haa' : mode) + '.mp4'
      const target = '.tmp/' + name
      const { once } = require('node:events')
      const film = spawn(
        'ffmpeg',
        [
          '-hide_banner',
          '-loglevel',
          'error',
          '-y',
          '-an',
          '-f',
          'image2pipe',
          '-threads',
          '1',
          '-framerate',
          String(fps),
          '-vcodec',
          'mjpeg',
          '-i',
          'pipe:0',
          '-filter_threads',
          '1',
          '-c:v',
          'libx264',
          '-threads',
          '1',
          '-preset',
          'fast',
          '-pix_fmt',
          'yuv420p',
          '-crf',
          '16',
          '-movflags',
          '+faststart',
          target,
        ],
        { stdio: ['pipe', 'ignore', 'inherit'] },
      )
      const done = once(film, 'close')
      try {
        for (let frame = 0; frame < count; frame++) {
          const picture = await call(mode === 'turn' ? 'turn' : 'frame', frame)
          if (!film.stdin.write(Buffer.from(picture.split(',')[1], 'base64')))
            await once(film.stdin, 'drain')
          if ((frame + 1) % fps === 0 || frame + 1 === count) console.log('Frame', frame + 1)
        }
      } finally {
        film.stdin.end()
      }
      const [exit] = await done
      if (exit !== 0) throw Error('Video encoder failed')
      const probe = execFileSync(
        'ffprobe',
        [
          '-v',
          'error',
          '-threads',
          '1',
          '-count_frames',
          '-select_streams',
          'v:0',
          '-show_entries',
          'stream=width,height,nb_read_frames,duration',
          '-of',
          'json',
          target,
        ],
        { encoding: 'utf8' },
      )
      const stream = JSON.parse(probe).streams[0]
      const [w, h] = mode === 'turn' ? [1728, 708] : [720, 1280]
      if (
        stream.width !== w ||
        stream.height !== h ||
        Math.abs(+stream.duration - count / fps) > 0.00001 ||
        +stream.nb_read_frames !== count
      )
        throw Error('Unexpected video length or size')
      fs.renameSync(target, 'out/' + name)
      return
    }
    if (mode !== 'still' && mode !== 'thumb')
      throw Error('Expected still, thumb, compare, test, samples, stage, movie, cuts or turn')
    for (let i = 1; i <= 3; i++) {
      await call('load', i)
      save('out/mob' + i + '.png', await call('portrait', i))
    }
    if (mode === 'thumb') return
    for (let i = 4; i <= 8; i++) await call('load', i)
    for (const key of ['faces', 'lineup', 'mob2_faces', 'expressions', 'angles'])
      save('out/' + key + '.jpg', await call('sheet', key))
    await call('beforeMount')
    for (let i = 1; i <= 3; i++) await call('sit', i)
    save('out/overview.jpg', await call('afterMount'))
    for (const key of ['fit', 'windows']) save('out/' + key + '.jpg', await call('sheet', key))
    save('out/motion.jpg', await call('samples'))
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
