// DM-019. The model, lamp controls and shadow cards all use the car's local metres.
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

const cache = new Map()
let scatter, shadow
function gradient(stops) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 128
  const ctx = canvas.getContext('2d')
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  for (const [r, a] of stops) g.addColorStop(r, 'rgba(255,255,255,' + a + ')')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 128, 128)
  return new T.CanvasTexture(canvas)
}

function contact(car, x, z, w, l, y, opacity) {
  shadow ??= gradient([
    [0, 1],
    [0.45, 0.91],
    [0.75, 0.49],
    [1, 0],
  ])
  const mat = new T.MeshBasicMaterial({
    name: 'Contact',
    color: 0,
    map: shadow,
    transparent: true,
    opacity,
    depthWrite: false,
  })
  const patch = new T.Mesh(new T.PlaneGeometry(w, l), mat)
  patch.name = 'Contact'
  patch.rotation.x = -Math.PI / 2
  patch.position.set(x, y, z)
  patch.renderOrder = -1
  car.add(patch)
}

function glow(node, { p, n, width }) {
  scatter ??= gradient([
    [0, 1],
    [0.07, 0.85],
    [0.22, 0.36],
    [0.38, 0.17],
    [0.62, 0.052],
    [1, 0],
  ])
  const light = new T.Sprite(
    new T.SpriteMaterial({
      color: 0xff3021,
      map: scatter,
      blending: T.AdditiveBlending,
      transparent: true,
      depthWrite: false,
      toneMapped: false,
    }),
  )
  light.position.fromArray(p)
  light.name = 'Glow'
  light.scale.set(width * 1.44, width, 1)
  light.renderOrder = 4
  const axis = new T.Vector3(...n).normalize()
  const eye = new T.Vector3()
  light.onBeforeRender = (renderer, scene, camera) => {
    camera.getWorldPosition(eye)
    node.worldToLocal(eye).sub(light.position).normalize()
    const k = T.MathUtils.smoothstep(eye.dot(axis), -0.08, 0.78)
    light.material.opacity = k * light.userData.power
  }
  node.add(light)
  return light
}

const levels = {
  Beacon: { Ruby: 0.29, 'Ruby lens': 0.62, 'Lamp core': 2.75, Flare: 6.25, Reflector: 0.86 },
  Brake: { Stop: 1.5, 'Brake strip': 4.1 },
  Signal: { Indicator: 4.4 },
  Headlight: { Headlamp: 5, Projector: 1.65, 'Day running': 1.1 },
}
const colors = {
  Beacon: 0xff0813,
  Brake: 0xff0a04,
  Signal: 0xff7800,
  Headlight: 0xe5f4ff,
}

function bank(node, halos) {
  const { role, side, emitters } = node.userData
  const kind = Object.keys(levels).find((k) => role.startsWith(k))
  const materials = []
  node.traverse((o) => {
    if (!o.isMesh) return
    const tag = o.material.name
    const intensity = levels[kind][tag]
    if (!intensity) return
    const m = (o.material = o.material.clone())
    m.emissive.setHex(tag === 'Flare' ? 0xff9682 : colors[kind])
    materials.push([m, intensity, tag === 'Day running' ? 0.28 : 0])
  })
  const sprites = halos ? emitters.map((e) => glow(node, e)) : []
  return {
    kind,
    side,
    set(power) {
      for (const [m, value, idle] of materials) m.emissiveIntensity = idle + power * value
      for (const light of sprites) {
        light.visible = power > 0.005
        light.userData.power = power
      }
    },
  }
}

const clamp = (value) => T.MathUtils.clamp(Number(value), 0, 1)
const mod = (t, period) => T.MathUtils.euclideanModulo(t, period)

// Attach once to a loaded gltf.scene. All mutable optical materials are per instance.
export function rigAmbulance(car, { shadows = true, halos = true, spill = true } = {}) {
  if (car.siren) return car
  const get = (n) => {
    const o = car.getObjectByName(n)
    if (!o) throw Error('Missing ambulance node ' + n)
    return o
  }
  const config = get('World').userData
  const wheels = config.wheelNodes.map(get)
  const sources = []
  car.traverse((o) => {
    if (o.userData.role && o.userData.emitters) sources.push(o)
    if (!o.isMesh) return
    const m = o.material
    o.castShadow = !m.transparent && m.name !== 'Marking'
    o.receiveShadow = true
    if (m.transparent) {
      m.forceSinglePass = true
      m.depthWrite = false
    }
    if (m.name === 'Marking') {
      m.alphaToCoverage = true
      m.map.anisotropy = 8
    }
  })
  const banks = sources.map((o) => bank(o, halos))
  if (shadows) {
    contact(car, 0, 0, 3.02, 7.12, 0.004, 0.77)
    for (const wheel of wheels) contact(car, wheel.position.x, wheel.position.z, 0.69, 1.07, 0.005, 0.92)
  }
  // Fixed light count to avoid shader recompilation on alternate frames.
  const pool = []
  if (spill) {
    for (const [name, x, y, z, power, range] of [
      ['Roof', 0.76, 2.69, 2.28, 3.7, 4.4],
      ['Grille', 0.34, 0.86, 3.18, 1.72, 3.35],
      ['Side', 1.29, 2.29, -0.435, 0.58, 2.3],
      ['Rear', 0.82, 2.5, -2.97, 2.95, 4.1],
    ]) {
      const light = new T.PointLight(0xff0710, 0, range, 2)
      light.name = 'Spill' + name
      light.position.set(0, y, z)
      pool.push({ light, x, power })
      car.add(light)
    }
  }
  car.travel = (metres) => {
    for (const wheel of wheels) wheel.rotation.x = metres / config.radius
    return car
  }
  car.flash = (left = 0, right = 0) => {
    const L = clamp(left),
      R = clamp(right)
    for (const b of banks) if (b.kind === 'Beacon') b.set(b.side === 'L' ? L : R)
    for (const { light, x, power } of pool) {
      light.position.x = (x * (L - R)) / Math.max(0.001, L + R)
      light.intensity = power * Math.max(L, R)
    }
    return car
  }
  car.siren = (seconds, enabled = true) => {
    if (!enabled) return car.flash(0, 0)
    // Two short pulses on one side, then the opposite side, timed from scene time.
    const pulse = (t) => {
      const p = mod(t, 0.72)
      const d = Math.min(Math.abs(p - 0.048), Math.abs(p - 0.205), Math.abs(p - 0.768))
      return 1 - T.MathUtils.smoothstep(d, 0.047, 0.079)
    }
    return car.flash(pulse(seconds), pulse(seconds + 0.36))
  }
  car.brake = (value = true) => {
    for (const b of banks) if (b.kind === 'Brake') b.set(clamp(value))
    return car
  }
  car.headlights = (value = true) => {
    for (const b of banks) if (b.kind === 'Headlight') b.set(clamp(value))
    return car
  }
  car.signal = (direction = false, seconds) => {
    const side = { left: 'L', right: 'R', both: 'hazard', true: 'hazard' }[direction] || direction
    const on = seconds === undefined || mod(seconds, 0.72) < 0.36
    for (const b of banks)
      if (b.kind === 'Signal') b.set(Number(on && (side === 'hazard' || side === b.side)))
    return car
  }
  const doors = ['Door_R', 'Door_L', 'Slide_R', 'Slide_L', 'Liftgate'].map(get)
  const home = doors.map((d) => d.position.clone())
  car.door = (name, fraction) => {
    const i = doors.findIndex((d) => d.name === name)
    if (i < 0) throw Error('Unknown door ' + name)
    const d = doors[i],
      q = clamp(fraction)
    if (i < 2) d.rotation.y = q * T.MathUtils.degToRad(d.userData.degreesOpen)
    else if (i === 4) d.rotation.x = q * T.MathUtils.degToRad(d.userData.degreesOpen)
    else {
      d.position.copy(home[i])
      d.position.x += (i === 2 ? -1 : 1) * 0.144 * T.MathUtils.smoothstep(q, 0, 0.14)
      d.position.z += d.userData.travel * T.MathUtils.smoothstep(q, 0.05, 1)
    }
    return car
  }
  car.travel(0).flash().brake(false).signal().headlights(false)
  return car
}

export async function ambulance({ far = false, ...options } = {}) {
  const name = far ? 'ambulance_far' : 'ambulance'
  if (!cache.has(name)) {
    const url = new URL('./out/' + name + '.glb', import.meta.url)
    cache.set(
      name,
      new GLTFLoader()
        .loadAsync(url.href)
        .then((g) => g.scene)
        .catch((error) => {
          cache.delete(name)
          throw error
        }),
    )
  }
  const car = (await cache.get(name)).clone()
  car.name = name
  return rigAmbulance(car, options)
}

export default ambulance
