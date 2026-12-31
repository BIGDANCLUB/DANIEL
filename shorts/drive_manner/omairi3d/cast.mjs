// DM-023 の演技。金森（立ち・歩き・正座）、神主、巫女2人。だれも金森にさわらない。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { plan, legs } from './gait.mjs'
import { reach } from '../dm006/film/props.mjs'
import { shrine } from '../cpp_avatar/shrine/player.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { smooth, nudge, glide, mix } from '../cpp_avatar/glide.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11)
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export const KX = .25, KZ = 13.95, AX = -.42, BX = .98, K2 = [-2.3, 15.2], WOR = [12.6, 0, -12.5]
async function maid(name) { try { const m = await import('../cpp_avatar/shrine/miko.mjs'); return await m.miko(name) } catch (e) { console.log('v1 の巫女で代用', e.message.slice(0, 80)); return shrine(name) } }
// 姿勢のつなぎ：骨と、布の補正（モーフ）を、前の姿勢から少しずつ
function soft(actor) { const G = glide(actor), C = []; actor.traverse((o) => { const d = o.morphTargetDictionary; if (d && ('Fold' in d || 'Seiza' in d)) C.push([o, []]) }); return { save() { G.save(); for (const c of C) c[1] = [...c[0].morphTargetInfluences] }, blend(q) { G.blend(q); for (const [o, a] of C) a.forEach((v, i) => { o.morphTargetInfluences[i] = v + (o.morphTargetInfluences[i] - v) * q }) } } }
export async function createActors(root, props, X) {
  const [kg, poses, P, A, B] = await Promise.all([load('../cpp_avatar/kanamori/out/kanamori_v2.vrm'), fetch(new URL('../cpp_avatar/kanamori/out/poses.json', import.meta.url)).then((r) => r.json()), shrine('priest'), maid('miko_a'), maid('miko_b')]), stand = poses.poses.stand.bones
  for (const p of [P, A, B]) { if (p.light) p.actor.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = true } }); else prep(p.actor); root.add(p.actor); p.soft = soft(p.actor); p.pose('stand', {}); p.actor.position.set(0, 0, 0); p.actor.rotation.set(0, 0, 0); p.walk = legs(p.actor, p.bone) }
  // ---- 金森
  const S = kg.scene, sb = (n) => S.getObjectByName(n), ms = mouths(S), sem = kg.userData.vrm.expressionManager, GS = glide(S), rest = [], hip0 = sb('hips').position.clone(); prep(S); root.add(S); S.traverse((o) => { if (o.isBone) rest.push([o, o.quaternion.clone()]) })
  const base = () => { for (const [o, q] of rest) o.quaternion.copy(q); for (const [k, r] of Object.entries(stand)) sb(k).quaternion.fromArray(r.rotation); sb('hips').position.copy(hip0) }
  base(); S.updateMatrixWorld(true); const walk = legs(S, sb), { BagA, BagB, Suitcase, Manju, Megaphone, Goza } = props; for (const o of [BagA, BagB, Suitcase, Manju, Megaphone]) S.add(o); P.actor.add(Megaphone)
  const both = (f) => { f('left', 1); f('right', -1) }, bagT = Suitcase.clone(); P.actor.add(bagT); const keyBox = X.get('KeyBox'); A.actor.add(keyBox); keyBox.scale.setScalar(.58)
  // 歩き：体が動いたぶんだけ足を動かす。k 秒目に、どこまで進んだか（はじめと終わりはなめらかに加速・減速）
  const trip = (k, t0, D, v, L) => plan(k, t0, D, v, L)
  function kact(s, n, k) {
    const { t } = s, v = s.mouth.kanamori ?? REST, a = v.amp; base(); for (const o of [BagA, BagB, Suitcase, Manju]) o.visible = false
    let x = KX, y = 0, z = KZ, yaw = PI, mood = 'smile', hx = .02 + .035 * a * sin(t * 7) + .06 * nudge(k), hy = .035 * sin(t * 1.9), hz = .025 * sin(t * 2.4), lean = 0, sit = 0, go = null, pivot = 0; const ex = {}
    const hand = (sd, p, pole, dir, th, bend = .3, pt) => reach(S, S, sd, p, pole, dir, th, bend, pt); let hands = () => {}
    const rest = (sd) => { const m = sd === 'left' ? 1 : -1; hand(sd, [.27 * m, .97, .10], [m, -.6, -.5], [.02 * m, -.95, .25], [0, .3, 1], .5) }, hip = (sd) => { const m = sd === 'left' ? 1 : -1; hand(sd, [.29 * m, 1.04, .08], [m, -.2, -.6], [-.8 * m, -.5, .2], [0, .6, 1], .5) }
    const bags = (up = 0) => both((sd, m) => { const p = [.29 * m, .80 + up, .10 + .02 * sin(t * 5 + m)]; hand(sd, p, [m, -.2, -.6], [.03 * m, -1, .10], [-m * .1, .1, 1], 1.15); const o = m > 0 ? BagA : BagB; o.visible = true; o.position.set(p[0] + .01 * m, p[1] - .085, p[2] + .01); o.rotation.set(.04 * sin(t * 5), PI / 2, 0) })
    const caseAt = (back = -.20) => { Suitcase.visible = true; Suitcase.position.set(-.37, .678, back - .02); Suitcase.rotation.set(0, 0, 0); hand('right', [-.37, .765, back], [-1, .1, -.5], [0, -1, -.05], [.3, 0, 1], 1.2) }
    if (n === 1) { [x, , z] = WOR; yaw = PI; const q = smooth(k, .55, .95), w = sin(k * 9) * (1 - smooth(k, .40, .62)); mood = 'smile'; hx += .20 * q; lean = .10 * q; ex.blink = q; hands = () => both((sd, m) => hand(sd, mix([.035 * m + .05 * w, 1.36 - .16 * (sd === 'left' ? 0 : 1), .40], [.018 * m, 1.24, .30], q), [m, -.9, -.2], mix([-.35 * m, .55, .6], [-.10 * m, .97, .20], q), mix([0, .8, -.5], [0, .2, -1], q), .55 - .45 * q)) }
    if (n === 2) { [x, z] = K2; yaw = .10 + .30 * smooth(k, .05, .5); mood = 'smile'; const q = smooth(k, .35, .85); hy += .55 * smooth(k, .05, .45); hx -= .06; hands = () => { rest('right'); hand('left', mix([.27, .97, .10], [.42, 1.42, .34], q), [1, -.8, -.2], mix([.02, -.95, .25], [.70, .45, .45], q), mix([0, .3, 1], [0, .7, -.7], q), .7, true) } }
    if (n === 3) { [x, z] = K2; yaw = .40 - .35 * smooth(k, 0, .5); mood = 'crazy'; const q = smooth(k, .55, 1.0); hz += .07 * smooth(k, .1, .6); hands = () => { caseAt(-.06); hand('left', mix([.27, .97, .10], [.24, 1.38 + .035 * sin(k * 7), .24], q), [1, -.9, -.2], mix([.02, -.95, .25], [-.05, 1, .15], q), mix([0, .3, 1], [-.3, .1, -1], q), .5 + .75 * q) } }
    if (n === 4) { [x, z] = K2; yaw = .05 + 1.05 * smooth(k, .05, .65); hy += .20 * smooth(k, .05, .5); mood = 'smug'; hands = () => { caseAt(-.06); rest('left') } }
    if (n === 5) { const w = trip(k, .10, 4.2, 1.45, .66); go = w; x = K2[0] + w.d; z = K2[1]; yaw = 1.10 + (PI / 2 - 1.10) * smooth(k, 0, .50); mood = 'smug'; hy += .10; hands = () => { caseAt(-.20); const q = smooth(k, .25, .7); hand('left', mix([.27, .97, .10], [.42, 1.60 + .02 * sin(k * 9), .10], q), [1, -.8, -.1], mix([.02, -.95, .25], [.22 * sin(k * 9), 1, .05], q), mix([0, .3, 1], [-.3, .1, -1], q), .2) } }
    if (n === 6) { x = 300; z = .35; yaw = 0; mood = k < .55 ? 'smile' : 'crazy'; hy += .10 * sin(k * 2.4); hz += .05 * sin(k * 3); const q = smooth(k, .1, .65); hx -= .04; hands = () => { const p = mix([-.13, 1.30, .28], [-.17, 1.42 + .015 * sin(k * 5), .30], q); hand('right', p, [-1, -1, -.1], [.50, .75, .30], [.4, .1, -1], .75); Manju.visible = true; Manju.position.set(p[0] + .065, p[1] + .085, p[2] + .045); Manju.rotation.set(.5, 0, 0); hand('left', [.17, 1.12, .24], [1, -1, -.2], [-.95, .15, .25], [0, 1, .2], .4) } }
    if (n === 9 || n === 10) { const e = s.since(9), w = trip(e, -.6, 4.4, 1.45, .66); go = w; x = KX + 4.4 - w.d; z = KZ; const T = smooth(e, w.end - .02, w.end + .62); pivot = min(1, max(0, (e - w.end + .02) / .64)); yaw = 1.5 * PI - PI / 2 * T; hy += n === 9 ? .16 * sin(k * 2) : 0; mood = 'smile'; hx -= .04 * (1 - T); hz += n === 9 ? .04 * sin(k * 4) : 0; if (n === 10) { hy += .38 * sin(k * 3.6) * (1 - smooth(k, .8, 1.15)); if (k > 1.10) { mood = 'stunned'; ex.blink = 0 } } hands = () => bags() }
    if (n === 11) { mood = 'scream'; lean = .12 * smooth(k, 0, .3); hx -= .03; ex.blink = 0; hands = () => bags(.09 * smooth(k, 0, .25)) }
    if (n === 12) { const w = trip(k, .0, KZ - 12.0, 2.1, .65); go = w; z = KZ - w.d; mood = 'scream'; const q = smooth(k, w.end - .45, w.end + .05), p = smooth(k, w.end + .0, w.end + .45); lean = .17 * q; hy += .06 * sin(k * 6); hands = () => { hand('left', mix([.27, .97, .12], [.24, 1.20, .52], q), [1, -.7, -.2], mix([.02, -.95, .25], [-.2, .15, .95], q), mix([0, .3, 1], [-.9, .2, 0], q), .5 + .5 * q); hand('right', mix(mix([-.27, .97, .12], [-.24, 1.20, .50], q), [-.20, 1.49 + .015 * sin(k * 9), .52], p), [-1, -.8, -.1], mix(mix([-.02, -.95, .25], [.2, .15, .95], q), [.10, .05, 1], p), mix([0, .3, 1], [.1, 1, 0], max(q, p)), .8, p > .4) } }
    if (n === 13) { const w = trip(k, .02, 12.0 - KZ, 1.75, .49); go = w; z = 12.0 - w.d; mood = 'stunned'; ex.blink = 0; const q = smooth(k, 0, .4); hx -= .07 * q; lean = .17 * (1 - q) - .08 * q; hands = () => both((sd, m) => hand(sd, mix([.24 * m, 1.25, .50], [.28 * m, 1.36, .32], q), [m, -1, -.2], mix([-.1 * m, .3, .9], [.15 * m, .95, .25], q), mix([-.5 * m, .6, 0], [m * .3, .1, -1], q), .4 - .3 * q)) }
    if (n === 14) { mood = 'angry'; lean = .08 * smooth(k, 0, .4); hz += .035 * sin(k * 5); hands = () => { hand('right', [-.18, 1.42 + .02 * sin(t * 8) * a, .50], [-1, -.9, -.1], [.12, .08, 1], [.1, 1, 0], .8, true); hip('left') } }
    if (n === 15) { mood = 'awkward'; hy -= .42 * smooth(k, .5, 1.1); hx += .02; hands = () => both((sd) => hip(sd)) }
    if (n === 16) { mood = 'angry'; hy -= .10; hz += .06; lean = .06; hands = () => { hand('right', [-.16, 1.46 + .008 * sin(t * 6), .40], [-1, -.9, -.1], [.30, .95, .10], [.7, -.2, .7], .9); hip('left') } }
    if (n === 17) { mood = 'stunned'; yaw = PI - .95 * smooth(k, .0, .6); hx -= .26 * smooth(k, .1, .6); hy -= .25 * smooth(k, 0, .5); ex.blink = 0; hands = () => both((sd) => rest(sd)) }
    if (n === 18) { yaw = PI; mood = 'angry'; lean = .10 * smooth(k, .1, .5); const w = smooth(k, .15, .55) - .8 * smooth(k, .75, 1.15); hands = () => { hand('right', mix([-.29, 1.04, .10], [-.30, 1.46, .34], w), [-1, -.8, -.1], mix([.1, .1, 1], [-.35, .75, .5], w), [.3, .5, -.8], .15); hip('left') } }
    if (n === 19) { mood = 'stunned'; lean = .20 * smooth(k, .1, .6); hx += .16 * smooth(k, .1, .6); hands = () => both((sd) => rest(sd)) }
    if (n === 20) { mood = 'angry'; lean = .08; hands = () => { const q = smooth(k, .1, .55); hand('right', mix([-.27, .97, .12], [-.12, 1.20 + .025 * sin(k * 8) * q, .50], q), [-1, -1, -.2], mix([-.02, -.95, .25], [.10, .10, 1], q), mix([0, .3, 1], [-1, .2, 0], q), .15); hip('left') } }
    if (n === 21) { mood = 'awkward'; lean = .03; hands = () => { hand('right', [-.14, 1.16, .46], [-1, -1, -.2], [.10, .10, 1], [-1, .2, 0], .2); hip('left') } }
    if (n === 22) { mood = 'scream'; hy += .62 * sin(k * 3.4); hx -= .02; yaw = PI + .30 * sin(k * 3.4); hands = () => both((sd, m) => hand(sd, [.30 * m, 1.16, .30], [m, -1, -.2], [.55 * m, .35, .65], [m * .2, 1, -.3], .15)) }
    if (n === 23) { mood = 'stunned'; ex.blink = 0; hands = () => both((sd) => rest(sd)) }
    if (n === 24) { mood = 'scream'; lean = .16 * smooth(k, 0, .4); hands = () => { const q = smooth(k, .05, .5); both((sd, m) => hand(sd, mix([.27 * m, .97, .10], [.24 * m, 1.22 + .02 * sin(k * 8), .40], q), [m, -1, -.2], mix([.02 * m, -.95, .25], [.15 * m, .45, .85], q), mix([0, .3, 1], [m * .9, .5, 0], q), .30)) } }
    if (n === 25) { mood = 'awkward'; ex.sad = .7; hx += .10 * smooth(k, .5, 1.1); hands = () => both((sd, m) => hand(sd, mix([.24 * m, 1.22, .40], [.27 * m, .97, .10], smooth(k, .3, .9)), [m, -.8, -.3], mix([.15 * m, .45, .85], [.02 * m, -.95, .25], smooth(k, .3, .9)), [m * .4, .4, .6], .4)) }
    if (n === 26) { mood = 'scream'; ex.sad = .8; const q = 1; lean = .06 * q; hz += .05 * sin(k * 4) * q; hx -= .04; hands = () => both((sd, m) => hand(sd, mix([.27 * m, .97, .10], [.135 * m, 1.71, .06], q), [m, -.2, -.3], mix([.02 * m, -.95, .25], [-.35 * m, .9, .1], q), mix([0, .3, 1], [m * .2, -.2, -1], q), .45)) }
    if (n === 27) { mood = 'stunned'; hy += .62 * smooth(k, .5, 1.05); ex.sad = .5; hands = () => both((sd) => rest(sd)) }
    if (n === 28) { yaw = 0; z = KZ + .9; sit = smooth(k, .0, .55); const q = smooth(k, .25, .80); mood = 'scream'; ex.sad = .5; lean = .10 * sit - .20 * q; hx -= .32 * q; hands = () => both((sd, m) => hand(sd, mix([.24 * m, 1.02, .22], [.42 * m, 1.60 + .012 * sin(t * 7 + m), .12], q), [m, -.4, -.1], mix([.1 * m, .2, .9], [.32 * m, 1, .05], q), mix([0, 1, 0], [m * .1, 0, -1], q), .15)) }
    sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz
    if (go) walk.step(go, { arms: n === 9 || n === 10 ? .3 : 0 }); if (pivot) walk.turn(pivot)
    if (sit) both((sd, m) => { sb(sd + 'UpperLeg').rotation.set(-.30 * sit, 0, .12 * m * sit); sb(sd + 'LowerLeg').rotation.set(1.88 * sit, 0, 0); sb(sd + 'Foot').rotation.set(.85 * sit, 0, 0) })
    S.position.set(x, y + .004, z); S.rotation.y = yaw; S.updateMatrixWorld(true); let g = 0
    if (sit) { const V = new T.Vector3(), low = (b) => min(...['left', 'right'].map((q) => sb(q + b).getWorldPosition(V).y)); g = min(.075 - low('LowerLeg'), 0) * sit; const f = low('Foot'); g = max(-.52, min(0, -(min(low('LowerLeg') - .075, f - .085)))); sb('hips').position.y += g; S.updateMatrixWorld(true) }
    if (sit) { const h0 = hands, G = g; hands = () => { const r = hand; S.updateMatrixWorld(true); both((sd, m) => { const q = smooth(k, .25, .80); r(sd, mix([.24 * m, 1.02 + G, .22], [.42 * m, 1.86 + G + .012 * sin(t * 7 + m), .12], q), [m, -.4, -.1], mix([.1 * m, .2, .9], [.32 * m, 1, .05], q), mix([0, 1, 0], [m * .1, 0, -1], q), .15) }) } }
    hands(); kFace(sem, ms, mood, v, t, ex); S.updateMatrixWorld(true)
  }
  // 前のセリフの姿勢から、骨の向きをゆっくりつなぐ。立つ場所は変えない（変わる時は歩く）
  const KJ = { 3: 2, 4: 3, 5: 4, 11: 10, 12: 11, 13: 12, 14: 13, 15: 14, 16: 15, 17: 16, 18: 17, 19: 18, 20: 19, 21: 20, 22: 21, 23: 22, 24: 23, 25: 24, 26: 25, 27: 26 }
  function kana(s) { const n = parseInt(s.id), k = s.ct ?? 0, J = n === 13 || n === 12 ? .26 : n === 26 || n === 27 ? .62 : .48; S.visible = ![7, 8].includes(n); if (!S.visible) return; if (k < J && KJ[n]) { const p = s.since(KJ[n]); kact(s, KJ[n], p); GS.save(); const r = S.rotation.y; kact(s, n, k); const q = smooth(k, 0, J); GS.blend(q); S.rotation.y = r + (S.rotation.y - r) * q; S.updateMatrixWorld(true) } else kact(s, n, k) }
  // ---- 神主と巫女。key＝姿勢、f＝顔、h＝首、o＝体
  const say = (v, f, g = .85) => { const e = { ...f }; for (const q of VOW) e[q] = (v.w[q] ?? 0) * g; return e }
  function put(p, key, f, [x, z, yaw], h = [0, 0, 0], o = {}) {
    p.actor.visible = true; if (o.from && o.mix < 1) { p.pose(o.from, f, o.hold); p.soft.save(); p.pose(key, f, o.hold); p.soft.blend(o.mix) } else p.pose(key, f, o.hold)
    p.actor.position.set(x, 0, z); p.actor.rotation.y = yaw; const H = p.bone('head'), N = p.bone('neck'), C = p.bone('spine'); C.rotation.x += o.lean ?? 0; C.rotation.y += o.turn ?? 0; H.rotation.x += h[0]; H.rotation.y += h[1] * .7; N.rotation.y += h[1] * .3; H.rotation.z += h[2]
    if (o.walk) p.walk.step(o.walk, { arms: o.arms ?? .8, height: .8 }); if (o.pivot) p.walk.turn(o.pivot); p.actor.updateMatrixWorld(true); if (o.act) { p.soft.save(); o.act(); p.soft.blend(o.w ?? 1) }
  }
  // 1人の姿勢の流れ：[セリフの番号, 姿勢] を順に。変わる所は .5 秒でつなぐ
  const flow = (list, n, k) => { let i = 0; while (i + 1 < list.length && list[i + 1][0] <= n) i++; const now = list[i], q = now[0] === n ? smooth(k, now[2] ?? 0, (now[2] ?? 0) + .5) : 1; return { key: now[1], from: i ? list[i - 1][1] : null, mix: q } }
  const FA = [[13, 'stand'], [14, 'spread'], [15, 'hips'], [21, 'stand'], [22, 'stand']], FB = [[14, 'stand'], [16, 'hips'], [17, 'stand'], [28, 'stand']]
  function people(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, m = s.mouth, p = m.priest ?? REST, a = m.mikoa ?? REST, b = m.mikob ?? REST, bl = (o) => blinks(t, 3.5, o), talk = (v) => [.015 + .035 * v.amp * sin(t * 6.5) + .06 * nudge(k) * (v.amp ? 1 : 0), .035 * sin(t * 1.6), .02 * sin(t * 1.3)]
    for (const q of [P, A, B]) q.actor.visible = false; Megaphone.visible = Goza.visible = bagT.visible = false; const box = keyBox; box.visible = false
    const arm = (p, sd, d, pole, dir, th, bend, pt) => reach(p.actor, p.actor, sd, d, pole, dir, th, bend, pt)
    if (n >= 3 && n <= 5) { const h = talk(p); put(P, 'stand', say(p, { happy: .55, relaxed: .3, blink: bl(0) }), [.55, 13.95, n === 5 ? -.85 + 1.1 * smooth(k, .5, 1.7) : -.85], [h[0], h[1] - .15 + (n === 5 ? .3 * smooth(k, .5, 1.7) : 0), h[2]], { hold: true }) }
    if (n === 7) { const h = talk(a), wide = s.name === 'lotEmpty'; put(A, wide ? 'point' : 'stand', say(a, { surprised: .45, sad: .30, blink: bl(.7) }), [1.9, 6.9, wide ? -2.35 : .25], h, { lean: .03 }) }
    if (n === 8) { const down = smooth(k, 1.0, 1.7), h = talk(p), q = mix([-.085, 1.44, .30], [-.27, .88, .22], down); put(P, 'stand', say(p, { sad: .55, blink: bl(0) }), [.55, 8.6, .15], [h[0] + .08 * down, h[1] + .22 * sin(k * 1.3), h[2]], { hold: false }); Megaphone.visible = true; Megaphone.position.set(...q); Megaphone.rotation.set(-.05 + .5 * down, 0, 0); arm(P, 'right', [q[0] - .02, q[1] - .03, q[2] - .09], [-1, -1, -.2], [.25, .35, .9], [.2, 1, .1], 1.1) }
    if (n === 23) { const h = talk(p), q = smooth(k, .0, .4), w = .10 * sin(k * 8); if (s.name === 'trip') { put(P, 'stand', { happy: .95, blink: k > .5 ? .9 : 0 }, [600, .35, .05], [h[0] - .03, h[1], .05], { hold: false }); bagT.visible = true; bagT.position.set(.36, .678, .06); bagT.rotation.set(0, 0, 0); arm(P, 'left', [.36, .765, .08], [1, .1, -.5], [0, -1, -.05], [-.3, 0, 1], 1.2); arm(P, 'right', [-.34 + .4 * w, 1.56, .14], [-1, -.8, -.1], [w * 2.2, 1, .05], [.4, .1, -1], .12) } }
    // 巫女A：13の少し前に左から歩いてきて、門の前で止まり、両手を広げる
    const ea = s.since(13), eb = s.since(15), z0 = 12.15
    if (n >= 12 && ea > -1.40) {
      const w = trip(ea, -1.35, 3.1, 2.15, .52), T = smooth(ea, w.end - .06, w.end + .46), pv = min(1, max(0, (ea - w.end + .06) / .52)), h = talk(a), no = n === 25 ? .34 * sin(k * 5.2) * smooth(k, .05, .3) * (1 - smooth(k, 1.1, 1.4)) : 0, bow = n === 28 ? smooth(k, .55, 1.25) : 0; let f = { angry: n <= 16 ? .75 : .35, blink: bl(1) }
      if (n === 21) f = { angry: .15, blink: bl(1) }; if (n === 25 || n === 26) f = { sad: .75, blink: n === 25 ? .25 : bl(1) }; if (n >= 27) f = { sad: .2, happy: n === 28 ? .5 : .2, blink: bl(1) }
      const Fl = n <= 13 ? { key: 'spread', from: 'stand', mix: smooth(ea, w.end - .10, w.end + .42) } : n === 14 ? { key: 'spread' } : flow([[14, 'spread'], [15, 'hips'], [21, 'stand']], n, k)
      put(A, Fl.key, say(a, f), [AX - 3.1 + w.d, z0, PI / 2 * (1 - T)], [h[0] + .30 * bow, h[1] + no + (n >= 14 && n !== 21 && n !== 25 ? .06 : 0), h[2]], { ...Fl, walk: w, pivot: pv, arms: .8 * (1 - (Fl.key === 'spread' ? Fl.mix ?? 1 : 1)) , w: n === 20 ? smooth(k, .8, 1.5) : n === 21 ? 1 : 1 - smooth(k, .3, 1.0), lean: .30 * bow, act: n >= 20 && n <= 22 ? () => { const q = n === 20 ? smooth(k, .8, 1.5) : n === 21 ? 1 : 1 - smooth(k, .3, 1.0), y = 1.08 + (n === 21 ? .012 * sin(k * 4) : 0); if (q < .02) return; box.visible = true; box.position.set(0, y, .30); box.rotation.set(-.12, 0, 0); for (const [sd, g] of [['left', 1], ['right', -1]]) arm(A, sd, [.135 * g, y + .05, .28], [g, -1, -.3], [-.25 * g, .05, .95], [0, 1, 0], .25) } : null })
    }
    // 巫女B：14の途中に右から歩いてくる
    if (n >= 13 && eb > -1.80) {
      const w = trip(eb, -1.75, 3.1, 2.0, .52), T = smooth(eb, w.end - .06, w.end + .46), pv = min(1, max(0, (eb - w.end + .06) / .52)), h = talk(b), bow = n === 28 ? smooth(k, .60, 1.30) : 0; let f = { angry: n <= 18 ? .7 : .25, blink: bl(2) }, act = null, hy = 0
      const show = (q, d, dir, sd = 'right') => { if (q <= 0) return null; const g = sd === 'left' ? 1 : -1; return Object.assign(() => arm(B, sd, d, [g, -.9, -.2], dir, [0, 1, -.2], .10), { q }) }
      if (n === 15) act = show(smooth(k, .15, .65), [.46, 1.28, .30], [.80, .22, .50], 'left'), hy = .25 * smooth(k, .2, .7); if (n === 16) act = show(1 - smooth(k, 0, .5), [.46, 1.28, .30], [.80, .22, .50], 'left')
      if (n === 17) { f = { angry: .55, surprised: .30, blink: 0 }; act = show(smooth(k, .05, .5), [.44, 1.36, .28], [.80, .35, .45], 'left'); hy = .30 * smooth(k, 0, .5) } if (n === 18) act = show(1 - smooth(k, 0, .5), [.44, 1.36, .28], [.80, .35, .45], 'left')
      if (n === 19) { act = show(smooth(k, .1, .6), [-.40, 1.02, .22], [-.80, -.25, .20]); hy = -.45 * smooth(k, .05, .5) * (1 - smooth(k, .85, 1.2)); f = { angry: .15, blink: bl(2) } } if (n === 20) act = show(1 - smooth(k, 0, .5), [-.40, 1.02, .22], [-.80, -.25, .20])
      if (n === 23 || n === 24) f = { relaxed: .3, blink: bl(2) }; if (n === 27) { f = { happy: .85, blink: 0 }; act = show(smooth(k, .1, .65), [-.44, 1.34, .28], [-.80, .30, .40]); hy = -.22 * smooth(k, .1, .6); h[2] += .06 * smooth(k, .1, .6) } if (n === 28) { f = { happy: .7, blink: bl(2) }; act = show(1 - smooth(k, .1, .6), [-.44, 1.34, .28], [-.80, .30, .40]) }
      put(B, 'stand', say(b, f), [BX + 3.1 - w.d, z0, -PI / 2 * (1 - T)], [h[0] + .30 * bow, h[1] + hy, h[2]], { walk: w, pivot: pv, lean: .30 * bow, act, w: act?.q })
    }
  }
  const head = { K: sb('head'), P: P.bone('head'), A: A.bone('head'), B: B.bone('head') }, who = { K: S, P: P.actor, A: A.actor, B: B.actor }
  return { head, who, P, A, B, S, box: keyBox, pose(s) { people(s); kana(s) }, hide(v) { for (const q of v.no ?? []) who[q].visible = false }, light({ q, dir, t }) { for (const { light: L } of [A, B]) if (L) { L.uKeyD.value.copy(dir); L.uTime.value = t; L.uKeyC.value.set(1.62, 1.33 - .06 * q, 1.14 - .16 * q) } } }
}
