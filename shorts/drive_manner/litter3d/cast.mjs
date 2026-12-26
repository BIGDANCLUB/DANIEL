// DM-013 の演技。金森（運転席・夕方の道）、こわもての男（たすき・軍手・トング）。男はどならない・さわらない。
import * as T from 'three'
import { reach } from '../dm006/film/props.mjs'
import { ease as E } from '../aori3d/motion.mjs'
import { load } from '../sa3d/look.mjs'
import { canvas } from '../sa3d/stage.mjs'
import { kowamotePlayer } from '../cpp_avatar/kowamote/player.mjs'
import { VAN, SPOT, EVE } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, HK = [-.438, .759, .175]
const pulse = (t, a, b, d = .15) => E(t, a, a + d) * (1 - E(t, b - d, b)), blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11)
const mouths = (r) => { const l = []; r.traverse((o) => { if (o.morphTargetDictionary?.aa != null) l.push(o) }); return l }, set = (l, w) => { for (const o of l) for (const [k, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = w[k] ?? 0 }
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
function kFace(em, list, mood, v, t, x = {}) {
  const a = v.amp, e = { smile: { happy: .9 }, angry: { angry: .98 }, stunned: { surprised: .9, sad: .15 }, scream: { surprised: .75, sad: .5, angry: .2 }, crazy: { happy: .85, surprised: .45 }, awkward: { surprised: .30, sad: .45, angry: .15 }, smug: { happy: .55, angry: .35 }, tired: { sad: .8 } }[mood]
  em.resetValues(); for (const [k, q] of Object.entries({ ...e, blink: blinks(t, 3.3, .4), ...x })) em.setValue(k, q); em.update()
  const w = {}, g = { smile: .66, crazy: .8, smug: .6 }[mood] ?? .56; for (const k of VOW) w[k] = (v.w[k] ?? 0) * g
  if (mood === 'angry') { w.surprised = .20 * a; w.angry = .34 * a + .5 * (1 - a); w.sad = .5 * (1 - a) } else if (mood === 'scream') { w.surprised = .62 * a; w.aa = (w.aa ?? 0) + .2 * a; w.sad = 1 - a } else if (mood === 'stunned') { w.surprised = .25; w.sad = .5 * (1 - a) } else if (mood === 'awkward' || mood === 'tired') { w.sad = .66 * (1 - a); w.relaxed = .3 } else if (mood === 'smug') { w.happy = .4 * (1 - a); w.relaxed = .5 * (1 - a) } else { w.happy = .30 * a; w.relaxed = 1 - a }
  set(list, w)
}
function sash(bone, [rx, rz], y0, k, off = [0, 0, 0]) {     // ななめがけのたすき。胴をまわる帯
  const n = 96, W = .088, pos = [], uv = [], id = []; for (let i = 0; i <= n; i++) { const a = i / n * 2 * PI, x = rx * sin(a), z = rz * cos(a), y = y0 + k * sin(a); for (const s of [0, 1]) { pos.push(x * (1 + .02 * s), y + (s - .5) * W * 1.25, z); uv.push(i / n * 2, s) } if (i < n) id.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3) }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(id); g.computeVertexNormals()
  const map = canvas(2048, 256, (c, w, h) => { c.fillStyle = '#ffd21f'; c.fillRect(0, 0, w, h); c.fillStyle = '#d3202c'; c.fillRect(0, 0, w, 20); c.fillRect(0, h - 20, w, 20); c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 170px "Noto Sans CJK JP"'; c.fillText('町内清掃', 0, h / 2 + 6); c.fillText('町内清掃', w, h / 2 + 6); c.fillText('町内清掃', w / 2, h / 2 + 6) }); map.wrapS = T.RepeatWrapping
  const m = new T.Mesh(g, new T.MeshBasicMaterial({ map, side: T.DoubleSide, toneMapped: false })); m.position.set(...off); m.castShadow = true; m.frustumCulled = false; bone.add(m); return m
}
export async function createActors(base, make) {
  const root = base.root, [bg, kg, poses] = await Promise.all([load('../cpp_avatar/kowamote/out/kowamote_v1.vrm'), load('../cpp_avatar/kanamori/out/kanamori_v2.vrm'), fetch(new URL('../cpp_avatar/kanamori/out/poses.json', import.meta.url)).then((r) => r.json())]), stand = poses.poses.stand.bones
  // ---- 運転席の金森
  const K = base.kanamori, kb = (n) => K.actor.getObjectByName(n), restK = [], mk = mouths(K.actor); K.actor.traverse((o) => { if (o.isBone) restK.push([o, o.quaternion.clone()]) })
  // ---- 夕方の金森（立ち）
  const S = kg.scene, sb = (n) => S.getObjectByName(n), ms = mouths(S), sem = kg.userData.vrm.expressionManager; prep(S); root.add(S); const hipS = sb('hips').position.clone()
  // ---- こわもての男
  const B = bg.scene, bb = (n) => B.getObjectByName(n), P = kowamotePlayer(bg), bem = bg.userData.vrm.expressionManager, restB = []; P.vrm.update(0); prep(B); root.add(B); B.traverse((o) => { if (o.isBone) restB.push([o, o.quaternion.clone(), o.position.clone()]) }); B.traverse((o) => { if (o.isMesh && /Hands/.test(o.name)) { const f = (m) => { const q = m.clone(); q.color?.setRGB(1.6, 1.9, 2.3); q.shadeColorFactor?.setRGB(1.2, 1.35, 1.6); return q }; o.material = Array.isArray(o.material) ? o.material.map(f) : f(o.material) } })
  const sashB = sash(bb('chest'), [.262, .205], .075, .185, [0, 0, .030]), sashK = sash(sb('chest'), [.262, .200], .075, .185, [0, 0, .022])
  const tB = make.tongs(), tK = make.tongs(); B.add(tB.g); S.add(tK.g); const held = { can: make.can(), bento: make.bento(), paper: make.paper(9) }; for (const g of Object.values(held)) { B.add(g); g.scale.setScalar(1.25) }
  const map = new T.Mesh(new T.PlaneGeometry(.46, .34), new T.MeshBasicMaterial({ side: T.DoubleSide, toneMapped: false, map: canvas(920, 680, (c, w, h) => { c.fillStyle = '#f6f2e2'; c.fillRect(0, 0, w, h); c.strokeStyle = '#fff'; c.lineWidth = 34; c.fillStyle = '#cfe3c1'; for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) c.fillRect(30 + i * 222, 110 + j * 190, 190, 158); c.fillStyle = '#d3202c'; c.textAlign = 'center'; c.font = '900 74px "Noto Sans CJK JP"'; c.fillText('清掃マップ', w / 2, 82); c.font = '900 110px "Noto Sans CJK JP"'; c.fillText('2丁目', w * .66, 420) }) })); B.add(map); const letterB = new T.Mesh(new T.PlaneGeometry(.21, .285), new T.MeshBasicMaterial({ color: 0xfffaf0, side: T.DoubleSide, toneMapped: false })); letterB.position.set(0, 1.31, .565); letterB.rotation.set(-.25, 0, .04); B.add(letterB)
  function driver(s) {
    const { id, name, u, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of restK) o.quaternion.copy(q)
    let mood = n <= 3 ? 'smile' : n <= 8 ? (n === 5 || n === 6 ? 'smug' : 'crazy') : n === 9 ? 'awkward' : n <= 11 ? 'angry' : [13, 17, 21].includes(n) ? 'scream' : n === 27 ? 'crazy' : n === 28 ? 'stunned' : 'awkward', hx = .03 + .08 * a * sin(t * 13), hy = .03 * sin(t * 4), hz = .03 * sin(t * 5), lean = 0
    if (n === 1 || n === 5 || n === 7) { hy -= .35 * pulse(c, .02, .7); hz -= .07 } if (n === 2) { hz += .06 * sin(t * 7); hx -= .05 } if (n === 3) hx += .10; if (n === 8) { hx -= .16; hz += .06 } if (n === 9) { hx -= .08; hy += .30 } if (n === 10) { hx -= .10; hz += .08 }
    if (n === 11) hy -= .75 * E(c, .1, .35); if (n >= 12) hy -= .68; if (n === 13) { lean = -.20 * E(c, 0, .12); hx -= .10 } if (n === 14) { hy += .5 * sin(c * 9); hz += .06 } if (n === 17) { lean = .10; hx -= .06 } if (n === 20) hz += .05 * sin(t * 14); if (n === 21) { hx -= .20; hz += .05 * sin(t * 25) } if (n === 23) hx += .42 * pulse(c, .10, .95, .2); if (n === 27) { if (c < .45) hy += .45 * sin(c * 42); else hx += .22 * abs(sin(c * 22)) } if (n === 28) hx -= .04
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .4; kb('head').rotation.x += hx; kb('head').rotation.y += .66 * hy; kb('head').rotation.z += hz; kb('neck').rotation.y += .34 * hy; K.actor.updateMatrixWorld(true)
    const Fm = K.group.parent, hand = (side, d, pole, dir, th, bend, pt) => reach(K.actor, Fm, side, [HK[0] + d[0], HK[1] + d[1], HK[2] + d[2]], pole, dir, th, bend, pt), both = (f) => { for (const [sd, m] of [['left', 1], ['right', -1]]) f(sd, m) }
    if ([1, 5, 7].includes(n)) { const o = E(c, .0, .22); hand('right', [-.30 - .14 * o, .44 + .08 * sin(c * PI), .20 + .05 * o], [-1, -1, -.2], [-.9, .35, .15], [0, .6, .8], .15) }
    if (n === 3) hand('left', [.10 + .10 * sin(t * 6), .34, .44], [1, -1, -.1], [-.55, .1, .85], [0, 1, 0], .3)
    if (n === 8) both((sd, m) => hand(sd, [.17 * m, .56, .05], [m, .1, .1], [-.75 * m, .5, -.4], [0, .5, .6], .3))
    if (n === 13 || n === 17) both((sd, m) => hand(sd, [.22 * m, .50 + .01 * sin(t * 24), .30], [m, -1, -.2], [.1 * m, .95, .3], [m * .2, .1, -1], .12))
    if (n === 14 || n === 20) both((sd, m) => hand(sd, [.20 * m + .04 * sin(t * 15), .44, .32], [m, -1, -.2], [.08 * m, .95, .3], [m * .3, .1, -1], .10))
    if (n === 21) both((sd, m) => hand(sd, [.21 * m, .62 + .03 * sin(t * 18), .18], [m, -.7, 0], [-.1 * m, 1, 0], [m * .2, 0, -1], .15))
    if (n === 23) both((sd, m) => hand(sd, [.03 * m, .46, .28], [m, -1, -.2], [-.10 * m, .96, .25], [0, 0, -1], .06))
    kFace(K.vrm.expressionManager, mk, mood, v, t, { lookRight: n === 14 ? .6 * abs(sin(c * 9)) : 0, lookUp: n === 9 ? .4 : 0 })
  }
  function evening(s) {
    const { id, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kanamori ?? REST, a = v.amp; S.visible = n >= 29; if (!S.visible) return
    for (const [k, r] of Object.entries(stand)) sb(k).quaternion.fromArray(r.rotation); sb('hips').position.copy(hipS); let mood = 'tired', x = .95, z = EVE, yaw = .35, hx = .05 + .07 * a * sin(t * 13), hy = .03 * sin(t * 4), hz = .03 * sin(t * 5), lean = 0
    if (n === 29) { lean = .30 + .04 * sin(t * 3); hx -= .14; hz = .07 } if (n === 30) { hy += .4; mood = 'stunned'; lean = .12 } if (n === 31) { yaw = PI - .55 + .6 * (1 - E(c, 0, .25)); mood = 'angry'; lean = .08 } if (n === 32) { yaw = PI - .75; mood = 'scream'; hx -= .08 } if (n === 33) { yaw = .5; hy += .35 * E(c, .1, .4); mood = 'stunned' } if (n === 34) { yaw = .10; mood = 'scream'; lean = -.12; hx -= .26 }
    sb('spine').rotation.x += lean * .7; sb('chest').rotation.x += lean * .5; sb('head').rotation.x += hx; sb('head').rotation.y += hy * .7; sb('neck').rotation.y += hy * .3; sb('head').rotation.z += hz; S.position.set(x, .004, z); S.rotation.y = yaw; S.updateMatrixWorld(true)
    const hand = (side, d, pole, dir, th, bend = .3, pt) => reach(S, S, side, d, pole, dir, th, bend, pt); let T0 = [-.32, .92, .20], R0 = [.10, 0, 0]
    if (n === 32) { const b = .05 * sin(t * 14); T0 = [-.30, 1.78 + b, .10]; R0 = [PI - .5, 0, .2]; hand('right', [-.30, 1.70 + b, .06], [-1, -.5, -.1], [.1, 1, .2], [.4, .1, -1], 1.2); hand('left', [.27, 1.02, .08], [1, -.2, -.6], [-.8, -.5, .2], [0, .6, 1], .5) }
    else if (n === 31) { T0 = [-.22, 1.30, .46]; R0 = [-PI / 2 + .1, 0, .1]; hand('right', [-.24, 1.28, .36], [-1, -1, -.2], [.05, .1, 1], [0, 1, .1], 1.1); hand('left', [.30, 1.02, .10], [1, -.4, -.5], [.1, -.7, .6], [0, .6, .7], .7) }
    else if (n === 34) { hand('left', [.42, 1.72 + .02 * sin(t * 21), .10], [1, -.4, -.1], [.3, 1, .05], [.1, 0, -1], .15); hand('right', [-.40, 1.66, .10], [-1, -.4, -.1], [-.2, 1, .05], [.3, .1, -1], 1.2); T0 = [-.42, 1.74, .12]; R0 = [PI - .15, 0, -.25] }
    else { hand('right', [-.30, .99, .16], [-1, -.6, -.4], [.05, -.9, .4], [.3, .3, 1], 1.1); hand('left', n === 29 ? [.13, .98, -.13] : [.30, .95, .12], [1, -.3, -.7], n === 29 ? [-.8, -.4, -.3] : [.1, -.8, .5], [0, .5, .8], .35) }
    tK.g.position.set(...T0); tK.g.rotation.set(...R0); tK.open(n === 31 ? .5 + .5 * sin(t * 12) : .4); kFace(sem, ms, mood, v, t, n === 33 ? { lookLeft: .6 } : {})
  }
  function man(s) {
    const { id, name, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kowamote ?? REST, pick = n === 4 || n === 6; B.visible = pick || n >= 11 || n === 9 && name === 'far'; if (!B.visible) return
    for (const [o, q, p] of restB) { o.quaternion.copy(q); o.position.copy(p) } for (const m of [1, -1]) bb((m > 0 ? 'left' : 'right') + 'UpperArm').rotation.z -= m * 1.27; for (const g of Object.values(held)) g.visible = false; map.visible = false; letterB.visible = false
    let x = .46, z = VAN.z + ([13, 23, 27].includes(n) || n === 11 && name === 'kWin' ? .62 : -.22), yaw = -PI / 2, hx = .10, hy = 0, hz = 0, lean = 0; if (pick) { x = SPOT[0] + .24; z = SPOT[1] - .52; yaw = 0; lean = .42 } if (n === 9) { x = .9; z = 74; yaw = PI; bb('head').rotation.x -= .06 } if (n >= 29) { x = n === 33 ? 1.75 : 1.85; z = n === 34 ? EVE - .55 : EVE + .15; yaw = n === 30 ? -1.15 : n === 34 ? .05 : -PI / 2 + .25 } if (n >= 12 && n <= 28) lean = .16
    B.position.set(x, .004, z); B.rotation.set(0, yaw, 0); bb('spine').rotation.x += lean * .6; bb('chest').rotation.x += lean * .5; bb('head').rotation.x += hx + .012 * sin(t * 2); bb('head').rotation.y += hy; B.updateMatrixWorld(true)
    const hand = (sd, d, pole, dir, th, bend = .3, pt) => reach(B, B, sd, d, pole, dir, th, bend, pt); let T0 = [-.31, .95, .14], R0 = [.05, 0, 0], open = .3; const give = (g, d) => { g.visible = true; g.position.set(...d) }
    if (pick) { const y = s.lift ? .30 * E(s.lift, 0, 1) : .16 * (1 - E(s.drop ?? 1, .45, .85)); T0 = [-.24, .665 + y, .52]; R0 = [0, 0, 0]; open = s.lift ? .30 : 1 - .7 * E(s.drop ?? 1, .8, .98); hand('right', [-.24, .69 + y, .50], [-1, -.2, -.7], [.05, -.95, .3], [.3, .2, 1], 1.0); hand('left', [.27, .80, .10], [1, -.3, -.7], [0, -.95, .2], [0, .3, 1], .4); if (s.lift || n === 6) { const g = n === 6 ? held.bento : held.can; give(g, [-.24, .045 + y, .52]); g.rotation.set(0, .5, n === 6 ? .35 : PI / 2) } }
    else if (n === 11) { const kn = .035 * abs(sin(c * PI * 4)); hand('right', [-.16, 1.40, .30 + kn], [-1, -1, -.2], [.1, .8, .45], [.5, .1, -1], 1.25) }
    else if ([12, 13, 14, 15].includes(n)) { const g = held.can; give(g, [-.09, 1.27, .56]); g.rotation.set(.1, .6, .05); hand('right', [-.13, 1.22, .46], [-1, -1, -.2], [.25, .35, .9], [.1, 1, .3], .75); if (n === 15) bb('head').rotation.z += .05 }
    else if (n === 16) { letterB.visible = true; for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.09 * m, 1.22, .42], [m, -1, -.2], [-.25 * m, .4, .85], [0, 1, .2], .6) }
    else if (n === 18 || n === 19) { const j = n === 19 ? abs(sin(c * PI * 3)) : 0, g = n === 19 && c > .5 ? held.paper : held.bento; give(g, [-.06, 1.24, .50 + .12 * j]); g.rotation.set(.3, .3, 0); hand('right', [-.12, 1.20, .42 + .10 * j], [-1, -1, -.2], [.25, .25, .95], [0, 1, 0], .5) }
    else if (n === 22) { hand('left', [.50, 1.02, .10], [1, -.6, -.4], [.85, -.35, .3], [0, 1, .2], .1); bb('head').rotation.y += .45 * pulse(c, .1, .7) } else if (n === 24) { hand('right', [-.20, 1.28, .38], [-1, -1, -.2], [.1, .95, .2], [.3, .1, -1], .06); bb('head').rotation.y += .16 * sin(c * PI * 3) }
    else if (n === 25) hand('left', [.02, 1.26, .24], [1, -1, .1], [-.8, .4, .1], [0, .4, 1], .8, true); else if (n >= 26 && n <= 28) { T0 = [-.10, 1.36, .56]; R0 = [0, 0, .12]; open = .2; hand('right', [-.12, 1.32, .47], [-1, -1, -.2], [.2, .3, .93], [.1, 1, .2], 1.0) }
    else if (n === 30) { map.visible = true; map.position.set(0, 1.34, .42); map.rotation.set(-.45, 0, 0); for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.24 * m, 1.25, .36], [m, -1, -.2], [-.15 * m, .5, .85], [-m * .3, .9, .2], .7) }
    if (![4, 6, 11, 26, 27, 28].includes(n) && n !== 30) { if (n >= 29 || n === 22 || n === 25) hand('right', [-.31, .99, .12], [-1, -.5, -.5], [.05, -.95, .25], [.3, .2, 1], 1.0) } const hide = [11, 12, 13, 14, 15, 16, 18, 19, 24, 30].includes(n); tB.g.visible = !hide; if (!hide && !pick && n < 26 || n === 29 || n > 30) { T0 = [-.31, .96, .14] } tB.g.position.set(...T0); tB.g.rotation.set(...R0); tB.open(open)
    const a = v.amp; bem.resetValues(); for (const [k, q] of Object.entries({ blink: 0, angry: n >= 12 ? .12 : 0, happy: [24, 26, 30].includes(n) ? .35 * (1 - a) : 0 })) bem.setValue(k, q); for (const k of VOW) bem.setValue(k, (v.w[k] ?? 0) * .7); bem.update()
  }
  return { K, S, B, sb, bb, kb, pose(s) { driver(s); evening(s); man(s) }, hide(v) { K.group.visible = !v.top && !v.noK && !S.visible; if (v.no) for (const q of v.no) ({ S, B }[q].visible = false) } }
}
