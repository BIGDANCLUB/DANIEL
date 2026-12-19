import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { staffPlayer } from '../player.mjs'
import { makeDish, makeTable } from '../cafe.mjs'
import { illuminate } from '../../v4/light.mjs'

const $ = (id) => document.getElementById(id)
async function load(key) {
  const data = $(key).textContent
  $(key).remove()
  const buf = Uint8Array.from(atob(data), (c) => c.charCodeAt(0))
  const stream = new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))
  const loader = new GLTFLoader().register((parser) => new VRMLoaderPlugin(parser))
  const asset = await loader.parseAsync(await new Response(stream).arrayBuffer(), '')
  const root = asset.scene
  root.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false
  })
  const mount = root.getObjectByName('ServingPlate')
  const dish = makeDish(),
    table = makeTable()
  mount.add(dish)
  root.add(table)
  return { root, vrm: asset.userData.vrm, player: staffPlayer(asset), mount, dish, table }
}

async function start() {
  const canvas = $('canvas'),
    frame = $('frame'),
    take = $('take'),
    yaw = $('yaw')
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true })
  const camera = new T.PerspectiveCamera(25, 1, 0.01, 24)
  const scene = new T.Scene()
  const sun = new T.DirectionalLight(),
    hemi = new T.HemisphereLight()
  const models = await Promise.all(['v1', 'v2'].map(load))
  scene.add(sun, sun.target, hemi, ...models.map((m) => m.root))
  const { fps, takes } = models[0].player
  let mood = '',
    zoom = 'head',
    light = 'day',
    playing = false,
    started = 0,
    dirty = true
  const position = new T.Vector3(),
    focus = new T.Vector3(),
    delta = new T.Vector3()
  function change(id, value) {
    for (const b of $(id).children) b.setAttribute('aria-pressed', String(b.dataset.key === value))
  }
  function render() {
    // Use one projection and one focal point for both versions. Follow the
    // head (or hips) as the character bows or serves the dessert.
    const rad = (+yaw.value * Math.PI) / 180
    const dpr = Math.min(2, Math.max(playing ? 1 : 1.75, window.devicePixelRatio))
    const w = Math.max(1, Math.round((canvas.clientWidth * dpr) / 2)),
      h = Math.max(1, Math.round(canvas.clientHeight * dpr))
    if (canvas.width !== 2 * w || canvas.height !== h) renderer.setSize(2 * w, h, false)
    const aspect = w / h,
      unit = 1.72 / 1218,
      body = zoom === 'body',
      close = zoom === 'close'
    const span = body
      ? Math.max(1350, 850 / aspect)
      : close
        ? Math.max(135, 122 / aspect)
        : Math.max(231, 181 / aspect)
    const distance = (body ? 3200 : 980) * unit
    camera.fov = (360 / Math.PI) * Math.atan((span * unit) / (2 * distance))
    camera.aspect = aspect
    camera.updateProjectionMatrix()
    const t = +frame.value / fps
    illuminate(sun, hemi, light)
    for (const model of models) {
      model.player.seek(take.value, t)
      model.dish.visible = take.value === 'Carry' || take.value === 'Place'
      model.table.visible = take.value === 'Place'
      if (model.table.visible) model.table.updateShadow(model.mount.position.y)
      if (mood !== null) {
        const em = model.vrm.expressionManager
        em.resetValues()
        if (mood) em.setValue(mood, mood === 'sad' ? 0.86 : 1)
        if (mood === 'smilingEyes') em.setValue('happy', 0.8)
        if (mood === 'sad') em.setValue('lookDown', 0.46)
        em.update()
      }
    }
    const ref = models[0].vrm.humanoid
    if (body) {
      ref.getRawBoneNode('hips').getWorldPosition(position)
      focus.copy(position).add(delta.set(0, -0.09, 0))
    } else {
      const head = ref.getRawBoneNode('head')
      // In sheet coordinates the head joint is at (0,141,3).
      focus.copy(head.localToWorld(position.set(0, (close ? 10 : 32) * unit, (close ? 46 : 10) * unit)))
    }
    camera.position.copy(focus).addScaledVector(delta.set(-Math.sin(rad), 0, Math.cos(rad)), distance)
    camera.lookAt(focus)
    renderer.setScissorTest(true)
    for (const [i, m] of models.entries()) {
      for (const other of models) other.root.visible = m === other
      renderer.setViewport(i * w, 0, w, h)
      renderer.setScissor(i * w, 0, w, h)
      renderer.render(scene, camera)
    }
    $('degrees').textContent = yaw.value + '°'
    $('clock').textContent = t.toFixed(2) + ' / ' + (frame.max / fps).toFixed(2) + ' s'
    change('lights', light)
    change('moods', mood)
    change('angles', yaw.value)
    change('zoom', zoom)
    dirty = false
  }
  function play(value) {
    playing = value
    if (playing) {
      mood = null
      if (frame.value === frame.max) frame.value = 0
      started = performance.now() - (frame.value * 1000) / fps
    }
    $('play').textContent = playing ? '一時停止' : '再生'
    dirty = true
  }
  function tick(now) {
    if (playing) {
      const n = Math.floor((Math.max(0, now - started) * fps) / 1000) % (+frame.max + 1)
      if (n !== +frame.value) {
        frame.value = n
        dirty = true
      }
    }
    if (dirty) render()
    requestAnimationFrame(tick)
  }
  function choose(key, expression = null) {
    play(false)
    take.value = key
    frame.max = takes[key].frames
    frame.value = 0
    mood = expression
  }
  function group(id, handler) {
    for (const btn of $(id).children)
      btn.onclick = () => {
        handler(btn.dataset.key)
        dirty = true
      }
  }
  group('moods', (key) => choose('Vowels', key))
  group('lights', (key) => (light = key))
  group('zoom', (key) => (zoom = key))
  group('angles', (key) => (yaw.value = key))
  take.onchange = () => choose(take.value)
  $('play').onclick = () => play(!playing)
  frame.oninput = () => {
    play(false)
    mood = null
  }
  yaw.oninput = () => (dirty = true)
  $('reset').onclick = () => {
    choose('Vowels', '')
    yaw.value = 0
    zoom = 'head'
    light = 'day'
  }
  let origin = 0,
    angle = 0
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId)
    origin = e.clientX
    angle = +yaw.value
  }
  canvas.onpointermove = (e) => {
    if (!canvas.hasPointerCapture(e.pointerId)) return
    yaw.value = Math.round(((angle + ((e.clientX - origin) * 300) / canvas.clientWidth + 540) % 360) - 180)
    dirty = true
  }
  new ResizeObserver(() => (dirty = true)).observe(canvas)
  $('play').disabled = false
  choose('Vowels', '')
  render()
  $('message').hidden = true
  requestAnimationFrame(tick)
}
start().catch((error) => {
  $('message').textContent =
    'モデルを読み込めませんでした。WebGL 2 と gzip 展開に対応したブラウザで開いてください。'
  console.error(error)
})
