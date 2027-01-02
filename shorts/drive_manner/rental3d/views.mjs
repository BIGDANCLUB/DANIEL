import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet, num, placeOf } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 630), light = await daylight(scene, renderer, quality), fog = new T.FogExp2(0xd7e8f6, .00394); scene.fog = fog
  const set = await createSet({ sun: light.sun }), glass = {}; scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 3.2); scene.add(fill)
  for (const k of ['rent', 'black']) { const l = new Set(); set[k].traverse((o) => { if (['Glass', 'Windshield', 'Privacy'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  const doorL = set.black.getObjectByName('Door_L'), panes = []; doorL?.traverse((o) => { if (o.isMesh && /Glass|Privacy/.test(o.material?.name)) panes.push(o) })
  function render(s) {
    s.camera = camera; set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s), L = placeOf(num(s.id), s.name); set.cast.hide(v); for (const o of panes) o.visible = !v.open
    camera.position.fromArray(v.eye); camera.up.set(0, 1, 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.near = v.near ?? .03; camera.far = 420; camera.updateProjectionMatrix(); camera.updateMatrixWorld(true); set.fleet.sync?.(camera); light.focus(v.at, v.radius)
    fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .2; scene.environmentIntensity = .85
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .05 : Math.min(o, .30) }
    renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
