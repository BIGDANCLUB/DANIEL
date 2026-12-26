import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 320), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .004)
  const set = await createSet(); scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill), 0
  const glass = {}; for (const [k, r] of [['car', set.car], ['guest', set.guest]]) { const l = [], seen = new Map(); r.traverse((o) => { const m = o.material; if (m && ['Window', 'Tint', 'Glass', 'Windshield'].includes(m.name)) { if (!seen.has(m)) { const q = m.clone(); seen.set(m, q); l.push([q, m.opacity]) } o.material = seen.get(m) } }); glass[k] = l }
  function render(s) {
    const flag = cameraFor.length && { item: 1, tTill: 1, tTillClose: 1, cTill: 1, till2: 1 }[s.name]; set.pose({ ...s, inside: !!flag, app: s.name === 'app' }); const v = cameraFor(set, s.name, s.u, s); set.cast.hide(v); set.car.visible = !v.noCar
    camera.position.fromArray(v.eye); camera.up.set(0, v.top ? 0 : 1, v.top ? -1 : 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.top ? .5 : .02; camera.updateProjectionMatrix(); light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .05 : Math.min(o, .28) } renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
