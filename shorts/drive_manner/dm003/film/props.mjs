import * as T from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
function box(root, x, y, z, w, h, d, color) {
  const mesh = new T.Mesh(
    new RoundedBoxGeometry(w, h, d, 3, 0.007),
    new T.MeshStandardMaterial({ color }),
  )
  mesh.position.set(x, y, z)
  root.add(mesh)
  return mesh
}
function panel(root, w, h, paint) {
  const c = document.createElement('canvas')
  c.width = 512
  c.height = Math.round((512 * h) / w)
  const a = c.getContext('2d')
  paint(a, c.height)
  const map = new T.CanvasTexture(c)
  map.colorSpace = T.SRGBColorSpace
  const face = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map, toneMapped: false }))
  face.rotation.y = Math.PI
  root.add(face)
  return face
}
export function fittings(q) {
  const cell = new T.Group(),
    lock = new T.Group()
  q.kei.add(cell, lock)
  cell.position.set(-0.022, 1.181, 0.636)
  cell.rotation.set(0.15, 0.37, 0, 'YXZ')
  box(cell, 0, 0, 0, 0.086, 0.17, 0.015, 0x101722)
  box(cell, 0, -0.107, 0.042, 0.023, 0.136, 0.025, 0x2f3341)
  box(cell, 0, -0.154, 0.039, 0.102, 0.027, 0.095, 0x222738)
  box(cell, 0, 0, 0.019, 0.107, 0.044, 0.021, 0x222738)
  for (const s of [-1, 1]) box(cell, s * 0.046, 0, -0.003, 0.013, 0.05, 0.029, 0x464855)
  const screen = panel(cell, 0.077, 0.155, (a, h) => {
    const g = a.createLinearGradient(0, 0, 0, h)
    g.addColorStop(0, '#345579')
    g.addColorStop(1, '#0e152f')
    a.fillStyle = g
    a.fillRect(0, 0, 512, h)
    a.textAlign = 'center'
    a.fillStyle = 'white'
    a.font = 'bold 164px sans-serif'
    a.fillText('110', 256, 321)
    a.font = 'bold 54px sans-serif'
    a.fillStyle = '#afffdf'
    a.fillText('• • •', 256, 445)
    a.fillStyle = '#ec3842'
    a.beginPath()
    a.arc(256, 842, 81, 0, Math.PI * 2)
    a.fill()
    a.strokeStyle = 'white'
    a.lineWidth = 21
    a.lineCap = 'round'
    a.beginPath()
    a.arc(256, 898, 71, 3.8, 5.62)
    a.stroke()
    a.strokeStyle = '#98edd3'
    a.lineWidth = 10
    for (let i = -9; i <= 9; i++) {
      const l = 14 + Math.abs(42 * Math.cos(i * 0.74))
      a.beginPath()
      a.moveTo(256 + 15 * i, 603 - l)
      a.lineTo(256 + 15 * i, 603 + l)
      a.stroke()
    }
  })
  screen.position.z = -0.0076
  lock.position.set(-0.587, 0.945, 0.205)
  lock.rotation.set(0.31, -1.57, 0, 'YXZ')
  box(lock, 0, 0, 0.012, 0.102, 0.051, 0.045, 0x262a36)
  const icon = panel(lock, 0.087, 0.04, (a, h) => {
    a.fillStyle = '#171e2c'
    a.fillRect(0, 0, 512, h)
    a.fillStyle = '#5ff5c3'
    a.strokeStyle = '#5ff5c3'
    a.lineWidth = 19
    a.beginPath()
    a.arc(256, 100, 46, Math.PI, Math.PI * 2)
    a.stroke()
    a.fillRect(184, 95, 144, 104)
    a.fillStyle = '#111b2f'
    a.beginPath()
    a.arc(256, 136, 17, 0, Math.PI * 2)
    a.fill()
    a.fillRect(248, 145, 16, 34)
  })
  icon.position.z = -0.0107
  const lights = new Set()
  q.van.getObjectByName('Liftgate').traverse((o) => {
    if (['TailLED', 'Ruby', 'Garnet'].includes(o.material?.name)) {
      o.material = o.material.clone()
      lights.add(o.material)
    }
  })
  return (n, u) => {
    for (const m of lights) {
      m.toneMapped = false
      m.emissive.setHex(m.name === 'TailLED' ? 0xff2314 : 0xff0000)
      m.emissiveIntensity =
        (n === 'cutin' && u > 0.38) || n === 'grade' || n === 'signal'
          ? m.name === 'TailLED'
            ? 5
            : m.name === 'Ruby'
              ? 0.55
              : 0.85
          : 0.008
    }
    screen.visible = ['dial', 'help', 'behind', 'calm', 'lamp'].includes(n)
  }
}
