import { clearance, gripDistances } from './clearance.mjs'
import * as T from 'three'
import { loadCar } from '../../cars_v2/load.mjs'
import { sorikomi } from './driver.mjs'
import { applyLook } from './look.mjs'

export async function driving(scene, r, sun) {
  const sedan = await loadCar('sedan', {
    color: 0x090b10,
    glass: { Windshield: 0.117, Glass: 0.23, Privacy: 0.35 },
  })
  scene.add(sedan)
  scene.background = new T.Color(0xd9e4ed)
  const car = sedan.getObjectByName('Car'),
    d = await sorikomi(car)
  applyLook(d.actor, { sun })
  const door = car.getObjectByName('Door_R')
  door.traverse((o) => {
    if (o.material?.name === 'Glass') o.visible = false
  })
  const samples = []
  // A moving car changes the world matrix of the driver and the belt together.
  sedan.position.set(4, 0, -8)
  sedan.rotation.y = 0.9
  sedan.updateMatrixWorld(true)
  d.pose({ steer: 0.1 })
  const moved = gripDistances(car, d.actor)
  sedan.position.set(0, 0, 0)
  sedan.rotation.y = 0
  sedan.updateMatrixWorld(true)
  console.log('steered', JSON.stringify(moved))
  for (const turnHead of [-0.88, 0.88, 0]) {
    d.pose({ turnHead }, { smug: 0.88, lookDown: 0.29 })
    const gaps = clearance(car, d.actor)
    if (gaps.ceiling.mm < 0 || gaps.headrest.mm < 0) throw Error('driver contact')
    samples.push({ turnHead, ...gaps, grip: gripDistances(car, d.actor) })
  }
  // Also exercise the torso and neck offsets used in rental3d/cast.mjs.
  // Each sample starts from the same pose so offsets never accumulate.
  const b = (name) => d.actor.getObjectByName(name)
  const rest = ['spine', 'chest', 'neck', 'head'].map((name) => [b(name), b(name).rotation.clone()])
  const restore = () => rest.forEach(([bone, base]) => bone.rotation.copy(base))
  for (const [shot, lean, turn, tilt, hx, hy, hz] of [
    ['1', 0.09, 0, 0, 0.1, 0, 0],
    ['3', -0.02, 0, 0, -0.095, -0.03, 0.125],
    ['5', 0, 0.2, -0.05, -0.115, 0.85, -0.025],
    ['6', 0, 0.1, -0.025, 0.035, 0.75, 0.025],
    ['7a', -0.06, 0, 0, -0.055, 0.73, -0.025],
    ['7b', -0.06, 0, 0, -0.055, 0.25, 0.025],
  ]) {
    restore()
    b('spine').rotation.x += 0.7 * lean
    b('chest').rotation.x += 0.5 * lean
    b('spine').rotation.y += 0.5 * turn
    b('chest').rotation.y += 0.5 * turn
    b('spine').rotation.z += tilt
    b('head').rotation.x += hx
    b('head').rotation.y += 0.62 * hy
    b('neck').rotation.y += 0.38 * hy
    b('head').rotation.z += hz
    d.actor.updateMatrixWorld(true)
    const gaps = clearance(car, d.actor)
    if (gaps.ceiling.mm <= 0 || gaps.headrest.mm <= 0) throw Error('driver contact ' + shot)
    samples.push({ shot, lean, turn, tilt, hx, hy, hz, ...gaps })
  }
  restore()
  d.actor.updateMatrixWorld(true)
  console.log('driver clearance', JSON.stringify(samples))
  await window.save('clearance.json', samples)
  const w = 1000,
    h = 690,
    canvas = document.createElement('canvas')
  canvas.width = w * 2
  canvas.height = h * 2
  const c = canvas.getContext('2d')
  c.fillStyle = '#edf0f3'
  c.fillRect(0, 0, 2 * w, 2 * h)
  r.setSize(w, h)
  const shot = (i, pos, target, fov) => {
    const cam = new T.PerspectiveCamera(fov, w / h, 0.008, 50)
    cam.position.fromArray(pos)
    cam.lookAt(...target)
    r.render(scene, cam)
    c.drawImage(r.domElement, (i % 2) * w, Math.floor(i / 2) * h, w - 3, h - 3)
  }
  shot(0, [-0.48, 1.32, 2.8], [-0.432, 1.08, 0.062], 16)
  shot(1, [-1.54, 1.208, 0.31], [-0.408, 1.056, 0.107], 35)
  shot(2, [-0.65, 1.225, 0.693], [-0.609, 0.91, 0.49], 39)
  shot(3, [0, 1.32, -6.66], [0, 0.9, -0.85], 18)
  await window.save('driving.jpg', canvas.toDataURL('image/jpeg', 0.96))
  shot(0, [-0.434, 1.15, 0.8], [-0.438, 1.035, 0.038], 54)
  await window.save('cabin.jpg', r.domElement.toDataURL('image/jpeg', 0.96))
}
