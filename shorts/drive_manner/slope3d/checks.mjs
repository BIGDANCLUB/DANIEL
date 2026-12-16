import * as T from 'three'
import { createSet } from './stage.mjs'
import { noseDepth } from './impact.mjs'

function assert(condition, why) {
  if (!condition) throw Error(why)
}
function triangles(root) {
  let n = 0
  root.traverse((o) => {
    if (o.isMesh) n += (o.geometry.index || o.geometry.attributes.position).count / 3
  })
  return n
}
function restored(pieces) {
  for (const { src, geom } of pieces) {
    for (const a of ['position', 'normal']) {
      const p = src.attributes[a].array,
        q = geom.attributes[a].array
      assert(
        p !== q && p.length === q.length && p.every((v, i) => v === q[i]),
        a + ' did not reset exactly',
      )
    }
  }
}
function movement(pieces, sign) {
  let max = 0
  for (const { src, geom, changes } of pieces) {
    for (const [i] of changes) {
      const delta = geom.attributes.position.getZ(i) - src.attributes.position.getZ(i)
      assert(Number.isFinite(delta), 'A non-finite vertex was produced')
      max = Math.max(max, delta * sign)
    }
  }
  return max
}

// Interpolate the two triangles of a W strip cell at (x,y), using the actual deformed vertices.
// Limit the spatial index to the strip opposite the bumper.
function beamDepth(rail) {
  const part = rail.pieces.find((p) => p.changes.length > 500)
  const { position } = part.geom.attributes
  const index = part.geom.index.array
  const cols = new Map()
  for (let i = 0; i < index.length; i += 3) {
    const a = index[i],
      b = index[i + 1],
      c = index[i + 2]
    const x = position.getX(a),
      y = position.getY(a)
    if (Math.abs(x) > 1.2) continue
    const dx = position.getX(b) - x,
      dy = position.getY(b) - y,
      ex = position.getX(c) - x,
      ey = position.getY(c) - y
    const det = dx * ey - ex * dy
    if (Math.abs(det) < 1e-10) continue
    const left = Math.floor((x + Math.min(0, dx, ex)) * 32)
    const right = Math.floor((x + Math.max(0, dx, ex)) * 32)
    for (let j = left; j <= right; j++) {
      if (!cols.has(j)) cols.set(j, [])
      cols.get(j).push({ x, y, dx, dy, ex, ey, det, a, b, c })
    }
  }
  return (px, py) => {
    for (const { x, y, dx, dy, ex, ey, det, a, b, c } of cols.get(Math.floor(px * 32)) || []) {
      const u = ((px - x) * ey - (py - y) * ex) / det
      const v = (dx * (py - y) - dy * (px - x)) / det
      if (u >= -1e-7 && v >= -1e-7 && u + v <= 1.0000001)
        return (1 - u - v) * position.getZ(a) + u * position.getZ(b) + v * position.getZ(c)
    }
    return Infinity
  }
}

export async function check() {
  const set = await createSet()
  const { layout, terrain, crash, rail, van, recorders, signal, parking, motion, body } = set
  assert(Math.abs(terrain.height(-106) - terrain.height(-6) - 7.5) < 1e-8, 'Grade mismatch')
  const spec = crash.drive.car.userData.wheels
  const { height } = terrain
  const controls = ['red', 'yellow', 'green', 'off']
  for (const main of controls)
    for (const cross of controls) {
      signal.set(main, cross)
      for (const [name, head] of Object.entries(signal.heads)) {
        assert(Object.keys(head).length === 3, 'Missing signal lens')
        for (const [key, m] of Object.entries(head))
          assert(
            m.emissiveIntensity > 0 === (key === (name === 'Downhill' ? main : cross)),
            'Inconsistent signal',
          )
      }
    }
  for (const b of [true, false]) {
    parking.set(b, !b)
    recorders.set(b)
    assert(
      parking.on.visible === b && parking.off.visible !== b && parking.neutral.visible !== b,
      'Parking display',
    )
    assert(
      recorders.lamps.length === 4 && recorders.lamps.every((m) => m.emissiveIntensity > 0 === b),
      'Recording LED',
    )
  }
  const steps = []
  for (const damage of [0, 0.5, 1, 0]) {
    set.pose({ damage })
    steps.push({ damage, van: movement(crash.pieces, -1), rail: movement(rail.pieces, 1) })
  }
  for (const key of ['van', 'rail']) {
    assert(
      steps[2][key] > 0.07 && Math.abs(steps[1][key] * 2 - steps[2][key]) < 2e-6,
      'Nonlinear or absent dent',
    )
  }
  restored(crash.pieces)
  restored(rail.pieces)
  assert(
    recorders.front.getWorldDirection(new T.Vector3()).z > 0.95 &&
      recorders.rear.getWorldDirection(new T.Vector3()).z < -0.95,
    'Recorder orientation',
  )
  const frames = Math.ceil((motion.impact + 2.31) * 24)
  const wheels = spec.spin_nodes.map((k) => van.getObjectByName(k))
  const door = van.getObjectByName('Door_R')
  const tyre = new T.Vector3()
  let maxAxleError = 0,
    minDoor = Infinity,
    maxDoor = 0,
    last = -Infinity
  for (let i = 0; i < frames; i++) {
    const t = i / 24
    const p = motion.sample(t)
    set.pose(p)
    assert(
      p.driver === false && !set.kanamori && !parking.on.visible && parking.neutral.visible,
      'Cabin state',
    )
    assert(p.z >= last || t > motion.impact + motion.duration, 'Motion reversed before collision')
    last = p.z
    assert(p.damage === 0 || t > motion.impact, 'Early deformation')
    minDoor = Math.min(minDoor, door.rotation.y)
    maxDoor = Math.max(maxDoor, door.rotation.y)
    for (const wheel of wheels) {
      assert(Math.abs(wheel.rotation.x * spec.radius - p.travel) < 1e-8, 'Wheel travel')
      wheel.getWorldPosition(tyre)
      tyre.addScaledVector(new T.Vector3(0, -1, 0).applyQuaternion(van.quaternion), spec.radius)
      maxAxleError = Math.max(maxAxleError, Math.abs(tyre.y - height(tyre.z)))
    }
  }
  assert(minDoor > 0.85 && maxDoor < 1.084 && maxAxleError < 0.00015, 'Door angle or wheel contact')
  let plate
  van.getObjectByName('Nose').traverse((o) => {
    if (o.material?.name === 'Plate') plate = o
  })
  const ray = new T.Raycaster(new T.Vector3(), new T.Vector3(0, 0, -1), 0, 0.7)
  let closest = Infinity,
    critical = null,
    initialGap = null
  const point = new T.Vector3()
  for (let k = 0; k <= 30; k++) {
    const p = motion.sample(motion.impact + (motion.duration * k) / 30)
    set.pose(p)
    const depth = beamDepth(rail)
    for (const { geom, changes } of crash.pieces) {
      const pos = geom.attributes.position
      for (const [i] of changes) {
        point.fromBufferAttribute(pos, i).applyMatrix4(body.matrixWorld)
        if (point.y < 0.37 || point.y > 0.76 || point.z < layout.rail - 0.14) continue
        const gap = layout.rail + depth(point.x - layout.lane, point.y) - point.z
        if (gap < closest) {
          closest = gap
          critical = { k, at: point.toArray() }
        }
      }
    }
    // The plate face spans the beam without a vertex in its centre. Sample its interior too.
    for (let i = -14; i <= 14; i++)
      for (let j = 0; j <= 16; j++) {
        const x = i * 0.01,
          y = 0.436 + j * 0.0045
        ray.ray.origin.set(layout.lane + x, y, layout.rail + 0.25)
        const face = ray.intersectObject(plate, false)[0]
        if (!face) continue
        const gap = layout.rail + depth(x, y) - face.point.z
        if (gap < closest) {
          closest = gap
          critical = { k, at: face.point.toArray() }
        }
      }
    if (!k) initialGap = closest
  }
  const stopGap = layout.stopLine - (motion.start + noseDepth) - 0.228
  assert(stopGap > 0, 'Initial pose over the stop line')
  assert(Math.abs(initialGap) < 0.001, 'The van is not touching the rail at impact')
  console.log('Contact test', closest, JSON.stringify(critical))
  assert(closest > -0.0004, 'Excessive penetration of beam by van vertices')
  set.pose()
  restored(crash.pieces)
  restored(rail.pieces)
  return {
    units: 'metres, seconds, radians',
    grade: layout.grade,
    stopGap,
    frames,
    fps: 24,
    actorFreeAssemblyTriangles: triangles(set.root),
    signalCombinations: 16,
    recorderLeds: recorders.lamps.length,
    minDoor,
    maxDoor,
    maxAxleError,
    steps,
    exactReset: true,
    impact: motion.impact,
    compression: motion.duration,
    approachSpeed: motion.approachSpeed,
    initialGap,
    minSampledGap: closest,
    contactSamples: 31,
    start: motion.sample(0),
    hit: motion.sample(motion.impact),
    settled: motion.sample(10),
  }
}
