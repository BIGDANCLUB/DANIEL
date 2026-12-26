export async function shots({ list, w = 240, h = 325, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; const who = { 4: 'otoko', '5': 'onna', '5b': 'otoko', 7: 'otoko', 10: 'waki', 12: 'waki', '13b': 'otoko', 15: 'otoko', 16: 'otoko', 19: 'onna', '19b': 'otoko', 21: 'otoko', 22: 'onna', 24: 'otoko' }
  list.forEach(([id, name, c = .5], i) => { st.render({ t: 3.66 + i * .704225, ct: c * 1.7, id, name, u: name === 'end' ? c : .5, cueU: c, mouth: { [who[id] ?? 'tokuda']: { amp: .8, w: { aa: .7 } } } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillStyle = '#0f0'; x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
