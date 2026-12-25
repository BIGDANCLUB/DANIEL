// DM-011 の舞台：8話の保育園（pickup3d/out/pickup.glb）。送迎用駐車場の3台分がキララたちの車でうまり、入れない車が道に並ぶ。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { wagonRig } from '../wagon3d/rig.mjs'
import { lamps } from '../merge3d/lights.mjs'
import { canvas } from '../sa3d/stage.mjs'
import { ease as E } from '../aori3d/motion.mjs'
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
// 駐車3台（区画の中）と、道の列（先頭から）
export const PARK = [['wagon', 6.45, 4.35, 0], ['kei', 8.95, 4.35, 0, 0xf2b6c6], ['yellow', 11.45, 4.35, 0, 0x8f7fc0]], LINE = [['compact', 1.35, 5.2], ['kei', 1.30, -.6, 0x547694], ['yellow', 1.34, -6.0], ['van', 1.32, -11.9], ['kei', 1.36, -17.3, 0xe78959], ['yellow', 1.32, -22.6, 0x9fb7a2]]
function place(model, kind, x, z, yaw, color) {
  const root = finish(model.clone()); root.traverse((o) => { const m = o.material; if (!m) return; if (color && m.name === 'Body') { o.material = m.clone(); o.material.color.setHex(color) } if (['Glass', 'Windshield'].includes(m.name)) { o.material = m.clone(); o.material.opacity = .18 } })
  contact(root, 0, 0, 2.7, 4.9, .008, .83); root.position.set(x, .001, z); root.rotation.y = yaw; let rig = null, light = null
  if (kind === 'wagon') { rig = wagonRig(root); rig.door(0); rig.passengerDoor(0); rig.window(0) } else if (kind !== 'compact') { rig = controls(root); light = lamps(root, kind === 'van' ? 'van' : 'kei') }
  return { root, rig, light, kind, z }
}
function signs(root) {
  const F = (n) => `900 ${n}px "Noto Sans CJK JP"`, g = new T.Group(); root.add(g); const post = (x, y, z, h) => { const m = new T.Mesh(new T.CylinderGeometry(.035, .035, h, 12), new T.MeshStandardMaterial({ color: 0xc9cdd0, metalness: .4, roughness: .4 })); m.position.set(x, y, z); m.castShadow = true; g.add(m) }
  const map = canvas(900, 1180, (c, w, h) => { c.fillStyle = '#fff'; c.beginPath(); c.roundRect(0, 0, w, h, 50); c.fill(); c.strokeStyle = '#d3202c'; c.lineWidth = 34; c.beginPath(); c.roundRect(28, 28, w - 56, h - 56, 34); c.stroke(); c.textAlign = 'center'; c.fillStyle = '#d3202c'; c.font = F(220); c.fillText('停車も', w / 2, 330); c.fillText('禁止！', w / 2, 590); c.fillStyle = '#1d1c22'; c.font = F(92); c.fillText('お迎えの方も', w / 2, 790); c.fillText('停めないで', w / 2, 910); c.fillText('ください', w / 2, 1030) })
  const b = new T.Mesh(new T.PlaneGeometry(.92, 1.206), new T.MeshBasicMaterial({ map, toneMapped: false, side: T.DoubleSide })); b.position.set(4.02, 1.52, -2.55); b.rotation.y = -Math.PI / 2; g.add(b); post(4.09, .9, -2.15, 1.8); post(4.09, .9, -2.95, 1.8); return b
}
export async function createSet({ actors = true } = {}) {
  const root = new T.Group(), files = { wagon: '../pickup3d/out/wagon_empty.glb', kei: '../cars3d/out/kei_mint.glb', yellow: '../cars3d/out/kei_yellow.glb', van: '../cars3d/out/van.glb', compact: '../exit3d/out/mob2_compact.glb' }, M = {}
  const road = await load('../pickup3d/out/pickup.glb'); root.add(road); await Promise.all(Object.entries(files).map(async ([k, p]) => { M[k] = await load(p) })); const board = signs(root)
  const parked = PARK.map(([k, x, z, yaw, c]) => place(M[k], k, x, z, yaw, c)), line = LINE.map(([k, x, z, c]) => place(M[k], k, x, z, 0, c)); root.add(...parked.map((c) => c.root), ...line.map((c) => c.root))
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { parked, line }) : null
  function pose(s) {
    for (const [i, c] of line.entries()) { c.root.visible = i < (s.queue ?? 6); c.root.position.z = c.z - (i === 0 ? 5 * (1 - E(s.come ?? 1, 0, 1)) : 0); c.light?.set({ brake: true, signal: 'off', phase: s.t }) }
    for (const c of parked) c.light?.set({ brake: false, signal: 'off', phase: 0 }); parked[0].rig.lights({ seconds: 0 })
    root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, road, parked, line, board, cast, pose }
}
