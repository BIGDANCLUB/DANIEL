// Run from bus3d. Only local workspace assets are accessible in the browser.
const fs = require('node:fs')
const path = require('node:path')
const { chromium } = require('playwright')
const base = path.resolve(__dirname, '..')
const deps = path.join(base, 'cpp_avatar/staff/.cache/node_modules')
const work = path.join(__dirname, '.work')
fs.mkdirSync(work, { recursive: true })
process.env.TMPDIR = work

async function main() {
  const bytes = fs.readFileSync(path.join(__dirname, 'out/bus.glb'))
  const validator = require(
    require.resolve('gltf-validator', { paths: [path.join(base, 'cpp_avatar/.cache/view')] }),
  )
  const { issues, info } = await validator.validateBytes(new Uint8Array(bytes))
  console.log(
    bytes.length,
    'bytes,',
    info.totalTriangleCount,
    'triangles,',
    issues.numErrors,
    'errors,',
    issues.numWarnings,
    'warnings',
  )
  if (issues.numErrors || issues.numWarnings || bytes.length > 12e6) {
    console.log(issues.messages.filter((m) => m.severity < 2).slice(0, 4))
    process.exitCode = 1
  }
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--enable-unsafe-swiftshader',
      '--disable-gpu-watchdog',
      '--disable-gpu-shader-disk-cache',
    ],
    env: {
      ...process.env,
      LP_NUM_THREADS: '2',
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
      MESA_SHADER_CACHE_DISABLE: 'true',
    },
  })
  try {
    const page = await browser.newPage()
    page.on('console', (m) => {
      if (!/GPU stall|deprecated/.test(m.text())) console.log(m.text().slice(0, 600))
    })
    page.on('pageerror', console.error)
    await page.route('**/*', (r) => {
      const { hostname, pathname: q } = new URL(r.request().url())
      if (hostname !== 'dm.local') return r.abort()
      if (q === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/"}}</script>',
        })
      const file = path.join(q.startsWith('/three/') ? deps : base, q)
      return r.fulfill({
        path: file,
        contentType: file.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.exposeFunction('save', (name, src) => {
      fs.writeFileSync(
        path.join(__dirname, name === 'review' ? 'out' : '.work', name + '.jpg'),
        Buffer.from(src.split(',')[1], 'base64'),
      )
      console.log(name)
    })
    await page.goto('http://dm.local/')
    await page.evaluate(
      async ([width, mode]) => {
        const T = await import('three')
        const { finish, daylight, loadModel } = await import('/highway3d/studio.mjs')
        const { applyCarLook } = await import('/cars_v2/paint.mjs')
        const { chassisShadow } = await import('/cars_v2/load.mjs')
        const { controls } = await import('/cars3d/rig.js')
        const { lamps } = await import('/merge3d/lights.mjs')
        const assert = (value, why) => {
          if (!value) throw Error(why)
        }
        const root = finish((await loadModel('../bus3d/out/bus.glb')).scene)
        const car = root.getObjectByName('Car')
        const bounds = new T.Box3().setFromObject(root, true)
        console.log('bounds', JSON.stringify(bounds))
        const exact = (v, a) => v.distanceTo(new T.Vector3(...a)) < 0.00001
        assert(exact(bounds.min, [-1.15, 0, -4.5]) && exact(bounds.max, [1.15, 2.95, 4.5]), 'size')
        const colors = (o) => {
          const m = {}
          o.traverse((p) => {
            if (p.material) m[p.material.name] = p.material.color.getHex()
          })
          return m
        }
        const test = root.clone()
        await applyCarLook(test, { color: 0xd69c57 })
        assert(
          colors(test).Body === 0xd69c57 &&
            colors(test).Jade === colors(root).Jade &&
            colors(root).Body !== 0xd69c57,
          'tint',
        )
        const drive = controls(root)
        drive.turn(0.34, -0.33)
        drive.travel(4)
        drive.steeringWheel(0.7)
        const { wheels } = car.userData
        for (const [i, n] of wheels.steer_nodes.entries())
          assert(car.getObjectByName(n).rotation.y === [0.34, -0.33][i], n)
        for (const n of wheels.spin_nodes) {
          const node = car.getObjectByName(n)
          assert(
            node.rotation.x === 4 / wheels.radius &&
              exact(node.getWorldPosition(new T.Vector3()), wheels.centers[n.slice(-2)]),
            n,
          )
        }
        drive.turn(0)
        drive.travel(0)
        drive.steeringWheel(0)
        assert(
          Object.keys(colors(root)).includes('Brake') && ['Turn_L', 'Turn_R'].every((k) => k in colors(root)),
          'channels',
        )
        await applyCarLook(root)
        chassisShadow(root)
        const light = lamps(root, 'bus')
        for (const k of ['brake', 'right', 'left']) assert(light.bank[k].length, k)
        for (const signal of ['left', 'right', 'both', 'off']) {
          light.set({ signal, brake: true })
          const state = new Set()
          car.getObjectByName('Fascia').traverse((o) => {
            if (!Array.isArray(o.material)) return
            for (const g of o.geometry.groups) {
              const m = o.material[g.materialIndex]
              if (m.emissiveIntensity < 3) continue
              const x = o.geometry.attributes.position.getX(o.geometry.index.getX(g.start))
              state.add(m.name === 'Brake strip' ? 'brake' : x > 0 ? 'left' : 'right')
            }
          })
          assert(
            state.has('brake') &&
              ['left', 'right'].every((s) => state.has(s) === (signal === 'both' || signal === s)),
            'lights ' + signal,
          )
        }
        light.set()
        console.log('paint, wheels, lamps OK')
        if (mode === 'check') return
        const scene = new T.Scene(),
          camera = new T.PerspectiveCamera(30, 1, 0.03, 250)
        const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
        const day = await daylight(scene, renderer, 2048)
        day.focus([0, 1, 0], 5.25)
        const floor = new T.Mesh(
          new T.PlaneGeometry(190, 190),
          new T.MeshStandardMaterial({ color: 0x787e82, roughness: 0.91 }),
        )
        floor.rotation.x = -Math.PI / 2
        floor.receiveShadow = true
        scene.background = new T.Color(0xd5dfe8)
        scene.fog = new T.Fog(0xd5dfe8, 17, 82)
        scene.add(root, floor)
        const views = [
          ['front', [8.5, 3.92, 11.46], [0, 1.265, 1.03], 21.4],
          ['side', [18.5, 1.48, 0], [0, 1.48, 0], 20],
          ['rear', [-8.92, 3.69, -11.71], [0, 1.269, -1.02], 21.4],
          ['close', [1.06, 1.68, 8.925], [0, 1.437, 4.18], 35.8],
        ]
        if (mode === 'detail')
          views.splice(
            0,
            4,
            ['tail', [0.88, 1.43, -8.532], [0, 1.46, -4.35], 41],
            ['saloon', [4.039, 1.83, -2.99], [0.853, 1.57, -2.207], 34],
            ['tyre', [2.75, 0.674, 2.854], [0.916, 0.514, 2.251], 37],
            ['sky', [5.6, 14.47, 9.67], [0, 1.34, 0.48], 31],
          )
        const height = Math.round(width * 0.618)
        const sheet = document.createElement('canvas')
        const gap = 8
        sheet.width = width * 2 + gap
        sheet.height = height * 2 + gap
        const ctx = sheet.getContext('2d')
        ctx.fillStyle = '#f5f8f8'
        ctx.fillRect(0, 0, sheet.width, sheet.height)
        renderer.setSize(width, height, false)
        for (const [i, [name, eye, target, fov]] of views.entries()) {
          camera.position.fromArray(eye)
          camera.lookAt(...target)
          camera.aspect = width / height
          camera.fov = fov
          camera.updateProjectionMatrix()
          if (mode === 'detail')
            light.set({ brake: name === 'tail', signal: name === 'tail' ? 'left' : 'off' })
          renderer.render(scene, camera)
          ctx.drawImage(renderer.domElement, (i % 2) * (width + gap), Math.floor(i / 2) * (height + gap))
          await window.save(name, renderer.domElement.toDataURL('image/jpeg', 0.97))
        }
        if (mode !== 'detail') await window.save('review', sheet.toDataURL('image/jpeg', 0.963))
        renderer.dispose()
      },
      [Number(process.env.WIDTH) || 1800, process.argv[2]],
    )
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
