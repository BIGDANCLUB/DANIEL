import * as T from 'three'
import { VAN, SPOT, EVE, NOTE } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 8, ...x })
export function cameraFor(set, name, u) {
  const van = set.van, c = set.cast, W = (l) => van.localToWorld(new T.Vector3(...l)).toArray(), inV = (e, a, f, x = {}) => lens(W(e), W(a), f, { local: 'van', fill: .16, radius: 5, ...x })
  const front = (who, dist, side, dy, fov, ay = 0, x = {}) => { const [o, r] = who === 'B' ? [c.bb('head'), c.B] : [c.sb('head'), c.S], p = o.getWorldPosition(new T.Vector3()), y = r.rotation.y, s = Math.sin(y), k = Math.cos(y); return lens([p.x + s * dist + k * side, p.y + dy, p.z + k * dist - s * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 3, ...x }) }
  switch (name) {
    case 'throw': return lens(W([-4.3, 1.55, 1.6]), W([-.9, 1.05, -.2]), 47 - 2 * u)
    case 'kWin': return lens(W([-2.05, 1.52, .95 - .1 * u]), W([-.50, 1.33, .12]), 38 - 2 * u, { local: 'van' })
    case 'kFront': return inV([-.42, 1.44, 1.10], [-.44, 1.30, .10], 47 - 3 * u)
    case 'kIn': return inV([.32, 1.50, .92], [-.46, 1.28, .12], 47 - 3 * u)
    case 'dash': return inV([.10, 1.46, .28], [-.18, 1.02, 1.0], 58)
    case 'seat': return inV([-.30, 1.55, .85], [.44, .80, .10], 52, { fill: .7 })
    case 'pick': return lens([SPOT[0] - 1.15, .34, SPOT[1] + 1.05 - .1 * u], [SPOT[0] - .02, .26, SPOT[1]], 40, { noVan: true })
    case 'far': return lens([.35, 1.5, 62], [.75, 1.35, 74], 24 - 4 * u, { noVan: true })
    case 'mirror': return inV([-.44, 1.40, .55], [0, 1.52, 1.05], 36)
    case 'signal': return lens([-1.0, 1.75, 5.6], [-1.25, 4.55, -3.6], 34 - 4 * u, { noVan: true })
    case 'knock': return lens([1.55, 1.62, VAN.z + 1.7], [-.55, 1.25, VAN.z - .25], 46 - 2 * u)
    case 'bWin': return inV([-.36, 1.46, .34], [-1.75, 1.44, .20], 52 - 3 * u, { noK: true })
    case 'bClose': return front('B', 1.05, .14, -.02, 36 - 4 * u, -.05, { noVan: true })
    case 'bHand': return inV([-.30, 1.56, .42], [-1.28, 1.26, .20], 50 - 3 * u, { noK: true })
    case 'letter': return lens([NOTE + .10, 1.55, 1.95 - .2 * u], [NOTE, 1.52, 0], 46, { letter: true })
    case 'side2': return lens([1.0, 1.75, VAN.z - 3.0], [-.55, 1.15, VAN.z - .1], 45 - 2 * u)
    case 'bags': return lens([.10, 1.15, VAN.z + 3.4], [1.05, .45, VAN.z + 1.2], 42 - 3 * u)
    case 'bSash': return lens([-1.05, 1.50, VAN.z - .55], [.40, 1.40, VAN.z - .22], 40 - 3 * u, { noVan: true })
    case 'bMid': return front('B', 1.55, -.25, .0, 40 - 3 * u, -.18, { noVan: true })
    case 'eFull': return lens([1.6, 1.35, EVE + 4.3], [1.25, .95, EVE], 43 - 2 * u)
    case 'eMid': return front('S', 1.55, .30, .0, 41 - 3 * u, -.17)
    case 'eClose': return front('S', 1.08, -.18, .0, 35 - 4 * u)
    case 'eMan': return front('B', 1.5, .25, .02, 42 - 3 * u, -.24)
    case 'eCar': return lens([1.7, 1.45, EVE + 2.6], [-.45, .8, EVE - 2.4], 50)
    case 'end': return lens([.6 - .4 * u, 1.7 + 3.0 * u, EVE + 3.3 + 3.2 * u], [1.25, 1.05 - .5 * u, EVE - 1.0 - 1.6 * u], 46 + 4 * u, { radius: 12 })
    default: throw Error('Unknown camera ' + name)
  }
}
