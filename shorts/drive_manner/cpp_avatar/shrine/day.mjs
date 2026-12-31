import * as T from 'three'
import { daylight } from '../../highway3d/studio.mjs'
import { poses } from './player.mjs'
import { miko } from './miko.mjs'

const r = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true })
const scene = new T.Scene()
export let person
export async function start(name) {
  person = await miko(name.slice(0, -3))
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
export const widths = [450, 450, 450, 450, 710, 710, 710, 654, 864, 520, 636, 520, 724]
export function draw(i, scale = 1) {
  const close = (i >= 4 && i <= 6) || (i >= 13 && i <= 16) || i === 21
  const angle =
    [0, 40, 90, 180, 0, 17, -12, 7, -4, 0, 39, 49, 36, 90, 138, 0, -75, 75, 75, 75, 75, 0][i] ?? 75
  const key = poses[i - 7] || 'stand'
  const face =
    {
      5: { happy: 1 },
      6: { angry: 1, aa: 0.52 },
      7: { happy: 0.55 },
      8: { angry: 0.7 },
      9: { angry: 0.8 },
      10: { angry: 1, aa: 0.44 },
    }[i] || {}
  person.pose(key, face)
  if (i === 21) person.pose('stand', { blink: 1 })
  if (i >= 17 && i <= 20) person.blend('stand', 'seiza', (i - 16) / 5)
  const span = close ? (i >= 13 ? 0.415 : 0.317) : i === 7 ? 2.04 : i === 12 ? 1.25 : 1.795
  const w = widths[i] || 860,
    h = close ? w : 920
  const y = close ? (i >= 13 ? 1.477 : 1.518) : i === 7 ? 0.964 : i === 12 ? 0.512 : 0.833
  const z = i === 12 ? 0.06 : i >= 13 ? -0.05 : 0
  const a = (angle * Math.PI) / 180,
    d = (span * w) / h
  const cam = new T.OrthographicCamera(-d / 2, d / 2, span / 2, -span / 2, 0.02, 15)
  cam.position.set(4 * Math.sin(a), y + (i === 12 ? 0.67 : close ? 0 : 0.14), z + 4 * Math.cos(a))
  cam.lookAt(0, y, z)
  r.setSize(w * scale, h * scale)
  r.render(scene, cam)
  return r.domElement.toDataURL()
}
