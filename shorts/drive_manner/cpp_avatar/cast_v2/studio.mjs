import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { daylight } from '../../highway3d/studio.mjs'
import { applyCastLook, cast } from './look.mjs'
import { applyLook } from '../kanamori_v3/look.mjs'

async function load(name, after, sun, plain = false) {
  const [dir, v] = cast[name] || ['kanamori_v3', 2]
  const path =
    name === 'kanamori'
      ? '../kanamori_v3/out/kanamori_v3.vrm'
      : after
        ? 'out/' + name + '_v' + (v + 1) + '.vrm'
        : '../' + dir + '/out/' + name + '_v' + v + '.vrm'
  const gltf = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL(path, import.meta.url).href)
  const root = gltf.scene,
    vrm = gltf.userData.vrm
  root.traverse((o) => {
    if (o.isMesh) {
      o.frustumCulled = false
      for (const m of [o.material].flat()) m.toneMapped = false
    }
  })
  vrm.update(0)
  const b = (k) => vrm.humanoid.getRawBoneNode(k)
  b('leftUpperArm').rotation.z -= 1.28
  b('rightUpperArm').rotation.z += 1.28
  if (after && !plain) {
    if (name === 'kanamori')
      applyLook(root, {
        sun,
        skinSource: [0xfed1b2, 0xe59361],
        colors: { cheek: 0xff8859 },
        cheeks: [0.047, 1.609, 0.017, 0.01],
        blush: 0.235,
      })
    else applyCastLook(name, root, { sun })
  }
  return { root, vrm, b, em: vrm.expressionManager }
}
function dispose({ root }) {
  root.traverse((o) => {
    if (o.isMesh) {
      o.geometry.dispose()
      for (const m of [o.material].flat()) {
        m.map?.dispose()
        m.dispose()
      }
    }
  })
}
function camera(y, h, yaw, aspect, x = 0, z = 0.045, pitch = 0) {
  const d = 1.26,
    c = new T.PerspectiveCamera((360 / Math.PI) * Math.atan(h / 2 / d), aspect, 0.02, 12)
  const t = new T.Vector3(x, y, z)
  c.position.setFromSphericalCoords(d, T.MathUtils.degToRad(90 - pitch), T.MathUtils.degToRad(yaw)).add(t)
  c.lookAt(t)
  return c
}
function panel(w, h) {
  const s = document.createElement('canvas')
  s.width = w
  s.height = h
  const ctx = s.getContext('2d')
  return { ctx, save: (name) => window.save(name + '.jpg', s.toDataURL('image/jpeg', 0.965)) }
}
function label(ctx, x, y, title) {
  ctx.font = 'bold 18px sans-serif'
  ctx.fillStyle = '#172439'
  ctx.fillRect(x + 15, y + 15, ctx.measureText(title).width + 26, 32)
  ctx.fillStyle = '#ffffff'
  ctx.fillText(title, x + 28, y + 37)
}
export async function review([mode, ...names]) {
  const scene = new T.Scene(),
    r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const { sun } = await daylight(scene, r, 512)
  scene.background = new T.Color(0xd5dfea)
  if (mode === 'all') names = ['kanamori', ...Object.keys(cast)]
  const small = mode === 'hands' || mode === 'solo'
  const board = small
    ? panel(3 * 640, Math.ceil(names.length / 3) * (mode === 'solo' ? 710 : 490))
    : panel(5 * 480, 2 * 634)
  for (const [index, name] of names.entries()) {
    const [, v, eye] = cast[name] || ['', 2, 1.63]
    const h = name === 'priest' ? 0.438 : name === 'kowamote' ? 0.377 : 0.346
    const cy = eye + (name === 'priest' ? 0.064 : name === 'police' ? 0.026 : 0.012)
    const actors = []
    for (const a of ['all', 'try', 'back', 'plain', 'solo', 'hands'].includes(mode)
      ? [true]
      : [false, true])
      actors.push(await load(name, a, sun, mode === 'plain' || mode === 'solo'))
    if (mode === 'time') {
      await timing(r, scene, actors, name, eye)
    } else if (small) {
      const hand = mode === 'hands',
        w = 640,
        H = hand ? 490 : 710
      const x = (index % 3) * w,
        y = Math.floor(index / 3) * H
      const { root, b } = actors[0]
      let c = camera(cy, h, 18, w / H)
      if (hand) {
        b('leftUpperArm').rotation.z += 1.28
        const [cx, cy, span] =
          name === 'kowamote'
            ? [0.874, 1.551, 0.218]
            : name === 'tokuda'
              ? [0.641, 1.191, 0.17]
              : [0.671, 1.366, 0.183]
        c = camera(cy, span, 9, w / H, cx, 0.003, 67)
      }
      scene.add(root)
      r.setSize(w, H)
      r.render(scene, c)
      board.ctx.drawImage(r.domElement, x, y)
      label(board.ctx, x, y, name + '   v' + (v + 1))
      scene.remove(root)
    } else if (mode === 'all') {
      const w = 480,
        H = 634,
        x = (index % 5) * w,
        y = Math.floor(index / 5) * H
      const { root } = actors[0]
      scene.add(root)
      r.setSize(w, H)
      r.render(scene, camera(eye - 0.06, 0.739, index % 5 < 2 ? 18 : -18, w / H))
      board.ctx.drawImage(r.domElement, x, y)
      label(board.ctx, x, y, name + '   v' + (v + 1))
      scene.remove(root)
    } else {
      const test = actors.length === 1
      const w = test ? 700 : 816,
        H = test ? 804 : 936
      r.setSize(w, H)
      const shots =
        mode === 'back'
          ? [
              [cy, h, 143],
              [cy, h, 83],
            ]
          : [
              [cy, h, 33],
              [
                eye - (name === 'priest' ? 0.124 : 0.166),
                name === 'priest' ? 0.89 : name === 'kowamote' ? 0.886 : 0.786,
                -14,
              ],
              [eye - 0.013, 0.276, -9, { angry: 0.83, aa: 0.62 }],
            ]
      const s = panel(test ? w * shots.length : w * 2, test ? H : H * shots.length)
      for (const [j, [y, span, yaw, face = {}]] of shots.entries()) {
        const c = camera(y, span, yaw, w / H)
        for (const [i, { root, em }] of actors.entries()) {
          scene.add(root)
          em.resetValues()
          for (const [k, f] of Object.entries(face)) em.setValue(k, f)
          em.update()
          r.render(scene, c)
          const x = (test ? j : i) * w,
            top = test ? 0 : j * H
          s.ctx.drawImage(r.domElement, x, top)
          scene.remove(root)
          if (!test) label(s.ctx, x, top, name + '   v' + (v + i))
        }
      }
      await s.save(test ? 'test_' + name : name)
    }
    actors.forEach(dispose)
  }
  if (mode === 'all' || small) await board.save(mode)
}
async function timing(renderer, scene, actors, name, eye) {
  const width = 1080,
    height = 1920,
    frames = 30,
    warmup = 5
  renderer.setSize(width, height)
  scene.background = new T.Color(0xcbd5e1)
  const cam = new T.PerspectiveCamera(24, width / height, 0.04, 6)
  cam.position.set(0.18, eye - 0.01, 1.11)
  cam.lookAt(0, eye, 0.06)
  const ms = [[], []]
  const gl = renderer.getContext(),
    ext = gl.getExtension('WEBGL_debug_renderer_info')
  for (let f = -warmup; f < frames; f++)
    for (const i of f % 2 ? [1, 0] : [0, 1]) {
      const { root: actor, vrm } = actors[i]
      scene.add(actor)
      const em = vrm.expressionManager,
        head = actor.getObjectByName('head')
      const t = performance.now()
      head.rotation.y = 0.24 * Math.sin(0.16 * f)
      em.resetValues()
      em.setValue('aa', Math.abs(Math.sin(f * 0.35)) * 0.87)
      em.setValue('lookRight', 0.4 + 0.32 * Math.sin(0.14 * f))
      em.update()
      renderer.render(scene, cam)
      renderer.domElement.toDataURL('image/jpeg', 0.91)
      const dt = performance.now() - t
      if (f >= 0) ms[i].push(dt)
      scene.remove(actor)
    }
  const median = ms.map((a) => {
    const times = [...a].sort((x, y) => x - y)
    return (times[frames / 2] + times[frames / 2 - 1]) / 2
  })
  const ratio = median[1] / median[0]
  await window.save(name + '_time.json', {
    gpu: gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER),
    width,
    height,
    frames,
    warmup,
    median,
    ratio,
    ms,
  })
  console.log(JSON.stringify({ median, ratio }))
}
