// Check the same transforms, lamp controls and morph weights as the renderer.
import * as T from 'three'
import { contactSpan, compression } from '/merge3d/motion.mjs'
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
  const gates = { kanamori: lips(K, true), minase: lips(M), police: lips(P) }
  const rests = { kanamori: 0, minase: 0, police: 0 }
  const talking = { ...rests }
  const minaseShots = { check: 0, return: 0, surprise: 0, recheck: 0, pass: 0 }
  const impacts = []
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
    const lit = q.pose(s, { pov: cut.name === 'mirror' ? 'kei' : n === 7 ? 'van' : null })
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
    if (cut.name in minaseShots) {
      invariant(q.people.minase.seat.visible, 'Minase hidden', t)
      if (gates.minase() > 0.05) minaseShots[cut.name]++
      if (n === 17) invariant(Math.abs(M.getObjectByName('head').rotation.y) < 0.01, 'Looking away', t)
    }
    if (n >= 13 && n <= 17) {
      invariant(D.visible && !q.sedan.getObjectByName('BackgroundDriver').visible, 'Sedan driver', t)
    }
    if (n >= 13 && n <= 22) {
      for (const o of [K, n >= 18 ? P : D]) {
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
  invariant(passed && flash && turns && impacts.length === 1 && endGap < firstGap, 'Continuity', count)
  return {
    castFlags,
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
