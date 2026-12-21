// Preview props stay outside the actor and both existing vehicle files.
import * as T from 'three'
// Right shoulder and lap paths in millimetres from the wagon seat anchor.
// The upper path follows the Drive pose across the hood and T-shirt.
export function seatbelt(seat) {
  const root = new T.Group()
  root.position.fromArray(seat.driver_hip)
  const webbing = new T.MeshStandardMaterial({ color: 0x23222a, roughness: 0.81, side: T.DoubleSide })
  const edge = new T.MeshStandardMaterial({ color: 0x44424c, roughness: 0.75 })
  function strip(lap, points) {
    const curve = new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p).multiplyScalar(0.001)))
    const v = [],
      ix = [],
      edges = [[], []]
    for (let i = 0; i <= 72; i++) {
      const t = i / 72,
        mid = curve.getPointAt(t)
      const normal = lap
        ? new T.Vector3(-0.83 * Math.cos(t * Math.PI), 0.7, 1)
        : new T.Vector3(0, Math.max(0, 1 - t * 1.95), Math.min(1, 2.71 * t))
      const width = normal.cross(curve.getTangentAt(t)).normalize()
      for (let j = 0; j < 2; j++) {
        const p = mid.clone().addScaledVector(width, (j - 0.5) * 0.042)
        v.push(...p.toArray())
        edges[j].push(p)
      }
      const k = i * 2
      if (i) ix.push(k - 2, k - 1, k, k, k - 1, k + 1)
    }
    const shape = new T.BufferGeometry()
    shape.setIndex(ix)
    shape.setAttribute('position', new T.Float32BufferAttribute(v, 3))
    shape.computeVertexNormals()
    root.add(new T.Mesh(shape, webbing))
    for (const side of edges)
      root.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(side), 72, 0.00125, 6), edge))
  }
  strip(false, [
    [-365, 719, -332],
    [-158, 467, -109],
    [-112, 422, 12],
    [-94, 386, 67],
    [-72, 353, 99],
    [-51, 315, 121],
    [-29, 277, 129],
    [0, 245, 123],
    [72, 166, 110],
    [119, 128, 121],
    [163, 93, 115],
    [225, 17, 73],
  ])
  strip(true, [
    [-235, -112, -74],
    [-211, 33, 83],
    [-139, 92, 143],
    [2, 103, 152],
    [139, 94, 133],
    [225, 17, 73],
  ])
  return root
}

import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

const V = (...p) => new T.Vector3(...p)
function box(g, dim, p, color, r = 0.002) {
  const m = new T.Mesh(
    new RoundedBoxGeometry(...dim, 3, r),
    new T.MeshStandardMaterial({ color, roughness: 0.62 }),
  )
  m.position.set(...p)
  m.castShadow = true
  m.receiveShadow = true
  g.add(m)
  return m
}
function screen(g, w, h, z, draw) {
  const c = document.createElement('canvas')
  c.width = 512
  c.height = Math.round((512 * h) / w)
  const ctx = c.getContext('2d')
  draw(ctx, c.width, c.height)
  const map = new T.CanvasTexture(c)
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 4
  const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map, toneMapped: false }))
  m.position.z = z
  g.add(m)
  return m
}
function circle(c, x, y, r, color) {
  c.fillStyle = color
  c.beginPath()
  c.arc(x, y, r, 0, Math.PI * 2)
  c.fill()
}
function connect(group, xyz) {
  const g = new T.Group()
  group.add(g)
  g.position.set(...xyz)
  return g
}
export function devices(q) {
  const car = q.kei.suspended
  const dash = connect(car, [0.135, 1.373, 0.584])
  dash.rotation.y = 0.34 + Math.PI
  box(dash, [0.091, 0.056, 0.035], [0, 0, 0], 0x202431, 0.007)
  box(dash, [0.017, 0.121, 0.023], [0, 0.065, -0.015], 0x373943)
  box(dash, [0.061, 0.022, 0.045], [0, 0.102, -0.023], 0x181b21)
  screen(dash, 0.067, 0.037, 0.0178, (c, w, h) => {
    c.fillStyle = '#10171b'
    c.fillRect(0, 0, w, h)
    c.fillStyle = 'white'
    c.textAlign = 'center'
    c.font = 'bold 104px sans-serif'
    c.fillText('REC', 300, 178)
    circle(c, 90, 141, 40, '#ff2d33')
    for (const x of [16, 496])
      for (const y of [18, h - 18]) {
        c.fillRect(x, y, 8, Math.sign(100 - y) * 42)
        c.fillRect(x, y, Math.sign(200 - x) * 42, 8)
      }
  })
  const led = new T.Mesh(
    new T.SphereGeometry(0.0035, 20, 12),
    new T.MeshBasicMaterial({ color: 0xff1920, toneMapped: false }),
  )
  led.position.set(0.038, 0.012, 0.018)
  dash.add(led)
  const lock = connect(car, [-0.595, 0.914, 0.181])
  lock.rotation.order = 'YXZ'
  lock.rotation.y = 1.93
  lock.rotation.x = -0.73
  box(lock, [0.074, 0.053, 0.056], [0, 0, -0.028], 0x303238, 0.01)
  box(lock, [0.057, 0.042, 0.013], [0, 0, 0], 0x12181e, 0.006)
  const marks = [false, true].map((on) =>
    screen(lock, 0.046, 0.035, 0.0066, (c, w, h) => {
      c.fillStyle = '#131820'
      c.fillRect(0, 0, w, h)
      c.fillStyle = c.strokeStyle = on ? '#84ffbb' : '#cbd1d4'
      c.lineWidth = 34
      c.beginPath()
      c.arc(on ? 256 : 318, 151, 73, Math.PI, 0)
      c.stroke()
      c.fillRect(148, 147, 216, 162)
      circle(c, 256, 209, 24, '#131820')
      c.fillRect(243, 209, 26, 61)
    }),
  )
  const phone = connect(car, [-0.038, 1.164, 0.136])
  phone.rotation.order = 'YXZ'
  phone.rotation.y = -2.02
  phone.rotation.x = -0.18
  box(phone, [0.079, 0.158, 0.013], [0, 0, 0], 0x182431, 0.006)
  box(phone, [0.077, 0.154, 0.005], [0, 0, -0.006], 0x4d8b87, 0.005)
  screen(phone, 0.073, 0.147, 0.0066, (c, w, h) => {
    const bg = c.createLinearGradient(0, 0, 0, h)
    bg.addColorStop(0, '#153b50')
    bg.addColorStop(1, '#0b1926')
    c.fillStyle = bg
    c.fillRect(0, 0, w, h)
    c.textAlign = 'center'
    c.fillStyle = 'white'
    c.font = 'bold 193px sans-serif'
    c.fillText('110', 256, 372)
    for (const x of [129, 256, 383])
      for (const y of [527, 643]) {
        circle(c, x, y, 43, '#496376')
        circle(c, x, y, 13, '#edf2f5')
      }
    circle(c, 256, 858, 71, '#ff3b50')
    c.lineWidth = 19
    c.strokeStyle = 'white'
    c.beginPath()
    c.arc(256, 894, 57, 3.84, 5.58)
    c.stroke()
    c.fillStyle = '#080a13'
    c.fillRect(217, 17, 78, 16)
  })
  return {
    phone,
    lock,
    dash,
    led,
    pose(name, u, sec) {
      phone.visible = ['call', 'report', 'park', 'nod'].includes(name)
      phone.position.set(-0.038, 1.164 + 0.006 * Math.sin(8 * sec), 0.136)
      phone.rotation.z = 0.06 * Math.cos(sec * 6)
      lock.visible = sec > 11
      const on = sec >= 22.02 || (name === 'lock' && u > 0.32)
      marks[0].visible = !on
      marks[1].visible = on
      dash.visible = sec > 11.8
      led.material.color.setHex(Math.sin(u * 13) > 0.12 ? 0xff5058 : 0xad0012)
    },
  }
}
// Two-link arm, target and pole expressed in the actor's parent frame.
export function reach(root, frame, side, dest, pole, forward, thumb, bend = 0.37, point = false) {
  const sign = side === 'left' ? 1 : -1,
    bone = (k) => root.getObjectByName(side + k)
  const arm = bone('UpperArm'),
    fore = bone('LowerArm'),
    hand = bone('Hand')
  const world = frame.getWorldQuaternion(new T.Quaternion())
  function orient(b, x, y) {
    const z = x.clone().cross(y).normalize()
    const q = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, z.clone().cross(x), z))
    b.quaternion.copy(b.parent.getWorldQuaternion(new T.Quaternion())).invert().multiply(world).multiply(q)
  }
  const v = V(...dest).sub(frame.worldToLocal(arm.getWorldPosition(V())))
  const a = fore.position.length(),
    b = hand.position.length(),
    d = Math.min(v.length(), a + b - 0.00001)
  const along = (a * a - b * b + d * d) / (2 * d)
  v.normalize()
  const p = V(...pole)
  p.addScaledVector(v, -p.dot(v)).normalize()
  const high = v
    .clone()
    .multiplyScalar(along)
    .addScaledVector(p, Math.sqrt(Math.max(0, a * a - along * along)))
  const low = v.multiplyScalar(d).sub(high)
  const normal = high.clone().cross(low).normalize().multiplyScalar(-sign)
  orient(arm, high.normalize().multiplyScalar(sign), normal)
  orient(fore, low.normalize().multiplyScalar(sign), normal)
  const x = V(...forward)
    .normalize()
    .multiplyScalar(sign)
  orient(hand, x, V(...thumb).cross(x))
  for (const n of ['Index', 'Middle', 'Ring', 'Little'])
    for (const [i, m] of ['Proximal', 'Intermediate', 'Distal'].entries()) {
      bone(n + m).rotation.set(0, 0, -sign * (point && n === 'Index' ? 0 : bend * [0.7, 1.3, 0.64][i]))
    }
}
export function notepad(root) {
  const pad = connect(root, [0.033, 1.189, 0.325])
  pad.rotation.x = -1.21
  box(pad, [0.155, 0.203, 0.012], [0, 0, 0], 0x231c24)
  box(pad, [0.147, 0.194, 0.009], [0, 0, 0.009], 0xfff1cf)
  screen(pad, 0.141, 0.186, 0.014, (c, w, h) => {
    c.fillStyle = '#fff7d9'
    c.fillRect(0, 0, w, h)
    c.fillStyle = '#a9c4ce'
    for (let i = 2; i < 17; i++) c.fillRect(20, i * 38, w - 40, 3)
    c.fillStyle = '#6a7788'
    for (const [y, l] of [
      [80, 330],
      [119, 147],
      [158, 251],
      [196, 230],
    ]) {
      for (let i = 24; i < l; i += 6) c.fillRect(i, y - 16 + 7 * Math.sin(i * 47), 5, 10)
    }
  })
  for (let i = 0; i < 9; i++) {
    const ring = new T.Mesh(
      new T.TorusGeometry(0.018, 0.0015, 6, 18),
      new T.MeshStandardMaterial({ color: 0x555964 }),
    )
    ring.position.set(-0.063 + 0.016 * i, 0.093, 0.006)
    ring.rotation.y = 1.57
    pad.add(ring)
  }
  const pen = connect(root, [0, 0, 0])
  for (const [y, h, r, a, col] of [
    [0.009, 0.018, 0.005, 0.0005, 0xaaaaad],
    [0.072, 0.108, 0.006, 0.006, 0x192342],
    [0.13, 0.008, 0.006, 0.006, 0xd9b465],
  ]) {
    const m = new T.Mesh(new T.CylinderGeometry(r, a, h, 16), new T.MeshStandardMaterial({ color: col }))
    m.position.y = y
    pen.add(m)
  }
  pen.rotation.order = 'ZXY'
  pen.rotation.z = 0.71
  pen.rotation.x = -0.44
  return (time, active, lift) => {
    pad.visible = pen.visible = active
    if (!active) return
    const dx = 0.02 * Math.sin(6 * time) + 0.003 * Math.cos(41 * time)
    const dz = 0.005 * Math.sin(28 * time)
    pen.position.set(0.025 + dx, 1.199 + dz * 0.36 + lift, 0.308 + dz)
    reach(root, root, 'left', [0.162, 1.155, 0.29], [1, -1, -0.5], [-1, 0, 0.38], [0.09, 1, 0.1], 0.17)
    reach(
      root,
      root,
      'right',
      [-0.103 + dx, 1.211 + lift, 0.235 + dz],
      [-1, -1, -0.42],
      [0.83, 0.22, 0.57],
      [0.4, 0.7, -0.4],
      0.78,
    )
  }
}
