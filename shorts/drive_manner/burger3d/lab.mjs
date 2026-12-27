export async function shots({ list, w = 240, h = 325, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; const who = { 5: 'clerk', 8: 'clerk', 10: 'otoko', 12: 'clerk', 14: 'onna', 17: 'otoko', 21: 'clerk', 23: 'onna', 24: 'boss', 26: 'clerk', 28: 'clerk', 30: 'otoko', 31: 'boss', 32: 'clerk' }
  list.forEach(([id, name, c = .5], i) => { st.render({ t: 3.66 + i * .704225, ct: c * 1.7, id, name, u: name === 'end' ? c : .5, cueU: c, mouth: { [who[id] ?? 'kirara']: { amp: .8, w: { aa: .7 } } } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillStyle = '#0f0'; x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
