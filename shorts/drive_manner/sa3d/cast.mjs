// DM-010 の演技。金森（運転席・立ち）、EVの男（運転席・立ち）、通行人2人。
import * as T from 'three'
import { reach } from '../dm006/film/props.mjs'
import { ease as E } from '../aori3d/motion.mjs'
import { load, recolor, EVMAN, roundGlasses } from './look.mjs'
import { SHOP } from './stage.mjs'
import { walker } from './walk.mjs'
const { sin, cos, PI, abs } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }
const pulse = (t, a, b, d = .15) => E(t, a, a + d) * (1 - E(t, b - d, b)), blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11)
const mouths = (r) => { const l = []; r.traverse((o) => { if (o.morphTargetDictionary?.aa != null) l.push(o) }); return l }
const set = (l, w) => { for (const o of l) for (const [k, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = w[k] ?? 0 }
const HK = [-.438, .759, .175]
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
// 金森の顔。運転席でも立ちでも同じ
function kFace(em, list, mood, v, t, x = {}) {
  const a = v.amp, e = { smile: { happy: .9 }, angry: { angry: .98 }, stunned: { surprised: .9, sad: .15 }, scream: { surprised: .75, sad: .5, angry: .2 }, crazy: { happy: .85, surprised: .45 }, awkward: { surprised: .30, sad: .45, angry: .15 }, smug: { happy: .55, angry: .35 } }[mood]
  em.resetValues(); for (const [k, q] of Object.entries({ ...e, blink: blinks(t, 3.3, .4), ...x })) em.setValue(k, q); em.update()
  const w = {}, g = { smile: .66, crazy: .8, smug: .6 }[mood] ?? .56; for (const k of VOW) w[k] = (v.w[k] ?? 0) * g
  if (mood === 'angry') { w.surprised = .20 * a; w.angry = .34 * a + .5 * (1 - a); w.sad = .5 * (1 - a) } else if (mood === 'scream') { w.surprised = .62 * a; w.aa = (w.aa ?? 0) + .2 * a; w.sad = 1 - a } else if (mood === 'stunned') { w.surprised = .25; w.sad = .5 * (1 - a) } else if (mood === 'awkward') { w.sad = .66 * (1 - a); w.relaxed = .3 } else if (mood === 'smug') { w.happy = .4 * (1 - a); w.relaxed = .5 * (1 - a) } else { w.happy = .30 * a; w.relaxed = 1 - a }
  set(list, w)
}
function cup() { const g = new T.Group(), m = (c) => new T.MeshStandardMaterial({ color: c, roughness: .6 }), b = new T.Mesh(new T.CylinderGeometry(.043, .033, .115, 24), m(0xf4efe4)), s = new T.Mesh(new T.CylinderGeometry(.0425, .0375, .055, 24), m(0x8a5a35)), l = new T.Mesh(new T.CylinderGeometry(.046, .046, .014, 24), m(0x2b2320)); l.position.y = .064; g.add(b, s, l); return g }
function softcream() { const g = new T.Group(), cone = new T.Mesh(new T.ConeGeometry(.030, .12, 20), new T.MeshStandardMaterial({ color: 0xd59a55, roughness: .8 })); cone.rotation.x = PI; g.add(cone); const m = new T.MeshStandardMaterial({ color: 0xfff7e6, roughness: .5 }); for (const [y, r, k] of [[.066, .038, 0], [.088, .032, 1], [.107, .024, 2], [.123, .014, 3]]) { const s = new T.Mesh(new T.TorusGeometry(r * .62, r * .46, 12, 28), m); s.rotation.x = PI / 2 + .10 * (k % 2 ? 1 : -1); s.position.y = y; g.add(s); const f = new T.Mesh(new T.SphereGeometry(r * .75, 16, 12), m); f.scale.y = .55; f.position.y = y; g.add(f) } const tip = new T.Mesh(new T.ConeGeometry(.009, .026, 12), m); tip.position.y = .141; g.add(tip); return g }
export async function createActors(base, car, ev, inside) {
  const [kg, eg, m2, m3] = await Promise.all(['../cpp_avatar/kanamori/out/kanamori_v2.vrm', '../cpp_avatar/husband/out/husband_v1.vrm', '../cpp_avatar/mobs/out/mob2_v1.vrm', '../cpp_avatar/mobs/out/mob3_v1.vrm'].map((p) => load(p)))
  const poses = await fetch(new URL('../cpp_avatar/kanamori/out/poses.json', import.meta.url)).then((r) => r.json()), stand = poses.poses.stand.bones
  // ---- 運転席の金森
  const K = base.kanamori, kb = (n) => K.actor.getObjectByName(n), restK = [], mk = mouths(K.actor); K.actor.traverse((o) => { if (o.isBone) restK.push([o, o.quaternion.clone()]) })
  // ---- 立ちの金森
  const S = kg.scene, sb = (n) => S.getObjectByName(n), ms = mouths(S), sem = kg.userData.vrm.expressionManager; prep(S); base.root.add(S); const coffee = cup(); S.add(coffee)
  // ---- EVの男
  const M = eg.scene, eb = (n) => M.getObjectByName(n), eem = eg.userData.vrm.expressionManager, me = mouths(M), seat = eg.parser.json.extras.husbandPose; eg.userData.vrm.update(0); prep(M); recolor(M, EVMAN); roundGlasses(eb('head'), .036, .098); base.root.add(M); const ice = softcream(); M.add(ice)
  const box = new T.Group(); { const a = new T.Mesh(new T.BoxGeometry(.26, .09, .19), new T.MeshStandardMaterial({ color: 0xc8322c })), b = new T.Mesh(new T.BoxGeometry(.17, .092, .10), new T.MeshStandardMaterial({ color: 0xfff6e0 })); box.add(a, b); M.add(box) }
  const spec = ev.getObjectByName('World').userData, restE = []; M.traverse((o) => { if (o.isBone) restE.push([o, o.quaternion.clone(), o.position.clone()]) })
  // ---- 通行人
  const walkers = [m2, m3].map((g, i) => { const r = g.scene; g.userData.vrm.update(0); prep(r); base.root.add(r); for (const s of [1, -1]) r.getObjectByName((s > 0 ? 'left' : 'right') + 'UpperArm').rotation.z -= s * 1.28; return { r, em: g.userData.vrm.expressionManager, head: r.getObjectByName('head'), h0: r.getObjectByName('head').rotation.clone(), i } })
  const hipS = sb('hips').position.clone(); S.rotation.set(0, 0, 0); S.position.set(0, 0, 0); for (const [k, r] of Object.entries(stand)) sb(k).quaternion.fromArray(r.rotation); const walkS = walker(S, sb, { stride: 1.40 })
  M.position.set(0, 0, 0); M.rotation.set(0, 0, 0); const walkM = walker(M, eb, { stride: 1.34 })
  function seated(s) {
    const { id, name, u, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of restK) o.quaternion.copy(q)
    let mood = id === '17b' ? 'scream' : n <= 2 ? (n === 1 ? 'smile' : 'smug') : n === 16 ? 'crazy' : n === 17 ? 'stunned' : n === 21 ? 'scream' : 'angry', hx = .03 + .09 * a * sin(t * 13), hy = .03 * sin(t * 4), hz = .03 * sin(t * 5), lean = 0
    if (id === '1') { hy += name === 'kWin' ? -.5 : .3; hz -= .08 } if (id === '2') { hz += .10; hx -= .07 }
    if (id === '15') { lean = .06 + .03 * sin(t * 24); hx += .05 * abs(sin(t * 12)); hy += .25 * sin(t * 2.2) } if (id === '16') { hx -= .10; hz += .10 * sin(t * 9); lean = -.05 }
    if (id === '17') { hy += .5 * sin(c * PI * 2.2); hx -= .05 } if (['20', '20b', '22'].includes(id)) { lean = .14; hx -= .05 } if (id === '21') { hx += .16 * (1 - E(c, .4, .6)); hz += .05 * sin(t * 21) }
    if (name === 'kIn') hy += .42; if (name === 'kRage') hy += .26; if (name === 'kWin' || name === 'kLean') hy -= .55
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .4; kb('head').rotation.x += hx; kb('head').rotation.y += .66 * hy; kb('head').rotation.z += hz; kb('neck').rotation.y += .34 * hy; K.actor.updateMatrixWorld(true)
    const F = K.group.parent, hand = (side, d, pole, dir, th, bend, pt) => reach(K.actor, F, side, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend, pt), both = (f) => { for (const [sd, m] of [['left', 1], ['right', -1]]) f(sd, m) }
    if (id === '2') hand('right', [-.16, .48 + .03 * sin(t * 6), .32], [-1, -1, -.2], [-.35, .6, .75], [-.9, .3, -.2], .15)
    if (id === '16') { const b = .06 * abs(sin(t * 10)); both((sd, m) => hand(sd, [.29 * m, .40 + b, .27], [m, -1, -.2], [-.10 * m, 1, .15], [-m, .1, -.2], 1.2)) }
    if (id === '17b') { const b = .05 * abs(sin(t * 12)); both((sd, m) => hand(sd, [.33 * m, .30 + b, .22], [m, -1, -.2], [.3 * m, .8, .4], [m, .2, -.4], .4)) }
    if (id === '20' || id === '20b') hand('left', [.19, .53 + .02 * sin(t * 12) * a, .24], [1, -.9, 0], [-.15, .85, .35], [-.2, -.2, 1], .3)
    if (id === '21') { hand('left', [.05, .42, .30], [1, -1, -.2], [-1, .12, .06], [0, .1, 1], .8); hand('right', [-.10, .44 + .02 * abs(sin(t * 16)), .37], [-1, -1, -.2], [.62, .1, .5], [-.1, 1, .1], .8, true) }
    if (id === '22') { const b = .10 * abs(sin(c * PI * 4)); hand('right', [-.24, .46 + b, .34], [-1, -1, -.1], [.1, .5, .8], [.3, 1, -.3], 1.25) }
    kFace(K.vrm.expressionManager, mk, mood, v, t, { lookLeft: id === '17' ? .5 * abs(sin(c * 7)) : 0 })
  }
  function standing(s) {
    const { id, name, u, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kanamori ?? REST, a = v.amp
    S.visible = (n >= 7 && n <= 13) || n >= 23 || name === 'leave'; if (!S.visible) return
    for (const [k, r] of Object.entries(stand)) sb(k).quaternion.fromArray(r.rotation); for (const sd of ['left', 'right']) for (const j of ['UpperLeg', 'LowerLeg', 'Foot']) sb(sd + j).quaternion.fromArray(stand[sd + j]?.rotation ?? [0, 0, 0, 1]); sb('hips').position.copy(hipS); S.updateMatrixWorld(true); let walked = null
    let x = -.92, z = .34, yaw = PI / 2, mood = 'angry', hx = .03 + .08 * a * sin(t * 13), hy = .03 * sin(t * 4), hz = .03 * sin(t * 5), lean = 0
    const hand = (side, d, pole, dir, th, bend = .3, pt) => reach(S, S, side, d, pole, dir, th, bend, pt), both = (f) => { for (const [sd, m] of [['left', 1], ['right', -1]]) f(sd, m) }
    coffee.visible = false
    if (name === 'leave') { walked = .25 + 1.45 * s.sec; yaw = -.32; x = -1.55 + sin(yaw) * walked; z = 3.7 + cos(yaw) * walked }
    if (id === '7') { x = -2.75; z = 2.2; yaw = .95; if (name === 'over') yaw = 1.75; mood = 'stunned'; hx -= .06; lean = name === 'sStop' ? .10 - .16 * E(c, .02, .14) : -.05 }
    if (id === '8') { x = -2.75; z = 2.2; yaw = .55; mood = 'scream'; hy += .5 * sin(c * 12) }
    if (id === '9' || id === '11' || id === '12' || id === '10' || id === '13' || id === '14') { x = -2.75; z = 3.1; yaw = PI / 2 }
    if (id === '9') { x = -2.75; z = 2.4; yaw = name === 'sLook' ? .35 : PI / 2; hy += .85 * sin(c * PI * 2.4); mood = 'angry' } if (id === '10') { x = .02; z = 3.14; yaw = PI; lean = .62; hx -= .42; hy += .5 * sin(c * 9); mood = c > .5 ? 'stunned' : 'angry' } if (id === '11') { mood = c < .45 ? 'stunned' : 'scream'; if (c < .4) hx -= .10 } if (id === '12') mood = 'awkward'
    if (id === '13') { mood = c < .3 ? 'awkward' : 'angry'; hy += .55 * (1 - E(c, .25, .4)); hz -= .06 } if (id === '14') mood = 'stunned'
    if (n >= 23) { x = -2.95; z = 3.0; yaw = .06 }
    if (id === '23') { yaw = .45; mood = 'angry'; hy += .15 } if (id === '24') { mood = 'smug'; hx += .16 * abs(sin(t * 5.2)) } if (id === '25') { mood = 'angry'; lean = .06 } if (id === '26') { mood = 'scream'; lean = -.13; hx -= .30; hz += .04 * sin(t * 25) }
    sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz
    if (walked !== null) walkS.step(walked)
    S.position.set(x, id === '10' ? -.16 : .004, z); S.rotation.y = yaw; S.updateMatrixWorld(true)
    if (id === '7' || name === 'leave') { const k = id === '7' ? .02 * sin(t * 30) * (1 - c) : 0, q = [-.17, 1.16 + k, .30]; if (id === '7') { hand('right', q, [-1, -1, -.3], [.55, .15, .8], [-.1, 1, 0], .8); coffee.visible = true; coffee.position.set(-.105, 1.205 + k, .385); coffee.rotation.set(.1 + .5 * k * 8, 0, .1) } else hand('right', [-.36, 1.50 + .03 * sin(t * 11), .06], [-1, -.6, 0], [-.05, 1, .05], [1, 0, .1], .1) }
    if (id === '8') both((sd, m) => hand(sd, [.36 * m, 1.18 + .05 * sin(t * 11 + m), .26], [m, -1, -.3], [.75 * m, .35, .55], [m * .2, 1, -.3], .12))
    if (id === '9') both((sd, m) => hand(sd, [.36 * m, 1.16 + .04 * sin(t * 9), .24], [m, -1, -.3], [.7 * m, .3, .6], [m * .2, 1, -.3], .15))
    if (id === '10') both((sd, m) => hand(sd, [.17 * m, 1.34, .42], [m, -.6, -.2], [-.35 * m, .9, .2], [0, .2, -1], .25))
    if (id === '11') { if (c < .42) both((sd, m) => hand(sd, [.25 * m, 1.40, .24], [m, -1, -.2], [.25 * m, .9, .3], [m * .3, 0, -1], .15)); else { const j = abs(sin(c * 24)); hand('left', [.13, 1.26, .31], [1, -1, -.2], [-.12, .96, .22], [.4, .1, -1], .12); hand('right', [-.10, 1.30 + .02 * j, .37], [-1, -1, -.2], [.80, .25, .3], [-.1, 1, .1], .8, true) } }
    if (id === '13') hand('right', [-.12, 1.58 + .01 * sin(t * 14), .02], [-1, .1, .2], [.5, .8, -.3], [.4, .1, 1], .5)
    if (id === '10' || id === '12' || id === '14') both((sd, m) => hand(sd, [.28 * m, .98, .16], [m, -.4, -.5], [.1 * m, -.7, .7], [0, .6, .7], .5))
    if (id === '23') hand('left', [.46, 1.60 + .02 * sin(t * 14) * a, .10], [1, -.6, -.2], [.93, .34, -.05], [0, 1, .1], .8, true), hand('right', [-.27, 1.02, .08], [-1, -.2, -.6], [.8, -.5, .2], [0, .6, 1], .5)
    if (id === '24') { hand('left', [-.12, 1.235, .235], [1, -1, .1], [-1, .10, -.05], [0, 1, .2], .3); hand('right', [.12, 1.185, .27], [-1, -1, .1], [1, .12, -.12], [0, 1, .2], .3) }
    if (id === '25') { const b = .13 * abs(sin(c * PI * 3)); hand('right', [-.30, 1.42 + b, .22], [-1, -1, -.1], [.05, 1, .2], [.3, .1, -1], 1.3); hand('left', [.27, 1.02, .08], [1, -.2, -.6], [-.8, -.5, .2], [0, .6, 1], .5) }
    if (id === '26') both((sd, m) => hand(sd, [.43 * m, 1.74 + .025 * sin(t * 23 + m), .10], [m, -.4, -.1], [.36 * m, 1, .05], [m * .1, 0, -1], .1 + .5 * abs(sin(t * 6)) * .3))
    kFace(sem, ms, mood, v, t, id === '24' ? { blink: 1 - .0 } : {})
  }
  function evman(s) {
    const { id, name, u, cueU: c, t } = s, n = parseInt(id), v = s.mouth.evman ?? REST, a = v.amp, inCar = id === '3' || id === '4' || id === '5' && name === 'eWin'
    M.visible = inCar || id === '14' || id === '18' || id === '19' || (id === '5' && name === 'plugIn'); ice.visible = id === '18'; box.visible = id === '19'; if (!M.visible) return
    for (const [o, q, p] of restE) { o.quaternion.copy(q); o.position.copy(p) }
    let hx = .02 + .035 * a * sin(t * 9), hy = .04 * sin(t * 2), hz = .035 * sin(t * 2.6)
    const e = { relaxed: .4, happy: .35, blink: blinks(t, 3.4, .8) }
    if (inCar) {
      if (M.parent !== car) car.add(M); for (const [k, r] of Object.entries(seat.radians)) eb(k).rotation.set(...r, seat.rotationOrder); M.rotation.set(0, 0, 0); M.position.set(0, 0, 0); M.position.fromArray(spec.driver_hip).sub(eb('hips').position); M.updateMatrixWorld(true)
      const w = spec.steering_center; for (const [sd, m] of [['left', 1], ['right', -1]]) reach(M, car, sd, [w[0] + .155 * m, w[1] + .06, w[2] - .09], [m, -1, -.2], [-.25 * m, .35, .9], [-m * .5, 1, 0], 1.1)
      if (id === '3') { e.happy = 0; e.surprised = .55; hy -= .55 * E(c, .1, .35); hx -= .03 } if (id === '4') { e.happy = 0; e.relaxed = 0; e.troubled = .5; e.surprised = .3; hx -= .10; hy += .12 } if (id === '5') { e.happy = .7; hy -= .45 }
    } else {
      if (M.parent !== base.root) base.root.add(M); eb('hips') && 0; for (const s0 of [1, -1]) eb((s0 > 0 ? 'left' : 'right') + 'UpperArm').rotation.z -= s0 * 1.27; let x = -1.72, z = 3.1, yaw = -PI / 2
      if (id === '14' && name !== 'eClose') { const w = .30 + 1.40 * s.sec; yaw = .30; x = -1.95 + sin(yaw) * w; z = 4.0 + cos(yaw) * w; walkM.step(w); hy -= .5 }
      if (id === '18') { x = SHOP.x - 4.9; z = .15; yaw = .08 } if (id === '19') { x = SHOP.x + 5.3; z = -.55; yaw = name === 'eGift' ? -.45 : .1 } if (id === '5') { x = 1.75; z = .62; yaw = -PI / 2 - .5 }
      M.position.set(x, .004, z); M.rotation.set(0, yaw, 0); M.updateMatrixWorld(true); const hand = (sd, d, pole, dir, th, bend = .3, pt) => reach(M, M, sd, d, pole, dir, th, bend, pt)
      if (id === '10') { e.happy = .8; hand('right', [-.22, 1.24, .30], [-1, -1, -.2], [.1, .9, .4], [.5, 0, -1], .1); hx += .10 * pulse(c, .5, .95) } if (id === '12') { e.happy = .5; hand('right', [-.24, 1.08, .36], [-1, -1, -.2], [-.05, -.72, .7], [-.1, .7, .7], .8, true); hx += .16 * pulse(c, .05, .5) }
      if (id === '14') e.happy = .9; if (id === '14' && name !== 'eClose') { hand('right', [-.34, 1.50, .16], [-1, -.8, -.1], [-.18 + .35 * sin(t * 12), 1, .1], [1, .1, -.1], .06) }
      if (id === '18') { const l = pulse(c, .02, .34, .14); e.happy = 1; e.smilingEyes = .6; hx += .08 * l; hand('right', [-.10, 1.30 + .03 * l, .27], [-1, -1, -.2], [.62, .3, .5], [-.1, 1, 0], .9); ice.position.set(-.025, 1.36 + .03 * l, .325); ice.rotation.set(-.15 * l, 0, .08) }
      if (id === '19') { e.happy = .9; hy += .35 * sin(c * 7); for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.15 * m, 1.12, .30], [m, -1, -.2], [-.2 * m, .1, 1], [0, 1, 0], .45); box.position.set(0, 1.155, .40); box.rotation.set(-.35, .1 * sin(t * 3), 0) }
      if (id === '9') { e.happy = 0; e.surprised = .35 } if (id === '11' || id === '13') e.happy = .7
      if (id === '5') { hand('right', [-.14, .98, .42], [-1, -1, -.2], [.1, -.1, 1], [0, 1, 0], .9); hx += .14 }
    }
    eb('head').rotation.x += hx; eb('head').rotation.y += hy * .7; eb('neck').rotation.y += hy * .3; eb('head').rotation.z += hz
    eem.resetValues(); for (const k of VOW) e[k] = (v.w[k] ?? 0) * .85; if (a > .05) { e.happy = Math.min(e.happy ?? 0, .35) } for (const [k, q] of Object.entries(e)) if (eem.getExpression(k)) eem.setValue(k, q); eem.update()
  }
  function crowd(s) {
    const on = ['24', '25', '26'].includes(s.id); for (const w of walkers) { w.r.visible = on; if (!on) continue; const look = s.id === '24' ? E(s.cueU, .12, .3) : 1, x = w.i ? -1.86 : -1.02, z = w.i ? 5.75 : 6.05; w.r.position.set(x, .004, z); w.r.rotation.y = PI + .55; w.head.rotation.copy(w.h0); w.head.rotation.y += .55 * (1 - look) - .12; w.head.rotation.x += .05; w.head.rotation.z += .12 * (w.i ? 1 : -1) * look; w.em.resetValues(); w.em.setValue('surprised', .55 * look); w.em.setValue('troubled', .6); w.em.setValue('blink', blinks(s.t, 2.1, w.i * .8)); w.em.update() }
  }
  return { K, S, M, crowd(on) { for (const w of walkers) w.r.visible = on }, pose(s) { seated(s); standing(s); evman(s); crowd(s) }, hide(k) { const n = k.id ? parseInt(k.id) : 0; K.group.visible = !k.top && !k.noK && !S.visible && !(n >= 3 && n <= 14) ; if (k.solo === 'K') M.visible = false; if (k.solo === 'E' || k.solo === 'C') S.visible = false } }
}
