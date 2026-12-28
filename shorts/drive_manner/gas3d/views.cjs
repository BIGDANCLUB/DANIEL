// Local-only Three.js inspection, following oneway3d/render.cjs.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
const { execFileSync } = require('node:child_process')
process.chdir(__dirname)
const root = path.resolve('..'),
  deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
const shots = {
  a: [[-16, 1.6, -16], [-3, 3, 0], 58, 23],
  b: [[-6, 1.7, -5], [1, 1.2, 1], 64, 15],
  c: [[-1.6, 1.4, -1.2], [0, 1.2, 0], 66, 4],
  d: [[-11.5, 2.2, -12], [-8.5, 3.6, -7], 57, 8],
  e: [[-18, 12, -20], [2, 0, 2], 61, 38],
  f: [[4.6, 4.55, -8.1], [0, 0.56, 0], 73, 12],
  g: [[-6.4, 3.4, 7.4], [0, 1.24, 0.16], 51, 6],
  h: [[0, 0, 3.25], [0, 0, 0], 44, 1.9],
  j: [[-11.5, 2.2, -12], [-8.5, 3.6, -7], 57, 8],
  k: [[8.5, 1.58, 1.4], [14.2, 1.6, 0.5], 74, 10],
  l: [[5.75, 3.65, -7.4], [0, 1, -0.3], 49, 6],
  m: [[0, 0.018, 0.423], [0, 0, 0], 71, 0.43],
  p: [[-2.4, 1.28, -2.3], [0, 1.5, -0.05], 61, 6],
  q: [[-11.4, 2, -13.5], [-8.5, 3.2, -7], 55, 10],
  n: [[0, 0.025, 0.337], [0, 0, 0], 65, 0.34],
}
const names = (process.argv[2] || 'abcdefgh').split('')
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
      if (!/GPU stall|deprecated/.test(e.text()))
        console.log(e.text().slice(0, 300))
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
      if (!file.startsWith(root + '/') || !/\.(glb|hdr|m?js)$/.test(file))
        return r.abort()
      return r.fulfill({
        path: file,
        contentType: file.endsWith('js')
          ? 'text/javascript'
          : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    await page.evaluate(async () => {
      const T = await import('three')
      const { placeRoadside, setPrice } = await import('/gas3d/placement.mjs')
      const { finish, daylight, loadModel } =
        await import('/highway3d/studio.mjs')
      const scene = new T.Scene(),
        renderer = new T.WebGLRenderer({
          antialias: true,
          preserveDrawingBuffer: true,
        })
      renderer.setSize(1080, 1462)
      const light = await daylight(scene, renderer)
      let model, last, ground
      window.shot = async ([name, [eye, target, fov, radius]]) => {
        const asset =
          'f' === name
            ? 'roadside'
            : 'gl'.includes(name)
              ? 'rescue'
              : 'hmn'.includes(name)
                ? 'props'
                : 'station'
        if (last !== asset) {
          if (model) scene.remove(model)
          if (ground) scene.remove(ground)
          model = finish(
            (await loadModel('../gas3d/out/' + asset + '.glb')).scene,
          )
          scene.add(model)
          last = asset
          if (asset === 'roadside' || asset === 'rescue') {
            ground = finish((await loadModel('../exit3d/out/exit.glb')).scene)
            if (asset === 'roadside') {
              placeRoadside(ground, model)
              // Shoot in local verge coordinates while retaining the studio sun orientation.
              ground.quaternion.copy(model.quaternion).invert()
              ground.position
                .copy(model.position)
                .negate()
                .applyQuaternion(ground.quaternion)
              model.position.setScalar(0)
              model.quaternion.identity()
            } else ground.position.set(-8.35, 0, 162)
            scene.add(ground)
          } else if (asset === 'props') {
            ground = new T.Mesh(
              new T.PlaneGeometry(160, 160),
              new T.MeshStandardMaterial({ color: 0x354451 }),
            )
            ground.receiveShadow = false
            scene.add(ground)
          }
        }
        if (asset === 'station') {
          model.getObjectByName('Sky').visible = name === 'q' // daylight supplies the full HDR panorama
          setPrice(model, name === 'j' ? 175 : 205)
        }
        if (asset === 'props') {
          const layout = {
            Meter: [0, 0.83, 0, 3.54, 0, 0],
            Heater: [0, 0.255, 0, 3.23, 0, 0],
            Triangle: [-0.51, -0.528, 0, 1.09, 0, 0.15],
            Cone: [0.55, -0.545, 0, 0.75, 0.12, -0.3],
            Can: [-0.55, -1.075, 0, 1.12, 0.25, -0.47],
            Nozzle: [-0.105, -0.956, 0, 1.05, 0.1, 1.35],
            Bill: [0.556, -0.887, 0, 2.57, 0, 0],
            Ticket: [0.189, -0.884, 0, 2.93, 0, 0.1],
          }
          for (const [key, [x, y, z, k, rx, ry]] of Object.entries(layout)) {
            const obj = model.getObjectByName(key)
            obj.visible =
              name === 'h' ||
              (name === 'm' ? key === 'Meter' : key === 'Heater')
            obj.position.set(0, 0, 0)
            obj.rotation.set(0, 0, 0)
            obj.scale.setScalar(1)
            if (name === 'h') {
              obj.position.set(x, y, z)
              obj.rotation.set(rx, ry, 0)
              obj.scale.setScalar(k)
            }
          }
        }
        const camera = new T.PerspectiveCamera(
          fov,
          1080 / 1462,
          radius < 1 ? 0.015 : 0.08,
          radius < 1 ? 10 : 480,
        )
        camera.position.fromArray(eye)
        if (asset === 'props') {
          const q = new T.Quaternion().setFromEuler(
            new T.Euler(-0.53, 0.98, 0, 'YXZ'),
          )
          model.quaternion.copy(q)
          ground.quaternion.copy(q)
          ground.position.set(0, 0, -0.36).applyQuaternion(q)
          camera.position.applyQuaternion(q)
          camera.up.applyQuaternion(q)
        }
        camera.lookAt(...target)
        light.focus(target, radius)
        renderer.render(scene, camera)
        console.log(renderer.info.render.calls, renderer.info.render.triangles)
        return renderer.domElement.toDataURL('image/jpeg', 0.96)
      }
    })
    for (const name of names) {
      console.log('rendering', name)
      const img = await page.evaluate(
        (args) => window.shot(args),
        [name, shots[name]],
      )
      fs.writeFileSync(
        'out/views/' + name + '.jpg',
        Buffer.from(img.split(',')[1], 'base64'),
      )
    }
  } finally {
    await browser.close()
  }
  if (!names.join('').includes('abcdefgh')) return
  execFileSync('montage', [
    ...'abcdefgh'.split('').map((n) => 'out/views/' + n + '.jpg'),
    '-tile',
    '4x2',
    '-geometry',
    '540x731+3+3',
    '-background',
    '#18232a',
    '-quality',
    '94',
    'out/overview.jpg',
  ])
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
