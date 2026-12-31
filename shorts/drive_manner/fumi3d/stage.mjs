// DM-021「駐車料金を 踏み倒す男」の舞台：駐車場（park3d）、黒いミニバン、前の車、列の車。＋Z が出口の道へ向かう向き。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { createSet as park, EXIT, ENTRY } from '../park3d/stage.mjs'
import { hero } from '../oneway3d/stage.mjs'
import { reverseLights } from '../oneway3d/equipment.mjs'
import { finish, contact } from '../highway3d/studio.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene), { min, max, atan2, PI } = Math
export const PAY = [EXIT.payX, EXIT.vanZ], TAIL = -8.85
// 出口 → 道へ左折（＋X）する通り道
const way = new T.CatmullRomCurve3([[-1.03, -3.15], [-1.0, -1.5], [-.75, .6], [-.35, 2.9], [.55, 5.2], [2.7, 7.05], [6, 7.72], [12, 7.75], [22, 7.75], [40, 7.75]].map(([x, z]) => new T.Vector3(x, 0, z)), false, 'centripetal'), WL = way.getLength()
const along = (d) => { const u = min(1, max(0, d / WL)), p = way.getPointAt(u), t = way.getTangentAt(u); return [p.x, p.z, atan2(t.x, t.z)] }
export async function createSet({ actors = true } = {}) {
  const [st, v, sd, compact, yellow, mint, dummy] = await Promise.all([park(), hero('../cars3d/out/van.glb', 'van'), hero('../merge3d/out/luxury_sedan.glb', 'luxury'), load('../exit3d/out/mob2_compact.glb'), load('../cars3d/out/kei_yellow.glb'), load('../cars3d/out/kei_mint.glb'), load('../merge3d/out/driver.glb')])
  const root = st.root, van = v.root, sedan = sd.root, back = reverseLights(van); root.add(van, sedan); van.getObjectByName('Pane_-1_2').visible = false
  const paint = (src, hex, name) => { const g = new T.Group(), c = src.clone(), seen = new Map(); c.traverse((o) => { const m = o.material; if (!m) return; if (!seen.has(m) && [name, 'Window', 'Tint', 'Glass', 'Windshield'].includes(m.name)) { const q = m.clone(); if (m.name === name && hex) q.color.setHex(hex); seen.set(m, q) } if (seen.has(m)) o.material = seen.get(m) }); g.add(c); contact(g, 0, 0, 2.5, 4.6, .008, .75); root.add(g); return g }
  const seatIn = (g, x, y, z, k = 1) => { const d = dummy.clone(); d.position.set(x, y, z); d.scale.setScalar(k); g.add(d); return g }
  const man = paint(compact, 0x34506f, 'Paint'), lady = paint(compact, 0xf1efe9, 'Paint'), lead = seatIn(paint(compact, 0xb9c4cc, 'Paint'), -.377, .07, .005), rest = [seatIn(paint(yellow), -.338, .16, 0), seatIn(paint(mint), -.338, .16, 0), seatIn(paint(compact, 0x7c3a3a, 'Paint'), -.377, .07, .005), seatIn(paint(yellow, 0x9fb7a2, 'Body'), -.338, .16, 0)]
  seatIn(sedan, -.438, -.02, -.02)
  const line = [man, lady, ...rest], ZQ = [-9.0, -14.4, -19.4, -24.2, -29.4, -34.4]
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { van: v, man, lady, st }) : null
  function pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, w7 = s.since(7), w6 = s.since(6); let bar = 0, scr = 'idle', at = null, d = 0, L = { brake: false, signal: 'off', phase: s.t }, rev = 0
    for (const o of [...line, lead, sedan]) o.visible = false; van.visible = true
    if (n === 1) { d = 1.1 * k; at = [0, -15 + d, 0] }
    else if (n === 2) { d = 1.9 * k; at = [-.75, -4.9 + d, 0]; lead.visible = true; lead.position.set(-.35, 0, 1.0 + d); lead.rotation.y = .04; bar = 1 }
    else if (n === 3) { d = 13 + 6.2 * k; at = along(d); bar = 1 }
    else if (n === 4) { d = 2.3 * k; at = [ENTRY.x, 5.2 - d, PI]; L.signal = 'left' }
    else if (n === 5 || n === 6) { d = n === 5 ? -1.6 * (1 - smooth(k, 0, 1.3)) : 0; at = [-.55, TAIL + d, 0]; L.brake = n === 6 || k > .9 }
    else if (n < 26 || n === 26) { const q = smooth(w7, .30, 2.02); d = (PAY[1] - TAIL) * q; at = [-.55 + (PAY[0] + .55) * q, TAIL + d, 0]; L.brake = w7 > 1.5 }
    else { const u = max(0, k - .15); d = min(1.15 * u * u, 1.15 * 1.4 * 1.4 + 3.2 * max(0, u - 1.4)); at = along(d); L.signal = 'left' }
    rev = n === 10 ? smooth(k, .15, .35) : 0; if (n === 10) L.brake = true
    v.apply({ x: at[0], z: at[1], yaw: at[2], distance: d, turn: n === 27 ? [.12, .12] : [0, 0], steering: 0, ...L }); back?.set?.(rev)
    if (n >= 5 && n <= 8) { const q = max(0, w6 - .75), z = 1.55 * q * q, p = n === 5 ? [-1.03, -3.04, 0] : along(min(z, 11 + 4 * q)); sedan.visible = z < 30; sd.apply({ x: p[0], z: p[1] + (z < .01 ? .11 : 0), yaw: p[2], distance: z, turn: [0, 0], steering: 0, brake: z < .02, signal: n > 6 ? 'left' : 'off', phase: s.t }) }
    if (n === 6) bar = smooth(k, .20, .75); if (n === 7 || n === 8) bar = 1 - smooth(w7, 1.42, 1.86); if (n === 26) bar = smooth(k, .75, 1.55); if (n === 27) bar = 1
    if (n === 6 || n >= 26) scr = 'paid'; if (n >= 17 && n <= 25) scr = n >= 23 ? 'fee' : 'call'
    if (n >= 11) line.forEach((o, i) => { o.visible = i < (n < 14 ? 4 : 6); o.position.set(i % 2 ? .06 : -.05, 0, ZQ[i] + (n === 14 && i > 3 ? -3.2 * (1 - smooth(k, 0, .8)) : 0)); o.rotation.y = 0 })
    st.gate(bar); st.screen(scr); if (n <= 3 || n === 27) st.aim(at[0], 1.3, at[1]); else st.aim(-1.4, 1.3, -3)
    root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, st, van, sedan, man, lady, lead, line, rig: v, cast, pose }
}
