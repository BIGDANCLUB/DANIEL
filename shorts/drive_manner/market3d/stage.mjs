// DM-012 の舞台：スーパー「いちばん星」の駐車場・レジ・出口の精算機・口コミの画面。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { canvas } from '../sa3d/stage.mjs'
import { ease as E } from '../aori3d/motion.mjs'
export const CAR = { x: 0, z: -2.75 }, EXIT = { x: -19.6, z: 3.75 }, TILL = { x: 300 }, PHONE = { x: 330 }
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene), F = (n) => `900 ${n}px "Noto Sans CJK JP"`, std = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: .55, ...o })
const put = (g, geo, m, p, r) => { const o = new T.Mesh(geo, m); o.position.set(...p); if (r) o.rotation.set(...r); o.castShadow = o.receiveShadow = true; g.add(o); return o }
const rbox = (g, d, p, c, r = .02, o) => put(g, new RoundedBoxGeometry(...d, 3, r), typeof c === 'number' ? std(c, o) : c, p)
const card = (g, w, h, p, map, r, o = {}) => { const m = put(g, new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ map, toneMapped: false, transparent: true, ...o }), p, r); m.castShadow = false; return m }
const mid = (c) => { c.textAlign = 'center'; c.textBaseline = 'middle' }, star = (c, x, y, r, fill) => { c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * .42 : r; c.lineTo(x + q * Math.cos(a), y + q * Math.sin(a)) } c.closePath(); c.fillStyle = fill; c.fill() }
function outside(g) {
  const back = [0, Math.PI, 0]
  card(g, 13.6, 1.62, [0, 5.15, 17.10], canvas(2720, 324, (c, w, h) => { star(c, 210, h / 2 + 6, 138, '#ffd83a'); star(c, w - 210, h / 2 + 6, 138, '#ffd83a'); c.fillStyle = '#fff'; mid(c); c.font = F(226); c.fillText('スーパー いちばん星', w / 2, h / 2 + 8, w - 800) }), back)
  for (const [t, x] of [['新鮮 やさい', 14], ['おそうざい', -14]]) card(g, 6.4, 1.2, [x, 5.15, 17.10], canvas(1280, 240, (c, w, h) => { c.fillStyle = '#fff6d8'; mid(c); c.font = F(170); c.fillText(t, w / 2, h / 2 + 4) }), back)
  const white = (w, d, x, z) => { const m = put(g, new T.PlaneGeometry(w, d), std(0xf1f1ea, { roughness: .85, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), [x, .012, z], [-Math.PI / 2, 0, 0]); m.castShadow = false }
  for (let i = -6; i <= 13; i++) { const x = (i + .5) * 3.1; if (i >= -6) white(.12, 5.5, x, -2.85); if (Math.abs(x) > 5) white(.12, 5.2, x, 10.35) }
  const arrow = (x, z) => { const m = card(g, 2.6, .9, [x, .014, z], canvas(520, 180, (c, w, h) => { c.fillStyle = '#f1f1ea'; c.beginPath(); c.moveTo(10, h / 2); c.lineTo(180, 8); c.lineTo(180, 58); c.lineTo(w - 8, 58); c.lineTo(w - 8, 122); c.lineTo(180, 122); c.lineTo(180, h - 8); c.fill() }), [-Math.PI / 2, 0, 0]); m.material.polygonOffset = true; m.material.polygonOffsetFactor = -2 }; for (const x of [-12, 9]) arrow(x, 3.8)
  // 「お買い物中の方 専用」の看板（得田さんの車の横）
  put(g, new T.CylinderGeometry(.04, .04, 2.6, 14), std(0xc6cbce, { metalness: .5, roughness: .35 }), [1.55, 1.3, -5.35]); rbox(g, [1.36, 1.10, .05], [1.55, 2.25, -5.30], 0xe9ecee, .03)
  card(g, 1.31, 1.05, [1.55, 2.25, -5.272], canvas(1048, 840, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#d3202c'; c.fillRect(0, 0, w, 210); c.fillStyle = '#fff'; mid(c); c.font = F(120); c.fillText('お客様へ', w / 2, 112); c.fillStyle = '#1c2230'; c.font = F(150); c.fillText('お買い物中の', w / 2, 370); c.fillText('方 専用', w / 2, 545); c.fillStyle = '#d3202c'; c.font = F(76); c.fillText('外出中の駐車はご遠慮ください', w / 2, 735, w - 60) }))
}
function veggies(g) {     // 店先の野菜：つやのある実とヘタ
  const kinds = [[0xe2331f, .062, .92, 0x3f7d2c], [0x7fbf4a, .098, .86, 0], [0xf08a24, .058, .95, 0x3f7d2c], [0x5b2a78, .058, 1.5, 0x3f7d2c], [0xf2c531, .060, 1.05, 0x4c8a34], [0x9bd05a, .105, .82, 0]], M = new T.Matrix4(), q = new T.Quaternion(), e = new T.Euler(); let k = 11; const R = () => (k = k * 16807 % 2147483647) / 2147483647
  const put1 = (geo, mat, list) => { const m = new T.InstancedMesh(geo, mat, list.length); list.forEach((a, i) => m.setMatrixAt(i, a)); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; g.add(m) }
  for (const [i, x] of [-9.6, -7.6, -5.6, 5.6, 7.6, 9.6].entries()) for (const a of [-.46, .46]) { const [c, r, f, top] = kinds[(i * 2 + (a > 0)) % 6], n = Math.floor(.82 / (r * 2)), d = Math.floor(.88 / (r * 2)), A = [], B = []
    for (let l = 0; l < 2; l++) for (let u = 0; u < n - l; u++) for (let v = 0; v < d - l; v++) { const px = x + a + (u - (n - l - 1) / 2) * r * 2.02, pz = 16.45 + (v - (d - l - 1) / 2) * r * 2.02, py = .755 + r * f * (1 + l * 1.45), s = .94 + .1 * R(); q.setFromEuler(e.set((R() - .5) * .5, R() * 6, (R() - .5) * .5)); A.push(M.compose(new T.Vector3(px, py, pz), q, new T.Vector3(r * s, r * f * s, r * s)).clone()); if (top) B.push(M.compose(new T.Vector3(px, py + r * f * .93, pz), q, new T.Vector3(r * .5, r * .16, r * .5)).clone()) }
    put1(new T.SphereGeometry(1, 20, 14), new T.MeshPhysicalMaterial({ color: c, roughness: .28, clearcoat: .7, clearcoatRoughness: .2 }), A); if (top) put1(new T.ConeGeometry(1, 1.6, 5), std(top), B) }
}
function exit(g) {     // 出口：精算機（運転席の窓の横）とバー
  const e = new T.Group(); g.add(e); const bar = new T.Group(); bar.position.set(-22.1, 1.02, 2.12); e.add(bar)
  for (let i = 0; i < 9; i++) rbox(bar, [.06, .11, .5], [0, 0, .25 + i * .5], i % 2 ? 0xd8262f : 0xf5f5f2, .015)
  const map = canvas(560, 460, () => {}), scr = card(e, .50, .41, [-20.75, 1.22, 2.192], map, null, { transparent: false }), draw = (t, col, l) => map.redraw((c, w, h) => { c.fillStyle = col; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; mid(c); l.forEach(([s, n, y, k]) => { c.font = F(n); c.fillStyle = k ?? '#fff'; c.fillText(s, w / 2, y, w - 30) }) })
  card(e, .60, .19, [-20.75, 1.60, 2.196], canvas(600, 190, (c, w, h) => { mid(c); c.fillStyle = '#fff'; c.font = F(112); c.fillText('出口 精算機', w / 2, h / 2 + 4, w - 40) }))
  rbox(e, [.20, .035, .03], [-20.86, .92, 2.19], 0x20262c, .01); rbox(e, [.12, .12, .03], [-20.60, .90, 2.19], 0x2f9a56, .03)
  let was; function set(k, open) { bar.rotation.x = -1.45 * open; if (k === was) return; was = k; k === 'late' ? draw(0, '#8b1622', [['無料時間が', 74, 90], ['過ぎています', 74, 185], ['通常の駐車料金', 48, 300, '#ffd9a8'], ['お支払いください', 48, 380, '#ffd9a8']]) : k === 'fee' ? draw(0, '#8b1622', [['通常の駐車料金', 58, 80, '#ffd9a8'], ['4,800', 200, 235, '#ffe14a'], ['円', 80, 385]]) : k === 'paid' ? draw(0, '#0f6a45', [['ありがとう', 82, 170], ['ございました', 82, 285]]) : draw(0, '#12406e', [['駐車券か', 74, 140], ['無料券を', 74, 235], ['入れてください', 66, 330]]) }
  set('idle', 0); return { group: e, set, bar }
}
function till(root) {   // レジ。店員は −Z 側（z −.75）で +Z 向き、客は +Z 側（z .95）で −Z 向き
  const g = new T.Group(); g.position.x = TILL.x; root.add(g); const wood = std(0xc79a62)
  put(g, new T.PlaneGeometry(22, 14), std(0xe4e0d6, { roughness: .35 }), [0, 0, 0], [-Math.PI / 2, 0, 0])
  rbox(g, [3.4, .84, .62], [0, .42, 0], 0xf2efe6); rbox(g, [3.5, .06, .74], [0, .87, 0], wood); rbox(g, [3.42, .20, .02], [0, .66, .32], 0x2f8f4e, .005)
  rbox(g, [.44, .32, .30], [.86, 1.08, -.08], 0x2a3036, .03); rbox(g, [.34, .24, .03], [.86, 1.40, -.02], 0x20262c, .02); card(g, .30, .20, [.86, 1.40, -.037], canvas(300, 200, (c, w, h) => { c.fillStyle = '#10304a'; c.fillRect(0, 0, w, h); mid(c); c.fillStyle = '#7fe0b0'; c.font = F(80); c.fillText('レジ', w / 2, h / 2) }), [0, Math.PI, 0])
  for (const [z, f, s0] of [[-4.2, 1, 0], [5.4, -1, 9]]) {         // 両側の壁と棚
    rbox(g, [16, 4.4, .16], [0, 2.2, z - f * .4], 0xf4efe2); rbox(g, [16, .5, .06], [0, 3.35, z - f * .28], 0x2f8f4e)
    const col = [0xe2582f, 0x3f74ad, 0xf0c23a, 0x5b9a55, 0xefe3cf, 0x8a5a9e, 0xf08fa6]; let k = 3 + s0; for (let r = 0; r < 4; r++) { rbox(g, [14, .05, .5], [0, .42 + r * .62, z], 0xdedbd2); for (let i = 0; i < 34; i++) { k = (k * 5 + 3) % 7; const h = .24 + .05 * (k % 4); rbox(g, [.33, h, .28], [-6.8 + i * .412, .45 + r * .62 + h / 2, z + f * .06], col[k], .015) } }
    card(g, 5.2, .42, [0, 3.35, z - f * .24], canvas(1560, 126, (c, w, h) => { c.fillStyle = '#fff'; mid(c); c.font = F(96); c.fillText('まいにち お買い得', w / 2, h / 2 + 4) }), f > 0 ? null : [0, Math.PI, 0])
  }
  card(g, 1.0, .5, [-.95, 1.24, -.30], canvas(1000, 500, (c, w, h) => { c.fillStyle = '#fffbe9'; c.beginPath(); c.roundRect(0, 0, w, h, 40); c.fill(); c.strokeStyle = '#2f8f4e'; c.lineWidth = 22; c.beginPath(); c.roundRect(16, 16, w - 32, h - 32, 34); c.stroke(); mid(c); c.fillStyle = '#1c2230'; c.font = F(98); c.fillText('お買い物で', w / 2, 130); c.fillStyle = '#d3202c'; c.font = F(170); c.fillText('駐車1時間 無料', w / 2, 320, w - 90) }))
  for (const x of [-4, 0, 4]) { const l = new T.PointLight(0xfff4e2, 7, 10, 1.6); l.position.set(x, 3.8, 1.2); g.add(l) } g.visible = false; return g
}
const REVIEWS = [['店員に、にらまれました！', 1], ['野菜が全部、しなびてます！', 1], ['駐車場も、せまいです！', 1], ['レジが、のろいです！', 1], ['ガムが、かたいです！', 1], ['二度と、行きません！', 1]]
function phone(root) {  // 口コミの画面（架空のアプリ）
  const g = new T.Group(); g.position.x = PHONE.x; root.add(g); rbox(g, [1.12, 1.52, .06], [0, 1.5, -.045], 0x15181d, .08); const map = canvas(1040, 1440, () => {}); card(g, 1.04, 1.44, [0, 1.5, 0], map, null, { transparent: false }); let was = ''
  function set(n, typed) { const key = n + '|' + typed.toFixed(2); if (key === was) return; was = key; map.redraw((c, w, h) => {
    c.fillStyle = '#f3f4f6'; c.fillRect(0, 0, w, h); c.fillStyle = '#26415f'; c.fillRect(0, 0, w, 190); mid(c); c.fillStyle = '#fff'; c.font = F(84); c.fillText('お店の口コミ', w / 2, 100); const m = Math.max(1, n), H = m < 3 ? 520 : 1240 / Math.min(m, 6)
    for (let i = 0; i < m; i++) { const y = 210 + i * H, [t] = REVIEWS[i % 6], q = i === m - 1 ? typed : 1, big = m < 3; c.fillStyle = '#fff'; c.beginPath(); c.roundRect(30, y, w - 60, H - 22, 30); c.fill(); const r = big ? 62 : 30; for (let k = 0; k < 5; k++) star(c, 110 + k * r * 2.2, y + (big ? 110 : 56), r, k ? '#d5d8dd' : '#f5a623'); c.textAlign = 'left'; c.fillStyle = '#1c2230'; c.font = F(big ? 78 : 60); c.fillText(t.slice(0, Math.ceil(t.length * q)), 74, y + (big ? 290 : 138), w - 140); if (!big) { c.fillStyle = '#d3202c'; c.font = F(44); c.fillText('★1', w - 190, y + 58) } mid(c) }
  }) } set(1, 0); g.visible = false; return { group: g, set }
}
export async function createSet({ actors = true } = {}) {
  const root = new T.Group(), FAR = '../highway3d/out/', [road, kei, compact, ...far] = await Promise.all([load('./out/market.glb'), load('../cars3d/out/kei_mint.glb'), load('../exit3d/out/mob2_compact.glb'), ...['sedan', 'compact', 'wagon'].map((n) => load(FAR + n + '_far.glb'))]); root.add(road); outside(root); veggies(root); const out = exit(root), shop = till(root), app = phone(root)
  const tint = (r, hex) => { r.traverse((o) => { const m = o.material; if (!m) return; if (m.name === 'Body') { o.material = m.clone(); o.material.color.setHex(hex) } else if (['Glass', 'Windshield'].includes(m.name)) { o.material = m.clone(); o.material.opacity = .2 } }); return r }
  const car = new T.Group(); car.add(tint(kei, 0xd9c6a0)); contact(car, 0, 0, 2.3, 4, .008, .85); root.add(car); const rig = controls(car), light = lamps(car, 'kei')      // 得田さんのベージュの車
  const paint = [0xd8dadb, 0x3b4c63, 0x8c2f2b, 0xf0efe9, 0x5d6a5a, 0x23262b, 0x7f94a8, 0xbfae8c], parked = []; let n = 0
  const park = (m, x, z, yaw) => { const r = m.clone(); r.traverse((o) => { if (o.material && /body|paint/i.test(o.material.name)) { o.material = o.material.clone(); o.material.color.setHex(paint[n % 8]) } }); n++; contact(r, 0, 0, 2.6, 4.9, .008, .8); r.position.set(x, .001, z); r.rotation.y = yaw; root.add(r); return r }
  for (const i of [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7]) parked.push(park(far[Math.abs(i * 7) % 3], i * 3.1, -2.9, i % 3 ? 0 : Math.PI)); for (const i of [-5, -4, -3, -2, 2, 3, 4, 5, 6]) parked.push(park(far[Math.abs(i * 5) % 3], i * 3.1, 10.4, i % 2 ? 0 : Math.PI))
  const guest = compact.clone(); contact(guest, 0, 0, 2.6, 4.9, .008, .83); guest.position.set(3.4, .001, 3.75); guest.rotation.y = -Math.PI / 2; root.add(guest); const line = [guest]; for (let i = 1; i < 7; i++) line.push(park(far[(i * 2) % 3], 3.4 + i * 5.3, 3.75, -Math.PI / 2))
  const next = park(far[1], 0, 0, 0)          // 最後に、空いた区画へ入る車
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { car, guest, shop }) : null
  function pose(s) {
    const x = s.exit ?? 0; car.position.set(x ? EXIT.x - 7 * E(s.go ?? 0, 0, 1) : CAR.x, .001, x ? EXIT.z : CAR.z); car.rotation.y = x ? -Math.PI / 2 : 0; light.set({ brake: !!x && !s.go, signal: 'off', phase: s.t })
    out.set(s.screen ?? 'idle', s.go ? 1 : 0); for (const [i, c] of line.entries()) c.visible = i < (s.queue ?? 0); next.visible = s.next != null; if (s.next != null) { const u = E(s.next, 0, 1); next.position.set(0, .001, 4.6 - 7.4 * u) ; next.rotation.y = Math.PI }
    shop.visible = !!s.inside; app.group.visible = !!s.app; app.set(s.reviews ?? 1, s.typed ?? 1); root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, road, car, rig, guest, line, parked, shop, app, out, cast, pose }
}
