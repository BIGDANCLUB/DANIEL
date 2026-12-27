// DM-016 の演技。キララ（ワゴンの運転席）、店員（mob2 の色ちがい）、店長（mob1）、後ろの男（mob1）・女（mob2）。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { galmomPlayer } from '../cpp_avatar/galmom/player.mjs'
import { load } from '../sa3d/look.mjs'
import { person } from '../lot3d/cast.mjs'
import { reach, seatbelt } from '../dm006/film/props.mjs'
import { driverPlayer } from '../cpp_avatar/mobs/driver.mjs'
import { minaseDriver } from '../cpp_avatar/minase_driver.mjs'
import { ease as E } from '../aori3d/motion.mjs'
import { smooth, nudge, mix, glide, grip, carry, between } from '../cpp_avatar/glide.mjs'
import { KIT, SHOP, WIN, cup } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, M = '../cpp_avatar/mobs/out/', HR = [-.361, .726, .115]
const pop = (k, a = 0, d = .15) => smooth(k, a, a + d * 2.4), tap = nudge, blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11)
const mouths = (r) => { const l = []; r.traverse((o) => { if (o.morphTargetDictionary?.aa != null) l.push(o) }); return l }, set = (l, w) => { for (const o of l) for (const [k, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = w[k] ?? 0 }
const HAIR = '^0[67].*\\|mob2 \\| (Hair|Crown highlights|Two sided)', COAT = '^(09|10|11).*\\|mob2 \\| (Tailoring|Two sided)', CLERK = { [HAIR]: [1.5, 1.1, .8], [COAT]: [2.6, 1.05, .16], '^17.*Tailoring': [2.4, 2.2, 2.0] }
function visor(b, color) {      // 店員のサンバイザーとインカム
  const g = new T.Group(), m = new T.MeshStandardMaterial({ color, roughness: .6, side: T.DoubleSide }); const band = new T.Mesh(new T.CylinderGeometry(.108, .112, .045, 48, 1, true), m); band.scale.z = 1.16; g.add(band); const s = new T.Shape(); s.absellipse(0, 0, .112, .105, 0, PI, false); const h = new T.Path(); const brim = new T.Mesh(new T.RingGeometry(.106, .172, 40, 1, PI + .62, PI - 1.24), m); brim.rotation.x = PI / 2 + .26; brim.scale.y = -1.18; brim.position.set(0, .010, 0); void h; brim.castShadow = band.castShadow = true; g.add(brim); b.add(g); return g
}
export async function createActors(root, { wagon, rig, man, lady, kit }) {
  const [gg, m1, clerk, boss] = await Promise.all([new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(new URL('../cpp_avatar/galmom/out/galmom_v1.vrm', import.meta.url).href), load(M + 'mob1_v1.vrm'), person(M + 'mob2_v1.vrm', CLERK), person(M + 'mob1_v1.vrm')]); root.add(clerk.r, boss.r)
  const pl = galmomPlayer(gg), R = gg.scene, rb = (n) => R.getObjectByName(n), mr = mouths(R), car = rig.car; R.traverse((o) => { if (!o.isMesh) return; o.castShadow = true; o.frustumCulled = false; for (const m of [o.material].flat()) m.toneMapped = false }); const belt = seatbelt(car.userData); car.add(R, belt)
  const isArm = (n) => /^(left|right)(Shoulder|UpperArm|LowerArm|Hand|Thumb|Index|Middle|Ring|Little)/.test(n), arms = []; R.traverse((o) => { if (o.isBone && isArm(o.name)) arms.push(o) }); const take = (name, t) => { pl.seek(name, t); return new Map(arms.map((o) => [o, o.quaternion.clone()])) }, FOLD = take('FoldArms', 2.5), RANT = take('Rant', .9), wear = (m, f, side) => { for (const [o, q] of m) if (!side || o.name.startsWith(side)) o.quaternion.slerp(q, f) }
  const phone = new T.Mesh(new T.BoxGeometry(.074, .152, .009), new T.MeshStandardMaterial({ color: 0xff8fc0, roughness: .35 })); phone.castShadow = true; car.add(phone); const cupK = cup(1.12), cupC = cup(1.12); car.add(cupK); clerk.r.add(cupC)
  const v1 = visor(clerk.b('head'), 0x12868a), v2 = visor(boss.b('head'), 0x12868a); for (const v of [v1, v2]) v.position.set(0, .150, .012)
  const seat = (g, c) => { const k = c.getObjectByName('World'), d = driverPlayer(g, k.userData); d.group.traverse((o) => { if (o.isMesh) { o.frustumCulled = false; for (const m of [o.material].flat()) m.toneMapped = false } }); k.add(d.group); return d }, A = seat(m1, lady), Mi = await minaseDriver(man)
  const at = (d) => [HR[0] + d[0], HR[1] + d[1], HR[2] + d[2]], V = new T.Vector3()
  const G = glide(R), GC = glide(clerk.r), GB = glide(boss.r), HAND = rb('rightHand'), GRIP = {}, BEFORE = { 2: '1', 3: '2', 7: '6', 19: '18', 20: '19' }, FRONT = [1, 2, 3, 19, 20, 29, 33]
  function solve(s) {
    const { id, name, t } = s, n = parseInt(id), k = s.ct ?? 0, v = s.mouth.kirara ?? REST, a = v.amp, hot = n === 18 || n === 22, f = { angry: hot ? .95 : 0, blink: blinks(t, 3.0, .9), lookDown: 0, lookLeft: 0, lookRight: 0, lookUp: 0, happy: hot ? 0 : .55, surprised: 0, rant: 0 }
    if (n === 1 || n === 2) { f.happy = .65; f.lookUp = .35 * abs(sin(k * 2)) } if (n === 6 || n === 13) { f.happy = 0; f.angry = .45 } if (n === 9) { f.surprised = .5; f.happy = .1 } if (n === 11) f.happy = .7; if ([3, 4, 25, 27, 29].includes(n)) f.happy = .95; if (n === 33) { f.happy = 0; f.angry = .12; f.blink = k < .75 ? E(k, .1, .25) * (1 - E(k, .75, .9)) : 0 }
    pl.seek('Drive', 0, f); belt.visible = true; phone.visible = n === 19 || n === 20; cupK.visible = n === 33 && name !== 'end'; if (hot) { wear(FOLD, 1, 'left'); wear(RANT, pop(k, .02, .16), 'right') } if (n === 13) wear(FOLD, 1)
    let hx = .02 + .03 * a * sin(t * 6) + .10 * tap(k), hy = .025 * sin(t * 2.3), hz = .02 * sin(t * 3); const right = n >= 4 && ![19, 20, 29, 33].includes(n); if (right) hy -= name === 'kFront' || name === 'kClose' ? .42 : name === 'kSide' ? .10 : .62
    if (n === 1) { hz += .13 * pop(k, .05, .2); hy += .08 * sin(k * 3) } if (n === 2) { hz += .15 * sin(k * 6); hx -= .05 } if (n === 3) { hy += .55 * pop(k, .02, .14); hx -= .06 } if (n === 4) { hy += .20 * sin(k * 5); hx -= .05 * sin(k * 4) } if (n === 7) hz += .10 - .20 * smooth(k, 1.25, 1.65); if (n === 9) hy += .15 * sin(k * 9) * tap(k * .3); if (n === 11) { hz += .12; hx += .05 } if (n === 13) { hz -= .14; hx -= .10; hy += .15 * sin(k * 6.5) } if (hot) { hx += .06; hz -= .06 } if (n === 19) { hx += .20 - .16 * smooth(k, .50, 1.14); hz += .06 } if (n === 20) { hz += .14; hx -= .05 } if (n === 25) { hx += .12 * tap(k * .5) } if (n === 27) hz += .13 * pop(k, .1, .15); if (n === 29) { hz -= .16; hx -= .05 } if (n === 33) { hx += .02 - .18 * smooth(k, .10, .50) * (1 - smooth(k, .85, 1.25)); hz += .13 * smooth(k, .95, 1.35) }
    rb('head').rotation.set(hx, hy, hz); R.updateMatrixWorld(true); const h = car.worldToLocal(rb('head').getWorldPosition(V)).toArray(), hd = (d) => [h[0] + d[0], h[1] + d[1], h[2] + d[2]], hand = (sd, p, pole, dir, th, bend, pt) => reach(R, car, sd, p, pole, dir, th, bend, pt)
    if (n === 4) hand('right', hd([-.13, -.17, .13]), [-1, -1, -.2], [.5, .85, .1], [-.3, .2, .9], .55); if (n === 6 || n === 7) { const y = .03 * sin(k * 7); hand('right', at([-.24 - .05 * pop(k, 0, .15), .44 + y, .30]), [-.6, -1, -.2], [-.85, .20, .45], [.1, 1, .1], .95, true) } if (n === 9) hand('right', at([-.13 + .05 * sin(k * 11), .50, .30]), [-1, -1, -.2], [-.15 + .4 * sin(k * 11), .92, .2], [.3, .2, -.9], .10); if (n === 11) hand('right', at([-.17, .42, .27]), [-1, -1, -.2], [.10, .92, .35], [.4, .3, -.8], .30)
    if (n === 19 || n === 20) {          // 電話：ひざの前で見る → 弧をえがいて耳へ。手と電話は一緒に動く
      const q = n === 20 ? 1 : smooth(k, .50, 1.14), o = sin(PI * q), p = mix(at([-.05, .33, .30]), hd([-.165, -.04, .055]), q); p[0] -= .05 * o; p[2] += .05 * o
      hand('right', p, [-.42, -1, .12], mix([.2, .85, .45], [.10, .84, .54], q), mix([-.8, .2, .5], [.05, .25, -1], q), .70); R.updateMatrixWorld(true)
      if (GRIP.ear) carry(HAND, phone, between(GRIP.lap, GRIP.ear, q)); else { phone.position.set(...(q > .5 ? hd([-.128, .035, .085]) : at([-.015, .40, .315]))); phone.rotation.set(...(q > .5 ? [-.50, 1.35, 0] : [-.42, .10, 0])) }
    }
    if (n === 25) { const q = pop(k, .28, .15); hand('right', at([-.13, .40 + .12 * q, .30]), [-1, -1, -.2], [.05, .97, .20], [.4, .2, -.9], 1.25, true) } if (n === 27) hand('right', at([-.12, .50 + .03 * pop(k, .1, .15), .31]), [-1, -1, -.2], [.05, .97, .20], [.4, .2, -.9], 1.25, true)
    if (n === 29) { hand('right', hd([-.20, -.03, .16]), [-1, -1, -.1], [.12, .98, .10], [.4, .1, -.9], 1.3); for (const f of ['Index', 'Middle']) for (const j of ['Proximal', 'Intermediate', 'Distal']) rb('right' + f + j).rotation.set(0, j === 'Proximal' ? (f === 'Index' ? .16 : -.16) : 0, 0) }
    if (cupK.visible) { const q = smooth(k, 0, .45) * (1 - .85 * smooth(k, .88, 1.30)), p = [h[0] - .03 - .07 * (1 - q), h[1] - .085 - .10 * (1 - q), h[2] + .165 + .05 * (1 - q)]; hand('right', [p[0] - .058, p[1] + .020, p[2] + .004], [-1, -1, -.2], [.80, .30, .52], [-.2, .95, .1], .85); cupK.position.set(p[0], p[1], p[2]); cupK.rotation.set(-.55 * q, 0, 0) }
    R.updateMatrixWorld(true); return { n, hot, a, v }
  }
  function kirara(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, B = .50; let held = null
    if (k < B) { solve({ ...s, id: BEFORE[n] ?? (FRONT.includes(n) ? 'rest' : '40'), ct: BEFORE[n] ? 2.2 + k : k, mouth: {} }); G.save() }
    const { hot, a, v } = solve(s), prop = phone.visible ? phone : cupK.visible ? cupK : null
    if (k < B) { if (prop) { prop.updateMatrixWorld(true); held = grip(HAND, prop) } G.blend(smooth(k, 0, B)); if (prop) carry(HAND, prop, held) }
    const w = { rant: (hot ? .70 : 0) * a, angry: hot ? 1 - a : n === 13 || n === 6 ? .6 * (1 - a) : 0, happy: !hot && ![6, 13, 33].includes(n) ? .5 * (1 - a) : 0 }; for (const q of VOW) w[q] = (v.w[q] ?? 0) * (hot ? .54 : .66); set(mr, w); R.updateMatrixWorld(true)
  }
  root.updateMatrixWorld(true); for (const [key, ct] of [['lap', 0], ['ear', 3]]) { solve({ id: '19', name: 'kFront', t: 0, ct, mouth: {} }); phone.updateMatrixWorld(true); GRIP['_' + key] = grip(HAND, phone) } GRIP.lap = GRIP._lap; GRIP.ear = GRIP._ear
  function staff(s) {
    const k = s.ct ?? 0, n = parseInt(s.id), B = n === 24 ? .85 : .50, ease = k < B && s.name !== 'pick' && n !== 28; if (ease) { pose(s, n === 31 ? '28' : '40'); GC.save(); GB.save() } pose(s, s.id); if (ease) { GC.blend(smooth(k, 0, B)); GB.blend(smooth(k, 0, B)) }
  }
  function pose(s, as) {
    const { t } = s, n = parseInt(as), k = s.ct ?? 0, v = s.mouth.clerk ?? REST, u = s.mouth.boss ?? REST, out = s.name === 'pick'; clerk.r.visible = s.inside || out; boss.r.visible = s.inside; cupC.visible = n === 32; if (!clerk.r.visible) return
    const bob = .10 * tap(k); if (out) clerk.place(SHOP + WIN, 12.96, PI, .06); else clerk.place(KIT - .52, 0, .10); let hx = .03 * sin(t * 3) + bob, hy = .04 * sin(t * 2), hz = .03 * sin(t * 2.6), lean = .02; const e = { happy: .6 * (1 - .4 * v.amp), blink: blinks(t, 2.7, .3) }
    if (n === 8) { clerk.hand('right', [-.12 + .05 * sin(k * 12), 1.16, .40], [-1, -1, -.2], [.5, .1, .85], [0, 1, 0], .7, true); hy += .30 } else if (n === 12) clerk.both((sd, m) => clerk.hand(sd, [.10 * m, 1.18, .28], [m, -1, -.2], [-.15 * m, .93, .3], [m * .2, .1, -1], .10)); else if (n === 21) { e.happy = 0; e.troubled = .9; e.sad = .3; hx += .06; clerk.both((sd, m) => clerk.hand(sd, [.04 * m, 1.14 + .01 * sin(t * 9), .27], [m, -1, -.2], [-.10 * m, .96, .25], [0, 0, -1], .06)) } else if (n === 26) { e.happy = .9; e.surprised = .4; lean = .26; clerk.both((sd, m) => clerk.hand(sd, [.15 * m, 1.10, .36], [m, -1, -.2], [-.2 * m, .85, .5], [m * .2, .2, -1], .9)) } else if (n === 28 || n === 31) { e.happy = 0; e.surprised = n === 28 ? .95 : .2; e.troubled = .6; e.blink = n === 28 ? 0 : e.blink; hx = -.02; hy = hz = 0 } else if (n === 24) { e.happy = 0; e.sad = .8; e.troubled = .6; hx += .16 } else if (out) { e.happy = 0; e.troubled = .85; e.sad = .55; hx += .12; lean = .10; const z = .10 * (1 - smooth(k, 0, .55)); clerk.hand('right', [-.09, 1.28 - .3 * z, .46 - z], [-1, -1, -.2], [.25, .30, .92], [.1, 1, .2], .8); clerk.hand('left', [.10, 1.25 - .3 * z, .40 - z], [1, -1, -.2], [-.4, .3, .85], [0, 1, .1], .5); cupC.position.set(-.03, 1.245 - .3 * z, .555 - z) }
    if (![8, 12, 21, 26].includes(n) && !out) clerk.both((sd, m) => clerk.hand(sd, [.09 * m, 1.02, .24], [m, -.8, -.3], [-.75 * m, .40, .45], [0, 1, .1], .6)); clerk.head(hx, hy, hz, lean); clerk.face(e, v, .85)
    if (!boss.r.visible) return; boss.place(KIT + .52, 0, -.10); const b = { troubled: .6, blink: blinks(t, 3.1, 1.2) }; let bx = .03 * sin(t * 2.4), by = .04 * sin(t * 1.7), bz = 0, bl = .03
    if (n === 24) { b.sad = .8; b.troubled = 1; bx = .08 + .04 * sin(t * 9); bl = .18; boss.both((sd, m) => boss.hand(sd, [.16 * m, 1.55, .10], [m, -.5, 0], [-.35 * m, .85, .1], [m * .1, .1, -1], .35)) } else if (n === 26) { b.happy = .5; b.surprised = .6; b.troubled = 0; bl = .26; boss.both((sd, m) => boss.hand(sd, [.15 * m, 1.12, .36], [m, -1, -.2], [-.2 * m, .85, .5], [m * .2, .2, -1], .9)) } else if (n === 28) { b.surprised = .95; b.blink = 0; bx = by = 0 } else if (n === 31) { b.sad = .75; b.troubled = 1; bx = .10 + .025 * sin(t * 14); boss.both((sd, m) => boss.hand(sd, [.05 * m, 1.04 + .006 * sin(t * 14), .26], [m, -.8, -.3], [-.75 * m, .45, .45], [0, 1, .1], 1.1)) } if (![24, 26, 31].includes(n)) boss.both((sd, m) => boss.hand(sd, [.08 * m, 1.02, .24], [m, -.8, -.3], [-.75 * m, .40, .45], [0, 1, .1], .6)); boss.head(bx, by, bz, bl); boss.face(b, u, .85)
  }
  function drive(d, v, s, e0, look, i) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const q of VOW) e[q] = (v.w[q] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  return { R, A, Mi, clerk, boss, pose(s) {
    const n = parseInt(s.id), k = s.ct ?? 0, t = s.t, m = s.mouth, j = m.otoko?.amp ?? 0; kirara(s); staff(s)
    if (lady.visible) drive(A, m.otoko ?? REST, s, n === 23 ? { troubled: .9, sad: .5 } : { angry: .75, surprised: .35 * j }, [n === 23 ? .16 * smooth(k, 0, .5) : -.05 + .12 * tap(k) + .025 * sin(t * 6), .05 * sin(t * 4), n === 23 ? .12 * smooth(k, .1, .6) : .03 * sin(t * 5)], 0)
    if (man.visible) { const v = m.minase ?? REST, blink = blinks(t, 2.9, .7); Mi.pose({ t, k, voice: v, ...(n === 14 ? { face: { worried: .8, blink }, look: [.20 * smooth(k, 0, .4) * (1 - smooth(k, .9, 1.3)) + .02 * sin(t * 4), .22 * smooth(k, 0, .4) * (1 - smooth(k, .9, 1.3)), .04 * sin(t * 3)] } : n === 30 ? { face: { surprised: 1, gasp: 1, blink: 0 }, look: [-.10 * smooth(k, 0, .3), 0, .03 * sin(t * 5)], act: (h, q, open) => { h('right', [-.10, .44, .20], [-1, -1, -.2], [.75, .65, -.1], [0, .5, -1], .1); open('right') } } : { face: { worried: .7, blink }, look: [.03 * sin(t * 2) + .10 * smooth(k, .2, .8), .10 * sin(t * 1.5), .10 * smooth(k, .1, .6)] }) }) }
  }, hide() { R.visible = belt.visible = true } }
}
