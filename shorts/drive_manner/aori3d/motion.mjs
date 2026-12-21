// Continuous world motion in metres and seconds. +X is LEFT when driving in +Z.
export const cues = {
  close: 3.06,
  right: [4.04, 6.12],
  return: [7.35, 9.45],
  wagonBrake: 9.64,
  keiBrake: 9.96,
  wagonStop: 11.1,
  keiStop: 11.382,
  doorOpen: [11.83, 12.42],
  stepOut: [12.28, 13.62],
  doorClose: [13.66, 14.24],
  walk: [14.28, 21.69],
  point: 21.97,
  policeCut: 25,
  officerArrives: 30.12,
}
const clamp = (x) => Math.min(1, Math.max(0, x))
const mix = (a, b, u) => a + (b - a) * u
export function ease(t, a, b) {
  const u = clamp((t - a) / (b - a))
  return u * u * (3 - 2 * u)
}
function ramp(t, a, b) {
  const u = clamp((t - a) / (b - a))
  return u ** 3 * (10 + u * (6 * u - 15))
}
const speed = 10.5
// Integral of a linear speed reduction to zero. Both trajectories have zero
// velocity at the stop. No late correction to pull overlapping cars apart.
function forward(t, start, stop) {
  if (t < start) return speed * (t - (start + stop) * 0.5)
  if (t >= stop) return 0
  return (-speed * (stop - t) ** 2) / (2 * (stop - start))
}
const lead = 7.8
export const stopZ = lead + speed * ((cues.wagonBrake + cues.wagonStop - cues.keiBrake - cues.keiStop) / 2)
const keiPoint = (t) => [0.59 * ease(t, 6.05, 8.59), forward(t, cues.keiBrake, cues.keiStop)]
function wagonPoint(t) {
  const behind = 4.94
  let z = stopZ + forward(t, cues.wagonBrake, cues.wagonStop)
  z -= (lead + behind) * (1 - ease(t, 4.73, 9.29))
  z -= 7.66 * (1 - ease(t, -0.81, cues.close))
  return [-3.5 * ease(t, ...cues.right) + 4.15 * ease(t, ...cues.return), z]
}
function increments(track, first = 0) {
  const steps = (12 - first) * 100
  const result = [0]
  let prev = track(first)
  for (let k = 1; k <= steps; k++) {
    const p = track(first + k / 100)
    result.push(result[k - 1] + Math.hypot(p[0] - prev[0], p[1] - prev[1]))
    prev = p
  }
  return (t) => {
    const u = clamp((t - first) / (12 - first)) * steps,
      i = Math.min(steps - 1, Math.floor(u))
    return mix(result[i], result[i + 1], u - i)
  }
}
const odometer = { kei: increments(keiPoint), wagon: increments(wagonPoint) }
function car(t, kind, fn, distance) {
  const w = kind === 'wagon'
  const [x, z] = fn(t),
    [x0, z0] = fn(t - 0.01),
    [x1, z1] = fn(t + 0.01)
  const dx = x1 - x0,
    dz = z1 - z0
  const yaw = Math.atan2(dx, dz)
  const v = Math.hypot(dx, dz) * 50
  const curvature =
    v > 0.05 ? (4 * (dz * (x1 + x0 - 2 * x) - dx * (z1 + z0 - 2 * z))) / (dx * dx + dz * dz) ** 1.5 : 0
  const wb = w ? 2.59 : 2.189
  const steer = (sign) => Math.atan((wb * curvature) / (1 - curvature * sign * (w ? 0.712 : 0.642)))
  const brake = w ? cues.wagonBrake : cues.keiBrake,
    stop = w ? cues.wagonStop : cues.keiStop
  const dip = ease(t, brake, brake + 0.16) - ease(t, stop - 0.075, stop + 0.21)
  return {
    x,
    z,
    yaw,
    speed: v,
    distance: distance(t),
    turn: [steer(-1), steer(1)],
    steering: steer(0),
    pitch: 0.014 * dip,
    seconds: t,
    brake: t >= brake && t < (w ? 11.81 : cues.policeCut),
    hazards: t >= (w ? 11.54 : 11.87),
    headlights: w && t < 11.91,
    signal: w && t >= 3.53 && t < 6.08 ? 'right' : w && t >= 6.94 && t < 9.47 ? 'left' : 'off',
  }
}

// Round the corners of a walking path and reparameterize by travelled distance.
// The first bend is beyond the bonnet. The driver never walks through the gap.
function walkingPath(points) {
  const route = []
  const add = (x, z) => {
    const p = route.at(-1)
    route.push({ x, z, m: p ? p.m + Math.hypot(x - p.x, z - p.z) : 0 })
  }
  add(...points[0])
  for (let i = 1; i < points.length - 1; i++) {
    const [x, z, r] = points[i]
    const endpoint = ([a, b]) => {
      const q = r / Math.hypot(a - x, b - z)
      return [mix(x, a, q), mix(z, b, q)]
    }
    const a = endpoint(points[i - 1]),
      b = endpoint(points[i + 1])
    for (let j = 0; j <= 28; j++) {
      const u = j / 28
      add(mix(mix(a[0], x, u), mix(x, b[0], u), u), mix(mix(a[1], z, u), mix(z, b[1], u), u))
    }
  }
  add(...points.at(-1))
  const total = route.at(-1).m
  return (fraction) => {
    const distance = clamp(fraction) * total
    const j = route.findIndex((p, i) => i && p.m >= distance)
    const a = route[j - 1],
      b = route[j],
      u = (distance - a.m) / (b.m - a.m)
    return {
      x: mix(a.x, b.x, u),
      z: mix(a.z, b.z, u),
      yaw: Math.atan2(b.x - a.x, b.z - a.z),
      distance,
      total,
    }
  }
}
const route = walkingPath([
  [-1.292, -0.477],
  [-1.334, 2.655, 0.678],
  [1.636, 2.655, 0.714],
  [1.636, -stopZ + 0.873, 0.48],
  [1.307, -stopZ + 0.059],
])
function paced(t, a, b) {
  const edge = 0.32
  const d = Math.min(b - a, Math.max(0, t - a))
  const f = (u) => (u < edge ? (u * u) / (2 * edge) : u - edge / 2)
  return d < (b - a) / 2 ? f(d) / (b - a - edge) : 1 - f(b - a - d) / (b - a - edge)
}
function driver(t, w) {
  const swivel = ramp(t, 12.14, 12.96)
  const out = ramp(t, 12.59, 13.345),
    step = ramp(t, 13.143, 13.749)
  const outside = t >= cues.walk[0]
  const a = route(paced(t, ...cues.walk))
  const facePolice = ease(t, 28.21, 29.96)
  const pointing = ease(t, 21.54, 22.15) - ease(t, 28.17, 29.12)
  const heading = a.yaw < -2 ? a.yaw + Math.PI * 2 : a.yaw
  const yaw = outside
    ? mix(-1.5, mix(heading, Math.PI * 1.5, ease(t, 21.06, 21.8)), ramp(t, 13.7, 14.62)) - facePolice * 1.77
    : -1.5 * swivel + 1.5 * ramp(t, 13.7, 14.62)
  const x = outside ? a.x : -0.361 - 0.188 * swivel - 0.522 * out - 0.221 * step
  const z = outside ? a.z : 0.115 + 0.032 * swivel - 0.168 * out - 0.456 * step
  return {
    x,
    z,
    yaw,
    swivel,
    out,
    step,
    distance: a.distance,
    walk: ease(t, 14.26, 14.65) - ease(t, 21.33, 21.76),
    point: pointing,
    facePolice,
    worldX: w.x + x * Math.cos(w.yaw) + z * Math.sin(w.yaw),
    worldZ: w.z - x * Math.sin(w.yaw) + z * Math.cos(w.yaw),
  }
}

const traffic = [
  ['sedan', 0x456681, -1, 12.7, 17, -8.25],
  ['compact', 0xc35036, -1, 10.6, 56, -11.75],
  ['wagon', 0xb7c4cd, -1, 11.1, 128, -8.25],
  ['sedan', 0xeeece5, -1, 10.6, 181, -11.75],
  ['compact', 0x357d75, -1, 10.1, 222, -8.25],
  ['sedan', 0x625567, -1, 10.8, 298, -8.25],
  ['wagon', 0x556678, -1, 11, 349, -11.75],
  ['sedan', 0x35506c, 1, 11.3, -164, -3.5],
  ['compact', 0xc38935, 1, 10.4, -202, 0],
  ['wagon', 0xa9acb8, 1, 11.2, -263, 0],
  ['compact', 0x883537, 1, 10.5, -281, -3.5],
  ['sedan', 0xc8d3dc, 1, 10.3, -329, 0],
]
export function trafficAt(t) {
  return traffic
    .map(([type, color, d, v, z0, lane], id) => {
      const z = z0 + v * d * t
      const laneAt = (a) => (lane === 0 ? -3.5 * ease(a, -65, -34) : lane)
      const x = laneAt(z)
      return {
        id,
        type,
        color,
        x,
        z,
        yaw: d < 0 ? Math.PI : Math.atan((laneAt(z + 0.05) - laneAt(z - 0.05)) * 10),
        distance: t * v,
      }
    })
    .filter((a) => a.z > -218 && a.z < 167)
}
export function sample(t) {
  return sceneAt(t, car(t, 'kei', keiPoint, odometer.kei), car(t, 'wagon', wagonPoint, odometer.wagon))
}

// Extended opening of DM-006 v2.1. The lead car eases from 13.7 to
// 10.5 m/s. Integrate the extra speed back from the existing stop marks.
function approach(t) {
  const remaining = Math.max(0, 1.47 - t)
  return -3.2 * (remaining > 1.5 ? remaining - 0.75 : remaining ** 2 / 3)
}
function yieldingKei(t) {
  return [0.59 * ramp(t, -0.12, 1.49), keiPoint(t)[1] + approach(t)]
}
function pressingWagon(t) {
  const [x, z] = wagonPoint(t)
  const sway =
    0.41 * ramp(t, 0, 1.73) -
    0.67 * ramp(t, 1.73, 2.85) +
    0.67 * ramp(t, 2.85, 3.84) -
    0.41 * ramp(t, 3.84, 5.01)
  const close =
    7.66 * (1 - ease(t, -0.81, cues.close)) -
    5.5 * (1 - ease(t, -2.75, 0.14)) -
    2.16 * (1 - ease(t, 0, cues.close))
  return [x + sway, z + approach(t) + close]
}
const approachDistance = [increments(yieldingKei, -3), increments(pressingWagon, -3)]
export function sampleFilm(t) {
  const kei = car(t, 'kei', yieldingKei, approachDistance[0])
  const wagon = car(t, 'wagon', pressingWagon, approachDistance[1])
  if (t >= -0.25 && t < 1.84) {
    kei.signal = 'left'
    kei.signalPhase = t + 0.25
    kei.brake = t >= -0.03 && t < 1.47
    kei.pitch = 0.005 * (ease(t, -0.03, 0.13) - ease(t, 1.47, 1.7))
  }
  wagon.highBeam = [
    [1.28, 1.53],
    [1.69, 1.95],
    [2.99, 3.11],
    [3.23, 3.36],
  ].some(([a, b]) => t >= a && t < b)
  wagon.headlights = wagon.highBeam || (t >= 4.03 && wagon.headlights)
  return sceneAt(t, kei, wagon)
}

function sceneAt(t, kei, wagon) {
  const show = t >= cues.policeCut
  const walk = paced(t, 25.19, cues.officerArrives)
  return {
    seconds: t,
    kei,
    wagon,
    driver: driver(t, wagon),
    traffic: trafficAt(t),
    door: 1.096 * (ease(t, ...cues.doorOpen) - ease(t, ...cues.doorClose)),
    window: ease(t, 11.44, 12.08) - ease(t, 13.61, 14.36),
    patrol: { visible: show, x: 0.591, z: -7.54 },
    officer: {
      visible: show,
      x: 2.285 + 0.16 * Math.sin(Math.PI * walk),
      z: -7.12 + walk * 5.932,
      distance: 5.932 * walk,
      yaw: -0.85 * ease(t, 29.24, 30.45),
      walk: ease(t, 25.14, 25.56) - ease(t, 29.8, 30.29),
    },
    shrink: 0.45 * ease(t, 2.21, 3.51) + 0.23 * ease(t, 11.3, 13.9) + 0.32 * ease(t, 28.15, 30.45),
  }
}
