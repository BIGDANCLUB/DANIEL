import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { daylight, loadModel } from '../../highway3d/studio.mjs'
import { galmomPlayer } from '../galmom/player.mjs'
import { wagonRig } from '../../wagon3d/rig.mjs'
import { props } from '../galmom/set.mjs'
import { kimonoKirara } from '../kimono_kirara/kimono.mjs'
import { applyLook as kanamori } from '../kanamori_v3/look.mjs'
import { applyLook } from './look.mjs'

const shots = {
  plain: { yaw: 32, plain: true },
  kimono_plain: { yaw: 32, h: 0.589, y: 1.439, kimono: true, plain: true },
  front: {},
  angle: { yaw: 32 },
  side: { yaw: 90, z: 0, h: 0.487 },
  back: { yaw: 180, z: -0.03 },
  detail: { yaw: -14, h: 0.182, y: 1.355, z: 0.1 },
  upper: { yaw: -13, h: 0.89, y: 1.204 },
  hand: { x: 0.633, y: 1.19, z: -0.015, pitch: 67, h: 0.23 },
  drive: { drive: true },
  blink: { face: { blink: 1 } },
  angry: { face: { angry: 1 } },
  shout: { yaw: 11, face: { rant: 1 } },
  surprised: { yaw: -12, face: { surprised: 1 } },
  smirk: { yaw: 16, face: { happy: 0.65, lookDown: 0.39 }, pitch: -6 },
  kimono_angle: { yaw: 32, h: 0.589, y: 1.439, kimono: true },
  kimono_upper: { yaw: -13, h: 0.94, y: 1.244, kimono: true },
  kanamori: { yaw: 18, pair: true },
}
async function asset(path) {
  const model = await new GLTFLoader()
    .register((p) => new VRMLoaderPlugin(p))
    .loadAsync(new URL(path, import.meta.url).href)
  model.scene.traverse((o) => {
    if (o.isMesh) {
      o.frustumCulled = false
      o.material.toneMapped = false
    }
  })
  return model
}
async function actors(kimono) {
  if (kimono) {
    const first = await kimonoKirara()
    await window.useKimonoV2()
    return [first, await kimonoKirara()]
  }
  const list = []
  for (const path of ['../galmom/out/galmom_v1.vrm', 'out/galmom_v2.vrm']) {
    const model = await asset(path)
    list.push({ actor: model.scene, ...galmomPlayer(model) })
  }
  return list
}
function stand(vrm, face, hand) {
  const { humanoid, expressionManager: em } = vrm
  humanoid.resetNormalizedPose()
  if (!hand)
    for (const s of [-1, 1]) {
      const bone = (k) => humanoid.getNormalizedBoneNode((s > 0 ? 'left' : 'right') + k)
      bone('UpperArm').rotation.z = -s * 1.32
      bone('LowerArm').rotation.set(-0.076, 0, -s * 0.014)
      bone('Hand').rotation.set(-0.36 * s, -s * 0.048, -s * 0.04)
    }
  em.resetValues()
  for (const [k, v] of Object.entries(face)) em.setValue(k, v)
  vrm.update(0)
}
function lens(shot, w, h) {
  const { x = 0, y = 1.391, z = 0.038, h: span = 0.492, yaw = 0, pitch = 0, distance = 1.32 } = shot
  const cam = new T.PerspectiveCamera((360 / Math.PI) * Math.atan((0.5 * span) / distance), w / h, 0.014, 50)
  const target = new T.Vector3(x, y, z)
  cam.position
    .setFromSphericalCoords(distance, T.MathUtils.degToRad(90 - pitch), T.MathUtils.degToRad(yaw))
    .add(target)
  cam.lookAt(target)
  if (shot.drive) {
    cam.position.set(0.35, 1.3, 0.571)
    cam.lookAt(-0.36, 1.18, 0.215)
    cam.fov = 48
    cam.updateProjectionMatrix()
  }
  return cam
}
export async function review(args) {
  if (args[0] === 'motion') return (await import('./motion.mjs')).test(actors)
  const scene = new T.Scene(),
    renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const { sun } = await daylight(scene, renderer, 512)
  const sky = scene.background,
    bg = new T.Color(0xcbd5e1)
  scene.background = bg
  const thumb = args[0] === 'thumb'
  const w = 900,
    h = 1024
  const names = thumb ? ['front', 'kimono_angle'] : args.length ? args : Object.keys(shots)
  for (const kimono of [false, true]) {
    if (args[0] === 'time') {
      await timing(renderer, scene, await actors(kimono), sun, kimono)
      continue
    }
    const group = names
      .filter((n) => !!shots[n].kimono === kimono)
      .sort((a, b) => Number(!shots[a].plain) - Number(!shots[b].plain))
    if (!group.length) continue
    const list = await actors(kimono)
    const sheet = document.createElement('canvas')
    sheet.width = w * 2
    sheet.height = h
    const ctx = sheet.getContext('2d')
    renderer.setSize(w, h)
    for (const name of group) {
      const shot = shots[name]
      let car, rig, set
      if (shot.drive) {
        car = (await loadModel('../wagon3d/out/galmom_wagon.glb')).scene
        scene.add(car)
        rig = wagonRig(car)
        set = props(scene)
      }
      scene.background = shot.drive ? sky : bg
      for (let i = 0; i < 2; i++) {
        let entry = list[i]
        if (shot.pair && !i) {
          const model = await asset('../kanamori_v3/out/kanamori_v3.vrm')
          entry = { actor: model.scene, vrm: model.userData.vrm }
          kanamori(entry.actor, {
            sun,
            skinSource: [0xfed1b2, 0xe59361],
            colors: { cheek: 0xff8859 },
            cheeks: [0.047, 1.609, 0.017, 0.01],
            blush: 0.235,
          })
        }
        const { actor, vrm } = entry
        scene.add(actor)
        if (i && !shot.plain && !entry.look) entry.look = applyLook(actor, { sun })
        if (kimono) entry.pose('stand', shot.face)
        else if (shot.drive) {
          const state = entry.seek('Drive', 0.36)
          rig.door(state.door)
          rig.window(state.window)
          rig.steeringWheel(state.wheel)
          set(vrm, true, true, rig, false)
        } else stand(vrm, shot.face ?? {}, name === 'hand')
        renderer.render(scene, lens(shot.pair && !i ? { ...shot, yaw: -18, y: 1.63 } : shot, w, h))
        ctx.drawImage(renderer.domElement, i * w, 0)
        if (thumb && i) {
          const icon = document.createElement('canvas')
          icon.width = icon.height = 512
          icon.getContext('2d').drawImage(renderer.domElement, 0, kimono ? 8 : 42, w, w, 0, 0, 512, 512)
          await window.save(kimono ? 'kimono_thumb.png' : 'thumb.png', icon.toDataURL())
        }
        ctx.fillStyle = '#172338'
        ctx.fillRect(w * i + 16, 16, 56, 36)
        ctx.fillStyle = 'white'
        ctx.font = 'bold 24px sans-serif'
        ctx.fillText(i ? 'v2' : shot.pair ? 'v3' : 'v1', w * i + 29, 42)
        scene.remove(actor)
      }
      if (car) {
        scene.remove(car)
        set(null, false, false, rig, false)
      }
      if (!thumb) await window.save(name + '.jpg', sheet.toDataURL('image/jpeg', 0.972))
    }
  }
}
async function timing(renderer, scene, actors, sun, kimono) {
  const width = 1080,
    height = 1920,
    frames = 30,
    warmup = 5
  renderer.setSize(width, height)
  scene.background = new T.Color(0xcbd5e1)
  const cam = new T.PerspectiveCamera(24, width / height, 0.04, 6)
  cam.position.set(0.18, 1.379, 1.38)
  cam.lookAt(0, 1.378, 0.06)
  applyLook(actors[1].actor, { sun })
  const ms = [[], []]
  for (const entry of actors) if (!kimono) stand(entry.vrm, {}, false)
  const gl = renderer.getContext(),
    ext = gl.getExtension('WEBGL_debug_renderer_info')
  for (let f = -warmup; f < frames; f++)
    for (const i of f % 2 ? [1, 0] : [0, 1]) {
      const { actor, vrm } = actors[i]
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
  await window.save(kimono ? 'kimono_timing.json' : 'timing.json', {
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
  if (ratio > 1.3) throw Error('Over time budget')
}
