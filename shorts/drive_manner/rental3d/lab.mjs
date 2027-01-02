// 試しの画：shots.py から使う。list = [id, カメラ, その番号の声が始まってからの秒, 画の進み]
export const who = { 2: 'minase', 4: 'minase', 6: 'minase', 10: 'minase', 12: 'minase', 14: 'police', 15: 'police', 16: 'ten', 17: 'minase', 19: 'ten', 20: 'ten', 22: 'minase' }
export async function shots({ list, w = 300, h = 406, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), { num } = await import('./stage.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'; const err = []
  list.forEach(([id, name, c = .6, u = .5], i) => { const n = num(id), m = window.QUIET ? { amp: 0, w: {} } : { amp: .8, w: { aa: .7 } }, b = (q) => (q - 1) * 2.05; try { st.render({ since: (q) => b(n) + c - b(q), t: b(n) + c, id: String(id), name, u, ct: c, sec: u * 1.2, cueU: .5, mouth: { [who[id] ?? 'otoko']: m } }) } catch (e) { err.push(id + name + ' ' + e.message + ' ' + String(e.stack).split('\n')[1]); return } x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name + ' ' + c, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9), err: JSON.stringify(err) }
}
