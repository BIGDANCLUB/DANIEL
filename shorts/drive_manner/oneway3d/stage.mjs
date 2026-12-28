import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { signals } from '../slope3d/stage.mjs'
import { kanamori, kowamote } from './cast.mjs'
import { rearMonitor, reverseLights, sideGlass } from './equipment.mjs'
import { sample, cues } from './motion.mjs'
import { trafficAt, types } from './traffic.mjs'

const load = async (path) => (await new GLTFLoader().loadAsync(new URL(path, import.meta.url).href)).scene
export async function hero(path, kind) {
  const root = finish(await load(path))
  const rig = controls(root)
  const { wheels } = rig.car.userData
  root.traverse((o) => {
    if (o.material?.name === 'Glass') o.material.opacity = 0.26
    if (o.material?.name === 'Windshield') o.material.opacity = 0.215
  })
  contact(root, 0, 0, 3.28, 6.47, 0.007, 0.83)
  for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, 0.7, 1.07, 0.008, 0.92)
  const lights = lamps(root, kind)
  function apply(s) {
    root.position.set(s.x, 0.001, s.z)
    root.rotation.y = s.yaw
    rig.travel(s.distance)
    rig.turn(...s.turn)
    rig.steeringWheel(-s.steering * 12)
    return lights.set(s)
  }
  return { root, rig, lights, apply }
}

// Share mesh buffers and per-vehicle wheel geometry. Reuse a small pool in
// each distance band, recomputing its occupants for arbitrary time seeks.
async function background(detail) {
  const group = new T.Group()
  group.name = 'Traffic'
  const [driver, pairs] = await Promise.all([
    load('../merge3d/out/driver.glb'),
    Promise.all(types.flatMap((kind) => [kind, kind + '_far'].map(async (k) => [k, await vehicle(k)]))),
  ])
  const sources = new Map(pairs)
  const pools = new Map()
  function clone(name) {
    const car = sources.get(name).clone()
    car.name = name
    const spec = car.getObjectByName('World').userData
    const wheels = [],
      paints = [],
      stops = []
    const paint = new Map()
    car.traverse((o) => {
      if (o.name.startsWith('Wheel_') && o.parent.name === 'World') wheels.push(o)
      if (o.material?.name === 'Stop') {
        o.material = o.material.clone()
        stops.push([o.material, o.material.emissiveIntensity])
      }
      if (o.material?.name === 'Paint') {
        if (!paint.has(o.material)) paint.set(o.material, o.material.clone())
        o.material = paint.get(o.material)
        paints.push(o.material)
      }
    })
    if (!name.endsWith('_far')) {
      const person = driver.clone(),
        [w, , l] = spec.size
      if (spec.radius > 0.37) {
        const k = w / 2 / 1.216
        person.position.set(-0.6 * k, 1.132 * k, (l - 0.19) / 2 - 1.283 * k)
        person.scale.setScalar(k)
      } else person.position.set(-w * 0.2235, 0, name === 'wagon' ? 0.025 : 0)
      car.add(person)
    }
    group.add(car)
    return {
      car,
      apply({ x, z, yaw, distance, unit, brake }) {
        car.visible = true
        car.userData.vehicleID = unit.id
        car.position.set(x, 0.001, z)
        car.rotation.y = yaw
        for (const wheel of wheels) wheel.rotation.x = distance / spec.radius
        for (const m of paints) m.color.setHex(unit.color)
        for (const [mat, base] of stops) mat.emissiveIntensity = brake ? 4.5 : base
      },
    }
  }
  function pose(t, flow, adjustTraffic) {
    for (const pool of pools.values()) {
      for (const item of pool.items) item.car.visible = false
      pool.used = 0
    }
    const cars = trafficAt(t, flow)
    for (const c of cars) {
      adjustTraffic?.(c)
      const name = c.unit.type + (Math.abs(c.x) < detail ? '' : '_far')
      if (!pools.has(name)) pools.set(name, { items: [], used: 0 })
      const pool = pools.get(name)
      if (pool.used === pool.items.length) pool.items.push(clone(name))
      pool.items[pool.used++].apply(c)
    }
    return cars
  }
  return { group, pose }
}

export async function createSet({
  actors = true,
  flow = 'signal',
  version = 'v1',
  hazards = version !== 'v2',
  detail = 21,
  monitorWidth = 1024,
} = {}) {
  if (!['v1', 'v2'].includes(version)) throw Error('Select v1 or v2')
  const [road, v, d, traffic, extras] = await Promise.all([
    load('./out/oneway.glb'),
    hero('../cars3d/out/van.glb', 'van'),
    hero('../merge3d/out/luxury_sedan.glb', 'sedan'),
    background(detail),
    version === 'v2' ? import('./crossing.mjs').then((m) => m.crossing(actors)) : null,
  ])
  finish(road)
  const root = new T.Group(),
    van = v.root,
    sedan = d.root
  root.name = 'DM005'
  root.add(road, traffic.group, van, sedan)
  if (extras) root.add(extras.root)
  const layout = road.getObjectByName('World').userData
  const heads = signals(road)
  const signal = { heads: heads.heads, set: (color) => heads.set(color, color) }
  const glass = sideGlass(sedan),
    reverse = reverseLights(van),
    monitor = rearMonitor(van, monitorWidth)
  const [k, m] = actors ? await Promise.all([kanamori(v.rig.car), kowamote(d.rig.car)]) : [null, null]
  const at = (t, mode = flow) => sample(t, { flow: mode, hazards })
  function pose(input, { pov, kanamoriFace, kowamoteFace } = {}) {
    const s = typeof input === 'number' ? at(input) : input
    signal.set(s.color)
    extras?.pose(s)
    const surrounding = traffic.pose(s.seconds, s.flow, s.adjustTraffic)
    const vanLamps = v.apply(s.van),
      sedanLamps = d.apply(s.sedan)
    glass.set(s.window)
    reverse(s.van.reverse)
    monitor.set(s.van)
    if (actors) {
      k.group.visible = pov !== 'van'
      m.group.visible = pov !== 'sedan'
      k.pose(s, kanamoriFace)
      m.pose(s, kowamoteFace)
    }
    root.updateMatrixWorld(true)
    return { state: s, surrounding, vanLamps, sedanLamps }
  }
  pose(0)
  return {
    root,
    road,
    layout,
    traffic,
    extras,
    signal,
    van,
    sedan,
    glass,
    monitor,
    kanamori: k,
    kowamote: m,
    rigs: { van: v, sedan: d },
    sample: at,
    cues,
    pose,
  }
}

// Separate street reflections for the two sets, captured before shooting.
// Keep traffic out of the cube maps so passing cars do not appear frozen.
export function reflections(renderer, scene, set, size = 256) {
  const hidden = [set.van, set.sedan, set.traffic.group]
  if (set.extras) hidden.push(set.extras.root)
  const was = hidden.map((o) => o.visible),
    auto = renderer.shadowMap.autoUpdate
  function capture(x, z) {
    const map = new T.WebGLCubeRenderTarget(size, {
      type: T.HalfFloatType,
      generateMipmaps: true,
      minFilter: T.LinearMipmapLinearFilter,
    })
    const eye = new T.CubeCamera(0.135, 320, map)
    eye.position.set(x, 1.82, z)
    renderer.shadowMap.needsUpdate = true
    eye.update(renderer, scene)
    return map
  }
  let lane, avenue
  try {
    hidden.forEach((o) => (o.visible = false))
    renderer.shadowMap.autoUpdate = false
    lane = capture(-0.18, 24)
    avenue = capture(1.4, 4.67)
  } finally {
    hidden.forEach((o, j) => (o.visible = was[j]))
    renderer.shadowMap.autoUpdate = auto
  }
  const mats = { Body: 1.12, Roof: 1.07, Privacy: 0.94, Glass: 0.85, Windshield: 0.71, Mirror: 1.1 }
  function apply(root, map, gain) {
    root.traverse((o) => {
      const m = o.material
      if (!m || !Object.hasOwn(gain, m.name)) return
      if (!m.envMap) m.needsUpdate = true
      m.envMap = map.texture
      m.envMapIntensity = gain[m.name]
    })
  }
  apply(set.road, lane, { 'Window panes': 1.03, Nickel: 1 })
  apply(set.road, avenue, Object.fromEntries(Array.from({ length: 6 }, (_, i) => ['Shop' + i, 1.06])))
  function update() {
    for (const car of hidden.slice(0, 2)) apply(car, car.position.z < 10.71 ? avenue : lane, mats)
  }
  update()
  return {
    update,
    dispose() {
      lane.dispose()
      avenue.dispose()
    },
  }
}
