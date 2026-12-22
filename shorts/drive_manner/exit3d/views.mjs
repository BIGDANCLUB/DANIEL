import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { rightMirror } from './mirror.mjs'
import { afterExit } from './motion.mjs'

const V = (p) => new T.Vector3(...p)
const shot = (eye, at, fov, detail = {}) => ({ eye, at, fov, ...detail })
const local = (id, eye, at, fov, options) => shot(eye, at, fov, { local: id, ...options })
const bird = (x, z, h, fov = 47) => shot([x, h, z], [x, 0, z], fov, { above: true, radius: h * 0.59 })
const face = (id, eye, at, fov) => local(id, eye, at, fov, { fill: 0.163, inner: true })
const tint = { fill: 0.101, inner: true }
// Extra stills cover the three approach boards, lane boundaries and the cabins.
const approachBoards = { advance2km: -2000, advance1km: -1000, advance500m: -500 }
const cabins = { sedanCabin: 'mob1', compactCabin: 'mob2', truckCabin: 'mob3' }

export const stills = {
  advance2km: 0,
  advance1km: 0,
  advance500m: 0,
  taper: 0,
  hatching: 43,
  lastExit: 112,
  mergeEnd: afterExit(661),
  sedanCabin: 14.2,
  compactCabin: 14.2,
  truckCabin: 14.2,
  flank: 4.92,
  sedanMirror: 13.41,
  wheelStop: 25.64,
  delay: 27.06,
  lineStop: 36.02,
  leave: 41.26,
  passShop: 89.4,
  opening: 0.86,
  tail: 1.57,
  mint: 2.34,
  minase: 2.81,
  front: 3.74,
  watch: 4.04,
  fly: 5.13,
  window: 6.04,
  brakes: 9.11,
  amber: 12.71,
  plead: 13.98,
  mob1: 16.22,
  mob2: 17.51,
  mob3: 14.76,
  lorryBed: 15.25,
  creep: 19.62,
  leftMirror: 19.63,
  blink1: 20.6,
  blink2: 20.9,
  blink3: 21.3,
  grip: 3.413,
  roll: 23.864,
  stop: 26.87,
  clear: 29.17,
  approach: 27.92,
  mirror: 28.681,
  mirrorOff: 28.4,
  flashA: 28.68,
  cab: 29.33,
  flashB: 29.71,
  warning: 30.66,
  hazards: 34.49,
  flashC: 30.689,
  flashD: 31.446,
  flashE: 32.21,
  flashF: 32.93,
  flashG: 33.68,
  stopped: 36.07,
  panic: 34.91,
  go: 37.55,
  exitBoard: 38.3,
  miss: 38.81,
  fork: 42.54,
  ramp: 43.41,
  shock: 45.06,
  distance: afterExit(982),
  twelve: afterExit(987),
  mintExit: 76.29,
  mintRamp: 78.69,
  relief: 78.64,
  shop: afterExit(1094),
  sign: afterExit(1098),
  later: 92.18,
  regret: 93.1,
  alone: 95.35,
  truck: 14.63,
  truckBack: 14.87,
  sedan: 16.7,
  compact: 17.9,
}
export function cameraFor(set, s, name, u = 0.5) {
  const v = s.van,
    k = s.kei
  if (name in approachBoards) {
    const z = approachBoards[name]
    return shot([1.72, 2.29, z - 21.6], [3.19, 6.67, z], 38, { radius: 25 })
  }
  if (name in cabins) {
    const id = cabins[name]
    const [x, y, z] = set.cars[id].getObjectByName('World').userData.steering_center
    return local(id, [x + 0.571, y + 0.41, z - 0.704], [x + 0.061, y + 0.066, z - 0.093], 76, {
      fill: 0.09,
      inner: true,
    })
  }
  if (name.startsWith('flash')) {
    const id = name.at(-1),
      tall = id === 'B'
    const x = { A: -1, B: 0.68, C: -1, D: 0.65, E: -0.63, F: 0.93, G: -0.55 }[id]
    return tall
      ? local(id, [x, 2.35, 13.83], [0, 1.75, 5.1], 42, { radius: 14 })
      : local(id, [x, 1.54, 8.07], [0, 0.85, 1.95], 41, { radius: 11 })
  }
  if (/^(mob|blink)/.test(name)) {
    const i = Number(name.at(-1)),
      id = 'mob' + i
    const [x, y, z] = set.cars[id].getObjectByName('World').userData.eyes
    const close = name.startsWith('blink')
    return face(
      id,
      [x - 0.784, y + 0.058, z + 0.311],
      [x - 0.034, y - 0.047, z - 0.07],
      (close ? 35 : 49) - u * 2,
    )
  }
  switch (name) {
    case 'taper':
      return bird(4, -329, 91, 49)
    case 'mergeEnd':
      return bird(3, 661, 108, 49)
    case 'lastExit':
      return shot([10.72, 31.9, 2.3], [11.02, 0, 30.46], 60, { radius: 46 })
    case 'hatching':
      return shot([5.13, 14.55, 0.45], [5.36, 0, 19.6], 59, { radius: 35 })
    case 'flank':
      return local('van', [-6.26, 1.72, 5.37 - u * 2], [0, 1.01, 0.235], 68, { radius: 13 })
    case 'sedanMirror':
      return local('mob1', [-0.561, 1.17, 0.155], [-0.987, 1.024, 0.64], 36, {
        mirror: 'sedan',
        fill: 0.062,
      })
    case 'wheelStop':
      return shot([-0.922, 0.608, -14.051], [0.882, 0.411, -14.52], 54, { radius: 11 })
    case 'delay':
      return shot([2.85, 18, -95], [3.26, 0.078, -48], 42, { radius: 59 })
    case 'lineStop':
      return shot([2.724, 28.469, -96.6], [3.117, 0.28, -35], 46, { radius: 69 })
    case 'leave':
      return local('van', [-2.576, 4.68, -13.1], [1.367, 0.46, 1.789], 45, { radius: 28 })
    case 'passShop':
      return local('van', [0.227, 1.42, 0.174], [21, 6.24, 9.4], 57, { feed: true, radius: 35 })
    case 'opening':
      return shot([4.88, 23, v.z - 22], [3.43, 0.05, v.z + 13], 48, { radius: 53 })
    case 'tail':
      return bird(3.4, v.z + 6, 43, 53)
    case 'mint':
      return local('kei', [-1.781, 3.19, 8.581], [-0.11, 0.861, -0.621], 37, { radius: 16 })
    case 'minase':
    case 'relief':
      return face('kei', [-0.107, 1.252, 0.591], [-0.325, 1.176, 0.094], 53 - u * 3)
    case 'front':
    case 'panic':
    case 'shock':
    case 'regret':
      return face(
        'van',
        [-0.302, 1.506, 0.999],
        [-0.438, 1.377, 0.239],
        (name === 'front' ? 60 : 46) - u * 3,
      )
    case 'watch':
    case 'later': {
      const ref = set.watch.face
      const scale = (name === 'watch' ? 1.41 : 1.275) - 0.068 * u
      return shot(
        ref.localToWorld(V([0.017, 0.031, 0.124 * scale])).toArray(),
        ref.localToWorld(V([0, 0, 0])).toArray(),
        34,
        { dial: true, fill: 0.012, inner: true, radius: 2 },
      )
    }
    case 'fly':
      return local('van', [-2.4, 3.85, -10.25], [1.21, 1.08, 1.1], 43, { radius: 20 })
    case 'window':
      return face('kei', [0.589, 1.263, 0.275], [-0.381, 1.182, 0.168], 58)
    case 'brakes':
      return local('van', [-1.286, 4.217, -11.877], [1.24, 0.99, 1.02], 40, { radius: 23 })
    case 'amber':
    case 'go':
      return local('van', [1.318, 1.579, -7.84], [0.22, 1.01, -1.75], 46, { radius: 15 })
    case 'plead':
      return face('van', [0.536, 1.398, 0.458], [-0.437, 1.369, 0.262], 43 - 3 * u)
    case 'creep':
      return bird(3.57, v.z, 27.84, 48)
    case 'leftMirror':
      return local('van', [-0.07, 1.45, 0.297], [1.047, 1.177, 1.057], 31, { ...tint, mirror: 'left' })
    case 'roll':
      return shot([2.76, 17.85, -41], [3.54, 0, -22.5], 59, { radius: 29 })
    case 'stop':
      return bird(3.18, -15.8, 41, 53)
    case 'clear':
      return bird(2.86, -16.3, 43, 53)
    case 'grip':
      return face('van', [0.595, 1.425, 0.694], [-0.337, 1.239, 0.523], 56)

    case 'approach':
      return local('A', [-0.315, 1.184, 0.326], [-0.11, 1.147, 14], 47, {
        feed: true,
        fill: 0.061,
        radius: 32,
      })
    case 'mirror':
    case 'mirrorOff':
      return local('van', [-0.13, 1.546, 0.187], [0, 1.617, 0.669], 56, { ...tint, mirror: 'center' })
    case 'cab':
      return local('B', [-0.488, 2.314, 4.676], [0, 1.29, 20], 47, { feed: true, fill: 0.063, radius: 31 })
    case 'warning':
      return local('kei', [-0.348, 1.271, 0.221], [-3.35, 1.153, 25], 31, { feed: true, radius: 32 })
    case 'hazards':
      return local('G', [0.471, 2.245, -9.46], [0, 1.06, -1.16], 36, { radius: 22 })
    case 'stopped':
      return shot([1.71, 37, -165], [2.82, 0, -66], 38, { radius: 98 })
    case 'exitBoard':
      return shot([1.9, 2.5, -23 + 4 * u], [6.52, 6.84, 0], 39 - 4 * u, { radius: 20 })
    case 'miss':
      return local('van', [-0.081, 1.627, 1.558], [4.13, 5.546, 9.13], 68, { feed: true })
    case 'fork':
      return bird(4.97, 16.92, 56, 49)
    case 'ramp':
      return shot([4.07, 17, -3], [7.33, 0, 24.52], 52, { radius: 37 })
    case 'distance':
      return shot([4.62, 3.97, 978.65 + u * 5.05], [10.55, 5.33, 1000], 47, { radius: 23 })
    case 'twelve':
      return shot([8.39, 6.45, 984.8 + u * 1.11], [10.55, 6.59, 1000], 50, { radius: 16 })
    case 'mintExit':
      return shot([6.59, 17.32, -9.4], [6.72, 0.43, k.z], 44, { radius: 33 })
    case 'mintRamp':
      return local('kei', [2.689, 2.135, 7.97], [-0.157, 0.869, 0.22], 39, { radius: 18 })
    case 'shop':
      return shot([3, 2.53, v.z], [24, 5.04, 1102], 65, { radius: 39 })
    case 'sign':
      return shot([3, 3.38, v.z], [21.3, 7.81, 1100], 39, { radius: 28 })
    case 'alone':
      return shot([3.49, 5.21, afterZ(94.14) - 15], [1.77, 1.07, afterZ(95.15)], 32, { radius: 43 })
    case 'truck':
    case 'sedan':
    case 'compact': {
      const id = { truck: 'mob3', sedan: 'mob1', compact: 'mob2' }[name]
      return local(id, [4.063, 2.273, 7.42], [0.19, 0.77, 0.31], 54, { radius: 11 })
    }
    case 'truckBack':
      return local('mob3', [3.48, 3.247, -6.53], [0.11, 0.87, -0.15], 50, { radius: 10 })
    case 'lorryBed':
      return local('mob3', [2.66, 5.74, -3.352], [0, 0.824, 0], 41, { radius: 12 })
    default:
      throw Error('Unknown camera ' + name)
  }
}
const afterZ = (t) => -16 + 23 * (t - 36.55 - 4.6)

export async function studio(renderer, { quality = 1856, ...options } = {}) {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera()
  const light = await daylight(scene, renderer, quality)
  const set = await createSet(options)
  const sedanMirror = rightMirror(set.cars.mob1)
  const fill = new T.PointLight(0xffefdd, 0, 2.61)
  scene.add(set.root, fill)
  scene.fog = new T.FogExp2(0xcddfe9, 0.00395)
  renderer.toneMappingExposure = 1.087
  function render(name, t, u = 0.5, override = {}) {
    const s = set.pose(t, override)
    const view = cameraFor(set, s, name, u)
    const { eye, at, fov, local, above, radius, dial, mirror, feed, inner } = view
    const world = (p) => (local ? set.cars[local].localToWorld(V(p)) : V(p))
    const target = world(at)
    camera.position.copy(world(eye))
    camera.up.set(0, above ? 0 : 1, above ? 1 : 0)
    if (dial) camera.up.set(0, 1, 0).transformDirection(set.watch.face.matrixWorld)
    camera.lookAt(target)
    const aspect = renderer.domElement.width / renderer.domElement.height
    Object.assign(camera, {
      fov: (2 * Math.atan(Math.tan((fov * Math.PI) / 360) * Math.max(1, 9 / 16 / aspect)) * 180) / Math.PI,
      aspect,
      near: above ? 0.6 : dial ? 0.001 : inner ? 0.012 : feed ? 0.06 : 0.126,
      far: dial ? 12 : inner && !mirror ? 230 : 474,
    })
    camera.updateProjectionMatrix()
    set.selectLOD(camera.position, { above })
    const focus = target.clone()
    if (mirror || feed) focus.z = s[local].z
    light.focus(focus.toArray(), radius ?? (inner ? 4.3 : 21))
    light.sun.position.copy(focus).addScaledVector(V([-0.487, 1.241, -0.719]), 49)
    fill.visible = !!view.fill
    fill.intensity = view.fill ?? 0
    fill.position.copy(camera.position)
    fill.position.y += dial ? 0.05 : 0.146
    const glass = new Map()
    if (local && (feed || inner)) {
      set.cars[local].traverse((o) => {
        const m = o.material
        if (!m?.transparent || !['Glass', 'Windshield', 'Window'].includes(m.name) || glass.has(m)) return
        glass.set(m, m.opacity)
        m.opacity = feed ? 0.054 : 0.097
      })
    }
    try {
      if (mirror === 'sedan') sedanMirror.reflect(renderer, scene)
      else if (mirror) set.mirrors.reflect(renderer, scene, local, [mirror])
      renderer.render(scene, camera)
    } finally {
      sedanMirror.reset()
      set.mirrors.reset()
      for (const [m, v] of glass) m.opacity = v
    }
    return s
  }
  return { set, camera, scene, renderer, light, render }
}

let view
export async function start({ width, height, quality, mobs }) {
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(width, height, false)
  view = await studio(renderer, { quality, mobs })
  return Object.keys(stills)
}
export function draw([name, t = stills[name], u = 0.5]) {
  view.render(name, t ?? stills[name], u)
  return view.renderer.domElement.toDataURL('image/jpeg', 0.964).split(',')[1]
}
export function active() {
  return view
}
