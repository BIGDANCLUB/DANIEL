import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'

const V = (a) => new T.Vector3(...a)
const view = (t, eye, at, fov, span, opts = {}) => ({ t, eye, at, fov, span, ...opts })
const tall = { tall: true }
function dent(damage) {
  return view(6.9, [0.96, 0.466, 3.22], [0.38, 0.285, 2.446], 32, 3.8, { local: 'van', detail: true, damage })
}
function scratch(damage) {
  return view(6.9, [-0.78, 0.63, -3.47], [-0.28, 0.394, -2.46], 26, 3.8, {
    local: 'sedan',
    detail: true,
    damage,
  })
}
const dash = (t) => view(t, [-0.145, 1.529, 1.108], [0.4, 0.92, 5.49], 47, 9, { local: 'van', pov: 'van' })
const rear = (t) => view(t, [0.15, 1.35, -5.09], [0, 0.91, -1.3], 62, 9, { ...tall, local: 'kei' })
export const shots = {
  above: view(1.77, [9.1, 22.4, -29.41], [2.32, 0, -1.4], 65, 54, tall),
  plan: view(1.55, [2.42, 54.1, -1.01], [2.42, 0, -1], 68, 56, tall),
  taper: view(2.06, [19.43, 14.3, 46.93], [2.95, 0, 12.43], 56, 47, tall),
  entry: view(1.81, [13.3, 17.2, -71.3], [4.92, 0, -35.8], 48, 55),
  sign: view(3, [4.17, 2.09, -1.46], [3.87, 4.12, 23.7], 28, 30),
  side: view(5.68, [14.16, 4.36, 1.94], [1.75, 0.776, 1.94], 35, 17),
  minase: view(2.58, [-0.182, 1.319, 0.185], [-3.51, 1.26, 0.92], 64, 10, {
    local: 'kei',
    pov: 'kei',
    mirrors: ['right'],
  }),
  kanamori: view(4.1, [-0.443, 1.486, 0.183], [-0.07, 1.007, 4.5], 58, 12, {
    local: 'van',
    pov: 'van',
    mirrors: ['center', 'right'],
  }),
  mintDriver: view(3.94, [-0.205, 1.272, 0.687], [-0.34, 1.221, 0.07], 52, 4.5, {
    local: 'kei',
    ...tall,
    face: true,
  }),
  vanDriver: view(4.56, [0.166, 1.434, 0.806], [-0.437, 1.412, 0.18], 50, 5, {
    local: 'van',
    ...tall,
    face: true,
  }),
  before: dash(4.77),
  brake: dash(5.15),
  touch: view(6.045, [4.88, 0.819, 2.62], [1.65, 0.493, 2.54], 29, 7),
  contact: view(6.045, [4.35, 1.13, 2.58], [1.79, 0.575, 2.51], 48, 8, tall),
  gap: view(10.76, [6.72, 12.46, -16.86], [2.62, 0, -1.51], 63, 22, tall),
  merge: view(12.21, [6.55, 10.86, -9.54], [2.49, 0, 4.9], 65, 22, tall),
  thanks1: rear(15.24),
  off: rear(15.62),
  thanks2: rear(15.97),
  pull: view(17.68, [7.29, 15.26, 25.92], [3.64, 0, 35.22], 61, 32, tall),
  verge: view(24.67, [10.87, 1.94, 41.38], [7.63, 0.919, 42.92], 46, 11),
  pass: view(24.05, [-0.187, 1.323, 0.168], [3.4, 1.19, 2.64], 63, 13, {
    local: 'kei',
    pov: 'kei',
    mirrors: ['center', 'left'],
  }),
  parked: view(23.51, [5.9, 7.7, 38.27], [4.41, 0.63, 50.08], 55, 16, tall),
  vanLamps: view(7.04, [-1.48, 1.58, -6.08], [0, 1.01, -2.18], 34, 8, { local: 'van' }),
  sedanLamps: view(7.53, [3.05, 1.13, -4.01], [0, 0.657, -2.1], 37, 8, { local: 'sedan' }),
  triangle: view(24.08, [5.491, 0.534, 38.61], [5.05, 0.253, 39.82], 32, 5),
  pictogram: view(0.67, [-3.66, 2.72, -21.52], [-4.19, 2.38, -12.26], 23, 12, { plain: true }),
  plain: view(1.52, [8.33, 16.93, -26.7], [2.04, 0, -2.15], 64, 44, { plain: true, ...tall }),
  driveBy: view(22.1, [-0.27, 1.283, 0.21], [2.83, 1.014, 6.91], 49, 14, {
    local: 'kei',
    pov: 'kei',
    cleared: true,
    plain: true,
    mirrors: ['center'],
  }),
  profile: view(4.65, [19.66, 5.54, 0.55], [1.75, 0.92, 0.55], 32, 22),
  mirror: view(3.94, [-0.33, 1.282, 0.111], [-0.82, 1.106, 0.548], 27, 10, {
    local: 'kei',
    pov: 'kei',
    mirrors: ['right'],
  }),
  dent0: dent(0),
  dent50: dent(0.5),
  dent100: dent(1),
  rear0: scratch(0),
  rear50: scratch(0.5),
  rear100: scratch(1),
  front: view(6.94, [1.94, 0.86, 5.55], [0.062, 0.71, 2.06], 35, 7, {
    local: 'van',
    detail: true,
    damage: 1,
  }),
}
let scene, cam, renderer, set, light, bounce, options
export async function start(opts) {
  options = opts
  scene = new T.Scene()
  cam = new T.PerspectiveCamera()
  renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const resolution = opts.quick ? 1024 : opts.motion ? 1536 : 3072
  const names = opts.bench
    ? ['above', 'minase', 'kanamori', 'contact', 'merge']
    : opts.requested.length
      ? opts.requested
      : Object.keys(shots)
  if (opts.bench) shots.kanamori.tall = shots.minase.tall = true
  const actors = opts.motion || names.some((n) => !shots[n]?.detail || n === 'front')
  ;[light, set] = await Promise.all([
    daylight(scene, renderer, resolution),
    createSet({
      actors,
      withOfficer: !opts.motion && names.some((n) => ['pass', 'verge', 'driveBy'].includes(n)),
    }),
  ])
  bounce = new T.PointLight(0xffebd4, 0.17, 3)
  scene.add(set.root, bounce)
  return {
    names,
    fps: 24,
    count: 342,
    platform: { three: T.REVISION, shadowSize: resolution, antialias: true, gpu: 'SwiftShader' },
  }
}
function render(shot) {
  const { t, eye, at, fov, span, detail, local, pov, face } = shot
  const portrait = shot.tall || options.motion
  const w = options.motion ? 720 : portrait ? 1080 : 1600,
    h = options.motion ? 1280 : portrait ? 1920 : 900
  const width = options.quick ? w / 2 : w,
    height = options.quick ? h / 2 : h
  const s = shot.cleared ? set.cleared(t) : set.sample(t)
  if (detail) s.damage = shot.damage
  set.showText(!shot.plain)
  set.pose(s, { pov })
  for (const k of ['van', 'kei', 'lead', 'give', 'sedan']) set[k].visible = !detail || local === k
  for (const { car } of set.flows) car.visible = !detail
  renderer.setSize(width, height, false)
  const point = (a) => (local ? set[local].localToWorld(V(a)) : V(a))
  cam.position.copy(point(eye))
  const target = point(at)
  cam.lookAt(target)
  Object.assign(cam, {
    fov,
    aspect: width / height,
    near: detail || local ? 0.016 : eye[1] > 10 ? 0.45 : 0.056,
    far: 1250,
  })
  cam.updateProjectionMatrix()
  light.focus(target.toArray(), span)
  bounce.visible = !!(face || detail || pov)
  bounce.position.copy(cam.position)
  bounce.position.y += 0.23
  bounce.intensity = face ? 0.36 : detail ? 0.19 : 0.26
  renderer.toneMappingExposure = detail ? 1.22 : 1.075
  const slots = shot.mirrors
  if (slots) set.mirrors.reflect(renderer, scene, local, slots)
  renderer.render(scene, cam)
  return { width, height, triangles: renderer.info.render.triangles }
}
export function draw(name) {
  const start = performance.now()
  const info = render(shots[name])
  const data = renderer.domElement.toDataURL(options.bench ? 'image/png' : 'image/jpeg', 0.965).split(',')[1]
  return { name, ...info, data, browserMs: Math.round(performance.now() - start) }
}

// Seconds of the review film -> time in the common take. Only the wait
// before traffic starts again is elided, between the two fixed cameras.
export function filmShot(t) {
  if (t < 3.75)
    return view(0.6 + t, [6.94, 17.38, -25.91 + 2.15 * t], [2.46, 0, -2.66 + 1.54 * t], 65, 43, tall)
  if (t < 4.75) return { ...dash(0.6 + t), fov: 65, tall: true }
  if (t < 6.5) return view(0.6 + t, [5.83, 1.23, 2.51], [1.79, 0.56, 2.475], 49, 8, tall)
  const u = 9.08 + t - 6.5
  if (t < 11.75) {
    const z = set.sample(u).kei.z
    return view(u, [5.09, 13.8, z - 16.64], [2.62, 0, z - 0.55], 63, 28, tall)
  }
  return rear(u)
}
export function frame(t) {
  render(filmShot(t))
  return renderer.domElement.toDataURL('image/jpeg', 0.969).split(',')[1]
}
