// Café attendant. Sculpted primitives in metres, +Z forward.
import * as T from 'three'
const v = (...a) => new T.Vector3(...a)
export function barista() {
  const body = new T.Group(),
    head = new T.Group(),
    eyes = []
  body.add(head)
  head.position.y = 1.574
  const hair = 0x332127,
    skin = 0xffc29a,
    ink = 0x331f23,
    linen = 0xfff9eb,
    green = 0x244b44
  function mesh(parent, geometry, color, x, y, z) {
    const mat = new T.MeshLambertMaterial({ color })
    if (color === ink || color === 0xffffff) mat.toneMapped = false
    const obj = new T.Mesh(geometry, mat)
    obj.position.set(x, y, z)
    parent.add(obj)
    return obj
  }
  const ball = (p, c, x, y, z, w, h, d) => {
    let o = mesh(p, new T.SphereGeometry(1, 40, 28), c, x, y, z)
    o.scale.set(w, h, d)
    return o
  }
  const arc = (p, c, r, ...a) =>
    mesh(p, new T.TubeGeometry(new T.CatmullRomCurve3(a.map((x) => v(...x))), 28, r, 8), c, 0, 0, 0)
  ball(body, linen, 0, 1.181, 0, 0.206, 0.278, 0.136)
  ball(body, green, 0, 1.095, 0.054, 0.187, 0.256, 0.113)
  ball(body, skin, 0, 1.441, 0, 0.062, 0.113, 0.06)
  ball(body, 0xb37a38, 0.053, 1.24, 0.165, 0.043, 0.014, 0.004)
  ball(head, hair, 0, 0.065, -0.025, 0.129, 0.149, 0.122)
  ball(head, skin, 0, 0.014, 0.002, 0.11, 0.146, 0.108)
  ball(head, skin, 0, -0.032, 0.008, 0.095, 0.101, 0.093)
  for (const side of [-1, 1]) {
    ball(body, linen, side * 0.209, 1.161, 0, 0.076, 0.237, 0.089).rotation.z = side * 0.19
    arc(
      body,
      green,
      0.017,
      [side * 0.12, 1.21, 0.135],
      [side * 0.106, 1.356, 0.105],
      [side * 0.12, 1.426, 0.03],
      [side * 0.127, 1.386, -0.064],
    )
    ball(body, linen, side * 0.052, 1.395, 0.074, 0.038, 0.074, 0.033).rotation.z = side * 0.46
    ball(body, 0x7a302d, side * 0.027, 1.362, 0.121, 0.032, 0.022, 0.016).rotation.z = side * 0.16
    ball(head, skin, side * 0.108, -0.009, 0, 0.02, 0.037, 0.018)
    ball(head, 0xe48d75, side * 0.115, -0.01, 0.012, 0.009, 0.023, 0.008)
    ball(head, hair, side * 0.099, 0.069, 0.024, 0.021, 0.061, 0.04).rotation.z = side * 0.16
    const eye = new T.Group()
    eye.position.set(0.044 * side, 0.01, 0.101)
    eye.rotation.y = 0.35 * side
    head.add(eye)
    eyes.push(eye)
    ball(eye, 0xfffbef, 0, 0, 0, 0.025, 0.012, 0.006)
    ball(eye, ink, -0.002 * side, 0.001, 0.005, 0.009, 0.011, 0.003)
    ball(eye, 0xffffff, -0.004, 0.005, 0.008, 0.0028, 0.0028, 0.001)
    arc(eye, ink, 0.0021, [-0.028, 0, 0], [0, 0.011, 0.006], [0.028, 0, 0])
    arc(
      head,
      hair,
      0.004,
      [0.017 * side, 0.044, 0.108],
      [0.046 * side, 0.05, 0.099],
      [0.07 * side, 0.042, 0.086],
    )
    const rim = mesh(head, new T.TorusGeometry(0.037, 0.0016, 10, 54), 0x714d32, 0.046 * side, 0.006, 0.117)
    rim.scale.y = 0.87
    rim.rotation.y = side * 0.19
    arc(
      head,
      0x674e3d,
      0.0016,
      [0.082 * side, 0.01, 0.109],
      [0.11 * side, 0.012, 0.044],
      [0.113 * side, 0.009, 0],
    )
    ball(head, 0xea967b, 0.068 * side, -0.03, 0.081, 0.015, 0.004, 0.002).rotation.y = side * 0.57
  }
  ball(body, 0x492021, 0, 1.362, 0.138, 0.014, 0.017, 0.007)
  arc(head, 0x714d32, 0.0018, [-0.01, 0.008, 0.124], [0, 0.012, 0.127], [0.01, 0.008, 0.124])
  ball(head, skin, 0, -0.017, 0.108, 0.011, 0.021, 0.012)
  for (let i = 0; i < 7; i++) {
    let x = -0.081 + i * 0.026
    let m = ball(head, hair, x, 0.114 + 0.012 * Math.cos(i), 0.061, 0.033, 0.069, 0.049)
    m.rotation.z = i < 5 ? -0.6 : 0.67
  }
  ball(head, green, 0, 0.163, -0.015, 0.151, 0.072, 0.135).rotation.z = 0.094
  ball(head, 0x173832, 0, 0.135, 0.078, 0.139, 0.015, 0.066).rotation.z = 0.031
  arc(head, 0xc39a59, 0.002, [-0.131, 0.135, 0.085], [0, 0.122, 0.14], [0.131, 0.14, 0.085])
  const mouth = ball(head, 0x792832, 0, -0.058, 0.095, 0.025, 0.008, 0.005)
  const smile = arc(head, ink, 0.0019, [-0.029, -0.054, 0.089], [0, -0.059, 0.099], [0.029, -0.054, 0.089])
  body.act = (t, s, id, w, blink) => {
    const amp = Object.values(w).reduce((a, b) => a + b)
    const k = T.MathUtils.smoothstep(s, 0.26, 1.22)
    head.rotation.set(
      0.03 + 0.056 * Math.sin(6 * s),
      id === 15 ? -0.09 - 0.42 * k : 0.07 + 0.27 * Math.sin(7 * s) * Math.sin((Math.PI * s) / 2.5),
      -0.035,
    )
    mouth.scale.set(
      0.024 - 0.012 * w.ou - 0.009 * w.oh + 0.004 * w.ih,
      0.002 + 0.013 * w.aa + 0.008 * w.oh + 0.006 * w.ee + 0.004 * w.ih + 0.005 * w.ou,
      0.006,
    )
    smile.visible = amp < 0.36
    eyes.forEach((o) => (o.scale.y = 1 - 0.974 * blink))
  }
  return body
}
