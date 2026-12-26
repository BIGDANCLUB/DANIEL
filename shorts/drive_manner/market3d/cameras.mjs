import * as T from 'three'
import { CAR, EXIT, TILL, PHONE } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), I = { inside: true, radius: 4 }
export function cameraFor(set, name, u, s) {
  const c = set.cast, n = parseInt(s.id), H = { T: () => [c.tb('head'), c.S], C: () => [c.clerk.b('head'), c.clerk.r], B: () => [c.boss.b('head'), c.boss.r], G: () => [c.hb('head'), c.H] }
  const front = (who, dist, side, dy, fov, ay = 0, x = {}) => { const [o, r] = H[who](), p = o.getWorldPosition(new T.Vector3()), f = new T.Vector3(0, 0, 1).applyQuaternion(r.getWorldQuaternion(new T.Quaternion())), l = new T.Vector3(f.z, 0, -f.x); return lens([p.x + f.x * dist + l.x * side, p.y + dy, p.z + f.z * dist + l.z * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 3, ...x }) }
  const inC = (dist, side, dy, fov, ay = 0) => front('T', dist, side, dy, fov, ay, { glass: 'car', fill: .16 })
  switch (name) {
    case 'item': return lens([TILL.x - .02, 1.24, -.28], [TILL.x + .20, .84, .36], 46 - 3 * u, { ...I, no: ['C'] })
    case 'tTill': return front('T', 1.15, .22, .02, 40 - 3 * u, -.10, { ...I, no: ['C'] })
    case 'tTillClose': return front('T', .92, -.18, .0, 34 - 4 * u, 0, { ...I, no: ['C'] })
    case 'cTill': return front('C', 1.15, -.25, .02, 40 - 3 * u, -.10, { ...I, no: ['T'] })
    case 'till2': return lens([TILL.x + 1.75, 1.72, 1.15], [TILL.x - .05, 1.12, .05], 50 - 2 * u, I)
    case 'pass': return lens([.4, 1.45, 6.0], [.5, .95, .2], 47)
    case 'tWalk': return front('T', 1.55, -.42, .0, 42 - 2 * u, -.16)
    case 'store': return lens([-5.5, 2.0, 3.0], [1.5, 3.1, 17], 52 - 2 * u)
    case 'gFront': return front('G', .82, -.05, .10, 46 - 3 * u, -.02, { glass: 'guest', fill: .16 })
    case 'line': return lens([-4.6, 3.2, 7.4], [7, .5, 2.6], 48 - 2 * u)
    case 'plan': return { eye: [5.5, 60, 2.5], at: [5.5, 0, 2.5], fov: 2 * Math.atan((25 - 2 * u) / 120) * 180 / Math.PI, top: true, radius: 17 }
    case 'cOut': return front('C', 1.35, .25, .0, 40 - 3 * u, -.13)
    case 'cClose': return front('C', 1.0, -.16, .0, 34 - 4 * u)
    case 'theCar': return lens([1.9, 1.35, 3.6], [0, .72, -2.4], 40 - 5 * u, { no: ['T', 'C', 'B'] })
    case 'chase': return lens([-1.5, 1.55, 3.0], [3.0, 1.12, 2.25], 42 - 2 * u)
    case 'sign': return lens([2.3, 1.75, -.4], [1.52, 2.0, -5.3], 40 - 4 * u, { no: ['T', 'C', 'B'] })
    case 'bMid': return front('B', 1.45, -.30, .0, 40 - 3 * u, -.15, { no: ['T'] })
    case 'bClose': return front('B', 1.02, .18, .0, 34 - 4 * u, 0, { no: ['T'] })
    case 'tMid': return front('T', 1.55, .32, .02, 41 - 3 * u, -.13, { no: ['B', 'C'] })
    case 'tClose': return front('T', 1.0, -.16, .0, 34 - 4 * u, 0, { no: ['B', 'C'] })
    case 'duo': return lens([.0, 1.55, 5.2 - .2 * u], [.05, 1.05, 1.9], 47)
    case 'carT': return inC(.82, -.04, .10, 48 - 4 * u, -.11)
    case 'carTside': return inC(.62, .50, .05, 47 - 3 * u, -.06)
    case 'carWide': return lens([-1.35, 1.75, 2.0 - .2 * u], [-.35, 1.1, -2.6], 40, { glass: 'car' })
    case 'app': return lens([PHONE.x, 1.36, 2.1 - .15 * u], [PHONE.x, 1.36, 0], 49, { app: true })
    case 'veg': return lens([5.9 + .25 * u, 1.20, 15.2], [5.55, .84, 16.5], 40, { no: ['B'] })
    case 'bVeg': return front('B', 1.75, .35, .05, 44 - 3 * u, -.28)
    case 'gate': return lens([-15.0, 1.9, 8.2], [-20.2, .95, 3.0], 48 - 2 * u)
    case 'machine': return lens([-20.55, 1.32, 3.7 - .15 * u], [-20.78, 1.24, 2.0], 44 - 3 * u, { noCar: true })
    case 'bow': return lens([-.45, 1.45, 11.0 - .2 * u], [-.45, 1.10, 14.2], 40)
    case 'end': return lens([-2.6 + 1.2 * u, 1.9 + 4.2 * u, 7.6 + 5.0 * u], [.2, .9 - .4 * u, -1.6], 48 + 2 * u, { radius: 12 })
    default: throw Error('Unknown camera ' + name)
  }
}
