import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
export async function views({ list, actors = false, w = 330, h = 446, cols = 8, file = 'views' }) {
  const { createSet } = await import('./stage.mjs'), r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); const sc = new T.Scene(), l = await daylight(sc, r, 1024); sc.fog = new T.FogExp2(0xd8e2ef, .004); sc.environmentIntensity = .8
  const set = await createSet({ actors }); sc.add(set.root); const c = new T.PerspectiveCamera(45, w / h, .02, 320), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d')
  list.forEach(([eye, at, fov, s = {}, top], i) => { set.pose({ t: i, id: '1', name: '', u: .5, cueU: .5, mouth: {}, ...s }); c.position.fromArray(eye); c.up.set(0, top ? 0 : 1, top ? -1 : 0); c.fov = fov; c.lookAt(...at); c.updateProjectionMatrix(); l.focus(at, 9); r.render(sc, c); x.drawImage(r.domElement, (i % cols) * w, Math.floor(i / cols) * h) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
export async function shots({ list, w = 240, h = 325, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'; const who = { 2: 'clerk', 7: 'guest', 8: 'clerk', 9: 'manager', 10: 'manager', 13: 'manager', 14: 'manager', 17: 'clerk', 19: 'manager', 21: 'clerk', 25: 'x', 28: 'manager' }
  list.forEach(([id, name, c = .5], i) => { const n = parseInt(id); st.render({ t: 3 + i * 1.37, sec: .55, id, name, u: name === 'end' ? c : .5, cueU: c, mouth: { [who[id] ?? 'tokuda']: { amp: .8, w: { aa: .7 } } }, queue: n >= 7 && n <= 22 ? 7 : 0, exit: n >= 24 ? 1 : 0, go: n === 29 ? c : 0, next: n === 29 ? c : null, screen: n === 25 ? 'late' : n >= 26 ? 'fee' : 'idle', reviews: { 16: 1, 18: 2, 20: 3, 22: 6 }[n] ?? 1, typed: c }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
