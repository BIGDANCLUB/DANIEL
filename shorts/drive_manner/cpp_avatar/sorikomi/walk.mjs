import * as T from 'three'
import { legs } from '../../omairi3d/gait.mjs'

// The shared walk solves a vertical two-link chain. Kanamori's neutral
// knee is forward of the ankle. Account for that offset without moving any joint.
export function walk(root, bone) {
  const gait = legs(root, bone)
  const hip = bone('hips')
  const sides = ['left', 'right'].map((side) => {
    const thigh = bone(side + 'UpperLeg'),
      shin = bone(side + 'LowerLeg'),
      ankle = bone(side + 'Foot')
    const span = (v) => Math.hypot(v.y, v.z)
    const tilt = (v) => Math.atan2(-v.z, -v.y)
    return {
      side,
      thigh,
      shin,
      ankle,
      a: span(shin.position),
      b: span(ankle.position),
      y: -shin.position.y - ankle.position.y,
      z: shin.position.z + ankle.position.z,
      upper: tilt(shin.position),
      lower: tilt(ankle.position),
    }
  })
  function step(plan, options = {}) {
    if (!plan.moving) return
    const y0 = hip.position.y
    gait.step(plan, options)
    let drop = y0 - hip.position.y
    for (const l of sides) {
      const f = plan.feet[l.side],
        delta = f.z - plan.d
      l.target = l.z + delta
      const back = T.MathUtils.smoothstep(-plan.dir * delta, 0.16, 0.46) * plan.env
      l.lift = f.on ? 0.105 * (options.height ?? 1) * f.lift * Math.min(1, f.len / 0.9) : 0.055 * back
      drop = Math.max(
        drop,
        l.y - l.lift - Math.sqrt(Math.max(0, (l.a + l.b - 0.0001) ** 2 - l.target ** 2)),
      )
    }
    hip.position.y = y0 - drop
    for (const { thigh, shin, ankle, a, b, upper, lower, y, target, lift } of sides) {
      const toe = thigh.rotation.x + shin.rotation.x + ankle.rotation.x
      const h = y - drop - lift,
        d = Math.hypot(h, target)
      const angle = (x) => Math.acos(T.MathUtils.clamp(x, -1, 1))
      const up = -Math.atan2(target, h) - angle((a * a + d * d - b * b) / (2 * a * d))
      const knee = Math.PI - angle((a * a + b * b - d * d) / (2 * a * b))
      thigh.rotation.x = up - upper
      shin.rotation.x = knee + upper - lower
      ankle.rotation.x = toe - up - knee + lower
    }
    root.updateMatrixWorld(true)
  }
  return { ...gait, step }
}
