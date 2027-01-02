// DM-028 の演技：水無瀬（運転席）、あおる男（運転席・立ち）、警察官。店員は声だけ。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { minase } from '../cpp_avatar/minase8.mjs'
import { kanamori } from '../oneway3d/cast.mjs'
import { liveBelt } from '../cpp_avatar/live_belt.mjs'
import { applyCastLook } from '../cpp_avatar/cast_v2/look.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { person } from '../lot3d/cast.mjs'
import { plan, legs } from '../omairi3d/gait.mjs'
import { smooth, nudge, glide, mix } from '../cpp_avatar/glide.mjs'
import { num, placeOf, LOT } from './stage.mjs'
import { MAN } from './man.mjs'
const { sin, cos, PI, abs, min, max } = Math, REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11), A = '../cpp_avatar/'
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { rent, black, sun }) {
  globalThis.KANAMORI = MAN.file; rent.userData.minaseForward = .075
  const [Mi, K, kg, poses, cop] = await Promise.all([minase(rent), (MAN.seat ?? kanamori)(black.getObjectByName('Car')), load(A + MAN.file), fetch(new URL(A + 'kanamori/out/poses.json', import.meta.url)).then((r) => r.json()), person(A + 'cast_v2/out/police_v3.vrm')])
  applyCastLook('police', cop.r, { sun }); root.add(cop.r); cop.r.visible = false
  const voice = (s, q) => s.mouth[q] ?? REST, X0 = LOT[0], Z0 = LOT[1]
  // ---- 水無瀬
  function mina(s, n, k) {
    const t = s.t, w = voice(s, 'minase'), a = w.amp, blink = blinks(t, 2.9, .7); let look = [.01 + .02 * a * sin(t * 6), .04 * sin(t * 1.2), .025 * sin(t * .9)], face = { blink }, o = {}
    if (n === 1) face = { blink, troubled: .2 }
    if (n === 2) { const q = smooth(k, .1, .35) * (1 - smooth(k, .9, 1.2)); look = [-.08 * q, -.34 * q, .04]; face = { blink: 0, surprised: .65, worried: .5 } }
    if (n === 3 || n === 4) { const q = smooth(k, .3, .6) * (1 - smooth(k, 1.3, 1.6)); look = [.02 - .05 * q, .05 - .25 * q, .05]; face = { blink, worried: .75, sad: .25 } }
    if (n === 5) { look = [.02, -.50 * smooth(k, -.6, -.2), -.03]; face = { blink, surprised: .4, worried: .8 } }
    if (n === 6) { const j = .012 * sin(t * 40) * Math.exp(-k * 2); look = [.10 * smooth(k, 0, .15) + j, .16 * smooth(k, 0, .15), .07 + j]; face = { blink: smooth(k, .0, .12) * .96, surprised: .3, worried: .9, sad: .5, keep: 1 } }
    if (n === 7) face = { blink: 0, surprised: .5, worried: .7 }
    if (n >= 8 && n <= 9) { look = [.05, -.10 + .05 * sin(t * 1.3), .02]; face = { blink, firm: .5, worried: .25 } }
    if (n === 10 || n === 11) { look = [.13, .28, -.02]; face = { blink, firm: .6 } }
    if (n === 12) { look = [-.02, -.50 * smooth(k, .05, .4), .03]; face = { blink, firm: .55, happy: .1 } }
    if (n >= 14 && n <= 15) face = { blink, firm: .5 }
    if (n === 16) { look = [.12, .28, -.02]; face = { blink, worried: .2, firm: .2 } }
    if (n === 17) { look = [.06 - .10 * smooth(k, 0, .25), .24, .05]; face = { blink: 0, surprised: .55, happy: .6 } }
    if (n >= 18 && n <= 21) { look = [.1, .24, 0]; face = { blink, happy: .3 } }
    if (n >= 22) { const q = smooth(k, 1.2, 1.8); look = [.03, -.30 + .10 * sin(t * .8), .07]; face = { blink: blinks(t, 2.3), sad: .35, worried: .25, happy: .25 * q } }
    Mi.pose({ t, k: 9, voice: w, face, look, ...o })
  }
  // ---- 運転席の男
  const B = black.getObjectByName('Car'), kb = (q) => K.actor.getObjectByName(q), base = [], mk = mouths(K.actor), Fm = K.group.parent, H = B.userData.driver_hip; prep(K.actor); K.actor.traverse((o) => { if (o.isBone) base.push([o, o.quaternion.clone()]) }); MAN.look(K.actor, sun)
  function kact(s, n, k) {
    const { t } = s, w = voice(s, 'otoko'), a = w.amp; for (const [o, q] of base) o.quaternion.copy(q); const ex = {}; let mood = 'angry', hx = .02 + .035 * a * sin(t * 6.5) + .06 * nudge(k) * (a ? 1 : .3), hy = .03 * sin(t * 1.9), hz = .025 * sin(t * 2.6), lean = 0, turn = 0, tilt = 0, hands = () => {}
    const hand = (sd, d, pole, dir, th, bend, pt) => reach(K.actor, Fm, sd, [H[0] + d[0], H[1] + d[1], H[2] + d[2]], pole, dir, th, bend, pt)
    if (n === 1) { mood = 'angry'; lean = .09; hands = () => hand('left', [.20, .56 + .03 * sin(k * 12), .40], [1, -1, -.2], [-.15, .35, .92], [-.4, .9, 0], .15, true) }
    if (n === 3) { mood = 'smug'; ex.smug = .9; hz += .10; hx -= .08; lean = -.02 }
    if (n === 4) { mood = 'smug'; ex.smug = .8 }
    if (n === 5 || n === 6 && k < .1) { mood = 'crazy'; ex.laugh = .7; const q = smooth(k, -1.1, -.5); hy += .82 * q; turn = .20 * q; tilt = -.05 * q; hx -= .05 + .05 * abs(sin(t * 7)) * (a ? 1 : .6) }
    if (n === 6 && k >= .1) { mood = 'stunned'; const q = 1 - .5 * smooth(k, .1, .6); hy += .82 - .2 * (1 - q); turn = .20 * q; tilt = -.05 * q; hx -= .05 * q } if (n === 7) { mood = 'scream'; ex.sweat = 1; ex.blink = 0; const q = smooth(k, 0, .15); hy += .70 * (1 - .6 * smooth(k, .45, .7)); lean = -.06 * q; hx -= .04 }
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .5; kb('spine').rotation.y += turn * .5; kb('chest').rotation.y += turn * .5; kb('spine').rotation.z += tilt; kb('head').rotation.x += hx; kb('head').rotation.y += .62 * hy; kb('head').rotation.z += hz; kb('neck').rotation.y += .38 * hy; K.actor.updateMatrixWorld(true)
    hands(); kFace(K.vrm.expressionManager, mk, mood, w, t, ex); K.actor.updateMatrixWorld(true)
  }
  const GK = glide(K.actor)
  // ---- 立っている男
  const S = kg.scene, sb = (q) => S.getObjectByName(q), ms = mouths(S), sem = kg.userData.vrm.expressionManager, GS = glide(S), hip0 = sb('hips').position.clone(), rest0 = []; prep(S); root.add(S); S.traverse((o) => { if (o.isBone) rest0.push([o, o.quaternion.clone()]) }); MAN.look(S, sun)
  const still = () => { for (const [o, q] of rest0) o.quaternion.copy(q); for (const [q, r] of Object.entries(poses.poses.stand.bones)) sb(q)?.quaternion.fromArray(r.rotation); sb('hips').position.copy(hip0) }; still(); S.updateMatrixWorld(true); const walk = legs(S, sb)
  const where = (n) => ({ 8: [-1.36, -2.52, PI / 2 + .12], 9: [-1.36, -2.52, PI / 2 + .12], 10: [-1.36, -2.52, PI / 2 + .12], 11: [-1.36, -2.30, .35], 14: [-2.35, 1.55, PI / 2], 15: [-2.35, 1.55, PI / 2], 18: [-4.45, -.55, .55], 19: [-4.45, -.55, .55], 20: [-4.45, -.55, .55], 21: [-4.45, -.55, .55], 22: [-4.55, -1.15, -PI / 2 - .25], 23: [-4.45, -.30, .55] }[n] ?? [-2.6, 1.55, PI / 2])
  function sact(s, n, k) {
    const { t } = s, w = voice(s, 'otoko'), a = w.amp; still(); let [x, z, yaw] = where(n), mood = 'angry', hx = .02 + .035 * a * sin(t * 7) + .06 * nudge(k), hy = .03 * sin(t * 1.9), hz = .025 * sin(t * 2.4), lean = 0, turn = 0, hands = () => {}; const ex = {}
    const hand = (sd, p, pole, dir, th, bend = .3, pt) => reach(S, S, sd, p, pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }, R0 = (m) => [[.28 * m, .98, .10], [.02 * m, -.95, .25], [0, .3, 1]], rest = (sd) => { const m = sd === 'left' ? 1 : -1, [p, d, th] = R0(m); hand(sd, p, [m, -.6, -.5], d, th, .5) }, to = (sd, p, pole, dir, th, q, bend, pt) => { const m = sd === 'left' ? 1 : -1, [a0, b0, c0] = R0(m), o = .08 * sin(PI * q), e = mix(a0, p, q); hand(sd, [e[0] + o * m, e[1], e[2] + o], pole, mix(b0, dir, q), mix(c0, th, q), .5 + (bend - .5) * q, pt && q > .5) }, tel = () => to('right', [-.155, 1.60, .070], [-1, -.9, .1], [.12, .86, -.35], [.3, .2, 1], 1, .7)
    if (n === 8) { mood = 'angry'; const q = smooth(k, .0, .40), j = .02 * sin(k * 14); lean = .14 * q; hands = () => { to('right', [-.16, 1.40 + j, .52], [-1, -1, -.1], [.10, .05 + j, .97], [.5, .85, 0], q, .12, true); rest('left') } }
    if (n === 9 || n === 10) { mood = 'smug'; ex.smug = .9; hz += .09; hx -= .06; lean = -.04; hands = () => both((sd, m) => to(sd, [.27 * m, 1.06, .05], [m, -.2, -.7], [-.72 * m, -.5, .2], [0, .6, 1], 1, 1.1)) }
    if (n === 11) { mood = 'scream'; ex.sweat = 1; ex.blink = 0; const q = smooth(k, .0, .36); lean = -.09 * q; hy += .25; hands = () => both((sd, m) => to(sd, [.27 * m, 1.34, .28], [m, -1, -.2], [.18 * m, .93, .18], [-m, .1, -.1], q, .15)) }
    if (n === 14) { mood = 'awkward'; ex.pale = .6; ex.sweat = 1; hy += .30 * sin(k * 1.9); hx += .08; hands = () => { rest('left'); to('right', [-.13, 1.79, -.02], [-1, -.3, -.1], [.55, .80, -.15], [.1, .1, -1], 1, .8) } }
    if (n === 15) { mood = 'stunned'; ex.pale = 1; ex.sweat = 1; ex.blink = 0; lean = .05; hx += .05; hands = () => { rest('left'); rest('right') } }
    if (n === 18) { mood = 'crazy'; ex.sad = .3; lean = .08; hands = () => { tel(); to('left', [.24, 1.28 + .02 * sin(k * 9), .40], [1, -1, -.2], [-.1, .75, .6], [-.9, .3, 0], smooth(k, .1, .45), .2) } }
    if (n === 19 || n === 20) { mood = n === 19 ? 'stunned' : 'awkward'; ex.pale = n === 19 ? .5 : .85; ex.sweat = 1; ex.blink = n === 20 ? blinks(t, 1.3) : 0; const j = n === 20 ? .006 * sin(t * 40) : 0; hx += .04; hands = () => { tel(); to('left', [.16 + j, 1.20, .34], [1, -1, -.2], [-.35, .85, .1], [-.3, .1, -1], 1, .9) } }
    if (n === 21) { mood = 'stunned'; ex.pale = 1; ex.sad = .5; hx += .16 * smooth(k, .3, 1.5); lean = .07 * smooth(k, .3, 1.5); const q = 1 - smooth(k, 1.6, 2.4); hands = () => { to('right', mix([-.27, .98, .12], [-.155, 1.60, .070], q), [-1, -.9, .1], mix([0, -.95, .25], [.12, .86, -.35], q), mix([0, .3, 1], [.3, .2, 1], q), 1, .7); rest('left') } }
    if (n === 22) { mood = 'stunned'; ex.pale = 1; ex.blink = 0; lean = .16; hx += .20; hands = () => both((sd) => rest(sd)) }
    if (n === 23) { mood = 'scream'; ex.sad = .8; ex.blink = k > .5 ? .85 : 0; const q = smooth(k, -.05, .42); hx -= .22 * smooth(k, .5, .9); lean = .05; hands = () => both((sd, m) => to(sd, [.155 * m, 1.70, .05], [m, -.2, -.1], [-.38 * m, .92, .02], [m * .3, 0, -1], q, .3)) }
    sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('spine').rotation.y += turn * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz
    S.position.set(X0 + x, .009, Z0 + z); S.rotation.y = yaw; S.updateMatrixWorld(true); hands(); kFace(sem, ms, mood, w, t, ex); tels.visible = n >= 18 && n <= 21; S.updateMatrixWorld(true)
  }
  const tels = new T.Group(); { const m = new T.Mesh(new T.BoxGeometry(.074, .150, .009), new T.MeshStandardMaterial({ color: 0x15171b, roughness: .35 })); m.castShadow = true; tels.add(m); sb('rightHand').add(tels); tels.position.set(-.085, -.018, .018); tels.visible = false }
  const SJ = { 9: 8, 15: 14, 20: 19, 21: 20 }
  function stand(s, n, k) { S.visible = s.place === 'lot' || s.place === 'later'; if (!S.visible) return; if (n === 12) n = 14; if (n === 16 || n === 17) n = 18; const J = n === 15 ? .62 : .38; if (k < J && SJ[n]) { sact(s, SJ[n], s.since(SJ[n])); GS.save(); sact(s, n, k); GS.blend(smooth(k, 0, J)); S.updateMatrixWorld(true) } else sact(s, n, k) }
  // ---- 警察官
  function police(s, n, k) { cop.r.visible = s.place === 'lot' && n >= 12; if (!cop.r.visible) return; const t = s.t, w = voice(s, 'police'), at = n === 12 ? [-1.55, -1.0, PI * .72] : [-.95, 1.55, -PI / 2]; cop.place(X0 + at[0], Z0 + at[1], at[2]); cop.head(.03 + .05 * w.amp * sin(t * 6.5), .03 * sin(t * 1.7), 0, .03); cop.r.updateMatrixWorld(true)
    const arm = (sd) => { const m = sd === 'left' ? 1 : -1; cop.hand(sd, [.26 * m, .95, .07], [m, -.5, -.4], [.02 * m, -.97, .2], [0, .2, 1], .45) }; arm('left'); if (n >= 14) cop.hand('right', mix([-.26, .95, .07], [-.18, 1.22, .36], smooth(k + (n > 14 ? 1 : 0), .1, .5)), [-1, -1, -.1], [.1, .55, .8], [.95, .2, 0], .15); else arm('right')
    cop.face({ firm: .5, blink: blinks(t, 3.2, 1) }, w); cop.r.updateMatrixWorld(true) }
  const head = { M: Mi.bone('head'), K: kb('head'), S: sb('head'), P: cop.b('head') }, who = { S, P: cop.r }
  let belt = null; try { belt = MAN.belt?.(liveBelt, B, K) } catch (e) { console.log('belt ' + e.message) }
  return { Mi, K, S, head, who, people: () => [{ name: '水無瀬', group: Mi.group, root: Mi.S, at: () => head.M }, { name: '男(車)', group: K.group, root: K.actor, at: () => head.K }, { name: '男(立)', group: S, root: S, at: () => head.S }, { name: '警察', group: cop.r, root: cop.r, at: () => head.P }], solids: () => [['レンタカー', rent], ['黒い車', black]], pose(s) { const n = num(s.id), k = s.ct ?? 0, L = placeOf(n, s.name); mina(s, n, k); K.group.visible = L === 'road'; if (K.group.visible) { kact(s, n, k); belt?.fit() } stand(s, n, k); police(s, n, k) }, hide(v) { for (const q of v.no ?? []) if (who[q]) who[q].visible = false } }
}
