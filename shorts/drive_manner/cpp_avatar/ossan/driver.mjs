import * as T from 'three'
import { load } from '../../sa3d/look.mjs'
import { reach } from '../../dm006/film/props.mjs'
import { fastened } from '../../merge3d/luxury_driver.mjs'
import { liveBelt } from '../live_belt.mjs'

export const file = new URL('./out/sorikomi_v1.vrm', import.meta.url).href

// Input and targets are in the Car node's own coordinates, including after the car turns.
export async function sorikomi(car) {
  const asset = await load(file),
    actor = asset.scene,
    vrm = asset.userData.vrm
  const b = (key) => actor.getObjectByName(key)
  const spec = car.userData,
    hip = spec.driver_hip
  const group = new T.Group(),
    web = fastened(spec)
  group.name = 'Sorikomi'
  group.add(actor, web)
  car.add(group)
  vrm.update(0)
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  actor.position.fromArray(hip).sub(b('hips').position)
  for (const [side, s] of [
    ['right', -1],
    ['left', 1],
  ]) {
    b(side + 'UpperLeg').rotation.set(-2.1, -s * 0.018, 0.019 * s)
    b(side + 'LowerLeg').rotation.set(1.04, 0, 0)
    b(side + 'Foot').rotation.set(0.88, 0.07 * s, 0)
  }
  const center = new T.Vector3(...spec.steering_center)
  const axis = new T.Vector3(...spec.steering_axis).normalize()
  const across = new T.Vector3(1, 0, 0)
  const up = axis.clone().cross(across).normalize()
  const belt = liveBelt(car, actor, hip, web, {
    A: [-0.194, 0.607, -0.106],
    B: [0.287, 0.037, 0.06],
    D: [-0.302, 0.74, -0.45],
    meshes: /Raglan|Two.?tone|Silver|Joggers|clavicles/i,
    lift: 0.005,
  })
  // The rim is curved across the palm. The little finger has the shortest reach.
  const curls = {
    Index: [0.584, 1.456, 0.5968],
    Middle: [0.784, 1.456, 0.6168],
    Ring: [0.584, 1.456, 0.9168],
    Little: [0.484, 1.256, 0.8168],
  }
  function grip(angle = 0) {
    for (const [side, s] of [
      ['right', -1],
      ['left', 1],
    ]) {
      const a = 0.36 + s * angle
      const normal = across
        .clone()
        .multiplyScalar(s * Math.cos(a))
        .addScaledVector(up, Math.sin(a))
      const tangent = up
        .clone()
        .multiplyScalar(Math.cos(a))
        .addScaledVector(across, -s * Math.sin(a))
      const wrist = center
        .clone()
        .addScaledVector(normal, spec.steering_radius + 0.036)
        .addScaledVector(axis, -0.065)
      reach(
        actor,
        car,
        side,
        wrist.toArray(),
        [0.72 * s, -1, -0.3],
        axis.toArray(),
        tangent.toArray(),
        1.12,
      )
      for (const [digit, bends] of Object.entries(curls)) {
        for (const [i, joint] of ['Proximal', 'Intermediate', 'Distal'].entries()) {
          b(side + digit + joint).rotation.z = -s * bends[i]
        }
      }
      b(side + 'ThumbMetacarpal').rotation.set(-0.85, 0.25 * s, -0.82 * s)
      b(side + 'ThumbProximal').rotation.set(-0.21, 0.69 * s, -0.57 * s)
      b(side + 'ThumbDistal').rotation.z = -0.22 * s
    }
  }
  function fit() {
    car.updateWorldMatrix(true, false)
    group.updateMatrixWorld(true)
    belt.fit()
  }
  function pose({ turnHead = 0, lean = 0, steer = 0, pitch = 0 } = {}, face = {}) {
    b('spine').rotation.x = 0.035 + 0.62 * lean
    b('chest').rotation.x = 0.018 + 0.38 * lean
    b('neck').rotation.y = 0.32 * turnHead
    b('head').rotation.set(-0.16 + pitch, 0.68 * turnHead, 0)
    car.updateWorldMatrix(true, false)
    group.updateMatrixWorld(true)
    grip(steer)
    const em = vrm.expressionManager
    em.resetValues()
    for (const [k, v] of Object.entries(face)) em.setValue(k, v)
    em.update()
    fit()
  }
  pose()
  return { actor, group, vrm, pose, grip, belt, fit }
}
export { sorikomi as driver }
