import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { reflections } from '../oneway3d/stage.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 320), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .006)
  const set = await createSet(); scene.add(set.root); const probe = reflections(renderer, scene, set, 192), fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill)
  const glass = []; { const seen = new Set(); set.van.traverse((o) => { const m = o.material; if (m && ['Glass', 'Windshield'].includes(m.name) && !seen.has(m)) { seen.add(m); glass.push([m, m.opacity]) } }) }
  function render(s) {
    set.pose({ ...s, letter: s.name === 'letter' }); const v = cameraFor(set, s.name, s.u); set.cast.hide(v); if (v.noVan) set.van.visible = false
    camera.position.fromArray(v.eye); camera.up.set(0, 1, 0); camera.lookAt(...v.at); camera.fov = v.fov * (s.name === 'end' || s.name === 'letter' ? 1 : 1 + .10 * Math.exp(-(s.sec ?? 9) * 13));   // カットの頭でグッと寄る
    camera.updateProjectionMatrix(); light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [m, o] of glass) m.opacity = v.local === 'van' ? .05 : o; if (set.van.visible) probe.update(); renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
