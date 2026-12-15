import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'

const asset = (name) => new URL(name, import.meta.url).href
export const loadModel = (name) => new GLTFLoader().loadAsync(asset(name))
export const model = async (name) => (await loadModel('./out/' + name + '.glb')).scene

export function finish(root) {
  root.traverse((o) => {
    if (!o.isMesh) return
    const m = o.material
    o.castShadow =
      !m.transparent &&
      !['Asphalt', 'Grass', 'Repair', 'Ridges', 'Summer foliage', 'Tall grass', 'Contact'].includes(m.name)
    o.receiveShadow = m.name !== 'Contact'
    if (m.transparent) {
      m.depthWrite = false
      m.forceSinglePass = true
    }
    if (m.name === 'Marking') m.alphaToCoverage = true
    if (m.map) m.map.anisotropy = 4
    if (m.normalMap) m.normalMap.anisotropy = 3
  })
  return root
}

// Soft grounding for sky light. Directional shadows are rendered separately.
export function contact(root, x, z, w, d, y = 0.004, strength = 0.7) {
  const image = document.createElement('canvas')
  image.width = image.height = 128
  const ctx = image.getContext('2d')
  const g = ctx.createRadialGradient(64, 64, 0, 64, 64, 64)
  for (const [r, opacity] of [
    [0, 1],
    [0.45, 0.89],
    [0.75, 0.55],
    [1, 0],
  ])
    g.addColorStop(r, 'rgba(0,0,0,' + opacity + ')')
  ctx.fillStyle = g
  ctx.fillRect(0, 0, 128, 128)
  const m = new T.MeshBasicMaterial({
    name: 'Contact',
    map: new T.CanvasTexture(image),
    transparent: true,
    opacity: strength,
    depthWrite: false,
  })
  const s = new T.Mesh(new T.PlaneGeometry(w, d), m)
  s.rotation.x = -Math.PI / 2
  s.position.set(x, y, z)
  s.renderOrder = -1
  root.add(s)
  return s
}

export async function daylight(scene, renderer, resolution = 3072) {
  const hdr = await new HDRLoader().setDataType(T.FloatType).loadAsync(asset('../town3d/out/day.hdr'))
  const data = hdr.image.data
  // Clip just the hot spots in the lighting probe. Fade out the photographic horizon in the sky.
  for (let i = 0; i < data.length; ++i) data[i] = Math.min(data[i], 5)
  hdr.mapping = T.EquirectangularReflectionMapping
  const sky = hdr.clone()
  const { width, height } = hdr.image
  const a = data.slice()
  for (let y = Math.floor(height * 0.452); y < height; y++) {
    const k = 1 - T.MathUtils.smoothstep(y / height, 0.452, 0.489)
    for (let j = y * width * 4; j < (y + 1) * width * 4; j += 4) {
      a[j] = 0.76 * (1 - k) + a[j] * k
      a[j + 1] = 0.95 * (1 - k) + a[j + 1] * k
      a[j + 2] = 1.32 * (1 - k) + a[j + 2] * k
    }
  }
  sky.source = new T.Source({ width, height, data: a })
  sky.needsUpdate = true
  scene.background = sky
  scene.environment = hdr
  scene.environmentRotation.y = scene.backgroundRotation.y = 1.41
  scene.backgroundIntensity = 1.04
  scene.environmentIntensity = 0.86
  scene.fog = new T.FogExp2(0xd5e5f2, 0.00267)
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.055
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const sun = new T.DirectionalLight(0xfff1da, 3.27)
  sun.castShadow = true
  sun.shadow.mapSize.setScalar(resolution)
  scene.add(sun, sun.target, new T.HemisphereLight(0xd8eaff, 0xffdab6, 0.37))
  function focus(p = [0, 0, 0], radius = 36) {
    sun.target.position.fromArray(p)
    sun.position.copy(sun.target.position).addScaledVector(new T.Vector3(0.71, 1.107, -0.71), 50)
    sun.shadow.bias = -0.000021
    sun.shadow.normalBias = Math.min(0.028, (0.68 * radius) / resolution)
    const cam = sun.shadow.camera
    Object.assign(cam, { left: -radius, right: radius, bottom: -radius, top: radius, near: 0.15, far: 154 })
    cam.updateProjectionMatrix()
  }
  focus()
  return { focus, sun }
}
