import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor, INSIDE } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 320), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .005); const set = await createSet(); scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill)
  const glass = {}; for (const k of ['wagon', 'man', 'lady']) { const l = new Set(); set[k].traverse((o) => { if (['Window', 'Tint'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  function render(s) {
    set.pose({ ...s, inside: INSIDE.includes(s.name) }); set.wagon.visible = true; const v = cameraFor(set, s.name, s.u); set.cast.hide(v); if (v.no?.includes('wagon')) set.wagon.visible = false; camera.position.fromArray(v.eye); camera.up.set(0, v.top ? 0 : 1, v.top ? -1 : 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.top ? .5 : .02; camera.updateProjectionMatrix(); light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k || s.name === 'pov' && k === 'car' ? .04 : Math.min(o, .30) } renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
