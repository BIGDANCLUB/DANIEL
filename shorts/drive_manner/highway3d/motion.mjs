// Short uncaptioned component tests. Both clips use the same files as the stills.
import * as T from 'three'
import { daylight, finish, model } from './studio.mjs'
import { vanKit } from './inserts.mjs'
import { vehicle } from './traffic.mjs'
import { officer } from '../cpp_avatar/police/shots.mjs'

const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
const world = new T.Scene()
let frame
export async function start(cast) {
  const fps = cast ? 24 : 15
  if (cast) {
    const tex = await new T.TextureLoader().loadAsync(
      new URL('./out/views/record.jpg', import.meta.url).href,
    )
    tex.colorSpace = T.SRGBColorSpace
    const actor = await officer(tex)
    actor.root.traverse((o) => {
      if (o.isSkinnedMesh) o.frustumCulled = false
    })
    const camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.04, 12)
    world.add(actor.root, new T.HemisphereLight(0xfcffff, 0xfeefec, 3.65))
    world.background = new T.Color(0xf2f1e9)
    renderer.setSize(640, 896)
    const cues = [
      ['Walk', 2.8, 1.96, 0.873, 2.43, 3.67],
      ['Signal', 2.3, 1.32, 1.202, -0.664, 3.12],
      ['Window', 2.9, 1.92, 0.856, 3.2, 2.33],
      ['Tablet', 2.6, 1.117, 1.218, -0.28, 3.67],
      ['Talk', 2.4, 0.784, 1.432, 0.98, 3.612],
      ['Stern', 1.16, 0.513, 1.534, 0, 3.61],
      ['Smile', 1.16, 0.513, 1.534, -0.71, 3.61],
    ]
    frame = (t) => {
      let i = 0
      while (i < cues.length - 1 && t >= cues[i][1]) t -= cues[i++][1]
      const [kind, , height, y, x, z] = cues[i]
      actor.player.seek(kind, t)
      const offset =
        kind === 'Walk' ? actor.gltf.userData.vrm.humanoid.getRawBoneNode('hips').position.z : 0
      const half = height / 2
      Object.assign(camera, { left: (-half * 5) / 7, right: (half * 5) / 7, bottom: -half, top: half })
      camera.position.set(x, y + 0.055, z + offset)
      camera.lookAt(0, y, offset + 0.066)
      camera.updateProjectionMatrix()
      renderer.render(world, camera)
    }
    return { fps, count: Math.round(fps * cues.reduce((sum, a) => sum + a[1], 0)) }
  }
  const [{ van, rig }, patrol, road, light] = await Promise.all([
    vanKit(),
    vehicle('patrol'),
    model('highway'),
    daylight(world, renderer, 1536),
  ])
  world.add(van, patrol, finish(road))
  const camera = new T.PerspectiveCamera(40, 1.5, 0.014, 1150)
  renderer.setSize(900, 600)
  const cues = [
    [0, [1.922, 0.269, 1.994], [0.837, 0.32, 1.535], 44, 2.51],
    [2.07, [0, 1.02, 6.6], [0, 0.935, 1.11], 34, 6.9],
    [4.13, [-0.438, 1.191, 0.722], [-0.438, 1.142, 0.924], 48, 2],
    [5.67, [-2.35, 1.393, -5.671], [0, 0.906, -0.82], 34, 6.88],
    [7.2, [-1.51, 2.19, 1.43], [0, 1.586, 0], 29, 3],
  ]
  frame = (t) => {
    const [begin, eye, at, fov, span] = cues.findLast((c) => t >= c[0])
    const step = t - begin
    van.visible = begin < 7.2
    patrol.visible = !van.visible
    const offset = new T.Vector3(begin === 0 ? 4.11 : 5.05, 0, 4.36)
    van.position.copy(offset)
    patrol.position.copy(offset)
    const k = begin >= 5 ? 1 : T.MathUtils.smoothstep(step, 0.23, begin === 4.13 ? 0.39 : 1.74)
    rig.set(k, step, { distance: 1.224 })
    patrol.beacon(step, step >= 0.21)
    camera.position.fromArray(eye).add(offset)
    const focus = new T.Vector3(...at).add(offset)
    camera.lookAt(focus)
    camera.fov = fov
    camera.updateProjectionMatrix()
    light.focus(focus.toArray(), span)
    renderer.toneMappingExposure = begin === 4.13 ? 1.64 : 1.105
    renderer.render(world, camera)
  }
  return { fps, count: 9 * fps }
}
export function draw(time) {
  frame(time)
  return renderer.domElement.toDataURL('image/jpeg', 0.96).split(',')[1]
}
