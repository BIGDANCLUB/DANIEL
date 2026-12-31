// 試しの画：shots.py から使う。list = [id, カメラ, その番号の声が始まってからの秒, 画の進み]
const who = { 2: 'priest', 6: 'mikoa', 7: 'priest', 12: 'mikoa', 14: 'mikob', 16: 'priest', 18: 'mikob', 19: 'priest', 21: 'mikoa', 22: 'mikob', 23: 'priest', 25: 'priest' }
export async function shots({ list, w = 300, h = 406, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'
  list.forEach(([id, name, c = .6, u = .5], i) => { const n = parseInt(id), m = { amp: .8, w: { aa: .7 } }; st.render({ t: 3 + c + n * 1.37, id: String(id), name, u, ct: c, sec: Math.max(0, u * 1.2), cueU: .5, mouth: { [who[n] ?? 'kanamori']: m } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name + ' ' + c, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
