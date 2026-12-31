import { kneeling } from './kneel.mjs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'

export const poses = ['raise', 'spread', 'hips', 'point', 'walk', 'seiza']
const V = (...v) => new T.Vector3(...v)
const Q = () => new T.Quaternion()

export async function shrine(name) {
  return loadActor(name, 'v1')
}

export async function loadActor(name, version, shape) {
  const v2 = !!shape
  const asset = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('./out/' + name + '_' + version + '.vrm', import.meta.url).href)
  const vrm = asset.userData.vrm,
    actor = asset.scene,
    em = vrm.expressionManager
  const bone = (k) => vrm.humanoid.getRawBoneNode(k)
  vrm.humanoid.autoUpdateHumanBones = false
  const shaku = actor.getObjectByName('Shaku')
  // The baton shares its unlit material with the robes. Only fade the prop.
  const baton = shaku?.material
  const fading = baton?.clone()
  if (fading) {
    fading.transparent = true
    fading.toneMapped = false
  }
  const cloth = []
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    for (const m of [o.material].flat()) m.toneMapped = false
    if (
      o.morphTargetDictionary &&
      ('Fold' in o.morphTargetDictionary || 'Seiza' in o.morphTargetDictionary)
    )
      cloth.push(o)
  })
  function drape(left, right, kneel) {
    for (const o of cloth)
      o.morphTargetInfluences[0] =
        o.name === 'LeftSode' ? left : o.name === 'RightSode' ? right : kneel
  }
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
  const correct = kneeling(actor, bone, cloth)
  const cache = new Map()
  const shoulders = {}
  for (const side of ['left', 'right']) {
    const p = V()
    for (let joint = bone(side + 'UpperArm'); joint !== bone('hips').parent; joint = joint.parent)
      p.add(joint.position)
    shoulders[side] = p
  }
  function snapshot(key, hold = !!shaku && key === 'stand') {
    const id = key + Boolean(hold)
    if (cache.has(id)) return cache.get(id)
    if (!['stand', 'T', ...poses].includes(key)) throw Error('Unknown pose ' + key)
    bone('hips').position.copy(base)
    bone('hips').traverse((o) => {
      if (o.isBone) o.quaternion.identity()
    })
    const sit = key === 'seiza'
    const folds = []
    for (const s of [1, -1]) {
      const part = (k) => bone((s === 1 ? 'left' : 'right') + k)
      const arm = part('UpperArm'),
        fore = part('LowerArm'),
        hand = part('Hand')
      const pointing = s === -1 && key === 'point'
      const grip = s === -1 && !!shaku && hold
      function reach(target, pole, direction, up) {
        const d = target
            .sub(v2 ? shoulders[s > 0 ? 'left' : 'right'] : V(s * 0.1624, 1.36837, -0.0113))
            .clone(),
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
      let fold = 1
      arm.rotation.set(-0.02, -s * 0.055, -s * (v2 ? 1.23 : 1.34), 'ZXY')
      fore.rotation.set(0, -s * 0.15, -s * (v2 ? 0.145 : 0.13))
      if (grip) {
        reach(V(-0.172, 1.135, 0.221), V(-0.64, -1, -0.35), V(0.36, 0.21, 1), V(-1, 0, 0.36))
        fold = 0.45
      } else if (key === 'spread' || key === 'raise') {
        arm.rotation.set(0, -s * 0.1, s * (key === 'raise' ? 0.97 : 0.025), 'ZYX')
        fore.rotation.set(0, -s * 0.07, s * (key === 'raise' ? 0.12 : -0.08))
        fold = 0
      } else if (pointing) {
        arm.rotation.set(0, 1.05, 0.22, 'YZX')
        fore.rotation.set(0, 0.22, 0.05)
        hand.rotation.x = -1.1
        fold = 0.14
      } else if (key === 'hips') {
        reach(
          v2 ? V(s * 0.171, 1.097, 0.074) : V(s * 0.196, 1.105, 0.071),
          V(s, 0, -0.48),
          V(-s * 0.52, -0.66, 0.65),
          V(s, -0.1, 0.82),
        )
        fold = 0.81
      } else if (key === 'walk') {
        arm.rotation.x = s * 0.27
        fore.rotation.y = -s * 0.11
        part('UpperLeg').rotation.x = s * 0.29
        part('LowerLeg').rotation.x = s > 0 ? 0.14 : 0.055
        part('Foot').rotation.x = s > 0 ? -0.26 : 0.24
      } else if (sit) {
        reach(
          v2 ? V(s * 0.13, 0.968, 0.221) : V(s * 0.137, 0.956, 0.196),
          V(s * (v2 ? 2.65 : 0.58), -1, -0.8),
          V(-s * 0.23, -0.537, 1),
          V(0, 1, 0),
        )
        part('UpperLeg').rotation.x = -1.15
        part('LowerLeg').rotation.x = 2.63
        part('Foot').rotation.x = 1.73
        fold = 0.93
      } else if (key === 'T') {
        arm.quaternion.identity()
        fore.quaternion.identity()
        fold = 0
      }
      folds.push(fold)
      if (v2 && key !== 'T') {
        shape(
          bone,
          s > 0 ? 'left' : 'right',
          pointing
            ? 'point'
            : key === 'raise' || key === 'spread'
              ? 'open'
              : key === 'stand' || key === 'walk'
                ? 'soft'
                : 'cover',
        )
        continue
      }
      for (const digit of ['Index', 'Middle', 'Ring', 'Little']) {
        const curl = pointing
          ? digit === 'Index'
            ? 0
            : 1.32
          : grip
            ? 1.18
            : key === 'T'
              ? 0
              : 0.12
        for (const [i, ph] of ['Proximal', 'Intermediate', 'Distal'].entries())
          part(digit + ph).rotation.z = -s * curl * [0.92, 1, 0.68][i]
      }
      if (grip || pointing) {
        part('ThumbMetacarpal').rotation.set(0.49, 0.23 * s, -0.78 * s, 'ZXY')
        part('ThumbProximal').rotation.z = -0.32 * s
        part('ThumbDistal').rotation.y = -0.41 * s
      }
    }
    if (sit) bone('hips').position.y -= 0.688
    if (key === 'walk') bone('hips').position.y -= 0.026
    const data = {
      q: joints.map((o) => o.quaternion.clone()),
      p: bone('hips').position.clone(),
      cloth: [...folds, +sit],
      hold,
    }
    cache.set(id, data)
    return data
  }
  function play(a, b, t, face) {
    joints.forEach((o, i) => o.quaternion.slerpQuaternions(a.q[i], b.q[i], t))
    bone('hips').position.lerpVectors(a.p, b.p, t)
    if (shaku) {
      const grip = T.MathUtils.lerp(+a.hold, +b.hold, t)
      fading.opacity = T.MathUtils.smoothstep(grip, 0.75, 1)
      shaku.visible = grip > 0.75
      shaku.material = grip > 0 && grip < 1 ? fading : baton
    }
    drape(...a.cloth.map((v, i) => T.MathUtils.lerp(v, b.cloth[i], t)))
    correct(T.MathUtils.lerp(a.cloth[2], b.cloth[2], t))
    em.resetValues()
    for (const [k, v] of Object.entries(face)) em.setValue(k, v)
    vrm.update(0)
    actor.updateMatrixWorld(true)
  }
  function pose(key = 'stand', face = {}, hold) {
    const a = snapshot(key, hold)
    play(a, a, 0, face)
  }
  function blend(from, to, t, face = {}) {
    // Plant both feet before lowering the hips.
    if ([from, to].includes('walk') && [from, to].includes('seiza')) {
      const u = from === 'walk' ? t : 1 - t
      const ready = snapshot('stand', false)
      if (u < 0.28) return play(snapshot('walk'), ready, T.MathUtils.smoothstep(u, 0, 0.28), face)
      return play(ready, snapshot('seiza'), T.MathUtils.smoothstep(u, 0.28, 1), face)
    }
    play(snapshot(from), snapshot(to), T.MathUtils.smoothstep(t, 0, 1), face)
  }
  pose()
  return { vrm, actor, bone, pose, blend, drape, shaku }
}
