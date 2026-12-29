import * as T from 'three'
import { ZS, RX, RZ, STX, KX, PK, PROP } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u, n) {
  const W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), V = set.van, z = V.position.z, inside = (o, k, e, a, f) => rel(o, e, a, f, { glass: k, fill: .16, radius: 5 }), front = (o, k) => inside(o, k, [-.30, 1.36, .92 - .03 * u], [-.377, 1.20, .1], 50 - 4 * u), prop = (x, y, d, tx, ty, f) => lens([PROP[0] + x, PROP[1] + y, PROP[2] + d], [PROP[0] + tx, PROP[1] + ty, PROP[2]], f, { radius: .6, fill: .5, studio: true })
  switch (name) {
    case 'price': return lens([-11.6 + .3 * u, 1.9, -12.6 + .4 * u], [-8.3, 3.0, -7], 50 - 5 * u, { radius: 14 }); case 'price175': return lens([-11.0, 1.9, -12.0 + .5 * u], [-8.4, 3.1, -7], 50 - 6 * u, { radius: 14 })
    case 'both': return lens([.3 - .3 * u, 2.1, -6.4], [0, 1.25, 1.2], 60 - 3 * u, { radius: 10 }); case 'pump': return lens([-1.75, 1.42, -1.35 + .1 * u], [.05, 1.2, 0], 52 - 5 * u, { radius: 5 }); case 'leave': return lens([-5.6, 1.7, -9.2], [STX, 1.1, z], 50, { radius: 12 })
    case 'kFront': return rel(V, [-.42, 1.44, 1.10], [-.44, 1.30, .10], 47 - 3 * u, { radius: 5, fill: .12 }); case 'kShiver': return rel(V, [-.40, 1.42, 1.02], [-.44, 1.28, .10], 46 - 3 * u, { radius: 5, fill: .12 }); case 'kIn': return rel(V, [.32, 1.50, .92], [-.46, 1.28, .12], 47 - 3 * u, { radius: 5, fill: .12 }); case 'kSide': return rel(V, [-1.75, 1.50, .92], [-.48, 1.32, .12], 40 - 2 * u, { radius: 5 })
    case 'mWin': return inside(set.mina, 'mina', [-1.5, 1.38, .85], [-.36, 1.14, .08], 42 - 3 * u); case 'mFront': return inside(set.mina, 'mina', [-.30, 1.36, .84 - .03 * u], [-.377, 1.16, .1], 50 - 4 * u); case 'mClose': return inside(set.mina, 'mina', [-.33, 1.32, .72 - .03 * u], [-.377, 1.19, .1], 48 - 4 * u); case 'mLeft': return inside(set.mina, 'mina', [.34, 1.38, .62], [-.40, 1.15, .08], 48 - 3 * u)
    case 'lamp': return prop(.02, .03, .34, 0, .01, 56 - 6 * u); case 'gauge': return prop(.01, .02, .20 - .02 * u, .0, .015, 50); case 'needle': return prop(-.01, .02, .22 - .03 * u, 0, .012, 52); case 'heater': return prop(.01, .05, .30 - .02 * u, 0, 0, 52); case 'bill': return prop(.01, .0, .24 - .03 * u, 0, .012, 50)
    case 'hSide': return lens([-4.2, 1.7, z + 6.5 - 1.5 * u], [1.75, 1.0, z], 46, { radius: 12 }); case 'hFront': return lens([4.6, 1.5, z + 10.5], [1.75, 1.05, z], 38 - 3 * u, { radius: 12 })
    case 'sign': return lens([1.35, 2.3, z - 7.4], [2.6, 3.8, z + 24], 44 - 3 * u, { radius: 20 }); case 'queue': return lens([-.6, 4.4, ZS - 9.5], [2.0, .9, ZS + 9], 48 - 2 * u, { radius: 22 })
    case 'gapView': return lens([-3.9, 2.0, ZS - 4.5], [1.9, .9, ZS + 6.5 + 1.5 * u], 52 - 2 * u, { radius: 18 }); case 'behind': return lens([-.2, 3.0, ZS - 19.5], [1.75, .9, ZS + 3], 40 - 2 * u, { radius: 22 })
    case 'manF': return front(set.man, 'man'); case 'ladyF': return front(set.lady, 'lady'); case 'chain': return lens([5.0, 2.0, ZS - 31 + 1.5 * u], [1.7, .8, ZS - 15], 34 - 2 * u, { radius: 14 })
    case 'hazard': return lens([.5, 1.25, ZS - 6.6 + .4 * u], [1.75, 1.0, ZS], 48 - 2 * u, { radius: 10 }); case 'signLow': return lens([2.9, 1.0, ZS - 8.4], [2.5, 3.9, ZS + 9], 56 - 3 * u, { radius: 18 })
    case 'road': return lens([3.6, 5.2, RZ - 17], [10.0, .7, RZ + 1.5], 50 - 3 * u, { radius: 22 })
    case 'pFace': return n === 21 ? lens([RX - .30, 1.60, RZ - .34], [RX - .06, 1.42, RZ - 1.62], 50 - 4 * u, { radius: 5, no: ['S'] }) : lens([RX - .52, 1.66, RZ - .52], [RX - .02, 1.55, RZ - 1.62], 44 - 3 * u, { radius: 5, no: ['S'] }); case 'ticket': return lens([RX - .10, 1.52, RZ - .36], [RX - .04, 1.42, RZ - 1.4], 46 - 5 * u, { radius: 5, no: ['S'] })
    case 'kStand': return lens([RX - .32, 1.55, RZ - 1.85], [RX - .15, 1.42, RZ - .1], 40 - 3 * u, { radius: 6, no: ['cop'] }); case 'kClose': return lens([RX - .18, 1.62, RZ - 1.35], [RX - .15, 1.55, RZ - .1], 42 - 4 * u, { radius: 5, no: ['cop'] }); case 'kShock': return lens([RX - .55, 1.52, RZ - 1.55], [RX - .15, 1.52, RZ - .1], 44 - 4 * u, { radius: 5, no: ['cop'] })
    case 'wFace': return lens([RX + .14, 1.55, RZ - .06], [RX + .72, 1.50, RZ + 1.05], 46 - 3 * u, { radius: 5, no: ['S'] }); case 'truck': return lens([4.3, 2.4, RZ + 19.5], [8.6, 1.2, RZ + 9.0], 46 - 3 * u, { radius: 14 })
    case 'pass': return lens([4.4, 1.7, RZ + 25], [3.6, .9, RZ + 2], 36 - 2 * u, { radius: 22 })
    case 'kDown': { const q = Math.min(1, u * 1.9); return lens([RX - 1.15, 1.35 - .40 * q, RZ - 2.25], [RX - .15, 1.28 - .60 * q, RZ - .25], 52 - 3 * u, { radius: 6, no: ['cop', 'wk'] }) } case 'kTears': return lens([RX - .50, .72, RZ - 1.62], [RX - .15, .74, RZ - .35], 46 - 3 * u, { radius: 5, no: ['cop', 'wk'] })
    // オチ（10話＝EVの回と同じ：短い叫びをたたみかけ、最後に空へ叫んで一気に引く）
    case 'kPop': return lens([RX + .10, 1.60, RZ - .98 + .10 * u], [RX - .15, 1.56, RZ - .1], 40 - 3 * u, { radius: 5, no: ['cop', 'wk'] }); case 'kGrab': return lens([RX - .62, 1.34, RZ - 1.42], [RX - .15, 1.50, RZ - .1], 44 - 5 * u, { radius: 5, no: ['cop'] })
    case 'trio': return lens([RX - 3.7 + .25 * u, 1.7, RZ - .75], [RX + .15, 1.12, RZ - .42], 55 - 2 * u, { radius: 9 })
    case 'kSky': return lens([RX - .42, .52, RZ - 1.72], [RX - .15, 1.10, RZ - .25], 52 - 4 * u, { radius: 6, no: ['cop', 'wk'] })
    case 'zoom': { const q = 1 - (1 - u) ** 2.6; return lens([RX - 1.1 - 4.6 * q, 1.7 + 5.4 * q, RZ - 2.3 - 5.6 * q], [RX - .15 - .5 * q, .95 - .2 * q, RZ - .2 + 1.6 * q], 50 + 2 * q, { radius: 9 + 9 * q }) }
    case 'end': return lens([-10.5 - 2 * u, 2.2 + .8 * u, -13 - 2.5 * u], [-7.6, 3.7, -5], 54, { radius: 22 })
    default: throw Error('Unknown camera ' + name)
  }
}
