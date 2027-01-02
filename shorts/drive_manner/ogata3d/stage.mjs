// DM-026「大型車の場所に 停める男」の舞台：yard3d（出発時間ごとに縦3台ならぶ列）。車の前は＋Z。18時発の列は x=0。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { drawCurtains, clock } from '../yard3d/views.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
const { max, min } = Math, load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
export const num = (q) => parseInt(q) + (/b$/.test(String(q)) ? .5 : 0)      // '11b' → 11.5
export const VZ = -.023, BZ = -13.5, KEI = [-7, -24.5], REF = [-5.25, -22.8], RY = .152
async function vanV2() {
  const root = await load('../cars_v2/out/van_v2.glb'); await applyCarLook(root, { color: 0x080a11, glass: { Glass: .26, Windshield: .20 } }); const rig = controls(root), { wheels } = rig.car.userData
  contact(root, 0, 0, 3.28, 6.47, .007, .83); for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, .7, 1.07, .008, .92)
  const L = lamps(root, 'van'); return { root, rig, apply(s) { root.position.set(s.x, .001, s.z); root.rotation.y = 0; rig.travel(s.distance ?? 0); return L.set({ brake: false, signal: 'off', ...s }) } }
}
function softCone() {       // 巻いたソフトクリーム
  const g = new T.Group(), c = new T.Mesh(new T.ConeGeometry(.026, .085, 20, 1), new T.MeshStandardMaterial({ color: 0xd99a4e, roughness: .8 })); c.rotation.x = Math.PI; c.position.y = .0425; const cream = new T.MeshStandardMaterial({ color: 0xfffaf0, roughness: .55 }), P = []; for (let i = 0; i <= 140; i++) { const u = i / 140, a = u * 7.2 * Math.PI, r = .019 * (1 - u) ** .8; P.push(new T.Vector3(r * Math.cos(a), .088 + .062 * u, r * Math.sin(a))) }
  for (let i = 0; i <= 140; i += 2) { const m = new T.Mesh(new T.SphereGeometry(.0135 * (1 - .62 * i / 140), 12, 9), cream); m.position.copy(P[i]); g.add(m) } g.add(c); g.traverse((o) => { o.castShadow = true }); return g
}
export async function createSet({ actors = true, sun } = {}) {
  const [yard, v, B, far, kei, props] = await Promise.all([load('../yard3d/out/yard.glb'), vanV2(), load('../yard3d/out/truck.glb'), load('../yard3d/out/truck_far.glb'), load('../cars_v2/out/kei_mint_v2.glb'), load('../yard3d/out/props.glb')])
  const root = new T.Group(), van = v.root; await applyCarLook(B, { color: 0x146894 }); contact(B, 0, 0, 4.3, 16, .007, .85); await applyCarLook(kei, { color: 0xe9e4d8 }); contact(kei, 0, 0, 2.6, 4.48, .004, .85); root.add(yard, van, B, kei)
  // どの列も夕方までトラックでいっぱい（隣が空くと、金森は横から出られてしまう。ユーザー指摘・2027-01-02）。空きは、小さい車が来る枠（左から7列目の最後）だけ
  const fleet = [], tone = [0xf1efe6, 0x1b426b, 0x77a8af, 0xe19a32, 0x246a63, 0x932f38, 0xdfe5ea, 0x4b6f9c], list = [[0, 1, 0xc5361c], [-1, 1, 0xf1efe6], [-1, 0, 0x932f38], [-1, -1, 0x246a63], [1, 1, 0x1b426b], [1, 0, 0x77a8af], [1, -1, 0xe19a32]]; for (const c of [-4, -3, -2, 2, 3, 4]) for (const r of [1, 0, -1]) if (c !== -2 || r !== -1) list.push([c, r, tone[(c * 5 + r * 3 + 40) % 8]])
  for (const [c, r, color] of list) { const t = far.clone(); t.position.set(c * 3.5, 0, r * 13.5); await applyCarLook(t, { color }); contact(t, 0, 0, 4.3, 16, .007, .85); root.add(t); fleet.push(t) }
  const P = (n) => { const o = props.getObjectByName(n); o.position.set(0, 0, 0); return o }, Blanket = P('Blanket'); Blanket.position.set(.34, 1.607, 3.914); Blanket.scale.x = .84; B.add(Blanket); const Coffee = P('Coffee'), Phone = P('Phone'), Cones = P('EmptyCones'), Soft = softCone()
  const car = van.getObjectByName('Car'); Cones.position.set(-.02, 1.122, 1.13); Cones.rotation.y = .12; car.add(Cones)
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { v, van, truck: B, kei, Coffee, Phone, Soft, sun }) : null
  function pose(s) {
    const n = num(s.id), k = s.ct ?? 0, t = s.t
    // ---- ミニバン：#1 で列のまん中へ
    const q1 = n === 1 ? 1 - (1 - min(1, k / 1.95)) ** 2 : 1, dz = 9.5 * (1 - q1); v.apply({ x: 0, z: VZ - dz, distance: -dz, brake: n === 1 && k > .7, signal: 'off', phase: t })
    // ---- トラックB：#4 で後ろの枠へ、まっすぐ
    const q4 = n === 4 ? 1 - (1 - min(1, k / 2.75)) ** 2 : 1, dB = 13 * (1 - q4); B.visible = n >= 4; B.position.set(0, 0, BZ - dB); for (let i = 1; i <= 8; i++) { const w = B.getObjectByName(i === 1 ? 'Wheel' : 'Wheel_' + i); if (w) w.rotation.x = -dB / .486 }
    drawCurtains(B, n <= 4 ? 1 : n === 5 ? 1 - smooth(k, .35, 1.15) : 0); if (n <= 4) B.getObjectByName('RestSign').visible = false
    const q18 = n < 18 ? 0 : n > 18 ? 1 : 1 - (1 - min(1, k / 1.1)) ** 2, qb = n === 19 ? 0 : 0; kei.visible = n >= 18; kei.position.set(KEI[0], 0, KEI[1] - 6.5 * (1 - q18) + qb)
    clock(yard, n < 12 ? 9 : n < 14 ? 10 : n < 18 ? 12 : 16, n < 12 ? 0 : n < 18 ? 4 : 56)
    Blanket.visible = n === 13 || n === 16; Cones.visible = n === 15 || n === 17
    van.getObjectByName('Pane_-1_2').visible = n !== 17
    root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, yard, van, truck: B, kei, fleet, cast, pose, evening: (n) => n >= 18 }
}
