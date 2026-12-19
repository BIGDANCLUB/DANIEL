import { pavement, pursue } from './chase.mjs'
import * as T from 'three'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion()
const { sin, cos, PI } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
import { phone } from '/dm002/film/props.mjs'
import { contact } from '/highway3d/studio.mjs'
function expressions(actor) {
  const parts = []
  actor.traverse((o) => {
    if (o.morphTargetDictionary) parts.push(o)
  })
  return (face, w, steadyEyes = false) => {
    const strength = Object.values(w).reduce((a, b) => a + b, 0)
    for (const o of parts) {
      // Keep Kanamori's startled eyes and brows independent of each vowel.
      const keys = o.morphTargetDictionary
      const lids = keys.blinkLeft != null || keys.blinkRight != null
      const weight = steadyEyes && keys.aa == null ? (lids ? 1 - face.blink : 1) : 1 - 0.61 * strength
      for (const [key, i] of Object.entries(keys)) {
        if (['seatDrape', 'wheelGrip', 'spoonHold'].includes(key)) continue
        o.morphTargetInfluences[i] =
          w[key] ??
          (key.startsWith('blink')
            ? face.blink
            : (face[key] || 0) * (['sad', 'angry', 'surprised', 'happy'].includes(key) ? weight : 1))
      }
    }
  }
}
export function cast(q, poses, mouth, scene, shot, patrol, police) {
  const K = q.kanamori.children[0],
    M = q.minase.children[0]
  const belt = q.kanamori.children[1]
  const shadow = new T.Group()
  scene.add(shadow)
  const shade = contact(shadow, 0, 0, 1.33, 1.34, 0.009, 0.42)
  const feet = ['leftFoot', 'rightFoot'].map((k) => [k, contact(shadow, 0, 0, 0.46, 0.52, 0.012, 0.87)])
  const bone = (k) => K.getObjectByName(k)
  const kanFace = expressions(K),
    minFace = expressions(M)
  // Brow poses follow a curved forehead. A straight blend between the
  // lowered and raised poses cuts through it, so lift the arc midway.
  let brow
  K.traverse((o) => {
    if (o.isMesh && /Eyebrows/.test(o.name)) brow = o.geometry.attributes.position
  })
  const restBrow = brow.clone()
  let lastLift = 0
  function archBrow(raise) {
    const lift = 0.006 * 4 * raise * (1 - raise)
    if (lift === lastLift) return
    lastLift = lift
    for (let i = 0; i < brow.count; i++) brow.setZ(i, restBrow.getZ(i) + lift)
    brow.needsUpdate = true
  }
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
  const P = police.root
  const policeShade = contact(scene, -5.13, -11.22, 0.92, 0.8, q.terrain.height(-11.22) + 0.15, 0.7)
  policeShade.rotation.x += 0.07486
  P.traverse((o) => {
    if (!o.isMesh) return
    for (const m of [o.material].flat()) m.toneMapped = false
    o.castShadow = true
    o.frustumCulled = false
  })
  function officerPose(n, t) {
    policeShade.visible = patrol.visible && n !== 'arrive'
    P.visible = patrol.visible
    if (!P.visible) return
    if (n === 'arrive') {
      if (P.parent === patrol) return
      patrol.add(P)
      P.rotation.set(0, 0, 0)
      police.player.release()
      const vrm = police.gltf.userData.vrm
      const joint = (k) => vrm.humanoid.getNormalizedBoneNode(k)
      for (const [k, b] of Object.entries(poses.drive.bones)) joint(k).quaternion.fromArray(b.rotation)
      joint('head').rotation.set(0.05, 0, 0)
      joint('spine').rotation.x = -0.06
      vrm.update(0)
      P.position.set(-0.42, 0.555, 0.065).sub(joint('hips').position)
      return
    }
    if (P.parent !== scene) scene.add(P)
    P.position.set(-5.13, q.terrain.height(-11.22) + 0.146, -11.22)
    P.rotation.y = PI - 0.16
    const progress = (t - shot.question.start) / (shot.officer.end - shot.question.start)
    police.player.seek('Talk', 2.4 * progress, { ...lips('police', t), firm: 0.62 })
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
    cell.position
      .copy(K.worldToLocal(bone('leftHand').getWorldPosition(V())))
      .add(V(-0.017, 0.079, 0.045))
    cell.rotation.set(-0.04, 0.18, 0.14)
  }
  return (n, t, u) => {
    const is = (...names) => names.includes(n)
    officerPose(n, t)
    const shock = is('startle') ? S(0, 0.17, u) : 0
    const responding = is('arrive', 'question', 'officer', 'startle')
    const outside =
      responding ||
      is(
        'exit',
        'foot',
        'approach',
        'behind',
        'turn',
        'chase',
        'impact',
        'report',
        'safe',
        'call',
        'loss',
        'sink',
        'tears',
        'record',
      )
    const chasing = is('chase', 'impact')
    const sidewalk = responding || is('report', 'safe', 'call', 'loss', 'sink', 'tears', 'record')
    const gaze = is('glance') ? S(0, 0.21, u) - S(0.38, 0.66, u) : 0
    const panic = is('brake') ? sin(PI * u) : 0
    const check = is('help') ? 1 - S(0, 0.27, u) : 0
    const notice = is('help') ? S(0.77, 0.96, u) : 0
    const beat = 0.021 * sin(10 * t) + 0.018 * sin(4 * t)
    M.getObjectByName('head').rotation.set(
      beat - 0.22 * gaze + 0.12 * check - 0.106 * panic - 0.1 * notice,
      0.42 * gaze + 0.32 * check - 0.16 * notice,
      0.038 - 0.044 * gaze,
    )
    const cry = lips('minase', t)
    if (is('brake')) {
      const open = S(0, 0.09, u) - S(0.78, 0.93, u)
      cry.aa = Math.max(cry.aa, 0.25 + 0.98 * open)
    }
    minFace(
      {
        surprised: is('calm') ? 0.08 : is('brake') ? 1 + 0.32 * panic : 0.65 + notice * 0.32,
        sad: is('help', 'glance') ? 0.42 : 0,
        lookUp: gaze,
        lookLeft: gaze + 0.8 * check,
        lookDown: check,
        blink: is('brake') ? 0 : blink(u, 0.78),
      },
      cry,
      is('brake'),
    )
    ;(outside ? scene : q.kanamori).add(K)
    belt.visible = !outside
    shadow.visible = outside
    for (const [k, rot] of Object.entries(seated)) {
      if (outside) bone(k).quaternion.fromArray(poses.stand.bones[k].rotation)
      else bone(k).quaternion.copy(rot)
    }
    K.rotation.set(0, 0, 0)
    K.position.copy(seat)
    const head = bone('head'),
      spine = bone('spine')
    const face = { angry: 0.98, blink: blink(u, 0.73) }
    cell.visible = is('report', 'safe', 'call')
    head.rotation.set(beat + 0.04 + 0.066 * sin(PI * u), 0, -0.035)
    if (outside) {
      let x = 0.46,
        z = -13.84,
        yaw = PI - 0.22
      let swing = 0,
        lift = 0
      if (is('exit')) {
        const rise = S(0.09, 0.81, u)
        x = 0.54 - 0.2 * rise
        z = -10.02 - 0.41 * rise
        yaw = -1.92 - 1.38 * rise
        spine.rotation.x = 0.48 * (1 - rise)
        head.rotation.y = -0.32 * (1 - rise)
        lift = -0.28 * (1 - rise)
        for (const side of ['left', 'right']) {
          bone(side + 'UpperLeg').rotation.x = -1.23 * (1 - rise)
          bone(side + 'LowerLeg').rotation.x = 1.45 * (1 - rise)
          bone(side + 'Foot').rotation.x = -0.22 * (1 - rise) + 0.075
        }
      }
      if (is('foot', 'approach')) {
        const a = is('foot') ? u : u + 1
        x = 0.33 + 0.13 * S(0.6, 2, a)
        z = -10.43 - 1.35 * a - 0.71 * S(0.8, 2, a)
        yaw = PI - 0.15
        swing = sin(a * PI * 2.55)
        lift = 0.046 * Math.abs(swing)
        spine.rotation.x = 0.12
        head.rotation.x = 0.12 + beat
      }
      if (is('turn')) {
        x = -4.91
        z = -13.21
        const turn = S(0.13, 0.84, u)
        yaw = PI - 0.22 - 2.65 * turn
        head.rotation.set(-0.085 + beat, -0.72 * (S(0.03, 0.31, u) - S(0.53, 0.92, u)), 0.085)
        face.lookRight = 1 - turn
        face.angry = 0
        face.surprised = 1
      }
      for (const [s, sign] of [
        ['left', 1],
        ['right', -1],
      ]) {
        if (is('foot', 'approach')) {
          const knee = 0.64 * Math.max(0, -sign * cos((u + (is('foot') ? 0 : 1)) * PI * 2.55))
          bone(s + 'UpperLeg').rotation.x = 0.4 * swing * sign - 0.45 * knee
          bone(s + 'LowerLeg').rotation.x = knee
          bone(s + 'Foot').rotation.x = -0.4 * swing * sign - 0.55 * knee - 0.075 * cos(yaw)
          bone(s + 'UpperArm').rotation.x -= 0.34 * swing * sign
        }
      }
      if (sidewalk) {
        x = -4.97
        z = -12.57
        yaw = 0.42
        const drop = is('loss')
          ? S(0.17, 0.86, u)
          : is('sink')
            ? S(0, 0.94, u)
            : is('tears', 'record')
              ? 1
              : 0
        face.sad = 0.94
        face.angry = 0
        // The sad morph already lowers his pupils. Adding a full downward
        // gaze here sends them below his glasses as he bows his head.
        face.lookDown = is('sink', 'tears') ? 0 : drop
        spine.rotation.x = 0.22 * drop + 0.023 * sin(19 * t) * drop
        head.rotation.set(0.055 + beat + 0.32 * drop, -0.06 + 0.07 * sin(6 * t), -0.08 - 0.07 * drop)
        if (is('tears')) face.blink = S(0.24, 0.44, u)
        for (const s of ['left', 'right'])
          bone(s + 'Shoulder').rotation.z += (s === 'left' ? -1 : 1) * 0.13 * drop
        if (responding) {
          const listening = is('arrive') ? S(0.05, 0.62, u) : 1
          yaw = 0.42 - 0.48 * listening
          spine.rotation.x = 0.13 * (1 - listening) - 0.087 * shock
          head.rotation.set(
            beat + 0.11 + 0.14 * (1 - listening) + 0.03 * shock,
            -0.06,
            -0.045 + 0.095 * shock,
          )
          face.lookDown = 0.21 * (1 - shock)
          face.lookUp = 0.58 * shock
          face.sad = 0.69 * (1 - shock)
          face.surprised = 0.15 + 0.85 * shock
          face.blink = is('startle') ? 0 : blink(u, 0.32)
        }
        if (cell.visible) {
          K.position.set(0, 0, 0)
          call()
        }
      }
      const level = chasing
        ? (at) => pavement(q.terrain, at)
        : (at) => q.terrain.height(at) + (sidewalk || is('turn') ? 0.14 : 0)
      if (chasing) {
        pursue(K, bone, q.terrain, t - shot.chase.start)
        x = K.position.x
        z = K.position.z
        face.surprised = 1
        face.angry = face.blink = 0
      }
      const ground = level(z)
      if (!chasing) {
        K.position.set(x, ground + 0.006 + lift, z)
        K.rotation.y = yaw
      }
      if (is('foot', 'exit', 'approach')) {
        K.updateMatrixWorld(true)
        const p = V()
        let floor = Infinity
        K.traverse((o) => {
          if (!o.isSkinnedMesh || !/18.*Oxford/.test(o.name + ' ' + o.parent.name)) return
          o.skeleton.update()
          for (let j = 0; j < o.geometry.attributes.position.count; j++) {
            o.getVertexPosition(j, p).applyMatrix4(o.matrixWorld)
            floor = Math.min(floor, p.y - q.terrain.height(p.z))
          }
        })
        if (!Number.isFinite(floor)) throw Error('No shoes')
        K.position.y += 0.003 - floor
      }
      shade.position.set(x, ground + 0.009, z)
      const slope = (at) => (chasing ? Math.atan((level(at - 0.1) - level(at + 0.1)) / 0.2) : 0.07486)
      shade.rotation.x = -PI / 2 + slope(z)
      for (const [name, obj] of feet) {
        const pos = bone(name).getWorldPosition(V())
        obj.position.set(pos.x, level(pos.z) + 0.014, pos.z)
        obj.rotation.x = -PI / 2 + slope(pos.z)
        obj.material.opacity = chasing ? 0.87 * (1 - S(0.1, 0.42, pos.y - level(pos.z))) : 0.87
      }
    }
    archBrow(shock)
    const vowels = lips('kanamori', t)
    if (is('startle')) vowels.oh += 0.18 * S(0.75, 0.95, u)
    kanFace(face, vowels, chasing || is('turn', 'startle'))
    if (is('tears')) {
      // Blend the lids into the closed pose instead of adding two shapes.
      // Keep the sorrowful eyebrows and mouth at their own weights.
      K.traverse((o) => {
        const keys = o.morphTargetDictionary
        if (keys?.sad != null && (keys.blinkLeft != null || keys.blinkRight != null))
          o.morphTargetInfluences[keys.sad] *= 1 - face.blink
      })
    }
    return { K, M, shadow }
  }
}
