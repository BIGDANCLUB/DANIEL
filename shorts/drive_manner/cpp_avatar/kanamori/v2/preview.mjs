import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../../v4/light.mjs'
import { faces, applyPose } from './faces.mjs'

const $ = (id) => document.getElementById(id)
const poses = JSON.parse($('poses').textContent)
async function load(key) {
  const data = Uint8Array.from(atob($(key).textContent), (c) => c.charCodeAt(0))
  $(key).remove()
  const stream = new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))
  const loader = new GLTFLoader().register((p) => new VRMLoaderPlugin(p))
  const asset = await loader.parseAsync(await new Response(stream).arrayBuffer(), '')
  asset.scene.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false
  })
  return asset.userData.vrm
}
async function start() {
  const canvas = $('canvas'),
    yaw = $('yaw'),
    strength = $('amount'),
    mood = $('mood'),
    posture = $('posture')
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true })
  const scene = new T.Scene(),
    sun = new T.DirectionalLight(),
    hemi = new T.HemisphereLight()
  const camera = new T.PerspectiveCamera(25, 1, 0.01, 24)
  const models = await Promise.all(['v1', 'v2'].map(load))
  scene.add(sun, sun.target, hemi, ...models.map((vrm) => vrm.scene))
  for (const [i, [label]] of faces.entries()) {
    mood.add(new Option(label, i))
    if (i < 6) {
      const btn = document.createElement('button')
      btn.textContent = label
      btn.dataset.key = i
      $('moods').append(btn)
    }
  }
  let zoom = 'head',
    light = 'day',
    pending = false
  const highlight = (id, val) => {
    for (const b of $(id).children) b.setAttribute('aria-pressed', String(b.dataset.key === val))
  }
  function render() {
    pending = false
    const scale = Math.min(2, Math.max(1.5, window.devicePixelRatio))
    const w = Math.max(1, Math.round((canvas.clientWidth * scale) / 2)),
      h = Math.max(1, Math.round(canvas.clientHeight * scale))
    if (canvas.width !== 2 * w || canvas.height !== h) renderer.setSize(2 * w, h, false)
    const aspect = w / h,
      unit = 1.8 / 1224,
      body = zoom === 'body',
      close = zoom === 'close'
    const span = body
      ? Math.max(1440, 880 / aspect)
      : close
        ? Math.max(131, 114 / aspect)
        : Math.max(250, 188 / aspect)
    const distance = body ? 3.8 : 920 * unit
    camera.fov = (360 / Math.PI) * Math.atan((span * unit) / (2 * distance))
    camera.aspect = aspect
    camera.updateProjectionMatrix()
    illuminate(sun, hemi, light)
    const preset = poses[posture.value]
    const face = mood.value === '-1' ? preset.expressions : faces[+mood.value][1]
    const weights = Object.fromEntries(Object.entries(face).map(([k, v]) => [k, (v * strength.value) / 100]))
    for (const vrm of models) applyPose(vrm, { bones: preset.bones }, weights)
    const ref = models[0].humanoid,
      heading = (yaw.value * Math.PI) / 180
    const seated = ['drive', 'window', 'recline'].includes(posture.value)
    const focus = body
      ? ref
          .getRawBoneNode('hips')
          .getWorldPosition(new T.Vector3())
          .add(new T.Vector3(0, seated ? 0.15 : 0, seated ? 0.185 : 0))
      : ref
          .getRawBoneNode('head')
          .localToWorld(new T.Vector3(0, close ? 18 : 40, close ? 51 : 1).multiplyScalar(unit))
    camera.position
      .copy(focus)
      .addScaledVector(new T.Vector3(-Math.sin(heading), 0, Math.cos(heading)), distance)
    camera.lookAt(focus)
    renderer.setScissorTest(true)
    for (const [i, v] of models.entries()) {
      for (const other of models) other.scene.visible = other === v
      renderer.setViewport(i * w, 0, w, h)
      renderer.setScissor(i * w, 0, w, h)
      renderer.render(scene, camera)
    }
    $('degrees').textContent = yaw.value + '°'
    $('percent').textContent = strength.value + '%'
    strength.disabled = Object.keys(face).length === 0
    highlight('moods', mood.value)
    highlight('angles', yaw.value)
    highlight('zoom', zoom)
    highlight('lights', light)
    $('message').hidden = true
  }
  function request() {
    if (!pending) requestAnimationFrame(render)
    pending = true
  }
  function group(id, set) {
    for (const b of $(id).children)
      b.onclick = () => {
        set(b.dataset.key)
        request()
      }
  }
  const choose = (i) => {
    mood.value = i
    strength.value = 100
    request()
  }
  group('moods', choose)
  group('angles', (key) => (yaw.value = key))
  group('lights', (key) => (light = key))
  group('zoom', (key) => (zoom = key))
  mood.onchange = () => choose(mood.value)
  posture.onchange = () => choose(-1)
  strength.oninput = yaw.oninput = request
  $('reset').onclick = () => {
    posture.value = 'stand'
    light = 'day'
    zoom = 'head'
    yaw.value = 0
    choose(0)
  }
  let origin, angle
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId)
    origin = e.clientX
    angle = +yaw.value
  }
  canvas.onpointermove = (e) => {
    if (!canvas.hasPointerCapture(e.pointerId)) return
    yaw.value = Math.round(((angle + ((e.clientX - origin) * 300) / canvas.clientWidth + 540) % 360) - 180)
    request()
  }
  new ResizeObserver(request).observe(canvas)
  choose(0)
}
start().catch((error) => {
  $('message').textContent = '読み込めませんでした。WebGL 2 と gzip 展開に対応したブラウザで開いてください。'
  console.error(error)
})
