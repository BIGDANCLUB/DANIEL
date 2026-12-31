// 試しの画：shots.py から使う。list = [id, カメラ, その番号の声が始まってからの秒, 画の進み]
const who = { 2: 'minase', 4: 'minase', 6: 'minase', 10: 'minase', 15: 'minase', 17: 'minase', 19: 'minase', 21: 'minase', 23: 'minase' }, DUR = [0, 2, 1.9, 2, 1.7, 2, 1.7, 1.7, 1.8, 1.7, 2.3, 2, 1.5, 1.2, 2.3, 1.4, 1.9, 1.5, 1.3, 1.5, 1.5, 2.2, 1.7, 2.1, 1.8]
export async function shots({ list, w = 300, h = 406, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'
  list.forEach(([id, name, c = .6, u = .5], i) => { const n = parseInt(id), m = window.QUIET ? { amp: 0, w: {} } : { amp: .8, w: { aa: .7 } }; const begin = (q) => DUR.slice(0, q).reduce((x, y) => x + y + .1, 0); st.render({ since: (q) => begin(n) + c - begin(q), t: begin(n) + c, id: String(id), name, u, ct: c, sec: Math.max(0, u * 1.2), cueU: .5, mouth: { [who[n] ?? 'kirara']: m } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name + ' ' + c, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
