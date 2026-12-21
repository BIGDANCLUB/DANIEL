// A blocking figure for Kirara. Local origin at the hip. Replace the whole
// factory in createSet({driverFactory}) when the separate VRM is available.
import * as T from 'three'
import { ease } from './motion.mjs'

const V = (...a) => new T.Vector3(...a)
const up = V(0, 1, 0)
const lerp = T.MathUtils.lerp
const surface = (color, roughness = 0.73, metalness = 0) =>
  new T.MeshStandardMaterial({ color, roughness, metalness })
const peach = surface(0xffd0ac),
  pink = surface(0xe47979),
  rib = surface(0xb75664),
  pants = surface(0x333348)
const hair = surface(0xaf6b36, 0.41),
  streak = surface(0xe2a765, 0.46),
  gold = surface(0xffc687, 0.17, 0.68)
const sole = surface(0xede9e3),
  ink = surface(0x23202a),
  lip = surface(0xa7454d)
const sphere = new T.SphereGeometry(1, 22, 16)
function mesh(parent, geo, m, pos = [0, 0, 0]) {
  const o = new T.Mesh(geo, m)
  o.castShadow = o.receiveShadow = true
  o.position.fromArray(pos)
  parent.add(o)
  return o
}
function oval(parent, m, pos, scale) {
  const o = mesh(parent, sphere, m, pos)
  o.scale.fromArray(scale)
  return o
}
function row(parent, m, samples, k = 1) {
  const profile = samples.map(([y, r]) => new T.Vector2(r, y))
  const o = mesh(parent, new T.LatheGeometry(profile, 32), m)
  o.scale.z = k
  return o
}
function curve(parent, m, points, radius) {
  return mesh(
    parent,
    new T.TubeGeometry(new T.CatmullRomCurve3(points.map((p) => V(...p))), 18, radius, 8),
    m,
  )
}

function chain(root, upper, lower, hue, r, leg = false) {
  const segment = (length, width) =>
    row(root, hue, [
      [-0.066, 0.001],
      [-0.044, 0.71 * width],
      [-0.011, 0.961 * width],
      [0.068, width],
      [length * 0.59, 0.885 * width],
      [length * 0.89, 0.779 * width],
      [length, 0.74 * width],
      [length + 0.029, 0.54 * width],
      [length + 0.041, 0.001],
    ])
  const a = segment(upper, r),
    b = segment(lower, r * 0.838)
  const pivot = oval(root, hue, [0, 0, 0], [r * 0.834, r * 0.82, r * 0.837])
  const cuff = oval(root, leg ? pants : rib, [0, 0, 0], [r * 0.697, 0.027, r * 0.697])
  const attach = new T.Group()
  root.add(attach)
  function place(o, p, q, l) {
    o.position.copy(p)
    const d = q.clone().sub(p)
    o.scale.y = d.length() / l
    o.quaternion.setFromUnitVectors(up, d.normalize())
  }
  function reach(from, to, bend) {
    const axis = to.clone().sub(from)
    const d = Math.min(upper + lower - 0.001, axis.length())
    axis.normalize()
    const length = (d * d + upper * upper - lower * lower) / (2 * d)
    const h = Math.sqrt(Math.max(0, upper * upper - length * length))
    const pole = bend.addScaledVector(axis, -axis.dot(bend)).normalize()
    const joint = from.clone().addScaledVector(axis, length).addScaledVector(pole, h)
    pivot.position.copy(joint)
    place(a, from, joint, upper)
    place(b, joint, to, lower)
    cuff.position.copy(to).lerp(joint, 0.04)
    cuff.quaternion.copy(b.quaternion)
    attach.position.copy(to)
    attach.quaternion.copy(b.quaternion)
  }
  return { attach, reach, pivot }
}

export function standin(car) {
  const group = new T.Group(),
    body = new T.Group(),
    face = new T.Group()
  group.name = 'Kirara_StandIn'
  group.add(body)
  body.add(face)
  car.add(group)
  oval(group, pants, [0, 0.003, -0.001], [0.158, 0.107, 0.103])
  row(
    body,
    pink,
    [
      [-0.023, 0.044],
      [-0.014, 0.16],
      [0.016, 0.167],
      [0.069, 0.151],
      [0.17, 0.133],
      [0.25, 0.141],
      [0.329, 0.168],
      [0.389, 0.169],
      [0.423, 0.144],
      [0.444, 0.092],
      [0.45, 0.048],
      [0.451, 0],
    ],
    0.689,
  )
  row(
    body,
    rib,
    [
      [-0.014, 0.161],
      [-0.01, 0.165],
      [0.019, 0.169],
      [0.031, 0.166],
    ],
    0.7,
  )
  row(
    body,
    peach,
    [
      [0.409, 0.047],
      [0.552, 0.048],
    ],
    0.974,
  )
  row(body, rib, [
    [0.414, 0.103],
    [0.441, 0.098],
    [0.452, 0.085],
    [0.456, 0.061],
    [0.451, 0.047],
  ])
  curve(
    body,
    rib,
    [
      [0, 0.006, 0.118],
      [0, 0.162, 0.095],
      [0, 0.348, 0.118],
      [0, 0.414, 0.096],
      [0, 0.45, 0.079],
    ],
    0.004,
  )
  oval(body, gold, [0, 0.395, 0.107], [0.008, 0.016, 0.005])
  face.position.y = 0.508
  oval(face, peach, [0, 0.089, 0.012], [0.104, 0.135, 0.106])
  oval(face, peach, [0, 0.063, 0.109], [0.012, 0.017, 0.014])
  oval(face, hair, [0, 0.122, -0.026], [0.117, 0.133, 0.13])
  const pony = new T.Group()
  face.add(pony)
  pony.position.set(0, 0.192, -0.103)
  oval(pony, rib, [0, 0.008, 0], [0.052, 0.038, 0.047])
  oval(pony, hair, [0, 0.039, -0.06], [0.073, 0.071, 0.079])
  oval(pony, streak, [0, -0.045, -0.073], [0.059, 0.115, 0.056]).rotation.x = 0.26
  curve(
    face,
    lip,
    [
      [-0.023, 0.021, 0.105],
      [0, 0.023, 0.106],
      [0.023, 0.021, 0.105],
    ],
    0.0028,
  )
  for (const s of [-1, 1]) {
    oval(face, peach, [s * 0.101, 0.061, 0], [0.018, 0.034, 0.02])
    mesh(face, new T.TorusGeometry(0.021, 0.0034, 8, 20), gold, [s * 0.107, 0.021, 0.019]).rotation.y =
      s * 0.71
    oval(face, hair, [s * 0.093, 0.147, 0.045], [0.038, 0.084, 0.051]).rotation.z = 0.22 * s
    curve(
      face,
      streak,
      [
        [0, 0.234, 0.044],
        [s * 0.059, 0.197, 0.097],
        [s * 0.094, 0.129, 0.081],
        [s * 0.106, 0.044, 0.045],
      ],
      0.009,
    )
    curve(
      face,
      ink,
      [
        [s * 0.022, 0.085, 0.116],
        [s * 0.048, 0.09, 0.107],
        [s * 0.069, 0.095, 0.092],
      ],
      0.0034,
    )
    curve(
      face,
      hair,
      [
        [s * 0.021, 0.109, 0.113],
        [s * 0.047, 0.12, 0.106],
        [s * 0.067, 0.121, 0.093],
      ],
      0.005,
    )
    oval(face, ink, [s * 0.044, 0.078, 0.108], [0.007, 0.011, 0.005])
  }
  const belt = new T.Group()
  body.add(belt)
  curve(
    belt,
    ink,
    [
      [-0.207, 0.546, -0.097],
      [-0.134, 0.434, 0.069],
      [-0.061, 0.34, 0.124],
      [0.08, 0.167, 0.096],
      [0.213, 0.003, 0.091],
    ],
    0.018,
  )
  curve(
    belt,
    ink,
    [
      [-0.194, 0.022, 0.034],
      [-0.096, 0.068, 0.117],
      [0.088, 0.062, 0.12],
      [0.213, 0.003, 0.091],
    ],
    0.018,
  )
  const limbs = [-1, 1].map((s) => {
    const arm = chain(group, 0.25, 0.238, pink, 0.057)
    const leg = chain(group, 0.399, 0.387, pants, 0.088, true)
    oval(arm.attach, peach, [0, 0.047, 0], [0.034, 0.061, 0.028])
    const finger = oval(arm.attach, peach, [0, 0.11, 0.008], [0.012, 0.054, 0.013])
    oval(arm.attach, peach, [-s * 0.021, 0.038, -0.018], [0.019, 0.031, 0.015])
    oval(leg.attach, sole, [0, -0.043, 0.036], [0.056, 0.054, 0.123])
    oval(leg.attach, ink, [0, -0.082, 0.036], [0.056, 0.017, 0.119])
    oval(leg.attach, sole, [0, -0.021, -0.009], [0.057, 0.064, 0.074])
    oval(leg.attach, pink, [0, -0.019, 0.072], [0.047, 0.014, 0.031])
    return { s, arm, leg, finger }
  })

  function pose(state) {
    const { seconds: t, driver: d, wagon: w } = state
    const { swivel, out, step, walk } = d
    const phase = d.distance / 1.37
    const bob = 0.035 * Math.cos(phase * 4 * Math.PI) * walk
    const hip = lerp(0.726, 0.868, out) + bob * 0.6
    group.position.set(d.x, hip, d.z)
    group.rotation.y = d.yaw
    const lean = 0.28 * swivel * (1 - step) + 0.073 * walk + 0.174 * d.point + 0.056 * d.facePolice
    body.rotation.set(
      lean,
      Math.sin(2 * Math.PI * phase) * walk * 0.093,
      0.025 * walk * Math.cos(2 * Math.PI * phase),
    )
    face.rotation.set(
      -0.59 * lean + 0.107 * swivel * (1 - step),
      0.88 * (ease(t, 6.02, 6.58) - ease(t, 7.02, 7.63)) -
        0.41 * (ease(t, 11.87, 12.28) - ease(t, 12.7, 13.08)),
      0.016,
    )
    pony.rotation.x = 0.24 * walk * Math.sin(4 * Math.PI * phase)
    belt.visible = t < 11.91
    for (const { s, arm, leg, finger } of limbs) {
      const u = (phase + (s > 0 ? 0.5 : 0)) % 1
      const swing = Math.max(0, Math.sin((u - 0.5) * Math.PI * 2))
      const z = u < 0.5 ? 0.3425 - 1.37 * u : -0.3425 + 0.685 * ease(u, 0.5, 1)
      const foot = V(s * 0.098, 0.38 - hip, 0.615)
      // Leading right shoe drops outside first. Lift the second shoe over the sill.
      const plant = s < 0 ? ease(t, 12.416, 12.972) : ease(t, 12.821, 13.372)
      foot.lerp(V(s * 0.101, 0.098 - hip, 0.205), plant)
      foot.y += 0.089 * Math.sin(Math.PI * plant)
      foot.lerp(V(s * 0.102, 0.098 - hip + 0.137 * swing * walk, walk * z), step)
      leg.reach(V(s * 0.079, 0, 0.003), foot, V(0.14 * s, 0.07, 1))
      leg.attach.rotation.set(-0.22 * (1 - plant) + 0.39 * walk * swing, s * 0.088, 0)
      const shoulder = V(0.156 * s, 0.398, -0.004).applyQuaternion(body.quaternion)
      const steer = -w.steering * 9.65
      const hand = V(s * 0.191 * Math.cos(steer), 0.302 + s * 0.16 * Math.sin(steer), 0.365)
      const away = ease(t, 11.655, 12.379)
      const free = V(
        s * (0.223 + 0.028 * Math.sin(t * 5) * d.facePolice),
        -0.076 + 0.055 * walk,
        0.038 - z * walk * 0.632,
      )
      free.z += 0.139 * swivel * (1 - step)
      free.y += 0.233 * swivel * (1 - step)
      hand.lerp(free, away)
      const point = s < 0 ? d.point : 0
      hand.lerp(V(-0.121, 0.37 + 0.032 * Math.sin(t * 6.6), 0.379), point)
      if (s > 0) hand.lerp(V(0.221, 0.242 + 0.055 * Math.sin(6 * t), 0.26), d.facePolice)
      arm.reach(shoulder, hand, V(s * 0.54, -1, -0.55))
      finger.visible = point > 0.58
      if (finger.visible) arm.attach.quaternion.setFromUnitVectors(up, V(0, -0.02, 1).normalize())
    }
  }
  return { group, body, limbs, pose }
}
