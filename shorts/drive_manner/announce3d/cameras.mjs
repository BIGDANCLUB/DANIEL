// DM-020 の画（1080×1462）。front(人, 距離, 横, 高さ, 画角) は、その人の正面から。
import * as T from 'three'
import { LINE, ROOM, HORN, HOUSE } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), top = (x, z, h, o = {}) => lens([x, 60, z], [x, 0, z], 2 * Math.atan(h / 120) * 180 / Math.PI, { top: true, radius: h * .7, ...o })
export function cameraFor(set, name, u, id = '', s = {}) {
  const c = set.cast, W = (o) => o.getWorldPosition(new T.Vector3()), H = { K: () => [c.bone('head'), 0], A: () => [c.a.b('head'), c.a.r.rotation.y], B: () => [c.b.b('head'), c.b.r.rotation.y], T: () => [c.t.b('head'), c.t.r.rotation.y], P: () => [c.cop.root.getObjectByName('head'), c.cop.root.rotation.y] }, n = parseInt(id)
  const front = (who, dist, side, dy, fov, ay = 0, x = {}) => { const [o, y0] = H[who](), yaw = x.yaw ?? y0, p = W(o), a = Math.sin(yaw), k = Math.cos(yaw); if (who === 'K') { p.x = 8.9; p.z = 7.98; p.y = 1.49 } return lens([p.x + a * dist + k * side, p.y + dy, p.z + k * dist - a * side], [p.x, p.y + .05 + ay, p.z], fov, { radius: 3, ...x }) }
  const wz = set.wagon.root.position, inCar = (e, a, f, x = {}) => lens([wz.x + e[0], e[1], wz.z + e[2]], [wz.x + a[0], a[1], wz.z + a[2]], f, { glass: true, fill: .22, radius: 5, ...x }), mw = set.line[0].root.position, inM = (e, a, f) => lens([mw.x + e[0], e[1], mw.z + e[2]], [mw.x + a[0], a[1], mw.z + a[2]], f, { glass: true, fill: .16, radius: 5 }), R = (e, a, f, x = {}) => lens([ROOM[0] + e[0], e[1], ROOM[2] + e[2]], [ROOM[0] + a[0], a[1], ROOM[2] + a[2]], f, { radius: 4, room: true, ...x })
  switch (name) {
    case 'show': return front('K', 2.25, -.35, .10, 38 - 2 * u, -.26, { yaw: 0, no: ['T', 'P'] })
    case 'trio': return lens([8.9, 1.90, 12.5 - .3 * u], [8.9, 1.09, 8.2], 41, { no: ['T', 'P'] })
    case 'mFront': return inM([-.25, 1.34, .88], [-.377, 1.225, .1], 50 - 4 * u)
    case 'queue': return lens([-3.0, 4.6, 12.0], [2.2, .7, -2.5], 47 - 2 * u)
    case 'tBack': return lens([5.05, 2.06, 11.6], [8.55, 1.19, 8.6], 41 - 2 * u, { no: ['P'] })
    case 'tMid': return front('T', 1.45, .35, .0, 40 - 3 * u, -.14, { no: ['K', 'A', 'B', 'P'] })
    case 'tClose': return front('T', 1.0, -.16, .0, 35 - 5 * u, -.01, { no: ['K', 'A', 'B', 'P'] })
    case 'tPoint': return front('T', 1.7, .42, -.02, 42 - 3 * u, -.13, { no: ['K', 'A', 'B', 'P'] })
    case 'kClose': return front('K', 1.10, -.36, .05, 36 - 4 * u, -.02, { yaw: n === 4 ? -.62 : 0, no: ['A', 'B', 'T', 'P'] })
    case 'kMid': return front('K', 1.75, -.30, .0, 39 - 3 * u, -.18, { yaw: n === 16 || n === 18 ? -.55 : 0, no: ['A', 'B', 'T', 'P'] })
    case 'kPale': return front('K', .98, .18, .03, 36 - 5 * u, -.01, { yaw: -.55, no: ['A', 'B', 'T', 'P'] })
    case 'tag': { const p = W(c.tag); return lens([p.x + .30 - .10 * u, p.y + .07, p.z - .72 + .16 * u], [p.x, p.y - .045, p.z], 33 - 5 * u, { radius: 2, no: ['T', 'P', 'A', 'B'] }) }
    case 'tagBack': { const p = W(c.tag); return lens([p.x + 1.0, p.y + .25, p.z - 1.75 + .2 * u], [p.x + .05, p.y - .08, p.z], 40 - 4 * u, { radius: 3, no: ['T', 'P', 'A', 'B'] }) }
    case 'aFace': return front('A', 1.15, .26, .0, 38 - 4 * u, -.03, { no: ['K', 'B', 'T', 'P'] })
    case 'pals': return lens([8.9, 1.73, 11.9 - .2 * u], [8.9, 1.31, 8.3], 46, { no: ['T', 'P'] })
    case 'boxTop': { const p = W(c.box); return lens([p.x - .26, p.y + .56 - .06 * u, p.z + .34], [p.x, p.y, p.z], 40 - 4 * u, { radius: 2, no: ['K', 'A', 'T', 'P'] }) }
    case 'kEat': return front('K', 1.05, -.22, .0, 36 - 4 * u, -.06, { yaw: 0, no: ['A', 'B', 'T', 'P'] })
    case 'fall': return lens([8.10, .62, 9.40], [8.74, .33, 8.35], 40, { radius: 2, no: ['A', 'B', 'T', 'P'] })
    case 'horn': return lens([HORN[0] - 1.25 + .1 * u, HORN[1] - .85, HORN[2] + 1.05 - .1 * u], [HORN[0] - .02, HORN[1] + .02, HORN[2] + .16], 40 - 4 * u)
    case 'hornLot': return lens([6.2 - .4 * u, 1.5, 14.6], [10.6, 2.7, 3.2], 48)
    case 'houses': return lens([-1.05 - .35 * u, 4.15, 9.55], [HOUSE[0], 4.18, 9.62], 48 - 3 * u, { radius: 6 })
    case 'town': return lens([3.0, 13.5 - 1.2 * u, 23], [5.6, .5, 1.5], 48)
    case 'pClose': return front('P', 1.08, .24, .0, 36 - 4 * u, -.03, { no: ['K', 'A', 'B', 'T'] })
    case 'face3': return lens([5.55, 1.86, 12.35], [8.2, 1.23, 8.7], 47 - 2 * u)
    case 'kWin19': return inCar([-.20, 1.46, 1.08], [-.36, 1.27, .10], 50 - 3 * u)
    case 'leave': return lens([-1.6, 2.5, 17.6], [4.6, .5, 9.6], 44)
    case 'enter': return lens([12.6, 3.2, 11.6], [3.7, .3, 8.6], 57)
    case 'kDrive': return inCar([-.12, 1.46, 1.10], [-.37, 1.27, .10], 50 - 4 * u)
    case 'drive': return lens([-2.35, 1.42, 10.6], [wz.x - .1, 1.05, 8.5 + .35 * (wz.z - 8.5)], 46)
    case 'pWin': return inCar([-.26, 1.50, .34], [-1.34, 1.50, .43], 56 - 5 * u)
    case 'pWinC': return inCar([-.40, 1.52, .36], [-1.34, 1.54, .43], 46 - 6 * u)
    case 'stop': return lens([wz.x - 3.9, 1.72, wz.z + 2.0], [wz.x - .7, 1.18, wz.z + .30], 40 - 2 * u)
    case 'kCall': return inCar([-.24, 1.45, .98], [-.37, 1.26, .10], 50 - 4 * u)
    case 'kShock': return inCar([-.40, 1.44, .96], [-.365, 1.26, .10], 50 - 6 * u)
    case 'ticket': { const p = W(c.tick); return lens([p.x + .52, p.y + .12, p.z + .10], [p.x, p.y, p.z], 34 - 4 * u, { radius: 2, glass: true }) }
    case 'roomIn': return R([.55, 1.62, 2.35], [-.05, 1.12, .0], 47 - 5 * u)
    case 'roomMid': return R([.42, 1.52, 1.95 - .1 * u], [.0, 1.26, .0], 43 - 3 * u)
    case 'roomClose': return R([-.34, 1.44, 1.22], [.04, 1.37, -.05], 40 - 5 * u)
    case 'roomMic': return R([.66, 1.40, .86], [.0, 1.36, -.02], 45 - 4 * u)
    case 'sky': u = Math.min(1, u * 1.15); return inCar([-.36 + .1 * u, 1.60 + .08 * u, 1.04], [-.36, 1.27, .08], 52 - 4 * u)
    case 'end': u = u * u * (3 - 2 * u); return lens([wz.x - 2.2 - 6.5 * u, 2.0 + 12.5 * u, wz.z + 3.2 + 9.0 * u], [wz.x + 2.4 * u, 1.2, wz.z - 3.2 * u], 44 + 4 * u, { radius: 18 })
    default: throw Error('Unknown camera ' + name)
  }
}
