import * as T from 'three'
const V = (...p) => new T.Vector3(...p)
const { sin, cos, PI } = Math
const { lerp, smoothstep } = T.MathUtils
// The curb cut under the crosswalk follows the sampled mesh in roadbed.py.
export function pavement(terrain, z) {
  function level(at) {
    const ramp = T.MathUtils.clamp((-4.4 - at) / 1.2, 0, 1)
    const rise = T.MathUtils.clamp((at + 2.2) / 0.88, 0, 1)
    return terrain.height(at) + 0.035 + 0.105 * (ramp + rise)
  }
  const base = Math.floor(z * 8) / 8
  return lerp(level(base), level(base + 0.125), (z - base) * 8)
}

const pace = 0.3,
  stride = 1.12
const path = (phase) => {
  const braking = T.MathUtils.clamp(phase - 9, 0, 1)
  return -13.21 + stride * (Math.min(phase, 9) + braking * (1 - 0.5 * braking))
}

// Solve from fixed ankle targets. Rotate the lower leg relative to the thigh,
// then cancel both rotations at the shoe to follow the slope.
function leg(bone, side, ankle, pitch) {
  const upper = bone(side + 'UpperLeg'),
    lower = bone(side + 'LowerLeg'),
    foot = bone(side + 'Foot')
  const delta = ankle.clone().sub(upper.getWorldPosition(V()))
  const a = lower.position,
    b = foot.position
  const angle = (v) => Math.atan2(-v.z, -v.y)
  const l = Math.hypot(a.y, a.z),
    r = Math.hypot(b.y, b.z),
    d = Math.hypot(delta.y, delta.z)
  const bend = Math.acos(T.MathUtils.clamp((d * d - l * l - r * r) / (2 * l * r), -1, 1))
  const thigh = angle(delta) - Math.atan2(r * sin(bend), l + r * cos(bend))
  upper.rotation.set(thigh - angle(a), 0, 0)
  lower.rotation.set(thigh + bend - angle(b) - upper.rotation.x, 0, 0)
  foot.rotation.set(pitch - upper.rotation.x - lower.rotation.x, 0, 0)
}

export function pursue(K, bone, terrain, seconds) {
  const phase = Math.min(10, seconds / pace + 1e-9)
  const z = path(phase),
    ground = (at) => pavement(terrain, at)
  const running = 1 - smoothstep(phase, 8.4, 10)
  const reach = smoothstep(phase, 7.35, 9.15)
  const jolt = smoothstep(seconds, 3.6, 3.72) - smoothstep(seconds, 3.72, 4.03)
  const swing = cos(PI * (phase + 0.23))
  const lean = 0.31 - 0.22 * smoothstep(phase, 8.25, 9.45) + 0.12 * smoothstep(phase, 9.45, 10.6)
  const spine = bone('spine')
  spine.rotation.set(lean - 0.12 * jolt, 0.14 * swing * running + 0.48 * reach, 0.044 * swing * running)
  bone('head').rotation.set(-lean + 0.065 - 0.07 * jolt, 0.55 - 0.31 * reach, -0.04)
  const targets = []
  let y = ground(z) + lerp(-0.076, -0.066 - 0.036 * cos(2 * PI * (phase - 0.24)), running)
  for (const [side, index] of [
    ['left', 0],
    ['right', 1],
  ]) {
    const sign = index ? -1 : 1
    const plant = 2 * Math.floor((phase - index) / 2) + index
    const p = phase - plant
    const landing = (at) => path(at) + (at === 10 ? 0.16 : 0.265)
    const planted = plant >= 9 || p <= 0.48
    let footZ = landing(plant),
      lift = 0,
      roll = 0
    if (!planted) {
      const u = (p - 0.48) / 1.52
      // Recover the heel behind the hip, then drive the knee through.
      footZ = lerp(footZ, landing(plant + 2), smoothstep(u, 0.16, 1))
      lift = (plant === 8 ? 0.19 : 0.34) * sin(PI * u) * (1 + 0.28 * cos(PI * u))
      roll = 0.89 * sin(PI * smoothstep(u, 0, 0.78)) - 0.1 * sin(PI * smoothstep(u, 0.78, 1))
    }
    const pitch = Math.atan((ground(footZ - 0.06) - ground(footZ + 0.19)) / 0.25) + roll
    // Leave clearance for the front of the sole as the heel comes up.
    const footY = ground(footZ) + 0.102 + lift + 0.12 * sin(Math.max(0, roll))
    const ankle = V(0, footY, footZ)
    const hip = bone(side + 'UpperLeg')
      .position.clone()
      .add(bone('hips').position)
    const length = ['LowerLeg', 'Foot'].reduce((d, k) => {
      const a = bone(side + k).position
      return d + Math.hypot(a.y, a.z)
    }, 0)
    y = Math.min(y, footY + Math.sqrt(length ** 2 - (footZ - z - hip.z) ** 2) - hip.y - 0.002)
    targets.push({ side, ankle, pitch, planted })
    // Opposite arm and knee come forward together. Keep the near hand open
    // and extend it toward the van through the last two footfalls.
    const extension = index ? 0 : reach
    const drive = sign * swing * running
    const upper = bone(side + 'UpperArm'),
      lower = bone(side + 'LowerArm')
    upper.rotation.set(
      lerp(0.3 + 0.92 * drive, -1.67, extension),
      0,
      -sign * lerp(1.31, 1.43, extension),
    )
    lower.rotation.set(0, -sign * lerp(1.13 - 0.24 * drive - 0.66 * (1 - running), 0.17, extension), 0)
    bone(side + 'Hand').rotation.set(0, -sign * 0.08, -sign * 0.1)
  }
  K.position.set(-4.91, y, z)
  for (const { side, ankle, pitch } of targets) leg(bone, side, ankle, pitch)
  K.userData.contacts = targets.filter((v) => v.planted).map((v) => v.side)
}
