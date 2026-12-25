import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
export async function views({ list, actors = false, w = 420, h = 568, cols = 6, file = 'views', s = {} }) {
  const { createSet } = await import('./stage.mjs'); const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); const sc = new T.Scene(), l = await daylight(sc, r, 1024); sc.fog = new T.FogExp2(0xd8e2ef, .004)
  const set = await createSet({ actors }); sc.add(set.root); const c = new T.PerspectiveCamera(45, w / h, .02, 320), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); const names = new Set(); set.ev.traverse((o) => o.material && names.add(o.material.name)); console.log('EV', [...names].join(), JSON.stringify(set.ev.getObjectByName('World')?.userData ?? {}).slice(0, 600))
  list.forEach(([eye, at, fov, top, extra], i) => { set.pose({ t: i * .7, id: '1', name: '', u: .5, cueU: .5, mouth: {}, plugged: 1, left: 30, ...s, ...extra }); c.position.fromArray(eye); c.up.set(0, top ? 0 : 1, top ? -1 : 0); c.fov = fov; c.lookAt(...at); c.updateProjectionMatrix(); l.focus(at, 9); r.render(sc, c); x.drawImage(r.domElement, (i % cols) * w, Math.floor(i / cols) * h) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
export async function shots({ list, w = 300, h = 406, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'
  list.forEach(([id, name, c = .5], i) => { const n = parseInt(id), m = { amp: .8, w: { aa: .7 } }, who = [3, 4, 5, 10, 12, 14, 18, 19].includes(n) ? 'evman' : 'kanamori'; st.render({ t: 3 + i * 1.37, id, name, u: .5, cueU: c, mouth: { [who]: m }, arrive: n === 1 && name === 'arrive' ? c : 1, ev: n < 3 ? 0 : name === 'evArrive' ? c : 1, plugged: n > 5 || name === 'port', left: n < 15 ? 30 : 12, done: n > 15, queue: n === 26 }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
// 歩きの確かめ：着いている足首のずれ(mm) と、コマ送りの画
export async function gait({ w = 250, h = 338, n = 12 }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * n; cv.height = h * 2; const x = cv.getContext('2d'), out = {}
  for (const [row, id, name, who] of [[0, '2', 'leave', 'S'], [1, '14', 'eWalk', 'M']]) {
    const tr = { left: [], right: [] }; for (let i = 0; i < 60; i++) { st.set.pose({ t: 5 + i / 60, sec: i / 60, id, name, u: i / 60, cueU: .5, mouth: {}, arrive: 1, ev: row, plugged: row }); const r = st.set.cast[who]; r.updateMatrixWorld(true); for (const s of ['left', 'right']) { const p = new T.Vector3(); r.getObjectByName(s + 'Toes')?.getWorldPosition(p) ?? r.getObjectByName(s + 'Foot').getWorldPosition(p); tr[s].push(p.toArray()) } }
    let worst = 0, sum = 0, k = 0; for (const s of ['left', 'right']) for (let i = 1; i < 60; i++) { const [a, b] = [tr[s][i - 1], tr[s][i]], low = Math.min(...tr[s].map((q) => q[1])); if (a[1] < low + .012 && b[1] < low + .012) { const m = Math.hypot(b[0] - a[0], b[2] - a[2]) * 1000; worst = Math.max(worst, m); sum += m; k++ } } out[name] = { 'mm/コマ平均': +(sum / k).toFixed(2), 最大: +worst.toFixed(2), 着地コマ: k }
    for (let i = 0; i < n; i++) { st.render({ t: 5 + i / 15, sec: i / 15, id, name, u: i / 15 / .8, cueU: .5, mouth: {}, arrive: 1, ev: row, plugged: row, left: 30 }); x.drawImage(st.renderer.domElement, i * w, row * h) }
  }
  return { ...out, gait: cv.toDataURL('image/jpeg', .9) }
}
