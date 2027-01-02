// DM-026 の画（1080×1462）。kin＝金森の車の中、tr＝トラックの座標、out＝駐車場
import * as T from 'three'
import { num } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u, id = '', s = {}) {
  const V = set.van, B = set.truck, W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), kin = (e, a, f, x) => rel(V, e, a, f, { radius: 5, fill: .25, ...x }), tr = (e, a, f, x) => rel(B, e, a, f, { radius: 5, fill: .25, ...x }), out = lens, c = set.cast, P = (q) => c.head[q].getWorldPosition(new T.Vector3()), ease = (v) => 1 - (1 - v) ** 3
  const front = (q, d, side, dy, fov, ay = 0, yaw, x = {}) => { const p = P(q), r = yaw ?? c.who[q].rotation.y, a = Math.sin(r), b = Math.cos(r); return lens([p.x + a * d + b * side, p.y + .06 + dy, p.z + b * d - a * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 6, ...x }) }
  switch (name) {
    case 'enter': return out([1.2, 8.2 - .4 * u, -17.5], [0, .6, -1.0], 44, { radius: 18 })
    case 'kFront': return kin([-.42, 1.44, 1.10], [-.42, 1.30, .10], 47 - 3 * u)
    case 'kIn': return kin([.32, 1.50, .92], [-.44, 1.28, .12], 47 - 3 * u)
    case 'kEye': return kin([-.40, 1.42, .92 - .08 * u], [-.42, 1.32, .10], 42 - 5 * u)
    case 'sign': return out([-6.81, 3.98, -28.22], [-5.19, 5.66 + .05 * u, -21.39], 34 - 4 * u, { radius: 12 })
    case 'pat': return out([-1.72, 1.62, 3.0 - .1 * u], [-1.28, 1.30, .2], 42 - 3 * u, { radius: 7 })
    case 'patF': return out([-1.42, 1.66, 1.70], [-1.46, 1.58, .3], 42 - 4 * u, { radius: 5 })
    case 'lane': return out([0, 4.4, -36.5], [0, .9, -14], 36, { radius: 22 })
    case 'laneIn': return out([-1.72, 1.1, -5.6], [.15, 1.7, -14], 50, { radius: 12 })
    case 'tDrive': return tr([-.50, 2.40, 5.78], [-.62, 2.22, 4.7], 46 - 3 * u)
    case 'curtain': return tr([-2.16, 2.60, 5.55], [-.72, 2.34, 4.86], 46 - 3 * u, { radius: 6 })
    case 'rest': return tr([-2.16 + .08 * u, 2.22, 5.42], [-1.09, 2.45, 4.975], 52 - 5 * u, { radius: 5 })
    case 'high': return out([4.6, 11.5, -14.5], [-.1, .8, -2.6], 46 - 2 * u, { radius: 16 })
    case 'sFront': return front('S', 1.75, .42, -.16, 46 - 5 * u, -.03)
    case 'sNear': return front('S', 1.25, .20, -.04, 44 - 4 * u, -.04)
    case 'top': { const q = ease(Math.min(1, u * 1.5)); return out([0, 15 + 30 * q, -1.2 - .6 * q], [0, 0, -1.2 - .6 * q], 52, { radius: 26, up: [0, 0, 1], thin: 1 }) }
    case 'rise': return out([-2.13, 1.52, -8.02], [-1.074, 2.33, -8.60], 56 - 4 * u, { radius: 5 })
    case 'callUp': return out([-1.42, 2.72 + .05 * u, -7.95], [-1.72, 1.56, -8.50], 46 - 3 * u, { radius: 5 })
    case 'time': return out([0, 6.4 - .4 * u, -6.9], [0, .01, -4.45], 44, { radius: 9, no: ['S'] })
    case 'kTime': return out([.55, 1.95, -3.75], [-1.42, 1.18, -4.66], 46 - 3 * u, { radius: 6 })
    case 'kTimeN': return out([-.05, 1.60, -4.25], [-1.50, 1.50, -4.58], 42 - 4 * u, { radius: 5 })
    case 'dial': return out([-8.32, 4.27, 26.6], [-7.72, 4.48, 31.14], 34 - 8 * u, { radius: 5, no: ['S'] })
    case 'count': return out([-.10, 1.52, -4.55], [-1.46, 1.40, -4.63], 48 - 3 * u, { radius: 5 })
    case 'desk': return out([299.7 + .1 * u, 1.78, -3.35], [300.12, 1.26, .2], 47 - 2 * u, { radius: 5, desk: 1 })
    case 'deskF': return out([299.85, 1.46, -.62], [300.02, 1.42, .85], 44 - 3 * u, { radius: 4, desk: 1, no: ['S'] })
    case 'bed': return tr([.42, 2.78 - .05 * u, 4.62], [-.38, 1.72, 3.92], 52 - 3 * u, { fill: .55 })
    case 'bedF': return tr([-.34, 2.36, 4.52], [-.74, 1.82, 3.95], 42 - 5 * u, { fill: .5 })
    case 'outB': return out([-7.0, 2.2, -20.2], [0, 1.9, -7.2], 40, { radius: 15 })
    case 'kWin': return rel(V, [-1.86, 1.50, .10], [-.50, 1.30, .06], 46 - 4 * u, { radius: 5, fill: .5 })
    case 'phone': return kin([-.02, 1.52, 1.02], [-.40, 1.28, .22], 48 - 3 * u)
    case 'cones': return rel(V, [.06, 1.62, 2.38 - .10 * u], [-.14, 1.25, .6], 38 - 3 * u, { radius: 5, fill: .5 })
    case 'arrival': return out([-9.2, 4.3, -33.2], [-3.9, 1.6, -22.8], 44 - 2 * u, { radius: 20 })
    case 'manF': return rel(set.kei, [-.30, 1.30, .98 - .03 * u], [-.38, 1.20, .05], 52 - 3 * u, { radius: 5, fill: .2, glass: 'kei' })
    case 'stop': return out([-8.3, 1.7, -27.0], [-4.75, 1.55, -22.9], 42 - 2 * u, { radius: 10 })
    case 'sign2': return out([-5.75, 1.15, -25.1], [-5.2, 2.85, -22.3], 70 - 4 * u, { radius: 8 })
    case 'bay': return out([-3.2 + .2 * u, 9.2, -8.6], [.1, .3, .4], 54 - 3 * u, { radius: 14, no: ['S'] })
    case 'heart': return front('S', 1.55, -.25, -.06, 44 - 4 * u, -.14)
    case 'yell': return front('S', 1.05 - .12 * u, .05, -.10, 46 - 4 * u, -.02)
    case 'end': { const q = ease(Math.min(1, u * 1.35)), m = (a, b) => a + (b - a) * q; return out([m(-4.1, -5.0), m(2.2, 25), m(-25.2, -36)], [m(-5.2, -1.2), m(1.7, 1), m(-22.5, -8.5)], m(46, 47), { radius: m(9, 30) }) }
  }
  throw Error('no camera ' + name)
}
