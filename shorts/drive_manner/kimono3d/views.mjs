import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { createSet } from '../shrine3d/stage.mjs'
import { finish, contact } from '../highway3d/studio.mjs'
import { createProps, installDent, installFence, press } from './props.mjs'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

export async function render({ ids = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], w = 696 }) {
  const scene = new T.Scene(),
    out = {},
    loader = new GLTFLoader()
  const load = async (f) => finish((await loader.loadAsync('/pickup3d/out/' + f + '.glb')).scene)
  const props = await createProps(),
    { get } = props
  const stage = ids.some((i) => i < 3 || i === 12) ? await createSet() : null
  const wagon = ids.some((i) => [2, 3, 4, 12].includes(i)) ? await load('wagon_empty') : null
  const road = ids.includes(11) ? await load('pickup') : null
  if (stage) scene.add(stage.root)
  if (wagon) {
    scene.add(wagon)
    contact(wagon, 0, 0, 2.92, 5, 0.002, 0.72)
  }
  if (road) scene.add(road)
  const cut = stage && installFence(stage, props)
  const damage = wagon && installDent(wagon, props)
  for (const key of ['Brake', 'Accelerator']) {
    for (let i = 0; i <= 20; i++) {
      press(props, key, i / 20)
      const foot = get('Foot'),
        pedal = get(key)
      const sole = foot.children.find((o) => o.material?.name === 'Rubber').geometry.attributes.position
      const contact = pedal.children.find((o) => o.material?.name === 'Rubber').geometry.attributes.position
      let low = Infinity,
        high = -Infinity,
        reach
      const v = new T.Vector3()
      for (let j = 0; j < sole.count; j++)
        low = Math.min(low, foot.localToWorld(v.fromBufferAttribute(sole, j)).y)
      for (let j = 0; j < contact.count; j++) {
        foot.worldToLocal(pedal.localToWorld(v.fromBufferAttribute(contact, j)))
        if (v.y > high) {
          high = v.y
          reach = -v.z
        }
      }
      if (Math.abs(low) > 0.0001 || Math.abs(high) > 0.0001 || reach > 0.24 || reach < 0.01)
        throw Error(JSON.stringify({ key, i, low, high, reach }))
    }
  }
  press(props, 'Accelerator', 0)
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(w, w * 0.625)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFShadowMap
  const env = new T.PMREMGenerator(renderer)
  scene.environment = env.fromScene(new RoomEnvironment()).texture
  scene.environmentIntensity = 0.42
  const sun = new T.DirectionalLight(0xffead2, 2.1)
  sun.castShadow = true
  sun.shadow.mapSize.setScalar(1536)
  sun.shadow.bias = -0.0001
  scene.add(props.root, sun, sun.target, new T.HemisphereLight(0xe3f0ff, 0xffdfcc, 1.36))
  const floor = new T.Mesh(new T.PlaneGeometry(100, 100), new T.MeshStandardMaterial({ color: 0x96adb5 }))
  floor.rotation.x = -Math.PI / 2
  floor.receiveShadow = true
  scene.add(floor)
  const views = [
    [[-16.3, 1.86, 1.92], [-21, 0.69, 0.91], 30],
    [[-17.14, 2.43, 1.9], [-21, 0.52, 0.91], 34],
    [[-22.68, 2.19, -1.57], [-19.94, 0.75, 0.87], 42],
    [[0.51, 0.66, 3.14], [0.028, 0.47, 1.88], 31],
    [[1.99, 1.36, 4.55], [0, 0.82, 1.4], 34],
    [[599.98, 0.204, 0.504], [600, 0.127, -0.035], 33],
    [[599.845, 0.166, 0.378], [600.022, 0.116, -0.047], 38],
    [[600.301, 0.147, 0.133], [600.044, 0.095, -0.058], 54],
    [[599.627, 0.274, -0.425], [600, 0.123, -0.125], 40],
    [[0.62, 1.16, 2.23], [0, 0.66, 0], 38],
    [[0.168, 0.046, 0.925], [0, -0.016, 0.025], 40],
    [[-1.94, 1.455, 0.75], [-5.2, 0.802, -0.77], 32],
    [[-22.84, 1.26, 0.52], [-20.75, 0.692, 0.91], 48],
  ]
  for (const id of ids) {
    const [p, t, fov] = views[id],
      camera = new T.PerspectiveCamera(fov, 1.6, id >= 5 && id < 11 ? 0.004 : 0.07, 210)
    camera.position.fromArray(p)
    camera.lookAt(...t)
    if (stage) {
      stage.root.visible = id < 3 || id === 12
      cut.hit(id !== 0)
    }
    if (wagon) {
      wagon.visible = [2, 3, 4, 12].includes(id)
      wagon.position.set(...(id === 2 || id === 12 ? [-19.13, 0, 0.91] : [0, 0, 0]))
      wagon.rotation.y = id === 2 || id === 12 ? -Math.PI / 2 : 0
      damage.hit(wagon.visible)
      get('Smoke').visible = id === 2 || id === 4 || id === 12
    }
    if (road) road.visible = id === 11
    floor.visible = [3, 4, 8, 9].includes(id)
    floor.position.x = id === 8 ? 600 : 0
    for (const [name, show] of [
      ['Pedals', [5, 6, 7]],
      ['Foot', [6, 7, 8]],
      ['Kadomatsu', [9, 11]],
      ['Shimekazari', [10, 11]],
    ])
      get(name).visible = show.includes(id)
    if (id === 6 || id === 7) press(props, 'Accelerator', id - 6)
    if (id === 8) {
      get('Foot').rotation.x = 0
      get('Foot').position.set(600, 0, 0)
    }
    for (const [name, q] of [
      ['Kadomatsu', [-4.94, 0.115, 0.03]],
      ['Shimekazari', [-5.36, 1.283, -1.39]],
    ]) {
      const o = get(name)
      o.rotation.y = id === 11 ? Math.PI / 2 : 0
      o.position.fromArray(id === 11 ? q : [0, 0, 0])
    }
    scene.background = new T.Color(id === 10 ? 0x365165 : 0xd7e8f3)
    sun.target.position.fromArray(t)
    sun.position
      .copy(sun.target.position)
      .add(new T.Vector3(...(id < 3 || id === 12 ? [9, 17, 11] : [-10, 13, 13])))
    const r = camera.position.distanceTo(sun.target.position) * 0.83
    sun.shadow.normalBias = 0.00061 * r
    Object.assign(sun.shadow.camera, { left: -r, right: r, bottom: -r, top: r, near: 0.1, far: 56 })
    sun.shadow.camera.updateProjectionMatrix()
    renderer.render(scene, camera)
    out['view' + id] = renderer.domElement.toDataURL('image/jpeg', 0.96)
  }
  if (damage) {
    damage.hit(true)
    if (!get('Dent').visible || !get('Smoke').visible) throw Error('Dent toggle')
    damage.hit(false)
  }
  if (cut) {
    cut.hit(false)
    if (!get('FenceOK').visible || get('FenceBroken').visible) throw Error('Fence toggle')
  }
  damage?.remove()
  cut?.remove()
  renderer.dispose()
  return out
}
