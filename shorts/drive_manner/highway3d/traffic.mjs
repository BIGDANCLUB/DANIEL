import * as T from 'three'
import { model, finish, contact } from './studio.mjs'

const sources = new Map()
export async function vehicle(type, colour) {
  if (!sources.has(type)) sources.set(type, model(type))
  const car = (await sources.get(type)).clone()
  car.name = type
  const config = car.getObjectByName('World').userData
  const [w, , length] = config.size
  const paint = new Map(),
    wheels = []
  car.traverse((o) => {
    if (o.name.startsWith('Wheel_') && o.parent.name === 'World') wheels.push(o)
    if (type === 'patrol' && o.material?.name === 'Window') o.material.opacity = 0.14
    if (colour !== undefined && o.material?.name === 'Paint') {
      const m = o.material
      if (!paint.has(m)) {
        const changed = m.clone()
        changed.color.set(colour)
        paint.set(m, changed)
      }
      o.material = paint.get(m)
    }
  })
  car.travel = (metres) => wheels.forEach((o) => (o.rotation.x = metres / config.radius))
  contact(car, 0, 0, 1.56 * w, 1.31 * length)
  for (const a of config.axles)
    for (const s of [-1, 1])
      contact(car, s * (w / 2 - (config.radius > 0.38 ? 0.181 : 0.136)), a, 0.66, 1, 0.005, 0.92)
  if (type === 'patrol') car.beacon = beacon(car)
  return finish(car)
}

function beacon(car) {
  const lamps = []
  car.getObjectByName('Lightbar').traverse((o) => {
    if (o.material && ['Lamp core', 'Flare', 'Ruby lens'].includes(o.material.name)) {
      o.material = o.material.clone()
      lamps.push(o.material)
    }
  })
  const rotors = ['LA', 'LB', 'RA', 'RB'].map((k) => car.getObjectByName('Rotor' + k))
  const texture = haloTexture()
  const glows = rotors.map((o) => {
    const light = new T.Sprite(
      new T.SpriteMaterial({
        map: texture,
        color: 0xff2c21,
        blending: T.AdditiveBlending,
        transparent: true,
        depthWrite: false,
        toneMapped: false,
      }),
    )
    light.position.set(0, 0, 0.14)
    light.scale.set(0.66, 0.49, 1)
    light.renderOrder = 3
    o.add(light)
    return light
  })
  return function animate(t, enabled = true) {
    const a = 2 * Math.PI * 1.56 * t
    rotors.forEach((o, i) => (o.rotation.y = (i < 2 ? 1 : -1) * a + i * 0.683))
    glows.forEach((o, i) => {
      o.visible = enabled
      o.material.opacity = 0.28 + 0.72 * Math.cos(a + i * 0.68) ** 6
    })
    for (const m of lamps) {
      m.emissiveIntensity = enabled
        ? { 'Lamp core': 1.44, 'Ruby lens': 0.94, Flare: 6.2 }[m.name] * (0.69 + 0.58 * Math.cos(a) ** 4)
        : 0
    }
  }
}

// Reflected red scattering immediately around a passing reflector. The lamp itself
// has separate geometry and remains visible with this effect disabled.
function haloTexture() {
  const n = 96
  const c = document.createElement('canvas')
  c.width = c.height = n
  const ctx = c.getContext('2d')
  const g = ctx.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2)
  for (const [x, a] of [
    [0, 1],
    [0.1, 0.88],
    [0.19, 0.46],
    [0.38, 0.19],
    [0.75, 0.029],
    [1, 0],
  ])
    g.addColorStop(x, 'rgba(255,255,255,' + a + ')')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, n, n)
  return new T.CanvasTexture(c)
}

export function displayFrame(patrol, tex) {
  const monitor = patrol.getObjectByName('Monitor')
  const m = monitor.material
  // A cloned car shares most materials. Its video belongs only to this instance.
  if (!monitor.userData.ownScreen) {
    monitor.material = m.clone()
    monitor.userData.ownScreen = true
  }
  const screen = monitor.material
  screen.map = tex.clone()
  screen.map.flipY = false
  screen.map.needsUpdate = true
  screen.toneMapped = false
  screen.needsUpdate = true
}
