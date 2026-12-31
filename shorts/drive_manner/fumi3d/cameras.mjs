// DM-021 の画（1080×1462）。rel＝車から見た位置
import * as T from 'three'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x })
export function cameraFor(set, name, u, id = '', s = {}) {
  const V = set.van, W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), kin = (e, a, f, x) => rel(V, e, a, f, { radius: 5, fill: .14, ...x }), out = (e, a, f, x) => lens(e, a, f, x), c = set.cast, P = (o) => o.getWorldPosition(new T.Vector3()), n = parseInt(id)
  const mob = (o, k) => rel(o, [-.27, 1.35, .86 - .03 * u], [-.377, 1.175, .1], 50 - 4 * u, { radius: 5, fill: .16, glass: k })
  switch (name) {
    case 'rate': return out([1.35, 1.75, -13.4 + .6 * u], [-2.9, 2.15, -6.4], 40)
    case 'kFront': return kin([-.42, 1.44, 1.10], [-.44, 1.30, .10], 47 - 3 * u)
    case 'kToss': return kin([-.20, 1.47, 1.12], [-.38, 1.28, .05], 52 - 2 * u)
    case 'kIn': return kin([.32, 1.50, .92], [-.46, 1.28, .12], 47 - 3 * u)
    case 'kEye': return kin([-.40, 1.42, .92 - .08 * u], [-.44, 1.32, .10], 42 - 5 * u)
    case 'slip': return out([3.5, 1.7, 9.6], [-.4, .9, .2], 42 - 2 * u, { radius: 14 })
    case 'pan': return out([-1.35 - .1 * u, 3.55, 4.9], [-2.73, 3.72, 2.67], 40, { radius: 6 })
    case 'panOut': return out([-4.6, 4.75, .2], [2.8 + 6 * u, 1.0, 6.6], 46, { radius: 16 })
    case 'enter': return out([5.6, 1.7, -3.6], [8.0, 1.05, 4.2], 46 - 2 * u, { radius: 14 })
    case 'tail': return out([2.0, 2.1, -.2], [-.8, .9, -6.2], 50 - 2 * u, { radius: 14 })
    case 'sedanPay': return out([1.9, 2.3, 4.6 - .3 * u], [-.7, .95, -2.2], 46, { radius: 12 })
    case 'barDown': return out([1.55, 1.35, 2.5], [-.45, .95, -1.6], 50 - 3 * u, { radius: 9 })
    case 'screenC': return out([-1.30, 1.42, -2.55], [-2.38, 1.27, -2.70], 40 - 3 * u, { radius: 4, no: ['K'], noVan: true })
    case 'kBack': return kin([-.05, 1.45, 1.05], [-.40, 1.28, .0], 50 - 3 * u)
    case 'rev': return out([1.7, 1.15, -8.0], [-.9, .85, -4.6], 44, { radius: 9 })
    case 'manF': return mob(set.man, 'man'); case 'ladyF': return mob(set.lady, 'lady')
    case 'queue': return out([1.75, 2.0, -5.2 + .3 * u], [-.2, .8, -14], 50, { radius: 18 })
    case 'top': return out([-.2, 23 - 2 * u, -13.5], [-.2, 0, -13.4], 60, { radius: 26, top: true })
    case 'gap': return kin([.30, 1.40, .62 - .04 * u], [-.13, .72, .11], 36 - 4 * u, { radius: 3, fill: .45 })
    case 'kSearch': return kin([.30, 1.42, .95], [-.36, 1.12, .12], 50 - 2 * u)
    case 'kYell': return out([-2.20, 1.56, -2.62 + .03 * u], [-1.46, 1.36, -2.98], 52 - 4 * u, { radius: 5, fill: .3, noPay: true })
    case 'press': return kin([-.12, 1.60, .62], [-1.22, 1.26, .13], 46 - 4 * u, { radius: 4, fill: .3 })
    case 'wide': return out([.9, 1.85, 1.9 - .2 * u], [-1.75, 1.15, -2.4], 48, { radius: 9 })
    case 'staffF': return out([-1.72, 1.72, -2.60], [-2.58, 1.62, -1.32], 42 - 3 * u, { radius: 5, fill: .2, noVan: true })
    case 'tab': { const p = P(c.Tablet), q = c.Tablet.getWorldQuaternion(new T.Quaternion()), f = new T.Vector3(0, .02, .52 - .06 * u).applyQuaternion(q); return lens(p.clone().add(f).toArray(), p.toArray(), 40, { radius: 3, fill: .1, noVan: true }) }
    case 'tabBig': { const p = P(c.Tablet), q = c.Tablet.getWorldQuaternion(new T.Quaternion()), f = new T.Vector3(0, .01, .46 - .10 * u).applyQuaternion(q); return lens(p.clone().add(f).toArray(), p.toArray(), 38, { radius: 3, fill: .1, noVan: true }) }
    case 'inv': { const p = P(c.Invoice), q = c.Invoice.getWorldQuaternion(new T.Quaternion()), f = new T.Vector3(0, .02, .46 - .06 * u).applyQuaternion(q); return lens(p.clone().add(f).toArray(), p.toArray(), 42, { radius: 3, fill: .1, noVan: true }) }
    case 'kWin': return out([-2.20, 1.54, -2.72], [-1.46, 1.37, -2.98], 50 - 4 * u, { radius: 5, fill: .3, no: ['W'], noPay: true })
    case 'kBill': return kin([-.12, 1.52, .98], [-.44, 1.26, .14], 50 - 5 * u)
    case 'kSlump': return kin([.36, 1.50, 1.0], [-.42, 1.18, .25], 50 - 3 * u)
    case 'paid': return out([-1.36, 1.42, -2.50], [-2.38, 1.27, -2.70], 40 - 3 * u, { radius: 4, noVan: true, no: ['K', 'W'] })
    case 'barUp': return out([2.5, 1.55, 4.2], [-.55, 1.15, -1.6], 48, { radius: 11 })
    case 'proof': return kin([-.40, 1.52, 1.15], [-.44, 1.34, .10], 40)
    case 'end': { const q = 1 - (1 - u) ** 2; return out([3.4 - .3 * q, 1.7 + 2.6 * q, 10.6 + 4.2 * q], [-.6 + 1.2 * q, 1.0, 1.4 + 2.2 * q], 44, { radius: 18 }) }
  }
  throw Error('no camera ' + name)
}
