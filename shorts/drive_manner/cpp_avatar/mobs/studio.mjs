import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../v4/light.mjs'
import { driver, driverPlayer, cars } from './driver.mjs'
import { test } from './inspect.mjs'

const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: true })
const scene = new T.Scene(),
  sun = new T.DirectionalLight(),
  hemi = new T.HemisphereLight()
scene.add(sun, sun.target, hemi)
const cast = {}
const unit = 1.72 / 1218,
  rad = Math.PI / 180
const loader = new GLTFLoader().register((p) => new VRMLoaderPlugin(p))
export async function load(i) {
  const others = [
    '../kanamori/out/kanamori_v2.vrm',
    '../out/minase_v6.vrm',
    '../police/out/police_v2.vrm',
    '../staff/out/staff_v2.vrm',
    '../galmom/out/galmom_v1.vrm',
  ]
  const file = i <= 3 ? './out/mob' + i + '_v1.vrm' : others[i - 4]
  const asset = await loader.loadAsync(new URL(file, import.meta.url).href)
  const vrm = asset.userData.vrm
  const actor = asset.scene
  vrm.update(0)
  actor.traverse((o) => {
    if (!o.isMesh) return
    o.frustumCulled = false
    for (const m of [o.material].flat()) m.toneMapped = false
  })
  scene.add(actor)
  const info = asset.parser.json
  const primitives = info.meshes
    .filter((m) => /^(0[1-7]|2[0-7])/.test(m.name))
    .flatMap((m) => m.primitives)
  const metrics = primitives.map((p) => info.accessors[p.attributes.POSITION])
  const top = Math.max(...metrics.map((m) => m.max[1]))
  const jaw = Math.min(
    ...info.meshes
      .find((m) => m.name.startsWith('01'))
      .primitives.map((p) => info.accessors[p.attributes.POSITION].min[1]),
  )
  actor.visible = false
  const iris =
    info.meshes.find((m) => m.name.startsWith('21')) ?? info.meshes.find((m) => m.name.startsWith('20'))
  const eyes = iris?.primitives.map((p) => info.accessors[p.attributes.POSITION])
  const eyeY = eyes
    ? (Math.max(...eyes.map((m) => m.max[1])) + Math.min(...eyes.map((m) => m.min[1]))) / 2
    : 0
  cast[i] = { actor, asset, vrm, top, jaw, eyeY }
  return { top, jaw }
}
function draw(
  i,
  {
    w = 470,
    h = 510,
    yaw = 0,
    pitch = 0,
    x = 0,
    y = 118,
    z = 0,
    span = 237,
    face = {},
    bg = 0xeeeae3,
    light = 'day',
  } = {},
) {
  for (const m of Object.values(cast)) m.actor.visible = false
  const { actor, vrm } = cast[i]
  actor.visible = true
  if (i <= 3)
    for (const s of [-1, 1]) {
      const side = s < 0 ? 'right' : 'left'
      const bone = (k) => vrm.humanoid.getRawBoneNode(side + k)
      bone('UpperArm').rotation.set(-0.02, -s * 0.09, -s * 1.344)
      bone('LowerArm').rotation.set(0.06, -s * 0.125, -s * 0.192)
    }
  if (cast[i].world) throw Error('Complete the standing portraits before mounting in cars')
  illuminate(sun, hemi, light)
  vrm.expressionManager.resetValues()
  for (const [k, v] of Object.entries(face)) vrm.expressionManager.setValue(k, v)
  vrm.expressionManager.update()
  const center = new T.Vector3(x, 1234 - y, z).multiplyScalar(unit)
  const size = span * unit * 0.5,
    ar = w / h
  const camera = new T.OrthographicCamera(-size * ar, size * ar, size, -size, 0.008, 30)
  camera.position.setFromSphericalCoords(1.8, (90 - pitch) * rad, -yaw * rad).add(center)
  camera.lookAt(center)
  return capture(camera, w, h, bg)
}

const v3 = (a) => new T.Vector3(...a)
export async function sit(i) {
  const car = (
    await new GLTFLoader().loadAsync(
      new URL('../../exit3d/out/' + cars[i - 1] + '.glb', import.meta.url).href,
    )
  ).scene
  const world = car.getObjectByName('World')
  const spec = world.userData
  const windows = []
  world.traverse((o) => {
    if (o.isMesh && o.material.transparent) o.material.depthWrite = false
    if (o.isMesh && o.material.name === 'Window') windows.push(o)
  })
  const shell = [...world.children]
  let player
  if (cast[i]) {
    // Reuse the model from the portrait session.
    for (const side of ['left', 'right'])
      for (const key of ['UpperArm', 'LowerArm'])
        cast[i].vrm.humanoid.getRawBoneNode(side + key).quaternion.identity()
    player = driverPlayer(cast[i].asset, spec)
    world.add(player.group)
  } else {
    // Exercise the public car loader in the fit check and movie.
    player = await driver(car, i)
    cast[i] = { actor: player.actor, vrm: player.vrm }
  }
  scene.add(world)
  const hip = v3(spec.driver_hip)
  Object.assign(cast[i], { world, shell, player, spec, hip, windows })
}
function selectCar(i, cutaway) {
  for (const [id, m] of Object.entries(cast)) {
    m.actor.visible = +id === i
    if (m.world) m.world.visible = +id === i
  }
  const m = cast[i]
  for (const part of m.shell)
    part.visible =
      !cutaway ||
      (cutaway === 'windshield' && part.name !== 'Dash') ||
      ['SteeringWheel', ...(cutaway === 'seat' ? ['Trim'] : [])].includes(part.name)
  // In a cutaway do not leave the near-clipped edge of a pane on an actor's face.
  for (const pane of m.windows) pane.visible = cutaway !== 'windshield'
  illuminate(sun, hemi, 'cabin')
  sun.position.set(-0.56, 1.31, 0.61)
  hemi.intensity = 1.56
  return m
}
function capture(cam, w, h, bg) {
  if (renderer.domElement.width !== w || renderer.domElement.height !== h) renderer.setSize(w, h, false)
  renderer.setClearColor(bg ?? 0, bg === null ? 0 : 1)
  renderer.render(scene, cam)
  if (renderer.getContext().isContextLost()) throw Error('WebGL context lost')
  return renderer.domElement
}
function inCar(
  i,
  {
    w = 600,
    h = 610,
    yaw = -26,
    pitch = 6,
    t = 0.46,
    cut = i + 7,
    target = [0, 0.412, 0.21],
    distance = 1.24,
    span = 0.885,
    bg = 0xd6e7ef,
    cutaway = false,
    face = {},
    atHand = false,
    hideBelt = false,
    near = 0.005,
  } = {},
) {
  const m = selectCar(i, cutaway)
  const { player, hip } = m
  player.webbing.visible = !hideBelt
  player.pose(t, cut, face)
  const center = atHand ? v3(player.data.grip.right.center).add(hip) : v3(target).add(hip)
  const aspect = w / h,
    size = span * 0.5
  const cam = distance
    ? new T.PerspectiveCamera((2 * Math.atan(size / distance)) / rad, aspect, near, 16)
    : new T.OrthographicCamera(-aspect * size, aspect * size, size, -size, 0.005, 16)
  cam.position.setFromSphericalCoords(distance || 1.8, (90 - pitch) * rad, yaw * rad).add(center)
  cam.lookAt(center)
  return capture(cam, w, h, bg)
}

// Paint the contact sheets directly from the VRM renderer. Only framing,
// expression weights and visibility change from cell to cell.
const backgrounds = [0, 0xf3eee8, 0xe6eff1, 0xdde3df]
function board(cols, rows, width, height, painter, gap = 6) {
  const canvas = document.createElement('canvas')
  canvas.width = cols * width + (cols + 1) * gap
  canvas.height = rows * height + (rows + 1) * gap
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#fcfcfa'
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  for (let y = 0; y < rows; y++)
    for (let x = 0; x < cols; x++)
      ctx.drawImage(
        painter(x, y, width, height),
        gap + x * (width + gap),
        gap + y * (height + gap),
        width,
        height,
      )
  return canvas
}
function head(i, w, h, { crop = false, hideHair = false, padding = 1.31, lower = 0.047, ...opts } = {}) {
  const { actor, top, jaw } = cast[i]
  const size = (top - jaw) / unit
  const hide = []
  if (crop)
    actor.traverse((o) => {
      const id = parseInt(o.name)
      const hair = hideHair && id >= 4 && id <= 7
      if ((hair || /^(0[89]|1[0-9])__/.test(o.name)) && o.visible) {
        hide.push(o)
        o.visible = false
      }
    })
  const image = draw(i, {
    w,
    h,
    y: 1234 - (top + jaw) / (2 * unit) + size * lower,
    span: size * padding,
    bg: backgrounds[i],
    ...opts,
  })
  for (const o of hide) o.visible = true
  return image
}
export function portrait(i) {
  return head(i, 512, 512, { yaw: 9, padding: 1.38, lower: 0.113 }).toDataURL('image/png')
}
export function sheet(which) {
  const jpg = (canvas) => canvas.toDataURL('image/jpeg', 0.965)
  if (which === 'faces')
    return jpg(
      board(3, 2, 600, 625, (x, y, w, h) => {
        return head(x + 1, w, h, {
          crop: true,
          padding: 1.14,
          lower: 0.016,
          bg: 0xe7e6e1,
          face: y ? { haa: 1, aa: 1 } : {},
        })
      }),
    )
  if (which === 'mob2_faces') {
    // First show each complete head. Then remove hair and isolate the lower
    // face at a common scale, registered on the iris centres and the chin.
    return jpg(
      board(3, 2, 612, 543, (x, row, w, h) => {
        const i = [5, 2, 8][x]
        const { eyeY, jaw } = cast[i]
        const scale = (eyeY - jaw) / unit
        const detail = row
          ? { hideHair: true, span: scale * 1.695, y: 1234 - jaw / unit - scale * 0.767 }
          : { padding: 1.127, lower: 0.006 }
        return head(i, w, h, { crop: true, bg: 0xe8eceb, ...detail })
      }),
    )
  }
  if (which === 'lineup')
    return jpg(
      board(
        7,
        2,
        456,
        530,
        (x, y, w, h) => {
          const i = [4, 1, 2, 5, 3, 6, 7][x]
          return head(i, w, h, {
            yaw: y ? -32 : 0,
            light: y ? 'cabin' : 'day',
            padding: 1.37,
            lower: 0.096,
            bg: y ? 0xeae5df : 0xe6eeef,
          })
        },
        3,
      ),
    )
  if (which === 'expressions')
    return jpg(
      board(
        6,
        6,
        346,
        368,
        (x, y, w, h) => {
          const i = Math.floor(y / 2) + 1
          const face =
            y % 2
              ? [{ blink: 1 }, { aa: 1 }, { ih: 1 }, { ou: 1 }, { ee: 1 }, { oh: 1 }][x]
              : [
                  {},
                  { angry: 1 },
                  { haa: 1 },
                  { haa: 1, aa: 1 },
                  { haa: 1, aa: 0.5, lookRight: 0.84 },
                  { haa: 0.84, lookRight: 0.63 },
                ][x]
          return head(i, w, h, { face, padding: 1.18, lower: 0.035 })
        },
        3,
      ),
    )
  if (which === 'overview') {
    const align = (i, row) => {
      if (row === 0) return { padding: 1.52, lower: 0.176 }
      if (row === 1) return { padding: 1.52, lower: 0.176, yaw: i === 2 ? -39 : 39 }
      if (row === 2) return { padding: 1.52, lower: 0.176, yaw: 90 }
      return { crop: true, face: { haa: 1, aa: 1 }, padding: 1.162, lower: 0.014, bg: 0xe6e6e2 }
    }
    return board(3, 4, 630, 622, (x, y, w, h) => head(x + 1, w, h, align(x + 1, y)))
  }
  if (which === 'angles')
    return jpg(
      board(
        8,
        3,
        324,
        390,
        (x, y, w, h) => head(y + 1, w, h, { yaw: 45 * x, padding: 1.57, lower: 0.157 }),
        3,
      ),
    )
  if (which === 'seats')
    return board(3, 1, 630, 698, (x, y, w, h) => inCar(x + 1, { w, h, ...seatView(x + 1) }))
  if (which === 'fit')
    return jpg(
      board(4, 3, 558, 578, (x, y, w, h) => {
        const i = y + 1
        const opts = [
          { yaw: -78, pitch: 6, t: 0.48, span: 0.893, distance: 1.32, target: [0, 0.449, 0.214] },
          {
            yaw: -87,
            pitch: 0,
            span: 1.28,
            target: [0, 0.276, 0.323],
            hideBelt: true,
            distance: 0,
            cutaway: true,
            cut: 0,
          },
          { atHand: true, cutaway: true, span: 0.25, distance: 0.464, yaw: -29, pitch: 30 },
          { atHand: true, cutaway: true, span: 0.24, distance: 0.51, yaw: -150, pitch: 26 },
        ][x]
        return inCar(i, { w, h, ...opts })
      }),
    )
  if (which === 'windows')
    return jpg(
      board(3, 2, 584, 630, (x, y, w, h) =>
        inCar(x + 1, { w, h, ...windowView(x + 1), t: y ? 0.48 : 0 }),
      ),
    )
  throw Error(which)
}
function seatView(i) {
  return {
    yaw: i === 1 ? -22.82 : -22,
    pitch: 6,
    distance: i === 1 ? 1.18 : 1.42,
    near: i === 1 ? 0.766 : 1.033,
    target: [0, 0.444, 0.196],
    span: i === 1 ? 0.868 : 0.851,
    cutaway: 'windshield',
    t: 0.42,
  }
}
function windowView(i) {
  return {
    yaw: [0, -63, -62, -54][i],
    pitch: 5,
    span: 0.496,
    distance: 0.94,
    target: [-0.045, 0.602, 0.134],
    t: 0.46,
  }
}

function shot(i, t, w, h) {
  const camera = [
    null,
    {
      yaw: -19.35,
      pitch: 4.8,
      distance: 0.996,
      near: 0.586,
      target: [-0.026, 0.58, 0.169],
      span: 0.612,
      cutaway: 'windshield',
    },
    { yaw: -62, pitch: 4, distance: 0.823, target: [-0.033, 0.593, 0.123], span: 0.588 },
    { yaw: -49, pitch: 4, distance: 0.748, target: [-0.035, 0.6, 0.118], span: 0.542 },
  ]
  return inCar(i, { w, h, t, ...camera[i] })
}
function groupReaction(i, t, w, h) {
  const focus = [
    [0, 0, 0],
    [-0.026, 0.695, 0.09],
    [-0.025, 0.687, 0.095],
    [-0.026, 0.681, 0.082],
  ][i]
  return inCar(i, {
    t,
    w,
    h,
    cut: 12,
    yaw: [0, -18, -22, -34][i],
    pitch: -2.95,
    span: 0.334,
    target: focus,
    distance: 0.96,
    near: 0.687,
    cutaway: 'windshield',
  })
}
export function samples() {
  const times = [0, 0.21, 0.41, 0.78, 1.2, 1.35]
  return board(
    6,
    4,
    259,
    460,
    (x, y, w, h) => {
      if (y < 3) return shot(y + 1, times[x], w, h)
      return triptych(times[x], w, h)
    },
    3,
  ).toDataURL('image/jpeg', 0.946)
}
function triptych(t, w, h) {
  const result = document.createElement('canvas')
  result.width = w
  result.height = h
  const ctx = result.getContext('2d')
  ctx.fillStyle = '#eee9de'
  ctx.fillRect(0, 0, w, h)
  const gap = Math.round(w * 0.005),
    height = Math.floor((h - 2 * gap) / 3)
  for (let i = 1; i <= 3; i++) ctx.drawImage(groupReaction(i, t, w, height), 0, (i - 1) * (height + gap))
  return result
}
export function frame(n) {
  const i = 1 + Math.floor(n / 45),
    t = (n % 45) / 30
  const image = i < 4 ? shot(i, t, 720, 1280) : triptych(t, 720, 1280)
  return image.toDataURL('image/jpeg', 0.964)
}
export function verify(i) {
  selectCar(i, false)
  return test(cast[i])
}

let portraits
export function beforeMount() {
  portraits = sheet('overview')
}
export function afterMount() {
  const seats = sheet('seats')
  const c = document.createElement('canvas')
  c.width = portraits.width
  c.height = portraits.height + seats.height - 6
  const ctx = c.getContext('2d')
  ctx.drawImage(portraits, 0, 0)
  ctx.drawImage(seats, 0, portraits.height - 6)
  portraits = null
  return c.toDataURL('image/jpeg', 0.967)
}
export function turn(n) {
  return board(
    3,
    1,
    576,
    708,
    (x, y, w, h) => head(x + 1, w, h, { yaw: 2 * n, padding: 1.57, lower: 0.164 }),
    0,
  ).toDataURL('image/jpeg', 0.965)
}
