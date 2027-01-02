import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet, num, placeOf } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 630), light = await daylight(scene, renderer, quality), fog = new T.FogExp2(0xd7e8f6, .00394); scene.fog = fog
  const set = await createSet({ sun: light.sun }), glass = {}; scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 3.2), lamp = new T.PointLight(0xffe2bb, 0, 7); scene.add(fill, lamp)
  for (const k of ['kei']) { const l = new Set(); set[k].traverse((o) => { if (['Glass', 'Windshield', 'Privacy'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  const D = new T.Vector3(), pane = set.van.getObjectByName('Pane_-1_2'), far0 = light.sun.shadow.camera.far
  function render(s) {
    set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s), L = placeOf(num(s.id), s.name), isle = L === 'isle', hold = L === 'hold', food = L === 'diner'; set.cast.hide(v); pane.visible = !v.open
    camera.position.fromArray(v.eye); camera.up.set(0, 1, 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.near ?? .03; camera.far = v.far ?? 630; camera.updateProjectionMatrix(); light.focus(v.at, v.radius)
    light.sun.color.set(isle ? 0xffa464 : 0xfff1d9); light.sun.intensity = hold ? 0 : isle ? 4.25 : 3.47; scene.environmentIntensity = hold ? .42 : isle ? .78 : food ? .74 : .85; fog.color.set(isle ? 0xffc89b : 0xd7e8f6); fog.density = isle ? .00142 : hold ? .008 : .00394
    light.sun.position.copy(light.sun.target.position).addScaledVector(D.set(...(isle ? [-.49, .34, .88] : food ? [.3, .68, 1.2] : [-.81, 1.2, -.68])), v.radius > 60 ? 106 : 49); const fr = v.radius > 60 ? 324 : far0; if (light.sun.shadow.camera.far !== fr) { light.sun.shadow.camera.far = fr; light.sun.shadow.camera.updateProjectionMatrix() }
    lamp.intensity = hold ? 24 : food ? 3.65 : isle ? 8 : 0; if (hold) lamp.position.set(0, 4.2, 8); else if (food) lamp.position.copy(set.inRoom([.37, 2.056, -.26])); else lamp.position.set(-4, 3, -53.29)
    fill.intensity = v.fill ?? (hold ? .9 : .30); fill.position.copy(camera.position); fill.position.y += .2
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .04 : Math.min(o, .30) }
    renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
