import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { policePlayer } from './player.mjs'

export const shots = {
  thumb: ['Stand', 0, [0.35, 1.532, 1.52], [0, 1.54, 0.015], 0.53, 512, 512],
  front: ['Stand', 0.9, [0, 0.903, 4], [0, 0.883, 0], 1.93],
  profile: ['Stand', 0.9, [4, 0.903, 0], [0, 0.883, 0], 1.93],
  back: ['Stand', 0.9, [0, 0.903, -4], [0, 0.883, 0], 1.93],
  top: ['Stand', 0.9, [0, 4, 0.001], [0, 1, 0.03], 1.05],
  serious: ['Stand', 0.62, [0, 1.55, 3], [0, 1.548, 0.022], 0.486],
  smile: ['Smile', 0.62, [1.19, 1.61, 3], [0, 1.548, 0.022], 0.486],
  stern: ['Stern', 0.62, [-0.61, 1.55, 3], [0, 1.548, 0.022], 0.486],
  walk: ['Walk', 0.94, [2.75, 1.17, 2.91], [0, 0.862, 0.277], 1.99],
  lean: ['Window', 1.04, [3.22, 1.052, 1.53], [0, 0.803, 0.11], 1.87],
  window: ['Window', 1.04, [-0.32, 1.24, 2.61], [0, 1.282, 0.152], 0.91],
  talk: ['Talk', 0.73, [0.92, 1.52, 2.59], [0, 1.359, 0.042], 0.924],
  tablet: ['Tablet', 1.38, [-0.66, 1.376, 2.71], [0, 1.358, 0.124], 0.917],
  hands: ['Tablet', 1.61, [0.42, 1.379, 3.65], [0, 1.3, 0.352], 0.344, 1152, 768],
  signal: ['Signal', 1.13, [-1.02, 1.435, 3.15], [-0.085, 1.292, 0.033], 1.033],
  step: ['Walk', 1.47, [3.74, 0.85, 0.97], [0, 0.862, 0.555], 1.96],
}
export async function officer(texture = null, file = './out/police_v1.vrm') {
  const loader = new GLTFLoader().register((p) => new VRMLoaderPlugin(p))
  const gltf = await loader.loadAsync(new URL(file, import.meta.url).href)
  const player = policePlayer(gltf, texture)
  player.seek('Stand', 0.72)
  return { root: gltf.scene, gltf, player }
}

export async function portraits(renderer, thumb = false, texture = null) {
  const studio = new T.Scene(),
    cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 24)
  studio.background = new T.Color(0xf2f1e9)
  const actor = thumb
    ? await new GLTFLoader().loadAsync(new URL('./out/police_v1.glb', import.meta.url).href)
    : await officer(texture)
  const root = actor.root ?? actor.scene
  root.traverse((o) => {
    if (o.isSkinnedMesh) o.frustumCulled = false
  })
  studio.add(root, new T.HemisphereLight(0xffffff, 0xffddcc, 2.5))
  const key = new T.DirectionalLight(0xffffff, 3.1)
  key.position.set(-1, 3, 2)
  studio.add(key)
  return (name) => {
    const [action, t, p, target, h, wpx = 800, hpx = 1040] = shots[name.slice(4)]
    actor.player?.seek(action, t)
    const w = (h * wpx) / hpx
    Object.assign(cam, { left: -w / 2, right: w / 2, top: h / 2, bottom: -h / 2 })
    cam.position.fromArray(p)
    cam.lookAt(...target)
    cam.updateProjectionMatrix()
    renderer.setSize(wpx, hpx)
    const original = renderer.toneMapping,
      fog = renderer.shadowMap.enabled
    renderer.toneMapping = T.NoToneMapping
    renderer.shadowMap.enabled = false
    renderer.render(studio, cam)
    renderer.toneMapping = original
    renderer.shadowMap.enabled = fog
    const png = name === 'cop_thumb',
      file = '../cpp_avatar/police/' + (png ? '.tmp/thumb.png' : 'out/' + name.slice(4) + '.jpg')
    const data = renderer.domElement.toDataURL(png ? 'image/png' : 'image/jpeg', 0.96).split(',')[1]
    return { name, data, file, png, triangles: renderer.info.render.triangles }
  }
}
