import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { controls as drive } from '../cars3d/rig.js'
import { cabinMirrors } from '../merge3d/mirrors.mjs'
import { background, seatCast } from './cast.mjs'
import { controls as lamps } from './lights.mjs'
import { sample, timing, line, followers, stream, driverIds } from './motion.mjs'

const load = async (path) =>
  finish((await new GLTFLoader().loadAsync(new URL(path + '.glb', import.meta.url).href)).scene)
const local = { mob1: 'mob1_sedan', mob2: 'mob2_compact', mob3: 'kei_truck' }
const full = ['van', 'kei', ...driverIds]
const vars = [{ id: 'van', type: 'van' }, ...line, ...followers, ...stream]

async function closeup(id) {
  const car = await load(
    id in local ? './out/' + local[id] : '../cars3d/out/' + (id === 'kei' ? 'kei_mint' : 'van'),
  )
  car.name = id
  const rig = id in local ? null : drive(car)
  const data = (rig?.car ?? car.getObjectByName('World')).userData
  const [w, , d] = data.size_m ?? data.size
  contact(car, 0, 0, 1.56 * w, 1.3 * d, 0.006)
  if (rig) {
    for (const [x, , z] of Object.values(data.wheels.centers)) contact(car, x, z, 0.65, 0.89, 0.007, 0.91)
    car.traverse((o) => {
      if (o.material?.name === 'Glass') o.material.opacity = 0.178
      if (o.material?.name === 'Windshield') o.material.opacity = 0.162
    })
    car.travel = rig.travel
    car.steer = (t) => {
      rig.turn(t)
      rig.steeringWheel(-t * 12.4)
    }
  } else {
    const wheels = car.getObjectByName('World').children.filter((o) => o.name.startsWith('Wheel_'))
    const wheel = car.getObjectByName('SteeringWheel')
    const axis = new T.Vector3(...data.steering_axis).normalize()
    for (const o of wheels) {
      o.rotation.order = 'YXZ'
      contact(car, o.position.x, o.position.z, 0.57, 0.84, 0.007, 0.92)
    }
    car.travel = (d) => {
      for (const o of wheels) o.rotation.x = d / data.radius
    }
    car.steer = (t) => {
      for (const o of wheels) if (o.name.endsWith('Front')) o.rotation.y = t
      wheel.quaternion.setFromAxisAngle(axis, -t * 12.4)
    }
  }
  return car
}

async function traffic(unit, far = false) {
  const car = await vehicle(unit.type + (far ? '_far' : ''), unit.colour)
  const front = []
  car.traverse((o) => {
    if (o.material?.name === 'Window' && !far) {
      o.material = o.material.clone()
      o.material.opacity = unit.type === 'lorry' ? 0.134 : 0.244
    }
    if (/^Wheel_.*Front$/.test(o.name)) {
      o.rotation.order = 'YXZ'
      front.push(o)
    }
  })
  car.steer = (t) => {
    for (const o of front) o.rotation.y = t
  }
  return car
}

// A continuous, editable set. Use pose(t) for uncut simulation, then
// selectLOD(eye) if filming from multiple positions with the same timeline.
export async function createSet({ mobs = {}, actors = true } = {}) {
  const root = new T.Group()
  root.name = 'DM007'
  const road = await load('./out/exit')
  const template = await load('../merge3d/out/driver')
  const layout = road.getObjectByName('World').userData
  road.traverse((o) => {
    if (o.material?.name === 'Paint') o.castShadow = false
    if (o.material?.name === 'Summer foliage') o.castShadow = true
    if (['Summer foliage', 'Tall grass'].includes(o.material?.name)) o.material.alphaToCoverage = true
    if (o.isMesh && o.material?.name === 'Grass') o.receiveShadow = true
  })
  root.add(road)
  const cars = {},
    lights = {},
    far = {},
    farLights = {}
  for (const [i, unit] of vars.entries()) {
    const { id, type } = unit
    const hero = full.includes(id),
      flash = !!unit.flash,
      flow = unit.v !== undefined
    const car = hero ? await closeup(id) : await traffic(unit)
    if (!hero) background(template, car, i)
    car.userData.id = id
    cars[id] = car
    root.add(car)
    if (!flow) lights[id] = lamps(car, ['kei', 'van'].includes(id) ? id : type, flash)
    if (!hero && !flash) {
      const lod = await traffic(unit, true)
      if (!flow) farLights[id] = lamps(lod, type)
      far[id] = lod
      root.add(lod)
    }
  }
  const people = actors ? await seatCast(cars, template, mobs) : {}
  const mirrors = cabinMirrors(cars)
  let state
  function pose(seconds, opts = {}) {
    mirrors.reset()
    state = typeof seconds === 'number' ? sample(seconds) : seconds
    for (const { id } of vars) {
      const p = state[id],
        car = cars[id],
        lod = far[id]
      car.visible = p.visible !== false
      car.position.set(p.x, 0, p.z)
      car.rotation.y = p.yaw
      car.travel(p.travel)
      car.steer(p.turn ?? 0)
      lights[id]?.set(p)
      if (lod) {
        lod.visible = false
        lod.position.copy(car.position)
        lod.rotation.copy(car.rotation)
        lod.travel(p.travel)
        lod.steer(p.turn ?? 0)
        farLights[id]?.set(p)
      }
      if (people[id]) {
        people[id].group.visible = true
        people[id].pose(state.seconds, opts)
      }
    }
    root.updateMatrixWorld(true)
    return state
  }
  function selectLOD(eye, { above = false } = {}) {
    for (const { id } of vars) {
      const car = cars[id],
        lod = far[id]
      const distance = Math.hypot(car.position.x - eye.x, car.position.z - eye.z, eye.y * 0.5)
      const active = state[id].visible !== false && distance < 410
      car.visible = active && (!lod || distance < 46)
      if (lod) lod.visible = active && !car.visible
      // The opaque roof always hides the driver in a vertical plan view.
      if (people[id]) people[id].group.visible = !above && distance < 64
    }
  }
  pose(0)
  return {
    root,
    road,
    layout,
    cars,
    people,
    mirrors,
    lights,
    far,
    farLights,
    pose,
    selectLOD,
    sample,
    timing,
    watch: people.van?.watch,
  }
}
