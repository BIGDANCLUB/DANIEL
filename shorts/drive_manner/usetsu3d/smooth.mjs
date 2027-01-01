// 動きのなめらかさを数字で確かめる：30コマで、頭・両手・腰・両足首の速さが、1コマで急に変わる所を出す（カットの中だけ）
export async function check({ from, to }) {
  const T = await import('three'), { createSet } = await import('./stage.mjs'), j = (p) => fetch(new URL('../dm022/film/' + p, import.meta.url)).then((r) => r.json()), [set, shots, lines] = await Promise.all([createSet(), j('shots.json'), j('timing.json')]), c = set.cast, cue0 = {}; for (const s of shots) cue0[parseInt(s.n)] ??= s.cue[0]
  const H = { K: 'rvan', S: 'S', P: 'P', C: 'C' }, out = [], V = new T.Vector3(); let last = null, key = ''
  const nodes = {}, add = (k, r, names) => { for (const b of names) { const o = r.getObjectByName(b); if (o) nodes[k + b] = o } }, N = ['head', 'leftHand', 'rightHand', 'hips', 'leftFoot', 'rightFoot']
  set.van.traverse((o) => { if (N.includes(o.name)) nodes['K' + o.name] = o }); for (const k of 'SPC') add(k, c.who[k], N); nodes.Mhead = c.head.M; nodes.Ehead = c.head.E
  for (let i = from; i < to; i++) {
    const t = i / 30, s = shots.find((e) => t >= e.start && t < e.end); if (!s) break; const m = {}; for (const l of lines) if (t >= l.start && t < l.end) m[l.who] = { amp: .6, w: { aa: .5 } }
    set.pose({ t, id: s.n, name: s.name, u: 0, sec: t - s.start, cueU: 0, ct: t - s.cue[0], since: (q) => t - (cue0[q] ?? 0), mouth: m }); const now = {}
    for (const [k, o] of Object.entries(nodes)) { const r = k[0] === 'K' || k[0] === 'M' ? (k[0] === 'K' ? set.van : set.mina) : set.root, w = o.getWorldPosition(new T.Vector3()); now[k] = r.worldToLocal(w) }
    now.van = set.van.position.clone(); now.mina = set.mina.position.clone()
    const k = s.n + s.name; if (k === key && last) { const v = {}; for (const q in now) { v[q] = now[q].clone().sub(last.p[q]); if (last.v?.[q]) { const a = v[q].clone().sub(last.v[q]).length() * 1000; if (a > 38) out.push([s.n, s.name, i, q, Math.round(a)]) } } last = { p: now, v } } else last = { p: now, v: null }
    key = k
  }
  return { jump: JSON.stringify(out) }
}
