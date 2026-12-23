import * as T from 'three'
import { createSet } from '/exit3d/stage.mjs'
import { daylight } from '/highway3d/studio.mjs'
import { rightMirror } from '/exit3d/mirror.mjs'
import { cast } from './action.mjs'
import { shot } from './camera.mjs'
import { slant } from '/cpp_avatar/v6/angle/angle.mjs'

const json = (path) => fetch(new URL(path, import.meta.url)).then((r) => r.json())
async function art(name) {
  const im = new Image()
  im.src = new URL('.work/art/' + name + '.png', import.meta.url)
  await im.decode()
  return im
}
const V = (p) => new T.Vector3(...p)
export async function build(w, fps) {
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const h = (w * 16) / 9,
    H = h - Math.round((458 * w) / 1080)
  r.setSize(w, H, false)
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera()
  const [q, light, shots, cards, lines, tracks] = await Promise.all([
    createSet({ mobs: true }),
    daylight(scene, r, w === 1080 ? 1792 : w === 540 ? 1024 : 672),
    json('shots.json'),
    json('captions.json'),
    json('timing.json'),
    json('.work/mouth.json'),
  ])
  const act = cast(q, lines, tracks),
    sedan = rightMirror(q.cars.mob1)
  const [header, ...subs] = await Promise.all(['title', ...cards.map((c) => c.art)].map(art))
  const fill = new T.PointLight(0xffefdd, 0, 2.61)
  scene.add(q.root, fill)
  scene.fog = new T.FogExp2(0xcddfe9, 0.00395)
  r.toneMappingExposure = 1.087
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.scale(w / 1080, w / 1080)
  ctx.imageSmoothingQuality = 'high'
  const glass = new Map()
  for (const [id, car] of Object.entries(q.cars)) {
    car.traverse((o) => {
      const m = o.material
      if (m?.transparent && ['Glass', 'Windshield', 'Window'].includes(m.name)) glass.set(m, [id, m.opacity])
    })
  }
  // Bloom stays on the actual headlight sprites, including in the reflection.
  for (const id of 'ABCDEFG')
    q.cars[id].traverse((o) => {
      if (o.isSprite && o.position.z > 1.8) o.scale.multiplyScalar(id === 'A' ? 1.66 : 1.25)
    })
  const faces = Object.entries(q.people)
  for (const [id, p] of faces) {
    if (!p.source.endsWith('.vrm') || p.group.getObjectByName('StandIn')) throw Error(id)
    p.actor.traverse((o) => {
      if (o.isMesh) o.castShadow = false
    })
  }
  const frustum = new T.Frustum(),
    sphere = new T.Sphere()
  function render(c, s, u, glare) {
    const view = shot(q, s, c.name, u)
    const { eye, at, fov, local, above, radius, dial, mirror, feed, inner } = view
    const world = (p) => (local ? q.cars[local].localToWorld(V(p)) : V(p))
    const target = world(at)
    cam.position.copy(world(eye))
    cam.up.set(0, above ? 0 : 1, above ? 1 : 0)
    if (dial) cam.up.set(0, 1, 0).transformDirection(q.watch.face.matrixWorld)
    cam.lookAt(target)
    Object.assign(cam, {
      fov,
      aspect: w / H,
      near: above ? 0.6 : dial ? 0.001 : inner ? 0.012 : feed ? 0.06 : 0.126,
      far: dial ? 12 : inner && !mirror ? 180 : 474,
    })
    cam.updateProjectionMatrix()
    cam.updateMatrixWorld()
    q.selectLOD(cam.position, { above })
    frustum.setFromProjectionMatrix(
      new T.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse),
    )
    for (const [id, p] of faces) {
      const car = q.cars[id]
      const d = car.position.distanceTo(cam.position)
      sphere.set(car.localToWorld(V([-0.3, 1.16, 0.15])), 1.15)
      p.group.visible =
        !above &&
        ((id === local && inner && !mirror) ||
          (dial && id === 'van') ||
          (d < 20 &&
            ((mirror && id !== local) || (!feed && frustum.intersectsSphere(sphere) && cam.position.y < 8))))
      if (feed && id === local) p.group.visible = false
    }
    // 水無瀬の顔：正面と真横は①、斜めはかわいい顔（見る角度で決まる）
    q.people.kei.group.updateMatrixWorld(true)
    window.slantLog = slant(q.people.kei.actor, q.people.kei.bone('head'), cam)
    const focus = target.clone()
    if (mirror || feed) focus.z = s[local].z
    light.focus(focus.toArray(), radius ?? (inner ? 4.3 : 21))
    light.sun.position.copy(focus).addScaledVector(V([-0.487, 1.241, -0.719]), 49)
    fill.intensity = (view.fill ?? 0) + glare * 0.42
    fill.position.copy(cam.position)
    fill.position.y += dial ? 0.05 : 0.146
    for (const [m, [id, opacity]] of glass)
      m.opacity = id === local && (feed || inner) ? (feed ? 0.054 : 0.097) : opacity
    if (mirror === 'sedan') sedan.reflect(r, scene)
    else if (mirror) q.mirrors.reflect(r, scene, local, [mirror])
    r.render(scene, cam)
    sedan.reset()
    q.mirrors.reset()
    if (r.getContext().isContextLost()) throw Error('WebGL context lost')
  }
  function frame(i) {
    const t = i / fps
    const c = shots.find((e) => t >= e.start && t < e.end)
    const u = (t - c.start) / (c.end - c.start)
    const sec = c.src[0] + (c.src[1] - c.src[0]) * u
    const { s, open, glare } = act(c, t, u, sec)
    render(c, s, u, glare)
    ctx.drawImage(r.domElement, 0, 458, 1080, 1462)
    ctx.drawImage(header, 0, 0)
    const active = []
    for (const [j, card] of cards.entries())
      if (t >= card.start && t < card.end) {
        const im = subs[j],
          x = Math.round((1080 - im.width) / 2)
        let y = 1448
        if (card.art === 'result') {
          ctx.fillStyle = 'black'
          ctx.fillRect(0, 0, 1080, 450)
          y = Math.round((450 - im.height) / 2)
        } else if (card.art.startsWith('note')) y = card.n === '21' ? 549 : 1634
        ctx.drawImage(im, x, y)
        active.push([card.art, x, y])
      }
    const weights = faces.map(([id, p]) =>
      ['aa', 'ee', 'ih', 'oh', 'ou'].reduce((a, k) => a + p.vrm.expressionManager.getValue(k), 0),
    )
    if (weights.some((v, j) => Math.abs(v - (open[faces[j][0]] || 0)) > 0.002)) throw Error('mouth ' + i)
    return [
      canvas.toDataURL('image/jpeg', 0.968).split(',')[1],
      { i, cut: c.name, active, weights: weights.map((v) => +v.toFixed(3)) },
    ]
  }
  return frame
}
