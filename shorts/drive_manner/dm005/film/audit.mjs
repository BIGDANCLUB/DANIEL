import * as T from 'three'
import { box, gap } from '/oneway3d/clearance.mjs'
import { guidePoint, cyclist } from '/oneway3d/crossing.mjs'
export async function audit(stage, q, shots, fps, mouth, json) {
  const { boxes } = await json('/oneway3d/out/checks.json')
  const sound = await json('.work/sound.json')
  const count = Math.round(shots.at(-1).end * fps)
  const cut = (name) => shots.find((s) => s.name === name)
  const { start, end, src } = cut('noses')
  const time = (x) => start + ((end - start) * (x - src[0])) / (src[1] - src[0])
  const horn = sound.events.filter((x) => x[1] === 'horn')
  const stop = time(10.3),
    beep = horn[0][0]
  const audit = {
    fps,
    count,
    stop,
    hornSec: beep,
    hornCount: horn.length,
    noseGapM: 100,
    hazardFrames: 0,
    reverseFrames: 0,
    reverseWithIndicator: 0,
    guideGapM: 100,
    guidePoint,
    guideOcclusions: [],
    bikeCrossing: [],
    waitingDriftM: 0,
    vanToTrafficM: 100,
    turnLights: {},
    closed: [0, 0, 0],
    talk: [0, 0, 0],
  }
  const assert = (v, msg) => {
    if (!v) throw Error(msg)
  }
  assert(horn.length === 1 && beep > start && beep + 0.146 < stop, 'horn')
  const guide = box({ x: guidePoint[0], z: guidePoint[2], yaw: 0 }, [-0.6, -0.6, 0.6, 0.6])
  const frame = (c, t) => stage(c, t)
  const wait = q.sample(28).van
  const ray = new T.Raycaster()
  for (let i = 0; i < count; i++) {
    const t = i / fps,
      c = shots.find((c) => c.start <= t && t < c.end),
      { s, lamps, open } = frame(c, t)
    const a = box(s.van, boxes.van),
      b = box(s.sedan, boxes.sedan)
    audit.noseGapM = Math.min(audit.noseGapM, gap(a, b))
    for (const car of lamps.surrounding)
      audit.vanToTrafficM = Math.min(audit.vanToTrafficM, gap(a, box(car, boxes[car.unit.type + '_traffic'])))
    const l = lamps.vanLamps,
      d = lamps.sedanLamps
    if ((l.left && l.right) || (d.left && d.right)) audit.hazardFrames++
    if (s.van.reverse) {
      audit.reverseFrames++
      if (l.left || l.right) audit.reverseWithIndicator++
    }
    if (c.name === 'avenue' || c.name === 'legal') {
      const key = c.name,
        v = key === 'legal' ? d : l
      if (v.left) audit.turnLights[key] = (audit.turnLights[key] || 0) + 1
      assert(!v.right, 'wrong turn')
    }
    if (t >= cut('flow').start && t < cut('guide').start) {
      audit.waitingDriftM = Math.max(audit.waitingDriftM, Math.hypot(s.van.x - wait.x, s.van.z - wait.z))
      assert(s.van.brake, 'brake ' + i)
      if (Math.abs(cyclist(s.seconds).x) < 2.7) audit.bikeCrossing.push(t)
    }
    if (t >= cut('staff').start && t < cut('look').start)
      audit.guideGapM = Math.min(audit.guideGapM, gap(a, guide))
    if (c.name === 'staff' || c.name === 'recheck' || c.name === 'guide') {
      const eye = q.van.localToWorld(new T.Vector3(-0.46, 1.48, 0.56))
      const line = new T.Vector3(guidePoint[0], 1.63, guidePoint[2]).sub(eye)
      ray.far = line.length()
      ray.set(eye, line.normalize())
      const hits = ray
        .intersectObject(q.rigs.van.rig.car, true)
        .filter(
          ({ object: o }) =>
            o.visible && !o.material.transparent && !o.isSkinnedMesh && !o.material.isMToonMaterial,
        )
      if (hits.length) audit.guideOcclusions.push([i, hits[0].object.material.name])
    }
    const voice = mouth[Math.floor(t * 100 + 1e-6)]
    for (const [j, key] of ['kanamori', 'kowamote', 'staff'].entries()) {
      if (open[j] > 0) {
        assert(voice?.[0] === key && voice[2] > 0, 'mouth ' + i)
        audit.talk[j]++
      } else audit.closed[j]++
    }
    if (c.name === 'aligned')
      assert(s.van.z === 5.25 && s.van.brake && Math.abs(s.van.yaw + Math.PI / 2) < 0.001, 'lane')
    if (c.name === 'guide') assert(cyclist(s.seconds).x < -5, 'bike')
  }
  assert(
    audit.noseGapM > 0.68 && audit.guideGapM > 1 && audit.vanToTrafficM > 1 && audit.waitingDriftM < 0.001,
    'clearance',
  )
  assert(
    !audit.hazardFrames && !audit.reverseWithIndicator && audit.turnLights.avenue && audit.turnLights.legal,
    'indicator',
  )
  return audit
}
