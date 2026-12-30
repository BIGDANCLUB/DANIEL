import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { daylight, finish, contact } from '../highway3d/studio.mjs'

const rows = [
  [
    'room',
    '01   放送コーナー',
    'Stand   /   Mic   /   OnAir',
    590,
    [[0.272, 1.47, 3.38], [0, 1.123, -0.32], 34.18, 2.8],
    [[-0.67, 1.48, 1.41], [0.025, 1.007, 0.239], 35, 1],
  ],
  [
    'speaker',
    '02   屋外スピーカー',
    'Horn',
    480,
    [[0.235, 0.115, 0.94], [0, -0.003, 0.215], 32, 0.45],
    [[-0.655, 0.19, 0.578], [0, -0.008, 0.189], 32, 0.45],
  ],
  [
    'donuts',
    '03   ドーナツの箱',
    'Box',
    520,
    [[-0.194, 0.335, 0.497], [0, 0.102, -0.012], 39, 0.4],
    [[0.154, 0.586, 0.133], [0, 0.089, -0.069], 52.5, 0.4],
  ],
  [
    'donuts',
    '04   チョコドーナツ',
    'Bitten   /   Dropped',
    470,
    [[-0.04, 0.176, 0.078], [0, 0.001, 0], 32, 0.12],
    [[0.081, 0.076, -0.14], [0, 0, 0], 34, 0.12],
  ],
  [
    'tag',
    '05   値札',
    'Tag',
    530,
    [[-0.006, -0.056, 0.28], [0, -0.058, 0], 28, 0.16],
    [[0.178, -0.118, 0.183], [0, -0.058, 0], 30, 0.16],
  ],
  [
    'houses',
    '06   道向かいの家',
    'Win1–4   /   Sit1–4',
    590,
    [[-1.21, 2.55, 13.7], [0, 3.36, 0], 34.6, 7],
    [[3.27, 2.81, 9.6], [0.41, 4.35, 0], 37.6, 6],
  ],
  [
    'ticket',
    '07   青い紙',
    'Ticket',
    500,
    [[0, 0, 0.509], [0, 0, 0], 28, 0.26],
    [[-0.304, 0.198, 0.385], [0, 0, 0], 30, 0.26],
  ],
]
// Exercise the pivots in the loaded three.js hierarchy, including each open sight line.
function check(root, key) {
  const part = (name) => root.getObjectByName(name)
  const at = (name) => part(name).getWorldPosition(new T.Vector3())
  const expect = (ok, label) => {
    if (!ok) throw new Error(key + ' / ' + label)
  }
  const close = (p, q) => Math.abs(p - q) < 0.0001
  const size = (obj) => new T.Box3().setFromObject(obj, true).getSize(new T.Vector3())
  root.updateMatrixWorld(true)
  if (key === 'room') {
    const p = at('MicTip'),
      s = at('Stand')
    expect(close(p.y, 1.28) && close(p.z, -0.06) && s.z < p.z && s.y === 0, 'mouth')
    expect(close(new T.Box3().setFromObject(part('Desk'), true).min.z - p.z, 0.12), 'reach')
    expect(part('OnAir').material.emissiveIntensity > 0, 'lamp')
  }
  if (key === 'speaker') expect(close(size(part('Horn')).x, 0.32), 'bell')
  if (key === 'donuts') {
    for (const m of ['Bitten', 'Dropped']) expect(close(size(part(m)).x, 0.085), m)
  }
  if (key === 'tag')
    expect(
      close(size(part('Tag')).x, 0.05) && close(new T.Box3().setFromObject(part('Tag'), true).max.y, 0),
      'knot',
    )
  if (key === 'ticket')
    expect(close(size(part('Ticket')).x, 0.148) && close(size(part('Ticket')).y, 0.21), 'A5')
  if (key === 'houses') {
    expect(Math.abs(size(root).x - 10) < 0.001, 'roof')
    for (let j = 1; j <= 4; j++) {
      const win = part('Win' + j),
        hip = at('Sit' + j)
      const x = win.position.x
      const hits = (dx) =>
        new T.Raycaster(
          hip.clone().add(new T.Vector3(dx, 0.55, 0)),
          new T.Vector3(0, 0, 1),
          0,
          1.5,
        ).intersectObject(root, true)
      expect(
        hits(0).some((h) => h.object.material.name === 'Sliding glass'),
        'closed ' + j,
      )
      win.position.x = x + 0.79
      root.updateMatrixWorld(true)
      for (const dx of [-0.21, 0, 0.21]) expect(hits(dx).length === 0, 'open ' + j)
      win.position.x = x
      root.updateMatrixWorld(true)
    }
  }
}
export async function sheet(subset) {
  const list = rows.filter(([key]) => !subset.length || subset.includes(key))
  const width = 840,
    gap = 14,
    margin = 32
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera()
  const light = await daylight(scene, renderer, 2048),
    sky = scene.background
  scene.environmentIntensity = 0.76
  scene.fog = new T.FogExp2(0xd8e2ef, 0.009)
  const bounce = new T.PointLight(0xfff4e6, 0, 2.4)
  scene.add(bounce)
  const cv = document.createElement('canvas'),
    ctx = cv.getContext('2d')
  cv.width = width * 2 + 2 * margin + gap
  cv.height = list.reduce((h, row) => h + row[3] + 72, 96) + margin
  ctx.fillStyle = '#f5f3ed'
  ctx.fillRect(0, 0, cv.width, cv.height)
  ctx.fillStyle = '#244a49'
  ctx.fillRect(0, 0, cv.width, 96)
  ctx.fillStyle = '#fff5d8'
  ctx.font = 'bold 38px "Noto Sans CJK JP"'
  ctx.fillText('DM-020     園内放送', margin, 62)
  ctx.textAlign = 'right'
  ctx.font = '23px sans-serif'
  ctx.fillText('GLB     /     +Y UP     /     METRES', cv.width - margin, 60)
  let y = 96
  for (const [key, title, nodes, h, ...views] of list) {
    const set = new T.Group()
    scene.add(set)
    const root = finish((await new GLTFLoader().loadAsync('./hoso3d/out/' + key + '.glb')).scene)
    set.add(root)
    check(root, key)
    const part = (name) => root.getObjectByName(name)
    const ground = (z, rotation, color) => {
      const m = new T.Mesh(
        new T.PlaneGeometry(100, 100),
        new T.MeshStandardMaterial({ color, roughness: 0.95 }),
      )
      m.rotation.x = rotation
      m.position.set(0, rotation ? z : 0, rotation ? 0 : z)
      m.receiveShadow = true
      set.add(m)
    }
    scene.background = new T.Color(0xc6d3d6)
    if (key === 'speaker') ground(-0.0001, 0, 0xf4d5a9)
    if (key === 'tag' || key === 'ticket') ground(key === 'tag' ? -0.018 : -0.045, 0, 0x789592)
    if (key === 'houses') {
      ground(-0.001, -Math.PI / 2, 0xa6a39c)
      scene.background = sky
    }
    if (key === 'donuts') {
      const single = nodes.includes('Bitten')
      part('Box').visible = !single
      part('Dropped').visible = false
      part('Bitten').visible = single
      for (const p of ['Bitten', 'Dropped']) part(p).position.set(0, 0, 0)
      const floor = single ? -0.01435 : 0
      ground(floor, -Math.PI / 2, 0xedd8b9)
      contact(set, 0, 0, single ? 0.098 : 0.446, single ? 0.088 : 0.315, floor + 0.00004, 0.44)
    }
    renderer.setSize(width, h, false)
    ctx.fillStyle = '#204645'
    ctx.textAlign = 'left'
    ctx.font = 'bold 26px "Noto Sans CJK JP"'
    ctx.fillText(title, margin, y + 48)
    ctx.fillStyle = '#546f6f'
    ctx.textAlign = 'right'
    ctx.font = '23px sans-serif'
    ctx.fillText(nodes, cv.width - margin, y + 48)
    y += 72
    for (const [i, [eye, at, fov, radius]] of views.entries()) {
      camera.aspect = width / h
      camera.near = radius * 0.015
      camera.far = 200
      camera.position.fromArray(eye)
      camera.lookAt(...at)
      camera.fov = fov
      camera.updateProjectionMatrix()
      light.focus(at, radius)
      light.sun.shadow.bias = -0.000021 * Math.min(1, radius)
      light.sun.position.fromArray(at).addScaledVector(new T.Vector3(-0.625, 1.28, -0.67), 51)
      light.sun.intensity = 3.1
      bounce.position.copy(camera.position)
      bounce.position.y += 0.17
      bounce.intensity =
        key === 'room' ? (i ? 0.59 : 1.78) : ({ tag: 0.29, ticket: 0.58, speaker: 0.62 }[key] ?? 0)
      if (key === 'room' && !i) bounce.position.set(0.34, 1.97, 0.875)
      if (key === 'houses' && i) for (let j = 1; j <= 4; j++) part('Win' + j).position.x += 0.79
      if (key === 'donuts' && nodes.includes('Bitten')) {
        part('Bitten').visible = !i
        part('Dropped').visible = !!i
      }
      renderer.render(scene, camera)
      ctx.drawImage(renderer.domElement, margin + (width + gap) * i, y)
    }
    scene.remove(set)
    y += h
  }
  return cv.toDataURL('image/jpeg', 0.95)
}
