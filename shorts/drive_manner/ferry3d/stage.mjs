import * as T from 'three'

const signs = new WeakMap()
export function setupPort(port, { payAboard = true, capacity = 'none', moored = true } = {}) {
  const get = (name) => port.getObjectByName(name)
  const sign = get('SignQueue')
  const panels = signs.get(sign) || {}
  signs.set(sign, panels)
  sign.traverse((o) => {
    if (o.isMesh && ['Board', 'PayAboard'].includes(o.material.name)) panels[o.material.name] = o.material
  })
  sign.traverse((o) => {
    if (!o.isMesh) return
    if (o.geometry.attributes.position.count === 4 && ['Board', 'PayAboard'].includes(o.material.name)) {
      if (o.geometry.attributes.normal.getZ(0) < 0) o.material = panels[payAboard ? 'PayAboard' : 'Board']
      else o.visible = false
    }
  })
  get('Capacity').visible = capacity !== 'none'
  const counter = get('Capacity')
  if (!signs.has(counter)) {
    const cards = {}
    counter.traverse((o) => {
      if (o.isMesh) cards[o.material.name] = o.material
    })
    signs.set(counter, cards)
  }
  counter.traverse((o) => {
    if (o.isMesh && ['OneLeft', 'Full'].includes(o.material.name))
      o.material = signs.get(counter)[capacity === 'full' ? 'Full' : 'OneLeft']
  })
  get('Mooring').visible = moored
}
export function morph(o, key, value) {
  o.traverse((m) => {
    const i = m.morphTargetDictionary?.[key]
    if (i !== undefined) m.morphTargetInfluences[i] = value
  })
}

export const pitch = -Math.asin(0.07),
  rise = 0.42,
  run = Math.sqrt(36 - rise * rise)
// Solve the pitch at each axle contact. Port z=0 at the toe of the ramp.
export function boardVan(van, z) {
  rampPose(van, z, (p) => T.MathUtils.clamp(p / run, 0, 1) * rise)
}
function rampPose(van, z, ground) {
  let a = 0,
    front,
    back
  for (let i = 0; i < 4; i++) {
    front = ground(z + 1.535 * Math.cos(a))
    back = ground(z - 1.465 * Math.cos(a))
    a = -Math.asin((front - back) / 3)
  }
  van.position.set(0, back - 1.465 * Math.sin(a) + 0.013, z)
  van.rotation.set(a, 0, 0)
}

// Two tangent arcs of equal radius. Input is the rear axle's world Z on
// flat pavement. Return its centre-line yaw and the model origin's position.
function changeLane(van, z, from, to, begin, end) {
  const d = Math.abs(to - from),
    L = end - begin,
    R = (L * L + d * d) / (4 * d)
  const t = T.MathUtils.clamp(z - begin, 0, L)
  const a = Math.asin(Math.min(t, L - t) / R) * Math.sign(to - from)
  const q = R * (1 - Math.cos(a)) * Math.sign(to - from)
  const x = t < L / 2 ? from + q : to - q
  van.position.set(x + 1.465 * Math.sin(a), 0.013, z + 1.465 * Math.cos(a))
  van.rotation.set(0, a, 0)
}
// Parameter s = rear axle Z on the flat. At the slope use the same
// longitudinal clock and switch to axle-based pitch around the model datum.
export function embark(van, s) {
  if (s < -3) changeLane(van, s, 3.2, 0, -12.1, -3)
  else boardVan(van, s + 1.465)
}
export function disembark(van, s) {
  if (s < -83) rampPose(van, s + 1.465, (p) => T.MathUtils.clamp((-90 - p) / run, 0, 1) * rise)
  else changeLane(van, s, 0, 1.794, -77, -62)
}
