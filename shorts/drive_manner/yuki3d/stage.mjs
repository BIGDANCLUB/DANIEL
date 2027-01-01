// DM-025「雪を乗せて 走る男」の舞台：雪の町（snow3d）。金森は ＋X へ進む（z=-1.65）。停止は x=9.63、寄せた所は PULL。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { mountSnow, slide, lights } from '../snow3d/views.mjs'
import { smooth, mix } from '../cpp_avatar/glide.mjs'
const { PI, sin, cos, min, max, abs, floor } = Math, load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
export const LOT = [-87.7, -13.6], MLOT = [-84.4, -13.6], STOP = 9.63, LZ = -1.65, PULL = [-81.1, -13.6], KA = [-89.55, -10.9], MA = [-85.88, -13.5], KH = [-79.58, -11.85], KT = [-79.45, -13.15], KTK = [11.3, -4.75], COP = [11.1, .25]
async function vanV2() {
  const root = await load('../cars_v2/out/van_v2.glb'); await applyCarLook(root, { glass: { Glass: .26, Windshield: .20 } }); const rig = controls(root), { wheels } = rig.car.userData
  contact(root, 0, 0, 3.28, 6.47, .007, .83); for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, .7, 1.07, .008, .92)
  const L = lamps(root, 'van'); return { root, rig, apply(s) { root.position.set(s.x, .001, s.z); root.rotation.y = s.yaw; rig.travel(s.distance ?? 0); return L.set({ brake: false, signal: 'off', ...s }) } }
}
export async function createSet({ actors = true, sun } = {}) {
  const [town, v, compact, patrol, vs, cs, props, gp] = await Promise.all([load('../snow3d/out/town.glb'), vanV2(), load('../exit3d/out/mob2_compact.glb'), load('../highway3d/out/patrol.glb'), load('../snow3d/out/vansnow.glb'), load('../snow3d/out/compactsnow.glb'), load('../snow3d/out/props.glb'), load('../gas3d/out/props.glb')])
  const root = new T.Group(), van = v.root, part = (n) => vs.getObjectByName(n), P = (n) => props.getObjectByName(n); root.add(town, van, patrol); contact(patrol, 0, 0, 2.7, 5.4, .008, .8)
  await applyCarLook(compact, { intensity: .9 }); await applyCarLook(patrol, { intensity: .8 }).catch(() => 0); const showSnow = mountSnow(van, vs)
  const clone = (hex) => { const g = new T.Group(), c = compact.clone(), seen = new Map(); c.traverse((o) => { const m = o.material; if (!m) return; if (!seen.has(m) && ['Paint', 'Window', 'Tint', 'Stop', 'Brake strip', 'Brake', 'CentreStop'].includes(m.name)) { const q = m.clone(); if (m.name === 'Paint') q.color.setHex(hex); seen.set(m, q) } if (seen.has(m)) o.material = seen.get(m) }); g.add(c); contact(g, 0, 0, 2.6, 4.9, .008, .75); root.add(g); g.userData.stop = [...seen.values()].filter((m) => /Stop|Brake/.test(m.name)).map((m) => [m, m.emissiveIntensity]); return g }
  const brake = (g, on) => { for (const [m, b] of g.userData.stop) { m.emissive?.setHex(on ? 0xff2a18 : 0xb01208); m.emissiveIntensity = on ? 5 : b * .5 } }
  const mina = clone(0x9ed6c6), man = clone(0x34506f), lady = clone(0xf1efe9); mina.userData.minaseForward = globalThis.FWD ?? .10; const opp = [clone(0x8a3b3b), clone(0xb9c4cc), clone(0xd9a441)]; mina.add(cs); const mRoof = cs.getObjectByName('RoofSnow')
  // 飛ぶ雪・落ちる雪のかたまり、粉雪、寄せた雪の山
  const clumps = Array.from({ length: 26 }, (_, i) => { const o = P('Clump' + 'ABC'[i % 3]).clone(); o.visible = true; root.add(o); return o }), pile = P('Pile').clone(); root.add(pile)
  const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 31); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.45, 'rgba(250,253,255,.75)'); r.addColorStop(1, 'rgba(240,248,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c) })()
  const N = 420, pg = new T.BufferGeometry(), pp = new Float32Array(N * 3); pg.setAttribute('position', new T.BufferAttribute(pp, 3)); const powder = new T.Points(pg, new T.PointsMaterial({ map: dot, size: .075, transparent: true, depthWrite: false, opacity: .9, toneMapped: false })); powder.frustumCulled = false; root.add(powder)
  const M = 520, sg = new T.BufferGeometry(), sp = new Float32Array(M * 3); sg.setAttribute('position', new T.BufferAttribute(sp, 3)); const fall = new T.Points(sg, new T.PointsMaterial({ map: dot, size: .045, transparent: true, depthWrite: false, opacity: .8, toneMapped: false })); fall.frustumCulled = false; root.add(fall)
  const H = (i, k) => { const q = sin(i * 12.9898 + k * 78.233) * 43758.5453; return q - floor(q) }
  const puff = Array.from({ length: 6 }, () => { const s = new T.Sprite(new T.SpriteMaterial({ map: dot, transparent: true, depthWrite: false, toneMapped: false })); root.add(s); return s })
  // 後ろの車の窓にかかる雪（運転席から見た画だけ）
  const cv = document.createElement('canvas'); cv.width = 720; cv.height = 975; const cx = cv.getContext('2d'), ct = new T.CanvasTexture(cv); ct.colorSpace = T.SRGBColorSpace; const splat = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: ct, transparent: true, depthTest: false, depthWrite: false, toneMapped: false })); splat.renderOrder = 50; splat.visible = false; root.add(splat)
  const splash = (q) => { cx.clearRect(0, 0, 720, 975); const n = floor(95 * min(1, q * 2.2)); for (let i = 0; i < n * .62; i++) { const x = H(i, 1) * 720, y = H(i, 2) * 1000 - 20, r = 9 + 62 * H(i, 3) ** 2.2; for (let j = 0; j < 9; j++) { const a = H(i * 9 + j, 5) * 2 * PI, d = r * .75 * H(i * 9 + j, 6), q = r * (.35 + .5 * H(i * 9 + j, 7)), X = x + d * cos(a), Y = y + d * sin(a) * 1.2, g = cx.createRadialGradient(X, Y, 0, X, Y, q); g.addColorStop(0, 'rgba(250,252,255,.95)'); g.addColorStop(.62, 'rgba(240,246,253,.86)'); g.addColorStop(1, 'rgba(225,236,248,0)'); cx.fillStyle = g; cx.fillRect(X - q, Y - q, 2 * q, 2 * q) } } ct.needsUpdate = true }
  const branch = town.getObjectByName('BranchSnow'), rest = branch.position.clone(), tree = town.getObjectByName('SnowTree'), tree0 = { p: tree.position.clone(), r: tree.rotation.y }, BX = -80.3, BZ = -13.2, Ticket = gp.getObjectByName('Ticket'); Ticket.removeFromParent(); const Brush = P('Brush')
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { v, van, mina, man, lady, Ticket, Brush, head: part('HeadSnow'), sun }) : null
  const put = (o, x, z, yaw = PI / 2) => { o.visible = true; o.position.set(x, 0, z); o.rotation.y = yaw }
  // 走りの時間割：#5 の頭から、#13 の 0.95 秒で止まる
  const V = 5.6, TD = 1.9, back = (tau) => tau <= 0 ? 0 : tau < TD ? V / TD * tau * tau / 2 : V * (tau - TD / 2)
  function pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, nm = s.name; for (const o of [mina, man, lady, patrol, ...opp, ...clumps, ...puff]) o.visible = false; pile.visible = powder.visible = splat.visible = false
    const s13 = s.since(13), tau = .95 - s13, go = n >= 5 && n <= 13, d = back(max(0, tau)), x = n < 5 ? LOT[0] : n < 24 ? STOP - d : PULL[0]
    const s14 = s.since(14), q = n < 12 ? 0 : n === 12 ? .05 * smooth(k, .25, 1.0) : n === 13 ? .05 + .05 * smooth(k, .2, .95) : n < 26 ? .10 + .90 * smooth(s14, .05, .62) ** 1.3 : 0, done = n >= 26, haz = n >= 17 && n < 24
    v.apply({ x, z: n < 5 ? LOT[1] : n < 24 ? LZ : PULL[1], yaw: n < 5 || n >= 24 ? 0 : PI / 2, distance: -d, brake: n === 12 ? k > .2 : n >= 13 && n < 24, signal: haz && !(n === 17 && k < .5) ? 'hazard' : 'off', phase: t })
    // ---- ミニバンの雪
    showSnow(!done); slide(vs, n < 24 ? q : 1); part('RoofLeft').visible = q > .12 && !done; part('GlassFrost').visible = q < .6; const w = part('SnowWiper'); w.visible = n >= 15 && n < 26; const roof = part('RoofSnow'), inside = nm === 'white'; roof.material.emissiveIntensity = inside ? 1.33 : 0
    w.rotation.z = n === 16 ? .05 * sin(k * 15) * smooth(k, 0, .2) : 0; { const q = n > 17 ? 1 : n === 17 ? smooth(k, .10, .30) : 0, [ax, ay, az] = globalThis.TIP ?? [0, 0, 1.5 + (n === 17 ? .45 * sin(max(0, k - .2) * 22) * Math.exp(-max(0, k - .2) * 6) : 0)]; part('WiperTip').rotation.set(ax * q, ay * q, az * q) }
    // ---- 後ろの車：男、女、水無瀬（広めの車間）
    if (go || n >= 14 && n < 24) { const f = min(1, tau / TD), g = n < 14 ? max(0, f) : 0, g1 = 4.25 + 4.5 * g, slow = n === 7 ? 1.4 * smooth(k, .2, 1.3) : n > 7 && n < 13 ? 1.4 : 0; const a = x - g1 - (.0) - slow * g; put(man, a - .25, LZ); put(lady, a - 5.7 - 3.2 * g, LZ); put(mina, a - 11.6 - 8.5 * g, LZ); for (const o of [man, lady, mina]) brake(o, n >= 13 && k > .1 || n >= 14 || n === 7 && o === man) }
    if (n < 5) { put(mina, MLOT[0], MLOT[1], 0); brake(mina, false) } if (n === 25) { put(mina, -91 + 6.0 * k, LZ); brake(mina, false) }
    cs.visible = n < 4; mRoof.morphTargetInfluences[mRoof.morphTargetDictionary.thin] = n === 2 ? .25 + .55 * smooth(k, 0, 1.8) : n === 3 ? .8 : .2
    // ---- 対向車とパトカー
    if (go) opp.forEach((o, i) => { const p = 40 - ((6.2 * t + i * 31) % 93); put(o, p + (x > -20 ? 10 : -35), 1.65, -PI / 2); o.visible = !(n === 11) && abs(o.position.x - x) > 4 }); if (n === 11) put(patrol, x + 11 - 9 * k, 1.65, -PI / 2); if (n >= 20 && n < 24) put(patrol, 5.2, 1.85, PI / 2); if (n >= 24) { const p = -50 - ((5.5 * t) % 60); put(opp[0], p, 1.65, -PI / 2) }
    lights(town, n < 18 ? 'Red' : 'Green', n < 13 || n < 18 ? 'Green' : 'Red'); if (n >= 5 && n < 12) lights(town, 'Green')
    // ---- 飛ぶかたまり：#6 屋根から後ろの車の手前へ
    const fly = (i, p0, p1, h, u, sc = 1) => { const o = clumps[i]; if (u <= 0 || u >= 1) return; o.visible = true; o.position.set(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u + h * 4 * u * (1 - u), p0[2] + (p1[2] - p0[2]) * u); o.rotation.set(t * 5 + i, t * 3.1 + i * 2, 0); o.scale.setScalar(sc) }
    const dust = (c, sp, u, grow, fallv, op = .9, size = .075) => { powder.visible = u > 0; powder.material.opacity = op; powder.material.size = size; for (let i = 0; i < N; i++) { const a = H(i, 1) * 2 * PI, r = H(i, 2) ** .5, e = 1 - Math.exp(-grow * u); pp[i * 3] = c[0] + sp[0] * r * cos(a) * (.25 + e); pp[i * 3 + 1] = c[1] + sp[1] * (H(i, 3) - .3) * (.3 + e) - fallv * u * (.5 + H(i, 4)) * u; pp[i * 3 + 2] = c[2] + sp[2] * r * sin(a) * (.25 + e) } pg.attributes.position.needsUpdate = true }
    if (n === 5 || n === 6 || n === 8 || n === 9) { const c = n === 6 ? k : (t % 1.3) - .1; for (let i = 0; i < 9; i++) { const u = (c - .10 - .07 * i) / (.50 + .12 * H(i, 7)), z = LZ + (H(i, 8) - .5) * 1.9; fly(i, [x - 1.6 - H(i, 9), 2.2, z], [x - 4.9 - 1.9 * H(i, 5), .12, z + (H(i, 4) - .5) * .8], .35, u, n === 6 ? 1.1 - .5 * H(i, 2) : .5) } dust([x - 3.6, 1.5, LZ], [1.9, 1.0, 1.25], max(.01, n === 6 ? k + .15 : .6 + .2 * sin(t * 4)), 2.4, .25, n === 6 ? .9 : .55) }
    if (n === 14) { const u = s14 - .42; for (let i = 0; i < 12; i++) { const a = H(i, 1) * 2 * PI; fly(i, [x + 1.9, 1.3, LZ + (H(i, 2) - .5) * 1.4], [x + 2.9 + 1.0 * H(i, 3), .12, LZ + 2.1 * (H(i, 4) - .5) * 1.6], .25, u / (.34 + .2 * H(i, 6)), .6) } if (u > 0) dust([x + 1.7, 1.45, LZ], [1.7, 1.1, 1.7], u, 5, .5) }
    if (n === 12) dust([x + .6, 2.1, LZ], [.8, .3, 1.0], .3 + .2 * k, 2, .6, .6)
    if (n === 4 || n === 2) { const c = [MLOT[0] - .2, 1.65, MLOT[1] + .1], u = (k % .75) + .05; for (let i = 0; i < 6; i++) fly(i, [c[0] + .3, 1.75, c[2] + (H(i, 1) - .5)], [c[0] + 1.5 + .5 * H(i, 2), .15, c[2] + 1.5 * (H(i, 3) - .5)], .25, (u - .05 * i) / .5, .55); dust([c[0] + .9, 1.6, c[2]], [.7, .5, .8], u, 3, 1.0, .75) }
    // ---- 枝の雪：#27 で枝からはずれ、粉になって落ちる
    if (n >= 24) { tree.position.set(-78.13, 0, -14.20); tree.rotation.y = -PI / 2 } else { tree.position.copy(tree0.p); tree.rotation.y = tree0.r }
    const s27 = s.since(27), dr = n < 27 ? 0 : max(0, s27 - .05); branch.position.copy(rest); branch.visible = n < 27 || dr < .30; if (n >= 27 && dr < .30) branch.position.y -= 4.9 * dr * dr; if (n === 27) { for (let i = 0; i < 18; i++) fly(i, [BX + (H(i, 1) - .5) * 1.9, 3.25, BZ + (H(i, 2) - .5) * 2.0], [BX + (H(i, 1) - .5) * 2.4, i % 2 ? .2 : 1.95, BZ + (H(i, 2) - .5) * 2.6], .05, (dr - .14 - .03 * H(i, 3)) / .36, .55); if (dr > .15) dust([BX + .2, 2.25, BZ], [1.6, 1.5, 1.6], dr - .15, 3.0, .9, max(0, .95 - .28 * max(0, dr - .6)), .09) }
    if (n >= 26) { pile.visible = true; pile.position.set(-78.5, 0, -16.0); pile.scale.setScalar(.6) } if (n === 27 && dr > .48) { showSnow(true); for (const q of ['RoofSnow', 'GlassFrost', 'SideSnow', 'SnowWiper']) part(q).visible = false; part('RoofLeft').visible = true } else if (n < 26) { part('RoofSnow').visible = part('SideSnow').visible = true }
    if (nm === 'manPov') { splat.visible = true; splash(n === 6 ? max(0, (k - .55) * 1.6) : 1) }
    { const o = n >= 19 && n < 23; for (const q of ['Pane_-1_2']) van.getObjectByName(q).visible = !o; if (o) part('DoorSnowR') ? part('DoorSnowR').visible = false : van.getObjectByName('DoorSnowR').visible = false }
    root.updateMatrixWorld(true); cast?.pose(s, { dr }); cast?.breath(puff, s); root.updateMatrixWorld(true); return s
  }
  // カメラのまわりに、ちらちら降る雪
  function sync(camera, t, on = true) { fall.visible = on; if (on) { const c = camera.position, B = [13, 9, 13]; for (let i = 0; i < M; i++) { const a = [H(i, 1) * B[0] + .35 * sin(t * .8 + i), H(i, 2) * B[1] - t * (.75 + .4 * H(i, 4)), H(i, 3) * B[2] + .3 * sin(t * .7 + i * 2)]; for (let j = 0; j < 3; j++) { const b = B[j], o = c.getComponent(j); let q = (a[j] - o) % b; if (q < -b / 2) q += b; if (q > b / 2) q -= b; sp[i * 3 + j] = o + q } } sg.attributes.position.needsUpdate = true } if (powder.visible) { const c = camera.position; for (let i = 0; i < N; i++) if ((pp[i * 3] - c.x) ** 2 + (pp[i * 3 + 1] - c.y) ** 2 + (pp[i * 3 + 2] - c.z) ** 2 < .8) pp[i * 3 + 1] = -50 } if (splat.visible) { const D = .30, h = 2 * D * Math.tan(camera.fov * PI / 360); splat.scale.set(h * camera.aspect, h, 1); splat.quaternion.copy(camera.quaternion); splat.position.copy(camera.position).addScaledVector(new T.Vector3(0, 0, -1).applyQuaternion(camera.quaternion), D) } }
  return { root, van, mina, man, lady, patrol, cast, town, pose, sync, inVan: (o) => part('RoofSnow').visible = o }
}
