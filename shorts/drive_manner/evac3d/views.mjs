import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
import { drawMarks } from '../jam3d/marks.mjs'
export async function studio({ width, height, quality = 1280, canvas, actors = true }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 320), light = await daylight(scene, renderer, quality), _ = scene.fog = new T.FogExp2(0xd3dfec, .0042); scene.environmentIntensity = .8; const set = await createSet({ actors }); scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill)
  const glass = {}; for (const k of ['man', 'lady', 'mina']) { const l = new Set(); set[k].traverse((o) => { if (['Window', 'Tint'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  let last
  function render(s) {
    set.pose(s); const v = last = cameraFor(set, s.name, s.u, s.t, parseInt(s.id)); set.cast?.hide(v); camera.position.fromArray(v.eye); camera.up.set(0, 1, 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.marks ? .4 : .02; camera.far = 420; camera.updateProjectionMatrix(); light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .04 : Math.min(o, .30) } set.sync(camera); renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render, marks(ctx, t, w, h) { if (last.marks) drawMarks(ctx, camera, set.state.marks, t, w, h) } }
}
