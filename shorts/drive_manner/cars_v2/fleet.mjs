import * as T from 'three'
import { daylight, finish, loadModel } from '../highway3d/studio.mjs'
import { applyCarLook } from './paint.mjs'
import { loadCar, chassisShadow } from './load.mjs'

const sources = {
  wagon: 'wagon3d/out/galmom_wagon',
  wagon_empty: 'pickup3d/out/wagon_empty',
  sedan: 'merge3d/out/luxury_sedan',
  kei_mint: 'cars3d/out/kei_mint',
  kei_yellow: 'cars3d/out/kei_yellow',
}
function angles(name) {
  const k = name.startsWith('kei'),
    s = name === 'sedan'
  const r = s ? 1.04 : k ? 0.755 : 0.84,
    mid = s ? 0.74 : k ? 0.84 : 0.92
  const face = s ? 2.65 : k ? 1.67 : 1.88
  return [
    [-4.9 * r, mid + 0.94 * r, 6.3 * r, 0, mid - 0.08, 0.32 * r, 25],
    [-9.2 * r, mid + 0.22, s ? 0.11 : 0, 0, mid, s ? 0.11 : 0, s ? 22 : 21],
    [5.4 * r, mid + 1.1 * r, -6.4 * r, 0, mid - 0.06, -0.21 * r, 24],
    [
      s ? 0.7 : 0.5,
      s ? 0.826 : 0.92,
      face + (s ? 2.6 : k ? 2.05 : 2.24),
      0.04,
      s ? 0.52 : 0.61,
      face - 0.08,
      27,
    ],
  ]
}

export async function run(name, mode, w) {
  if (mode === 'test') return (await import('./test_rig.mjs')).verify(name, sources[name])
  const root = await loadCar(name)
  const s = name === 'sedan',
    k = name.startsWith('kei')
  let views = angles(name)
  const h = Math.round(w * 0.628)
  const R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  R.setSize(w, h, false)
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera(30, w / h, 0.02, 400),
    light = await daylight(scene, R, 2048)
  const fl = new T.Mesh(
    new T.PlaneGeometry(60, 60),
    new T.MeshStandardMaterial({ color: 0x6d7072, roughness: 0.95 }),
  )
  fl.rotation.x = -Math.PI / 2
  fl.receiveShadow = true
  scene.add(fl)
  light.focus([0, 0.6, 0], 5)
  function draw(view) {
    cam.position.fromArray(view)
    cam.lookAt(...view.slice(3, 6))
    cam.fov = view[6]
    cam.updateProjectionMatrix()
    R.render(scene, cam)
    return R.domElement
  }
  scene.add(root)
  if (mode === 'details') {
    const [x, y, z] = root.getObjectByName('Car').userData.wheels.centers.FL
    const d = s ? 2.62 : k ? 1.62 : 1.86
    views = [
      [1.06, s ? 0.74 : 0.92, d + 1.18, 0.51, s ? 0.64 : 0.77, d - 0.07, 29],
      [x + 1.27, y + 0.22, z + 0.45, x, y, z, 36],
      [
        1.22,
        1.05,
        s ? -3.82 : k ? -3 : -3.3,
        0.41,
        s ? 0.727 : k ? 0.78 : 1,
        s ? -2.4 : k ? -1.63 : -1.85,
        35,
      ],
      [s ? 3.3 : 2.96, 1.24, -1.87, x, s ? 0.81 : 0.9, s ? -1.3 : -0.72, 34],
    ]
  }
  if (mode !== 'review' && mode !== 'look') {
    for (const [j, v] of views.entries())
      await window.save(name + mode + j, draw(v).toDataURL('image/jpeg', 0.966))
    return
  }
  const old = finish((await loadModel('../' + sources[name] + '.glb')).scene)
  chassisShadow(old)
  const cv = document.createElement('canvas')
  cv.width = w * 2 + 4
  cv.height = (h + 4) * 4 - 4
  const ctx = cv.getContext('2d')
  ctx.fillStyle = '#f7f8f9'
  ctx.fillRect(0, 0, cv.width, cv.height)
  function column(i, label) {
    for (const [j, v] of views.entries()) {
      const x = (w + 4) * i,
        y = (h + 4) * j
      ctx.drawImage(draw(v), x, y)
      ctx.fillStyle = '#111a28de'
      ctx.font = 'bold 18px sans-serif'
      ctx.fillRect(x + 15, y + 15, ctx.measureText(label).width + 26, 33)
      ctx.fillStyle = 'white'
      ctx.fillText(label, x + 28, y + 38)
    }
  }
  column(1, 'v2  +  paint')
  scene.remove(root)
  scene.add(old)
  if (mode === 'review') {
    column(0, 'v1')
    await window.save(name, cv.toDataURL('image/jpeg', 0.96))
  }
  await applyCarLook(old)
  column(0, 'v1  +  paint')
  await window.save(name + '-look', cv.toDataURL('image/jpeg', 0.96))
}
