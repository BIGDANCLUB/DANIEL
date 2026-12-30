// 試しの画：shots.py から使う。list = [id, カメラ, その番号の声が始まってからの秒, 場面に入ってからの秒]
const who = { 1: 'kirara', 2: 'mama', 3: 'teacher', 4: 'kirara', 5: 'teacher', 6: 'hoso', 7: 'kirara', 8: 'hoso', 9: 'friend', 10: 'kirara', 11: 'hoso', 12: 'kirara', 13: 'hoso', 14: 'kirara', 15: 'teacher', 16: 'kirara', 17: 'police', 18: 'kirara', 19: 'kirara', 20: 'mama', 21: 'kirara', 22: 'police', 23: 'kirara', 24: 'police', 25: 'kirara', 26: 'hoso', 27: 'kirara' }
export async function shots({ list, w = 300, h = 406, cols = 10, file = 'shots' }) {
  const { studio } = await import('./views.mjs'), st = await studio({ width: w, height: h, quality: 1024 }), cv = document.createElement('canvas'); cv.width = w * cols; cv.height = h * Math.ceil(list.length / cols); const x = cv.getContext('2d'); x.font = '15px sans-serif'; x.fillStyle = '#0f0'
  list.forEach(([id, name, c = .6, u = .5], i) => { const n = parseInt(id), m = { amp: .8, w: { aa: .7 } }; st.render({ t: 3 + c + n * 1.37, id: String(id), name, u, ct: c, sec: Math.max(0, u * 1.2), cueU: .5, mouth: { [who[n]]: m } }); x.drawImage(st.renderer.domElement, (i % cols) * w, Math.floor(i / cols) * h); x.fillText(id + ' ' + name + ' ' + c, (i % cols) * w + 5, Math.floor(i / cols) * h + 17) })
  return { [file]: cv.toDataURL('image/jpeg', .9) }
}
export async function where({ pts }) {
  const T = await import('three'), { createSet } = await import('./stage.mjs'), st = await createSet({ actors: false }); st.root.updateMatrixWorld(true); const g = []; st.town.children[0].traverse((o) => { if (o.isMesh) g.push(o) }); const rc = new T.Raycaster()
  return { log: JSON.stringify(pts.map(([x, z]) => { rc.set(new T.Vector3(x, 1.2, z), new T.Vector3(0, -1, 0)); const h = rc.intersectObjects(g, false)[0]; return [x, z, h ? +h.point.y.toFixed(3) : null, h?.object.name.slice(0, 12)] })) }
}
