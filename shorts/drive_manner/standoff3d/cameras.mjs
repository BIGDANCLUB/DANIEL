// 縦の画（1080×1462）。van・wagon は車の中の座標、ほかは舞台の座標。
import { VAN, WAGON } from './stage.mjs'
const V = (p) => [VAN.x + p[0], p[1], VAN.z + p[2]], W = (p) => [WAGON.x - p[0], p[1], WAGON.z - p[2]]
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), van = (e, a, f, x = {}) => lens(V(e), V(a), f, { local: 'van', fill: .16, radius: 4, ...x }), wag = (e, a, f, x = {}) => lens(W(e), W(a), f, { local: 'wagon', fill: .15, radius: 4, ...x }), top = (x, z, h, x2 = {}) => lens([x, 60, z], [x, 0, z], 2 * Math.atan(h / 120) * 180 / Math.PI, { top: true, radius: h * .7, ...x2 })
export function cameraFor(name, u) {
  switch (name) {
    case 'nose': return top(-.1, 9.7, 15.5 - u)
    case 'noseSide': return lens([-2.40, 1.75, 6.5 + .3 * u], [.62, .75, 10.6], 60)
    case 'over': return lens([-1.5, 5.0 - .3 * u, 3.0], [.1, .5, 12.0], 54)
    case 'kFront': return van([-.40, 1.492, .976], [-.438, 1.335, .24], 56 - 3 * u)
    case 'kIn': return van([.265, 1.476, .804], [-.438, 1.350, .24], 49 - 3 * u)
    case 'kRage': return van([.027, 1.466, .786], [-.438, 1.390, .24], 44 - 5 * u)
    case 'kClose': return van([-.36, 1.485, .90], [-.438, 1.40, .24], 40 - 4 * u)
    case 'kWin': return van([-1.42, 1.60, 1.12], [-.44, 1.33, .20], 41 - 3 * u, { fill: .3 })
    case 'kSpace': return van([-.13, 1.53, -.28], [-.55, 1.02, 6.2], 50 - 3 * u, { hideK: true, radius: 9 })
    case 'tire': return lens([2.62, .52, 11.2], [2.05, .33, 9.0], 46 - 3 * u, { radius: 4 })
    case 'wall': return lens([2.45, 2.35, 11.6], [2.42, .35, 7.4], 50 - 3 * u, { radius: 5 })
    case 'avenue': return lens([1.05, 3.5, 10.4], [.55, .35, -1.2], 50 - 2 * u, { radius: 14 })
    case 'avenueLow': return lens([1.55, 1.5, 4.7], [.2, .95, -5], 66 - 3 * u, { radius: 12 })
    case 'space': return lens([-1.95, 3.9, 4.6], [-.75, .1, 10.9], 58 - 3 * u, { guide: true })
    case 'spaceTop': return top(-.25, 10.4, 12.5 - .8 * u, { guide: true })
    case 'rFront': return wag([-.176, 1.397, .762], [-.36, 1.180, .048], 56 - 3 * u)
    case 'rClose': return wag([-.31, 1.345, .70], [-.36, 1.235, .06], 43 - 4 * u)
    case 'rSide': return wag([.30, 1.36, .60], [-.36, 1.175, .06], 47 - 3 * u)
    case 'rPoint': return wag([-.27, 1.36, 1.00], [-.40, 1.16, .10], 58 - 4 * u)
    case 'rWin': return wag([-1.38, 1.50, .92], [-.38, 1.17, .08], 42 - 3 * u, { fill: .3 })
    case 'rBack': return wag([.62, 1.62, -4.6 + .5 * u], [.02, 1.20, -1.9], 40 - 3 * u)
    case 'rBackNear': return wag([.12, 1.52, -3.15 + .2 * u], [.05, 1.30, -1.9], 46)
    case 'crossTop': return top(.55, 3.2, 19 - u)
    case 'gapLow': return lens([-1.75, .62, 7.2], [-1.35, .55, 15], 58 - 3 * u)
    case 'end': return top(0, 10.6, 35 + 2 * u)
    default: throw Error('Unknown camera ' + name)
  }
}
