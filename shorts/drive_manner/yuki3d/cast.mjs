// DM-025 の演技。金森（運転席／立ち）、水無瀬（冬のコート。外／運転席）、後ろの男女、警察官。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { driverPlayer } from '../cpp_avatar/mobs/driver.mjs'
import { coatMinase, coatDriver } from '../cpp_avatar/coat_minase/look.mjs'
import { reachHand } from '../cpp_avatar/v7hands/performance.mjs'
import { applyShape } from '../cpp_avatar/v7hands/shapes.mjs'
import { kanamori } from '../oneway3d/cast.mjs'
import { applyLook } from '../cpp_avatar/kanamori_v3/look.mjs'
import { applyCastLook } from '../cpp_avatar/cast_v2/look.mjs'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { smooth, nudge, glide, mix } from '../cpp_avatar/glide.mjs'
import { KA, KH, KT, KTK, MA, COP } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11), A = '../cpp_avatar/', HK = [-.44, .72, .02]
const KLOOK = { skinSource: [0xfed1b2, 0xe59361], colors: { skinBase: 0xfed1b2, skinShadow: 0xe59361, cheek: 0xff8859 }, cheeks: [.047, 1.609, .017, .010], blush: .235 }
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { v, van, mina, man, lady, Ticket, Brush, head: HeadSnow, sun }) {
  globalThis.KANAMORI = 'kanamori_v3/out/kanamori_v3.vrm'
  const [K, kg, poses, Mi, Mo, m1, m2, cop] = await Promise.all([kanamori(v.rig.car), load(A + 'kanamori_v3/out/kanamori_v3.vrm'), fetch(new URL(A + 'kanamori/out/poses.json', import.meta.url)).then((r) => r.json()), coatDriver(mina), coatMinase(), load(A + 'cast_v2/out/mob1_v2.vrm'), load(A + 'cast_v2/out/mob2_v2.vrm'), officer(null, '../cast_v2/out/police_v3.vrm')])
  prep(cop.root); root.add(Mo.actor, cop.root); const seat = (g, c) => { const k = c.getObjectByName('World'), d = driverPlayer(g, k.userData); prep(d.group); k.add(d.group); return d }, D1 = seat(m1, man), D2 = seat(m2, lady); applyCastLook('mob1', m1.scene ?? m1, { sun }); applyCastLook('mob2', m2.scene ?? m2, { sun }); applyCastLook('police', cop.root, { sun })
  // ---- 運転席の金森
  const kb = (n) => K.actor.getObjectByName(n), base = [], mk = mouths(K.actor), GK = glide(K.actor), Fm = K.group.parent; prep(K.actor); K.actor.traverse((o) => { if (o.isBone) base.push([o, o.quaternion.clone()]) }); applyLook(K.actor, { sun, ...KLOOK })
  function kact(s, n, k) {
    const { t } = s, w = s.mouth.kanamori ?? REST, a = w.amp; for (const [o, q] of base) o.quaternion.copy(q); const ex = {}
    let mood = 'angry', hx = .03 + .035 * a * sin(t * 6.5) + .07 * nudge(k) * (a ? 1 : .3), hy = .03 * sin(t * 1.9), hz = .025 * sin(t * 2.6), lean = 0, tilt = 0, turn = 0, hands = () => {}
    const hand = (sd, d, pole, dir, th, bend, pt) => reach(K.actor, Fm, sd, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }, wheel = { left: [.155, .455, .55], right: [-.155, .455, .55] }
    const go = (sd, d, dir, th, q, bend = .3, pt) => { const m = sd === 'left' ? 1 : -1; hand(sd, mix(wheel[sd], d, q), [m, -1, -.2], mix([-.1 * m, .5, .85], dir, q), mix([-.6 * m, .5, -.3], th, q), 1.1 + (bend - 1.1) * q, pt) }
    if (n === 3) { mood = 'smug'; const q = smooth(k, .1, .5); lean = .11 * q; hx -= .03; hz += .05 * q; hands = () => go('left', [.25, .50 + .015 * sin(k * 8), .44], [-.05, .45, .9], [-.5, .8, 0], q, .2, true) }
    if (n === 5) { mood = 'crazy'; hz += .07 * sin(k * 4); hands = () => go('left', [.30, .60, .26], [.10, .95, .2], [-1, .25, 0], smooth(k, .1, .5), 1.2) }
    if (n === 8) { mood = 'smug'; const q = smooth(k, .05, .45); hy += .42 * q * (1 - smooth(k, .9, 1.3)); hx -= .12 * q; hands = () => go('left', [.34, .58 + .05 * sin(k * 7), .22], [.55, .7, .2], [-.3, .2, -1], smooth(k, .35, .8), .15) }
    if (n === 11) { mood = 'crazy'; const q = smooth(k, .0, .5); hx -= .12 * q; hz += .12 * sin(t * 2.6); hands = () => go('left', [.22, .36, .58], [.05, .1, 1], [-1, .2, 0], q, .2); if (!a) ex.blink = .8 }
    if (n === 12) { mood = 'smug'; hz += .08 }
    if (n === 13) { mood = 'angry'; lean = .07 * smooth(k, .2, .9) * (1 - smooth(k, .95, 1.4)); hands = () => both((sd, m) => hand(sd, [wheel[sd][0], wheel[sd][1] + .025 * abs(sin(k * 6)), wheel[sd][2]], [m, -1, -.2], [-.1 * m, .5, .85], [-.6 * m, .5, -.3], 1.1)) }
    if (n === 14) { mood = 'scream'; const q = smooth(k, .12, .5); lean = -.20 * q; hx -= .10 * q; ex.blink = 0; hands = () => both((sd, m) => go(sd, [.20 * m, .70, .34], [-.12 * m, .95, .25], [-m, .1, -.2], q, .12)) }
    if (n === 15) { mood = 'scream'; lean = .12 * smooth(k, 0, .4); hy += .35 * sin(k * 3.6); hands = () => both((sd, m) => go(sd, [.24 * m + .03 * sin(k * 5), .62, .56], [.05 * m, .9, .45], [-m * .6, .2, -.6], smooth(k, 0, .4), .12)) }
    if (n === 16) { mood = 'angry'; lean = .09; hands = () => go('left', [.20, .44 + .035 * sin(k * 13), .50], [-.1, .3, .9], [-.6, .7, 0], smooth(k, 0, .35), .8) }
    if (n === 17) { mood = 'scream'; ex.sad = .5; hx -= .14 * smooth(k, .05, .4); hands = () => both((sd, m) => go(sd, [.150 * m, .735, .02], [-.35 * m, .9, -.1], [m * .25, -.2, -1], smooth(k, .0, .45), .45)) }
    if (n === 19) { mood = 'scream'; const q = smooth(k, .0, .40); hy -= .98 * q; turn = -.34 * q; tilt = .15 * q; lean = .05 * q; hands = () => go('right', [-.50, .58 + .02 * sin(k * 9), .02], [-.55, .75, -.35], [.3, .5, .8], q, .25) }
    if (n >= 20 && n <= 22) { mood = n === 21 ? 'angry' : n === 22 ? 'awkward' : 'angry'; hy -= .92; turn = -.30; tilt = .10; if (n === 21) { const q = smooth(k, .05, .45); hands = () => go('right', [-.60, .52 + .025 * sin(k * 8), .10], [-.35, .55, .75], [0, .9, -.3], q, .2, true) } if (n === 22) { hy += .75 * smooth(k, .7, 1.15); ex.blink = blinks(t, 1.1) } }
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .5; kb('spine').rotation.z += tilt * .6; kb('chest').rotation.z += tilt * .5; kb('spine').rotation.y += turn * .5; kb('chest').rotation.y += turn * .5; kb('head').rotation.x += hx; kb('head').rotation.y += .62 * hy; kb('head').rotation.z += hz - tilt * .5; kb('neck').rotation.y += .38 * hy; K.actor.updateMatrixWorld(true)
    hands(); kFace(K.vrm.expressionManager, mk, mood, w, t, ex); K.actor.updateMatrixWorld(true)
  }
  const JOIN = { 11: 8, 14: 13, 15: 14, 16: 15, 17: 16, 20: 19, 21: 20, 22: 21 }
  function kana(s, n, k) { const J = .45; if (k < J && JOIN[n]) { kact(s, JOIN[n], s.since(JOIN[n])); GK.save(); kact(s, n, k); GK.blend(smooth(k, 0, J)); K.actor.updateMatrixWorld(true) } else kact(s, n, k) }
  // ---- 立っている金森
  const S = kg.scene, sb = (n) => S.getObjectByName(n), ms = mouths(S), sem = kg.userData.vrm.expressionManager, GS = glide(S), hip0 = sb('hips').position.clone(), rest0 = []; prep(S); root.add(S); S.traverse((o) => { if (o.isBone) rest0.push([o, o.quaternion.clone()]) }); applyLook(S, { sun, ...KLOOK }); S.add(Ticket); Ticket.scale.setScalar(1.25)
  const cap = HeadSnow.clone(); cap.visible = false; cap.position.set(0, 0, 0); cap.rotation.set(0, 0, 0); cap.scale.set(.92, .80, .96); cap.position.y = .046; sb('neck').add(cap); const kBrush = Brush.clone(); root.add(kBrush)
  const still = () => { for (const [o, q] of rest0) o.quaternion.copy(q); for (const [k, r] of Object.entries(poses.poses.stand.bones)) sb(k)?.quaternion.fromArray(r.rotation); sb('hips').position.copy(hip0) }; still(); S.updateMatrixWorld(true)
  const AT = (n) => n === 1 ? [KA, .55, 0] : n === 23 ? [KTK, 0, .22] : n < 26 ? [KH, 0, 0] : [KT, 1.78, 0]
  function sact(s, n, k, dr) {
    const { t } = s, w = s.mouth.kanamori ?? REST, a = w.amp; still(); Ticket.visible = false; kBrush.visible = false; let [[x, z], yaw, y] = AT(n), mood = 'angry', hx = .02 + .035 * a * sin(t * 7) + .06 * nudge(k), hy = .035 * sin(t * 1.9), hz = .025 * sin(t * 2.4), lean = 0, hands = () => {}; const ex = {}
    const hand = (sd, p, pole, dir, th, bend = .3, pt) => reach(S, S, sd, p, pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }, rest = (sd) => { const m = sd === 'left' ? 1 : -1; hand(sd, [.27 * m, .97, .10], [m, -.6, -.5], [.02 * m, -.95, .25], [0, .3, 1], .5) }, hip = (sd) => { const m = sd === 'left' ? 1 : -1; hand(sd, [.29 * m, 1.04, .08], [m, -.2, -.6], [-.8 * m, -.5, .2], [0, .6, 1], .5) }
    if (n === 1) { mood = 'smug'; const q = smooth(k, .05, .55); hx -= .10 * q; hy += .22 * sin(k * 2.2); hands = () => { hip('right'); hand('left', mix([.27, .97, .10], [.52, 1.56 + .025 * sin(k * 7), .10], q), [1, -1, -.1], mix([.02, -.95, .25], [.55, .8, -.25], q), mix([0, .3, 1], [-.3, .3, 1], q), .55, q > .5) } }
    if (n === 23) { mood = 'scream'; ex.blink = 0; hx += .10 - .16 * smooth(k, .9, 1.2); Ticket.visible = true; const sh = .008 * sin(t * 15); hands = () => both((sd, m) => hand(sd, [.115 * m + sh, 1.20, .40], [m, -1, -.2], [-.12 * m, .75, .6], [-.7 * m, .6, .1], .7)); Ticket.position.set(sh, 1.30, .435); Ticket.rotation.set(-.35, PI, 0) }
    if (n === 24) { mood = 'scream'; ex.sad = .6; const q = smooth(k, -.3, .05) * (1 - smooth(k, .12, .45)), r = smooth(k, .14, .5); lean = .16 * q - .07 * r; hx -= .12 * r; const sh = .006 * sin(t * 24) * r; hands = () => both((sd, m) => hand(sd, mix(mix([.20 * m, 1.10, .30], [.16 * m, 1.22, .55], q), [.085 * m + sh, 1.40, .27], r), [m, -1, -.2], mix([0, .1, 1], [-.20 * m, 1, .1], r), mix([-m, .4, 0], [-.5 * m, .1, -1], r), .25 + .4 * r)) }
    if (n === 25) { mood = 'tired'; ex.sad = .7; const q = sin(t * 4.4); lean = .12 + .04 * q; hands = () => both((sd, m) => hand(sd, [.13 * m + .07 * q, 1.24 - .06 * m, .50], [m, -1, -.2], [-.3 * m, .5, .8], [-.7 * m, .5, 0], 1.25)) }
    if (n === 26) { mood = 'crazy'; const q = smooth(k, .25, .85); hx -= .20 * q; lean = .14 * (1 - smooth(k, 0, .5)) - .06 * q; hz += .05 * sin(t * 6); hands = () => both((sd, m) => hand(sd, mix([.26 * m, 1.0, .18], [.36 * m, 1.88 + .03 * sin(t * 9), .06], q), [m, -.5, -.3], mix([.02 * m, -.95, .25], [.10 * m, 1, 0], q), mix([0, .3, 1], [-m, 0, .2], q), 1.25 * q + .4 * (1 - q))) }
    if (n === 27) { mood = k < .28 ? 'stunned' : 'scream'; ex.blink = k > .2 && k < .5 ? 1 : 0; const q = smooth(k, .18, .55); hx += .22 * smooth(k, .18, .32) * (1 - smooth(k, .5, .9)) - .12 * (1 - smooth(k, 0, .2)); lean = .09 * q; cap.visible = dr > .42; hands = () => both((sd, m) => hand(sd, mix([.36 * m, 1.88, .06], [.33 * m, 1.18, .30], q), [m, -.8, -.3], mix([.10 * m, 1, 0], [.45 * m, .35, .8], q), mix([-m, 0, .2], [-.4 * m, 1, 0], q), .25)) }
    if (n === 28) { mood = 'scream'; ex.sad = .6; cap.visible = true; const q = smooth(k, .1, .6); hx -= .30 * q; lean = .09 - .20 * q; hands = () => both((sd, m) => hand(sd, mix([.33 * m, 1.18, .30], [.46 * m, 1.42 + .02 * sin(t * 8), .26], q), [m, -1, -.2], mix([.45 * m, .35, .8], [.35 * m, .80, .35], q), mix([-.4 * m, 1, 0], [m * .5, .1, -1], q), .45)) }
    sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz
    S.position.set(x, y + .004, z); S.rotation.y = yaw; S.updateMatrixWorld(true); hands(); kFace(sem, ms, mood, w, t, ex); S.updateMatrixWorld(true)
    if (n === 25) { kBrush.visible = true; const R = sb('rightHand').getWorldPosition(new T.Vector3()), L = sb('leftHand').getWorldPosition(new T.Vector3()); kBrush.position.copy(R); kBrush.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), new T.Vector3(.15, .15, 1).normalize()); kBrush.position.addScaledVector(L.sub(R), .25) }
  }
  const SJ = { 27: 26, 28: 27 }
  function stand(s, n, k, dr) { cap.visible = false; kBrush.visible = false; S.visible = n === 1 || n === 2 || n >= 23; if (!S.visible) return; if (n === 2) { sact(s, 1, s.since(1), 0); return } const J = .30; if (k < J && SJ[n]) { sact(s, SJ[n], s.since(SJ[n]), 0); GS.save(); sact(s, n, k, dr); GS.blend(smooth(k, 0, J)); S.updateMatrixWorld(true) } else sact(s, n, k, dr) }
  // ---- 警察官
  const cb = (n) => cop.gltf.userData.vrm.humanoid.getRawBoneNode(n), cm = mouths(cop.root)
  function police(s, n, k) {
    const t = s.t, w = s.mouth.police ?? REST, r = cop.root; r.visible = n >= 20 && n <= 23; if (!r.visible) return; r.position.set(COP[0], .004, COP[1]); r.rotation.y = -2.25
    cop.player.seek('Stand', .5 + .2 * sin(t), { blink: blinks(t, 3.4, 1), firm: .45, troubled: n === 22 ? .2 : .1 }); cb('head').rotation.x += .02 + .05 * nudge(k) * (w.amp ? 1 : .2) + .025 * w.amp * sin(t * 7); cb('head').rotation.y += .03 * sin(t * 2); r.updateMatrixWorld(true)
    const H = (sd, ...x) => reach(r, r, sd, ...x); if (n === 20) { const q = smooth(k, 0, .4); H('left', mix([.27, .95, .10], [.20, 1.36 + .01 * sin(t * 5), .44], q), [1, -1, -.1], mix([.02, -.95, .2], [-.05, 1, -.10], q), mix([0, .3, 1], [-1, 0, .1], q), .08) }
    if (n === 22) { const q = smooth(k, .1, .5); H('left', mix([.27, .95, .10], [.50, 1.38, .34], q), [1, -1, -.1], mix([.02, -.95, .2], [.55, .15, .8], q), [0, 1, 0], .5, q > .4) }
    for (const o of cm) { const D = o.morphTargetDictionary, I = o.morphTargetInfluences; for (const q of VOW) if (D[q] != null) I[D[q]] = (w.w[q] ?? 0) * .62 }
  }
  function drive(d, w, s, e0, look, i, act) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const q of VOW) e[q] = (w.w[q] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  // ---- 水無瀬：外（ブラシで屋根の雪を落とす）
  const LK = Mo.light, kd = new T.Vector3(-.5, .8, .75).normalize(); LK.uScene.value = .24; LK.uRing.value = 1.4; LK.uBlush.value = 2.0; LK.uKeyC.value.set(1.66, 1.40, 1.24); LK.uAmb.value.set(.78, .70, .72); LK.uKeyD.value.copy(kd); const mBrush = Brush; root.add(mBrush); const mb = Mo.bone, REACH = (sd, p, pole, dir, th, sh) => { reach(Mo.actor, Mo.actor, sd, p, pole, dir, th, 0); applyShape(mb, sd, sh) }
  function outside(s, n, k) {
    Mo.actor.visible = mBrush.visible = n <= 4; if (n > 4) return; const t = s.t, w = s.mouth.minase ?? REST, v = {}; for (const q of VOW) v[q] = (w.w[q] ?? 0) * .9; const blink = blinks(t, 3.1, .6); Mo.light.uTime.value = t; Mo.actor.position.set(MA[0], .004, MA[1]); let yaw = PI / 2, face; const up0 = s.name === 'mFace'
    if (n === 4) { const q = smooth(k, .2, .7); face = { happy: .75, blink, ...v }; yaw = PI / 2 - 1.15 * q } else if (n === 2) { const q = smooth(k, .15, .6); face = { surprised: .5, notice: .2, blink, ...v }; yaw = up0 ? PI / 2 - 1.25 * q : PI / 2 } else face = { blink, smile: .2 }
    Mo.actor.rotation.y = yaw; Mo.pose('stand', face); const h = mb('head'); if (n === 2 && up0) { h.rotation.y -= .75 * smooth(k, .15, .6); h.rotation.x -= .08 } else if (n === 4) { h.rotation.x -= .06; h.rotation.z += .08 * sin(k * 3) } else h.rotation.y += .06 * sin(t); Mo.actor.updateWorldMatrix(true, true)
    const up = n === 4 || s.name === 'mFace', u = .5 + .5 * sin(t * 5.2), p = up ? [-.36, 1.14, .20] : [-.10, 1.33 + .05 * u, .34 + .12 * u]; REACH('right', p, [-1, -.8, -.2], up ? [.1, .5, .8] : [.1, .35, .9], [.7, .6, 0], 'fist'); if (n === 4) { const q = smooth(k, .35, .85); REACH('left', mix([.24, .98, .14], [.26, 1.44, .20], q), [1, -.8, -.2], mix([.05, -.9, .3], [.05, 1, -.1], q), mix([0, .3, 1], [-1, .1, 0], q), q > .4 ? 'peace' : 'soft') } else if (up) REACH('left', [.20, 1.02, .22], [1, -.8, -.2], [-.3, .2, .9], [-.3, .9, 0], 'soft'); else REACH('left', [p[0] + .16, p[1] - .07, p[2] - .14], [1, -.9, -.2], [-.2, .35, .9], [-.7, .6, 0], 'fist')
    Mo.actor.updateWorldMatrix(true, true); const R = mb('rightHand').getWorldPosition(new T.Vector3()), f = new T.Vector3(...(up ? [-.22, 1, .06] : [.15, .30 + .1 * u, 1])).normalize().applyQuaternion(Mo.actor.quaternion); mBrush.position.copy(R).addScaledVector(f, up ? -.02 : .05); mBrush.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), f)
  }
  function mine(s, n, k) { const t = s.t, w = s.mouth.minase ?? REST, blink = blinks(t, 2.9, .7); let look = [.01, .05 * sin(t * 1.2), .03 * sin(t * .9)], face = { blink }, left, right; if (n === 10) { face = { notice: .3, blink }; look[0] += .05 * nudge(k); look[2] += .05 } if (n === 12) { face = { surprised: .6, worried: .35, blink }; look[0] -= .04; right = k > .05 ? 'cover' : undefined } if (n === 25) { face = { happy: .55, worried: .15, blink }; look = [.01, .42 * smooth(k, .1, .5) * (1 - smooth(k, 1.0, 1.5)), .08] } Mi.pose({ t, k, voice: w, look, face, right, left }) }
  const head = { K: kb('head'), S: sb('head'), M: Mi.bone('head'), O: mb('head'), P: cb('head'), A: D1.bone('head'), L: D2.bone('head') }, who = { S, P: cop.root, O: Mo.actor, B: mBrush }
  return { head, who, bone: { S: sb, O: mb, P: cb }, K, pose(s, { dr }) { const n = parseInt(s.id), k = s.ct ?? 0, m = s.mouth; K.group.visible = n >= 3 && n < 23; if (K.group.visible) kana(s, n, k); stand(s, n, k, dr); police(s, n, k); outside(s, n, k); Mi.group.visible = n >= 5 && mina.visible; if (Mi.group.visible) mine(s, n, k)
    if (man.visible) drive(D1, m.otoko ?? REST, s, n < 8 ? { surprised: .7, troubled: .5 } : { angry: .6, troubled: .35 }, [n === 7 ? .04 : 0, .04 * sin(s.t * 3), .02], 0); if (lady.visible) drive(D2, m.onna ?? REST, s, { surprised: .5, troubled: .4 }, [-.05, .03 * sin(s.t * 2), 0], .8)
  }, hide(v) { for (const q of v.no ?? []) if (who[q]) who[q].visible = false }, breath(P, s) { const V = new T.Vector3(), t = s.t, L = [['S', S, 'kanamori'], ['O', Mo.actor, 'minase'], ['P', cop.root, 'police']]; L.forEach(([h, r, w], i) => { for (const j of [0, 1]) { const q = P[i * 2 + j], on = r.visible && (s.mouth[w]?.amp ?? 0) > .05, u = (t * 1.5 + j * .5) % 1; q.visible = on; if (!on) continue; head[h].getWorldPosition(V); const y = r.rotation.y; q.position.set(V.x + sin(y) * (.17 + .22 * u), V.y + .035 + .05 * u, V.z + cos(y) * (.17 + .22 * u)); q.scale.setScalar(.06 + .17 * u); q.material.opacity = .34 * sin(PI * u) } }) } }
}
