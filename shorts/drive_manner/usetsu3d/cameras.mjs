// DM-022 の画（1080×1462）。kin＝金森の車の中、mob＝ほかの車の運転席、out＝道や店
import * as T from 'three'
import { KX, MX, KS, CS, SEAT, CLERK } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u, id = '', s = {}) {
  const V = set.van, W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), kin = (e, a, f, x) => rel(V, e, a, f, { radius: 5, fill: .14, ...x }), out = lens, c = set.cast, k = s.ct ?? 0
  const mob = (o, g) => rel(o, [-.27, 1.35, .86 - .03 * u], [-.377, 1.175, .1], 50 - 4 * u, { radius: 5, fill: .16, glass: g }), P = (q) => c.head[q].getWorldPosition(new T.Vector3())
  const front = (q, d, side, dy, fov, ay = 0, yaw, x = {}) => { const p = P(q), r = yaw ?? c.who[q].rotation.y, a = Math.sin(r), b = Math.cos(r); return lens([p.x + a * d + b * side, p.y + .06 + dy, p.z + b * d - a * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 6, ...x }) }
  switch (name) {
    case 'shop': return out([2.9 + .3 * u, 2.35, -1.5], [3.9, 2.05, 12], 52 - 4 * u, { radius: 20 })
    case 'kFront': return kin([-.42, 1.44, 1.10], [-.44, 1.30, .10], 47 - 3 * u)
    case 'kIn': return kin([.32, 1.50, .92], [-.46, 1.28, .12], 47 - 3 * u)
    case 'kEye': return kin([-.40, 1.42, .92 - .08 * u], [-.44, 1.32, .10], 42 - 5 * u)
    case 'kHair': return kin([-.10, 1.50, 1.05], [-.42, 1.33, .08], 50 - 2 * u)
    case 'kWin': return rel(V, [-1.75, 1.52, .55], [-.55, 1.33, .05], 44 - 4 * u, { radius: 5, fill: .2 })
    case 'mFront': return mob(set.mina, 'mina'); case 'manF': return mob(set.man, 'man'); case 'ladyF': return mob(set.lady, 'lady'); case 'riderF': return mob(set.rider, 'rider')
    case 'sign': return out([-4.5 + .3 * u, 2.0, -3.15], [.35, 2.50, -3.40], 34 - 4 * u, { radius: 9 })
    case 'flow': return out([-4.4, 1.25, 4.3], [1.6, .95, -.6], 50 - 3 * u, { radius: 12 })
    case 'wait': return out([6.6 - .3 * u, 1.55, -4.0], [-1.8, .95, -.7], 46, { radius: 14 })
    case 'queue': return out([-1.4, 2.5, -4.6], [-13, .9, -1.2], 50 - 3 * u, { radius: 20 })
    case 'mirror': return out([-5.9, 2.7 + .3 * u, .1], [-19, .9, -1.6], 50, { radius: 24 })
    case 'top': return out([3 + u, 15, 2.2], [-17, 0, -1.0], 50, { radius: 32, top: true })
    case 'top20': return out([10 + 3 * u, 20 + 3 * u, 1.6], [-34, 0, -1.0], 50, { radius: 50, top: true })
    case 'bus': return out([-10.6, 1.9, 1.9], [-22.5, 1.5, -1.8], 46 - 3 * u, { radius: 18 })
    case 'map': return out([300, 5, 5], [300, 5, 0], 2 * Math.atan(.731 / 5) * 180 / Math.PI, { radius: 4, flat: true })
    case 'mTurn': return out([-9.9, 2.0, 1.6], [set.mina.position.x, .8, set.mina.position.z], 46, { radius: 12 })
    case 'mLot': return out([6.6, 1.7, 12.4], [set.mina.position.x, .85, set.mina.position.z], 48, { radius: 14 })
    case 'cross': return out([8.2, 1.7, -3.4], [V.position.x, .95, V.position.z], 48, { radius: 15 })
    case 'cross2': return out([6.9, 1.35, 13.8], [V.position.x, .95, V.position.z], 46, { radius: 14 })
    case 'cops': return out([-.3, 1.6, 12.6], [3.2, 1.10, 6.6], 46 - 2 * u, { radius: 14 })
    case 'pFront': return front('P', 1.75, .25, -.02, 42 - 3 * u, -.12)
    case 'pPoint': return front('P', 1.95, -.25, .0, 46 - 3 * u, -.10, undefined, { no: ['S'] })
    case 'ban': return out([-.25, 1.70, 2.35 + .2 * u], [-.04, 1.34, 5.7], 46 - 4 * u, { radius: 7, no: ['S'] })
    case 'ramen': return out([SEAT[0] - .08, 1.56, SEAT[2] + 1.72 - .15 * u], [SEAT[0], 1.33, SEAT[2]], 40 - 2 * u, { radius: 5, fill: .5, warm: 1 })
    case 'ramenC': return out([SEAT[0] + .25, 1.55, SEAT[2] + 1.22 - .10 * u], [SEAT[0] + .02, 1.375, SEAT[2]], 36 - 3 * u, { radius: 4, fill: .5, warm: 1 })
    case 'bowl': return out([SEAT[0] - .35, 1.48, SEAT[2] + 1.55], [SEAT[0], 1.0, SEAT[2] + .62], 40 - 4 * u, { radius: 4, fill: .5, warm: 1 })
    case 'sFront': return front('S', 1.55, .12, .0, 43 - 4 * u, -.10, undefined, { no: ['P'] })
    case 'sYell': return front('S', 1.20 - .12 * u, -.08, .0, 42 - 3 * u, -.03, undefined, { no: ['P'] })
    case 'duo': return out([-2.9 + .2 * u, 1.55, 11.0], [2.3, 1.18, 10.8], 42, { radius: 8 })
    case 'clock': return out([3.25, 2.05, 14.7], [2.57, 2.06, 16.3], 38 - 4 * u, { radius: 6, no: ['S', 'C'] })
    case 'jam': return out([1.2, 2.7, 4.2], [-7.5, .6, -1.5], 50 - 3 * u, { radius: 22, no: ['S', 'P'] })
    case 'paper': return rel(c.who.S, [.10, 1.60 - .02 * u, .17], [0, 1.28, .43], 50 - 6 * u, { radius: 4, no: ['P'] })
    case 'sWalk': { const p = c.who.S.position; return lens([p.x + 1.1, 1.5, p.z + 2.9 - .2 * u], [p.x, 1.25, p.z], 42, { radius: 7, no: ['P', 'C'] }) }
    case 'sBack': return out([2.6, 1.75, 11.0 + .2 * u], [4.3, 1.5, 15.9], 46, { radius: 10, no: ['P'] })
    case 'tag': { const p = set.root.getObjectByName('ServiceTag').getWorldPosition(new T.Vector3()); return lens([p.x - .25, p.y + .18, p.z - 1.75 + .1 * u], [p.x + .25, p.y + .02, p.z], 44 - 3 * u, { radius: 6, no: ['S', 'P'] }) }
    case 'clerkF': return front('C', 1.45, -.2, .0, 42 - 3 * u, -.10, undefined, { no: ['S', 'P'] })
    case 'sCry': return front('S', 1.45 - .1 * u, .05, .10, 44 - 3 * u, -.10, undefined, { no: ['P', 'C'] })
    case 'end': { const q = 1 - (1 - u) ** 2; return out([2.2 - .5 * q, 1.45 + .5 * q, 11.2 - 1.9 * q], [4.0, 1.05 + .35 * q, 15.2], 44 + 2 * q, { radius: 14, no: ['P'] }) }
  }
  throw Error('no camera ' + name)
}
