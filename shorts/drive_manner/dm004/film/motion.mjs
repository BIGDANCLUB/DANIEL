import { widening } from '/merge3d/stage.mjs'
import { contactSpan } from '/merge3d/motion.mjs'
const mix = (a, b, u) => a + (b - a) * u
const progress = (s, t) => (t - s.start) / (s.end - s.start)
export function action(q, shot, cards) {
  const hit = cards.find((c) => c.n === 8).start
  const progressTo = (t, a, b) => (t - a) / (b - a)
  return (cut, t) => {
    const { name } = cut,
      n = parseInt(cut.n, 10),
      u = progress(cut, t),
      v = progressTo(t, cut.sceneStart, cut.sceneEnd)
    // Move whole traffic groups to the appropriate station. Match both
    // bumpers with a single translation throughout the collision.
    let time = 0,
      main = 0,
      ramp = 0,
      front = 0
    if (n === 1 || n === 23) time = 0.04 + 0.24 * (t - cut.start)
    if (n === 2) time = 0.74 + 0.15 * v
    if (n === 3) {
      time = 0.89 + 3.5 * v
      front = -1.25 * v
      main = ramp = 2 * v
    }
    if (n >= 4 && n <= 6) {
      const p = progressTo(t, shot.close.start, shot.smirk.end)
      time = 4.39 + 0.46 * p
      main = ramp = 10 + 6 * p
      front = main
    }
    if (n >= 7 && n <= 10) {
      time =
        n === 7
          ? mix(4.67, 5.51, u)
          : n === 8
            ? 6 + (t - hit) * (t < hit ? 0.49 / (hit - cut.start) : 0.17)
            : n === 9
              ? 6.1 + 0.46 * u
              : 6.81 + 0.57 * v
      main = 44
      ramp = 16
    }
    if (n >= 11 && n < 23) {
      time =
        n === 16
          ? name === 'recheck'
            ? mix(6.25, 9.12, u)
            : mix(10.14, 14.98, u)
          : n === 17
            ? mix(17.08, 22.06, v)
            : n >= 18
              ? 25
              : 9
      main = 7
      ramp = 16
    }
    let s = n >= 11 && n < 23 ? q.cleared(time) : q.sample(time)
    if (n === 11) {
      const park = q.sample(21.69 + 2.2 * u)
      s.van = park.van
      s.sedan = park.sedan
      s.triangle = false
      s.roadside = false
    }
    if (n === 12) s.roadside = true
    if (n >= 4 && n <= 6) {
      // Before the two cars reach the end of the taper. The sedan is
      // moving throughout, the van closes a 3.3 m gap to just over 1 m.
      s.van.z -= 2.3 * Math.pow(1 - Math.min(1, progressTo(t, shot.close.start, shot.close.end)), 1.45)
      s.kei.z += 0.78 * (n === 5 ? 1 - v : n === 4 ? 1 : 0)
      s.kei.brake = n >= 5
    }
    if (n >= 7 && n <= 15) {
      s.kei = { ...q.sample(6).kei, signal: 'off' }
      const wait = q.sample(3.75)
      s.give = wait.give
      s.ramp = q.sample(6).ramp
      if (n === 10) {
        const d = 0.94 * (1 - Math.min(1, v * 1.8)) ** 2
        s.give.z -= d
      }
    }
    if (n === 3) {
      // The first compact completes the merge before the sedan waves the next gap through.
      // Arrive at the tracking shot with the same gap to the sedan.
      s.van.z -= 2.3 * v * v
      s.lead = q.sample(0.89 + 4.98 * v).lead
    }
    if (n === 23) {
      // Same aerial, accident vehicles out of the queue, mint car already on the main lane.
      s.kei.x = 1.75
      s.kei.z = -8.3 + 1.5 * u
      s.kei.yaw = 0
      const parked = q.cleared(25)
      s.van = parked.van
      s.sedan = parked.sedan
      main = 7
      s.roadside = true
      s.damage = 1
      s.lead = q.sample(5.85).lead
    }
    for (const k of ['van', 'sedan']) {
      s[k].z += main
      s[k].distance += main
    }
    for (const k of ['kei', 'give']) {
      s[k].z += ramp
      s[k].distance += ramp
    }
    s.lead.z += front
    // Keep the blue wagon and its whole queue together as the view cuts
    // downstream to the accident, then back to the merge point.
    if (n >= 7 && n <= 10) {
      s.give.z += 32
      s.lead.z = s.sedan.z + 7.3 + Math.max(0, time - 5) * 0.38
    } else if (n >= 11 && n <= 22) {
      s.give.z = s.kei.z - 6.5
      s.lead.z = s.kei.z + 6.2
    } else if (n === 23) {
      s.give.z = s.kei.z - 6.8
      s.lead.z = s.kei.z + 6.6
    }
    s.ahead = s.lead.z - 3.04
    s.following = s.give.z + 17.69
    s.give.distance = s.following
    s.lead.distance = s.ahead
    // Each street view needs coverage all the way to both edges, even
    // after the time jump while the drivers move behind the guardrail.
    const station = n <= 6 || n === 23 ? 0 : n <= 10 ? 34 : 42
    s.passing = n <= 6 ? s.passing + main : station + 1.32 * (t - cut.sceneStart)
    s.opposing = 2.4 * (t - cut.sceneStart) - station
    s.ramp += ramp
    // The next car waits on the taper, even while the mint car pulls away.
    if (n >= 16 && n < 23) s.ramp = 23.15 + 4.7 * (n === 16 ? v : 1)

    if (n === 23 || n === 1 || (n >= 7 && n !== 16)) s.kei.signal = 'off'
    s.kei.phase = t - (n === 16 ? shot.recheck.start : shot.check.start)
    if (n === 16 && time >= 14.3) s.kei.signal = 'off'
    if (n === 10 || (n >= 11 && n < 23))
      for (const k of ['sedan', 'van']) {
        s[k].signal = 'both'
        s[k].phase = t - shot.warn.start
        if (n >= 12) s[k].brake = false
      }
    const touch = n === 8 && Math.abs(t - hit) < 1e-6
    if (touch && Math.abs(s.sedan.z - s.van.z - contactSpan) > 1e-6) throw Error('Contact')
    return { s, n, name, t, u, v, touch, edge: 3.5 + widening(q.layout, s.kei.z) }
  }
}
