// 試しの画：shots.py から使う。list = [id, カメラ, その番号の声が始まってからの秒, 画の進み]
const who = { 6: 'machine', 9: 'machine', 11: 'otoko', 14: 'onna', 15: 'otoko', 17: 'machine', 19: 'staff', 21: 'staff', 23: 'staff', 26: 'machine' }, DUR = [0, 3.3, 2.74, 2.15, 2.32, 2.11, 1.22, 1.48, .45, 1.61, 1.73, 1.33, 1.92, 1.22, .9, 1.79, 1.97, 1.5, 1.2, 1.97, 1.56, 1.53, .45, 2.03, 1.2, 1.96, 2.05, 1.37]
export async function shots({ list, w = 300, h = 406, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'
  list.forEach(([id, name, c = .6, u = .5], i) => { const n = parseInt(id), m = { amp: .8, w: { aa: .7 } }, begin = (q) => DUR.slice(0, q).reduce((x, y) => x + y + .1, 0); st.render({ since: (q) => begin(n) + c - begin(q), t: begin(n) + c, id: String(id), name, u, ct: c, sec: Math.max(0, u * 1.2), cueU: .5, mouth: { [who[n] ?? 'kanamori']: m } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name + ' ' + c, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
