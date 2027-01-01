import * as T from 'three'

// まわりの映りこみ。avenue.jpg（町・木・道）に、本当の明るさの差（空＝明るい、地面＝暗め、細長い光の帯）をつける。
// 黒い塗装は光の4%しか返さないので、明るさが1までの画像だと、つや消しに見える。
let city
function reflection() {
  return (city ??= new T.ImageLoader().loadAsync(new URL('./out/avenue.jpg', import.meta.url).href).then((im) => {
    const W = 1024, H = 512, cv = document.createElement('canvas'); cv.width = W; cv.height = H
    const g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, W, H)
    const src = g.getImageData(0, 0, W, H).data, out = new Uint16Array(W * H * 4), lin = (v) => ((v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)
    const S = T.MathUtils.smoothstep, half = T.DataUtils.toHalfFloat
    for (let y = 0; y < H; y++) {
      const el = 90 - (y + .5) / H * 180
      for (let x = 0; x < W; x++) {
        const k = (y * W + x) * 4, a = (x + .5) / W * 2 * Math.PI; let c = [lin(src[k]), lin(src[k + 1]), lin(src[k + 2])]
        if (el > 0) {
          const tree = c[2] < c[1] * 1.08 && c[0] < .25 ? 1 : 0, sky = [1.0, 1.10, 1.26], up = [.34, .55, .98], q = S(el, 4, 62)
          const cloud = .55 * S(Math.sin(a * 3 + .7) * Math.sin(el * .09 + a * 2) + .35 * Math.sin(a * 7 + el * .2), .25, .9) * S(el, 12, 24)
          const open = sky.map((v, n) => (v * (1 - q) + up[n] * q) * STYLE.sky + cloud * STYLE.sky), town = S(el, 23 - 2, 23 + 1)
          const wall = Math.max(...c) > .28 || tree || c.every((v) => v < .2) ? 1 : 0
          c = el > 23 || !wall ? open : c.map((v) => v * (tree ? 1.5 : 2.3))
          const strip = S(el, 30, 31.5) * (1 - S(el, 36, 37.5)); c = c.map((v) => v + STYLE.strip * strip * (.55 + .45 * Math.cos(a * 2 - .6)))   // 長い光の帯
        } else { const d = -el, near = 1 - S(d, 3, 15), q = S(d, 12, 60); c = [.40, .41, .43].map((v, n) => ((v * 1.35 * near + .085 * (1 - near) * (1 - .55 * q)) + .5 * S(d, 17, 18) * (1 - S(d, 19.5, 20.5)) * .45) * STYLE.ground) }   // 遠くの道＝明るい、足もと＝暗い、白線が1本
        for (let n = 0; n < 3; n++) out[((H - 1 - y) * W + x) * 4 + n] = half(c[n]); out[((H - 1 - y) * W + x) * 4 + 3] = half(1)
      }
    }
    const t = new T.DataTexture(out, W, H, T.RGBAFormat, T.HalfFloatType); t.mapping = T.EquirectangularReflectionMapping; t.colorSpace = T.LinearSRGBColorSpace; t.minFilter = t.magFilter = T.LinearFilter; t.needsUpdate = true; return t
  }))
}
export const STYLE = { sky: 1.7, strip: 2.6, ground: .8 }

// [gain, roughness, clearcoat, clearcoat roughness]
const finishes = {
  Body: [1.3, 0.34, 1, 0.02],
  Roof: [1.0, 0.30, 1, 0.05],
  Paint: [1.3, 0.34, 1, 0.02],
  Glass: [1.0, 0.06, 1, 0.03],
  Privacy: [1.2, 0.07, 1, 0.03],
  Windshield: [.9, 0.06, 1, 0.03],
  Chrome: [.78, 0.12],
  'Bright edge': [.9, 0.09],
  'Black nickel': [.9, 0.16],
  Machine: [.72, 0.22],
  'Shadow chrome': [.8, 0.2],
  Mirror: [1.2, 0.055],
  Piano: [1.1, 0.25, 0.9, 0.06],
  Graphite: [1.23, 0.32],
  Seal: [0.9, 0.51],
  Rubber: [0.9, 0.73],
  Sidewall: [.9, 0.57],
  Tread: [0.85, 0.74],
  Rotor: [1.1, 0.34],
  Lens: [1.65, 0.075, 1, 0.058],
  'Optical glass': [2.35, 0.12, 1, 0.07],
  Projector: [1.9, 0.14, 1, 0.085],
  Crystal: [1.9, 0.13, 1, 0.075],
  Garnet: [1.5, 0.18, 1, 0.085],
  Ruby: [1.65, 0.2, 1, 0.095],
}

const names = {
  Window: 'Glass',
  Tint: 'Privacy',
  'Blue glass': 'Optical glass',
  Housing: 'Lamp shell',
  Beam: 'Projector',
  Stop: 'Ruby',
  Brake: 'Garnet',
  Blade: 'Machine',
}
finishes['Lamp shell'] = [1.2, 0.23, 0.92, 0.08]
const body = new Set(['Body', 'Roof', 'Paint'])
const windows = { Glass: 0x163139, Privacy: 0x10222b, Windshield: 0x10232f }
const grains = new Map()

// Material-space variation. The clear surface stays smooth and mipmaps integrate
// the metal particles at distance. Do not change a shared source geometry.
function flakes(mesh, m, amount) {
  // The van has a continuous projection baked in uv1. Generated maps
  // share a material but need an independent uv3 on every mesh.
  if (amount === 1 && m.roughnessMap?.name === 'Flake' && m.roughnessMap.channel === 1) return
  if (m.roughnessMap && m.roughnessMap.name !== 'Flake') return
  const k = T.MathUtils.clamp(amount, 0, 2)
  if (!k) {
    m.roughnessMap = m.metalnessMap = null
    m.roughness *= 0.824
    m.metalness *= 0.882
    return
  }
  if (!grains.has(k)) {
    const data = new Uint8ClampedArray(256 * 256 * 4)
    let seed = 327
    for (let i = 0; i < data.length; i += 4) {
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
      const noise = (seed / 4294967296 - 0.5) * 3.46 * k
      data.set([255, 210 - 39 * noise, 225 + 29 * noise, 255], i)
    }
    const map = new T.DataTexture(new Uint8Array(data.buffer), 256, 256)
    map.wrapS = map.wrapT = T.RepeatWrapping
    map.generateMipmaps = true
    map.minFilter = T.LinearMipmapLinearFilter
    map.magFilter = T.LinearFilter
    map.channel = 3
    map.name = 'Flake'
    map.needsUpdate = true
    grains.set(k, map)
  }
  if (!mesh.geometry.attributes.uv3) {
    const g = mesh.geometry,
      p = g.attributes.position,
      uv = []
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        y = p.getY(i),
        z = p.getZ(i)
      uv.push((x + 0.77 * z) / 0.33, (y + 0.48 * x - 0.51 * z) / 0.33)
    }
    const copy = new T.BufferGeometry()
    copy.name = g.name
    copy.groups = g.groups.map((group) => ({ ...group }))
    copy.setDrawRange(g.drawRange.start, g.drawRange.count)
    copy.setIndex(g.index)
    for (const [name, attr] of Object.entries(g.attributes)) copy.setAttribute(name, attr)
    copy.setAttribute('uv3', new T.Float32BufferAttribute(uv, 2))
    mesh.geometry = copy
  }
  m.metalnessMap = m.roughnessMap = grains.get(k)
}

function footprints(root, opacity) {
  const car = root.getObjectByName('Car')
  const wheels = car?.userData.wheels
  if (!wheels?.centers || !opacity || car.children.some((o) => o.name === 'Tyre contact')) return
  const n = 64,
    data = new Uint8Array(n * n * 4)
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const r = ((x - 31.5) / 32) ** 2 + ((y - 31.5) / 32) ** 2
      data[4 * (y * n + x) + 3] = 255 * (1 - T.MathUtils.smoothstep(r, 0.04, 1)) ** 2
    }
  const map = new T.DataTexture(data, n, n)
  map.magFilter = map.minFilter = T.LinearFilter
  map.needsUpdate = true
  const mat = new T.MeshBasicMaterial({ name: 'Contact', map, transparent: true, opacity, depthWrite: false })
  const pos = [],
    uv = [],
    ix = []
  for (const [x, , z] of Object.values(wheels.centers)) {
    const i = pos.length / 3
    for (const [a, b] of [
      [-1, -1],
      [-1, 1],
      [1, 1],
      [1, -1],
    ]) {
      pos.push(x + a * 0.57 * wheels.radius, 0.009, z + b * 0.64 * wheels.radius)
      uv.push((a + 1) / 2, (b + 1) / 2)
    }
    ix.push(i, i + 1, i + 2, i, i + 2, i + 3)
  }
  const g = new T.BufferGeometry()
  g.setAttribute('position', new T.Float32BufferAttribute(pos, 3))
  g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
  g.setIndex(ix)
  const shadow = new T.Mesh(g, mat)
  shadow.name = 'Tyre contact'
  shadow.renderOrder = -1
  car.add(shadow)
}

// Call after finish(), before lamps() splits the lens materials.
export async function applyCarLook(
  root,
  {
    color,
    roof,
    flake = 1,
    glass = {},
    environment,
    intensity = 1,
    rotation = 0.38,
    aliases = {},
    contact = 0.84,
  } = {},
) {
  const map = environment ?? (await reflection())
  const seen = new Map()
  root.traverse((o) => {
    const src = o.material
    if (!src?.isMeshStandardMaterial) return
    const name = aliases[src.name] ?? names[src.name] ?? src.name
    const profile = finishes[name]
    if (!profile) return
    if (!seen.has(src)) {
      const [gain, rough, coat, finish] = profile
      let m
      if (coat && !src.isMeshPhysicalMaterial) {
        m = new T.MeshPhysicalMaterial()
        T.MeshStandardMaterial.prototype.copy.call(m, src)
        m.defines = { STANDARD: '', PHYSICAL: '' }
      } else m = src.clone()
      m.envMap = map
      m.envMapIntensity = gain * intensity
      m.envMapRotation.y = rotation
      m.roughness = rough
      if (coat) {
        m.clearcoat = coat
        m.clearcoatRoughness = finish
      }
      if (body.has(name)) {
        const tint = name === 'Roof' ? roof : color
        if (tint !== undefined) m.color.set(tint)
        // 明るい色の車は、自分の色でも光を返すので、映りこみをひかえめにする
        const lum = .2126 * m.color.r + .7152 * m.color.g + .0722 * m.color.b
        m.envMapIntensity *= 1 - .55 * T.MathUtils.smoothstep(lum, .12, .75)
      }
      if (windows[name]) {
        m.color.set(windows[name])
        m.transparent = true
        m.depthWrite = false
        m.forceSinglePass = true
        m.opacity = glass[name] ?? m.opacity
      }
      seen.set(src, m)
    }
    o.material = seen.get(src)
    if (body.has(name)) flakes(o, o.material, flake)
  })
  footprints(root, contact)
  return root
}
