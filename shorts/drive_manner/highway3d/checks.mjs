import * as T from 'three'
import { queue, stages } from './queue.mjs'
import { model } from './studio.mjs'

function test(value, message) {
  if (!value) throw Error(message)
}
function bounds(root, filter = () => true) {
  const box = new T.Box3(),
    p = new T.Vector3()
  root.updateWorldMatrix(true, true)
  root.traverse((o) => {
    if (!o.isMesh || o.material.name === 'Contact' || !filter(o)) return
    const a = o.geometry.attributes.position
    for (let i = 0; i < a.count; i++)
      box.expandByPoint(p.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld))
  })
  return box
}
const tyre = (o) => ['Sidewall', 'Tread', 'Rubber'].includes(o.material.name)
const rounded = (n) => +n.toFixed(6)

export async function audit() {
  const q = await queue({ drivers: false, withOfficer: false })
  const { van, rig, patrol } = q
  const fl = van.getObjectByName('Wheel_FL')
  const rl = van.getObjectByName('Wheel_RL')
  const originals = new Map()
  rl.traverse((o) => {
    if (o.isMesh) originals.set(o.material.name, o.geometry)
  })
  const rubber = []
  fl.traverse((o) => {
    if (!o.isMesh || !tyre(o)) return
    const ref = originals.get(o.material.name)
    test(ref && o.geometry !== ref, 'Four-wheel data aliased')
    rubber.push([o.geometry.attributes.position, ref.attributes.position])
  })
  test(rubber.length === 3, 'Unexpected tyre materials')
  const weights = [],
    checks = {}
  let minGround = Infinity,
    maxGround = -Infinity,
    widest = 0
  for (let i = 0; i <= 100; i++) {
    const k = i / 100,
      t = i / 30
    const state = rig.set(k, t, { distance: t * 3.25 })
    const b = bounds(fl, tyre),
      width = b.max.x - b.min.x
    minGround = Math.min(minGround, b.min.y)
    maxGround = Math.max(maxGround, b.min.y)
    widest = Math.max(widest, width)
    test(rig.warning.visible === i > 0, 'Warning did not toggle')
    test(Math.abs(b.min.y) < 0.00015, 'Tyre off pavement')
    if (i % 25 === 0)
      weights.push({
        weight: k,
        widthM: rounded(width),
        minY: rounded(b.min.y),
        axleM: rounded(rig.axle.position.y),
        tiltRadians: state.tilt,
      })
  }
  test(widest > weights[0].widthM + 0.064, 'No load bulge')
  for (const id of ['FR', 'RR', 'RL']) {
    const b = bounds(van.getObjectByName('Wheel_' + id), tyre)
    test(Math.abs(b.min.y) < 0.00015, 'Healthy tyre off pavement')
  }
  rig.set(0, 0, { distance: 0 })
  for (const [actual, original] of rubber)
    test(
      actual.array.every((v, i) => v === original.array[i]),
      'Deformation not reversible',
    )
  checks.puncture = {
    weights,
    samples: 101,
    rolledMetres: 10.833333,
    sharedBuffersDetached: true,
    reversible: true,
    healthyWheelsGrounded: true,
    minGroundM: rounded(minGround),
    maxGroundM: rounded(maxGround),
  }
  const sequence = []
  for (const t of [0.01, 0.41, 0.73, 1.12]) {
    rig.set(0.75, t)
    const lit = []
    van.traverse((o) => {
      if (o.material?.emissive?.getHex() === 0xff6200 && o.material.emissiveIntensity > 1)
        lit.push(o.material.name)
    })
    test(lit.length === (t % 0.72 < 0.36 ? 4 : 0), 'Indicator channel count')
    sequence.push({ t, lit })
  }
  checks.hazard = sequence
  const rotor = patrol.getObjectByName('RotorLA'),
    m = patrol.getObjectByName('Lightbar')
  let light
  m.traverse((o) => {
    if (o.material?.name === 'Flare') light = o.material
  })
  patrol.beacon(0, false)
  test(light.emissiveIntensity === 0, 'Beacon switch')
  const a = rotor.rotation.y
  patrol.beacon(0.25)
  test(light.emissiveIntensity > 0 && rotor.rotation.y !== a, 'No active rotor')
  checks.beacon = { advanceRad: rounded(rotor.rotation.y - a), seconds: 0.25 }
  const carBoxes = new Map()
  q.pose()
  const all = [...q.units, q.mint, q.yellow, q.van, q.patrol, ...q.distantCars]
  for (const car of all) {
    const b = bounds(car)
    b.translate(car.position.clone().negate())
    carBoxes.set(car, b)
  }
  const clearance = {}
  for (const [name, stage] of Object.entries(stages)) {
    q.pose(stage)
    const boxes = all.map((car) => carBoxes.get(car).clone().applyMatrix4(car.matrixWorld))
    let gap = Infinity
    for (let i = 0; i < boxes.length; i++) {
      const b = boxes[i]
      for (const other of boxes.slice(i + 1)) {
        // Conservative rotated bounding boxes. One overlapping axis is expected.
        const distance = Math.hypot(
          Math.max(0, other.min.z - b.max.z, b.min.z - other.max.z),
          Math.max(0, other.min.x - b.max.x, b.min.x - other.max.x),
        )
        test(distance > 0.02, 'Vehicle overlap at ' + name + ' index ' + i + ' vs ' + boxes.indexOf(other))
        gap = Math.min(gap, distance)
      }
    }
    clearance[name] = rounded(gap)
  }
  checks.vehicleGapM = clearance
  q.pose({ x: 5.05, z: 6 })
  const center = q.rig.axle.getWorldPosition(new T.Vector3())
  const error = Math.hypot(center.x - q.debris.position.x, center.z - q.debris.position.z)
  test(error < 1e-5, 'Wheel path misses bracket')
  checks.puncture.targetOffsetM = rounded(error)
  const road = await model('highway')
  const b = bounds(road.getObjectByName('Road'))
  checks.road = {
    ...road.getObjectByName('World').userData,
    roadBounds: [b.min.toArray(), b.max.toArray()],
  }
  const sums = {}
  for (const n of ['jam', 'mint', 'dash']) {
    q.pose(stages[n])
    const camera = q.cameraMount.getWorldPosition(new T.Vector3())
    if (n === 'dash') checks.dashEye = camera.toArray().map(rounded)
    let count = 0
    const add = (o) => {
      if (o.isMesh) count += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3
    }
    q.root.traverseVisible(add)
    road.traverseVisible(add)
    sums[n] = count
  }
  checks.meshTrianglesWithoutDrivers = sums
  return checks
}
