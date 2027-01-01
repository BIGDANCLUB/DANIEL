// DM-022 の演技。金森（運転席／立ち）、水無瀬（運転席／店のカウンター）、後ろの男女、対向車の男、警察官、店員。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { driverPlayer } from '../cpp_avatar/mobs/driver.mjs'
import { minase } from '../cpp_avatar/minase8.mjs'
import { kanamori } from '../oneway3d/cast.mjs'
import { applyLook } from '../cpp_avatar/kanamori_v3/look.mjs'
import { applyCastLook } from '../cpp_avatar/cast_v2/look.mjs'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { person } from '../lot3d/cast.mjs'
import { plan, legs } from '../omairi3d/gait.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { smooth, nudge, glide, mix } from '../cpp_avatar/glide.mjs'
import { KS, CS, SEAT, CLERK } from './stage.mjs'
export const FILES = { kana: 'kanamori_v3/out/kanamori_v3.vrm', man: 'cast_v2/out/mob1_v2.vrm', lady: 'cast_v2/out/mob2_v2.vrm', rider: 'cast_v2/out/mob3_v2.vrm', cop: '../cast_v2/out/police_v3.vrm', clerk: 'cast_v2/out/staff_v3.vrm' }
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11), A = '../cpp_avatar/', HK = [-.44, .72, .02]
const KLOOK = { skinSource: [0xfed1b2, 0xe59361], colors: { skinBase: 0xfed1b2, skinShadow: 0xe59361, cheek: 0xff8859 }, cheeks: [.047, 1.609, .017, .010], blush: .235 }
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { v, mina, man, lady, rider, Ticket, compact, sun, part }) {
  globalThis.KANAMORI = FILES.kana; const W0 = compact.getObjectByName('World'), stool = new T.Group(), SW = new T.Group(); SW.name = 'World'; SW.userData = W0.userData; stool.add(SW); const hip = W0.userData.driver_hip; stool.position.set(SEAT[0] - hip[0], SEAT[1] + .085 - hip[1], SEAT[2] - .03 - hip[2]); root.add(stool); stool.updateMatrixWorld(true)
  const [K, kg, poses, Mi, Me, m1, m2, m3, cop, C] = await Promise.all([kanamori(v.rig.car), load(A + FILES.kana), fetch(new URL(A + 'kanamori/out/poses.json', import.meta.url)).then((r) => r.json()), minase(mina), minase(stool), load(A + FILES.man), load(A + FILES.lady), load(A + FILES.rider), officer(null, FILES.cop), person(A + FILES.clerk)])
  prep(cop.root); root.add(C.r); Me.group.children[1].visible = false; Me.light.uBlush.value = 3.1
  const seat = (g, c) => { const k = c.getObjectByName('World'), d = driverPlayer(g, k.userData); prep(d.group); k.add(d.group); return d }, D1 = seat(m1, man), D2 = seat(m2, lady), D3 = seat(m3, rider)
  applyCastLook('mob1', m1.scene ?? m1, { sun }); applyCastLook('mob2', m2.scene ?? m2, { sun }); applyCastLook('mob3', m3.scene ?? m3, { sun }); applyCastLook('police', cop.root, { sun }); applyCastLook('staff', C.r, { sun })
  // ---- 運転席の金森
  const kb = (n) => K.actor.getObjectByName(n), base = [], mk = mouths(K.actor), GK = glide(K.actor), Fm = K.group.parent; prep(K.actor); K.actor.traverse((o) => { if (o.isBone) base.push([o, o.quaternion.clone()]) }); applyLook(K.actor, { sun, ...KLOOK })
  function kact(s, n, k) {
    const { t } = s, w = s.mouth.kanamori ?? REST, a = w.amp; for (const [o, q] of base) o.quaternion.copy(q); const ex = {}
    let mood = 'angry', hx = .03 + .035 * a * sin(t * 6.5) + .07 * nudge(k) * (a ? 1 : .3), hy = .03 * sin(t * 1.9), hz = .025 * sin(t * 2.6), lean = 0, tilt = 0, turn = 0, hands = () => {}
    const hand = (sd, d, pole, dir, th, bend, pt) => reach(K.actor, Fm, sd, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }, wheel = { left: [.155, .455, .55], right: [-.155, .455, .55] }
    const go = (sd, d, dir, th, q, bend = .3, pt) => { const m = sd === 'left' ? 1 : -1; hand(sd, mix(wheel[sd], d, q), [m, -1, -.2], mix([-.1 * m, .5, .85], dir, q), mix([-.6 * m, .5, -.3], th, q), 1.1 + (bend - 1.1) * q, pt) }
    if (n === 1) { mood = k < 1.0 ? 'crazy' : 'smug'; const q = smooth(k, .12, .5); hy -= .48 * q; lean = .09 * smooth(k, 0, .4); hz -= .05 * q; hands = () => go('right', [-.36, .58 + .02 * sin(k * 8), .30], [-.85, .35, .4], [.1, 1, .1], q, .2, true) }
    if (n === 3) { mood = 'smug'; const q = smooth(k, .15, .65); hy += .30 * q - .15 * smooth(k, 1.3, 1.7); hx -= .12 * q; hz += .10 * q; hands = () => go('left', [.24, .50 + .03 * sin(k * 9) * q, .30], [.35, .85, .3], [.2, .2, -1], q, .12) }
    if (n === 4) { mood = 'angry'; hy -= .36 * smooth(k, 0, .4) + .10 * sin(k * 3.1); lean = .08; hands = () => both((sd, m) => hand(sd, [wheel[sd][0], wheel[sd][1] + .030 * abs(sin(k * 6)), wheel[sd][2]], [m, -1, -.2], [-.1 * m, .5, .85], [-.6 * m, .5, -.3], 1.1)) }
    if (n === 6) { mood = 'scream'; const q = smooth(k, .02, .42); hy -= .98 * q; turn = -.34 * q; tilt = .15 * q; lean = .05 * q; hands = () => go('right', [-.50, .58 + .02 * sin(k * 9), .02], [-.55, .75, -.35], [.3, .5, .8], q, .25) }
    if (n === 7 || n === 8) { mood = 'angry'; hy -= .3 }
    if (n === 9) { mood = 'scream'; hy -= .24; lean = .10 * smooth(k, 0, .4); hands = () => both((sd, m) => go(sd, [.25 * m + .05 * sin(k * 8 + (m > 0 ? 0 : 1)), .56, .36], [.14 * m, .95, .28], [m * .3, .1, -1], smooth(k, .02, .38), .10)) }
    if (n === 10 || n === 11) { mood = 'stunned'; hy -= .4 }
    if (n === 12) { mood = 'scream'; const q = smooth(k, .05, .5); hx -= .22 * q; lean = -.05 * q; ex.sad = .4; hands = () => both((sd, m) => go(sd, [.155 * m, .735, .02], [-.35 * m, .9, -.1], [m * .25, -.2, -1], q, .45)) }
    if (n === 13) { mood = 'angry'; hy -= .2 }
    if (n === 14) { mood = 'angry'; const q = smooth(k, .1, .5); hx += .03; hz += .08 * sin(k * 5) * q; hy += .16 * sin(k * 5.4) * q; hands = () => go('left', [.16, .50, .34], [-.35, .55, .75], [0, .8, -.6], q, 1.1) }
    if (n === 15) { mood = 'angry'; hy -= .35 + .10 * sin(t * 3) }
    if (n === 16) { mood = 'crazy'; hy -= .40 * (1 - smooth(k, 1.0, 1.5)); lean = .13 * smooth(k, .05, .4); hx -= .04 }
    if (n >= 17) { mood = 'stunned'; hy -= .55 * smooth(k, .2, .7); ex.blink = blinks(t, 2.2) }
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .5; kb('spine').rotation.z += tilt * .6; kb('chest').rotation.z += tilt * .5; kb('spine').rotation.y += turn * .5; kb('chest').rotation.y += turn * .5; kb('head').rotation.x += hx; kb('head').rotation.y += .62 * hy; kb('head').rotation.z += hz - tilt * .5; kb('neck').rotation.y += .38 * hy; K.actor.updateMatrixWorld(true)
    hands(); kFace(K.vrm.expressionManager, mk, mood, w, t, ex); K.actor.updateMatrixWorld(true)
  }
  const JOIN = { 3: 1, 4: 3, 6: 4, 9: 8, 12: 11, 14: 13, 16: 15, 17: 16 }
  function kana(s, n, k) { const J = .45; if (k < J && JOIN[n]) { kact(s, JOIN[n], s.since(JOIN[n])); GK.save(); kact(s, n, k); GK.blend(smooth(k, 0, J)); K.actor.updateMatrixWorld(true) } else kact(s, n, k) }
  // ---- 立っている金森：駐車場 → 店の入口
  const S = kg.scene, sb = (n) => S.getObjectByName(n), ms = mouths(S), sem = kg.userData.vrm.expressionManager, GS = glide(S), hip0 = sb('hips').position.clone(), rest0 = []; prep(S); root.add(S); S.traverse((o) => { if (o.isBone) rest0.push([o, o.quaternion.clone()]) }); applyLook(S, { sun, ...KLOOK }); S.add(Ticket); Ticket.scale.setScalar(1.25)
  const still = () => { for (const [o, q] of rest0) o.quaternion.copy(q); for (const [k, r] of Object.entries(poses.poses.stand.bones)) sb(k)?.quaternion.fromArray(r.rotation); sb('hips').position.copy(hip0) }; still(); S.updateMatrixWorld(true); const walk = legs(S, sb), DOOR = [4.25, 14.05], DX = DOOR[0] - KS[0], DZ = DOOR[1] - KS[1], DL = Math.hypot(DX, DZ), DY = Math.atan2(DX, DZ)
  function sact(s, n, k) {
    const { t } = s, w = s.mouth.kanamori ?? REST, a = w.amp; still(); Ticket.visible = false; let [x, z] = KS, yaw = PI, mood = 'angry', hx = .02 + .035 * a * sin(t * 7) + .06 * nudge(k), hy = .035 * sin(t * 1.9), hz = .025 * sin(t * 2.4), lean = 0, sit = 0, P = null, hands = () => {}; const ex = {}
    const hand = (sd, p, pole, dir, th, bend = .3, pt) => reach(S, S, sd, p, pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }, rest = (sd) => { const m = sd === 'left' ? 1 : -1; hand(sd, [.27 * m, .97, .10], [m, -.6, -.5], [.02 * m, -.95, .25], [0, .3, 1], .5) }, hip = (sd) => { const m = sd === 'left' ? 1 : -1; hand(sd, [.29 * m, 1.04, .08], [m, -.2, -.6], [-.8 * m, -.5, .2], [0, .6, 1], .5) }
    if (n <= 18) { mood = 'awkward'; hands = () => both(rest) }
    if (n === 20) { mood = 'angry'; lean = .09 * smooth(k, 0, .4); hz += .05 * sin(k * 5); hands = () => { const q = smooth(k, .05, .5); both((sd, m) => hand(sd, mix([.27 * m, .97, .10], [.30 * m, 1.20 + .03 * sin(k * 8), .34], q), [m, -1, -.2], mix([.02 * m, -.95, .25], [.50 * m, .40, .70], q), mix([0, .3, 1], [m * .3, 1, -.3], q), .15)) } }
    if (n === 21) { mood = 'stunned'; const q = smooth(k, .25, .9); hy += 1.0 * q; yaw = PI + .55 * q; ex.blink = 0; hands = () => both(rest) }
    if (n === 22) { mood = 'scream'; ex.blink = 0; hx += .10 - .16 * smooth(k, .9, 1.2); Ticket.visible = true; const sh = .008 * sin(t * 15); hands = () => { both((sd, m) => hand(sd, [.115 * m + sh, 1.20, .40], [m, -1, -.2], [-.12 * m, .75, .6], [-.7 * m, .6, .1], .7)) }; Ticket.position.set(sh, 1.30, .435); Ticket.rotation.set(-.35, PI, 0) }
    if (n === 23 || n === 24) { const g = s.since(23); P = plan(g, -.1, DL, 1.35, .58); yaw = DY * smooth(g, -.4, .1) + PI * (1 - smooth(g, -.4, .1)); x += DX / DL * P.d; z += DZ / DL * P.d; mood = n === 23 ? 'tired' : 'stunned'; ex.sad = .5; if (n === 23 && a > .1) mood = 'crazy'; lean = .22 - .10 * smooth(k, .2, .8); hz += .07 * sin(g * 5); if (n === 24) { yaw = DY + (0 - DY) * smooth(k, 0, .4) } hands = () => { const q = smooth(k, .45, 1.15); rest('left'); if (n === 23) hand('right', mix([-.27, .97, .10], [-.24, 1.24, .46], q), [-1, -1, -.2], mix([-.02, -.95, .25], [.1, .35, .95], q), mix([0, .3, 1], [.5, .8, 0], q), .25); else rest('right') } }
    if (n === 25) { [x, z] = DOOR; yaw = PI * .98; sit = smooth(k, .35, .95); const q = smooth(k, .0, .45); mood = 'scream'; ex.sad = .6; lean = .10 * sit - .16 * q; hx -= .30 * q; hands = () => 0 }
    sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz; if (P) walk.step(P, { arms: n === 23 ? .4 : 0 })
    if (sit) for (const [sd, m] of [['left', 1], ['right', -1]]) { sb(sd + 'UpperLeg').rotation.set(-.30 * sit, 0, .12 * m * sit); sb(sd + 'LowerLeg').rotation.set(1.88 * sit, 0, 0); sb(sd + 'Foot').rotation.set(.85 * sit, 0, 0) }
    S.position.set(x, .004, z); S.rotation.y = yaw; S.updateMatrixWorld(true); let g = 0
    if (sit) { const V = new T.Vector3(), low = (b) => min(...['left', 'right'].map((q) => sb(q + b).getWorldPosition(V).y)); g = max(-.52, min(0, -(min(low('LowerLeg') - .075, low('Foot') - .085)))); sb('hips').position.y += g; S.updateMatrixWorld(true) }
    if (n === 25) { const q = smooth(k, .0, .70); hands = () => both((sd, m) => hand(sd, mix([.27 * m, 1.02 + g, .18], [.140 * m, 1.72 + g + .008 * sin(t * 7), .07], q), [m, -.2, -.3], mix([.02 * m, -.95, .25], [-.35 * m, .9, .1], q), mix([0, .3, 1], [m * .2, -.2, -1], q), .40)) }
    hands(); kFace(sem, ms, mood, w, t, ex); S.updateMatrixWorld(true)
  }
  const SJ = { 20: 18, 21: 20, 22: 21, 23: 22, 24: 23, 25: 24 }
  function stand(s, n, k) { S.visible = n === 18 || n >= 20; if (!S.visible) return; const J = .42; if (k < J && SJ[n]) { sact(s, SJ[n], s.since(SJ[n])); GS.save(); const r = S.rotation.y, p = S.position.clone(); sact(s, n, k); const q = smooth(k, 0, J); GS.blend(q); S.rotation.y = r + (S.rotation.y - r) * q; S.updateMatrixWorld(true) } else sact(s, n, k) }
  // ---- 警察官
  root.add(cop.root); const cb = (n) => cop.gltf.userData.vrm.humanoid.getRawBoneNode(n), cm = mouths(cop.root)
  function police(s, n, k) {
    const t = s.t, w = s.mouth.police ?? REST, r = cop.root; r.visible = n === 17 || n === 18 || n >= 20 && n <= 23; if (!r.visible) return; const first = n === 17; r.position.set(first ? 2.0 : CS[0], .004, first ? 8.6 : CS[1]); r.rotation.y = first ? .95 : .04
    cop.player.seek('Stand', .5 + .2 * sin(t), { blink: blinks(t, 3.4, 1), firm: .45, troubled: n >= 21 ? .35 : .1 }); cb('head').rotation.x += .02 + .05 * nudge(k) * (w.amp ? 1 : .2) + .025 * w.amp * sin(t * 7); cb('head').rotation.y += .03 * sin(t * 2); r.updateMatrixWorld(true)
    const H = (sd, ...x) => reach(r, r, sd, ...x); if (first) { const q = smooth(k, .0, .4); H('right', mix([-.27, .95, .10], [-.22, 1.46 + .012 * sin(t * 5), .44], q), [-1, -1, -.1], mix([-.02, -.95, .2], [.05, 1, -.10], q), mix([0, .3, 1], [1, 0, .1], q), .08) }
    if (n === 18) { const q = smooth(k, .15, .6); H('right', mix([-.27, .95, .10], [-.56, 1.40, .14], q), [-1, -1, -.1], mix([-.02, -.95, .2], [-.90, .30, -.25], q), [0, 1, 0], .8, q > .4) }
    if (n === 21) { const q = smooth(k, .05, .5); H('right', mix([-.27, .95, .10], [-.30, 1.30, .46], q), [-1, -1, -.1], mix([-.02, -.95, .2], [-.1, .35, .95], q), mix([0, .3, 1], [.3, 1, 0], q), .12) }
    for (const o of cm) { const D = o.morphTargetDictionary, I = o.morphTargetInfluences; for (const q of VOW) if (D[q] != null) I[D[q]] = (w.w[q] ?? 0) * .62 }
  }
  function drive(d, w, s, e0, look, i) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const q of VOW) e[q] = (w.w[q] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  // ---- 水無瀬：運転席
  function mine(s, n, k) {
    const t = s.t, w = s.mouth.minase ?? REST, blink = blinks(t, 2.9, .7); let look = [.01, .05 * sin(t * 1.2), .03 * sin(t * .9)], face = { blink }, right, left
    if (n === 2) { look = [-.02, -.26 * smooth(k, .1, .45), .06]; face = { surprised: .5, worried: .35, blink } } if (n === 7) { look = [-.03, .34 * smooth(k, .05, .45), .05]; face = { worried: .75, surprised: .2, blink } } if (n === 11) { look = [.02 + .05 * nudge(k), .22 * smooth(k, .5, .9), .07]; face = { happy: .65, blink }; if (k > .05 && k < 1.2) right = 'point' } if (n === 15) { look = [-.02, .18 * sin(k * 2.2), .07]; face = { happy: .85, blink } }
    Mi.pose({ t, k, voice: w, look, face, right, left })
  }
  // ---- 水無瀬：カウンター。ぽかぽかの顔に、おでこの小さな汗
  const Hd = Me.bone('head'), drops = []; { const geo = new T.SphereGeometry(1, 14, 12), mat = new T.MeshPhysicalMaterial({ color: 0xf4fbff, transparent: true, opacity: .72, roughness: .04, clearcoat: 1, emissive: 0xbfe4ff, emissiveIntensity: .35 }); mat.toneMapped = false; Me.pose({ t: 0, k: 9, right: 'cheek', left: 'cheek' }); stool.updateMatrixWorld(true); const face = []; Me.S.traverse((o) => { if (o.isSkinnedMesh && /face|skin|head/i.test(o.name + ' ' + (o.parent?.name ?? '') + ' ' + [o.material].flat()[0].name)) face.push(o) }); const c = Hd.getWorldPosition(new T.Vector3()), ray = new T.Raycaster(); for (const [x, y, r] of [[-.062, .022, .0042], [.061, .006, .0040], [-.018, .080, .0036], [.024, .074, .0030]]) { ray.set(new T.Vector3(c.x + x, c.y + y, c.z + .5), new T.Vector3(0, 0, -1)); const h = ray.intersectObjects(face, false)[0]; if (!h) { console.log('汗の位置なし', x, y); continue } const m = new T.Mesh(geo, mat); console.log('汗', x, y, h.object.name, h.point.toArray().map((q) => q.toFixed(3)).join()); m.scale.set(r * .85, r * 1.45, r * .6); m.position.copy(Hd.worldToLocal(h.point.add(new T.Vector3(0, 0, r * .3)))); Hd.add(m); drops.push(m) } }
  function eat(s, k) { const t = s.t, w = s.mouth.minase ?? REST; stool.visible = true; Me.pose({ t, k: 9, voice: w, look: [-.05 * smooth(k, .2, .8) + .03 * nudge(k), .05 * sin(t * 1.4), .10 * sin(t * 1.3 + 1)], face: { happy: .9, blink: max(blinks(t, 3.1), smooth(k, .55, .8) * (1 - smooth(k, 1.55, 1.75))) }, right: 'cheek', left: 'cheek' }) }
  // ---- 店員
  function clerk(s, n, k) { C.r.visible = n >= 24; if (!C.r.visible) return; const t = s.t, w = s.mouth.clerk ?? REST; C.place(CLERK[0], CLERK[2], PI - .10, CLERK[1] + .004); const bow = n === 24 ? smooth(k, 1.15, 1.5) * (1 - smooth(k, 1.9, 2.3)) : 0; C.head(.04 + .16 * bow + .03 * w.amp * sin(t * 6), .04 * sin(t * 1.4), .03, .05 + .22 * bow); const q = n === 24 ? smooth(k, .05, .35) * (1 - smooth(k, .85, 1.15)) : 0; C.hand('right', mix([-.06, 1.02, .24], [.50, 1.20, .20], 0), [-1, -1, -.3], [.75, .1, .35], [0, 1, .2], .5); C.hand('left', mix([.06, 1.02, .24], [.60, 1.22, -.18], q), [1, -1, -.3], mix([-.75, .1, .35], [.95, .1, -.2], q), [0, 1, .2], .5); C.face({ happy: n === 24 ? .45 : .1, troubled: n === 24 ? .1 : .5, blink: blinks(t, 3.4) }, w, .85) }
  const head = { K: kb('head'), S: sb('head'), M: Mi.bone('head'), E: Hd, C: C.b('head'), P: cb('head'), A: D1.bone('head'), L: D2.bone('head'), R: D3.bone('head') }, who = { S, P: cop.root, C: C.r }
  return { head, who, pose(s) { const n = parseInt(s.id), k = s.ct ?? 0, m = s.mouth; K.group.visible = n < 18; if (n < 18) kana(s, n, k); stand(s, n, k); police(s, n, k); clerk(s, n, k); stool.visible = n === 19; if (n === 19) eat(s, k); Mi.group.visible = n <= 15; if (n <= 15 && mina.visible) mine(s, n, k)
    if (man.visible) drive(D1, m.otoko ?? REST, s, { angry: .6, troubled: .35 }, n === 13 ? [0, .10 * sin(s.t * 3), .03] : [0, -.10, 0], 0); if (lady.visible) drive(D2, m.onna ?? REST, s, { angry: .5, troubled: .5 }, [0, n === 8 ? -.45 * smooth(k, .1, .5) + .2 * smooth(k, 1.2, 1.6) : .05, 0], .8); if (rider.visible) drive(D3, m.taiko ?? REST, s, { angry: .75 }, [-.03, .55 * smooth(k, 0, .25), .05], 1.3)
  }, hide(v) { for (const q of v.no ?? []) if (who[q]) who[q].visible = false }, light() {} }
}
