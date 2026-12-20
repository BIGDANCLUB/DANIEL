import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet, reflections } from './stage.mjs'
import { lens } from '../town3d/lens.js'

const V = (p) => new T.Vector3(...p)
const shot = (t, eye, at, fov, radius, options = {}) => ({ t, eye, at, fov, radius, ...options })
const portrait = { tall: true },
  cabin = { local: 'van', pov: 'van', fill: 0.18 },
  sedan = { local: 'sedan', fill: 0.14 },
  windowView = (t) => shot(t, [-1.562, 1.245, 0.895], [-0.633, 1.175, -0.024], 33, 4.6, sedan)
const lamp = (t) => shot(t, [36.28, 3.92, 4.32], [29.95, 5.325, 4.537], 13, 12)
const display = (t) =>
  shot(t, [-0.025, 1.214, 0.467], [0.026, 1.13, 0.922], 32, 17, { ...cabin, feed: true, fill: 0.045 })
const mouth = (t) => shot(t, [5.84, 14.24, -2.61], [0, 0.12, 8.92], 50, 27)
export const shots = {
  above: shot(0.21, [33.5, 31, 2.4], [0.53, 0.12, 2.9], 63, 65, portrait),
  map: shot(1.1, [-1.41, 55.33, -12.82], [0, 0.04, 6.56], 49, 64),
  side: shot(28.52, [-6.87, 2.86, -9.77], [-0.68, 1.73, 8.92], 33, 29),
  avenue: shot(0.92, [-2.58, 1.43, 6.47], [12.74, 1.82, 4.82], 26, 31),
  green: lamp(29),
  yellow: lamp(35),
  red: lamp(38),
  entrance: shot(0.44, [1.9, 2.07, 2.91], [-0.62, 1.41, 13.9], 42, 28),
  noEntry: shot(1.26, [-3.17, 2.03, 7.24], [-4.072, 2.35, 9.39], 25.5, 8, { aperture: 0.019 }),
  oneWay: shot(1.24, [-0.48, 2.02, 19.74], [1.745, 2.29, 18.79], 20, 9, { aperture: 0.014 }),
  arrow: shot(2.02, [-0.081, 9.6, 15.1], [0, 0.04, 15.93], 42, 18, portrait),
  lane: shot(1.38, [-0.49, 1.73, 10.63], [0.24, 1.76, 32.5], 53, 26, portrait),
  into: shot(4.25, [1.93, 15.82, 1.52], [0.41, 0.18, 9.81], 57, 27, portrait),
  wrongWay: shot(8.54, [-0.43, 12.12, 14.51], [0, 0.25, 17.96], 60, 17, portrait),
  approach: shot(8.9, [-0.36, 1.475, 0.39], [-0.098, 1.092, 7.26], 42, 14, cabin),
  meet: shot(10.75, [-0.6, 13.8, 23.91], [0, 0.14, 25.31], 57, 22, portrait),
  close: shot(10.75, [1.57, 2.09, 24.9], [0, 0.702, 25.35], 49, 9, portrait),
  inside: shot(10.79, [-0.306, 1.486, 0.366], [0.058, 1.001, 5.77], 44, 13, cabin),
  panic: shot(10.69, [0.247, 1.38, 0.754], [-0.43, 1.38, 0.226], 38, 4.4, { local: 'van', fill: 0.14 }),
  shut: windowView(10.99),
  half: windowView(11.61),
  window: windowView(13.84),
  fromWindow: shot(14.45, [-1.49, 1.291, -0.56], [-0.332, 1.11, 3.21], 48, 11, sedan),
  folded: shot(30.5, [0.294, 1.19, 0.61], [-0.44, 1.018, -0.037], 47, 4.5, sedan),
  glasses: shot(32.69, [-0.092, 1.182, 0.558], [-0.471, 1.159, -0.067], 40, 4.5, sedan),
  glance: shot(18.32, [0.442, 1.414, 0.356], [-0.438, 1.385, 0.215], 39, 4.3, { local: 'van', fill: 0.15 }),
  hazard: shot(22.23, [-1.183, 1.562, -6.47], [0, 1.031, -1.182], 34, 17, { local: 'van' }),
  monitor: display(22.7),
  waiting: display(28.68),
  guides: display(42.05),
  clear: shot(38.97, [-0.14, 3.17, 17.91], [0, 0.43, 5.43], 45, 33),
  traffic: shot(30.82, [-0.14, 3.17, 17.91], [0, 0.43, 5.43], 45, 33),
  queue: shot(38.04, [52.57, 5.741, 4.81], [32.26, 2.113, 3.41], 27, 35),
  reverseOnly: shot(22.23, [-1.183, 1.562, -6.47], [0, 1.031, -1.182], 34, 17, { local: 'van', v2: true }),
  cyclist: shot(37.69, [4.08, 1.83, -2.6], [-0.06, 1.23, 9.142], 29, 22, { v2: true }),
  helper: shot(39.05, [-0.196, 1.78, 14.7], [-3.712, 1.138, 11.11], 27, 14, { v2: true }),
  guiding: { ...mouth(42.41), v2: true },
  constant: { ...mouth(43.6), flow: 'constant' },
  gap: mouth(39),
  backOut: mouth(43.6),
  turn: shot(44.85, [0.961, 13.32, -1.84], [3.084, 0.096, 6.06], 55, 23, portrait),
  straight: shot(47.93, [13.12, 1.53, 0.91], [6.138, 1.049, 5.31], 29, 24),
  away: shot(52.34, [5.51, 1.24, 6.51], [-4.44, 1.09, 4.84], 23, 36),
  legal: shot(54.11, [-8.426, 2.16, 1.804], [-1.872, 0.995, 7.13], 34, 21),
}
let renderer, scene, set, light, camera, opts, bounce, probe, film
export async function start(options) {
  opts = options
  scene = new T.Scene()
  renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const gl = renderer.getContext(),
    debug = gl.getExtension('WEBGL_debug_renderer_info')
  const platform = {
    three: T.REVISION,
    gpu: debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL),
    shadowSize: opts.quick ? 1280 : opts.motion ? 1664 : 3072,
    antialias: true,
  }
  console.log(platform.gpu)
  const needsV2 =
    !opts.bench && !opts.motion && (opts.requested.length ? opts.requested.some((n) => shots[n]?.v2) : true)
  ;[light, set] = await Promise.all([
    daylight(scene, renderer, platform.shadowSize),
    createSet({
      version: needsV2 ? 'v2' : 'v1',
      detail: opts.motion ? 25 : 50,
      monitorWidth: opts.quick ? 576 : opts.motion ? 800 : 1344,
    }),
  ])
  camera = new T.PerspectiveCamera()
  bounce = new T.PointLight(0xffe4c7, 0.21, 3.67)
  scene.add(set.root, bounce)
  scene.fog = new T.FogExp2(0xd6e1f1, 0.00477)
  function focus(target, radius) {
    light.focus(target.toArray(), radius)
    light.sun.position.copy(target).addScaledVector(new T.Vector3(0.46, 1.42, -0.81), 46)
  }
  light.adjust = focus
  focus(V([0, 1, 12]), 52)
  if (set.extras) set.extras.root.visible = false
  probe = reflections(renderer, scene, set, opts.quick ? 128 : 256)
  film = lens(renderer, !opts.quick)
  const names = opts.bench
    ? ['above', 'meet', 'window', 'monitor', 'turn']
    : opts.requested.length
      ? opts.requested
      : Object.keys(shots)
  return { names, platform, fps, count }
}
function render(view) {
  const { t, eye, at, fov, radius, local, pov, feed, fill, aperture } = view
  const tall = opts.bench || view.tall
  const width = ((opts.motion ? 1280 : tall ? 1080 : 1680) * (opts.quick ? 0.46 : 1)) | 0
  const height = ((opts.motion ? 720 : tall ? 1920 : 1000) * (opts.quick ? 0.46 : 1)) | 0
  renderer.setSize(width, height, false)
  const state = set.sample(t, view.flow)
  if (!view.v2 && state.van.reverse) state.van.signal = 'both'
  set.pose(state, { pov })
  if (set.extras) set.extras.root.visible = !!view.v2
  probe.update()
  const point = (p) => (local ? set[local].localToWorld(V(p)) : V(p))
  const target = point(at)
  camera.position.copy(point(eye))
  camera.up.set(0, 1, 0)
  if (!local && eye[1] > 9 && Math.abs(at[0] - eye[0]) < 8) camera.up.set(0, 0, 1)
  camera.lookAt(target)
  if (opts.motion) {
    // Neither driver can cast a visible shadow through a car roof at this elevation.
    for (const driver of [set.kanamori, set.kowamote]) {
      const distance = driver.group.getWorldPosition(new T.Vector3()).distanceTo(camera.position)
      if (distance > 29) driver.group.visible = false
    }
  }
  Object.assign(camera, {
    fov:
      opts.bench && !view.tall
        ? (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * 2.55) * 180) / Math.PI
        : fov,
    aspect: width / height,
    near: local ? 0.012 : eye[1] > 10 ? 0.36 : 0.045,
    far: 450,
  })
  camera.updateProjectionMatrix()
  light.adjust(target, radius)
  bounce.visible = !!fill
  bounce.position.copy(camera.position)
  bounce.position.y += 0.109
  bounce.intensity = fill || 0
  renderer.toneMappingExposure = 1.08
  if (feed) set.monitor.update(renderer, scene)
  if (aperture) film(scene, camera, { target: target.toArray(), aperture }, width, height)
  else renderer.render(scene, camera)
  return { width, height, triangles: renderer.info.render.triangles }
}
export function draw(name) {
  if (!shots[name]) throw Error('Check shot name ' + name)
  const start = performance.now()
  const info = render(shots[name])
  const data = renderer.domElement.toDataURL(opts.bench ? 'image/png' : 'image/jpeg', 0.97).split(',')[1]
  return { name, ...info, data, browserMs: Math.round(performance.now() - start) }
}

import { atFrame, count, fps } from './edit.mjs'
export function movieShot(i) {
  const { name, t, u } = atFrame(i)
  switch (name) {
    case 'avenue':
      return shot(t, [2.35, 1.72, 11.6 - 1.34 * u], [0, 1.17, -0.34], 22, 25, { local: 'van' })
    case 'noEntry':
      return { ...shots.noEntry, t, fov: 27 - 2 * u, aperture: 0.012 }
    case 'enter':
      return shot(
        t,
        [1.725 - 1.5 * u, 17.92, 1.69 + 9.7 * u],
        [3.72 * (1 - u) ** 3, 0.3, 8.32 + 7.86 * u],
        50,
        23,
      )
    case 'noses':
      return shot(t, [-0.369, 10.24, 24.53], [0.03, 0.18, 25.41], 53 - 6 * u, 18)
    case 'window':
      return { ...windowView(t), fov: 33 - 2 * u }
    case 'folded':
      return { ...shots.folded, t, fov: 49 }
    case 'glasses':
      return { ...shots.glasses, t, fov: 43 - 2 * u }
    case 'clearRoad':
      return shot(t, [-0.115, 4.91, 17.61], [0, 1.5, 6.67], 46, 30)
    case 'out':
      return shot(t, [6.17, 15.32, -1.01], [1.08 + 2.92 * u, 0.28, 9.74 - 3.26 * u], 49, 31)
    case 'depart':
      return shot(t, [14.32 - 7.2 * u, 1.847, 1.623 + 2.19 * u], [6.255 - 10.4 * u * u, 1.173, 5.3], 27, 31)
    case 'exit':
      return shot(t, [-13.37, 2.53, 0.23], [-0.86 - 6.32 * u, 1.11, 8.6 - 3.22 * u], 34, 28)
    default:
      return { ...shots[name], t }
  }
}
export function frame(i) {
  render(movieShot(i))
  return renderer.domElement.toDataURL('image/jpeg', 0.966).split(',')[1]
}
