import { applyLook } from '../v8/look/look.mjs'
import { applyShape } from '../v7hands/shapes.mjs'
import { stride, hem, sleeves } from './motion.mjs'
import { plan } from '../../omairi3d/gait.mjs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'

export const poses = ['stand', 'fold', 'walk', 'bow', 'point', 'cover', 'spread']
const V = (...xyz) => new T.Vector3(...xyz),
  Q = () => new T.Quaternion()
export async function kimonoMinase() {
  const asset = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('./out/minase_kimono_v1.vrm', import.meta.url).href)
  const vrm = asset.userData.vrm,
    actor = asset.scene,
    em = vrm.expressionManager
  const bone = (k) => vrm.humanoid.getRawBoneNode(k)
  vrm.humanoid.autoUpdateHumanBones = false

  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  function frame(x, y) {
    x.normalize()
    const z = V().crossVectors(x, y).normalize()
    return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, V().crossVectors(z, x), z))
  }
  const base = bone('hips').position.clone()
  const joints = []
  bone('hips').traverse((o) => {
    if (o.isBone) joints.push(o)
  })
  const cache = new Map()
  const shoulders = {}
  for (const side of ['left', 'right']) {
    const p = V()
    for (let joint = bone(side + 'UpperArm'); joint !== bone('hips').parent; joint = joint.parent)
      p.add(joint.position)
    shoulders[side] = p
  }

  function snapshot(key) {
    if (cache.has(key)) return cache.get(key)
    if (![...poses, 'T', 'lift'].includes(key)) throw Error('Unknown pose ' + key)
    bone('hips').position.copy(base)
    joints.forEach((o) => o.quaternion.identity())

    for (const s of [1, -1]) {
      const part = (k) => bone((s === 1 ? 'left' : 'right') + k)
      const arm = part('UpperArm'),
        fore = part('LowerArm'),
        hand = part('Hand')
      const pointing = s === -1 && key === 'point'
      function reach(target, pole, direction, up) {
        const d = target.sub(shoulders[s > 0 ? 'left' : 'right']).clone(),
          len = d.length()
        const a = fore.position.length(),
          b = hand.position.length()
        d.normalize()
        pole.addScaledVector(d, -pole.dot(d)).normalize()
        const along = (a * a - b * b + len * len) / (2 * len)
        const elbow = d
          .clone()
          .multiplyScalar(along)
          .addScaledVector(pole, Math.sqrt(Math.max(0, a * a - along * along)))
        const forearm = target.sub(elbow)
        const qa = frame(elbow.multiplyScalar(s), V(0, 1, -0.25))
        const qb = frame(forearm.multiplyScalar(s), V(0, 1, 0))
        arm.quaternion.copy(qa)
        fore.quaternion.copy(qa.invert()).multiply(qb)
        hand.quaternion.copy(qb.invert()).multiply(frame(direction.multiplyScalar(s), up))
      }

      arm.rotation.set(-0.02, -s * 0.055, -s * 1.18, 'ZXY')
      fore.rotation.set(0, -s * 0.235, -s * 0.155)

      if (key === 'fold' || key === 'bow') {
        reach(
          V(s * 0.087, 1.012 + s * 0.015, 0.255 + s * 0.019),
          V(s * 1.5, -1, -0.1),
          V(-s, -0.51, 0.12),
          V(-s * 0.15, 0.18, 1),
        )
      } else if (key === 'lift') {
        reach(
          V(s * 0.145, 1.191, 0.316),
          V(s * 0.96, -1, 0.1),
          V(-s * 0.51, 0.69, 0.51),
          V(s * 0.2, -0.4, 1),
        )
      } else if (key === 'cover') {
        reach(
          V(s * 0.091, 1.365, 0.168),
          V(s * 0.65, -1, 1),
          V(-s * 0.56, 0.8, -0.12),
          V(s * 0.28, 0.2, 1),
        )
      } else if (key === 'spread') {
        arm.rotation.set(0, -s * 0.1, s * 0.025, 'ZYX')
        fore.rotation.set(0, -s * 0.07, -s * 0.08)
      } else if (pointing) {
        arm.rotation.set(0, 1.05, 0.22, 'YZX')
        fore.rotation.set(0, 0.22, 0.05)
        hand.rotation.x = -1.1
      } else if (key === 'T') {
        arm.quaternion.identity()
        fore.quaternion.identity()
      }

      if (key !== 'T')
        applyShape(
          bone,
          s > 0 ? 'left' : 'right',
          pointing
            ? 'point'
            : key === 'spread'
              ? 'open'
              : ['fold', 'bow', 'cover'].includes(key)
                ? 'cover'
                : 'soft',
        )
    }
    if (key === 'bow') {
      bone('hips').rotation.x = 0.47
      for (const side of ['left', 'right']) bone(side + 'UpperLeg').rotation.x = -0.47
      bone('neck').rotation.x = 0.08
    }
    if (key === 'walk') step(plan(1.24, 0, 2.16, 0.81, 0.36))
    const state = { q: joints.map((o) => o.quaternion.clone()), p: bone('hips').position.clone() }
    cache.set(key, state)
    return state
  }
  const kinchaku = actor.getObjectByName('Kinchaku')
  kinchaku.visible = false
  function bag(hold = true) {
    kinchaku.visible = hold
    applyShape(bone, 'right', hold ? 'fist' : 'soft')
    drape()
  }
  const step = stride(actor, bone),
    adjustHem = hem(actor, bone),
    adjustSleeves = sleeves(actor, bone)
  let state
  function drape() {
    actor.updateMatrixWorld(true)
    if (kinchaku.visible) {
      const wrist = bone('rightHand'),
        grip = bone('rightMiddleProximal')
      const center = wrist.localToWorld(grip.position.clone().add(V(0, -0.021, 0)))
      kinchaku.position.copy(actor.worldToLocal(center))
      kinchaku.rotation.y = 1.34
      kinchaku.updateMatrixWorld(true)
    }
    adjustHem()
    adjustSleeves(...state)
  }
  function walk(P, face = {}) {
    pose('stand', face)
    step(P)
    drape()
    return P.d
  }
  function blend(from, to, u, face = {}) {
    const a = snapshot(from),
      b = snapshot(to),
      t = T.MathUtils.smoothstep(u, 0, 1)
    const lift =
      [from, to].includes('cover') && [from, to].some((k) => k === 'fold' || k === 'bow')
        ? snapshot('lift')
        : null
    joints.forEach((o, i) => {
      o.quaternion.slerpQuaternions(a.q[i], b.q[i], t)
      if (
        lift &&
        (o === bone('leftUpperArm') ||
          o === bone('rightUpperArm') ||
          o === bone('leftLowerArm') ||
          o === bone('rightLowerArm') ||
          o === bone('leftHand') ||
          o === bone('rightHand'))
      )
        o.quaternion.slerp(lift.q[i], Math.sin(t * Math.PI) ** 2)
    })
    if (lift) {
      for (const s of [-1, 1]) {
        const arm = bone((s > 0 ? 'left' : 'right') + 'UpperArm')
        arm.quaternion.premultiply(
          Q().setFromAxisAngle(V(0, 1, 0), s * 0.39 * Math.sin(Math.PI * t)),
        )
      }
    }
    bone('hips').position.lerpVectors(a.p, b.p, t)
    if (kinchaku.visible) applyShape(bone, 'right', 'fist')
    state = [from, to, t]
    em.resetValues()
    for (const [k, v] of Object.entries(face)) em.setValue(k, v)
    vrm.update(0)
    drape()
  }
  function pose(key = 'stand', face = {}) {
    blend(key, key, 0, face)
  }
  pose()
  const { light } = applyLook(actor, { silk: true })
  light.uScene.value = 0.2
  light.uKeyC.value.set(1.62, 1.33, 1.14)
  light.uAmb.value.set(0.74, 0.62, 0.6)
  light.uRing.value = 1.4
  light.uBlush.value = 1.7
  light.uKeyD.value.set(-0.55, 0.85, 0.9).normalize()
  light.uSway.value = 0.26
  return { actor, bone, pose, blend, light, vrm, drape, walk, kinchaku, bag }
}
