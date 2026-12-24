import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { reflections } from '../oneway3d/stage.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 320), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .006)
  const set = await createSet(); scene.add(set.root); const probe = reflections(renderer, scene, set, 192), fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill)
  const glass = { van: [], wagon: [] }; for (const [k, r] of [['van', set.van], ['wagon', set.wagon]]) { const seen = new Set(); r.traverse((o) => { const m = o.material; if (m && ['Glass', 'Windshield'].includes(m.name) && !seen.has(m)) { seen.add(m); glass[k].push([m, m.opacity]) } }) }
  function render(s) {
    const v = cameraFor(s.name, s.u); set.pose({ ...s, guide: !!v.guide }); set.cast.hide(!!v.hideK || !!v.top, !!v.top)
    camera.position.fromArray(v.eye); camera.up.set(0, v.top ? 0 : 1, v.top ? 1 : 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.top ? .5 : .02; camera.updateProjectionMatrix()
    light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) m.opacity = v.local === k ? .05 : o
    if (s.id === '24' && s.name === 'rWin') set.wagonRig.pane.traverse((o) => { if (o.material) o.material.opacity = .62 })   // 閉まる窓が見えるように
    probe.update(); renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
