import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { galmomPlayer } from '../galmom/player.mjs'
import { plan, legs } from '../../omairi3d/gait.mjs'
import { webbing } from './belt.mjs'
import { tailor } from './drape.mjs'

export const poses = ['stand', 'hips', 'fold', 'selfie', 'point', 'raise', 'walk', 'drive', 'lean']
const V = (...a) => new T.Vector3(...a),
  Q = () => new T.Quaternion()
const side = (s) => (s > 0 ? 'left' : 'right')
function frame(x, y) {
  x.normalize()
  const z = x.clone().cross(y).normalize()
  return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, z.clone().cross(x), z))
}

export async function kimonoKirara({ belt = true } = {}) {
  const asset = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('./out/kirara_kimono_v1.vrm', import.meta.url).href)
  const actor = asset.scene,
    player = galmomPlayer(asset),
    vrm = player.vrm,
    em = vrm.expressionManager
  const bone = (k) => vrm.humanoid.getRawBoneNode(k),
    joints = Object.keys(vrm.humanoid.rawHumanBones).map(bone)
  actor.traverse((o) => {
    if (o.isMesh) {
      o.material.toneMapped = false
      if (o.material.map) o.material.map.anisotropy = 4
    }
  })
  const hip = bone('hips'),
    rest = hip.position.clone(),
    gait = legs(actor, bone)
  const drape = tailor(actor, bone),
    harness = webbing(actor)
  function local(o) {
    return actor.worldToLocal(o.getWorldPosition(V()))
  }
  function rotation(o) {
    return actor.getWorldQuaternion(Q()).invert().multiply(o.getWorldQuaternion(Q()))
  }
  function reach(s, w, pole, forward, thumb) {
    const arm = bone(side(s) + 'UpperArm'),
      fore = bone(side(s) + 'LowerArm'),
      hand = bone(side(s) + 'Hand')
    const v = w.clone().sub(local(arm)),
      a = fore.position.length(),
      b = hand.position.length(),
      d = Math.min(v.length(), a + b - 0.00001)
    v.normalize()
    const l = (a * a - b * b + d * d) / (2 * d)
    const u = v
      .clone()
      .multiplyScalar(l)
      .addScaledVector(
        pole.addScaledVector(v, -pole.dot(v)).normalize(),
        Math.sqrt(Math.max(0, a * a - l * l)),
      )
    const f = v.multiplyScalar(d).sub(u)
    const normal = u.clone().cross(f).normalize().multiplyScalar(-s)
    const qa = frame(u.multiplyScalar(s), normal),
      qb = frame(f.multiplyScalar(s), normal)
    arm.quaternion.copy(rotation(arm.parent).invert().multiply(qa))
    fore.quaternion.copy(qa.invert().multiply(qb))
    const x = forward.isQuaternion ? null : forward.multiplyScalar(s)
    hand.quaternion.copy(qb.invert().multiply(x ? frame(x, thumb.cross(x)) : forward))
  }
  const cache = new Map()
  function snapshot(name) {
    if (cache.has(name)) return cache.get(name)
    if (!poses.includes(name) && name !== 'T') throw Error('Unknown pose ' + name)
    const sit = name === 'drive' || name === 'lean'
    vrm.humanoid.autoUpdateHumanBones = true
    player.seek(
      sit ? 'Drive' : name === 'point' ? 'Point' : name === 'selfie' ? 'Phone' : 'Rant',
      sit || !['point', 'selfie'].includes(name) ? 0 : 1.12,
    )
    vrm.humanoid.autoUpdateHumanBones = false
    if (name === 'T') for (const b of joints) b.quaternion.identity()
    if (!sit) hip.position.copy(rest)
    if (name === 'fold') bone('head').rotation.set(-0.08, 0.26, 0.09)
    if (name === 'selfie') {
      bone('chest').rotation.set(0, -0.08, 0)
      bone('neck').rotation.set(-0.04, -0.11, 0)
      bone('head').rotation.set(-0.09, -0.24, -0.1)
    }
    for (const s of [1, -1]) {
      const part = (k) => bone(side(s) + k)
      if (!sit && name !== 'T') {
        if (name === 'fold') {
          part('Shoulder').rotation.y = -s * 0.36
          reach(
            s,
            V(-s * 0.066, s > 0 ? 0.974 : 1.106, s > 0 ? 0.274 : 0.249),
            V(s * 0.66, -1, 0.49),
            V(-s, 0.25, -0.32),
            V(0, 1, 0),
          )
        } else if (name === 'hips' || (s > 0 && ['selfie', 'point'].includes(name))) {
          reach(s, V(s * 0.19, 0.997, 0.103), V(s, 0, -0.47), V(-s * 0.61, -0.48, 0.63), V(0, 1, 0.22))
        } else if (name === 'selfie' && s < 0) {
          reach(s, V(-0.237, 1.407, 0.322), V(-0.6, -1, -0.12), V(0.82, 0.12, 0.47), V(-0.26, 1, 0.14))
        } else if (name === 'raise') {
          reach(
            s,
            V(s * 0.398, 1.482, 0.096),
            V(s * 0.9, -0.49, -0.7),
            V(s * 0.33, 1, 0.27),
            V(-s, 0.3, 0),
          )
          for (const [j, d] of ['Index', 'Middle', 'Ring', 'Little'].entries()) {
            for (const k of ['Proximal', 'Intermediate', 'Distal'])
              part(d + k).rotation.set(0, 0, -s * 0.056)
            part(d + 'Proximal').rotation.y = (j - 1.5) * s * 0.16
          }
        } else if (name !== 'point') {
          part('UpperArm').rotation.set(-0.07, 0, -s * 1.26, 'XYZ')
          part('LowerArm').rotation.set(0, -s * 0.23, -s * 0.13)
          part('Hand').rotation.set(-s * 0.36, 0, -s * 0.06)
        }
        if (name === 'walk') {
          part('UpperLeg').rotation.x = -s * 0.225 - 0.14
          part('LowerLeg').rotation.x = 0.28
          part('Foot').rotation.x = s * 0.225 - 0.14
          hip.position.y = rest.y - 0.026
        }
      }
    }
    const data = {
      p: hip.position.clone(),
      q: joints.map((o) => o.quaternion.clone()),
      sit: +sit,
      lean: +(name === 'lean'),
      phone: +(name === 'selfie'),
      fold: +(name === 'fold'),
      raise: +(name === 'raise'),
    }
    cache.set(name, data)
    return data
  }
  let state = { sit: 0, fold: 0 }
  function refit() {
    actor.updateWorldMatrix(true, true)
    drape(state)
    harness(belt && actor.parent?.name === 'Car' && state.sit === 1, hip, state.lean)
    actor.updateMatrixWorld(true)
  }
  function play(a, b, t, face) {
    // In cut 24 the lower forearm clears the top sleeve before crossing.
    const cross = a.raise * b.fold - a.fold * b.raise
    joints.forEach((o, i) => {
      const delay = o.name.startsWith('left') ? 0.42 : o.name.startsWith('right') ? -0.14 : 0
      o.quaternion.slerpQuaternions(a.q[i], b.q[i], t + cross * delay * t * (1 - t))
    })
    hip.position.lerpVectors(a.p, b.p, t)
    const value = (k) => T.MathUtils.lerp(a[k], b[k], t)
    state = { sit: value('sit'), fold: value('fold'), lean: value('lean') }
    const lean = value('lean')
    if (lean) {
      const grips = [1, -1].map((s) => {
        const h = bone(side(s) + 'Hand')
        return [s, local(h), V(s * (0.25 + 0.28 * lean), -1, -0.22 + 0.05 * lean), rotation(h)]
      })
      bone('spine').rotation.x += 0.265 * lean
      bone('chest').rotation.x += 0.18 * lean
      bone('neck').rotation.x -= 0.19 * lean
      bone('head').rotation.x -= 0.19 * lean
      for (const args of grips) reach(...args)
    }
    em.resetValues()
    for (const [k, v] of Object.entries({ phone: value('phone'), ...face })) em.setValue(k, v)
    vrm.update(0)
    refit()
  }
  function pose(key = 'stand', face = {}) {
    const a = snapshot(key)
    play(a, a, 0, face)
  }
  function blend(from, to, t, face = {}) {
    play(snapshot(from), snapshot(to), T.MathUtils.smoothstep(t, 0, 1), face)
  }
  function walk(time, start, distance, speed, face = {}) {
    const p = plan(time, start, distance, speed, 0.34)
    pose('stand', face)
    gait.step(p, { arms: 0.53, height: 0.78 })
    refit()
    return p
  }
  pose()
  return { actor, vrm, bone, pose, blend, walk, refit }
}
