export async function shots({ list, w = 240, h = 325, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; const who = { 5: 'clerk', 8: 'clerk', 10: 'minase', 12: 'clerk', 14: 'minase', 17: 'otoko', 21: 'clerk', 23: 'otoko', 24: 'boss', 26: 'clerk', 28: 'clerk', 30: 'minase', 31: 'boss', 32: 'clerk' }
  list.forEach(([id, name, c = .5], i) => { st.render({ t: 3.66 + i * .704225, ct: c * 1.7, id, name, u: name === 'end' ? c : .5, cueU: c, mouth: { [who[id] ?? 'kirara']: { amp: .8, w: { aa: .7 } } } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillStyle = '#0f0'; x.fillText(id + ' ' + name, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
// 動きのなめらかさを測る：全コマ（毎秒30コマ）で、手・頭・小物が1コマに何cm動いたか。速すぎる所を出す
export async function track({ fps = 30, limit = 4.5 }) {
  const T = await import('three'), { studio } = await import('./views.mjs'), st = await studio({ width: 32, height: 40, quality: 64 }), J = (p) => fetch(p).then((r) => r.json()), shots = await J('/dm016/film/shots.json'), { set } = st, C = set.cast, car = C.R.parent, prev = {}, bad = [], top = {}, V = new T.Vector3()
  const P = { 'キララ右手': [C.R, 'rightHand', car], 'キララ左手': [C.R, 'leftHand', car], 'キララ頭': [C.R, 'head', car, [0, .12, .16]], '店員右手': [C.clerk.r, 'rightHand', C.clerk.r], '店員左手': [C.clerk.r, 'leftHand', C.clerk.r], '店員頭': [C.clerk.r, 'head', C.clerk.r, [0, .1, .12]], '店長右手': [C.boss.r, 'rightHand', C.boss.r], '店長頭': [C.boss.r, 'head', C.boss.r, [0, .1, .12]] }, phone = car.children.find((o) => o.isMesh && o.geometry.type === 'BoxGeometry' && o.geometry.parameters.height === .152)
  for (let i = 0; i / fps < shots.at(-1).end; i++) { const t = i / fps, c = shots.find((s) => t >= s.start && t < s.end); if (!c) continue; const s = { t, id: c.n, name: c.name, u: 0, sec: t - c.start, cueU: 0, mouth: {}, ct: t - c.cue[0], inside: ['cFront', 'cClose', 'bFront', 'staff', 'fries'].includes(c.name) }; set.pose(s)
    const key = c.n; for (const [k, [r, b, f, o]] of [...Object.entries(P), ...(phone.visible ? [['電話', [null, phone, car]]] : [])]) { const q = r ? r.getObjectByName(b) : b, p = f.worldToLocal(q.localToWorld(V.set(...(o ?? [0, 0, 0])))).clone(), a = prev[k]; const same = a && a.i === i - 1 && a.key === key && a.in === s.inside; if (same) { const d = a.p.distanceTo(p) * 100; if (d > (top[k]?.[0] ?? 0)) top[k] = [+d.toFixed(1), key, +s.ct.toFixed(2)]; if (d > limit) bad.push([k, key, +s.ct.toFixed(2), +d.toFixed(1)]) } prev[k] = { i, p, key, in: s.inside } } }
  return { '1コマの最大cm': top, '速すぎる所': bad }
}


// 水無瀬の手の形の試し（本番の動きは使わない）：cands＝[{sides,d,f,t,th}]
export async function hands({ cands, w = 480, h = 600, cols = 4 }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(cands.length / cols); const x = cv.getContext('2d'), Mi = st.set.cast.Mi, old = Mi.pose; x.font = '22px sans-serif'
  cands.forEach((g, i) => { Mi.pose = (o) => old({ ...o, act: g.sides.length ? (hd, q, open) => { for (const [sd, m] of [['left', 1], ['right', -1]]) if (g.sides.includes(sd)) { hd(sd, [g.d[0] * m, g.d[1], g.d[2]], [m, -1, -.2], [g.f[0] * m, g.f[1], g.f[2]], [g.t[0] * m, g.t[1], g.t[2]], .1); open(sd, g.s ?? 'open') } } : null })
    st.render({ t: 51, ct: .9, id: '30', name: 'mClose', u: .5, cueU: .6, mouth: { minase: { amp: .8, w: { aa: .5 } } } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillStyle = '#0f0'; x.fillText(String(i + 1), (i % cols) * w + 8, Math.floor(i / cols) * h + 24) })
  return { hands: cv.toDataURL('image/jpeg', .92) }
}
// 新しい手（v7）の確かめ：運転席の構図で、形と左右を並べる
export async function minase7({ list, w = 400, h = 480, cols = 5 }) {
  const T = await import('three'), { studio } = await import('./views.mjs'), { minase } = await import('../cpp_avatar/minase.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), { set } = st, old = set.cast.Mi, mi = await minase(set.man); old.group.visible = false; old.pose = (o) => mi.pose({ ...o, act: undefined, ...cur }); let cur = {}
  const cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d')
  list.forEach((g, i) => { cur = g; st.render({ t: 51 + i * .07, ct: g.k ?? .9, id: '30', name: 'mF', u: .5, cueU: .6, mouth: { minase: { amp: .8, w: { aa: .5 } } } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h) })
  return { minase7: cv.toDataURL('image/jpeg', .92) }
}
