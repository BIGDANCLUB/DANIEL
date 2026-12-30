// DM-020 の舞台：11話の駐車場（lot3d の作り）＋放送室・スピーカー・向かいの家・小物（hoso3d）。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { wagonRig } from '../wagon3d/rig.mjs'
import { lamps } from '../merge3d/lights.mjs'
import { canvas } from '../sa3d/stage.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene), { sin, cos, PI, min, max, hypot, atan2 } = Math
export const PARK = [['wagon', 6.45, 4.35], ['kei', 8.95, 4.35, 0xf2b6c6], ['yellow', 11.45, 4.35, 0x8f7fc0]], LINE = [['compact', 1.35, 5.2], ['kei', 1.30, -.6, 0x547694], ['yellow', 1.34, -6.0], ['van', 1.32, -11.9], ['kei', 1.36, -17.3, 0xe78959], ['yellow', 1.32, -22.6, 0x9fb7a2]]
export const ROOM = [60, 0, 0], HORN = [12.75, 4.15, 1.45], ROAD = 1.75, HOUSE = [-6.35, 0, 6.4]
function place(root, model, kind, x, z, color) {
  const o = finish(model.clone()); o.traverse((q) => { const m = q.material; if (!m) return; if (color && m.name === 'Body') { q.material = m.clone(); q.material.color.setHex(color) } if (['Glass', 'Windshield'].includes(m.name)) { q.material = m.clone(); q.material.opacity = .18 } })
  contact(o, 0, 0, 2.7, 4.9, .008, .83); o.position.set(x, .001, z); let rig = null, light = null
  if (kind === 'wagon') { rig = wagonRig(o); rig.door(0); rig.passengerDoor(0); rig.window(0) } else if (kind !== 'compact') { rig = controls(o); light = lamps(o, kind === 'van' ? 'van' : 'kei') }
  root.add(o); return { root: o, rig, light, kind, x, z }
}
// 地面の高さ（駐車場は道より11.5cm高く、歩道の切り下げがなだらかな坂）
export const LOT = .117, ground = (x) => .115 * min(1, max(0, (x - 2.95) / 2.25))
const settle = (o) => { const s = sin(o.rotation.y), f = ground(o.position.x + 1.25 * s), r = ground(o.position.x - 1.25 * s); o.position.y = .001 + (f + r) / 2; o.rotation.order = 'YXZ'; o.rotation.x = -Math.atan2(f - r, 2.5) }
// 道のり：点をなめらかにつなぎ、進む向きに車体を向ける
const path = (pts) => { const c = new T.CatmullRomCurve3(pts.map(([x, z]) => new T.Vector3(x, 0, z)), false, 'centripetal'), L = c.getLength(); return { L, at(o, s) { const u = min(1, max(0, s / L)), p = c.getPointAt(u), d = c.getTangentAt(u); o.position.set(p.x, .001, p.z); o.rotation.y = atan2(d.x, d.z); settle(o) } } }
export async function createSet({ actors = true } = {}) {
  const root = new T.Group(), files = { wagon: '../pickup3d/out/wagon_empty.glb', kei: '../cars3d/out/kei_mint.glb', yellow: '../cars3d/out/kei_yellow.glb', van: '../cars3d/out/van.glb', compact: '../exit3d/out/mob2_compact.glb' }, M = {}, H = '../hoso3d/out/'
  const town = new T.Group(); root.add(town); town.add(await load('../pickup3d/out/pickup.glb')); await Promise.all(Object.entries(files).map(async ([k, p]) => { M[k] = await load(p) }))
  const parked = PARK.map(([k, x, z, c]) => place(town, M[k], k, x, z, c)), line = LINE.map(([k, x, z, c]) => place(town, M[k], k, x, z, c)), wagon = parked[0]
  const [room, horn, houses] = await Promise.all(['room', 'speaker', 'houses'].map((n) => load(H + n + '.glb').catch(() => new T.Group()))); room.position.set(...ROOM); root.add(room); horn.position.set(...HORN); horn.rotation.set(.16, -.32, 0, 'YXZ'); town.add(horn)
  houses.position.set(...HOUSE); houses.rotation.y = PI / 2; town.add(houses); const win = [1, 2, 3, 4].map((i) => houses.getObjectByName('Win' + i)), win0 = win.map((w) => w?.position.x ?? 0), cone = horn.getObjectByName('Horn') ?? horn
  const lampOn = []; room.traverse((o) => { if (/OnAir/i.test(o.name)) o.traverse((q) => { if (q.isMesh) { q.material = q.material.clone(); lampOn.push(q.material) } }) })
  { const l = new T.PointLight(0xfff0dd, 5.5, 9, 1.7); l.position.set(ROOM[0] - .7, 2.35, ROOM[2] + 1.3); room.userData.lights = [l]; const k = new T.PointLight(0xdbe9ff, 3.2, 8, 1.8); k.position.set(ROOM[0] + 1.4, 1.7, ROOM[2] + 1.2); room.userData.lights.push(k); root.add(l, k) }
  // 音の輪：スピーカーから広がる
  const rings = Array.from({ length: 3 }, () => { const m = new T.Mesh(new T.RingGeometry(.93, 1, 72), new T.MeshBasicMaterial({ color: 0xffe14d, transparent: true, side: T.DoubleSide, depthWrite: false, toneMapped: false })); horn.add(m); return m })
  { const F = (n) => `900 ${n}px "Noto Sans CJK JP"`, map = canvas(900, 560, (c, w, h) => { c.fillStyle = '#fff'; c.beginPath(); c.roundRect(0, 0, w, h, 46); c.fill(); c.strokeStyle = '#1d7a52'; c.lineWidth = 26; c.beginPath(); c.roundRect(24, 24, w - 48, h - 48, 32); c.stroke(); c.textAlign = 'center'; c.fillStyle = '#1d7a52'; c.font = F(150); c.fillText('園関係者', w / 2, 236); c.fillStyle = '#1d1c22'; c.font = F(118); c.fillText('送迎専用', w / 2, 420) })
    const b = new T.Mesh(new T.PlaneGeometry(1.0, .622), new T.MeshBasicMaterial({ map, toneMapped: false, side: T.FrontSide })), g = new T.Group(); b.position.set(0, 1.42, .03); g.add(b); const st = new T.MeshStandardMaterial({ color: 0xc9cdd0, metalness: .4, roughness: .4 }), bk = new T.Mesh(new T.BoxGeometry(1.02, .64, .03), st); bk.position.set(0, 1.42, .01); g.add(bk); for (const x of [-.36, .36]) { const p = new T.Mesh(new T.CylinderGeometry(.022, .022, 1.7, 12), st); p.position.set(x, .85, -.03); p.castShadow = true; g.add(p) } g.position.set(5.02, .11, 7.4); g.rotation.y = -.10; town.add(g) }
  const cast = actors ? await (await import('./cast.mjs')).createActors({ root, town, room, line, wagon, houses }) : null
  const OUT = path([[6.45, 4.35], [6.45, 7.6], [5.7, 9.6], [3.9, 10.8], [2.5, 12.4], [ROAD, 15.6], [ROAD, 30]]), IN = path([[1.35, 5.2], [1.42, 8.2], [2.5, 10.6], [4.9, 11.2], [6.35, 9.4], [6.45, 6.4], [6.45, 4.35]])
  const inRoom = (s) => /^room/.test(s.name)
  function pose(s) {
    const { t, name } = s, n = parseInt(s.id), k = s.ct, sec = s.sec; town.visible = !inRoom(s); room.visible = inRoom(s); for (const l of room.userData.lights) l.visible = inRoom(s)
    const air = [6, 8, 11, 13, 26].includes(n) || name === 'roomIn' && sec > .45; for (const m of lampOn) { m.emissive?.setHex(0xff2414); if (m.emissive) m.emissiveIntensity = air ? 2.4 : .05 }
    // 駐車場の車：19番でキララの車が出て、20番で列の先頭が入る。21番から、キララの車は園の前の道
    for (const [i, c] of parked.entries()) { c.root.visible = n < 19 || i === 0 && (n === 19 || n >= 21); c.root.position.set(c.x, LOT - .001, c.z); c.root.rotation.set(0, 0, 0); c.light?.set({ brake: false, signal: 'off', phase: 0 }) }
    let roll = 0; const drive = n >= 21, stop = n >= 22
    if (n === 19 && name === 'leave') { const d = .6 + 5.2 * smooth(sec, 0, 1.5) * 1.0; OUT.at(wagon.root, d); roll = d } else if (drive) { const go = 7.2 + 1.9 * (n === 21 ? k : 0), z = stop ? 12.4 : go; wagon.root.position.set(ROAD, .001, z); wagon.root.rotation.set(0, 0, 0); roll = z }
    wagon.rig.travel(roll); wagon.rig.window(drive ? 1 : 0); wagon.rig.lights({ seconds: t, ...(n === 22 || n === 23 ? { brake: 1 } : {}) })
    for (const [i, c] of line.entries()) { c.root.visible = n < 21; c.root.position.set(c.x, .001, c.z); c.root.rotation.set(0, 0, 0); if (n === 20) { if (i === 0) IN.at(c.root, name === 'enter' ? 3.0 + 7.6 * smooth(sec, -.2, 1.5) : .2 + 1.5 * k); else c.root.position.z += 5.4 * smooth(k, .15 * i, .15 * i + 1.1) } c.light?.set({ brake: n !== 20, signal: 'off', phase: t }) }
    // スピーカー：放送の声でふるえる
    const v = s.mouth.hoso?.amp ?? 0; cone.scale.setScalar(1 + .035 * v * (.6 + .4 * sin(t * 70))); rings.forEach((m, i) => { const q = (t * 1.15 + i / 3) % 1; m.visible = v > .02 || n === 13 || n === 6; const r = .20 + 1.9 * q; m.scale.setScalar(r); m.position.set(0, 0, .22 + .75 * q); m.material.opacity = .85 * (1 - q) * min(1, q * 6) })
    win.forEach((w, i) => { if (w) w.position.x = win0[i] + (n === 13 ? .62 * smooth(sec, .10 + .13 * i, .42 + .13 * i) : 0) })
    root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, town, room, parked, line, wagon, horn, houses, cast, pose }
}
