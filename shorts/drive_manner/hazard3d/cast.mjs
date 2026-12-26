// DM-014 の演技。得田さん（運転席）、後続の男（mob1）、後続の女（mob2）、歩行者（husband_v1）、バスの運転手（mob3）。
import * as T from 'three'
import { load } from '../sa3d/look.mjs'
import { person } from '../lot3d/cast.mjs'
import { reach } from '../dm006/film/props.mjs'
import { driverPlayer, belt } from '../cpp_avatar/mobs/driver.mjs'
import { tokudaPlayer } from '../cpp_avatar/tokuda/player.mjs'
import { ease as E } from '../aori3d/motion.mjs'
import { BUS } from './stage.mjs'
const { sin, cos, PI, abs, min, max } = Math, VOW = ['aa', 'ih', 'ou', 'ee', 'oh'], REST = { amp: 0, w: {} }, blinks = (t, p, o = 0) => 1 - E(abs(((t + o) % p) - p * .5), .02, .11), pulse = (t, a, b, d = .15) => E(t, a, a + d) * (1 - E(t, b - d, b)), M = '../cpp_avatar/mobs/out/'
const prep = (r) => r.traverse((o) => { if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = true; for (const m of [o.material].flat()) m.toneMapped = false })
export async function createActors(root, { car, man, lady, bus }) {
  const [tg, m1, m2, w, b3] = await Promise.all([load('../cpp_avatar/tokuda/out/tokuda_v1.vrm'), load(M + 'mob1_v1.vrm'), load(M + 'mob2_v1.vrm'), person('../cpp_avatar/husband/out/husband_v1.vrm'), person(M + 'mob3_v1.vrm')]); prep(tg.scene)
  const P = tokudaPlayer(tg), S = tg.scene, W = car.getObjectByName('World'), tb = (n) => P.vrm.humanoid.getRawBoneNode(n); W.add(S); W.add(belt(W.userData, 2, { width: .042, strap: [[-.32, .538, -.166], [-.204, .504, -.056], [-.151, .516, .07], [-.123, .482, .16], [-.081, .405, .217], [-.038, .345, .256], [.062, .257, .27], [.139, .208, .281], [.18, .158, .205], [.22, .064, .08], [.247, .028, .022]], lap: [[-.21, .015, .018], [-.191, .139, .141], [-.149, .228, .211], [-.07, .258, .254], [.05, .258, .257], [.138, .229, .227], [.19, .103, .135], [.247, .028, .022]] })); root.add(w.r); bus.add(b3.r)
  const seat = (g, c) => { const k = c.getObjectByName('World'), d = driverPlayer(g, k.userData); prep(d.group); k.add(d.group); return d }, A = seat(m1, man), L = seat(m2, lady), wheel = new T.Mesh(new T.TorusGeometry(.23, .018, 12, 40), new T.MeshStandardMaterial({ color: 0x1b1d20, roughness: .5 })); bus.add(wheel)
  function tokuda(s) {
    const { id, cueU: c, t } = s, n = parseInt(id), v = s.mouth.tokuda ?? REST, a = v.amp, e = {}; for (const k of VOW) e[k] = (v.w[k] ?? 0) * .85; let hx = .02 * sin(t * 2.3), hy = .06 * sin(t * 1.4), hz = .04 * sin(t * 1.9); for (const k of Object.keys(P.props)) P.attach(k)
    e.happy = .55 * (1 - .5 * a); if (n === 1) { hx -= .06; hz += .05 } if (n === 2) { hx -= .16; e.happy = .8 * (1 - .5 * a); hy += .2 * sin(c * 4) } if (n === 3) { hx += .16 * pulse(c, .05, .55); hz += .15; e.happy = .1; e.surprised = .25 } if (n === 7) { e.smug = .7 * (1 - .4 * a); e.happy = 0; hx += .10 * abs(sin(c * 7)) } if (n === 11) { e.relaxed = .8; hx -= .10; hz += .10 }
    if (n === 12) { e.happy = 0; e.surprised = .55; e.angry = .35; hy -= .55 * pulse(c, .02, .9) } if (n === 13) { e.happy = 0; e.angry = .55; e.sad = .2; hy -= .25; hz -= .08; hx += .05 * sin(t * 9) } if (n === 14) { e.smug = .8 * (1 - .4 * a); e.happy = 0; hx -= .13; hz += .08 } if (n === 16) { e.happy = .1; e.surprised = .35; hz += .17; hy += .12 }
    if (n === 19) { e.happy = .9 * (1 - .4 * a); hy += .55 } if (n === 20) { e.surprised = .15; hx -= .08; hy += .30 } if (n === 21) { e.laugh = .55; hz += .14 * sin(c * 6); hx -= .08 } if (n === 24) { e.happy = .1; e.surprised = .5 * (1 - E(c, .4, .6)); e.smug = .5 * E(c, .5, .7); hy -= .5; hz -= .12 } if (n === 25) { e.laugh = .85; hx += .08 * sin(t * 12); hz += .10 } if (n === 26) { e.smug = .4; e.happy = .5; hx -= .08 } if (n === 27) { e.sad = .25; e.happy = .15; hx += .06 * sin(t * 5); hy += .25 * sin(c * 7) }
    P.seek('Drive', .5 + (t % 2) * .5, e); tb('head').rotation.x += hx; tb('head').rotation.y += hy * .7; tb('neck').rotation.y += hy * .3; tb('head').rotation.z += hz; S.updateWorldMatrix(true, true)
    const H = [-.377, .619, .046], hand = (sd, d, pole, dir, th, bend, pt) => reach({ getObjectByName: (q) => { const m = /^(left|right)(.*)$/.exec(q); return tb(q) } }, W, sd, [H[0] + d[0], H[1] + d[1], H[2] + d[2]], pole, dir, th, bend, pt)
    if (n === 24) hand('right', [-.20, .66, .10], [-1, -1, -.1], [.25, .95, .05], [.3, 0, 1], .2); if (n === 25) hand('left', [.18 + .05 * sin(t * 17), .56, .30], [1, -1, -.2], [-.15 + .3 * sin(t * 17), .95, .2], [.2, .1, -1], .1); if (n === 19) hand('left', [.22, .58, .28], [1, -1, -.2], [.1 + .3 * sin(t * 12), .95, .2], [.2, .1, -1], .06)
    if (n === 14) hand('left', [.02, .30, .22], [1, -1, -.1], [-.9, .3, .1], [0, 1, .3], .2)
  }
  function drive(d, v, s, e0, look, i) { const e = { blink: blinks(s.t, 2.9, i), ...e0 }; for (const k of VOW) e[k] = (v.w[k] ?? 0) * .92; d.pose(0, 0, e); const h = d.bone('head'); h.rotation.x += look[0]; h.rotation.y += look[1]; h.rotation.z += look[2]; d.group.updateMatrixWorld(true) }
  return { S, tb, A, L, w, b3, pose(s) {
    const n = parseInt(s.id), c = s.cueU, t = s.t, m = s.mouth, j = m.otoko?.amp ?? 0; tokuda(s)
    if (man.visible) drive(A, m.otoko ?? REST, s, n === 4 ? { surprised: .4, troubled: .3 } : n === 17 ? {} : { angry: .75, surprised: .35 * j }, [n === 4 ? .08 : n === 5 ? -.16 * E(c, .02, .15) : n === 6 ? .12 * sin(t * 9) : n === 23 ? -.14 + .03 * sin(t * 30) : -.05 + .04 * sin(t * 14), n === 4 ? .1 * sin(t * 3) : .05 * sin(t * 6), n === 6 ? .12 * sin(t * 7) : .03 * sin(t * 5)], 0)
    if (lady.visible) drive(L, m.onna ?? REST, s, n === 8 ? { surprised: .8 } : { troubled: .7, surprised: .3 }, [n === 22 ? -.10 : 0, n === 9 ? -.45 * pulse(c, .05, .9) : .05 * sin(t * 4), n === 22 ? -.10 : .03 * sin(t * 5)], .8)
    w.r.visible = n === 17; if (n === 17) { const q = pulse(c, .05, .5, .2); w.place(-31.6, 8.05 - .35 * q, PI - .55, .15); w.head(.02, .55 * sin(c * 9), .06 * sin(t * 4), .10 * q); w.hand('right', [-.20, 1.28, .30], [-1, -1, -.2], [.1, .95, .3], [.3, .1, -1], .15); w.hand('left', [.20, 1.10, .28], [1, -1, -.2], [-.3, .6, .7], [0, 1, 0], .4); w.face({ surprised: .5, troubled: .7, blink: 0 }, m.walker ?? REST, .85) }
    b3.r.visible = n === 18 || n === 19; if (b3.r.visible) { b3.place(-.55, 4.66, 0, .42); b3.head(.04, .22 * sin(c * 6), .05 * sin(t * 4), .05); wheel.position.set(-.55, 1.50, 5.04); wheel.rotation.x = -.75; b3.both((sd, q) => b3.hand(sd, [.20 * q, 1.14, .34], [q, -1, -.2], [-.3 * q, .5, .8], [-q * .5, 1, 0], 1)); b3.face({ troubled: .85, surprised: .2, blink: blinks(t, 2.8) }, m.busman ?? REST, .9) }
  }, hide(v) { S.visible = !v.me; if (v.no) for (const q of v.no) ({ car, man, lady, bus }[q].visible = false) } }
}
