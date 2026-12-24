// DM-009 の演技。金森：敬語の作り笑い → いらだち → 怒鳴る → 絶叫 → やけくその笑顔。キララ：低く冷たく、動じない。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { galmomPlayer } from '../cpp_avatar/galmom/player.mjs'
import { reach, seatbelt } from '../dm006/film/props.mjs'
import { ease as E } from '../aori3d/motion.mjs'
const { sin, cos, PI } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }
const pulse = (t, a, b, d = .15) => E(t, a, a + d) * (1 - E(t, b - d, b)), blinks = (t, p, o = 0) => 1 - E(Math.abs(((t + o) % p) - p * .5), .02, .11)
const mouths = (root) => { const l = []; root.traverse((o) => { if (o.morphTargetDictionary?.aa != null) l.push(o) }); return l }
const set = (list, w) => { for (const o of list) for (const [k, i] of Object.entries(o.morphTargetDictionary)) o.morphTargetInfluences[i] = w[k] ?? 0 }
const HK = [-.438, .759, .175], HR = [-.361, .726, .115]
export async function createActors(base, wagon, rig) {
  // ---- 金森（5話と同じ着座。base.kanamori）
  const K = base.kanamori, kb = (n) => K.actor.getObjectByName(n), restK = []
  K.actor.traverse((o) => { if (o.isBone) restK.push([o, o.quaternion.clone()]) }); const mk = mouths(K.actor)
  // ---- キララ
  const g = await new GLTFLoader().register((p) => new VRMLoaderPlugin(p)).loadAsync(new URL('../cpp_avatar/galmom/out/galmom_v1.vrm', import.meta.url).href)
  const pl = galmomPlayer(g), R = g.scene, rb = (n) => R.getObjectByName(n), mr = mouths(R), car = rig.car
  R.traverse((o) => { if (!o.isMesh) return; o.castShadow = true; o.frustumCulled = false; for (const m of [o.material].flat()) m.toneMapped = false })
  const belt = seatbelt(car.userData); car.add(R, belt)
  const isArm = (n) => /^(left|right)(Shoulder|UpperArm|LowerArm|Hand|Thumb|Index|Middle|Ring|Little)/.test(n), arms = []
  R.traverse((o) => { if (o.isBone && isArm(o.name)) arms.push(o) })
  const take = (name, t) => { pl.seek(name, t); return new Map(arms.map((o) => [o, o.quaternion.clone()])) }
  const FOLD = take('FoldArms', 2.5), POINT = take('Point', .95), RANT = take('Rant', .9)
  const wear = (m, f, side) => { for (const [o, q] of m) if (!side || o.name.startsWith(side)) o.quaternion.slerp(q, f) }
  const at = (H, d) => [H[0] + d[0], H[1] + d[1], H[2] + d[2]]
  function kanamori(s) {
    const { id, name, u, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kanamori ?? REST, a = v.amp; for (const [o, q] of restK) o.quaternion.copy(q)
    const loud = a * (n >= 4 && n <= 21 ? 1 : .4), F = K.group.parent
    let mood = n <= 1 ? 'smile' : [2, 4, 5, 6, 9, 10, 11, 13, 14, 16, 17].includes(n) ? 'angry' : [20, 21, 25].includes(n) ? 'scream' : [22, 23].includes(n) ? 'crazy' : n === 24 ? 'frozen' : 'stunned'
    if (n === 26) mood = 'scream'
    let hx = .03 + .10 * loud * sin(t * 13), hy = .03 * sin(t * 4), hz = .03 * sin(t * 5), lean = 0
    if (id === '1') { hx += .20 * pulse(c, .1, .55); hz -= .10; hy -= .12 }
    if (mood === 'angry') { lean = .10 + .05 * loud; hx -= .04 }
    if (id === '2') { hy -= .55 * pulse(c, .1, .7); }
    if (id === '9' || id === '13') { const o = pulse(c, .05, .62, .16); hy += .95 * o; hx -= .04 * o }
    if (mood === 'stunned') { hx -= .10; hz += .05 * sin(t * 3) }
    if (mood === 'scream') { lean = -.10; hx -= .22 + .05 * sin(t * 31); hz += .05 * sin(t * 27) }
    if (mood === 'crazy') { hz += .11 * sin(t * 6); hx -= .07; lean = .05 }
    if (id === '11') { hx += .12 * Math.abs(sin(c * PI * 3)) }
    if (name === 'kIn') hy += .42; if (name === 'kRage') hy += .26; if (name === 'kWin') hy -= .55
    kb('spine').rotation.x += lean * .7; kb('chest').rotation.x += lean * .4
    kb('head').rotation.x += hx; kb('head').rotation.y += .66 * hy; kb('head').rotation.z += hz; kb('neck').rotation.y += .34 * hy
    K.actor.updateMatrixWorld(true)
    const hand = (side, d, pole, dir, th, bend, point) => reach(K.actor, F, side, at(HK, d), pole, dir, th, bend, point), up = E(c, .02, .2), sh = .012 * sin(t * 19) * loud
    if (['5', '6', '10', '14'].includes(id)) { const j = .06 * sin(c * PI * (id === '14' ? 6 : 4)); hand('right', [-.25 + .02 * (1 - up), .40 + .05 * up + sh, .34 + .08 * up + j], [-1, -1, -.2], [-.38, .10, 1], [.2, 1, .1], .75, true) }
    if (id === '9' || id === '13') { const j = .03 * sin(c * PI * 5); hand('right', [-.23, .60 + j, .21], [-1, -.9, .1], [.20, .42, -1], [-.3, 1, .3], .95, false) }
    if (id === '11') { const b = Math.abs(sin(c * PI * 3)); for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.17 * m, .36 + .13 * b, .40], [m, -1, -.2], [-.2 * m, -.15, 1], [0, 1, .3], 1.05) }
    if (id === '17') hand('right', [-.12, .47 + sh, .42], [-1, -1, -.2], [.05, .12, 1], [-.1, 1, .1], .8, true)
    if (id === '20' || id === '21') for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.165 * m, .705 + .01 * sin(t * 23), .10], [m, -.5, .3], [-.30 * m, 1, -.12], [-.1 * m, .1, -1], .45)
    if (id === '22') for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.27 * m, .44 + .05 * sin(t * 9 + m), .36], [m, -1, -.2], [.25 * m, .55, .8], [m, .25, -.3], .18)
    if (id === '23' || id === '24') for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [(.30 + .04 * E(c, 0, .3)) * m, .48, .30], [m, -1, -.2], [.5 * m, .6, .55], [m, .2, -.5], .14)
    if (id === '25' || id === '26') { const b = .5 + .5 * sin(t * 15); for (const [sd, m] of [['left', 1], ['right', -1]]) hand(sd, [.19 * m, .55 + .06 * b, .35], [m, -1, -.2], [-.15 * m, .9, .4], [m, .1, .2], .85) }
    const e = { smile: { happy: .9 }, angry: { angry: .98 }, stunned: { surprised: .85, sad: .15 }, scream: { surprised: .75, sad: .5, angry: .2 }, crazy: { happy: .85, surprised: .45 }, frozen: { happy: .55, surprised: .6, sad: .25 } }[mood]
    const bl = mood === 'scream' && id !== '26' ? .75 * pulse(c, .3, .8, .1) : blinks(t, 3.3, .4), em = K.vrm.expressionManager; em.resetValues()
    for (const [k, x] of Object.entries({ ...e, blink: bl, lookLeft: id === '9' || id === '13' ? .6 * pulse(c, .05, .6) : 0, lookRight: id === '2' ? .5 : 0 })) em.setValue(k, x); em.update()
    const w = {}, k0 = { smile: .66, crazy: .8, frozen: .6 }[mood] ?? .56; for (const k of VOW) w[k] = (v.w[k] ?? 0) * k0
    if (mood === 'angry') { w.surprised = .20 * a; w.angry = .34 * a + .5 * (1 - a); w.sad = .5 * (1 - a) } else if (mood === 'scream') { w.surprised = .62 * a; w.aa = (w.aa ?? 0) + .2 * a; w.sad = 1 - a } else if (mood === 'stunned') { w.sad = .68; w.relaxed = .32 } else { w.happy = .30 * a; w.relaxed = 1 - a }
    set(mk, w)
  }
  function kirara(s) {
    const { id, name, u, cueU: c, t } = s, n = parseInt(id), v = s.mouth.kirara ?? REST, a = v.amp, hot = n === 18 || n === 19
    const face = { angry: hot ? .95 : .62, blink: blinks(t, 3.0, .9), lookDown: 0, lookLeft: 0, lookRight: 0, lookUp: 0, happy: 0, rant: 0 }
    if (id === '7' || id === '8') face.lookDown = id === '7' ? .8 : 0; if (id === '15') { face.lookUp = .6 * pulse(c, .05, .6); face.lookLeft = .5 * pulse(c, .05, .6) }
    if (id === '18') { face.angry = .35 + .5 * E(c, .4, .8); face.surprised = .5 * (1 - E(c, .45, .8)) } if (id === '24') face.angry = .30
    pl.seek('Drive', 0, face); belt.visible = true
    const fold = [3, 4, 5, 6, 9, 10, 11, 12, 13, 14, 16, 17, 20, 21, 22, 23, 24, 25, 26].includes(n) ? 1 : 0
    if (fold) wear(FOLD, 1); if (id === '18') { wear(FOLD, 1 - E(c, .3, .5)); wear(RANT, E(c, .3, .55), 'right') } if (id === '19') { wear(FOLD, 1, 'left'); wear(POINT, E(c, .02, .2), 'right') } if (id === '8' || id === '15') wear(FOLD, 1)
    let hx = .02 + .035 * a * sin(t * 11), hy = .025 * sin(t * 2.3), hz = .02 * sin(t * 3)
    if (id === '3') { hz -= .12; hx -= .05 } if (id === '7') { hx += .22 - .20 * E(c, .55, .8); hz += .06 } if (id === '8') { hx -= .15 * pulse(c, .1, .7); hz += .10 } if (id === '12') { hz -= .11; hx -= .08 }
    if (id === '15') { hy += .35 * pulse(c, .05, .6); hx -= .06 } if (id === '18') { hz += .13; hx -= .03 } if (id === '19') { hx += .06; hz -= .05 } if (id === '24') { hx -= .04; hz = 0; hy = 0 }
    if ([9, 10, 11, 13, 14, 16, 17].includes(n)) { hy += .22 * sin(t * 1.4); hz += .05 }
    if (name === 'rSide') hy += .52; if (name === 'rWin') hy -= .55
    rb('head').rotation.set(hx, hy, hz); R.updateMatrixWorld(true)
    if (id === '7') reach(R, car, 'right', at(HR, [-.03, .345 + .008 * sin(t * 5), .27]), [-1, -1, -.2], [.42, .85, .18], [-.4, .3, -.9], .55)
    if (id === '19') { const o = E(c, .02, .18); reach(R, car, 'right', at(HR, [-.10 - .05 * (1 - o), .40 + .09 * o + .008 * sin(t * 17) * a, .30 + .13 * o]), [-1, -1, -.2], [.10, .04, 1], [.15, 1, .1], .95, true) }
    const w = { rant: (hot ? .78 : .34) * a, angry: (hot ? 1 : .75) * (1 - a) }; for (const k of VOW) w[k] = (v.w[k] ?? 0) * (hot ? .54 : .62); set(mr, w)
  }
  return { K, R, pose(s) { kanamori(s); kirara(s) }, hide(k, r) { K.group.visible = !k; R.visible = belt.visible = !r } }
}
