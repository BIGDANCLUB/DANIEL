import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet, num } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
// 夕焼けの空（自作の絵。全天の画像）
function sunset() {
  const W = 2048, H = 1024, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), v = g.createLinearGradient(0, 0, 0, H); for (const [q, k] of [[0, '#3f5b9c'], [.22, '#6d7fb8'], [.36, '#c99ab0'], [.44, '#f5a77c'], [.50, '#ffcf94'], [1, '#e8b088']]) v.addColorStop(q, k); g.fillStyle = v; g.fillRect(0, 0, W, H)
  let r = 77; const R = () => (r = (r * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 34; i++) { const x = R() * W, y = H * (.14 + .31 * R()), w = 70 + 190 * R() * (.5 + y / H), h = w * (.10 + .07 * R()); for (let j = 0; j < 26; j++) { const a = (R() - .5) * 2, X = x + a * w, Y = y + (R() - .6) * h * (1.6 - abs1(a)), q = h * (.5 + .8 * R()) * (1.25 - abs1(a)); for (const o of [-W, 0, W]) { const s = g.createRadialGradient(X + o, Y, 0, X + o, Y, q); s.addColorStop(0, R() > .5 ? 'rgba(255,214,182,.30)' : 'rgba(244,150,138,.26)'); s.addColorStop(1, 'rgba(250,170,140,0)'); g.fillStyle = s; g.fillRect(X + o - q, Y - q, 2 * q, 2 * q) } } }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.mapping = T.EquirectangularReflectionMapping; return t
}
const abs1 = (x) => Math.abs(x)
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 430), light = await daylight(scene, renderer, quality), fog = new T.FogExp2(0xd9e9f7, .0105); scene.fog = fog
  const set = await createSet({ sun: light.sun }), glass = {}; scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 3.2); scene.add(fill)
  for (const k of ['kei']) { const l = new Set(); set[k].traverse((o) => { if (['Glass', 'Windshield', 'Privacy'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  const D = new T.Vector3(), noon = scene.background, dusk = sunset()
  function render(s) {
    set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s), n = num(s.id), eve = n >= 18; set.cast.hide(v); camera.position.fromArray(v.eye); camera.up.fromArray(v.up ?? [0, 1, 0]); camera.lookAt(...v.at); camera.fov = v.fov; camera.updateProjectionMatrix(); light.focus(v.at, v.radius)
    light.sun.color.set(eve ? 0xffb066 : 0xfff1da); light.sun.intensity = eve ? 4.5 : v.desk ? 2.15 : 3.27; scene.environmentIntensity = eve ? .52 : .86; fog.color.set(eve ? 0xffc497 : 0xd9e9f7); fog.density = v.thin ? .002 : .0105
    light.sun.position.copy(light.sun.target.position).addScaledVector(D.set(...(eve ? [-.86, .43, -.58] : v.desk ? [.43, .85, -.98] : n >= 12 ? [-.50, 1.5, .25] : [-.74, 1.17, .51])), 50)
    scene.background = eve ? dusk : noon; scene.backgroundRotation.y = eve ? 0 : 1.41; scene.backgroundIntensity = eve ? 1 : 1.04
    fill.color.set(n === 13 || n === 16 ? 0xffd9a8 : 0xfff2e4); fill.intensity = v.fill ?? .30; fill.position.copy(camera.position); fill.position.y += .2
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .04 : Math.min(o, .30) }
    renderer.render(scene, camera)
  }
  return { renderer, scene, camera, set, render }
}
