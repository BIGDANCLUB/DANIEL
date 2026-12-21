// Generate the same motion for glTF AnimationMixer and the VRM expression manager.
// Distances in metres, time in seconds, Y up, the actor initially looks along +Z.
import lib from './dependencies.cjs'
import { pathToFileURL } from 'node:url'
const { Vector3, Quaternion, Matrix4, Euler } = await import(
  pathToFileURL(lib + '/three/build/three.module.js')
)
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
export const durations = {
  Drive: 3,
  Window: 3.4,
  ExitCar: 4.8,
  Point: 2.25,
  FoldArms: 2.7,
  Rant: 3.25,
  Phone: 2.8,
}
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
      door = 0,
      window = 0,
      steering = 0
    for (const b of bones) rotation[b.name] = q()
    const orient = (b) => (parent[b] ? orient(parent[b]).multiply(rotation[b]) : rotation[b].clone())
    const locate = (b) =>
      parent[b] ? locate(parent[b]).add(offset[b].clone().applyQuaternion(orient(parent[b]))) : position.clone()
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
      // Keep creases facing forward, accounting for each leg’s bind direction.
      const yawQ = euler(0, yaw)
      for (const [bone, link, d] of [
        [a, b, u],
        [b, h, v],
      ]) {
        const restDir = offset[link].clone().normalize().applyQuaternion(yawQ)
        absolute(bone, q().setFromUnitVectors(restDir, d.normalize()).multiply(yawQ))
      }
      absolute(h, euler(tip, yaw))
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
    const blink = (center) => Math.exp(-(((t - center) / 0.064) ** 2))
    const pulse = (from, to, fade = 0.2) => ease(t, from, from + fade) * (1 - ease(t, to - fade, to))
    const speak = (phase, gain) => {
      const syllable = 0.5 - 0.5 * Math.cos(2 * Math.PI * (t - phase) * 3.83)
      expression.rant = gain * (0.14 + 0.83 * syllable)
      expression.angry = gain * (0.97 - expression.rant)
    }
    function restArm(s) {
      rotation[side(s) + 'UpperArm'] = euler(0, 0, -s * 1.32)
      rotation[side(s) + 'LowerArm'] = euler(-0.076, 0, -s * 0.014)
      rotation[side(s) + 'Hand'] = euler(-0.36 * s, -s * 0.048, -s * 0.04)
      relax(s, 0.239)
    }
    for (const s of [-1, 1]) restArm(s)
    if (['Drive', 'Window', 'ExitCar'].includes(name)) {
      const exit = name === 'ExitCar',
        outside = name === 'Window'
      const clock = exit ? t : 0
      window = outside ? ease(t, 0.063, 1.09) : 0
      steering = name === 'Drive' ? 0.13 * Math.sin((t * 2 * Math.PI) / 3) ** 3 : 0
      const turn = ease(clock, 0.83, 2.27),
        up = ease(clock, 2.79, 3.9),
        stand = ease(clock, 3.29, 4.19)
      const lean = outside ? ease(t, 0.83, 2.15) : 0
      const duck = ease(clock, 0.65, 1.52) * (1 - stand)
      const swing = -1.53 * turn + 0.32 * stand
      position = sample(
        [
          [0, ...hip.toArray()],
          [0.81, ...hip.toArray()],
          [1.47, -0.495, 0.759, 0.128],
          [2.12, -0.711, 0.798, 0.059],
          [2.75, -0.903, 0.815, 0.045],
          [3.47, -1.142, 0.802, 0.023],
          [4.2, -1.25, rest.y, 0.016],
        ],
        clock,
      )
      position.lerp(vec(-0.494, 0.96, 0.19), lean)
      // Lift first. Keep the sleeve and the loose hair above the sill
      // before shifting the torso through the open pane.
      const lift = outside ? ease(t, 0.317, 0.99) * (0.129 - 0.068 * ease(t, 1.29, 2.09)) : 0
      position.y += lift
      door = ((seat.driver_door.open_degrees * Math.PI) / 180) * ease(clock, 0.276, 1.39)
      rotation.hips = euler(0, swing - 0.535 * lean)
      rotation.spine = euler(-0.101 * (1 - turn) + 0.275 * duck + 0.49 * lean, -0.34 * lean, 0.35 * lean)
      rotation.chest = euler(
        -0.061 * (1 - turn) + 0.225 * duck + 0.281 * lean,
        -0.15 * lean,
        0.06 * duck + 0.08 * lean,
      )
      rotation.neck = euler(
        0.085 * (1 - turn) + 0.146 * duck - 0.32 * lean,
        -0.312 * ease(clock, 0.075, 0.76) * (1 - turn) - 0.276 * lean,
        -0.145 * lean,
      )
      rotation.head = euler(
        0.077 * (1 - turn) + 0.141 * duck - 0.285 * lean,
        -0.417 * ease(clock, 0.036, 0.64) * (1 - turn) -
          0.131 * lean -
          0.126 * (outside ? pulse(0.13, 1.55) : 0),
        -0.033 * Math.sin(t * 4) * lean,
      )
      if (outside) {
        // Pivot towards the open pane. A world-space tilt keeps the line
        // of the shoulders horizontal enough to clear the belt rail.
        const headPitch = 0.069 + 0.041 * Math.sin(t * 8.1)
        rotation.hips = euler(0, 0, 0.49 * lean).multiply(euler(0, -0.53 * lean))
        const leanTo = (key, roll, yaw) => {
          const world = euler(0, 0, roll).multiply(euler(0, yaw))
          absolute(key, orient(key).slerp(world, lean))
        }
        leanTo('spine', 0.87, -0.89)
        leanTo('chest', 0.998, -1.23)
        leanTo('neck', 0.63, -1.35)
        absolute('head', orient('head').slerp(euler(headPitch, -1.23 + 0.091 * Math.sin(t * 3), -0.121), lean))
      }
      if (name === 'Drive') {
        rotation.head = euler(0.077 + 0.033 * Math.sin(t * 3.1), -0.137 * pulse(0.24, 1.84, 0.5))
        expression.lookRight = 0.58 * pulse(0.13, 1.74, 0.33)
        expression.blink = blink(1.99)
      } else if (exit) {
        expression.angry = 0.84 * pulse(0.3, 4.73, 0.71)
        expression.blink = blink(1.76) + blink(3.67)
        expression.lookDown = 0.61 * pulse(1.22, 3.53, 0.51)
      } else {
        expression.lookRight = 0.65 * pulse(0.11, 2.22, 0.44)
        expression.blink = blink(0.89)
        speak(2.0, pulse(1.55, 3.38, 0.22))
      }
      const fw = Z.clone().applyQuaternion(rotation.hips),
        across = X.clone().applyQuaternion(rotation.hips)
      const floor = rest.y + offset.rightUpperLeg.y + offset.rightLowerLeg.y + offset.rightFoot.y + 0.00135
      for (const s of [-1, 1]) {
        const ankle = vec(hip.x + s * 0.107, seat.floor_y + floor, 0.604)
        const target =
          s < 0
            ? sample(
                [
                  [0, ...ankle.toArray()],
                  [0.72, ...ankle.toArray()],
                  [1.27, -0.823, 0.531, 0.378],
                  [1.88, -1.052, 0.464, 0.049],
                  [2.34, -1.141, 0.252, -0.139],
                  [2.71, -1.162, floor, -0.142],
                  [3.29, -1.162, floor, -0.142],
                  [3.78, -1.302, floor + 0.036, -0.117],
                  [4.17, -1.302, floor, -0.117],
                ],
                clock,
              )
            : sample(
                [
                  [0, ...ankle.toArray()],
                  [1.49, ...ankle.toArray()],
                  [1.99, -0.608, 0.512, 0.53],
                  [2.54, -0.936, 0.446, 0.307],
                  [2.91, -1.182, 0.219, 0.185],
                  [3.38, -1.201, floor, 0.147],
                ],
                clock,
              )
        if (outside) target.z -= 0.123 * lean
        const swingLeg = s < 0 ? ease(clock, 0.7, 1.96) : ease(clock, 1.37, 2.84)
        const yaw = -1.54 * swingLeg + 0.33 * stand + 0.039 * s
        leg(s, target, Z.clone().applyQuaternion(euler(0, yaw + 0.09 * s * (1 - up))), yaw)
        blendArm(s, 1 - stand, () => {
          const key = side(s)
          for (const b of armKeys(s))
            if (/(Index|Middle|Ring|Little|Thumb)/.test(b))
              rotation[b] = q().fromArray(poses.drive.bones[b].rotation)
          const axis = vec(...seat.steering_axis),
            steer = q().setFromAxisAngle(axis, steering)
          const grip = vec(s * (seat.steering_radius + 0.022), 0.004, -0.069)
            .applyQuaternion(steer)
            .add(wheel)
          reach(s, grip, vec(s * 0.25, -1, -0.22), steer.multiply(hand(s, axis, Y)))
          if (outside) {
            const release = s < 0 ? ease(t, 0.122, 0.669) : ease(t, 0.853, 1.72)
            blendArm(s, release, () => {
              const w =
                s < 0
                  ? sample(
                      [
                        [0.22, -0.563, 1.067, 0.418],
                        [0.824, -0.604, 1.164, 0.309],
                        [1.82, -0.896, 1.165, 0.343],
                        [2.36, -0.897, 1.166, 0.358],
                        [3.4, -0.901, 1.163, 0.364],
                      ],
                      t,
                    )
                  : vec(-0.387, 1.204, 0.49)
              if (s < 0) w.y += lift * (1 - 0.54 * ease(t, 1.35, 2.08))
              reach(
                s,
                w,
                vec(s * (0.08 + 0.29 * lean), -0.83, -0.75),
                s < 0
                  ? hand(s, vec(-0.72, -0.42, 0.83), vec(0.4, -0.036, 0.86))
                  : hand(s, vec(0.069, -0.285, 1), vec(-1, 0.02, 0.1)),
              )
              relax(s, s < 0 ? 0.22 : 0.88)
            })
          }
          const release = s < 0 ? ease(clock, 0.03, 0.363) : ease(clock, 0.81, 1.43)
          blendArm(s, release, () => {
            const brace = ease(clock, 1.1, 1.76) * (1 - ease(clock, 2.41, 3.22))
            const wrist = position
              .clone()
              .addScaledVector(fw, 0.205 + 0.065 * brace)
              .addScaledVector(across, s * (0.217 + 0.069 * brace))
              .addScaledVector(Y, 0.096 + 0.139 * brace - 0.082 * up)
            if (s < 0) {
              const hinge = vec(...seat.driver_door.pivot)
              const handle = vec(-0.657, 0.856, 0.228).sub(hinge).applyQuaternion(euler(0, door)).add(hinge)
              wrist.lerp(handle, 1 - ease(clock, 0.866, 2.26))
            }
            const thumb = across.clone().multiplyScalar(-s).addScaledVector(Y, 0.76)
            reach(
              s,
              wrist,
              across
                .clone()
                .multiplyScalar(s * 0.78)
                .addScaledVector(Y, -0.82),
              hand(s, fw.clone().addScaledVector(Y, -0.76 - 1.26 * up), thumb),
            )
            relax(s, 0.42)
          })
        })
      }
    } else {
      if (name === 'FoldArms') {
        const f = ease(t, 0.12, 1.51)
        // Brace both shoes flat, shifting the weight while folding the arms.
        position.x = -0.012 * f
        position.y -= 0.009 + 0.003 * f
        for (const s of [-1, 1]) {
          const k = side(s)
          const ankle = rest
            .clone()
            .add(offset[k + 'UpperLeg'])
            .add(offset[k + 'LowerLeg'])
            .add(offset[k + 'Foot'])
          ankle.x = s * 0.184
          leg(s, ankle, vec(s * 0.31, 0, 1), s * 0.142)
        }
        rotation.chest = euler(-0.071 * f, -0.08 * f)
        rotation.neck = euler(-0.042 * f, 0.11 * f)
        rotation.head = euler(0.052 * f, -0.063 * f, 0.093 * f)
        expression.lookDown = 0.82 * f
        expression.happy = 0.48 * ease(t, 1.36, 2.19)
        expression.blink = blink(0.361)
        for (const s of [-1, 1]) {
          const v = s > 0 ? ease(t, 0.145, 1.05) : ease(t, 0.4, 1.56)
          const curve = Math.sin(v * Math.PI)
          blendArm(s, v, () => {
            rotation[side(s) + 'Shoulder'] = euler(0, -s * 0.31)
            const wrist = vec(
              -s * (0.081 - 0.162 * curve),
              s < 0 ? 1.136 : 0.953,
              (s < 0 ? 0.228 : 0.189) + 0.154 * curve,
            )
            reach(
              s,
              wrist,
              vec(s * 0.62, s < 0 ? -0.47 : -1.1, s < 0 ? 0.69 : 0.23),
              hand(s, vec(-s, 0.18, -0.48), Y),
            )
            relax(s, 0.26)
          })
        }
      } else if (name === 'Point') {
        const f = pulse(0.071, 2.24, 0.463)
        const jab = pulse(0.731, 1.01, 0.145) + 0.62 * pulse(1.29, 1.62, 0.156)
        rotation.chest = euler(0.056 * f, -0.134 * f)
        rotation.head = euler(0.082 * f, -0.275 * f, 0.076 * jab)
        expression.lookRight = 0.67 * f
        speak(0.192, f)
        blendArm(-1, f, () => {
          rotation.rightShoulder = euler(0, 0.29, -0.038)
          const forward = vec(-0.538, 0.093 - 0.19 * jab, 1)
          const wrist = vec(-0.256 - 0.03 * jab, 1.147 + 0.034 * Math.cos(t * 7.14), 0.352 + 0.03 * jab)
          reach(-1, wrist, vec(-0.72, -1, 0.003), hand(-1, forward, Y))
          for (const b of armKeys(-1))
            if (/(Index|Middle|Ring|Little|Thumb)/.test(b))
              rotation[b] = q().fromArray(poses.point.bones[b].rotation)
        })
        blendArm(1, 0.9 * f, () => {
          reach(1, vec(0.211, 0.893, 0.039), vec(1, -0.05, -0.78), hand(1, vec(-0.53, -0.77, 0.47), Z))
          relax(1, 0.32)
        })
      } else if (name === 'Rant') {
        const f = pulse(0.031, 3.23, 0.425),
          rhythm = Math.sin(t * 8.35),
          change = Math.sin(t * 4.63)
        rotation.spine = euler((0.078 + 0.027 * rhythm) * f, 0.091 * f * change)
        rotation.chest = euler((0.06 + 0.042 * rhythm) * f, 0.13 * change * f, 0.037 * rhythm * f)
        rotation.head = euler((-0.051 + 0.135 * rhythm) * f, -0.31 * change * f, -0.1 * f * change)
        expression.blink = blink(1.56)
        expression.lookLeft = 0.37 * f * Math.max(-change, 0)
        expression.lookRight = 0.37 * f * Math.max(change, 0)
        speak(0.08, f)
        for (const s of [-1, 1]) {
          const beat = t * 6.66 + s * 1.44
          const high = 0.5 + 0.5 * Math.sin(beat)
          const palm = vec(
            s * (0.275 + 0.097 * Math.sin(beat * 0.717)),
            1.036 + 0.257 * high,
            0.235 + 0.137 * (1 - high),
          )
          blendArm(s, f, () => {
            const swipe = Math.sin(beat + 0.83)
            reach(
              s,
              palm,
              vec(0.81 * s, -0.966, -0.34),
              hand(s, vec(-0.23 * s, 0.02 + high * 0.9, 0.89 - 0.31 * high), vec(-s, 0.43 * swipe, 0.31)),
            )
            relax(s, 0.065 + 0.22 * (1 - high))
            for (const [i, d] of ['Index', 'Middle', 'Ring', 'Little'].entries())
              rotation[side(s) + d + 'Proximal'].multiply(euler(0, (i - 1.51) * s * 0.127))
          })
        }
      } else if (name === 'Phone') {
        const f = pulse(0.022, 2.76, 0.728)
        const tilt = Math.sin(t * 3.55)
        expression.phone = 1
        expression.lookDown = 0.87 * f
        expression.lookRight = 0.43 * f
        expression.relaxed = 0.42 * f
        expression.blink = blink(2.28)
        rotation.chest = euler(0.031 * f, -0.137 * f)
        rotation.neck = euler(0.081 * f, -0.083 * f)
        rotation.head = euler((0.18 + 0.038 * tilt) * f, -0.14 * f, -0.066 * f)
        // Keep the grip unchanged while the wrist raises the screen.
        blendArm(-1, f, () => {
          const wrist = vec(-0.223 + 0.04 * Math.sin(Math.PI * f), 1.091 + 0.027 * tilt, 0.307)
          reach(-1, wrist, vec(-0.67, -1, -0.41), hand(-1, vec(0.923, 0.16, 0.295), vec(-0.09, 1, 0.337)))
        })
        relax(-1, 0.13)
        rotation.rightThumbMetacarpal = euler(-0.26, -0.113, 0.85)
        rotation.rightThumbProximal = euler(0.048, 0.31, 0.68)
      }
    }
    return {
      ...Object.fromEntries(Object.entries(rotation).map(([b, r]) => [b, r.toArray()])),
      '@hips': position.toArray(),
      '@door': [door],
      '@window': [window],
      '@wheel': [steering],
      ...Object.fromEntries(Object.entries(expression).map(([k, v]) => ['$' + k, [v]])),
    }
  }
  const takes = {}
  for (const [key, duration] of Object.entries(durations)) {
    const frames = Math.round(fps * duration)
    const samples = Array.from({ length: frames + 1 }, (_, i) => frame(key, i / fps))
    // Damp short IK turns near full extension without changing held poses.
    if (['ExitCar', 'Window', 'Point', 'Rant'].includes(key)) {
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
    const keys = new Set(samples.flatMap(Object.keys))
    for (const name of keys) {
      const start = samples[0][name] || [0]
      const data = []
      let same = true
      for (const row of samples) {
        let values = row[name] || [0]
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
