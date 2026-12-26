export async function shots({ list, w = 240, h = 325, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0', 0; const man = [12, 15, 16, 18, 19, 22, 24, 25, 26, 30]
  list.forEach(([id, name, c = .5], i) => { const n = parseInt(id); st.render({ t: 3 + i * 1.37, sec: .55, ct: c * 1.2, id, name, u: name === 'end' ? c : .5, cueU: c, mouth: { [man.includes(n) ? 'kowamote' : 'kanamori']: { amp: .8, w: { aa: .7 } } }, toss: name === 'throw' ? c : -1, drop: name === 'pick' ? min1(c * 1.6) : 1, lift: name === 'pick' && c > .65 ? (c - .65) / .35 : 0, pass: n === 31 ? c : 0 }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
const min1 = (v) => Math.min(1, v)
