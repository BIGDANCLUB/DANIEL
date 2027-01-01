import { controls } from '../cars3d/rig.js'
import { wagonRig } from '../wagon3d/rig.mjs'
import { lamps } from '../merge3d/lights.mjs'
import { createProps, installDent } from '../kimono3d/props.mjs'
import { loadCar } from './load.mjs'
import { finish, loadModel } from '../highway3d/studio.mjs'

function requireMatch(ok, label) {
  if (!ok) throw Error(label)
}

async function exercise(root, name) {
  const wagon = name.startsWith('wagon')
  const drive = wagon ? wagonRig(root) : controls(root)
  const car = drive.car
  const info = car.userData
  const state = []
  const lights = wagon ? null : lamps(root, name.startsWith('kei') ? 'kei' : 'sedan')
  if (lights) {
    const sizes = Object.values(lights.bank).map((b) => b.length)
    requireMatch(
      sizes.every((n) => n > 1),
      'empty light bank',
    )
    state.push(sizes)
  }
  for (const f of [0, 0.5, 1, 0]) {
    drive.door((f * info.driver_door.open_degrees * Math.PI) / 180)
    drive.turn(0.37 * f, 0.43 * f)
    drive.travel(3.1 * f)
    drive.steeringWheel(0.9 * f)
    if (wagon) {
      drive.passengerDoor(f)
      drive.window(f)
      state.push(drive.pane.visible, drive.pane.position.toArray())
    }
    root.updateMatrixWorld(true)
    for (const id of [
      'Door_R',
      'Door_L',
      info.steering_node,
      ...info.wheels.steer_nodes,
      ...info.wheels.spin_nodes,
    ]) {
      const m = car.getObjectByName(id).matrixWorld.toArray()
      requireMatch(m.every(Number.isFinite), id)
      state.push(m)
    }
  }
  for (const signal of ['left', 'right', 'both', 'off']) {
    for (const seconds of [0.1, 0.47]) {
      const settings = { signal, brake: seconds > 0.3, headlights: true, seconds, phase: seconds }
      state.push(wagon ? drive.lights(settings) : lights.set(settings))
      root.traverse((o) => {
        if (Array.isArray(o.material)) state.push(o.material.map((m) => [m.name, m.emissiveIntensity]))
      })
      if (wagon) state.push(drive.lamps.map((m) => [m.name, m.emissiveIntensity]))
    }
  }
  if (wagon) {
    const props = await createProps()
    const dent = installDent(root, props)
    const strip = car.getObjectByName('Frame').children.find((n) => n.material?.name === 'Body')
    const plate = car.getObjectByName('Nose').children.find((n) => n.material?.name === 'Plate')
    const original = strip.geometry
    dent.hit()
    const delta = original.index.count - strip.geometry.index.count
    requireMatch(
      delta > 0 && !plate.visible && props.get('Dent').visible && props.get('Smoke').visible,
      'dent',
    )
    state.push(delta)
    dent.hit(false)
    requireMatch(strip.geometry === original && plate.visible && !props.get('Dent').visible, 'undo dent')
    dent.remove()
  }
  return JSON.stringify(state)
}

export async function verify(name, src) {
  const old = finish((await loadModel('../' + src + '.glb')).scene)
  const next = finish((await loadModel('../cars_v2/out/' + name + '_v2.glb')).scene)
  const baseline = await exercise(old, name)
  requireMatch((await exercise(next, name)) === baseline, 'file swap ' + name)
  const color = 0x70469c
  const painted = await loadCar(name, { color })
  let contacts = 0
  painted.traverse((o) => {
    const m = o.material
    if (!m) return
    if (m.name === 'Contact') contacts++
    if (['Body', 'Paint', 'Roof'].includes(m.name)) {
      requireMatch(m.envMap && m.clearcoat === 1 && m.roughnessMap?.name === 'Flake', name + ' finish')
      const expected = m.name === 'Roof' && name.startsWith('kei_') ? 0xfff7e9 : color
      requireMatch(m.color.getHex() === expected, name + ' color ' + m.name)
    }
  })
  requireMatch(contacts === 2, 'contact')
  requireMatch((await exercise(painted, name)) === baseline, 'loader ' + name)
}
