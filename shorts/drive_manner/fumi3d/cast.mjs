// DM-021 の演技。金森（運転席）、係員（mob1 に制服と帽子）、後ろの男女。細かいふるえは使わない。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { driverPlayer } from '../cpp_avatar/mobs/driver.mjs'
import { kanamori } from '../oneway3d/cast.mjs'
import { person } from '../lot3d/cast.mjs'
import { cap } from '../burger3d/cast.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { smooth, nudge, glide, mix } from '../cpp_avatar/glide.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - smooth(abs(((t + o) % p) - p * .5), .02, .11), M = '../cpp_avatar/mobs/out/', HK = [-.44, .72, .02]
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export const STAFF = { '^06.*Hair': [4.2, 4.3, 4.6], '^07.*Crown': [4.4, 4.5, 4.6], '^07.*Grey': [1.5, 1.5, 1.5], '^04': null, '^0[9].*(Tailoring|Two sided)': [.42, .60, .95], '^1[01].*(Tailoring|Two sided)': [.42, .60, .95] }
const FG = ['IndexProximal', 'IndexIntermediate', 'MiddleProximal', 'MiddleIntermediate', 'RingProximal']
export async function createActors(root, { van, man, lady, st }) {
  const [K, m1, m2, W] = await Promise.all([kanamori(van.rig.car), load(M + 'mob1_v1.vrm'), load(M + 'mob2_v1.vrm'), person('../cpp_avatar/mobs/out/mob1_v1.vrm', STAFF)])
  const seat = (g, c) => { const k = c.getObjectByName('World'), d = driverPlayer(g, k.userData); prep(d.group); k.add(d.group); return d }, A = seat(m1, man), L = seat(m2, lady)
  root.add(W.r); W.place(0, 0, 0); cap(W, 0x24406e, 0xf2b41c)
  // ---- 金森
  const kb = (n) => K.actor.getObjectByName(n), base = [], mk = mouths(K.actor), GK = glide(K.actor), Fm = K.group.parent, { Ticket, Invoice, Tablet } = st.props; prep(K.actor); K.actor.traverse((o) => { if (o.isBone) base.push([o, o.quaternion.clone()]) }); Fm.add(Ticket)
  const palm = (sd, q = new T.Vector3()) => { const w = new T.Vector3(); q.set(0, 0, 0); for (const f of FG) q.add(kb(sd + f).getWorldPosition(w)); return Fm.worldToLocal(q.divideScalar(FG.length)) }
  function kact(s, n, k) {
    const { t } = s, v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of base) o.quaternion.copy(q); const ex = {}
    let mood = 'angry', hx = .03 + .035 * a * sin(t * 6.5) + .07 * nudge(k) * (a ? 1 : .3), hy = .03 * sin(t * 1.9), hz = .025 * sin(t * 2.6), lean = 0, tilt = 0, turn = 0, hands = () => {}
    const hand = (sd, d, pole, dir, th, bend, pt) => reach(K.actor, Fm, sd, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }
    const wheel = { left: [.155, .455, .55], right: [-.155, .455, .55] }, go = (sd, d, dir, th, q, bend = .3, pt) => { const m = sd === 'left' ? 1 : -1; hand(sd, mix(wheel[sd], d, q), [m, -1, -.2], mix([-.1 * m, .5, .85], dir, q), mix([-.6 * m, .5, -.3], th, q), 1.1 + (bend - 1.1) * q, pt) }
    if (n === 1) { mood = k < 1.5 ? 'smug' : 'crazy'; const q = smooth(k, .15, .6), f = smooth(k, 1.05, 1.45), r = smooth(k, 2.1, 2.7); hy += .25 * q * (1 - r); hz += .07 * f; hands = () => go('left', mix([.10, .47, .33], [.33, .66, -.02], f), mix([-.15, .85, .4], [.25, .75, -.6], f), [.3, .1, -1], q * (1 - r), .35) }
    if (n === 2) { mood = 'crazy'; lean = .10 * smooth(k, .1, .6); hx -= .03; hz += .05 * sin(k * 3) }
    if (n === 3) { mood = 'crazy'; const q = smooth(k, .1, .55); hx -= .13 * q; hz += .06 * sin(k * 5); hands = () => go('left', [.25, .50 + .035 * abs(sin(k * 6)), .27], [.05, .95, .3], [.3, .1, -1], q, 1.2) }
    if (n === 4) { mood = 'smile'; hy += .18 * sin(k * 2.2); hz += .06 * sin(k * 3.6) }
    if (n === 5) { mood = 'angry'; lean = .09 * smooth(k, .1, .6); hands = () => go('left', [.16, .53 + .02 * sin(k * 7), .36], [-.05, .75, .65], [.4, .4, -.8], smooth(k, .1, .5), .25, true) }
    if (n === 6) { mood = 'smug'; lean = .06 }
    if (n === 7) { mood = 'crazy'; lean = .14 * smooth(k, .05, .5); hx -= .04 }
    if (n === 8) { mood = 'scream'; const q = smooth(k, 0, .16); lean = .20 * q; hx -= .04; ex.blink = 0 }
    if (n === 9) { mood = 'stunned'; hy -= .55 * smooth(k, .15, .65); hx -= .02; ex.blink = blinks(t, 2.2) }
    if (n === 10) { mood = 'awkward'; const q = smooth(k, .15, .7); hy += .95 * q; turn = .28 * q; hands = () => go('left', [.55, .42, -.02], [.6, .4, -.6], [0, 1, .3], q, .4) }
    if (n === 12) { mood = 'scream'; const q = smooth(k, 0, .5); hy += .95 - .5 * smooth(k, 1.1, 1.6); turn = .28; hands = () => go('left', mix([.55, .42, -.02], [.28, .49, .28], q), mix([.6, .4, -.6], [.5, .7, .4], q), mix([0, 1, .3], [.2, .7, -.6], q), 1, .2) }
    if (n === 13) { mood = 'stunned'; const q = smooth(k, .05, .45); hy += .42 * q; hx += .34 * q; lean = .10 * q; tilt = -.16 * q; hands = () => { if (s.name !== 'gap') go('left', [.31, .06 + .03 * sin(k * 5), .10 + .05 * sin(k * 3.6)], [-.3, -.95, .1], [0, .2, 1], q, .35); go('right', [-.02, .16, .34], [.5, -.6, .5], [0, 1, .2], q, .4) } }
    if (n === 14) { mood = 'awkward'; hy += .5 }
    if (n === 15) { mood = 'awkward'; hy += .5 }
    if (n === 16) { mood = 'angry'; const q = smooth(k, .05, .45), p = smooth(k, .80, 1.28); hy -= .70 * q; tilt = .05 * q + .17 * p; turn = -.16 * q; hands = () => { go('left', [.20, .44, .34], [-.3, .5, .8], [-.3, .8, 0], q, .8); hand('right', mix(mix(wheel.right, [-.40, .50, .30], q), [-.735, .575, .118], p), [-.4, -1, -.3], mix(mix([.1, .5, .85], [-.75, .45, .4], q), [-1, .02, 0], p), mix([.6, .5, -.3], [.1, 1, .1], q), 1.1 - .9 * q, p > .3) } }
    if (n === 17) { mood = 'stunned'; hy -= .70; turn = -.16; tilt = .22 - .16 * smooth(k, .3, .8); ex.blink = 0; const p = 1 - smooth(k, .25, .8); hands = () => hand('right', mix([-.36, .46, .30], [-.735, .575, .118], p), [-.4, -1, -.3], mix([-.5, .7, .4], [-1, .02, 0], p), [.1, 1, .1], .25, p > .5) }
    if (n === 18) { mood = 'scream'; hy -= .62; hands = () => both((sd, m) => go(sd, [.24 * m + .07 * sin(k * 8.5 + (m > 0 ? 0 : 1)), .52, .34], [.12 * m, .95, .28], [m * .3, .1, -1], smooth(k, 0, .35), .10)) }
    if (n === 19) { mood = 'stunned'; hy -= .66; hx -= .02; ex.blink = blinks(t, 2.4) }
    if (n === 20) { mood = 'awkward'; const q = smooth(k, .1, .6); hy += -.66 + 1.05 * q - .25 * smooth(k, 1.0, 1.4); hz += .05; hands = () => go('left', [.215, .56 + .012 * sin(k * 6), .13], [-.25, .95, .05], [.2, .1, -1], q, .3); ex.lookLeft = .5 * q }
    if (n === 21) { mood = 'awkward'; hy -= .5 * smooth(k, 0, .5); ex.lookRight = .5 }
    if (n === 22) { mood = 'stunned'; hy -= .66; hx -= .05; ex.blink = 0; ex.sad = .6 }
    if (n === 23) { mood = 'awkward'; hy -= .66; hx += .08; ex.sad = .7 }
    if (n === 24) { mood = 'scream'; ex.blink = 0; hy -= .10; const q = smooth(k, .05, .45); lean = -.05 * q; Invoice.visible = true; hands = () => both((sd, m) => go(sd, [.10 * m, .455, .40], [-.12 * m, .75, .6], [-.7 * m, .6, .1], q, .7)) }
    if (n === 25) { mood = 'tired'; const q = smooth(k, .05, .75); lean = .42 * q; hx += .30 * q; hy += .12 * q; ex.sad = .9; ex.blink = .5 * q }
    if (n === 26) { mood = 'tired'; const q = 1 - smooth(k, .5, 1.2); lean = .42 * q; hx += .30 * q; ex.sad = .8 }
    if (n === 27) { mood = 'scream'; ex.sad = .5; const q = smooth(k, .1, .5); hx -= .16 * q; hands = () => go('left', [.25, .55 + .03 * abs(sin(k * 5)), .26], [.05, .95, .25], [.3, .1, -1], q, 1.25) }
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .5; kb('spine').rotation.z += tilt * .6; kb('chest').rotation.z += tilt * .5; kb('spine').rotation.y += turn * .5; kb('chest').rotation.y += turn * .5; kb('head').rotation.x += hx; kb('head').rotation.y += .62 * hy; kb('head').rotation.z += hz - tilt * .5; kb('neck').rotation.y += .38 * hy; K.actor.updateMatrixWorld(true)
    hands(); kFace(K.vrm.expressionManager, mk, mood, v, t, ex); K.actor.updateMatrixWorld(true)
  }
  const JOIN = { 2: 1, 7: 5, 8: 7, 9: 8, 10: 9, 12: 10, 13: 12, 16: 13, 17: 16, 18: 17, 19: 18, 20: 19, 21: 20, 22: 21, 23: 22, 24: 23, 25: 24, 26: 25, 27: 26 }
  function kana(s) { const n = parseInt(s.id), k = s.ct ?? 0, J = n === 8 || n === 22 ? .16 : .45; if (k < J && JOIN[n]) { kact(s, JOIN[n], s.since(JOIN[n])); GK.save(); kact(s, n, k); GK.blend(smooth(k, 0, J)); K.actor.updateMatrixWorld(true) } else kact(s, n, k) }
  // 駐車券：左手からポイ。あとで、座席のすき間に見つかる
  const GAP = [-.135, .815, .135]
  function ticket(s, n, k) {
    Ticket.visible = n === 1 && k < 2.0 || n === 13; Ticket.scale.setScalar(1.55); if (!Ticket.visible) return; if (n === 13) { Ticket.position.set(...GAP); Ticket.rotation.set(-.55, .5, .45); return }
    const t0 = 1.32, p = palm('left'); if (k < t0) { Ticket.position.set(p.x - .02, p.y + .045, p.z + .03); Ticket.rotation.set(-.15, .1, .1) } else { const u = k - t0; Ticket.position.set(-.13 + .10 * u, 1.40 + 1.1 * u - 3.6 * u * u, .02 - 2.0 * u); Ticket.rotation.set(-6 * u, 2 * u, 5 * u) }
  }
  // ---- 係員：精算機の前側に立って、窓の金森と話す
  W.r.add(Tablet, Invoice); const SX = -2.60, SZ = -1.30, SY = PI - .60
  function staff(s, n, k) {
    const on = n >= 19 && n <= 26, t = s.t, v = s.mouth.staff ?? REST; W.r.visible = on; Tablet.visible = Invoice.visible = false; if (!on) return; W.place(SX, SZ, SY, .14); const nod = .06 * nudge(k) * (v.amp ? 1 : 0)
    W.head(.06 + nod + .025 * v.amp * sin(t * 6), .04 * sin(t * 1.5), .02 * sin(t * 1.2), .06)
    const tab = n <= 22, q = n === 19 ? smooth(k, .1, .6) : 1, big = n === 21 || n === 22 ? smooth(k + (n === 22 ? 2 : 0), .05, .5) : 0, give = n === 23 ? smooth(k, .1, .65) : n > 23 ? 1 : 0
    if (tab) { const y = 1.10 + .13 * q + .05 * big, z = .22 + .12 * q + .08 * big; for (const [sd, m] of [['left', 1], ['right', -1]]) W.hand(sd, [.158 * m, y - .085, z + .005], [m, -1, -.2], [-.30 * m, .45, .85], [-.5 * m, .8, -.1], .35); Tablet.visible = true; Tablet.position.set(0, y + .035, z + .055); Tablet.rotation.set(-.24, 0, 0) }
    else { W.hand('left', [.27, .95, .10], [1, -.6, -.5], [.02, -.95, .25], [0, .3, 1], .4); const g = n >= 24 ? 1 - smooth(k + (n > 24 ? 3 : 0), .1, .6) : give, y = .98 + .30 * g, z = .14 + .32 * g; W.hand('right', [-.16 - .08 * (1 - g), y, z], [-1, -1, -.2], [.05, .45, .9], [.8, .5, -.1], .5); if (n === 23) { Invoice.visible = true; Invoice.scale.setScalar(1.25); Invoice.position.set(-.09, y + .10, z + .10); Invoice.rotation.set(-.2, 0, .03) } }
    W.face({ happy: n === 26 ? .7 : .28, relaxed: .2, blink: blinks(t, 3.4) }, v, .85)
  }
  function drive(d, v, s, e0, look, i) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const q of VOW) e[q] = (v.w[q] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  const bill = Invoice.clone(); Fm.add(bill); bill.scale.setScalar(1.2)
  return { K, W, A, L, head: () => kb('head').getWorldPosition(new T.Vector3()), Tablet, Invoice, bill, ticket: Ticket, pose(s) {
    K.group.visible = true; const n = parseInt(s.id), k = s.ct ?? 0, m = s.mouth, o = m.otoko ?? REST, w = m.onna ?? REST, nd = .06 * nudge(k); kana(s); ticket(s, n, k); staff(s, n, k)
    bill.visible = n === 24; if (bill.visible) { const a = palm('left'), b = palm('right'), g = smooth(k, .05, .4); bill.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + .06 - .10 * (1 - g), (a.z + b.z) / 2 + .015); bill.rotation.set(.30, PI, 0) }
    if (man.visible) drive(A, o, s, n === 11 ? { surprised: .5, sad: .2 } : { angry: .30, sad: .15 }, [nd + .02 * o.amp * sin(s.t * 6), .04 * sin(s.t * 1.7), n === 15 ? .09 : .02], 0); if (lady.visible) drive(L, w, s, { angry: .45, sad: .2 }, [nd - .02, .05 * sin(s.t * 1.8), .03], 1.1)
  }, hide(v) { for (const q of v.no ?? []) (q === 'W' ? W.r : q === 'K' ? K.group : q).visible = false } }
}
