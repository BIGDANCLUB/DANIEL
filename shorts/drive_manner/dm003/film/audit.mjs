// Evaluate the actual animated nodes on the output clock, including the cutaways.
import { noseDepth } from '/slope3d/impact.mjs'

export function audit(q, scene, stage, shots, fps) {
  const K = q.kanamori.children[0],
    M = q.minase.children[0]
  const count = Math.round(shots.at(-1).end * fps)
  const rootK = K.parent,
    rootM = M.parent
  const { lane, stopLine } = q.layout
  let minGap = Infinity,
    sidewalk = Infinity,
    stepGap = Infinity,
    stepTravel = 0
  let stopClearance,
    last = -Infinity,
    crossings = 0,
    emptyFrames = 0
  let wheelStart, wheelEnd, hit, stepStart
  const sample = {}
  for (let i = 0; i < count; i++) {
    const t = i / fps
    const shot = shots.find((s) => s.start <= t && t < s.end)
    const n = shot.name
    const check = (ok) => {
      if (!ok) throw Error('Stage check at ' + i + ' ' + n)
    }
    stage(n, t, (t - shot.start) / (shot.end - shot.start))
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
        'step',
        'crossing',
        'impact',
      ].includes(n)
    ) {
      check(Math.abs(q.van.position.x - lane) < 0.001 && !q.kanamori.visible)
      if (z + noseDepth >= stopLine && last + noseDepth < stopLine) crossings++
      if (t < shots.find((s) => s.name === 'impact').start + 0.7) check(z >= last)
      if (z >= q.motion.hit && hit === undefined) hit = t
      last = z
      emptyFrames++
      if (n === 'foot') {
        const spin = q.van.getObjectByName('Roll_RR').rotation.x
        wheelStart ??= spin
        wheelEnd = spin
      }
      if (['turn', 'step'].includes(n)) {
        check(K.parent === scene && k.z < stopLine)
        stepGap = Math.min(stepGap, back - k.z)
        if (n === 'step') {
          stepStart ??= k.z
          stepTravel = k.z - stepStart
        }
      }
      sample[n] ??= { from: z }
      sample[n].to = z
    }
    if (['report', 'safe', 'call', 'loss', 'sink', 'tears', 'record'].includes(n)) {
      check(K.parent === scene && k.x < -4.21 && k.x > -6.2 && k.z >= -14 && k.z <= -10)
      sidewalk = Math.min(sidewalk, -4.21 - k.x)
    }
    if (n === 'loop') check(!q.van.visible && K.parent === rootK)
  }
  if (crossings !== 1 || !hit || wheelEnd <= wheelStart || stepGap <= 0 || stepTravel > 0.5)
    throw Error('Continuity check failed')
  return {
    fps,
    count,
    minStoppedGapM: minGap,
    stopClearanceM: stopClearance,
    unoccupiedFrames: emptyFrames,
    wheelTurnRad: wheelEnd - wheelStart,
    stopLineCrossings: crossings,
    firstContactSec: hit,
    minRearToActorOriginTurnStepM: stepGap,
    stepAdvanceM: stepTravel,
    actorOriginInsideFenceM: sidewalk,
    vanCenterZ: sample,
  }
}
