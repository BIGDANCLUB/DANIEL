// DM-024 の演技。着物のキララ（立ち／運転席）と、着物の水無瀬（立ち／歩き）。子どもは後ろすがただけ。
import * as T from 'three'
import { kimonoKirara } from '../cpp_avatar/kimono_kirara/kimono.mjs'
import { kimonoMinase } from '../cpp_avatar/kimono_minase/kimono.mjs'
import { plan, legs } from '../omairi3d/gait.mjs'
import { shrine } from '../cpp_avatar/shrine/player.mjs'
import { seatbelt } from '../dm006/film/props.mjs'
import { smooth, nudge } from '../cpp_avatar/glide.mjs'
import { SX, HIT } from './stage.mjs'
const { sin, cos, PI, abs, min, max, atan2 } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11)
export const KS = [SX + .15, 19.6], MS = [SX + .15, 12.6], MY = .30, KL = [-16.4, -1.45], PL = [-17.0, -3.45], OUT = (n) => n === 16 || n === 18 || n === 19 || n >= 21, TORII = [12.6, 17.3], TURN = [-11.6, -5.4]
const TWIRL = 1.22
export async function createActors({ root, wagon, rig, props, child }) {
  const [K, M, R] = await Promise.all([kimonoKirara(), kimonoMinase(), shrine('priest')]), belt = seatbelt(rig.car.userData); rig.car.add(belt); root.add(M.actor, R.actor); R.pose('stand', {}, false); R.walk = legs(R.actor, R.bone); M.bag(true)
  for (const a of [K.actor, M.actor, R.actor]) a.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = true; if (a === R.actor) for (const m of [o.material].flat()) m.toneMapped = false } })
  const say = (v, f, g = .9) => { const e = { ...f }; for (const q of VOW) e[q] = min(1, (f[q] ?? 0) + (v.w[q] ?? 0) * g); return e }
  const flow = (list, n, k, T0 = .5) => { let i = 0; while (i + 1 < list.length && list[i + 1][0] <= n) i++; const now = list[i]; return [i ? list[i - 1][1] : now[1], now[1], now[0] === n ? min(1, max(0, (k - (now[2] ?? 0)) / T0)) : 1] }
  // 頭・首・胸の向きを足してから、布を合わせ直す
  const turn = (a, h, b = [0, 0, 0]) => { const H = a.bone('head'), N = a.bone('neck'), C = a.bone('chest'); H.rotation.x += h[0] * .7; N.rotation.x += h[0] * .3; H.rotation.y += h[1] * .65; N.rotation.y += h[1] * .35; H.rotation.z += h[2]; C.rotation.x += b[0]; C.rotation.y += b[1]; C.rotation.z += b[2] }
  // キララの口：目・まゆの表情とは別に、口の部品だけへ声の形を入れる（「びっくり」の時も、口がちゃんと開く）
  const steps = legs(K.actor, K.bone), lips = []; K.actor.traverse((o) => { if (o.morphTargetDictionary?.aa != null) lips.push(o) })
  function talk(v, mood) { const a = v.amp, w = { rant: mood === 'mad' ? .70 * a : mood === 'cry' ? .62 * a : mood === 'scream' ? .30 + .60 * a : 0, angry: mood === 'mad' ? 1 - a : 0, happy: mood === 'glad' ? .9 - .35 * a : 0, sad: mood === 'cry' ? .7 * (1 - a) : 0 }; for (const q of VOW) w[q] = (v.w[q] ?? 0) * (mood === 'mad' ? .56 : mood === 'cry' ? .62 : mood === 'scream' ? .7 : .95); for (const o of lips) for (const [k, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = w[k] ?? 0 }
  function kirara(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, v = s.mouth.kirara ?? REST, a = v.amp, drive = n >= 5 && !OUT(n)
    K.actor.visible = n !== 10; belt.visible = drive; const par = drive ? rig.car : root; if (K.actor.parent !== par) { par.add(K.actor); K.actor.position.set(0, 0, 0); K.actor.rotation.set(0, 0, 0) }
    let h = [.03 * a * sin(t * 9), .05 * sin(t * 1.9), .03 * sin(t * 2.6)], b = [.02 * a, 0, 0], f = {}, mad = false; const bl = blinks(t, 3.1, .3)
    const F = { glad: { happy: 1 - .2 * a, surprised: .22, blink: bl }, smug: { happy: .45, angry: .25 * (1 - a), blink: bl }, mad: { angry: .9 * (1 - a), rant: .75 * a, blink: bl }, panic: { surprised: .85, sad: .35 }, scream: { surprised: 1 - .35 * a, rant: .45 * a, sad: .55, aa: .25 + .55 * a }, sulk: { angry: .85 * (1 - a), rant: .8 * a, sad: .25, blink: bl } }
    if (!drive) {
      const early = n <= 4, [x, z0] = early ? KS : KL; let z = z0, yaw = early ? PI : PI + .35, spin = 0, walk = false
      let [p, q, u] = early ? ['stand', 'selfie', smooth(k, .0, .55)] : [...({ 25: ['stand', 'stand'], 16: ['stand', 'point'], 26: ['point', 'hips'], 27: ['hips', 'point'], 28: ['point', 'hips'], 18: ['hips', 'fold'], 29: ['hips', 'point'], 30: ['fold', 'hips'], 22: ['hips', 'raise'], 19: ['stand', 'fold'], 24: ['stand', 'fold'] }[n] ?? ['stand', 'stand']), min(1, max(0, k + (n === 24 ? .25 : 0)) / .45)]; f = F.glad
      if (n === 1) {   // 自撮り → 両手を広げて、くるっと1回転
        h[2] += .12 * sin(k * 4.2); b[2] = .05 * sin(k * 4.2); h[1] += .10 * sin(k * 3.1); if (k > .75 && k < 1.2) f = { ...f, blinkLeft: smooth(k, .75, .85) * (1 - smooth(k, 1.08, 1.18)) }
        if (k > TWIRL - .15) { const e = k - TWIRL; if (e < .55) [p, q, u] = ['selfie', 'raise', max(0, e + .15) / .75 * .85]; else [p, q, u] = ['raise', 'hips', .15 + .85 * smooth(e, .95, 1.55)]; spin = smooth(e, .02, 1.42); yaw += 2 * PI * spin; b[2] = .07 * sin(PI * spin); h = [.02, .30 * sin(PI * 2 * spin), .10 * sin(PI * spin)] } }
      if (n === 2) { walk = true; yaw = .06; f = F.smug; h[0] -= .05; h[1] += -.30 * smooth(k, .5, .9) }
      if (n === 3 || n === 4) { [p, q, u] = ['selfie', 'selfie', 0]; h[2] += .1 * sin(t * 3) }
      if (n === 16) { f = F.mad; h[2] += .05 * sin(k * 9); h[1] += .10 * sin(k * 6); b[0] += .10 * smooth(k, .1, .4) }
      if (n === 26) { f = { angry: .85, blink: bl }; h[2] += .10; h[0] -= .05 }
      if (n === 27) { f = F.mad; b[0] += .14 * smooth(k, 0, .35); h[1] += .14 * sin(k * 7); h[0] += .04 * sin(k * 11) }
      if (n === 28) { f = k < .9 ? { angry: .6, blink: bl } : { surprised: .85 }; h[1] += .25 * smooth(k, .9, 1.2) }
      if (n === 18) { f = F.sulk; h[1] += .62 * smooth(k, .05, .4); h[0] -= .10 }
      if (n === 29) { f = F.mad; h[1] += .12 * sin(k * 8); b[0] += .10 }
      if (n === 30) { f = { angry: .5, sad: .4, blink: bl }; h[1] += .30 }
      if (n === 22) { f = F.panic; h[0] -= .10; h[1] += .18 * sin(k * 12) * (1 - smooth(k, .4, 1)) }
      if (n === 23) { f = { sad: .7, relaxed: .55, blink: bl }; h[0] += .22 * smooth(k, .2, .7) }
      if (n === 24) { f = F.sulk; const w = smooth(k, .9, 1.3); h[0] -= .12 * a; h[1] += -.5 * w; h[2] += .06 * w; b[0] -= .04 * a }
      if (walk) { const P = K.walk(k, -.12, 1.85, 1.15, say(v, f, .9)); z = z0 + P.d } else { K.blend(p, q, u, say(v, f, f === F.mad || f === F.sulk ? .55 : .9)); if (spin > 0 && spin < 1) steps.turn(spin * 2 % 1) } K.actor.position.set(x, spin > 0 && spin < 1 ? .012 * abs(sin(spin * PI * 4)) : 0, z); K.actor.rotation.y = yaw
    } else {
      const [p, q, u] = flow([[5, 'drive'], [7, 'drive'], [8, 'lean', .05], [9, 'drive', .4], [12, 'lean', .1], [14, 'drive', 0], [16, 'lean', 0], [18, 'drive', .1]], n, k, .45); f = F.mad
      if (n === 5) { f = F.glad; h[2] += .09 * sin(k * 4.4); h[1] += .16 * smooth(k, .1, .5) }
      if (n === 7) { const w = sin(k * 9) * (1 - smooth(k, 1.1, 1.6)); h[0] += .26; h[1] += -.22 + .10 * w; b[1] = .10 * w; b[2] = .05 * w }
      if (n === 8) { h[1] += -.35 * smooth(k, .5, .9); b[2] = .06 * sin(k * 7) }
      if (n === 9) { f = k < .7 ? F.mad : F.panic; h[0] += .20 * (1 - smooth(k, .7, 1.0)) }
      if (n === 11) { f = F.glad; h[1] += -.25 * smooth(k, 0, .4) }
      if (n === 12) { f = F.panic; h[0] += .30 * smooth(k, .1, .45) - .22 * smooth(k, .8, 1.1); h[1] += .20 * sin(k * 5) }
      if (n === 13) { f = { angry: .5, happy: .35 * a, blink: smooth(k, .15, .3) }; h[0] += .06 }
      if (n === 14) { f = F.scream; const e = k - HIT; h[0] += -.16 * smooth(k, 0, .25) + (e > 0 ? .42 * Math.exp(-e * 5) : 0); b[0] += -.05 + (e > 0 ? .16 * Math.exp(-e * 6) : 0); h[1] += .10 * sin(k * 15) * (e < 0) }
      if (n >= 16 && n <= 18) { h[1] += n === 16 ? -.62 + .30 * sin(k * 4) * (1 - smooth(k, 1.2, 1.6)) : -.42; b[1] = -.16; h[0] += n === 18 ? .20 * smooth(k, 0, .3) : -.02 }
      if (n === 17) f = { angry: .7, sad: .4, blink: bl }; if (n === 19) { h[1] += -.4; f = F.sulk }
      if (n === 20) { f = F.sulk; h[1] += -.52; b[1] = -.20; h[0] += .02 }
      K.blend(p, q, u, say(v, f, f === F.mad || f === F.sulk ? .55 : .9))
    }
    talk(v, n === 14 ? 'scream' : [1, 2, 3, 4, 5, 11].includes(n) ? 'glad' : [9, 12, 20, 22, 23].includes(n) ? 'cry' : n === 13 ? '' : 'mad'); turn(K, h, b); K.refit(); K.actor.updateMatrixWorld(true)
  }
  function minase(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, v = s.mouth.minase ?? REST, a = v.amp, away = OUT(n) || n === 15 || n === 17; M.actor.visible = [1, 2, 3, 4, 5, 6, 10].includes(n) || away
    if (!M.actor.visible) return
    let x = 0, z = 0, yaw = 0, P = null, seq = null, h = [.02 * sin(t * 1.7) + .03 * a * sin(t * 7), .04 * sin(t * 1.6), .02 * sin(t * 2.2)], f = { blink: blinks(t, 3.7) }; const e3 = s.since(3), e4 = s.since(4)
    if (n <= 5) {   // 着物を見せる：そでを広げて、体を小さくゆらす → 遠くのキララに気づく
      [x, z] = MS; yaw = MY; const w = smooth(e4, -.15, .35); f = { ...f, happy: .75 }
      seq = n === 4 && e4 > -.02 ? ['spread', 'stand', min(1, max(0, e4) / .7)] : ['stand', 'spread', min(1, max(0, e3 + .1) / .8) * .62]; if (n === 4) seq = ['stand', 'spread', .62 * (1 - smooth(e4, 0, .7))]
      yaw += .10 * sin(e3 * 2.3) * (1 - w); h[0] += .16 * smooth(e3, .1, .6) * (1 - smooth(e3, 1.2, 1.7)); h[1] += .30 * sin(e3 * 2.3) * (1 - w) - .16 * w; h[2] += .06 * sin(e3 * 2.3) * (1 - w) }
    else if (n === 6) { yaw = PI; P = plan(k, -.9, 4.6, .98, .38); x = SX + .75; z = 11.6 - P.d; f = { ...f, surprised: .5 * (1 - smooth(k, .9, 1.4)), worried: .6 * smooth(k, .9, 1.4) }; h[1] += .62 * smooth(k, .0, .3) * (1 - smooth(k, .95, 1.4)) }
    else if (n === 10) { [x, z] = TORII; yaw = PI; seq = k < .95 ? ['stand', 'bow', smooth(k, 0, .45)] : ['bow', 'stand', min(1, (k - .95) / .5)]; f = { happy: .7, blink: k < 1.1 ? 1 : f.blink }; if (k > 1.3) h[0] -= .10 * smooth(k, 1.3, 1.7) }
    else if (n === 15) { const q = smooth(k, 0, .78); [x, z] = TURN; yaw = 2.0 - 2.8 * q; seq = ['stand', 'cover', smooth(k, -.05, .88)]; f = { surprised: .95 } }
    else {   // 参道のわきから、遠くに見ているだけ。話しかけない
      [x, z] = TURN; yaw = -.80; f = { 16: { surprised: .5 }, 17: { worried: .75, blink: f.blink }, 18: { worried: .5, blink: .25 }, 19: { closedSmile: .3, relaxed: .4, blink: smooth(k, .25, .5) * (1 - smooth(k, 1.05, 1.3)) }, 20: { worried: .8 }, 21: { worried: .7, blink: f.blink } }[n] ?? { worried: .5, blink: .32 }
      if (n === 29) { seq = ['stand', 'cover', smooth(k, .0, .6)]; h[2] += .09; h[0] -= .05; f = { worried: .8, surprised: .25, blink: f.blink } } if (n === 19) { h[0] += .16 * smooth(k, .2, .7) - .14 * smooth(k, 1.1, 1.6); h[1] += .08 * sin(k * 3) } if (n === 21) { seq = ['stand', 'fold', smooth(k, 0, .6)]; h[2] += .09; h[0] += .04 }
      if (n === 24 || n === 22 || n === 30) { yaw = -.80 - 1.15 * (n === 24 ? smooth(k, .55, 1.25) : 0); h[1] += n === 24 ? .85 * smooth(k, .5, 1.1) : 0; seq = ['fold', 'fold', 0]; if (n === 24) h[2] += .06 } }
    if (P) M.walk(P, say(v, f)); else M.blend(...(seq ?? ['stand', 'stand', 0]), say(v, f)); turn(M, h, [.012 * sin(t * 1.9), 0, 0]); M.drape(); M.actor.position.set(x, 0, z); M.actor.rotation.y = yaw; M.actor.updateMatrixWorld(true)
  }
  // 神主：かけ寄る → おだやかに話す。さわらない・どならない
  function priest(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, v = s.mouth.priest ?? REST, a = v.amp; R.actor.visible = OUT(n); if (!R.actor.visible) return
    const g = s.since(25), P = plan(g, -.55, 3.1, 2.0, .62), bl = blinks(t, 3.4, .7); let yaw = atan2(KL[0] - PL[0], KL[1] - PL[1]), [x, z] = PL, h = [.04 * a * sin(t * 7), .04 * sin(t * 1.5), .02 * sin(t * 2)], f = { sad: .35, blink: bl }, seq = ['stand', 'stand', 1], lean = 0
    if (n === 25) { const q = smooth(g, P.end - .12, P.end + .45); z = PL[1] - .15 * (3.1 - P.d); x = PL[0] + (3.1 - P.d); yaw = -PI / 2 * .98 + (yaw + PI / 2 * .98) * q; f = { surprised: .6, sad: .3, blink: bl }; lean = .10 }
    if (n === 16) { f = { surprised: .55, sad: .3 }; lean = -.06 * smooth(k, .1, .5); h[0] -= .05 }
    if (n === 26) { f = { sad: .45, happy: .25, blink: bl }; seq = ['stand', 'spread', .55 * smooth(k, .1, .7)] ; h[1] += .25 * sin(k * 1.6) }
    if (n === 27) { f = { sad: .7, blink: bl }; seq = ['spread', 'stand', .45 + .55 * smooth(k, 0, .5)]; lean = -.07 }
    if (n === 28) { f = { angry: .30, blink: .10 }; lean = .10 * smooth(k, .1, .6); h[0] += .05 }
    if (n === 18 || n === 29) f = { sad: .5, blink: .35 }
    if (n === 30) { const q = smooth(k, 1.45, 1.95) * (1 - smooth(k, 3.0, 3.5)); f = { happy: .5, angry: .15, blink: q > .4 ? .8 : bl }; lean = .24 * q; h[0] += .10 * q }
    if (n === 22 || n === 19 || n === 24) f = { happy: .35, blink: bl }
    R.pose(seq[1], say(v, f, .85), false); if (seq[1] !== 'stand' || seq[2] < 1) { const B = []; R.actor.traverse((o) => { if (o.isBone) B.push([o, o.quaternion.clone()]) }); R.pose(seq[0], say(v, f, .85), false); for (const [o, q] of B) o.quaternion.slerp(q, seq[2]) }
    if (n === 25 && P.moving) R.walk.step(P, { arms: .7, height: .8 }); turn(R, h, [0, 0, 0]); R.bone('spine').rotation.x += lean * .7; R.bone('chest').rotation.x += lean * .5; R.actor.position.set(x, 0, z); R.actor.rotation.y = yaw; R.actor.updateMatrixWorld(true)
  }
  const head = { K: K.bone('head'), M: M.bone('head'), P: R.bone('head') }, who = { K: K.actor, M: M.actor, P: R.actor }
  return { head, who, K, M, boneP: (n) => R.bone(n), pose(s) { kirara(s); minase(s); priest(s) }, hide(v) { for (const q of v.no ?? []) who[q].visible = false }, light({ t }) { const L = M.light, y = M.actor.rotation.y; L.uKeyD.value.set(-.45, .85, .85).applyAxisAngle(new T.Vector3(0, 1, 0), y).normalize(); if (L.uTime) L.uTime.value = t } }
}
