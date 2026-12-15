// Extend one *loaded* cars3d/out/van.glb. The shared tyre buffers never get edited.
import * as T from 'three'
import { controls } from '../cars3d/rig.js'
const clamp = (x) => T.MathUtils.clamp(x, 0, 1),
  smooth = T.MathUtils.smoothstep
const byMat = (root, list, fn) =>
  root.traverse((o) => {
    if (o.isMesh && list.includes(o.material.name)) fn(o)
  })

function warningIcon() {
  const c = document.createElement('canvas')
  c.width = c.height = 256
  const g = c.getContext('2d')
  // Replace the unused centre lane graphic behind the warning, leaving both dials intact.
  g.fillStyle = '#192132'
  g.fillRect(0, 0, 256, 256)
  g.translate(128, 128)
  g.scale(0.95, 0.68)
  g.translate(-128, -128)
  g.strokeStyle = g.fillStyle = '#ffb311'
  g.lineCap = g.lineJoin = 'round'
  g.lineWidth = 15
  g.beginPath()
  g.moveTo(65, 40)
  g.bezierCurveTo(40, 77, 20, 147, 60, 190)
  g.lineTo(196, 190)
  g.bezierCurveTo(236, 147, 216, 77, 191, 40)
  g.stroke()
  g.lineWidth = 10
  for (let i = 0; i < 7; i++) g.fillRect(61 + 20 * i, 190, 12, 16)
  g.beginPath()
  g.moveTo(128, 61)
  g.lineTo(128, 123)
  g.lineWidth = 21
  g.stroke()
  g.beginPath()
  g.arc(128, 156, 11, 0, 2 * Math.PI)
  g.fill()
  const tex = new T.CanvasTexture(c)
  tex.colorSpace = T.SRGBColorSpace
  const lamp = new T.Mesh(
    new T.PlaneGeometry(0.092, 0.134),
    new T.MeshBasicMaterial({
      map: tex,
      transparent: true,
      toneMapped: false,
      depthWrite: false,
      side: T.DoubleSide,
    }),
  )
  lamp.name = 'TyreWarning'
  lamp.rotation.x = 0.283
  lamp.position
    .set(0, 0, -0.057)
    .applyAxisAngle(new T.Vector3(1, 0, 0), 0.283)
    .add(new T.Vector3(-0.438, 1.125882, 0.977294))
  lamp.renderOrder = 2
  return lamp
}

export function puncture(scene) {
  const drive = controls(scene)
  const { car } = drive
  if (car.getObjectByName('SprungBody')) throw Error('Install puncture once per minivan')
  const body = new T.Group()
  body.name = 'SprungBody'
  // Roll and pitch damped by the suspension. Keep the three healthy tyres on the road.
  for (const part of [...car.children]) if (!/^(Steer_|Axle_)/.test(part.name)) body.add(part)
  car.add(body)
  const axle = car.getObjectByName('Steer_FL')
  const spin = car.getObjectByName('Roll_FL')
  const tyre = car.getObjectByName('Wheel_FL')
  const radius = car.userData.wheels.radius
  const meshes = []
  byMat(tyre, ['Sidewall', 'Rubber', 'Tread'], (obj) => {
    const base = obj.geometry
    obj.geometry = base.clone()
    const dest = obj.geometry
    dest.attributes.position.setUsage(T.DynamicDrawUsage)
    meshes.push({ dest, base })
  })
  const indicators = []
  for (const [key, mask] of [
    ['Nose', ['LED']],
    ['Liftgate', ['Crystal']],
    ['Door_R', ['Ribbon']],
    ['Door_L', ['Ribbon']],
  ]) {
    byMat(car.getObjectByName(key), mask, (o) => {
      const original = o.material,
        inUse = original.clone()
      inUse.emissive.setHex(0xff6200)
      inUse.emissiveIntensity = 4.6
      inUse.color.setHex(0xff9209)
      indicators.push((on) => {
        o.material = on ? inUse : original
      })
    })
  }
  const warning = warningIcon()
  body.add(warning)
  let angle = 0,
    weight = 0
  function deform(amount) {
    const a = spin.rotation.x
    if (amount === weight && (angle === a || amount === 0)) return
    angle = a
    weight = amount
    const c = Math.cos(a),
      s = Math.sin(a),
      drop = 0.068 * amount
    axle.position.y = radius - drop
    for (const { base, dest } of meshes) {
      const pos = dest.attributes.position
      const src = base.attributes.position.array
      // Go into unrolled wheel space so the footprint stays at the bottom during travel.
      if (!amount) {
        pos.array.set(src)
        dest.attributes.normal.copyArray(base.attributes.normal.array)
        dest.attributes.normal.needsUpdate = true
      } else {
        for (let i = 0; i < src.length; i += 3) {
          const x = src[i],
            y = c * src[i + 1] - s * src[i + 2],
            z = s * src[i + 1] + c * src[i + 2]
          const h = y + radius
          // Smoothly round the transition into the flat patch. The bead stays at the rim.
          const edge = 0.015 * amount
          const d = h - drop
          const lift = d < -edge ? -d : d < edge ? (edge - d) ** 2 / (4 * edge) : 0
          const bulge =
            0.044 *
            amount *
            smooth(Math.abs(x), 0.057, 0.107) *
            smooth(Math.hypot(y, z), 0.282, 0.315) *
            (1 - smooth(h, 0.048, 0.155))
          pos.array[i] = x + Math.sign(x) * bulge
          pos.array[i + 1] = src[i + 1] + c * lift
          pos.array[i + 2] = src[i + 2] - s * lift
        }
        dest.computeVertexNormals()
      }
      pos.needsUpdate = true
      dest.computeBoundingSphere()
    }
  }
  function set(amount, seconds, { hazard = amount > 0, alert = amount > 0, distance } = {}) {
    if (!Number.isFinite(amount) || !Number.isFinite(seconds)) throw Error('Pass weight and seconds')
    if (distance !== undefined) drive.travel(distance)
    amount = clamp(amount)
    deform(amount)
    body.position.y = -0.023 * amount
    body.rotation.set(0.0124 * amount, 0, -0.0252 * amount)
    const on = hazard && ((seconds % 0.72) + 0.72) % 0.72 < 0.36
    for (const apply of indicators) apply(on)
    warning.visible = alert
    return { weight, tilt: body.rotation.z, hazard: on, alert }
  }
  set(0, 0)
  return { body, drive, set, warning, axle }
}

export function stowBag(body, bag) {
  bag.rotation.set(0, 0, -Math.PI / 2)
  bag.position.set(-0.643, 1.049, -0.791)
  body.add(bag)
}
