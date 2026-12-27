export async function shots({ list, w = 240, h = 325, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; const who = { 4: 'otoko', 5: 'otoko', 6: 'otoko', 8: 'minase', 9: 'minase', 15: 'otoko', 17: 'walker', 18: 'busman', 22: 'minase', 23: 'otoko' }
  list.forEach(([id, name, c = .5], i) => { st.render({ t: 3.66 + i * .704225, ct: c * 1.7, id, name, u: name === 'end' ? c : .5, cueU: c, mouth: { [who[parseInt(id)] ?? 'tokuda']: { amp: .8, w: { aa: .7 } } } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillStyle = '#0f0'; x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
// 動きのなめらかさを測る（毎秒30コマ。1コマに動いた cm の最大と、速すぎる所）
export async function track({ ids, len = 1.9, limit = 5 }) {
  const T = await import('three'), { studio } = await import('./views.mjs'), st = await studio({ width: 32, height: 40, quality: 64 }), { set } = st, C = set.cast, V = new T.Vector3(), top = {}, bad = [], q = (r) => (n) => r.getObjectByName(n)
  const P = { '得田右手': [C.tb, 'rightHand', set.car], '得田左手': [C.tb, 'leftHand', set.car], '得田頭': [C.tb, 'head', set.car, [0, .12, .16]], '水無瀬右手': [C.Mi.bone, 'rightHand', set.lady], '水無瀬左手': [C.Mi.bone, 'leftHand', set.lady], '水無瀬頭': [C.Mi.bone, 'head', set.lady, [0, .12, .16]], '男の頭': [(n) => C.A.bone(n), 'head', set.man, [0, .12, .16]] }
  if (C.bus) Object.assign(P, { 'バス待ち右手': [C.bus.b, 'rightHand', C.bus.r], 'バス待ち左手': [C.bus.b, 'leftHand', C.bus.r], 'バス待ち頭': [C.bus.b, 'head', C.bus.r, [0, .1, .12]] }); if (C.w) Object.assign(P, { '歩行者右手': [C.w.b, 'rightHand', C.w.r], '歩行者頭': [C.w.b, 'head', C.w.r, [0, .1, .12]] })
  for (const id of ids) { const prev = {}; for (let i = 0; i < len * 30; i++) { const ct = i / 30; set.pose({ id, name: 'x', t: 20 + ct, ct, sec: ct, u: ct / len, cueU: ct / len, mouth: {} }); for (const [k, [b, n, f, o]] of Object.entries(P)) { const p = f.worldToLocal(b(n).localToWorld(V.set(...(o ?? [0, 0, 0])))).clone(), a = prev[k]; if (a) { const d = a.distanceTo(p) * 100; if (d > (top[k]?.[0] ?? 0)) top[k] = [+d.toFixed(1), id, +ct.toFixed(2)]; if (d > limit) bad.push([k, id, +ct.toFixed(2), +d.toFixed(1)]) } prev[k] = p } } }
  return { '最大cm': top, '速すぎる所': bad.slice(0, 40), '数': bad.length }
}
