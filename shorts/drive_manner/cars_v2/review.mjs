import * as T from 'three'
import { daylight, finish, loadModel, contact } from '../highway3d/studio.mjs'
import { applyCarLook } from './paint.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'

const views = {
  front: [[-4.9, 2.12, 6.45], [0, 0.83, 0.38], 24],
  side: [[-9.2, 1.24, 0], [0, 0.98, 0], 21],
  rear: [[-5.45, 2.19, -6.6], [0, 0.89, -0.24], 23],
  grille: [[-0.53, 0.89, 4.43], [-0.06, 0.65, 2.4], 31],
  wheel: [[-2.23, 0.6, 1.82], [-0.91, 0.39, 1.54], 35],
}
function comparison(w, h) {
  const cv = document.createElement('canvas')
  cv.width = w * 2 + 4
  cv.height = h
  const ctx = cv.getContext('2d')
  ctx.fillStyle = '#f5f6f7'
  ctx.fillRect(0, 0, cv.width, h)
  return async (key, i, src) => {
    const x = i * (w + 4)
    ctx.drawImage(src, x, 0)
    ctx.fillStyle = '#111a28df'
    ctx.fillRect(x + 15, 15, 60, 34)
    ctx.font = 'bold 20px sans-serif'
    ctx.fillStyle = '#fff'
    ctx.fillText('v' + (i + 1), x + 34, 39)
    if (i) await window.saveFrame(key, cv.toDataURL('image/jpeg', 0.966))
  }
}
export async function studio(shots, w) {
  const h = Math.round(w * 0.59)
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  renderer.setSize(w, h, false)
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(30, w / h, 0.025, 320)
  const light = await daylight(scene, renderer, 1536)
  const ground = new T.Mesh(
    new T.PlaneGeometry(100, 100),
    new T.MeshStandardMaterial({ color: 0x858688, roughness: 0.96 }),
  )
  ground.rotation.x = -Math.PI / 2
  ground.receiveShadow = true
  scene.add(ground)
  const cars = []
  let v1
  function exerciseForBoth(car, i) {
    const result = exercise(car)
    if (!i) v1 = result
    return v1 === result
  }
  for (const path of ['../cars3d/out/van.glb', '../cars_v2/out/van_v2.glb']) {
    const car = finish((await loadModel(path)).scene)
    if (cars.length) await applyCarLook(car)
    const rig = controls(car)
    if (exerciseForBoth(car, cars.length) === false) throw Error('controls or lamps changed')
    contact(car, 0, 0, 3.28, 6.47, 0.007, 0.83)
    for (const [x, , z] of Object.values(rig.car.userData.wheels.centers))
      contact(car, x, z, 0.7, 1.07, 0.008, 0.92)
    scene.add(car)
    cars.push(car)
  }
  if (shots.includes('motion')) return motion(renderer, scene, camera, light, cars, w, h)
  const compare = comparison(w, h)
  for (const key of shots.length ? shots : Object.keys(views)) {
    const [eye, at, fov] = views[key]
    camera.position.fromArray(eye)
    camera.lookAt(...at)
    camera.fov = fov
    camera.updateProjectionMatrix()
    light.focus(at, 4)
    for (let i = 0; i < 2; i++) {
      cars.forEach((o, j) => (o.visible = i === j))
      renderer.render(scene, camera)
      await compare(key, i, renderer.domElement)
    }
    console.log(key)
  }
}

// Render the actual exit set including Kanamori and his belt. Keep the glass
// settings made by hero(). Only the browser's GET for van.glb is redirected.
export async function street(w, previous) {
  const { studio: production } = await import('../fumi3d/views.mjs')
  const h = Math.round(w * 0.82)
  const { set, scene, camera, renderer } = await production({ width: w, height: h, quality: 1536 })
  const s = {
    t: 50.1,
    ct: 1.95,
    id: '27',
    name: 'end',
    u: 0.31,
    since: () => 22,
    sec: 1.9,
    cueU: 0.5,
    mouth: {},
  }
  set.pose(s)
  const car = set.van
  const sun = scene.children.find((o) => o.isDirectionalLight)
  const local = (p) => car.localToWorld(new T.Vector3(...p))
  const frames = {}
  const shots = [
    ['fumi3d', [4.95, 1.58, 7.38], [0, 1.17, 0.56], 32],
    ['driver', [-0.77, 1.71, 2.96], [-0.39, 1.374, 0.32], 17],
  ]
  if (previous) shots.push(...shots.map(([k, ...s]) => [k + '-look', ...s]))
  for (const [key, eye, at, fov] of shots) {
    if (key === 'fumi3d-look') await applyCarLook(car)
    camera.position.copy(local(eye))
    camera.lookAt(local(at))
    camera.fov = fov
    camera.updateProjectionMatrix()
    sun.target.position.copy(local(at))
    sun.position.copy(sun.target.position).addScaledVector(new T.Vector3(0.71, 1.107, -0.71), 50)
    const cam = sun.shadow.camera
    Object.assign(cam, { left: -10, right: 10, bottom: -10, top: 10 })
    cam.updateProjectionMatrix()
    renderer.render(scene, camera)
    if (previous) {
      const img = new Image()
      img.src = previous[key.replace('-look', '')]
      await img.decode()
      const pair = comparison(w, h)
      await pair(key, 0, img)
      await pair(key, 1, renderer.domElement)
    } else frames[key] = renderer.domElement.toDataURL('image/png')
    console.log('fumi3d', key, !!previous)
  }
  return frames
}

async function motion(renderer, scene, camera, light, cars, w, h) {
  // One completed WebGL frame per measurement, no image compression in the timer.
  const gl = renderer.getContext(),
    pixel = new Uint8Array(4)
  const data = [[], []],
    means = [],
    change = []
  const samples = document.createElement('canvas')
  samples.width = w
  samples.height = h
  const ctx = samples.getContext('2d', { willReadFrequently: true })
  const strip = document.createElement('canvas')
  strip.width = w * 2
  strip.height = h * 2
  const grid = strip.getContext('2d')
  light.focus([0, 0.85, 0], 4)
  let prev
  for (let frame = -1; frame < 10; frame++) {
    const a = frame * 0.009
    camera.position.set(-6.6 * Math.cos(a) + 4.5 * Math.sin(a), 1.76, 4.5 * Math.cos(a) + 6.6 * Math.sin(a))
    camera.lookAt(0, 0.91, 0.12)
    camera.fov = 24
    camera.updateProjectionMatrix()
    for (const i of frame % 2 ? [0, 1] : [1, 0]) {
      cars.forEach((o, j) => (o.visible = i === j))
      const start = performance.now()
      renderer.render(scene, camera)
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel)
      const elapsed = performance.now() - start
      if (frame < 0) continue
      data[i].push(elapsed)
      if (!i) continue
      ctx.drawImage(renderer.domElement, 0, 0)
      if (frame % 3 === 0) grid.drawImage(samples, ((frame / 3) % 2) * w, Math.floor(frame / 6) * h)
      // Central door paint only. Stay below the window rail and above the sill.
      const rgb = ctx.getImageData(0.395 * w, 0.515 * h, 0.1 * w, 0.101 * h).data
      const level = Array.from(
        { length: rgb.length / 4 },
        (_, i) => (rgb[4 * i] + 2 * rgb[4 * i + 1] + rgb[4 * i + 2]) / 4,
      )
      const avg = (a) => a.reduce((sum, v) => sum + v, 0) / a.length
      means.push(+avg(level).toFixed(3))
      if (prev) change.push(+avg(level.map((v, j) => Math.abs(v - prev[j]))).toFixed(3))
      prev = level
    }
    console.log('frame', frame, ...data.map((a) => a.at(-1)))
  }
  await window.saveFrame('motion', strip.toDataURL('image/jpeg', 0.95))
  const median = data.map((a) => a.slice().sort((x, y) => x - y)).map((a) => (a[4] + a[5]) / 2)
  const ext = gl.getExtension('WEBGL_debug_renderer_info')
  const report = {
    w,
    h,
    device: ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),
    milliseconds: data,
    median,
    ratio: median[1] / median[0],
    doorMean: means,
    doorMeanAbsoluteDelta: change,
  }
  console.log(JSON.stringify(report))
  await window.measurement(report)
}

function exercise(car) {
  const c = controls(car),
    l = lamps(car, 'van')
  c.door((62 * Math.PI) / 180)
  c.turn(-0.23, -0.21)
  c.travel(1.95)
  c.steeringWheel(0.91)
  car.updateMatrixWorld(true)
  const state = []
  car.traverse((o) => {
    if (o.name && o.name !== 'Tyre contact') state.push([o.name, ...o.matrixWorld.elements])
  })
  for (const signal of ['right', 'left', 'both', 'off']) {
    const on = l.set({ signal, brake: signal === 'both', phase: 0 })
    if (
      on.left !== (signal === 'left' || signal === 'both') ||
      on.right !== (signal === 'right' || signal === 'both')
    )
      throw Error('signal')
    car.traverse((o) => {
      if (Array.isArray(o.material))
        state.push(o.material.map((m) => [m.name, m.color.getHex(), m.emissiveIntensity]))
    })
  }
  c.door(0)
  c.turn(0)
  c.travel(0)
  c.steeringWheel(0)
  return JSON.stringify([state, Object.values(l.bank).map((a) => a.length)])
}
