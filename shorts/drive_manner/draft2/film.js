import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from '/cpp_avatar/v3/player.mjs'
import { controls } from '/cars3d/rig.js'
import { belt } from '/cars3d/pose.js'
import { lens } from './lens.js'
import { stage } from './stage.js'
const V = (...p) => new T.Vector3(...p),
  json = (p) => fetch(p).then((r) => r.json())
const image = async (p) => {
  const i = new Image()
  i.src = '/overlays/' + p + '.png'
  await i.decode()
  return i
}
export async function build(w) {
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
  const optics = lens(r, w, H),
    scene = new T.Scene(),
    cam = new T.PerspectiveCamera(45, w / H, 0.019, 190)
  const glb = (p) => new GLTFLoader().loadAsync(p).then((o) => o.scene)
  const vrm = (p) =>
    new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync('/cpp_avatar/' + p + '.vrm')
  const [town, van, mint, yellow, ma, ka, poses, seats, layout, hdr, moras, cuts, timing, art] =
    await Promise.all([
      glb('/town3d/out/town.glb'),
      ...['van', 'kei_mint', 'kei_yellow'].map((k) => glb('/cars3d/out/' + k + '.glb')),
      vrm('out/minase_v3'),
      vrm('kanamori/out/kanamori_v1'),
      json('/cpp_avatar/kanamori/out/poses.json'),
      json('/cars3d/out/seats.json'),
      json('/town3d/out/layout.json'),
      new HDRLoader().setDataType(T.FloatType).loadAsync('/town3d/out/day.hdr'),
      json('/draft2/moras.json'),
      json('/draft2/cuts.json'),
      json('/audio/timing.json'),
      Promise.all(
        [
          'title',
          'score0',
          'score1',
          ...Array.from({ length: 19 }, (_, i) => 'talk' + String(i).padStart(2, '0')),
        ].map(image),
      ),
    ])
  const min = ma.scene,
    kan = ka.scene
  scene.add(town, van, mint, yellow, min, kan)
  for (const root of [town, van, mint, yellow, min, kan])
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
  let cached = -1
  return (t) => {
    const id = cuts.findIndex((a) => a > t),
      s = t - cuts[id - 1],
      u = s / (cuts[id] - cuts[id - 1])
    const {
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
    } = shot(id, t, s, u)
    const angle = id === 10 && s < 0.71 ? 100 : id
    const fresh = cached !== angle
    if (fresh) {
      cam.near = [23, 24].includes(id) ? 0.42 : 0.019
      cam.position.fromArray(p)
      cam.lookAt(...q)
      cam.fov = f
      cam.updateProjectionMatrix()
      cam.projectionMatrix.elements[9] = 2 * yc - 1
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
      scene.traverse((o) => {
        if (o.isMesh || o.isLight) o.layers.set(0)
      })
      for (const root of dynamic) root.traverse((o) => o.layers.set(1))
      scene.traverse((o) => {
        if (o.isLight) o.layers.enable(1)
      })
      cam.layers.set(0)
      sun.shadow.camera.layers.set(0)
      r.shadowMap.needsUpdate = true
      r.toneMappingExposure = exp
      optics.bake(scene, cam, focus ? cam.position.distanceTo(V(...q)) : 0)
      cached = angle
      cam.layers.set(1)
    }
    if (dynamic.length || fresh) {
      optics.draw(scene, cam)
    }
    if (gl.isContextLost()) throw Error('WebGL context lost')
    ctx.drawImage(
      r.domElement,
      w * ((1 - zoom) * 0.5 + pan),
      y + H * ((1 - zoom) * yc + tilt),
      w * zoom,
      H * zoom,
    )
    ctx.save()
    ctx.scale(w / 1080, w / 1080)
    stamp(0, 0, 0)
    const index = timing.findIndex((a) => a.start <= t && t < a.end)
    if (index >= 0) stamp(3 + index, 0, 450)
    if (t >= 47.28) stamp(1, 66, 1383)
    if (t >= 48.54) stamp(2, 168, 1604)
    ctx.restore()
    return canvas.toDataURL('image/jpeg', 0.97).split(',')[1]
  }
}
