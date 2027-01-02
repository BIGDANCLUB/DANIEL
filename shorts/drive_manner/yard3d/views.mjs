import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, daylight, contact } from '../highway3d/studio.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'

export function drawCurtains(truck, open) {
  for (const side of ['Front', 'R', 'L']) {
    const o = truck.getObjectByName('Curtain' + side)
    o.morphTargetInfluences[o.morphTargetDictionary.open] = open
  }
  truck.getObjectByName('RestSign').visible = open === 0
}

export function clock(yard, h, m = 0) {
  yard.getObjectByName('HourHand').rotation.z = ((h + m / 60) * Math.PI) / 6
  yard.getObjectByName('MinuteHand').rotation.z = (m * Math.PI) / 30
}

export async function review(selection) {
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(1200, 800, false)
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(40, 1.5, 0.018, 430)
  const light = await daylight(scene, renderer, 2048)
  scene.fog = new T.FogExp2(0xd9e9f7, 0.0105)
  const load = async (path) => finish((await new GLTFLoader().loadAsync('/' + path + '.glb')).scene)
  const asset = (name) => load('yard3d/out/' + name)
  const truck = await asset('truck')
  console.log(
    'Truck before contact shadows',
    new T.Box3().setFromObject(truck, true).getSize(new T.Vector3()).toArray().join(),
  )
  await applyCarLook(truck)
  contact(truck, 0, 0, 4.3, 16, 0.005, 0.85)
  scene.add(truck)
  const man = await load('cpp_avatar/kanamori/out/kanamori_v2')
  for (const [side, s] of [
    ['left', 1],
    ['right', -1],
  ]) {
    man.getObjectByName(side + 'UpperArm').rotation.set(-0.06, 0, -s * 1.24)
    man.getObjectByName(side + 'LowerArm').rotation.set(0, -s * 0.13, -s * 0.14)
    man.getObjectByName(side + 'Hand').rotation.set(0, s * 0.033, -s * 0.08)
  }
  man.getObjectByName('head').rotation.x = -0.12
  man.updateMatrixWorld(true)
  const bounds = new T.Box3().setFromObject(man, true)
  man.scale.setScalar(1.8 / (bounds.max.y - bounds.min.y))
  man.position.set(-2.23, -bounds.min.y * man.scale.y, 4.76)
  man.rotation.y = 0.72
  scene.add(man)
  man.updateMatrixWorld(true)
  console.log('Man', JSON.stringify(new T.Box3().setFromObject(man, true)))
  const yard = await asset('yard')
  clock(yard, 9)
  scene.add(yard)
  const fleet = new T.Group()
  scene.add(fleet)
  const van = await load('cars_v2/out/van_v2')
  console.log('van', JSON.stringify(new T.Box3().setFromObject(van, true)))
  await applyCarLook(van, { color: 0x080a11 })
  contact(van, 0, 0, 2.98, 6.122, 0.004, 0.9)
  van.position.z = -0.023045
  fleet.add(van)
  const far = await asset('truck_far')
  for (const [x, z, color] of [
    [0, 9.521955, 0xc5361c],
    [-3.5, 6.45, 0xf1efe6],
    [-3.5, -6.45, 0x246a63],
    [3.5, 6.45, 0x1b426b],
    [3.5, -6.45, 0xe19a32],
  ]) {
    const t = far.clone()
    await applyCarLook(t, { color })
    contact(t, 0, 0, 4.3, 16, 0.005, 0.85)
    t.position.set(x, 0, z)
    fleet.add(t)
  }
  const props = await asset('props')
  const kit = new T.Group()
  scene.add(kit)
  for (const [name, x, y, z] of [
    ['Coffee', -0.339, 0.022, 0],
    ['EmptyCones', -0.023, 0.022, 0],
    ['Phone', 0.292, 0.1, 0],
  ]) {
    const o = props.getObjectByName(name)
    o.position.set(x, y, z)
    kit.add(o)
  }
  const shelf = new T.Mesh(
    new T.BoxGeometry(1.37, 0.12, 0.76),
    new T.MeshStandardMaterial({ color: 0x906d55 }),
  )
  shelf.position.y = -0.038
  shelf.receiveShadow = true
  kit.add(shelf)
  const blanket = props.getObjectByName('Blanket')
  blanket.position.set(0.12, 1.607, 3.914)
  scene.add(blanket)
  let visitor
  if (!selection.length) selection = ['lot', 'box', 'scale', 'open', 'rise', 'arrival']
  if (selection.includes('arrival')) {
    visitor = await load('cars_v2/out/kei_mint_v2')
    await applyCarLook(visitor)
    contact(visitor, 0, 0, 2.6, 4.48, 0.004, 0.85)
    visitor.position.set(-7, 0, -20.45)
    scene.add(visitor)
  }
  const shots = {
    arrival: [[-13.64, 4.16, -27.14], [-6.17, 2.55, -17.95], 46, 16],
    time: [[1.245, 5.84, -24.27], [0, 0.01, -19.549], 39, 11],
    desk: [[-13.84, 1.787, 27.16], [-13.38, 1.57, 30.89], 47, 6],
    props: [[-0.084, 0.45, 1.04], [0, 0.1, 0], 32, 1.2],
    bed: [[-0.2, 2.858, 4.459], [-0.02, 1.63, 3.89], 58, 3],
    scene: [[-13, 15.5, 31], [0, 1.36, 1], 41, 38],
    box: [[0, 20.7, -0.35], [0, 1, 0], 39, 15],
    face: [[-2.159, 2.31, -4.358], [-1.087, 2.432, -4.55], 29, 3],
    rise: [[-2.166, 1.62, -4.19], [-1.074, 2.281, -4.535], 49, 4],

    lot: [[-12, 23.4, -32.6], [0, 1.22, -0.67], 53, 39],
    top: [[2.2, 33, -3.8], [0, 0, 0], 58, 25],
    sign: [[-6.81, 3.12, -24.22], [-4.65, 5.07, -16.91], 35, 12],
    plaza: [[-10, 4, 14], [-3.5, 3.1, 31], 31, 25],
    dial: [[-8.32, 4.266, 22.56], [-7.72, 4.48, 26.89], 36, 5],
    lane: [[2.28, 5.05, -22], [-0.22, 0.34, -10.64], 42, 15],
    long: [[33, 14, -27], [3, 1.741, 7], 45, 52],
    partial: [[-1.49, 2.496, 8.67], [-0.26, 2.438, 5.825], 28, 4],
    scale: [[-8, 3.4, 11.9], [0, 1.74, 1.46], 33, 12],
    seam: [[-2, 2.23, 7.93], [0, 2.401, 5.785], 30, 5],
    front: [[-2.69, 2.504, 9.68], [0, 1.856, 5.461], 39, 5],
    open: [[-3.18, 2.72, 5.49], [-0.56, 2.294, 4.96], 31, 4],
    closed: [[-2.636, 2.246, 5.155], [-1.1, 2.427, 4.975], 26, 4],
    inside: [[0.706, 2.628, 4.737], [-0.559, 1.983, 5.152], 61, 3],
    rear: [[7, 3.952, -11], [0, 1.665, -1.416], 32, 12],
  }
  for (const key of selection) {
    const [pos, aim, fov, radius] = shots[key]
    const parked = [
      'lot',
      'long',
      'top',
      'sign',
      'plaza',
      'dial',
      'scene',
      'box',
      'face',
      'rise',
      'time',
      'arrival',
      'desk',
    ].includes(key)
    if (visitor) visitor.visible = key === 'arrival'
    fleet.visible = parked
    kit.visible = key === 'props'
    truck.visible = key !== 'props'
    blanket.visible = key === 'bed'

    truck.position.z = parked ? -9.521955 : 0
    drawCurtains(
      truck,
      key === 'partial' ? 0.39 : parked || ['closed', 'rear', 'seam'].includes(key) ? 0 : 1,
    )
    man.visible = key === 'scale'
    light.focus(aim, radius)
    light.sun.position.copy(light.sun.target.position).addScaledVector(new T.Vector3(-0.74, 1.17, 0.51), 50)
    camera.position.fromArray(pos)
    camera.lookAt(...aim)
    camera.fov = fov
    camera.updateProjectionMatrix()
    renderer.render(scene, camera)
    await window.save(key, renderer.domElement.toDataURL('image/jpeg', 0.94))
    console.log(key)
  }
}
