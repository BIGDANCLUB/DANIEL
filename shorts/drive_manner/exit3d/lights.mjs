import * as T from 'three'
import { lamps, flash } from '../merge3d/lights.mjs'

let lightMap
function scatter(root, p, colour, w, h) {
  if (!lightMap) {
    const c = document.createElement('canvas')
    c.width = c.height = 128
    const ctx = c.getContext('2d'),
      g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
    for (const [d, a] of [
      [0, 1],
      [0.105, 0.91],
      [0.205, 0.49],
      [0.39, 0.2],
      [0.65, 0.056],
      [1, 0],
    ])
      g.addColorStop(d, 'rgba(255,255,255,' + a + ')')
    ctx.fillStyle = g
    ctx.fillRect(0, 0, 128, 128)
    lightMap = new T.CanvasTexture(c)
  }
  const bulb = new T.Sprite(
    new T.SpriteMaterial({
      map: lightMap,
      color: colour,
      blending: T.AdditiveBlending,
      toneMapped: false,
      transparent: true,
      depthTest: true,
      depthWrite: false,
    }),
  )
  bulb.renderOrder = 5
  bulb.position.fromArray(p)
  bulb.scale.set(w, h, 1)
  root.add(bulb)
  return (k) => {
    bulb.visible = k > 0
    bulb.material.opacity = k
  }
}

function lens(root, group, material, fn) {
  root.getObjectByName(group)?.traverse((o) => {
    if (o.material?.name !== material) return
    o.material = o.material.clone()
    fn(o.material)
  })
}

// The cab and the container have independent local transforms. Keep markers,
// rear lenses and headlamps separate, even when their glTF material is shared.
export function controls(root, type, passing = false) {
  const lorry = type === 'lorry' || type === 'delivery',
    truck = type === 'kei_truck'
  const commercial = lorry || truck
  const rear = lorry ? 'Container' : 'FlatBed'
  const k = type === 'delivery' ? 0.801 : 1
  const brake = [],
    amber = [],
    beam = []
  const passenger = !['van', 'kei'].includes(type) && !commercial
  if (passenger) {
    // Tinted unlit rear strips. Keep the front running lamps on.
    lens(root, 'Fascia', 'Day running', (m) => {
      m.emissiveIntensity = 0.065
      m.color.setHex(0x85888e)
    })
  }
  const paired = commercial ? null : lamps(root, type)
  if (commercial) {
    for (const name of ['Stop', 'Brake strip'])
      lens(root, rear, name, (m) => {
        m.toneMapped = false
        m.emissive.setHex(0xff0906)
        brake.push((on) => (m.emissiveIntensity = on ? (name === 'Stop' ? 0.59 : 4.3) : 0.018))
      })
    for (const part of [rear, 'Cab'])
      lens(root, part, 'Indicator', (m) => {
        m.emissive.setHex(0xff6301)
        amber.push((on) => (m.emissiveIntensity = on ? 5.7 : 0))
      })
  }
  const z = lorry
    ? type === 'lorry'
      ? 5.63
      : 2.87
    : truck
      ? 1.681
      : { sedan: 2.371, compact: 1.947, wagon: 2.306 }[type]
  if (passing) {
    lens(root, lorry ? 'Cab' : 'Fascia', 'Projector', (m) => {
      m.emissive.setHex(0xf3faff)
      m.toneMapped = false
      beam.push((v) => {
        m.emissiveIntensity = v * 6
      })
    })
  }
  for (const s of [-1, 1]) {
    if (commercial) {
      const p = truck ? 1.636 : z + 0.151
      brake.push(
        scatter(
          root,
          truck ? [s * 0.43, 0.53, -p] : [s * 0.822 * k, 0.89 * k, -p],
          0xff1009,
          0.53 * k,
          0.38 * k,
        ),
      )
      amber.push(
        scatter(
          root,
          truck ? [s * 0.604, 0.514, -p] : [s * 1.065 * k, 0.86 * k, -p],
          0xff8405,
          0.51 * k,
          0.42 * k,
        ),
      )
    }
    if (type === 'van' && s > 0) {
      // Dedicated amber repeater just in front of the left tail lens.
      paired.bank.left.push(scatter(root, [0.658, 1.045, -2.49], 0xff9b00, 0.54, 0.348))
    }
    if (passenger && type !== 'sedan') {
      brake.push(scatter(root, [s * 0.533, 0.824, -z - 0.081], 0xff0b0c, 0.557, 0.313))
      if (passing) amber.push(scatter(root, [s * 0.573, 0.754, -z - 0.086], 0xffab08, 0.58, 0.37))
    }
    if (passing) {
      const p = lorry
        ? [s * 0.943 * k, 0.695 * k, z + 0.086]
        : [s * (type === 'compact' ? 0.526 : 0.588), 0.597, z + 0.111]
      beam.push(
        scatter(root, p, 0xd9ecff, 1.46, 0.93),
        scatter(root, p, 0xe9faff, 1.79, 0.189),
        scatter(root, p, 0xffffff, 0.62, 0.42),
      )
    }
  }
  const result = { brake: false, left: false, right: false, high: 0 }
  function set(p = {}) {
    const on = paired
      ? paired.set(p)
      : {
          brake: !!p.brake,
          left: p.signal === 'both' && flash(p.phase),
          right: p.signal === 'both' && flash(p.phase),
        }
    Object.assign(result, on, { high: p.high || 0 })
    for (const fn of brake) fn(on.brake ? 1 : 0)
    for (const fn of amber) fn(on.left && on.right ? 1 : 0)
    for (const fn of beam) fn(result.high)
    return result
  }
  set()
  return { set, result, beamCount: beam.length }
}
