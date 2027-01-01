import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, daylight, contact } from '../highway3d/studio.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
// Call with both doors closed. Snow starts in the van's local frame.
export function mountSnow(van, snow) {
  van.add(snow)
  for (const key of ['RoofLeft', 'SnowWiper', 'HeadSnow']) snow.getObjectByName(key).visible = false
  const doors = ['R', 'L'].map((side) => {
    const piece = snow.getObjectByName('DoorSnow' + side)
    van.getObjectByName('Door_' + side).attach(piece)
    return piece
  })
  return (visible) => {
    snow.visible = visible
    for (const piece of doors) piece.visible = visible
  }
}
export function slide(snow, fraction) {
  const roof = snow.getObjectByName('RoofSnow')
  roof.morphTargetInfluences[roof.morphTargetDictionary.thin] = 0
  const t = T.MathUtils.clamp(fraction, 0, 1) * 6
  for (const [i, key] of [
    'creepContact',
    'creep',
    'foldContact',
    'fold',
    'slideContact',
    'slide',
  ].entries())
    roof.morphTargetInfluences[roof.morphTargetDictionary[key]] = Math.max(0, 1 - Math.abs(t - i - 1))
}
export function lights(town, main, side = 'Red') {
  for (const road of ['Main', 'Opposite', 'East', 'West'])
    for (const color of ['Green', 'Yellow', 'Red']) {
      const lens = town.getObjectByName(road + color)
      lens.material.emissiveIntensity =
        color === (['Main', 'Opposite'].includes(road) ? main : side) ? 5 : 0
    }
}
export async function review(selection) {
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(1080, 720, false)
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(40, 1.5, 0.025, 390)
  const light = await daylight(scene, renderer, 2048)
  scene.fog = new T.FogExp2(0xd9e9f7, 0.015)
  const load = async (path) => finish((await new GLTFLoader().loadAsync('/' + path + '.glb')).scene)
  const set = (key) => load('snow3d/out/' + key)
  const van = await load('cars_v2/out/van_v2')
  const compact = await load('exit3d/out/mob2_compact')
  await applyCarLook(van, { glass: { Windshield: 0.215, Glass: 0.26 } })
  await applyCarLook(compact)
  const snow = await set('vansnow'),
    small = await set('compactsnow'),
    props = await set('props')
  contact(van, 0, 0, 2.98, 6.122, 0.004, 0.91)
  contact(compact, 0, 0, 2.72, 5.05, 0.004, 0.91)
  const showSnow = mountSnow(van, snow)
  compact.add(small)
  scene.add(van, compact, props)
  const n = (k) => snow.getObjectByName(k)

  const town = selection.includes('test') ? null : await set('town')
  if (town) {
    scene.add(town)
    for (const color of ['Green', 'Yellow', 'Red']) {
      lights(town, color)
      if (town.getObjectByName('Main' + color).material.emissiveIntensity !== 5)
        throw Error('Signal ' + color)
    }
    lights(town, 'Red', 'Green')
  }
  let man = null
  if (selection.includes('head')) {
    man = await load('cpp_avatar/kanamori/out/kanamori_v2')
    const cap = n('HeadSnow').clone()
    cap.visible = true
    man.getObjectByName('neck').add(cap)
    man.position.set(-86.18, 0, -10.42)
    scene.add(man)
  }
  const shots = {
    head: [[-86.56, 1.804, -9.27], [-86.18, 1.591, -10.42], 39, 2],
    inside: [[9.95, 1.472, -1.212], [11.25, 1.586, -1.3], 39, 3.8],
    lot: [[-91.68, 3.3, -6.07], [-86.46, 1.22, -13.58], 34, 11],
    hole: [[-88.93, 2.37, -9.64], [-87.77, 1.63, -12.18], 34, 4],
    road: [[-51, 2.46, 1.43], [-58.45, 1.45, -1.91], 40, 25],
    stop: [[3.61, 4.68, 0.97], [11.3, 2.03, -1.67], 48, 23],
    slide: [[13.87, 2.94, -4.5], [11.16, 1.48, -1.74], 35, 6],
    tree: [[4.74, 2.73, -1.47], [-2.81, 2.29, -5.65], 43, 13],
    fold: [[-91.63, 2.18, -12.24], [-87.7, 1.58, -13.3], 37, 6],
    compact: [[-81, 2.2, -10.85], [-84.4, 1.25, -13.5], 34, 6],
    kit: [[-87.7, 1.34, -8], [-87.7, 0.59, -10.65], 37, 5],
  }
  const selected = selection.filter((s) => s in shots)
  for (const key of selected.length ? selected : ['lot', 'hole', 'road', 'stop', 'slide', 'tree']) {
    const [eye, at, fov, radius] = shots[key]
    if (man) man.visible = key === 'head'
    const parked = ['head', 'lot', 'hole', 'fold', 'compact', 'kit'].includes(key),
      fallen = ['slide', 'tree', 'inside'].includes(key)
    van.position.fromArray(
      parked
        ? [-87.7, 0, -13.6]
        : key === 'road'
          ? [-58.5, 0, -1.65]
          : key === 'tree'
            ? [-2.6, 0, -5.43]
            : [9.63, 0, -1.65],
    )
    van.rotation.y = parked ? 0 : Math.PI / 2
    compact.position.set(-84.4, 0, -13.6)
    showSnow(key !== 'tree')
    if (town) lights(town, key === 'tree' ? 'Green' : 'Red', key === 'tree' ? 'Red' : 'Green')
    props.position.fromArray(key === 'tree' ? [0.84, 0, -5.34] : [-87.7, 0, -10.65])
    props.visible = key === 'kit' || key === 'tree'
    props.getObjectByName('Brush').visible = key === 'kit'
    props.getObjectByName('Brush').position.set(-0.79, 0.189, 0.15)
    for (let i = 0; i < 3; i++)
      props.getObjectByName('Clump' + 'ABC'[i]).position.set(0.02 + 0.37 * i, 0.1, 0.57)
    n('GlassFrost').visible = !fallen
    n('RoofLeft').visible = fallen
    n('SnowWiper').visible = key === 'slide'
    slide(snow, fallen ? 1 : key === 'fold' ? 0.747 : 0)
    n('RoofSnow').material.emissiveIntensity = key === 'inside' ? 1.33 : 0
    camera.position.fromArray(eye)
    camera.lookAt(...at)
    camera.fov = fov
    camera.updateProjectionMatrix()
    light.focus(at, radius)
    light.sun.position.fromArray(at).addScaledVector(new T.Vector3(-0.76, 1.09, 0.49), 50)
    renderer.render(scene, camera)
    await window.save(key, renderer.domElement.toDataURL('image/jpeg', 0.955))
    console.log(key)
  }
  renderer.dispose()
}
