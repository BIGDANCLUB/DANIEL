// Evaluate the actual animated nodes on the output clock, including the cutaways.
import { noseDepth } from '/slope3d/impact.mjs'
import { Vector3 } from 'three'
import { pavement } from './chase.mjs'

// Use posed shoe vertices, not the hip height, to check the ramp and the last plant.
function trackRunner(K, terrain) {
  const summary = {
    frames: 0,
    landings: 0,
    minSoleM: Infinity,
    maxPlantedClearanceM: 0,
    maxPlantShiftM: 0,
    minRearGapM: Infinity,
    minPoleClearanceM: Infinity,
    minX: Infinity,
    maxX: -Infinity,
    maxZ: -Infinity,
    minReachM: Infinity,
  }
  const stance = {}
  function sample(t, back) {
    const p = new Vector3()
    const sole = { left: Infinity, right: Infinity }
    K.updateMatrixWorld(true)
    K.traverse((o) => {
      if (!o.isSkinnedMesh) return
      const shoes = /18.*Oxford/.test(o.name + ' ' + o.parent.name)
      o.skeleton.update()
      const pos = o.geometry.attributes.position
      for (let i = 0; i < pos.count; i++) {
        o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld)
        summary.minX = Math.min(summary.minX, p.x)
        summary.maxX = Math.max(summary.maxX, p.x)
        summary.maxZ = Math.max(summary.maxZ, p.z)
        summary.minRearGapM = Math.min(summary.minRearGapM, back - p.z)
        summary.minPoleClearanceM = Math.min(
          summary.minPoleClearanceM,
          Math.hypot(p.x + 4.727, p.z + 1.464) - 0.05,
        )
        if (shoes) {
          const side = pos.getX(i) > 0 ? 'left' : 'right'
          sole[side] = Math.min(sole[side], p.y - pavement(terrain, p.z))
        }
      }
    })
    summary.frames++
    summary.fromZ ??= K.position.z
    summary.toZ = K.position.z
    for (const side of ['left', 'right']) {
      summary.minSoleM = Math.min(summary.minSoleM, sole[side])
      if (!K.userData.contacts.includes(side)) {
        delete stance[side]
        continue
      }
      const foot = K.getObjectByName(side + 'Foot').getWorldPosition(new Vector3())
      if (!stance[side]) {
        summary.landings++
        stance[side] = foot
      }
      summary.maxPlantShiftM = Math.max(summary.maxPlantShiftM, foot.distanceTo(stance[side]))
      summary.maxPlantedClearanceM = Math.max(summary.maxPlantedClearanceM, sole[side])
    }
    if (summary.landings === 11) {
      summary.stoppedAt ??= t
      const hand = K.getObjectByName('leftHand').getWorldPosition(p)
      summary.minReachM = Math.min(summary.minReachM, hand.z - K.position.z)
    }
  }
  return { sample, summary }
}

export function audit(q, scene, stage, shots, fps, patrol, police, mouth) {
  const K = q.kanamori.children[0],
    M = q.minase.children[0]
  const count = Math.round(shots.at(-1).end * fps)
  const rootK = K.parent,
    rootM = M.parent
  const { lane, stopLine } = q.layout
  let minGap = Infinity,
    sidewalk = Infinity
  const runner = trackRunner(K, q.terrain)
  let stopClearance,
    last = -Infinity,
    crossings = 0,
    emptyFrames = 0
  let wheelStart, wheelEnd, hit
  const [width, , length] = patrol.getObjectByName('World').userData.size
  const keiWidth = q.mint.car.userData.size_m[0]
  let previousZ = -Infinity,
    stoppedFrames = 0
  const arrival = { stopClearanceM: Infinity, officerInsideFenceM: Infinity }
  const sample = {}
  const jaw = []
  M.traverse((o) => {
    if (o.morphTargetDictionary?.aa != null) jaw.push(o)
  })
  if (!jaw.some((o) => o.morphTargetDictionary.press != null)) throw Error('Missing lips')
  const minase = { restFrames: 0, closedFrames: 0, wideFrames: 0, maxOther: 0 }

  for (let i = 0; i < count; i++) {
    const t = i / fps
    const shot = shots.find((s) => s.start <= t && t < s.end)
    const n = shot.name
    const check = (ok) => {
      if (!ok) throw Error('Stage check at ' + i + ' ' + n)
    }
    stage(n, t, (t - shot.start) / (shot.end - shot.start))
    // Check the actual VRM, including frames when someone else is talking.
    const cue = mouth[Math.floor(t * 100 + 1e-6)]
    const rest = cue?.[0] !== 'minase' || !cue[2]
    const opening = Math.max(
      ...jaw.map((o) => o.morphTargetInfluences.reduce((a, b) => a + Math.abs(b), 0)),
    )
    if (rest) {
      minase.restFrames++
      check(opening === 0)
    }
    if (opening === 0) minase.closedFrames++
    if (opening > 0.75) {
      check(n === 'brake' && !rest)
      minase.wideFrames++
    }
    if (n !== 'brake') minase.maxOther = Math.max(minase.maxOther, opening)
    const z = q.van.position.z,
      k = K.position
    const keiFront = q.kei.position.z + q.mint.car.userData.size_m[2] / 2
    const back = z - q.crash.drive.car.userData.size_m[2] / 2
    check(M.parent === rootM && q.mint.car.getObjectByName('Door_R').rotation.y === 0)
    if (
      [
        'rear',
        'anger',
        'mirror',
        'glance',
        'cutin',
        'grade',
        'signal',
        'neutral',
        'rearreplay',
        'frontreplay',
      ].includes(n)
    ) {
      check(K.parent === rootK && rootK.visible)
    } else if (n !== 'brake' && n !== 'loop') {
      check(!rootK.visible)
    }
    if (n === 'grade') {
      minGap = Math.min(minGap, back - keiFront)
      stopClearance = stopLine - 0.228 - z - noseDepth
      check(stopClearance > 0 && minGap > 0)
    }
    if (n === 'neutral') check(q.parking.neutral.visible && q.parking.off.visible)
    if (
      [
        'foot',
        'approach',
        'lock',
        'dial',
        'help',
        'behind',
        'empty',
        'turn',
        'chase',
        'impact',
      ].includes(n)
    ) {
      check(Math.abs(q.van.position.x - lane) < 0.001 && !q.kanamori.visible)
      if (z + noseDepth >= stopLine && last + noseDepth < stopLine) crossings++
      if (hit === undefined) check(z >= last)
      if (z >= q.motion.hit && hit === undefined) hit = t
      last = z
      emptyFrames++
      if (n === 'foot') {
        const spin = q.van.getObjectByName('Roll_RR').rotation.x
        wheelStart ??= spin
        wheelEnd = spin
      }
      if (n === 'turn') check(K.parent === scene && k.x < -4.21 && k.z < stopLine)
      if (n === 'chase' || n === 'impact') {
        check(K.parent === scene && !q.kei.visible)
        runner.sample(t, back)
      }
      sample[n] ??= { from: z }
      sample[n].to = z
    }
    check(patrol.visible === ['arrive', 'question', 'officer', 'startle', 'sink', 'tears'].includes(n))
    if (patrol.visible) {
      const { x, z } = patrol.position
      arrival.fromZ ??= z
      arrival.stopZ = z
      arrival.stopClearanceM = Math.min(arrival.stopClearanceM, stopLine - 0.228 - z - length / 2)
      check(z >= previousZ && arrival.stopClearanceM > 0)
      check(x + width / 2 < q.kei.position.x - keiWidth / 2)
      if (n === 'arrive') {
        check(police.parent === patrol)
        if (z === previousZ) stoppedFrames++
      } else {
        check(stoppedFrames > 0 && z === previousZ && Math.abs(z - q.motion.start) < 0.5)
        const p = police.position
        check(police.parent === scene && p.x < -4.21 && p.x > -6.2 && p.z > -14 && p.z < -10)
        arrival.officerInsideFenceM = Math.min(arrival.officerInsideFenceM, -4.21 - p.x)
      }
      previousZ = z
    }
    if (patrol.visible || ['report', 'safe', 'call', 'loss'].includes(n)) {
      check(K.parent === scene && k.x < -4.21 && k.x > -6.2 && k.z >= -14 && k.z <= -10)
      sidewalk = Math.min(sidewalk, -4.21 - k.x)
    }
    if (n === 'loop') check(!q.van.visible && K.parent === rootK)
  }
  const run = runner.summary
  if (
    !(
      run.minX > -6.2 &&
      run.maxX < -4.21 &&
      run.maxZ < q.layout.crosswalk[1] &&
      run.minRearGapM > 0 &&
      run.minPoleClearanceM > 0 &&
      run.toZ - run.fromZ > 10 &&
      run.stoppedAt < hit &&
      run.minReachM > 0.2
    )
  )
    throw Error('Unsafe or incomplete chase: ' + JSON.stringify(run))
  if (
    !(
      run.landings === 11 &&
      run.minSoleM >= 0 &&
      run.maxPlantedClearanceM < 0.005 &&
      run.maxPlantShiftM < 0.001
    )
  )
    throw Error('Shoe contact failed: ' + JSON.stringify(run))
  if (crossings !== 1 || !hit || wheelEnd <= wheelStart) throw Error('Continuity check failed')
  return {
    fps,
    count,
    minStoppedGapM: minGap,
    stopClearanceM: stopClearance,
    unoccupiedFrames: emptyFrames,
    wheelTurnRad: wheelEnd - wheelStart,
    stopLineCrossings: crossings,
    firstContactSec: hit,
    minase,
    chase: runner.summary,
    actorOriginInsideFenceM: sidewalk,
    vanCenterZ: sample,
    arrival,
  }
}
