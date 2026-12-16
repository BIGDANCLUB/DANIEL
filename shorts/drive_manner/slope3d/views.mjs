// Shot positions in world space, or in the named vehicle's space for interior inserts.
import * as T from 'three'
import { createSet } from './stage.mjs'
import { daylight } from '../highway3d/studio.mjs'
import { streetReflection } from './streetlight.mjs'
import { lens } from '../town3d/lens.js'

const portrait = [1080, 1920],
  wide = [1600, 1000],
  railView = [[-2.84, 1.19, 7.185], [1.75, 0.608, 8.015], 9.43, wide, 7]
export const shots = {
  above: [[-3.43, 23.4, -34], [0, 1, -14.3], 65, portrait, 45],
  side: [[-17.2, 2.02, -6.92], [1.3, 2.61, -5.994], 33.6, [1920, 706], 40],
  profile: [[-13.53, 1.87, -13.15], [1.75, 2.38, -13.15], 26.4, [1800, 900], 30],
  distance: [[-3.06, 9.125, -67.9], [1.28, 7.907, -91.52], 20, wide, 42],
  downhill: [[-1.9, 4.95, -39.7], [0.4, 1.37, -15], 37, wide, 44],
  dash: ['front', null, 57, wide, 41],
  dashTall: ['front', null, 67, portrait, 39],
  junction: [[-2.39, 2.22, -12], [0.79, 2.06, 3], 44, wide, 24],
  plan: [[0.03, 28, -2], [0.03, 0, -1.98], 48, wide, 29],
  field: [[-7, 5.8, -2], [1.7, 0.7, 8.65], 48, wide, 24],
  corner: [[1.95, 2.25, -7.4], [-4.54, 2.84, -1.41], 27, wide, 19],
  red: [[1.24, 4.54, 4.58], [1.73, 5.337, 8.74], 18, wide, 11],
  yellow: [[1.24, 4.54, 4.58], [1.73, 5.337, 8.74], 18, wide, 11],
  green: [[1.24, 4.54, 4.58], [1.73, 5.337, 8.74], 18, wide, 11],
  dent0: [[-0.738, 1.181, 4.032], [0, 0.636, 2.38], 39, wide, 6, 'van', 0.005],
  dent50: [[-0.738, 1.181, 4.032], [0, 0.636, 2.38], 39, wide, 6, 'van', 0.005],
  dent100: [[-0.738, 1.181, 4.032], [0, 0.636, 2.38], 39, wide, 6, 'van', 0.005],
  crease: [[-1.36, 1.05, 3.41], [-0.09, 0.576, 2.36], 33, wide, 5, 'van', 0.008],
  rail0: railView,
  rail50: railView,
  rail100: railView,
  contact: [[-0.52, 1.128, 7.23], [1.61, 0.56, 7.863], 36, wide, 7],
  empty: [[-2.8, 1.85, -1.533], [0, 1.13, 0.34], 38, wide, 10, 'van'],
  neutral: [[-0.43, 1.203, 0.748], [-0.438, 1.141, 0.926], 34, wide, 2.4, 'van', 0.0006],
  brake: [[-0.163, 0.912, 0.501], [-0.081, 0.744, 0.646], 33, wide, 2.3, 'van', 0.0009],
  frontUnit: [[0.152, 1.445, 0.565], [0.194, 1.426, 0.749], 32.5, wide, 2.3, 'kei', 0.00094],
  rearUnit: [[0.027, 1.403, -1.303], [0.073, 1.441, -1.446], 30, wide, 2.1, 'kei', 0.00076],
  optic: [[0.284, 1.473, 0.982], [0.194, 1.426, 0.75], 24, wide, 2.4, 'kei', 0.00126],
  rear: ['rear', null, 65, [1600, 900], 32],
  reverseEmpty: ['rear', null, 65, [1600, 900], 32],
  mirror: [[-0.288, 1.43, -0.064], [0.01, 1.426, 0.57], 18, [1700, 820], 29, 'kei'],
  stopped: [[-2.72, 5.14, -26.8], [2.32, 1.85, -11.2], 57, portrait, 34],
  impactTall: [[-4.68, 8.41, -0.69], [1.26, 0.38, 5.14], 54, portrait, 28],
  after: [[-2.9, 2.54, 10.63], [1.8, 0.93, 6.77], 52, portrait, 18],
}
let renderer, scene, set, light, film, cam, options, bounce
const vec = (a) => new T.Vector3(...a)
export async function start(opts) {
  options = opts
  const names = opts.bench
    ? ['above', 'dashTall', 'stopped', 'impactTall']
    : opts.requested.length
      ? opts.requested
      : Object.keys(shots)
  for (const name of names) if (!shots[name]) throw Error('Unknown shot ' + name)
  renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  document.body.append(renderer.domElement)
  scene = new T.Scene()
  cam = new T.PerspectiveCamera()
  const actors =
    !opts.motion &&
    names.some((n) =>
      ['rear', 'mirror', 'above', 'dash', 'dashTall', 'downhill', 'side', 'profile', 'stopped'].includes(
        n,
      ),
    )
  ;[light, set] = await Promise.all([
    daylight(scene, renderer, opts.quick ? 1536 : opts.motion ? 2048 : 3072),
    createSet({ actors }),
  ])
  scene.add(set.root)
  scene.fog.density = 0.0045
  bounce = new T.PointLight(0xffeddc, 1.4, 1.85)
  scene.add(bounce)
  bounce.visible = false
  light.focus([0, 2, -8], 34)
  streetReflection(scene, renderer, set, opts.quick ? 128 : 256)
  film = lens(renderer, !opts.quick)
  const gl = renderer.getContext(),
    debug = gl.getExtension('WEBGL_debug_renderer_info')
  const platform = {
    three: T.REVISION,
    device: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : 'WebGL2',
    aa: gl.getContextAttributes().antialias,
    shadow: light.sun.shadow.mapSize.x,
  }
  const fps = 24
  console.log('impact', set.motion.impact, 's', set.motion.approachSpeed, 'm/s')
  return { names, platform, fps, count: Math.ceil((set.motion.impact + 2.31) * fps) }
}

function foreground(side = false) {
  // Lateral section, remove the houses directly between the camera and the road.
  for (const o of set.road.getObjectByName('World').children)
    if (/^(West|Convex0|PedestrianRailR)/.test(o.name)) o.visible = !side
}
function exposeGlass(name) {
  const internal = /mirror|rearUnit|frontUnit|optic/.test(name)
  for (const car of [set.van, set.kei])
    car.traverse((o) => {
      const m = o.material
      if (!m || !['Privacy', 'Windshield', 'Glass'].includes(m.name)) return
      m.userData.base ??= m.opacity
      const through = (car === set.kei && internal) || (car === set.van && /rear|mirror|empty/.test(name))
      m.opacity = through ? 0.126 : m.userData.base
    })
}
function configure(name) {
  const [eye, target, fov, size, radius, local, aperture] = shots[name]
  const factor = options.quick ? 0.47 : 1
  const [width, height] = size.map((x) => Math.round(x * factor))
  const following = ['rear', 'mirror'].includes(name)
  const setup = {
    driver: [
      'above',
      'dash',
      'dashTall',
      'downhill',
      'stopped',
      'side',
      'profile',
      'rear',
      'mirror',
    ].includes(name),
  }
  if (following) Object.assign(setup, { keiZ: -36, z: -40.96, signalColor: 'green', keiDriver: false })
  if (name === 'reverseEmpty') Object.assign(setup, { keiZ: -36, showVan: false })
  if (name.startsWith('dash')) setup.keiZ = -26.52
  if (name === 'downhill') Object.assign(setup, { keiZ: -27.56, z: -21.6 })
  if (/junction|plan|field|corner|red|yellow|green|rail|distance/.test(name))
    Object.assign(setup, { showKei: false, showVan: false })
  if (name in { red: 1, yellow: 1, green: 1 }) setup.signalColor = name
  if (/dent|crease|rail/.test(name)) {
    const damage = { dent0: 0, rail0: 0, dent50: 0.5, rail50: 0.5 }[name] ?? 1
    Object.assign(setup, { damage, z: 1.97, door: 0.945, showKei: false })
  }
  if (name === 'empty') Object.assign(setup, { door: 0.946, z: -7.26 })
  if (name === 'contact' || name === 'impactTall')
    Object.assign(setup, set.motion.sample(set.motion.impact + set.motion.duration), { keiDriver: false })
  if (name === 'after') Object.assign(setup, set.motion.sample(set.motion.impact + 2.5))
  if (local === 'kei') setup.keiDriver = false
  setup.neutral = ['neutral', 'empty', 'contact', 'after'].includes(name)
  set.pose(setup)
  foreground(name === 'side' || name === 'profile')
  exposeGlass(name)
  renderer.setSize(width, height)
  const isClose = ['frontUnit', 'rearUnit', 'optic', 'brake', 'neutral'].includes(name)
  const near = isClose
    ? 0.003
    : ['above', 'plan'].includes(name)
      ? 0.38
      : typeof eye === 'string'
        ? 0.066
        : 0.039
  Object.assign(cam, { fov, aspect: width / height, near, far: 650 })
  const point = (a) => (local ? set[local].localToWorld(vec(a)) : vec(a))
  let at
  if (typeof eye === 'string') {
    const mount = set.recorders[eye]
    mount.getWorldPosition(cam.position)
    mount.getWorldQuaternion(cam.quaternion)
    at = cam
      .getWorldDirection(new T.Vector3())
      .multiplyScalar(eye === 'front' ? 16 : 4)
      .add(cam.position)
  } else {
    cam.position.copy(point(eye))
    at = point(target)
    cam.lookAt(at)
  }
  cam.updateProjectionMatrix()
  cam.updateMatrixWorld(true)
  light.focus(at.toArray(), radius)
  renderer.toneMappingExposure = isClose ? 1.55 : name === 'mirror' ? 1.32 : 1.086
  bounce.visible = isClose
  bounce.position.copy(cam.position)
  if (/Unit/.test(name)) bounce.position.y += 0.11
  bounce.intensity = name === 'brake' ? 0.127 : name === 'neutral' ? 0.006 : 0.064
  if (name === 'mirror') set.recorders.reflect(renderer, scene, cam)
  else set.recorders.release()
  return { width, height, at, aperture }
}
export function draw(name) {
  const start = performance.now()
  const { width, height, at, aperture } = configure(name)
  let triangles
  scene.onAfterRender = () => {
    triangles = renderer.info.render.triangles
  }
  if (aperture) film(scene, cam, { target: at.toArray(), aperture }, width, height)
  else renderer.render(scene, cam)
  scene.onAfterRender = () => {}
  const data = renderer.domElement
    .toDataURL(options.bench ? 'image/png' : 'image/jpeg', 0.965)
    .split(',')[1]
  return { name, width, height, data, triangles, browserMs: Math.round(performance.now() - start) }
}

// Four cameras sample one continuous take. None of the cameras resets the clock.
export function frame(t) {
  const { motion, terrain } = set
  const pose = motion.sample(t)
  const { z } = pose,
    y = terrain.height(z)
  const draft = options.quick
  set.pose(pose)
  let eye, at, fov, radius
  if (t < 2.33) {
    // First show the empty driver's seat, then the rotation of the wheels.
    eye = [-2.16, 2.071, -12.675]
    at = [0.943, y + 1.044, z + 0.153]
    fov = 63
    radius = 14
  } else if (t < 5.17) {
    eye = [-3.67, y + 2.139, z + 5.666]
    at = [1.197, y + 0.972, z + 0.572]
    fov = 68
    radius = 22
  } else if (t < motion.impact + 0.87) {
    const track = T.MathUtils.smoothstep(t, 5.18, motion.impact + 0.1)
    eye = [-2.32 - track * 2.36, 12.38 - track * 3.97, -8.35 + track * 7.66]
    at = [1.26, 0.38, 1.12 + z * 0.737]
    fov = 61 - track * 7
    radius = 28
  } else {
    eye = [0.904, 1.377, 8.916]
    at = [1.673, 0.675, 7.615]
    fov = 62
    radius = 6.4
  }
  renderer.setSize(draft ? 360 : 720, draft ? 640 : 1280)
  Object.assign(cam, { fov, aspect: 9 / 16, near: 0.059, far: 650 })
  cam.position.fromArray(eye)
  cam.lookAt(...at)
  cam.updateProjectionMatrix()
  light.focus(at, radius)
  bounce.visible = t < 2.33
  bounce.intensity = 1.39
  bounce.distance = 4.67
  bounce.position.set(-0.463, 2.37, z - 0.313)
  renderer.toneMappingExposure = 1.09
  renderer.render(scene, cam)
  return renderer.domElement.toDataURL('image/jpeg', 0.955).split(',')[1]
}
