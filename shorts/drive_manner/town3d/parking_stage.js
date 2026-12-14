import * as T from 'three'
import { GLTFLoader } from '/examples/jsm/loaders/GLTFLoader.js'
import { parking } from './parking.js'

// Baked vehicle shading stops at the tyre surface. Add a diffuse contact pass
// on the asphalt, leaving the geometry of the rising leaves fully exposed.
function contact(car) {
  const {
    size_m: [w, , l],
    wheels,
  } = car.getObjectByName('Car').userData
  const shape = document.createElement('canvas')
  shape.width = 600
  shape.height = 1040
  const g = shape.getContext('2d')
  const px = 156
  g.translate(300, 520)
  g.scale(px, px)
  function spot(x, z, a, b, blur, alpha) {
    g.filter = 'blur(' + blur + 'px)'
    g.fillStyle = 'rgba(2,3,5,' + alpha + ')'
    g.beginPath()
    g.roundRect(x - a / 2, z - b / 2, a, b, Math.min(a / 2, b / 2, 0.33))
    g.fill()
  }
  spot(0, 0, w, l, 37, 0.56)
  spot(0, 0, w * 0.94, l * 0.94, 15, 0.6)
  for (const [x, , z] of Object.values(wheels.centers)) {
    spot(x, z, 0.29, 0.47, 9, 0.67)
    spot(x, z, wheels.radius * 0.63, 0.185, 3, 0.93)
  }
  const shadow = new T.Mesh(
    new T.PlaneGeometry(shape.width / px, shape.height / px),
    new T.MeshBasicMaterial({
      map: new T.CanvasTexture(shape),
      transparent: true,
      depthWrite: false,
    })
  )
  shadow.position.y = 0.001
  shadow.rotation.x = -Math.PI / 2
  shadow.renderOrder = -1
  car.add(shadow)
}

export function lotStage(layout, root, world) {
  const controls = parking(root, layout, '/')
  const cars = new Map()
  const loader = new GLTFLoader()
  async function place(file, mark) {
    if (!mark) return
    if (!cars.has(file)) {
      const { scene: car } = await loader.loadAsync('/' + file)
      car.traverse((o) => {
        if (!o.isMesh) return
        o.castShadow = !o.material.transparent
        o.receiveShadow = true
        if (o.material.transparent) o.material.depthWrite = false
      })
      contact(car)
      world.add(car)
      cars.set(file, car)
    }
    const car = cars.get(file)
    const { position, yaw } = layout.blocking[mark]
    car.position.fromArray(position)
    car.rotation.y = T.MathUtils.degToRad(yaw)
    car.visible = true
    const turn = mark === 'turning' ? -20 : 0
    for (const which of ['FR', 'FL'])
      car.getObjectByName('Steer_' + which).rotation.y =
        T.MathUtils.degToRad(turn)
  }
  // Exercise the actual loaded pivots before taking a single shot.
  for (const { id, lock } of layout.bays) {
    const leaf = root.getObjectByName(lock.flap)
    for (const amount of [0, 0.5, 1, 0]) {
      controls.lift(id, amount)
      const pos = leaf.getWorldPosition(new T.Vector3())
      if (pos.distanceTo(new T.Vector3(...lock.pivot)) > 1e-6)
        throw Error('Bad pivot ' + id)
    }
  }
  return async (v) => {
    for (const car of cars.values()) car.visible = false
    for (const { id } of layout.bays)
      controls.lift(id, v.raised?.includes(id) ? 1 : 0)
    if (v.cue !== undefined) controls.cue(v.cue)
    await controls.display(v.screen || 'input')
    await place('van.glb', v.van && 'straddle')
    await place(layout.coinParking.beginner.file, v.kei)
  }
}
