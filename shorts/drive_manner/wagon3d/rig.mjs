// GLTFLoader scene, metres, radians. All controls are absolute, including flash phase.
import { controls } from '../cars3d/rig.js'

export function wagonRig(root) {
  const drive = controls(root)
  const win = drive.car.userData.driver_window
  const pane = drive.car.getObjectByName(win.node)
  const leftDoor = drive.car.getObjectByName('Door_L')
  const closed = pane.position.clone()
  const delta = closed.clone().fromArray(win.open_delta)
  const colors = {
    Brake: 0xff0009,
    CentreStop: 0xff0206,
    Turn_L: 0xff5700,
    Turn_R: 0xff5700,
    Beam: 0xf2fbff,
    Daylight: 0xe0f5ff,
  }
  const lamps = []
  root.traverse((o) => {
    if (!o.material || !(o.material.name in colors)) return
    const m = (o.material = o.material.clone())
    m.emissive.setHex(colors[m.name])
    if (m.name === 'Brake' || m.name === 'CentreStop') m.toneMapped = false
    lamps.push(m)
  })
  const clamp = (x) => Math.max(0, Math.min(1, x))
  return {
    ...drive,
    lamps,
    pane,
    passengerDoor(rad) {
      leftDoor.rotation.y = -rad
    },
    window(fraction) {
      const k = clamp(fraction)
      pane.position.copy(closed).addScaledVector(delta, k)
      // The glass disappears inside the door, never under the sill.
      pane.visible = k < 0.999
    },
    lights({ seconds = 0, brake = false, headlights = false, signal = 'off', hazards = false } = {}) {
      const on = ((seconds % 0.68) + 0.68) % 0.68 < 0.35
      const both = hazards || signal === 'both'
      const powers = {
        Brake: brake ? 1.72 : headlights ? 0.29 : 0.018,
        CentreStop: brake ? 2.08 : 0,
        Beam: headlights ? 5.8 : 0,
        Daylight: headlights ? 2.5 : 0.075,
        Turn_L: on && (both || signal === 'left') ? 3.6 : 0,
        Turn_R: on && (both || signal === 'right') ? 3.6 : 0,
      }
      for (const m of lamps) m.emissiveIntensity = powers[m.name]
      return powers
    },
  }
}
