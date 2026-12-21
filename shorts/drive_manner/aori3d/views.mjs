import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { cabinMirrors } from '../merge3d/mirrors.mjs'
import { createSet, dashcam } from './stage.mjs'
import { atFrame } from './edit.mjs'
import { ease } from './motion.mjs'

const V = (p) => new T.Vector3(...p)
const shot = (eye, at, fov, extras = {}) => ({ eye, at, fov, ...extras })
const lok = (name, eye, at, fov, extra) => shot(eye, at, fov, { local: name, ...extra })
const above = (x, z, h, fov) => shot([x, h, z], [x, 0, z], fov, { above: true, radius: 21 })
const clips = {
  mirror: 0.995,
  rear: 3.57,
  inside: 3.76,
  overtake: 5.52,
  beside: 6.55,
  return: 8.3,
  front: 11.35,
  space: 11.68,
  exit: 13.1,
  around: 16.96,
  approach: 19.86,
  window: 22.49,
  landmark: 23.12,
  patrol: 26.23,
  arrive: 29.6,
  watch: 30.43,
  hold: 32.49,
  rolling: 2.73,
  bonnet: 3.51,
  park: 24.1,
  entrance: 22.3,
  door: 12.44,
  topStop: 11.46,
  beforeBrake: 9.43,
  red: 10.86,
  rightLane: 14.35,
  back: 11.67,
  driver: 21.88,
  feet: 26.45,
  open: 12.86,
  closed: 23.04,
  police: 30.66,
}
export function cameraFor(set, s, name, u = 0.5) {
  const k = s.kei,
    w = s.wagon,
    d = s.driver
  switch (name) {
    case 'mirror':
      return lok('kei', [-0.244, 1.319, 0.161], [0, 1.43, 0.553], 19, { mirror: true, fill: 0.066 })
    case 'rear':
    case 'rearRecord':
      return { ...dashcam(set.kei, 'rear'), feed: 'rear' }
    case 'front':
    case 'frontRecord':
    case 'red':
    case 'beforeBrake':
      return { ...dashcam(set.kei, 'front'), feed: 'front' }
    case 'rolling':
      return lok('kei', [-3.595, 2.48, 7.765], [0, 0.91, -1.15], 22, { radius: 20 })
    case 'bonnet':
      return lok('kei', [-4.86, 1.46, -0.024], [0, 0.92, -3.64], 29, { radius: 15 })
    case 'inside':
    case 'watch':
      return lok('wagon', [0.076, 1.28, -0.114], [0.021, 1.105, -0.788], 78, { fill: 0.21, inner: true })
    case 'feet':
      return lok('wagon', [-0.115, 0.979, -0.239], [0.373, 0.937, -0.615], 90, { fill: 0.18, inner: true })
    case 'overtake':
      return above(-1.49, k.z - 2.1, 13.44, 47)
    case 'beside':
      return lok('kei', [4.31, 1.834, 3.39], [-0.9, 1.009, 0.054], 28, { radius: 19 })
    case 'return':
      return above(-1.43 + 0.86 * u, (k.z + w.z) / 2, 14.29, 49)
    case 'topStop':
      return above(0.59, 2.382, 11.737, 49)
    case 'space':
      return shot([6.313, 2.735, 2.125], [0.574, 0.764, 2.254], 27)
    case 'rightLane':
      return shot([-2.21, 9.75, -7.46], [-1.13, 0, 1.36], 49)
    case 'back':
      return lok('wagon', [2.397, 1.722, -5.124], [0, 0.998, -1.03], 29)
    case 'open':
    case 'exit':
    case 'door':
      return lok('wagon', [-4.922, 1.746, -2.846 + u * 0.98], [-0.654, 0.851, -0.015], 31)
    case 'around':
      return shot([-0.27 - 0.479 * u, 7.769, 1.092], [0.379, 0, 5.43], 42)
    case 'approach':
      return shot([5.482, 2.178, -1.628 - 1.696 * u], [1.203, 1.012, d.worldZ * 0.689 + 0.543], 31)
    case 'window':
      return shot([3.685, 1.44, -2.271], [1.197, 1.163, 0.177], 29)
    case 'closed':
      return shot([3.246, 1.462, 0.554], [0.639, 1.15, 0.086], 25)
    case 'driver':
      return lok('kei', [0.38, 1.244, 0.357], [-0.313, 1.173, 0.04], 40, { fill: 0.12 })
    case 'landmark':
      return lok('kei', [-0.175, 1.312, 0.205], [8.321, 1.895, 1.214], 23, { fill: 0.1 })
    case 'entrance':
      return shot([2.646, 1.711, 5.851], [10.631, 1.595, 3.612], 42)
    case 'park':
      return shot([-3.12, 5.914, -10.86], [5.461, 0.96, 1.113], 32, { radius: 27 })
    case 'patrol':
      return shot([6.71, 6.923, -13.112 + u * 0.694], [0.795, 0.622, -3.219], 46, { radius: 26 })
    case 'arrive':
      return shot([5.995, 1.789, 2.605], [1.687, 1.04, s.officer.z * 0.84 - 0.061], 28)
    case 'police':
      return shot([4.119, 1.691, 0.917], [2.153, 1.263, -0.792], 31)
    case 'hold':
      return shot([5.47 + 0.4 * u, 2.305, -3.364 - 0.33 * u], [1.068, 0.943, 1.032], 31)
    default:
      throw Error(name)
  }
}

let scene, camera, renderer, set, light, bounce, mirror, opts
export async function start(settings) {
  opts = settings
  scene = new T.Scene()
  renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  camera = new T.PerspectiveCamera()
  const resolution = opts.quick ? 1280 : opts.motion ? 2048 : 3584
  ;[light, set] = await Promise.all([daylight(scene, renderer, resolution), createSet()])
  mirror = cabinMirrors({ kei: set.kei.root, van: set.wagon.root })
  bounce = new T.PointLight(0xffedda, 0, 2.414)
  scene.add(set.root, bounce)
  scene.fog = new T.FogExp2(0xd5e8f4, 0.0059)
  renderer.toneMappingExposure = 1.095
  return Object.keys(clips)
}

export function render(name, t, u) {
  const { state: s } = set.pose(t)
  const view = cameraFor(set, s, name, u)
  const height = opts.quick ? 450 : opts.motion ? 720 : 1080
  const width = (height / 9) * 16
  renderer.setSize(width, height, false)
  renderShot({ scene, renderer, camera, set, light, bounce, mirror }, s, view)
  return renderer.domElement.toDataURL('image/jpeg', opts.motion ? 0.968 : 0.977).split(',')[1]
}
export const draw = (name) => render(name, clips[name], 0.5)
export function frame(i) {
  const { name, t, u } = atFrame(i)
  return render(name, t, u)
}

// The live inspector uses exactly the same lens, glass and shadow settings
// as the rendered cuts. The orbit camera is independent of the shot list.
export function renderShot({ scene, renderer, camera, set, light, bounce, mirror }, s, view, solo = false) {
  const { eye, at, fov, local, fill, above, radius } = view
  const world = (p) => (local ? set[local].suspended.localToWorld(V(p)) : V(p))
  const target = world(at)
  camera.position.copy(world(eye))
  camera.up.set(0, above ? 0 : 1, above ? 1 : 0)
  camera.lookAt(target)
  Object.assign(camera, {
    fov,
    aspect: 16 / 9,
    near: above ? 0.34 : view.feed ? 0.187 : local ? 0.016 : 0.047,
    far: 395,
  })
  camera.updateProjectionMatrix()
  const focus = target.clone()
  if (view.feed || view.mirror) focus.z = s.kei.z
  light.focus(focus.toArray(), radius ?? (view.inner ? 4.1 : 14))
  light.sun.position.copy(focus).addScaledVector(V([-0.44, 1.274, -0.712]), 49)
  bounce.visible = !!fill
  bounce.intensity = fill || 0
  bounce.position.copy(camera.position)
  bounce.position.y += 0.21
  // The front and rear lenses are inside their respective screens. Use a
  // polarised view through the glass, leaving both side windows closed.
  const glazing = []
  if (view.feed) {
    const prefix = view.feed === 'front' ? 'Screen' : 'Backlight'
    for (const suffix of ['1', '-1']) {
      set.kei.root.getObjectByName(prefix + suffix).traverse((o) => {
        if (!o.material) return
        const m = o.material
        if (!glazing.some((e) => e[0] === m)) glazing.push([m, m.opacity])
        m.opacity = 0.048
      })
    }
  }
  // There is no line of sight to the occupants through the opaque roof.
  const rooftop = !!above
  set.minase.group.visible = !rooftop && !view.feed && !view.inner && !view.mirror
  set.man.group.visible = !rooftop
  set.driver.group.visible = !solo && (!rooftop || s.seconds > 12.44)
  if (view.mirror) mirror.reflect(renderer, scene, 'kei')
  renderer.render(scene, camera)
  mirror.reset()
  for (const [m, old] of glazing) m.opacity = old
}
