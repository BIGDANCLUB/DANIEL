// v2.2. Keep the original street clock for the other lanes and the cyclist.
// Use the last near-lane sedan from the fleet, including its wheels and driver.
import { fleet } from '/oneway3d/traffic.mjs'
import { ease, cues } from '/oneway3d/motion.mjs'

const white = fleet.filter((v) => v.lane === 0 && v.stop > 0).at(-1)
if (white.type !== 'sedan' || white.z !== 5.25) throw Error('Check last near-lane car')
export const whiteId = white.id
export function incident(shots) {
  const at = Object.fromEntries(shots.map((c) => [c.name, c.start]))
  const back = at.intrude,
    stop = at.startle,
    drive = at.recover
  const gearR = at.engage + 0.12,
    gearD = at.disengage + 0.14
  const braking = stop - 2.35
  const roll = (t) => 7.25 - 1.36 * t * t
  return (s, t) => {
    // No second gesture by the man in the sedan.
    s.glasses = s.lower = 0
    if (t >= at.flow && t < at.guide) {
      const v = s.van
      v.reverse = (gearR <= t && t < gearD) || t >= at.guide - 0.26
      v.signal = 'off'
      if (t >= back && t < at.release) {
        // Travel straight, 4.9 m from the waiting point. Cut out the middle
        // of the forward drive so the braking and return to rest stay visible.
        const retreat = 0.95 * ease(t, back, at.flash + 0.2) + 0.05 * ease(t, at.flash - 0.5, stop)
        const elapsed = t - drive
        const advance = ease(elapsed + (elapsed >= 0 ? 0.43 : 0), 0, at.release - drive + 0.43)
        const shift = 4.9 * (retreat - advance)
        v.distance -= shift
        v.z -= shift
        v.brake = (t >= at.flash - 0.31 && t < drive) || t >= at.release - 0.46
      }
    }
    if (s.seconds < 27 || s.seconds >= cues.leave) return
    const p = t - at.flash
    s.flash = (p >= 0.12 && p < 0.35) || (p >= 0.59 && p < 0.83)
    s.adjustTraffic = (car) => {
      if (car.unit.id === white.id - 1) car.unit = { ...car.unit, color: 0x246494 }
      if (car.unit.id !== white.id) return
      car.unit = { ...car.unit, color: 0xffffff }
      if (t < at.engage || t >= at.bike) return
      // Cruise, then brake at constant deceleration. Skip forward on the cut
      // to "last" as the sedan gathers speed and passes the stationary van.
      const left = Math.max(0, stop - t)
      const x =
        t < at.release
          ? 7.25 + (8.67 / 2) * (left <= 2.35 ? (left * left) / 2.35 : 2 * left - 2.35)
          : roll(t - at.release + (t >= at.last ? 0.95 : 0))
      Object.assign(car, { x, distance: -x, brake: t >= braking && t < at.release })
    }
  }
}
