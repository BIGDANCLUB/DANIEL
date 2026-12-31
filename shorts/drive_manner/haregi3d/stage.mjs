// DM-024「着物で 無理に運転する女」の舞台：住宅街（x=900。1〜9）と、神社の駐車場（shrine3d。10〜24）。足もとの大写しは x=600。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { createSet as shrine } from '../shrine3d/stage.mjs'
import { createProps, installFence, installDent, press } from '../kimono3d/props.mjs'
import { wagonRig } from '../wagon3d/rig.mjs'
import { loadChild } from '../pickup3d/child.mjs'
import { finish, contact } from '../highway3d/studio.mjs'
import { smooth, mix } from '../cpp_avatar/glide.mjs'
const load = async (p) => finish((await new GLTFLoader().loadAsync(new URL(p, import.meta.url).href)).scene), { sin, cos, PI, max, min, abs } = Math
export const SX = 900, HOME = [SX - 1.35, 22], SLOT = .91, HITX = -19.13
export const HIT = 1.55                                  // 14のセリフが始まってから、柵にぶつかるまでの秒
export async function createSet({ actors = true } = {}) {
  const [st, props, street, car, child] = await Promise.all([shrine(), createProps(), load('../standoff3d/out/street.glb'), load('../pickup3d/out/wagon_empty.glb'), loadChild()])
  const root = new T.Group(), wagon = new T.Group(), town = new T.Group(); root.add(st.root, wagon, town, props.root); town.add(street); town.position.x = SX
  car.traverse((o) => { if (o.isMesh && ['Privacy', 'Glass', 'Windshield'].includes(o.material.name)) { o.material = o.material.clone(); o.material.opacity = o.material.name === 'Privacy' ? .32 : .14 } })
  const rig = wagonRig(car); wagon.add(car); contact(wagon, 0, 0, 1.63 * 1.64, 1.33 * 3.8, .008, .8); rig.door(0); rig.passengerDoor(0); rig.window(0)
  const fence = installFence(st, props), dent = installDent(rig.car, props), P = props.get
  // 正月かざり：門の前
  const deco = new T.Group(); town.add(deco); for (const [x, z, r] of [[-2.72, 17.6, PI / 2], [2.72, 20.2, -PI / 2], [2.72, 13.4, -PI / 2], [-2.72, 10.4, PI / 2]]) { const k = P('Kadomatsu').clone(); k.visible = true; k.position.set(x, 0, z); k.rotation.y = r; deco.add(k) }
  // 子ども：後ろの席のチャイルドシート。いつも後ろすがた
  const seat = car.getObjectByName('ChildSeat'), box = new T.Box3(); car.updateMatrixWorld(true); seat.traverse((o) => { if (o.isMesh) box.expandByObject(o) }); const mid = box.getCenter(new T.Vector3()); child.root.position.set(mid.x, box.min.y + .28, mid.z + .15); rig.car.add(child.root); console.log('子ども', child.root.position.toArray().map((q) => +q.toFixed(2)).join())
  const cast = actors ? await (await import('./cast.mjs')).createActors({ root, wagon, rig, props, child, st }) : null, smoke = [...P('Smoke').children]; const s0 = smoke.map((o) => o.position.clone())
  function pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, inTown = n <= 9, foot = s.name === 'pedal' || s.name === 'slip'
    st.root.visible = !inTown && !foot; town.visible = inTown && !foot; st.pose({ mode: 'Open', props: [] })
    let x = 0, z = 0, yaw = PI, d = 0, brake = false, steer = 0, bump = 0
    if (n <= 5) [x, z] = HOME
    else if (n === 6) { d = 6.4 * k; x = SX - 1.45; z = 16.4 - d }
    else if (n <= 9) { d = 3.6 * max(0, s.since(7) + .3); x = HOME[0] + .05 * sin(t * 2.1); z = 62 - d; steer = .16 * sin(t * 3.1); yaw = PI + .03 * sin(t * 2.1 + .6) }
    else if (n <= 11) { d = 4.2 * k; x = -4.5; z = 18.5 - d; x = 0 }
    else if (n <= 13) { d = 1.1 * max(0, s.since(12)); x = -4.6 - d; z = SLOT; yaw = -PI / 2; steer = .05 * sin(t * 4) }
    else { const T0 = -11.2, h = s.since(14), q = min(1, max(0, h + .06) / (HIT + .06)), back = .10 * smooth(h, HIT, HIT + .22); d = (T0 - HITX) * q ** 1.75; x = T0 - d + back; z = SLOT; yaw = -PI / 2; bump = h > HIT ? .035 * Math.exp(-(h - HIT) * 5) * sin((h - HIT) * 26) : -.010 * q; brake = h > HIT }
    wagon.visible = !foot && n !== 10; wagon.position.set(x, .001, z); wagon.rotation.set(0, yaw, 0); car.rotation.x = bump; rig.travel?.(d); rig.steer?.(steer); rig.lights({ seconds: t, brake, hazards: n >= 16 })
    const hit = n > 14 || (n === 14 && k >= HIT); fence.hit(hit); dent.hit(hit); if (inTown || foot) { P('FenceOK').visible = P('FenceBroken').visible = false }
    { const e = s.since(14) - HIT, a = hit && n < 19; P('Smoke').visible = a; if (a) smoke.forEach((o, i) => { const q = ((e * .45 + i * .33) % 1); o.position.copy(s0[i]); o.position.y += .55 * q; o.scale.setScalar(.6 + .9 * q); if (o.material) { o.material.opacity = .5 * sin(PI * q) * (1 - smooth(e, 4, 6)); o.material.transparent = true } }) }
    const open = n >= 16 && n <= 18; rig.window(open ? 1 : 0)
    child.root.visible = !foot && !['kFront', 'kSit', 'sleeve', 'side', 'kFull', 'both', 'kHips', 'lotIn'].includes(s.name); child.pose(t, n >= 14 ? { sob: 1, kick: n >= 16 ? 1 : .3, grip: 1, startle: n === 14 && k >= HIT ? 1 : 0 } : { sob: .12 })
    P('Pedals').visible = P('Foot').visible = foot
    if (foot) { if (n === 9) { press(props, 'Brake', .35); const q = smooth(k, .35, .62) - .55 * smooth(k, .85, 1.1), f = P('Foot'); f.position.x += .085 * q; f.position.y -= .020 * q; f.rotation.z = -.42 * q; f.rotation.x += .16 * q; P('Brake').rotation.x *= 1 - q }
      else if (n === 12) { const q = .5 - .5 * cos(k * 5.2), b = {}; press(props, 'Brake', 0); b.p = P('Foot').position.clone(); b.r = P('Foot').rotation.x; press(props, 'Accelerator', 0); const f = P('Foot'); f.position.lerp(b.p, .62 * q); f.position.y += .030 * sin(PI * q) + .012; f.rotation.x -= .10; f.rotation.y = .10 * sin(k * 9) }
      else press(props, 'Accelerator', smooth(k, .30, .46)) }
    cast?.pose(s); root.updateMatrixWorld(true); return s
  }
  return { root, st, wagon, rig, car, props, child, cast, pose }
}
