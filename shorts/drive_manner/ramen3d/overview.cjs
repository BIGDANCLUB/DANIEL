// DM-022. Local preview adapted from hoso3d/probe.cjs.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
process.chdir(__dirname)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
for (const key of ['HOME', 'TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME', 'XDG_CONFIG_HOME'])
  process.env[key] = tmp
const root = path.resolve('..'),
  deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
;(async () => {
  const bytes = fs.readFileSync('out/street.glb')
  const { issues } = await require(path.join(deps, 'gltf-validator')).validateBytes(bytes)
  const gltf = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)))
  const triangles = gltf.nodes.reduce(
    (sum, n) =>
      sum +
      (n.mesh == null
        ? 0
        : gltf.meshes[n.mesh].primitives.reduce(
            (total, p) => total + gltf.accessors[p.indices].count / 3,
            0,
          )),
    0,
  )
  console.log(
    bytes.length,
    'bytes',
    triangles,
    'triangles',
    issues.numErrors,
    'errors',
    issues.numWarnings,
    'warnings',
  )
  if (issues.numErrors || issues.numWarnings || bytes.length > 30000000 || triangles > 500000)
    throw Error('Invalid street.glb')
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disk-cache-dir=' + tmp + '/cache',
    ],
    env: { ...process.env, LP_NUM_THREADS: '1' },
  })
  try {
    const page = await browser.newPage({ viewport: { width: 1200, height: 900 } })
    page.on('pageerror', (e) => console.error(e))
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 2500))
    })
    await page.route('**/*', (r) => {
      const u = new URL(r.request().url()),
        q = u.pathname
      if (u.hostname !== 'dm.local') return r.abort()
      if (q === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/"}}</script>',
        })
      const f = path.join(q.startsWith('/three/') ? deps : root, q)
      if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' })
      return r.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    const selected = process.argv.slice(2).map(Number)
    const sheet = await page.evaluate(async (selected) => {
      const T = await import('three')
      const { GLTFLoader } = await import('three/examples/jsm/loaders/GLTFLoader.js')
      const { finish, daylight } = await import('/highway3d/studio.mjs')
      const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
      const scene = new T.Scene(),
        camera = new T.PerspectiveCamera()
      const light = await daylight(scene, renderer, 1536)
      const world = finish((await new GLTFLoader().loadAsync('/ramen3d/out/street.glb')).scene)
      scene.add(world)
      const node = (k) => world.getObjectByName(k)
      world.updateMatrixWorld(true)
      const seat = node('MinaseSeat').getWorldPosition(new T.Vector3())
      if (seat.distanceTo(new T.Vector3(5.8, 0.722, 19.51)) > 0.0001) throw Error('Seat position')
      function sightline(from, to, material) {
        const origin = new T.Vector3(...from)
        const d = new T.Vector3(...to).sub(origin)
        const far = d.length()
        const hit = new T.Raycaster(origin, d.normalize(), 0.001, far).intersectObject(
          world,
          true,
        )[0]
        if (hit?.object.material.name !== material)
          throw Error('Sightline ' + from + ' ' + hit?.object.material.name)
      }
      sightline([-8.4, 1.32, -1.29], [0.35, 2.72, -3.43], 'Cross312')
      sightline([-8.4, 1.32, -1.29], [-0.04, 1.643, 5.703], 'Ban')
      for (const from of [
        [5.8, 1.56, 22.55],
        [5.12, 1.63, 20.83],
      ])
        sightline(from, [5.8, 1.4, 19.51])
      for (const [angle, face] of [
        [Math.PI, 'Closed'],
        [0, 'Open'],
      ]) {
        node('ServiceTag').rotation.y = angle
        world.updateMatrixWorld(true)
        sightline([2.57, 1.36, 14.7], [2.57, 1.36, 15.94], face)
      }
      const spot = new T.PointLight(0xffddac, 0, 3)
      scene.add(spot)
      scene.fog = new T.FogExp2(0xd6e4ee, 0.0097)
      function time(h, m) {
        node('HourHand').rotation.z = (((h % 12) * 30 + m / 2 - 40) * Math.PI) / 180
        node('MinuteHand').rotation.z = ((m * 6 - 120) * Math.PI) / 180
      }
      const shots = [
        ['水無瀬の視点', [-8.4, 1.32, -1.29], [1.05, 1.75, 1.34], 43, 21],
        ['脇道と駐車場', [8, 29, -7.5], [3.8, 0, 5.9], 49, 29],
        ['車両横断禁止  312', [-2.38, 2.33, -2.86], [0.35, 2.72, -3.43], 19, 3],
        ['麺屋 ひなた', [4.57, 1.83, 5.43], [4.5, 2.34, 16.5], 35, 9],
        ['ランチ終了　14時00分', [2.17, 1.82, 13.08], [2.145, 1.75, 16.21], 35, 2.6],
        ['カウンターと客席', [0.11, 1.76, 17.51], [4.7, 1.23, 20.07], 46, 6],
        ['食後　水無瀬の席', [5.12, 1.63, 20.83], [5.8, 1.207, 19.87], 29, 2.2],
        ['ラーメン', [5.891, 1.344, 19.774], [5.8, 1.11, 20.05], 33, 1.1],
        ['脇道', [-5.45, 1.5, -10], [-4, 1.2, 0], 58, 14],
        ['金森の視点', [-0.24, 1.48, -0.86], [4.5, 1.99, 15.1], 37, 19],
        ['営業中', [3.05, 1.7, 13.45], [2.59, 1.76, 16.21], 35, 2.6],
        ['駐車場より西', [3.7, 3, 7.1], [-6, 2.12, 0.65], 49, 28],
        ['左折入店', [12.7, 1.3, 1.5], [4.5, 1.79, 6], 43, 21],
        ['正面', [5.8, 1.56, 22.55], [5.8, 1.33, 19.52], 44, 4],
        ['北向きの俯瞰', [3, 32, 17], [2, 0, 2], 51, 28],
        ['食後の丼', [4.82, 1.39, 19.79], [4.94, 1.077, 20.05], 32, 1],
        ['看板', [-3.9, 1.48, 2.4], [-0.04, 1.65, 5.703], 25, 5],
        ['昼の通り', [-55, 2.2, -1.4], [-20, 2.3, 0.2], 35, 40],
        ['時計　13時35分', [2.46, 2.11, 14.68], [2.57, 2.19, 16.32], 35, 1.5],
        ['時計　13時58分', [2.64, 2.1, 14.68], [2.57, 2.19, 16.32], 35, 1.5],
        ['看板の点検', [4.5, 3.89, 10.14], [4.5, 3.91, 15.5], 29, 6],
        ['札の回転', [3.72, 1.73, 14.33], [2.57, 1.45, 15.94], 42, 2],
      ]
      const list = selected.length ? selected.map((i) => shots[i - 1]) : shots.slice(0, 8)
      const w = 752,
        h = 432,
        col = Math.min(2, list.length),
        gap = 16,
        caption = 49
      const cv = document.createElement('canvas'),
        ctx = cv.getContext('2d')
      cv.width = col * (w + gap) + gap
      cv.height = Math.ceil(list.length / col) * (h + caption + gap) + gap
      ctx.fillStyle = '#1d1a19'
      ctx.fillRect(0, 0, cv.width, cv.height)
      renderer.setSize(w, h, false)
      for (const [i, shot] of list.entries()) {
        const [title, eye, at, fov, radius] = shot,
          k = shots.indexOf(shot) + 1
        const inside = [6, 7, 8, 14, 16].includes(k)
        Object.assign(camera, { near: 0.015 * radius, far: 440, aspect: w / h, fov })
        camera.position.fromArray(eye)
        camera.lookAt(...at)
        camera.updateProjectionMatrix()
        light.focus(at, radius)
        light.sun.position.fromArray(at).addScaledVector(new T.Vector3(-0.48, 1.16, -0.41), 50)
        light.sun.shadow.bias = -0.000018
        light.sun.intensity = inside ? 0 : 2.81
        scene.environmentIntensity = inside ? 0.98 : 0.82
        spot.intensity = inside ? ([8, 16].includes(k) ? 0.35 : 1.85) : 0
        spot.position.fromArray(at).add(new T.Vector3(0.28, 0.62, 0.19))
        if (k === 8) {
          spot.position.set(5.56, 1.58, 20.6)
          spot.intensity = 0.61
        }
        if (k === 6) {
          spot.position.set(5.8, 2.21, 19.98)
          spot.intensity = 3.3
        }
        node('ServiceTag').rotation.y = k === 5 ? Math.PI : 0
        time(13, 20)
        if (k === 5) time(14, 0)
        if (k === 19) time(13, 35)
        if (k === 20) time(13, 58)
        if (k === 22) node('ServiceTag').rotation.y = Math.PI * 0.53
        if (k === 7) {
          node('Ramen').visible = false
          node('EmptyBowl').position.x = 5.8
        } else {
          node('Ramen').visible = true
          node('EmptyBowl').position.x = 4.94
        }
        renderer.render(scene, camera)
        const x = gap + (i % col) * (w + gap),
          y = gap + Math.floor(i / col) * (h + caption + gap)
        ctx.drawImage(renderer.domElement, x, y)
        ctx.fillStyle = '#ffc266'
        ctx.font = 'bold 22px "Noto Sans CJK JP"'
        ctx.fillText(('0' + k).slice(-2), x + 8, y + h + 34)
        ctx.fillStyle = '#fff3e3'
        ctx.fillText(title, x + 64, y + h + 34)
        console.log(title)
      }
      return cv.toDataURL('image/jpeg', 0.95)
    }, selected)
    fs.writeFileSync(
      (selected.length ? '.tmp' : 'out') + '/overview.jpg',
      Buffer.from(sheet.split(',')[1], 'base64'),
    )
  } finally {
    await browser.close()
  }
})().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
