import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { sit, belt } from '../cars3d/pose.js'
import { contact } from '../highway3d/studio.mjs'

const file = (name) => new URL('../cpp_avatar/' + name, import.meta.url)
const { smoothstep } = T.MathUtils
function setup(actor) {
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
}

async function seated(spec, van, poses) {
  const loader = new GLTFLoader().register((p) => new VRMLoaderPlugin(p))
  const asset = await loader.loadAsync(file(van ? 'kanamori/out/kanamori_v2.vrm' : 'out/minase_v4.vrm').href)
  const actor = asset.scene,
    joint = (k) => actor.getObjectByName(k)
  if (!van) await sit(asset, spec, false)
  else {
    // Same drive pose and footwell correction as DM-003, using the v2 rig.
    for (const [k, b] of Object.entries(poses.drive.bones)) joint(k).quaternion.fromArray(b.rotation)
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
    actor.position.fromArray(spec.driver_hip).sub(joint('hips').position)
  }
  setup(actor)
  const seat = new T.Group()
  seat.name = van ? 'Kanamori' : 'Minase'
  seat.add(actor, belt(spec, van))
  const rest = actor.position.clone()
  const rotations = Object.keys(poses.drive.bones).map((k) => [
    joint(k),
    joint(k).quaternion.clone(),
    poses.stand.bones[k].rotation,
  ])
  const face = []
  actor.traverse((o) => {
    if (!o.morphTargetDictionary) return
    for (const [key, i] of Object.entries(o.morphTargetDictionary))
      if (
        ['lookRight', 'lookLeft', 'angry', 'sad', 'happy', 'surprised', 'blinkLeft', 'blinkRight'].includes(
          key,
        )
      )
        face.push([o.morphTargetInfluences, key, i])
  })
  function pose(t, shock, outside) {
    if (actor.parent !== seat && !outside) seat.add(actor)
    actor.position.copy(rest)
    actor.rotation.set(0, 0, 0)
    for (const [bone, q, stand] of rotations) {
      if (outside) bone.quaternion.fromArray(stand)
      else bone.quaternion.copy(q)
    }
    const look = van
      ? smoothstep(t, 2.47, 3.74) * (1 - smoothstep(t, 5.96, 6.25))
      : smoothstep(t, 0, 1) * (1 - smoothstep(t, 5.14, 5.88))
    const blink = 1 - smoothstep(Math.abs(t - (van ? 6.14 : 5.02)), 0.029, 0.12)
    const head = joint('head')
    if (outside) {
      actor.rotation.y = -0.34
      actor.position.set(8.23, 0.007, 42.19)
      joint('spine').rotation.x += 0.09
      head.rotation.set(0.12, -0.03, -0.04)
    } else {
      head.rotation.y += (van ? 0.73 : -0.62) * look
      if (van) {
        head.rotation.x += 0.31 * shock
        joint('spine').rotation.x += 0.12 * shock
      }
    }
    const prepared = outside
      ? { sad: 0.76 }
      : van
        ? {
            lookLeft: 0.6 * look,
            angry: 0.4 * look,
            surprised: 0.76 * smoothstep(t, 6, 6.2) * (1 - smoothstep(t, 7.3, 8)),
          }
        : { lookRight: 0.67 * look, sad: 0.27 * look, happy: 0.39 * smoothstep(t, 13.4, 14.9) }
    for (const [weights, k, i] of face) weights[i] = k.startsWith('blink') ? blink : prepared[k] || 0
  }
  return { seat, actor, pose }
}

export async function cast(root, van, kei, withOfficer) {
  const { poses } = await (await fetch(file('kanamori/out/poses.json'))).json()
  const [k, m, cop] = await Promise.all([
    seated(van.userData, true, poses),
    seated(kei.userData, false, poses),
    withOfficer ? officer(null, './out/police_v2.vrm') : null,
  ])
  van.add(k.seat)
  kei.add(m.seat)
  const verge = new T.Group()
  verge.name = 'VergeCast'
  root.add(verge)
  contact(verge, 8.23, 42.19, 0.75, 0.61, 0.014)
  if (cop) {
    setup(cop.root)
    cop.root.rotation.y = Math.PI - 0.34
    cop.root.position.set(7.71, 0.007, 43.88)
    verge.add(cop.root)
    contact(verge, 7.71, 43.88, 0.75, 0.61, 0.014)
  }
  function pose(s, pov) {
    verge.visible = s.roadside
    k.seat.visible = !s.roadside && pov !== 'van'
    m.seat.visible = pov !== 'kei'
    if (s.roadside) {
      if (k.actor.parent !== verge) verge.add(k.actor)
      cop?.player.seek('Talk', s.seconds - 24, { firm: 0.58 })
    }
    k.pose(s.seconds, s.shock, s.roadside)
    m.pose(s.seconds, 0, false)
  }
  return { kanamori: k, minase: m, cop, verge, pose }
}
