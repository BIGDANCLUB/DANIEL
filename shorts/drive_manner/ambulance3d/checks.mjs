import * as T from 'three'
import { ambulance } from './ambulance.mjs'

const assert = (condition, message) => {
  if (!condition) throw Error(message)
}
const get = (car, name) => {
  const o = car.getObjectByName(name)
  assert(o, 'Missing node ' + name)
  return o
}
const pos = (o) => o.getWorldPosition(new T.Vector3())
const close = (x, y) => Math.abs(x - y) < 0.00001
const intensity = (car, name, type) => {
  let result
  get(car, name).traverse((o) => {
    if (o.material?.name === type) result = Math.max(result ?? 0, o.material.emissiveIntensity)
  })
  assert(result !== undefined, name + ' lacks ' + type)
  return result
}

async function test(far, seats, stats) {
  const car = await ambulance({ far })
  const other = await ambulance({ far, halos: false, spill: false, shadows: false })
  const root = get(car, 'World')
  const config = root.userData
  assert(config.far === far, 'LOD switch')
  const fields = [
    'driver_hip',
    'passenger_hip',
    'floor_y',
    'steering_center',
    'steering_axis',
    'steering_radius',
    'steering_node',
  ]
  for (const key of fields)
    assert(JSON.stringify(config[key]) === JSON.stringify(seats[key]), 'Driver data ' + key)
  const pivot = get(car, config.steering_node)
  assert(pos(pivot).distanceTo(new T.Vector3(...seats.steering_center)) < 0.00001, 'Steering centre')
  for (const seat of seats.seats)
    assert(pos(get(car, seat.node)).distanceTo(new T.Vector3(...seat.hip)) < 0.00001, seat.node + ' hip')
  let triangles = 0,
    markings = 0,
    glass = 0
  root.traverse((o) => {
    if (!o.isMesh) return
    triangles += o.geometry.index.count / 3
    if (o.material.name === 'Marking') {
      markings++
      assert(o.material.map.image.width === 1024, 'Missing embedded artwork')
    }
  })
  get(car, 'Door_R').traverse((o) => {
    if (o.material?.name === 'Window' && o.material.transparent && o.material.opacity < 0.4) glass++
  })
  assert(markings === 4 && glass > 0, 'Four markings and clear driver window')
  assert(stats.triangles === triangles && triangles <= (far ? 20000 : 400000), 'Triangle count')
  assert(stats.bytes < 4e7, 'GLB size')
  const wheels = root.children.filter((o) => o.name.startsWith('Wheel_'))
  assert(wheels.length === 4 && close(config.radius, seats.wheels.radius), 'Wheel config')
  let minGround = Infinity,
    maxGround = -Infinity,
    maxPivotError = 0
  for (let i = 0; i <= 64; i++) {
    const distance = (i - 32) * 0.083
    car.travel(distance)
    car.updateMatrixWorld(true)
    for (const w of wheels) {
      assert(close(w.rotation.x, distance / config.radius), 'Signed rolling distance')
      const center = new T.Vector3(
        ((w.userData.side === 'R' ? -1 : 1) * seats.wheels.track) / 2,
        config.radius,
        config.axles[Number(w.userData.front)],
      )
      maxPivotError = Math.max(maxPivotError, pos(w).distanceTo(center))
      const foot = new T.Box3().setFromObject(w, true).min.y
      maxGround = Math.max(foot, maxGround)
      minGround = Math.min(foot, minGround)
    }
  }
  assert(
    maxPivotError < 1e-5 && minGround > -0.0001 && maxGround < (far ? 0.005 : 0.0005),
    'Tyre contact ' + JSON.stringify({ far, minGround, maxGround, maxPivotError }),
  )
  car.travel(0)
  for (const name of ['Door_R', 'Door_L', 'Slide_R', 'Slide_L', 'Liftgate']) {
    const obj = get(car, name),
      home = obj.position.clone()
    const p = new T.Vector3(0.013, 0.042, -0.352)
    const a = obj.localToWorld(p.clone())
    car.door(name, 1)
    assert(obj.localToWorld(p.clone()).distanceTo(a) > 0.2, name + ' motion')
    if (!name.startsWith('Slide')) assert(home.distanceTo(obj.position) < 1e-7, name + ' hinge')
    car.door(name, 0)
    assert(obj.localToWorld(p.clone()).distanceTo(a) < 1e-6, name + ' reset')
  }
  const pulse = (side, on) => {
    for (const part of ['Roof', 'Rear', 'Side', 'Grille']) {
      const lamp = 'Beacon' + part + '_' + side
      const power = intensity(car, lamp, 'Lamp core')
      assert(on ? power > 2 : power === 0, lamp + ' timing ' + power)
      assert(intensity(other, lamp, 'Lamp core') === 0, 'Material leakage ' + lamp)
    }
  }
  for (const [t, left, right] of [
    [0.04, true, false],
    [0.204, true, false],
    [0.322, false, false],
    [0.411, false, true],
    [0.566, false, true],
    [0.761, true, false],
  ]) {
    car.siren(t)
    pulse('L', left)
    pulse('R', right)
    for (const light of car.children.filter((o) => o.isPointLight)) {
      assert(light.intensity > 0 === (left || right), 'Light power')
      if (left || right) assert(light.position.x > 0 === left, 'Light position')
    }
  }
  const spill = car.children.filter((o) => o.isPointLight).length
  assert(spill >= 2, 'Real lights for reflection on nearby surfaces')
  car.signal('left', 0.1).brake(true).headlights(true).siren(0.41)
  for (const k of ['C', 'R', 'L']) {
    assert(intensity(car, 'Brake_' + k, 'Brake strip') > 3, 'Brake ' + k)
    assert(intensity(other, 'Brake_' + k, 'Brake strip') === 0, 'Brake leakage')
  }
  for (const k of ['L', 'R']) assert(intensity(car, 'Headlight_' + k, 'Headlamp') > 4, 'Headlamp ' + k)
  for (const [side, time, l, r] of [
    ['left', 0, true, false],
    ['right', 0.19, false, true],
    ['hazard', 0.81, true, true],
    ['hazard', 0.39, false, false],
    [false, 0, false, false],
  ]) {
    car.signal(side, time)
    for (const part of ['Front', 'Rear', 'Side']) {
      for (const k of ['L', 'R']) {
        const name = 'Signal' + part + '_' + k
        assert(intensity(car, name, 'Indicator') > 4 === (k === 'L' ? l : r), name + ' signal')
        assert(intensity(other, name, 'Indicator') === 0, name + ' leakage')
      }
    }
  }
  car.siren(0.04, false).brake(false).headlights(false)
  pulse('L', false)
  pulse('R', false)
  for (const k of ['C', 'R', 'L']) assert(intensity(car, 'Brake_' + k, 'Brake strip') === 0, 'Brake off')
  return {
    triangles,
    bytes: stats.bytes,
    wheelPivots: wheels.map((o) => o.position.toArray()),
    maxPivotError,
    minGround,
    maxGround,
    transparentDriverWindow: true,
    markings,
    spill,
    lightsIndependent: true,
    doorsReset: true,
    seatPivotsMatch: true,
    driverDataMatch: true,
  }
}

export async function audit() {
  const read = (path) => fetch(new URL('./out/' + path + '.json', import.meta.url)).then((r) => r.json())
  const seats = (await read('seats')).cars.ambulance
  const stats = await read('stats')
  const result = { three: T.REVISION }
  for (const name of ['ambulance', 'ambulance_far'])
    result[name] = await test(name.endsWith('_far'), seats, stats[name])
  return result
}
