// Generate the same motion for glTF AnimationMixer and the VRM expression manager.
// Distances in metres, time in seconds, Y up, the actor initially looks along +Z.
import { Vector3, Quaternion, Matrix4, Euler } from '../staff/.cache/node_modules/three/build/three.module.js'
import { readFileSync } from 'node:fs'
const vec = (...v) => new Vector3(...v),
  q = () => new Quaternion()
const euler = (x = 0, y = 0, z = 0) => q().setFromEuler(new Euler(x, y, z, 'YXZ'))
const X = vec(1, 0, 0),
  Y = vec(0, 1, 0),
  Z = vec(0, 0, 1)
const side = (s) => (s > 0 ? 'left' : 'right')
const ease = (x, a, b) => {
  const f = Math.max(0, Math.min(1, (x - a) / (b - a)))
  return f * f * (3 - 2 * f)
}
const poses = JSON.parse(readFileSync('../kanamori/out/poses.json')).poses
const durations = { Drive: 1.5, ExitCar: 4.6, LookDown: 2.2, FoldArms: 2.4, LowerGlasses: 2.7 }
const fps = 30
function basis(x, y) {
  x = x.clone().normalize()
  const z = x.clone().cross(y).normalize()
  return q().setFromRotationMatrix(new Matrix4().makeBasis(x, z.clone().cross(x), z))
}
function hand(s, forward, thumb) {
  const x = forward.clone().multiplyScalar(s)
  return basis(x, thumb.clone().cross(x))
}
function between(keys, t) {
  let j = 1
  while (j < keys.length - 1 && t > keys[j][0]) j++
  const a = keys[j - 1],
    b = keys[j],
    f = ease(t, a[0], b[0])
  return a.slice(1).map((v, i) => v + (b[i + 1] - v) * f)
}
const sample = (p, t) => vec(...between(p, t))
// Analytic two-link solve. The pole selects a knee or elbow half-plane.
function bend(a, b, start, end, pole) {
  const v = end.clone().sub(start)
  const d = Math.max(Math.abs(a - b) + 0.00001, Math.min(a + b - 0.00001, v.length()))
  const along = (a * a - b * b + d * d) / (2 * d)
  const dir = v.normalize(),
    axis = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize()
  const upper = dir
    .clone()
    .multiplyScalar(along)
    .addScaledVector(axis, Math.sqrt(Math.max(0, a * a - along * along)))
  const lower = dir.multiplyScalar(d).sub(upper)
  return [upper, lower]
}
export function performance(doc, seat) {
  const bones = doc.skins[0].joints.map((i) => doc.nodes[i])
  const offset = {},
    parent = {}
  for (const b of bones) {
    offset[b.name] = vec(...b.translation)
    for (const ch of b.children || []) parent[bones[ch].name] = b.name
  }
  const hip = vec(...seat.driver_hip),
    wheel = vec(...seat.steering_center)
  const rest = offset.hips
  function frame(name, t) {
    const rotation = {},
      expression = {}
    let position = rest.clone(),
      door = 0
    for (const b of bones) rotation[b.name] = q().fromArray(poses.stand.bones[b.name].rotation)
    const orient = (b) => (parent[b] ? orient(parent[b]).multiply(rotation[b]) : rotation[b].clone())
    const locate = (b) =>
      parent[b]
        ? locate(parent[b]).add(offset[b].clone().applyQuaternion(orient(parent[b])))
        : position.clone()
    const absolute = (b, world) => (rotation[b] = orient(parent[b]).invert().multiply(world))
    function reach(s, wrist, pole, palm) {
      const k = side(s),
        a = k + 'UpperArm',
        b = k + 'LowerArm',
        h = k + 'Hand'
      const [u, v] = bend(offset[b].length(), offset[h].length(), locate(a), wrist, pole)
      const normal = u.clone().cross(v).normalize().multiplyScalar(-s)
      absolute(a, basis(u.multiplyScalar(s), normal))
      absolute(b, basis(v.multiplyScalar(s), normal))
      absolute(h, palm)
    }
    function leg(s, target, pole, yaw, tip = 0) {
      const k = side(s),
        a = k + 'UpperLeg',
        b = k + 'LowerLeg',
        h = k + 'Foot'
      const [u, v] = bend(offset[b].length(), offset[h].length(), locate(a), target, pole)
      // Keep creases facing forward, accounting for the static splay of the feet.
      const yawQ = euler(0, yaw)
      for (const [bone, link, d] of [
        [a, b, u],
        [b, h, v],
      ]) {
        const restDir = offset[link].clone().normalize().applyQuaternion(yawQ)
        absolute(bone, q().setFromUnitVectors(restDir, d.normalize()).multiply(yawQ))
      }
      absolute(h, euler(tip, yaw - s * 0.31))
    }
    function relax(s, k) {
      for (const [digit, i] of ['Index', 'Middle', 'Ring', 'Little'].map((a, i) => [a, i])) {
        for (const [part, bend] of [
          ['Proximal', 0.72],
          ['Intermediate', 1.26],
          ['Distal', 0.67],
        ]) {
          rotation[side(s) + digit + part] = euler(0, 0, -s * bend * k * (0.86 + 0.08 * i))
        }
      }
    }
    const armKeys = (s) =>
      Object.keys(rotation).filter((b) => b.startsWith(side(s)) && !/(Leg|Foot|Toes)/.test(b))
    function blendArm(s, f, fn) {
      const before = Object.fromEntries(armKeys(s).map((k) => [k, rotation[k].clone()]))
      fn()
      for (const [k, o] of Object.entries(before)) rotation[k] = o.slerp(rotation[k], f)
    }
    for (const s of [-1, 1]) {
      rotation[side(s) + 'UpperArm'] = euler(-0.05, -s * 0.048, -s * 1.313)
      rotation[side(s) + 'LowerArm'] = euler(0, -s * 0.079, -s * 0.142)
      relax(s, 0.33)
    }
    if (name === 'Drive' || name === 'ExitCar') {
      const exit = name === 'ExitCar',
        clock = exit ? t : 0
      const turn = ease(clock, 0.63, 2.24),
        up = ease(clock, 2.72, 3.76),
        stand = ease(clock, 3.26, 4.14)
      const pivot = ease(clock, 1.67, 3.04)
      const yAngle = -1.51 * turn + 0.21 * stand
      position = sample(
        [
          [0, ...hip.toArray()],
          [0.78, ...hip.toArray()],
          [1.56, -0.563, 0.465, 0.064],
          [2.09, -0.774, 0.526, 0.044],
          [2.72, -1.039, 0.581, 0.055],
          [3.37, -1.337, 0.837, 0.065],
          [3.84, -1.471, 1.006, 0.064],
          [4.6, -1.47, 1.006, 0.064],
        ],
        clock,
      )
      door = 1.22 * ease(clock, 0.21, 1.31)
      const lean = ease(clock, 0.45, 1.54) * (1 - stand)
      rotation.hips = euler(0, yAngle)
      rotation.spine = euler(-0.157 * (1 - turn) + 0.345 * lean)
      rotation.chest = euler(-0.071 * (1 - turn) + 0.257 * lean, -0.11 * lean, 0.07 * lean)
      rotation.neck = euler(0.129 * (1 - turn) + 0.16 * lean, -0.29 * ease(clock, 0.21, 0.87) * (1 - pivot))
      rotation.head = euler(0.085 * (1 - turn) + 0.066 * lean, -0.34 * ease(clock, 0.07, 0.69) * (1 - turn))
      const fw = Z.clone().applyQuaternion(rotation.hips),
        across = X.clone().applyQuaternion(rotation.hips)
      for (const s of [-1, 1]) {
        const ankle = vec(hip.x + s * 0.147, 0.317, 0.811)
        const target =
          s < 0
            ? sample(
                [
                  [0, ...ankle.toArray()],
                  [0.64, ...ankle.toArray()],
                  [1.16, -0.889, 0.457, 0.402],
                  [1.68, -1.224, 0.354, -0.042],
                  [2.02, -1.406, 0.11, -0.121],
                  [3.07, -1.406, 0.11, -0.121],
                  [3.56, -1.511, 0.11, -0.117],
                ],
                clock,
              )
            : sample(
                [
                  [0, ...ankle.toArray()],
                  [1.39, ...ankle.toArray()],
                  [1.85, -0.624, 0.414, 0.66],
                  [2.29, -0.984, 0.414, 0.412],
                  [2.75, -1.44, 0.111, 0.251],
                  [3.51, -1.43, 0.11, 0.246],
                ],
                clock,
              )
        const swing = s < 0 ? ease(clock, 0.61, 1.68) : ease(clock, 1.42, 2.69)
        const yaw = -1.49 * swing
        const pole = Z.clone().applyQuaternion(euler(0, yaw + s * 0.139 * (1 - up)))
        leg(s, target, pole, yaw, -0.16 * (1 - swing))
        blendArm(s, 1 - stand, () => {
          for (const b of armKeys(s)) rotation[b] = q().fromArray(poses.drive.bones[b].rotation)
          const hold = orient(side(s) + 'Hand')
          const grip = wheel.clone().add(vec(s * (seat.steering_radius + 0.023), -0.034, -0.077))
          reach(s, grip, vec(s * 0.29, -1, -0.16), hold)
          const release = s < 0 ? ease(clock, 0, 0.53) : ease(clock, 0.81, 1.49)
          blendArm(s, release, () => {
            const brace = ease(clock, 1.08, 1.78) * (1 - ease(clock, 2.44, 3.49))
            const handAt = position
              .clone()
              .addScaledVector(fw, 0.322 + 0.068 * brace)
              .addScaledVector(across, s * (0.244 + 0.078 * brace))
              .addScaledVector(Y, 0.181 + 0.077 * brace)
            if (s < 0) {
              const handle = vec(-0.752, 0.68, 0.241)
                .sub(vec(-0.909, 0.246, 0.906))
                .applyQuaternion(euler(0, door))
                .add(vec(-0.909, 0.246, 0.906))
              handAt.lerp(handle, 1 - ease(clock, 0.94, 1.78))
            }
            reach(
              s,
              handAt,
              across
                .clone()
                .multiplyScalar(s * 0.75)
                .addScaledVector(Y, -0.75),
              hand(
                s,
                fw.clone().addScaledVector(Y, -0.68 - 0.75 * ease(clock, 2.5, 3.34)),
                across.clone().multiplyScalar(-s),
              ),
            )
            relax(s, 0.45)
          })
        })
      }
    } else {
      const lower = name === 'LowerGlasses'
      const f = lower ? 1 : ease(t, 0.13, 1.34)
      rotation.neck = euler(0.073 * f, -0.046 * f)
      rotation.head = euler((lower ? 0.064 + 0.056 * ease(t, 0.28, 1.36) : 0.064) * f, 0.047 * f, -0.018 * f)
      rotation.chest = euler(0.022 * f)
      expression.lookDown = 0.44 * f
      expression.angry = 0.89 * f
      if (name === 'FoldArms') {
        for (const s of [-1, 1]) {
          const g = s > 0 ? ease(t, 0.12, 1.16) : ease(t, 0.32, 1.57)
          const arc = Math.sin(Math.PI * g)
          blendArm(s, g, () => {
            rotation[side(s) + 'Shoulder'] = euler(0, -s * 0.382, 0)
            const wrist = vec(-s * (0.086 - 0.129 * arc), s < 0 ? 1.469 : 1.31, 0.296 + 0.185 * arc)
            reach(s, wrist, vec(s * 0.67, -0.85, 0.4), hand(s, vec(-s, 0.147, -0.21), Y))
            relax(s, 0.27)
          })
        }
      }
      if (lower) {
        const raise = ease(t, 0.096, 0.924),
          down = ease(t, 0.958, 1.49)
        expression.lowerGlasses = down
        const move = raise * (1 - ease(t, 1.93, 2.69))
        blendArm(-1, move, () => {
          const arc = Math.sin(move * Math.PI)
          const palm = hand(-1, vec(0.37, 0.66, -0.655), vec(-0.21, 0.93, 0.33))
          const temple = vec(-0.076, 0.083 - 0.0389 * down, 0.104 + 0.021 * down)
            .applyQuaternion(orient('head'))
            .add(locate('head'))
          const tip = vec(-0.1859, -0.0018, 0.0372)
          const wrist = temple.sub(tip.applyQuaternion(palm)).add(vec(-0.063 * arc, 0, 0.016 + 0.154 * arc))
          reach(-1, wrist, vec(-0.66, -1, 0.43), palm)
          relax(-1, 0.951)
          for (const k of ['Proximal', 'Intermediate', 'Distal']) rotation['rightIndex' + k] = q()
          rotation.rightThumbMetacarpal = euler(0.3, -0.39, 0.34)
        })
      }
    }
    return {
      ...Object.fromEntries(Object.entries(rotation).map(([b, r]) => [b, r.toArray()])),
      '@hips': position.toArray(),
      '@door': [door],
      ...Object.fromEntries(Object.entries(expression).map(([k, v]) => ['$' + k, [v]])),
    }
  }
  const takes = {}
  for (const [key, duration] of Object.entries(durations)) {
    const frames = Math.round(fps * duration)
    const samples = Array.from({ length: frames + 1 }, (_, i) => frame(key, i / fps))
    // Damp short IK turns near full extension without changing held poses.
    if (key === 'ExitCar') {
      for (const b of bones) {
        const track = samples.map((row) => q().fromArray(row[b.name]))
        for (let i = 0; i <= frames; i++) {
          const sum = [0, 0, 0, 0]
          for (let j = -5; j <= 5; j++) {
            const v = track[Math.max(0, Math.min(frames, i + j))]
            const w = Math.exp((-j * j) / 7.2) * (v.dot(track[i]) < 0 ? -1 : 1)
            v.toArray().forEach((n, k) => (sum[k] += w * n))
          }
          samples[i][b.name] = q().fromArray(sum).normalize().toArray()
        }
      }
    }
    const tracks = []
    for (const [name, start] of Object.entries(samples[0])) {
      const data = []
      let same = true
      for (const row of samples) {
        let values = row[name]
        if (
          values.length === 4 &&
          data.length &&
          q()
            .fromArray(data, data.length - 4)
            .dot(q().fromArray(values)) < 0
        )
          values = values.map((x) => -x)
        if (values.some((x, i) => Math.abs(x - start[i]) > 1e-6)) same = false
        data.push(...values)
      }
      if (same && start.length === 4 && Math.abs(start[3]) > 0.99999999) continue
      if (same && start.length === 1 && start[0] === 0) continue
      tracks.push([name, (same ? start : data).map((n) => +n.toFixed(9))])
    }
    takes[key] = { frames, tracks }
  }
  return { fps, takes }
}
