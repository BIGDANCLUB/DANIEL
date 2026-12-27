import * as T from 'three'
import { SHOP, LANE, KIT, WIN, ROADSIGN, LEFT } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export const INSIDE = ['cFront', 'cClose', 'bFront', 'staff', 'fries']
export function cameraFor(set, name, u) {
  const W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), C = set.wagon, K = (e, a, f, x = {}) => rel(C, e, a, f, { glass: 'wagon', fill: .16, radius: 5, ...x }), inside = (o, k, e, a, f) => rel(o, e, a, f, { glass: k, fill: .16, radius: 5 }), front = (o, k) => inside(o, k, [-.30, 1.36, .92 - .03 * u], [-.377, 1.20, .1], 50 - 4 * u), P = C.position, k = (e, a, f) => lens([KIT + e[0], e[1], e[2]], [KIT + a[0], a[1], a[2]], f, { radius: 5, fill: .1 })
  switch (name) {
    case 'road': return rel(C, [2.4, 1.7, 6.2 - .4 * u], [0, .95, 0], 42)
    case 'rear': return rel(C, [-2.0, 1.6, -6.0 + .4 * u], [.1, .95, 0], 42)
    case 'kFront': return K([-.315, 1.545, .86 - .03 * u], [-.361, 1.330, .16], 59 - 4 * u)
    case 'kClose': return K([-.25, 1.52, .90 - .05 * u], [-.361, 1.325, .16], 45 - 4 * u)
    case 'kSide': return K([.42, 1.62, .66], [-.40, 1.31, .14], 48 - 3 * u)
    case 'kWin': return K([-1.72, 1.62, .92 - .06 * u], [-.34, 1.30, .14], 40 - 3 * u)
    case 'kMenu': return K([-2.05, 1.60, .10], [-.30, 1.32, .16], 38 - 3 * u)
    case 'board': return lens([SHOP - .55, 1.62, LANE - .1 + .15 * u], [SHOP + .35, 1.80, 13.2], 62 - 4 * u, { no: ['wagon'] })
    case 'boardClose': return lens([SHOP + .10 + .5 * u, 1.85, 11.9], [SHOP + .20 + .3 * u, 1.92, 13.2], 48, { no: ['wagon'] })
    case 'coffee': return lens([SHOP + .62, 1.28, 12.05], [SHOP + .62, 1.14, 13.24], 50 - 4 * u, { no: ['wagon'] })
    case 'mic': return lens([SHOP + 1.45, 1.42, 11.75], [SHOP + 1.80, 1.30, 12.72], 40 - 4 * u, { no: ['wagon'] })
    case 'lane': return lens([SHOP + 5.2, 2.6, 8.4], [SHOP - 6, .8, 11.6], 48 - 3 * u)
    case 'laneBack': return lens([SHOP - 27, 3.0, 9.0], [SHOP - 4, .9, 11.9], 40 - 3 * u)
    case 'shop': return lens([SHOP - 6.5, 2.6, 5.4], [SHOP + 5, 1.7, 12.4], 52 - 3 * u)
    case 'signRoad': return lens([ROADSIGN - 9.5, 1.8, 3.4], [ROADSIGN + 3.4, 2.1, 7.4], 50 - 3 * u)
    case 'mF': return inside(set.man, 'man', [-.30, 1.36, .84 - .03 * u], [-.377, 1.16, .1], 50 - 4 * u); case 'mClose': return inside(set.man, 'man', [-.33, 1.32, .72 - .03 * u], [-.377, 1.19, .1], 46 - 4 * u); case 'mSide': return inside(set.man, 'man', [.30, 1.38, .60], [-.40, 1.15, .08], 48 - 3 * u); case 'mWin': return inside(set.man, 'man', [-1.55, 1.38, .85], [-.36, 1.14, .08], 40 - 3 * u)
    case 'manF': return front(set.lady, 'lady'); case 'manSide': return inside(set.lady, 'lady', [.34, 1.42, .66], [-.42, 1.20, .08], 50 - 3 * u); case 'manWin': return inside(set.lady, 'lady', [-1.6, 1.42, .85], [-.36, 1.20, .08], 42 - 3 * u)
    case 'plan': return { eye: [46, 60, 5], at: [46, 0, 5], fov: 2 * Math.atan((58 - 3 * u) / 120) * 180 / Math.PI, top: true, radius: 40 }
    case 'spill': return lens([-1.5, 3.4, 1.0], [30, .6, 6.0], 44 - 2 * u)
    case 'chain': return lens([94.6, 1.7, -3.6 + .4 * u], [94.2, .75, 5.25], 46 - 3 * u)
    case 'leave': return lens([4.0, 3.6, -1.4], [32, .5, 4.4], 42 - 2 * u)
    case 'cFront': return k([-.42, 1.52, 1.95 - .1 * u], [-.52, 1.40, 0], 36 - 3 * u); case 'cClose': return k([-.45, 1.50, 1.45 - .1 * u], [-.53, 1.45, 0], 32 - 3 * u)
    case 'bFront': return k([.42, 1.56, 2.15 - .1 * u], [.48, 1.40, 0], 38 - 3 * u); case 'staff': return k([0, 1.55, 2.75 - .15 * u], [0, 1.36, 0], 40 - 3 * u); case 'fries': return k([.05, 1.36, 1.36 - .1 * u], [0, 1.0, .6], 42 - 3 * u)
    case 'pick': return lens([SHOP + WIN + 1.05 - .08 * u, 1.50, 11.75], [SHOP + WIN + .02, 1.33, 12.85], 50 - 3 * u, { no: ['wagon'] })
    case 'end': return lens([SHOP + WIN - 9.5 - 3 * u, 2.2 + 3.6 * u, 6.0 - 1.6 * u], [SHOP + WIN - 1.2, 1.5, 12.4], 50 + 2 * u, { radius: 18 })
    default: throw Error('Unknown camera ' + name)
  }
}
