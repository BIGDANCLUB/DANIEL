import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { staffPlayer } from '../player.mjs'
import { minasePlayer } from '../../v3/player.mjs'
import { illuminate } from '../../v4/light.mjs'

export const unit = 1.72 / 1218
const rad = Math.PI / 180
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene()
const sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, sun.target, hemi)
const models = {}
const files = {
  v1: '../out/staff_v1.vrm',
  v2: '../out/staff_v2.vrm',
  glb: '../out/staff_v2.glb',
  raw: '../out/staff_v2.vrm',
  minase: '../../out/minase_v4.vrm',
  kanamori: '../../kanamori/out/kanamori_v2.vrm',
  police: '../../police/out/police_v2.vrm',
}
export async function open(key) {
  if (models[key]) return models[key].info
  const loader = new GLTFLoader()
  const plugin = key !== 'glb' && key !== 'raw'
  if (plugin) loader.register((p) => new VRMLoaderPlugin(p))
  const asset = await loader.loadAsync(new URL(files[key], import.meta.url).href)
  const root = asset.scene,
    vrm = asset.userData.vrm
  if (plugin && !vrm) throw Error('three-vrm failed on ' + key)
  let actor
  if (key === 'kanamori') {
    const response = await fetch('/cpp_avatar/kanamori/out/poses.json')
    const { poses } = await response.json()
    vrm.humanoid.setNormalizedPose(poses.stand.bones)
    vrm.update(0)
    vrm.springBoneManager?.reset()
    for (let i = 0; i < 24; i++) vrm.update(1 / 60)
  } else if (key === 'police') {
    actor = (await import('../../police/player.mjs')).policePlayer(asset)
  } else if (vrm) actor = (key === 'minase' ? minasePlayer : staffPlayer)(asset)
  const info = { key, meshes: 0, mtoon: [], clips: asset.animations.map((c) => c.name) }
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
      bones: Object.keys(vrm.humanoid.humanBones),
      expressions: Object.keys(vrm.expressionManager.expressionMap),
      springs: vrm.springBoneManager?.joints.size ?? 0,
      takes: Object.keys(actor?.takes ?? {}),
    })
  root.visible = false
  scene.add(root)
  models[key] = { root, asset, vrm, actor, info }
  return info
}

function pose(key, { take, time = 0, face, offset = 0, turn = 0 }) {
  const { root, actor, vrm } = models[key]
  root.visible = true
  root.position.set(offset, 0, 0)
  root.rotation.y = turn * rad
  if (actor) {
    actor.seek(take ?? (key === 'minase' ? 'Vowels' : 'Stand'), time)
    if (face) {
      for (const [name, value] of Object.entries(face)) vrm.expressionManager.setValue(name, value)
      vrm.expressionManager.update()
    }
  } else if (!vrm) {
    root.traverse((o) => {
      if (o.morphTargetDictionary)
        for (const [k, i] of Object.entries(o.morphTargetDictionary))
          o.morphTargetInfluences[i] = face?.[k] ?? (k.startsWith('blink') ? (face?.blink ?? 0) : 0)
    })
  }
  root.updateMatrixWorld(true)
}
function draw(key, options = {}) {
  const {
    w = 760,
    h = 820,
    span = 210,
    x = 0,
    y = 108,
    z = 0,
    yaw = 0,
    pitch = 0,
    distance = 0,
    bg = 0xffffff,
    light = 'day',
  } = options
  for (const m of Object.values(models)) m.root.visible = false
  if (Array.isArray(key)) for (const model of key) pose(model.key, model)
  else pose(key, options)
  illuminate(sun, hemi, light)
  const half = span * unit * 0.5,
    ar = w / h,
    d = distance ? distance * unit : 1
  const center = new T.Vector3(x, 1234 - y, z).multiplyScalar(unit)
  const cam = distance
    ? new T.PerspectiveCamera((2 * Math.atan(half / d)) / rad, ar, 0.008, 30)
    : new T.OrthographicCamera(-half * ar, half * ar, half, -half, 0.008, 30)
  cam.position.setFromSphericalCoords(d, (90 - pitch) * rad, -yaw * rad).add(center)
  cam.lookAt(center)
  if (renderer.domElement.width !== w || renderer.domElement.height !== h) renderer.setSize(w, h, false)
  renderer.setClearColor(bg ?? 0, bg === null ? 0 : 1)
  renderer.render(scene, cam)
  if (renderer.getContext().isContextLost()) throw Error('WebGL context lost')
  return renderer.domElement
}
export function imageOf(key, options) {
  return draw(key, options).toDataURL('image/png')
}
let photos
export async function comparison(method, ...args) {
  if (!photos) {
    const { photographer } = await import('./sheets.mjs')
    const { location } = await import('../../v4/location.mjs')
    photos = photographer(draw, await location(), unit)
  }
  return photos[method](...args)
}

export async function stress() {
  const { sheet } = await import('../../v4/sheets.mjs')
  await open('v2')
  const tests = [
    ...[0, 0.3, 0.6, 0.8, 1].map((blink) => ({ face: { blink, lookRight: 0.3 } })),
    ...[0, 0.3, 0.6, 0.8, 1].map((blink) => ({
      face: { blink, troubled: 0.94, lookLeft: 0.74, aa: 0.68 },
      yaw: 28,
    })),
    ...[0.01, 0.13, 0.27, 0.41, 0.56].map((time) => ({ take: 'Window', time, yaw: -9 })),
    ...[0.18, 0.35, 0.6, 0.75, 0.89].map((time) => ({ take: 'Place', time, yaw: 0 })),
    ...[90, 55, 34, 0, -53].map((yaw) => ({ face: { happy: 0.86, smilingEyes: 1, aa: 0.75 }, yaw })),
    ...[90, 55, 34, 0, -53].map((yaw) => ({
      face: { surprised: 0.91, lookRight: 0.88, lookDown: 0.69 },
      yaw,
    })),
    ...['aa', 'ih', 'ou', 'ee', 'oh'].map((v) => ({
      face: { [v]: 0.79, firm: 0.97, lookUp: 0.81, lookRight: 0.57 },
      yaw: -33,
    })),
    ...[90, 68, 35, 0, -44].map((yaw) => ({ face: { bow: 0.91, oh: 0.78, lookDown: 0.38 }, yaw })),
    ...[90, 53, 32, 0, -56].map((yaw) => ({
      face: { angry: 0.88, blink: 0.42, lookLeft: 1, lookUp: 0.68, ih: 0.71 },
      yaw,
    })),
  ]
  const w = 350,
    h = 243
  const { place, jpg } = sheet(w * 5, (h * tests.length) / 5)
  for (const [i, t] of tests.entries()) {
    const opts = { w: w * 2, h: h * 2, span: 91, y: 132, z: 45, ...t }
    if (t.take === 'Place') {
      const { root, actor } = models.v2
      actor.seek(t.take, t.time)
      const center = root.getObjectByName('head').localToWorld(new T.Vector3(0, 0.011, 0.059))
      opts.y = 1234 - center.y / unit
      opts.z = center.z / unit
      opts.x = center.x / unit
    }
    place(draw('v2', opts), (i % 5) * w, Math.floor(i / 5) * h, w, h)
  }
  return jpg()
}

export async function lineup() {
  const { board } = await import('./sheets.mjs')
  const names = ['金森  v2', '水無瀬  v4', '店員  v2', '警察官  v2']
  const keys = ['kanamori', 'minase', 'v2', 'police']
  for (const k of keys) await open(k)
  const w = 2480,
    h = 654
  const { place, text, jpg } = board(
    w + 80,
    h * 2 + 244,
    '４人の顔と輪郭',
    '身長と顔の大きさを変えず、同じ床とカメラで撮影しました。上段は昼の光、下段は窓からの光です。',
  )
  for (const [i, label] of names.entries())
    text(40 + ((i + 0.5) * w) / 4, 159, label, 27, undefined, 700, 'center')
  for (const [i, light] of ['day', 'cabin'].entries()) {
    const group = keys.map((key, j) => ({ key, offset: (j - 1.5) * 0.487, turn: i ? -26 : 0 }))
    const canvas = draw(group, {
      w: w * 2,
      h: h * 2,
      light,
      span: (1.948 * h) / (w * unit),
      y: 1234 - 1.583 / unit,
      bg: i ? 0xe8e3dd : 0xeaf1ef,
    })
    place(canvas, 40, 192 + i * (h + 12), w, h)
  }
  return jpg()
}

// Test the actual WebGL output, including shader compilation and assignment
// of the common face material to the eyelids. Sample below the eyes in a
// camera where one design unit occupies four pixels.
function cheekGreen(key) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 800
  const ctx = canvas.getContext('2d', { willReadFrequently: true })
  function sample(light) {
    ctx.drawImage(draw(key, { w: 800, h: 800, y: 100, span: 200, light }), 0, 0)
    return [-1, 1].map((sign) => {
      const pixels = ctx.getImageData(400 + sign * 144 - 4, 148 * 4 - 4, 8, 8).data
      let sum = 0
      for (let i = 1; i < pixels.length; i += 4) sum += pixels[i]
      return Math.round(sum / 64)
    })
  }
  return { day: sample('day'), reverse: sample('reverse') }
}
export async function runtimeChecks() {
  const result = { three: T.REVISION, samples: 0 }
  for (const key of ['v1', 'v2', 'glb', 'raw']) {
    result[key] = await open(key)
    result[key].cheekGreen = cheekGreen(key)
    result[key].triangles = renderer.info.render.triangles
  }
  const { actor, vrm, root } = models.v2,
    glb = models.glb
  const mixer = new T.AnimationMixer(glb.root)
  const pairs = [...result.v2.bones, 'LeftTie', 'RightTie', 'ServingPlate'].map((name) => [
    models.v1.root.getObjectByName(name),
    root.getObjectByName(name),
  ])
  const finite = (r) =>
    r.traverse((o) => {
      if (
        !o.matrixWorld.elements.every(Number.isFinite) ||
        o.morphTargetInfluences?.some((v) => !Number.isFinite(v))
      )
        throw Error('Invalid transform or morph in ' + o.name)
    })
  for (const [name, take] of Object.entries(actor.takes)) {
    const clip = T.AnimationClip.findByName(glb.asset.animations, name)
    if (!clip || Math.round(clip.duration * actor.fps) !== take.frames)
      throw Error('No matching clip for ' + name)
    mixer.stopAllAction()
    const action = mixer.clipAction(clip).setLoop(T.LoopOnce, 1)
    action.clampWhenFinished = true
    action.play()
    for (let i = 0; i <= take.frames; i++) {
      const time = i / actor.fps
      actor.seek(name, time)
      models.v1.actor.seek(name, time)
      mixer.setTime(time)
      glb.root.updateMatrixWorld(true)
      finite(root)
      finite(glb.root)
      for (const [a, b] of pairs)
        if (!a.matrixWorld.equals(b.matrixWorld)) throw Error(name + ' pose ' + i + ' ' + b.name)
      result.samples++
    }
  }
  actor.release()
  const em = vrm.expressionManager
  for (const name of result.v2.expressions) {
    em.resetValues()
    em.setValue(name, 1)
    em.update()
    let moved = false
    root.traverse((o) => {
      if (o.morphTargetInfluences?.some((v) => v > 0.9)) moved = true
    })
    if (!moved) throw Error('Inactive expression ' + name)
  }
  actor.release()
  const hips = vrm.humanoid.getNormalizedBoneNode('hips')
  result.ribbonRotationRadians = []
  const ties = ['LeftTie', 'RightTie'].map((name) => root.getObjectByName(name))
  const start = ties.map((o) => o.quaternion.clone())
  for (let i = 0; i < 45; i++) {
    hips.rotation.z = 0.21 * Math.sin(i * 0.17)
    vrm.update(1 / 30)
    ties.forEach((o, j) => {
      result.ribbonRotationRadians[j] = Math.max(
        result.ribbonRotationRadians[j] ?? 0,
        o.quaternion.angleTo(start[j]),
      )
    })
  }
  actor.release()
  return result
}

export async function benchmark(count, warmup) {
  const w = 1080,
    h = 1920,
    gl = renderer.getContext(),
    debug = gl.getExtension('WEBGL_debug_renderer_info')
  const gpu = gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER)
  for (const k of ['v1', 'v2']) await open(k)
  const tests = {}
  for (const light of ['day', 'cabin']) {
    const options = {
      w,
      h,
      light,
      take: 'Vowels',
      span: 436,
      y: 165,
      z: 29,
      yaw: light === 'day' ? 8 : -28,
      distance: 780,
    }
    const batch = { v1: [], v2: [], count, format: 'Vowels + WebGL + JPEG 0.975' }
    for (let i = 0; i < count + warmup; i++) {
      options.time = i / 30
      for (const k of i % 2 ? ['v2', 'v1'] : ['v1', 'v2']) {
        const start = performance.now()
        const data = draw(k, options).toDataURL('image/jpeg', 0.975)
        if (data.length < 4000) throw Error('Missing JPEG')
        if (i >= warmup) batch[k].push(+(performance.now() - start).toFixed(2))
      }
    }
    tests[light] = batch
  }
  return { w, h, gpu, three: T.REVISION, fps: 30, warmupPerVersion: warmup, tests }
}
