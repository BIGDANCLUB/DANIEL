import * as T from 'three'
import { daylight, loadModel, finish, contact } from '../highway3d/studio.mjs'
import { vehicle } from '../highway3d/traffic.mjs'
import { ambulance } from './ambulance.mjs'

// Eye, aim, vertical field of view. The comparison uses one common ground plane.
const views = {
  angle: [[5.85, 3.26, 8.95], [0, 1.22, 0.32], 30],
  front: [[0, 1.43, 10.6], [0, 1.29, 0], 20.8],
  side: [[-13, 1.41, 0], [0, 1.28, 0], 27],
  left: [[13, 1.41, 0], [0, 1.28, 0], 27],
  rear: [[0, 1.56, -10.6], [0, 1.27, 0], 20.8],
  back: [[-6.84, 3.24, -8.49], [0, 1.23, -0.31], 32],
  top: [[0, 14, 0], [0, 0, 0], 30],
  grille: [[-1.34, 1.21, 4.72], [-0.076, 0.777, 2.717], 34],
  beacon: [[2.01, 3.03, 3.87], [0.291, 2.282, 1.93], 26.5],
  speaker: [[-0.23, 2.401, 3.209], [0, 2.285, 2.203], 39],
  hatch: [[1.52, 1.53, -5.06], [0.129, 1.119, -2.645], 39],
  driver: [[-2.62, 1.749, 1.63], [-0.218, 1.49, 1.588], 34],
  lights: [[-4.88, 2.21, 8.73], [0, 1.232, 0.48], 29.8],
  brake: [[2.32, 1.513, -7.71], [0, 1.231, -1.08], 32.7],
  lineup: [[4.5, 4.6, 15.75], [0, 1.03, 0.206], 36.2],
  far: [[5.85, 3.26, 8.95], [0, 1.22, 0.32], 30],
  doors: [[-8.73, 3.26, -6.743], [-0.45, 1.29, -0.81], 43],
  closeSide: [[-2.4, 1.29, -3.3], [-0.731, 1.123, -2.225], 43],
  arch: [[-2.43, 0.702, 3.138], [-0.763, 0.451, 1.735], 34],
  roof: [[3.238, 4.123, 1.65], [0.387, 2.263, 1.397], 36],
  bay: [[0.47, 1.401, -5.82], [0, 1.29, -1.54], 37.5],
  portrait: [[4.23, 1.6, 9.57], [0, 1.33, 0.463], 47.5],
  street: [[-4.82, 1.88, 8.2], [0, 1.28, 0.464], 30],
  passing: [[4.43, 2.15, -9.5], [0, 1.3, -0.39], 48],
}
const onStreet = (name) => ['portrait', 'street', 'passing'].includes(name)
let renderer, scene, rig, car, distant, lot, draft, inspect, road, town
export async function start({ quick, normals, requested }) {
  draft = quick
  inspect = normals
  const names = requested.length ? requested : Object.keys(views)
  for (const name of names) if (!views[name]) throw Error('Unknown view ' + name)
  scene = new T.Scene()
  renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  rig = await daylight(scene, renderer, quick ? 1536 : 3072)
  scene.fog = new T.FogExp2(0xdce4ec, 0.022)
  const texture = async (type) => {
    const filename = '../cars3d/.cache/light/asphalt_02_' + type + '_2k.jpg'
    const t = await new T.TextureLoader().loadAsync(new URL(filename, import.meta.url).href)
    t.wrapS = t.wrapT = T.RepeatWrapping
    t.repeat.set(47, 47)
    t.anisotropy = 6
    return t
  }
  const map = await texture('diff')
  map.colorSpace = T.SRGBColorSpace
  const normalMap = await texture('nor_gl')
  road = new T.Mesh(
    new T.PlaneGeometry(220, 220),
    new T.MeshStandardMaterial({
      color: 0xc2cbd9,
      roughness: 0.9,
      map,
      normalMap,
      normalScale: new T.Vector2(0.44, 0.44),
    }),
  )
  road.rotation.x = -Math.PI / 2
  road.receiveShadow = true
  scene.add(road)
  car = await ambulance()
  scene.add(car)
  if (names.includes('far')) {
    distant = await ambulance({ far: true })
    scene.add(distant)
  }
  lot = new T.Group()
  scene.add(lot)
  if (names.includes('lineup')) {
    const van = finish((await loadModel('../cars3d/out/van.glb')).scene)
    contact(van, 0, 0, 3.1, 6.72)
    van.position.set(-3.15, 0, 0.31)
    const patrol = await vehicle('patrol')
    patrol.beacon(0, false)
    patrol.position.set(3.15, 0, 0.28)
    lot.add(van, patrol)
  }
  if (names.some(onStreet)) {
    town = finish((await loadModel('../jam3d/out/cross.glb')).scene)
    town.rotation.y = Math.PI / 2
    town.position.set(-1.75, 0, 32)
    scene.add(town)
  }
  if (inspect) {
    road.visible = false
    renderer.shadowMap.enabled = false
    scene.background = new T.Color(0x102c49)
    const check = new T.ShaderMaterial({
      side: T.DoubleSide,
      vertexShader:
        'varying vec3 n; void main(){n = normalMatrix * normal; gl_Position=projectionMatrix * modelViewMatrix * vec4(position, 1.0);}',
      fragmentShader:
        'varying vec3 n; void main(){gl_FragColor=gl_FrontFacing ? vec4(.25+abs(n)*.68,1.0) : vec4(1.,0.,.19,1.);}',
    })
    for (const root of [car, distant])
      root?.traverse((o) => {
        if (!o.isMesh) return
        if (o.material.transparent || ['Marking', 'Contact'].includes(o.material.name)) o.visible = false
        o.material = check
      })
  }
  return names
}

export function draw(name, seconds) {
  const scale = draft ? 0.6 : 1
  const vertical = name === 'portrait' || name === 'passing'
  const width = (vertical ? 1080 : 1200) * scale
  const height = (vertical ? 1920 : 1200) * scale
  renderer.setSize(width, height)
  let [eye, at, fov] = views[name]
  const moving = Number.isFinite(seconds)
  const dt = moving ? seconds - 2.25 : 0
  const decel = T.MathUtils.clamp(dt - 0.75, 0, 1.2)
  const z = 3.9 * Math.min(dt, 1.95) - 1.625 * decel * decel
  if (moving) {
    eye = dt < 0 ? [4.1, 1.57, 9.24 + z * 0.23] : [4.29, 2.03, -9.42 + z * 0.25]
    at = [0, 1.31, z + (dt < 0 ? 0.47 : -0.42)]
    fov = 47.8
  }
  car.position.z = z
  car.travel(z)
  const camera = new T.PerspectiveCamera(fov, width / height, 0.034, 230)
  camera.position.fromArray(eye)
  if (name === 'top') camera.up.set(0, 0, 1)
  camera.lookAt(...at)
  lot.visible = name === 'lineup'
  car.visible = name !== 'far'
  if (distant) distant.visible = !car.visible
  const siren = ['lights', 'brake'].includes(name) || onStreet(name)
  car
    .siren(moving ? seconds : name === 'lights' || name === 'street' ? 0.41 : 0.049, siren)
    .brake(name === 'brake' || dt >= 0.75)
    .headlights(name === 'lights' || moving)
    .signal(name === 'brake' || dt > 0 ? 'L' : false, moving ? dt : undefined)
  for (const d of ['Door_R', 'Slide_R', 'Liftgate'])
    car.door(d, name === 'doors' || (name === 'bay' && d === 'Liftgate') ? 1 : 0)
  rig.focus(at, name === 'lineup' ? 7.4 : name === 'speaker' ? 1.21 : 4.1)
  const sx = eye[0] < -0.1 ? -1 : 1
  const sz = eye[2] < -0.1 ? -1 : 1
  rig.sun.position.fromArray(at).addScaledVector(new T.Vector3(0.71 * sx, 1.107, 0.71 * sz), 50)
  const dim = name === 'lights' || name === 'brake'
  scene.backgroundIntensity = dim ? 0.44 : 1
  scene.fog.color.setHex(dim ? 0xaeb8cb : 0xdce4ec)
  scene.environmentIntensity = dim ? 0.36 : 0.85
  rig.sun.intensity = dim ? 0.58 : 2.46
  if (town) town.visible = onStreet(name)
  road.visible = !inspect && !onStreet(name)
  scene.fog.density = onStreet(name) ? 0.0065 : name === 'lineup' ? 0.0105 : 0.019
  if (onStreet(name)) {
    rig.focus(at, 12.5)
    rig.sun.position.fromArray(at).addScaledVector(new T.Vector3(0.59, 1.17, 0.77), 50)
    rig.sun.intensity = 3.0
  }
  if (name === 'bay') {
    rig.sun.position.fromArray(at).addScaledVector(new T.Vector3(-0.12, 0.38, -1.12), 58)
    rig.sun.intensity = 1.73
  }
  renderer.toneMappingExposure = 1.01
  renderer.render(scene, camera)
  return {
    width,
    height,
    triangles: renderer.info.render.triangles,
    data: renderer.domElement.toDataURL('image/jpeg', draft ? 0.94 : 0.966).split(',')[1],
  }
}
