import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'
export async function studio({ width, height, quality = 1280, canvas }) {
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); renderer.setSize(width, height, false)
  const scene = new T.Scene(), camera = new T.PerspectiveCamera(45, width / height, .02, 420), light = await daylight(scene, renderer, quality); scene.environmentIntensity = .8; scene.fog = new T.FogExp2(0xd8e2ef, .004)
  const set = await createSet(); scene.add(set.root); const fill = new T.PointLight(0xfff2e4, 0, 3.0); scene.add(fill)
  const glass = {}; for (const k of ['man', 'lady']) { const l = new Set(); set[k].traverse((o) => { if (['Window', 'Tint'].includes(o.material?.name)) l.add(o.material) }); glass[k] = [...l].map((m) => [m, m.opacity]) }
  function render(s) {
    set.pose(s); const v = cameraFor(set, s.name, s.u, s.id, s); if (v.noVan) set.van.visible = false; set.st.payStation.visible = set.st.call.visible = !v.noPay; set.cast.hide(v)
    camera.position.fromArray(v.eye); camera.up.set(0, v.top ? 0 : 1, v.top ? 1 : 0); camera.lookAt(...v.at); camera.fov = v.fov; camera.updateProjectionMatrix(); light.focus(v.at, v.radius); fill.intensity = v.fill ?? 0; fill.position.copy(camera.position); fill.position.y += .15
    for (const [k, l] of Object.entries(glass)) for (const [m, o] of l) { m.transparent = true; m.opacity = v.glass === k ? .04 : Math.min(o, .30) } renderer.render(scene, camera)
  }
  // 証拠の映像：3番の笑い顔を、先に1枚描いて、タブレットに映す
  const shot = document.createElement('canvas'); shot.width = 640; shot.height = 520; { const T3 = 6.6; render({ t: T3, id: '3', name: 'proof', u: 0, ct: 1.1, sec: 1, since: () => 1.1, mouth: { kanamori: { amp: .9, w: { aa: .9 } } } }); const x = shot.getContext('2d'), k = Math.max(640 / width, 520 / height), w = width * k, h = height * k; x.filter = 'contrast(1.05) saturate(.72)'; x.drawImage(renderer.domElement, (640 - w) / 2, (520 - h) * .40, w, h); x.filter = 'none'; x.fillStyle = 'rgba(0,0,0,.5)'; x.fillRect(0, 0, 640, 54); x.fillStyle = '#fff'; x.font = '700 32px "Noto Sans CJK JP"'; x.textBaseline = 'middle'; x.fillText('防犯カメラ 1', 58, 28); x.fillStyle = '#ff3b30'; x.beginPath(); x.arc(32, 28, 11, 0, 7); x.fill() }
  let mode = ''; const draw = render, tablet = (s) => { const m = parseInt(s.id) >= 21 ? 'face' : 'list'; if (m === mode) return; mode = m; if (m === 'list') set.st.record({ plate: '12-34', date: '先週 14:08', frame: shot }); else set.st.tablet((c, w, h) => { c.drawImage(shot, 0, 0, 640, 520, 0, -90, w, w * 520 / 640); c.fillStyle = 'rgba(0,0,0,.55)'; c.fillRect(0, 0, w, 84); c.fillStyle = '#ff3b30'; c.beginPath(); c.arc(54, 43, 17, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = '900 50px "Noto Sans CJK JP"'; c.textAlign = 'left'; c.fillText('先週 14:08', 92, 46) }) }
  return { renderer, scene, camera, set, render(s) { tablet(s); draw(s) } }
}
