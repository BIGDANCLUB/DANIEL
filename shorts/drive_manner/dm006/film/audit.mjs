// Vehicle separation test from aori3d/checks.mjs. Geometry bounds include mirrors.
import * as T from 'three'
const round = (x) => Math.round(x * 10000) / 10000
function box(state, bounds) {
  const r = [Math.cos(state.yaw || 0), -Math.sin(state.yaw || 0)]
  const f = [-r[1], r[0]]
  const half = [(bounds[1][0] - bounds[0][0]) / 2, (bounds[1][2] - bounds[0][2]) / 2]
  const mid = (bounds[0][2] + bounds[1][2]) / 2
  return { r, f, half, x: state.x + f[0] * mid, z: state.z + f[1] * mid }
}
const dot = (a, b) => a[0] * b[0] + a[1] * b[1]
function clearance(a, b) {
  // Separating axes for the two full rectangles, including mirrors.
  const center = [b.x - a.x, b.z - a.z]
  const span = (o, n) => Math.abs(dot(o.r, n)) * o.half[0] + Math.abs(dot(o.f, n)) * o.half[1]
  return Math.max(...[a.r, a.f, b.r, b.f].map((n) => Math.abs(dot(center, n)) - span(a, n) - span(b, n)))
}

export function audit(stage, q, shots, fps, mouth, bounds) {
  const count = Math.round(shots.at(-1).end * fps),
    talk = [0, 0, 0]
  let minimumGapM = Infinity,
    stopGapM = Infinity,
    passCount = 0,
    following = Infinity
  let before = q.sample(0),
    flash = false,
    arrival = false
  const brakeShots = {},
    mouthPeak = [0, 0, 0]
  const distToGlass = [],
    walkClearances = []
  const windows = ['Pane_1_0', 'Pane_-1_0', 'Door_L', 'Door_R'].map((k) => q.kei.root.getObjectByName(k))
  const initial = windows.map((o) => o.matrix.clone())
  const pos = (o) => o.getWorldPosition(new T.Vector3())
  for (let i = 0; i < count; i++) {
    const t = i / fps,
      { s, c, lamps, open } = stage(t)
    const voice = mouth[Math.floor(t * 100 + 1e-6)]?.[0]
    for (const [j, v] of open.entries()) {
      if (v > 0 && voice !== ['minase', 'kirara', 'police'][j]) throw Error('Mouth ' + i)
      if (v > 0) talk[j]++
      mouthPeak[j] = Math.max(mouthPeak[j], round(v))
    }
    if (!windows.every((o, i) => o.matrix.equals(initial[i]))) throw Error('Kei door moved')
    if (
      q.minase.group.parent !== q.kei.suspended ||
      q.man.group.parent !== q.wagon.suspended ||
      !q.man.belt.visible
    )
      throw Error('Seating')
    if (s.door > 0 && s.wagon.speed > 0.01) throw Error('Driver door')
    const delta = clearance(box(s.wagon, bounds.wagonBounds), box(s.kei, bounds.keiBounds))
    if (delta < 0.6) throw Error('Collision ' + t)
    if (s.seconds > 11.39) {
      if (stopGapM !== Infinity && Math.abs(stopGapM - delta) > 0.0001) throw Error('Stop drift')
      stopGapM = delta
    }
    if (s.seconds <= 4.04) following = Math.min(following, delta)
    if (c.name === 'accuse' || c.name === 'finger' || c.name === 'pane') {
      const finger = pos(q.driver.bone('rightIndexDistal'))
      distToGlass.push(finger.x - s.kei.x - 0.737)
    }
    if (c.name === 'round' || c.name === 'stride') {
      const hip = pos(q.driver.bone('hips'))
      // Distance to the union of the two stationary bodies AND the gap.
      // The outer (driver's) side of the wagon is clear before the front turn.
      const x0 = Math.min(s.kei.x + bounds.keiBounds[0][0], s.wagon.x + bounds.wagonBounds[0][0])
      const x1 = Math.max(s.kei.x + bounds.keiBounds[1][0], s.wagon.x + bounds.wagonBounds[1][0])
      const z0 = s.kei.z + bounds.keiBounds[0][2],
        z1 = s.wagon.z + bounds.wagonBounds[1][2]
      const margin = Math.hypot(Math.max(0, x0 - hip.x, hip.x - x1), Math.max(0, z0 - hip.z, hip.z - z1))
      if (margin < 0.25) throw Error('Walk clearance ' + t + ' ' + margin)
      walkClearances.push(round(margin))
    }
    if (c.name === 'brake' || c.name === 'frontRecord') {
      const active = lamps.wagonLamps.Brake > 1
      const r = (brakeShots[c.name] ??= [])
      if (!r.length || r.at(-1).on !== active) r.push({ at: round(t), on: active })
      if (active) flash = true
    }
    if (c.name === 'patrol') arrival = s.officer.visible && s.patrol.z < s.kei.z
    if (t < shots.find((c) => c.name === 'rearRecord').start) {
      minimumGapM = Math.min(minimumGapM, delta)
      if (before.wagon.z < before.kei.z && s.wagon.z >= s.kei.z) {
        if (s.wagon.x > -3.2 || s.kei.x < 0) throw Error('wrong lane')
        passCount++
      }
    }
    before = s
  }
  for (const key of ['brake', 'frontRecord']) {
    if (brakeShots[key].map((x) => +x.on).join('') !== '01') throw Error('Brakes ' + key)
  }
  if (!arrival || Math.min(...distToGlass) < 0)
    throw Error('Blocking or pointing ' + Math.min(...distToGlass))
  return {
    fps,
    count,
    talk,
    mouthPeak,
    passCount,
    minimumGapM: round(minimumGapM),
    stopGapM: round(stopGapM),
    followingM: round(following),
    flash,
    brakeShots,
    arrival,
    closedWindows: true,
    pointToKeiBoxM: round(Math.min(...distToGlass)),
    walkCenterClearanceM: Math.min(...walkClearances),
  }
}
