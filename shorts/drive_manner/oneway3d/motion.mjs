// Metres, seconds. Both turns use the rear axle as the tracking point.
// A shortened edit can sample this timeline at arbitrary times, in either order.
export const cues = Object.freeze({
  turn: 2.65,
  meet: 10.3,
  horn: 9.65,
  glass: 11.05,
  lean: 12.21,
  fold: 16.72,
  gearR: 18.54,
  back: 19,
  wait: 27.2,
  glasses: 31.42,
  yellow: 34,
  red: 37,
  leave: 39.1,
  straight: 47.9,
  gearD: 48.16,
  drive: 48.54,
  sedanStart: 45.6,
  green: 50.35,
  end: 57.6,
})
const C = cues
export const sat = (x) => Math.min(1, Math.max(0, x))
export function ease(t, a, b) {
  const x = sat((t - a) / (b - a))
  return x * x * (3 - 2 * x)
}
// Integral of a linear change in speed.
function ramp(x, w) {
  return x <= 0 ? 0 : x < w ? (x * x) / (2 * w) : x - w / 2
}
function run(t, start, end, up, down) {
  const x = t - start,
    d = end - start
  if (x >= d) return 1
  return (ramp(x, up) - ramp(x - d + down, down)) / (d - (up + down) / 2)
}

// Integrate a 90 degree bend with 1.10 m transitions from straight
// to constant curvature. The identical curve is traversed backwards in R.
function bend(radius, rear, base, track, exit = false) {
  const w = 1.1,
    length = (radius * Math.PI) / 2 + w,
    n = 2048,
    ds = length / n
  const yaw = (s) => -Math.PI / 2 + (ramp(s, w) - ramp(s - length + w, w)) / radius
  const X = [0],
    Z = [0]
  for (let i = 1; i <= n; i++) {
    const a = yaw((i - 0.5) * ds)
    X.push(X[i - 1] + Math.sin(a) * ds)
    Z.push(Z[i - 1] + Math.cos(a) * ds)
  }
  const origin = 5.25 + Z[n]
  function pose(s) {
    const u = sat(s / length) * n,
      k = Math.min(n - 1, Math.floor(u))
    const at = (arr) => arr[k] + (u - k) * (arr[k + 1] - arr[k])
    const a = yaw(Math.max(0, Math.min(length, s)))
    const heading = exit ? Math.PI - a : a
    const x = (at(X) - X[n] - Math.min(s, 0)) * (exit ? -1 : 1)
    const z = 5.25 + at(Z) + Math.max(s - length, 0)
    const curve = sat(Math.min(s, length - s) / w) / radius
    const angle = (dx) => Math.atan2(base * curve, 1 - dx * curve)
    return {
      x: x + rear * Math.sin(heading),
      z: z + rear * Math.cos(heading),
      yaw: heading,
      distance: exit ? -s : s,
      turn: [angle(-track), angle(track)],
      steering: angle(0),
    }
  }
  return { length, origin, pose, station: (z) => length + z - origin + (exit ? rear : -rear) }
}
const van = bend(5.9, 1.465, 3, 0.809),
  sedan = bend(6.15, 1.458, 3.129, 0.812, true)
const meet = van.station(22.5),
  wait = van.station(13.4),
  end = -1.5
const face = sedan.station(28.45),
  check = sedan.station(10.95)
const cruise = meet / (C.meet - C.turn - 0.88)
function entry(t) {
  if (t <= C.turn) {
    const decel = C.turn - 0.44
    return cruise * (t - C.turn) - (8.2 - cruise) * ramp(C.turn - t, decel)
  }
  if (t >= C.meet) return meet
  return cruise * (t - C.turn - ramp(t - C.meet + 1.76, 1.76))
}
function vanAt(t) {
  const s =
    entry(t) -
    (meet - wait) * run(t, C.back, C.wait, 1.05, 1.22) -
    (wait - end) * run(t, C.leave, C.straight, 1.3, 1.45)
  const reverse = t >= C.gearR && t < C.gearD
  const left = t < 6.7
  const position = van.pose(s)
  const forward = 5.86 * ramp(t - C.drive, 3.45)
  position.x += 0.142 - forward
  position.distance += forward
  return {
    ...position,
    reverse,
    brake:
      (t >= 0.44 && t < 2.59) ||
      (t >= C.meet - 1.76 && t < C.back) ||
      (t > C.wait - 1.22 && t < C.leave) ||
      (t > C.straight - 1.45 && t < C.drive),
    signal: reverse ? 'both' : left ? 'left' : 'off',
    phase: reverse ? t - C.gearR : t,
  }
}
function sedanAt(t) {
  const s =
    face +
    4.12 * ramp(9.48 - t, 2.27) -
    (face - check) * run(t, C.sedanStart, 51.17, 1.68, 1.48) -
    4.13 * ramp(t - 51.9, 1.84)
  return {
    ...sedan.pose(s),
    reverse: false,
    brake: (t >= 9.48 - 2.27 && t < C.sedanStart) || (t >= 49.69 && t < 51.9),
    signal: t >= 49.3 && t < 55.9 ? 'left' : 'off',
    phase: t - 49.3,
  }
}

export function sample(seconds, { flow = 'signal', hazards = true } = {}) {
  if (!['signal', 'constant'].includes(flow) || !Number.isFinite(seconds)) throw Error('Check time and flow')
  seconds = Math.max(0, flow === 'constant' ? seconds : Math.min(seconds, C.end))
  const t = flow === 'constant' ? Math.min(seconds, C.leave) : seconds
  const color = flow === 'constant' || t < C.yellow || t >= C.green ? 'green' : t < C.red ? 'yellow' : 'red'
  const car = vanAt(t)
  car.phase += seconds - t
  if (flow === 'constant' && seconds >= C.leave) car.brake = true
  if (!hazards && car.reverse) car.signal = 'off'
  return {
    seconds,
    flow,
    color,
    van: car,
    sedan: sedanAt(t),
    window: ease(t, C.glass, 12.16) - ease(t, 42.41, 43.81),
    lean: ease(t, C.lean, 13.73) - ease(t, 15.44, 16.71),
    chin: ease(t, 14.18, 14.53) - ease(t, 14.77, 15.13),
    fold: ease(t, C.fold, 18.46) - ease(t, 43.95, 45.38),
    glasses: ease(t, C.glasses, 32.24) - ease(t, 33.33, 34.24),
    lower: ease(t, 32.278, 32.81) - ease(t, 41.74, 42.32),
    turnHead:
      ease(t, 17.45, 18.12) -
      ease(t, 18.48, 18.98) +
      ease(t, 19.63, 20.38) -
      ease(t, 21.66, 22.43) +
      ease(t, 26.37, 27.3) -
      ease(t, 28.44, 29.02),
    beep: t >= C.gearR && t < C.gearD && (seconds - C.gearR + 1e-8) % 0.89 < 0.18,
  }
}

export function soundCues(flow = 'signal', duration = C.end) {
  const stop = flow === 'constant' ? duration : Math.min(duration, C.gearD)
  const events = [{ id: 'horn', start: C.horn, duration: 0.146 }]
  for (let i = 0; C.gearR + 0.89 * i < stop; i++) {
    const start = +(C.gearR + 0.89 * i).toFixed(3)
    events.push({ id: 'reverse', start, duration: +Math.min(stop - start, 0.18).toFixed(3) })
  }
  return events.filter((e) => e.start < duration)
}
