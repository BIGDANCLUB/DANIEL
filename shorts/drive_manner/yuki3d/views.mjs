import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 420), light = await daylight(scene, renderer, quality), fog = new T.FogExp2(0xd9e9f7, .012); scene.fog = fog
  const set = await createSet({ sun: light.sun }), glass = {}; scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 3.2); scene.add(fill)
  for (const k of ['man', 'lady', 'mina']) { const l = new Set(); set[k].traverse((o) => { if (['Window', 'Tint'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  function render(s) {
    set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s); set.cast.hide(v); camera.position.fromArray(v.eye); camera.up.set(0, 1, 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.updateProjectionMatrix(); light.focus(v.at, v.radius)
    scene.fog = v.top || v.flat ? null : fog; fill.intensity = v.fill ?? .30; fill.position.copy(camera.position); fill.position.y += .2
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .04 : Math.min(o, .30) }
    set.van.visible = !v.noVan; set.sync(camera, s.t, !['white', 'kFront', 'kIn', 'kEye', 'kHair', 'paper'].includes(s.name)); renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
