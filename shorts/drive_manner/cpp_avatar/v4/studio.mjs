import { illuminate } from './light.mjs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from '../v3/player.mjs'

const V = (...p) => new T.Vector3(...p)
const unit = 1.68 / 1006,
  rad = Math.PI / 180
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene()
const sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, sun.target, hemi)
const models = {}

export async function open(key) {
  if (models[key]) return models[key].info
  const glb = key.startsWith('glb'),
    plain = key.startsWith('raw')
  const loader = new GLTFLoader()
  if (!plain && !glb) loader.register((p) => new VRMLoaderPlugin(p))
  const uri = '../out/minase_v' + key.at(-1) + (glb ? '.glb' : '.vrm')
  const asset = await loader.loadAsync(new URL(uri, import.meta.url).href)
  const root = asset.scene,
    vrm = asset.userData.vrm
  const actor = vrm ? minasePlayer(asset) : null
  const info = { key, meshes: 0, mtoon: [], clips: asset.animations.map((x) => x.name) }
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
      springs: vrm.springBoneManager.joints.size,
      takes: Object.keys(actor.takes),
    })
  if (!vrm && !plain && !glb) throw Error('VRM plugin did not return a model')
  scene.add(root)
  root.visible = false
  models[key] = { root, asset, vrm, actor, info }
  return info
}
function pose(key, { take, time = 0, face }) {
  const { root, actor, vrm } = models[key]
  for (const m of Object.values(models)) m.root.visible = m.root === root
  root.position.set(0, 0, 0)
  if (actor) {
    if (take) actor.seek(take, time)
    else actor.release()
    if (face) {
      const em = vrm.expressionManager
      for (const [name, value] of Object.entries(face)) em.setValue(name, value)
      em.update()
    }
  } else {
    root.traverse((o) => {
      if (o.morphTargetDictionary)
        for (const [k, i] of Object.entries(o.morphTargetDictionary))
          o.morphTargetInfluences[i] = face?.[k] ?? (k.startsWith('blink') ? (face?.blink ?? 0) : 0)
    })
  }
  if (take === 'Drive' || take === 'Itadakimasu') root.position.y = 336 * unit
  root.updateMatrixWorld(true)
}
function camera({ w = 760, h = 820, span = 187, x = 0, y = 94, z = 0, yaw = 0, pitch = 0, distance = 0 }) {
  const half = 0.5 * span * unit,
    ar = w / h,
    d = distance ? distance * unit : 1
  const dir = V(
    -Math.sin(yaw * rad) * Math.cos(pitch * rad),
    Math.sin(pitch * rad),
    Math.cos(yaw * rad) * Math.cos(pitch * rad),
  )
  const center = V(x, 1014.7375 - y, z).multiplyScalar(unit)
  const cam = distance
    ? new T.PerspectiveCamera((2 * Math.atan(half / d)) / rad, ar, 0.008, 30)
    : new T.OrthographicCamera(-half * ar, half * ar, half, -half, 0.008, 30)
  cam.position.copy(center).addScaledVector(dir, d)
  cam.lookAt(center)
  return cam
}
function draw(key, options) {
  const { w = 760, h = 820, light = 'day', bg = 0xffffff } = options
  pose(key, options)
  illuminate(sun, hemi, light)
  const cam = camera(options)
  if (renderer.domElement.width !== w || renderer.domElement.height !== h) renderer.setSize(w, h, false)
  renderer.setClearColor(bg ?? 0, bg === null ? 0 : 1)
  renderer.render(scene, cam)
  if (renderer.getContext().isContextLost()) throw Error('Lost WebGL context')
  return renderer.domElement
}
export function imageOf(key, options = {}) {
  return draw(key, options).toDataURL('image/png')
}
export async function stress(key) {
  const { sheet } = await import('./sheets.mjs')
  await open(key)
  const tests = [
    ...[0, 0.25, 0.5, 0.8, 1].map((blink) => ({ face: { blink, lookLeft: 0.5 } })),
    ...[0, 0.25, 0.5, 0.8, 1].map((blink) => ({
      yaw: -25,
      face: { angry: 0.97, blink, lookRight: 0.89, aa: 0.83 },
    })),
    ...[-90, -54, -42, 6, 73].map((yaw) => ({ yaw, face: { lookUp: 0.9, lookLeft: 0.9, aa: 1 } })),
    ...[-90, -58, -30, 0, 41].map((yaw) => ({ yaw, face: { sad: 0.93, ih: 0.61 } })),
    ...[-90, -56, -30, 0, 54].map((yaw) => ({
      yaw,
      face: { surprised: 0.95, lookDown: 0.7, lookLeft: 0.88 },
    })),
    ...[-90, -53, -36, 0, 41].map((yaw) => ({ yaw, face: { delight: 0.96, aa: 1, smilingEyes: 1 } })),
    ...[0, 0.25, 0.5, 0.8, 1].map((blink) => ({
      yaw: -25,
      face: { happy: 0.95, blink, lookRight: 0.7, ih: 0.4 },
    })),
    ...['aa', 'ih', 'ou', 'ee', 'oh'].map((vowel) => ({
      yaw: -42,
      face: { [vowel]: 1, notice: 0.96 },
      pitch: 7,
    })),
  ]
  const w = 384,
    h = 280
  const { place, jpg } = sheet(w * 5, (h * tests.length) / 5)
  for (const [i, t] of tests.entries()) {
    const frame = draw(key, { w: w * 2, h: h * 2, span: 92, y: 124, z: 38, ...t })
    place(frame, (i % 5) * w, Math.floor(i / 5) * h, w, h)
  }
  return jpg()
}

// Verify the lighting after the loaders and shaders have actually run.
// Probe the green channel on the lower cheeks in the sheet coordinate frame.
function lightingProbe(key) {
  const ctx = document.createElement('canvas').getContext('2d', { willReadFrequently: true })
  ctx.canvas.width = ctx.canvas.height = 720
  const sample = (light) => {
    ctx.drawImage(draw(key, { w: 720, h: 720, span: 180, y: 90, light }), 0, 0)
    return [-1, 1].map((sign) => {
      const a = ctx.getImageData(360 + sign * 130 - 6, 4 * 134 - 6, 12, 12).data
      let total = 0
      for (let i = 1; i < a.length; i += 4) total += a[i]
      return Math.round(total / 144)
    })
  }
  return { day: sample('day'), reverse: sample('reverse') }
}
export async function runtimeChecks() {
  const result = {}
  for (const key of ['v3', 'v4', 'glb4', 'raw4']) result[key] = await open(key)
  const { vrm, actor, root } = models.v4,
    glb = models.glb4
  const mixer = new T.AnimationMixer(glb.root)
  result.samples = 0
  const check = (r) => {
    r.traverse((o) => {
      if (!o.matrixWorld.elements.every(Number.isFinite) || !o.quaternion.toArray().every(Number.isFinite))
        throw Error('Invalid transform on ' + o.name)
      if (o.morphTargetInfluences?.some((v) => !Number.isFinite(v))) throw Error('Invalid morph on ' + o.name)
    })
  }
  for (const [name, take] of Object.entries(actor.takes)) {
    const clip = T.AnimationClip.findByName(glb.asset.animations, name)
    if (!clip || Math.round(clip.duration * actor.fps) !== take.frames)
      throw Error('Missing or shortened ' + name)
    mixer.stopAllAction()
    const action = mixer.clipAction(clip).setLoop(T.LoopOnce, 1)
    action.clampWhenFinished = true
    action.play()
    for (let i = 0; i <= take.frames; i++) {
      const t = i / actor.fps
      actor.seek(name, t)
      mixer.setTime(t)
      glb.root.updateMatrixWorld(true)
      check(root)
      check(glb.root)
      result.samples++
    }
  }
  actor.release()
  const manager = vrm.expressionManager
  for (const key of result.v4.expressions) {
    manager.resetValues()
    manager.setValue(key, 1)
    manager.update()
    let active = false
    root.traverse((o) => {
      if (o.morphTargetInfluences?.some((v) => v > 0.9)) active = true
    })
    if (!active) throw Error('Inactive expression ' + key)
  }
  actor.release()
  const head = vrm.humanoid.getNormalizedBoneNode('head')
  const pendant = root.getObjectByName('leftPendant'),
    start = pendant.quaternion.clone()
  result.springMotion = 0
  for (let i = 0; i < 45; i++) {
    head.rotation.z = 0.29 * Math.sin(i * 0.17)
    vrm.update(1 / 30)
    result.springMotion = Math.max(result.springMotion, pendant.quaternion.angleTo(start))
  }
  actor.release()
  for (const key of ['raw4', 'glb4', 'v3', 'v4']) {
    draw(key, { w: 400, h: 480 })
    result[key].triangles = renderer.info.render.triangles
    result[key].calls = renderer.info.render.calls
    result[key].cheekGreen = lightingProbe(key)
  }
  return result
}

export async function benchmark(count, warmup) {
  const w = 1080,
    h = 1920
  const gl = renderer.getContext()
  const debug = gl.getExtension('WEBGL_debug_renderer_info')
  const gpu = gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER)
  const tests = {}
  for (const key of ['v3', 'v4']) await open(key)
  for (const light of ['day', 'cabin']) {
    const opts = {
      w,
      h,
      light,
      take: 'Vowels',
      span: 392,
      y: 150,
      z: 25,
      yaw: light === 'day' ? 8 : -28,
      distance: 690,
    }
    const batch = { v3: [], v4: [] }
    const frame = (key, i) => {
      opts.time = i / 30
      const t = performance.now()
      const data = draw(key, opts).toDataURL('image/jpeg', 0.975)
      if (data.length < 2000) throw Error('Blank JPEG')
      return performance.now() - t
    }
    for (let i = 0; i < warmup; i++) for (const key of ['v3', 'v4']) frame(key, i)
    for (let i = 0; i < count; i++)
      for (const key of i % 2 ? ['v4', 'v3'] : ['v3', 'v4'])
        batch[key].push(+frame(key, i + warmup).toFixed(2))
    tests[light] = batch
  }
  return {
    w,
    h,
    gpu,
    three: T.REVISION,
    format: 'Pose + WebGL + JPEG 0.975 toDataURL',
    warmupPerVersion: warmup,
    count,
    tests,
  }
}

let portraits
export async function comparison(name, ...params) {
  const sheets = await import('./sheets.mjs')
  if (name === 'portrait' || name === 'overview') {
    if (!portraits) {
      const { location } = await import('./location.mjs')
      portraits = sheets.photographer(draw, await location())
    }
    return portraits[name](...params)
  }
  return sheets[name](draw)
}
