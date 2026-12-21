import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { wagonRig } from '../wagon3d/rig.mjs'
import { passenger } from '../cpp_avatar/husband/passenger.mjs'
import { standin } from './standin.mjs'
import { minase, police } from './cast.mjs'
import { sample, cues, trafficAt } from './motion.mjs'

const load = async (p) => (await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene
function hero(model, wagon) {
  const root = finish(model)
  const rig = wagon ? wagonRig(root) : controls(root)
  const bank = wagon ? null : lamps(root, 'kei')
  const {
    wheels,
    size_m: [width, , length],
  } = rig.car.userData
  contact(root, 0, 0, width * 1.63, length * 1.36, 0.007, 0.85)
  for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, 0.713, 1.038, 0.008, 0.935)
  // Pitch only the sprung body, not the rolling assemblies or ground shadows.
  const suspended = new T.Group()
  suspended.name = 'Suspension'
  for (const obj of [...rig.car.children]) {
    if (!obj.name.startsWith('Steer_') && !obj.name.startsWith('Axle_')) suspended.add(obj)
  }
  rig.car.add(suspended)
  // Keep seat and lamp metadata available to optional cast factories.
  suspended.userData = rig.car.userData
  function pose(s) {
    root.position.set(s.x, 0.001, s.z)
    root.rotation.y = s.yaw
    suspended.rotation.x = s.pitch
    rig.travel(s.distance)
    rig.turn(...s.turn)
    rig.steeringWheel(-s.steering * 10.9)
    return wagon
      ? rig.lights(s)
      : bank.set({
          brake: s.brake,
          signal: s.hazards ? 'both' : s.signal,
          phase: s.signalPhase ?? s.seconds - 11.87,
        })
  }
  return { root, rig, pose, suspended }
}
async function passingCars() {
  const group = new T.Group()
  group.name = 'Traffic'
  const driver = await load('../merge3d/out/driver.glb')
  const cars = new Map()
  const all = new Map()
  for (const t of [0, 10, 20, 30]) for (const c of trafficAt(t)) all.set(c.id, c)
  await Promise.all(
    [...all.values()].map(async (c) => {
      const root = await vehicle(c.type, c.color)
      const person = driver.clone()
      person.position.set(
        -root.getObjectByName('World').userData.size[0] * 0.2235,
        0,
        c.type === 'wagon' ? 0.025 : 0,
      )
      root.add(person)
      root.name = 'Traffic_' + c.id
      cars.set(c.id, root)
      group.add(root)
    }),
  )
  function pose(s) {
    for (const car of cars.values()) car.visible = false
    for (const c of s.traffic) {
      const car = cars.get(c.id)
      car.visible = Math.abs(c.z - s.kei.z) < 139
      car.position.set(c.x, 0.001, c.z)
      car.rotation.y = c.yaw
      car.travel(c.distance)
    }
  }
  return { group, cars, pose }
}
export async function createSet({ driverFactory = standin } = {}) {
  const [street, k, w, patrol, officer, traffic] = await Promise.all([
    load('./out/aori.glb'),
    load('../cars3d/out/kei_mint.glb'),
    load('../wagon3d/out/galmom_wagon.glb'),
    vehicle('patrol'),
    police(),
    passingCars(),
  ])
  const road = finish(street),
    kei = hero(k, false),
    wagon = hero(w, true),
    root = new T.Group()
  root.name = 'DM006'
  root.add(road, traffic.group, kei.root, wagon.root, patrol, officer.root)
  const [minaseActor, driver, man] = await Promise.all([
    minase(kei.suspended),
    driverFactory(wagon.suspended),
    passenger(wagon.suspended),
  ])
  function pose(input) {
    const s = typeof input === 'number' ? sample(input) : input
    const k = kei.pose(s.kei),
      w = wagon.pose(s.wagon)
    wagon.rig.door(s.door)
    wagon.rig.window(s.window)
    minaseActor.pose(s)
    driver.pose(s)
    man.pose(s.seconds, s.shrink)
    officer.pose(s)
    patrol.visible = s.patrol.visible
    patrol.position.set(s.patrol.x, 0.001, s.patrol.z)
    patrol.beacon(s.seconds, s.patrol.visible)
    traffic.pose(s)
    root.updateMatrixWorld(true)
    return { state: s, keiLamps: k, wagonLamps: w }
  }
  pose(0)
  return {
    root,
    road,
    layout: road.getObjectByName('World').userData,
    traffic,
    patrol,
    officer,
    kei,
    wagon,
    minase: minaseActor,
    driver,
    man,
    sample,
    cues,
    pose,
  }
}

// The mounted lens positions are in the mint kei's sprung frame. Rendering the
// rear feed looks out towards −Z, without the horizontal flip of a mirror.
export function dashcam(kei, side) {
  const backward = side === 'rear'
  const loc = backward ? [0, 1.365, -1.452] : [0.086, 1.372, 0.864]
  const target = backward ? [0, 1.004, -3.46] : [0.086, 0.959, 3.404]
  const world = (p) => kei.suspended.localToWorld(new T.Vector3(...p)).toArray()
  return { eye: world(loc), at: world(target), fov: backward ? 53 : 46 }
}
