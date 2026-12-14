import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from '/cpp_avatar/v3/player.mjs'
import { controls } from '/cars3d/rig.js'
import { belt } from '/cars3d/pose.js'
import { parking } from '/town3d/parking.js'
import { staffPlayer } from '/cpp_avatar/staff/player.mjs'
import { lens } from './lens.js'
import { stage } from './stage.js'
const V = (...p) => new T.Vector3(...p),
  json = (p) => fetch(p).then((r) => r.json())
const image = async (p) => {
  const i = new Image()
  i.src = '/draft4_r3/.work/art/' + p + '.png'
  await i.decode()
  return i
}
export async function build(w, revision = false) {
  const edit = revision ? '_b' : ''
  const h = Math.round((w * 16) / 9),
    y = Math.round((458 * w) / 1080),
    H = h - y
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: false })
  const gl = r.getContext()
  console.log(gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL))
  r.setSize(w, H, false)
  r.autoClear = false
  r.shadowMap.enabled = true
  r.shadowMap.autoUpdate = false
  r.shadowMap.type = T.PCFSoftShadowMap
  r.toneMapping = T.ACESFilmicToneMapping
  const views = [lens(r, w, H)],
    scene = new T.Scene(),
    cam = new T.PerspectiveCamera(45, w / H, 0.019, 190)
  const glb = (p) => new GLTFLoader().loadAsync(p).then((o) => o.scene)
  const vrm = (p) =>
    new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync('/cpp_avatar/' + p + '.vrm')
  const [
    town,
    van,
    mint,
    yellow,
    ma,
    ka,
    poses,
    seats,
    layout,
    hdr,
    moras,
    cuts,
    timing,
    art,
    sa,
    times,
    timer,
  ] = await Promise.all([
    glb('/town3d/out/town.glb'),
    ...['van', 'kei_mint'].map((k) => glb('/cars3d/out/' + k + '.glb')),
    glb('/town3d/out/kei_yellow_beginner.glb'),
    vrm('out/minase_v3'),
    vrm('kanamori/out/kanamori_v1'),
    json('/cpp_avatar/kanamori/out/poses.json'),
    json('/cars3d/out/seats.json'),
    json('/town3d/out/layout.json'),
    new HDRLoader().setDataType(T.FloatType).loadAsync('/town3d/out/day.hdr'),
    json('/draft4_r3/.work/mouth.json'),
    json('/draft4_r3/cuts' + edit + '.json'),
    json('/draft4_r3/captions.json'),
    Promise.all(
      [
        'title',
        'score0',
        'score1',
        'score2',
        ...Array.from({ length: 32 }, (_, i) => 'talk' + String(i).padStart(2, '0')),
      ].map(image),
    ),
    vrm('staff/out/staff_v1'),
    json('/draft4_r3/shots' + edit + '.json'),
    Promise.all(Array.from({ length: 63 }, (_, i) => image('timer_' + (i + 238)))),
  ])
  const parkingRoot = '/draft4_r3/town3d/out/'
  for (const [name, asset] of [
    ['Meter header', 'header'],
    ['Meter name', 'name'],
    ['Meter LCD', 'screen_input'],
  ]) {
    const tex = await new T.TextureLoader().loadAsync(parkingRoot + 'parking/' + asset + '.png')
    tex.flipY = false
    tex.colorSpace = T.SRGBColorSpace
    tex.anisotropy = 4
    town.traverse((o) => {
      if (o.material?.name !== name) return
      o.material.map = tex
      if (o.material.emissiveMap) o.material.emissiveMap = tex
    })
  }
  // Leave the café name in plain type, without the cup emblem.
  const clean = new Set()
  town.traverse((o) => {
    const m = o.material
    if (!m || clean.has(m)) return
    const rect = {
      Fascia: [75, 32, 325, 319, '#123c34'],
      'Window foil': [346, 0, 335, 291, null],
      Blade: [133, 43, 406, 419, '#fff3d4'],
    }[m.name]
    if (!rect) return
    clean.add(m)
    const src = m.map.image
    const panel = document.createElement('canvas')
    panel.width = src.width
    panel.height = src.height
    const pen = panel.getContext('2d')
    pen.drawImage(src, 0, 0)
    const [x, y, w, h, colour] = rect
    if (colour) {
      pen.fillStyle = colour
      pen.fillRect(x, y, w, h)
    } else pen.clearRect(x, y, w, h)
    m.map = m.map.clone()
    m.map.source = new T.Source(panel)
    m.map.needsUpdate = true
    if (m.emissiveMap) m.emissiveMap = m.map
  })
  const lot = parking(town, layout, parkingRoot)
  await lot.preload()
  for (const [i, sign] of layout.coinParking.signs.entries()) {
    const tex = await new T.TextureLoader().loadAsync('/draft4_r3/town3d/out/' + sign.file)
    tex.flipY = false
    tex.colorSpace = T.SRGBColorSpace
    tex.anisotropy = 8
    let found = false
    town.traverse((o) => {
      const m = o.material
      if (m?.name === (i ? 'Parking tariff' : 'Parking rule')) {
        m.map = tex
        if (m.emissiveMap) m.emissiveMap = tex
        found = true
      }
    })
    if (!found) throw Error(sign.node)
  }
  const staff = sa.scene
  const min = ma.scene,
    kan = ka.scene
  scene.add(town, van, mint, yellow, min, kan, staff)
  for (const root of [town, van, mint, yellow, min, kan, staff])
    root.traverse((o) => {
      if (!o.isMesh) return
      const m = o.material
      if (o.isSkinnedMesh) {
        o.frustumCulled = false
        m.toneMapped = false
        return
      }
      if (m.name === 'Day sky') {
        m.depthWrite = false
        m.fog = false
        o.renderOrder = -10
        return
      }
      if (m.transparent) {
        m.depthWrite = false
        m.forceSinglePass = true
      }
      o.castShadow = !m.transparent
      o.receiveShadow = true
      if (m.map) m.map.anisotropy = 4
    })
  // Keep a little headroom in the folds of the server's white cotton.
  const fabric = new Set()
  staff.traverse((o) => {
    const m = o.material
    if (!m || !/^(Tailoring|Two sided fabric)/.test(m.name) || fabric.has(m)) return
    fabric.add(m)
    m.color.multiplyScalar(0.85)
  })
  for (let a = hdr.image.data, i = 0; i < a.length; i++) a[i] = Math.min(a[i], 4)
  hdr.mapping = T.EquirectangularReflectionMapping
  scene.environment = hdr
  scene.environmentRotation.y = layout.sun.rotationY
  scene.environmentIntensity = 0.98
  scene.fog = new T.FogExp2(0xd7e8f3, 0.008)
  const sun = new T.DirectionalLight(0xfff2de, 3.28)
  sun.castShadow = true
  sun.shadow.mapSize.setScalar(w >= 540 ? 2048 : 1024)
  Object.assign(sun.shadow.camera, { near: 0.35, far: 88, left: -10, right: 10, top: 10, bottom: -10 })
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias = 0.016
  sun.shadow.bias = -0.00015
  sun.position
    .copy(
      V(...layout.sun.towards)
        .normalize()
        .multiplyScalar(42),
    )
    .add(V(0, 0, 3))
  sun.target.position.z = 3
  scene.add(sun, sun.target, new T.HemisphereLight(0xd2e5ff, 0xffdeb6, 0.49))
  const strap = belt(seats.cars.van, true)
  van.add(strap)
  const shot = stage({
    revision,
    scene,
    town,
    van,
    yellow,
    mint,
    kan,
    min,
    K: ka.userData.vrm,
    M: ma.userData.vrm,
    player: minasePlayer(ma),
    staff,
    service: staffPlayer(sa),
    F: sa.userData.vrm,
    mintCar: controls(mint),
    mintSeat: seats.cars.kei_mint,
    lot,
    times,
    poses: poses.poses,
    seat: seats.cars.van,
    layout,
    moras,
    car: controls(van),
    wait: controls(yellow),
    strap,
  })
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false })
  ctx.imageSmoothingQuality = 'high'
  const stamp = (index, x, y) => ctx.drawImage(art[index], x, y)
  const timerStart = timing.find((line) => line.n === 14).start
  const caches = []
  return async (t) => {
    const extra = t >= 60
    const id = extra ? 6 : cuts.findIndex((a) => a > t),
      s = extra ? t - 60 : t - cuts[id - 1],
      u = s / (cuts[id] - cuts[id - 1])
    let name = extra ? 'returnMint' : Object.keys(times)[id - 1]
    const lcd =
      name === 'meter'
        ? s < (revision ? 0.63 : 0.74)
          ? '3'
          : '4'
        : t >= times.slump + (revision ? 1.43 : 1.03)
          ? 'thanks'
          : name === 'slump'
            ? '4'
            : 'input'
    await lot.display(lcd)
    const split = name === 'release'
    for (let j = 0; j < (split ? 2 : 1); j++) {
      if (j) name = 'release4'
      const {
        near = 0.019,
        p,
        q,
        f,
        yc = 0.48,
        focus = false,
        dynamic = [],
        zoom = 1 + 0.064 * u,
        pan = 0,
        tilt = 0,
        exp = 1.14,
      } = shot(name, t, s, u)
      const angle = name + lcd
      // Each half of the dual release shot retains its own color and depth buffer.
      const optics = views[j] ?? (views[j] = lens(r, w, H))
      const fresh = caches[j] !== angle
      if (fresh || split) {
        cam.near = near
        cam.position.fromArray(p)
        cam.lookAt(...q)
        cam.fov = f
        cam.updateProjectionMatrix()
        cam.projectionMatrix.elements[9] = 2 * yc - 1
        cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
      }
      if (fresh) {
        scene.traverse((o) => {
          if (o.isMesh || o.isLight) o.layers.set(0)
        })
        for (const root of dynamic) root.traverse((o) => o.layers.set(1))
        scene.traverse((o) => {
          if (o.isLight) o.layers.enable(1)
        })
        cam.layers.set(0)
        sun.shadow.camera.layers.set(0)
        // Both speakers stand in place here. Bake a contact shadow from
        // their actual silhouettes while their expressions and hands animate.
        if (name === 'rant') {
          sun.shadow.camera.layers.enable(1)
          for (const actor of [kan, min])
            actor.traverse((o) => {
              if (o.isSkinnedMesh) o.castShadow = true
            })
        }
        r.shadowMap.needsUpdate = true
        r.toneMappingExposure = exp
        optics.bake(scene, cam, focus ? cam.position.distanceTo(V(...q)) : 0)
        caches[j] = angle
        cam.layers.set(1)
      }
      if (dynamic.length || fresh) {
        optics.draw(scene, cam)
      }
      if (gl.isContextLost()) throw Error('WebGL context lost')
      if (split) {
        ctx.drawImage(r.domElement, 0, H * 0.25, w, H * 0.5, 0, y + j * H * 0.5, w, H * 0.5)
        if (j) {
          ctx.fillStyle = '#fff'
          ctx.fillRect(0, y + H * 0.5 - 2, w, 4)
        }
      } else
        ctx.drawImage(
          r.domElement,
          w * ((1 - zoom) * 0.5 + pan),
          y + H * ((1 - zoom) * yc + tilt),
          w * zoom,
          H * zoom,
        )
    }
    ctx.save()
    ctx.scale(w / 1080, w / 1080)
    stamp(0, 0, 0)
    const index = timing.findIndex((a) => a.start <= t && t < a.end)
    if (index >= 0) {
      const line = timing[index]
      ctx.globalAlpha = Math.min(1, (t - line.start + 1 / 30) * 15, (line.end - t) * 10)
      if (line.reveal && t < line.reveal + 1 / 30) {
        stamp(4 + line.prefix, 0, 450)
        ctx.globalAlpha *= T.MathUtils.clamp((t - line.reveal + 1 / 30) * 15, 0, 1)
      }
      stamp(4 + index, 0, 450)
      ctx.globalAlpha = 1
    }
    if (t >= timerStart && t < times.lock3) {
      const clock =
        t < times.frozen
          ? 42 * T.MathUtils.smoothstep(t, timerStart + 0.15, times.frozen - 0.16)
          : 42 + 20 * T.MathUtils.smoothstep(t, times.frozen + 0.02, times.frozen + 0.61)
      ctx.drawImage(timer[Math.round(clock)], 598, 1650, 450, 219)
    }
    if (!extra && t >= times.tears + 1.46 && name !== 'line') {
      for (const [i, delay] of [1.46, 1.88, 2.3].entries()) {
        const dt = t - times.tears - delay
        if (dt < 0) continue
        const item = art[1 + i],
          scale = 1 + (i === 1 ? 0.045 : 0.14) * (1 - T.MathUtils.smoothstep(dt, 0, 0.125))
        const cy = 1340 + i * 196
        ctx.drawImage(
          item,
          (1080 - item.width * scale) / 2,
          cy - (item.height * scale) / 2,
          item.width * scale,
          item.height * scale,
        )
      }
    }
    ctx.restore()
    return canvas.toDataURL('image/jpeg', 0.97).split(',')[1]
  }
}
