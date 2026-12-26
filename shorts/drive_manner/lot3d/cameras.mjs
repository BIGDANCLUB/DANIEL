// 縦の画（1080×1462）。front(人,…) は、その人の正面を基準にしたアップ。
import * as T from 'three'
import { LINE } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), top = (x, z, h, o = {}) => lens([x, 60, z], [x, 0, z], 2 * Math.atan(h / 120) * 180 / Math.PI, { top: true, radius: h * .7, ...o }), car = (e, a, f, x = {}) => lens([LINE[0][1] + e[0], e[1], LINE[0][2] + e[2]], [LINE[0][1] + a[0], a[1], LINE[0][2] + a[2]], f, { glass: true, fill: .16, radius: 5, ...x })
export function cameraFor(set, name, u, id = '') {
  const c = set.cast, H = { K: () => [c.k.bone('head'), c.k.group.rotation.y], A: () => [c.a.b('head'), c.a.r.rotation.y], B: () => [c.b.b('head'), c.b.r.rotation.y], T: () => [c.t.b('head'), c.t.r.rotation.y], P: () => [c.cop.root.getObjectByName('head'), c.cop.root.rotation.y] }
  const front = (who, dist, side, dy, fov, ay = 0, x = {}) => { const [o, yaw] = H[who](), p = o.getWorldPosition(new T.Vector3()), s = Math.sin(yaw), k = Math.cos(yaw); return lens([p.x + s * dist + k * side, p.y + dy, p.z + k * dist - s * side], [p.x, p.y + .05 + ay, p.z], fov, { radius: 3, ...x }) }
  switch (name) {
    case 'sign': return lens([1.9, 1.62, -2.75], [4.0, 1.52, -2.52], 40 - 3 * u)
    case 'signK': return lens([1.15, 1.62, -.4], [4.05, 1.25, -2.05], 46 - 2 * u)
    case 'kGate': return front('K', 1.05, -.30, .0, 34 - 3 * u)
    case 'tGate': return front('T', 1.35, .35, -.02, 38 - 3 * u, -.12, { no: ['K'] })
    case 'lotPlan': return lens([1.3, 4.3, 12.9], [7.7, .6, 4.7], 52 - 3 * u, { no: ['K', 'A', 'B', 'T', 'P'] })
    case 'trio': return lens([8.9, 1.80, 12.5 - .3 * u], [8.9, .98, 8.2], 41, { no: ['T', 'P'] })
    case 'trioSide': return lens([6.9, 1.62, 11.2], [9.0, 1.12, 8.2], 44 - 2 * u, { no: ['T', 'P'] })
    case 'kChat': return front('K', 1.45, -.42, .05, 37 - 3 * u, -.13, { no: ['A', 'B', 'T', 'P'] })
    case 'kMid': return front('K', 1.75, -.25, .0, 37 - 2 * u, -.18, { no: ['A', 'B', 'T', 'P'] })
    case 'kClose': return front('K', 1.05, -.38, .06, 34 - 4 * u, -.01, { no: ['A', 'B', 'T', 'P'] })
    case 'kSide': return front('K', .72, -.86, .03, 34 - 3 * u, -.01, { no: ['A', 'B', 'T', 'P'] })
    case 'kPoint': return front('K', 1.75, -.35, .04, 42 - 3 * u, -.15, { no: ['A', 'B', 'T', 'P'] })
    case 'aFace': return front('A', 1.25, .22, .0, 35 - 3 * u, -.05, { no: ['K', 'B', 'T', 'P'] })
    case 'bFace': return front('B', 1.25, -.22, .0, 35 - 3 * u, -.05, { no: ['K', 'A', 'T', 'P'] })
    case 'pals': return lens([8.9, 1.62, 11.9 - .2 * u], [8.9, 1.20, 8.3], 46, { no: ['T', 'P'] })
    case 'tMid': return front('T', 1.55, .35, .0, 40 - 3 * u, -.18, { no: ['K', 'A', 'B', 'P'] })
    case 'tClose': return front('T', 1.02, -.18, .0, 34 - 4 * u, 0, { no: ['K', 'A', 'B', 'P'] })
    case 'tBack': return lens([5.6, 1.85, 12.0], [8.6, 1.10, 8.2], 41 - 2 * u, { no: ['P'] })
    case 'pMid': return front('P', 1.6, -.35, .0, 39 - 3 * u, -.17, { no: ['K', 'A', 'B', 'T'] })
    case 'pClose': return front('P', 1.05, .22, .0, 33 - 4 * u, -.01, { no: ['K', 'A', 'B', 'T'] })
    case 'pt': return lens([8.55, 1.62, 8.35], [id === '20' ? 6.72 : 6.85, 1.32, id === '20' ? 10.42 : 10.7], 47 - 3 * u, { no: ['K', 'A', 'B'] })
    case 'face3': return lens([5.55, 1.75, 12.35], [8.2, 1.12, 8.7], 47 - 2 * u)
    case 'mFront': return car([-.25, 1.34, .88], [-.377, 1.225, .1], 50 - 4 * u)
    case 'mWin': return car([-1.42, 1.50, .72], [-.38, 1.19, .10], 42 - 3 * u)
    case 'mPov': return lens([1.0, 1.36, 6.5], [7.6, .95, 7.0], 58 - 4 * u, { no: ['T', 'P'] })
    case 'come': return lens([-.6, 1.8, 11.2], [1.6, .8, 3.0], 46)
    case 'queue': return lens([-3.0, 4.6, 12.0], [2.2, .7, -2.5], 47 - 2 * u)
    case 'queueLow': return lens([-1.3, 1.45, 10.4], [1.7, .85, -3], 40 - 3 * u)
    case 'plan': return top(5.0, -2.2, 30 - 1.5 * u)
    case 'end': u = Math.min(1, u * 1.2); return lens([8.6 - 6.2 * u, 1.7 + 8.8 * u, 12.0 + 8.5 * u], [8.9 - 4.3 * u, 1.05 - .4 * u, 8.2 - 5.4 * u], 44 + 5 * u, { radius: 16 })
    default: throw Error('Unknown camera ' + name)
  }
}
