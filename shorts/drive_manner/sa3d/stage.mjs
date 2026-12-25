// DM-010 の舞台：SAの駐車場。EV充電専用の区画に金森の黒いミニバン、その前をふさいで充電するEV。店の中（ソフトクリーム・おみやげ）も。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { createSet as lane } from '../oneway3d/stage.mjs'
import { finish, contact } from '../highway3d/studio.mjs'
import { ease as E } from '../aori3d/motion.mjs'
export const VAN = { x: 0, z: -2.98 }, EV = { x: .02, z: 1.92 }, SHOP = { x: 300 }, PORT = [1.18, .80, 1.075]
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
export function canvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); const m = new T.CanvasTexture(c); m.colorSpace = T.SRGBColorSpace; m.anisotropy = 16; m.redraw = (f) => { f(g, w, h); m.needsUpdate = true }; return m }
const F = (n) => `900 ${n}px "Noto Sans CJK JP"`, std = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: .55, ...o })
const put = (g, geo, m, p, r) => { const o = new T.Mesh(geo, m); o.position.set(...p); if (r) o.rotation.set(...r); o.castShadow = o.receiveShadow = true; g.add(o); return o }
const rbox = (g, d, p, c, r = .02, o) => put(g, new RoundedBoxGeometry(...d, 3, r), typeof c === 'number' ? std(c, o) : c, p)
const card = (g, w, h, p, map, r, o = {}) => { const m = put(g, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map, toneMapped: false, transparent: true, ...o }), p, r); m.castShadow = false; return m }
const plug = (g, x, y, s) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-34, -30, 68, 52, 14); g.fill(); g.fillRect(-20, -58, 11, 32); g.fillRect(9, -58, 11, 32); g.fillRect(-7, 20, 14, 34); g.restore() }
function floor(root) {
  const flat = (w, d, x, z, draw, px = 160) => { const map = canvas(Math.round(w * px), Math.round(d * px), draw), m = put(root, new T.PlaneGeometry(w, d), new T.MeshStandardMaterial({ map, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), [x, .012, z], [-Math.PI / 2, 0, 0]); m.castShadow = false; return m }
  const worn = (g, w, h) => { g.globalCompositeOperation = 'destination-out'; let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < w * h / 900; i++) { g.fillStyle = `rgba(0,0,0,${.10 + .25 * r()})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 2 + r() * 3) } g.globalCompositeOperation = 'source-over' }
  const white = (g, w, h) => { g.fillStyle = '#f3f3ed'; g.fillRect(0, 0, w, h); worn(g, w, h) }
  flat(3.0, 6.75, 0, -2.27, (g, w, h) => { g.fillStyle = '#1f6fc4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 22; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = F(210); g.fillText('EV', w / 2, h * .28); g.font = F(92); g.fillText('充電専用', w / 2, h * .46); g.save(); g.translate(w / 2, h * .90); g.scale(1, 1.25); g.font = F(80); g.fillText('EV充電専用', 0, 0); g.restore(); worn(g, w, h) })
  for (let i = -13; i <= 13; i++) { const x = (i + .5) * 3.1; if (![-1, 0].includes(i)) flat(.12, 5.5, x, -2.85, white, 60); if (Math.abs(x) > 6) flat(.12, 5.2, x, 10.35, white, 60) }
  for (const x of [-9, 9]) flat(2.6, .9, x, 3.8, (g, w, h) => { g.fillStyle = '#f3f3ed'; g.beginPath(); g.moveTo(10, h / 2); g.lineTo(w * .36, 8); g.lineTo(w * .36, h * .32); g.lineTo(w - 8, h * .32); g.lineTo(w - 8, h * .68); g.lineTo(w * .36, h * .68); g.lineTo(w * .36, h - 8); g.fill(); worn(g, w, h) })
}
function charger(root) {
  const g = new T.Group(); g.position.set(2.62, 0, -.62); root.add(g)
  rbox(g, [1.5, .16, 3.6], [0, .07, -.75], 0xb9b7ae, .03); for (const x of [-.62, .62]) { rbox(g, [.13, .86, .13], [x, .55, .85], 0xf0b51d, .05); rbox(g, [.135, .12, .135], [x, .62, .85], 0x23252a, .03) }
  rbox(g, [.78, 1.78, .60], [0, 1.03, 0], 0xf2f4f4, .06); rbox(g, [.80, .34, .62], [0, 1.77, 0], 0x18a38c, .05); rbox(g, [.62, .74, .03], [0, 1.22, .30], 0x1b2229, .03); rbox(g, [.80, .10, .62], [0, .20, 0], 0x4a5157, .03)
  const head = canvas(760, 300, (c, w, h) => { c.fillStyle = '#18a38c'; c.fillRect(0, 0, w, h); plug(c, 110, 160, 1.25); c.fillStyle = '#fff'; c.font = F(118); c.textBaseline = 'middle'; c.fillText('急速充電', 205, 158) }); card(g, .76, .30, [0, 1.77, .313], head)
  const screen = canvas(560, 640, () => {}); card(g, .56, .64, [0, 1.22, .318], screen, null, { transparent: false })
  // 看板
  put(g, new T.CylinderGeometry(.04, .04, 3.1, 14), std(0xc6cbce, { metalness: .5, roughness: .35 }), [.0, 1.55, -1.35])
  const sign = canvas(900, 1000, (c, w, h) => { c.fillStyle = '#1760b5'; c.beginPath(); c.roundRect(0, 0, w, h, 60); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 18; c.beginPath(); c.roundRect(24, 24, w - 48, h - 48, 44); c.stroke(); plug(c, w / 2, 270, 2.6); c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = F(230); c.fillText('EV', w / 2, 640); c.font = F(170); c.fillText('充電専用', w / 2, 830); c.font = F(62); c.fillText('充電する車だけ', w / 2, 925) })
  rbox(g, [1.22, 1.36, .05], [0, 2.85, -1.29], 0xe9ecee, .03); card(g, 1.18, 1.31, [0, 2.85, -1.262], sign)
  // ケーブル
  const black = std(0x1d2024, { roughness: .6 }), cable = put(g, new T.BufferGeometry(), black, [0, 0, 0]), gun = new T.Group(); g.add(gun); rbox(gun, [.075, .085, .20], [0, 0, 0], 0x22262b, .025); rbox(gun, [.05, .16, .055], [0, -.09, -.05], 0x22262b, .02); rbox(gun, [.085, .095, .04], [0, 0, .10], 0x18a38c, .015)
  let was = ''
  function set({ plugged, left, done, on }) {
    const key = [plugged, left, done, on].join(); if (key === was) return; was = key
    const a = [-.30, .92, .22], b = plugged ? [PORT[0] - g.position.x, PORT[1], PORT[2] - g.position.z - .13] : [-.44, 1.10, .20]
    const pts = plugged ? [a, [-.42, .62, .46], [-.62, .30, .78], [-.95, .34, 1.12], [b[0], b[1] - .10, b[2] - .24], [b[0], b[1], b[2] - .09]] : [a, [-.43, .55, .32], [-.52, .32, .28], [-.54, .55, .20], [-.47, .95, .18], b]
    cable.geometry.dispose(); cable.geometry = new T.TubeGeometry(new T.CatmullRomCurve3(pts.map((p) => new T.Vector3(...p))), 60, .021, 10); gun.position.set(...b); gun.rotation.set(plugged ? 0 : -1.0, 0, 0)
    screen.redraw((c, w, h) => {
      c.fillStyle = done ? '#0f7a4e' : on ? '#0d2b4a' : '#22303c'; c.fillRect(0, 0, w, h); c.textAlign = 'center'; c.fillStyle = '#fff'
      if (done) { c.font = F(84); c.fillText('充電が', w / 2, 170); c.fillText('終わりました', w / 2, 280); c.font = F(46); c.fillStyle = '#d8ffe9'; c.fillText('お車を', w / 2, 420); c.fillText('移動してください', w / 2, 490) }
      else if (on) { c.font = F(70); c.fillText('急速充電中', w / 2, 110); c.font = F(56); c.fillStyle = '#9fd4ff'; c.fillText('残り', w / 2, 215); c.font = F(230); c.fillStyle = '#ffe14a'; c.fillText(String(left), w / 2 - 40, 430); c.font = F(80); c.fillText('分', w / 2 + (left > 9 ? 180 : 110), 425); c.fillStyle = '#31506f'; c.fillRect(50, 520, w - 100, 54); c.fillStyle = '#38d39f'; c.fillRect(50, 520, (w - 100) * (1 - left / 30 * .93), 54) }
      else { c.font = F(78); c.fillText('EV充電専用', w / 2, 250); c.font = F(48); c.fillStyle = '#a7b8c6'; c.fillText('コネクタを', w / 2, 390); c.fillText('接続してください', w / 2, 460) }
    })
  }
  set({ plugged: false }); return { group: g, set }
}
function shop(root) {
  const g = new T.Group(); g.position.x = SHOP.x; root.add(g); const wood = std(0xb98a57), cream = std(0xf3ead9)
  put(g, new T.PlaneGeometry(26, 12), std(0xd9c7a8, { roughness: .4 }), [0, 0, 2], [-Math.PI / 2, 0, 0]); rbox(g, [13, 4.6, .2], [-6.2, 2.3, -2.6], cream); rbox(g, [13, 4.6, .2], [7.2, 2.3, -2.6], 0xf6e3c0)
  // ソフトクリーム売り場
  rbox(g, [4.6, 1.02, .7], [-5, .51, -1.25], wood); rbox(g, [4.8, .07, .84], [-5, 1.05, -1.25], 0xf7f3ea)
  card(g, 2.5, .48, [-4.95, 2.80, -2.47], canvas(1720, 328, (c, w, h) => { c.fillStyle = '#e8577a'; c.beginPath(); c.roundRect(0, 0, w, h, 60); c.fill(); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = F(180); c.fillText('ご当地ソフト', w / 2, h / 2 + 6) }))
  for (const [i, [n, col]] of [['ミルク', '#fff6e2'], ['抹茶', '#9cc36c'], ['いちご', '#f6a3b5'], ['くり', '#c99763']].entries()) card(g, .92, 1.0, [-6.62 + i * 1.08, 2.0, -2.47], canvas(368, 400, (c, w, h) => { c.fillStyle = '#fffdf6'; c.beginPath(); c.roundRect(0, 0, w, h, 34); c.fill(); c.fillStyle = '#d99b52'; c.beginPath(); c.moveTo(130, 215); c.lineTo(238, 215); c.lineTo(184, 320); c.fill(); c.fillStyle = col; c.strokeStyle = 'rgba(90,60,40,.35)'; c.lineWidth = 5; for (const [y, r] of [[200, 70], [158, 54], [120, 38], [90, 20]]) { c.beginPath(); c.ellipse(184, y, r, 27, 0, 0, 7); c.fill(); c.stroke() } c.fillStyle = '#4a3328'; c.textAlign = 'center'; c.font = F(54); c.fillText(n, 184, 378) }))
  rbox(g, [.7, .95, .5], [-3.5, 1.55, -1.3], 0xdfe4e6, .05); rbox(g, [.5, .3, .1], [-3.5, 1.72, -1.02], 0x2a2f34, .02)
  // おみやげの棚
  card(g, 2.2, .49, [5.5, 2.86, -2.47], canvas(1440, 320, (c, w, h) => { c.fillStyle = '#c8322c'; c.beginPath(); c.roundRect(0, 0, w, h, 50); c.fill(); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = F(190); c.fillText('おみやげ', w / 2, h / 2 + 6) }))
  const cols = [0xd9483b, 0x3f74ad, 0xe3b13c, 0x5b9a55, 0xefe3cf, 0x8a5a9e, 0xf08fa6]; let k = 3; for (let r = 0; r < 4; r++) { rbox(g, [6.4, .05, .55], [5.4, .5 + r * .58, -2.1], wood); for (let i = 0; i < 15; i++) { k = (k * 5 + 1) % 7; const h = .22 + .05 * (k % 3); rbox(g, [.33, h, .30], [2.5 + i * .415, .53 + r * .58 + h / 2, -2.0], cols[k], .012); rbox(g, [.23, h * .45, .01], [2.5 + i * .415, .53 + r * .58 + h / 2, -1.846], 0xfffaf0, .004) } }
  for (const [x, c] of [[-6.5, 0xfff0d8], [-3, 0xfff0d8], [4, 0xfff0d8], [7, 0xfff0d8]]) { const l = new T.PointLight(c, 5, 9, 1.6); l.position.set(x, 3.6, 1.4); g.add(l) }
  // 電池のメーター（EVの画面）
  rbox(g, [1.02, 1.24, .05], [30, 1.5, -.03], 0x14181d, .06); const bat = card(g, .96, 1.18, [30, 1.5, 0], canvas(960, 1180, (c, w, h) => { c.fillStyle = '#0c1118'; c.fillRect(0, 0, w, h); c.textAlign = 'center'; c.fillStyle = '#9fb2c4'; c.font = F(84); c.fillText('電池の残り', w / 2, 170); c.strokeStyle = '#e8eef4'; c.lineWidth = 20; c.beginPath(); c.roundRect(170, 250, 580, 250, 40); c.stroke(); c.fillStyle = '#e8eef4'; c.fillRect(760, 325, 40, 100); c.fillStyle = '#ff3b3b'; c.beginPath(); c.roundRect(196, 276, 46, 198, 14); c.fill(); c.font = F(380); c.fillText('3', w / 2 - 110, 890); c.font = F(210); c.fillText('%', w / 2 + 130, 885) }), null, { transparent: false }); g.userData.bat = bat
  g.visible = false; return g
}
export async function createSet({ actors = true } = {}) {
  const FAR = '../highway3d/out/'
  const [base, sa, ev, sedan, compact, wagon, lorry] = await Promise.all([lane({ actors, flow: 'constant', monitorWidth: 64 }), load('./out/sa.glb'), load('../exit3d/out/mob2_compact.glb'), ...['sedan', 'compact', 'wagon', 'lorry'].map((n) => load(FAR + n + '_far.glb'))])
  base.road.visible = false; base.sedan.visible = false; base.root.add(sa); floor(base.root); const post = charger(base.root), inside = shop(base.root)
  { const g = base.root, map = canvas(2600, 330, (c, w, h) => { c.fillStyle = '#2f7d4f'; c.beginPath(); c.roundRect(0, 0, w, h, 40); c.fill(); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = F(210); c.fillText('みどりの森 サービスエリア', w / 2, h / 2 + 8) }); card(g, 8.6, 1.09, [0, 6.35, 16.0], map, [0, Math.PI, 0]); rbox(g, [8.8, 1.25, .2], [0, 6.35, 16.12], 0xe7e9e6, .05)
    for (const [t, x, col] of [['フードコート', 8.6, '#d9672a'], ['おみやげ', -8.6, '#c8322c']]) card(g, 5.2, .95, [x, 4.5, 16.38], canvas(1040, 190, (c, w, h) => { c.fillStyle = col; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = F(126); c.fillText(t, w / 2, h / 2 + 4) }), [0, Math.PI, 0]) }
  // EV：青みの白。給電口
  ev.traverse((o) => { const m = o.material; if (!m) return; if (m.name === 'Body' || /body|paint/i.test(m.name)) { o.material = m.clone(); o.material.color.setHex(0xbfe3df) } else if (['Glass', 'Windshield'].includes(m.name)) { o.material = m.clone(); o.material.opacity = .15 } })
  const car = new T.Group(); car.add(ev); contact(car, 0, 0, 2.6, 4.9, .008, .83); base.root.add(car)
  const lid = new T.Group(); car.add(lid); rbox(lid, [.02, .20, .20], [0, 0, 0], 0x17a38b, .02)
  // まわりの車
  const paint = [0xd8dadb, 0x3b4c63, 0x8c2f2b, 0xf0efe9, 0x5d6a5a, 0xb9a47c, 0x23262b, 0x7f94a8], P = []; let n = 0
  const park = (m, x, z, yaw) => { const r = m.clone(); r.traverse((o) => { if (o.material && /body|paint/i.test(o.material.name)) { o.material = o.material.clone(); o.material.color.setHex(paint[n % 8]) } }); n++; contact(r, 0, 0, 2.6, 4.9, .008, .8); r.position.set(x, .001, z); r.rotation.y = yaw; base.root.add(r); P.push(r) }
  for (const i of [-6, -5, -4, -3, -2, -1, 2, 3, 4, 5, 6]) park([sedan, compact, wagon][Math.abs(i * 7) % 3], i * 3.1, -2.9, i % 3 ? 0 : Math.PI)
  for (const i of [-7, -6, -5, -3, 3, 4, 6, 7]) park([wagon, sedan, compact][Math.abs(i * 5) % 3], i * 3.1, 10.4, i % 2 ? 0 : Math.PI)
  // 充電待ちの車の列（最後だけ）
  const wait = []; for (const [i, m] of [compact, sedan, compact, wagon].entries()) { park(m, 5.15 + i * 5.1, 2.35 + .25 * i, -Math.PI / 2); const w = P.pop(); w.visible = false; wait.push(w) }
  const cast = actors ? await (await import('./cast.mjs')).createActors(base, car, ev, inside) : null, S = structuredClone(base.sample(12, 'constant'))
  function pose(s) {
    const q = { ...S, seconds: 12 + s.t, adjustTraffic: (c) => { c.z = 900 } }, back = s.arrive ?? 1
    q.van = { ...S.van, x: VAN.x, z: VAN.z + 6.4 * (1 - back), yaw: 0, brake: back < 1, reverse: back < 1, signal: 'off', phase: s.t }
    base.pose(q); base.sedan.visible = false; base.traffic.group.visible = false; const pane = base.van.getObjectByName('Pane_-1_2'); if (pane) pane.visible = false
    const e = s.ev ?? 1; car.visible = e > 0; car.position.set(EV.x + 9 * (1 - E(e, 0, 1)), .001, EV.z); car.rotation.y = -Math.PI / 2; lid.position.set(-(.835), PORT[1], -(PORT[0] - EV.x)); lid.visible = !!s.plugged
    post.set({ plugged: !!s.plugged, on: !!s.plugged && !s.done, left: s.left ?? 30, done: !!s.done })
    for (const w of wait) w.visible = !!s.queue; inside.visible = !!s.inside
    base.root.updateMatrixWorld(true); cast?.pose(s); base.root.updateMatrixWorld(true); return s
  }
  return { ...base, road: sa, car, ev, post, inside, wait, cast, parked: P, pose }
}
