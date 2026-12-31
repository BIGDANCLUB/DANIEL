// DM-024 の演技。着物のキララ（立ち／運転席）と、着物の水無瀬（立ち／歩き）。子どもは後ろすがただけ。
import * as T from 'three'
import { kimonoKirara } from '../cpp_avatar/kimono_kirara/kimono.mjs'
import { kimonoMinase } from '../cpp_avatar/kimono_minase/kimono.mjs'
import { plan } from '../omairi3d/gait.mjs'
import { seatbelt } from '../dm006/film/props.mjs'
import { smooth, nudge } from '../cpp_avatar/glide.mjs'
import { SX, HIT } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11)
export const KS = [SX + .15, 20.0], MS = [SX + 1.25, 18.75], KL = [-16.4, -1.45], ML = [-17.9, -2.55], ME = [-18.7, -.95], TORII = [12.6, 17.3], TURN = [-13.2, -4.2]
export async function createActors({ root, wagon, rig, props, child }) {
  const [K, M] = await Promise.all([kimonoKirara(), kimonoMinase()]), belt = seatbelt(rig.car.userData); rig.car.add(belt); root.add(M.actor); M.bag(true)
  for (const a of [K.actor, M.actor]) a.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = true } })
  const say = (v, f, g = .9) => { const e = { ...f }; for (const q of VOW) e[q] = min(1, (f[q] ?? 0) + (v.w[q] ?? 0) * g); return e }
  const flow = (list, n, k, T0 = .5) => { let i = 0; while (i + 1 < list.length && list[i + 1][0] <= n) i++; const now = list[i]; return [i ? list[i - 1][1] : now[1], now[1], now[0] === n ? min(1, max(0, (k - (now[2] ?? 0)) / T0)) : 1] }
  // 頭・首・胸の向きを足してから、布を合わせ直す
  const turn = (a, h, b = [0, 0, 0]) => { const H = a.bone('head'), N = a.bone('neck'), C = a.bone('chest'); H.rotation.x += h[0] * .7; N.rotation.x += h[0] * .3; H.rotation.y += h[1] * .65; N.rotation.y += h[1] * .35; H.rotation.z += h[2]; C.rotation.x += b[0]; C.rotation.y += b[1]; C.rotation.z += b[2] }
  // キララの口：目・まゆの表情とは別に、口の部品だけへ声の形を入れる（「びっくり」の時も、口がちゃんと開く）
  const lips = []; K.actor.traverse((o) => { if (o.morphTargetDictionary?.aa != null) lips.push(o) })
  function talk(v, mood) { const a = v.amp, w = { rant: mood === 'mad' ? .70 * a : mood === 'cry' ? .62 * a : mood === 'scream' ? .30 + .60 * a : 0, angry: mood === 'mad' ? 1 - a : 0, happy: mood === 'glad' ? .9 - .35 * a : 0, sad: mood === 'cry' ? .7 * (1 - a) : 0 }; for (const q of VOW) w[q] = (v.w[q] ?? 0) * (mood === 'mad' ? .56 : mood === 'cry' ? .62 : mood === 'scream' ? .7 : .95); for (const o of lips) for (const [k, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = w[k] ?? 0 }
  function kirara(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, v = s.mouth.kirara ?? REST, a = v.amp, drive = (n >= 5 && n <= 20)
    K.actor.visible = n !== 6 && n !== 10; belt.visible = drive; const par = drive ? rig.car : root; if (K.actor.parent !== par) { par.add(K.actor); K.actor.position.set(0, 0, 0); K.actor.rotation.set(0, 0, 0) }
    let h = [.03 * a * sin(t * 9), .05 * sin(t * 1.9), .03 * sin(t * 2.6)], b = [.02 * a, 0, 0], f = {}, mad = false; const bl = blinks(t, 3.1, .3)
    const F = { glad: { happy: 1 - .2 * a, surprised: .22, blink: bl }, smug: { happy: .45, angry: .25 * (1 - a), blink: bl }, mad: { angry: .9 * (1 - a), rant: .75 * a, blink: bl }, panic: { surprised: .85, sad: .35 }, scream: { surprised: 1 - .35 * a, rant: .45 * a, sad: .55, aa: .25 + .55 * a }, sulk: { angry: .85 * (1 - a), rant: .8 * a, sad: .25, blink: bl } }
    if (!drive) {
      const early = n <= 4, [x, z] = early ? KS : KL; let yaw = early ? PI : PI + .35
      const [p, q, u] = early ? flow([[1, 'selfie'], [2, 'stand', .05], [3, 'hips']], n, k) : flow([[21, 'stand'], [22, 'raise', .05], [23, 'stand', .1], [24, 'fold', -.25]], n, k, .42); f = F.glad
      if (n === 1) { h[2] += .10 * sin(k * 3); b[2] = .03 * sin(k * 3); if (k > 1.35) f = { ...f, blinkLeft: smooth(k, 1.35, 1.45) } }
      if (n >= 2 && early) { yaw -= .55 * (n === 2 ? smooth(k, .3, .8) : 1); f = F.smug; h[0] -= .06; if (n === 3) h[2] += .08 * sin(k * 4) }
      if (n === 21) { f = F.panic; h[1] += .45; h[0] += .12 }
      if (n === 22) { f = F.panic; h[0] -= .10; h[1] += .18 * sin(k * 12) * (1 - smooth(k, .4, 1)) }
      if (n === 23) { f = { sad: .7, angry: .2, blink: bl }; h[0] += .16 * smooth(k, .2, .7) }
      if (n === 24) { f = F.sulk; const w = smooth(k, .9, 1.3); h[0] -= .12 * a; h[1] += -.5 * w; h[2] += .06 * w; b[0] -= .04 * a }
      K.blend(p, q, u, say(v, f, f === F.mad || f === F.sulk ? .55 : .9)); K.actor.position.set(x, 0, z); K.actor.rotation.y = yaw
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
      if (n >= 16 && n <= 18) { h[1] += -1.05; b[1] = -.28; h[0] -= .05; if (n === 18) h[1] += .95 * smooth(k, .75, 1.05) }
      if (n === 17) f = { angry: .7, sad: .4, blink: bl }; if (n === 19) { h[1] += -.4; f = F.sulk }
      if (n === 20) { f = F.sulk; h[1] += -.52; b[1] = -.20; h[0] += .02 }
      K.blend(p, q, u, say(v, f, f === F.mad || f === F.sulk ? .55 : .9))
    }
    talk(v, n === 14 ? 'scream' : [1, 2, 3, 5, 11].includes(n) ? 'glad' : [9, 12, 20, 22, 23].includes(n) ? 'cry' : n === 13 ? '' : 'mad'); turn(K, h, b); K.refit(); K.actor.updateMatrixWorld(true)
  }
  function minase(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, v = s.mouth.minase ?? REST, a = v.amp; M.actor.visible = [2, 3, 4, 5, 6, 10].includes(n) || n >= 15
    if (!M.actor.visible) return
    let x = 0, z = 0, yaw = 0, P = null, seq = null, h = [.02 * sin(t * 1.7) + .03 * a * sin(t * 7), .04 * sin(t * 1.6), .02 * sin(t * 2.2)], f = { blink: blinks(t, 3.7) }; const e2 = s.since(2)
    if (n <= 5) { yaw = -.72; const D = 1.25; P = plan(e2, -.75, D, .95, .36); x = MS[0] - sin(yaw) * (D - P.d); z = MS[1] - cos(yaw) * (D - P.d); f = { ...f, ...(n === 2 ? { surprised: .55 } : n === 4 ? { worried: .75 } : n === 5 ? { sad: .35 } : { surprised: .25 }) }; if (n === 4) h[0] += .34 * smooth(k, .0, .35) - .30 * smooth(k, .75, 1.1); if (n === 3) h[2] += .05 }
    else if (n === 6) { yaw = PI; P = plan(k, -.9, 4.6, .98, .38); x = SX + .55; z = 16.6 - P.d; f = { ...f, happy: .6 }; h[1] += .12 * sin(k * 1.8) }
    else if (n === 10) { [x, z] = TORII; yaw = PI; seq = k < .95 ? ['stand', 'bow', smooth(k, 0, .45)] : ['bow', 'stand', min(1, (k - .95) / .5)]; f = { happy: .7, blink: k < 1.1 ? 1 : f.blink }; if (k > 1.3) h[0] -= .10 * smooth(k, 1.3, 1.7) }
    else if (n === 15) { const q = smooth(k, 0, .62); [x, z] = TURN; yaw = PI * .6 - 1.75 * q; seq = ['stand', 'cover', smooth(k, -.05, .72)]; f = { surprised: .95 } }
    else { [x, z] = n >= 22 ? ME : ML; yaw = n >= 22 ? 1.80 : .52; const mood = { 16: { surprised: .4 }, 17: { angry: .35, press: .3, blink: .32 }, 18: { angry: .3, blink: .35 }, 19: { sad: .6, worried: .4, blink: smooth(k, .1, .4) * (1 - smooth(k, 1.0, 1.3)) }, 20: { worried: .8 }, 21: { sad: .2, blink: f.blink }, 22: { blink: f.blink }, 23: { smile: .3, angry: .15, blink: f.blink }, 24: { worried: .5, blink: .3 } }[n] ?? {}; f = mood
      if (n === 17) h[2] += .07; if (n === 19) { h[0] += .20 * smooth(k, .2, .7); h[1] += .10 * sin(k * 5) } if (n === 21) { seq = ['stand', 'point', min(1, k / .45)]; yaw -= .55 * smooth(k, 0, .4) } if (n === 23) h[0] += .10 * nudge(k); if (n === 24) { h[2] += .08; h[0] += .06 } }
    if (P) M.walk(P, say(v, f)); else M.blend(...(seq ?? ['stand', 'stand', 0]), say(v, f)); turn(M, h, [.012 * sin(t * 1.9), 0, 0]); M.drape(); M.actor.position.set(x, 0, z); M.actor.rotation.y = yaw; M.actor.updateMatrixWorld(true)
  }
  const head = { K: K.bone('head'), M: M.bone('head') }, who = { K: K.actor, M: M.actor }
  return { head, who, K, M, pose(s) { kirara(s); minase(s) }, hide(v) { for (const q of v.no ?? []) who[q].visible = false }, light({ t }) { const L = M.light, y = M.actor.rotation.y; L.uKeyD.value.set(-.45, .85, .85).applyAxisAngle(new T.Vector3(0, 1, 0), y).normalize(); if (L.uTime) L.uTime.value = t } }
}
