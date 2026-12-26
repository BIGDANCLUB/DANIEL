import * as T from 'three'
import { BIRD, LEFT } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u) {
  const W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), C = set.car, inside = (o, k, e, a, f) => rel(o, e, a, f, { glass: k, fill: .16, radius: 5 })
  const front = (o, k, d = 0) => inside(o, k, [-.30 + d, 1.36, .92 - .03 * u], [-.377, 1.20, .1], 50 - 4 * u), P = C.position, B = set.bird.g.position
  switch (name) {
    case 'rear': return rel(C, [-1.9, 1.55, -6.6 + .4 * u], [.1, .85, 0], 40)
    case 'rearClose': return rel(C, [-.6, 1.15, -4.6 + .3 * u], [0, .82, -1.4], 42)
    case 'pov': return rel(C, [-.37, 1.30, -.05], [-.30, 1.28, 6], 58, { me: true })
    case 'tFront': return front(C, 'car')
    case 'tClose': return inside(C, 'car', [-.32, 1.33, .78 - .03 * u], [-.377, 1.23, .1], 46 - 5 * u)
    case 'tSide': return inside(C, 'car', [.34, 1.40, .62], [-.42, 1.18, .08], 50 - 3 * u)
    case 'tWin': return inside(C, 'car', [-1.55, 1.42, .80], [-.36, 1.18, .08], 44 - 3 * u)
    case 'manF': return front(set.man, 'man'); case 'manSide': return inside(set.man, 'man', [.34, 1.42, .66], [-.42, 1.20, .08], 50 - 3 * u); case 'ladyF': return front(set.lady, 'lady'); case 'ladyWin': return inside(set.lady, 'lady', [-1.6, 1.42, .85], [-.36, 1.20, .08], 42 - 3 * u)
    case 'wakiF': return front(set.waki, 'waki'); case 'wakiWin': return inside(set.waki, 'waki', [-1.6, 1.42, .85], [-.36, 1.20, .08], 44 - 3 * u)
    case 'manView': return rel(set.man, [-.1, 2.0, -1.2], [-.1, .95, 8], 46 - 3 * u, { no: ['man'] })
    case 'mirror': return lens([P.x + 1.2, 1.9, 4.3], [P.x + 22, .7, 5.2], 34 - 3 * u)
    case 'stop': return lens([P.x + 2.0, 1.6, -3.4 + .4 * u], [P.x + 2.2, .75, 5.0], 46 - 2 * u)
    case 'chain': return lens([P.x + 3.2, 1.7, -3.4 + .4 * u], [P.x + 2.6, .75, 5.25], 46 - 3 * u)
    case 'chain2': return lens([P.x + 8.0, 1.7, -3.4 + .4 * u], [P.x + 7.6, .75, 5.25], 46 - 3 * u)
    case 'full': return lens([P.x - 7.5, 2.7, 3.6], [P.x + 6, .8, 3.4], 50 - 2 * u)
    case 'junction': return lens([-7.2, 2.3, .6], [-.65, 1.05, 5.2], 60 - 3 * u)
    case 'mouth': return lens([4.6, 1.7, 1.2 + .3 * u], [-.2, .95, 10.2], 44 - 3 * u)
    case 'cross': return lens([-6.9, 2.0, -2.2], [.75, .65, 3.7], 51 - 2 * u)
    case 'crossTop': return lens([-1.5, 9.5, -3.0], [1.6, 0, 4.0], 46 - 3 * u)
    case 'stream': return lens([-9.6, 3.2, .6], [.6, .7, 8.4], 48 - 2 * u)
    case 'streamHigh': return lens([-10.5, 9.5, -1.5], [4.6, 0, 9.0], 50 - 3 * u, { radius: 16 })
    case 'behind': return lens([P.x + 21, 4.6, 3.3 - .3 * u], [P.x + 2, .6, 4.2], 42)
    case 'signal': return lens([P.x + 9, 2.4, 3.6], [-34, 3.6, 4.2], 44 - 3 * u)
    case 'let': return lens([P.x - 7.5, 1.6, 4.6], [P.x + 4, .85, 3.2], 46)
    case 'bird': return lens([BIRD - 1.25, .34, B.z - .70], [BIRD + .02, .20, B.z - .03], 38 - 3 * u, { radius: 3 })
    case 'birdWide': return lens([BIRD - 2.5, .42, LEFT + 1.0], [BIRD + 3, .62, LEFT - .1], 46 - 3 * u)
    case 'birdPov': return lens([BIRD + 2.0, 1.75, LEFT + .1], [BIRD - .9, .1, LEFT + .1], 46 - 3 * u)
    case 'line': return lens([P.x - 5.5, 3.1, 3.0], [P.x + 16, .6, 5.1], 40 - 2 * u)
    case 'plan': return { eye: [P.x + 9, 60, 3.6], at: [P.x + 9, 0, 3.6], fov: 2 * Math.atan((52 - 3 * u) / 120) * 180 / Math.PI, top: true, radius: 34 }
    case 'end': return lens([P.x - 9 + 2 * u, 3.0 + 10 * u, 1.6 - 3 * u], [P.x + 14 + 8 * u, .5, 4.4], 50 + 3 * u, { radius: 26 })
    default: throw Error('Unknown camera ' + name)
  }
}
