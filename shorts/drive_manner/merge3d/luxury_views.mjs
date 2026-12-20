import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { daylight, finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from './lights.mjs'
import { bumpers } from './impact.mjs'
import { inspectBumpers } from './checks.mjs'
import { lateral, contactSpan } from './motion.mjs'

export async function showroom(quick) {
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const scene = new T.Scene()
  const light = await daylight(scene, renderer, quick ? 1024 : 2560)
  scene.background = new T.Color(0xd6e2ec)
  scene.fog = new T.FogExp2(0xd6e2ec, 0.049)
  const plane = new T.Mesh(
    new T.PlaneGeometry(200, 200),
    new T.MeshStandardMaterial({ color: 0x969fad, roughness: 0.83 }),
  )
  plane.rotation.x = -Math.PI / 2
  plane.receiveShadow = true
  scene.add(plane)
  const loader = new GLTFLoader()
  const car = async (path) => {
    const root = finish((await loader.loadAsync(path)).scene)
    const rig = controls(root)
    contact(root, 0, 0, 3.22, 6.89)
    for (const [x, , z] of Object.values(rig.car.userData.wheels.centers))
      contact(root, x, z, 0.68, 0.9, 0.008, 0.95)
    scene.add(root)
    return root
  }
  const sedan = await car('/merge3d/out/luxury_sedan.glb')
  const drive = controls(sedan)
  const lights = lamps(sedan, 'sedan')
  async function shot(name, from, at, span, w = 1600, h = 1000, perspective = false) {
    plane.visible = !(from[1] < 1.18 && !perspective)
    const aspect = w / h
    const camera = perspective
      ? new T.PerspectiveCamera(span, aspect, 0.03, 200)
      : new T.OrthographicCamera((-span * aspect) / 2, (span * aspect) / 2, span / 2, -span / 2, 0.015, 200)
    camera.position.fromArray(from)
    if (from[1] > 7) camera.up.set(0, 0, 1)
    camera.lookAt(...at)
    renderer.setSize(w / (quick ? 2 : 1), h / (quick ? 2 : 1))
    light.focus(at, perspective ? 4 : Math.min(6, span * 0.87))
    renderer.render(scene, camera)
    await window.saveFrame(name, renderer.domElement.toDataURL('image/jpeg', 0.971))
  }
  return { car, sedan, drive, lights, shot, scene, renderer }
}

export async function proof(only, quick) {
  if (only.includes('stage')) return stageProof(quick, only.includes('verify'))
  const { car, sedan, lights, shot, drive } = await showroom(quick)
  const van = await car('/cars3d/out/van.glb')
  const damage = bumpers(van, sedan)
  const take = (name, ...args) => (!only.length || only.includes(name) ? shot(name, ...args) : null)
  van.visible = false
  await take('front', [-4.52, 2.08, 5.8], [0, 0.723, 0.32], 24, 1700, 1040, true)
  await take('side', [-8, 1.02, 0.1], [0, 0.8, 0.1], 2.29, 1920, 748)
  await take('rear', [0, 1.077, -6], [0, 0.794, 0], 1.884, 1440, 1120)
  await take('top', [0, 10, 0.1], [0, 0, 0.1], 5.84, 1000, 1820)
  await take('back', [4, 2.37, -5.83], [0, 0.72, -0.13], 25, 1700, 1060, true)
  drive.door(1.08)
  await take('door', [-4, 2, -1], [-0.3, 0.655, 0.06], 39, 1500, 960, true)
  drive.door(0)
  lights.set({ brake: true })
  await take('brake', [0, 1.27, -5], [0, 0.76, 0], 1.952, 1440, 970)
  const on = lights.set({ brake: true, signal: 'both', phase: 0.1 })
  await take('hazard', [0, 1.27, -5], [0, 0.76, 0], 1.952, 1440, 970)
  await take('signal', [-2, 1.48, 5.5], [0, 0.732, 0.26], 1.96, 1600, 940)
  const off = lights.set({ brake: true, signal: 'both', phase: 0.51 })
  if (!on.left || !on.right || !on.brake || off.left || off.right || !off.brake) throw Error('Lamp timing')
  lights.set()
  for (const value of [0, 0.5, 1]) {
    damage.set(value)
    await take('scuff' + value * 100, [-0.79, 0.563, -4.07], [-0.355, 0.409, -2.462], 0.341, 1320, 736)
  }
  van.visible = true
  van.position.x = 1.39
  sedan.position.x = -1.39
  await take('pair', [0, 10, 0.08], [0, 0, 0.08], 5.936, 1720, 1860)
  sedan.position.set(0, 0, 0)
  van.position.set(-lateral, 0, -contactSpan + 0.019)
  await take('touch', [-6.8, 1.04, -2.466], [0, 0.64, -2.48], 2.065, 1720, 906)
  if (only.length && !only.includes('verify')) return
  const contactTest = inspectBumpers({ van, sedan, damage })
  return {
    lampCircuits: Object.fromEntries(Object.entries(lights.bank).map(([k, v]) => [k, v.length])),
    on,
    off,
    contactTest,
  }
}

async function stageProof(quick, verifyOnly) {
  const { createSet } = await import('./stage.mjs')
  const { pathChecks } = await import('./checks.mjs')
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const scene = new T.Scene()
  const light = await daylight(scene, renderer, quick ? 1280 : 2560)
  const set = await createSet({ luxury: true })
  scene.add(set.root)
  async function frame(name, t, eye, at, fov, radius, w = 1664, h = 936) {
    const lamps = set.pose(t)
    if (verifyOnly) return lamps
    const cam = new T.PerspectiveCamera(fov, w / h, 0.058, 1200)
    cam.position.fromArray(eye)
    cam.lookAt(...at)
    renderer.setSize(w / (quick ? 2 : 1), h / (quick ? 2 : 1))
    light.focus(at, radius)
    renderer.render(scene, cam)
    await window.saveFrame(name, renderer.domElement.toDataURL('image/jpeg', 0.964))
    return lamps
  }
  await frame('road', 3.08, [10.71, 6.43, -0.14], [1.78, 0.52, 1.09], 39, 15)
  const impact = await frame('impact', 6.045, [5.98, 1.43, 2.917], [1.748, 0.628, 2.546], 28, 6.5)
  const parked = await frame('parked', 24.36, [5.98, 6.65, 39.82], [5.044, 0.567, 49.62], 44, 16)
  await frame('verge', 25.49, [9.87, 1.539, 43.27], [8.051, 1.326, 42.866], 44, 5)
  await frame('question', 27.14, [7.866, 1.664, 42.565], [7.838, 1.718, 43.373], 41, 3, 1196, 1380)
  if (
    !set.kowamote.outside.visible ||
    !impact.sedan.brake ||
    set.sample(15.1).kei.signal !== 'off' ||
    !parked.sedan.brake
  )
    throw Error('DM-004 stage options')
  set.pose(0)
  if (!set.kowamote.seat.visible || set.kowamote.outside.visible) throw Error('Driver reset')
  return { traffic: pathChecks(set), driver: true, verge: true, noThanks: true }
}
