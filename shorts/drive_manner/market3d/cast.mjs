import { belt } from '../cpp_avatar/mobs/driver.mjs'
// DM-012 の演技。得田さん、店員、店長、車の中のお客さん。
import * as T from 'three'
import { person } from '../lot3d/cast.mjs'
import { load } from '../sa3d/look.mjs'
import { reach } from '../dm006/film/props.mjs'
import { tokudaPlayer } from '../cpp_avatar/tokuda/player.mjs'
import { ease as E } from '../aori3d/motion.mjs'
import { TILL } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11), pulse = (t, a, b, d = .15) => E(t, a, a + d) * (1 - E(t, b - d, b))
const M = '../cpp_avatar/mobs/out/', HAIR = '^0[67].*\\|mob2 \\| (Hair|Crown highlights|Two sided)', COAT = '^(09|10|11).*\\|mob2 \\| (Tailoring|Two sided)', CLERK = { [HAIR]: [.42, .34, .30], [COAT]: [.20, .62, .34], '^17.*Tailoring': [2.4, 2.2, 2.2] }
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { car, guest }) {
  const [tg, clerk, boss, hg] = await Promise.all([load('../cpp_avatar/tokuda/out/tokuda_v1.vrm'), person(M + 'mob2_v1.vrm', CLERK), person(M + 'mob1_v1.vrm'), load('../cpp_avatar/husband/out/husband_v1.vrm')]); root.add(clerk.r, boss.r); prep(tg.scene); prep(hg.scene)
  const P = tokudaPlayer(tg), S = tg.scene, world = car.getObjectByName('World'), tb = (n) => P.vrm.humanoid.getRawBoneNode(n)
  const strap = belt(world.userData, 2, { width: .042, strap: [[-.32, .538, -.166], [-.204, .504, -.056], [-.151, .516, .07], [-.123, .482, .16], [-.081, .405, .217], [-.038, .345, .256], [.062, .257, .27], [.139, .208, .281], [.18, .158, .205], [.22, .064, .08], [.247, .028, .022]], lap: [[-.21, .015, .018], [-.191, .139, .141], [-.149, .228, .211], [-.07, .258, .254], [.05, .258, .257], [.138, .229, .227], [.19, .103, .135], [.247, .028, .022]] }); world.add(strap)   // 車を動かす場面だけシートベルト
  // 車の中のお客さん（座り方は husband_v1 の poseデータ）
  const H = hg.scene, hb = (n) => H.getObjectByName(n), hem = hg.userData.vrm.expressionManager, gw = guest.getObjectByName('World') ?? guest, spec = gw.userData; { hg.userData.vrm.update(0); gw.add(H); const seat = hg.parser.json.extras.husbandPose; for (const [k, r] of Object.entries(seat.radians)) hb(k).rotation.set(...r, seat.rotationOrder); H.position.fromArray(spec.driver_hip).sub(hb('hips').position); H.updateWorldMatrix(true, true); const w = spec.steering_center; for (const [sd, m] of [['left', 1], ['right', -1]]) reach(H, gw, sd, [w[0] + .155 * m, w[1] + .06, w[2] - .09], [m, -1, -.2], [-.25 * m, .35, .9], [-m * .5, 1, 0], 1.1) } const h0 = hb('head').rotation.clone()
  // きらきら（髪がつやつや・目が光る）
  const cv = document.createElement('canvas'); cv.width = cv.height = 128; { const c = cv.getContext('2d'), g = c.createRadialGradient(64, 64, 0, 64, 64, 60); g.addColorStop(0, '#fff'); g.addColorStop(.25, 'rgba(255,240,170,.9)'); g.addColorStop(1, 'rgba(255,230,120,0)'); c.fillStyle = g; c.beginPath(); for (let i = 0; i < 8; i++) { const a = i * PI / 4, r = i % 2 ? 9 : 62; c.lineTo(64 + r * cos(a), 64 + r * sin(a)) } c.fill() }
  const tex = new T.CanvasTexture(cv), stars = [0, 1, 2, 3, 4].map(() => { const s = new T.Sprite(new T.SpriteMaterial({ map: tex, depthTest: false, toneMapped: false })); s.renderOrder = 9; root.add(s); return s })
  function tokuda(s) {
    const { id, name, sec = 0, cueU: c, t } = s, n = parseInt(id), v = s.mouth.tokuda ?? REST, a = v.amp, m = {}; for (const k of VOW) m[k] = (v.w[k] ?? 0) * .8
    const inCar = [16, 18, 20, 22, 23, 24, 25, 26, 27, 29].includes(n) || n === 17 || n === 19 || n === 21, out = [3, 5, 9].includes(n), till = [1, 2, 4, 6].includes(n), talk = n >= 10 && n <= 15; S.visible = inCar || out || till || talk; for (const q of stars) q.visible = false; if (!S.visible) return
    for (const k of Object.keys(P.props)) P.attach(k)
    strap.visible = inCar && n >= 23
    if (inCar) { if (S.parent !== world) world.add(S); S.position.set(0, 0, 0); S.rotation.set(0, 0, 0) } else if (S.parent !== root) root.add(S)
    let hx = 0, hy = 0, hz = 0; const e = { ...m }
    const place = (x, z, yaw) => { S.position.set(x, .004, z); S.rotation.set(0, yaw, 0) }
    if (till) { place(TILL.x + .02, .78, PI); const wait = n === 2; e.smug = n === 6 ? .85 : .25 * (1 - a); e.happy = n === 6 ? 0 : .35; P.seek('Pay', wait ? 1.9 + .5 * c : name === 'item' ? .78 + .80 * c : 1.75 + .7 * c, e); { const g = P.props.Gum, k = n === 4 ? P.props.Sprouts : n === 6 ? P.props.Candy : g; for (const q of [P.props.Gum, P.props.Candy, P.props.Sprouts]) if (q !== k) q.scale.setScalar(0); k.position.copy(g.position); if (name === 'item') k.position.y += .036; k.quaternion.copy(g.quaternion); k.scale.setScalar(name === 'item' && n !== 4 ? 1.7 : 1) } if (n === 4) hz = .07 * sin(t * 4); if (n === 6) { hx = .06; hz = .10 } hy = .05 * sin(t * 3) }
    if (out) { const w = n === 9 ? .75 : 1; place(n === 9 ? 2.6 : 1.9, n === 9 ? 2.3 : 1.45, -PI / 2); e.happy = .7 * (1 - .5 * a); if (n === 9 && c > .55) { S.position.x -= .8; P.seek('Stand', .5, { ...m, surprised: .2 }); hy = -.9 * E(c, .55, .8) } else { S.position.x -= 1.6 * Math.floor(sec / 2); P.seek('Walk', (sec * w) % 2, e); hz = .05 * sin(t * 6) } }
    if (talk) {
      place(-.75, 1.95, PI / 2 - .12); if (n === 12 || n === 13) { e.smug = .8 * (1 - .4 * a); P.seek('Fan', n === 12 ? .35 + 1.0 * E(c, 0, .45) + .5 * c : 2.0 + .4 * c, e); hx = -.07; hz = .08 }
      else if (n === 15) { const g = E(c, .30, .45); e.scheme = g; e.scheme_glint = pulse(c, .42, .95, .08); e.relaxed = .6 * (1 - g); e.typing = 0; P.seek('Type', .1 + .02 * sin(t * 8), e); hx = .10 * g } else { e.relaxed = n === 11 ? 0 : .5; e.smug = n === 11 ? .35 : .1; e.surprised = n === 11 ? .3 * (1 - E(c, .2, .4)) : 0; P.seek('Stand', .4 + (t % 2), e); hz = n === 11 ? .13 : .05; hy = n === 14 ? .5 : .04 * sin(t * 3) }
    }
    if (inCar) {
      if (n <= 21) { e.typing = 1 - .25 * a; e.angry = .15; P.seek('TypeSeated', t % 2.3, e); hx = .03 * sin(t * 21); hz = .04 * sin(t * 13) }
      else if (n === 22) { e.laugh = .9; for (const k of VOW) e[k] *= .35; P.seek('TypeSeated', .2, e); hx = -.16 - .04 * abs(sin(t * 12)) } else if (n === 23) { e.happy = .8 * (1 - .4 * a); P.seek('Drive', .5, e); hx = -.10; hz = .10 * sin(c * 5) } else if (n === 24) { e.smug = .85 * (1 - .3 * a); P.seek('Drive', .5, e); hy = -.55; hz = -.06; P.attach('Ticket', 'rightHand') }
      else if (n === 25) { e.surprised = .5; P.seek('Drive', .5, e); hy = -.6 } else if (n === 26) { const g = E(c, .0, .12); e.pale = g; e.pale_marks = E(c, .25, .4); P.seek('Drive', .5, e); hy = -.5 * (1 - E(c, .5, .7)); hx = -.08 } else { e.pale = .85; e.pale_marks = 1; for (const k of VOW) e[k] *= .9; P.seek('Drive', .5, e); hx = -.12 + .02 * sin(t * 30); hz = .05 * sin(t * 17) }
    }
    tb('head').rotation.x += hx; tb('head').rotation.y += hy * .7; tb('neck').rotation.y += hy * .3; tb('head').rotation.z += hz; S.updateWorldMatrix(true, true)
    if (n === 4 || n === 5) { const h = tb('head').getWorldPosition(new T.Vector3()); stars.forEach((q, i) => { q.visible = true; q.position.set(h.x + [.16, -.15, .10, -.09, .02][i], h.y + [.16, .10, .24, .22, .28][i], h.z + (n === 4 ? -.16 : .02)); const k = max(0, sin(t * 7 + i * 1.7)); q.scale.setScalar(.03 + .10 * k); q.material.rotation = t * .6 + i }) }
  }
  const both = (p, f) => p.both(f)
  function staff(s) {
    const { id, name, sec = 0, cueU: c, t } = s, n = parseInt(id), cv0 = s.mouth.clerk ?? REST, bv = s.mouth.manager ?? REST
    clerk.r.visible = [1, 2, 4, 6, 8, 17, 21, 28].includes(n) || n >= 10 && n <= 15; if (clerk.r.visible) {
      const e = { troubled: .7, blink: blinks(t, 2.7, .5) }, sway = .03 * sin(t * 4); let hx = .03, hy = .04 * sin(t * 2), hz = sway, lean = 0, at = [1.85, 1.20, -PI / 2 + .25]
      if (n <= 6) { at = [TILL.x - .02, -.62, 0]; e.troubled = n === 1 ? .2 : .75; e.surprised = n === 1 ? .45 : .2 } if (n === 8) { at = [-2.2, 15.0, PI + .25]; e.surprised = .7 } if (n === 17) { at = [-1.6, 14.6, PI]; e.surprised = .8; hy = .35 * sin(c * 22) } if (n === 21) { at = [2.1, 1.6, -PI / 2 - .55]; e.troubled = .9 } if (n === 28) { at = [-.95, 14.2, PI]; e.troubled = 0; e.happy = .8; lean = .75 * pulse(c, .08, 1.3, .3); hx = .2 * lean }
      clerk.place(at[0], at[1], at[2]); clerk.head(hx, hy, hz, lean)
      if (n === 2) clerk.hand('right', [-.06, 1.06, .42], [-1, -1, -.2], [.1, .1, 1], [0, 1, 0], .4); else if (n === 8 || n === 21) clerk.hand('right', [-.20, 1.28 + .01 * sin(t * 9), .44], [-1, -1, -.2], [.10, .02, 1], [.1, 1, 0], .8, true); else if (n === 17) both(clerk, (sd, m) => clerk.hand(sd, [.20 * m + .05 * sin(t * 20), 1.24, .34], [m, -1, -.2], [.1 * m, .95, .3], [m * .3, .1, -1], .1)); else both(clerk, (sd, m) => clerk.hand(sd, [.05 * m, n === 28 ? .92 : 1.0, .24], [m, -.8, -.3], [-.75 * m, .4, .45], [0, 1, .1], .7))
      clerk.face(e, cv0, .9)
    }
    boss.r.visible = n >= 9 && n <= 15 || n === 19 || n === 28; if (boss.r.visible) {
      const e = { troubled: .75, blink: blinks(t, 3.1, .2) }; let hx = .04, hy = .03 * sin(t * 2), hz = .03 * sin(t * 3), lean = .05, at = [.72, 1.95, -PI / 2 + .12]
      if (n === 9) { at = [4.9 - 1.1 * E(c, 0, .6), 2.35, -PI / 2]; lean = .16; e.surprised = .4 } if (n === 10) lean = .12 + .16 * pulse(c, .5, .98); if (n === 13) { hx = .22; e.sad = .6 } if (n === 14) { hy = -.4 * pulse(c, .1, .7) } if (n === 15) e.surprised = .75 * E(c, .3, .5); if (n === 19) { at = [5.6, 15.35, PI]; e.troubled = .3; e.angry = .45; lean = -.04 } if (n === 28) { at = [.05, 14.1, PI]; e.troubled = 0; e.happy = .9; lean = .85 * pulse(c, .08, 1.3, .3); hx = .2 * lean }
      boss.place(at[0], at[1], at[2]); boss.head(hx, hy, hz, lean)
      if (n === 9) boss.hand('right', [-.24, 1.48 + .02 * sin(t * 16), .30], [-1, -1, -.1], [.05, .9, .45], [.4, .1, -1], .1); else if (n === 10) both(boss, (sd, m) => boss.hand(sd, [.03 * m, 1.24, .28], [m, -1, -.2], [-.10 * m, .96, .25], [0, 0, -1], .06)); else if (n === 14) boss.hand('left', [.36, 1.22, .26], [1, -1, -.2], [.8, .12, .55], [0, 1, .1], .15); else if (n === 19) both(boss, (sd, m) => boss.hand(sd, [.30 * m, 1.02 + .03 * sin(t * 10), .32], [m, -1, -.2], [.5 * m, -.1, .85], [0, 1, 0], .15)); else both(boss, (sd, m) => boss.hand(sd, [.05 * m, n === 28 ? .95 : 1.05, .25], [m, -.8, -.3], [-.75 * m, .4, .45], [0, 1, .1], .7))
      boss.face(e, bv, .9)
    }
  }
  function driver(s) { const v = s.mouth.guest ?? REST, t = s.t, e = { troubled: .7, blink: blinks(t, 3, .3) }; hb('head').rotation.copy(h0); hb('head').rotation.y += .5 * sin(s.cueU * 6); hb('head').rotation.x += .03 * sin(t * 5); hem.resetValues(); for (const k of VOW) e[k] = (v.w[k] ?? 0) * .85; for (const [k, q] of Object.entries(e)) if (hem.getExpression(k)) hem.setValue(k, q); hem.update() }
  return { S, tb, clerk, boss, H, hb, P, pose(s) { tokuda(s); staff(s); if (parseInt(s.id) === 7) driver(s) }, hide(v) { if (v.no) for (const q of v.no) ({ T: S, C: clerk.r, B: boss.r }[q].visible = false); if (!S.visible) for (const q of stars) q.visible = false } }
}
