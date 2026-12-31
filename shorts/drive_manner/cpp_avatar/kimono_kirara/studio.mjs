const { sin, cos } = Math
import * as T from 'three'
import { kimonoKirara } from './kimono.mjs'
import { illuminate } from '../v4/light.mjs'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { wagonRig } from '../../wagon3d/rig.mjs'
export let k
let wagon, rig
const scene = new T.Scene(),
  r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
const sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, hemi)
export async function start() {
  k = await kimonoKirara()
  scene.add(k.actor)
}
const faces = [
  { happy: 1, lookDown: 0.45 },
  { angry: 0.86, rant: 0.33, aa: 0.48 },
  { surprised: 1, oh: 0.4 },
  { sad: 0.93, angry: 0.22, lookRight: 0.7 },
]
const shots = [
  ['stand', 0],
  ['stand', 42],
  ['stand', 90],
  ['stand', 180],
  ['stand', 5],
  ['stand', -14],
  ['stand', 0],
  ['fold', 8],
  ['hips', -13],
  ['fold', -12],
  ['selfie', 22],
  ['point', 14],
  ['raise', 0],
  ['walk', -55],
  ['drive', 56],
  ['lean', -82],
  ['drive', 0],
  ['lean', 0],
  ['stand', 0],
  ['stand', 168],
  ['drive', -15],
  ['T', 0],
  ['drive', 90],
  ['stand', 5],
  ['drive', 45],
  ['stand', 135],
]
export async function draw(i, scale) {
  const [key, yaw] = shots[i],
    sit = ['drive', 'lean'].includes(key),
    car = i === 16 || i === 17,
    close = i >= 4 && i <= 7
  const w = (close ? 640 : i >= 8 ? 720 : 560) * scale,
    h = (close ? 640 : i >= 8 ? 910 : 1100) * scale
  r.setSize(w, h)
  if (car && !wagon) {
    wagon = (
      await new GLTFLoader().loadAsync(
        new URL('../../pickup3d/out/wagon_empty.glb', import.meta.url).href,
      )
    ).scene
    rig = wagonRig(wagon)
    scene.add(wagon)
  }
  if (wagon) wagon.visible = car
  if (car) rig.car.add(k.actor)
  else scene.add(k.actor)
  illuminate(sun, hemi, 'day')
  scene.background = new T.Color(0xf1eef2)
  const face = close
    ? faces[i - 4]
    : [
        { happy: 0.8 },
        faces[3],
        { happy: 0.86, lookRight: 0.42 },
        { angry: 0.89, aa: 0.6 },
        { rant: 1 },
        { happy: 0.6 },
        { angry: 0.55 },
        { angry: 1, aa: 0.24 },
        { happy: 0.65 },
        { rant: 0.78, angry: 0.26 },
      ][i - 8] || { happy: 0.24 }
  if (i === 13) k.walk(0.885, 0, 2.04, 0.82, face)
  else k.pose(key, face)
  let span = close ? 0.549 : sit ? 1.47 : key === 'T' ? 2.1 : key === 'raise' ? 1.94 : 1.8
  let x = sit ? -0.361 : 0,
    y = close ? 1.441 : sit ? 0.94 : key === 'raise' ? 0.9 : 0.84,
    z = sit ? 0.34 : 0
  if (i === 18 || i === 19) {
    span = 0.61
    y = 1.072
  }
  if (i === 20) {
    span = 0.95
    y = 0.63
    z = 0.45
  }
  if (i === 23) {
    span = 0.42
    y = 0.165
    z = 0.07
  }
  if (i === 24) {
    span = 0.757
    y = 0.502
    z = 0.56
  }
  const width = (span * w) / h
  let cam = new T.OrthographicCamera(-width / 2, width / 2, span / 2, -span / 2, 0.01, 20)
  const a = (yaw * Math.PI) / 180
  cam.position.set(x + 4 * sin(a), y + (i === 23 ? 1.9 : 0.19), z + 4 * cos(a))
  cam.lookAt(x, y, z)
  if (car) {
    cam = new T.PerspectiveCamera(59, w / h, 0.025, 10)
    cam.position.set(i === 17 ? 0.22 : 0.405, 1.25, i === 17 ? 0.722 : 0.685)
    cam.lookAt(-0.36, 1.113, 0.237)
  }
  r.render(scene, cam)
  return r.domElement.toDataURL('image/jpeg', 0.97)
}
