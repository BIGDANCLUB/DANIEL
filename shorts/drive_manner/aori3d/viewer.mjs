import * as T from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { daylight } from '../highway3d/studio.mjs'
import { cabinMirrors } from '../merge3d/mirrors.mjs'
import { createSet } from './stage.mjs'
import { cameraFor, renderShot } from './views.mjs'
import { edit, atFrame, count, fps } from './edit.mjs'

const $ = (id) => document.getElementById(id)
const V = (a) => new T.Vector3(...a)
export async function start() {
  const renderer = new T.WebGLRenderer({ antialias: true })
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(34, 16 / 9, 0.046, 395)
  const [light, set] = await Promise.all([daylight(scene, renderer, 1536), createSet()])
  const mirror = cabinMirrors({ kei: set.kei.root })
  const fill = new T.PointLight(0xffedda, 0, 2.414)
  scene.add(set.root, fill)
  renderer.toneMappingExposure = 1.095
  scene.fog = new T.FogExp2(0xd5e8f4, 0.0059)
  const sky = scene.background,
    aerial = scene.fog
  const paper = new T.Color(0xe3edf1),
    haze = new T.FogExp2(0xe3edf1, 0.039)
  const floor = new T.Mesh(
    new T.PlaneGeometry(600, 600),
    new T.MeshStandardMaterial({ color: 0xbec7ca, roughness: 0.76 }),
  )
  floor.rotation.x = -Math.PI / 2
  floor.receiveShadow = true
  scene.add(floor)
  const studio = { scene, renderer, camera, set, light, bounce: fill, mirror }
  const seek = $('seek'),
    angle = $('angle'),
    test = $('test'),
    play = $('play')
  const viewer = $('viewport')
  const orbit = new OrbitControls(camera, renderer.domElement)
  orbit.enabled = false
  orbit.enablePan = false
  orbit.maxPolarAngle = Math.PI * 0.51
  orbit.minDistance = 2.65
  orbit.maxDistance = 27
  const resize = () => {
    const w = Math.min(1600, Math.round(viewer.clientWidth * Math.min(1.5, devicePixelRatio)))
    renderer.setSize(w, Math.round((w * 9) / 16), false)
    dirty = true
  }
  const cutIndex = (key) => edit.find((c) => c.name === key)
  function jump(key, frac = 0.55) {
    const c = cutIndex(key)
    seek.value = c.frame + Math.floor(c.frames * frac)
    dirty = true
  }
  let dirty = true,
    playing = false,
    startAt,
    turn = false,
    lastFlash = false
  let offset = [2.7, 1.34, -5.79]
  function stop() {
    playing = false
    play.textContent = '再生'
  }
  function free(vec) {
    offset = vec
    turn = true
    dirty = true
    angle.value = 'free'
  }
  function isolate() {
    stop()
    $('equipment').disabled = !test.checked
    play.disabled = test.checked
    seek.disabled = test.checked
    for (const o of angle.options) o.disabled = test.checked && !['free', 'inside', 'feet'].includes(o.value)
    if (test.checked) free([2.7, 1.34, -5.79])
    else {
      angle.value = 'cut'
      dirty = true
    }
  }
  function draw(time) {
    const { name, t, u } = atFrame(+seek.value)
    const solo = test.checked
    const { state: s } = set.pose(solo ? 11.54 : t)
    scene.background = solo ? paper : sky
    scene.fog = solo ? haze : aerial
    floor.visible = solo
    const rig = set.wagon.rig
    for (const g of [set.kei.root, set.driver.group, set.traffic.group, set.road]) g.visible = !solo
    rig.passengerDoor(solo ? (+$('passenger').value * Math.PI) / 180 : 0)
    if (solo) {
      rig.door((+$('door').value * Math.PI) / 180)
      rig.window(+$('glass').value / 100)
      rig.lights({
        seconds: time / 1000,
        headlights: $('head').checked,
        brake: $('brake').checked,
        signal: $('signal').value,
      })
      set.root.updateMatrixWorld(true)
    }
    const mode = angle.value === 'cut' ? name : angle.value
    orbit.enabled = mode === 'free'
    const target = set.wagon.root.position.clone()
    target.y = 0.955
    if (orbit.enabled) {
      const dist = turn ? V(offset) : camera.position.clone().sub(orbit.target)
      turn = false
      orbit.target.copy(target)
      camera.up.set(0, 1, 0)
      camera.position.copy(target).add(dist)
      Object.assign(camera, { near: 0.046, fov: 34 })
      camera.lookAt(target)
      orbit.update()
      camera.updateProjectionMatrix()
      set.minase.group.visible = true
      set.man.group.visible = true
      fill.intensity = 0
      light.focus(target.toArray(), solo ? 5.7 : 17)
      light.sun.position.copy(target).addScaledVector(V([-0.44, 1.274, -0.712]), 49)
      renderer.render(scene, camera)
    } else {
      let view
      if (mode === 'above') {
        const z = (s.wagon.z + s.kei.z) * 0.5
        view = { eye: [-1, 18.9, z], at: [-1, 0, z], fov: 49, above: true }
      } else view = cameraFor(set, s, mode, u)
      renderShot(studio, s, view, solo)
    }
    $('readout').value = solo
      ? '単体'
      : (+seek.value / fps).toFixed(1) + ' / ' + (count / fps).toFixed(1) + ' 秒'
    dirty = false
  }
  seek.max = count - 1
  jump('front', 0.84)
  for (const button of document.querySelectorAll('[data-cut]')) {
    button.onclick = () => {
      stop()
      if (test.checked) {
        test.checked = false
        isolate()
      }
      jump(button.dataset.cut)
      angle.value = 'cut'
    }
  }
  play.onclick = () => {
    if (playing) return stop()
    if (+seek.value >= count - 1) seek.value = 0
    startAt = performance.now() - (+seek.value * 1000) / fps
    play.textContent = '一時停止'
    playing = true
  }
  seek.oninput = () => {
    stop()
    dirty = true
  }
  test.onchange = isolate
  angle.onchange = () => {
    turn = angle.value === 'free'
    dirty = true
  }
  $('nose').onclick = () => free([0, 0.45, 5.82])
  $('side').onclick = () => free([-5.746, 0.491, 0.15])
  $('back').onclick = () => free([0, 0.41, -5.73])
  $('equipment').oninput = () => {
    dirty = true
  }
  orbit.addEventListener('change', () => {
    dirty = true
  })
  function tick(time) {
    if (playing) {
      const f = Math.min(count - 1, Math.floor(((time - startAt) * fps) / 1000))
      if (+seek.value !== f) {
        seek.value = f
        dirty = true
      }
      if (f === count - 1) stop()
    }
    const phase = time % 680 < 350
    if (test.checked && $('signal').value !== 'off' && lastFlash !== phase) dirty = true
    lastFlash = phase
    if (dirty) draw(time)
    requestAnimationFrame(tick)
  }
  resize()
  draw(0)
  viewer.replaceChildren(renderer.domElement)
  new ResizeObserver(resize).observe(viewer)
  play.disabled = false
  requestAnimationFrame(tick)
}
