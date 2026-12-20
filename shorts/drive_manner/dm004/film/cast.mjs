import * as T from 'three'
const V = (...p) => new T.Vector3(...p),
  Q = () => new T.Quaternion()
const { sin } = Math,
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
// The sedan's driver.glb ends at the waist and has both hands on a wheel.
// Keep his head, neck and shirt colour. Give him a standing, arms-down pose.
function roadsideDriver(sedan) {
  const driver = new T.Group()
  driver.name = 'RoadsideDriver'
  const materials = {}
  const seated = sedan.getObjectByName('BackgroundDriver')
  seated.traverse((part) => {
    if (!part.isMesh) return
    const key = part.material.name
    materials[key] = part.material
    if (key !== 'Skin' && key !== 'Hair') return
    const geo = part.geometry.clone()
    // Forearms and hands are separate islands below the base of the neck.
    const y = geo.attributes.position
    geo.setIndex(Array.from(geo.index.array).filter((i) => y.getY(i) > 0.94))
    geo.translate(0, 0.394, -0.076)
    driver.add(new T.Mesh(geo, part.material))
  })
  const Shirt = new T.MeshStandardMaterial({ color: materials.Shirt.color, roughness: 0.93 })
  const Skin = new T.MeshStandardMaterial({ color: materials.Skin.color, roughness: 0.88 })
  const jeans = new T.MeshStandardMaterial({ color: 0x313646, roughness: 0.92 })
  const shoe = new T.MeshStandardMaterial({ color: 0x29242b, roughness: 0.72 })
  const collar = new T.MeshStandardMaterial({ color: 0x33495f, roughness: 0.91 })
  // Elliptical cross-sections, from the feet up. Bend the elbows and knees
  // gently without leaving seams at the joints.
  function form(mat, rings) {
    const pos = [],
      idx = [],
      sides = 16
    for (const [j, [y, w, d, x = 0, z = 0]] of rings.entries()) {
      for (let i = 0; i < sides; i++) {
        const a = (2 * Math.PI * i) / sides
        pos.push(x + w * Math.cos(a), y, z + d * sin(a))
        if (!j) continue
        const p = (j - 1) * sides + i,
          q = (j - 1) * sides + ((i + 1) % sides)
        idx.push(p, p + sides, q, q, p + sides, q + sides)
      }
    }
    const end = (rings.length - 1) * sides
    for (let i = 1; i < sides - 1; i++) idx.push(0, i, i + 1, end, end + i + 1, end + i)
    const geo = new T.BufferGeometry()
    geo.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
    geo.setIndex(idx)
    geo.computeVertexNormals()
    const mesh = new T.Mesh(geo, mat)
    driver.add(mesh)
  }
  function oval(mat, x, y, z, w, h, d, lean = 0) {
    const mesh = new T.Mesh(new T.SphereGeometry(1, 16, 12), mat)
    mesh.position.set(x, y, z)
    mesh.scale.set(w, h, d)
    mesh.rotation.z = lean
    driver.add(mesh)
  }
  form(jeans, [
    [0.793, 0.14, 0.088],
    [0.842, 0.174, 0.117],
    [0.935, 0.169, 0.109],
  ])
  form(Shirt, [
    [0.881, 0.18, 0.123],
    [0.898, 0.182, 0.126],
    [0.926, 0.176, 0.123],
    [0.953, 0.183, 0.127],
    [1.05, 0.17, 0.124],
    [1.212, 0.194, 0.139],
    [1.29, 0.206, 0.135],
    [1.349, 0.201, 0.11],
    [1.405, 0.084, 0.089],
  ])
  form(collar, [
    [1.372, 0.097, 0.101],
    [1.422, 0.078, 0.083],
  ])
  for (const y of [1.265, 1.314, 1.36])
    oval(collar, 0, y, y < 1.3 ? 0.138 : y < 1.35 ? 0.123 : 0.106, 0.008, 0.008, 0.005)
  for (const s of [-1, 1]) {
    const z = 0.055 * s
    const limb = (mat, rings) =>
      form(
        mat,
        rings.map(([y, w, d, x, dz]) => [y, w, d, x * s, dz]),
      )
    limb(Shirt, [
      [1.098, 0.069, 0.08, 0.226, 0],
      [1.115, 0.071, 0.082, 0.224, 0],
      [1.13, 0.069, 0.081, 0.222, 0],
      [1.278, 0.078, 0.088, 0.194, 0],
      [1.33, 0.058, 0.074, 0.189, 0],
      [1.36, 0.032, 0.048, 0.177, 0],
    ])
    limb(Skin, [
      [0.764, 0.03, 0.038, 0.218, 0.093],
      [0.815, 0.034, 0.043, 0.229, 0.076],
      [0.95, 0.051, 0.056, 0.244, 0.023],
      [1.008, 0.046, 0.05, 0.239, 0],
      [1.15, 0.056, 0.059, 0.221, 0],
    ])
    if (s === 1)
      limb(shoe, [
        [0.807, 0.039, 0.05, 0.228, 0.075],
        [0.839, 0.043, 0.052, 0.232, 0.067],
      ])
    oval(Skin, 0.216 * s, 0.733, 0.103, 0.033, 0.078, 0.048, -s * 0.12)
    oval(Skin, 0.206 * s, 0.735, 0.147, 0.015, 0.039, 0.017)
    limb(jeans, [
      [0.083, 0.075, 0.081, 0.123, z],
      [0.134, 0.081, 0.085, 0.123, z],
      [0.16, 0.075, 0.079, 0.122, z],
      [0.357, 0.078, 0.089, 0.119, z * 0.76],
      [0.477, 0.074, 0.081, 0.113, z * 0.57 + 0.029],
      [0.538, 0.075, 0.092, 0.111, z * 0.56 + 0.026],
      [0.79, 0.093, 0.108, 0.09, 0],
      [0.891, 0.088, 0.112, 0.086, 0],
    ])
    limb(shoe, [
      [0.001, 0.08, 0.149, 0.128, z + 0.057],
      [0.053, 0.082, 0.152, 0.128, z + 0.057],
      [0.082, 0.076, 0.132, 0.126, z + 0.043],
      [0.127, 0.065, 0.083, 0.123, z],
    ])
  }
  driver.traverse((o) => {
    if (o.isMesh) o.castShadow = o.receiveShadow = true
  })
  return driver
}

export function cast(q, mouth, shot) {
  const { kanamori, minase, cop, verge } = q.people
  const K = kanamori.actor,
    M = minase.actor,
    P = cop.root
  const D = roadsideDriver(q.sedan)
  const [, ps] = verge.children.filter((o) => o.isMesh)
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
  function pose({ s, n, t, u, v }) {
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
        ? S(0.08, 0.34, v) * 0.54 + 0.56 * S(0.46, 0.66, v) - 1.1 * S(0.69, 0.93, v)
        : n === 16
          ? 0.51 * (1 - S(0, 0.17, v))
          : 0
    const fear = n === 5 ? S(0, 0.09, v) * (1 - 0.28 * S(0.52, 0.88, v)) : 0
    M.getObjectByName('head').rotation.set(
      beat + 0.095 * turn - 0.068 * fear,
      -turn,
      0.035 + 0.05 * fear + 0.052 * sin(5 * t),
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
