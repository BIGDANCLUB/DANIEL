import * as T from 'three'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion()
const { sin, cos, PI } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
import { phone } from '/dm002/film/props.mjs'
import { contact } from '/highway3d/studio.mjs'
function expressions(actor, minase = false) {
  const parts = []
  actor.traverse((o) => {
    if (o.morphTargetDictionary) parts.push(o)
  })
  return (face, w) => {
    const strength = Object.values(w).reduce((a, b) => a + b, 0)
    for (const o of parts) {
      // Keep Kanamori's startled eyes and brows independent of each vowel.
      const keys = o.morphTargetDictionary
      // In Minase v4 both the jaw and lips include an open "surprised"
      // shape. Overwrite *all* mouth weights every frame, even at rest.
      if (minase && keys.aa != null) {
        for (const [key, i] of Object.entries(keys)) o.morphTargetInfluences[i] = w[key] ?? 0
        continue
      }
      const lids = keys.blinkLeft != null || keys.blinkRight != null
      const weight = keys.aa == null ? (lids ? 1 - face.blink : 1) : 1 - strength
      const brow = keys.notice != null && keys.blinkLeft != null && keys.blinkRight != null
      const pose = brow ? face.brows : keys.aa != null && face.mouth ? face.mouth : face
      for (const [key, i] of Object.entries(keys)) {
        if (['seatDrape', 'wheelGrip', 'spoonHold'].includes(key)) continue
        o.morphTargetInfluences[i] =
          w[key] ?? (key.startsWith('blink') ? face.blink : (pose[key] || 0) * weight)
      }
    }
  }
}
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
export async function cast(q, mouth, shot) {
  const { kanamori, minase, cop, verge } = q.people
  const K = kanamori.actor,
    M = minase.actor,
    P = cop.root
  const asset = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync('/cpp_avatar/staff/out/staff_v2.vrm')
  const D = asset.scene
  D.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true
      o.frustumCulled = false
      for (const m of [o.material].flat()) m.toneMapped = false
    }
  })
  const joint = (k) => asset.userData.vrm.humanoid.getNormalizedBoneNode(k)
  for (const side of ['left', 'right']) {
    joint(side + 'UpperArm').rotation.z = side === 'left' ? -1.39 : 1.39
    joint(side + 'LowerArm').rotation.x = -0.17
  }
  asset.userData.vrm.update(0)
  const [ks, ps] = verge.children.filter((o) => o.isMesh)
  const ds = contact(verge, 7.81, 43.88, 0.79, 0.64, 0.014)
  verge.position.z = 7
  q.triangle.position.z += 7
  verge.add(D)
  D.position.set(7.81, 0.006, 43.88)
  D.rotation.y = Math.PI - 0.28
  const bone = (k) => K.getObjectByName(k)
  const kanFace = expressions(K),
    minFace = expressions(M, true)
  const cell = phone()
  K.add(cell)
  const lips = (who, t) => {
    let w = { aa: 0, ih: 0, ou: 0, ee: 0, oh: 0 }
    const tick = Math.floor(t * 100 + 1e-6)
    const current = mouth[tick]
    if (current?.[0] !== who || !current[2]) return w
    for (let i = -4; i <= 4; i++) {
      const m = mouth[tick + i]
      if (m?.[0] === who && keys[m[1]]) w[keys[m[1]]] += (m[2] * (5 - Math.abs(i))) / 25
    }
    return w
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
  function pose({ s, n, name, t, u, v }) {
    const outside = s.roadside
    verge.visible = outside && n >= 13
    ps.visible = P.visible = n >= 18 && n <= 22
    ds.visible = D.visible = n >= 13 && n <= 17
    cell.visible = n === 14
    if (P.visible)
      cop.player.seek('Talk', n === 19 || n === 21 ? 2.27 * v : 0.16 + 0.45 * v, {
        ...lips('police', t),
        firm: n === 19 ? 0.78 : 0.48,
      })
    const beat = 0.024 * sin(10 * t) + 0.018 * sin(5 * t)
    const turn =
      n === 2
        ? S(0.08, 0.34, v) * 0.52 + 0.54 * S(0.46, 0.66, v) - 1.06 * S(0.69, 0.93, v)
        : n === 16
          ? 1 - S(0.04, 0.28, v)
          : 0
    const fear = n === 5 ? 1 - S(0.47, 0.98, v) * 0.3 : 0
    M.getObjectByName('head').rotation.set(beat + 0.06 * turn - 0.1 * fear, -1.0 * turn, 0.036 + 0.045 * fear)
    const m = lips('minase', t)
    for (const k in m) m[k] *= n === 5 ? 0.96 : 0.72
    minFace(
      {
        brows: { notice: 0.71 * turn + 0.65 * fear, sad: n === 2 ? 0.62 : 0.16, happy: n === 17 ? 0.63 : 0 },
        sad: n === 2 ? 0.2 : 0,
        happy: n === 17 ? 0.52 : 0,
        lookRight: Math.min(1, turn * 1.6),
        surprised: 0.28 * turn + 0.92 * fear,
        blink: blink(t, shot.return.start + 0.25, shot.surprise.start + 0.47, shot.drive.start + 0.29),
      },
      m,
    )
    const head = bone('head'),
      spine = bone('spine')
    let w = lips('kanamori', t)
    const effort = Object.values(w).reduce((a, b) => a + b, 0)
    const face = { blink: blink(v, 0.61), mouth: { relaxed: 1 } }
    if (!outside) {
      const gaze =
        n === 6
          ? 0.73 + 0.34 * S(0.03, 0.35, v)
          : n === 7 || n === 8
            ? 1
            : n === 9
              ? 1 - S(0, 0.33, v)
              : n >= 4 && n <= 5
                ? 0.35
                : 0
      const shock = n === 9 ? Math.exp(-4.1 * u) * sin(14 * u) : 0
      kanamori.seat.children[1].rotation.x = 0.185 * shock
      head.rotation.set(0.06 + beat + 0.49 * shock - 0.093 * effort, 0.98 * gaze, -0.074 + 0.04 * sin(8 * t))
      spine.rotation.x += 0.16 * shock
      face.angry = n < 9 ? 0.52 : 0
      face.lookLeft = 0.72 * gaze
      face.happy = n === 6 ? 0.4 : 0
      face.blink = n === 9 ? blink(u, 0.23) : blink(v, 0.33)
      if (n >= 9) {
        face.surprised = 0.98
        face.mouth = { sad: 1 }
        w.aa += Math.min(1 - effort, effort * 0.43)
      }
    } else {
      const despair = n === 15 ? S(0.44, 0.97, v) : n === 22 ? S(0.08, 0.96, v) : 0
      const avert = n === 20 ? S(0.22, 0.62, v) : 0
      const shake = sin(22 * t) * effort
      face.sad = n === 14 ? 0.65 : 1
      face.surprised = n === 14 ? 0.35 : n === 15 ? 0.6 * (1 - despair) : 0
      face.blink = n === 22 ? S(0.8, 0.89, v) : n === 15 ? blink(v, 0.52, 0.84) : blink(v, 0.57)
      face.lookLeft = avert
      face.mouth = { sad: 1 }
      for (const k in w) w[k] *= n === 14 ? 0.85 : 0.67
      spine.rotation.x = 0.046 + 0.26 * despair + 0.02 * shake
      head.rotation.set(
        0.12 + beat + 0.33 * despair + 0.055 * shake + 0.09 * avert,
        -0.04 + 0.68 * avert + 0.046 * sin(6 * t),
        -0.074 - 0.094 * despair + 0.061 * shake,
      )
      for (const side of ['left', 'right'])
        bone(side + 'Shoulder').rotation.z += (side === 'left' ? -1 : 1) * 0.16 * despair
      if (cell.visible) {
        K.rotation.y = 0
        K.position.set(0, 0, 0)
        call()
        K.position.set(8.23, 0.007, 42.19)
        K.rotation.y = -0.34
      }
    }
    kanFace(face, w)
  }
  return { pose, K, M, P, D }
}
