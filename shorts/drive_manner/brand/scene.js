import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from '/cpp_avatar/v3/player.mjs'
import { parking } from '/town3d/parking.js'

const v = (...a) => new T.Vector3(...a),
  rad = Math.PI / 180
const json = (path) => fetch(path).then((r) => r.json())
function contact(root, x, z, w, d, a) {
  const c = document.createElement('canvas')
  c.width = c.height = 256
  const g = c.getContext('2d')
  g.fillStyle = '#061122'
  g.filter = 'blur(14px)'
  g.beginPath()
  g.roundRect(31, 31, 194, 194, 43)
  g.fill()
  const m = new T.Mesh(
    new T.PlaneGeometry(w, d),
    new T.MeshBasicMaterial({
      map: new T.CanvasTexture(c),
      depthWrite: false,
      transparent: true,
      opacity: a,
      toneMapped: false,
    }),
  )
  m.rotation.x = -Math.PI / 2
  m.position.set(x, 0.005, z)
  root.add(m)
}

export async function build(proof) {
  const r = new T.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true })
  r.shadowMap.enabled = true
  r.shadowMap.type = T.PCFSoftShadowMap
  r.toneMapping = T.ACESFilmicToneMapping
  const scene = new T.Scene()
  const glb = (p) => new GLTFLoader().loadAsync(p + '.glb').then((g) => g.scene)
  const vrm = (p) =>
    new GLTFLoader().register((x) => new VRMLoaderPlugin(x)).loadAsync('/cpp_avatar/' + p + '.vrm')
  const [town, van, mint, yellow, ka, ma, poses, layout, hdr] = await Promise.all([
    glb('/town3d/out/town'),
    ...['van', 'kei_mint', 'kei_yellow'].map((k) => glb('/cars3d/out/' + k)),
    vrm('kanamori/out/kanamori_v1'),
    vrm('out/minase_v3'),
    json('/cpp_avatar/kanamori/out/poses.json'),
    json('/town3d/out/layout.json'),
    new HDRLoader().setDataType(T.FloatType).loadAsync('/town3d/out/day.hdr'),
  ])
  const K = ka.userData.vrm,
    M = ma.userData.vrm,
    player = minasePlayer(ma)
  const kan = K.scene,
    min = M.scene,
    world = new T.Group()
  scene.add(world, kan, min)
  world.add(town, van, mint, yellow)
  const lot = parking(town, layout, '/town3d/out/')
  for (const id of [3, 4]) lot.lift(id, 1)
  const plain = {
    Fascia: 0x154549,
    Blade: 0x185055,
    Chalkboard: 0x213834,
    Flowers: 0x2c627b,
    Bakery: 0xc26d44,
    Carriage: 0x465a6d,
    'Parking rule': 0x155057,
    'Parking tariff': 0x155057,
  }
  scene.traverse((o) => {
    if (!o.isMesh) return
    const m = o.material
    if (o.isSkinnedMesh) {
      o.frustumCulled = false
      m.toneMapped = false
      o.castShadow = !m.transparent
      return
    }
    if (m.name === 'Day sky') {
      m.depthWrite = false
      m.fog = false
      o.renderOrder = -10
      return
    }
    if (m.name === 'Window foil') o.visible = false
    if (plain[m.name]) o.material = new T.MeshStandardMaterial({ color: plain[m.name], roughness: 0.58 })
    o.castShadow = !m.transparent
    o.receiveShadow = true
    if (m.transparent) {
      m.depthWrite = false
      m.forceSinglePass = true
    }
    if (m.map) m.map.anisotropy = 4
  })
  for (const car of [van, mint, yellow]) {
    const {
      size_m: [w, , d],
      wheels,
    } = car.getObjectByName('Car').userData
    contact(car, 0, 0, w * 1.45, d * 1.29, 0.8)
    for (const [x, , z] of Object.values(wheels.centers)) contact(car, x, z, 0.52, 0.6, 0.93)
  }
  const feet = new T.Group()
  world.add(feet)
  contact(feet, 0, 0, 1, 0.55, 0.49)
  for (let a = hdr.image.data, i = 0; i < a.length; i++) a[i] = Math.min(a[i], 4)
  hdr.mapping = T.EquirectangularReflectionMapping
  scene.environment = hdr
  scene.environmentRotation.y = layout.sun.rotationY
  scene.environmentIntensity = 1.06
  scene.fog = new T.FogExp2(0xd6eeff, 0.01)
  const sun = new T.DirectionalLight(0xfff0d8, 3.75)
  sun.castShadow = true
  sun.shadow.mapSize.setScalar(proof ? 1536 : 4096)
  Object.assign(sun.shadow.camera, { near: 1, far: 82, left: -12, right: 12, top: 12, bottom: -12 })
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias = 0.012
  sun.shadow.bias = -0.00009
  sun.target.position.set(0, 0, 4)
  sun.position
    .copy(
      v(...layout.sun.towards)
        .normalize()
        .multiplyScalar(42),
    )
    .add(sun.target.position)
  scene.add(sun, sun.target, new T.HemisphereLight(0xd2e5ff, 0xffdeb6, 0.48))
  const bone = (k) => K.humanoid.getNormalizedBoneNode(k)
  const pose = (name, exp) => {
    kan.position.set(0, 0, 0)
    kan.rotation.set(0, 0, 0)
    K.humanoid.resetNormalizedPose()
    K.humanoid.setNormalizedPose(poses.poses[name].bones)
    K.expressionManager.resetValues()
    for (const [k, a] of Object.entries(exp ?? poses.poses[name].expressions))
      K.expressionManager.setValue(k, a)
    K.update(0)
    kan.updateMatrixWorld(true)
    K.springBoneManager.reset()
  }
  pose('stand')
  const offset = v(0, 1.646, 0.03).sub(bone('head').getWorldPosition(v()))
  const c = document.createElement('canvas'),
    g = c.getContext('2d')
  const setup = (w, h) => {
    c.width = w
    c.height = h
    r.setSize(w, h, false)
    g.imageSmoothingQuality = 'high'
  }
  function layer(cam, blur = 0, filter = 'none') {
    r.render(scene, cam)
    g.save()
    g.filter = blur ? 'blur(' + blur + 'px) ' + filter : filter
    const extra = blur * 2
    g.drawImage(r.domElement, -extra, -extra, c.width + extra * 2, c.height + extra * 2)
    g.restore()
  }
  function focus() {
    const soft = document.createElement('canvas')
    soft.width = c.width
    soft.height = c.height
    const a = soft.getContext('2d')
    a.filter = 'blur(' + c.width * 0.0029 + 'px)'
    a.drawImage(c, 0, 0)
    a.filter = 'none'
    a.globalCompositeOperation = 'destination-in'
    a.save()
    a.scale(c.width, c.height * 0.86)
    const mask = a.createRadialGradient(0.662, 0.568, 0.172, 0.662, 0.568, 0.5)
    mask.addColorStop(0, 'transparent')
    mask.addColorStop(0.68, '#000e')
    mask.addColorStop(1, 'black')
    a.fillStyle = mask
    a.fillRect(0, 0, 1, 1.2)
    a.restore()
    g.drawImage(soft, 0, 0)
    const light = g.createRadialGradient(c.width * 0.11, 0, 0, c.width * 0.11, 0, c.width * 0.69)
    light.addColorStop(0, '#ffdfa781')
    light.addColorStop(0.49, '#ffbf7516')
    light.addColorStop(1, '#ffffff00')
    g.fillStyle = light
    g.fillRect(0, 0, c.width, c.height)
  }
  function film() {
    const soft = document.createElement('canvas')
    soft.width = c.width
    soft.height = c.height
    const a = soft.getContext('2d')
    a.filter = 'blur(' + c.width * 0.00245 + 'px)'
    a.drawImage(c, 0, 0)
    a.filter = 'none'
    a.globalCompositeOperation = 'destination-in'
    a.scale(c.width, c.height)
    const mask = a.createRadialGradient(0.339, 0.512, 0.144, 0.339, 0.512, 0.29)
    mask.addColorStop(0, 'transparent')
    mask.addColorStop(0.75, '#000e')
    mask.addColorStop(1, 'black')
    a.fillStyle = mask
    a.fillRect(0, 0, 1, 1)
    g.drawImage(soft, 0, 0)
    const light = g.createRadialGradient(c.width * 0.09, 0, 0, c.width * 0.09, 0, c.width * 0.59)
    light.addColorStop(0, '#fff7d4aa')
    light.addColorStop(0.55, '#ffd6951a')
    light.addColorStop(1, '#ffe9c500')
    g.fillStyle = light
    g.fillRect(0, 0, c.width, c.height)
    const shade = g.createLinearGradient(0.415 * c.width, 0, c.width * 0.99, 0)
    for (const [t, color] of [
      [0, '#00162e00'],
      [0.15, '#06203990'],
      [0.45, '#052138c7'],
      [1, '#03263c76'],
    ])
      shade.addColorStop(t, color)
    g.fillStyle = shade
    g.fillRect(0, 0, c.width, c.height)
  }
  function portrait(cam) {
    r.render(scene, cam)
    const stroke = document.createElement('canvas')
    stroke.width = c.width
    stroke.height = c.height
    const a = stroke.getContext('2d')
    for (let i = 0; i < 16; i++) {
      const w = c.width * 0.0025
      a.drawImage(r.domElement, Math.cos((i * Math.PI) / 8) * w, Math.sin((i * Math.PI) / 8) * w)
    }
    a.globalCompositeOperation = 'source-in'
    a.fillStyle = '#fffdf7'
    a.fillRect(0, 0, c.width, c.height)
    g.save()
    g.shadowColor = '#0414379c'
    g.shadowOffsetY = 5
    g.shadowBlur = 21
    g.drawImage(stroke, 0, 0)
    g.restore()
    g.save()
    g.filter = 'saturate(1.11) contrast(1.035)'
    g.drawImage(r.domElement, 0, 0)
    g.restore()
  }
  function camera(pos, focus, span, x = 0.5, y = 0.5) {
    const fov = (2 * Math.atan(span / 2 / pos.distanceTo(focus))) / rad
    const cam = new T.PerspectiveCamera(fov, c.width / c.height, 0.015, 190)
    cam.position.copy(pos)
    cam.lookAt(focus)
    cam.setViewOffset(c.width, c.height, c.width * (0.5 - x), c.height * (0.5 - y), c.width, c.height)
    return cam
  }
  const icons = {
    a: [true, 8, -1, -5, { happy: 0.38, surprised: 0.16, lookDown: 0.12, lookLeft: 0.36 }],
    b: [false, -23, 1, 6, { surprised: 0.13, happy: 0.06, lookRight: 0.84, lookUp: 0.18 }],
    c: [false, 21, -1, -6, { happy: 0.71, surprised: 0.17, lookLeft: 0.86 }],
    d: [true, -6, 4, 2, { angry: 0.1, happy: 0.18, lookRight: 0.38, lookUp: 0.7, blinkLeft: 0.16 }],
  }
  return (name) => {
    world.visible = true
    van.rotation.y = 0
    sun.position.z += 4 - sun.target.position.z
    sun.target.position.z = 4
    kan.visible = min.visible = feet.visible = false
    van.position.set(0, 0, 4.8)
    mint.position.set(-6.25, 0, 4.5)
    yellow.position.set(6.25, 0, 4.5)
    yellow.rotation.y = mint.rotation.y = 0
    if (name.startsWith('icon_')) {
      const size = proof ? 520 : 1600
      setup(size, size)
      const [seat, yaw, tilt, roll, exp] = icons[name.at(-1)]
      pose(seat ? 'drive' : 'stand', exp)
      if (seat)
        kan.position
          .copy(v(...van.getObjectByName('Car').userData.driver_hip))
          .sub(bone('hips').position)
          .add(van.position)
      else {
        kan.position.set(name === 'icon_b' ? 2.8 : -2.6, 0, 8)
        kan.rotation.y = name === 'icon_b' ? -0.08 : 0.4
      }
      kan.updateMatrixWorld(true)
      const q = bone('head').getWorldQuaternion(new T.Quaternion())
      const center = offset.clone().applyQuaternion(q).add(bone('head').getWorldPosition(v()))
      const d = v(0, 0, seat ? 0.59 : 0.87)
        .applyEuler(new T.Euler(-tilt * rad, yaw * rad, 0, 'YXZ'))
        .applyQuaternion(q)
      const cam = camera(center.clone().add(d), center, seat ? 0.364 : 0.359)
      cam.rotateZ(roll * rad)
      layer(cam, size * 0.017, 'saturate(1.45) brightness(1.09)')
      world.visible = false
      kan.visible = true
      layer(cam, 0, 'contrast(1.09) saturate(1.14)')
    } else {
      setup(proof ? 1280 : 3200, proof ? 720 : 1800)
      if (name === 'a') {
        pose('down')
        kan.position.set(2.1, 0, 6.01)
        kan.rotation.y = -1.03
        feet.position.copy(kan.position)
        kan.visible = feet.visible = true
        const target = v(0, 0.72, 5.36)
        const cam = camera(v(-2.12, 5.6, 14.2), target, 15.8, 0.665, 0.491)
        layer(cam, 0, 'saturate(1.24) contrast(1.04) brightness(1.055)')
        focus()
      } else {
        if (name === 'c') {
          pose('down')
          kan.position.set(2.07, 0, 5.87)
          kan.rotation.y = -0.64
          yellow.position.x = 40
          feet.position.copy(kan.position)
          feet.visible = kan.visible = true
          const cam = camera(v(5.65, 0.84, 12.95), v(0, 0.94, 5.36), 9.12, 0.334, 0.49)
          layer(cam, 0, 'saturate(1.19) contrast(1.06)')
          film()
          return c.toDataURL().split(',')[1]
        }
        van.position.set(7.44, -0.128, 21.58)
        van.rotation.y = -Math.PI / 2
        mint.position.set(6.1, -0.128, 17.95)
        mint.rotation.y = Math.PI / 2
        yellow.position.set(17, -0.128, 21.38)
        yellow.rotation.y = -Math.PI / 2
        sun.target.position.z = 19
        sun.position.z += 15
        const cam = camera(v(0, 1.64, 19.71), v(12, 1.43, 19.71), 7.2)
        layer(cam, (2 * c.width) / 1280, 'saturate(1.34) brightness(1.09)')
        world.visible = false
        pose('stand', { happy: 0.43, surprised: 0.15, lookRight: 0.78 })
        kan.visible = true
        portrait(camera(v(-0.94, 1.69, 2.3), v(0, 1.65, 0.02), 1.305, 0.268, 0.498))
        kan.visible = false
        min.visible = true
        player.seek('Waiting', 0.3)
        M.expressionManager.resetValues()
        M.expressionManager.setValue('happy', 0.65)
        M.expressionManager.setValue('lookRight', 0.15)
        M.update(0)
        const head = M.humanoid.getNormalizedBoneNode('head').getWorldPosition(v())
        portrait(
          camera(
            v(0.94, 1.56, 2.4).add(v(head.x, 0, head.z)),
            head.clone().add(v(0, 0.07, 0.02)),
            1.2,
            0.728,
            0.502,
          ),
        )
      }
    }
    return c.toDataURL().split(',')[1]
  }
}
