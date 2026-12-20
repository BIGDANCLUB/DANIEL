// Run against the assets and controls used in the actual browser renders.
import * as T from 'three'
import { createSet, widening } from './stage.mjs'
import { contactSpan, compression, lateral, sample as sampleWithOptions } from './motion.mjs'

function assert(ok, why) {
  if (!ok) throw Error(why)
}

function triangles(root) {
  let n = 0
  root.traverse((o) => {
    if (o.isMesh) n += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3
  })
  return n
}

// Z buffers on a one-millimetre grid in the common XY plane of the bumpers.
// Account for the lateral misalignment. Test faces, not only vertices: the
// plate edge can touch in the middle of a large panel of the other car.
function depth(car, front) {
  const w = 1450,
    h = 970,
    field = new Float32Array(w * h)
  const dir = front ? 1 : -1
  for (const node of front ? ['Frame', 'Nose', 'LightOptics'] : ['Fascia', 'Coachwork']) {
    car.getObjectByName(node).traverse((o) => {
      if (!o.isMesh || o.name.endsWith('Scuff')) return
      const p = o.geometry.attributes.position,
        idx = o.geometry.index.array
      const x = (i) => 1000 * (p.getX(i) + (front ? 0 : lateral)) + 470
      const y = (i) => 1000 * p.getY(i) - 120
      const z = (i) => dir * p.getZ(i)
      for (let k = 0; k < idx.length; k += 3) {
        const a = idx[k],
          b = idx[k + 1],
          c = idx[k + 2]
        const az = z(a),
          bz = z(b),
          cz = z(c)
        if (Math.max(az, bz, cz) < 2.36) continue
        const x0 = x(a),
          x1 = x(b),
          x2 = x(c),
          y0 = y(a),
          y1 = y(b),
          y2 = y(c)
        const det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if (Math.abs(det) < 1e-9) continue
        const lo = Math.max(0, Math.ceil(Math.min(x0, x1, x2)))
        const hi = Math.min(w - 1, Math.floor(Math.max(x0, x1, x2)))
        const bottom = Math.max(0, Math.ceil(Math.min(y0, y1, y2)))
        const top = Math.min(h - 1, Math.floor(Math.max(y0, y1, y2)))
        for (let j = bottom; j <= top; j++)
          for (let i = lo; i <= hi; i++) {
            const f = ((y1 - y2) * (i - x2) + (x2 - x1) * (j - y2)) / det
            const g = ((y2 - y0) * (i - x2) + (x0 - x2) * (j - y2)) / det
            if (f < -1e-7 || g < -1e-7 || f + g > 1.0000001) continue
            const d = az * f + bz * g + cz * (1 - f - g)
            const id = j * w + i
            if (field[id] < d) field[id] = d
          }
      }
    })
  }
  return field
}

export function inspectBumpers(set) {
  const rear = depth(set.sedan, false)
  const measurements = []
  let maxDepth = 0,
    changed = 0
  const { damage } = set
  for (const value of [0, 0.25, 0.5, 0.75, 1]) {
    damage.set(value)
    const front = depth(set.van, true)
    let span = 0
    for (let j = 0; j < rear.length; j++) span = Math.max(span, rear[j] + front[j])
    const gap = contactSpan - value * compression - span
    measurements.push({ weight: value, clearanceMm: +(gap * 1000).toFixed(4) })
    assert(gap >= 0 && gap < 0.001, 'Check contact clearance at ' + value + ': ' + gap)
    assert(
      damage.layers.every((o) => o.visible === value > 0),
      'Missing or persistent scuff',
    )
    for (const { src, dest, change } of damage.pieces) {
      if (value === 1) changed += change.length
      for (const [i, d] of change) {
        const shift = src.attributes.position.getZ(i) - dest.attributes.position.getZ(i)
        maxDepth = Math.max(maxDepth, shift)
        assert(Math.abs(shift - value * d) < 0.000001, 'Wrong dent interpolation')
        const n = new T.Vector3().fromBufferAttribute(dest.attributes.normal, i)
        assert(Math.abs(n.length() - 1) < 0.001, 'Invalid normal')
      }
    }
  }
  assert(maxDepth > 0.01 && maxDepth < 0.05 && damage.layers.length >= 2, 'Bumper displacement')
  assert(damage.set(2) === 1 && damage.set(-1) === 0, 'Clamp weight')
  for (const { src, dest } of damage.pieces)
    for (const key of ['position', 'normal']) {
      const a = src.attributes[key].array,
        b = dest.attributes[key].array
      assert(a !== b && a.every((v, i) => v === b[i]), 'Restoring ' + key)
    }
  return { measurements, changedVertices: changed, maxDepthMm: +(1000 * maxDepth).toFixed(3), restored: true }
}

function lampChecks(set) {
  const { sample, timing } = set
  const events = []
  const rearLight = (car) => {
    const pair = []
    car.getObjectByName('Liftgate').traverse((o) => {
      if (Array.isArray(o.material) && o.material[0].name === 'Amber')
        pair.push(...o.material.map((m) => m.emissiveIntensity > 3))
    })
    return pair
  }
  let previous = false
  for (let i = 0; i <= 3600; i++) {
    const t = 14 + i / 1000
    const s = sample(t)
    const state = set.lights.kei.set(s.kei)
    const both = state.left && state.right
    if (both) assert(Math.abs(s.kei.x - 1.75) < 0.0001 && s.kei.yaw === 0, 'Flash before merge')
    const lenses = rearLight(set.kei)
    assert(
      lenses.length === 2 && lenses.filter(Boolean).length === Number(state.left) + Number(state.right),
      'Actual rear lens state at ' + t,
    )
    if (both !== previous) events.push({ seconds: +t.toFixed(3), on: both })
    previous = both
  }
  assert(
    events.length === 4 && events[0].seconds === timing.thanks && !previous,
    'Expected two complete flashes',
  )
  for (const channel of ['van', 'sedan', 'kei', 'lead', 'give']) {
    const lights = set.lights[channel]
    for (const key of ['brake', 'left', 'right'])
      assert(lights.bank[key].length, 'Missing ' + channel + ' ' + key)
    const l = lights.set({ signal: 'left' })
    const r = lights.set({ signal: 'right' })
    assert(l.left && !l.right && !r.left && r.right, 'Independent turn lamps')
  }
  assert(!set.pose(timing.brake - 0.001).sedan.brake && set.pose(timing.brake).sedan.brake, 'Brake timing')
  for (const [k, t] of [
    ['van', 6.8],
    ['sedan', 6.56],
  ]) {
    const on = set.pose(t + 0.18)[k],
      off = set.pose(t + 0.54)[k]
    assert(on.left && on.right && on.brake && !off.left && !off.right && off.brake, 'Hazard and brake: ' + k)
  }
  const initial = sample(0),
    stopped = sample(timing.impact)
  const gap = (s) => s.van.z - s.give.z - 2.499 - 2.46
  assert(gap(stopped) - gap(initial) > 3, 'Blue car should open space')
  return { thanks: events, initialGapM: +gap(initial).toFixed(3), stoppedGapM: +gap(stopped).toFixed(3) }
}

// Conservative oriented rectangles including mirrors. The one intentionally
// touching pair is tested separately on the meshes during the approach.
function bounds(car) {
  const box = new T.Box3()
  car.updateMatrixWorld(true)
  const inverse = car.matrixWorld.clone().invert()
  car.traverse((o) => {
    if (!o.isMesh || o.material?.name === 'Contact' || o.isSkinnedMesh) return
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox()
    box.union(
      o.geometry.boundingBox.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(inverse, o.matrixWorld)),
    )
  })
  return [Math.max(-box.min.x, box.max.x), Math.max(-box.min.z, box.max.z)]
}
// No mirror at a bumper corner: use the actual XZ hull for the two cars
// pulling onto the shoulder. Include both mirrors and all front trim.
function footprint(car) {
  const inv = car.matrixWorld.clone().invert()
  const pts = []
  const v = new T.Vector3()
  car.traverse((o) => {
    if (!o.isMesh || o.material?.name === 'Contact' || o.isSkinnedMesh) return
    const m = inv.clone().multiply(o.matrixWorld)
    const pos = o.geometry.attributes.position
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(m)
      if (Math.abs(v.x) > 0.7 || Math.abs(v.z) > 2) pts.push([v.x, v.z])
    }
  })
  pts.sort((a, b) => a[0] - b[0] || a[1] - b[1])
  function sweep(points) {
    const hull = []
    for (const p of points) {
      while (hull.length > 1) {
        const a = hull.at(-2),
          b = hull.at(-1)
        if ((b[0] - a[0]) * (p[1] - a[1]) > (b[1] - a[1]) * (p[0] - a[0])) break
        hull.pop()
      }
      hull.push(p)
    }
    return hull.slice(0, -1)
  }
  return [...sweep(pts), ...sweep(pts.reverse())]
}
function separated(a, b) {
  const dx = b.x - a.x,
    dz = b.z - a.z
  const c = Math.abs(a.c * b.c + a.s * b.s),
    s = Math.abs(a.c * b.s - a.s * b.c)
  const axis = (p, q) =>
    Math.max(
      Math.abs(dx * p.c - dz * p.s) - p.w - q.w * c - q.l * s,
      Math.abs(dx * p.s + dz * p.c) - p.l - q.l * c - q.w * s,
    )
  return Math.max(axis(a, b), axis(b, a))
}

export function pathChecks(set) {
  const vehicles = ['van', 'sedan', 'kei', 'lead', 'give'].map((name) => [name, set[name]])
  for (const [i, f] of set.flows.entries()) vehicles.push([f.lane + i, f.car])
  const boxes = vehicles.map(([name, car]) => {
    const [w, l] = bounds(car)
    const vertices = ['van', 'sedan'].includes(name)
      ? footprint(car)
      : [
          [w, l],
          [-w, l],
          [w, -l],
          [-w, -l],
        ]
    return { name, car, w, l, vertices }
  })
  let min = 100,
    at,
    names,
    edge = 100,
    where,
    maxSteer = 0
  const n = 26 * 48
  for (let j = 0; j <= n; j++) {
    const t = j / 48,
      s = set.sample(t)
    set.pose(s)
    for (const b of boxes) {
      b.x = b.car.position.x
      b.z = b.car.position.z
      b.c = Math.cos(b.car.rotation.y)
      b.s = Math.sin(b.car.rotation.y)
      if (b.name.startsWith('opposing')) continue
      for (const [x, z] of b.vertices) {
        const xx = b.x + x * b.c + z * b.s,
          zz = b.z + z * b.c - x * b.s
        const limit = Math.min(xx + 4.23, 6.43 + widening(set.layout, zz) - xx)
        if (limit < edge) {
          edge = limit
          where = { name: b.name, t, x, z, xx, zz }
        }
      }
    }
    for (let i = 0; i < boxes.length; i++)
      for (let k = i + 1; k < boxes.length; k++) {
        const a = boxes[i],
          b = boxes[k]
        if (i === 0 && k === 1 && t < 9) continue
        if (Math.abs(b.z - a.z) > 17 || Math.abs(b.x - a.x) > 10) continue
        const dist = separated(a, b)
        if (dist < min) {
          min = dist
          at = t
          names = [a.name, b.name]
        }
      }
    maxSteer = Math.max(maxSteer, Math.abs(s.kei.turn), Math.abs(s.van.turn))
    if (t >= 6 && t <= 7.45)
      assert(s.sedan.z - s.van.z >= contactSpan - compression * s.damage - 1e-6, 'Body overlap')
  }
  assert(min > 0, 'Intersecting cars: ' + [min, at, ...names])
  assert(edge > 0, 'Rail contact: ' + edge + JSON.stringify(where))
  assert(maxSteer < (25 * Math.PI) / 180, 'Steering limit')
  const hit = set.timing.impact
  const speed = (set.sample(hit).van.z - set.sample(hit - 0.01).van.z) * 100
  assert(Math.abs(speed - 1.25) < 1e-6, 'Check impact speed')
  const stopped = set.sample(24)
  assert(stopped.roadside && stopped.sedan.x === 5.05 && stopped.van.x === 5.05, 'Stopped on shoulder')
  return {
    vehicles: boxes.length,
    samples: n + 1,
    hz: 48,
    minSeparationM: +min.toFixed(4),
    names,
    atSeconds: +at.toFixed(3),
    railClearanceM: +edge.toFixed(4),
    closestToRail: where.name,
    maxSteeringDeg: +((180 * maxSteer) / Math.PI).toFixed(3),
    impactSpeedKmh: +(speed * 3.6).toFixed(3),
  }
}

export async function check() {
  const set = await createSet({ actors: false })
  const trianglesWithoutActors = triangles(set.root)
  const contact = inspectBumpers(set)
  const lights = lampChecks(set)
  const traffic = pathChecks(set)
  const side = (sample) => JSON.stringify({ sample, pose: set.pose(sample) })
  const first = side(set.sample(12.9))
  set.pose(24.7)
  assert(first === side(set.sample(12.9)), 'Repeatable sample')
  set.showText(false)
  const objects = set.road.getObjectByName('World').children
  assert(
    objects.filter((o) => o.name.startsWith('Gantry')).every((o) => !o.visible),
    'Lettering still present',
  )
  assert(set.road.getObjectByName('MainWarning').visible, 'Missing pictogram')
  for (const t of [15.1, 15.38, 15.82, 16.1]) {
    const p = sampleWithOptions(t, { thanks: false })
    const lamps = set.pose(p)
    assert(!lamps.kei.left && !lamps.kei.right, 'Optional flash still present')
  }
  const cleared = set.cleared(12.88)
  set.pose(cleared)
  assert(
    set.triangle.visible && set.sedan.position.x === 5.05 && set.van.position.x === 5.05,
    'Shoulder cutaway',
  )
  assert(!set.sedan.getObjectByName('BackgroundDriver').visible, 'Sedan not empty')
  set.pose(0)
  assert(
    !set.triangle.visible && set.sedan.getObjectByName('BackgroundDriver').visible,
    'Early shoulder scene',
  )
  return {
    trianglesWithoutActors,
    contact,
    lights,
    traffic,
    alternate: { noThanks: true, pictogram: true, parked: true },
  }
}
