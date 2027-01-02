// DM-028 の画（1080×1462）。R＝レンタカー、B＝黒い車の中の座標。lot＝駐車場の座標
import * as T from 'three'
import { num, LOT, BOARD, LEFT, placeOf } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u, id = '', s = {}) {
  const n = num(id), W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), R = (e, a, f, x) => rel(set.rent, e, a, f, { radius: 6, fill: .22, ...x }), B = (e, a, f, x) => rel(set.black, e, a, f, { radius: 6, fill: .22, ...x }), lot = (e, a, f, x) => lens([e[0] + LOT[0], e[1], e[2] + LOT[1]], [a[0] + LOT[0], a[1], a[2] + LOT[1]], f, x), c = set.cast, P = (q) => c.head[q].getWorldPosition(new T.Vector3()), rp = set.rent.position, bp = set.black.position
  const front = (q, d, side, dy, fov, ay = 0, x = {}) => { const p = P(q), r = c.who[q].rotation.y, a = Math.sin(r), b = Math.cos(r); return lens([p.x + a * d + b * side, p.y + .06 + dy, p.z + b * d - a * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 6, ...x }) }, lh = (o, q) => o.worldToLocal(P(q).clone()).toArray(), mh = () => lh(set.rent, 'M'), kh = () => lh(set.black, 'K')
  const miF = (d, side, dy, fov, ay = 0, x) => { const h = mh(); return R([h[0] + side, h[1] + .06 + dy, h[2] + d], [h[0], h[1] + .05 + ay, h[2]], fov, x) }, maF = (d, side, dy, fov, ay = 0, x) => { const h = kh(); return B([h[0] + side, h[1] + .06 + dy, h[2] + d], [h[0], h[1] + .05 + ay, h[2]], fov, x) }
  switch (name) {
    case 'first': return lens([rp.x - .3 - .5 * u, 1.75, -3.0], [rp.x + 1.35, .95, 5.0], 53 - 3 * u, { radius: 11 })
    case 'mShout': return maF(1.0, .30, .02, 50 - 3 * u, -.10)
    case 'back': return R([0, 1.34, -.62], [0, 1.06, -3.4], 62 - 4 * u, { glass: 'rent' })
    case 'mina': return miF(.70, .16, .13, 52 - 4 * u, -.03, { glass: 'rent' })
    case 'mClose': return maF(.78, .10, .0, 42 - 4 * u, -.02)
    case 'mSide': return maF(.45, .92, .05, 46 - 4 * u, -.02, { open: 1 })
    case 'limit': return lens([33.2, 1.55, 9.3], [26.6, 2.0, 7.0], 52 - 2 * u, { radius: 12 })
    case 'meter': case 'plan': case 'bill1': case 'bill2': return lens([BOARD + (name === 'meter' ? 0 : .10 - .1 * u), 1.5, 4.25 - .28 * u], [BOARD, 1.5, 0], 41, { radius: 4 })
    case 'mina2': return miF(.66, -.16, .13, 50 - 4 * u, -.02, { glass: 'rent' })
    case 'gapTop': return lens([rp.x - 7.6, 4.6, 3.6], [rp.x - .1, .7, 3.5], 42 - 3 * u, { radius: 10 })
    case 'gapLow': return lens([rp.x + 4.3, .62, 3.95 - .35 * u], [rp.x - 3.0, .72, 3.9 - .35 * u], 38, { radius: 8 })
    case 'laugh': { const h = kh(); return B([h[0] + 1.05, h[1] + .06, h[2] + .55], [h[0], h[1] + .02, h[2]], 44 - 3 * u, { open: 1 }) }
    case 'hit': return lens([rp.x - 5.2, 1.15, 3.55], [rp.x + .2, .70, 4.15], 42 - 4 * u, { radius: 8 })
    case 'minaCry': return miF(.62, .10, .11, 50 - 5 * u, -.01, { glass: 'rent' })
    case 'mYabe': return maF(.86, .26, .02, 46 - 4 * u, -.05)
    case 'yell': return lot([.95, 1.72, -.55], [-1.3, 1.45, -2.52], 48 - 3 * u, { radius: 7 })
    case 'lock': return R([.56, 1.10, .60], [-.80, 1.40, .06], 62 - 3 * u, { glass: 'rent' })
    case 'mGrin': return lot([-.40, 1.64, -1.55 - .05 * u], [-1.38, 1.60, -2.52], 46 - 4 * u, { radius: 6 })
    case 'between': return lot([-1.55, 1.75, 2.4 - .3 * u], [-1.45, 1.0, -2.9], 46 - 2 * u, { radius: 8 })
    case 'mina110': return miF(.68, .24, .12, 50 - 3 * u, -.02, { glass: 'rent' })
    case 'phone': { const p = W(set.phone, [0, 0, 0]), e = W(set.phone, [.02, .03, .34 - .04 * u]); return lens(e, p, 44, { radius: 4, fill: .2 }) }
    case 'patrol': return lot([-6.6, 2.5, 9.8], [2.6, .8, .6], 56 - 2 * u, { radius: 13 })
    case 'mShock': return front('S', 1.15 - .1 * u, -.12, -.02, 44 - 4 * u, -.05)
    case 'minaPol': return miF(.70, .26, .13, 50 - 4 * u, -.02, { glass: 'rent' })
    case 'dcam': return R([.50 - .1 * u, 1.47, 1.28 - .08 * u], [.27, 1.40, .48], 30, { radius: 4, fill: .35, glass: 'rent' })
    case 'rcam': return R([.26 - .1 * u, 1.44, -2.12], [0, 1.40, -1.30], 30, { radius: 4, fill: .35, glass: 'rent' })
    case 'recRear': return R([0, 1.34, -1.62], [0, 1.06, -4.4], 70, { radius: 10, fill: 0 })
    case 'recFront': return R([0, 1.34, .78], [-.35, 1.0, 4.4], 74, { radius: 10, fill: 0 })
    case 'mSweat': return front('S', .95 - .1 * u, .10, -.01, 42 - 4 * u, -.02, { no: ['P'] })
    case 'police': return front('P', 1.35, -.22, -.03, 44 - 3 * u, -.10, { no: ['S'] })
    case 'two': return lot([-1.55, 1.60, 4.1 - .2 * u], [-1.65, 1.40, 1.5], 48 - 2 * u, { radius: 7 })
    case 'mPale0': return front('S', 1.05 - .1 * u, -.14, -.02, 42 - 4 * u, -.03, { no: ['P'] })
    case 'minaCall': return miF(.70, .26, .12, 50 - 3 * u, -.02, { glass: 'rent' })
    case 'minaHappy': return miF(.62, .12, .11, 50 - 5 * u, -.01, { glass: 'rent' })
    case 'mCall': return front('S', 1.35, .32, -.05, 44 - 3 * u, -.08)
    case 'mBill': return front('S', 1.12 - .08 * u, -.15, -.03, 42 - 4 * u, -.04)
    case 'mShake': return front('S', 1.25 - .1 * u, .22, -.06, 43 - 4 * u, -.08)
    case 'mQuiet': return front('S', 1.20 - .22 * u, .04, -.02, 43 - 4 * u, -.04)
    case 'scar': return lot([-3.45 + .1 * u, 1.10, -3.9 + 1.7 * u], [-5.2, .70, -3.2 + 1.0 * u], 46, { radius: 6, no: ['S'] })
    case 'mLook': return lot([-3.05, 1.35, .9 - .2 * u], [-4.75, 1.15, -1.7], 46 - 3 * u, { radius: 7 })
    case 'minaSoft': return miF(.64, .14, .11, 50 - 4 * u, -.01, { glass: 'rent' })
    case 'yellE': return front('S', 1.25 - .1 * u, .10, -.08, 46 - 4 * u, -.02)
    case 'end': { const q = 1 - (1 - Math.min(1, u * 1.25)) ** 2, m = (a, b) => a + (b - a) * q; return lot([m(-3.2, 2.0), m(1.7, 6.4), m(2.6, 11.5)], [m(-4.5, -3.4), m(1.35, .2), m(-.5, -1.8)], m(48, 50), { radius: 14 }) }
  }
  throw Error('no camera ' + name)
}
