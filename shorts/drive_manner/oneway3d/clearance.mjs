// A separating-axis distance is a lower bound on the gap between vehicles.
// Each footprint encloses the whole car including mirrors in road coordinates.
import { sample, cues } from './motion.mjs'
import { trafficAt } from './traffic.mjs'
export function box(s, bounds) {
  const [xMin, zMin, xMax, zMax] = bounds
  const { cos, sin } = Math
  const c = cos(s.yaw),
    b = sin(s.yaw)
  const a = (xMax + xMin) / 2,
    d = (zMax + zMin) / 2
  return {
    x: s.x + c * a + b * d,
    z: s.z - b * a + c * d,
    axes: [
      [c, -b],
      [b, c],
    ],
    w: (xMax - xMin) / 2,
    l: (zMax - zMin) / 2,
  }
}
const projection = (a, x, z) =>
  a.w * Math.abs(a.axes[0][0] * x + a.axes[0][1] * z) + a.l * Math.abs(a.axes[1][0] * x + a.axes[1][1] * z)
export function gap(a, b) {
  let result = -Infinity
  for (const [x, z] of [...a.axes, ...b.axes]) {
    result = Math.max(
      result,
      Math.abs((a.x - b.x) * x + (a.z - b.z) * z) - projection(a, x, z) - projection(b, x, z),
    )
  }
  return result
}
function curbPoints() {
  const p = []
  for (const s of [-1, 1]) {
    for (let i = 0; i <= 2600; i++) p.push([s * 1.7, 15.9 + i * 0.024])
    for (let i = 0; i < 480; i++) {
      const a = (Math.PI * 0.5 * i) / 480
      p.push([s * (7.5 - 5.8 * Math.sin(a)), 15.9 - 8.4 * Math.cos(a)])
    }
    for (let i = 0; i < 1500; i++) p.push([s * (7.5 + i * 0.024), 7.5])
  }
  return p
}
const curb = curbPoints()
function curbDistance(a) {
  let min = 20
  for (const [x, z] of curb) {
    if (Math.abs(z - a.z) > 6 || Math.abs(x - a.x) > 6) continue
    const d = a.axes.map(([u, v]) => Math.abs((a.x - x) * u + (a.z - z) * v))
    min = Math.min(min, Math.hypot(Math.max(0, d[0] - a.w), Math.max(0, d[1] - a.l)))
  }
  return min
}
export function tour(bounds, flow, hz = 60) {
  const minima = {}
  const save = (k, d, t, who = '') => {
    if (minima[k] && minima[k].metres <= d) return
    minima[k] = { metres: d, seconds: t, who }
  }
  const frames = Math.round(cues.end * hz)
  for (let i = 0; i <= frames; i++) {
    const t = i / hz,
      s = sample(t, { flow })
    const a = box(s.van, bounds.van),
      b = box(s.sedan, bounds.sedan)
    save('noses', gap(a, b), t)
    for (const [name, q] of [
      ['van', a],
      ['sedan', b],
    ]) {
      save(name + 'ToCurb', curbDistance(q), t)
    }
    const cars = trafficAt(t, flow)
    for (const c of cars) {
      const o = box(c, bounds[c.unit.type + '_traffic'])
      save('vanToTraffic', gap(a, o), t, c.unit.id)
      save('sedanToTraffic', gap(b, o), t, c.unit.id)
      if (s.color === 'red')
        for (const stop of [-35.6, 28.4]) {
          if (c.unit.stop === null) continue
          save('line' + stop, Math.abs(stop - c.distance) - o.l, t, c.unit.id)
        }
      if (flow === 'signal' && t >= cues.leave && t <= cues.straight) {
        save('mouth', Math.abs(c.x) - o.l, t, c.unit.id)
        save('backOutToTraffic', gap(a, o), t, c.unit.id)
      }
      for (const p of cars) {
        if (p.unit.id >= c.unit.id || Math.abs(p.x - c.x) > 17) continue
        if (Math.abs(p.z - c.z) > 3.6) continue
        save('traffic', gap(o, box(p, bounds[p.unit.type + '_traffic'])), t, [p.unit.id, c.unit.id])
      }
    }
  }
  return { flow, frames: frames + 1, hz, minima }
}
