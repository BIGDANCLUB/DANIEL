import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { controls } from '../cars3d/rig.js'
import { cabinMirrors } from './mirrors.mjs'
import { lamps } from './lights.mjs'
import { bumpers } from './impact.mjs'
import { sample as timeSample, timing } from './motion.mjs'
import { cast } from './cast.mjs'

const load = async (name) =>
  (await new GLTFLoader().loadAsync(new URL(name + '.glb', import.meta.url).href)).scene
export const part = (name) => load('./out/' + name)
const { lerp } = T.MathUtils

// Use exactly the same stations as the guardrail and painted edge.
export function widening(layout, z) {
  const pairs = layout.offset
  const i = pairs.findIndex((p) => p[0] >= z)
  if (i === 0) return pairs[0][1]
  if (i < 0) return pairs.at(-1)[1]
  const [a, x] = pairs[i - 1],
    [b, y] = pairs[i]
  return lerp(x, y, (z - a) / (b - a))
}

function groupTraffic(distant) {
  const queue = [
    ['ahead', 10.78, 'wagon', 0x4e6688],
    ['ahead', 18.27, 'sedan', 0xa4a7ad],
    ['ahead', 26.7, 'delivery', 0xe6e4d9],
    ['ahead', 34.59, 'compact', 0x45696d],
    ['following', -24.31, 'compact', 0xf1e9d3],
    ['following', -31.8, 'wagon', 0x952d31],
    ['passing', -32.06, 'wagon', 0x1a4154],
    ['passing', -24.08, 'delivery', 0xeceae7],
    ['passing', -16.48, 'compact', 0xb14b38],
    ['passing', -9.99, 'sedan', 0x647d92],
    ['passing', -2.71, 'wagon', 0xb88453],
    ['passing', 4.06, 'compact', 0x427275],
    ['passing', 11.78, 'sedan', 0x722533],
    ['passing', 22.96, 'lorry', 0x21547a],
    ['passing', 33.45, 'compact', 0xede8dc],
    ['ramp', -15.57, 'wagon', 0x6d3543],
    ['ramp', -22.67, 'compact', 0xe4ded5],
    ['ramp', -29.98, 'sedan', 0x914441],
  ]
  if (!distant) return queue
  const palette = [0x585961, 0xa7382c, 0x204170, 0xd3dadf, 0xd1c7a8, 0x346064, 0xe5e3dd]
  for (const [lane, start, sign, n] of [
    ['ahead', 42.31, 1, 12],
    ['following', -39.95, -1, 11],
    ['passing', 41.84, 1, 12],
    ['passing', -39.56, -1, 11],
    ['ramp', -37.42, -1, 9],
  ]) {
    for (let j = 0; j < n; j++) {
      const i = j + (lane === 'passing' ? 2 : lane === 'ramp' ? 1 : 0)
      queue.push([
        lane,
        start + sign * (j * 7.39 + Math.sin(i) * 0.56),
        ['delivery_far', 'compact_far', 'wagon_far', 'sedan_far', 'compact_far'][i % 5],
        palette[i % 7],
      ])
    }
  }
  for (let i = 0; i < 16; i++)
    queue.push([
      'opposing',
      -56 + 23 * i,
      ['wagon_far', 'sedan_far', 'lorry_far', 'compact_far'][i % 4],
      palette[(i + 3) % 7],
    ])
  return queue
}

async function hero(type) {
  const root = finish(type === 'luxury_sedan' ? await part(type) : await load('../cars3d/out/' + type))
  const drive = controls(root)
  const {
    size_m: [w, , d],
    wheels,
  } = drive.car.userData
  contact(root, 0, 0, 1.57 * w, 1.3 * d, 0.006)
  for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, 0.65, 0.89, 0.007, 0.91)
  root.traverse((o) => {
    if (o.material?.name === 'Glass') o.material.opacity = 0.22
    if (o.material?.name === 'Windshield') o.material.opacity = 0.24
  })
  root.travel = drive.travel
  return { root, drive }
}

function behindWheel(template, car, index) {
  const person = template.clone()
  person.name = 'BackgroundDriver'
  const model = car.getObjectByName('World').userData
  const [width, , length] = model.size
  const truck = model.radius > 0.37
  if (truck) {
    const k = width / 2 / 1.216
    person.position.set(-0.6 * k, 1.132 * k, (length - 0.19) / 2 - 1.283 * k)
    person.scale.setScalar(k)
  } else {
    person.position.set(-width * 0.2235, 0, car.name === 'wagon' ? 0.025 : 0)
  }
  person.traverse((o) => {
    if (o.material?.name === 'Shirt') {
      o.material = o.material.clone()
      o.material.color.setHex([0x527088, 0x775565, 0x75797b, 0x968982, 0x404659][index % 5])
    }
  })
  car.add(person)
}

export async function createSet({
  luxury = false,
  actors = true,
  withOfficer = !luxury,
  distant = true,
  thanks = !luxury,
  lettering = !luxury,
} = {}) {
  const sample = (seconds) => timeSample(seconds, { luxury, thanks })
  // Optional edit for script v2. Keep both cars parked for the later
  // merge and drive-by while the queue, wheels and indicators still run.
  function cleared(seconds) {
    const state = sample(seconds)
    const parked = sample(24 + Math.max(0, seconds - 9))
    return { ...state, van: parked.van, sedan: parked.sedan, damage: 1, shock: 0, roadside: true }
  }
  const group = groupTraffic(distant)
  const [road, template, triangle, vanRig, keiRig, frontCar, lead, give, units] = await Promise.all([
    part('merge'),
    part('driver'),
    part('triangle'),
    hero('van'),
    hero('kei_mint'),
    luxury ? hero('luxury_sedan') : vehicle('sedan', 0xfcfcf7),
    vehicle('compact', 0xb72d20),
    vehicle('wagon', 0x16568e),
    Promise.all(group.map(([, , type, c]) => vehicle(type, c))),
  ])
  const root = new T.Group()
  root.name = 'Merge'
  finish(road)
  finish(template)
  finish(triangle)
  contact(triangle, 0, 0, 0.81, 0.36, 0.004, 0.62)
  triangle.position.set(5.05, 0, 39.8)
  root.add(triangle)
  const signs = road.getObjectByName('World').children.filter((o) => o.name.startsWith('Gantry'))
  const diamond = road.getObjectByName('MainWarning')
  function showText(on) {
    for (const o of signs) o.visible = on
    diamond.visible = !on
  }
  showText(lettering)
  road.traverse((o) => {
    if (o.material?.name === 'Painted stripe') o.castShadow = false
    if (['Tall grass', 'Summer foliage'].includes(o.material?.name)) o.material.alphaToCoverage = true
  })
  const layout = road.getObjectByName('World').userData
  const van = vanRig.root,
    kei = keiRig.root
  const sedan = luxury ? frontCar.root : frontCar
  const cars = { van, sedan, kei, lead, give }
  const mirrors = cabinMirrors(cars)
  const drives = { van: vanRig.drive, kei: keiRig.drive }
  if (luxury) drives.sedan = frontCar.drive
  root.add(road, ...Object.values(cars), ...units)
  for (const [i, car] of [sedan, lead, give, ...units].entries())
    if (!(luxury && i === 0) && !car.name.endsWith('_far')) behindWheel(template, car, i)
  const sedanDriver = sedan.getObjectByName('BackgroundDriver')
  const damage = bumpers(van, sedan)
  const lights = Object.fromEntries(
    Object.entries(cars).map(([k, c]) => [k, lamps(c, drives[k] ? k : c.name)]),
  )
  const people = actors ? await cast(root, drives.van.car, drives.kei.car, withOfficer) : null
  const kowamote =
    luxury && people ? await (await import('./luxury_driver.mjs')).onSet(drives.sedan, people) : null
  const flows = group.map(([lane, origin], i) => ({ lane, origin, car: units[i] }))
  // The front wheels of the merging compact and sedan use their own steer
  // pivots. Visual travel remains the original traffic.mjs local X spin.
  const steering = (luxury ? [lead] : [lead, sedan]).map((c, i) => {
    const wheels = c.getObjectByName('World').children.filter((o) => /^Wheel_.*Front$/.test(o.name))
    for (const wheel of wheels) wheel.rotation.order = 'YXZ'
    return { key: i ? 'sedan' : 'lead', wheels }
  })

  function pose(state = 0, { pov = null } = {}) {
    const s = typeof state === 'number' ? sample(state) : state
    const lampsNow = {}
    mirrors.reset()
    for (const [name, car] of Object.entries(cars)) {
      const p = s[name]
      car.position.set(p.x, 0, p.z)
      car.rotation.y = p.yaw || 0
      car.travel(p.distance)
      if (drives[name]) {
        drives[name].turn(p.turn)
        drives[name].steeringWheel(-p.turn * 12.4)
      }
      lampsNow[name] = lights[name].set(p)
    }
    for (const { key, wheels } of steering) for (const wheel of wheels) wheel.rotation.y = s[key].turn
    damage.set(s.damage)
    triangle.visible = s.triangle ?? s.roadside
    if (sedanDriver) sedanDriver.visible = !s.roadside
    for (const [i, { lane, origin, car }] of flows.entries()) {
      const distance = s[lane]
      const z = origin + (lane === 'opposing' ? -distance : distance)
      let yaw = 0,
        x = (lane === 'passing' ? -1.75 : 1.75) + Math.sin(i * 1.45) * 0.068
      if (lane === 'ramp') {
        x = 1.75 + widening(layout, z)
        yaw = Math.atan((widening(layout, z + 1) - widening(layout, z - 1)) * 0.5)
      }
      if (lane === 'opposing') {
        x = i % 2 ? -7.75 : -11.25
        yaw = Math.PI
      }
      car.position.set(x, 0, z)
      car.rotation.y = yaw
      car.travel(distance)
    }
    people?.pose(s, pov)
    kowamote?.pose(s, pov)
    root.updateMatrixWorld(true)
    return lampsNow
  }
  pose()
  return {
    root,
    road,
    layout,
    triangle,
    showText,
    ...cars,
    drives,
    flows,
    mirrors,
    damage,
    lights,
    people,
    kowamote,
    pose,
    sample,
    cleared,
    timing,
  }
}
