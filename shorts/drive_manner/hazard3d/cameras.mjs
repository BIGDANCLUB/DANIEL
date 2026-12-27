import * as T from 'three'
import { METER, BUS, LEFT, RIGHT } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u) {
  const W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), C = set.car, inside = (o, k, e, a, f) => rel(o, e, a, f, { glass: k, fill: .16, radius: 5 })
  const front = (o, k, d = 0) => inside(o, k, [-.30 + d, 1.36, .92 - .03 * u], [-.377, 1.20, .1], 50 - 4 * u), P = C.position
  switch (name) {
    case 'rear': return rel(C, [-1.9, 1.55, -6.6 + .4 * u], [.1, .85, 0], 40)
    case 'rearClose': return rel(C, [-.6, 1.15, -4.6 + .3 * u], [0, .82, -1.4], 42)
    case 'pov': return rel(C, [-.37, 1.30, -.05], [-.30, 1.28, 6], 58, { me: true })
    case 'tFront': return front(C, 'car')
    case 'tClose': return inside(C, 'car', [-.32, 1.33, .78 - .03 * u], [-.377, 1.23, .1], 46 - 5 * u)
    case 'tSide': return inside(C, 'car', [.34, 1.40, .62], [-.42, 1.18, .08], 50 - 3 * u)
    case 'tWin': return inside(C, 'car', [-1.55, 1.42, .80], [-.36, 1.18, .08], 42 - 3 * u)
    case 'meter': return lens([METER, 1.55, 2.0 - .2 * u], [METER, 1.55, 0], 47, { meter: true })
    case 'manF': return front(set.man, 'man'); case 'manSide': return inside(set.man, 'man', [.34, 1.42, .66], [-.42, 1.20, .08], 50 - 3 * u); case 'mF': return inside(set.lady, 'lady', [-.30, 1.36, .84 - .03 * u], [-.377, 1.16, .1], 50 - 4 * u); case 'mClose': return inside(set.lady, 'lady', [-.33, 1.32, .72 - .03 * u], [-.377, 1.19, .1], 46 - 4 * u); case 'mSide': return inside(set.lady, 'lady', [.30, 1.38, .60], [-.40, 1.15, .08], 48 - 3 * u); case 'mWin': return inside(set.lady, 'lady', [-1.55, 1.38, .85], [-.36, 1.14, .08], 40 - 3 * u)
    case 'manView': return rel(set.man, [-.1, 2.0, -1.2], [-.1, .95, 8], 46 - 3 * u, { no: ['man'] })
    case 'chain': return lens([44.6, 1.7, -3.6 + .4 * u], [46.4, .75, 5.25], 45 - 3 * u)
    case 'cut': return lens([P.x + .4, 2.0, -5.0 + .5 * u], [P.x + 2.7, .70, 2.6], 48 - 3 * u)
    case 'cutTop': return lens([P.x + 9.5, 5.2, 2.6], [P.x + 1.2, .4, 2.9], 44)
    case 'jump': return lens([-35.7, 1.40, 6.95], [-30.6, 1.10, 7.15], 58 - 3 * u)
    case 'squeeze': return lens([P.x - 7.6, 1.75, 2.2], [P.x + 2.4, .85, 2.3], 44 - 3 * u)
    case 'weave': return lens([P.x + 10.8, 4.4, 3.4], [P.x - 1, .5, 3.6], 46)
    case 'signal': return lens([P.x + 9, 2.4, 3.6], [-34, 3.6, 4.2], 44 - 3 * u)
    case 'behind': return lens([P.x + 15, 3.4, 7.2 - .4 * u], [P.x + 1, .8, 4.0], 46)
    case 'merge': return lens([P.x - 3.2, 2.2, 3.6], [P.x + 9, .8, 3.4], 50 - 3 * u)
    case 'plan': return { eye: [P.x + 17, 60, 3.6], at: [P.x + 17, 0, 3.6], fov: 2 * Math.atan((52 - 3 * u) / 120) * 180 / Math.PI, top: true, radius: 34 }
    case 'empty': return lens([P.x - 4.4, 2.0, 5.9], [P.x + 8, .7, 4.4], 48 - 2 * u)
    case 'pass': return lens([P.x - 7.5, 1.6, 4.6], [P.x + 4, .85, 3.2], 46)
    case 'change': return lens([P.x + 15, 2.5, 3.1], [P.x - 2, .8, 3.0], 38)
    case 'zebra': return lens([-35.4, 1.7, 9.4], [-28.5, 1.1, 6.6], 50 - 2 * u)
    case 'walker': return lens([-30.5, 1.58, 5.45], [-31.62, 1.36, 7.5], 42 - 3 * u, { no: ['man'] })
    case 'busF': return lens([BUS.x - 8.4, 1.9, 4.6], [BUS.x - 4.6, 1.75, 6.3], 50 - 2 * u)
    case 'busman': return rel(set.bus, [-.30, 2.16, 6.40 - .1 * u], [-.55, 1.94, 4.66], 36, { radius: 4 })
    case 'busPass': return lens([-9.5, 2.0, 1.3], [5, 1.1, 4.8], 50)
    case 'line': return lens([P.x - 5.5, 3.1, 3.0], [P.x + 16, .6, 5.1], 40 - 2 * u)
    case 'mirror': return lens([P.x + 1.2, 1.9, 4.3], [P.x + 22, .7, 5.2], 34 - 3 * u)
    case 'end': return lens([P.x - 9 + 2 * u, 3.0 + 10 * u, 1.6 - 3 * u], [P.x + 14 + 8 * u, .5, 4.4], 50 + 3 * u, { radius: 26 })
    default: throw Error('Unknown camera ' + name)
  }
}
