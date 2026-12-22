// DM-007. All channels are functions of uninterrupted road time in seconds.
// No integrator state: jumping between cuts or scrubbing never moves a car by itself.
export const clamp = (t) => Math.min(1, Math.max(0, t))
const ease = (u) => u * u * (3 - 2 * u)
export const fade = (t, a, b) => ease(clamp((t - a) / (b - a)))
// Integral of a unit velocity ramp, including both constant-speed sections.
function ramp(t, a, d) {
  const u = t - a
  return u <= 0 ? 0 : u >= d ? u - d / 2 : (u * u) / (2 * d)
}
const v0 = 21.5,
  crawl = 1.6,
  onset = 6.1
const duration = (2 * (216 - v0 * onset)) / (v0 + crawl)
const creep = onset + duration
const stop = creep + 18 / crawl + 1.15
const launch = 36.55
export const timing = { onset, creep, stop, indicatorOff: 36.19, launch, release: 36.13, end: 112 }
export const afterExit = (z) => launch + 4.6 + (z + 16) / 23 // constant-speed part, z >= 89.8
export const driverIds = ['mob1', 'mob2', 'mob3']
export const queueIds = Array.from(
  { length: 28 },
  (_, i) => ['leader', ...driverIds][i] ?? (i === 14 ? 'kei' : 'queue' + i),
)
const queueTypes = [
  'wagon',
  'sedan',
  'compact',
  'kei_truck',
  'sedan',
  'delivery',
  'compact',
  'wagon',
  'compact',
  'sedan',
  'wagon',
  'delivery',
  'compact',
  'sedan',
  'kei_mint',
  'wagon',
  'sedan',
  'compact',
  'wagon',
  'sedan',
  'delivery',
  'compact',
  'sedan',
  'wagon',
  'compact',
  'wagon',
  'compact',
  'sedan',
]
const colours = [
  0x407582, 0xbfc5d2, 0xe27844, 0xeeebdf, 0x76354d, 0xd6e1e2, 0x517bb7, 0xbcb8a4, 0xefbd5f, 0xe9eef6,
  0x414f69, 0x678b9e, 0xcc4f40, 0xaba79d, 0x80e1c0, 0x844044, 0x405674, 0xede7da, 0xd0cab9, 0x6e7d84,
  0x358a95, 0x648d6e, 0xeaeadc, 0xaa5456, 0x8cb6ca, 0x424958, 0xe3ae5a, 0x8196ad,
]
export const line = queueIds.map((id, i) => ({ id, type: queueTypes[i], colour: colours[i], i }))
// Delays separate the reactions; just one pulse per vehicle while slowing.
// Final Z is the centre of the vehicle, including the long rigid truck B.
export const followers = [
  ['A', 'sedan', 0xe3e7ed, -31, 25.96, 28.55],
  ['B', 'lorry', 0x256782, -55, 26.96, 29.57],
  ['C', 'compact', 0xa73e49, -81, 27.96, 30.57],
  ['D', 'wagon', 0xc0b8a1, -98, 28.86, 31.33],
  ['E', 'sedan', 0x325689, -114, 29.62, 32.08],
  ['F', 'compact', 0xf0c553, -135, 30.34, 32.81],
  ['G', 'wagon', 0xe0e7ea, -153, 31.12, 33.56],
].map(([id, type, colour, z, brake, flash], i) => ({
  id,
  type,
  colour,
  z,
  brake,
  flash,
  i,
  stop: brake + 4.8,
  start: launch + 1.4 + i * 1.32,
}))
const types = ['sedan', 'compact', 'wagon', 'sedan', 'delivery', 'compact', 'wagon']
const palette = [0xb3b3b7, 0x496583, 0xfbedd2, 0x854547, 0x3f797d, 0xe3b15a, 0xe9eaee]
// List crossing times at Z=0, not spawn events. No loops or lane changes.
export const stream = [
  -7.4, -4.1, -0.52, 2.1, 5.05, 7.7, 11.3, 14.54, 17.3, 20.45, 24.25, 26.83, 29.31, 32.4, 35, 37.6,
].map((t, i) => ({
  id: 'pass' + i,
  type: types[i % 7],
  colour: palette[(i * 3) % 7],
  v: 28.6,
  t,
  x: -1.75,
}))
for (let i = 0; i < 27; i++) {
  const t = 2.79 * i - 7.2
  stream.push({
    id: 'oncoming' + i,
    type: i % 5 === 0 ? 'lorry' : types[i % 7],
    colour: palette[(i * 4) % 7],
    v: -22.7,
    t,
    x: i % 2 === 0 ? -7.75 : -11.25,
  })
}

export function minivan(t) {
  const z =
    t >= stop
      ? -16 + 23 * ramp(t, launch, 9.2)
      : -250 + v0 * t - (v0 - crawl) * ramp(t, onset, duration) - crawl * ramp(t, stop - 2.3, 2.3)
  const v =
    t >= stop
      ? 23 * clamp((t - launch) / 9.2)
      : v0 - (v0 - crawl) * clamp((t - onset) / duration) - crawl * clamp((t - stop + 2.3) / 2.3)
  return {
    x: 1.75,
    z,
    v,
    yaw: 0,
    travel: z + 250,
    brake: t >= onset && t < launch,
    signal: t >= onset && t < timing.indicatorOff ? 'left' : 'off',
    phase: t - onset,
  }
}

function following(t, f) {
  const { z, brake, stop, start, flash, id } = f
  const u = clamp((t - brake) / 4.8)
  const left = 18.6 * (Math.max(0, brake - t) + 2.4 * (1 - u) ** 2)
  const pos = z - left + 19.1 * ramp(t, start, 8.8)
  // Relay the queue warning. G remains the tail as the others set off.
  const warn = id === 'C' ? 30.42 : id === 'G' ? 32.15 : Infinity
  const hazard = t >= warn && t < Math.min(start, id === 'C' ? 32.58 : Infinity)
  return {
    x: 1.75,
    z: pos,
    v: 18.6 * (1 - u) + 19.1 * clamp((t - start) / 8.8),
    travel: pos - z,
    yaw: 0,
    brake: t >= brake && t < start,
    signal: hazard ? 'both' : 'off',
    phase: hazard ? t - warn : 0,
    high: fade(t, flash, flash + 0.041) * (1 - fade(t, flash + 0.206, flash + 0.275)),
  }
}

// Station along the curved centreline. Invert arc length with a fast table.
// Each wheel rolls by travelled distance, not by the shorter projection on Z.
export function rampX(z) {
  if (z <= 0) return 5.25
  return 5.25 + (z < 60 ? (z * z) / 220 : ((z - 30) * 6) / 11)
}
const slope = (z) => (clamp(z / 60) * 6) / 11
const path = [0]
for (let k = 1; k <= 600; k++) path[k] = path[k - 1] + Math.hypot(0.1, rampX(k / 10) - rampX((k - 1) / 10))
function lane(s) {
  let z = s
  if (s >= path[600]) z = 60 + (s - path[600]) / Math.hypot(1, 6 / 11)
  else if (s > 0) {
    let l = 0,
      h = 600
    while (h > l + 1) {
      const m = (h + l) >> 1
      if (path[m] > s) h = m
      else l = m
    }
    z = (l + (s - path[l]) / (path[h] - path[l])) / 10
  }
  const yaw = Math.atan(slope(z))
  const turn = 0.023 * (clamp((z + 2) / 4) - clamp((z - 58) / 4)) * Math.cos(yaw) ** 3
  return { x: rampX(z), z, yaw, turn }
}

function queuing(t, i) {
  // Front to back, same 2 m step per car. Nobody closes the gap on purpose.
  const u = clamp((t - 21.84 - i * 0.326) / 2.58)
  const depart = timing.release + i * 0.78
  // After the featured cars have passed the fork, the ramp queue slows
  // progressively. Its head stays on the modelled road while the tail exits.
  const slow = 95.15 + i * 0.74
  const travel = 2 * ease(u) + 4.95 * ramp(t, depart, 3.6) - 4.1 * ramp(t, slow, 3.8)
  const v = (12 * u * (1 - u)) / 2.58 + 4.95 * clamp((t - depart) / 3.6) - 4.1 * clamp((t - slow) / 3.8)
  const station = -8 - 8 * i + travel
  const brake = (t < depart && (u === 0 || u > 0.5)) || (t >= slow && t < slow + 3.8)
  return { ...lane(station), v, station, travel, brake, signal: 'off' }
}

export function sample(seconds) {
  const t = Math.max(0, Math.min(timing.end, seconds))
  const s = { seconds: t, van: minivan(t) }
  for (const { id, i } of line) s[id] = queuing(t, i)
  for (const f of followers) s[f.id] = following(t, f)
  for (const { id, v, x, t: cross } of stream) {
    const z = (t - cross) * v
    s[id] = {
      x,
      z,
      v: Math.abs(v),
      travel: v < 0 ? -z : z,
      yaw: v < 0 ? Math.PI : 0,
      visible: Math.abs(z) < 2250,
    }
  }
  return s
}
