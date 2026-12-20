// Optional v2 insert. The rider passes along the outer edge of the carriageway,
// then waits upstream of the second zebra. The assistant stays on the footway.
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { staffPlayer } from '../cpp_avatar/staff/player.mjs'
import { contact, finish } from '../highway3d/studio.mjs'
import { ease, cues } from './motion.mjs'

const ramp = (x, w) => (x <= 0 ? 0 : x < w ? (x * x) / (2 * w) : x - w * 0.5)
export const guidePoint = [-3.76, 0.13, 11.26]
export function cyclist(t) {
  // Follow the last through car, clear the entrance, queue behind it,
  // then take off with that queue. The front wheel passes x=32 before yellow.
  const pass = 37.69,
    coast = 2.11
  const d =
    8.67 * (t - pass) -
    3.52 * (ramp(t - pass + coast, coast) - coast / 2) -
    5.15 * ramp(t - pass - 0.42, 3.2) +
    6.5 * ramp(t - cues.green - 0.3, 4)
  return { x: -d, z: 6.62, yaw: -Math.PI / 2, distance: d }
}

async function bike() {
  const root = finish(
    (await new GLTFLoader().loadAsync(new URL('./out/bicycle.glb', import.meta.url).href)).scene,
  )
  const obj = (name) => root.getObjectByName(name)
  const data = obj('World').userData
  for (const z of [-0.544, 0.544]) contact(root, 0, z, 0.197, 0.42, 0.005)
  contact(root, 0, 0, 0.88, 2.13, 0.004, 0.31)
  const {
    legLengths: [a, b],
    crank,
  } = data
  function pose(t) {
    const s = cyclist(t)
    root.position.set(s.x, 0.002, s.z)
    root.rotation.y = s.yaw
    const theta = s.distance / data.radius
    obj('Front').rotation.x = obj('Back').rotation.x = theta
    const phi = theta / 2.48
    obj('Crank').rotation.x = phi
    for (const side of [-1, 1]) {
      const pedal = obj('Foot' + side),
        leg = obj('Thigh' + side),
        shin = obj('Calf' + side)
      pedal.position.fromArray(data.hub)
      pedal.position.x = side * 0.114
      pedal.position.y += side * crank * Math.cos(phi)
      pedal.position.z += side * crank * Math.sin(phi)
      const ankle = pedal.position.clone().add(new T.Vector3(...data.shoeOffset))
      const chord = ankle.clone().sub(leg.position),
        l = chord.length()
      const along = (a * a - b * b + l * l) / (2 * l)
      const forward = new T.Vector3(0, chord.z, -chord.y).normalize()
      shin.position
        .copy(leg.position)
        .addScaledVector(chord, along / l)
        .addScaledVector(forward, Math.sqrt(Math.max(0, a * a - along * along)))
      for (const [part, target] of [
        [leg, shin.position],
        [shin, ankle],
      ]) {
        const d = target.clone().sub(part.position)
        part.rotation.x = Math.atan2(-d.z, -d.y)
      }
    }
  }
  return { root, pose }
}

async function guide() {
  const gltf = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL('../cpp_avatar/staff/out/staff_v2.vrm', import.meta.url).href)
  const player = staffPlayer(gltf),
    vrm = gltf.userData.vrm
  const root = new T.Group()
  root.name = 'ShopAssistant'
  root.add(gltf.scene)
  root.position.fromArray(guidePoint)
  root.rotation.y = 1.31
  contact(root, 0, 0, 0.76, 0.62, 0.005)
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    o.castShadow = true
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  const bone = (name) => vrm.humanoid.getNormalizedBoneNode(name)
  function pose(t) {
    player.seek('Stand', 0)
    const f = ease(t, 37.24, 37.81) - ease(t, 47.69, 48.45)
    const sweep = ease(t, 38.57, 39.26) * (0.5 + 0.5 * Math.sin(t * 4.32))
    const upper = bone('rightUpperArm'),
      lower = bone('rightLowerArm')
    const q = (x, y, z) => new T.Quaternion().setFromEuler(new T.Euler(x, y, z, 'YXZ'))
    upper.quaternion.slerp(q(0, 0.74, 0.81), f)
    lower.quaternion.slerp(q(0, 0.08, -1.68 + 0.65 * sweep), f)
    bone('rightHand').quaternion.slerp(q(0, 0.15, -0.37 + 0.44 * sweep), f)
    bone('head').rotation.y +=
      0.43 * (ease(t, 36.32, 36.91) - ease(t, 37.67, 38.45)) +
      0.52 * ease(t, 39.86, 43.76) -
      0.34 * ease(t, 47.57, 48.36)
    vrm.expressionManager.setValue('blink', 1 - ease(Math.abs(t - 40.16), 0.025, 0.12))
    vrm.update(0)
  }
  return { root, pose }
}

export async function crossing(actors) {
  const [cycle, staff] = await Promise.all([bike(), actors ? guide() : null])
  const root = new T.Group()
  root.name = 'CrossingV2'
  root.add(cycle.root)
  if (staff) root.add(staff.root)
  function pose(s) {
    root.visible = s.flow === 'signal'
    cycle.pose(s.seconds)
    staff?.pose(s.seconds)
  }
  return { root, pose, cycle, staff }
}
