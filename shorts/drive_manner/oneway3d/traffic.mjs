// Station u increases in the direction of the lane, with 0 at the mouth.
// Cars already between the two crossings brake at the DOWNSTREAM stop line.
// The next platoon queues at the UPSTREAM line. No vehicle is cut at the light.
import { cues } from './motion.mjs'
export const types = ['compact', 'wagon', 'sedan', 'delivery', 'lorry']
const length = { compact: 4.102, wagon: 4.82, sedan: 4.95, delivery: 5.93, lorry: 11.45 }
const paints = [
  0xe1e4e1, 0x526575, 0xbd4434, 0x1a3656, 0x38807a, 0x989c9d, 0xe3dcce, 0x643e48, 0x978775, 0x30526e,
  0xf5f2ea, 0x43484c, 0x809ba3, 0xd28b32,
]
function batch() {
  const fleet = []
  let seed = 17414
  const rand = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
  for (const [lane, v] of [8.67, 10.51, 10.13, 9.31].entries()) {
    const z = [5.25, 1.75, -1.75, -5.25][lane],
      sign = z > 0 ? -1 : 1
    const d = lane * 0.86
    let u = 17.7 + d
    const stations = []
    while (u < v * cues.yellow + 188) {
      stations.unshift(u)
      u += 13.93 + rand() * 9.4
    }
    stations.push(-3.55 - d, -21.39 - d)
    u = -55.63 - d
    while (u > -v * 27 - 187) {
      stations.push(u)
      u -= 14.26 + rand() * 9.65
    }
    let q = 0,
      front = 0
    for (const u0 of stations) {
      // Leave enough space behind the slowing van to finish its left turn.
      if (lane === 0 && u0 > 0 && u0 - v * cues.yellow > -59 && u0 - v * cues.yellow < 6) continue
      const i = fleet.length
      const t = rand()
      const type =
        t < 0.27
          ? 'compact'
          : t < 0.5
            ? 'wagon'
            : t < 0.74
              ? 'sedan'
              : t < 0.954 || Math.abs(u0) < 72
                ? 'delivery'
                : 'lorry'
      const half = length[type] * 0.5 + 0.11
      const color = paints[Math.floor(rand() * paints.length)]
      const stopping = u0 < 0
      let stop = null,
        delay = 0
      if (stopping) {
        if (q === 0 || q === 2) front = (q === 0 ? 28.4 : -35.6) - 1.32
        stop = front - half
        front = stop - half - 2.47 - rand() * 1.17
        delay = (q < 2 ? q : q - 2) * 1.18
        q++
      }
      fleet.push({ lane, id: i, type, color, v, sign, z, u0, stop, delay, phase: rand() * 6.28, half })
    }
  }
  return fleet
}
export const fleet = batch()
const ramp = (x, w) => (x < 0 ? 0 : x < w ? (x * x) / (2 * w) : x - w * 0.5)
function approach(x, b) {
  // Parabolic deceleration blend between cruising and a fixed stop.
  return x < -b ? x : x < b ? -((b - x) ** 2) / (4 * b) : 0
}
export function trafficAt(seconds, flow = 'signal', limit = 145) {
  const cars = []
  const t = seconds - cues.yellow
  for (const v of fleet) {
    const { u0, stop, sign, phase, delay } = v
    const cruise = u0 + v.v * t + 0.74 * Math.sin(0.77 * t + phase)
    let u = cruise,
      brake = false
    if (flow === 'constant') {
      // A repeating block on each lane beyond the visible bounds.
      const cycle = 42 * v.v
      const initial = u0 - cues.yellow * v.v
      if (initial < -cycle / 2 || initial >= cycle / 2) continue
      u = cruise - cycle * Math.floor(cruise / cycle + 0.5)
    } else if (stop !== null) {
      const b = v.v * 1.75
      const release = stop + v.v * ramp(seconds - cues.green - delay, 4.17)
      u = release + approach(cruise - release, b)
      brake = cruise - stop > -b && seconds < cues.green + delay
    }
    if (Math.abs(u) <= limit)
      cars.push({ unit: v, x: u * sign, z: v.z, yaw: (sign * Math.PI) / 2, distance: u, brake })
  }
  return cars
}
