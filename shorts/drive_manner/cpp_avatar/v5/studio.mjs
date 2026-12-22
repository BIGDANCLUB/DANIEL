import { referenceLight } from './light.mjs'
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
  const filename = ['v5_r1', 'v5_r2'].includes(key) ? key : 'v' + key.at(-1)
  const uri = '../out/minase_' + filename + (glb ? '.glb' : '.vrm')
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
function camera({
  w = 760,
  h = 820,
  span = 187,
  x = 0,
  y = 94,
  z = 0,
  yaw = 0,
  pitch = 0,
  distance = 0,
  roll = 0,
  shiftX = 0,
  shiftY = 0,
}) {
  const half = 0.5 * span * unit,
    ar = w / h,
    d = distance ? distance * unit : 1.16
  const dir = V(
    -Math.sin(yaw * rad) * Math.cos(pitch * rad),
    Math.sin(pitch * rad),
    Math.cos(yaw * rad) * Math.cos(pitch * rad),
  )
  const center = V(x, 1014.7375 - y, z).multiplyScalar(unit)
  const cam = distance
    ? new T.PerspectiveCamera((2 * Math.atan(half / d)) / rad, ar, 0.008, 30)
    : new T.OrthographicCamera(-half * ar, half * ar, half, -half, 0.008, 30)
  // In orthographic shots keep the view origin near the head even
  // for a full length composition. three-vrm uses camera-space Z for
  // its screen-space outline and a view vector for the hair rim.
  if (!distance && !pitch && span > 360) {
    const delta = (y - 107) * unit
    center.y += delta
    cam.top -= delta
    cam.bottom -= delta
    cam.updateProjectionMatrix()
  }
  cam.position.copy(center).addScaledVector(dir, d)
  cam.lookAt(center)
  cam.rotateZ(roll * rad)
  cam.translateX(shiftX * unit)
  cam.translateY(-shiftY * unit)
  return cam
}
function draw(key, options) {
  const { w = 760, h = 820, light = 'day', bg = 0xffffff } = options
  pose(key, options)
  referenceLight(sun, hemi, light, options.yaw ?? 0)
  if (options.follow) {
    const hips = models[key].vrm.humanoid.getRawBoneNode('hips').getWorldPosition(V())
    options = {
      ...options,
      x: hips.x / unit,
      y: 1014.7375 - hips.y / unit + options.offsetY,
      z: hips.z / unit + options.offsetZ,
    }
  }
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
    ...[-80, -42, 0, 29, 65].map((yaw) => ({
      yaw,
      face: { aa: 0.99, oh: 0.41, sad: 0.5 },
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
  for (const key of ['v4', 'v5', 'glb5', 'raw5']) result[key] = await open(key)
  const { vrm, actor, root } = models.v5,
    glb = models.glb5
  const mixer = new T.AnimationMixer(glb.root)
  result.samples = 0
  // The player uses the baked secondary motion instead of running the
  // spring solver twice. Verify every spring joint actually moves on Walk.
  const springs = [...vrm.springBoneManager.joints].map((j) => j.bone)
  result.walkMotionRad = Object.fromEntries(springs.map((b) => [b.name, 0]))
  const rest = new T.Quaternion()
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
      if (name === 'Walk') {
        for (const bone of springs) {
          const angle = bone.quaternion.angleTo(rest)
          result.walkMotionRad[bone.name] = Math.max(result.walkMotionRad[bone.name], angle)
        }
      }
      mixer.setTime(t)
      glb.root.updateMatrixWorld(true)
      check(root)
      check(glb.root)
      result.samples++
    }
  }
  actor.release()
  const manager = vrm.expressionManager
  for (const key of result.v5.expressions) {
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
  for (const key of ['raw5', 'glb5', 'v4', 'v5']) {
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
  for (const key of ['v4', 'v5']) await open(key)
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
    const batch = { v4: [], v5: [] }
    const frame = (key, i) => {
      opts.time = i / 30
      const t = performance.now()
      const data = draw(key, opts).toDataURL('image/jpeg', 0.975)
      if (data.length < 2000) throw Error('Blank JPEG')
      return performance.now() - t
    }
    for (let i = 0; i < warmup; i++) for (const key of ['v4', 'v5']) frame(key, i)
    for (let i = 0; i < count; i++)
      for (const key of i % 2 ? ['v5', 'v4'] : ['v4', 'v5'])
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
  if (['portrait', 'overview', 'rounds'].includes(name)) {
    if (!portraits) {
      const { location } = await import('./location.mjs')
      portraits = sheets.photographer(draw, await location())
    }
    return portraits[name](...params)
  }
  return sheets[name](draw, ...params)
}

// All four characters use the original metres, floor, camera and lighting.
export async function lineup() {
  const { galmomPlayer } = await import('../galmom/player.mjs')
  const { policePlayer } = await import('../police/player.mjs')
  const { poses } = await (await fetch('/cpp_avatar/kanamori/out/poses.json')).json()
  const group = new T.Group()
  for (const [who, path, x] of [
    ['kanamori', 'kanamori_v2', -1.21],
    ['galmom', 'galmom_v1', 0.405],
    ['police', 'police_v2', 1.21],
  ]) {
    const loader = new GLTFLoader().register((p) => new VRMLoaderPlugin(p))
    const gltf = await loader.loadAsync('/cpp_avatar/' + who + '/out/' + path + '.vrm')
    const vrm = gltf.userData.vrm
    if (who === 'kanamori') {
      for (const [key, v] of Object.entries(poses.stand.bones))
        vrm.humanoid.getNormalizedBoneNode(key).quaternion.fromArray(v.rotation)
      vrm.update(0)
    } else if (who === 'galmom') galmomPlayer(gltf).seek('Point', 0)
    else policePlayer(gltf).seek('Stand', 0.75)
    gltf.scene.position.x = x
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return
      o.frustumCulled = false
      for (const material of [o.material].flat()) material.toneMapped = false
    })
    group.add(gltf.scene)
  }
  scene.add(group)
  pose('v5', { take: 'Vowels', face: { smile: 0.82 } })
  models.v5.root.position.x = -0.405
  const w = 2880,
    h = 1800
  const cam = new T.OrthographicCamera(-1.6, 1.6, 0.45, -1.55, 0.03, 15)
  cam.position.set(0, 1.48, 2.14)
  referenceLight(sun, hemi, 'day', 0)
  renderer.setSize(w, h, false)
  renderer.setClearColor(0x000000, 0)
  renderer.render(scene, cam)
  const { castSheet } = await import('./sheets.mjs')
  const result = castSheet(renderer.domElement)
  scene.remove(group)
  return result
}

// Quick iteration on the driving rig with the production shoulder belt.
export async function fit(key) {
  const { contact } = await import('./contact.mjs')
  const { sit, belt } = await import('/cars3d/pose.js')
  await open(key)
  const { asset, root } = models[key]
  const spec = (await new GLTFLoader().loadAsync('/cars3d/out/kei_mint.glb')).scene.getObjectByName(
    'Car',
  ).userData
  await sit(asset, spec, false)
  const band = belt(spec, false).children[0]
  const checks = {}
  const poses = [
    ['drive', 0, 0, 0, 0],
    ['mirror', -0.17, 0.31, 0, 0],
    ['lower', 0.18, -0.24, 0, 0],
    ['turn', 0, 0.64, 0, 0],
    ['turnFar', -0.05, 1.18, 0, 0.61],
    ['report', 0.035, 0.63, 0, 0.324],
    ['lock', 0.35, -0.55, 0, -0.286],
    ['nod', 0.28, 0.63, 0.1, 0.324],
    ['side', 0.035, 0.942, 0, 0.488],
  ]
  for (const [label, x, y, nx, ny] of poses) {
    root.getObjectByName('head').rotation.set(x, y, 0.03)
    root.getObjectByName('neck').rotation.set(nx, ny, 0)
    checks[label] = contact(root, band)
  }
  return checks
}

// Orbit the real mesh at a constant radius. A slightly oversampled WebGL
// buffer keeps the fine lashes stable after conversion to 4:2:0 video.
let filmCanvas
export function movieFrame(head, yaw) {
  const opts = {
    light: 'paper',
    w: 1440,
    h: 2560,
    bg: null,
    yaw,
    take: 'Vowels',
    face: { smile: 1 },
    ...(head ? { span: 291, y: 117, z: -6 } : { span: 1080, y: 511, z: 3 }),
  }
  const model = draw('v5', opts)
  if (!filmCanvas) {
    filmCanvas = document.createElement('canvas')
    filmCanvas.width = 1080
    filmCanvas.height = 1920
  }
  const ctx = filmCanvas.getContext('2d', { alpha: false })
  const fill = ctx.createLinearGradient(0, 0, 0, 1920)
  fill.addColorStop(0, '#f6f3f0')
  fill.addColorStop(0.55, '#fdfcfb')
  fill.addColorStop(1, '#e8e7eb')
  ctx.fillStyle = fill
  ctx.fillRect(0, 0, 1080, 1920)
  if (!head) {
    const cam = camera(opts)
    cam.updateMatrixWorld(true)
    // Two diffuse contact shadows follow the projected soles.
    for (const s of [-1, 1]) {
      const p = V(59 * s * unit, 0, 22 * unit).project(cam)
      const x = 540 * (1 + p.x),
        y = 960 * (1 - p.y)
      ctx.save()
      ctx.translate(x, y)
      ctx.scale(147 + 44 * Math.abs(Math.sin(rad * yaw)), 19)
      const shadow = ctx.createRadialGradient(0, 0, 0, 0, 0, 1)
      shadow.addColorStop(0, '#2c244546')
      shadow.addColorStop(1, '#2c244500')
      ctx.fillStyle = shadow
      ctx.fillRect(-1, -1, 2, 2)
      ctx.restore()
    }
  }
  ctx.imageSmoothingQuality = 'high'
  ctx.drawImage(model, 0, 0, 1080, 1920)
  return filmCanvas.toDataURL('image/png')
}
