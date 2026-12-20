import { kowamotePlayer } from './player.mjs'
import { showroom } from '../../merge3d/luxury_views.mjs'
import { contact } from '../../highway3d/studio.mjs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../v4/light.mjs'

const url = (path) => new URL(path, import.meta.url).href
const model = (path, vrm = true) => {
  const loader = new GLTFLoader()
  if (vrm) loader.register((p) => new VRMLoaderPlugin(p))
  return loader.loadAsync(url(path))
}
const poseData = async () => (await (await fetch(url('../kanamori/out/poses.json'))).json()).poses
function fixed(asset, pose, exp) {
  const vrm = asset.userData.vrm
  if (vrm) {
    vrm.humanoid.resetNormalizedPose()
    vrm.humanoid.setNormalizedPose(pose.bones)
    vrm.expressionManager.resetValues()
    for (const [k, v] of Object.entries(exp)) vrm.expressionManager.setValue(k, v)
    vrm.update(0)
  } else {
    for (const [key, b] of Object.entries(pose.bones))
      asset.scene.getObjectByName(key).quaternion.fromArray(b.rotation)
    asset.scene.traverse((o) => {
      if (o.morphTargetInfluences)
        for (const [k, i] of Object.entries(o.morphTargetDictionary)) {
          o.morphTargetInfluences[i] = exp[k] ?? (k.startsWith('blink') ? exp.blink : 0) ?? 0
        }
    })
  }
  asset.scene.updateMatrixWorld(true)
}

export async function proof(only, quick) {
  const test = only.includes('test'),
    thumb = only.includes('thumb')
  const actor = await model(
    test ? './.tmp/base.glb' : './out/kowamote_v1.' + (thumb ? 'glb' : 'vrm'),
    !test && !thumb,
  )
  if (only.includes('movie')) return (await import('./movie.mjs')).reel(actor)
  if (only.includes('verify')) {
    const { replay } = await import('./replay.mjs')
    const glb = await model('./out/kowamote_v1.glb', false)
    const car = await model('../../merge3d/out/luxury_sedan.glb', false)
    return replay(actor, glb, car.scene)
  }
  const poses = await poseData()
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.outputColorSpace = T.SRGBColorSpace
  const scene = new T.Scene()
  const sun = new T.DirectionalLight(),
    hemi = new T.HemisphereLight()
  illuminate(sun, hemi, 'day')
  scene.add(sun, sun.target, hemi, actor.scene)
  scene.background = new T.Color(0xe7e6e2)
  function portrait(name, angle, y, span, w = 1024, h = 980, aim = 0, elev = 0) {
    const offset = name === 'sitting' ? 0.375 : 0
    const aspect = w / h
    const cam = new T.OrthographicCamera(
      (-span * aspect) / 2,
      (span * aspect) / 2,
      span / 2,
      -span / 2,
      0.01,
      100,
    )
    cam.position.set(aim + 5 * Math.sin(angle), y + 5 * Math.sin(elev), offset + 5 * Math.cos(angle))
    cam.lookAt(aim, y, offset)
    renderer.setSize(w / (quick ? 2 : 1), h / (quick ? 2 : 1))
    renderer.render(scene, cam)
    return window.saveFrame(name, renderer.domElement.toDataURL(thumb ? 'image/png' : 'image/jpeg', 0.975))
  }
  const want = (name) => test || !only.length || only.includes(name)
  const still = async (name, exp = {}, angle = 0, y = 1.767, span = 0.452, w, h) => {
    if (!want(name)) return
    fixed(actor, poses.stand, exp)
    await portrait(name, angle, y, span, w, h)
  }
  if (thumb) return await still('thumb', { angry: 0.6, lowerGlasses: 1 }, -0.26, 1.748, 0.485, 512, 512)
  await still('neutral')
  await still('glare', { angry: 1 })
  await still('eyes', { angry: 0.93, lowerGlasses: 1 })
  await still('angle', { angry: 0.88, lowerGlasses: 1 }, -0.608)
  await still('profile', { angry: 0.66, lowerGlasses: 1 }, 1.571)
  await still('back', {}, -2.5)
  await still('blink', { lowerGlasses: 1, blink: 1 })
  await still('body', {}, 0, 0.99, 2.14, 950, 1900)
  await still('bodySide', {}, 1.57, 0.99, 2.14, 950, 1900)
  await still('bodyBack', {}, Math.PI, 0.99, 2.14, 950, 1900)
  for (const v of ['aa', 'ih', 'ou', 'ee', 'oh'])
    await still(v, { lowerGlasses: 1, [v]: 1, angry: 0.91 }, -0.067, 1.717, 0.31, 790, 860)
  if (test) return
  const player = kowamotePlayer(actor)
  const motion = async (
    name,
    clip,
    t,
    ang = 0,
    y = 1.42,
    span = 1.232,
    w = 1024,
    h = 1216,
    aim = 0,
    elev = 0,
  ) => {
    if (!want(name)) return
    player.seek(clip, t)
    await portrait(name, ang, y, span, w, h, aim, elev)
  }
  await motion('down', 'LookDown', 1.73, 0.21, 1.631, 0.739, 1080, 1210, 0, -0.08)
  await motion('fold1', 'FoldArms', 0.78)
  await motion('fold2', 'FoldArms', 1.2)
  await motion('fold', 'FoldArms', 1.95)
  await motion('foldSide', 'FoldArms', 1.95, -1.27)
  for (const [k, t] of [0.38, 0.67, 0.97, 1.22, 1.51, 2.34].entries())
    await motion('hand' + k, 'LowerGlasses', t, -0.18, 1.692, 0.634, 1130, 1084, -0.054, -0.06)
  await motion('handSide', 'LowerGlasses', 1.54, -1.46, 1.692, 0.631, 1100, 1084, -0.067)
  await motion('sitting', 'Drive', 0, -1.48, 0.799, 1.59, 1460, 1400, -0.22)
  await motion('driver', 'Drive', 0, -0.21, 0.799, 1.545, 1160, 1450, -0.439)
  if (['pair', 'contrast', 'twoFaces'].some(want)) {
    const other = await model('../kanamori/out/kanamori_v2.vrm')
    scene.add(other.scene)
    const ground = new T.Group()
    scene.add(ground)
    for (const x of [-0.508, 0.508]) {
      contact(ground, x, 0.069, 0.942, 0.65, 0, 0.31)
      for (const s of [-1, 1]) contact(ground, x + s * 0.194, 0.062, 0.264, 0.435, 0.001, 0.54)
    }
    actor.scene.position.x = 0.508
    other.scene.position.x = -0.508
    player.seek('LookDown', 1.62)
    fixed(other, poses.stand, {})
    if (want('pair')) await portrait('pair', 0, 0.99, 2.163, 1860, 1760, 0, 0.056)
    player.seek('FoldArms', 2.09, { lowerGlasses: 1 })
    fixed(other, poses.down, { surprised: 0.75, relaxed: 0.25 })
    if (want('contrast')) await portrait('contrast', 0, 0.99, 2.163, 1860, 1760, 0, 0.056)
    actor.scene.position.x = 0.353
    other.scene.position.x = -0.353
    other.scene.rotation.y = 0.12
    actor.scene.rotation.y = -0.12
    fixed(other, poses.stand, {})
    if (want('twoFaces')) await portrait('twoFaces', 0, 1.648, 0.845, 1880, 1100)
    actor.scene.position.x = 0
    actor.scene.rotation.y = 0
    scene.remove(other.scene, ground)
  }
  if (['cabin', 'exit0', 'exit1', 'exit2', 'exit3', 'exit4', 'exit5'].some(want)) {
    const { sedan, shot, drive } = await showroom(quick)
    const { fastened } = await import('../../merge3d/luxury_driver.mjs')
    const belt = fastened(drive.car.userData)
    sedan.add(actor.scene, belt)
    actor.scene.traverse((o) => {
      if (!o.isMesh) return
      o.frustumCulled = false
      o.castShadow = true
      for (const mat of [o.material].flat()) mat.toneMapped = false
    })
    if (want('cabin')) {
      player.seek('Drive', 0)
      await shot('cabin', [0.302, 1.134, 0.469], [-0.41, 0.978, 0.126], 69, 1500, 1070, true)
    }
    for (const [i, t] of [0, 1.32, 1.88, 2.53, 3.24, 4.36].entries()) {
      if (!want('exit' + i)) continue
      belt.visible = i === 0
      drive.door(player.seek('ExitCar', t))
      await shot('exit' + i, [-4.79, 1.35, -1.694], [-1.109, 0.96, 0.094], 38, 1450, 1050, true)
    }
  }
}
