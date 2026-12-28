// Local-only Three.js inspection, following oneway3d/render.cjs.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
const { execFileSync } = require('node:child_process')
process.chdir(__dirname)
const root = path.resolve('..'),
  deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
const names = ['a', 'b', 'c', 'd', 'e', 'f', 'g']
const shots = [
  [[-24, 17, -24], [4, 0, 2], 51, 38],
  [[30, 12, -16], [48, 0, 6], 50, 33],
  [[-6, 24, -22], [60, 0, 4], 43, 66],
  [[16.1, 1.55, 6.3], [18, 0.8, 8.7], 49, 9],
  [[24, 1.6, -3], [40, 1.2, 6], 61, 38],
  [[-8.4, 2.6, -7.6], [0.4, 0.7, 0.8], 69, 29],
  [[0, 34, -14], [0, 0, 0], 58, 39],
]
async function run() {
  fs.mkdirSync('out/views', { recursive: true })
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disable-gpu-shader-disk-cache',
    ],
    env: {
      ...process.env,
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
      CHROMIUM_LAVAPIPE_THREADS: '2',
      LP_NUM_THREADS: '2',
    },
  })
  try {
    const page = await browser.newPage()
    page.on('pageerror', console.error)
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 300))
    })
    await page.route('**/*', (r) => {
      const u = new URL(r.request().url()),
        p = u.pathname
      if (u.hostname !== 'dm.local') return r.abort()
      if (p === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/"}}</script>',
        })
      const file = path.join(p.startsWith('/three/') ? deps : root, p)
      if (!file.startsWith(root + '/') || !/\.(glb|hdr|m?js)$/.test(file)) return r.abort()
      return r.fulfill({
        path: file,
        contentType: file.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    await page.evaluate(async () => {
      const T = await import('three')
      const { finish, daylight, loadModel } = await import('/highway3d/studio.mjs')
      const scene = new T.Scene(),
        renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
      renderer.setSize(1080, 1462)
      const light = await daylight(scene, renderer)
      scene.add(finish((await loadModel('../jam3d/out/cross.glb')).scene))
      // Only for inspection. Signal controls stay with the separate staging code.
      const src = finish((await loadModel('../oneway3d/out/oneway.glb')).scene)
      for (const [name, x, z, yaw] of [
        ['WestOut', -10.2, 8.03, 0],
        ['EastOut', 10.2, -8.03, 0],
        ['WestIn', 5, 10.2, -Math.PI / 2],
        ['EastIn', -5, -10.2, -Math.PI / 2],
      ]) {
        const o = src.getObjectByName(name)
        o.position.set(x, 0.12, z)
        o.rotation.y = yaw
        scene.add(o)
      }
      window.shot = ([eye, target, fov, radius]) => {
        const camera = new T.PerspectiveCamera(fov, 1080 / 1462, 0.16, 480)
        camera.position.fromArray(eye)
        camera.lookAt(...target)
        light.focus(target, radius)
        renderer.render(scene, camera)
        console.log(renderer.info.render.calls, renderer.info.render.triangles)
        return renderer.domElement.toDataURL('image/jpeg', 0.96)
      }
    })
    for (const [i, name] of names.entries()) {
      console.log('rendering', name)
      const img = await page.evaluate((args) => window.shot(args), shots[i])
      fs.writeFileSync('out/views/' + name + '.jpg', Buffer.from(img.split(',')[1], 'base64'))
    }
  } finally {
    await browser.close()
  }
  execFileSync('montage', [
    ...names.map((n) => 'out/views/' + n + '.jpg'),
    '-tile',
    '4x2',
    '-geometry',
    '540x731+3+3',
    '-background',
    '#18232a',
    '-quality',
    '94',
    'out/cross_overview.jpg',
  ])
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
