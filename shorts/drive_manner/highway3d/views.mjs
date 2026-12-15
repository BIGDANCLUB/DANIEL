import { queue, stages, angles } from './queue.mjs'
import { portraits, shots } from '../cpp_avatar/police/shots.mjs'
import { inserts, setupInserts } from './inserts.mjs'
import { lens } from '../town3d/lens.js'
import { vehicle, displayFrame } from './traffic.mjs'
import * as T from 'three'
import { finish, model, daylight } from './studio.mjs'

const scene = new T.Scene()
const render = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
const camera = new T.PerspectiveCamera(45, 1, 0.044, 1250)
const views = {
  ...inserts,
  ...angles,
  road: [[5.3, 1.42, -4], [2.8, 2.6, 33], 52],
  verge: [[9.35, 1.61, -4], [4, 1.1, 6], 53],
  plan: [[5.6, 36, -18], [-1, 0, 3], 49],
  asphalt: [[4.47, 0.232, 6.21], [3.89, 0, 6.84], 44, 1350, 900, 0.017, 2.6],
  rail: [[5.71, 0.93, 4], [6.54, 0.663, 8.11], 53],
  guide: [[2.1, 1.6, 33], [1.36, 5, 59], 34],
}
const catalogue = {}
for (const name of ['patrol', 'compact', 'sedan', 'wagon', 'delivery', 'lorry']) {
  const q = name === 'lorry' ? 2.23 : name === 'delivery' ? 1.43 : 1
  for (const [suffix, p, t, f] of [
    ['front', [-4.55, 1.67, 5.8], [0, 0.74, 0], 29],
    ['rear', [4.36, 1.62, -5.61], [0, 0.77, 0], 30],
    ['side', [-8.61, 1.59, 0], [0, 0.79, 0], 27],
    ['top', [0.031, 8.54, 0], [0, 0.8, 0], 31],
    ['detail', [-1.47, 0.86, 3.7], [-0.39, 0.562, 2.07], 33],
    ['cab', [-0.157, 1.114, 0.048], [0.042, 0.929, 1.41], 69],
  ])
    views[name + '_' + suffix] = [p.map((x) => x * q), t.map((x) => x * q), f, 1350, 900, 0.028, 8 * q]
}
views.patrol_camera = [[0.417, 1.195, 0.359], [0.115, 1.036, 0.805], 31, 1350, 900, 0.012, 2]
views.lorry_front = [[-8.377, 3.916, 12.71], [0, 1.83, 0], 29, 1350, 900, 0.052, 22]
views.lorry_top = [[0.04, 17.47, 0], [0, 1.31, 0], 34, 1350, 900, 0.21, 23]
views.delivery_top = [[0.036, 10.78, 0], [0, 1.16, 0], 35, 1350, 900, 0.18, 14]
views.patrol_lens = [[-0.113, 1.166, 1.245], [0.092, 1.049, 0.82], 34, 1350, 900, 0.008, 1.3]
views.patrol_word = [[-2.167, 0.858, 0.669], [-0.911, 0.672, 0.414], 38, 1350, 900, 0.035, 2.51]
views.patrol_off = [[-1.51, 2.19, 1.43], [0, 1.586, 0], 28, 1350, 900, 0.025, 3]
views.patrol_beacon = [[-1.51, 2.19, 1.43], [0, 1.586, 0], 28, 1350, 900, 0.025, 3]
for (const n of ['delivery', 'lorry']) {
  const f = n === 'lorry' ? 5.63 : 2.87,
    k = n === 'lorry' ? 1 : 0.801
  views[n + '_cab'] = [[0, 2.24 * k, f - 1.13 * k], [-0.13, 1.88 * k, f + 0.17], 69, 1350, 900, 0.027, 6]
  views[n + '_detail'] = [
    [-1.89 * k, 1.14 * k, f + 1.22 * k],
    [-0.641 * k, 1.06 * k, f],
    41,
    1350,
    900,
    0.021,
    5,
  ]
}
for (const name of ['sedan', 'compact', 'wagon', 'lorry', 'delivery'])
  views[name + '_far'] = views[name + '_front']
let flow, portrait, options, light, setInsert, film
export async function start(opts) {
  options = opts
  const names = opts.officer
    ? Object.keys(shots)
        .filter((k) => k !== 'thumb')
        .map((k) => 'cop_' + k)
    : opts.requested.length
      ? opts.requested
      : Object.keys(views)
  if (!opts.requested.length) {
    if (opts.bench) names.splice(0, names.length, 'jam', 'dash', 'mint')
    if (opts.group)
      names.splice(
        0,
        names.length,
        ...names.filter((n) =>
          opts.group === 'scenes'
            ? n in stages
            : opts.group === 'parts'
              ? n in inserts
              : !(n in stages || n in inserts),
        ),
      )
  }
  let screen
  if (
    opts.monitor &&
    names.some((n) =>
      ['cop_hands', 'cop_tablet', 'window_tablet', 'patrol_camera', 'patrol_cab'].includes(n),
    )
  ) {
    screen = await new T.TextureLoader().loadAsync(new URL('./out/views/record.jpg', import.meta.url).href)
    screen.colorSpace = T.SRGBColorSpace
  }
  if (names.some((n) => n.startsWith('cop_')))
    portrait = await portraits(render, names[0] === 'cop_thumb', screen)
  if (names.every((n) => n.startsWith('cop_'))) return names
  light = await daylight(scene, render, opts.fast ? 1536 : 3072)
  scene.add(finish(await model('highway')))
  for (const key of names) {
    const type = key.endsWith('_far') ? key : key.split('_')[0]
    if ((views[type + '_front'] || key.endsWith('_far')) && !catalogue[type]) {
      const car = (catalogue[type] = await vehicle(type))
      car.beacon?.(0.021)
      if (type === 'patrol' && screen) displayFrame(car, screen)
      scene.add(car)
    }
  }
  if (names.some((n) => n in stages)) {
    flow = await queue({ withOfficer: names.some((n) => stages[n]?.question) })
    scene.add(flow.root)
  }
  setInsert = await setupInserts(scene, names, screen)
  film = lens(render, !opts.fast)
  return names
}
export async function draw(name) {
  if (name.startsWith('cop_')) return portrait(name)
  const started = performance.now()
  const kind = name.endsWith('_far') ? name : name.split('_')[0]
  for (const [type, o] of Object.entries(catalogue)) o.visible = kind === type
  if (flow) {
    flow.root.visible = name in stages
    if (flow.root.visible) flow.pose(stages[name])
  }
  const solo = catalogue[kind]
  solo?.beacon?.(0.021, name !== 'patrol_off')
  const [eye, at, fov, w = 1350, h = 900, near = 0.045, span = 34] = views[name]
  const k = options.fast ? 0.52 : 1
  render.setSize(Math.round(k * w), Math.round(k * h))
  Object.assign(camera, { aspect: w / h, fov, near: name === 'plan' ? 0.84 : near })
  camera.position.fromArray(eye)
  const offset = setInsert(name) ?? (solo ? new T.Vector3(1.65, 0, 8.47) : new T.Vector3())
  if (solo) solo.position.copy(offset)
  camera.position.add(offset)
  // The two catalogue lateral cameras need a clear sightline across the divider.
  const lateral = name.endsWith('_side') || name === 'lorry_front' || name === 'lorry_far'
  for (const id of ['Divider', 'OppositeRail']) scene.getObjectByName(id).visible = !lateral
  camera.lookAt(new T.Vector3(...at).add(offset))
  camera.updateProjectionMatrix()
  light.focus(new T.Vector3(...at).add(offset).toArray(), span)
  render.toneMappingExposure = /golf|irons|warning|dark/.test(name)
    ? 1.71
    : /dash|record/.test(name)
      ? 1.23
      : 1.086
  render.info.autoReset = true
  let triangles
  if (/debris|thread|impact|irons|flat|tyre|patrol_lens|verge_talk/.test(name)) {
    // Retain the scene count before the two full-screen passes reset WebGLInfo.
    scene.onAfterRender = () => {
      triangles = render.info.render.triangles
    }
    film(
      scene,
      camera,
      {
        target: new T.Vector3(...at).add(offset).toArray(),
        aperture: name === 'verge_talk' ? 0.011 : 0.0021,
      },
      render.domElement.width,
      render.domElement.height,
    )
    scene.onAfterRender = () => {}
  } else render.render(scene, camera)
  const png = options.bench
  const data = render.domElement.toDataURL(png ? 'image/png' : 'image/jpeg', 0.956).split(',')[1]
  return {
    name,
    data,
    png,
    browserMs: Math.round(performance.now() - started),
    triangles: triangles ?? render.info.render.triangles,
    width: render.domElement.width,
    height: render.domElement.height,
  }
}

export function platform() {
  const gl = render.getContext()
  const debug = gl.getExtension('WEBGL_debug_renderer_info')
  return {
    three: T.REVISION,
    device: debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : 'SwiftShader',
    aa: gl.getContextAttributes().antialias,
    sunShadowMap: light.sun.shadow.mapSize.x,
  }
}
