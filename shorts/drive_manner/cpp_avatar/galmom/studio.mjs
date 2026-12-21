import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { galmomPlayer } from './player.mjs'
import { wagonRig } from '../../wagon3d/rig.mjs'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'
import { props } from './set.mjs'
import { illuminate } from '../v4/light.mjs'
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene(),
  sun = new T.DirectionalLight(),
  sky = new T.HemisphereLight()
scene.add(sun, sun.target, sky)
const onSet = props(scene)
const px = 1.6 / 1740
const urls = {
  vrm: './out/galmom_v1.vrm',
  glb: './out/galmom_v1.glb',
  minase: '../out/minase_v4.vrm',
  kanamori: '../kanamori/out/kanamori_v2.vrm',
  van: '../../cars3d/out/van.glb',
  car: '../../wagon3d/out/galmom_wagon.glb',
}
let driver, rig, environment
const loaded = new Map()
async function load(key) {
  if (!loaded.has(key)) {
    const loader = new GLTFLoader()
    if (urls[key].endsWith('vrm')) loader.register((p) => new VRMLoaderPlugin(p))
    const model = await loader.loadAsync(new URL(urls[key], import.meta.url).href)
    model.scene.traverse((o) => {
      if (o.isSkinnedMesh) o.frustumCulled = false
    })
    scene.add(model.scene)
    model.userData.vrm?.update(0)
    if (key === 'vrm') driver = galmomPlayer(model)
    if (key === 'car') rig = wagonRig(model.scene)
    loaded.set(key, model)
  }
  return loaded.get(key)
}
function stand(model, face = {}) {
  const vrm = model.userData.vrm
  if (vrm) {
    vrm.humanoid.resetNormalizedPose()
    for (const s of [-1, 1]) {
      const side = s === 1 ? 'left' : 'right',
        bone = (k) => vrm.humanoid.getNormalizedBoneNode(side + k)
      bone('UpperArm').rotation.z = -s * 1.32
      bone('LowerArm').rotation.set(-0.076, 0, -s * 0.014)
      bone('Hand').rotation.set(-0.36 * s, -s * 0.048, -s * 0.04)
      for (const [n, d] of ['Index', 'Middle', 'Ring', 'Little'].entries()) {
        for (const [k, a] of [
          ['Proximal', 0.165],
          ['Intermediate', 0.25],
          ['Distal', 0.15],
        ])
          bone(d + k).rotation.z = -s * (a + 0.024 * n)
      }
    }
    vrm.expressionManager.resetValues()
    for (const [k, f] of Object.entries(face)) vrm.expressionManager.setValue(k, f)
    vrm.update(0)
  }
  model.scene.updateMatrixWorld(true)
}
function camera(w, h, span, y, yaw, x = 0, z = 0, pitch = 0) {
  const a = span * px * 0.5,
    b = (a * w) / h
  const c = new T.OrthographicCamera(-b, b, a, -a, 0.01, 20)
  const target = new T.Vector3(x, 1830 - y, z).multiplyScalar(px)
  const r = T.MathUtils.degToRad(yaw),
    p = T.MathUtils.degToRad(pitch)
  c.position
    .set(-Math.sin(r) * Math.cos(p), Math.sin(p), Math.cos(r) * Math.cos(p))
    .multiplyScalar(4)
    .add(target)
  c.lookAt(target)
  return c
}
async function lighting(car, view) {
  if (car && !environment) {
    environment = await new HDRLoader().loadAsync('/cars3d/.cache/light/studio_garden_2k.hdr')
    environment.mapping = T.EquirectangularReflectionMapping
  }
  scene.environment = car ? environment : null
  scene.environmentIntensity = 0.72
  if (car && view) {
    scene.background = environment
    scene.backgroundBlurriness = 0.09
    scene.backgroundIntensity = 0.805
  }
}
function perspective(w, h, eye, look, fov) {
  const c = new T.PerspectiveCamera(fov, w / h, 0.012, 70)
  c.position.fromArray(eye)
  c.lookAt(...look)
  return c
}
export async function draw({
  w = 800,
  h = 960,
  y = 307,
  span = 491,
  yaw = 0,
  pitch = 0,
  x = 0,
  z = 0,
  asset = 'vrm',
  face = {},
  light = 'day',
  bg = 0xffffff,
  png = true,
  clip,
  t = 0,
  car = false,
  eye,
  look,
  fov = 39,
  garden = true,
  debug = false,
  preview = true,
  quality = 0.963,
  canvas = false,
} = {}) {
  if (renderer.domElement.width !== w || renderer.domElement.height !== h) renderer.setSize(w, h)
  scene.background = new T.Color(bg)
  const model = await load(asset)
  if (car) await load('car')
  for (const [name, m] of loaded) m.scene.visible = name === asset || (car && name === 'car')
  await lighting(car, garden)
  illuminate(sun, sky, light)
  if (clip) {
    const control = driver.seek(clip, t, face)
    if (car) {
      rig.door(control.door)
      rig.window(control.window)
      rig.steeringWheel(control.wheel)
    }
    if (debug) {
      const names = [
        'head',
        'rightHand',
        'leftHand',
        'rightFoot',
        'leftFoot',
        'rightUpperArm',
        'rightLowerArm',
        'leftLowerArm',
        'rightIndexDistal',
      ]
      console.log(
        JSON.stringify([
          clip,
          t,
          ...names.map((n) =>
            driver.vrm.humanoid
              .getNormalizedBoneNode(n)
              .getWorldPosition(new T.Vector3())
              .toArray()
              .map((a) => +a.toFixed(3)),
          ),
        ]),
      )
    }
  } else {
    stand(model, face)
    if (car) {
      rig.window(0)
      rig.door(0)
      rig.steeringWheel(0)
    }
  }
  onSet(preview ? model.userData.vrm : null, car && asset !== 'van', car && clip === 'Drive', rig, !garden)
  renderer.render(scene, eye ? perspective(w, h, eye, look, fov) : camera(w, h, span, y, yaw, x, z, pitch))
  if (canvas) return renderer.domElement
  return renderer.domElement.toDataURL(png ? 'image/png' : 'image/jpeg', quality)
}
export async function check() {
  const { replay, poses } = await import('./replay.mjs')
  const actor = await load('vrm'),
    car = (await load('car')).scene
  const checks = replay(actor, await load('glb'), car)
  return { checks, poses: poses(actor, car) }
}

export async function benchmark(seat, count = 60, warmup = 4) {
  const w = 1080,
    h = 1920,
    gl = renderer.getContext()
  const debug = gl.getExtension('WEBGL_debug_renderer_info')
  const gpu = gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER)
  const tests = {}
  const face = { span: 632, y: 359, z: 29, preview: false }
  const configs = {
    day: { ...face, yaw: 8 },
    cabin: { ...face, yaw: -28, light: 'cabin' },
    drive: { ...seat, look: [-0.36, 1.181, 0.208], fov: 64 },
  }
  for (const [label, config] of Object.entries(configs)) {
    const values = []
    for (let i = 0; i < count + warmup; i++) {
      const opts = { ...config, png: false, quality: 0.975, t: i / 30, w, h }
      if (!opts.clip) {
        const b = i / 12
        opts.face = {
          [['aa', 'ih', 'ou', 'ee', 'oh'][Math.floor(b) % 5]]: Math.sin(b * Math.PI) ** 2,
          lookRight: 0.52 * Math.sin((i * Math.PI) / 60) ** 2,
        }
      }
      const before = performance.now()
      const frame = await draw(opts)
      const dt = performance.now() - before
      if (frame.length < 2000) throw Error('Blank JPEG')
      if (i >= warmup) values.push(+dt.toFixed(2))
    }
    const sorted = values.slice().sort((a, b) => a - b)
    tests[label] = {
      mean: +(values.reduce((x, y) => x + y, 0) / count).toFixed(2),
      median: +((sorted[Math.floor((count - 1) / 2)] + sorted[Math.floor(count / 2)]) / 2).toFixed(2),
      ms: values,
    }
    console.log(label, tests[label].median, 'ms/frame  (median)')
  }
  return {
    w,
    h,
    gpu,
    three: T.REVISION,
    format: 'Pose + WebGL + JPEG 0.975 toDataURL',
    warmup,
    count,
    units: 'ms',
    tests,
  }
}
