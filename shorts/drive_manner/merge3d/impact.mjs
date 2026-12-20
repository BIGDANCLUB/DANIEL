import * as T from 'three'

// Contact for the two specific bumpers at a lateral offset of 0.52 m.
// The plate bracket and the lower left return of the spoiler take the load.
import { compression } from './motion.mjs'
const bell = (x) => Math.exp(-x * x)
const smooth = (a, b, x) => {
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)))
  return t * t * (3 - 2 * t)
}

function press(x, y, z, m) {
  if (z < 2.18 || y > 0.74 || x < -0.44 || x > 0.8) return 0
  const plate =
    m === 'Plate' ||
    (m === 'Chrome' && z > 2.5304) ||
    (m === 'Piano' && z > 2.5089) ||
    (m === 'Satin' && z > 2.5429)
  if (plate && Math.abs(x) < 0.19 && y > 0.343 && y < 0.543) return compression + 0.006 * (x - 0.16)
  const bracket =
    (1 - smooth(0.188, 0.37, Math.abs(x))) * smooth(0.255, 0.34, y) * (1 - smooth(0.551, 0.714, y))
  const band = y - 0.237 - (x - 0.445) * 0.183
  const fold = bell((x - 0.487 + band * 0.41) / 0.071) * bell(band / 0.063)
  const rim = bell((x - 0.46) / 0.156) * bell(band / 0.127)
  const lower = bell((y - 0.238) / 0.065) * bell((x - 0.217) / 0.239)
  const dip = 0.012 * rim + 0.022 * fold + 0.01 * lower + 0.0032 * rim * Math.sin(71 * x + 13 * y)
  return smooth(2.18, 2.41, z) * Math.max(0.021 * bracket, dip)
}

// Uneven flaked edges and long, fine scratches in the direction of the scrape.
// UVs are in the original local surface coordinates. All strips follow the actual
// bumper triangles, including on the vertical and bevelled parts of the grille.
function scuffMap(rear, dark) {
  const c = document.createElement('canvas')
  c.width = 768
  c.height = 256
  let state = rear ? 471 : 143
  const rand = () => (state = (1664525 * state + 1013904223) >>> 0) / 4294967296
  const ctx = c.getContext('2d')
  for (let i = 0; i < 236; i++) {
    const x = 389 + (rand() + rand() - 1) * 271
    const y = 126 + (rand() + rand() - 1) * 75 + (x - 384) * (rear ? -0.067 : 0.167)
    const width = (0.1 + rand() ** 4) * Math.min(235, x - 25, 743 - x)
    const h = (i < 19 ? 5 : 1) * rand() + 0.8
    ctx.fillStyle = rear ? (rand() < 0.76 ? '#363432' : '#958e85') : rand() < 0.64 ? '#e3e1d7' : '#5a5651'
    if (dark) ctx.fillStyle = i < 19 ? "#a29d99" : "#e8e4db"
    ctx.globalAlpha = 0.35 + 0.64 * rand()
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate((rear ? -0.057 : 0.16) + (rand() - 0.5) * 0.116)
    ctx.beginPath()
    ctx.moveTo(-width, 0)
    for (let j = -8; j <= 8; j++) ctx.lineTo((width * j) / 9, -h * (0.4 + rand() * 1.4))
    ctx.lineTo(width, 0)
    for (let j = 8; j >= -8; j--) ctx.lineTo((width * j) / 9, h * (0.2 + rand()))
    ctx.fill()
    ctx.restore()
  }
  const map = new T.CanvasTexture(c)
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 4
  return map
}

function scuff(root, rear, centre, width, height, material) {
  const [x, y] = centre
  const layers = []
  root.traverse((o) => {
    if (!o.isMesh || !o.geometry.index || (rear && o.material.name !== 'Paint')) return
    const { position: p, normal: n } = o.geometry.attributes
    const idx = o.geometry.index.array
    const ids = []
    // Use the source index buffer as a stencil. Large faces that straddle the
    // scuff are kept too. No patch extends past a silhouette or bridges a hole.
    for (let j = 0; j < idx.length; j += 3) {
      const a = idx[j],
        b = idx[j + 1],
        d = idx[j + 2]
      if (rear ? p.getZ(a) > -2.23 : p.getZ(a) < 2.29) continue
      if (
        Math.max(p.getX(a), p.getX(b), p.getX(d)) < x - width / 2 ||
        Math.min(p.getX(a), p.getX(b), p.getX(d)) > x + width / 2 ||
        Math.max(p.getY(a), p.getY(b), p.getY(d)) < y - height / 2 ||
        Math.min(p.getY(a), p.getY(b), p.getY(d)) > y + height / 2
      )
        continue
      ids.push(a, b, d)
    }
    if (!ids.length) return
    const uv = new T.BufferAttribute(new Float32Array(2 * p.count), 2)
    for (const i of ids) uv.setXY(i, (p.getX(i) - x) / width + 0.5, (p.getY(i) - y) / height + 0.5)
    const g = new T.BufferGeometry()
    g.setIndex(ids)
    g.setAttribute('uv', uv)
    g.setAttribute('position', p)
    g.setAttribute('normal', n)
    const film = new T.Mesh(g, material)
    film.name = rear ? 'RearScuff' : 'ChinScuff'
    film.renderOrder = 1
    film.receiveShadow = true
    layers.push(film)
  })
  root.add(...layers)
  return layers
}

function abrasion(rear, dark = false) {
  return new T.MeshStandardMaterial({
    name: rear ? 'Paint transfer' : 'Primer',
    map: scuffMap(rear, dark),
    transparent: true,
    depthWrite: false,
    side: T.DoubleSide,
    polygonOffset: true,
    polygonOffsetFactor: -1,
    polygonOffsetUnits: -1,
    roughness: 0.85,
    forceSinglePass: true,
  })
}

export function bumpers(van, sedan) {
  const nose = van.getObjectByName('Nose')
  if (!nose || nose.getObjectByName('ChinScuff') || sedan.getObjectByName('RearScuff'))
    throw Error('Install bumpers once, on van and sedan')
  const pieces = []
  for (const root of [nose, van.getObjectByName('Frame')])
    root.traverse((o) => {
      if (!o.isMesh) return
      const src = o.geometry
      const p = src.attributes.position
      const n = src.attributes.normal
      const change = []
      for (let i = 0; i < p.count; i++) {
        const depth = press(p.getX(i), p.getY(i), p.getZ(i), o.material.name)
        if (depth > 1e-7) change.push([i, depth])
      }
      if (!change.length) return
      const dest = (o.geometry = src.clone())
      const pos = dest.attributes.position
      const normal = dest.attributes.normal
      for (const [i, depth] of change) pos.setZ(i, p.getZ(i) - depth)
      dest.computeVertexNormals()
      const v = new T.Vector3()
      for (const row of change) {
        const i = row[0]
        v.fromBufferAttribute(normal, i)
        if (v.lengthSq() < 0.01) v.fromBufferAttribute(n, i)
        if (v.x * n.getX(i) + v.y * n.getY(i) + v.z * n.getZ(i) < 0) v.negate()
        row.push(v.x, v.y, v.z)
      }
      normal.copyArray(n.array)
      pos.copyArray(p.array)
      for (const a of [pos, normal]) a.setUsage(T.DynamicDrawUsage)
      pieces.push({ src, dest, change })
    })
  const front = abrasion(false),
    back = abrasion(true, sedan.getObjectByName('Car')?.userData.model === 'luxury_sedan')
  const layers = [
    ...scuff(nose, false, [0.481, 0.219], 0.3, 0.098, front),
    ...scuff(sedan.getObjectByName('Fascia'), true, [-0.36, 0.372], 0.229, 0.076, back),
  ]
  let weight = -1
  function set(value) {
    if (!Number.isFinite(value)) throw TypeError('Pass a finite damage value')
    value = T.MathUtils.clamp(value, 0, 1)
    if (value === weight) return value
    weight = value
    for (const { src, dest, change } of pieces) {
      const { position: p, normal: n } = src.attributes
      const { position: a, normal: b } = dest.attributes
      const v = new T.Vector3()
      for (const [i, depth, x, y, z] of change) {
        a.setZ(i, p.getZ(i) - value * depth)
        v.fromBufferAttribute(n, i)
        if (value)
          v.set(
            x * value + n.getX(i) * (1 - value),
            y * value + n.getY(i) * (1 - value),
            z * value + n.getZ(i) * (1 - value),
          ).normalize()
        b.setXYZ(i, v.x, v.y, v.z)
      }
      a.needsUpdate = b.needsUpdate = true
    }
    for (const layer of layers) layer.visible = value > 0
    front.opacity = value * 0.84
    back.opacity = value * 0.76
    return value
  }
  set(0)
  return { set, pieces, layers }
}
