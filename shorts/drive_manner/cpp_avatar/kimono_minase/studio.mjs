import * as T from 'three'
import { daylight } from '../../highway3d/studio.mjs'
import { kimonoMinase, poses } from './kimono.mjs'
const r = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true })
const scene = new T.Scene()
export let person
export async function start(name) {
  person = await kimonoMinase()
  scene.add(person.actor)
  const { focus } = await daylight(scene, r, 1024)
  focus([0, 0.9, 0], 1.4)
  scene.background = null
  const em = person.vrm.expressionManager
  for (const [key, ch] of Object.entries(em.expressionMap)) {
    em.resetValues()
    em.setValue(key, 1)
    em.update()
    if (!ch.binds.some((b) => b.primitives?.some((m) => m.morphTargetInfluences[b.index] > 0.001)))
      throw Error(key)
  }
}

export function draw(i, scale = 1) {
  const close = (i >= 4 && i <= 7) || i >= 16
  const angle =
    [
      0, 39, 90, 180, 0, 16, -9, -17, 0, 10, 56, 60, 30, -12, 0, -39, 0, 120, -132, 42, 10, 75, 0,
      165,
    ][i] ?? 0
  const key =
    poses[i - 8] ||
    { 15: 'walk', 19: 'fold', 20: 'cover', 21: 'cover', 22: 'fold', 23: 'fold' }[i] ||
    'stand'
  const disappointed = { angry: 0.28, blink: 0.51, sad: 0.23, press: 0.48 }
  const face =
    {
      5: { happy: 1 },
      6: disappointed,
      7: { surprised: 1, aa: 0.6 },
      9: { smile: 0.58 },
      11: { blink: 1 },
      12: { angry: 0.35, aa: 0.35 },
      13: { surprised: 0.92 },
      14: { happy: 0.7 },
      15: { happy: 0.28 },
    }[i] || {}
  person.bag(false)
  person.pose(key, face)
  if (i === 15 || i === 24) person.bag()
  const span = i === 24 ? 0.46 : i >= 19 ? 0.72 : i >= 16 ? 0.47 : close ? 0.357 : 1.795
  const w = close ? 780 : i === 14 ? 930 : i === 12 ? 820 : 540,
    h = close ? w : 1000
  const y =
    i === 24 ? 0.756 : i >= 19 ? (i >= 22 ? 1.03 : 1.27) : i >= 16 ? 1.448 : close ? 1.507 : 0.834
  const z = i === 24 ? 0.08 : i >= 19 ? 0.1 : i >= 16 ? -0.038 : 0
  const a = (angle * Math.PI) / 180,
    d = (span * w) / h
  const cam = new T.OrthographicCamera(-d / 2, d / 2, span / 2, -span / 2, 0.02, 15)
  cam.position.set(
    4 * Math.sin(a) + (i === 24 ? -0.25 : 0),
    y + (close ? 0 : 0.14),
    z + 4 * Math.cos(a),
  )
  cam.lookAt(i === 24 ? -0.25 : 0, y, z)
  r.setSize(w * scale, h * scale)
  r.render(scene, cam)
  return r.domElement.toDataURL()
}
