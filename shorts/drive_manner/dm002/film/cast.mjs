import * as T from 'three'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion(),
  rad = Math.PI / 180
const { sin, cos, PI, exp } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
function chin(bone, h, watch = false) {
  // Left wrist in seated body coordinates. Two-link arm with the elbow out.
  const loc = (k) => bone(k).getWorldPosition(V())
  const align = (name, dir, thumb) => {
    let x = dir.clone().normalize(),
      y = thumb.clone().cross(x).normalize(),
      z = x.clone().cross(y)
    const q = Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))
    bone(name).quaternion.copy(bone(name).parent.getWorldQuaternion(Q()).invert().multiply(q))
  }
  const shoulder = loc('leftUpperArm'),
    elbow = loc('leftLowerArm'),
    hand = loc('leftHand')
  const a = shoulder.distanceTo(elbow),
    b = elbow.distanceTo(hand)
  const d = loc('head')
      .add(watch ? V(0.043, -0.218, 0.21) : V(h < 0 ? -0.03 : -0.089, -0.157 + h, h < 0 ? 0.326 : 0.129))
      .sub(shoulder),
    l = d.length()
  const f = (a * a + l * l - b * b) / (2 * l),
    axis = d.clone().normalize(),
    pole = V(0.5, -1, 0.48)
  const arm = pole
    .addScaledVector(axis, -pole.dot(axis))
    .setLength(Math.sqrt(Math.max(0, a * a - f * f)))
    .addScaledVector(axis, f)
  align('leftUpperArm', arm, V(0, 1, 1))
  align('leftLowerArm', d.sub(arm), watch ? V(0, 0.36, -0.94) : V(-1, 0.15, 0))
  if (watch) align('leftHand', V(-1, 0.27, 0.08), V(0, 0.36, -0.94))
  else align('leftHand', V(-0.62, 0.82, -0.12), V(-1, -0.3, -0.2))
  for (const finger of ['Index', 'Middle', 'Ring', 'Little']) {
    for (const [i, j] of ['Proximal', 'Intermediate', 'Distal'].entries())
      bone('left' + finger + j).rotation.set(0, 0, -[0.83, 1.28, 0.84][i])
  }
}
import { watch, phone } from './props.mjs'
function expressions(actor) {
  const parts = []
  actor.traverse((o) => {
    if (o.morphTargetDictionary) parts.push(o)
  })
  return (face, w) => {
    const strength = Object.values(w).reduce((a, b) => a + b, 0)
    for (const o of parts)
      for (const [key, i] of Object.entries(o.morphTargetDictionary)) {
        if (['seatDrape', 'wheelGrip', 'spoonHold'].includes(key)) continue
        o.morphTargetInfluences[i] =
          w[key] ??
          (key.startsWith('blink')
            ? face.blink
            : (face[key] || 0) *
              (['sad', 'angry', 'surprised', 'happy'].includes(key) ? 1 - 0.61 * strength : 1))
      }
  }
}
export function cast(q, poses, mouth, scene) {
  const K = q.kanamori.root,
    M = q.minase.root,
    P = q.policeman
  const bone = (k) => K.getObjectByName(k)
  const kanFace = expressions(K),
    minFace = expressions(M)
  const early = watch(bone('leftLowerArm'), 10),
    late = watch(bone('leftLowerArm'), 45)
  const cell = phone()
  K.add(cell)
  const seat = K.position.clone()
  const seated = Object.fromEntries(
    Object.keys(poses.drive.bones).map((k) => [k, bone(k).quaternion.clone()]),
  )
  const lips = (who, t) => {
    let w = { aa: 0, ih: 0, ou: 0, ee: 0, oh: 0 }
    for (let i = -4; i <= 4; i++) {
      const m = mouth[Math.round(t * 100) + i]
      if (m?.[0] === who && keys[m[1]]) w[keys[m[1]]] += (m[2] * (5 - Math.abs(i))) / 25
    }
    return w
  }
  function wrist(lift) {
    const names = Object.keys(seated).filter((k) => k.startsWith('left') && !/Leg|Foot|Toe/.test(k))
    const base = names.map((k) => bone(k).quaternion.clone())
    chin(bone, 0, true)
    names.forEach((k, i) => bone(k).quaternion.slerp(base[i], 1 - lift))
  }
  function call() {
    const shoulder = bone('leftUpperArm').getWorldPosition(V())
    const wrist = bone('head')
      .getWorldPosition(V())
      .add(V(0.142, -0.087, 0.017))
    const a = 0.235,
      b = 0.234,
      d = wrist.clone().sub(shoulder),
      axis = d.clone().normalize()
    const f = (a * a + d.lengthSq() - b * b) / (2 * d.length())
    const pole = V(0.5, -1, 0.78)
    const arm = pole
      .addScaledVector(axis, -pole.dot(axis))
      .setLength(Math.sqrt(a * a - f * f))
      .addScaledVector(axis, f)
    const align = (key, x, thumb) => {
      x = x.clone().normalize()
      const y = thumb.cross(x).normalize(),
        z = x.clone().cross(y)
      bone(key).quaternion.copy(
        bone(key)
          .parent.getWorldQuaternion(Q())
          .invert()
          .multiply(Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))),
      )
    }
    align('leftUpperArm', arm, V(0, 1, 1))
    align('leftLowerArm', d.sub(arm), V(-1, 0, 0))
    align('leftHand', V(-0.22, 0.99, 0.1), V(0, 0, 1))
    cell.position.copy(K.worldToLocal(bone('leftHand').getWorldPosition(V()))).add(V(-0.017, 0.079, 0.045))
    cell.rotation.set(-0.04, 0.18, 0.14)
  }
  function pose(name, t, u) {
    const is = (...l) => l.includes(name)
    const out = is(
      'exit',
      'call',
      'arrive',
      'walk',
      'shake',
      'stern',
      'excuse',
      'slump',
      'check',
      'late',
      'tears',
      'result',
      'moving',
      'side',
    )
    const waiting = is('check', 'late', 'tears', 'result', 'moving', 'side')
    const talk = is('walk', 'shake', 'stern', 'excuse', 'slump')
    const jolt = is('jolt') ? sin(u * 23) * exp(-5 * u) : 0
    const Kinside = is(
      'delay',
      'early',
      'scheme',
      'smirk',
      'jolt',
      'pass',
      'run',
      'stop',
      'cross',
      'replay',
      'jam',
      'loop',
      'witness',
    )
    ;(out ? scene : q.rig.body).add(K)
    K.visible = Kinside || out
    q.kanamori.seatbelt.visible = Kinside
    M.visible = q.minase.seatbelt.visible = is('shock', 'cross', 'replay', 'jam', 'loop', 'result', 'run')
    const mh = M.getObjectByName('head')
    mh.rotation.set(-0.062 * sin(4 * u), is('shock') ? 0.47 - 0.3 * S(0.54, 1, u) : 0, 0.04)
    minFace(
      { surprised: is('shock') ? 0.94 : 0, blink: blink(u, 0.74), lookLeft: is('shock') ? 0.77 : 0 },
      lips('minase', t),
    )
    // A single police VRM moves between the right seat and the grass.
    const driving = is('cross', 'replay', 'run', 'witness', 'arrive')
    ;(driving ? q.patrol : q.grass).add(P.root)
    P.root.position.set(0, 0, 0)
    if (driving) {
      P.player.release()
      const v = P.gltf.userData.vrm
      const joint = (k) => v.humanoid.getNormalizedBoneNode(k)
      for (const [k, b] of Object.entries(poses.drive.bones)) joint(k).quaternion.fromArray(b.rotation)
      joint('head').rotation.set(0.05, is('arrive') ? 0 : 0.21, 0)
      joint('spine').rotation.x = -0.06
      v.update(0)
      P.root.position.set(-0.42, 0.555, 0.065).sub(joint('hips').position)
    }
    q.grass.visible = talk
    q.grass.position.set(7.97, 0.007, 5.51 - (is('walk') ? 0.54 : 0))
    q.grass.rotation.y = 0.035
    if (talk) {
      P.player.seek(
        is('walk') ? 'Walk' : is('stern') ? 'Talk' : 'Stand',
        is('walk') ? 1.41 * u : is('stern') ? 2.19 * u : 1.5 * u,
        { ...lips('police', t), firm: is('stern') ? 0.82 : 0.2 },
      )
    }
    K.position.copy(out ? V(0, 0, 0) : seat)
    K.rotation.set(0, 0, 0)
    for (const [key, rot] of Object.entries(seated)) {
      const b = bone(key)
      if (out) b.quaternion.fromArray(poses.stand.bones[key].rotation)
      else b.quaternion.copy(rot)
    }
    const head = bone('head'),
      spine = bone('spine')
    const beat = 0.026 * sin(9 * t) + 0.018 * sin(4 * t)
    const face = { blink: blink(u, 0.29) }
    cell.visible = is('call', 'arrive')
    early.visible = !out
    late.visible = waiting
    const door = q.van.getObjectByName('Door_L')
    door.rotation.y = 0
    if (!out) {
      const scheme = is('scheme') ? S(0.14, 0.55, u) : 0
      const look = is('early') ? 1 : is('delay') ? S(0.38, 0.88, u) : 0
      if (look) wrist(look)
      head.rotation.set(
        0.46 * look + beat - 0.134 * scheme + 0.109 * jolt - (is('smirk') ? 0.15 * sin(u * PI) : 0),
        0.42 * scheme + 0.11 * look,
        -0.064 * scheme + 0.049 * jolt,
      )
      face.lookDown = look
      face.lookLeft = 0.93 * scheme
      face.angry = is('delay', 'early') ? 0.96 : is('scheme') ? 0.65 * (1 - scheme) : 0
      face.happy = is('smirk', 'run') ? 0.98 : scheme * 0.98
      face.surprised = is('jolt', 'stop') ? 0.96 : 0
      if (is('jolt')) face.blink = blink(u, 0.085)
    } else {
      K.position.set(8.05, 0.009, 7.02)
      let yaw = PI + 0.08
      face.sad = 0.62
      head.rotation.set(0.087 + beat, 0, 0)
      if (is('exit')) {
        const out = S(0.08, 0.84, u),
          rise = S(0.39, 0.91, u)
        yaw = 1.69 + 1.08 * S(0.58, 0.99, u)
        door.rotation.y = -0.55 - 0.034 * S(0, 0.44, u)
        K.position.set(5.54 + 0.49 * out, -0.205 * (1 - rise), 12.28 - 0.26 * out - 0.354 * S(0.48, 0.96, u))
        spine.rotation.x = 0.32 * (1 - rise)
        head.rotation.set(0.082, -0.42 + 0.98 * S(0.1, 0.65, u), 0)
        for (const [side, sign] of [
          ['left', 1],
          ['right', -1],
        ]) {
          bone(side + 'UpperLeg').rotation.x = -1.32 * (1 - rise) + 0.19 * sign * sin(PI * out)
          const bend = 1 - rise
          bone(side + 'LowerLeg').rotation.x = 1.45 * bend + 0.42 * sin(PI * out)
          bone(side + 'Foot').rotation.x =
            -bone(side + 'UpperLeg').rotation.x - bone(side + 'LowerLeg').rotation.x
        }
      }
      if (cell.visible) {
        yaw = 1.69
        head.rotation.set(0.069 + beat, 0.032, -0.015)
        call()
      }
      if (is('shake')) {
        head.rotation.y = 0.37 * sin(PI * 4 * u) * sin(PI * u)
        face.surprised = 0.42
      }
      if (is('excuse')) {
        const recoil = sin(PI * S(0, 0.55, u))
        spine.rotation.x = 0.14 * S(0.19, 0.6, u) - 0.21 * recoil
        head.rotation.set(-0.1 + beat, -0.1 * sin(11 * u), -0.08)
        face.surprised = 0.94
        face.sad = 0.24
        for (const side of ['left', 'right'])
          bone(side + 'Shoulder').rotation.z += (side === 'left' ? 1 : -1) * 0.11 * recoil
      }
      if (is('slump')) {
        const fall = S(0.03, 0.87, u)
        head.rotation.x = 0.37 * fall
        spine.rotation.x = 0.19 * fall
        face.sad = 0.97
        face.lookDown = fall
      }
      if (waiting) {
        yaw = PI + 0.49
        const look = is('check')
          ? 0.9 * S(0, 0.33, u) - 0.62 * S(0.41, 0.63, u) + 0.72 * S(0.67, 1, u)
          : is('late')
            ? 1
            : is('tears')
              ? 1 - S(0, 0.37, u)
              : 0
        wrist(is('check') ? S(0, 0.46, u) : is('late') ? 1 : is('tears') ? 1 - S(0, 0.67, u) : 0)
        head.rotation.set(0.46 * look + beat - (is('tears') ? 0.17 : 0), 0.12 * look, -0.071)
        face.lookDown = look
        face.sad = is('tears') ? 1 : 0.47
        face.surprised = 0.47 * look
        if (is('tears')) {
          face.blink = 0.72 * S(0.12, 0.43, u)
          spine.rotation.x = 0.03 * sin(21 * u)
        }
      }
      K.rotation.y = yaw
      if (is('exit')) {
        // Match the lower shoe to the road as weight transfers to the feet.
        K.updateMatrixWorld(true)
        const p = V()
        let floor = Infinity
        K.traverse((o) => {
          if (!o.isSkinnedMesh || !/18.*Oxford/.test(o.name + ' ' + o.parent.name)) return
          o.skeleton.update()
          for (let i = 0; i < o.geometry.attributes.position.count; i++) {
            o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld)
            floor = Math.min(floor, p.y)
          }
        })
        if (!Number.isFinite(floor)) throw Error('Missing shoe mesh')
        K.position.y += 0.002 - floor
      }
    }
    kanFace(face, lips('kanamori', t))
    return { K, M, P, door, dial: out ? late : early, jolt }
  }
  return pose
}
