import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { controls } from '../cars3d/rig.js'
import { sit, belt } from '../cars3d/pose.js'
import { dentRail, dentVan, crushTravel, noseDepth } from './impact.mjs'
import { addRecorders, addBrake } from './equipment.mjs'

const load = (file) => new GLTFLoader().loadAsync(new URL(file, import.meta.url).href)
export const part = async (name) => (await load('./out/' + name + '.glb')).scene
const { degToRad, clamp, smoothstep } = T.MathUtils

// Height, travel and pitch all refer to the centre of the vehicle at road level.
export function profile({ grade, blend }) {
  function height(z) {
    const u = Math.max(-z, 0)
    return grade * (u < blend ? (0.5 * u * u) / blend : u - 0.5 * blend)
  }
  function distance(z) {
    const u = clamp(-z, 0, blend)
    const a = grade / blend
    return (
      Math.max(z, 0) +
      Math.min(z + blend, 0) * Math.hypot(1, grade) -
      0.5 * (u * Math.hypot(1, a * u) + Math.asinh(a * u) / a)
    )
  }
  function place(car, x, z, yaw = 0, centres = null) {
    // Solve a chord through the two axles instead of pitching on the tangent at the car centre.
    const {
      FL: [, , f],
      RL: [, , r],
    } = centres || { FL: [0, 0, 1.4], RL: [0, 0, -1.4] }
    let pitch = 0
    for (let j = 0; j < 3; j++) {
      const c = Math.cos(pitch) * Math.cos(yaw)
      pitch = Math.asin((height(z + r * c) - height(z + f * c)) / (f - r))
    }
    const y = height(z + r * Math.cos(pitch) * Math.cos(yaw)) + r * Math.sin(pitch)
    car.rotation.set(pitch, yaw, 0, 'YXZ')
    car.position.set(x, y, z)
  }
  return { height, distance, place }
}

export function signals(model) {
  const heads = {}
  for (const name of model.getObjectByName('World').userData.signalHeads) {
    const lights = {}
    const head = model.getObjectByName(name)
    head.traverse((o) => {
      if (!o.material?.name.startsWith('Lens ')) return
      const tone = o.material.name.split(' ')[1]
      lights[tone] = o.material = o.material.clone()
      o.material.toneMapped = false
      o.castShadow = o.receiveShadow = false
    })
    heads[name] = lights
  }
  function set(main = 'red', cross = 'red') {
    if (![main, cross].every((c) => ['red', 'yellow', 'green', 'off'].includes(c)))
      throw Error('Select red, yellow, green or off')
    for (const [name, lights] of Object.entries(heads)) {
      const selected = name === 'Downhill' ? main : cross
      for (const [tone, material] of Object.entries(lights))
        material.emissiveIntensity = selected === tone ? 3.72 : 0
    }
  }
  set()
  return { heads, set }
}

export function rollPath(layout) {
  const terrain = profile(layout)
  const { lane, rail, stopLine } = layout
  const start = stopLine - 3.51,
    hit = rail - noseDepth
  // A distance/time table keeps sampling deterministic when scrubbing or rendering in reverse order.
  const n = 1200,
    times = [0]
  let lastSpeed = 0
  for (let i = 1; i <= n; i++) {
    const z = start + ((hit - start) * i) / n
    const travel = terrain.distance(z) - terrain.distance(start)
    const v = Math.sqrt(
      2 * Math.max(0, 9.81 * (terrain.height(start) - terrain.height(z)) - 0.066 * travel),
    )
    const ds = terrain.distance(z) - terrain.distance(z - (hit - start) / n)
    times.push(times[i - 1] + (2 * ds) / (v + lastSpeed))
    lastSpeed = v
  }
  const impact = times[n]
  const duration = (2 * crushTravel) / lastSpeed
  function sample(seconds) {
    if (!Number.isFinite(seconds)) throw Error('Pass time in seconds')
    const t = Math.max(0, seconds)
    let z,
      damage = 0,
      door = 54,
      shock = 0
    if (t < impact) {
      let a = 0,
        b = n
      while (b - a > 1) {
        const mid = (a + b) >> 1
        if (times[mid] > t) b = mid
        else a = mid
      }
      z = start + ((hit - start) * (a + (t - times[a]) / (times[b] - times[a]))) / n
      door -= 1.4 * smoothstep(t, 0, 1.05)
    } else {
      const dt = t - impact
      damage = 1 - (1 - clamp(dt / duration, 0, 1)) ** 2
      const settle = Math.max(0, dt - duration)
      const rebound = 0.369 * (1 - Math.exp(-3.76 * settle) * (1 + 3.76 * settle))
      z = hit + crushTravel * damage - rebound
      door = 52.6 + 7.9 * Math.sin(9 * dt) * Math.exp(-2.4 * dt)
      shock = 0.014 * Math.sin(16 * dt) * Math.exp(-3.45 * dt)
    }
    return {
      x: lane,
      z,
      door: degToRad(door),
      damage,
      shock,
      driver: false,
      neutral: true,
      travel: terrain.distance(z) - terrain.distance(start),
    }
  }
  return { start, hit, impact, duration, approachSpeed: lastSpeed, sample }
}

function defaultDriver(van) {
  return load(
    van ? '../cpp_avatar/kanamori/out/kanamori_v1.vrm' : '../cpp_avatar/out/minase_v3.vrm',
  )
}

async function driver(spec, van, loadDriver) {
  const asset = await loadDriver(van)
  const actor = asset.scene
  if (!van) await sit(asset, spec, false)
  else {
    const { poses } = await (
      await fetch(new URL('../cpp_avatar/kanamori/out/poses.json', import.meta.url))
    ).json()
    const find = (k) => actor.getObjectByName(k)
    for (const [k, v] of Object.entries(poses.drive.bones)) find(k).quaternion.fromArray(v.rotation)
    // Match the original fit from cars3d/pose.js, with both feet down.
    for (const side of ['right', 'left']) {
      const s = side === 'right' ? -1 : 1
      const thigh = find(side + 'UpperLeg')
      thigh.rotation.set(-1.856, 0, 0.033 * s)
      const tibia = new T.Quaternion().setFromEuler(new T.Euler(-0.695, 0, 0.025 * s))
      find(side + 'LowerLeg')
        .quaternion.copy(thigh.quaternion)
        .invert()
        .multiply(tibia)
      find(side + 'Foot')
        .quaternion.copy(tibia)
        .invert()
        .multiply(new T.Quaternion().setFromEuler(new T.Euler(-0.14, 0.049 * s, 0)))
    }
    actor.position.fromArray(spec.driver_hip).sub(find('hips').position)
  }
  actor.traverse((o) => {
    if (o.isSkinnedMesh) {
      o.castShadow = true
      o.frustumCulled = false
    }
    for (const m of [o.material].flat()) if (m) m.toneMapped = false
  })
  const group = new T.Group()
  group.name = van ? 'Kanamori' : 'Minase'
  group.add(actor, belt(spec, van))
  return group
}

function contactShadows(root, spec) {
  const [width, , length] = spec.size_m
  const shade = contact(root, 0, 0, width * 1.59, length * 1.3, 0.006, 0.75)
  const { centers } = spec.wheels
  // A subdivided patch conforms to the small concavity at the end of the grade.
  shade.geometry.dispose()
  shade.geometry = new T.PlaneGeometry(width * 1.59, length * 1.3, 1, 24)
  for (const [x, , z] of Object.values(centers)) contact(root, x, z, 0.67, 0.95, 0.006, 0.91)
  return (height) => {
    const p = shade.geometry.attributes.position
    for (let i = 0; i < p.count; i++) {
      const z = -p.getY(i),
        a = root.rotation.x
      p.setZ(i, height(root.position.z + z * Math.cos(a)) - (root.position.y - z * Math.sin(a)))
    }
    p.needsUpdate = true
  }
}

export async function createSet({ actors = false, distant = true, loadDriver = defaultDriver } = {}) {
  const root = new T.Group()
  const [road, vanAsset, keiAsset, brakeGLB, recGLB] = await Promise.all([
    part('slope'),
    load('../cars3d/out/van.glb'),
    load('../cars3d/out/kei_mint.glb'),
    part('brake'),
    part('recorders'),
  ])
  finish(road)
  road.traverse((o) => {
    if (!o.material) return
    const m = o.material
    if (['Painted stripe', 'Ridges', 'Tall grass', 'Summer foliage'].includes(m.name))
      o.castShadow = false
    if (['Spray', 'Tall grass', 'Summer foliage'].includes(m.name)) m.alphaToCoverage = true
  })
  const layout = road.getObjectByName('World').userData
  const terrain = profile(layout),
    motion = rollPath(layout)
  const van = finish(vanAsset.scene),
    kei = finish(keiAsset.scene)
  const crash = dentVan(van),
    rail = dentRail(road),
    signal = signals(road)
  const mint = controls(kei)
  const recorders = addRecorders(kei, finish(recGLB)),
    parking = addBrake(van, finish(brakeGLB))
  const spec = crash.drive.car.userData,
    keiSpec = mint.car.userData
  const shade = contactShadows(van, spec),
    mintShade = contactShadows(kei, keiSpec)
  const front = crash.drive.car
  const body = new T.Group()
  body.name = 'Suspension'
  for (const o of [...front.children]) {
    if (!/^(Steer_|Axle_)/.test(o.name)) body.add(o)
  }
  front.add(body)
  const [kanamori, minase] = actors
    ? await Promise.all([driver(spec, true, loadDriver), driver(keiSpec, false, loadDriver)])
    : []
  if (actors) {
    body.add(kanamori)
    mint.car.add(minase)
  }
  root.add(road, van, kei)
  if (distant) {
    const vehicles = [
      ['compact_far', 1.75, -84.5, 0, 0xded8c3],
      ['wagon_far', 1.75, -111.3, 0, 0x546880],
      ['sedan_far', 1.75, -128.6, 0, 0xb2bec1],
    ]
    for (const [type, x, z, yaw, color] of vehicles) {
      const car = await vehicle(type, color)
      terrain.place(car, x, z, yaw)
      root.add(car)
    }
  }
  function pose({
    x = layout.lane,
    z = motion.start,
    door = 0,
    damage = 0,
    shock = 0,
    travel = z - motion.start,
    driver = false,
    keiZ = motion.start - 6.96,
    keiX = layout.lane,
    keiDriver = true,
    showKei = true,
    showVan = true,
    signalColor = 'red',
    crossColor = 'red',
    brake = false,
    neutral = false,
    recording = true,
  } = {}) {
    van.visible = showVan
    kei.visible = showKei
    if (actors) {
      kanamori.visible = driver
      minase.visible = keiDriver
    }
    terrain.place(van, x, z, 0, spec.wheels.centers)
    terrain.place(kei, keiX, keiZ, 0, keiSpec.wheels.centers)
    shade(terrain.height)
    mintShade(terrain.height)
    body.rotation.x = shock
    crash.drive.door(door)
    crash.drive.travel(travel)
    mint.travel(terrain.distance(keiZ) - terrain.distance(motion.start - 6.96))
    parking.set(brake, neutral)
    recorders.set(recording)
    crash.set(damage)
    rail.set(damage)
    signal.set(signalColor, crossColor)
    root.updateMatrixWorld(true)
  }
  pose()
  return {
    root,
    road,
    van,
    kei,
    body,
    kanamori,
    minase,
    crash,
    rail,
    signal,
    parking,
    recorders,
    mint,
    layout,
    terrain,
    motion,
    pose,
  }
}
