import * as T from 'three'
import { movieShot } from './views.mjs'
import { edit } from './edit.mjs'
import { createSet } from './stage.mjs'
import { cues, sample, soundCues } from './motion.mjs'
import { fleet, trafficAt, types } from './traffic.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { tour, box, gap } from './clearance.mjs'
import { crossing, cyclist, guidePoint } from './crossing.mjs'

const ok = (value, message) => {
  if (!value) throw Error(message)
}
function bounds(root) {
  const box = new T.Box3()
  root.updateMatrixWorld(true)
  root.traverse((o) => {
    if (o.isMesh && o.material.name !== 'Contact') {
      o.geometry.computeBoundingBox()
      box.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld))
    }
  })
  return [box.min.x, box.min.z, box.max.x, box.max.z]
}
function triangles(root) {
  let n = 0
  root.traverseVisible((o) => {
    if (o.isMesh) n += (o.geometry.index || o.geometry.attributes.position).count / 3
  })
  return n
}
const byName = (model, key) => model.getObjectByName(key)
async function crossingCheck(boxes) {
  const extras = await crossing(true)
  extras.pose(sample(37.69))
  const cycle = extras.cycle.root
  cycle.position.setScalar(0)
  cycle.quaternion.identity()
  const footprint = bounds(cycle)
  const [x, , z] = guidePoint,
    staff = box({ x, z, yaw: 0 }, [-0.6, -0.6, 0.6, 0.6])
  let bicycle = Infinity,
    guide = Infinity
  for (let i = 0; i <= Math.round(cues.end * 60); i++) {
    const t = i / 60,
      { van, sedan } = sample(t, { hazards: false })
    const rider = box(cyclist(t), footprint)
    if (van.reverse) ok(van.signal === 'off', 'Reverse only')
    if (t >= cues.red && t <= cues.green) ok(Math.abs(rider.x) < 28.4, 'Cyclist crossing on red')
    if (t > 37.4 && t < 38.1) ok(van.brake && van.z > 13.39, 'Wait for rider')
    for (const car of [box(van, boxes.van), box(sedan, boxes.sedan)]) {
      guide = Math.min(guide, gap(car, staff))
      bicycle = Math.min(bicycle, gap(car, rider))
    }
    for (const c of trafficAt(t)) {
      if (Math.abs(c.x - rider.x) > 10) continue
      bicycle = Math.min(bicycle, gap(rider, box(c, boxes[c.unit.type + '_traffic'])))
    }
  }
  ok(guide > 0.1 && bicycle > 0.6, 'Crossing clearance ' + JSON.stringify({ guide, bicycle, footprint }))
  return { guide, bicycle, footprint }
}
function exitCheck(boxes) {
  // Keep the sightline between camera and sedan clear of passing trucks.
  const cut = edit.find((c) => c.name === 'exit')
  let separation = Infinity
  for (let i = cut.frame; i < cut.frame + cut.frames; i++) {
    const {
      t,
      eye: [x, , z],
    } = movieShot(i)
    const car = sample(t).sedan,
      dx = car.x - x,
      dz = car.z - z
    const ray = box({ x, z, yaw: Math.atan2(dx, dz) }, [0, 0, 0, Math.hypot(dx, dz)])
    for (const c of trafficAt(t))
      separation = Math.min(separation, gap(ray, box(c, boxes[c.unit.type + '_traffic'])))
  }
  ok(separation > 0.1, 'Camera obscured in last shot')
  return { frames: cut.frames, separation }
}
export async function check() {
  const set = await createSet()
  const boxes = {}
  for (const kind of ['van', 'sedan']) {
    const model = set[kind],
      p = model.position.clone(),
      q = model.quaternion.clone()
    const driver = kind === 'van' ? set.kanamori.group : set.kowamote.group
    model.removeFromParent()
    model.position.setScalar(0)
    model.quaternion.identity()
    // Read the car, including both mirrors, without the monitor's world-space overlays.
    const car = byName(model, 'Car')
    car.remove(driver)
    model.updateMatrixWorld(true)
    const box = new T.Box3().setFromObject(car, true)
    car.add(driver)
    boxes[kind] = [box.min.x, box.min.z, box.max.x, box.max.z]
    driver.visible = true
    model.position.copy(p)
    model.quaternion.copy(q)
    set.root.add(model)
  }
  for (const type of types) {
    const full = bounds(await vehicle(type)),
      far = bounds(await vehicle(type + '_far'))
    boxes[type + '_traffic'] = full.map((x, i) => (i < 2 ? Math.min(x, far[i]) : Math.max(x, far[i])))
  }

  const layout = set.layout
  for (const [name, measured] of [
    ['NoEntry303', layout.noEntry],
    ['OneWay326A', layout.oneWay],
  ]) {
    const sign = byName(set.road, name)
    ok(sign.position.x === measured[0] && sign.position.z === measured[2], name)
  }
  const blue = byName(set.road, 'OneWay326A')
  const white = blue.children.find((o) => o.material?.name === 'Retroreflector')
  const pts = white.geometry.attributes.position
  const tip = new T.Vector3().fromBufferAttribute(pts, pts.count - 7)
  const tail = new T.Vector3().fromBufferAttribute(pts, pts.count - 4)
  ok(Math.abs(tip.z - tail.z + 0.5) < 0.0001, 'Arrow faces away from street')
  const arrows = byName(set.road, 'Direction204').geometry.attributes.position
  for (let i = 0; i < layout.arrows.length; i++) {
    const a = i * 7
    ok(
      Math.abs(arrows.getZ(a) - layout.arrows[i]) < 0.0001 && arrows.getZ(a + 1) > arrows.getZ(a),
      'Marking heading',
    )
  }
  const reports = ['signal', 'constant'].map((mode) => tour(boxes, mode))
  for (const { minima } of reports)
    for (const [name, r] of Object.entries(minima)) ok(r.metres > 0.02, name + ' ' + JSON.stringify(r))
  ok(reports[0].minima.mouth.metres > 9, 'Gap across four lanes')
  for (const color of ['red', 'yellow', 'green', 'off']) {
    set.signal.set(color)
    for (const head of Object.values(set.signal.heads)) {
      ok(Object.keys(head).length === 3, 'Signal missing a lens')
      for (const [k, light] of Object.entries(head))
        ok(light.emissiveIntensity > 0 === (k === color), 'Signal ' + color)
    }
  }
  const time = [],
    p = set.glass.glass.geometry.attributes.position
  const actors = {}
  for (const t of [
    0, 4, 8, 9.65, 10.3, 11.05, 11.61, 12.19, 13.93, 17.2, 18.56, 18.96, 24, 27.2, 32.91, 34, 37, 39.1, 42,
    47.9, 48.5, 53, 57.6, 13.93,
  ]) {
    const { state: s, vanLamps, surrounding } = set.pose(t)
    ok(set.monitor.screen.visible === s.van.reverse, 'Monitor timing')
    if (s.van.reverse) ok(vanLamps.left === vanLamps.right, 'Indicators out of phase')
    if (t === 18.56 || t === 18.96) ok(vanLamps.left === (t === 18.56), 'Indicator timing')
    const player = set.kowamote.player
    const get = (k) =>
      set.sedan.worldToLocal(player.vrm.humanoid.getRawBoneNode(k).getWorldPosition(new T.Vector3()))
    const [h, r, l] = ['head', 'rightHand', 'leftHand'].map(get)
    const actor = {
      head: h.toArray(),
      rightHand: r.toArray(),
      leftHand: l.toArray(),
      glasses: player.vrm.expressionManager.getValue('lowerGlasses'),
    }
    if (t === 13.93) {
      const minX = {}
      set.kowamote.actor.traverse((o) => {
        if (!o.isSkinnedMesh) return
        const a = new T.Vector3()
        const id = o.name || o.parent.name
        o.skeleton.update()
        for (let i = 0; i < o.geometry.attributes.position.count; i += 5) {
          o.getVertexPosition(i, a).applyMatrix4(o.matrixWorld)
          set.sedan.worldToLocal(a)
          minX[id] = Math.min(minX[id] ?? Infinity, a.x)
        }
      })
      actor.outside = minX
    }
    if (actors[t]) ok(JSON.stringify(actors[t]) === JSON.stringify(actor), 'Seek depends on history')
    actors[t] = actor
    time.push({
      t,
      triangles: triangles(set.root),
      traffic: surrounding.length,
      van: [s.van.x, s.van.z],
      sedan: [s.sedan.x, s.sedan.z],
      lamp: s.color,
      hazard: vanLamps.left && vanLamps.right,
      window: s.window,
      paneTop: p.getY(p.count - 28),
    })
  }
  ok(actors[13.93].head[0] < -0.83, 'Face has not reached the opening')
  ok(actors[24].leftHand[0] < actors[24].rightHand[0], 'Arms not crossed')
  ok(actors[32.91].glasses > 0.95, 'Glasses not lowered')
  ok(time[5].paneTop > time[6].paneTop && time[6].paneTop > time[7].paneTop, 'Window travel')
  ok(
    sample(cues.horn).van.z < sample(cues.meet).van.z && Math.abs(sample(cues.horn).sedan.z - 28.45) < 1e-6,
    'Horn',
  )
  for (const { start, duration, id } of soundCues()) {
    if (id === 'reverse') ok(sample(start).beep && !sample(start + duration).beep, 'Warning timing')
  }
  let maxReverse = 0
  for (let i = 0; i < Math.round(cues.end * 60); i++) {
    const t = i / 60,
      s = sample(t),
      b = sample(t + 1 / 60)
    if (s.van.reverse) maxReverse = Math.max(maxReverse, (s.van.distance - b.van.distance) * 60)
    if (t >= cues.wait && t <= cues.leave) ok(s.van.z + boxes.van[1] > 10.8, 'Wait behind walkway')
    if (t >= cues.leave) ok(sample(t, { flow: 'constant' }).van.z > 13.39, 'Hold when busy')
    for (const o of trafficAt(t)) {
      if (s.color === 'red')
        ok(Math.abs(Math.abs(o.x) - 32) > 1.615 + o.unit.half, 'Red crossing ' + o.unit.id + ' ' + t)
    }
  }
  return {
    boxes,
    reports,
    actors,
    time,
    exitCamera: exitCheck(boxes),
    v2: await crossingCheck(boxes),
    maxReverseMps: maxReverse,
    layout,
    trafficSize: fleet.length,
    cues,
    events: soundCues(),
  }
}
