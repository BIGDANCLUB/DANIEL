import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { daylight, loadModel } from '../../highway3d/studio.mjs'
import { belt } from '../../cars3d/pose.js'
import { applyLook } from './look.mjs'

function kanamoriLook(sun) {
  return {
    sun,
    skinSource: [0xfed1b2, 0xe59361],
    colors: { skinBase: 0xfed1b2, skinShadow: 0xe59361, cheek: 0xff8859 },
    cheeks: [0.047, 1.609, 0.017, 0.010],
    blush: 0.235,
  }
}

const upper = { yaw: -17, h: 0.73, y: 1.47, pose: 'stand' }
const shots = {
  front: {},
  angle: { yaw: 35 },
  side: { yaw: 90, z: 0.006, h: 0.369 },
  upper,
  upper_left: { ...upper, reverse: true },
  hand: { h: 0.327, x: 0.751, y: 1.415, z: 0, pitch: 64 },
  drive: { h: 0.78, x: -0.438, y: 1.305, z: 0.32, yaw: 19, pitch: 9, pose: 'drive', distance: 1 },
  cabin: {
    h: 0.64,
    x: -0.438,
    y: 1.358,
    z: 0.29,
    yaw: 0,
    pitch: 10,
    pose: 'drive',
    distance: 0.83,
    face: { happy: 0.55, angry: 0.35 },
  },
  angry: { face: { angry: 1 } },
  shout: { face: { surprised: 0.89, aa: 0.48 }, yaw: 12 },
  smirk: { face: { happy: 1, lookDown: 0.78 }, pitch: -9, yaw: -21 },
  cry: { face: { sad: 1 }, yaw: 15 },
  detail: { h: 0.197, y: 1.602, z: 0.105, yaw: 17 },
  back: { yaw: 151 },
  plain: { yaw: 35, plain: true },
  light_left: { reverse: true },
  full: { pose: 'stand', y: 0.915, h: 1.92, distance: 3.4, yaw: 14 },
}
const url = (p) => new URL(p, import.meta.url)
export async function review(args) {
  const { poses } = await (await fetch(url('../kanamori/out/poses.json'))).json()
  if (args[0] === 'motion') return (await import('./motion.mjs')).motion(poses)
  const scene = new T.Scene(),
    renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
  const { sun } = await daylight(scene, renderer, 512)
  const sky = scene.background
  if (args[0] === 'pair') return pair(scene, renderer, sun)
  const actors = []
  for (const path of ['../kanamori/out/kanamori_v2.vrm', 'out/kanamori_v3.vrm']) {
    const gltf = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(url(path).href)
    const { vrm } = gltf.userData,
      actor = gltf.scene
    actor.traverse((o) => {
      if (!o.isMesh) return
      o.frustumCulled = false
      o.material.toneMapped = false
    })
    vrm.update(0)
    const rest = []
    actor.traverse((o) => {
      if (o.isBone) rest.push([o, o.quaternion.clone()])
    })
    actors.push({ actor, vrm, rest })
  }
  if (args[0] === 'time') return timing(renderer, scene, actors, sun, poses)
  let van, spec
  const writeThumb = args[0] === 'thumb'
  const names = writeThumb ? ['front'] : args.length ? args : Object.keys(shots)
  if (names.some((k) => shots[k].pose === 'drive')) {
    van = (await loadModel('../cars3d/out/van.glb')).scene
    spec = (await (await fetch(url('../../cars3d/out/seats.json'))).json()).cars.van
    van.add(belt(spec, true))
    scene.add(van)
  }
  const w = 840,
    h = 960
  renderer.setSize(w, h)
  const sheet = document.createElement('canvas')
  sheet.width = 2 * w
  sheet.height = h
  const ctx = sheet.getContext('2d')
  const sunlight = sun.position.clone()
  for (const name of names.sort((a, b) => Number(!shots[a]?.plain) - Number(!shots[b]?.plain))) {
    const {
      x = 0,
      y = 1.65,
      z = 0.043,
      h: span = 0.345,
      yaw = 0,
      pitch = 0,
      pose,
      face = {},
      distance = 1.14,
      plain,
    } = shots[name]
    sun.position.copy(sunlight)
    if (shots[name].reverse) sun.position.x *= -1
    const cam = new T.PerspectiveCamera(
      (360 / Math.PI) * Math.atan((0.5 * span) / distance),
      w / h,
      0.02,
      50,
    )
    const target = new T.Vector3(x, y, z)
    cam.position
      .setFromSphericalCoords(distance, T.MathUtils.degToRad(90 - pitch), T.MathUtils.degToRad(yaw))
      .add(target)
    cam.lookAt(target)
    if (van) van.visible = pose === 'drive'
    scene.background = pose === 'drive' ? sky : new T.Color(0xcbd5e1)
    for (const [i, entry] of actors.entries()) {
      const { actor, vrm, rest } = entry
      if (i && !plain && !entry.look) entry.look = applyLook(actor, kanamoriLook(sun))
      scene.add(actor)
      actor.position.set(0, 0, 0)
      for (const [o, q] of rest) o.quaternion.copy(q)
      if (pose)
        for (const [k, p] of Object.entries(poses[pose].bones))
          actor.getObjectByName(k).quaternion.fromArray(p.rotation)
      if (pose === 'drive')
        actor.position.fromArray(spec.driver_hip).sub(actor.getObjectByName('hips').position)
      const em = vrm.expressionManager
      em.resetValues()
      for (const [k, v] of Object.entries(face)) em.setValue(k, v)
      em.update()
      renderer.render(scene, cam)
      ctx.drawImage(renderer.domElement, i * w, 0)
      if (writeThumb && i) {
        const thumb = document.createElement('canvas')
        thumb.width = thumb.height = 512
        thumb.getContext('2d').drawImage(renderer.domElement, 0, 42, 840, 840, 0, 0, 512, 512)
        await window.save('thumb.png', thumb.toDataURL())
      }
      ctx.font = 'bold 23px sans-serif'
      ctx.fillStyle = '#122037'
      ctx.fillRect(i * w + 15, 15, 55, 36)
      ctx.fillStyle = '#ffffff'
      ctx.fillText('v' + (i + 2), i * w + 29, 41)
      scene.remove(actor)
    }
    await window.save(name + '.jpg', sheet.toDataURL('image/jpeg', 0.966))
  }
}

async function timing(renderer, scene, actors, sun, poses) {
  const width = 1080,
    height = 1920,
    frames = 30,
    warmup = 5
  renderer.setSize(width, height)
  scene.background = new T.Color(0xcbd5e1)
  const cam = new T.PerspectiveCamera(24, width / height, 0.04, 6)
  cam.position.set(0.18, 1.613, 1.11)
  cam.lookAt(0, 1.619, 0.06)
  applyLook(actors[1].actor, kanamoriLook(sun))
  const ms = [[], []]
  for (const { actor } of actors)
    for (const [k, p] of Object.entries(poses.stand.bones))
      actor.getObjectByName(k).quaternion.fromArray(p.rotation)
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
  await window.save('timing.json', {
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

// A second reference using the approved Minase asset and its own shader.
// Render separately, keeping focal length, camera distance and scale fixed.
async function pair(scene, renderer, sun) {
  const { applyLook: minaseLook } = await import('../v8/look/look.mjs')
  const w = 688,
    h = 880,
    span = 0.393,
    distance = 1.18
  renderer.setSize(w, h)
  const sheet = document.createElement('canvas')
  sheet.width = w * 2
  sheet.height = h
  const ctx = sheet.getContext('2d')
  scene.background = new T.Color(0xcbd5e1)
  for (const [i, path] of ['../out/minase_v8.vrm', 'out/kanamori_v3.vrm'].entries()) {
    const gltf = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(url(path).href)
    const actor = gltf.scene
    gltf.userData.vrm.update(0)
    actor.traverse((o) => {
      if (o.isMesh) o.frustumCulled = false
    })
    if (i) {
      actor.traverse((o) => {
        if (o.isMesh) for (const m of [o.material].flat()) m.toneMapped = false
      })
      applyLook(actor, kanamoriLook(sun))
    } else {
      // minase8.mjs adds a key light and cabin fill even at noon.
      const { light } = minaseLook(actor)
      light.uScene.value = 0.2
      light.uRing.value = 1.4
      light.uBlush.value = 1.7
      light.uKeyC.value.set(1.62, 1.33, 1.14)
      light.uAmb.value.set(0.74, 0.62, 0.6)
      light.uKeyD.value.set(-0.55, 0.85, 0.9).normalize()
    }
    const cam = new T.PerspectiveCamera(
      (360 / Math.PI) * Math.atan((0.5 * span) / distance),
      w / h,
      0.04,
      6,
    )
    const target = new T.Vector3(0, i ? 1.63 : 1.51, 0.045)
    cam.position.setFromSphericalCoords(distance, Math.PI / 2, (i ? 1 : -1) * 0.32).add(target)
    cam.lookAt(target)
    scene.add(actor)
    renderer.render(scene, cam)
    ctx.drawImage(renderer.domElement, w * i, 0)
    scene.remove(actor)
    actor.traverse((o) => {
      if (!o.isMesh) return
      o.geometry.dispose()
      for (const m of [o.material].flat()) {
        m.map?.dispose()
        m.dispose()
      }
    })
  }
  await window.save('minase.jpg', sheet.toDataURL('image/jpeg', 0.965))
}
