// DM-018 の演技。得田さん（car）、金森（van）、後ろの男（man・mob1）、後ろの女（lady・mob2）、水無瀬（mina・手は v7）。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { driverPlayer, belt } from '../cpp_avatar/mobs/driver.mjs'
import { tokudaPlayer } from '../cpp_avatar/tokuda/player.mjs'
import { minase } from '../cpp_avatar/minase.mjs'
import { kanamori } from '../oneway3d/cast.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { smooth, nudge, glide } from '../cpp_avatar/glide.mjs'
import { ease as E } from '../aori3d/motion.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11), M = '../cpp_avatar/mobs/out/', HK = [-.44, .72, .02]
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { car, man, lady, mina, van }) {
  const [tg, m1, m2, Mi, K] = await Promise.all([load('../cpp_avatar/tokuda/out/tokuda_v1.vrm'), load(M + 'mob1_v1.vrm'), load(M + 'mob2_v1.vrm'), minase(mina), kanamori(van.rig.car)]); prep(tg.scene)
  // ---- 得田さん
  const P = tokudaPlayer(tg), S = tg.scene, W = car.getObjectByName('World'), tb = (n) => P.vrm.humanoid.getRawBoneNode(n); W.add(S); W.add(belt(W.userData, 2, { width: .042, strap: [[-.32, .538, -.166], [-.204, .504, -.056], [-.151, .516, .07], [-.123, .482, .16], [-.081, .405, .217], [-.038, .345, .256], [.062, .257, .27], [.139, .208, .281], [.18, .158, .205], [.22, .064, .08], [.247, .028, .022]], lap: [[-.21, .015, .018], [-.191, .139, .141], [-.149, .228, .211], [-.07, .258, .254], [.05, .258, .257], [.138, .229, .227], [.19, .103, .135], [.247, .028, .022]] }))
  const seat = (g, c) => { const k = c.getObjectByName('World'), d = driverPlayer(g, k.userData); prep(d.group); k.add(d.group); return d }, A = seat(m1, man), L = seat(m2, lady), GT = glide(S)
  function act(s, n, k) {
    const { t } = s, v = s.mouth.tokuda ?? REST, a = v.amp, e = { happy: .62 * (1 - .5 * a) }; for (const q of VOW) e[q] = (v.w[q] ?? 0) * .85; let hx = .02 * sin(t * 2.3) + .08 * nudge(k), hy = .06 * sin(t * 1.4), hz = .04 * sin(t * 1.9); for (const q of Object.keys(P.props)) P.attach(q)
    if (n >= 4 && n <= 6) { hy += .45; hx += .09 * sin(k * 3.4) ** 2; e.smilingEyes = .4 } if (n === 8) { hy += .62; hz += .10 + .04 * sin(k * 3); hx -= .04; e.smilingEyes = .55; e.surprised = .15 } if (n === 7 || n === 9 || n === 10) { hy += .55; hz += .08 } if (n >= 22) { hz += .12; hy -= .18; e.happy = .1; e.sad = .35; e.angry = .15; hx += .05 * sin(k * 3) }
    P.seek('Drive', .5 + (t % 2) * .5, e); tb('head').rotation.x += hx; tb('head').rotation.y += hy * .7; tb('neck').rotation.y += hy * .3; tb('head').rotation.z += hz; S.updateWorldMatrix(true, true)
    const O = [-.377, .619, .046], hand = (sd, d, pole, dir, th, bend) => reach({ getObjectByName: (q) => tb(q) }, W, sd, [O[0] + d[0], O[1] + d[1], O[2] + d[2]], pole, dir, th, bend), b = .5 - .5 * cos(k * 9)
    if (n >= 4 && n <= 6) hand('left', [.13 + .05 * b, .60, .30], [1, -1, -.2], [.35 + .35 * b, .80, .35], [-.2, .6, -.8], .12); if (n === 24) hand('left', [.10, .47, .27], [1, -1, -.1], [-.72, .62, .25], [0, 1, .3], .2)
  }
  function tokuda(s) { const n = parseInt(s.id), k = s.ct ?? 0; if (k < .5 && [4, 7, 24].includes(n)) { act(s, n === 4 ? 1 : n === 24 ? 23 : 6, 2 + k); GT.save(); act(s, n, k); GT.blend(smooth(k, 0, .5)); S.updateWorldMatrix(true, true) } else act(s, n, k) }
  // ---- 金森
  const kb = (n) => K.actor.getObjectByName(n), rest = [], mk = mouths(K.actor), GK = glide(K.actor), Fm = K.group.parent; prep(K.actor); K.actor.traverse((o) => { if (o.isBone) rest.push([o, o.quaternion.clone()]) })
  function kact(s, n, k) {
    const { t } = s, v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of rest) o.quaternion.copy(q); let mood = n <= 14 ? 'angry' : n <= 18 ? 'crazy' : n === 19 ? (k < .95 ? 'crazy' : 'stunned') : n >= 23 ? 'angry' : 'awkward', hx = .03 + .05 * a * sin(t * 9) + .10 * nudge(k), hy = .03 * sin(t * 3), hz = .03 * sin(t * 4), lean = 0
    if (n === 13) { lean = .10 * smooth(k, 0, .3); hz += .05 * sin(t * 6) } if (n === 15 || n === 16) { lean = .08; hz += .08 * sin(k * 5) } if (n === 19) { lean = .09 * (1 - smooth(k, .9, 1.2)); hy += k > .9 ? .5 * sin((k - .9) * 4) * smooth(k, .9, 1.1) : 0 } if (n === 23) { hy += .42 * sin(k * 3.6); lean = .05 } if (n >= 20 && n <= 22) { hy += .4 * sin(t * 2.2) }
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .4; kb('head').rotation.x += hx; kb('head').rotation.y += .66 * hy; kb('head').rotation.z += hz; kb('neck').rotation.y += .34 * hy; K.actor.updateMatrixWorld(true)
    const hand = (sd, d, pole, dir, th, bend) => reach(K.actor, Fm, sd, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend)
    if (n === 13) hand('left', [.20, .44 + .03 * sin(t * 13), .34], [1, -1, -.2], [.05, .92, .38], [.3, .1, -1], .5); if (n === 15) hand('right', [-.24 - .05 * sin(k * 7), .46, .32], [-1, -1, -.2], [-.35 - .25 * sin(k * 7), .85, .35], [.2, .1, -1], .12); if (n === 23) for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.21 * m, .43 + .02 * sin(t * 8), .32], [m, -1, -.2], [.30 * m, .85, .4], [m * .3, .2, -1], .12)
    kFace(K.vrm.expressionManager, mk, mood, v, t, {})
  }
  function kana(s) { const n = parseInt(s.id), k = s.ct ?? 0; if (k < .4 && [13, 15, 19, 23].includes(n)) { kact(s, 12, 2 + k); GK.save(); kact(s, n, k); GK.blend(smooth(k, 0, .4)); K.actor.updateMatrixWorld(true) } else kact(s, n, k) }
  function drive(d, v, s, e0, look, i) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const q of VOW) e[q] = (v.w[q] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  return { S, K, A, L, Mi, pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, m = s.mouth, j = m.otoko?.amp ?? 0, q = m.onna?.amp ?? 0; if (car.visible) tokuda(s); if (van.root.visible) kana(s)
    if (man.visible) drive(A, m.otoko ?? REST, s, { angry: .55, troubled: .4, surprised: .4 * j }, [-.04 + .08 * nudge(k) + .02 * sin(t * 5), .10 * sin(k * 4), .03 * sin(t * 4)], 0)
    if (lady.visible) drive(L, m.onna ?? REST, s, n === 16 ? { surprised: .95, troubled: .3, blink: 0 } : { troubled: .75, surprised: .35 * q }, [n === 16 ? .16 * nudge(k) - .05 : -.03 + .06 * nudge(k), n === 9 ? .10 : .05 * sin(t * 2), .03 * sin(t * 3)], .8)
    if (mina.visible) { const w = m.minase ?? REST; Mi.pose({ t, k, voice: w, look: [-.10 - .05 * smooth(k, 0, .4) + .04 * nudge(k - .1), .05 * sin(t * 1.6), .07 * smooth(k, .1, .6)], face: { happy: .55, surprised: .35 * (1 - smooth(k, .5, 1)), blink: 0 } }) }
  }, hide(v) { S.visible = !v.me; if (v.no) for (const o of v.no) ({ car, man, lady, mina, van: van.root }[o].visible = false) } }
}
