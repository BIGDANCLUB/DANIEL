import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
function reflect(renderer, scene, set) {
  const hide = [set.van, set.car, set.cast.S, set.cast.M, set.inside], was = hide.map((o) => o.visible); hide.forEach((o) => { o.visible = false })
  const map = new T.WebGLCubeRenderTarget(192, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }), eye = new T.CubeCamera(.135, 320, map); eye.position.set(-.4, 1.7, 1.2); renderer.shadowMap.needsUpdate = true; eye.update(renderer, scene); hide.forEach((o, i) => { o.visible = was[i] })
  const gain = { Body: 1.12, Roof: 1.07, Privacy: .94, Glass: .85, Windshield: .71, Mirror: 1.1, Paint: .8, Window: .8, Tint: .9 }
  for (const root of [set.van, set.car]) root.traverse((o) => { const m = o.material; if (m && Object.hasOwn(gain, m.name)) { m.envMap = map.texture; m.envMapIntensity = gain[m.name]; m.needsUpdate = true } })
}
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 420), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .004)
  const set = await createSet(); scene.add(set.root); reflect(renderer, scene, set); const fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill)
  const glass = { van: [], ev: [] }; for (const [k, r, n] of [['van', set.van, ['Glass', 'Windshield']], ['ev', set.car, ['Window', 'Tint']]]) { const seen = new Set(); r.traverse((o) => { const m = o.material; if (m && n.includes(m.name) && !seen.has(m)) { seen.add(m); glass[k].push([m, m.opacity, m.transparent]) } }) }
  function render(s) {
    const v = cameraFor(s.name, s.u); set.pose({ ...s, inside: !!v.inside }); set.cast.hide({ ...v, id: s.id }); if (v.noCrowd) set.cast.crowd(false)
    camera.position.fromArray(v.eye); camera.up.set(0, v.top ? 0 : 1, v.top ? -1 : 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.top ? .5 : .02; camera.updateProjectionMatrix()
    light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.local === k ? .05 : k === 'ev' ? Math.min(o, .28) : o }
    renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
