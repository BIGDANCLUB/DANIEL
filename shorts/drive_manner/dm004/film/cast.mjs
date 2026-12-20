import * as T from 'three'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion()
const { sin } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
import { phone } from '/dm002/film/props.mjs'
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
        for (const [key, i] of Object.entries(keys))
          o.morphTargetInfluences[i] = w[key] ?? (face.mouth[key] || 0) * (1 - strength)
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
export function cast(q, mouth, shot) {
  const { kanamori, minase, cop, verge } = q.people
  const K = kanamori.actor,
    M = minase.actor,
    P = cop.root
  const { actor: driver, outside: D, seat, player } = q.kowamote
  const [, ps] = verge.children.filter((o) => o.isMesh)
  verge.position.z = 7
  q.triangle.position.z += 7
  const bone = (k) => K.getObjectByName(k)
  const kanFace = expressions(K),
    minFace = expressions(M, true)
  // Cool the face only, leaving the glasses, hair and daylight unchanged.
  const pallor = { value: 0 }
  const skin = new Set()
  K.traverse((o) => {
    for (const m of [o.material].flat()) {
      if (!m?.name.includes('skin and goatee') || m.isOutline || skin.has(m)) continue
      skin.add(m)
      m.uniforms.pallor = pallor
      const output = 'gl_FragColor = vec4( col, diffuseColor.a );'
      const ix = m.fragmentShader.lastIndexOf(output)
      if (ix < 0) throw Error('Missing face colour output')
      m.fragmentShader =
        'uniform float pallor;\n' +
        m.fragmentShader.slice(0, ix) +
        `
        float flesh = smoothstep(0.1,0.48,col.r);
        vec3 cold = vec3(0.29,0.58,0.85)*dot(col,vec3(.5,.4,.1)) + vec3(.02,.05,.12);
        float fade = smoothstep(0.43,0.91,vUv.y);
        col = mix(col, cold, pallor*flesh*(1.0-0.81*fade));
        ` +
        m.fragmentShader.slice(ix)
      m.needsUpdate = true
    }
  })
  if (!skin.size) throw Error('Missing Kanamori skin')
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
    pallor.value = name === 'pale' ? 0.78 * S(0.02, 0.32, u) : 0
    const exit = name === 'exit'
    verge.visible = outside && n >= 13 && !exit
    ps.visible = P.visible = n >= 19 && n <= 22
    // The stage uses its own 24-second transition. Here the same VRM
    // moves from the seat to the verge on the cut after ExitCar.
    D.visible = verge.visible && n <= 17
    seat.visible = !outside || exit
    seat.children[0].visible = !exit
    let door = 0
    if (exit) door = player.seek('ExitCar', 0.12 + 4.33 * u)
    if (D.visible) {
      D.add(driver)
      if (name === 'safe' || name === 'stare') player.seek('FoldArms', t - shot.safe.start)
      else if (name === 'question') player.seek('LowerGlasses', 0.24 + 2.46 * u, lips('kowamote', t))
      else if (n === 13) player.seek('LowerGlasses', name === 'flinch' ? 0 : 2.7)
      else player.seek('LookDown', 1.1 + v)
    }
    q.drives.sedan.door(door)
    cell.visible = n === 14
    if (P.visible)
      cop.player.seek('Talk', n === 19 || n === 21 ? 2.27 * v : 0.16 + 0.45 * v, {
        ...lips('police', t),
        firm: n === 19 ? 0.78 : 0.48,
      })
    const beat = 0.024 * sin(10 * t) + 0.018 * sin(5 * t)
    const turn =
      n === 2
        ? S(0.08, 0.34, v) * 0.54 + 0.56 * S(0.46, 0.66, v) - 1.1 * S(0.69, 0.93, v)
        : n === 16
          ? 0.51 * (1 - S(0, 0.17, v))
          : 0
    const fear = n === 5 ? S(0, 0.09, v) * (1 - 0.28 * S(0.52, 0.88, v)) : 0
    // Keep the original head tilt and nod at the same point in each line.
    const mt = n === 16 || n === 17 ? t - (shot.recheck.start - 39.33) : t
    const nod = 0.024 * sin(10 * mt) + 0.018 * sin(5 * mt)
    M.getObjectByName('head').rotation.set(
      nod + 0.095 * turn - 0.068 * fear,
      -turn,
      0.035 + 0.05 * fear + 0.052 * sin(5 * mt),
    )
    const m = lips('minase', t)
    for (const k in m) m[k] *= n === 5 ? 0.96 : n === 16 ? 0.57 : 0.72
    minFace(
      {
        brows: {
          notice: 0.12 * turn,
          surprised: 0.98 * fear,
          sad: n === 2 ? 0.84 : 0.08,
          delight: n === 16 ? 1 : n === 17 ? 0.48 : 0,
        },
        mouth:
          n === 16
            ? { delight: 1 }
            : n === 17
              ? { delight: 0.76 }
              : n === 2
                ? { notice: 0.32 }
                : { relaxed: 0.5 },
        sad: n === 2 ? 0.29 : 0,
        delight: n === 16 ? 0.68 : n === 17 ? 0.42 : 0,
        lookDown: n === 2 ? 0.48 * turn : 0,
        lookRight: Math.min(1, turn * 1.6),
        surprised: 0.28 * turn + 0.92 * fear,
        blink: blink(t, shot.check.start + 1.24, shot.surprise.start + 1.16, shot.pass.start + 0.87),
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
      if (n === 13) {
        const scare = S(shot.stare.start + 0.45, shot.flinch.start, t)
        const snap = S(shot.attention.start, shot.attention.start + 0.24, t)
        const tremble = scare * (1 - 0.62 * snap) * sin(39 * t)
        face.surprised = 0.48 + 0.49 * scare
        face.sad = 1 - face.surprised
        face.lookUp = 0.55
        face.blink = blink(t, shot.flinch.start + 0.62, shot.attention.start + 0.17)
        spine.rotation.x = 0.04 - 0.12 * scare + 0.08 * snap
        spine.rotation.z = 0.015 * tremble
        head.rotation.set(-0.12 + beat - 0.08 * scare + 0.07 * snap, 0.012, 0.032 * tremble)
        for (const side of ['left', 'right']) {
          const sign = side === 'left' ? 1 : -1
          bone(side + 'Shoulder').rotation.z += sign * (0.16 * (scare - snap) + 0.032 * tremble * (1 - snap))
          bone(side + 'UpperArm').rotation.z -= sign * 0.115 * snap
          // Snap the heels inward together while keeping the soles level.
          bone(side + 'UpperLeg').rotation.z -= sign * 0.081 * snap
          bone(side + 'Foot').rotation.z += sign * 0.081 * snap
          bone(side + 'LowerArm').rotation.z -= sign * 0.05 * snap
          bone(side + 'Hand').rotation.z += sign * 0.085 * snap
        }
      }
      if (name === 'pale') {
        const fright = S(0.02, 0.29, u)
        const shake = fright * (sin(41 * t) + 0.28 * sin(61 * t))
        face.blink = blink(u, 0.065, 0.73)
        face.surprised = 0.42 + 0.57 * fright
        face.sad = 1 - face.surprised
        face.lookRight = 0.24
        spine.rotation.set(0.14 - 0.19 * fright, 0, 0.022 * shake)
        head.rotation.set(0.16 - 0.09 * fright + 0.034 * shake, 0.075, -0.04 + 0.029 * shake)
        for (const side of ['left', 'right'])
          bone(side + 'Shoulder').rotation.z += (side === 'left' ? 1 : -1) * (0.14 * fright + 0.055 * shake)
      }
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
  return { pose, K, M, P, D, pallor }
}
