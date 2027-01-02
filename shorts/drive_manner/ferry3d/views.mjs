import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, daylight, contact } from '../highway3d/studio.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { createSea } from './sea.mjs'
import { setupPort, morph, boardVan, disembark, embark, run, pitch, rise } from './stage.mjs'

export const shots = {
  first: [[4.35, 1.36, -35.9], [4.27, 4.9, -19.5], 60, 24],
  box: [[4.1, 15, -23.38], [3.2, 0.7, -21.5], 49, 18],
  ramp: [[-6.04, 3.48, -6.66], [0.32, 2.67, 4.1], 56, 20],
  deck: [[2.31, 2.49, 1.83], [0.02, 1.98, 12], 54, 24],
  ship: [[-81, 28, -31], [0, 8, 41], 68, 65],
  wake: [[0.61, 12.78, 5.17], [-0.62, 10.97, 0.16], 53, 14],
  lunch: [[300.36, 1.39, -1.49], [300, 1.17, 0.23], 61, 6],
  bowl: [[300.105, 1.134, 0.481], [300, 0.85, 0.144], 44, 1],
  office: [[-3.02, 1.68, -59.91], [-4.76, 1.44, -50.38], 55, 14],
  island: [[112, 93, -213], [0, 16, 0], 55, 96],
  ticket: [[4.35, 1.36, -35.9], [4.27, 4.9, -19.5], 60, 24],
  goat: [[-1.21, 0.81, -54.9], [-2.33, 0.61, -52.21], 39, 4],
  stair: [[0.73, 11.51, 9.17], [1.69, 11.9, 10.77], 33, 5],
  closed: [[-2.46, 2.23, 7.68], [0, 2.28, 0], 54, 13],
  window: [[298.93, 1.54, -1.66], [300.14, 1.44, 1.2], 49, 6],
  gull: [[0.9, 13.5, -0.6], [0, 13.12, -3], 54, 4],
  arrive: [[5.46, 3.13, -84.65], [0, 2.09, -93.43], 55, 24],
  last: [[-7.36, 2.24, -13.49], [-2.36, 1.88, -5.4], 68, 15],
  terminal: [[1.81, 3.21, -31.18], [-15.27, 2.77, -26], 59, 21],
  slip: [[0.021, 11.05, 1.64], [0, 11, 1.27], 36, 2],
}
export async function review(sel) {
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(45, 1080 / 1462, 0.046, 630)
  const light = await daylight(scene, renderer, 2048)
  const fill = new T.PointLight(0xffe2bb, 2, 7)
  scene.add(fill)
  const load = async (p) => finish((await new GLTFLoader().loadAsync('/' + p + '.glb')).scene)
  const stage = async (p) => load('ferry3d/out/' + p)
  const sea = createSea()
  scene.add(sea)
  const port = await stage('port'),
    ship = await stage('ship'),
    island = await stage('island'),
    props = await stage('props')
  const man = await load('cpp_avatar/kanamori/out/kanamori_v2')
  for (const [side, s] of [
    ['left', 1],
    ['right', -1],
  ]) {
    man.getObjectByName(side + 'UpperArm').rotation.set(-0.06, 0, -s * 1.24)
    man.getObjectByName(side + 'LowerArm').rotation.set(0, -s * 0.13, -s * 0.14)
    man.getObjectByName(side + 'Hand').rotation.set(0, s * 0.033, -s * 0.08)
  }
  const bounds = new T.Box3().setFromObject(man, true)
  man.scale.setScalar(1.8 / (bounds.max.y - bounds.min.y))
  const van = await load('cars_v2/out/van_v2')
  console.log('measured', JSON.stringify(new T.Box3().setFromObject(van, true)))
  await applyCarLook(van, { color: 0x080b13, contact: 0 })
  contact(van, 0, 0, 3.25, 6.15, 0.01, 0.89)
  const truck = await load('yard3d/out/truck_far')
  await applyCarLook(truck, { color: 0x168592 })
  contact(truck, 0, 0, 4.1, 14, 0.01, 0.79)
  const kei = await load('cars_v2/out/kei_mint_v2')
  await applyCarLook(kei)
  contact(kei, 0, 0, 2.85, 4.4, 0.005, 0.85)
  function prop(name) {
    const o = props.getObjectByName(name)
    scene.add(o)
    return o
  }
  const goat = prop('Goat'),
    gull = prop('Gull'),
    chock = prop('Chock'),
    slip = prop('Slip')
  const group = new T.Group()
  scene.add(port, ship, island, man, van, group)
  const access = ship.getObjectByName('Ramp')
  const diner = port.getObjectByName('Diner')
  const wall = port.getObjectByName('Terminal')
  if (!sel.length) sel = Object.keys(shots).slice(0, 10)
  renderer.setSize(756, 1023, false)
  for (const key of sel) {
    const [p, aim, fov, radius] = shots[key]
    const sunset = ['office', 'island', 'goat', 'arrive'].includes(key),
      inside = ['deck', 'closed'].includes(key)
    const food = ['lunch', 'bowl', 'window'].includes(key)
    const sailing = ['wake', 'gull', 'stair', 'ship', 'slip'].includes(key)
    const seaLevel = inside || sailing ? 0 : rise
    port.visible = !sunset && !inside && (!sailing || key === 'wake')
    ship.visible = !sunset && !food
    ship.position.set(0, seaLevel, seaLevel ? run : 0)
    access.rotation.x = sailing || key === 'closed' ? Math.PI / 2 : pitch
    ship.rotation.y = key === 'arrive' ? Math.PI : 0
    if (key === 'arrive') {
      ship.visible = true
      ship.position.z = -90 - run
    }
    port.position.z = key === 'wake' ? -76 : 0
    setupPort(port, {
      payAboard: key !== 'first',
      capacity: key === 'wake' ? 'full' : key === 'last' ? 'one' : 'none',
      moored: !sailing,
    })
    wall.visible = !food
    port.getObjectByName('TerminalEnd').visible = !food
    diner.visible = food
    diner.position.set(300, 0, 0)
    diner.rotation.y = 0
    let eye = new T.Vector3(...p),
      target = new T.Vector3(...aim)
    fill.visible = food || inside || sunset
    fill.intensity = food ? 3.65 : inside ? 24 : 12
    if (food) {
      diner.position.set(-19, 0.15, -26)
      diner.rotation.y = 0.61
      ship.visible = true
      for (const v of [eye, target]) {
        v.x -= 300
        diner.localToWorld(v)
      }
      fill.position.copy(diner.localToWorld(new T.Vector3(0.37, 2.056, -0.26)))
    } else if (inside) fill.position.set(0, 4.2, 8)
    else fill.position.set(-4, 3, -53.29)
    island.visible = sunset
    sea.visible = !inside
    sea.position.y = seaLevel ? 0 : -0.42
    sea.sunset(sunset)
    sea.uniforms.shore.value.set(0, key === 'wake' ? -76 : sailing ? -100 : 0, sunset ? 62 : 0)
    sea.uniforms.sun.value.fromArray(sunset ? [-0.49, 0.112, 0.88] : [-0.81, 1.2, -0.68]).normalize()
    sea.update(1.79, 0, 0, key === 'wake' ? 76 : 0)
    goat.visible = sunset
    goat.position.set(-2.33, 0.076, -52.21)
    goat.rotation.y = key === 'goat' ? 2.51 : -1.69
    morph(goat, 'graze', key === 'goat' ? 0 : 1)
    gull.visible = key === 'gull' || key === 'wake'
    gull.position.set(key === 'wake' ? -4 : 0, 13.12, key === 'wake' ? -10 : -3)
    morph(gull, 'flap', -0.5)
    slip.visible = key === 'slip'
    slip.position.set(0, 11, 1.27)
    chock.visible = key === 'deck'
    chock.position.set(-0.809, 0.007, 10 + 1.535 + 0.119)
    man.visible = ['first', 'box', 'deck', 'ramp', 'wake', 'office', 'island'].includes(key)
    const [mx, my, mz, myaw] = {
      first: [-2.3, 0, -15.2, 2.85],
      box: [1.55, 0, -21.2, 1.57],
      deck: [2.26, 0, 11.3, 2.83],
      ramp: [-2.85, 0, -0.57, 2.6],
      wake: [0, 9.72, 0.99, 3.12],
      office: [-6, 0, -51.59, 0.13],
      island: [-6, 0, -51.59, 0.13],
    }[key] || [0, 0, 0, 0]
    man.position.set(mx, my - bounds.min.y * man.scale.y, mz)
    man.rotation.y = myaw
    van.visible = !food && !sailing && !['goat', 'closed'].includes(key)
    van.rotation.set(0, 0, 0)
    van.position.set(3.2, 0.006, ['ticket', 'first'].includes(key) ? -24.9 : -21.523)
    if (sunset) van.position.set(1.794, 0.006, -51.023)
    if (key === 'ramp') boardVan(van, 3.32)
    if (key === 'last') embark(van, -7.55)
    if (key === 'arrive') disembark(van, -94.45)
    if (inside) van.position.set(0, 0.008, 10)
    group.clear()
    const add = (m, x, z) => {
      const c = m.clone()
      c.position.set(x, 0.004, z)
      group.add(c)
    }
    if (food) {
      add(kei, -6.4, -14.32)
      add(truck, 6.4, -18.6)
      van.visible = true
      add(kei, 0, -16)
    }
    if (key === 'terminal') van.visible = false
    if (key === 'box') {
      for (const x of [0, 6.4, -3.2, -6.4]) for (const z of [-18.4, -31.4]) add(truck, x, z)
      for (const z of [-15.5, -26.78, -31.48]) add(kei, 3.2, z)
    }
    if (key === 'deck') {
      for (const x of [-3.4, 3.4]) for (const z of [21, 34, 47]) add(truck, x, z)
      add(kei, 0, 16)
      add(truck, 0, 25)
    }
    if (key === 'wake') {
      for (const [x, z] of [
        [-1.62, -82],
        [2.65, -82.86],
      ]) {
        const figure = man.clone()
        figure.position.set(x, -bounds.min.y * man.scale.y, z)
        figure.rotation.y = 0
        group.add(figure)
      }
      add(kei, 1, -83)
      for (const x of [-6.4, -3.2, 0, 6.4]) add(truck, x, -102)
    }
    if (['first', 'ticket'].includes(key)) add(kei, 3.2, -15.5)
    scene.environmentIntensity = inside ? 0.37 : sunset ? 0.78 : food ? 0.74 : 0.85
    light.focus(target.toArray(), radius)
    light.sun.color.set(sunset ? 0xffa464 : 0xfff1d9)
    light.sun.intensity = inside ? 0 : sunset ? 4.25 : 3.47
    scene.fog.color.set(sunset ? 0xffc89b : 0xd7e8f6)
    scene.fog.density = sunset ? 0.00142 : inside ? 0.008 : 0.00394
    const dir = sunset ? [-0.49, 0.34, 0.88] : food ? [0.3, 0.68, 1.2] : [-0.81, 1.2, -0.68]
    light.sun.position
      .copy(light.sun.target.position)
      .addScaledVector(new T.Vector3(...dir), radius > 60 ? 106 : 49)
    if (radius > 60) {
      light.sun.shadow.camera.far = 324
      light.sun.shadow.camera.updateProjectionMatrix()
    }
    camera.position.copy(eye)
    camera.lookAt(target)
    camera.fov = fov
    camera.far = key === 'island' ? 3000 : 630
    camera.near = food ? 0.019 : key === 'island' ? 0.65 : 0.075
    camera.updateProjectionMatrix()
    renderer.render(scene, camera)
    await window.save(key, renderer.domElement.toDataURL('image/jpeg', 0.95))
    console.log(key)
  }
}

export async function benchmark() {
  const r = new T.WebGLRenderer({ antialias: true })
  r.setSize(1080, 1462, false)
  r.toneMapping = T.ACESFilmicToneMapping
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(47, 1080 / 1462, 0.07, 1100)
  camera.position.set(0, 24, -103)
  camera.lookAt(0, 0, 0)
  const sea = createSea({ wake: 125, stern: [0, 42] })
  scene.add(sea)
  const gl = r.getContext(),
    buffer = new Uint8Array(4)
  const ext = gl.getExtension('WEBGL_debug_renderer_info')
  if (ext) console.log(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL))
  const frame = (i) => {
    sea.update(i * 0.016)
    r.render(scene, camera)
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, buffer)
  }
  for (const mode of ['empty', 'day', 'evening']) {
    sea.visible = mode !== 'empty'
    sea.sunset(mode === 'evening')
    frame(0)
    frame(1)
    const a = performance.now()
    for (let i = 0; i < 8; i++) frame(i + 2)
    console.log('1080x1462 ms', mode, (performance.now() - a) / 8)
  }
  sea.dispose()
  r.dispose()
}
