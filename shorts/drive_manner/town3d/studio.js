import { lotStage } from './parking_stage.js'
import * as T from 'three'
import { lens } from '/lens.js'
import { sunDisk } from '/penumbra.js'
import { RectAreaLightUniformsLib } from '/examples/jsm/lights/RectAreaLightUniformsLib.js'
import { GLTFLoader } from '/examples/jsm/loaders/GLTFLoader.js'
import { HDRLoader } from '/examples/jsm/loaders/HDRLoader.js'
export async function studio(layout, final) {
  sunDisk(final)
  const renderer = new T.WebGLRenderer({
    antialias: true,
    preserveDrawingBuffer: true,
    alpha: false,
    powerPreference: 'high-performance',
  })
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.06
  const world = new T.Scene()
  world.background = new T.Color(0xadd9ed)
  const [town, hdr] = await Promise.all([
    new GLTFLoader().loadAsync('/town.glb'),
    new HDRLoader().setDataType(T.FloatType).loadAsync('/env.hdr'),
  ])
  // The key light below supplies the sun disk, retain diffuse sky & ground radiance.
  const a = hdr.image.data
  for (let i = 0; i < a.length; i++) a[i] = Math.min(a[i], 4)
  hdr.mapping = T.EquirectangularReflectionMapping
  world.environment = hdr
  world.environmentRotation.y = layout.sun.rotationY
  world.environmentIntensity = 0.942
  world.fog = new T.FogExp2(0xd7e8f3, 0.0095)
  world.add(town.scene)
  const stage = lotStage(layout, town.scene, world)
  const mats = new Set()
  town.scene.traverse((obj) => {
    if (!obj.isMesh) return
    const m = obj.material
    if (m.name === 'Day sky') {
      m.fog = false
      m.toneMapped = false
      m.depthWrite = false
      obj.renderOrder = -10
      return
    }
    obj.castShadow = !m.transparent
    if (m.name === 'Contact') {
      m.depthWrite = false
      obj.renderOrder = -1
    }
    obj.receiveShadow = true
    if (m.transparent) {
      m.depthWrite = false
      m.forceSinglePass = true
    }
    if (!mats.has(m)) {
      mats.add(m)
      if (m.map) m.map.anisotropy = final ? 8 : 4
      if (m.normalMap) m.normalMap.anisotropy = final ? 4 : 2
    }
  })
  const sun = new T.DirectionalLight(0xfff2de, 3.15)
  sun.castShadow = true
  sun.shadow.mapSize.setScalar(final ? 4096 : 2048)
  sun.shadow.camera.near = 0.35
  sun.shadow.camera.far = 87
  const dir = new T.Vector3(...layout.sun.towards).normalize()
  world.add(sun, sun.target)
  world.add(new T.HemisphereLight(0xd2e5ff, 0xffdeb6, 0.4))
  const output = lens(renderer, final)
  RectAreaLightUniformsLib.init()
  function rect(color, p, q, intensity, w, h) {
    const l = new T.RectAreaLight(color, intensity, w, h)
    l.position.set(...p)
    l.lookAt(...q)
    world.add(l)
  }
  rect(0xfff2dc, [1.93, 2.06, -0.298], [2.28, 1, -1.44], 3.04, 1.44, 1.37)
  rect(
    0xffce8b,
    [-2.09, 1.494, -2.568],
    [-2.09, 0.852, -2.731],
    7.5,
    1.58,
    0.048
  )
  // Reflection probes: the shop front reflects this street, the spoon reflects the room.
  function probe(p, near, skip, n) {
    const cube = new T.WebGLCubeRenderTarget(n, {
      type: T.HalfFloatType,
      generateMipmaps: true,
      minFilter: T.LinearMipmapLinearFilter,
    })
    const cam = new T.CubeCamera(near, 185, cube)
    cam.position.set(...p)
    for (const o of skip) o.visible = false
    cam.update(renderer, world)
    for (const o of skip) o.visible = true
    return cube.texture
  }
  const materialByName = (key) => [...mats].find((m) => m.name === key)
  let glints, localMap, actors
  function reflect(materials, env, intensity) {
    for (const name of materials) {
      const m = materialByName(name)
      if (!m) continue
      m.envMap = env
      m.envMapIntensity = intensity
      m.needsUpdate = true
    }
  }
  return async function capture(key, w, h, scale = 1, ext = 'png') {
    const v = layout.cameras[key]
    if (v.cast && !actors) {
      actors = await cast(layout.actors)
      world.add(actors)
    }
    if (actors) actors.visible = !!v.cast
    const camera = new T.PerspectiveCamera(
      v.verticalFov,
      w / h,
      v.near || 0.036,
      190
    )
    camera.position.fromArray(v.position)
    camera.lookAt(...v.target)
    const radius =
      v.shadowRadius ||
      { overview: 22, aerial: 22, facade: 17, entrance: 6, notice: 4, line: 4 }[
        key
      ] ||
      12
    const centre = new T.Vector3(...v.target)
    sun.position.copy(centre).addScaledVector(dir, 42)
    sun.target.position.copy(centre)
    Object.assign(sun.shadow.camera, {
      left: -radius,
      right: radius,
      bottom: -radius,
      top: radius,
    })
    sun.shadow.camera.updateProjectionMatrix()
    sun.shadow.radius = radius
    sun.shadow.bias = -0.000012 - radius * 0.000003
    sun.shadow.normalBias = 0.0012 + radius * 0.00068
    town.scene
      .getObjectByName('Dessert')
      .position.fromArray(
        v.served ? layout.dessert.served : layout.dessert.case
      )
    town.scene.getObjectByName('Last_card').rotation.y = v.served ? Math.PI : 0
    if (!glints) {
      const hidden = [...mats].filter((m) => m.transparent)
      if (actors?.visible) hidden.push(actors)
      sun.position.copy(dir).multiplyScalar(42)
      sun.target.position.set(0, 0, 0)
      Object.assign(sun.shadow.camera, {
        left: -21,
        right: 21,
        bottom: -21,
        top: 21,
      })
      sun.shadow.camera.updateProjectionMatrix()
      const keep = [sun.shadow.bias, sun.shadow.normalBias, sun.shadow.radius]
      Object.assign(sun.shadow, {
        bias: -0.00008,
        normalBias: 0.016,
        radius: 21,
      })
      sun.shadow.autoUpdate = false
      sun.shadow.needsUpdate = true
      glints = probe([0, 1.778, 0.107], 0.14, hidden, final ? 256 : 128)
      reflect(['Glass'], glints, 2.85)
      materialByName('Glass').opacity = 0.235
      localMap = probe(
        [2.692, 1.094, -1.378],
        0.09,
        [town.scene.getObjectByName('Dessert'), ...hidden],
        final ? 256 : 128
      )
      reflect(
        [
          'Spoon silver',
          'Whipped',
          'Cherry',
          'Custard',
          'Syrup',
          'Porcelain',
          'Leather',
          'Milk',
          'Coffee drink',
          'CaseGlass',
        ],
        localMap,
        0.97
      )
      ;[sun.shadow.bias, sun.shadow.normalBias, sun.shadow.radius] = keep
      sun.shadow.autoUpdate = true
      Object.assign(sun.shadow.camera, {
        left: -radius,
        right: radius,
        bottom: -radius,
        top: radius,
      })
      sun.shadow.camera.updateProjectionMatrix()
      sun.position.copy(centre).addScaledVector(dir, 42)
      sun.target.position.copy(centre)
    }
    await stage(v)
    const W = Math.round(w * scale),
      H = Math.round(h * scale)
    renderer.setSize(W, H)
    output(world, camera, v, W, H)
    let result = renderer.domElement
    if (scale !== 1) {
      const buf = document.createElement('canvas')
      buf.width = w
      buf.height = h
      const ctx = buf.getContext('2d', { alpha: false })
      ctx.imageSmoothingQuality = 'high'
      ctx.drawImage(result, 0, 0, w, h)
      result = buf
    }
    if (renderer.getContext().isContextLost())
      throw Error('Lost WebGL while rendering ' + key)
    return result
      .toDataURL(ext === 'png' ? 'image/png' : 'image/jpeg', 0.963)
      .split(',')[1]
  }
}
async function cast(specs) {
  const { VRMLoaderPlugin } = await import('/vrm.js')
  const loader = new GLTFLoader()
  loader.register((parser) => new VRMLoaderPlugin(parser))
  const group = new T.Group()
  const rad = Math.PI / 180
  for (const [name, info] of Object.entries(specs)) {
    const gltf = await loader.loadAsync('/' + name + '.vrm')
    const vrm = gltf.userData.vrm
    if (!vrm) throw new Error('Missing VRM model ' + name)
    const body = vrm.scene
    const rot = (k, x, y, z) =>
      vrm.humanoid
        .getNormalizedBoneNode(k)
        .rotation.set(x * rad, y * rad, z * rad)
    const node = (k) => vrm.humanoid.getNormalizedBoneNode(k)
    if (name === 'kanamori') {
      const { poses } = await (await fetch('/kanamori.json')).json()
      for (const [k, v] of Object.entries(poses.stand.bones))
        node(k).quaternion.fromArray(v.rotation)
      rot('neck', 2, -7, 0)
      rot('head', 4, -14, -3)
      vrm.expressionManager.setValue('happy', 0.26)
    } else {
      const { minasePlayer } = await import('/player.js')
      minasePlayer(gltf).seek('Notice', 0.77)
    }
    body.rotation.y = info.yaw * rad
    body.position.fromArray(info.position)
    body.traverse((o) => {
      if (!o.isMesh) return
      o.castShadow = o.material.name !== 'Contour'
      o.frustumCulled = false
    })
    if (name === 'kanamori')
      for (let i = 0; i < 35; i++) {
        vrm.update(1 / 60)
        body.updateMatrixWorld(true)
      }
    const box = new T.Box3().setFromObject(body, true)
    const h = box.max.y - box.min.y
    if (!(h > 1.55 && h < 1.94)) throw Error('Scale check failed for ' + name)
    body.position.y += info.position[1] - box.min.y
    body.updateMatrixWorld(true)
    console.log(
      name +
        ' posed height ' +
        h.toFixed(4) +
        ' m, root offset ' +
        body.position.y.toFixed(5) +
        ' m'
    )
    group.add(body)
  }
  return group
}
