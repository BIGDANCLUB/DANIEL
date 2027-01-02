import { compare, facePose } from './compare.mjs'
import * as T from 'three'
import { person } from '../../lot3d/cast.mjs'
import { applyLook } from './look.mjs'
const file = '../cpp_avatar/sorikomi/out/sorikomi_v1.vrm'
const rad = Math.PI / 180
export async function review([mode = 'review']) {
  const scene = new T.Scene(),
    r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const sun = new T.DirectionalLight(0xfff1e4, 2.25)
  sun.position.set(0.71, 1.1, -0.71)
  scene.add(sun, new T.HemisphereLight(0xfffafa, 0xe3dfe5, 2.3))
  scene.background = new T.Color(0xffffff)
  if (mode === 'drive') return (await import('./drive-review.mjs')).driving(scene, r, sun)
  const p = await person(file)
  scene.add(p.r)
  if (mode !== 'plain' && mode !== 'rawfear') applyLook(p.r, { sun })
  function stand(angle = -0.444, face = {}) {
    p.place(0, 0, 0, 0)
    p.head(angle, 0, 0)
    p.both((sd, s) => {
      p.b(sd + 'UpperArm').rotation.z = -s * 1.508
      p.b(sd + 'LowerArm').rotation.y = -s * 0.09
      p.b(sd + 'Hand').rotation.x = s * 0.53
      p.b(sd + 'Foot').rotation.y = s * 0.22
      for (const finger of ['Index', 'Middle', 'Ring', 'Little'])
        for (const segment of ['Proximal', 'Intermediate', 'Distal'])
          p.b(sd + finger + segment).rotation.z = -s * 0.21
    })
    p.face({ ...face }, { amp: 0, w: face }, 1)
    p.r.updateMatrixWorld(true)
  }
  function render(w, h, y, size, yaw = 0, pitch = 0, z = 0, x = 0, distance = 3) {
    r.setSize(w, h)
    const cam = new T.OrthographicCamera(
      (-size * w) / h / 2,
      (size * w) / h / 2,
      size / 2,
      -size / 2,
      0.01,
      40,
    )
    const a = new T.Vector3(x, y, z)
    cam.position.setFromSphericalCoords(distance, Math.PI / 2 - pitch * rad, -yaw * rad).add(a)
    cam.lookAt(a)
    r.render(scene, cam)
    return r.domElement
  }
  if (mode === 'pairs' || mode === 'gap') return compare(render, stand, mode === 'pairs')
  if (mode === 'test') return (await import('./motion.mjs')).motion(p)
  if (mode === 'fear' || mode === 'rawfear') {
    stand(-.06, {pale: 1, oh: .45})
    await window.save(mode + '.jpg',render(760,850,1.655,.292,0,0,.035).toDataURL('image/jpeg',.97))
    await window.save(mode + 'side.jpg',render(590,680,1.655,.292,55,0,.022).toDataURL('image/jpeg',.96))
    await window.save(mode + 'small.jpg',render(142,168,1.65,.32,12,0,.035).toDataURL('image/jpeg',.96))
    return
  }
  if (mode === 'expression') return (await import('./sheets.mjs')).expressions(p, stand, render, scene)
  if (mode === 'turn' || mode === 'framing')
    return (await import('./turn.mjs')).turn(scene, stand, render, mode === 'framing')
  if (mode === 'thumb') {
    stand(-0.16, { smug: 0.78 })
    scene.background = new T.Color(0xe4ebf1)
    return window.save('thumb.png', render(480, 480, 1.632, 0.353, 22, 0, 0.03).toDataURL())
  }
  if (mode === 'plain') {
    stand(-0.17, { smug: 1 })
    return window.save(
      'plain.jpg',
      render(740, 900, 1.61, 0.395, 31, 0, 0.019).toDataURL('image/jpeg', 0.96),
    )
  }
  if (mode === 'overlay' || mode === 'review') {
    await compare(render, stand, false)
    for (const type of ['face', 'body']) await overlay(render, stand, type, [0, 45, 90, 180])
    if (mode === 'overlay') return
  }
  if (mode === 'sheets' || mode === 'review') {
    const q = await import('./sheets.mjs')
    await q.hands(p, stand, render, scene)
    await q.standing(p, stand, render, scene)
    await q.cast(scene, sun, p, stand, render)
    await q.expressions(p, stand, render, scene)
    return
  }
  throw Error(mode)
}

async function overlay(render, stand, type, angles) {
  const face = type === 'face',
    w = face ? 422 : 338,
    h = face ? 520 : 606
  const sheet = document.createElement('canvas')
  sheet.width = 3 * w
  sheet.height = h * angles.length
  const c = sheet.getContext('2d')
  for (const [i, a] of angles.entries()) {
    const img = new Image()
    img.src = '/art/sorikomi3d/spin/' + type + '/' + String(a).padStart(3, '0') + '.png'
    await img.decode()
    const z = facePose(stand, a)
    const m = render(
      w * 2,
      h * 2,
      face ? 1.634 : 0.89,
      face ? 0.362 : 1.967,
      a,
      0,
      face ? z : 0,
    )
    for (let j = 0; j < 3; j++) {
      const x = j * w,
        y = i * h
      if (j < 2) {
        const dh = face ? h * 1.46 : h,
          dw = (dh * 1080) / 1920
        c.save()
        c.beginPath()
        c.rect(x, y, w, h)
        c.clip()
        c.drawImage(img, x + (w - dw) / 2, y - (face ? 85 : 0), dw, dh)
        c.restore()
      }
      c.globalAlpha = j === 1 ? 0.5 : 1
      if (j > 0) c.drawImage(m, x, y, w, h)
      c.globalAlpha = 1
    }
  }
  await window.save('overlay_' + type + '.jpg', sheet.toDataURL('image/jpeg', 0.955))
}
