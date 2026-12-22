// Solve in unscaled, car-local metres. Both the exporter and the browser
// use this function, so a changed seat can be fitted without a fresh VRM.
export function seated(T, bone, id, spec) {
  const V = (...a) => new T.Vector3(...a),
    Q = () => new T.Quaternion()
  const vec = (a) => V().fromArray(a)
  const rot = (x, y, z) => Q().setFromEuler(new T.Euler(x, y, z, 'YXZ'))
  const hip = vec(spec.driver_hip),
    center = vec(spec.steering_center)
  const axis = vec(spec.steering_axis).normalize()
  const up = V()
    .crossVectors(axis, V(1, 0, 0))
    .normalize()
  const offset = V(0, [0, 0.047, 0.042, 0.038][id], [0, 0.025, 0.021, 0.021][id])
  const mount = hip.clone().add(offset)
  const local = mount.clone().sub(bone('hips').position)
  function frame(forward, back) {
    const x = forward.clone().normalize()
    const z = V().crossVectors(x, back).normalize()
    const y = V().crossVectors(z, x)
    return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))
  }
  const tilt = [0, 0.157, 0.174, 0.137][id]
  bone('spine').rotation.x = 0.41 * tilt
  bone('chest').rotation.x = 0.4 * tilt
  bone('upperChest').rotation.x = 0.19 * tilt
  bone('neck').rotation.x = -0.53 * tilt
  bone('head').rotation.x = -0.47 * tilt
  const grip = {}
  for (const s of [1, -1]) {
    const side = s === 1 ? 'left' : 'right'
    const b = (suffix) => bone(side + suffix)
    // Knees a little above hip height. Solve shin pitch against cabin floor.
    const thigh = b('UpperLeg'),
      calf = b('LowerLeg'),
      foot = b('Foot')
    thigh.rotation.set(-1.708, 0, s * 0.031)
    const knee = calf.getWorldPosition(V()).add(local)
    const incline = Math.acos(
      T.MathUtils.clamp((knee.y - spec.floor_y - 0.1139) / foot.position.length(), 0.03, 0.999),
    )
    const shin = rot(-incline, 0, 0.026 * s)
    calf.quaternion.copy(thigh.quaternion).invert().multiply(shin)
    foot.quaternion
      .copy(shin)
      .invert()
      .multiply(rot(-0.11, 0.032 * s, 0))

    b('Shoulder').rotation.set(0, -0.219 * s, 0.052 * s)
    const arm = b('UpperArm'),
      fore = b('LowerArm'),
      hand = b('Hand')
    const elevation = [0, 0.43, 0.459, 0.392][id]
    const radius = V(s * Math.cos(elevation), 0, 0).addScaledVector(up, Math.sin(elevation))
    const contact = center.clone().addScaledVector(radius, spec.steering_radius)
    const wrist = contact.clone().addScaledVector(axis, -0.063).addScaledVector(radius, 0.03358)
    const start = arm.getWorldPosition(V()).add(local)
    const d = wrist.clone().sub(start),
      reach = d.length()
    const a = fore.position.length(),
      bLen = hand.position.length()
    if (reach > a + bLen || reach < Math.abs(a - bLen))
      throw Error('Hand target outside arm reach: ' + reach)
    d.normalize()
    const pole = V(0.28 * s, -1, 0)
    pole.addScaledVector(d, -d.dot(pole)).normalize()
    const along = (a * a - bLen * bLen + reach * reach) / (2 * reach)
    const elbow = start
      .clone()
      .addScaledVector(d, along)
      .addScaledVector(pole, Math.sqrt(a * a - along * along))
    const upperDir = elbow.clone().sub(start).multiplyScalar(s)
    const lowerDir = wrist.clone().sub(elbow).multiplyScalar(s)
    const qa = frame(upperDir, V(0.57 * s, 0.75, 0.21))
    const qb = frame(lowerDir, radius)
    const qh = frame(axis.clone().multiplyScalar(s), radius)
    arm.quaternion.copy(arm.parent.getWorldQuaternion(Q()).invert()).multiply(qa)
    fore.quaternion.copy(qa.invert()).multiply(qb)
    hand.quaternion.copy(qb.invert()).multiply(qh)
    for (const [i, digit] of ['Index', 'Middle', 'Ring', 'Little'].entries()) {
      const curl = [
        [1.103, 0.814, 0.8759],
        [1.2424, 1.0224, 0.6978],
        [1.1331, 0.9481, 0.7971],
        [0.9411, 0.592, 0.861],
      ][i]
      for (const [j, ph] of ['Proximal', 'Intermediate', 'Distal'].entries()) {
        b(digit + ph).rotation.z = -s * curl[j]
      }
    }
    b('ThumbMetacarpal').rotation.set(0.5131, 0.2539 * s, -0.7203 * s, 'ZXY')
    b('ThumbProximal').rotation.set(0.062, 0, -0.1451 * s, 'ZXY')
    b('ThumbDistal').rotation.set(-0.0083, -0.3734 * s, 0.1852 * s, 'ZXY')
    grip[side] = { center: contact.toArray(), wrist: wrist.toArray(), elbow: elbow.toArray() }
  }
  const rotations = {}
  bone('hips').traverse((j) => {
    if (j.isBone) rotations[j.name] = j.quaternion.toArray()
  })
  return { offset: offset.toArray(), rotations, grip }
}

// Default registration is shared by the sedan, compact and kei flatbed.
// Keep the relative seat, not a world-space car transform, inside the avatar.
export const referenceSeat = {
  driver_hip: [0, 0, 0],
  steering_center: [0, 0.265, 0.516],
  steering_radius: 0.167,
  steering_axis: [0, Math.cos(1.276), Math.sin(1.276)],
  floor_y: -0.298,
}
