// Check the same transforms, lamp controls and morph weights as the renderer.
import * as T from 'three'
import { contactSpan, compression } from '/merge3d/motion.mjs'
import { MeshBVH } from '/lib/three-mesh-bvh/build/index.module.js'
import { camera } from './camera.mjs'

// Evaluate the actual skinned Drive pose once. The head moves independently,
// and the wheel is straight in every shot where we can see the hands.
function cabinClearance(q, actor) {
  const belt = q.people.minase.seat.children[1]
  const local = belt.matrixWorld.clone().invert()
  function posed(o) {
    const g = o.geometry.clone()
    if (o.isSkinnedMesh) {
      o.skeleton.update()
      const position = g.attributes.position
      for (let i = 0; i < position.count; i++) {
        const p = o.getVertexPosition(i, V())
        position.setXYZ(i, p.x, p.y, p.z)
      }
    }
    g.applyMatrix4(local.clone().multiply(o.matrixWorld))
    g.boundsTree = new MeshBVH(g)
    return g
  }
  const torso = [],
    arms = []
  actor.traverse((o) => {
    if (!o.isSkinnedMesh || !/^(08|11|12|13)__/.test(o.name)) return
    if ([o.material].flat()[0].name === 'Contour') return
    const g = posed(o)
    torso.push(g)
    if (o.name.startsWith('08__')) arms.push(g)
  })
  const wheel = []
  q.kei.getObjectByName('SteeringWheel').traverse((o) => {
    if (o.isMesh) wheel.push(posed(o))
  })
  function distance(a, b) {
    let d = Infinity
    for (const x of a)
      for (const y of b) {
        const hit = x.boundsTree.closestPointToGeometry(y, new T.Matrix4(), {}, {}, 0, d)
        if (hit) d = Math.min(d, hit.distance)
      }
    invariant(d > 0 && d < 0.002, 'Unexpected cabin clearance ' + d, 0)
    return +(1000 * d).toFixed(3)
  }
  return {
    handsToWheel: distance(wheel, arms),
    strapToTorso: distance(belt.children.slice(0, 3).map(posed), torso),
  }
}

// Project the full height and length of both cars, below the actual caption.
// The camera shift and zoom match film.mjs, including the title crop.
function checkView(q, actors, a) {
  const { eye, at, fov, cy, zoom } = camera(q, actors, a)
  const cam = new T.PerspectiveCamera(fov, 1080 / 1462, 0.26, 190)
  cam.position.copy(eye)
  cam.lookAt(at)
  cam.updateMatrixWorld()
  for (const k of ['sedan', 'van']) {
    for (const x of [-1, 1])
      for (const y of [0, 2])
        for (const z of [-2.5, k === 'sedan' ? 2.71 : 2.53]) {
          const p = q[k].localToWorld(new T.Vector3(x, y, z)).project(cam)
          const screenY = cy - (p.y * zoom) / 2
          invariant(
            q[k].visible && Math.abs(p.x * zoom) < 1 && screenY > 0.13 && screenY < 1 && p.z < 1,
            'Vehicle cropped ' + k,
            a.t,
          )
        }
  }
  // Project bumper intervals from the two through lanes. The gap for the
  // mint car is allowed only in the near lane at the point of the merge.
  const lanes = { left: [], right: [] }
  function add(lane, car, length = car.getObjectByName('World').userData.size[2]) {
    const ends = [-1, 1].map((sign) => {
      const p = car.localToWorld(new T.Vector3(0, 0.8, (sign * length) / 2)).project(cam)
      invariant(car.visible && Math.abs(p.x * zoom) < 1 && p.z < 1, 'Traffic outside view', a.t)
      return cy - (p.y * zoom) / 2
    })
    lanes[lane].push(ends)
  }
  for (const { car, lane } of q.flows) {
    if (car.position.z < -12 || car.position.z > 100) continue
    if (lane === 'passing') add('right', car)
    if (lane === 'ahead' || lane === 'following') add('left', car)
  }
  add('left', q.lead)
  add('left', q.give)
  if (q.kei.position.x < 3.5) add('left', q.kei, 3.4)
  const counts = {}
  for (const [lane, ranges] of Object.entries(lanes)) {
    let last = 0.13,
      gap = 0,
      cars = 0
    for (const [bottom, top] of ranges.sort((a, b) => a[1] - b[1])) {
      if (top >= 1 || bottom < 0.13) continue
      gap = Math.max(gap, top - last)
      last = Math.max(last, bottom)
      cars++
    }
    gap = Math.max(gap, 1 - last)
    invariant(
      cars >= 7 && gap < (lane === 'right' ? 0.065 : 0.15),
      'Empty lane ' + lane + ' ' + cars + ' ' + gap,
      a.t,
    )
    counts[lane] = cars
  }
  return counts
}

const invariant = (ok, msg, t) => {
  if (!ok) throw Error(msg + ' at ' + t)
}
const V = () => new T.Vector3()
const mouthKeys = ['aa', 'ih', 'ee', 'oh', 'ou']
function lips(root, kanamori = false) {
  const list = []
  root.traverse((o) => {
    const d = o.morphTargetDictionary
    if (d?.aa == null) return
    list.push(() => {
      const val = (k) => o.morphTargetInfluences[d[k]] || 0
      const voice = mouthKeys.reduce((sum, k) => sum + val(k), 0)
      if (kanamori && voice < 1e-6 && val('relaxed') + val('sad') < 0.999)
        throw Error('Kanamori rest lip pose')
      return voice + val('surprised')
    })
  })
  invariant(list.length, 'Missing lip morphs', root.name)
  return () => Math.max(...list.map((f) => f()))
}
export function audit(q, actors, shots, sample, fps, mouth, castFlags) {
  const { K, M, D, P } = actors
  const count = Math.round(shots.at(-1).end * fps)
  const gates = {
    kanamori: lips(K, true),
    minase: lips(M),
    police: lips(P),
    kowamote: lips(q.kowamote.actor),
  }
  const rests = Object.fromEntries(Object.keys(gates).map((k) => [k, 0]))
  const talking = { ...rests }
  const minaseShots = { check: 0, surprise: 0, recheck: 0, pass: 0 }
  const replies = { flinch: 0, question: 0, attention: 0, confess: 0, pale: 0 }
  const impacts = []
  const clearanceMm = cabinClearance(q, M)
  const aerialTraffic = []
  const aerialHazard = { on: 0, off: 0 }
  const sedan = q.drives.sedan.car
  invariant(
    sedan.userData.model === 'luxury_sedan' && !q.sedan.getObjectByName('BackgroundDriver'),
    'Wrong sedan',
    0,
  )
  const scratch = q.sedan.getObjectByName('RearScuff')
  const acting = { door: 0, lowerGlasses: 0, brake: 0, scuff: 0 }
  let parked
  let contacting = false,
    turns = 0,
    flash = 0,
    lastSignal = -1
  const sign =
    q.road.getObjectByName('MainWarning').visible &&
    !q.road.getObjectByName('World').children.some((o) => o.name.startsWith('Gantry') && o.visible)
  invariant(sign, 'Sign has text', 0)
  let passed = false,
    closestVergeX = Infinity,
    firstGap = 0,
    endGap = 0
  for (let i = 0; i < count; i++) {
    const t = i / fps
    const cut = shots.find((c) => c.start <= t && t < c.end)
    const a = sample(cut, t),
      { s, n } = a
    const lit = q.pose(s, { pov: n === 7 ? 'van' : null })
    actors.pose(a)
    const current = mouth[Math.floor(t * 100 + 1e-6)]
    for (const [who, get] of Object.entries(gates)) {
      if (who === 'police' && !P.visible) continue
      const w = get()
      if (current?.[0] !== who || !current[2]) {
        invariant(w < 1e-5, 'Idle mouth ' + who + ' ' + w, t)
        rests[who]++
      } else if (w > 0.05) talking[who]++
    }
    if (n >= 12 && n <= 22) {
      const position = [s.van.x, s.van.z, s.sedan.x, s.sedan.z]
      parked ??= position
      invariant(
        position.every((p, j) => Math.abs(p - parked[j]) < 1e-6),
        'Parked cars moved',
        t,
      )
      invariant(
        [s.van, s.sedan].every((car) => car.signal === 'both') &&
          lit.van.left === lit.van.right &&
          lit.sedan.left === lit.sedan.right &&
          lit.van.left === lit.sedan.left,
        'Hazard',
        t,
      )
    }
    if (cut.name === 'merge') {
      aerialTraffic.push(checkView(q, actors, a))
      aerialHazard[lit.van.left ? 'on' : 'off']++
    }
    if (cut.name in minaseShots) {
      invariant(Math.abs(s.kei.turn) < 1e-5, 'Wheel rotated under hands', t)
      invariant(q.people.minase.seat.visible, 'Minase hidden', t)
      if (gates.minase() > 0.05) minaseShots[cut.name]++
      if (n === 17) invariant(Math.abs(M.getObjectByName('head').rotation.y) < 0.01, 'Looking away', t)
    }
    if (cut.name in replies) {
      const speaker = cut.name === 'question' ? gates.kowamote : gates.kanamori
      if (speaker() > 0.05) replies[cut.name]++
    }
    const driver = q.kowamote
    const door = sedan.getObjectByName(sedan.userData.driver_door.node).rotation.y
    if (cut.name === 'exit') {
      invariant(driver.seat.visible && !D.visible && !current && !driver.seat.children[0].visible, 'Exit', t)
      acting.door = Math.max(door, acting.door)
    } else invariant(door === 0, 'Door', t)
    if (cut.name === 'question') {
      const lower = driver.player.vrm.expressionManager.getValue('lowerGlasses')
      acting.lowerGlasses = Math.max(lower, acting.lowerGlasses)
    }
    if (n === 7 && lit.sedan.brake) acting.brake++
    invariant(scratch.visible === s.damage > 0, 'Rear damage', t)
    if (cut.name === 'scuff' && scratch.visible) acting.scuff++
    if (cut.name === 'scratch') invariant(scratch.visible, 'Missing scratch', t)
    if (cut.name === 'pale' && a.u > 0.35) invariant(actors.pallor.value > 0.7, 'Missing pallor', t)
    else if (cut.name !== 'pale') invariant(actors.pallor.value === 0, 'Pallor outside #15b', t)
    if (n >= 13 && n <= 17 && cut.name !== 'exit') {
      invariant(D.visible && driver.actor.parent === D && !driver.seat.visible, 'Sedan driver', t)
    }
    if (n >= 13 && n <= 22 && cut.name !== 'exit') {
      for (const o of [K, n >= 19 ? P : D]) {
        const p = o.getWorldPosition(V())
        closestVergeX = Math.min(closestVergeX, p.x)
        invariant(p.x > 7.1 && p.z < s.van.z - 2.5, 'Not behind guardrail', t)
      }
    }
    if (n === 1)
      invariant(
        s.kei.x > s.van.x && s.sedan.z > s.van.z && s.van.z > s.give.z && s.lead.z > s.kei.z,
        'Queues',
        t,
      )
    if (n === 4) {
      const gap = s.sedan.z - s.van.z - contactSpan
      if (!firstGap) firstGap = gap
      endGap = gap
    }
    if (n === 6) invariant(Math.abs(s.kei.z - s.van.z) < 1.6, 'Not alongside', t)
    if (n >= 7 && n <= 10) invariant(s.kei.z < 20 && s.van.z - (n === 7 ? 0 : 2.5) > 40, 'Taper', t)
    if (n === 9) invariant(q.people.kanamori.seat.children[1].visible, 'Belt', t)
    if (n <= 10) {
      const gap = s.sedan.z - s.van.z - contactSpan + s.damage * compression
      invariant(gap >= -1e-6, 'Penetration', t)
      if (gap < 1e-6 && !contacting) impacts.push(t)
      contacting = gap < 1e-6
    }
    if (n === 10) {
      invariant(lit.van.left === lit.van.right && lit.sedan.left === lit.sedan.right, 'Hazard', t)
      if (lit.van.left && lit.sedan.left) flash++
    }
    if (n >= 11 && n <= 22) {
      invariant(s.van.x > 4.48 && s.sedan.x > 4.48 && s.van.z < s.sedan.z, 'Shoulder', t)
      if (n >= 12) invariant(q.triangle.visible && q.triangle.position.z < s.van.z - 2.5, 'Triangle', t)
      if (s.kei.z > s.van.z - 5) {
        invariant(s.kei.x < 2, 'Pass on wrong side', t)
        passed = true
      }
    }
    invariant(s.kei.signal !== 'both' && !lit.kei.left, 'Left signal', t)
    if (lit.kei.right && n === 16) {
      turns++
      lastSignal = t
    }
    if (n >= 17) invariant(s.kei.signal === 'off', 'Courtesy flash', t)
  }
  invariant(
    Object.values(minaseShots).every((x) => x > 0),
    'Missing speaking pose',
    count,
  )
  invariant(aerialHazard.on && aerialHazard.off, 'Missing hazard phase', count)
  invariant(passed && flash && turns && impacts.length === 1 && endGap < firstGap, 'Continuity', count)
  invariant(
    Object.values(replies).every((v) => v > 0),
    'Silent reaction shot',
    count,
  )
  invariant(
    acting.door > 1.2 && acting.lowerGlasses > 0.99 && acting.brake && acting.scuff,
    'Sedan cues',
    count,
  )
  return {
    acting,
    replies,
    castFlags,
    clearanceMm,
    aerialHazard,
    minCarsInMergeView: {
      frames: aerialTraffic.length,
      left: Math.min(...aerialTraffic.map((c) => c.left)),
      right: Math.min(...aerialTraffic.map((c) => c.right)),
    },
    count,
    fps,
    sign,
    impacts,
    firstGap,
    endGap,
    closestVergeX,
    passed,
    flash,
    turns,
    lastSignal,
    rests,
    talking,
    minaseSpeakingFrames: minaseShots,
  }
}
