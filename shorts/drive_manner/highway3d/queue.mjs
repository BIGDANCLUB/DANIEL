// Reusable DM-002 blocking. Values are metres, Y-up, +Z in the direction of travel.
// The left lane is +1.75, the other lane -1.75 and the shoulder centre +5.05.
import * as T from 'three'
import { vehicle } from './traffic.mjs'
import { finish, loadModel, contact } from './studio.mjs'
import { vanKit, metal } from './inserts.mjs'
import { sit, belt } from '../cars3d/pose.js'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { controls } from '../cars3d/rig.js'

// Type, lane X, Z, optional paint. Far copies omit the interior.
export const traffic = [
  ['sedan', 1.78, 6.53, 0xd4d7de],
  ['wagon', 1.67, 13.12, 0x1c4268],
  ['delivery', 1.8, 20.27],
  ['compact', 1.72, 27.09, 0xac2636],
  ['lorry_far', 1.72, 37.47],
  ['sedan_far', 1.81, -27.48, 0x536474],
  ['delivery_far', -1.71, -24.3, 0xbcc6ca],
  ['wagon', -1.78, -16.79, 0xe2dfd4],
  ['compact', -1.7, -10.23, 0xa93031],
  ['sedan', -1.84, -4.21, 0x566472],
  ['lorry', -1.73, 5.55],
  ['compact', -1.68, 15.48, 0x44778a],
  ['sedan_far', -1.74, 21.42, 0xf0ece4],
  ['wagon_far', -1.69, 28.2, 0x722634],
]

async function kei(colour) {
  const car = (await loadModel('../cars3d/out/kei_' + colour + '.glb')).scene
  contact(car, 0, 0, 2.39, 4.65)
  const drive = controls(car)
  for (const [x, , z] of Object.values(drive.car.userData.wheels.centers))
    contact(car, x, z, 0.64, 0.83, 0.005, 0.9)
  car.travel = drive.travel
  return finish(car)
}

// Colour changes only on a private material. No modifications to the source VRMs.
async function vanDriver(actor, spec) {
  const file = new URL('../cpp_avatar/kanamori/out/poses.json', import.meta.url)
  const { drive } = (await (await fetch(file)).json()).poses
  const find = (k) => actor.scene.getObjectByName(k)
  for (const [key, v] of Object.entries(drive.bones)) find(key).quaternion.fromArray(v.rotation)
  // Seated ankle and knee correction from cars3d/pose.js.
  for (const side of ['right', 'left']) {
    const sign = side === 'right' ? -1 : 1
    const thigh = find(side + 'UpperLeg'),
      shin = find(side + 'LowerLeg')
    thigh.rotation.set(-1.856, 0, 0.033 * sign)
    const tibia = new T.Quaternion().setFromEuler(new T.Euler(-0.695, 0, 0.025 * sign))
    shin.quaternion.copy(thigh.quaternion).invert().multiply(tibia)
    find(side + 'Foot')
      .quaternion.copy(tibia)
      .invert()
      .multiply(new T.Quaternion().setFromEuler(new T.Euler(-0.14, 0.049 * sign, 0)))
  }
  actor.scene.position.fromArray(spec.driver_hip).sub(find('hips').position)
  actor.scene.traverse((o) => {
    if (o.isSkinnedMesh) {
      o.castShadow = true
      o.frustumCulled = false
    }
  })
}

async function seatDriver(parent, spec, isVan) {
  const actor = await loadModel(
    isVan ? '../cpp_avatar/kanamori/out/kanamori_v1.vrm' : '../cpp_avatar/out/minase_v3.vrm',
  )
  if (isVan) await vanDriver(actor, spec)
  else await sit(actor, spec, false)
  const seatbelt = belt(spec, isVan)
  // Lower the van's D-ring on the B pillar so the sash reaches the shoulder below the ear.
  if (isVan)
    seatbelt.traverse((o) => {
      if (!o.isMesh) return
      const p = o.geometry.attributes.position
      for (let i = 0; i < p.count; i++) {
        const k = T.MathUtils.smoothstep(p.getY(i), 0.478, 0.718)
        p.setY(i, p.getY(i) - 0.128 * k)
      }
      p.needsUpdate = true
    })
  actor.scene.traverse((o) => {
    if (o.material) o.material.toneMapped = false
  })
  parent.add(actor.scene, seatbelt)
  return { root: actor.scene, seatbelt }
}

// Distant repeats of the same five vehicles keep the visible queue going past the gantry.
export const background = []
for (const [lane, z0] of [
  [1.75, 47.98],
  [-1.75, 35],
]) {
  for (let i = 0; i < 10; i++) {
    const n = lane < 0 ? i : i + 2
    const type = ['compact', 'sedan', 'delivery', 'wagon'][n % 4]
    background.push([
      type + '_far',
      lane,
      z0 + i * 6.78,
      [0x315880, 0xbfc1c2, 0x787a80, 0xd3ccba, 0xa93425][(i + (lane < 0 ? 2 : 0)) % 5],
    ])
  }
}
for (const [i, z] of [-64, -12, 16, 39, 77, 150].entries()) {
  background.push([
    ['wagon_far', 'sedan_far', 'compact_far', 'lorry_far'][i % 4],
    i % 2 ? -7.75 : -11.25,
    z,
  ])
}

export async function queue({ drivers = true, withOfficer = true, distant = true } = {}) {
  const root = new T.Group()
  root.name = 'Traffic'
  const [vanSet, mint, yellow, patrol, debris, units] = await Promise.all([
    vanKit(),
    kei('mint'),
    kei('yellow'),
    vehicle('patrol'),
    metal(),
    Promise.all(traffic.map(([type, x, z, paint]) => vehicle(type, paint))),
  ])
  const { van, rig } = vanSet
  const distantCars = distant
    ? await Promise.all(
        background.map(async ([type, x, z, c]) => {
          const o = await vehicle(type, c)
          o.position.set(x, 0, z)
          if (x < -4.75) o.rotation.y = Math.PI
          return o
        }),
      )
    : []
  const adjusted = new Set()
  for (const car of [mint, van])
    car.traverse((o) => {
      const m = o.material
      if (!m || adjusted.has(m)) return
      adjusted.add(m)
      if (m.name === 'Glass') m.opacity = 0.213
      if (m.name === 'Windshield') m.opacity = 0.29
    })
  const kanamori = drivers ? await seatDriver(rig.body, rig.drive.car.userData, true) : null
  const minase = drivers ? await seatDriver(mint, mint.getObjectByName('Car').userData, false) : null
  const policeman = withOfficer ? await officer() : null
  const grass = new T.Group()
  if (policeman) {
    policeman.root.traverse((o) => {
      if (o.isMesh) {
        o.material.toneMapped = false
        o.castShadow = true
        o.frustumCulled = false
      }
    })
    grass.add(policeman.root)
    contact(grass, 0, 0.025, 0.62, 0.46, 0.007, 0.72)
    grass.position.set(8.06, 0.007, 7.77)
    grass.rotation.y = -2.53
  }
  const cameraMount = new T.Object3D()
  cameraMount.name = 'PatrolPOV'
  // Optical centre is in front of the DashCam lens, underneath the windscreen.
  cameraMount.position.set(0.084, 1.061, 0.889)
  patrol.add(cameraMount)
  debris.position.set(5.05 + 0.809, 0, 7.535)
  debris.rotation.y = -0.19
  root.add(...distantCars, ...units, van, mint, yellow, patrol, debris, grass)
  function pose({
    x = 1.76,
    z = -11.71,
    yaw = 0,
    flat = 0,
    seconds = 0,
    flow = 0,
    response = 0,
    question = false,
    showMintDriver = true,
  } = {}) {
    for (let i = 0; i < units.length; i++) {
      const [, lane, base] = traffic[i]
      units[i].position.set(lane, 0, base + flow)
      units[i].travel(flow)
    }
    distantCars.forEach((car, i) => {
      const [, x, z] = background[i]
      const distance = x < -4.75 ? flow * 2.78 : flow
      car.position.z = z + (x < -4.75 ? -1 : 1) * distance
      car.travel(distance)
    })
    mint.position.set(1.74, 0, -5.05 + flow)
    yellow.position.set(1.81, 0, 0.55 + flow)
    mint.travel(flow)
    yellow.travel(flow)
    van.position.set(x, 0, z)
    van.rotation.y = yaw
    rig.set(flat, seconds, { distance: z + 11.71 })
    patrol.position.set(
      response ? 5.05 : 1.86,
      0,
      response ? T.MathUtils.lerp(-12.1, 2.58, response) : -20.29 + flow,
    )
    patrol.beacon(seconds, response > 0)
    grass.visible = question
    if (kanamori) kanamori.root.visible = kanamori.seatbelt.visible = !question
    if (minase) minase.root.visible = minase.seatbelt.visible = showMintDriver
    if (question && policeman) policeman.player.seek('Talk', seconds)
    root.updateMatrixWorld(true)
  }
  pose()
  return {
    root,
    pose,
    distantCars,
    units,
    van,
    rig,
    patrol,
    mint,
    yellow,
    debris,
    policeman,
    kanamori,
    minase,
    cameraMount,
    grass,
  }
}

const stopped = { x: 5.05, z: 12.03, flat: 1, response: 1, seconds: 0.81, question: true }
export const stages = {
  jam: {},
  overhead: {},
  crossing: { x: 3.85, z: -10.05, yaw: 0.27 },
  dash: { x: 4.58, z: -8.1, yaw: 0.124 },
  record: { x: 4.58, z: -8.1, yaw: 0.124 },
  mint: { x: 5.05, z: -4.44, showMintDriver: false },
  pass: { x: 5.05, z: -4.28, showMintDriver: false },
  shoulder: { x: 5.05, z: 1.13 },
  stop: { ...stopped, seconds: 1.56 },
  verge_talk: { ...stopped, seconds: 0.72 },
  after: { ...stopped, flow: 12.44, showMintDriver: false },
  arrive: { ...stopped, seconds: 0.48, response: 0.54 },
  driver: { x: 5.05, z: -3.46 },
}
const portrait = (a, b, fov, span = 32, near = 0.028) => [a, b, fov, 1080, 1920, near, span]
const wide = (a, b, fov, span = 32, near = 0.028) => [a, b, fov, 1536, 864, near, span]
export const angles = {
  jam: portrait([5.76, 17.3, -26.82], [0.72, 0, -5.434], 67, 52, 0.39),
  overhead: portrait([1.1, 35.4, -6.6], [1.1, 0, -5.4], 64, 39, 1.2),
  crossing: portrait([9.46, 12.15, -25.6], [1.66, 0, -11.85], 67, 39, 0.28),
  dash: portrait([1.944, 1.061, -19.401], [3.048, 1.209, -9.69], 58),
  record: wide([1.944, 1.061, -19.401], [2.381, 1.26, -8], 41),
  mint: portrait([1.756, 1.235, -4.827], [4.752, 1.18, -4.238], 56, 11, 0.018),
  pass: wide([1.472, 1.229, -4.955], [4.75, 1.21, -4.34], 54, 11, 0.018),
  shoulder: portrait([5.948, 1.94, 8.47], [4.751, 1.125, 1.31], 57, 18),
  stop: portrait([9.55, 8.18, -4.49], [4.34, 0.69, 7.81], 65, 23, 0.18),
  verge_talk: portrait([7.33, 1.533, 6.52], [8.06, 1.454, 7.77], 42, 7),
  after: portrait([1.466, 1.259, 7.47], [4.57, 1.18, 11.22], 74, 14, 0.018),
  arrive: portrait([3.17, 1.31, 3.222], [4.85, 0.927, -4.09], 55, 20),
  driver: wide([2.643, 1.452, -2.478], [4.774, 1.295, -3.144], 34, 9),
}
