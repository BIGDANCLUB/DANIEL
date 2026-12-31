// Render one small view at a time from the delivered GLB and stage.
const fs = require('node:fs'),
  path = require('node:path')
const { chromium } = require('playwright')
process.chdir(__dirname)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
for (const key of ['HOME', 'TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME', 'XDG_CONFIG_HOME'])
  process.env[key] = tmp
const base = path.resolve('..')
const deps = path.resolve(base, 'cpp_avatar/staff/.cache/node_modules')
const shots = [
  ['配置と動線', [32, 49, -10], [2, 0, -15], 43, 39],
  ['出口と料金看板', [-0.43, 2.4, -17.15], [-0.55, 1.48, -3.64], 39, 14],
  ['道路から見た出入口', [2.07, 5.03, 12.76], [2.36, 0.66, -1.34], 49, 18],
  ['出口精算機', [-1.34, 1.27, -2.53], [-2.36, 1.19, -2.74], 61, 3],
  ['防犯カメラ', [-1.85, 3.53, 1.83], [-2.73, 3.67, 2.67], 36, 4],
  ['駐車券・請求書・タブレット', [-3.44, 1.66, 0.61], [-3.61, 1.08, 0.61], 43, 2],
  ['区画', [0, 6.3, -38], [0, 0, -24], 57, 22],
  ['発券機', [8.4, 1.57, -0.38], [10.22, 1.37, -1.25], 64, 5],
  ['開放', [0.32, 2.56, -9.19], [0, 2.32, 0], 43, 12],
  ['バー支点', [1.88, 1.27, -0.88], [2.55, 0.94, 0.04], 35, 5],
  ['詰所', [0.31, 1.6, -1], [-4.88, 1.48, 0.11], 48, 8],
  ['精算完了', [-1.5, 1.29, -2.75], [-2.36, 1.31, -2.626], 28, 3],
]
async function main() {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disable-gpu-watchdog',
      '--disk-cache-dir=' + tmp + '/cache',
    ],
    env: { ...process.env, LP_NUM_THREADS: '2' },
  })
  try {
    const page = await browser.newPage({ viewport: { width: 800, height: 500 } })
    page.on('pageerror', console.error)
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 500))
    })
    await page.route('**/*', (r) => {
      const u = new URL(r.request().url()),
        q = u.pathname
      if (u.hostname !== 'dm.local') return r.abort()
      if (q === '/')
        return r.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/"}}</script>',
        })
      const f = path.join(q.startsWith('/three/') ? deps : base, q)
      return r.fulfill({
        path: f,
        contentType: f.endsWith('js') ? 'text/javascript' : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    await page.evaluate(async () => {
      const T = await import('three'),
        { createSet } = await import('/park3d/stage.mjs')
      const set = await createSet(),
        scene = new T.Scene()
      scene.add(set.root)
      const v = (...xyz) => new T.Vector3(...xyz)
      // Check the actual GLTFLoader hierarchy (a multi-material node may be a group).
      const near = (a, b) => {
        if (a.distanceTo(b) > 1e-5) throw new Error('Unexpected world position ' + a.toArray())
      }
      near(set.call.getWorldPosition(v()), v(-2.3, 1.296, -3.022))
      near(set.cameraHead.getWorldPosition(v()), v(-2.73, 3.78, 2.67))
      for (const f of [0, 0.5, 1]) {
        set.gate(f)
        const a = (f * Math.PI) / 2
        near(
          set.bar.localToWorld(v(-4.78, 0, 0)),
          v(2.57 - 4.78 * Math.cos(a), 1.012 + 4.78 * Math.sin(a), 0),
        )
      }
      const front = v(0, 0, 1).applyEuler(new T.Euler(0.375, 2.71, 0, 'YXZ'))
      for (const target of [v(-1.03, 1.38, -3.15), v(3, 1.1, 7.75)]) {
        set.aim(...target.toArray())
        const origin = set.cameraHead.getWorldPosition(v())
        near(
          front.clone().transformDirection(set.cameraHead.matrixWorld),
          target.clone().sub(origin).normalize(),
        )
      }
      for (const state of ['fee', 'call', 'paid', 'idle']) set.screen(state)
      const renderer = new T.WebGLRenderer({ antialias: true })
      renderer.setSize(800, 500)
      renderer.shadowMap.enabled = true
      renderer.shadowMap.type = T.PCFShadowMap
      scene.background = new T.Color(0xaed7f8)
      scene.fog = new T.FogExp2(0xd9e5f2, 0.012)
      const sun = new T.DirectionalLight(0xfff1d8, 2.26)
      sun.castShadow = true
      sun.shadow.mapSize.setScalar(1536)
      sun.shadow.bias = -0.000025
      scene.add(sun, sun.target, new T.HemisphereLight(0xe3efff, 0xffe1cd, 2.04))
      const cam = new T.PerspectiveCamera(49, 1.6, 0.028, 170)
      window.view = ([name, p, q, f, r], i) => {
        set.gate(i === 8 ? 1 : 0)
        set.screen(i === 11 ? 'paid' : 'idle')
        set.cameraPan.rotation.set(0, 0, 0)
        set.cameraHead.rotation.set(0, 0, 0)
        if (i === 8) set.aim(2, 1.5, 6)
        if (i === 5) set.record({ date: '12月 24日　14:08', plate: '12-34' })
        scene.fog.density = i === 0 ? 0.005 : 0.011
        cam.position.fromArray(p)
        cam.fov = f
        cam.near = r > 20 ? 0.45 : r > 8 ? 0.12 : 0.012
        cam.updateProjectionMatrix()
        cam.lookAt(...q)
        sun.target.position.fromArray(q)
        sun.position.copy(sun.target.position).add(new T.Vector3(23, 48, -26))
        Object.assign(sun.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 0.15, far: 124 })
        sun.shadow.camera.updateProjectionMatrix()
        sun.shadow.normalBias = Math.min(0.024, (0.61 * r) / 1536)
        renderer.render(scene, cam)
        return renderer.domElement.toDataURL('image/jpeg', 0.965)
      }
    })
    const selected = process.argv.length > 2 ? process.argv.slice(2).map(Number) : [0, 1, 2, 3, 4, 5]
    for (const i of selected) {
      const img = await page.evaluate(([s, i]) => window.view(s, i), [shots[i], i])
      fs.writeFileSync(tmp + '/' + i + '.jpg', Buffer.from(img.split(',')[1], 'base64'))
      console.log(i, shots[i][0])
    }
  } finally {
    await browser.close()
  }
  if (process.argv.length === 2) {
    require('node:child_process').execFileSync('python3', [
      '-B',
      '-c',
      `
from PIL import Image, ImageDraw, ImageFont
import sys
out=Image.new("RGB",(1624,1634),"#102639")
d=ImageDraw.Draw(out)
font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",21)
for i,title in enumerate(sys.argv[1:]):
    x,y=8+808*(i%2),542*(i//2)
    d.text((x+4,y+2),f"0{i+1}",font=font,fill="#ffbf37")
    d.text((x+50,y+2),title,font=font,fill="#f6f7ef")
    with Image.open(f".tmp/{i}.jpg") as im: out.paste(im,(x,y+36))
out.save("out/overview.jpg",quality=95,subsampling=0)
`,
      ...shots.slice(0, 6).map((s) => s[0]),
    ])
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
