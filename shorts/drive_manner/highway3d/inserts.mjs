import * as T from 'three'
import { model, loadModel, contact, finish } from './studio.mjs'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { puncture, stowBag } from './van.mjs'

const view = (p, t, fov, span = 3) => [p, t, fov, 1350, 900, 0.012, span]
export const inserts = {
  debris: view([0.297, 0.136, 0.404], [0, 0.047, 0], 27, 1),
  debris_top: view([0, 0.626, 0.001], [0, 0, 0], 24, 1),
  debris_side: view([-0.452, 0.072, 0.145], [0, 0.048, 0], 24, 1),
  thread: view([0.181, 0.144, 0.193], [0.071, 0.04, 0.014], 23, 0.71),
  golf: view([0.021, 1.543, -0.069], [0.011, 1.069, -0.826], 61, 3.8),
  golf_side: view([0.777, 1.366, -0.479], [0.228, 1.106, -0.839], 63),
  golf_top: view([0, 1.738, -0.679], [0.004, 1.06, -0.804], 73),
  irons: view([0.194, 1.428, -0.307], [0.443, 1.053, -0.761], 43),
  van_top: view([0.032, 9.38, 0], [0, 0.8, 0], 34, 9),
  van_side: view([5.97, 1.364, 0], [0, 0.934, 0], 39, 8),
  window_lean: view([-0.122, 1.311, 0.126], [2.21, 1.347, 0.356], 35, 4),
  window_tablet: view([-0.032, 1.303, 0.141], [2.21, 1.347, 0.356], 37, 4),
  cluster: view([-0.338, 1.366, 0.182], [-0.287, 1.107, 0.913], 61, 5),
  warning: view([-0.438, 1.191, 0.722], [-0.438, 1.142, 0.924], 48, 2),
  dark: view([-0.438, 1.191, 0.722], [-0.438, 1.142, 0.924], 48, 2),
  hazard: view([-3.651, 1.39, -4.869], [0, 0.926, 0], 38, 8),
  unlit: view([-3.651, 1.39, -4.869], [0, 0.926, 0], 38, 8),
  nose: view([-3.739, 1.38, 4.907], [0, 0.941, 0.23], 37, 8),
  impact: view([1.467, 0.162, 2.166], [0.852, 0.107, 1.766], 36, 1.6),
  tyre: view([1.826, 0.292, 1.994], [0.837, 0.305, 1.535], 45, 2.2),
  tyre_half: view([1.826, 0.292, 1.994], [0.837, 0.305, 1.535], 45, 2.2),
  flat: view([1.826, 0.292, 1.994], [0.837, 0.305, 1.535], 45, 2.2),
  flat_side: view([2.24, 0.311, 1.535], [0.841, 0.353, 1.535], 38, 2.1),
  tilt: view([0.08, 1.02, 6.6], [0, 0.94, 1.112], 34, 6.7),
  level: view([0.08, 1.02, 6.6], [0, 0.94, 1.112], 34, 6.7),
}
export async function vanKit() {
  const van = (await loadModel('../cars3d/out/van.glb')).scene
  const rig = puncture(van)
  const golf = await model('golf')
  stowBag(rig.body, golf)
  contact(van, 0, 0, 3.31, 6.31, 0.004, 0.81)
  for (const [x, , z] of Object.values(rig.drive.car.userData.wheels.centers))
    contact(van, x, z, 0.77, 1.15, 0.005, 0.93)
  finish(van)
  return { van, rig, golf }
}
export async function metal() {
  const item = await model('debris')
  contact(item, 0, 0, 0.374, 0.219, 0.0021, 0.84)
  return finish(item)
}
export async function setupInserts(scene, names, screen) {
  if (!names.some((n) => n in inserts)) return () => {}
  const { van, rig } = await vanKit()
  const debris = await metal()
  const offset = new T.Vector3(5.05, 0, 4.36)
  const set = new T.Group()
  set.position.copy(offset)
  const bounce = new T.PointLight(0xfff5ec, 0.87, 2.8)
  bounce.position.set(0.022, 1.492, -0.39)
  set.add(van, debris, bounce)
  // Look through the minivan's left window, with the actor on the grass.
  // These two fitting tests are independent of the dialogue staging in queue.mjs.
  const glass = new Map()
  van.traverse((o) => {
    if (o.material?.name === 'Glass') glass.set(o.material, o.material.opacity)
  })
  const actor = names.some((name) => name.startsWith('window_')) ? await officer(screen) : null
  if (actor) {
    actor.root.traverse((o) => {
      if (o.isMesh) {
        o.material.toneMapped = false
        o.castShadow = true
        o.frustumCulled = false
      }
    })
    actor.root.position.set(2.32, 0.007, 0.362)
    actor.root.rotation.y = -Math.PI * 0.5 - 0.09
    set.add(actor.root)
  }
  scene.add(set)
  return (name) => {
    set.visible = name in inserts
    if (!set.visible) return
    offset.x = name === 'van_side' ? 0 : /flat|tyre/.test(name) ? 4.11 : 5.05
    set.position.copy(offset)
    if (actor) {
      for (const [material, opacity] of glass)
        material.opacity = name.startsWith('window_') ? 0.12 : opacity
      actor.root.visible = name.startsWith('window_')
      if (actor.root.visible) {
        const isTablet = name === 'window_tablet'
        actor.player.seek(isTablet ? 'Tablet' : 'Window', isTablet ? 1.42 : 1.04)
      }
    }
    const macro = /debris|thread/.test(name)
    const interior = /golf|irons/.test(name)
    bounce.visible = interior
    van.visible = !macro
    debris.visible = macro || name === 'impact'
    debris.position.set(macro ? 0 : 0.809, 0, macro ? 0 : 1.776)
    debris.rotation.y = macro ? -0.27 : -0.19
    const amount =
      name === 'tyre_half'
        ? 0.5
        : name === 'impact'
          ? 0.06
          : /flat|warning|cluster|hazard|unlit|nose|tilt|van_/.test(name)
            ? 1
            : 0
    rig.set(amount, name === 'unlit' ? 0.5 : 0.12, { distance: name === 'impact' ? 0.55 : 1.224 })
    return offset
  }
}
