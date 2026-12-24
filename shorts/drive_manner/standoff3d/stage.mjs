// DM-009 の舞台：2台がピッタリ寄ればすれ違える道（舗装5.1m）。金森は自分の左端までピッタリ、キララはほぼ真ん中で、寄りきらない。金森の真後ろは十字路。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { createSet as lane } from '../oneway3d/stage.mjs'
import { finish, contact } from '../highway3d/studio.mjs'
import { wagonRig } from '../wagon3d/rig.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
export const VAN = { x: 1.30, z: 7.55 }, WAGON = { x: -.18, z: 12.55 }, SIDE = -1.42       // SIDE＝キララが寄るべき位置
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
function paint(root) {
  const plane = (w, d, x, z, yaw, draw, px = 200, o = {}) => {
    const c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(d * px); const g = c.getContext('2d'); draw(g, c.width, c.height)
    const map = new T.CanvasTexture(c); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 16
    const m = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshStandardMaterial({ map, transparent: true, roughness: .8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, ...o })); m.rotation.set(-Math.PI / 2, 0, yaw); m.position.set(x, .012, z); m.receiveShadow = true; root.add(m); return m
  }
  const worn = (g, w, h) => { g.globalCompositeOperation = 'destination-out'; let s = 5; const r = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < w * h / 260; i++) { g.fillStyle = `rgba(0,0,0,${.15 + .35 * r()})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 2 + r() * 3) } g.globalCompositeOperation = 'source-over' }
  const fill = (g, w, h) => { g.fillStyle = '#f4f4ee'; g.fillRect(0, 0, w, h); worn(g, w, h) }
  const stop = (x, z, yaw) => plane(1.75, 5.0, x, z, yaw, (g, w, h) => { g.fillStyle = '#f4f4ee'; g.textAlign = 'center'; g.textBaseline = 'middle'; ['止', 'ま', 'れ'].forEach((t, i) => { g.save(); g.translate(w / 2, h * (.17 + .33 * i)); g.scale(1.0, .90); g.font = `900 ${Math.round(w * .98)}px "Noto Sans CJK JP"`; g.fillText(t, 0, 0); g.restore() }); worn(g, w, h) })
  stop(-1.27, 7.85, 0); plane(2.35, .42, -1.25, 4.75, 0, fill); stop(1.27, -7.85, Math.PI); plane(2.35, .42, 1.25, -4.75, 0, fill)
  for (const s of [1, -1]) for (const t of [1, -1]) { for (let i = 0; i < 6; i++) plane(.13, 14, s * 2.42, t * (4.6 + 7 + i * 14), 0, fill, 60); for (let i = 0; i < 5; i++) plane(14, .13, t * (3.4 + 7 + i * 14), s * 3.16, 0, fill, 60) }
  // 図の印：キララが寄る場所と矢印（説明の画だけに出す）
  const guide = new T.Group(); guide.name = 'Guide'; root.add(guide)
  const flat = (w, d, x, z, draw) => { const m = plane(w, d, x, z, 0, draw, 160); m.material = new T.MeshBasicMaterial({ map: m.material.map, transparent: true, depthTest: false, toneMapped: false }); m.renderOrder = 50; m.receiveShadow = false; m.position.y = .05; guide.add(m) }
  const gap = WAGON.x - .80 + 2.36; flat(gap, 4.1, -2.36 + gap / 2, WAGON.z, (g, w, h) => { g.fillStyle = 'rgba(255,214,0,.38)'; g.fillRect(0, 0, w, h); g.strokeStyle = '#ffe100'; g.lineWidth = 20; g.setLineDash([54, 30]); g.strokeRect(14, 14, w - 28, h - 28) })
  flat(1.3, .85, WAGON.x - .62, WAGON.z - 3.05, (g, w, h) => { g.fillStyle = '#ffe100'; g.strokeStyle = '#1b1b1b'; g.lineWidth = 9; g.beginPath(); g.moveTo(8, h / 2); g.lineTo(w * .40, 10); g.lineTo(w * .40, h * .30); g.lineTo(w - 10, h * .30); g.lineTo(w - 10, h * .70); g.lineTo(w * .40, h * .70); g.lineTo(w * .40, h - 10); g.closePath(); g.fill(); g.stroke() })
  return guide
}
function car(model, x, z, yaw, kind, color) {
  const root = finish(model.clone()); if (color) root.traverse((o) => { if (o.material?.name === 'Body') { o.material = o.material.clone(); o.material.color.setHex(color) } })
  root.traverse((o) => { if (['Glass', 'Windshield'].includes(o.material?.name)) { o.material = o.material.clone(); o.material.opacity = .2 } })
  const rig = controls(root); contact(root, 0, 0, 2.7, 5, .008, .83); lamps(root, kind).set({ brake: true, signal: 'off', phase: 0 }); root.position.set(x, .001, z); root.rotation.y = yaw; return { root, rig }
}
export async function createSet({ actors = true } = {}) {
  const [base, street, wm, km, ky] = await Promise.all([lane({ actors, flow: 'constant', monitorWidth: 64 }), load('./out/street.glb'), load('../pickup3d/out/wagon_empty.glb'), load('../cars3d/out/kei_mint.glb'), load('../cars3d/out/kei_yellow.glb')])
  base.road.visible = false; base.sedan.visible = false; base.root.add(street); const guide = paint(street)
  const wagon = wm; wagon.traverse((o) => { const m = o.material; if (!m) return; if (m.name === 'Privacy') { o.material = m.clone(); o.material.opacity = .985; o.material.color.setHex(0x08090b); o.material.roughness = .12 } else if (['Glass', 'Windshield'].includes(m.name)) { o.material = m.clone(); o.material.opacity = .16 } })
  contact(wagon, 0, 0, 2.7, 5, .008, .83); wagon.position.set(WAGON.x, .001, WAGON.z); wagon.rotation.y = Math.PI; const rig = wagonRig(wagon); rig.door(0); rig.passengerDoor(0); base.root.add(wagon)
  const pane = base.van.getObjectByName('Pane_-1_2')
  const line = [car(km, SIDE, 18.2, Math.PI, 'kei', 0x6f8fb5), car(ky, SIDE + .05, 23.9, Math.PI, 'kei'), car(km, SIDE, 29.6, Math.PI, 'kei', 0xd06a55), car(ky, 1.35, -7.4, 0, 'kei', 0xe9e9e4), car(km, 1.35, -13.1, 0, 'kei', 0x7c8f6a)]; for (const c of line) { c.root.visible = false; base.root.add(c.root) }
  const cast = actors ? await (await import('./cast.mjs')).createActors(base, wagon, rig) : null, S = structuredClone(base.sample(12, 'constant'))
  // 大通りの4車線の車の流れを、横切る道の2車線に使う
  const cross = (c) => { if (Math.abs(c.z) > 3) c.z = 900; else c.z = Math.sign(c.z) * 1.55 }
  function pose(s) {
    const q = { ...S, seconds: 62 + s.t + (s.name === 'avenue' ? .8 : 0), adjustTraffic: cross }; q.van = { ...S.van, x: VAN.x, z: VAN.z, yaw: 0, brake: true, signal: 'off', phase: s.t }
    base.pose(q); base.sedan.visible = false; pane.visible = false; guide.visible = !!s.guide
    rig.window(s.wagonWindow ?? 1); rig.lights({ seconds: s.t, brake: true })
    for (const c of line) c.root.visible = !!s.queue
    base.root.updateMatrixWorld(true); cast?.pose(s); base.root.updateMatrixWorld(true); return s
  }
  return { ...base, road: street, wagon, wagonRig: rig, guide, line, cast, pose }
}
