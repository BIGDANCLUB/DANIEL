// DM-009 の舞台：5話の細い道と大通りを借り、標識と矢印を外す。キララの左後ろの家を奥へ下げ、車1台分の空きを作る。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { createSet as lane } from '../oneway3d/stage.mjs'
import { finish, contact } from '../highway3d/studio.mjs'
import { wagonRig } from '../wagon3d/rig.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
export const VAN = { x: .10, z: 22.5 }, WAGON = { x: -.02, z: 27.86 }, POCKET = { x0: -5.15, x1: -1.7, z0: 31.75, z1: 42.2 }
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
function pocket(road) {
  const w1 = road.getObjectByName('West1'); w1.position.x -= 3.5
  const g = new T.Group(); g.name = 'Pocket'
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); x.fillStyle = '#8d8d8c'; x.fillRect(0, 0, 512, 512)
  let s = 9; const r = () => (s = (s * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 26000; i++) { const v = 92 + r() * 92; x.fillStyle = `rgba(${v},${v},${v - 3},.5)`; x.fillRect(r() * 512, r() * 512, 1.6, 1.6) }
  const map = new T.CanvasTexture(c); map.wrapS = map.wrapT = T.RepeatWrapping; map.repeat.set(1.6, 4.6); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8
  const ground = new T.MeshStandardMaterial({ map, roughness: .95, color: 0xb9b9b6 }), wall = new T.MeshStandardMaterial({ color: 0xbdb8ad, roughness: .9 }), cap = new T.MeshStandardMaterial({ color: 0x8f8b83, roughness: .85 }), white = new T.MeshStandardMaterial({ color: 0xf4f4ef, roughness: .7 })
  const add = (geo, m, a, b, d) => { const o = new T.Mesh(geo, m); o.position.set(a, b, d); o.castShadow = o.receiveShadow = true; g.add(o); return o }
  const { x0, x1, z0, z1 } = POCKET, L = z1 - z0, W = x1 - x0
  add(new T.BoxGeometry(W, .3, L), ground, (x0 + x1) / 2, -.03, (z0 + z1) / 2)
  const ap = new T.BufferGeometry(), y = .121; ap.setAttribute('position', new T.Float32BufferAttribute([x1 - .02, y, z0, x1 + .42, .012, z0, x1 - .02, y, z1, x1 + .42, .012, z1], 3)); ap.setAttribute('uv', new T.Float32BufferAttribute([0, 0, .2, 0, 0, 1, .2, 1], 2)); ap.setIndex([0, 2, 1, 1, 2, 3]); ap.computeVertexNormals(); const am = ground.clone(); am.side = T.DoubleSide; add(ap, am, 0, 0, 0)
  for (const z of [z0 - .06, z1 + .06]) { add(new T.BoxGeometry(W, 1.15, .12), wall, (x0 + x1) / 2, .60, z); add(new T.BoxGeometry(W + .04, .07, .18), cap, (x0 + x1) / 2, 1.2, z); for (let i = 1; i < 3; i++) add(new T.BoxGeometry(W + .004, .012, .126), cap, (x0 + x1) / 2, i * .38 + .06, z) }
  for (const [a, b, d, e] of [[x0 + .45, z0 + .7, W - .75, .09], [x0 + .45, z1 - .7, W - .75, .09]]) add(new T.BoxGeometry(d, .004, e), white, a + d / 2, .124, b)
  add(new T.BoxGeometry(.09, .004, L - 1.4), white, x0 + .5, .124, (z0 + z1) / 2)
  road.add(g); return g
}
function car(model, x, z, yaw, kind, color) {
  const root = finish(model.clone()); if (color) root.traverse((o) => { if (o.material?.name === 'Body') { o.material = o.material.clone(); o.material.color.setHex(color) } })
  root.traverse((o) => { if (['Glass', 'Windshield'].includes(o.material?.name)) { o.material = o.material.clone(); o.material.opacity = .2 } })
  const rig = controls(root); contact(root, 0, 0, 2.7, 5, .008, .83); lamps(root, kind).set({ brake: true, signal: 'off', phase: 0 }); root.position.set(x, .001, z); root.rotation.y = yaw; return { root, rig }
}
export async function createSet({ actors = true } = {}) {
  const [base, wm, km, ky] = await Promise.all([lane({ actors, flow: 'constant', monitorWidth: 64 }), load('../pickup3d/out/wagon_empty.glb'), load('../cars3d/out/kei_mint.glb'), load('../cars3d/out/kei_yellow.glb')])
  const { road } = base; for (const n of ['Direction204', 'NoEntry303', 'OneWay326A']) road.getObjectByName(n).visible = false
  base.sedan.visible = false; const space = pocket(road)
  const wagon = wm; wagon.traverse((o) => { const m = o.material; if (!m) return; if (m.name === 'Privacy') { o.material = m.clone(); o.material.opacity = .985; o.material.color.setHex(0x08090b); o.material.roughness = .12 } else if (['Glass', 'Windshield'].includes(m.name)) { o.material = m.clone(); o.material.opacity = .16 } })
  contact(wagon, 0, 0, 2.7, 5, .008, .83); wagon.position.set(WAGON.x, .001, WAGON.z); wagon.rotation.y = Math.PI; const rig = wagonRig(wagon); rig.door(0); rig.passengerDoor(0); base.root.add(wagon)
  const pane = base.van.getObjectByName('Pane_-1_2')
  const line = [car(km, .1, 33.3, Math.PI, 'kei', 0x6f8fb5), car(ky, .05, 38.9, Math.PI, 'kei'), car(km, .1, 44.5, Math.PI, 'kei', 0xd06a55), car(ky, .05, 16.1, 0, 'kei', 0xe9e9e4)]; for (const c of line) { c.root.visible = false; base.root.add(c.root) }
  const cast = actors ? await (await import('./cast.mjs')).createActors(base, wagon, rig) : null, S = structuredClone(base.sample(12, 'constant'))
  function pose(s) {
    const q = { ...S, seconds: 62 + s.t }; q.van = { ...S.van, x: VAN.x, z: VAN.z, yaw: 0, brake: true, signal: 'off', phase: s.t }
    base.pose(q); base.sedan.visible = false; pane.visible = false
    rig.window(s.wagonWindow ?? 1); rig.lights({ seconds: s.t, brake: true })
    for (const c of line) c.root.visible = !!s.queue
    base.root.updateMatrixWorld(true); cast?.pose(s); base.root.updateMatrixWorld(true); return s
  }
  return { ...base, wagon, wagonRig: rig, space, line, cast, pose }
}
