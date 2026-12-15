import * as T from 'three'
import { contact } from '/highway3d/studio.mjs'
const V = (...p) => new T.Vector3(...p)
const { PI, cos, sin } = Math
function box(g, w, h, l, x, y, z, color, lit = true) {
  const mat = lit
    ? new T.MeshStandardMaterial({ color })
    : new T.MeshBasicMaterial({ color, toneMapped: false })
  const b = new T.Mesh(new T.BoxGeometry(w, h, l), mat)
  b.position.set(x, y, z)
  b.castShadow = true
  g.add(b)
  return b
}
export function phone() {
  const g = new T.Group()
  box(g, 0.014, 0.167, 0.082, 0, 0, 0, 0x192943, false)
  box(g, 0.003, 0.025, 0.025, 0.007, 0.063, 0.024, 0x535662, false)
  return g
}
// Dimensions and attachment space from kanamori/src/hands.h and rig.h.
export function watch(arm, minute) {
  const c = document.createElement('canvas')
  c.width = c.height = 768
  const ctx = c.getContext('2d')
  ctx.translate(384, 384)
  const g = ctx.createLinearGradient(0, -384, 0, 384)
  g.addColorStop(0, '#39455d')
  g.addColorStop(1, '#060c1c')
  ctx.fillStyle = g
  ctx.fillRect(-384, -384, 768, 768)
  ctx.fillStyle = '#ffe4a0'
  for (let i = 0; i < 60; i++) {
    ctx.save()
    ctx.rotate((i * PI) / 30)
    ctx.fillRect(i % 5 ? -2 : -9, -365, i % 5 ? 4 : 18, i % 5 ? 19 : 50)
    ctx.restore()
  }
  ctx.textAlign = 'center'
  ctx.font = 'bold 68px sans-serif'
  for (const [s, x, y] of [
    ['12', 0, -237],
    ['3', 266, 23],
    ['6', 0, 285],
    ['9', -266, 23],
  ])
    ctx.fillText(s, x, y)
  ctx.fillStyle = '#071125'
  ctx.fillRect(-118, 118, 236, 84)
  ctx.fillStyle = '#fff1b3'
  ctx.font = 'bold 74px sans-serif'
  ctx.fillText('8:' + minute, 0, 185)
  for (const [v, len, w, col] of [
    [(8 + minute / 60) / 12, 183, 36, '#ffbf45'],
    [minute / 60, 297, 19, 'white'],
  ]) {
    ctx.save()
    ctx.rotate(v * PI * 2)
    ctx.fillStyle = col
    ctx.fillRect(-w / 2, -len, w, len + 42)
    ctx.restore()
  }
  ctx.beginPath()
  ctx.arc(0, 0, 27, 0, PI * 2)
  ctx.fillStyle = '#f69027'
  ctx.fill()
  const map = new T.CanvasTexture(c)
  map.colorSpace = T.SRGBColorSpace
  const face = new T.Mesh(
    new T.CircleGeometry(14.52 / 680, 96),
    new T.MeshBasicMaterial({ map, toneMapped: false }),
  )
  face.rotation.x = 0.638 - PI / 2
  face.position.set(155.75, 31.94 * cos(0.638), 31.94 * sin(0.638)).divideScalar(680)
  arm.add(face)
  return face
}
export function markers(scene) {
  const g = new T.Group()
  scene.add(g)
  g.position.set(5.06, 0, -0.4)
  box(g, 0.64, 0.038, 0.086, 0, 0.031, 0, 0x272830)
  for (const s of [-1, 1]) box(g, 0.058, 0.025, 0.37, s * 0.231, 0.014, 0, 0x29292c)
  for (let i = 0; i < 3; i++) {
    for (const [w, h, z, col] of [
      [0.526, 0.072, 0, 0xc30000],
      [0.492, 0.03, -0.018, 0xff593b],
    ]) {
      const bar = box(
        g,
        w,
        h,
        0.028,
        0.147 * sin((i * 2 * PI) / 3),
        0.249 - 0.147 * cos((i * 2 * PI) / 3),
        z,
        col,
        false,
      )
      bar.rotation.z = (i * 2 * PI) / 3
    }
  }
  contact(g, 0, 0, 1, 0.53)
  box(g, 0.19, 0.04, 0.043, 0.475, 0.024, -0.22, 0xde3e10)
  box(g, 0.047, 0.054, 0.053, 0.38, 0.028, -0.22, 0xffdf87, false)
  const c = document.createElement('canvas')
  c.width = c.height = 128
  const ctx = c.getContext('2d')
  const grad = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  grad.addColorStop(0, '#fff')
  grad.addColorStop(0.5, '#ffffff90')
  grad.addColorStop(1, '#ffffff00')
  ctx.fillStyle = grad
  ctx.fillRect(0, 0, 128, 128)
  const map = new T.CanvasTexture(c)
  const puffs = Array.from({ length: 35 }, (_, i) => {
    const p = new T.Sprite(
      new T.SpriteMaterial({
        map,
        transparent: true,
        depthWrite: false,
        toneMapped: false,
        color: i ? 0xff5135 : 0xff4a0a,
      }),
    )
    g.add(p)
    return p
  })
  return {
    g,
    animate(t) {
      puffs.forEach((p, i) => {
        const u = i ? (t * 0.65 + i / 34) % 1 : 0
        p.scale.setScalar(i ? 0.071 + u * 0.73 : 0.22 + 0.025 * sin(48 * t))
        p.material.opacity = i ? 0.43 * (1 - u) : 1
        p.position.set(
          0.375 + u * (0.24 + 0.142 * sin(i * 5 + t * 3)),
          0.059 + u * 1.47,
          -0.22 + u * u * 1.15,
        )
        p.material.color.setRGB(1, 0.046 + u * 0.68, 0.018 + u * 0.57)
      })
    },
  }
}
// Soft scattering around the existing rear amber lamp meshes.
export function flash(van) {
  const c = document.createElement('canvas')
  c.width = c.height = 96
  const p = c.getContext('2d'),
    g = p.createRadialGradient(48, 48, 0, 48, 48, 48)
  g.addColorStop(0, '#ffffd9')
  g.addColorStop(0.34, '#ffad16c0')
  g.addColorStop(1, '#fa6e0000')
  p.fillStyle = g
  p.fillRect(0, 0, 96, 96)
  const map = new T.CanvasTexture(c)
  const mat = new T.SpriteMaterial({
    map,
    transparent: true,
    depthWrite: false,
    toneMapped: false,
    blending: T.AdditiveBlending,
  })
  for (const side of [-1, 1]) {
    const a = new T.Sprite(mat)
    a.position.set(side * 0.634, 1.049, -2.483)
    a.scale.set(0.58, 0.224, 1)
    a.renderOrder = 5
    van.getObjectByName('Liftgate').add(a)
  }
  return (on) => {
    mat.visible = on
  }
}
