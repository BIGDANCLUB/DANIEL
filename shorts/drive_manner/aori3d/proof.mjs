import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { daylight, contact, finish } from '../highway3d/studio.mjs'
import { wagonRig } from '../wagon3d/rig.mjs'
import { passenger } from '../cpp_avatar/husband/passenger.mjs'

const cameras = {
  wagonFront: [[-3.46, 1.44, 5.66], [0, 0.89, 0], 25],
  wagonBack: [[3.69, 1.68, -5.94], [0, 0.87, 0], 24],
  wagonSide: [[6.88, 1.23, 0.015], [0, 0.875, 0.015], 22],
  lamps: [[0, 1.33, -5.74], [0, 0.93, -1.71], 31],
  door: [[-4.94, 1.77, 2.4], [0, 0.94, 0], 32],
  window: [[-3.54, 1.27, 0.05], [-0.44, 1.14, 0.239], 24],
  rearSeat: [[0.056, 1.285, -0.128], [0.008, 1.086, -0.798], 77],
  child: [[-0.102, 0.954, -0.202], [0.385, 0.954, -0.636], 79],
  father: [[0.163, 1.446, -0.129], [-0.334, 1.199, -0.821], 46],
  portrait: [[0.185, 1.38, 0.078], [-0.345, 1.247, -0.786], 39],
}
let scene, camera, renderer, car, rig, man, light, fill, quick, ground
export async function start(opts) {
  quick = opts.quick
  scene = new T.Scene()
  camera = new T.PerspectiveCamera()
  renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const model = await new GLTFLoader().loadAsync(
    new URL('../wagon3d/out/galmom_wagon.glb', import.meta.url).href,
  )
  car = finish(model.scene)
  scene.add(car)
  rig = wagonRig(car)
  man = await passenger(rig.car)
  contact(car, 0, 0, 2.87, 5.1, 0.004, 0.86)
  for (const [x, , z] of Object.values(rig.car.userData.wheels.centers))
    contact(car, x, z, 0.73, 1.04, 0.006, 0.95)
  light = await daylight(scene, renderer, quick ? 1408 : 3072)
  scene.background = new T.Color(0xe3edf1)
  scene.fog = new T.FogExp2(0xe3edf1, 0.039)
  ground = new T.Mesh(
    new T.PlaneGeometry(600, 600),
    new T.MeshStandardMaterial({ color: 0xbec7ca, roughness: 0.76 }),
  )
  ground.rotation.x = -Math.PI / 2
  ground.receiveShadow = true
  fill = new T.PointLight(0xffe6da, 0, 2.7)
  scene.add(ground, fill)
  light.focus([0, 0.59, 0], 4.2)
  return Object.keys(cameras).filter((n) => n !== 'portrait')
}
export function draw(name) {
  const [eye, target, fov] = cameras[name]
  const inner = ['rearSeat', 'child', 'father'].includes(name)
  const solo = name === 'portrait'
  const scale = quick ? 0.52 : 1
  const w = solo ? 768 : Math.round(1600 * scale),
    h = solo ? 768 : Math.round(960 * scale)
  renderer.setSize(w, h, false)
  if (solo) {
    scene.attach(man.group)
    car.visible = false
    ground.visible = false
    man.belt.visible = false
    scene.background = new T.Color(0x91abaa)
  }
  rig.door(name === 'door' ? 1.07 : 0)
  rig.window(name === 'window' ? 1 : 0)
  rig.turn(name === 'door' ? -0.27 : 0)
  rig.lights({ headlights: name === 'wagonFront', brake: name === 'lamps', hazards: name === 'lamps' })
  man.pose(2.7, 0.33)
  camera.position.fromArray(eye)
  camera.lookAt(...target)
  Object.assign(camera, { aspect: w / h, fov, near: 0.012, far: 220 })
  camera.updateProjectionMatrix()
  fill.position.set(0.036, 1.494, -0.364)
  fill.intensity = inner ? 0.241 : 0
  renderer.render(scene, camera)
  return renderer.domElement.toDataURL(solo ? 'image/png' : 'image/jpeg', 0.968).split(',')[1]
}
