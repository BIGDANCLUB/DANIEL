// DM-019「救急車の通し方・上級編」の舞台。大通りと交差点＝jam3d の町、一方通行＝oneway3d の細い道（車2台分に広げて使う）。
// 西（−X）へ進む。L＝左車線 z 5.25、R＝右車線 z 1.75。進む向きの「左」は ＋Z。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { signals } from '../slope3d/stage.mjs'
import { hero } from '../oneway3d/stage.mjs'
import { createFleet } from '../jam3d/fleet.mjs'
import { ambulance } from '../ambulance3d/ambulance.mjs'
import { ease as E } from '../aori3d/motion.mjs'
export const LEFT = 5.25, RIGHT = 1.75, XM = 92, X2 = 66, X0 = -112, X1 = 150, RX = 63, RZ = 10.1, HL = 2.1, VL = 2.55, AL = 2.8, VSTOP = XM - 12.2
const { PI, abs, max, min, sin } = Math, load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
// 細い道（|x|<1.7・z>14）の両側を .95m ずつ外へ動かして、道幅を 3.4m → 5.3m にする
const spread = (x, z) => { const k = T.MathUtils.smoothstep(z, 9, 15), a = T.MathUtils.smoothstep(abs(x), .55, 1.55); return Math.sign(x) * .95 * k * a }
function widen(g) { const V = new T.Vector3(), L = []; g.updateMatrixWorld(true); g.traverse((o) => o.isMesh && L.push(o)); for (const o of L) { const q = o.geometry = o.geometry.clone(), P = q.attributes.position, A = new Float32Array(P.count * 3), inv = o.matrixWorld.clone().invert(); for (let i = 0; i < P.count; i++) { V.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); if (o.name !== 'Direction204' && o.parent?.name !== 'Direction204') V.x += spread(V.x, V.z); V.applyMatrix4(inv).toArray(A, i * 3) } q.setAttribute('position', new T.BufferAttribute(A, 3)); q.computeBoundingSphere(); q.computeBoundingBox() } }
export async function createSet({ actors = true } = {}) {
  const root = new T.Group(), [src, compact, v, town, amb, patrol, props, fleet] = await Promise.all([load('../oneway3d/out/oneway.glb'), load('../exit3d/out/mob2_compact.glb'), hero('../cars3d/out/van.glb', 'van'), load('../jam3d/out/cross.glb'), ambulance(), load('../highway3d/out/patrol.glb'), load('../gas3d/out/props.glb'), createFleet(root, 112)]), heads = signals(src)
  const big = new T.Group(), alley = new T.Group(); root.add(big, alley); big.add(town)
  for (const [n, x, z, ry] of [['WestOut', -10.2, 8.03, 0], ['EastOut', 10.2, -8.03, 0], ['WestIn', 5.0, 10.2, -PI / 2], ['EastIn', -5.0, -10.2, -PI / 2]]) { const o = src.getObjectByName(n); o.removeFromParent(); o.position.set(x, .12, z); o.rotation.y = ry; big.add(o) }
  alley.add(src); widen(src); const lamp = (main, cross) => { for (const [n, l] of Object.entries(heads.heads)) { const want = /Out/.test(n) ? main : cross; for (const [tone, m] of Object.entries(l)) m.emissiveIntensity = tone === want ? 4.2 : 0 } }
  const stops = new Map(), own = (r) => { const L = [], seen = new Map(); r.traverse((o) => { const m = o.material; if (!m || !['Stop', 'Brake strip'].includes(m.name)) return; if (!seen.has(m)) { const q = m.clone(); seen.set(m, q); L.push([q, q.emissiveIntensity]) } o.material = seen.get(m) }); stops.set(r, L) }, brake = (r, on) => { if (r.userData.kind) { r.userData.brake = on; return } for (const [m, b] of stops.get(r) ?? []) { m.emissive?.setHex(on ? 0xff2a18 : 0xb01208); m.emissiveIntensity = on ? 6 : b * .5 } }
  const make = (hex) => { const g = new T.Group(), c = compact.clone(), seen = new Map(); c.traverse((o) => { const m = o.material; if (!m) return; if (!seen.has(m) && ['Paint', 'Window', 'Tint'].includes(m.name)) { const q = m.clone(); if (m.name === 'Paint') q.color.setHex(hex); seen.set(m, q) } if (seen.has(m)) o.material = seen.get(m) }); g.add(c); contact(g, 0, 0, 2.6, 4.9, .008, .7); root.add(g); own(g); g.userData.len = 4.2; return g }
  const man = make(0x34506f), lady = make(0xf1efe9), mina = make(0x9ed6c6), van = v.root; root.add(van, amb, patrol); contact(patrol, 0, 0, 2.7, 5.4, .008, .8); van.userData.len = 5.1
  const cones = [], P = { Ticket: props.getObjectByName('Ticket') }; P.Ticket.removeFromParent(); { const c = props.getObjectByName('Cone'); c.removeFromParent(); for (const [x, z] of [[.42, 25.6], [.40, 28.4], [.42, 31.2], [.95, 33.0], [1.95, 33.1]]) { const o = c.clone(); o.position.set(x, .012, z); o.scale.setScalar(1.15); alley.add(o); cones.push(o) } }
  // ウインカー（どの車にも付けられる、だいだい色の光）
  const wink = Array.from({ length: 12 }, () => { const s = new T.Sprite(new T.SpriteMaterial({ map: glowMap(), color: 0xff8a14, blending: T.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })); s.scale.setScalar(.62); root.add(s); return s }); let wn = 0
  const signal = (o, side, t) => { if (!o.visible || (t % .72) > .40) return; o.updateMatrixWorld(true); const l = (o.userData.len ?? 4.5) / 2; for (const z of [-l + .03, l - .16]) { const s = wink[wn++]; if (!s) return; s.visible = true; s.position.copy(o.localToWorld(new T.Vector3(side * .74, .82, z))) } }
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { man, lady, mina, van: v, amb, P }) : null
  const RANGE = { L: [0, 26], R: [26, 26], E1: [52, 16], E2: [68, 16], S: [84, 10], N: [94, 10], T: [5, 1] }, YAW = { W: -PI / 2, E: PI / 2, S: PI, N: 0 }
  const at = (o, x, z, dir = 'W', yaw = 0) => { o.visible = true; o.rotation.order = 'YXZ'; o.scale.setScalar(1); if (o === van) v.apply({ x, z, yaw: YAW[dir] + yaw, distance: -x, turn: [0, 0], steering: 0, brake: false, reverse: false, hazards: false, signal: 'off', phase: 0 }); else { o.rotation.set(0, YAW[dir] + yaw, 0); o.position.set(x, 0, z) } if (o === amb) amb.travel(dir === 'S' ? -z : -x); if (dir === 'W' || dir === 'E') if (x < X0 + 2.5 || x > X1 - 2.5) o.visible = false; return o }
  const WAY = { L: ['W', LEFT, 1], R: ['W', RIGHT, 1], E1: ['E', -1.75, -1], E2: ['E', -5.25, -1], S: ['S', -1.75, 1], N: ['N', 1.75, -1] }, none = new T.Object3D(), ride = (c, i) => { const [a, n] = RANGE[c]; return i < n ? fleet.cars[a + i] : none }, size = (c, i) => ride(c, i).userData.len ?? 4.5
  // mv(x, i)＝[前へ, 横（左が＋）, 向き]：1台ずつのずらし方
  const put = (c, i, p, b = false, mv) => { const o = ride(c, i), [dir, q] = WAY[c]; if (o === none) return o; const d = mv ? mv(p, i) : [0, 0, 0]; dir === 'W' || dir === 'E' ? at(o, p - d[0], q + d[1], dir, d[2]) : at(o, q, p, dir); brake(o, b); return o }
  const file = (c, i0, front, k, { gap = 1.6, b = true, mv } = {}) => { const sg = WAY[c][2]; let p = front; for (let j = 0; j < k; j++) { const l = size(c, i0 + j); put(c, i0 + j, p + sg * l / 2, b, mv); p += sg * (l + gap) } return p }
  const ahead = (c, i0, tail, k, { gap = 1.6, b = true, mv, stop = X0 } = {}) => { let p = tail; for (let j = 0; j < k; j++) { const l = size(c, i0 + j); if (p - l < stop) break; put(c, i0 + j, p - l / 2, b, mv); p -= l + gap } }
  const state = { marks: [], place: 'big' }, RED = '#ff3a2e', GRN = '#22c76a'
  function pose(s) {
    const n = parseInt(s.id), t = s.ct ?? 0, g = s.t, nm = s.name; for (const o of [...fleet.cars, man, lady, mina, van, amb, patrol]) o.visible = false; for (const o of [man, lady, mina]) brake(o, false); for (const o of wink) o.visible = false; wn = 0
    const M = state.marks = []; state.place = n === 14 || n === 15 ? 'alley' : 'big'; big.visible = state.place === 'big'; alley.visible = !big.visible; let main = 'green'
    const ring = (o, r, t0 = .1, y = .9, c = RED) => M.push({ type: 'circle', at: Array.isArray(o) ? o : [o.position.x, y, o.position.z], r, t0, c }), arrow = (a, b, t0, c = GRN) => M.push({ type: 'arrow', from: a, to: b, t0, c }), wave = (t0 = 0) => M.push({ type: 'wave', at: amb.localToWorld(new T.Vector3(0, 2.45, 2.35)).toArray(), t0 })
    const east = (sp = 7) => { const m = X1 - X0; for (const [c, k, w, o] of [['E1', 9, sp, 3], ['E2', 8, sp * .9, 15]]) for (let i = 0; i < k; i++) put(c, i, X0 + (((i * m / k + o + w * g) % m) + m) % m) }
    // ---- その1：左の水無瀬が前をつめない → 右の車が1台ずつ入る → 右が空く
    if (n <= 6 || n >= 16 && n <= 22) {
      const fin = n >= 16, w = fin ? 9 : n < 3 ? 0 : n === 3 ? t : n === 4 ? 1.9 + t : n === 5 ? 4.5 + t : 7; east(); at(mina, XM, LEFT); brake(mina, true); const creep = n < 3 ? .5 * g : 0
      const d = fin ? 16.8 : w < 2 ? 3.2 * w * w : min(54, 12.8 + 11 * (w - 2)); ahead('L', 0, XM - HL - 1.7 - d + (n < 3 ? -.25 * sin(g) : 0), 12, { b: n < 3 || fin || w < .1 })
      if (!fin) { file('L', 12, XM + HL + 1.7, 9); const X = [XM - 9.4, XM - 2.0, XM + 5.4, XM + 12.9], go = max(0, w - 1.5), tr = min(25.6, go < 1 ? 3.6 * go * go : 3.6 + 7.2 * (go - 1)); ahead('R', 0, XM - 9.4 - 4.0 - d * 1.1, 10, { b: w < .1 })
        X.forEach((x0, i) => { const o = i === 1 ? man : ride('R', [12, 0, 11, 15][i]), x = x0 - tr, u = E(x, XM - 6.4, XM - 14.5) , z = RIGHT + (LEFT - RIGHT) * u, turn = x > XM - 14.5 && x < XM - 6.4 ? .30 * 4 * u * (1 - u) : 0; at(o, x, z, 'W', turn); brake(o, w < 1.5 || tr > 25); if (w > 1.0 && u < .95 && w < 6.5) signal(o, 1, g) }); const ax = n === 6 ? XM + 11 - 11.5 * t : n === 5 ? XM + 29 - 3 * t : XM + 30.5; at(amb, ax, RIGHT); file('R', 16, max(XM + 30.5, ax) + AL + 3.2, 6)
        if (n === 3) { ring(mina, 2.9, .12); if (t > .7) arrow([XM - 5.5, 1.2, LEFT], [XM - 3.6 - d * .8, 1.2, LEFT], .75) } if (n === 4) arrow([XM - 6.5, 1.5, RIGHT], [XM - 13.5, 1.5, LEFT - .4], .15); if (n === 5 && nm !== 'mF') arrow([XM + 14, 1.3, RIGHT], [XM - 16, 1.3, RIGHT], .15) }
      else { // オチ：金森が空いた右車線へ出て、先で止まる
        const q = max(0, t - .55), vx = n === 16 ? XM + 7.0 : n === 17 ? XM + 7.0 - 1.75 * q * q : n === 18 ? max(VSTOP, XM + 1.3 - 6.6 * t) : VSTOP, u = n === 16 ? 0 : n === 17 ? E(t, .55, 1.75) : 1, out = n === 22 ? E(t, .05, 1.05) : 0, X = vx - 2.6 * out, Z = LEFT + (RIGHT - LEFT) * (u - out); at(van, X, Z, 'W', -.24 * 4 * u * (1 - u) + .30 * 4 * out * (1 - out)); v.lights.set?.({ brake: n === 16 || n === 18 && vx < XM - 9 || n >= 19 && n < 22, signal: n === 22 ? 'left' : 'off', hazards: false, phase: g, reverse: false })
        file('L', 12, XM + HL + (n === 16 || n === 17 ? 9.0 : 1.7) , 9); const clear = n < 20 ? 0 : n === 20 ? 2.6 * max(0, t - .4) ** 2 : 60; ahead('R', 0, VSTOP - VL - 1.0 - clear, 10, { b: clear < .1 })
        const ax = n === 16 ? XM + 74 - 12 * t : n === 17 ? XM + 52 - 9 * t : n === 18 ? XM + 30 - 8 * t : n === 19 ? VSTOP + VL + AL + 1.3 + 12 * (1 - E(t, 0, 1.1)) : n === 22 ? VSTOP + VL + AL + 1.3 - 5.5 * max(0, t - .85) ** 2 : VSTOP + VL + AL + 1.3; at(amb, ax, RIGHT); amb.brake(n === 19 || n === 20 || n === 21)
        if (n === 16 && nm !== 'kFront') arrow([XM - 3, 1.2, RIGHT], [XM - 24, 1.2, RIGHT], .1); if (n === 18) ring(van, 3.7, .1, 1.2); if (n === 20 || n === 21) { amb.updateMatrixWorld(true); wave() } }
    }
    // ---- その2：ぴたりと止まった渋滞。左の列は左へ、右の列は右へ少しずつ
    if (n >= 7 && n <= 10) {
      east(5); const wl = n === 7 ? 0 : n === 8 ? .1 + t * 1.15 : 9, wr = n < 9 ? 0 : n === 9 ? .1 + t * 1.15 : 9, side = (w, sg) => (x) => { const u = E(w + max(0, x - X2 - 9) * .07 - max(0, X2 - x) * .022, .15, 1.45); return [1.05 * u, sg * .84 * u, sg * .13 * 4 * u * (1 - u)] }, a = side(wl, 1), b = side(wr, -1), hold = (o, x, z, m) => { const d = m(x); at(o, x - d[0], z + d[1], 'W', d[2]); brake(o, d[0] < .02 || d[0] > 1.03) }
      hold(mina, X2, LEFT, a); hold(lady, X2 + 1.4, RIGHT, b); ahead('L', 0, X2 - HL - 2.3, 8, { gap: 2.3, mv: a, stop: 13.3 }); file('L', 9, X2 + HL + 2.3, 11, { gap: 2.3, mv: a }); ahead('R', 0, X2 + 1.4 - HL - 2.3, 8, { gap: 2.3, mv: b, stop: 13.3 }); file('R', 9, X2 + 1.4 + HL + 2.3, 11, { gap: 2.3, mv: b }); main = 'red'
      at(amb, n === 10 ? X2 + 21 - 10.5 * t : X2 + 37, 3.5); if (n === 8 && t > .15) for (const x of [X2 - 8, X2 + 1, X2 + 10]) arrow([x, 1.7, LEFT - .6], [x - 1.2, 1.7, LEFT + 1.5], .2); if (n === 9 && t > .15) for (const x of [X2 - 7, X2 + 2, X2 + 11]) arrow([x, 1.7, RIGHT + .6], [x - 1.2, 1.7, RIGHT - 1.5], .2)
    }
    // ---- その3：交差点に入った所でサイレン。止まらず渡りきって、左に寄って止まる
    if (n >= 11 && n <= 13) {
      const x = n === 11 ? 16 - 7.2 * t : n === 12 ? 3.2 - 1.35 * t : -.1 - 21.4 * E(t, .1, 2.15), z = LEFT + .98 * E(x, -11, -19.5), yaw = n === 13 ? .16 * sin(PI * E(x, -10, -20.5)) : 0; at(mina, x, z, 'W', yaw); brake(mina, n === 12 || n === 13 && t > 1.55); if (n === 13 && t > .75 && t < 2.6) signal(mina, 1, g)
      file('S', 0, 12.4, 6); file('N', 0, -12.4, 6); const pull = (p) => { const u = E((n === 11 ? t : 5), .3, 1.5); return [.8 * u, .8 * u, .12 * 4 * u * (1 - u)] }; file('L', 0, 14.6 + (n === 11 ? 7 * (1 - E(t, 0, 1.2)) : 0), 7, { gap: 2.4, mv: pull }); ahead('L', 14, -46 - 6 * g % 3, 4, { gap: 9, b: false }); for (let i = 0; i < 4; i++) put('E2', i, -70 + i * 38 + 6 * (g % 20)); at(amb, n === 11 ? 74 - 9 * t : n === 12 ? 54 - 9 * t : 32 - 17.5 * t, RIGHT)
      if (n === 12) ring([0, .3, 1.2], 6.6, .15, .3); if (n === 13 && t < 2.2) arrow([4, 1.2, LEFT], [-16, 1.2, LEFT + .9], .1)
    }
    // ---- その4：一方通行。右の先に工事のトラック。そのうしろに、右へ寄る
    if (n === 14 || n === 15) {
      const tk = fleet.cars[5]; at(tk, 1.52, 28.6, 'S'); const u = n === 15 ? E(t, .05, 1.15) : 0, z = n === 14 ? 54 - 4.6 * t : 44.2 - 7.4 * E(t, 0, 1.3); at(mina, 1.66 * u, z, 'S', -.24 * 4 * u * (1 - u)); brake(mina, n === 14 || t > .8); if (n === 15 && t < 1.2) signal(mina, -1, g); at(amb, -1.12 * (n === 15 ? 1 : .4), n === 14 ? 82 - 7 * t : 70 - 17.5 * max(0, t - .15), 'S')
      if (n === 14 && nm !== 'mF') { ring([-1.7, .3, 42], 2.0, .15, .3); arrow([0, 1.2, 47], [-1.5, 1.2, 43.4], .35, RED) } if (n === 15) arrow([.2, 1.3, 45], [1.6, 1.3, 38.6], .1)
    }
    // ---- 警察官と、道のわきの金森
    if (n >= 23) { const m = X1 - X0; at(van, RX - 5.6, 6.35); v.lights.set?.({ brake: false, signal: 'both', hazards: true, phase: g, reverse: false }); at(patrol, RX + 5.2, 6.4); at(man, RX + 1.6, RIGHT); at(lady, RX + 7.6, RIGHT); brake(man, true); brake(lady, true); file('R', 0, RX + 7.6 + HL + 1.8, 9); ahead('R', 12, RX - 3.5, 9, { gap: 3 }); ahead('L', 0, RX - 14, 5, { gap: 3 }); file('L', 9, RX + 16, 8, { gap: 2.4 }); east() }
    if (n === 20 || n === 21) { const q = sin(g * 2 * PI / 1.3); amb.flash(.50 + .22 * q, .50 - .22 * q) } else amb.siren(g)     // 大きく映る場面は、赤い光をゆっくりやわらかく（強い点滅は目に負担）
    if (amb.visible && !(n >= 19 && n <= 21)) amb.brake(false); lamp(main, main === 'green' ? 'red' : 'green'); root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, sync: fleet.sync, man, lady, mina, van, amb, patrol, rig: v, cast, pose, state }
}
let gm; function glowMap() { if (gm) return gm; const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.22, 'rgba(255,255,255,.8)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return gm = new T.CanvasTexture(c) }
