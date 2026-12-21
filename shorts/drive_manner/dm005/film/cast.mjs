import * as T from 'three'
const { sin } = Math,
  S = (a, b, t) => T.MathUtils.smoothstep(t, a, b)
const keys = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }
const blink = (t, ...at) => Math.max(0, ...at.map((x) => 1 - S(0.013, 0.097, Math.abs(x - t))))
export function cast(q, mouth) {
  const K = q.kanamori.actor,
    D = q.kowamote.actor,
    staff = q.extras.staff.root
  const bone = (k) => K.getObjectByName(k)
  const spine = bone('upperChest'),
    rest = spine.rotation.clone()
  const torso = bone('spine'),
    torsoY = torso.position.y
  const mouths = [K, D, staff].map((root) => {
    let n = 0
    const list = []
    root.traverse((o) => {
      if (o.morphTargetDictionary?.aa != null) list.push(o)
      if ([o.material].flat().some((m) => m?.isMToonMaterial && !m.isOutline)) n++
    })
    if (!n || !list.length) throw Error('missing toon or visemes')
    return list
  })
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
  function pose(c, t, u, s) {
    const name = c.name
    const cry = ['tears', 'relief', 'despair'].includes(name)
    const scream = name === 'shock',
      jump = name === 'startle'
    const squeeze = name === 'resolve' ? S(0.12, 0.33, u) : 0
    const shock = scream ? S(0.2, 0.37, u) : jump ? S(0.11, 0.3, u) : 0
    const recoil = shock * (1 - 0.64 * S(0.52, 0.96, u))
    spine.rotation.copy(rest)
    spine.rotation.x -= 0.175 * recoil
    torso.position.y = torsoY + (jump ? 0.036 : 0.008) * recoil
    const fear = s.seconds > 8.2,
      happy = !fear
    const shake = sin(44 * t) * (name === 'resolve' ? 0.038 : shock * 0.021 + (cry ? 0.014 : 0))
    const bow = name === 'bow' ? S(0.13, 0.44, u) - S(0.57, 0.94, u) : 0
    let turn = 0
    if (name === 'glance') turn = -0.47 + 1.96 * S(0.13, 0.7, u)
    if (name === 'plea') turn = -0.49 - 0.66 * S(0.01, 0.31, u) + 0.13 * sin(7 * t)
    if (name === 'recheck') turn = -1.22 + 2.51 * S(0.07, 0.7, u)
    if (name === 'guide') turn = 1.29 - 2.48 * S(0.03, 0.58, u)
    if (name === 'relief') turn = 0.48 - 0.98 * S(0, 0.5, u) + 0.51 * S(0.55, 1, u)
    if (name === 'sweat') turn = 0.38 - 0.61 * S(0.2, 0.56, u)
    const beat = 0.034 * sin(7 * t) + 0.021 * sin(12 * t)
    bone('head').rotation.set(
      0.045 + beat + 0.4 * bow - 0.22 * recoil + 0.18 * squeeze + 0.12 * (cry ? 1 : 0) + shake,
      0.65 * turn + 0.06 * sin(4 * t),
      -0.052 + 0.04 * sin(6 * t) + shake,
    )
    bone('neck').rotation.set(0.19 * bow, 0.35 * turn, 0.006)
    const b = jump
      ? 1 - S(0.04, 0.19, u)
      : name === 'resolve'
        ? squeeze
        : blink(u, ...(name === 'bow' ? [0.32, 0.51] : scream ? [0.14] : [0.71]))
    const eye = {
      surprised: fear ? (cry ? 0.24 : 0.96) : 0,
      sad: fear ? (cry ? 0.95 : 0.15) : 0,
      happy: happy ? 0.81 : 0,
      lookLeft: Math.max(0, turn),
      lookRight: Math.max(0, -turn),
      lookUp: cry ? 0.3 : 0,
    }
    if (scream || jump) {
      eye.surprised = 0.52 + 0.68 * shock
      eye.sad = 0.32
    }
    K.traverse((o) => {
      if (!o.morphTargetDictionary || o.morphTargetDictionary.aa != null) return
      for (const [k, i] of Object.entries(o.morphTargetDictionary))
        o.morphTargetInfluences[i] = k.startsWith('blink')
          ? b
          : k === 'angry' &&
              o.morphTargetDictionary.blinkLeft == null &&
              o.morphTargetDictionary.blinkRight == null
            ? 0.95 * squeeze
            : (eye[k] || 0) * (1 - b)
    })
    pallor.value = scream || jump ? shock * 0.89 : squeeze ? 0.55 : cry ? 0.47 : name === 'sweat' ? 0.48 : 0
    if (name === 'look') {
      const v = q.kowamote.player.vrm
      v.humanoid.getNormalizedBoneNode('head').rotation.y += -0.67 + 1.42 * S(0.07, 0.77, u)
      v.update(0)
    }
    const poses = [lips('kanamori', t), lips('kowamote', t), {}]
    for (const [j, parts] of mouths.entries()) {
      const w = poses[j],
        amp = Object.values(w).reduce((a, b) => a + b, 0)
      if (!j && (scream || jump)) {
        for (const k of Object.values(keys)) w[k] *= 0.12
        w.surprised = 0.88 * amp
      }
      if (!j && fear && !jump && !scream) w.aa += Math.min(1 - amp, 0.38 * amp)
      if (!j) w[fear ? 'sad' : 'relaxed'] = Math.max(0, 1 - Object.values(w).reduce((a, b) => a + b, 0))
      if (j === 2) w.press = 1
      for (const o of parts) {
        for (const [k, i] of Object.entries(o.morphTargetDictionary)) {
          o.morphTargetInfluences[i] = w[k] ?? 0
        }
      }
    }
    return mouths.map((list) =>
      Math.max(
        ...list.flatMap((o) =>
          [...Object.values(keys), 'surprised'].map(
            (k) => o.morphTargetInfluences[o.morphTargetDictionary[k]] ?? 0,
          ),
        ),
      ),
    )
  }
  return pose
}
