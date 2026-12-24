// 縦の画（1080×1462）。van・wagon は車の中の座標、ほかは舞台の座標。
import { VAN, WAGON } from './stage.mjs'
const V = (p) => [VAN.x + p[0], p[1], VAN.z + p[2]], W = (p) => [WAGON.x - p[0], p[1], WAGON.z - p[2]]
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), van = (e, a, f, x = {}) => lens(V(e), V(a), f, { local: 'van', fill: .16, radius: 4, ...x }), wag = (e, a, f, x = {}) => lens(W(e), W(a), f, { local: 'wagon', fill: .15, radius: 4, ...x }), top = (x, z, h, x2 = {}) => lens([x, 60, z], [x, 0, z], 2 * Math.atan(h / 120) * 180 / Math.PI, { top: true, radius: h * .7, ...x2 })
export function cameraFor(name, u) {
  switch (name) {
    case 'nose': return top(-.55, 25.6, 15 - u)
    case 'noseSide': return lens([-1.62, 1.62, 25.1 + .2 * u], [.55, .92, 25.35], 82)
    case 'over': return lens([.25, 5.6 - .3 * u, 15.2], [-.35, .7, 27.6], 40)
    case 'kFront': return van([-.40, 1.492, .976], [-.438, 1.335, .24], 56 - 3 * u)
    case 'kIn': return van([.265, 1.476, .804], [-.438, 1.350, .24], 49 - 3 * u)
    case 'kRage': return van([.027, 1.466, .786], [-.438, 1.390, .24], 44 - 5 * u)
    case 'kClose': return van([-.36, 1.485, .90], [-.438, 1.40, .24], 40 - 4 * u)
    case 'kWin': return van([-1.42, 1.60, 1.12], [-.44, 1.33, .20], 41 - 3 * u, { fill: .3 })
    case 'kSpace': return van([-.13, 1.53, -.28], [-.55, 1.02, 6.2], 50 - 3 * u, { hideK: true, radius: 9 })
    case 'tire': return lens([1.56, .62, 25.55], [1.00, .34, 24.0], 50 - 3 * u, { radius: 4 })
    case 'wall': return lens([1.30, 2.15, 25.0], [1.32, .6, 21.6], 52 - 3 * u, { radius: 5 })
    case 'avenue': return lens([.55, 3.25, 25.0], [-.1, .75, 6.2], 44 - 2 * u, { radius: 14 })
    case 'avenueLow': return lens([-.95, 1.55, 16.6], [.6, 1.05, 3.5], 60 - 3 * u, { radius: 12 })
    case 'space': return lens([-.35, 4.6, 29.4], [-2.75, .1, 36.2], 60 - 3 * u)
    case 'spaceTop': return top(-1.3, 32.4, 21 - u)
    case 'rFront': return wag([-.176, 1.397, .762], [-.36, 1.180, .048], 56 - 3 * u)
    case 'rClose': return wag([-.31, 1.345, .70], [-.36, 1.235, .06], 43 - 4 * u)
    case 'rSide': return wag([.30, 1.36, .60], [-.36, 1.175, .06], 47 - 3 * u)
    case 'rPoint': return wag([-.27, 1.36, 1.00], [-.40, 1.16, .10], 58 - 4 * u)
    case 'rWin': return wag([-1.38, 1.50, .92], [-.38, 1.17, .08], 42 - 3 * u, { fill: .3 })
    case 'rBack': return wag([.62, 1.62, -4.6 + .5 * u], [.02, 1.20, -1.9], 40 - 3 * u)
    case 'rBackNear': return wag([.12, 1.52, -3.15 + .2 * u], [.05, 1.30, -1.9], 46)
    case 'end': return top(-.7, 29.6, 40 + 2 * u)
    default: throw Error('Unknown camera ' + name)
  }
}
