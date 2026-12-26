// DM-011 の演技。キララ（眠った子を抱っこ）、ママ友2人、先生、警察官、別のママ（車の中）。
import * as T from 'three'
import { kiraraWithChild } from '../pickup3d/hug.mjs'
import { officer } from '../cpp_avatar/police/shots.mjs'
import { driverPlayer } from '../cpp_avatar/mobs/driver.mjs'
import { reach, notepad } from '../dm006/film/props.mjs'
import { load, recolor, roundGlasses } from '../sa3d/look.mjs'
import { FILE, TEACHER, FRIEND_A, FRIEND_B, GLASSES_B } from './look.mjs'
import { ease as E } from '../aori3d/motion.mjs'
const { sin, cos, PI, abs, max, min } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }
const pulse = (t, a, b, d = .15) => E(t, a, a + d) * (1 - E(t, b - d, b)), blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11)
const mouths = (r) => { const l = []; r.traverse((o) => { if (o.morphTargetDictionary?.aa != null) l.push(o) }); return l }
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export const AT = { K: [8.9, 7.95, 0], A: [8.02, 8.42, .72], B: [9.80, 8.42, -.72], T: [6.75, 10.35, 2.40], P: [7.35, 10.55, 2.60], gateK: [3.72, -1.35, PI], gateT: [4.42, -.35, -2.62] }
// 電話：手のひらを顔に向け、親指はうしろ、指は前のふちにかける。電話は耳から口もとへ
export const TEL = { hand: [[-.142, 1.445, .015], [-.42, -1, .12], [.10, .84, .54], [.05, .25, -1], .70], at: [-.104, 1.525, .050], rot: [-.50, 1.35, 0] }
export async function person(file, rules, glasses) {     // 立っている人（腕を下ろし、手は reach で動かす）
  const g = await load(file), r = g.scene, b = (n) => r.getObjectByName(n), em = g.userData.vrm.expressionManager; g.userData.vrm.update(0); prep(r); if (rules) recolor(r, rules); if (glasses) roundGlasses(b('head'), ...glasses)
  const rest = []; r.traverse((o) => { if (o.isBone) rest.push([o, o.quaternion.clone(), o.position.clone()]) })
  return { r, b, em, place(x, z, yaw, y = .004) { for (const [o, q, p] of rest) { o.quaternion.copy(q); o.position.copy(p) } for (const s of [1, -1]) b((s > 0 ? 'left' : 'right') + 'UpperArm').rotation.z -= s * 1.27; r.position.set(x, y, z); r.rotation.y = yaw; r.updateMatrixWorld(true) },
    hand(sd, d, pole, dir, th, bend = .3, pt) { reach(r, r, sd, d, pole, dir, th, bend, pt) }, both(f) { f('left', 1); f('right', -1) },
    head(x, y, z, lean = 0) { b('spine').rotation.x += lean * .6; b('chest').rotation.x += lean * .4; b('head').rotation.x += x; b('head').rotation.y += y * .68; b('neck').rotation.y += y * .32; b('head').rotation.z += z },
    face(e, v, k = .85) { em.resetValues(); const a = v.amp; for (const q of VOW) e[q] = (v.w[q] ?? 0) * k; if (a > .05 && e.happy) e.happy = min(e.happy, .5); for (const [q, x] of Object.entries(e)) if (em.getExpression(q)) em.setValue(q, x); em.update() } }
}
export async function createActors(root, { line }) {
  const [k, cop, t, a, b, mg] = await Promise.all([kiraraWithChild(), officer(null, './out/police_v2.vrm'), person(FILE.teacher, TEACHER), person(FILE.friend, FRIEND_A), person(FILE.friend, FRIEND_B, GLASSES_B), load('../cpp_avatar/mobs/out/mob2_v1.vrm')])
  root.add(k.group, cop.root, t.r, a.r, b.r); prep(cop.root); const kl = mouths(k.root), pl = mouths(cop.root), pb = (n) => cop.root.getObjectByName(n), note = notepad(cop.root); if (cop.player.tablet) cop.player.tablet.visible = false
  const car = line[0].root.getObjectByName('World'), mama = driverPlayer(mg, car.userData); prep(mama.group); (car.getObjectByName('Car') ?? car).add(mama.group)
  const phone = new T.Group(); { const c = new T.Mesh(new T.BoxGeometry(.074, .152, .009), new T.MeshStandardMaterial({ color: 0x20242b, roughness: .4 })); phone.add(c); t.r.add(phone) }
  function kirara(s) {
    const { id, name, u, cueU: c, t: T0 } = s, n = parseInt(id), v = s.mouth.kirara ?? REST, amp = v.amp, gate = n <= 3 && name !== 'lotPlan', [x, z, yaw0] = gate ? AT.gateK : AT.K; let yaw = yaw0
    const chat = id === '4' || id === '4b' || id === '22' || id === '22b' || id === '5' || id === '5b' || n === 6 || n === 7 || n === 8 || n === 23, smug = id === '3' || id === '17b' || id === '13'; let take = 'Rant', a0 = .3, right = 'back', beat = 0, high = 0, torso = [.04 * amp, .02 * sin(T0 * 2), 0], head = [.02 + .07 * amp * sin(T0 * 12), .04 * sin(T0 * 2.1), .03 * sin(T0 * 3)], neck = [.02, 0, 0]
    const f = { angry: chat ? 0 : smug ? .45 : .92, happy: chat ? .85 : smug ? .30 : 0, blink: blinks(T0, 2.9, .3), lookLeft: 0, lookRight: 0, lookUp: 0, lookDown: 0, rant: 0, surprised: chat ? .25 : 0, relaxed: chat ? .55 : 0 }
    if (id === '1') { f.surprised = .5 * (1 - E(c, .3, .6)); head[0] -= .05; yaw += .55; head[1] -= .25 } if (id === '2') { yaw += .9; f.angry = .6 } if (id === '3') { yaw += 1.05; head[2] += .10 + .04 * sin(T0 * 4); right = 'open'; beat = .25 }
    if (chat) { right = 'open'; beat = T0 * (id[0] === '4' || id === '22' ? 1.5 : .8); torso[1] += .16 * sin(T0 * 1.7); head[1] += .35 * sin(T0 * 1.7); head[2] += .06 * sin(T0 * 5) }
    if (id === '9') { head[1] += .3; f.happy = .7; f.angry = 0; right = 'open'; beat = T0 } if (id === '10') { yaw -= .55; head[1] -= .55 * E(c, .02, .2); f.angry = .95; torso[1] -= .12 } if (id === '10b') { yaw -= .5; head[1] -= .3; f.angry = .85 } if (id === '11' || id === '11b' || id === '12') { f.angry = .1; f.happy = .6 }
    if (n >= 12 && n <= 21) { yaw -= .75; if (id === '13') { right = 'open'; beat = .25 + .3 * sin(T0 * 3); head[0] -= .07; torso[0] -= .05 } if (id === '15') { take = 'Point'; a0 = .45 + .7 * u; right = 'take'; torso[0] += .04 } if (id === '17') { right = 'open'; beat = T0 * 1.9; torso[0] += .05 } if (id === '17b') { head[2] += .13; head[0] -= .06; right = 'open'; beat = .4 } if (id === '19') { right = 'open'; beat = .5; high = .3; head[2] -= .10; f.angry = .7 } if (['14', '16', '18', '20', '21'].includes(id)) { head[0] -= .05; head[2] += .05 } }
    if (name === 'kSide') head[1] += .25
    k.group.position.set(x, gate ? .115 : .004, z); k.group.rotation.y = yaw; k.group.visible = true
    k.pose({ take, t: a0, face: f, torso, head, neck, right, beat, high, seconds: T0, sob: .06, kick: 0, grip: 0 })
    for (const o of kl) for (const [q, i] of Object.entries(o.morphTargetDictionary)) { let w = 0; const mad = !chat && !smug; if (VOW.includes(q)) w = (v.w[q] ?? 0) * (mad ? .54 : .78); else if (q === 'rant') w = mad ? .7 * amp : 0; else if (q === 'angry') w = mad ? 1 - amp : 0; else if (q === 'happy') w = mad ? 0 : (chat ? .9 - .35 * amp : .45 * (1 - .6 * amp)); o.morphTargetInfluences[i] = w }
  }
  function friends(s) {
    const { id, cueU: c, t: T0 } = s, n = parseInt(id), v = s.mouth.friend ?? REST, on = n >= 4; a.r.visible = b.r.visible = on; if (!on) return
    const laugh = ['4', '4b', '5', '5b', '22', '22b', '19b', '23'].includes(id) ? 1 : n >= 6 && n <= 9 ? .7 : .25, stare = ['10', '10b', '12', '13', '14', '15', '16', '17', '17b', '18', '19', '20', '21'].includes(id)
    for (const [p, at, o] of [[a, AT.A, 0], [b, AT.B, 1.3]]) {
      const sp = p === a ? v : id === '5' || id === '22b' || id === '19b' ? v : REST, j = laugh * abs(sin(T0 * 6 + o)); p.place(at[0], at[1], at[2] + (stare ? (p === a ? .55 : -.55) : 0)); p.head(-.05 * laugh + .07 * j * sin(T0 * 9 + o), .12 * sin(T0 * 1.6 + o), .06 * sin(T0 * 2.7 + o), -.05 * laugh)
      if (id === '5' || id === '5b') { if (p === a) p.hand('right', [-.09, 1.30 + .02 * j, .20], [-1, -1, -.2], [.55, .75, .2], [-.6, .2, .6], .25); else p.both((sd, m) => p.hand(sd, [.045 * m, 1.18 + .015 * j, .27], [m, -1, -.2], [-.12 * m, .95, .25], [0, -.1, -1], .08)) }
      else if (id === '19b') p.hand('right', [-.24, 1.38 + .09 * abs(sin(T0 * 9 + o)), .16], [-1, -1, -.1], [.05, 1, .1], [.3, .1, -1], 1.25)
      else p.both((sd, m) => p.hand(sd, [.13 * m, 1.02 + .01 * sin(T0 * 2 + m), .23], [m, -.7, -.4], [-.85 * m, .25, .45], [0, 1, .2], .4))
      p.face({ happy: .35 + .6 * laugh, angry: 0, relaxed: .2, blink: max(blinks(T0, 3.1, o), 0), smilingEyes: .4 * laugh, surprised: id === '5' ? .4 * (1 - E(c, .4, .7)) : 0, firm: stare ? .4 : 0 }, sp, .95)
    }
  }
  function teacher(s) {
    const { id, name, cueU: c, t: T0 } = s, n = parseInt(id), v = s.mouth.teacher ?? REST, gate = n <= 3, on = n <= 3 || n >= 9; t.r.visible = on; const tel = id === '11' || id === '11b'; phone.visible = tel; if (!on) return
    const [x, z, yaw] = gate ? AT.gateT : AT.T, side = n >= 12; t.place(id === '20' ? 6.05 : side ? x - .55 : x, id === '20' ? 10.2 : side ? z + .45 : z, yaw + (tel ? -.9 : 0) + (id === '20' ? -.75 : id === '21' ? .55 : 0), gate ? .115 : .004); let hx = .06 + .03 * sin(T0 * 5), hy = .05 * sin(T0 * 2), hz = .04 * sin(T0 * 3), lean = .04; const e = { troubled: .85, sad: .25, blink: blinks(T0, 2.6, .6) }
    const pray = () => t.both((sd, m) => t.hand(sd, [.03 * m, 1.16 + .012 * sin(T0 * 14), .27], [m, -1, -.2], [-.10 * m, .96, .25], [0, 0, -1], .06)), clasp = () => t.both((sd, m) => t.hand(sd, [.05 * m, 1.00, .26], [m, -.8, -.3], [-.75 * m, .45, .45], [0, 1, .1], .75))
    if (id === '9') { hx += .10; hy -= .1; t.hand('right', [-.20, 1.20 + .02 * sin(T0 * 9), .33], [-1, -1, -.2], [.1, .75, .6], [.6, .3, -.7], .22); t.hand('left', [.10, 1.0, .24], [1, -.8, -.3], [-.8, .3, .4], [0, 1, 0], .6) } else if (id === '10b') { hx += .16; lean = .10; clasp(); e.sad = .5 } else if (tel) { hx += .05; const TL = s.tel ?? TEL; t.hand('right', ...TL.hand); phone.position.set(...TL.at); phone.rotation.set(...TL.rot); t.hand('left', [.06, 1.18, .24], [1, -1, -.2], [-.6, .7, .3], [0, .3, -1], .9); e.sad = .65 }
    else if (id === '21') { const o = E(c, 0, .16); hx -= .14 * o; lean = -.10; e.surprised = .9; e.troubled = .5; e.blink = 0; t.hand('right', [-.05, 1.22, .24], [-1, -1, -.2], [.75, .6, .2], [-.3, .2, .9], .7, true); t.hand('left', [.27, 1.20, .27], [1, -1, -.2], [.25, .95, .2], [-1, .1, -.1], .12) } else if (id === '2') { hx += .13 * pulse(c, .1, .7); clasp() } else if (n >= 12) { clasp(); hy -= .1 } else pray()
    t.head(hx, hy, hz, lean); t.face(e, v, .8)
  }
  function police(s) {
    const { id, cueU: c, t: T0 } = s, n = parseInt(id), v = s.mouth.police ?? REST, r = cop.root, on = n >= 12; r.visible = on; note(0, false, 0); if (!on) return
    const me = v.amp > 0, e = { blink: blinks(T0, 3.4, 1), troubled: .3, firm: .3, sad: 0, lookDown: 0, lookLeft: 0, lookRight: 0, surprised: 0 }; let yaw = AT.P[2], hx = .02, hy = 0, hz = 0, take = me ? 'Talk' : 'Stand', a0 = me ? .2 + (T0 % 1.9) : .6, write = false
    if (id === '12') { e.firm = .5; e.troubled = .55; hx = .08 * pulse(c, .1, .8); hz = .06 } if (id === '13' || id === '15') { take = 'Stand'; e.surprised = .5; hx = -.09 * E(c, .1, .3); write = id === '13' } if (id === '14') { take = 'Stand'; e.surprised = .55; e.troubled = .8; e.firm = 0; hy = .25 * sin(c * 7); hx = -.03; write = true } if (id === '16') { take = 'Stand'; e.troubled = 1; e.firm = 0; e.sad = .3; hx = .10; hy = -.22 } if (id === '17' || id === '17b' || id === '19') { take = 'Stand'; e.troubled = .95; e.surprised = .3; hx = -.09; hy = .05 * sin(T0 * 7) } if (id === '18') { e.troubled = .9; hy = .5 * pulse(c, .1, .8) } if (id === '18b') { take = 'Stand'; e.troubled = 1; e.firm = 0; hx = .08; hy = .2 * sin(c * 5) } if (id === '20') { take = 'Stand'; yaw += .30 + .52 * E(c, 0, .20); hy = .25 + .33 * E(c, 0, .16); e.lookLeft = .3; e.troubled = 1; e.firm = 0 } if (id === '21' || n >= 22) { take = 'Stand'; e.troubled = .9; e.sad = .3; hx = .08 }
    r.position.set(AT.P[0], .004, AT.P[1]); cop.player.seek(take, a0, e); r.rotation.y = yaw; pb('head').rotation.x += hx; pb('head').rotation.y += hy * .7; pb('neck').rotation.y += hy * .3; pb('head').rotation.z += hz; note(write ? .3 : 0, write, 0); r.updateMatrixWorld(true)
    if (id === '16' || id === '18b') reach(r, r, 'right', [-.13, 1.60, .10], [-1, -.3, .2], [.45, .85, -.1], [.3, .1, 1], .5); if (id === '18') { const q = E(c, .05, .25); reach(r, r, 'right', [-.30 - .12 * q, 1.18, .30], [-1, -1, -.3], [-.8, .12, .55], [.1, 1, .1], .12) }
    for (const o of pl) for (const [q, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = VOW.includes(q) ? (v.w[q] ?? 0) * .95 : q === 'press' ? max(0, 1 - v.amp) : 0; r.updateMatrixWorld(true)
  }
  function mother(s) {
    const { id, cueU: c, t: T0 } = s, v = s.mouth.mama ?? REST, e = { blink: blinks(T0, 2.7, .2), troubled: .6, aa: 0 }; if (id === '6') { e.surprised = .55; e.troubled = .4 } if (id === '7') { e.troubled = .95; e.sad = .3 } if (id === '7b') { e.angry = .55; e.troubled = .4 } if (id === '23') { e.angry = .7; e.sad = .35; e.blink = pulse(c, .3, .85, .1) }
    const q = .9; for (const k0 of VOW) e[k0] = (v.w[k0] ?? 0) * q; mama.pose(0, 0, e); const h = mama.bone('head'); h.rotation.y += id === '6' ? .55 * sin(c * 5) : id === '7' ? .3 : id === '7b' ? .45 : 0; h.rotation.x += id === '23' ? -.18 * E(c, .05, .3) : .03 * sin(T0 * 6); mama.group.updateMatrixWorld(true)
  }
  return { k, cop, t, a, b, mama, pose(s) { kirara(s); friends(s); teacher(s); police(s); mother(s) }, hide(v) { if (v.no) for (const q of v.no) ({ K: k.group, A: a.r, B: b.r, T: t.r, P: cop.root }[q].visible = false) } }
}
