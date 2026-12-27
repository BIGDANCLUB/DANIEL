// DM-012 の1コマ。時計（shots・timing・mouth）→ 演技 → 3D → 見出しと字幕。
import { studio } from '/market3d/views.mjs'
import { pull, spot } from '/safe.mjs'
const json = (p) => fetch(new URL(p, import.meta.url)).then((r) => r.json())
async function art(n) { const im = new Image(); im.src = new URL('.work/art/' + n + '.png', import.meta.url); await im.decode(); return im }
const vowel = { a: 'aa', i: 'ih', u: 'ou', e: 'ee', o: 'oh' }, clamp = (v) => Math.min(1, Math.max(0, v))
export async function build(w, fps) {
  const h = (w * 16) / 9, H = h - Math.round((458 * w) / 1080)
  const [st, shots, cards, lines, tracks] = await Promise.all([
    studio({ width: w, height: H, quality: w === 1080 ? 2048 : w === 540 ? 1280 : 1024 }), json('shots.json'), json('captions.json'), json('timing.json'), json('.work/mouth.json')])
  const [header, ...subs] = await Promise.all(['title', ...cards.map((c) => c.art)].map(art))
  const view = pull(st.camera, w, H)
  st.renderer.toneMappingExposure = 1.06
  const canvas = document.createElement('canvas'); canvas.width = w; canvas.height = h
  const ctx = canvas.getContext('2d', { alpha: false }); ctx.scale(w / 1080, w / 1080); ctx.imageSmoothingQuality = 'high'
  function voices(t) {   // 2人の声が重なる所があるので、人ごとに口の形を出す
    const m = {}
    for (const l of lines) {
      if (t < l.start || t >= l.end) continue
      const v = (m[l.who] ??= { amp: 0, w: { aa: 0, ih: 0, ou: 0, ee: 0, oh: 0 } }), d = tracks[l.n], p = Math.floor((t - l.start) * 100)
      for (const [k, g] of [[-2, .11], [-1, .21], [0, .36], [1, .21], [2, .11]]) { const [c, a] = d[p + k] ?? ['n', 0]; if (!vowel[c]) continue; const x = g * Math.min(1, a * 1.1) * clamp((l.end - t) / .07); v.w[vowel[c]] += x; v.amp += x }
      if (v.amp < .06) { v.amp = 0; for (const k in v.w) v.w[k] = 0 }
    }
    return m
  }
  function sample(t) {
    const c = shots.find((e) => t >= e.start && t < e.end) ?? shots.at(-1)
    const n = parseInt(c.n), u = (t - c.start) / (c.end - c.start), nm = c.name
    return { t, id: c.n, name: nm, u, sec: t - c.start, cueU: clamp((t - c.cue[0]) / (c.cue[1] - c.cue[0])), mouth: voices(t), queue: n >= 7 && n <= 22 ? 7 : 0, exit: n >= 24 ? 1 : 0, go: c.n === '29' ? clamp((t - c.cue[0]) / 2.2) : 0, next: nm === 'end' ? clamp(u * 1.05) : null, screen: n === 25 ? 'late' : n >= 26 ? 'fee' : 'idle', reviews: { 16: 1, 18: 2, 20: 3, 22: 6 }[n] ?? 1, typed: nm === 'app' ? clamp(u * 1.5) : 1 }
  }
  return (i) => {
    const t = i / fps, s = sample(t)
    view(s.name === 'app' && parseInt(s.id) !== 22)
    st.render(s)
    if (st.renderer.getContext().isContextLost()) throw Error('WebGL context lost')
    ctx.drawImage(st.renderer.domElement, 0, 458, 1080, 1462);
    if (parseInt(s.id) >= 23) { ctx.save(); ctx.beginPath(); ctx.rect(0, 458, 1080, 1462); ctx.clip(); ctx.globalCompositeOperation = 'multiply'; const g = ctx.createLinearGradient(0, 458, 0, 1920); g.addColorStop(0, '#ffb48a'); g.addColorStop(.55, '#f0b59a'); g.addColorStop(1, '#b59ab8'); ctx.fillStyle = g; ctx.globalAlpha = s.name === 'machine' ? .40 : .64; ctx.fillRect(0, 458, 1080, 1462); ctx.restore() } /* 夕方 */ if (w !== 1080) ctx.drawImage(header, 0, 0)   // 本番の文字は compose.py で重ねる
    const active = []
    for (const [j, c] of cards.entries()) if (t >= c.start && t < c.end) {
      const im = subs[j], [x, y] = spot(c, im)
      if (w !== 1080) ctx.drawImage(im, x, y); active.push(c.art)
    }
    return [canvas.toDataURL('image/jpeg', .968).split(',')[1], { i, cut: s.id + ' ' + s.name, active }]
  }
}
