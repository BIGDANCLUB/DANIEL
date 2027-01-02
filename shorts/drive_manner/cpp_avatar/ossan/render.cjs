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
const staged = process.env.SORIKOMI_PREVIEW === '1'
const server = require('node:http').createServer((req, res) => {
  const p = new URL(req.url, 'http://localhost').pathname.slice(1)
  if (!p)
    return res.end('<!doctype html><script type="importmap">' + JSON.stringify({ imports }) + '</script>')
  if (
    !/^(lib|slope3d|art|sa3d|lot3d|dm006|litter3d|omairi3d|pickup3d|aori3d|cars_v2|cpp_avatar|cars3d|town3d|highway3d|oneway3d|merge3d)\/[a-zA-Z0-9@._/-]+\.(m?js|glb|vrm|hdr|json|png|jpg)$/.test(
      p,
    ) ||
    p.includes('..')
  )
    return res.writeHead(404).end()
  const file =
    staged && p === 'cpp_avatar/sorikomi/out/sorikomi_v1.vrm'
      ? '.tmp/preview.vrm'
      : p.startsWith('lib/')
        ? path.join(lib, p.slice(4))
        : path.join('../..', p)
  res.setHeader('Content-Type', p.endsWith('js') ? 'text/javascript' : 'application/octet-stream')
  fs.createReadStream(file)
    .on('error', () => res.writeHead(404).end())
    .pipe(res)
})
server.listen(0, '127.0.0.1', async () => {
  let browser, encoder, done
  const errors = []
  try {
    browser = await chromium.launch({
      env: { ...process.env, CHROMIUM_WEBGL_RENDERER: 'lavapipe', CHROMIUM_LAVAPIPE_THREADS: '2' },
      args: ['--disable-dev-shm-usage', '--disable-gpu-watchdog', '--enable-unsafe-swiftshader'],
    })
    const page = await browser.newPage()
    page.on('response', (r) => {
      if (r.status() >= 400) console.log(r.status(), r.url())
    })
    page.on('console', (m) => {
      if (m.type() === 'error') errors.push(m.text())
      console.log(m.text().slice(0, 1200))
    })
    page.on('pageerror', (e) => errors.push(e.message))
    await page.goto('http://127.0.0.1:' + server.address().port)
    await page.exposeFunction('save', (name, url) => {
      if (!/^[a-z0-9_]+\.(jpg|png|json)$/.test(name)) throw Error(name)
      const file =
        staged || process.argv[2] === 'pairs'
          ? '.tmp/' + name
          : name === 'thumb.png'
            ? name
            : 'out/review/' + name
      fs.writeFileSync(
        file,
        name.endsWith('json')
          ? JSON.stringify(url, null, 2) + '\n'
          : Buffer.from(url.split(',')[1], 'base64'),
      )
      console.log(file)
    })
    if (process.argv[2] === 'turn') {
      const { spawn } = require('node:child_process')
      const { once } = require('node:events')
      encoder = spawn(
        'ffmpeg',
        [
          '-hide_banner',
          '-loglevel',
          'error',
          '-y',
          '-threads',
          '1',
          '-f',
          'mjpeg',
          '-framerate',
          '24',
          '-i',
          'pipe:0',
          '-an',
          '-filter_threads',
          '1',
          '-vf',
          'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
          '-colorspace',
          'bt709',
          '-color_primaries',
          'bt709',
          '-color_trc',
          'bt709',
          '-c:v',
          'libx264',
          '-preset',
          'veryfast',
          '-crf',
          '15',
          '-threads',
          '2',
          '-movflags',
          '+faststart',
          '.tmp/turn.mp4',
        ],
        { stdio: ['pipe', 'ignore', 'inherit'] },
      )
      done = once(encoder, 'close')
      let frame = 0
      await page.exposeFunction('frame', async (jpeg) => {
        if (!encoder.stdin.write(Buffer.from(jpeg.split(',')[1], 'base64')))
          await once(encoder.stdin, 'drain')
        if (++frame % 24 === 0) console.log(frame + '/288')
      })
    }
    await page.evaluate(
      async (args) => (await import('/cpp_avatar/sorikomi/studio.mjs')).review(args),
      process.argv.slice(2),
    )
    if (errors.length) throw Error(errors.join('\n').slice(0, 2000))
    if (encoder) {
      encoder.stdin.end()
      if ((await done)[0] !== 0) throw Error('ffmpeg failed')
      fs.renameSync('.tmp/turn.mp4', 'out/review/turn.mp4')
    }
  } catch (e) {
    encoder?.kill()
    console.error(e)
    process.exitCode = 1
  } finally {
    await browser?.close()
    server.close()
  }
})
