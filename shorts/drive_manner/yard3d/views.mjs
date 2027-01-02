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
  const scene = new T.Scene(),
    perspective = new T.PerspectiveCamera(40, 1.5, 0.08, 430),
    plan = new T.OrthographicCamera(-13.5, 13.5, 24, -24, 0.1, 100)
  plan.up.set(0, 0, 1)
  const light = await daylight(scene, renderer, 2048)
  scene.fog = new T.FogExp2(0xd9e9f7, 0.0105)
  const load = async (path) => finish((await new GLTFLoader().loadAsync('/' + path + '.glb')).scene)
  const asset = (name) => load('yard3d/out/' + name)
  const truck = await asset('truck')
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
  scene.add(man)
  const yard = await asset('yard')
  const { width, length, line, departureHours } = yard.getObjectByName('TruckBays').userData
  const occupied = new Set()
  // Check actual geometry, including mirrors but excluding the soft shadow planes.
  function park(car, col, row) {
    const x = col * width
    const z = row * length
    const box = new T.Box3().setFromObject(car, true)
    car.position.set(x, 0, z - (box.min.z + box.max.z) / 2)
    box.translate(car.position)
    const dx = (width - line) / 2 - Math.max(x - box.min.x, box.max.x - x)
    const dz = (length - line) / 2 - Math.max(z - box.min.z, box.max.z - z)
    const slot = [departureHours[col + 4], row].join('/')
    if (Math.abs(col) > 1 || Math.abs(row) > 1 || occupied.has(slot) || Math.min(dx, dz) <= 0)
      throw Error('Invalid bay ' + slot)
    occupied.add(slot)
    console.log(slot, 'position', car.position.toArray().join(), 'clearance', dx, dz)
  }
  park(truck, 0, -1)
  await applyCarLook(truck, { color: 0x146894 })
  contact(truck, 0, 0, 4.3, 16, 0.007, 0.85)
  scene.add(yard)
  const fleet = new T.Group()
  scene.add(fleet)
  const van = await load('cars_v2/out/van_v2')
  console.log('van', JSON.stringify(new T.Box3().setFromObject(van, true)))
  park(van, 0, 0)
  await applyCarLook(van, { color: 0x080a11 })
  contact(van, 0, 0, 2.98, 6.122, 0.007, 0.9)
  fleet.add(van)
  const far = await asset('truck_far')
  const early = new T.Group()
  fleet.add(early)
  for (const [col, row, color] of [
    [0, 1, 0xc5361c],
    [-1, 1, 0xf1efe6],
    [-1, 0, 0x932f38],
    [-1, -1, 0x246a63],
    [1, 1, 0x1b426b],
    [1, 0, 0x77a8af],
    [1, -1, 0xe19a32],
  ]) {
    const t = far.clone()
    park(t, col, row)
    await applyCarLook(t, { color })
    contact(t, 0, 0, 4.3, 16, 0.007, 0.85)
    const parent = col === -1 ? early : fleet
    parent.add(t)
  }
  if (occupied.size !== 9) throw Error('Expected three full lanes')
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
  if (!selection.length) selection = ['box', 'lane', 'sign', 'desk', 'rise', 'arrival']
  if (selection.includes('arrival')) {
    visitor = await load('cars_v2/out/kei_mint_v2')
    const front = new T.Box3().setFromObject(visitor, true).max.z
    await applyCarLook(visitor)
    contact(visitor, 0, 0, 2.6, 4.48, 0.004, 0.85)
    visitor.position.set(-width, 0, -24.5)
    const gap = -length * 1.5 - line / 2 - visitor.position.z - front
    if (gap <= 0) throw Error('Visitor crossed entrance line')
    console.log('Visitor nose to entrance line', gap)
    scene.add(visitor)
  }
  const shots = {
    arrival: [[-11.4, 6.78, -32.5], [-3.64, 2.48, -22], 43, 23],
    time: [[0, 6.2, -6.95], [0, 0.01, -4.56], 37, 9],
    desk: [[299.85, 1.59, -3.22], [300, 1.205, 0.25], 41, 5],
    props: [[-0.084, 0.45, 1.04], [0, 0.1, 0], 32, 1.2],
    bed: [[-0.2, 2.858, 4.459], [-0.02, 1.63, 3.89], 58, 3],
    scene: [[-13, 15.5, 31], [0, 1.36, 1], 41, 38],
    box: [[0, 40, -2.3], [0, 0, -2.3], null, 28],
    face: [[-2.159, 2.31, -8.336], [-1.087, 2.432, -8.528], 29, 3],
    rise: [[-2.166, 1.62, -8.168], [-1.074, 2.281, -8.513], 49, 4],
    end: [[-4.25, 32, -39], [0, 1, -5.5], 44, 40],
    lot: [[-12, 28.4, -38.6], [0, 1.22, -2.5], 54, 44],
    middle: [[0, 40, 0], [0, 0, 0], null, 15],
    top: [[2.2, 44, -3.8], [0, 0, 0], 58, 30],
    sign: [[-6.81, 3.98, -28.22], [-5.19, 5.72, -21.39], 29, 12],
    plaza: [[-10, 4, 18.25], [-3.5, 3.1, 35.25], 31, 25],
    dial: [[-8.32, 4.266, 26.81], [-7.72, 4.48, 31.14], 36, 5],
    lane: [[0, 4.9, -32.6], [0, 0.3, -22.65], 41, 19],
    empty: [[0, 29, -34], [0, 0.7, -6], 57, 30],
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
      'end',
      'long',
      'top',
      'middle',
      'sign',
      'plaza',
      'dial',
      'scene',
      'box',
      'face',
      'rise',
      'time',
      'arrival',
      'lane',
      'empty',
    ].includes(key)
    perspective.near = parked ? 0.08 : 0.018
    if (visitor) visitor.visible = key === 'arrival'
    const evening = ['arrival', 'middle', 'end'].includes(key)
    clock(yard, evening ? 17 : 9)
    fleet.visible = parked
    early.visible = !evening
    van.visible = key !== 'empty'
    kit.visible = key === 'props'
    truck.visible = !['props', 'desk', 'lane', 'empty'].includes(key)
    blanket.visible = key === 'bed'

    truck.position.z = parked ? -length : 0
    drawCurtains(
      truck,
      key === 'partial' ? 0.39 : parked || ['closed', 'rear', 'seam'].includes(key) ? 0 : 1,
    )
    man.visible = key === 'scale' || key === 'arrival'
    if (key === 'arrival') {
      man.position.set(-5.25, 0.152 - bounds.min.y * man.scale.y, -22.8)
      man.rotation.y = 2.34
    } else if (key === 'scale') {
      man.position.set(-2.23, -bounds.min.y * man.scale.y, 4.76)
      man.rotation.y = 0.72
    }
    const camera = fov === null ? plan : perspective
    if (camera === plan) {
      plan.zoom = key === 'middle' ? 3 : 1
      renderer.setSize(900, 1600, false)
    } else {
      const portrait = key === 'end'
      perspective.aspect = portrait ? 9 / 16 : 1.5
      if (portrait) renderer.setSize(900, 1600, false)
      else renderer.setSize(1200, 800, false)
    }
    scene.fog.density = camera === plan ? 0.002 : 0.0105
    light.focus(aim, radius)
    const direction = evening
      ? [-0.86, 0.43, -0.58]
      : key === 'desk'
        ? [0.43, 0.85, -0.98]
        : [-0.74, 1.17, 0.51]
    light.sun.color.set(evening ? 0xffb066 : 0xfff1da)
    light.sun.intensity = evening ? 4.5 : key === 'desk' ? 2.15 : 3.27
    scene.environmentIntensity = evening ? 0.49 : 0.86
    scene.fog.color.set(evening ? 0xffc497 : 0xd9e9f7)
    light.sun.position.copy(light.sun.target.position).addScaledVector(new T.Vector3(...direction), 50)
    camera.position.fromArray(pos)
    camera.lookAt(...aim)
    if (fov) camera.fov = fov
    camera.updateProjectionMatrix()
    renderer.render(scene, camera)
    await window.save(key, renderer.domElement.toDataURL('image/jpeg', 0.94))
    console.log(key)
  }
}
