import * as T from 'three'
import { daylight, contact } from '../../highway3d/studio.mjs'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { coatMinase, coatDriver } from './look.mjs'
const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
const scene = new T.Scene()
let m, car, ground
export async function start() {
  m = await coatMinase()
  scene.add(m.actor)
  const { focus, sun } = await daylight(scene, r, 1536)
  focus([0, 0.95, 0], 1.22)
  sun.position.set(-31, 27, 42)
  sun.intensity = 2.32
  scene.add(new T.HemisphereLight(0xfff7fa, 0xffeef1, 0.64))
  scene.background = new T.Color('#aec6d9')
  ground = new T.Group()
  scene.add(ground)
  contact(ground, 0, 0, 0.87, 0.55, 0.001, 0.57)
  const em = m.vrm.expressionManager
  for (const [key, ch] of Object.entries(em.expressionMap)) {
    em.resetValues()
    em.setValue(key, 1)
    em.update()
    if (!ch.binds.some((b) => b.primitives?.some((o) => o.morphTargetInfluences[b.index] > 0.001)))
      throw Error(key)
  }
}
export async function vehicle() {
  const car = (await new GLTFLoader().loadAsync('/exit3d/out/mob2_compact.glb')).scene
  const W = car.getObjectByName('World')
  car.traverse((o) => {
    if (o.isMesh && o !== W)
      o.visible =
        o.parent.name === 'SteeringWheel' ||
        (o.parent.name === 'Trim' && ['Twill', 'Piping', 'Stitch'].includes(o.material.name))
  })
  if (W.isMesh) W.layers.set(2)
  const d = await coatDriver(car)
  car.position.fromArray(W.userData.driver_hip).negate()
  car.position.y += 0.53
  car.updateMatrixWorld(true)
  return { car, d }
}
export async function draw(i, scale) {
  const drive = i === 4 || i === 9
  if (drive && !car) {
    car = (await vehicle()).car
    scene.add(car)
  }
  if (car) car.visible = drive
  ground.visible = !drive
  m.actor.visible = !drive
  m.pose(
    { 3: 'raise', 5: 'walk', 6: 'reach' }[i] || 'stand',
    i === 3 ? { notice: 0.38 } : i === 5 ? { smile: 0.5 } : { smile: 0.22 },
  )
  const [angle, y, z, span, w, h, tilt] = [
    [0, 0.834, 0, 1.79, 800, 1440, 0.04],
    [33, 1.193, 0, 1.025, 920, 1240, 0.045],
    [90, 0.839, 0, 1.79, 800, 1440, 0.045],
    [-24, 1.31, 0.05, 1.24, 960, 1280, 0.06],
    [38, 0.79, 0.135, 1.08, 1140, 1200, 0.26],
    [-37, 0.837, 0.01, 1.8, 880, 1440, 0.04],
    [60, 1.24, 0.16, 1.02, 960, 1000, 0.1],
    [169, 1.18, 0, 1.05, 900, 1120, 0.09],
    [5, 1.28, 0.05, 0.54, 960, 1024, 0.1],
    [23, 0.79, 0.13, 1.13, 1140, 1200, 0.3],
  ][i]
  const a = (angle * Math.PI) / 180,
    d = (span * w) / h
  const cam = new T.OrthographicCamera(-d / 2, d / 2, span / 2, -span / 2, 0.02, 12)
  cam.position.set(4 * Math.sin(a), y + tilt * 4, z + 4 * Math.cos(a))
  cam.lookAt(0, y, z)
  r.setSize(w * scale, h * scale)
  r.render(scene, cam)
  return r.domElement.toDataURL('image/jpeg', 0.96)
}
