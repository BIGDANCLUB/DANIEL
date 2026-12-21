import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../v4/light.mjs'
import { galmomPlayer } from './player.mjs'
import { wagonRig } from '../../wagon3d/rig.mjs'
import { performances, sheets } from './shots.mjs'
import { props } from './set.mjs'

const $ = (id) => document.getElementById(id)
const shots = {
  Stand: '立ち姿',
  Drive: '運転',
  Window: '窓から乗り出す',
  ExitCar: '降車',
  Point: '指さし',
  FoldArms: '腕組み',
  Rant: 'まくしたてる',
  Phone: 'スマホ',
}
const showError = (error) => {
  $('status').textContent = '表示できませんでした。WebGL 2 対応のブラウザで開いてください。'
  console.error(error)
}
async function load(id) {
  const base64 = $(id)
  const bytes = Uint8Array.from(atob(base64.textContent), (c) => c.charCodeAt(0))
  base64.remove()
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  const loader = new GLTFLoader()
  if (id === 'actor') loader.register((p) => new VRMLoaderPlugin(p))
  return loader.parseAsync(await new Response(stream).arrayBuffer(), '')
}

async function start() {
  const canvas = $('view')
  const renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true })
  const scene = new T.Scene(),
    sun = new T.DirectionalLight(),
    sky = new T.HemisphereLight()
  scene.add(sun, sun.target, sky)
  illuminate(sun, sky, 'day')
  const actor = await load('actor')
  const player = galmomPlayer(actor)
  scene.add(actor.scene)
  const decorate = props(scene)
  let wagon, rig, room, loading
  function prepareCar() {
    if (loading) return
    $('status').textContent = 'ワゴンを読み込んでいます…'
    loading = load('car')
      .then((asset) => {
        wagon = asset.scene
        rig = wagonRig(wagon)
        scene.add(wagon)
        const pmrem = new T.PMREMGenerator(renderer)
        const box = new RoomEnvironment()
        room = pmrem.fromScene(box, 0.035).texture
        pmrem.dispose()
        box.dispose()
        redraw()
      })
      .catch(showError)
  }
  let shot = 'Stand',
    framing = 'scene',
    playing = false,
    initial = true,
    t = 0,
    yaw = 0,
    pitch = 0,
    magnify = 1,
    queued = false,
    last = 0
  const carShot = () => ['Drive', 'Window', 'ExitCar'].includes(shot)
  const length = () => (shot === 'Stand' ? 0 : player.takes[shot].frames / player.fps)
  const updateClock = () => {
    $('time').value = t
    $('clock').textContent = t.toFixed(2) + ' / ' + length().toFixed(2) + ' 秒'
  }
  const choose = (target, key) => {
    for (const o of $(target).children) {
      o.classList.toggle('on', o.dataset.key === key)
      o.setAttribute('aria-pressed', String(o.dataset.key === key))
    }
  }
  function redraw() {
    if (!queued) {
      queued = true
      requestAnimationFrame(paint)
    }
  }
  function paint(now) {
    queued = false
    const dt = last ? Math.min(0.17, (now - last) * 0.001) : 0
    last = now
    if (playing) {
      t = Math.min(t + dt, length())
      if (t >= length()) play(false)
    }
    if ($('auto').checked) yaw = (yaw + dt * 31) % 360
    $('angle').value = Math.round(yaw) + '°'
    $('yaw').value = yaw
    updateClock()
    const vehicle = carShot() && $('vehicle').checked
    if (vehicle && !wagon) {
      prepareCar()
      return
    }
    if (wagon) wagon.visible = vehicle
    scene.environment = vehicle ? room : null
    scene.environmentIntensity = 0.84
    const face = {}
    if ($('mood').value !== 'auto') {
      for (const k in player.vrm.expressionManager.expressionMap) if (k !== 'phone') face[k] = 0
      for (const k of $('mood').value.split(' + ')) if (k !== 'neutral') face[k] = +$('amount').value
    }
    const control = shot === 'Stand' ? player.seek('Point', 0, face) : player.seek(shot, t, face)
    if (vehicle) {
      rig.door(control.door)
      rig.window(control.window)
      rig.steeringWheel(control.wheel)
    }
    decorate(player.vrm, vehicle, shot === 'Drive' && vehicle, rig, true)
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    if (!w || !h) return
    const scale = Math.min(2, Math.max(1.35, window.devicePixelRatio), Math.sqrt(1800000 / (w * h)))
    const W = Math.round(scale * w),
      H = Math.round(scale * h)
    if (canvas.width !== W || canvas.height !== H) renderer.setSize(W, H, false)
    const ratio = w / h,
      rad = T.MathUtils.degToRad
    const view = performances[shot]
    const hero = framing === 'scene' && vehicle
    const head = player.vrm.humanoid.getNormalizedBoneNode('head').getWorldPosition(new T.Vector3())
    const hips = player.vrm.humanoid.getNormalizedBoneNode('hips').getWorldPosition(new T.Vector3())
    let cam, target, offset
    if (hero) {
      target = new T.Vector3().fromArray(view.look)
      offset = new T.Vector3().fromArray(view.eye).sub(target)
      cam = new T.PerspectiveCamera(Math.min(95, view.fov * Math.max(1, 1.15 / ratio)), ratio, 0.007, 45)
    } else {
      const close = framing === 'face'
      const half = (close ? 0.246 : 0.906) * Math.max(1, (close ? 0.69 : 0.567) / ratio)
      target = close ? head.add(new T.Vector3(0, 0.048, 0)) : new T.Vector3(hips.x, 0.809, hips.z)
      offset = new T.Vector3(0, 0, 4.5)
      cam = new T.OrthographicCamera(-half * ratio, half * ratio, half, -half, 0.01, 19)
    }
    const orbit = new T.Spherical().setFromVector3(offset)
    orbit.theta -= rad(yaw)
    orbit.phi = T.MathUtils.clamp(orbit.phi - rad(pitch), 0.14, Math.PI - 0.14)
    cam.position.setFromSpherical(orbit).add(target)
    cam.lookAt(target)
    cam.zoom = magnify
    cam.updateProjectionMatrix()
    renderer.render(scene, cam)
    $('status').textContent = shots[shot]
    canvas.dataset.shot = shot
    canvas.dataset.frame = String(Math.round(t * player.fps))
    if (playing || $('auto').checked) redraw()
  }
  function play(on) {
    playing = on
    if (on && t >= length()) t = 0
    last = 0
    $('play').textContent = on ? '一時停止' : '再生'
    redraw()
  }
  function camera(key) {
    framing = key
    yaw = pitch = 0
    magnify = 1
    choose('zoom', key)
    $('auto').checked = false
    $('vehicle').checked = carShot() && key === 'scene'
    redraw()
  }
  function select(name) {
    shot = name
    play(false)
    choose('takes', name)
    initial = true
    t = Math.round((performances[name]?.t || 0) * player.fps) / player.fps
    $('time').max = length() || 1
    updateClock()
    for (const id of ['time', 'play', 'prev', 'next']) $(id).disabled = name === 'Stand'
    $('vehicle').disabled = !carShot()
    $('mood').value = 'auto'
    $('amount').disabled = true
    camera('scene')
  }
  for (const [key, label] of Object.entries(shots)) {
    const b = document.createElement('button')
    b.textContent = label
    b.dataset.key = key
    b.onclick = () => select(key)
    $('takes').append(b)
  }
  $('mood').add(new Option('動きに合わせる', 'auto'))
  for (const [name, , key] of sheets.expressions.cells) $('mood').add(new Option(name, key))
  $('mood').onchange = () => {
    $('amount').disabled = $('mood').value === 'auto'
    redraw()
  }
  $('amount').oninput = () => {
    $('value').value = Math.round(+$('amount').value * 100) + '%'
    redraw()
  }
  $('time').oninput = () => {
    play(false)
    initial = false
    t = +$('time').value
    updateClock()
  }
  for (const [id, step] of [
    ['prev', -1],
    ['next', 1],
  ])
    $(id).onclick = () => {
      play(false)
      initial = false
      t = T.MathUtils.clamp((Math.round(t * player.fps) + step) / player.fps, 0, length())
      updateClock()
    }
  $('play').onclick = () => {
    if (!playing && initial) t = 0
    initial = false
    play(!playing)
  }
  $('yaw').oninput = () => {
    yaw = +$('yaw').value
    $('auto').checked = false
    redraw()
  }
  $('auto').onchange = () => {
    last = 0
    redraw()
  }
  $('vehicle').onchange = redraw
  for (const b of $('zoom').children) b.onclick = () => camera(b.dataset.key)
  $('reset').onclick = () => {
    $('amount').value = 1
    $('amount').oninput()
    select('Stand')
  }
  const pointers = new Map()
  const zoom = (x) => {
    magnify = T.MathUtils.clamp(magnify * x, 0.4, 4.5)
    redraw()
  }
  canvas.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault()
      zoom(Math.exp(-0.0011 * e.deltaY))
    },
    { passive: false },
  )
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId, new T.Vector2(e.clientX, e.clientY))
    $('auto').checked = false
  }
  canvas.onpointermove = (e) => {
    const from = pointers.get(e.pointerId)
    if (!from) return
    const to = new T.Vector2(e.clientX, e.clientY)
    if (pointers.size === 1) {
      yaw = (yaw + (to.x - from.x) * 0.39 + 360) % 360
      pitch = T.MathUtils.clamp(pitch + (to.y - from.y) * 0.31, -68, 68)
    } else {
      const other = Array.from(pointers.values()).find((v) => v !== from)
      zoom(to.distanceTo(other) / Math.max(1, from.distanceTo(other)))
    }
    pointers.set(e.pointerId, to)
    redraw()
  }
  canvas.onlostpointercapture = (e) => pointers.delete(e.pointerId)
  new ResizeObserver(redraw).observe(canvas)
  select('Stand')
}
start().catch(showError)
