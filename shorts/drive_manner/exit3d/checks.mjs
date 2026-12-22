// Geometry, traffic and timing checks performed on the actual loaded GLBs.
import * as T from 'three'
import { createSet } from './stage.mjs'
import { line, followers, stream, rampX, sample, timing, driverIds } from './motion.mjs'
const round = (v) => Math.round(v * 1e5) / 1e5
const assert = (cond, msg) => {
  if (!cond) throw Error(msg)
}
const vec = (...args) => new T.Vector3(...args)

function bounds(car, person) {
  const inverse = car.matrixWorld.clone().invert(),
    box = new T.Box3()
  const p = vec()
  car.traverse((o) => {
    if (!o.isMesh || o.material?.name === 'Contact' || o.isSkinnedMesh) return
    for (let parent = o; parent; parent = parent.parent)
      if (parent === person?.group || parent.name === 'BackgroundDriver') return
    const m = new T.Matrix4().multiplyMatrices(inverse, o.matrixWorld)
    const pos = o.geometry.attributes.position
    for (let i = 0; i < pos.count; i++) box.expandByPoint(p.fromBufferAttribute(pos, i).applyMatrix4(m))
  })
  return box
}
function footprint(p, b) {
  const c = Math.cos(p.yaw),
    s = Math.sin(p.yaw)
  const { min, max } = b
  const w = (max.x - min.x) / 2,
    l = (max.z - min.z) / 2
  const x = p.x + (max.x - w) * c + (max.z - l) * s,
    z = p.z - (max.x - w) * s + (max.z - l) * c
  const points = []
  for (const dx of [-w, w])
    for (const dz of [-l, l]) points.push([x + c * dx + s * dz, z - s * dx + c * dz])
  return { x, z, c, s, w, l, points, r: Math.hypot(w, l), rear: z - l, front: z + l }
}
// A separating axis must exist even for a rotated delivery truck on the ramp.
function separate(a, b) {
  const dx = b.x - a.x,
    dz = b.z - a.z
  if (Math.abs(dx) > a.r + b.r || Math.abs(dz) > a.r + b.r) return true
  const cos = Math.abs(a.c * b.c + a.s * b.s),
    sin = Math.abs(a.c * b.s - a.s * b.c)
  return (
    Math.abs(a.c * dx - a.s * dz) > a.w + cos * b.w + sin * b.l ||
    Math.abs(a.s * dx + a.c * dz) > a.l + sin * b.w + cos * b.l ||
    Math.abs(b.c * dx - b.s * dz) > b.w + cos * a.w + sin * a.l ||
    Math.abs(b.s * dx + b.c * dz) > b.l + sin * a.w + cos * a.l
  )
}
function seats(set) {
  const out = {}
  set.pose(14.19)
  for (const [id, person] of Object.entries(set.people)) {
    const car = set.cars[id],
      spec = (car.getObjectByName('Car') ?? car.getObjectByName('World')).userData
    const transform = car.matrixWorld.clone().invert()
    const dir = vec(...spec.steering_axis).normalize(),
      centre = vec(...spec.steering_center)
    const box = new T.Box3(),
      point = vec(),
      dist = [Infinity, Infinity]
    let straps = 0
    person.group.traverse((o) => {
      if (!o.isMesh) return
      if (o.material?.name === 'Belt' || o.parent === person.webbing) straps++
      if (!o.visible) return
      const m = new T.Matrix4().multiplyMatrices(transform, o.matrixWorld)
      if (o.isSkinnedMesh) o.skeleton.update()
      const used = o.geometry.index && !o.isSkinnedMesh ? new Set(o.geometry.index.array) : null
      for (let i = 0; i < o.geometry.attributes.position.count; i++) {
        if (used && !used.has(i)) continue
        o.getVertexPosition(i, point).applyMatrix4(m)
        box.expandByPoint(point)
        point.sub(centre)
        if (Math.abs(point.x) < 0.114 || Math.abs(point.y) > 0.13) continue
        const side = point.x > 0 ? 0 : 1
        const depth = point.dot(dir)
        const radial = Math.sqrt(Math.max(0, point.lengthSq() - depth ** 2))
        dist[side] = Math.min(dist[side], Math.hypot(radial - spec.steering_radius, depth))
      }
    })
    out[id] = {
      source: person.source,
      gripToRimCentre: dist.map(round),
      top: round(box.max.y),
      clearanceToNominalRoof: round((spec.size_m ?? spec.size)[1] - box.max.y),
      leftX: round(box.max.x),
      rightX: round(box.min.x),
      belt: !!straps,
    }
    assert(straps && centre.x < 0 && box.max.y < (spec.size_m ?? spec.size)[1], id + ' seat check')
    assert(Math.max(...dist) < 0.024, id + ' grip ' + dist)
    if (driverIds.includes(id)) {
      assert(car.getObjectByName('BackgroundDriver') == null, 'double seated ' + id)
      assert(box.min.x > -0.5 * spec.size[0] && box.max.x < 0.5 * spec.size[0], id + ' through window')
    }
  }
  return out
}
export async function check(mobs = false) {
  const result = {}
  const keep = (k, v) => {
    result[k] = Math.min(result[k] ?? Infinity, v)
  }
  const set = await createSet({ mobs }),
    models = {},
    boxes = {}
  const names = Object.keys(set.cars)
  for (const id of names) {
    const car = set.cars[id]
    const type = ['van', 'kei', ...driverIds].includes(id) ? id : car.name
    if (!models[type]) {
      const b = bounds(car, set.people[id])
      if (set.far[id]) b.union(bounds(set.far[id]))
      models[type] = b
    }
    boxes[id] = models[type]
  }
  const layout = set.layout
  assert(layout.shoulder[0] === 7 && layout.gore[0] === 0, 'wrong road')
  for (const [z, x] of layout.ramp) assert(Math.abs(x - rampX(z)) < 1e-6, 'road / trajectory mismatch')
  const fps = 60,
    frames = fps * timing.end
  const cleared = {}
  const passedOnRight = new Set()
  const overtake = {},
    stops = {},
    pulses = {},
    gaps = {}
  const main = ['van', ...followers.map((f) => f.id)]
  let previous = null
  for (let i = 0; i <= frames; i++) {
    const t = i / fps,
      s = sample(t),
      all = [],
      byId = {}
    for (const id of names) {
      const p = s[id]
      if (p.visible === false) continue
      const b = footprint(p, boxes[id])
      byId[id] = b
      for (const other of all) assert(separate(b, other), 'overlap ' + id + ' ' + other.id + ' ' + t)
      b.id = id
      all.push(b)
      assert(p.v >= -1e-7, 'negative speed ' + id)
      if (previous) {
        const sign = id.startsWith('oncoming') ? -1 : 1
        assert(sign * (p.z - previous[id].z) > -1e-7, 'reversing ' + id + ' ' + t)
      }
      if (p.x === -1.75 && t >= timing.stop && t < timing.launch && Math.abs(p.z - s.van.z) < 1) {
        assert(p.v > 0, 'passing lane blocked')
        passedOnRight.add(id)
      }
      if (p.station != null) {
        if (b.points.every(([, z]) => z > layout.gore[1]) && !(id in cleared)) cleared[id] = round(t)
        assert(p.z < 285 && p.z >= -224, 'ramp length')
        // Test all corners and side midpoints against both painted boundaries.
        for (const [x, z] of b.points.concat([
          [b.x + b.c * b.w, b.z - b.s * b.w],
          [b.x - b.c * b.w, b.z + b.s * b.w],
        ])) {
          const edge = x - rampX(z)
          keep('exitBoundary', Math.min(1.75 - edge, 1.75 + edge))
          if (z >= 0 && z <= 29) keep('rampToHatching', 1.75 + edge - 0.09)
          if (z < 0) keep('queueToShoulderLine', 7 - x - 0.09)
        }
      } else {
        assert(!previous || previous[id].x === p.x, 'lane change ' + id)
        keep('throughBoundary', 1.75 - b.w)
        if (id === 'van') {
          assert(p.x === 1.75 && p.yaw === 0, 'van lane')
          keep('vanToExitBoundary', 3.5 - b.x - b.w)
          keep('vanToDashPaint', 3.5 - b.x - b.w - 0.1275)
          keep('vanToHatching', 3.5 - b.x - b.w - 0.09)
          assert(p.signal !== 'both' && !(p.signal === 'left' && t >= timing.launch), 'signal')
          if (t >= timing.stop && t < timing.launch) {
            assert(p.v === 0 && p.z === -16 && p.brake, 'van rolled')
            keep('noseToSplit', -b.front)
          }
        }
      }
    }
    for (const { id } of line) {
      // First longitudinal overlap, not when one centre passes the other.
      if (byId.van.front >= byId[id].rear && !(id in overtake)) overtake[id] = t
    }
    for (let j = 1; j < line.length; j++) {
      const a = line[j - 1].id,
        b = line[j].id
      const ds = s[a].station - s[b].station
      assert(ds >= 7.9999, 'queue compressed')
      if (s[a].z < 0) keep('stoppedQueueGap', byId[a].rear - byId[b].front)
    }
    let current = 0
    for (const f of followers) {
      const id = f.id,
        p = s[id],
        prev = main[f.i]
      const gap = byId[prev].rear - byId[id].front
      keep('followingGap', gap)
      assert(p.x === 1.75 && byId.van.rear > byId[id].front, 'vehicle ahead of the van')

      if (p.v === 0 && !(id in stops)) {
        stops[id] = round(t)
        gaps[id] = round(gap)
        assert(p.z === f.z && p.brake, 'wrong stop ' + id)
      }
      if (p.high) {
        current++
        assert(p.brake && p.v > 0 && t > f.brake, 'light outside braking ' + id)
        if (!previous[id].high) pulses[id] = (pulses[id] ?? 0) + 1
      }
    }
    assert(current <= 1, 'flashing in unison')
    previous = s
  }
  assert(
    Object.values(result).every((d) => d > 0),
    JSON.stringify(result),
  )
  assert(passedOnRight.size > 1, 'no moving traffic at the stop')
  assert(
    Object.keys(cleared).length === line.length &&
      line.every(({ id, i }) => !i || cleared[id] > cleared[line[i - 1].id]),
    'exit order',
  )
  assert(overtake.mob3 < overtake.mob2 && overtake.mob2 < overtake.mob1, 'pass order')
  assert(sample(0).queue27.z === -224 && sample(0).kei.z === -120, 'start')
  const frozen = sample(36)
  for (const [id, z] of Object.entries({
    leader: -6,
    mob1: -14,
    mob2: -22,
    mob3: -30,
    kei: -118,
    queue27: -222,
  }))
    assert(frozen[id].z === z, 'station ' + id)
  assert(frozen.van.z === -16 && sample(43).mob1.z > 0 && sample(78).kei.z > 0, 'exit misses')
  for (const f of followers) {
    assert(
      stops[f.id] < timing.launch && (!f.i || stops[followers[f.i - 1].id] < stops[f.id]),
      'stop order',
    )
    assert(pulses[f.id] === 1, 'pulse count')
    set.pose(f.flash + 0.11)
    assert(
      set.lights[f.id].beamCount >= 7 && set.lights[f.id].result.high === 1,
      'missing headlight ' + f.id,
    )
  }
  set.pose(34.49)
  assert(set.lights.G.result.left && set.lights.G.result.right, 'hazard')
  set.pose(12.71)
  assert(set.lights.van.result.left && !set.lights.van.result.right, 'blink left')
  set.pose(timing.launch)
  assert(!set.lights.van.result.left && !set.lights.van.result.brake, 'launch')
  const seating = seats(set)
  if (mobs) {
    // Isolate the three solo lines and their shared reply from silent reaction shots.
    for (const cut of [8, 9, 10, 12, null]) {
      set.pose(cut === 12 ? 20.65 : 14.6, cut ? { reaction: { cut, seconds: 0.45 } } : {})
      for (const [i, id] of driverIds.entries()) {
        const value = set.people[id].vrm.expressionManager.getValue('aa')
        const speaking = cut === 12 || cut === 8 + i
        assert(speaking ? value > 0.1 : value === 0, id + ' mouth in ' + cut)
      }
    }
  }
  set.pose(4)
  const angles = set.watch.hands.map((o) => o.rotation.z)
  set.pose(92)
  assert(
    set.watch.hands.every((o, i) => o.rotation.z !== angles[i]),
    'fixed dial',
  )
  return {
    units: 'm, s',
    frames: frames + 1,
    samplingHz: fps,
    vehicles: names.length,
    queue: line.length,
    flow: stream.length,
    collisions: 0,
    minimumClearances: Object.fromEntries(Object.entries(result).map(([k, v]) => [k, round(v)])),
    stopped: stops,
    gaps,
    pulses,
    firstAlongside: Object.fromEntries(['kei', 'mob3', 'mob2', 'mob1'].map((k) => [k, round(overtake[k])])),
    vanStopped: [round(timing.stop), timing.launch],
    passingWhileStopped: [...passedOnRight],
    rampClearanceTimes: cleared,
    seating,
    vanDimensionsWithMirrors: models.van.getSize(vec()).toArray().map(round),
  }
}
