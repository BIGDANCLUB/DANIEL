// DM-024 の画（1080×1462）。front(人, 距離, 横, 高さ, 画角, 見る高さ)＝その人の正面から。car(目, 見る先)＝車の座標。
import * as T from 'three'
import { KS, TORII } from './cast.mjs'
import { SX, HIT } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 7, ...x })
export function cameraFor(set, name, u, id = '', s = {}) {
  const c = set.cast, n = parseInt(id), W = (o) => o.getWorldPosition(new T.Vector3())
  const front = (q, dist, side, dy, fov, ay = 0, yaw, x = {}) => { const p = W(c.head[q]), r = yaw ?? c.who[q].rotation.y, a = Math.sin(r), k = Math.cos(r); return lens([p.x + a * dist + k * side, p.y + .06 + dy, p.z + k * dist - a * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 5, ...x }) }
  const car = (e, a, fov, x = {}) => { const w = (v) => set.rig.car.localToWorld(new T.Vector3(...v)).toArray(); return lens(w(e), w(a), fov, { radius: 4, ...x }) }
  switch (name) {
    case 'selfie': return front('K', 1.55 - .15 * u, .18, -.02, 42, -.12, Math.PI)
    case 'kFull': return lens([SX + .75, 1.25, 16.2 + .2 * u], [SX - .15, 1.02, 20.2], 40)
    case 'mIn': return front('M', 1.75, .25, -.02, 41 - 3 * u, -.14, -.72, { no: ['K'] })
    case 'both': return lens([SX - 1.75, 1.45, 15.9 + .2 * u], [SX + .92, 1.12, 19.5], 40)
    case 'kHips': return front('K', 1.45, -.12, .0, 42 - 4 * u, -.10, Math.PI - .5, { no: ['M'] })
    case 'mLook': return front('M', 1.35, -.10, .0, 41 - 3 * u, -.07, -.72, { no: ['K'] })
    case 'zori': return lens([KS[0] - .25, .42, KS[1] - 1.25 + .06 * u], [KS[0], .12, KS[1]], 34, { radius: 3, no: ['M'] })
    case 'kSit': return car([-.16, 1.46, 1.20 - .06 * u], [-.36, 1.21, .1], 47, { no: ['M'], glass: 1 })
    case 'kid': return car([.13, 1.66, -1.22 + .04 * u], [.16, 1.0, -.05], 62, { no: ['M'], glass: 1 })
    case 'mWalk': { const p = c.M.actor.position; return lens([p.x - 1.9, 1.35, p.z - 2.5], [p.x, .98, p.z], 40) }
    case 'mGo': return front('M', 1.7, -.35, .0, 40 - 3 * u, -.12, Math.PI)
    case 'sleeve': return car([.34, 1.40, 1.02], [-.40, 1.04, .30], 52, { glass: 1 })
    case 'kFront': return car([-.36 + (n === 14 ? .010 * Math.sin((s.t ?? 0) * 57) : 0), 1.45, 1.22 - .10 * u], [-.36, n === 8 || n === 12 ? 1.17 : 1.21, .1], 46 - 3 * u, { glass: 1 })
    case 'side': return car([.98, 1.30, .28], [-.42, 1.08, .12], 52, { glass: 1 })
    case 'drive': return car([-2.2, 1.35, 5.2 - .3 * u], [-.1, .95, .3], 38)
    case 'pedal': case 'slip': return lens([599.835, .175, .41 - .02 * u], [600.005, .128, -.045], 38, { radius: 1.5 })
    case 'torii': return lens([TORII[0] + .9, 1.5, TORII[1] + 5.2 - .3 * u], [TORII[0], 1.75, TORII[1] - 4], 46, { radius: 9, no: ['K'] })
    case 'mBow': return front('M', 1.75, .30, -.05, 41 - 3 * u, -.13, Math.PI, { no: ['K'] })
    case 'lotIn': return lens([3.4, 1.55, 3.2], [-.1, .95, 12.5 - 3 * u], 42, { radius: 10 })
    case 'park': return lens([-10.6, 2.0, -3.6], [-6.4, .7, .9], 44, { radius: 9 })
    case 'dash': return lens([-15.9, 1.35, -5.2], [set.wagon.position.x - .7, .75, .9], 50, { radius: 10 })
    case 'crash': { const e = Math.max(0, (s.ct ?? 0) - HIT), q = e > 0 ? .055 * Math.exp(-e * 6) : 0, w = q * Math.sin(e * 62), y = q * Math.sin(e * 47 + 1); return lens([-17.9 + w, 1.25 + y, -4.9 + .2 * u], [-20.2 + w, .74 + y, .9], 47, { radius: 8 }) }
    case 'mTurn': return front('M', 1.55, .10, .0, 43 - 6 * u, -.09, Math.PI * .6 - 1.75, { no: ['K'] })
    case 'bent': return lens([-18.9 + .1 * u, 1.45, -2.9], [-20.2, .55, .85], 46, { radius: 6, no: ['M'] })
    case 'kWin': return car([-1.75, 1.40, .62], [-.42, 1.26, .14], 40 - 3 * u, { no: ['M'] })
    case 'mJito': return front('M', 1.25, -.08, .0, 40 - 5 * u, -.05, .52, { no: ['K'] })
    case 'mSigh': return front('M', 1.45, .22, -.02, 41 - 3 * u, -.10, .52, { no: ['K'] })
    case 'mPoint': return front('M', 1.9, .0, .0, 43, -.16, .10, { no: ['K'] })
    case 'kShock': return front('K', 1.75, .05, .0, 44 - 5 * u, -.04, Math.PI + .35, { no: ['M'] })
    case 'mFirm': return front('M', 1.35, .12, .0, 40 - 3 * u, -.07, 1.75, { no: ['K'] })
    case 'kFold': return front('K', 1.55 - .1 * u, -.10, .0, 43 - 3 * u, -.13, Math.PI + .35, { no: ['M'] })
    case 'end': return lens([-16.5, 1.50, -5.9 + .25 * u], [-17.55, 1.06, -.7], 44, { radius: 9 })
    default: throw Error('no camera ' + name)
  }
}
