import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../v4/light.mjs'
import { driverPlayer } from './driver.mjs'
import { duration } from './performance.mjs'

const byId = (k) => document.getElementById(k)
const canvas = document.querySelector('canvas')
const rad = Math.PI / 180
const vec = (a) => new T.Vector3().fromArray(a)
const state = {
  view: 'face',
  which: window.innerWidth < 650 ? '1' : '0',
  face: 'normal',
  take: 'solo',
  manual: false,
  yaw: 0,
  mouth: 0,
  t: 0,
}
const offsets = { face: 0, cabin: -22, hand: -29 }
const players = []
let renderer,
  playing = false,
  then = 0,
  scheduled = false,
  drag
const scene = new T.Scene()
const sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, sun.target, hemi)

async function unpack(base64) {
  const bytes = Uint8Array.from(atob(base64), (c) => c.charCodeAt(0))
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).arrayBuffer()
}
async function mount(i, [person, car]) {
  const body = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .parseAsync(await unpack(person), '')
  const raw = body.parser.json
  const yValues = (re) =>
    raw.meshes
      .filter((m) => re.test(m.name))
      .flatMap((m) => m.primitives.map((p) => raw.accessors[p.attributes.POSITION]))
  const height =
    Math.max(...yValues(/^0[1-7]/).map((a) => a.max[1])) -
    Math.min(...yValues(/^01/).map((a) => a.min[1]))
  const model = await new GLTFLoader().parseAsync(await unpack(car), '')
  const world = model.scene.getObjectByName('World')
  world.traverse((o) => {
    if (o.isMesh && o.material.transparent) o.material.depthWrite = false
    if (o.isMesh && o.material.name === 'Window') o.visible = false
  })
  const shell = [...world.children]
  const p = driverPlayer(body, world.userData)
  const hip = vec(world.userData.driver_hip)
  world.add(p.group)
  scene.add(world)
  players.push({ i, world, shell, p, hip, height })
}

function setup(model, aspect) {
  const { world, shell, p, hip, height } = model
  const show = state.view
  for (const part of shell)
    part.visible =
      show === 'cabin' ? part.name !== 'Dash' : show === 'hand' && part.name === 'SteeringWheel'
  p.webbing.visible = show !== 'face'
  if (state.face) {
    const face = state.face === 'normal' ? {} : { [state.face]: 1 }
    p.pose(0, 0, { ...face, aa: state.mouth })
  } else p.pose(state.t, state.take === 'all' ? 12 : 7 + p.id, state.manual ? { aa: state.mouth } : {})
  if (show === 'face') {
    for (const s of [-1, 1]) {
      const side = s < 0 ? 'right' : 'left'
      p.bone(side + 'Shoulder').quaternion.identity()
      p.bone(side + 'UpperArm').rotation.set(-0.02, -s * 0.09, -s * 1.344)
      p.bone(side + 'LowerArm').rotation.set(0.06, -s * 0.125, -s * 0.192)
    }
  }
  world.updateMatrixWorld(true)
  const target = hip.clone()
  let camera, dist, pitch
  if (show === 'face') {
    dist = 1.6
    pitch = 0
    const r = height * 0.5 * Math.max(1.53, 1.27 / aspect)
    target.copy(p.bone('head').getWorldPosition(new T.Vector3()))
    target.y += 0.006
    camera = new T.OrthographicCamera(-r * aspect, r * aspect, r, -r, 0.01, 12)
  } else {
    const cabin = show === 'cabin'
    dist = cabin ? 1.42 : 0.464
    pitch = cabin ? 6 : 29
    const span = cabin ? Math.max(0.889, 0.81 / aspect) : Math.max(0.246, 0.237 / aspect)
    target.add(vec(cabin ? [0, 0.441, 0.196] : p.data.grip.right.center))
    camera = new T.PerspectiveCamera(
      (2 * Math.atan((span * 0.5) / dist)) / rad,
      aspect,
      cabin ? 0.988 : 0.02,
      12,
    )
  }
  camera.position.setFromSphericalCoords(dist, (90 - pitch) * rad, state.yaw * rad).add(target)
  camera.lookAt(target)
  return camera
}

function paint() {
  const w = canvas.width,
    h = canvas.height
  const chosen = players.filter((m) => !+state.which || +state.which === m.i)
  renderer.setScissorTest(false)
  renderer.setClearColor(0xfaf9f6)
  renderer.clear()
  renderer.setScissorTest(true)
  const cabin = state.view !== 'face'
  illuminate(sun, hemi, cabin ? 'cabin' : 'day')
  if (cabin) {
    sun.position.set(-0.56, 1.31, 0.61)
    hemi.intensity = 1.56
  }
  for (const [k, m] of chosen.entries()) {
    const left = Math.round((k * w) / chosen.length)
    const width = Math.round(((k + 1) * w) / chosen.length) - left - (k < chosen.length - 1 ? 4 : 0)
    for (const other of players) other.world.visible = other === m
    const camera = setup(m, width / h)
    renderer.setViewport(left, 0, width, h)
    renderer.setScissor(left, 0, width, h)
    renderer.setClearColor(cabin ? 0xd6e7ef : [0, 0xf3eee8, 0xe6eff1, 0xdde3df][m.i])
    renderer.render(scene, camera)
  }
}
function controls() {
  for (const group of ['which', 'face', 'view', 'take']) {
    for (const b of byId(group).querySelectorAll('button'))
      b.setAttribute('aria-pressed', String(state[group] === b.value))
  }
  byId('yaw').value = state.yaw
  byId('degrees').value = Math.round(state.yaw) + '°'
  byId('seek').value = state.t
  byId('time').value = state.t.toFixed(2) + ' 秒'
  if (!state.face && !state.manual) {
    const p = players[(+state.which || 1) - 1].p
    state.mouth = p.vrm.expressionManager.getValue('aa') ?? 0
  }
  byId('mouthLabel').textContent =
    !state.face && !state.manual && state.which === '0' && state.take === 'solo'
      ? '口の開き（1）'
      : '口の開き'
  byId('mouth').value = state.mouth
  byId('percent').value = Math.round(state.mouth * 100) + '%'
  byId('play').textContent = playing ? 'Ⅱ 一時停止' : '▶ 再生'
}
function render(now) {
  scheduled = false
  if (playing) {
    state.t = Math.min(duration, (now - then) / 1000)
    if (state.t >= duration) playing = false
  }
  paint()
  controls()
  if (playing) draw()
}
function draw() {
  if (!scheduled) requestAnimationFrame(render)
  scheduled = true
}
function angle(x) {
  state.yaw =
    state.view === 'cabin'
      ? T.MathUtils.clamp(x, -32, 22)
      : T.MathUtils.euclideanModulo(x + 180, 360) - 180
  draw()
}
function events() {
  for (const key of ['which', 'view', 'face', 'take']) {
    byId(key).onclick = (e) => {
      if (e.target.tagName !== 'BUTTON') return
      state[key] = e.target.value
      if (key === 'view') {
        angle(offsets[state.view])
        const limit = state.view === 'cabin'
        byId('yaw').min = limit ? -32 : -180
        byId('yaw').max = limit ? 22 : 180
      }
      if (key === 'face' || key === 'take') {
        playing = false
        state.t = 0
        state.manual = false
        if (key === 'take') state.face = ''
        state.mouth = state.face === 'haa' ? 1 : 0
      }
      draw()
    }
  }
  byId('seek').oninput = (e) => {
    playing = false
    state.face = ''
    state.manual = false
    state.t = +e.target.value
    draw()
  }
  byId('play').onclick = () => {
    if (state.face || state.t >= duration) state.t = 0
    state.face = ''
    state.manual = false
    then = performance.now() - 1000 * state.t
    playing = !playing
    draw()
  }
  byId('mouth').oninput = (e) => {
    playing = false
    state.manual = true
    state.mouth = +e.target.value
    draw()
  }
  byId('reset').onclick = () => angle(offsets[state.view])
  byId('yaw').oninput = (e) => angle(+e.target.value)
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId)
    drag = [e.clientX, state.yaw]
  }
  canvas.onpointermove = (e) => {
    if (drag) angle(drag[1] + (drag[0] - e.clientX) * 0.55)
  }
  canvas.onlostpointercapture = () => {
    drag = null
  }
  new ResizeObserver(() => {
    renderer.setSize(Math.max(20, canvas.clientWidth), Math.max(20, canvas.clientHeight), false)
    draw()
  }).observe(canvas)
}
async function start() {
  renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false })
  renderer.setPixelRatio(Math.min(1.7, devicePixelRatio))
  const data = JSON.parse(byId('data').textContent)
  byId('data').remove()
  for (let i = 0; i < data.length; i++) {
    byId('loading').textContent = '読み込み中　' + (i + 1) + ' / 3'
    await mount(i + 1, data[i])
    data[i] = null
  }
  events()
  draw()
  byId('loading').hidden = true
}
start().catch((e) => {
  console.error(e)
  byId('loading').textContent =
    'モデルを開けません。WebGL 2 と gzip 展開に対応したブラウザーで開いてください。'
})
