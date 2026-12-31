import * as T from 'three'

// All leg rotations in the studio poses are around X. The left and right
// chains have identical YZ positions. Compute their affine action in rest space.
function leg(hip, knee, t) {
  function pivot(angle, p) {
    const c = Math.cos(angle),
      s = Math.sin(angle)
    return [c, s, p.y * (1 - c) + s * p.z, p.z * (1 - c) - s * p.y]
  }
  const thigh = pivot(-1.15 * t, hip),
    calf = pivot(1.48 * t, knee)
  const atKnee = pivot(-1.15 * t, knee)
  for (let i = 2; i < 4; i++) calf[i] += thigh[i] - atKnee[i]
  return [thigh, calf]
}

export function kneeling(actor, bone, cloth) {
  const hips = bone('hips'),
    base = hips.position.clone()
  const hip = base.clone().add(bone('leftUpperLeg').position)
  const knee = hip.clone().add(bone('leftLowerLeg').position)
  const foot = knee.clone().add(bone('leftFoot').position)
  const sole = actor.getObjectByName('LeftTabiZori').geometry.attributes.position
  const seated = leg(hip, knee, 1)
  const panels = cloth
    .filter((o) => 'Seiza' in o.morphTargetDictionary)
    .map((o) => {
      const g = o.geometry,
        { position, skinIndex, skinWeight } = g.attributes
      const source = position.array.slice(),
        delta = g.morphAttributes.position[0].array
      const weights = new Float32Array(position.count * 2)
      for (let i = 0; i < position.count; i++)
        for (let j = 0; j < 4; j++) {
          const k = skinIndex.array[i * 4 + j]
          if (k) weights[2 * i + Number(k === 26 || k === 49)] += skinWeight.array[i * 4 + j]
        }
      function matrix(i, [a, b], m) {
        const u = weights[i * 2],
          v = weights[i * 2 + 1]
        m[0] = 1 - u - v + a[0] * u + b[0] * v
        for (let j = 1; j < 4; j++) m[j] = a[j] * u + b[j] * v
      }
      const target = new Float32Array(source.length),
        m = []
      for (let i = 0, j = 0; i < position.count; i++, j += 3) {
        matrix(i, seated, m)
        const y = source[j + 1] + delta[j + 1],
          z = source[j + 2] + delta[j + 2]
        target[j + 1] = m[0] * y - m[1] * z + m[2]
        target[j + 2] = m[1] * y + m[0] * z + m[3]
      }
      // Interpolate the already folded surfaces in the hips' frame, then invert
      // the current skinning and morph. Linear morphing alone folds the hem inward.
      return (t, drop, mat) => {
        if (t === 0 || t === 1) position.array.set(source)
        else
          for (let i = 0, j = 0; i < position.count; i++, j += 3) {
            matrix(i, mat, m)
            const hem = T.MathUtils.smoothstep(-source[j + 1], -0.49, -0.11)
            const y =
              T.MathUtils.lerp(source[j + 1], target[j + 1], drop / 0.688) -
              m[2] -
              0.075 * hem * Math.sin(Math.PI * t) * (1 - drop / 0.688)
            const back = T.MathUtils.smoothstep(-source[j + 2], 0.01, 0.105)
            const spread =
              Math.sin(Math.PI * t) *
              T.MathUtils.smoothstep(t, 0.36, 0.76) *
              T.MathUtils.smoothstep(-source[j + 1], -0.92, -0.53)
            const z =
              T.MathUtils.lerp(source[j + 2], target[j + 2], t) -
              m[3] -
              (hip.x > 0.075 ? 0.155 : 0.066) * spread * back
            const det = m[0] * m[0] + m[1] * m[1]
            position.array[j + 1] = (m[0] * y + m[1] * z) / det - t * delta[j + 1]
            position.array[j + 2] = (m[0] * z - m[1] * y) / det - t * delta[j + 2]
          }
        position.needsUpdate = true
      }
    })
  let dirty = false
  return (t) => {
    if (t === 0 || t === 1) {
      if (dirty) for (const panel of panels) panel(t)
      dirty = false
      return
    }
    const mat = leg(hip, knee, t),
      m = mat[1]
    const angle = 3.21 * T.MathUtils.smoothstep(t, 0.35, 1)
    for (const side of ['left', 'right']) bone(side + 'Foot').rotation.x = angle - 1.48 * t
    const c = Math.cos(angle),
      s = Math.sin(angle)
    let floor = Infinity
    for (let i = 0; i < sole.count; i++)
      floor = Math.min(floor, (sole.getY(i) - foot.y) * c - (sole.getZ(i) - foot.z) * s)
    const clearance = m[0] * foot.y - m[1] * foot.z + m[2] + floor - 0.001
    const drop = Math.min(clearance, 0.688 * t)
    hips.position.y = base.y - drop
    for (const panel of panels) panel(t, drop, mat)
    dirty = true
  }
}
