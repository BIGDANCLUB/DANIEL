import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../../v4/light.mjs'
import { applyPose } from './faces.mjs'
import { sheet } from '../../v4/sheets.mjs'

const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene(),
  sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, sun.target, hemi)
const models = {}
const unit = 1.8 / 1224
const rad = Math.PI / 180
const poses = (await (await fetch(new URL('../out/poses.json', import.meta.url))).json()).poses
export async function open(key) {
  if (models[key]) return models[key].info
  const glb = key.startsWith('glb'),
    plain = key.startsWith('raw')
  const loader = new GLTFLoader()
  if (!glb && !plain) loader.register((p) => new VRMLoaderPlugin(p))
  const cast = {
    minase: '../../out/minase_v4.vrm',
    staff: '../../staff/out/staff_v2.vrm',
    police: '../../police/out/police_v2.vrm',
  }
  const file = cast[key] ?? '../out/kanamori_v' + key.at(-1) + (glb ? '.glb' : '.vrm')
  const asset = await loader.loadAsync(new URL(file, import.meta.url).href)
  const root = asset.scene,
    vrm = asset.userData.vrm
  if (!glb && !plain && !vrm) throw Error('No VRM returned for ' + key)
  const info = { key, meshes: 0, mtoon: [] }
  root.traverse((o) => {
    if (!o.isSkinnedMesh) return
    o.frustumCulled = false
    info.meshes++
    for (const m of [].concat(o.material)) {
      m.toneMapped = false
      if (m.isMToonMaterial)
        info.mtoon.push({
          name: m.name,
          toony: m.shadingToonyFactor,
          shift: m.shadingShiftFactor,
          outline: m.outlineWidthMode,
        })
    }
  })
  if (vrm)
    Object.assign(info, {
      bones: Object.keys(vrm.humanoid.humanBones).length,
      expressions: Object.keys(vrm.expressionManager.expressionMap),
      springs: vrm.springBoneManager?.joints.size ?? 0,
    })
  scene.add(root)
  root.visible = false
  models[key] = { root, vrm, info }
  return info
}
function pose(key, { face = {}, posture }) {
  const { root, vrm } = models[key]
  for (const m of Object.values(models)) m.root.visible = m.root === root
  root.position.set(0, 0, 0)
  root.rotation.set(0, 0, 0)
  const preset = poses[posture]
  if (vrm) {
    applyPose(vrm, preset, face)
  } else {
    root.traverse((o) => {
      if (!o.morphTargetDictionary) return
      for (const [k, i] of Object.entries(o.morphTargetDictionary))
        o.morphTargetInfluences[i] = face[k] ?? (k.startsWith('blink') ? (face.blink ?? 0) : 0)
    })
  }
  root.updateMatrixWorld(true)
}
// The portrait camera uses the same pixel-to-metre scale as src/rig.h.
function draw(key, opts = {}) {
  const {
    w = 720,
    h = 780,
    span = 246,
    x = 0,
    y = 116,
    z = 10,
    yaw = 0,
    pitch = 0,
    distance = 0,
    light = 'day',
    bg = 0xffffff,
  } = opts
  pose(key, opts)
  illuminate(sun, hemi, light)
  const half = 0.5 * span * unit,
    ar = w / h,
    d = distance ? distance * unit : 2
  const cam = distance
    ? new T.PerspectiveCamera((2 * Math.atan(half / d)) / rad, ar, 0.01, 30)
    : new T.OrthographicCamera(-half * ar, half * ar, half, -half, 0.01, 30)
  const dir = new T.Vector3(
    -Math.sin(yaw * rad) * Math.cos(pitch * rad),
    Math.sin(pitch * rad),
    Math.cos(yaw * rad) * Math.cos(pitch * rad),
  )
  const center = new T.Vector3(x, 1234 - y, z).multiplyScalar(unit)
  cam.position.copy(center).addScaledVector(dir, d)
  cam.lookAt(center)
  if (renderer.domElement.width !== w || renderer.domElement.height !== h) renderer.setSize(w, h, false)
  renderer.setClearColor(bg ?? 0, bg === null ? 0 : 1)
  renderer.render(scene, cam)
  if (renderer.getContext().isContextLost()) throw Error('WebGL context lost')
  return renderer.domElement
}
export async function thumbnail() {
  await open('glb2')
  return draw('glb2', { w: 512, h: 512, span: 257, y: 122, yaw: -11, bg: 0xeee7de }).toDataURL('image/png')
}
export function sketch(key) {
  const tests = [
    {},
    { yaw: -34 },
    { yaw: 36 },
    { yaw: -90 },
    { face: { happy: 1 } },
    { face: { angry: 1 } },
    { face: { sad: 0.81 } },
    { face: { sad: 1 } },
    { face: { surprised: 1 } },
    { face: { relaxed: 1 } },
    { face: { blink: 1 } },
    { face: { lookDown: 1, happy: 1 }, pitch: -9 },
    { face: { happy: 1 }, yaw: -60, light: 'cabin' },
    { face: { surprised: 1 }, yaw: -36 },
    { face: { sad: 1 }, yaw: 35 },
    { face: { aa: 1 }, yaw: -90 },
  ]
  const w = 542,
    h = 557
  const { place, jpg } = sheet(4 * w, 4 * h)
  for (const [i, test] of tests.entries()) {
    const opts = i < 4 ? { span: 220, y: 112, z: 2 } : { span: 131, y: 142, z: 56 }
    place(
      draw(key, { w: w * 1.5, h: Math.floor(h * 1.5), ...opts, ...test }),
      (i % 4) * w,
      Math.floor(i / 4) * h,
      w,
      h,
    )
  }
  return jpg()
}
export function stress(key) {
  const tests = [
    ...[0, 0.25, 0.5, 0.76, 1].map((blink) => ({ face: { surprised: 0.93, blink, lookLeft: 0.75 } })),
    ...[0, 0.25, 0.5, 0.76, 1].map((blink) => ({
      face: { happy: 1, blink, lookDown: 0.81 },
      yaw: -29,
      pitch: -7,
    })),
    ...[0, 0.25, 0.5, 0.76, 1].map((blink) => ({ face: { sad: 0.94, blink, lookRight: 0.5 } })),
    ...[0, 0.25, 0.5, 0.76, 1].map((surprised) => ({
      face: { sad: 0.69 * (1 - surprised), surprised, lookUp: 0.6 },
      yaw: -26,
    })),
    ...['aa', 'ih', 'ou', 'ee', 'oh'].map((k) => ({ face: { [k]: 1 } })),
    ...['aa', 'ih', 'ou', 'ee', 'oh'].map((k) => ({ face: { [k]: 0.83, happy: 0.48 }, yaw: -36 })),
    ...[-90, -64, -39, 0, 48].map((yaw) => ({ face: { surprised: 0.68, aa: 0.61 }, yaw })),
    ...[-90, -64, -39, 0, 48].map((yaw) => ({ face: { angry: 0.56, ih: 0.75, lookRight: 0.88 }, yaw })),
  ]
  const w = 360,
    h = 285
  const { place, jpg } = sheet(5 * w, 8 * h)
  for (const [i, test] of tests.entries()) {
    place(
      draw(key, { w: w * 2, h: h * 2, span: 102, y: 135, z: 58, bg: 0xe1dfdc, ...test }),
      (i % 5) * w,
      Math.floor(i / 5) * h,
      w,
      h,
    )
  }
  return jpg()
}

// A single camera, metre scale and floor plane for everyone. Only the arm
// rotations are copied from stand to the other characters to clear the frame.
export async function lineup(names, yaw, w, h) {
  const step = 0.581
  for (const key of names) await open(key)
  for (const [i, key] of names.entries()) {
    const { root, vrm } = models[key]
    pose(key, {})
    for (const name of ['rightUpperArm', 'leftUpperArm', 'rightLowerArm', 'leftLowerArm'])
      vrm.humanoid.getNormalizedBoneNode(name).quaternion.fromArray(poses.stand.bones[name].rotation)
    root.position.x = step * (i - (names.length - 1) / 2)
    root.rotation.y = yaw * rad
    root.updateMatrixWorld(true)
    vrm.springBoneManager?.reset()
    vrm.update(1 / 60)
  }
  for (const key of names) models[key].root.visible = true
  illuminate(sun, hemi, 'day')
  const x = (step * names.length) / 2,
    y = (x * h) / w
  const cam = new T.OrthographicCamera(-x, x, y, -y, 0.01, 8)
  cam.position.set(0, 1.543, 2)
  renderer.setSize(w, h, false)
  renderer.setClearColor(0xeae6e1, 1)
  renderer.render(scene, cam)
  return renderer.domElement
}
let comparisonsByName
export async function comparisons(cast = false) {
  const pages = await import('./sheets.mjs')
  for (const key of ['v1', 'v2']) await open(key)
  comparisonsByName = pages.comparisons(draw, lineup, cast)
  return Object.keys(comparisonsByName)
}
export async function comparison(name) {
  return comparisonsByName[name]()
}

export async function runtimeChecks() {
  return (await import('./runtime.mjs')).runtimeChecks({ models, poses, open, draw, pose, renderer })
}
export async function benchmark(count, warmup) {
  return (await import('./runtime.mjs')).benchmark({ open, draw, renderer }, count, warmup)
}
