import * as T from 'three'
import { shrine, poses } from './player.mjs'
import { illuminate } from '../v4/light.mjs'

const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene(),
  sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, hemi)
illuminate(sun, hemi, 'day')
export let person
export async function start(name) {
  person = await shrine(name)
  scene.add(person.actor)
  const em = person.vrm.expressionManager
  for (const key of [
    'aa',
    'ih',
    'ou',
    'ee',
    'oh',
    'happy',
    'angry',
    'sad',
    'surprised',
    'relaxed',
    'blink',
  ]) {
    em.resetValues()
    em.setValue(key, 1)
    em.update()
    const ch = em.getExpression(key)
    if (
      !ch ||
      !ch.binds.some((b) => b.primitives?.some((m) => m.morphTargetInfluences[b.index] > 0.001))
    )
      throw Error(key)
  }
}
export function draw(i, scale = 1) {
  const key = poses[i - 6] || 'stand'
  const angle = [0, 40, 90, 180, 0, -13, 6, -7, 0, 41, -49, 39][i]
  const close = i === 4 || i === 5,
    sit = i === 11,
    priest = !!person.shaku
  const w = [480, 480, 480, 480, 610, 610, 600, 850, 540, 704, 540, 680][i]
  const h = close ? 610 : 920
  const span = close ? 0.366 : sit ? 1.35 : i === 6 ? 2.16 : i === 7 ? 2 : priest ? 2 : 1.87
  const width = (span * w) / h
  const focus = close
    ? 1.567
    : sit
      ? 0.586
      : i === 6
        ? 1.023
        : i === 7
          ? 0.93
          : priest
            ? 0.93
            : 0.862
  const face =
    i === 5
      ? { angry: 1, aa: 0.38 }
      : i === 9
        ? { angry: 0.8, aa: 0.54 }
        : i === 7
          ? { angry: 0.68 }
          : i === 6
            ? { happy: 0.48 }
            : {}
  person.pose(key, face, !close && i < 4 && priest)
  const camera = new T.OrthographicCamera(-width / 2, width / 2, span / 2, -span / 2, 0.01, 20)
  const yaw = (angle * Math.PI) / 180,
    z = sit ? 0.077 : 0
  camera.position.set(
    4 * Math.sin(yaw),
    focus + (sit ? 0.54 : close ? 0 : 0.18),
    z + 4 * Math.cos(yaw),
  )
  camera.lookAt(0, focus, z)
  r.setSize(w * scale, h * scale)
  r.render(scene, camera)
  return r.domElement.toDataURL()
}

export function audit(key, yaw) {
  person.pose(key)
  const camera = new T.OrthographicCamera(-0.98, 0.98, 1, -1, 0.01, 20)
  const a = (yaw * Math.PI) / 180
  camera.position.set(4 * Math.sin(a), 0.94, 4 * Math.cos(a))
  camera.lookAt(0, 0.94, 0)
  r.setSize(882, 900)
  r.render(scene, camera)
  return r.domElement.toDataURL()
}

export function portrait(i, scale) {
  const expressions = [
    {},
    { happy: 1 },
    { angry: 1, aa: 1 },
    ...['aa', 'ih', 'ou', 'ee', 'oh', 'angry', 'sad', 'surprised', 'relaxed', 'blink'].map((k) => ({
      [k]: 1,
    })),
    { angry: 1, aa: 0.38 },
    { angry: 1, ih: 0.65 },
    { angry: 1, blink: 1 },
    { happy: 1, blink: 1 },
    { happy: 1, aa: 0.8 },
    { sad: 1, oh: 0.6 },
    { blink: 0.5 },
    { lookLeft: 1 },
    { lookRight: 1 },
  ]
  const angle = i < 9 ? [0, 42, 90][i % 3] : 0
  const face = expressions[i < 9 ? Math.floor(i / 3) : i - 6]
  person.pose('stand', face)
  const yaw = (angle * Math.PI) / 180
  const z = -0.026 * Math.sin(yaw)
  const camera = new T.OrthographicCamera(-0.156, 0.156, 0.156, -0.156, 0.01, 20)
  camera.position.set(4 * Math.sin(yaw), 1.58, z + 4 * Math.cos(yaw))
  camera.lookAt(0, 1.58, z)
  r.setSize(820 * scale, 820 * scale)
  r.render(scene, camera)
  return r.domElement.toDataURL()
}
