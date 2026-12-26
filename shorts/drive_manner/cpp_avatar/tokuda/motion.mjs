import { createRequire } from 'node:module'
import { seated } from '../mobs/rig.mjs'
const require = createRequire(import.meta.url)
const lib = require('./dependencies.cjs')
const T = require(lib + '/three')
const { walker } = requireFromSource('../../sa3d/walk.mjs')
function requireFromSource(file) {
  const js = require(lib + '/esbuild').buildSync({
    entryPoints: [file],
    format: 'cjs',
    platform: 'node',
    bundle: true,
    write: false,
    nodePaths: [lib],
  }).outputFiles[0].text
  const mod = { exports: {} }
  new Function('module', 'exports', 'require', js)(mod, mod.exports, require)
  return mod.exports
}
const fps = 30
const V = (...a) => new T.Vector3(...a),
  Q = () => new T.Quaternion()
const rot = (x, y, z) => Q().setFromEuler(new T.Euler(x, y, z, 'YXZ'))
const ease = (t, a, b) => T.MathUtils.smoothstep(t, a, b)
const { sin, cos, PI } = Math
const sides = [-1, 1],
  digits = ['Index', 'Middle', 'Ring', 'Little']
const sideName = (s) => (s === 1 ? 'left' : 'right')
function basis(axis, back) {
  const x = axis.clone().normalize(),
    z = V().crossVectors(x, back).normalize(),
    y = V().crossVectors(z, x)
  return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z))
}
export function performance(doc, spec) {
  const joints = {},
    base = {},
    root = new T.Group()
  doc.nodes.slice(0, 52).forEach((n) => {
    const b = new T.Bone()
    b.name = n.name
    joints[n.name] = b
    b.position.fromArray(n.translation)
    base[n.name] = b.position.clone()
  })
  doc.nodes
    .slice(0, 52)
    .forEach((n) => n.children?.forEach((i) => joints[n.name].add(joints[doc.nodes[i].name])))
  const bone = (k) => joints[k]
  root.add(joints.hips)
  const walk = walker(root, bone, { stride: 0.8 })
  const at = (s, k) => bone(sideName(s) + k)
  function fingers(s, curl, thumb = 0) {
    for (const [i, d] of digits.entries())
      for (const [j, part] of ['Proximal', 'Intermediate', 'Distal'].entries())
        at(s, d + part).rotation.z = -s * curl * ([0.74, 0.95, 0.67][j] + i * 0.041)
    at(s, 'ThumbMetacarpal').rotation.set(0.29 * thumb, 0.41 * s * thumb, -0.57 * s * thumb, 'ZXY')
    at(s, 'ThumbProximal').rotation.set(0.21 * thumb, 0, -0.18 * s * thumb)
    at(s, 'ThumbDistal').rotation.set(0, -0.39 * s * thumb, -0.13 * s * thumb)
  }
  function arm(s, wrist, handQ, curl = 0.22, spread = 0.48) {
    const b = (k) => at(s, k),
      upper = b('UpperArm'),
      lower = b('LowerArm'),
      hand = b('Hand')
    const a = lower.position.length(),
      l = hand.position.length()
    const start = upper.getWorldPosition(V()),
      d = wrist.clone().sub(start)
    const distance = T.MathUtils.clamp(d.length(), Math.abs(a - l) + 0.001, a + l - 0.001)
    d.normalize()
    const pole = V(s * spread, -1, -0.22)
    pole.addScaledVector(d, -d.dot(pole)).normalize()
    const along = (a * a - l * l + distance * distance) / (2 * distance)
    const elbow = start
      .clone()
      .addScaledVector(d, along)
      .addScaledVector(pole, Math.sqrt(a * a - along * along))
    const qa = basis(elbow.clone().sub(start).multiplyScalar(s), V(s, 0.32, 0.08))
    const qb = basis(wrist.clone().sub(elbow).multiplyScalar(s), V(s, 0.08, 0.54))
    upper.quaternion.copy(upper.parent.getWorldQuaternion(Q()).invert()).multiply(qa)
    lower.quaternion.copy(qa.invert()).multiply(qb)
    hand.quaternion.copy(qb.invert()).multiply(handQ)
    fingers(s, curl, curl)
    return elbow
  }
  const takes = {}
  for (const [name, frames] of Object.entries({
    Stand: 90,
    Walk: 60,
    Pay: 90,
    Fan: 90,
    Type: 72,
    TypeSeated: 72,
    Laugh: 78,
    Shock: 72,
    Drive: 90,
  })) {
    const tracks = {}
    for (let i = 0; i <= frames; i++) {
      const t = i / fps,
        phase = (2 * PI * i) / frames
      for (const b of Object.values(joints)) {
        b.quaternion.identity()
        b.position.copy(base[b.name])
      }
      const put = (key, ...vals) => (tracks[key] ??= []).push(...vals.map((x) => +x.toFixed(7)))
      function item(key, pos, q = Q()) {
        put(':' + key, ...pos.toArray())
        put('~' + key, ...q.toArray())
      }
      const pulse = (a, b, c, d) => ease(t, a, b) * (1 - ease(t, c, d))
      const face = { blink: pulse(2.09, 2.18, 2.2, 2.31) }
      const sitting = name === 'Drive' || name === 'TypeSeated'
      if (sitting) {
        face.lap = 1
        const pose = seated(T, bone, 2, { ...spec, floor_y: spec.floor_y - 0.007 })
        for (const s of sides) for (const d of digits) at(s, d + 'Proximal').rotation.z += s * 0.412
        joints.hips.position.fromArray(spec.driver_hip).add(new T.Vector3(...pose.offset))
        joints.head.rotation.y = 0.118 * sin(phase)
        face.lookLeft = Math.max(0, 0.25 * sin(phase))
        face.lookRight = Math.max(0, -0.25 * sin(phase))
      } else {
        for (const s of sides) {
          at(s, 'UpperArm').rotation.z = -s * 1.39
          at(s, 'LowerArm').rotation.set(0, -s * 0.058, -s * 0.088)
          at(s, 'Hand').rotation.z = -s * 0.125
          fingers(s, 0.18)
        }
        joints.chest.rotation.x = 0.014 * sin(phase)
        joints.head.rotation.y = 0.037 * sin(phase)
      }
      if (name === 'Walk') {
        walk.step(t * 0.8)
        joints.hips.position.z += t * 0.8
      }
      if (name === 'Type' || name === 'TypeSeated') {
        const buzz = sin(phase * 14),
          hit = cos(phase * 14)
        const c = joints.hips.position.clone().add(V(0.003 * buzz, 0.306 + 0.006 * hit, 0.279 + 0.004 * buzz))
        const tilt = rot(-0.24, 0.028 * hit, 0.026 * buzz)
        item('Phone', c, tilt)
        joints.spine.rotation.x = -0.113
        joints.chest.rotation.x = -0.046 + 0.012 * hit
        joints.neck.rotation.x = 0.126
        joints.head.rotation.set(0.34 + 0.025 * buzz, 0.011 * hit, 0.02 * buzz)
        face.typeGrip = 1
        face.typing = 0.97
        face.blink = 0
        face.lookDown = 0.37
        for (const s of sides) {
          const wrist = V(0.119 * s, -0.033, -0.011)
            .applyQuaternion(tilt)
            .add(c)
          const q = tilt.clone().multiply(basis(V(-1, 0.13 * s, 0.431 * s), V(0.4 * s, 0, 1)))
          arm(s, wrist, q, 0.148, 0.92)
          for (const d of digits) at(s, d + 'Proximal').rotation.z = -s * 0.337
          at(s, 'ThumbMetacarpal').rotation.set(
            0.31 + 0.055 * s * hit,
            0.11 * s,
            -s * (0.667 + 0.046 * s * buzz),
            'ZXY',
          )
          at(s, 'ThumbProximal').rotation.z = s * (0.27 - 0.12 * hit * s)
          at(s, 'ThumbDistal').rotation.z = 0.27 * s
        }
      }
      if (name === 'Fan') {
        const show = pulse(0.08, 0.87, 2.31, 2.91),
          wag = 0.12 * show * sin(phase * 4)
        joints.head.rotation.set(-0.06 * show, -0.1 * show, 0.148 * show)
        face.smug = show
        face.blink = 0
        const c = V(-0.172 - 0.041 * show, 0.94 + 0.268 * show + 0.009 * sin(phase * 5), 0.328 - 0.054 * show)
        const q = rot(-0.2, -0.24, 0.18 + wag)
        item('Receipts', c, q)
        arm(
          -1,
          V(-0.086, -0.042, -0.007).applyQuaternion(q).add(c),
          q.clone().multiply(basis(V(-1, -0.26, -0.28), V(-0.3, 0, 1))),
          0.32,
          0.96,
        )
        const elbow = arm(1, V(0.29, 0.993, 0.248), basis(V(0.2, 0.54, 1), V(1, 0, -0.33)), 0.75, 0.92)
        item('Bag', elbow.add(V(0.031, -0.016, 0.043)), rot(0, -0.56, 0.057 * sin(phase)))
      }
      if (name === 'Pay') {
        const down = ease(t, 0.12, 0.81),
          extend = pulse(0.94, 1.64, 2.39, 2.95),
          release = ease(t, 0.74, 0.99)
        const c = V(-0.111 - 0.058 * down, 0.987 - 0.111 * down, 0.292 + 0.129 * down)
        item('Gum', c, rot(0, -0.22, 0))
        item('Candy', c.clone().add(V(0.056, 0.005, 0.008)), rot(0, 0.27, 0))
        joints.spine.rotation.x = -0.1 * down
        joints.head.rotation.x = 0.26 * (1 - release) - 0.03 * extend
        face.smug = 0.67 * extend
        const w = c
          .clone()
          .add(
            V(
              -0.023 + 0.09 * extend,
              0.055 + 0.082 * release + 0.081 * extend,
              -0.082 - 0.089 * release + 0.163 * extend,
            ),
          )
        const hand = basis(V(-0.29, 0.32, -1), V(-0.23, 1, 0.21)).slerp(
          basis(V(-0.09, -0.03, -1), V(-0.22, -1, 0)),
          release,
        )
        arm(-1, w, hand, 0.73 - 0.56 * release, 0.62)
        arm(1, V(0.238, 0.91, 0.157), basis(V(0.24, -0.93, 0.38), V(1, 0.19, 0.13)), 1, 0.55)
        item(
          'Bag',
          at(1, 'Hand')
            .getWorldPosition(V())
            .add(V(0.007, -0.072, 0.026)),
          rot(0, -1.31, 0.04 * sin(phase)),
        )
      }
      if (name === 'Laugh') {
        const a = pulse(0.02, 0.42, 2.08, 2.57),
          beat = sin(phase * 6)
        joints.spine.rotation.x = a * (0.14 + 0.023 * beat)
        joints.chest.rotation.x = a * (0.111 + 0.029 * beat)
        joints.head.rotation.x = -a * (0.104 + 0.028 * beat)
        face.laugh = a * (0.91 + 0.09 * beat)
        face.blink = 0
        arm(
          -1,
          V(-0.246, 0.975 + a * (0.281 + 0.026 * beat), 0.249 - 0.095 * a),
          basis(V(0.26, -0.91, -0.28), V(-1, 0, 0.6)),
          1.32,
          1,
        )
        arm(1, V(0.142, 0.93 + 0.055 * a, 0.217), basis(V(-1, 0.11, 0.36), V(0.34, 0, 1)), 0.36, 0.67)
      }
      if (name === 'Shock') {
        const a = ease(t, 0.12, 0.39),
          shake = 0.007 * sin(phase * 9) * a
        joints.spine.rotation.x = 0.11 * a
        joints.head.rotation.set(0.08 * a, shake, 0.013 * a)
        face.pale = a
        face.pale_marks = ease(t, 0.43, 0.68)
        face.blink = 0
        for (const s of sides)
          arm(
            s,
            V(s * (0.225 + shake), 0.96 + 0.134 * a, 0.204 + 0.022 * a),
            basis(V(0.35, s, 0.32 * s), V(0, 0, 1)),
            0.081,
            1.17,
          )
      }
      put('@hips', ...joints.hips.position.toArray())
      for (const b of Object.values(joints)) put(b.name, ...b.quaternion.toArray())
      for (const [key, val] of Object.entries(face)) put('$' + key, val)
    }
    for (const [key, row] of Object.entries(tracks)) {
      const n = row.length / (frames + 1)
      if (row.every((x, i) => row[i % n] === x)) tracks[key] = row.slice(0, n)
    }
    takes[name] = { frames, tracks: Object.entries(tracks) }
  }
  return { fps, takes }
}
