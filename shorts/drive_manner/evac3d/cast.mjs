// DM-019 の演技。水無瀬（v8・ひとり言）、金森（運転席・道のわき）、右の男、後ろの女、救急隊員（ヘルメットとマスク）、警察官。
import * as T from 'three'
import { load, recolor } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { driverPlayer } from '../cpp_avatar/mobs/driver.mjs'
import { minase } from '../cpp_avatar/minase8.mjs'
import { kanamori } from '../oneway3d/cast.mjs'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { mouths, kFace } from '../litter3d/cast.mjs'
import { smooth, nudge, glide } from '../cpp_avatar/glide.mjs'
import { ease as E } from '../aori3d/motion.mjs'
import { RX, RZ } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11), M = '../cpp_avatar/mobs/out/', HK = [-.44, .72, .02]
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { man, lady, mina, van, amb, P }) {
  const [m1, m2, m3, Mi, K, kg, poses, cop] = await Promise.all([load(M + 'mob1_v1.vrm'), load(M + 'mob2_v1.vrm'), load(M + 'mob1_v1.vrm'), minase(mina), kanamori(van.rig.car), load('../cpp_avatar/kanamori/out/kanamori_v2.vrm'), fetch(new URL('../cpp_avatar/kanamori/out/poses.json', import.meta.url)).then((r) => r.json()), officer(null, './out/police_v2.vrm')]); prep(cop.root)
  const seat = (g, c, spec) => { const k = c.getObjectByName('World'), d = driverPlayer(g, spec ?? k.userData); prep(d.group); k.add(d.group); return d }, A = seat(m1, man), L = seat(m2, lady)
  // ---- 救急隊員
  const wn = amb.getObjectByName('SteeringWheel'); amb.updateWorldMatrix(true, true); const sc = amb.getObjectByName('World').worldToLocal(wn.getWorldPosition(new T.Vector3())).toArray(), Q = seat(m3, amb, { ...amb.getObjectByName('World').userData, steering_center: sc, steering_radius: .19, steering_axis: [0, .42, .907] }); helmet(Q); recolor(Q.group, { '^(10|11).*\\|': [.34, .46, .60], '^09': [.30, .42, .56], '^04': null })
  // ---- 運転席の金森
  const kb = (n) => K.actor.getObjectByName(n), rest = [], mk = mouths(K.actor), GK = glide(K.actor), Fm = K.group.parent; prep(K.actor); K.actor.traverse((o) => { if (o.isBone) rest.push([o, o.quaternion.clone()]) })
  function kact(s, n, k) {
    const { t } = s, v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of rest) o.quaternion.copy(q)
    let mood = n <= 17 ? 'smug' : n === 18 ? 'crazy' : n === 19 ? (k < .5 ? 'smug' : 'stunned') : n === 22 ? 'scream' : 'stunned', hx = .03 + .05 * a * sin(t * 8) + .09 * nudge(k), hy = .03 * sin(t * 3), hz = .03 * sin(t * 4), lean = 0
    if (n === 16) { hy -= .34 * smooth(k, .05, .4); lean = .06; hz -= .05 } if (n === 17) { hz += .09 * sin(k * 4.4); hy += .30 * smooth(k, .1, .5) * (1 - smooth(k, 1.3, 1.8)) } if (n === 19) { hy += k > .5 ? .42 * sin((k - .5) * 5.5) : 0; lean = .10 * smooth(k, .45, .7) } if (n === 20 || n === 21) { hy += .34 * smooth(k + (n === 21 ? 2 : 0), .05, .3) + .02 * sin(t * 26); hx -= .10; lean = -.07 } if (n === 22) { hy += .30 * sin(k * 7); lean = .10; hx += .05 }
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .4; kb('head').rotation.x += hx; kb('head').rotation.y += .66 * hy; kb('head').rotation.z += hz; kb('neck').rotation.y += .34 * hy; K.actor.updateMatrixWorld(true)
    const hand = (sd, d, pole, dir, th, bend, pt) => reach(K.actor, Fm, sd, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }
    if (n === 17) hand('left', [.23 + .035 * sin(k * 7), .47, .30], [1, -1, -.2], [.20, .92, .3], [.3, .1, -1], .12); if (n === 19 && k > .5) both((sd, m) => hand(sd, [.22 * m, .45 + .02 * sin(t * 9), .30], [m, -1, -.2], [.25 * m, .9, .3], [m * .3, .2, -1], .12))
    if (n === 20 || n === 21) both((sd, m) => hand(sd, [.115 * m, .655 + .006 * sin(t * 30), .035], [m, -.35, .1], [-.30 * m, .9, -.2], [m * .3, -.1, -1], .22))
    kFace(K.vrm.expressionManager, mk, mood, v, t, n === 20 || n === 21 ? { sad: .55, blink: .35 } : {})
  }
  const JOIN = { 17: 16, 19: 18, 20: 19, 22: 21 }
  function kana(s) { const n = parseInt(s.id), k = s.ct ?? 0; if (k < .4 && JOIN[n]) { kact(s, JOIN[n], 2 + k); GK.save(); kact(s, n, k); GK.blend(smooth(k, 0, .4)); K.actor.updateMatrixWorld(true) } else kact(s, n, k) }
  // ---- 道のわきの金森（立ち → ひざをつく）。向きは大通り（−Z）
  const S = kg.scene, sb = (n) => S.getObjectByName(n), ms = mouths(S), sem = kg.userData.vrm.expressionManager, GS = glide(S), hip0 = sb('hips').position.clone(), srest = [], GY = .15; prep(S); root.add(S); S.traverse((o) => { if (o.isBone) srest.push([o, o.quaternion.clone()]) })
  const wear = (name) => { for (const [k, r] of Object.entries(poses.poses[name].bones)) { const b = sb(k); if (!b) continue; b.quaternion.fromArray(r.rotation); if (k === 'hips' && r.translation) sb('hips').position.fromArray(r.translation) } }
  function sact(s, n, k) {
    const { t } = s, v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of srest) o.quaternion.copy(q); sb('hips').position.copy(hip0); wear('stand'); let mood = 'awkward', hx = .02 + .05 * a * sin(t * 9), hy = .04 * sin(t * 2.2), hz = .02 * sin(t * 3), lean = 0; const down = n === 26 ? smooth(k, -.25, .20) : 0
    if (n === 24) { mood = 'scream'; hx -= .06; lean = -.05 } if (n === 25) { mood = 'crazy'; hx += .03 + .04 * sin(k * 20); hy += .16 * sin(k * 9); lean = .13 * smooth(k, 0, .25) } if (n === 26) { mood = 'scream'; hx -= .62 * smooth(k, .12, .45) }
    if (down) { for (const [sd, m] of [['left', 1], ['right', -1]]) { const q = (nm, x, z) => sb(sd + nm).quaternion.slerp(new T.Quaternion().setFromEuler(new T.Euler(x, 0, z)), down); q('UpperLeg', -.62, .10 * m); q('LowerLeg', 2.12, 0); q('Foot', .75, 0) } lean += .15 * down }
    S.position.set(RX, GY, RZ); S.rotation.y = PI - .12; sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz; S.updateMatrixWorld(true); let gy = 0; if (down) { const V = new T.Vector3(), y = min(...['left', 'right'].map((q) => sb(q + 'LowerLeg').getWorldPosition(V).y)); gy = (GY + .075 - y) * down; S.position.y += gy; S.updateMatrixWorld(true) } const gl = -gy
    const hand = (sd, d, pole, dir, th, bend = .3, pt) => reach(S, S, sd, d, pole, dir, th, bend, pt), both = (f) => { f('left', 1); f('right', -1) }; if (n === 23) both((sd, m) => hand(sd, [.27 * m, .96, .10], [m, -.6, -.5], [.02 * m, -.95, .25], [0, .3, 1], .5)); if (n === 24) both((sd, m) => hand(sd, [.21 * m, 1.52 + .01 * sin(t * 20), .17], [m, -.8, 0], [-.18 * m, 1, 0], [m * .2, 0, -1], .15)); if (n === 25) both((sd, m) => hand(sd, [.28 * m, 1.32 + .03 * sin(k * 13), .32], [m, -1, -.2], [.32 * m, .82, .42], [m * .3, .3, -1], .10))
    if (down > .02) { const up = smooth(k, .10, .42); both((sd, m) => { const b = [.22 * m, gl + .55, .40], c = [.40 * m, gl + 1.30 + .02 * sin(t * 13), .16], mix = (p, q, w) => p.map((x, i) => x + (q[i] - x) * w); hand(sd, mix(b, c, up), [m, -.3, -.5], mix([0, .2, 1], [.30 * m, .95, .05], up), mix([-m, .1, .2], [m * .3, .2, -1], up), .12) }) }
    kFace(sem, ms, mood, v, t, n === 26 ? { sad: .5 } : {}); S.updateMatrixWorld(true)
  }
  const SJ = { 24: 23, 25: 24, 26: 25 }
  function stand(s, n) { const k = s.ct ?? 0; S.visible = n >= 23; if (!S.visible) return; if (k < .22 && SJ[n]) { sact(s, SJ[n], 2 + k); GS.save(); sact(s, n, k); GS.blend(smooth(k, 0, .22)); S.updateMatrixWorld(true) } else sact(s, n, k) }
  // ---- 警察官（青い切符を出す）。向きは金森（＋Z）
  root.add(cop.root); const Tk = P.Ticket; cop.root.add(Tk); Tk.scale.setScalar(1.25); const pb = (n) => cop.gltf.userData.vrm.humanoid.getRawBoneNode(n), pm = mouths(cop.root)
  function police(s, n) {
    const k = s.ct ?? 0, t = s.t, v = s.mouth.keisatsu ?? REST, r = cop.root; r.visible = n >= 23; if (!r.visible) return; r.position.set(RX + .04, GY, RZ - 1.62); r.rotation.y = .05; const give = smooth(k + (n > 23 ? 3 : 0), .9, 1.4); cop.player.seek('Stand', .5 + .2 * sin(t), { blink: blinks(t, 3.4, 1), firm: .45, troubled: n >= 25 ? .4 : .1 }); pb('head').rotation.x += .03 + .06 * nudge(k) * (v.amp ? 1 : .2) + .03 * v.amp * sin(t * 7); pb('head').rotation.y += .03 * sin(t * 2); r.updateMatrixWorld(true); Tk.visible = give > 0; if (give) { const y = .96 + .34 * give, z = .20 + .30 * give; reach(r, r, 'right', [-.16, y, z], [-1, -1, -.2], [.10, .55, .85], [.75, .6, -.2], .75); Tk.position.set(-.11, y + .12, z + .12); Tk.rotation.set(-.22, 0, .03) }
    for (const o of pm) { const D = o.morphTargetDictionary, I = o.morphTargetInfluences; for (const q of VOW) if (D[q] != null) I[D[q]] = (v.w[q] ?? 0) * .62 }
  }
  function drive(d, v, s, e0, look, i) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const q of VOW) e[q] = (v.w[q] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  // ---- 水無瀬：前かミラー（左上）を見る。見る人のほうは見ない。両手はハンドル
  function mine(s, n) {
    const k = s.ct ?? 0, t = s.t, w = s.mouth.minase ?? REST, blink = blinks(t, 2.9, .7), mir = (a, b, c = 9, d = 10) => smooth(k, a, b) * (1 - smooth(k, c, d)); let look = [.01, .05 * sin(t * 1.2), .03 * sin(t * .9)], face = { blink }
    if (n === 1) { look = [-.07 * mir(.02, .28), .40 * mir(.02, .28), .05]; face = { surprised: .55, worried: .25, blink: 0 } } else if (n === 2) { look = [.02, -.34 * mir(.05, .4, .95, 1.4) + .30 * smooth(k, .95, 1.4), .03]; face = { worried: .62, blink } } else if (n === 3) { look = [.05 * nudge(k - .1), .10, .10 * smooth(k, .1, .6)]; face = { worried: .30, blink } }
    else if (n === 5) { look = [-.03 + .05 * nudge(k), -.28 * mir(.0, .3), .06]; face = { happy: .62, blink } } else if (n === 7) { look = [.06 * smooth(k, .1, .5) , .28 * mir(1.4, 1.8), -.08]; face = { worried: .55, sad: .15, blink } } else if (n === 8) { look = [.03 * nudge(k), .26 * mir(.1, .5), .05]; face = { worried: .12, happy: .10, blink } } else if (n === 10) { look = [-.04, -.24 * mir(.1, .4), .04]; face = { surprised: .42, happy: .45, blink: 0 } }
    else if (n === 11) { look = [-.06 * mir(.05, .3), .38 * mir(.05, .3), .04]; face = { surprised: .62, worried: .35, blink: 0 } } else if (n === 12) { look = [.02, .32 * sin(k * 2.6), .03]; face = { worried: .60, blink } } else if (n === 13) { look = [.01 + .09 * nudge(k - 2.15), .24 * mir(.7, 1.0, 1.7, 2.1), .03]; face = k < 2.05 ? { worried: .18, blink } : { happy: .55, blink } }
    else if (n === 14) { look = [.02, .24 * mir(.1, .5, 1.0, 1.4) - .10 * smooth(k, 1.2, 1.6), .09 * smooth(k, .2, .7)]; face = { worried: .45, blink } } else if (n === 15) { look = [-.03 + .05 * nudge(k), -.16, .04]; face = { happy: .42, surprised: .12, blink } } else if (n === 18) { look = [-.03, -.42 * smooth(k, 0, .3) * (1 - .6 * smooth(k, .9, 1.4)), .04]; face = { surprised: .75, worried: .40, blink: 0 } } else if (n >= 19) face = { worried: .6, blink }
    Mi.pose({ t, k, voice: w, look, face })
  }
  return { K, S, cop, A, L, Mi, Q, pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, m = s.mouth; K.group.visible = n < 23; if (van.root.visible && n >= 16 && n < 23) kana(s); stand(s, n); police(s, n); if (mina.visible) mine(s, n)
    if (man.visible) drive(A, m.otoko ?? REST, s, n === 4 ? { happy: .5, surprised: .2 } : n >= 25 ? { angry: .75, troubled: .3 } : { troubled: .4 }, n === 4 ? [-.03 + .06 * nudge(k), .34 * smooth(k, 0, .3), .03] : n >= 23 ? [.02, .60, .04] : [0, .05 * sin(t), 0], 0)
    if (lady.visible) drive(L, m.onna ?? REST, s, n >= 25 ? { angry: .7, troubled: .3 } : { happy: .45, surprised: .15 }, n === 9 ? [-.02 + .07 * nudge(k), -.22 * smooth(k, .1, .4), .05] : n >= 23 ? [.02, .55, -.03] : [0, .05 * sin(t * 1.3), 0], .8)
    if (amb.visible) drive(Q, REST, s, { angry: .25 }, [.02 + .02 * sin(t * 6), .05 * sin(t * 2), 0], 1.6)
  }, hide(v) { if (v.no) for (const o of v.no) ({ man, lady, mina, amb, van: van.root, cop: cop.root, S }[o].visible = false) } }
}
// 白いヘルメットとマスク。服は水色の作業着に
function helmet(d) {
  const h = d.bone('head'), P = [], V = new T.Vector3(); d.group.updateWorldMatrix(true, true); d.group.traverse((o) => { if (!o.isSkinnedMesh) return; const n = o.geometry.attributes.position.count; for (let i = 0; i < n; i += 3) { o.getVertexPosition(i, V); h.worldToLocal(o.localToWorld(V)); if (V.y > -.02 && V.length() < .36) P.push(V.clone()) } }); const mx = (f) => P.reduce((a, p) => max(a, f(p)), -9), top = mx((p) => p.y), rx = mx((p) => abs(p.x)), zf = mx((p) => p.z), zb = -mx((p) => -p.z), zc = (zf + zb) / 2, y0 = top - .118
  const M = (c, o = {}) => new T.MeshStandardMaterial({ color: c, roughness: .35, ...o }), g = new T.Group(), dome = new T.Mesh(new T.SphereGeometry(1, 48, 24, 0, PI * 2, 0, PI / 2), M(0xf4f5f3)); dome.scale.set(min(.130, rx + .020), .152, (zf - zb) / 2 + .022); dome.position.set(0, y0, zc); const rim = new T.Mesh(new T.TorusGeometry(1, .035, 10, 64).rotateX(PI / 2), M(0x2a5fae)); rim.scale.set(dome.scale.x * 1.0, .30, dome.scale.z * 1.0); rim.position.copy(dome.position); rim.position.y += .012; g.add(dome, rim); g.rotation.x = -.06
  const mask = new T.Mesh(new T.SphereGeometry(1, 32, 16, PI * .16, PI * .68, PI * .34, PI * .36), M(0xf7fafb, { roughness: .9, side: T.DoubleSide })); mask.scale.set(.074, .070, .072); mask.position.set(0, .006, zc + .040); g.add(mask); g.traverse((o) => { o.castShadow = true; o.frustumCulled = false }); h.add(g); d.helmet = g; d.mask = mask
}
