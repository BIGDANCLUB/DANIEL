import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 420), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .005)
  const set = await createSet(); scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 2.6); scene.add(fill)
  { const hide = [...set.parked, ...set.line].map((c) => c.root).concat(set.cast.KG, set.cast.cop.root, set.cast.t.r, set.cast.a.r, set.cast.b.r), map = new T.WebGLCubeRenderTarget(192, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }), eye = new T.CubeCamera(.135, 320, map); hide.forEach((o) => { o.visible = false }); eye.position.set(4.6, 1.7, 8.4); renderer.shadowMap.needsUpdate = true; eye.update(renderer, scene); hide.forEach((o) => { o.visible = true })
    const gain = { Body: 1.05, Roof: 1, Privacy: .94, Glass: .8, Windshield: .7, Mirror: 1.1, Paint: .8, Window: .8, Tint: .9 }; for (const c of [...set.parked, ...set.line]) c.root.traverse((o) => { const m = o.material; if (m && Object.hasOwn(gain, m.name)) { m.envMap = map.texture; m.envMapIntensity = gain[m.name]; m.needsUpdate = true } }) }
  const glass = []; { const seen = new Set(); for (const c of [set.line[0], set.wagon]) c.root.traverse((o) => { const m = o.material; if (m && ['Window', 'Tint', 'Glass', 'Windshield', 'Privacy'].includes(m.name) && !seen.has(m)) { seen.add(m); glass.push([m, m.opacity]) } }) }
  function render(s) {
    set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s); set.cast.hide(v)
    camera.position.fromArray(v.eye); camera.up.set(0, v.top ? 0 : 1, v.top ? -1 : 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.top ? .5 : .02; camera.updateProjectionMatrix(); light.focus(v.at, v.radius); scene.environmentIntensity = v.room ? .62 : .8; scene.fog.density = v.room ? 0 : .005; fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [m, o] of glass) { m.transparent = true; m.opacity = v.glass ? .04 : m.name === 'Privacy' ? o : Math.min(o, .22) } renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
