import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { policePlayer } from '../player.mjs'
import { minasePlayer } from '../../v3/player.mjs'
import { illuminate } from '../../v4/light.mjs'
import { sheet } from '../../v4/sheets.mjs'

const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene()
const sun = new T.DirectionalLight()
const sky = new T.HemisphereLight()
scene.add(sun, sun.target, sky)
const models = {}
const rad = Math.PI / 180
export const unit = 1.72 / 1218
export const versions = ['v1', 'v2']

export const scaleOf = (key) => (key === 'minase' ? 1.68 / 1006 : key === 'kanamori' ? 1.8 / 1224 : unit)
async function open(key) {
  if (models[key]) return models[key]
  const loader = new GLTFLoader()
  const glb = key === 'glb'
  const minase = key === 'minase'
  if (!glb && key !== 'raw') loader.register((parser) => new VRMLoaderPlugin(parser))
  const guest = key === 'kanamori' || key === 'staff'
  const file = guest
    ? '../../' + key + '/out/' + key + '_v2.vrm'
    : minase
      ? '../../out/minase_v4.vrm'
      : '../out/police_' + (key === 'v1' ? 'v1' : 'v2') + (glb ? '.glb' : '.vrm')
  const asset = await loader.loadAsync(new URL(file, import.meta.url).href)
  const root = asset.scene,
    vrm = asset.userData.vrm
  let player = null
  if (key === 'staff') {
    const { staffPlayer } = await import('../../staff/player.mjs')
    player = staffPlayer(asset)
  } else if (key === 'kanamori') {
    const { poses } = await (await fetch('/cpp_avatar/kanamori/out/poses.json')).json()
    vrm.humanoid.setNormalizedPose(poses.stand.bones)
    vrm.update(0)
  } else if (!glb && key !== 'raw') player = minase ? minasePlayer(asset) : policePlayer(asset)
  const mats = new Set()
  root.traverse((o) => {
    if (!o.isSkinnedMesh) return
    o.frustumCulled = false
    for (const m of [].concat(o.material)) {
      m.toneMapped = false
      if (m.isMToonMaterial) mats.add(m)
    }
  })
  scene.add(root)
  root.visible = false
  models[key] = { root, asset, vrm, player, mats }
  return models[key]
}

// One camera in the original officer drawing coordinates. Distance zero
// selects orthographic projection for the silhouette and light tests.
function draw(
  key,
  {
    w = 840,
    h = 900,
    span = 244,
    y = 102,
    z = 14,
    yaw = 0,
    pitch = 0,
    distance = 975,
    light = 'day',
    bg = 0xf3f1ed,
    take = 'Stand',
    time = 0.62,
    face = {},
  } = {},
) {
  const { root, player } = models[key]
  for (const k of Object.keys(models)) models[k].root.visible = k === key
  if (key === 'minase') player.seek('Vowels', 0)
  else player?.seek(take, time, face)
  root.updateMatrixWorld(true)
  illuminate(sun, sky, light)
  const scale = scaleOf(key)
  const center = new T.Vector3(0, (key === 'minase' ? 1014.7375 : 1234) - y, z).multiplyScalar(scale)
  const dir = new T.Vector3(
    -Math.sin(yaw * rad) * Math.cos(pitch * rad),
    Math.sin(pitch * rad),
    Math.cos(yaw * rad) * Math.cos(pitch * rad),
  )
  const half = span * scale * 0.5
  const cam = distance
    ? new T.PerspectiveCamera((2 * Math.atan((0.5 * span) / distance)) / rad, w / h, 0.008, 30)
    : new T.OrthographicCamera((-half * w) / h, (half * w) / h, half, -half, 0.008, 30)
  cam.position.copy(center).addScaledVector(dir, distance ? distance * scale : 2)
  cam.lookAt(center)
  if (renderer.domElement.width !== w || renderer.domElement.height !== h) renderer.setSize(w, h, false)
  renderer.setClearColor(bg ?? 0, bg === null ? 0 : 1)
  renderer.render(scene, cam)
  if (renderer.getContext().isContextLost()) throw Error('Lost WebGL context')
  return renderer.domElement
}
export async function thumb() {
  await open('glb')
  return draw('glb', { w: 512, h: 512, yaw: -12, span: 287, y: 117, bg: 0xe2edee }).toDataURL('image/png')
}

export async function sketch(name) {
  await open('v2')
  const sets = {
    angles: [0, -32, -90, 19, -61, 156].map((yaw) => ({ yaw })),
    expressions: ['day', 'cabin'].flatMap((light) =>
      ['Stand', 'Smile', 'Stern'].map((take) => ({ light, take })),
    ),
    stress: [
      ...['Stand', 'Smile', 'Stern'].flatMap((take) => [0.17, 0.23, 0.62].map((time) => ({ take, time }))),
      ...['aa', 'ih', 'ou', 'ee', 'oh'].map((k) => ({ face: { [k]: 1, firm: 0.74 }, yaw: -32 })),
      ...[0, -60, -90].map((yaw) => ({ face: { aa: 1 }, yaw })),
      ...[
        'lookUp',
        'lookDown',
        'lookLeft',
        'lookRight',
        'surprised',
        'angry',
        'sad',
        'smilingEyes',
        'bow',
        'troubled',
      ].map((k) => ({ face: { [k]: 1 } })),
    ],
    light: ['day', 'reverse', 'cabin'].flatMap((light) => [0, -45, -90].map((yaw) => ({ light, yaw }))),
  }
  const w = name === 'stress' ? 400 : 566
  const h = name === 'angles' ? 616 : w * 0.8
  const { place, jpg } = sheet(w * 3, Math.ceil((h * sets[name].length) / 3))
  for (const [i, opts] of sets[name].entries()) {
    const crop = name === 'angles' ? {} : { span: 112, y: 135, z: 46 }
    const frame = draw('v2', { w: 2 * w, h: Math.round(2 * h), ...crop, ...opts })
    place(frame, w * (i % 3), h * Math.floor(i / 3), w, h)
  }
  return jpg()
}

let photographer
export async function comparisons(cast) {
  for (const key of [...versions, 'minase', ...(cast ? ['staff', 'kanamori'] : [])]) await open(key)
  const { location } = await import('../../v4/location.mjs')
  const { album } = await import('./sheets.mjs')
  photographer = album(draw, await location())
  return [...Object.keys(photographer).filter((key) => key !== 'cast' || cast)]
}
export function comparison(name) {
  return photographer[name]()
}

// Sample the same small area on either side of the mouth while reversing the sun.
function cheeks(key) {
  const ctx = document.createElement('canvas').getContext('2d', { willReadFrequently: true })
  ctx.canvas.width = ctx.canvas.height = 800
  const sample = (light) => {
    ctx.drawImage(draw(key, { w: 800, h: 800, distance: 0, light, span: 200, y: 100 }), 0, 0)
    return [-1, 1].map((sign) => {
      const pixels = ctx.getImageData(400 + sign * 153 - 6, 4 * 148 - 6, 12, 12).data
      let total = 0
      for (let i = 1; i < pixels.length; i += 4) total += pixels[i]
      return Math.round(total / 144)
    })
  }
  return { day: sample('day'), reverse: sample('reverse') }
}

export async function runtime() {
  const report = {}
  for (const key of ['v1', 'v2', 'glb', 'raw']) {
    const { vrm, player, asset, mats } = await open(key)
    report[key] = {
      ...(vrm
        ? {
            bones: Object.keys(vrm.humanoid.humanBones),
            springs: vrm.springBoneManager?.joints.size ?? 0,
            expressions: Object.keys(vrm.expressionManager.expressionMap),
            takes: Object.keys(player.takes),
          }
        : { clips: asset.animations.map((a) => a.name) }),
      mtoon: Array.from(mats, (m) => ({
        name: m.name,
        shift: m.shadingShiftFactor,
        toony: m.shadingToonyFactor,
        outline: m.outlineWidthMode,
      })),
      cheekGreen: cheeks(key),
      calls: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
    }
  }
  const { vrm, player, root } = models.v2,
    glb = models.glb
  const mixer = new T.AnimationMixer(glb.root)
  const check = (model) =>
    model.traverse((o) => {
      if (
        !o.matrixWorld.elements.every(Number.isFinite) ||
        o.morphTargetInfluences?.some((x) => !Number.isFinite(x))
      )
        throw Error('Invalid transform or expression on ' + o.name)
    })
  report.framesPerFormat = 0
  for (const [name, take] of Object.entries(player.takes)) {
    const clip = T.AnimationClip.findByName(glb.asset.animations, name)
    if (!clip || Math.round(clip.duration * player.fps) !== take.frames)
      throw Error('Missing or short clip ' + name)
    mixer.stopAllAction()
    const action = mixer.clipAction(clip).setLoop(T.LoopOnce, 1)
    action.clampWhenFinished = true
    action.play()
    for (let i = 0; i <= take.frames; i++) {
      const t = i / player.fps
      player.seek(name, t)
      if (player.tablet.visible !== (name === 'Tablet')) throw Error('Tablet visibility')
      mixer.setTime(t)
      glb.root.updateMatrixWorld(true)
      check(root)
      check(glb.root)
      report.framesPerFormat++
    }
  }
  player.release()
  const em = vrm.expressionManager
  for (const name of report.v2.expressions) {
    em.resetValues()
    em.setValue(name, 1)
    em.update()
    let active = false
    root.traverse((o) => {
      if (o.morphTargetInfluences?.some((x) => x > 0.9)) active = true
    })
    if (!active) throw Error('Inactive expression ' + name)
  }
  player.release()
  return report
}

export async function benchmark(count, warmup) {
  const w = 1080,
    h = 1920,
    gl = renderer.getContext()
  const debug = gl.getExtension('WEBGL_debug_renderer_info')
  const gpu = gl.getParameter(debug?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER)
  for (const k of versions) await open(k)
  const tests = {}
  for (const light of ['day', 'cabin']) {
    const cam = {
      w,
      h,
      light,
      take: 'Talk',
      span: 445,
      y: 152,
      z: 28,
      yaw: light === 'day' ? 8 : -28,
      distance: 795,
    }
    const samples = { v1: [], v2: [] }
    for (let i = -warmup; i < count; i++) {
      cam.time = (i + warmup) / 30
      for (const k of i % 2 ? ['v2', 'v1'] : versions) {
        const start = performance.now()
        const image = draw(k, cam).toDataURL('image/jpeg', 0.975)
        const elapsed = performance.now() - start
        if (image.length < 4000) throw Error('Blank JPEG')
        if (i >= 0) samples[k].push(+elapsed.toFixed(2))
      }
    }
    tests[light] = { take: 'Talk', first: warmup, fps: 30, ...samples }
  }
  return {
    w,
    h,
    gpu,
    three: T.REVISION,
    format: 'Pose + WebGL + JPEG 0.975 toDataURL',
    count,
    warmupPerVersion: warmup,
    tests,
  }
}
