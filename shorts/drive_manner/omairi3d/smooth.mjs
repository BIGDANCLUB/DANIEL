// 動きのなめらかさを数字で確かめる：30コマで、頭・両手・腰・両足首の速さが、1コマで急に変わる所を出す（カットの中だけ）
export async function check({ from, to }) {
  const T = await import('three'), { createSet } = await import('./stage.mjs'), j = (p) => fetch(new URL('../dm023/film/' + p, import.meta.url)).then((r) => r.json()), [set, shots, lines] = await Promise.all([createSet(), j('shots.json'), j('timing.json')]), c = set.cast, cue0 = {}; for (const s of shots) cue0[parseInt(s.n)] ??= s.cue[0]
  const B = { K: (n) => c.S.getObjectByName(n), A: c.A.bone, B: c.B.bone, P: c.P.bone }, bones = ['head', 'leftHand', 'rightHand', 'hips', 'leftFoot', 'rightFoot'], out = [], slip = [], V = new T.Vector3(); let last = null, key = ''
  for (let i = from; i < to; i++) {
    const t = i / 30, s = shots.find((e) => t >= e.start && t < e.end); if (!s) break; const m = {}; for (const l of lines) if (t >= l.start && t < l.end) m[l.who] = { amp: .6, w: { aa: .5 } }
    set.pose({ t, id: s.n, name: s.name, u: 0, sec: t - s.start, cueU: 0, ct: t - s.cue[0], since: (q) => t - (cue0[q] ?? 0), mouth: m }); const now = {}
    for (const w of 'KABP') if (c.who[w].visible) for (const b of bones) now[w + b] = B[w](b).getWorldPosition(new T.Vector3())
    const k = s.n + s.name + s.start; if (k === key && last) { const v = {}; for (const q in now) if (last.p[q]) { v[q] = now[q].clone().sub(last.p[q]); if (last.v?.[q]) { const a = v[q].clone().sub(last.v[q]).length() * 1000; if (a > 38) out.push([s.n, s.name, i, q, Math.round(a)]) } }
      for (const w of 'KABP') if (now[w + 'hips'] && last.p[w + 'hips']) { const h = v[w + 'hips'], sp = Math.hypot(h.x, h.z) * 30; if (sp > .25) { const f = Math.min(...['leftFoot', 'rightFoot'].map((b) => Math.hypot(v[w + b].x, v[w + b].z) * 30)); if (f > .35) slip.push([s.n, i, w, +sp.toFixed(2), +f.toFixed(2)]) } } last = { p: now, v } } else last = { p: now, v: null }
    key = k
  }
  return { jump: JSON.stringify(out), slip: JSON.stringify(slip) }
}
