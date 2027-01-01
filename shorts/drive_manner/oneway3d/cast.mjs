import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { kowamotePlayer } from '../cpp_avatar/kowamote/player.mjs'
import { belt } from '../cars3d/pose.js'
import { fastened } from '../merge3d/luxury_driver.mjs'
import { ease, cues } from './motion.mjs'

const file = (p) => new URL('../cpp_avatar/' + p, import.meta.url).href
async function load(path) {
  const a = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(file(path))
  a.scene.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  return a
}
function seat(car, actor, web, name) {
  const g = new T.Group()
  g.name = name
  g.add(actor, web)
  car.add(g)
  return g
}
const blink = (t, list) => Math.max(...list.map((b) => 1 - ease(Math.abs(t - b), 0.015, 0.103)))

export async function kanamori(car) {
  const [asset, { poses }] = await Promise.all([
    load(globalThis.KANAMORI ?? 'kanamori/out/kanamori_v2.vrm'),
    fetch(file('kanamori/out/poses.json')).then((r) => r.json()),
  ])
  const actor = asset.scene,
    vrm = asset.userData.vrm,
    joint = (k) => actor.getObjectByName(k)
  vrm.update(0)
  // Retain the checked foot and wrist positions from cars3d/pose.js.
  for (const [name, p] of Object.entries(poses.drive.bones)) joint(name).quaternion.fromArray(p.rotation)
  for (const side of ['right', 'left']) {
    const s = side === 'right' ? -1 : 1
    const thigh = joint(side + 'UpperLeg')
    thigh.rotation.set(-1.856, 0, 0.033 * s)
    const tibia = new T.Quaternion().setFromEuler(new T.Euler(-0.695, 0, 0.025 * s))
    joint(side + 'LowerLeg')
      .quaternion.copy(thigh.quaternion)
      .invert()
      .multiply(tibia)
    joint(side + 'Foot')
      .quaternion.copy(tibia)
      .invert()
      .multiply(new T.Quaternion().setFromEuler(new T.Euler(-0.14, 0.049 * s, 0)))
  }
  actor.position.fromArray(car.userData.driver_hip).sub(joint('hips').position)
  const group = seat(car, actor, belt(car.userData, true), 'Kanamori')
  const head = joint('head'),
    neck = joint('neck'),
    h = head.rotation.clone(),
    n = neck.rotation.clone()
  const em = vrm.expressionManager
  function pose(s, face = {}) {
    const t = s.seconds,
      shake = ease(t, 8.35, 8.63),
      gaze = s.turnHead
    const b = blink(t, [2.43, 7.97, 10.4, 15.6, 17.56, 19.76, 22.73, 26.3, 31.28, 35.44, 41.7, 47.8, 53.48])
    const bow = ease(t, 16.45, 16.7) - ease(t, 16.76, 17.1) + (ease(t, 17.2, 17.45) - ease(t, 17.52, 17.94))
    head.rotation.copy(h)
    neck.rotation.copy(n)
    head.rotation.y +=
      0.74 * gaze + 0.31 * (ease(t, 1.23, 2.04) - ease(t, 4.34, 5.62)) + 0.018 * shake * Math.sin(19 * t)
    neck.rotation.y += 0.58 * gaze
    head.rotation.x += 0.045 * shake + 0.18 * bow - 0.067 * gaze
    neck.rotation.x += 0.13 * bow
    em.resetValues()
    const values = {
      blink: b,
      happy: (1 - shake) * 0.62,
      surprised: shake * (1 - ease(t, 12, 17) * 0.63),
      sad: shake * ease(t, 10.81, 17) * 0.59,
      lookLeft: 0.92 * gaze,
      ...face,
    }
    for (const [k, v] of Object.entries(values)) em.setValue(k, v)
    em.update()
  }
  return { group, actor, pose, vrm }
}

// Blend upper-body tracks in the SAME skeleton. No standing root translation or
// leg rotation is allowed into the seat. The two hands uncross at different times.
export async function kowamote(car) {
  const asset = await load('kowamote/out/kowamote_v1.vrm')
  const actor = asset.scene,
    player = kowamotePlayer(asset)
  const { humanoid, expressionManager: em } = player.vrm
  const bone = (k) => humanoid.getNormalizedBoneNode(k)
  const group = seat(car, actor, fastened(car.userData), 'Kowamote')
  const web = group.getObjectByName('DriverBelt')
  const bones = Object.keys(humanoid.normalizedHumanBones)
  const capture = () => Object.fromEntries(bones.map((k) => [k, bone(k).quaternion.clone()]))
  player.seek('Drive', 0)
  const drive = capture(),
    hip = bone('hips').position.clone()
  player.seek('FoldArms', 2.29)
  const folded = capture()
  const straps = []
  for (const obj of web.children.slice(0, 3)) {
    const p = obj.geometry.attributes.position
    straps.push([p, p.array.slice()])
    obj.frustumCulled = false
  }
  function pose(s, face = {}) {
    const t = s.seconds,
      lean = s.lean,
      g = s.glasses
    // Carry the precise index-finger trajectory with the LowerGlasses take.
    const time = 0.97 + Math.min(0.68, Math.max(0, t - 32.25))
    if (g > 0) player.seek('LowerGlasses', time)
    else player.seek('Drive', 0)
    const target = g > 0 ? capture() : drive
    const glasses = g === 1 ? em.getValue('lowerGlasses') : s.lower
    bone('hips').position.copy(hip)
    bone('hips').position.x -= 0.064 * lean
    bone('hips').position.y += 0.101 * lean * lean
    for (const name of bones) {
      const q = bone(name).quaternion.copy(drive[name])
      const upper = /^(right|left)(?!.*(Leg|Foot|Toes))/.test(name)
      if (upper) {
        const f = s.fold
        q.slerp(folded[name], f)
        if (name.startsWith('right')) q.slerp(target[name], g)
      }
      if (name === 'head' || name === 'neck') q.slerp(folded[name], s.fold).slerp(target[name], g)
    }
    // Move the shoulders towards the lowered glass. Counter-roll the head to
    // keep the glasses near level, and turn towards the opposing driver.
    bone('spine').rotation.z += 0.733 * lean
    bone('spine').rotation.x += 0.116 * lean
    bone('chest').rotation.z += 0.251 * lean
    bone('neck').rotation.z -= 0.217 * lean
    bone('head').rotation.z -= 0.541 * lean
    bone('head').rotation.y -= 0.26 * lean
    bone('head').rotation.x -= 0.119 * lean + 0.157 * s.chin
    bone('rightUpperArm').rotation.z -= 0.45 * lean
    // A small shoulder turn keeps the index fingertip on the outer rim in the seat.
    if (g)
      bone('rightUpperArm').quaternion.premultiply(
        new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), 0.021 * g),
      )
    bone('leftUpperArm').rotation.z -= 0.39 * lean
    for (const [p, rest] of straps) {
      for (let i = 0; i < p.count; i++) {
        const v = rest[i * 3 + 1],
          z = rest[i * 3 + 2]
        const d = lean * ease(v, 0.04, 0.64) * ease(z, -0.39, -0.1)
        p.setXYZ(i, Math.max(-0.366, rest[i * 3] - 0.377 * d), v - 0.284 * d, z + 0.094 * d)
      }
      p.needsUpdate = true
    }
    em.resetValues()
    const b = blink(t, [9.82, 11.39, 15.83, 18.7, 24.54, 29.8, 34.16, 39.29, 44.02, 49.46])
    const values = {
      angry: (0.18 + 0.69 * ease(t, 10.36, 12.76)) * (1 - b),
      blink: b,
      lookDown: 0.34 * s.fold,
      lowerGlasses: glasses,
      ...face,
    }
    for (const [name, value] of Object.entries(values)) em.setValue(name, value)
    player.vrm.update(0)
  }
  return { group, actor, player, pose }
}
