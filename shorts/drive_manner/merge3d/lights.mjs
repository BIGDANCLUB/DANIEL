import * as T from 'three'

import { period } from './motion.mjs'
export function flash(seconds, count = Infinity) {
  const half = Math.floor(seconds / (period / 2) + 1e-9)
  return seconds >= 0 && half < 2 * count && half % 2 === 0
}

let halo
function glow(car, colour, p, w, h) {
  if (!halo) {
    const c = document.createElement('canvas')
    c.width = c.height = 96
    const ctx = c.getContext('2d')
    const g = ctx.createRadialGradient(48, 48, 0, 48, 48, 48)
    for (const [r, a] of [
      [0, 1],
      [0.13, 0.67],
      [0.29, 0.29],
      [0.6, 0.052],
      [1, 0],
    ])
      g.addColorStop(r, 'rgba(255,255,255,' + a + ')')
    ctx.fillStyle = g
    ctx.fillRect(0, 0, 96, 96)
    halo = new T.CanvasTexture(c)
  }
  const sprite = new T.Sprite(
    new T.SpriteMaterial({
      map: halo,
      color: colour,
      blending: T.AdditiveBlending,
      transparent: true,
      depthWrite: false,
      toneMapped: false,
      opacity: 0.79,
    }),
  )
  sprite.scale.set(w, h, 1)
  sprite.position.fromArray(p)
  sprite.renderOrder = 3
  car.add(sprite)
  return (on) => {
    sprite.visible = on
  }
}

// Partition only the small lens index buffers. Window glass, dashboard needles,
// reflectors and the paint of other copies of the same car retain their materials.
export function lamps(car, type) {
  const bank = { left: [], right: [], brake: [] }
  function separate(node, material, channel) {
    car.getObjectByName(node)?.traverse((o) => {
      if (o.material?.name !== material) return
      const orig = o.material
      const g = o.geometry.clone()
      const p = g.attributes.position
      const index = g.index.array
      const byRole = new Map()
      for (let i = 0; i < index.length; i += 3) {
        const a = index[i]
        const role = channel(p.getX(a), p.getY(a), p.getZ(a))
        if (!byRole.has(role)) byRole.set(role, [])
        byRole.get(role).push(a, index[i + 1], index[i + 2])
      }
      const order = [],
        materials = []
      g.clearGroups()
      for (const [role, ids] of byRole) {
        const k = materials.length
        g.addGroup(order.length, ids.length, k)
        order.push(...ids)
        if (!role) {
          materials.push(orig)
          continue
        }
        const brake = role === 'brake'
        const off = orig.clone(),
          lit = orig.clone()
        if (brake) {
          off.color.setHex(material === 'Brake strip' ? 0x960411 : 0x730817)
          off.emissiveIntensity = 0.025
          lit.color.setHex(0xfe0712)
          lit.toneMapped = false
          lit.emissive.setHex(0xff0803)
          lit.emissiveIntensity = material === 'Stop' || material === 'Garnet' ? 0.38 : 4.9
        } else {
          lit.color.setHex(0xff9d0c)
          lit.emissive.setHex(0xff6202)
          lit.emissiveIntensity = 5.8
        }
        materials.push(off)
        bank[role].push((on) => {
          materials[k] = on ? lit : off
        })
      }
      g.setIndex(order)
      o.geometry = g
      o.material = materials
    })
  }
  const side = (x) => (x > 0 ? 'left' : 'right')
  const brake = () => 'brake'
  const passenger = type === 'van' || type === 'kei'
  if (passenger) {
    const van = type === 'van'
    separate('Nose', van ? 'LED' : 'Amber', (x, y) => (y < 0.73 ? side(x) : null))
    separate('Liftgate', van ? 'Crystal' : 'Amber', side)
    separate('Door_R', 'Ribbon', () => 'right')
    separate('Door_L', 'Ribbon', () => 'left')
    separate('Liftgate', 'TailLED', brake)
    separate('Liftgate', 'Garnet', brake)
    separate('Liftgate', 'Ruby', (x, y) => (y > 1.4 ? 'brake' : null))
    for (const s of [-1, 1]) {
      bank[side(s)].push(
        glow(
          car,
          0xff870e,
          van ? [s * 0.666, 1.049, -2.466] : [s * 0.548, 0.894, -1.677],
          van ? 0.53 : 0.36,
          0.31,
        ),
        glow(
          car,
          0xff8809,
          van ? [s * 0.8, 0.46, 2.397] : [s * 0.573, 0.382, 1.686],
          0.31,
          van ? 0.56 : 0.31,
        ),
      )
      bank.brake.push(
        glow(car, 0xff1119, van ? [s * 0.61, 1.112, -2.473] : [s * 0.549, 0.812, -1.678], 0.42, 0.34),
      )
    }
  } else {
    separate('Fascia', 'Stop', (x, y) => (y > 0.6 ? 'brake' : null))
    for (const part of ['Fascia', 'Greenhouse']) separate(part, 'Brake strip', brake)
    separate('Greenhouse', 'Stop', brake)
    separate('Fascia', 'Day running', (x, y, z) => (z < 0 && Math.abs(x) > 0.24 ? side(x) : null))
    separate('Fascia', 'Indicator', side)
    if (car.getObjectByName('Car')?.userData.model === 'luxury_sedan') {
      separate('Door_R', 'Ribbon', () => 'right')
      separate('Door_L', 'Ribbon', () => 'left')
      for (const s of [-1, 1]) {
        bank[side(s)].push(glow(car, 0xff8c02, [s * 0.63, 0.734, -2.43], 0.49, 0.18))
        bank[side(s)].push(glow(car, 0xff8c02, [s * 0.697, 0.627, 2.62], 0.41, 0.19))
        bank.brake.push(glow(car, 0xff0b12, [s * 0.527, 0.783, -2.46], 0.55, 0.23))
      }
    } else if (type === 'sedan')
      for (const s of [-1, 1]) {
        bank[side(s)].push(glow(car, 0xff8c02, [s * 0.58, 0.768, -2.457], 0.52, 0.22))
        bank.brake.push(glow(car, 0xff0b12, [s * 0.528, 0.84, -2.465], 0.62, 0.33))
      }
  }
  function set({ brake = false, signal = 'off', phase = 0, count = Infinity } = {}) {
    const on = signal !== 'off' && flash(phase, count)
    const result = {
      brake,
      left: on && (signal === 'left' || signal === 'both'),
      right: on && (signal === 'right' || signal === 'both'),
    }
    for (const [k, list] of Object.entries(bank)) for (const update of list) update(result[k])
    return result
  }
  set()
  return { set, bank }
}
