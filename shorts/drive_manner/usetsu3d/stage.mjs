// DM-022「右折禁止の店に 右折する男」の舞台：麺屋の前の道（ramen3d）、新しい黒いミニバン（cars_v2）、後ろの列、対向車。金森は ＋X へ進む。店は右（＋Z）。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { loadCar } from '../cars_v2/load.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
const { PI, sin, cos, min, max, floor, abs } = Math, load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
export const KX = -.495, KZ = -1.38, MX = -8.183, PARK = [4.5, 10.4], KS = [2.35, 11.9], CS = [2.25, 9.75], SEAT = [5.80, .722, 19.51], CLERK = [3.35, .122, 15.55]
// 90度の曲がり。ハンドルをじわっと切って、じわっと戻す。E＝曲がり始めから曲がり終わりまでの前方向の長さ。{ f: 前, l: 横, a: 向き }
const TAB = (() => { const N = 240, R = .28, H = [], rate = (u) => min(1, u / R, (1 - u) / R), A = (1 - R); let a = 0, f = 0, l = 0; for (let i = 0; i <= N; i++) { H.push([f, l, a]); const u = (i + .5) / N, d = rate(u) / A * (PI / 2) / N; a += d / 2; f += cos(a) / N; l += sin(a) / N; a += d / 2 } const E = f; return { N, k: 1 / E, H: H.map(([f, l, a]) => [f / E, l / E, a]) } })()
export const TURN_LEN = TAB.k
export function bend(d, E) { const L = TAB.k * E, u = min(1, max(0, d / L)) * TAB.N, i = min(TAB.N - 1, floor(u)), q = u - i, [f0, l0, a0] = TAB.H[i], [f1, l1, a1] = TAB.H[i + 1]; return { f: (f0 + (f1 - f0) * q) * E + min(0, d), l: (l0 + (l1 - l0) * q) * E + max(0, d - L), a: a0 + (a1 - a0) * q } }
async function vanV2() {
  const root = await load('../cars_v2/out/van_v2.glb'); await applyCarLook(root, { glass: { Glass: .26, Windshield: .20 } }); const rig = controls(root), { wheels } = rig.car.userData
  contact(root, 0, 0, 3.28, 6.47, .007, .83); for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, .7, 1.07, .008, .92)
  const lights = lamps(root, 'van'); return { root, rig, lights, apply(s) { root.position.set(s.x, .001, s.z); root.rotation.y = s.yaw; rig.travel(s.distance); rig.turn(...(s.turn ?? [0, 0])); rig.steeringWheel(-(s.steering ?? 0) * 12); return lights.set({ brake: false, signal: 'off', ...s }) } }
}
function mapCard() {      // 地図：左へ回って、左折で入る道すじ（1分）
  const cv = document.createElement('canvas'); cv.width = 1080; cv.height = 1462; const g = cv.getContext('2d'), tx = new T.CanvasTexture(cv); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8
  const P = [[330, 905], [330, 905], [250, 850], [250, 560], [250, 420], [390, 420], [690, 420], [850, 420], [850, 560], [850, 840], [800, 965], [640, 965]], L = []; let len = 0; for (let i = 1; i < P.length; i++) { const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); L.push([len, d]); len += d }
  const F = '"Noto Sans CJK JP", sans-serif'
  return { tx, draw(q) {
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#e9efe2'; g.fillRect(0, 0, 1080, 1462); g.translate(0, -290); g.fillStyle = '#d5dfca'; for (const [x, y, w, h] of [[330, 500, 440, 320], [40, 140, 150, 660], [930, 140, 120, 660], [330, 120, 440, 220], [60, 1060, 330, 220], [760, 1060, 260, 220]]) { g.beginPath(); g.roundRect(x, y, w, h, 18); g.fill() }
    g.strokeStyle = '#ffffff'; g.lineCap = 'round'; g.lineWidth = 112; const line = (a) => { g.beginPath(); a.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke() }; line([[-60, 935], [1140, 935]]); g.lineWidth = 84; line([[250, 935], [250, 420], [850, 420], [850, 935]])
    g.strokeStyle = '#c9ced6'; g.lineWidth = 5; g.setLineDash([34, 26]); line([[0, 935], [1080, 935]]); g.setLineDash([])
    g.fillStyle = '#c8342c'; g.beginPath(); g.roundRect(440, 1030, 290, 150, 20); g.fill(); g.fillStyle = '#fff'; g.font = `900 66px ${F}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('麺屋', 585, 1106)
    g.strokeStyle = '#1e7bd8'; g.lineWidth = 30; g.lineJoin = 'round'; let d = len * min(1, max(0, q)), end = P[0], dir = 0; g.beginPath(); g.moveTo(...P[0]); for (let i = 1; i < P.length; i++) { const [a, l] = L[i - 1]; if (d <= a) break; const u = min(1, (d - a) / max(1, l)), x = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u, y = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u; g.lineTo(x, y); end = [x, y]; if (l > 0) dir = Math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0]) } g.stroke()
    g.save(); g.translate(...end); g.rotate(dir); g.fillStyle = '#1e7bd8'; g.beginPath(); g.moveTo(58, 0); g.lineTo(-22, -46); g.lineTo(-22, 46); g.closePath(); g.fill(); g.restore(); if (q > .97) { g.strokeStyle = '#1e7bd8'; g.lineWidth = 30; line([[640, 965], [610, 1010]]) }
    const z = smooth(q, .55, .8); if (z > 0) { g.globalAlpha = z; g.fillStyle = '#ffd60a'; g.beginPath(); g.roundRect(370, 575, 360, 170, 26); g.fill(); g.fillStyle = '#16202c'; g.font = `900 112px ${F}`; g.fillText('1分', 550, 664); g.globalAlpha = 1 } tx.needsUpdate = true } }
}
export async function createSet({ actors = true, sun } = {}) {
  const [street, v, compact, mint, yellow, sedan, patrol, props, bus] = await Promise.all([load('../ramen3d/out/street.glb'), vanV2(), load('../exit3d/out/mob2_compact.glb'), loadCar('kei_mint'), loadCar('kei_yellow'), loadCar('sedan'), load('../highway3d/out/patrol.glb'), load('../gas3d/out/props.glb'), load('../bus3d/out/bus.glb').then(async (b) => { await applyCarLook(b, {}); contact(b, 0, 0, 2.9, 10, .008, .8); return b }).catch(() => null)])
  const root = new T.Group(), van = v.root, part = (n) => street.getObjectByName(n); root.add(street, van, patrol); contact(patrol, 0, 0, 2.7, 5.4, .008, .8)
  await applyCarLook(compact, { intensity: .9 }); await applyCarLook(patrol, { intensity: .8 }).catch(() => 0)
  const clone = (src, hex, kind = 'Paint') => { const g = new T.Group(), c = src.clone(), seen = new Map(); c.traverse((o) => { const m = o.material; if (!m) return; if (!seen.has(m) && ([kind, 'Window', 'Tint', 'Stop', 'Brake strip', 'Brake', 'CentreStop'].includes(m.name))) { const q = m.clone(); if (m.name === kind && hex) q.color.setHex(hex); seen.set(m, q) } if (seen.has(m)) o.material = seen.get(m) }); g.add(c); if (kind === 'Paint') contact(g, 0, 0, 2.6, 4.9, .008, .75); root.add(g); g.userData.stop = [...seen.values()].filter((m) => /Stop|Brake/.test(m.name)).map((m) => [m, m.emissiveIntensity]); return g }
  const brake = (g, on) => { for (const [m, b] of g.userData.stop ?? []) { m.emissive?.setHex(on ? 0xff2a18 : 0xb01208); m.emissiveIntensity = on ? 5 : b * .5 } }
  const mina = clone(compact, 0x9ed6c6), man = clone(compact, 0x34506f), lady = clone(compact, 0xf1efe9), K = [() => clone(mint, 0, '-'), () => clone(yellow, 0, '-'), () => clone(compact, 0x8a3b3b), () => clone(compact, 0xb9c4cc), () => clone(sedan, 0, '-'), () => clone(compact, 0x5f6b57)], more = Array.from({ length: 14 }, (_, i) => K[i % 6]()), flow = Array.from({ length: 9 }, (_, i) => K[(i * 5 + 1) % 6]()), rider = clone(compact, 0xd9a441); if (bus) root.add(bus)
  // ウインカー
  const wink = Array.from({ length: 4 }, () => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, 'rgba(255,220,150,1)'); r.addColorStop(.3, 'rgba(255,150,30,.8)'); r.addColorStop(1, 'rgba(255,120,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); const s = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(c), blending: T.AdditiveBlending, transparent: true, depthWrite: false, toneMapped: false })); s.scale.setScalar(.6); root.add(s); return s })
  const signal = (o, side, t) => { const on = (t % .72) < .40; for (const [i, z] of [-2.02, 1.92].entries()) { const s = wink[i]; s.visible = on; s.position.copy(o.localToWorld(new T.Vector3(side * .72, .80, z))) } }
  // 地図の画（x=300 の板）と、店の中のほんわかした光
  const card = mapCard(), board = new T.Mesh(new T.PlaneGeometry(1.08, 1.462), new T.MeshBasicMaterial({ map: card.tx, toneMapped: false })); board.position.set(300, 5, 0); root.add(board)
  const dot = (draw) => { const c = document.createElement('canvas'); c.width = c.height = 128; draw(c.getContext('2d')); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t }, orb = dot((g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 62); r.addColorStop(0, 'rgba(255,240,205,.75)'); r.addColorStop(.72, 'rgba(255,214,170,.55)'); r.addColorStop(.9, 'rgba(255,236,210,.7)'); r.addColorStop(1, 'rgba(255,220,180,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128) }), flower = dot((g) => { g.translate(64, 64); for (let i = 0; i < 5; i++) { g.rotate(PI * .4); g.fillStyle = 'rgba(255,176,196,.95)'; g.beginPath(); g.ellipse(0, -30, 20, 27, 0, 0, 7); g.fill() } g.fillStyle = '#ffe28a'; g.beginPath(); g.arc(0, 0, 13, 0, 7); g.fill() })
  const warm = Array.from({ length: 20 }, (_, i) => { const s = new T.Sprite(new T.SpriteMaterial({ map: i % 5 ? orb : flower, transparent: true, depthWrite: false, toneMapped: false })); root.add(s); s.userData = { a: (i * .618034) % 1, b: (i * .7548 + .1 * sin(i * 5)) % 1 + .1, c: i % 3 ? .07 + .05 * ((i * 7) % 5) / 5 : .05, f: !(i % 5) }; return s }), glow = new T.PointLight(0xffc98a, 0, 4); glow.position.set(SEAT[0], 2.1, SEAT[2] + 1.2); root.add(glow)
  const Ticket = props.getObjectByName('Ticket'); Ticket.removeFromParent()
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { v, mina, man, lady, rider, Ticket, compact, sun, part }) : null
  const clock = (m) => { part('HourHand').rotation.z = m * PI / 360; part('MinuteHand').rotation.z = m * PI / 30 }, put = (o, x, z, yaw = PI / 2) => { o.visible = true; o.position.set(x, 0, z); o.rotation.y = yaw }
  const ORDER = [man, lady, 'bus', ...more], LEN = (o) => o === 'bus' ? 9.0 : 4.15
  function pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, nm = s.name; for (const o of [...flow, ...more, mina, man, lady, rider, patrol, ...wink, ...warm]) o.visible = false; if (bus) bus.visible = false; van.visible = true; board.visible = nm === 'map'; glow.intensity = 0
    // ---- 金森の車
    const w16 = s.since(16), R = 6.46, arc = R * TURN_LEN, go = n < 16 ? 0 : (arc + 10.4 - 1.465 - 5.08) * smooth(w16, .30, 3.5), B = bend(go, R), th = B.a, rx = -1.96 + B.f, rz = -1.38 + B.l, yaw = PI / 2 - th
    const roll = n === 1 ? 6.5 * (1 - smooth(k, -.5, 1.25)) : 0; if (n < 16) v.apply({ x: KX - roll, z: KZ, yaw: PI / 2, distance: -roll, brake: roll > .05 || n > 1, signal: 'right', phase: t }); else v.apply({ x: rx + 1.465 * sin(yaw), z: rz + 1.465 * cos(yaw), yaw, distance: go, turn: th > .02 && go < arc ? [-.42, -.36] : [0, 0], steering: go < arc ? -.3 * smooth(w16, .3, .7) : 0, brake: w16 > 2.4, signal: go < arc + 1 ? 'right' : 'off', phase: t })
    // ---- 後ろの列：4台 → 10台 → 20台。水無瀬が抜けたら1台分つめる
    const left = s.since(11), gone = n >= 12 || n === 11 && left > .8, count = n < 7 ? 3 : n < 12 ? 9 : 17, minaQ = n < 11
    if (minaQ) { put(mina, MX, -1.5); brake(mina, true) } else if (n === 11) { const d = 15 * smooth(k, .25, 2.9), b = bend(d, 4), x = -9.4 + b.f, z = -1.5 - b.l, y = PI / 2 + b.a; put(mina, x + 1.217 * sin(y), z + 1.217 * cos(y), y); brake(mina, d < .2); root.updateMatrixWorld(true); signal(mina, 1, t) }
    let x = minaQ || n === 11 ? MX - 2.05 - 1.5 : KX - 2.5 - 1.6; if (n < 17 || n === 21 || n === 25) for (let i = 0; i < count; i++) { const o = ORDER[i], l = LEN(o), g = o === 'bus' ? bus : o; if (g) { put(g, x - l / 2, -1.5 + .06 * sin(i * 2.1)); brake(g, true) } x -= l + 1.45 }
    if (n >= 17 && n !== 21 && n !== 25) { let q = -6; for (let i = 0; i < 6; i++) { const o = more[i]; put(o, q + ((t * 3.2) % 7), -1.5); q -= 7 } }
    // ---- 対向車：とぎれない
    const rate = 8.6, gap = 11.5, span = gap * flow.length; if (n < 16 || n >= 17) flow.forEach((o, i) => { const p = 52 - ((rate * t + i * gap) % span); o.position.set(p, 0, 1.5); o.rotation.y = -PI / 2; o.visible = !(n === 15 && p > -8 && p < 26) && !(nm === 'shop' && p > -5 && p < 10) && !(n === 10 && abs(p - (7 - 7.5 * k)) < 7) && !(nm === 'mTurn' && p > -16 && p < -4) })
    if (n === 10) { put(rider, 7 - 7.5 * k, 1.5, -PI / 2) }
    if (n === 15) { const d = -3.5 + 11.5 * smooth(k, -.5, 2.3), b = bend(d, 4.3), x = 8.8 - b.f, z = 1.5 + b.l, y = -PI / 2 + b.a; put(mina, x + 1.217 * sin(y), z + 1.217 * cos(y), y); root.updateMatrixWorld(true); if (d < 6) signal(mina, 1, t) } else if (n > 15) put(mina, 11.05, 10.6, -PI / 2)
    if (n >= 17) { put(patrol, 4.5, 3.6 - 3.4 * (1 - smooth(s.since(17), 0, 1.3)) + .6, 0) }
    clock(n < 19 ? 0 : n <= 21 ? 15 : n <= 23 ? 38 : 40); part('ServiceTag').rotation.y = PI * (n === 24 ? smooth(k, .35, .85) : n > 24 ? 1 : 0); part('EmptyBowl').visible = n === 19; part('EmptyBowl').position.x = 5.8; part('Ramen').visible = n !== 19; part('DoorL').visible = part('DoorR').visible = true
    if (nm === 'map') card.draw(n === 11 ? smooth(s.sec, .05, 1.0) : .35 + .65 * smooth(s.sec, 0, .8))
    if (n === 19) { glow.intensity = 2.2; warm.forEach((o) => { const u = o.userData, y = (u.b + t * .10) % 1; o.visible = true; o.position.set(SEAT[0] + 1.15 * (u.a - .5) * 1.5, 1.02 + .95 * y, SEAT[2] + (u.a > .2 && u.a < .8 ? -.55 : .55)); const z = (u.f ? .10 : u.c * 1.5) * (.8 + .2 * sin(t * 2 + u.a * 9)); o.scale.setScalar(z); o.material.opacity = .85 * sin(PI * y); o.material.rotation = t * .5 + u.a * 6 }) }
    root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, van, rig: v, mina, man, lady, rider, bus, board, cast, pose }
}
