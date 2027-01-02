// DM-027「フェリーの列に 停める男」の舞台：ferry3d（港・船・島）。場所は番号と画で切り替わる。単位 m、前は +Z
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { createSea } from '../ferry3d/sea.mjs'
import { setupPort, morph, disembark, embark, run, pitch, rise } from '../ferry3d/stage.mjs'
import { smooth } from '../cpp_avatar/glide.mjs'
const { min, max, sin, PI } = Math, load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene)
export const num = (q) => parseInt(q), DECK = 9.72, ROOM = [-19, .15, -26, .61]
// 場所：port 港／diner 食堂／hold 車両甲板／shut ランプが閉まる外の画／deck 客の甲板／sail 海の上の船／isle 島
export const placeOf = (n, name) => name === 'rampShut' ? 'shut' : name === 'ship' ? 'sail' : n === 5 ? 'diner' : n < 12 ? 'port' : n < 14 ? 'hold' : n < 23 ? 'deck' : 'isle'
async function vanV2() {
  const root = await load('../cars_v2/out/van_v2.glb'); await applyCarLook(root, { color: 0x080a11, glass: { Glass: .26, Windshield: .20 } }); const rig = controls(root), { wheels } = rig.car.userData
  contact(root, 0, 0, 3.28, 6.47, .007, .83); for (const [x, , z] of Object.values(wheels.centers)) contact(root, x, z, .7, 1.07, .008, .92); const L = lamps(root, 'van')
  return { root, rig, lights: (s) => L.set({ brake: false, signal: 'off', ...s }), roll: (d) => rig.travel(d) }
}
export async function createSet({ actors = true, sun } = {}) {
  const A = '../ferry3d/out/', [port, ship, island, props, v, kei, far] = await Promise.all([load(A + 'port.glb'), load(A + 'ship.glb'), load(A + 'island.glb'), load(A + 'props.glb'), vanV2(), load('../cars_v2/out/kei_mint_v2.glb'), load('../yard3d/out/truck_far.glb')])
  const root = new T.Group(), van = v.root, sea = createSea(), P = (n) => { const o = props.getObjectByName(n); o.position.set(0, 0, 0); return o }; root.add(port, ship, island, sea, van)
  await applyCarLook(kei, { color: 0xe9e4d8 }); contact(kei, 0, 0, 2.6, 4.48, .004, .85); const kei2 = kei.clone(); root.add(kei2)
  const tint = (o, hex) => { const g = o.clone(), seen = new Map(); g.traverse((m) => { if (m.material?.name !== 'Body') return; if (!seen.has(m.material)) { const q = m.material.clone(); q.color.setHex(hex); seen.set(m.material, q) } m.material = seen.get(m.material) }); return g }, blue = tint(kei2, 0x6f9fbe), kei3 = tint(kei2, 0xc65a4a); root.remove(kei2); root.add(kei, blue, kei3)
  await applyCarLook(far, { color: 0x168592 }); contact(far, 0, 0, 4.3, 16, .007, .85); const trucks = Array.from({ length: 12 }, (_, i) => { const t = tint(far, [0x168592, 0xf1efe6, 0x1b426b, 0xe19a32, 0x932f38, 0x77a8af][i % 6]); root.add(t); return t })
  const Ramp = ship.getObjectByName('Ramp'), Diner = port.getObjectByName('Diner'), Goat = P('Goat'), Gull = P('Gull'), Gull2 = Gull.clone(), Chock = P('Chock'); root.add(Goat, Gull, Gull2, Chock); Goat.position.set(-2.33, .076, -52.21); Goat.rotation.y = -1.69
  const inRoom = ([x, y, z]) => Diner.localToWorld(new T.Vector3(x, y, z))
  const cast = actors ? await (await import('./cast.mjs')).createActors(root, { v, van, kei, blue, port, ship, Wand: P('Wand'), Toothpick: P('Toothpick'), Slip: P('Slip'), Kaisendon: port.getObjectByName('Kaisendon'), Chopsticks: port.getObjectByName('Chopsticks'), inRoom, sun }) : null
  const put = (o, x, z, yaw = 0, y = 0) => { o.visible = true; o.position.set(x, y + .004, z); o.rotation.set(0, yaw, 0) }, ease = (u) => 1 - (1 - min(1, max(0, u))) ** 2
  function pose(s) {
    const n = num(s.id), k = s.ct ?? 0, t = s.t, nm = s.name, L = placeOf(n, nm), inside = L === 'hold', away = L === 'deck' || L === 'sail', isle = L === 'isle', dock = L === 'port' || L === 'diner' || L === 'shut'
    // ---- 岸との距離：16 からだんだん離れる
    const off = L === 'shut' ? .2 + 2.6 * max(0, s.sec) : n < 16 ? 14 : n === 16 ? 30 + 3 * k : n === 17 ? 52 : n === 18 ? 62 + 5 * k : 400
    port.visible = dock || L === 'deck' && off < 300; ship.visible = !isle || nm === 'arrive'; island.visible = isle; sea.visible = !inside
    port.position.set(0, away ? -rise : 0, away ? -off : 0); ship.position.set(0, away || inside ? 0 : rise, away || inside ? 0 : run + (L === 'shut' ? .9 * max(0, s.sec - .75) ** 2 : 0)); ship.rotation.y = 0; if (nm === 'arrive') { ship.position.set(0, rise, -90 - run); ship.rotation.y = PI }
    const sh = L === 'shut' ? smooth(s.sec, 0, .85) : 0; Ramp.rotation.x = away ? PI / 2 : pitch + (PI / 2 - pitch) * sh
    setupPort(port, { capacity: n >= 14 && n < 23 ? 'full' : n === 10 || n === 11 ? 'one' : 'none', moored: !(away || L === 'shut') }); for (const q of ['Terminal', 'TerminalEnd']) port.getObjectByName(q).visible = L !== 'diner'
    Diner.visible = L === 'diner'; if (Diner.visible) { Diner.position.set(...ROOM.slice(0, 3)); Diner.rotation.y = ROOM[3] }
    sea.position.y = away ? -.42 : 0; sea.sunset(isle); sea.uniforms.shore.value.set(0, L === 'deck' ? -off : L === 'sail' ? -900 : 0, isle ? 62 : 0); sea.uniforms.sun.value.fromArray(isle ? [-.49, .112, .88] : [-.81, 1.2, -.68]).normalize(); sea.update(t, 0, 0, away ? min(125, off) : 0)
    // ---- 金森の車
    let roll = 0, brake = false; van.visible = !(away || L === 'shut'); van.rotation.set(0, 0, 0)
    if (n === 1) { const q = ease(k / 1.75), z = -28.4 + 6.877 * q; van.position.set(3.2, .006, z); roll = z; brake = k > .6 } else if (n < 9) van.position.set(3.2, .006, -21.523)
    else if (n === 9) { const q = k < .35 ? 0 : (k - .35) ** 2 * 1.7; embark(van, -22.988 + min(9, q)); roll = q } else if (n === 10) { embark(van, -7.55); brake = true } else if (n === 11) { const q = nm === 'rampUp' ? -3.4 + 5.2 * s.sec : -7.55; embark(van, q); roll = q }
    else if (n === 12 || n === 13) { const q = nm === 'deckIn' ? 1 - ease(k / 1.35) : 0; van.position.set(0, .006, 10 - 6.2 * q); roll = -6.2 * q; brake = nm === 'deckIn' }
    else if (isle) { if (n === 23 && nm !== 'parked') { const q = -97.2 + 8.5 * k; disembark(van, q); roll = q } else van.position.set(1.794, .006, -51.023) }
    v.roll(roll); v.lights({ brake, phase: t })
    // ---- ほかの車：列がうまる（5〜8）、1番の列が進む（8〜9）、船の中、岸に残る
    for (const o of [kei, blue, kei3, ...trucks]) o.visible = false
    if (L === 'port' && n < 5) { put(blue, 3.2, -15.5); put(trucks[0], -6.4, -46); put(trucks[1], -3.2, -52) }
    if (L === 'diner') { const g = s.since(5), come = (o, x, z, a) => { const q = ease((g - a) / 1.1); if (g > a) put(o, x, z - 15 * (1 - q)) }; put(blue, 3.2, -15.5); put(trucks[0], -6.4, -18.4); come(trucks[1], 0, -18.4, .5); come(trucks[2], 6.4, -18.4, 1.3); come(trucks[3], -3.2, -18.4, 1.9); come(kei, 3.2, -26.78, 2.2) }
    if (L === 'port' && n >= 6) { const g = n >= 9 ? 99 : n === 8 ? k : -1, fz = g < 0 ? -15.5 : 0; if (n <= 8) { if (g > 0) { embark(blue, -16.965 + min(20, 2.6 * g * g)); blue.visible = true; blue.position.y -= .009 } else put(blue, 3.2, -15.5) } else if (n === 9) { embark(blue, -11 + 7 * k); blue.visible = true }
      if (n !== 11 || nm === 'kWin') { put(trucks[1], 0, -18.4); put(trucks[2], 6.4, -18.4); put(trucks[3], -3.2, -18.4) } else { put(trucks[1], -3.2, -31.4); put(trucks[2], 6.4, -18.4) } if (n >= 10) trucks[1].position.z = trucks[3].position.z = -26; put(trucks[0], -6.4, -18.4); put(trucks[4], 0, -31.4); put(trucks[5], 6.4, -31.4); put(trucks[6], -3.2, -44.4); put(trucks[7], -6.4, -31.4); if (n >= 10) trucks[4].position.z = -39; put(kei, 3.2, n >= 9 ? -24.5 : -26.78); put(kei3, 3.2, -31.48) }
    if (inside || L === 'shut') { const y = L === 'shut' ? 1 : 0, zz = y ? ship.position.z : 0, Y = y ? rise : 0; if (!y || sh < .9) for (const [i, [x, z]] of [[3.4, 21], [-3.4, 21], [3.4, 34], [-3.4, 34], [0, 25]].entries()) put(trucks[i], x, z + zz, 0, Y); put(blue, 0, 16 + zz, 0, Y) }
    if (L === 'shut' || L === 'deck' && port.visible) { const z = port.position.z, y = port.position.y; put(kei, 1, z - 7, 0, y); put(trucks[6], 6.4, z - 31.4, 0, y); put(trucks[7], -6.4, z - 31.4, 0, y); put(trucks[8], 0, z - 31.4, 0, y) }
    Chock.visible = inside && n === 13; Chock.position.set(-.809, .007, 11.654)
    // ---- ヤギとカモメ
    Goat.visible = isle; morph(Goat, 'graze', n === 25 || nm === 'goat' ? 1 - smooth(k, .15, .45) * (n === 25 ? 1 : .0) : .5 + .5 * sin(t * 1.1)); Goat.rotation.y = nm === 'goat' ? 2.2 : n === 25 ? -2.5 : -1.69
    for (const [i, g] of [Gull, Gull2].entries()) { g.visible = L === 'deck'; const a = t * .8 + i * 2.4; g.position.set(-3.2 + 1.3 * sin(a) + 5.2 * i, 12.9 + .35 * sin(a * 1.7) + .8 * i, -7 + 1.2 * Math.cos(a) - 3 * i); g.rotation.set(0, 1.2 + .5 * sin(a), .15 * sin(a)); morph(g, 'flap', sin(t * 8 + i * 2)) }
    root.updateMatrixWorld(true); cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, port, ship, island, van, kei, blue, trucks, sea, cast, pose, inRoom }
}
